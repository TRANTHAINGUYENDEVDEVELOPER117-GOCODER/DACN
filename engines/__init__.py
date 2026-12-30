"""Bộ điều phối: chạy từng engine độc lập và gom bằng chứng.

"Không thấy" (ok, không có bằng chứng) luôn tách khỏi "không kiểm tra được" (error, timeout, skipped).
"""
import logging
import time
from datetime import datetime, timezone

from .base import SEVERITY_SCORE, Sample, Skipped, Unavailable
from .clamav import ClamAV
from .hashes import HashList, MalwareBazaar
from .iocs import IocReputation
from .pe import PeStructure
from .statistics import ByteStatistics
from .text_rules import TextRules
from .yara_rules import YaraRules

logger = logging.getLogger(__name__)

ENGINES = [HashList(), ClamAV(), YaraRules(), PeStructure(), TextRules(), ByteStatistics(),
           MalwareBazaar(), IocReputation()]


def _run_one(engine, sample):
    started, clock = datetime.now(timezone.utc), time.perf_counter()
    result = {'engine': engine.name, 'label': engine.label, 'engine_version': None, 'data_version': None,
              'status': 'ok', 'started_at': started.isoformat(timespec='seconds'), 'score': None,
              'evidence': [], 'facts': {}, 'summary': '', 'error': None}
    try:
        if not engine.supports(sample):
            raise Skipped('Không áp dụng cho loại file này')
        found = engine.analyze(sample)
        info = engine.info()
        result.update(found, engine_version=info['version'], data_version=info['data_version'],
                      score=max((SEVERITY_SCORE[e['severity']] for e in found['evidence']), default=0.0))
    except Skipped as reason:
        result.update(status='skipped', summary=str(reason))
    except TimeoutError:
        result.update(status='timeout', error='Quá thời gian chờ')
    except Unavailable as reason:
        result.update(status='error', error=str(reason))
    except Exception:
        logger.exception('Engine %s failed', engine.name)
        result.update(status='error', error='Engine gặp lỗi khi đọc file này')
    result['duration_ms'] = round((time.perf_counter() - clock) * 1000)
    return result


def run(sample):
    return [_run_one(engine, sample) for engine in ENGINES]


def coverage(results):
    """partial khi có engine đáng lẽ phải chạy nhưng không chạy được. Engine bị tắt không tính."""
    failed = [r['label'] for r in results if r['status'] in ('error', 'timeout')]
    return {'status': 'partial' if failed else 'complete', 'failed': failed,
            'ran': sum(r['status'] == 'ok' for r in results)}


def to_threats(results):
    """Đổi bằng chứng sang dạng danh sách dấu hiệu mà giao diện, PDF và phần chấm điểm đang dùng."""
    return [{
        'type': r['label'], 'engine': r['engine'], 'rule': e['id'], 'group': e['group'], 'pattern': e['detail'],
        'description': e['title'], 'severity': e['severity'], 'line': e['line'], 'occurrences': e['count'],
        'attack': e['attack'], 'limitation': e['limitation'],
    } for r in results for e in r['evidence']]


def status():
    rows = []
    for engine in ENGINES:
        try:
            info = engine.info()
        except Exception:
            logger.exception('Status of engine %s failed', engine.name)
            info = {'state': 'down', 'version': None, 'data_version': None, 'note': 'Không đọc được tình trạng'}
        rows.append({'name': engine.name, 'label': engine.label, 'external': engine.external, **info})
    return rows
