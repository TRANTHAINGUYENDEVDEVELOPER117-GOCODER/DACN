"""Hỏi clamd qua TCP. File đi qua luồng INSTREAM, không ghi ra đĩa. FreshClam do bản cài ClamAV tự chạy."""
import os
import socket
import time
from datetime import datetime

from .base import KNOWN_MALWARE, Engine, Unavailable, evidence

CHUNK = 64 * 1024
STALE_DAYS = 3
RETRY_AFTER = 15  # giây, tránh chờ kết nối ở mỗi file khi clamd đang tắt
UNWANTED = ('PUA.', 'Heuristics.')
NOT_RUNNING = 'Chưa cài hoặc chưa chạy ClamAV'


class ClamAV(Engine):
    name, label = 'clamav', 'ClamAV'
    timeout = 60

    def __init__(self):
        self._down_until = 0

    @staticmethod
    def address():
        return os.environ.get('CLAMAV_HOST') or '127.0.0.1', int(os.environ.get('CLAMAV_PORT') or 3310)

    def _ask(self, command, data=None, timeout=5):
        if time.monotonic() < self._down_until:
            raise Unavailable(NOT_RUNNING)
        try:
            connection = socket.create_connection(self.address(), timeout=1)
        except OSError:
            self._down_until = time.monotonic() + RETRY_AFTER
            raise Unavailable(NOT_RUNNING) from None
        try:
            with connection:
                connection.settimeout(timeout)
                connection.sendall(b'z' + command + b'\0')
                if data is not None:
                    for i in range(0, len(data), CHUNK):
                        part = data[i:i + CHUNK]
                        connection.sendall(len(part).to_bytes(4, 'big') + part)
                    connection.sendall(bytes(4))
                reply = b''
                while not reply.endswith(b'\0'):
                    part = connection.recv(4096)
                    if not part:
                        break
                    reply += part
        except TimeoutError:
            raise
        except OSError:
            raise Unavailable('Mất kết nối với ClamAV') from None
        if not reply:  # cổng của Docker nhận kết nối cả khi clamd chưa sẵn sàng
            raise Unavailable('ClamAV đang khởi động, chưa trả lời')
        return reply.rstrip(b'\0').decode('utf-8', 'replace').strip()

    def info(self):
        try:
            # Dạng "ClamAV 1.4.3/27800/Mon Dec 28 08:24:37 2026"; chưa có dữ liệu thì chỉ có phần đầu
            version, *database = self._ask(b'VERSION').split('/', 2)
        except (Unavailable, TimeoutError) as reason:
            return {'state': 'down', 'version': None, 'data_version': None, 'note': str(reason) or 'ClamAV không trả lời'}
        info = {'state': 'ready', 'version': version, 'data_version': None, 'note': 'Chưa có cơ sở dữ liệu chữ ký'}
        if len(database) == 2:
            info.update(data_version=database[0], note='')
            try:
                updated = datetime.strptime(database[1], '%a %b %d %H:%M:%S %Y')
                info.update(data_date=updated.strftime('%Y-%m-%d'), stale=(datetime.now() - updated).days >= STALE_DAYS)
            except ValueError:
                pass
        return info

    def analyze(self, sample):
        verdict = self._ask(b'INSTREAM', sample.data, self.timeout).removeprefix('stream: ')
        if verdict == 'OK':
            return {'evidence': []}
        if not verdict.endswith(' FOUND'):
            raise Unavailable('ClamAV không quét được file này')
        signature = verdict.removesuffix(' FOUND')
        if signature.startswith(UNWANTED):
            return {'evidence': [evidence(f'clamav:{signature}', 'unwanted',
                                          'ClamAV xếp vào nhóm phần mềm không mong muốn', 'Medium', signature)]}
        return {'evidence': [evidence(f'clamav:{signature}', KNOWN_MALWARE,
                                      'Khớp chữ ký mã độc của ClamAV', 'Critical', signature)]}
