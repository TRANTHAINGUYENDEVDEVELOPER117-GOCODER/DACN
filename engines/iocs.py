"""Tra URL, tên miền và IP trong file với URLhaus và ThreatFox. Có công tắc riêng vì chỉ dấu có thể là thông tin riêng tư."""
import time

import outbound

from .base import Engine, Skipped, Unavailable, evidence

MAX_LOOKUPS = 10
BUDGET = 20  # giây cho cả lượt tra
LIMITATION = 'File nhắc tới địa chỉ xấu chưa chắc là mã độc, ví dụ báo cáo bảo mật.'


def candidates(iocs):
    """Bỏ URL có tham số hoặc tài khoản và IP nội bộ, vì chúng dễ chứa thông tin riêng."""
    urls = [('url', u['url']) for u in iocs['urls'] if not set('?@#') & set(u['url'])]
    ips = [('ioc', i['ip']) for i in iocs['ipv4'] if not i['is_private']]
    domains = [('ioc', d['domain']) for d in iocs['domains']]
    # Lấy xen kẽ để một loại không chiếm hết lượt tra
    rows = max(len(urls), len(ips), len(domains))
    return [group[i] for i in range(rows) for group in (urls, ips, domains) if i < len(group)]


class IocReputation(Engine):
    name, label, external = 'ioc_reputation', 'URLhaus và ThreatFox', True

    def info(self):
        on = outbound.enabled('indicators')
        if on is None:
            return {'state': 'down', 'version': None, 'data_version': None, 'note': outbound.NO_GATEWAY}
        return {'state': 'ready' if on else 'off', 'version': 'API v1' if on else None, 'data_version': None,
                'note': 'Gửi URL, tên miền và IP tìm thấy trong file' if on
                else 'Cần ABUSECH_AUTH_KEY và ABUSECH_SEND_IOCS=1 trong .env'}

    def analyze(self, sample):
        on = outbound.enabled('indicators')
        if on is None:
            raise Unavailable(outbound.NO_GATEWAY)
        if not on:
            raise Skipped('Chưa bật gửi chỉ dấu ra ngoài')
        # Bỏ trước những giá trị gateway sẽ từ chối, để không tính nhầm thành lỗi tra cứu
        items = [(kind, value) for kind, value in candidates(sample.iocs)
                 if outbound.acceptable('urlhaus' if kind == 'url' else 'threatfox', value)]
        found, asked, deadline = [], 0, time.monotonic() + BUDGET
        for kind, value in items[:MAX_LOOKUPS]:
            if time.monotonic() > deadline:
                break
            hit = self._url(value) if kind == 'url' else self._ioc(value)
            asked += 1
            if hit:
                found.append(hit)
        summary = f'Đã tra {asked}/{len(items)} chỉ dấu' if items else 'File không có chỉ dấu mạng'
        return {'evidence': found, 'facts': {'asked': asked, 'total': len(items)}, 'summary': summary}

    @staticmethod
    def _url(value):
        state = outbound.abuse_ch('urlhaus', value).get('query_status')
        if state == 'ok':
            return evidence('urlhaus', 'bad_indicator', 'URL có trong kho phát tán mã độc URLhaus', 'High', value,
                            attack='T1105', limitation=LIMITATION)
        if state not in ('no_results', 'invalid_url'):
            raise Unavailable('URLhaus trả lời không hợp lệ')

    @staticmethod
    def _ioc(value):
        reply = outbound.abuse_ch('threatfox', value)
        if reply.get('query_status') == 'ok' and reply.get('data'):
            entry = reply['data'][0]
            confident = (entry.get('confidence_level') or 0) >= 75
            return evidence('threatfox', 'bad_indicator',
                            f"Chỉ dấu có trong kho ThreatFox: {entry.get('malware_printable') or 'chưa rõ họ'}",
                            'High' if confident else 'Medium', value, attack='T1071', limitation=LIMITATION)
        if reply.get('query_status') not in ('ok', 'no_result', 'no_results'):
            raise Unavailable('ThreatFox trả lời không hợp lệ')
