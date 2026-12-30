"""Phần dùng chung của các engine. Mọi engine chỉ đọc byte trong bộ nhớ, không ghi và không chạy file."""
import hashlib
import re
from functools import cached_property

from ioc_extractor import IOCExtractor
from outbound import Skipped, Unavailable  # noqa: F401 - các engine lấy từ đây

KNOWN_MALWARE = 'known_malware'  # nhóm bằng chứng có điểm sàn, xem threat_scoring.calculate_score
SEVERITY_SCORE = {'Critical': 1.0, 'High': 0.7, 'Medium': 0.4, 'Low': 0.1, 'Info': 0.0}

_ASCII = re.compile(rb'[\x20-\x7e\t]{5,}')
_UTF16 = re.compile(rb'(?:[\x20-\x7e\t]\x00){5,}')
_BOMS = [(b'\xff\xfe', 'utf-16'), (b'\xfe\xff', 'utf-16'), (b'\xef\xbb\xbf', 'utf-8-sig')]


class Sample:
    def __init__(self, data: bytes, name: str = ''):
        self.data, self.name = data, name

    @cached_property
    def sha256(self):
        return hashlib.sha256(self.data).hexdigest()

    @cached_property
    def encoding(self):
        """Bảng mã nếu là văn bản, None nếu là nhị phân."""
        for bom, encoding in _BOMS:
            if self.data.startswith(bom):
                return encoding
        return None if b'\0' in self.data else 'utf-8'

    @property
    def is_text(self):
        return self.encoding is not None

    @cached_property
    def text(self):
        """Nội dung văn bản; với file nhị phân là các chuỗi ASCII và UTF-16LE đọc được."""
        if self.is_text:
            return self.data.decode(self.encoding, errors='ignore')
        parts = [m.group().decode('ascii') for m in _ASCII.finditer(self.data)]
        parts += [m.group().decode('utf-16-le') for m in _UTF16.finditer(self.data)]
        return '\n'.join(parts)

    @cached_property
    def iocs(self):
        return IOCExtractor().extract_all(self.text)


def evidence(id, group, title, severity, detail='', line=None, count=1, attack=None, limitation=''):
    """attack: mã kỹ thuật MITRE ATT&CK, chỉ để tham khảo."""
    return {'id': id, 'group': group, 'title': title, 'severity': severity, 'detail': detail[:200],
            'line': line, 'count': count, 'attack': attack, 'limitation': limitation}


class Engine:
    name = label = ''
    external = False  # True: gửi dữ liệu ra ngoài, mặc định tắt

    def supports(self, sample):
        return True

    def info(self):
        """Tình trạng thật lúc hỏi: state là ready, off hoặc down."""
        return {'state': 'ready', 'version': None, 'data_version': None, 'note': ''}

    def analyze(self, sample):
        """Trả về dict có 'evidence', có thể thêm 'facts' và 'summary'."""
        raise NotImplementedError
