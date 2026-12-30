"""Bảo vệ chung cho ứng dụng: giới hạn tần suất, giới hạn tải lên, chống CSRF, header và trang lỗi."""
import hashlib
import logging
import secrets
import threading
import time
from collections import deque
from urllib.parse import urlsplit

from flask import abort, g, jsonify, request
from werkzeug.exceptions import HTTPException

import shared

logger = logging.getLogger(__name__)

MAX_FILE_SIZE = 10 * 1024 * 1024
FORM_OVERHEAD = 64 * 1024  # phần biểu mẫu bao quanh file khi tải lên

BOOTSTRAP = 'https://cdn.jsdelivr.net/npm/bootstrap@5.3.0/dist'
CSP = '; '.join([
    "default-src 'self'",
    f"script-src 'self' 'nonce-{{nonce}}' {BOOTSTRAP}/js/bootstrap.bundle.min.js",
    f"style-src 'self' 'unsafe-inline' {BOOTSTRAP}/css/bootstrap.min.css https://fonts.googleapis.com",
    "font-src 'self' https://fonts.gstatic.com",
    "img-src 'self' data:",
    "object-src 'none'",
    "base-uri 'self'",
    "form-action 'self'",
    "frame-ancestors 'none'",
])

ERROR_MESSAGES = {
    400: 'Yêu cầu không hợp lệ',
    403: 'Yêu cầu bị từ chối',
    404: 'Không tìm thấy',
    405: 'Phương thức không được hỗ trợ',
    413: 'File vượt quá 10 MB',
    415: 'Yêu cầu phải là JSON',
}
INTERNAL_ERROR = 'Máy chủ gặp lỗi, vui lòng thử lại'


class RateLimiter:
    """Đếm số lần trong một khoảng thời gian.

    Có name và có Valkey thì đếm chung cho mọi tiến trình. Không có, hoặc Valkey đang lỗi, thì đếm trong bộ nhớ.
    """

    def __init__(self, limit, seconds, name=None):
        self.limit, self.seconds, self.name = limit, seconds, name
        self.hits = {}
        self.lock = threading.Lock()

    def _shared_key(self, key):
        return f"limit:{self.name}:{hashlib.sha256(repr(key).encode()).hexdigest()[:32]}"

    def take(self, key):
        """Ghi nhận một lần dùng. Trả về 0 nếu còn lượt, hoặc số giây phải chờ."""
        shared_key = self._shared_key(key)

        def count(client):
            pipe = client.pipeline()
            pipe.set(shared_key, 0, ex=self.seconds, nx=True)
            pipe.incr(shared_key)
            pipe.ttl(shared_key)
            _, used, ttl = pipe.execute()
            return 0 if used <= self.limit else max(1, ttl)

        wait = shared.call(count) if self.name else None
        if wait is not None:
            return wait
        now = time.monotonic()
        with self.lock:
            if len(self.hits) > 10000:
                self.hits = {k: v for k, v in self.hits.items() if v[-1] > now - self.seconds}
            times = self.hits.setdefault(key, deque())
            while times and times[0] <= now - self.seconds:
                times.popleft()
            if len(times) >= self.limit:
                return int(times[0] + self.seconds - now) + 1
            times.append(now)
            return 0

    def refund(self, key):
        """Trả lại một lượt vừa lấy."""
        if self.name:
            shared.call(lambda c: c.decr(self._shared_key(key)) if c.exists(self._shared_key(key)) else None)
        with self.lock:
            if self.hits.get(key):
                self.hits[key].pop()
                if not self.hits[key]:
                    del self.hits[key]

    def reset(self, key):
        if self.name:
            shared.call(lambda c: c.delete(self._shared_key(key)))
        with self.lock:
            self.hits.pop(key, None)


# Khóa theo cặp tài khoản và IP, để người lạ không khóa được tài khoản của người khác
login_by_account = RateLimiter(5, 5 * 60, 'login-account')
# Chặn một máy thử nhiều tài khoản. Để rộng hơn vì cả lớp có thể dùng chung một IP
login_by_ip = RateLimiter(30, 5 * 60, 'login-ip')
password_checks = RateLimiter(5, 5 * 60, 'password')
emails = RateLimiter(10, 60 * 60, 'email')


def too_many(wait):
    minutes = -(-wait // 60)
    message = f'Bạn đã thử quá nhiều lần. Vui lòng đợi {minutes} phút'
    response = jsonify({'success': False, 'error': message, 'message': message})
    response.status_code = 429
    response.headers['Retry-After'] = str(wait)
    return response


def server_error(error):
    """Dùng trong khối except: ghi chi tiết vào nhật ký, chỉ trả câu chung cho người dùng."""
    if isinstance(error, HTTPException):
        raise error
    logger.exception('Lỗi khi xử lý %s %s', request.method, request.path)
    return jsonify({'success': False, 'error': INTERNAL_ERROR, 'message': INTERNAL_ERROR}), 500


def is_cross_site():
    """Yêu cầu thay đổi dữ liệu do trang web khác gửi tới.

    Trình duyệt tự gắn hai header này và trang web không sửa được chúng. Công cụ dòng lệnh không gửi,
    nhưng cũng không mang theo cookie của nạn nhân nên không thể bị lợi dụng cho CSRF.
    """
    site = request.headers.get('Sec-Fetch-Site')
    if site:
        return site not in ('same-origin', 'none')
    origin = request.headers.get('Origin')
    return bool(origin) and urlsplit(origin).netloc != request.host


def init_security(app):
    app.config['MAX_CONTENT_LENGTH'] = MAX_FILE_SIZE + FORM_OVERHEAD

    @app.before_request
    def protect():
        if request.method not in ('GET', 'HEAD', 'OPTIONS') and is_cross_site():
            logger.warning('Chặn yêu cầu từ trang khác: %s %s, Origin %s',
                           request.method, request.path, request.headers.get('Origin'))
            abort(403)
        if (request.content_length or 0) > app.config['MAX_CONTENT_LENGTH']:
            abort(413)

    @app.context_processor
    def csp_nonce():
        g.csp_nonce = g.get('csp_nonce') or secrets.token_urlsafe(16)
        return {'csp_nonce': g.csp_nonce}

    @app.after_request
    def security_headers(response):
        nonce = g.get('csp_nonce') or secrets.token_urlsafe(16)
        response.headers['Content-Security-Policy'] = CSP.format(nonce=nonce)
        response.headers['X-Content-Type-Options'] = 'nosniff'
        response.headers['X-Frame-Options'] = 'DENY'
        response.headers['Referrer-Policy'] = 'same-origin'
        return response

    @app.errorhandler(HTTPException)
    def http_error(error):
        if not request.path.startswith(('/api/', '/delete_user/')):
            return error
        message = ERROR_MESSAGES.get(error.code, INTERNAL_ERROR)
        response = jsonify({'success': False, 'error': message, 'message': message})
        response.status_code = error.code
        return response
