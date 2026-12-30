"""Dữ liệu ngắn hạn dùng chung giữa các tiến trình: bộ đếm, nhịp của worker, số liệu độ trễ.

Có REDIS_URL thì lưu trong Valkey, không có thì lưu trong bộ nhớ tiến trình. Không có gì ở đây là dữ liệu
gốc: Valkey mất thì hàng đợi (nằm trong database) vẫn nguyên và website vẫn chạy.
"""
import json
import logging
import threading
import time

from config import REDIS_URL, read_secret

logger = logging.getLogger(__name__)

RETRY_AFTER = 5  # giây không thử lại khi Valkey vừa lỗi, để website không bị chậm theo
_client = None
_down_until = 0
_local, _lock = {}, threading.Lock()  # khóa -> (hết hạn, giá trị)

if REDIS_URL:
    import redis
    # Kết nối chỉ mở khi dùng lần đầu, nên an toàn khi gunicorn tách tiến trình
    _client = redis.Redis.from_url(REDIS_URL, password=read_secret('VALKEY_PASSWORD') or None, decode_responses=True,
                                   socket_timeout=1, socket_connect_timeout=1)


def call(action):
    """Chạy action(client). Trả về None khi không có Valkey hoặc Valkey đang lỗi."""
    global _down_until
    if not _client or time.monotonic() < _down_until:
        return None
    try:
        return action(_client)
    except redis.RedisError as error:
        _down_until = time.monotonic() + RETRY_AFTER
        logger.warning('Valkey không trả lời: %s', type(error).__name__)
        return None


def state():
    """off: không cấu hình, ready, down."""
    if not _client:
        return 'off'
    return 'ready' if call(lambda c: c.ping()) else 'down'


def put(key, value, seconds):
    """Lưu một giá trị JSON, tự hết hạn."""
    text = json.dumps(value)
    if _client:
        call(lambda c: c.set(key, text, ex=seconds))
        return
    with _lock:
        _local[key] = (time.monotonic() + seconds, text)


def get_all(prefix):
    """Mọi giá trị còn hạn có khóa bắt đầu bằng prefix."""
    if _client:
        def read(c):
            keys = sorted(c.scan_iter(prefix + '*', count=500))
            return [v for v in c.mget(keys) if v] if keys else []
        return [json.loads(v) for v in call(read) or []]
    now = time.monotonic()
    with _lock:
        for key in [k for k, (until, _) in _local.items() if until <= now]:
            del _local[key]
        return [json.loads(v) for k, (_, v) in sorted(_local.items()) if k.startswith(prefix)]


def get(key):
    return next(iter(get_all(key)), None)


# ----- Độ trễ API: mỗi phút một nhóm, đếm theo khoảng -----
BOUNDS = (10, 25, 50, 100, 250, 500, 1000, 2500, 5000, 10000)  # mili giây
KEEP_MINUTES = 60
_latency = {}


def record_request(milliseconds, failed):
    minute = int(time.time() // 60)
    bucket = next((str(b) for b in BOUNDS if milliseconds <= b), 'more')
    fields = ['count', bucket] + (['failed'] if failed else [])

    def write(c):
        pipe = c.pipeline(transaction=False)
        for field in fields:
            pipe.hincrby(f'latency:{minute}', field, 1)
        pipe.expire(f'latency:{minute}', (KEEP_MINUTES + 5) * 60)
        pipe.execute()

    if _client:
        call(write)
        return
    with _lock:
        for old in [m for m in _latency if m < minute - KEEP_MINUTES]:
            del _latency[old]
        group = _latency.setdefault(minute, {})
        for field in fields:
            group[field] = group.get(field, 0) + 1


def percentile(group, share):
    """Cận trên của khoảng chứa phân vị, tính bằng mili giây. None khi chưa có yêu cầu nào."""
    total = group.get('count', 0)
    if not total:
        return None
    seen = 0
    for bound in BOUNDS:
        seen += group.get(str(bound), 0)
        if seen >= total * share:
            return bound
    return BOUNDS[-1]


def latency():
    """Số liệu từng phút trong 60 phút gần nhất, cũ trước mới sau."""
    now = int(time.time() // 60)
    minutes = list(range(now - KEEP_MINUTES + 1, now + 1))

    def read(c):
        pipe = c.pipeline(transaction=False)
        for minute in minutes:
            pipe.hgetall(f'latency:{minute}')
        return pipe.execute()

    if _client:
        groups = [{k: int(v) for k, v in g.items()} for g in call(read) or [{}] * len(minutes)]
    else:
        with _lock:
            groups = [dict(_latency.get(m, {})) for m in minutes]
    recent = {}
    for group in groups[-15:]:
        for field, value in group.items():
            recent[field] = recent.get(field, 0) + value
    return {
        'minutes': [{'at': m * 60, 'count': g.get('count', 0), 'failed': g.get('failed', 0), 'p95': percentile(g, 0.95)}
                    for m, g in zip(minutes, groups)],
        'recent': {'count': recent.get('count', 0), 'failed': recent.get('failed', 0),
                   'p50': percentile(recent, 0.5), 'p95': percentile(recent, 0.95)},
    }
