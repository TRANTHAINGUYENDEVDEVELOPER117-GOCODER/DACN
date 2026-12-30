"""Tra cứu ra Internet: abuse.ch và VirusTotal. Chỉ gửi mã băm hoặc chỉ dấu, không bao giờ gửi file.

Production: worker không có đường ra Internet. Có OUTBOUND_URL thì mọi tra cứu đi qua gateway.py, nơi giữ khóa.
Phát triển: để trống OUTBOUND_URL thì gọi thẳng.
"""
import ipaddress
import os
import re
import time

import requests

from config import read_secret

BAZAAR_URL = 'https://mb-api.abuse.ch/api/v1/'
URLHAUS_URL = 'https://urlhaus-api.abuse.ch/v1/url/'
THREATFOX_URL = 'https://threatfox-api.abuse.ch/api/v1/'
GATEWAY = os.environ.get('OUTBOUND_URL', '').rstrip('/')
NO_GATEWAY = 'Không kết nối được dịch vụ tra cứu'
STATUS_SECONDS = 60

# Dịch vụ -> công tắc phải bật
SERVICES = {'malwarebazaar': 'malwarebazaar', 'urlhaus': 'indicators', 'threatfox': 'indicators', 'virustotal': 'virustotal'}
_status = {'at': None, 'value': {}}


class Skipped(Exception):
    """Không chạy vì chưa bật hoặc không áp dụng. Khác với lỗi."""


class Unavailable(Exception):
    """Đã bật nhưng không dùng được. Lời nhắn được hiện cho người dùng."""


def switches():
    """Những tra cứu đang bật, tính từ khóa có trên máy này."""
    abuse = bool(read_secret('ABUSECH_AUTH_KEY'))
    return {'malwarebazaar': abuse, 'indicators': abuse and read_secret('ABUSECH_SEND_IOCS') == '1',
            'virustotal': bool(read_secret('VIRUSTOTAL_API_KEY'))}


def enabled(name):
    """True, False, hoặc None khi chưa hỏi được gateway lần nào."""
    if not GATEWAY:
        return switches()[name]
    if _status['at'] is None or time.monotonic() - _status['at'] > STATUS_SECONDS:
        try:
            _status['value'] = requests.get(f'{GATEWAY}/status', timeout=3).json()['enabled']
            _status['at'] = time.monotonic()
        except (requests.RequestException, ValueError, KeyError, TypeError):
            pass  # dùng câu trả lời gần nhất
    return _status['value'].get(name)


def acceptable(service, value):
    """Kiểm tra lại ở gateway: chỉ nhận mã băm, URL không có tham số hay tài khoản, tên miền và IP công khai."""
    if not isinstance(value, str) or len(value) > 2000:
        return False
    if service == 'malwarebazaar':
        return bool(re.fullmatch(r'[0-9a-f]{64}', value))
    if service == 'virustotal':
        return bool(re.fullmatch(r'[0-9a-fA-F]{32}|[0-9a-fA-F]{40}|[0-9a-fA-F]{64}', value))
    if service == 'urlhaus':
        return bool(re.fullmatch(r'[a-z]+://[^\s?@#]+', value, re.I))
    if service == 'threatfox':
        try:
            return ipaddress.ip_address(value).is_global
        except ValueError:
            return len(value) < 254 and bool(re.fullmatch(r'[\w-]+(\.[\w-]+)+', value))
    return False


def ask_gateway(service, value, timeout=15):
    try:
        reply = requests.post(f'{GATEWAY}/lookup', json={'service': service, 'value': value}, timeout=timeout).json()
        status, content = reply['status'], reply['content']
    except requests.Timeout:
        raise TimeoutError from None
    except (requests.RequestException, ValueError, KeyError, TypeError):
        raise Unavailable(NO_GATEWAY) from None
    if status == 'ok':
        return content
    if status == 'timeout':
        raise TimeoutError
    raise (Skipped if status == 'skipped' else Unavailable)(content)


def abuse_ch(service, value):
    """Hỏi malwarebazaar, urlhaus hoặc threatfox. Trả về JSON, hoặc báo Skipped, Unavailable, TimeoutError."""
    if GATEWAY:
        return ask_gateway(service, value)
    key = read_secret('ABUSECH_AUTH_KEY')
    if not key:
        raise Skipped('Chưa bật, cần Auth-Key của abuse.ch')
    url, body = {
        'malwarebazaar': (BAZAAR_URL, {'data': {'query': 'get_info', 'hash': value}}),
        'urlhaus': (URLHAUS_URL, {'data': {'url': value}}),
        'threatfox': (THREATFOX_URL, {'json': {'query': 'search_ioc', 'search_term': value, 'exact_match': True}}),
    }[service]
    try:
        response = requests.post(url, headers={'Auth-Key': key}, timeout=10, allow_redirects=False, **body)
    except requests.Timeout:
        raise TimeoutError from None
    except requests.RequestException:
        raise Unavailable('Không kết nối được abuse.ch') from None
    if response.status_code in (401, 403):
        raise Unavailable('abuse.ch từ chối Auth-Key')
    try:
        reply = response.json()
    except ValueError:
        reply = None
    if response.status_code != 200 or not isinstance(reply, dict):
        raise Unavailable(f'abuse.ch trả lỗi {response.status_code}')
    return reply
