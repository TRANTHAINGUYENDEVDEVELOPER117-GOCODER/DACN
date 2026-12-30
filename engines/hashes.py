"""Đối chiếu SHA-256 với danh sách nội bộ và MalwareBazaar. Chỉ gửi mã băm, không gửi file."""
import csv
import os

import outbound

from .base import KNOWN_MALWARE, Engine, Skipped, Unavailable, evidence

HASH_DIR = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), 'rules', 'hashes')


def read_list(name):
    """File CSV có cột sha256, name, source."""
    path = os.path.join(HASH_DIR, name)
    if not os.path.exists(path):
        return {}
    with open(path, encoding='utf-8-sig', newline='') as f:
        return {row['sha256'].strip().lower(): row['name'] or '' for row in csv.DictReader(f) if row['sha256']}


class HashList(Engine):
    name, label = 'hash_list', 'Danh sách mã băm nội bộ'

    def info(self):
        counts = len(read_list('malware.csv')), len(read_list('known_software.csv'))
        return {'state': 'ready', 'version': 'bản 1', 'data_version': '{} mã độc, {} phần mềm đã biết'.format(*counts),
                'note': 'Quản trị viên tự thêm vào rules/hashes'}

    def analyze(self, sample):
        bad = read_list('malware.csv').get(sample.sha256)
        if bad is not None:
            return {'evidence': [evidence(f'hash:{sample.sha256[:16]}', KNOWN_MALWARE,
                                          'Mã băm có trong danh sách mã độc nội bộ', 'Critical', bad)]}
        known = read_list('known_software.csv').get(sample.sha256)
        if known is not None:  # chỉ là thông tin: phần mềm đã biết không đồng nghĩa với an toàn
            return {'evidence': [], 'facts': {'known_software': known}, 'summary': f'Phần mềm đã biết: {known}'}
        return {'evidence': [], 'summary': 'Không có trong danh sách'}


class MalwareBazaar(Engine):
    name, label, external = 'malwarebazaar', 'MalwareBazaar', True

    def info(self):
        on = outbound.enabled('malwarebazaar')
        if on is None:
            return {'state': 'down', 'version': None, 'data_version': None, 'note': outbound.NO_GATEWAY}
        return {'state': 'ready' if on else 'off', 'version': 'API v1' if on else None, 'data_version': None,
                'note': 'Chỉ gửi SHA-256' if on else 'Cần ABUSECH_AUTH_KEY trong .env'}

    def analyze(self, sample):
        on = outbound.enabled('malwarebazaar')
        if on is False:
            raise Skipped('Chưa bật, cần Auth-Key của abuse.ch')
        if on and sample.sha256 in read_list('malware.csv'):
            raise Skipped('Đã nhận diện bằng danh sách nội bộ')
        reply = outbound.abuse_ch('malwarebazaar', sample.sha256)
        if reply.get('query_status') == 'hash_not_found':
            return {'evidence': [], 'summary': 'Chưa có dữ liệu về file này'}
        if reply.get('query_status') != 'ok' or not reply.get('data'):
            raise Unavailable('MalwareBazaar trả lời không hợp lệ')
        entry = reply['data'][0]
        family = str(entry.get('signature') or 'Chưa rõ họ')
        return {'evidence': [evidence(f'malwarebazaar:{sample.sha256[:16]}', KNOWN_MALWARE,
                                      'Mã băm có trong kho mã độc MalwareBazaar', 'Critical', family)],
                'facts': {'family': family, 'first_seen': entry.get('first_seen')}}
