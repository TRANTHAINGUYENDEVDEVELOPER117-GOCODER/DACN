"""Quét bằng YARA-X với các luật trong rules/yara/<nguồn>/*.yar."""
import glob
import hashlib
import importlib.metadata
import os
import re
import threading

import yara_x

from .base import Engine, evidence

RULES_DIR = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), 'rules', 'yara')
SEVERITIES = {'critical': 'Critical', 'high': 'High', 'medium': 'Medium', 'low': 'Low'}


class YaraRules(Engine):
    name, label = 'yara', 'YARA-X'
    timeout = 30

    def __init__(self):
        self._lock = threading.Lock()
        self._rules = None

    def _load(self):
        """Biên dịch một lần, ở lần dùng đầu tiên."""
        with self._lock:
            if self._rules is None:
                compiler, texts = yara_x.Compiler(), []
                for path in sorted(glob.glob(os.path.join(RULES_DIR, '*', '*.yar'))):
                    with open(path, encoding='utf-8') as f:
                        texts.append(f.read())
                    compiler.new_namespace(os.path.basename(path))
                    compiler.add_source(texts[-1])
                rules = compiler.build()
                self.count = sum(len(re.findall(r'^rule\s', text, re.M)) for text in texts)
                self.data_version = f"{self.count} luật, mã {hashlib.sha256(''.join(texts).encode()).hexdigest()[:12]}"
                self._rules = rules
            return self._rules

    def info(self):
        self._load()
        return {'state': 'ready' if self.count else 'down', 'version': importlib.metadata.version('yara-x'),
                'data_version': self.data_version, 'note': 'Luật riêng của BankSecure'}

    def analyze(self, sample):
        scanner = yara_x.Scanner(self._load())
        scanner.set_timeout(self.timeout)
        try:
            matches = scanner.scan(sample.data).matching_rules
        except yara_x.TimeoutError:
            raise TimeoutError from None
        found = []
        for rule in matches:
            meta = dict(rule.metadata)
            hits = sorted((m.offset, m.length) for p in rule.patterns for m in p.matches)
            detail, line = '', None
            if hits:
                offset, length = hits[0]
                raw = sample.data[offset:offset + min(length, 200)].replace(b'\0', b'')
                detail = re.sub(r'[^\x20-\x7e]', '.', raw.decode('latin-1'))
                line = sample.data.count(b'\n', 0, offset) + 1 if sample.is_text else None
            found.append(evidence(rule.identifier, meta['group'], meta['description'], SEVERITIES[meta['severity']],
                                  detail, line, max(len(hits), 1), meta.get('attack'), meta.get('limitation', '')))
        return {'evidence': found}
