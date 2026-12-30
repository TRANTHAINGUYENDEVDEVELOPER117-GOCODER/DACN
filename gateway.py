"""Cửa ra Internet duy nhất của phần phân tích. Chạy: python gateway.py

Hai việc: gửi email trong bảng outbound_emails, và tra cứu mã băm hoặc chỉ dấu hộ worker.
Không đọc file người dùng tải lên. Worker chỉ hỏi được những gì outbound.acceptable cho phép, không chọn được địa chỉ đích.
"""
import json
import logging
import os
import signal
import sys
import threading
import time
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer

import dbapi
import outbound
import outbox
from email_alerter import EmailAlerter
from virustotal_api import VirusTotalAPI

logger = logging.getLogger('gateway')

PORT = 8080
POLL = 2
STUCK = 300  # giây không thấy vòng gửi email chạy thì báo không khỏe
REPORT_DIR = 'reports'

virustotal = VirusTotalAPI()
last_loop = time.monotonic()


def lookup(service, value):
    """Trả về (trạng thái, nội dung)."""
    if not outbound.switches()[outbound.SERVICES[service]]:
        return 'skipped', 'Chưa bật tra cứu này'
    try:
        return 'ok', virustotal.check_file_hash(value) if service == 'virustotal' else outbound.abuse_ch(service, value)
    except outbound.Skipped as reason:
        return 'skipped', str(reason)
    except TimeoutError:
        return 'timeout', ''
    except outbound.Unavailable as reason:
        return 'error', str(reason)


class Handler(BaseHTTPRequestHandler):
    timeout = 10  # giây chờ đọc yêu cầu

    def reply(self, code, content):
        body = json.dumps(content).encode()
        self.send_response(code)
        self.send_header('Content-Type', 'application/json')
        self.send_header('Content-Length', str(len(body)))
        self.end_headers()
        self.wfile.write(body)

    def do_GET(self):
        if self.path != '/status':
            return self.reply(404, {})
        alive = time.monotonic() - last_loop < STUCK
        self.reply(200 if alive else 503, {'enabled': outbound.switches()})

    def do_POST(self):
        if self.path != '/lookup':
            return self.reply(404, {})
        try:
            size = int(self.headers.get('Content-Length', ''))
            if not 0 < size <= 10000:
                raise ValueError
            asked = json.loads(self.rfile.read(size))
            service, value = asked['service'], asked['value']
            valid = isinstance(service, str) and service in outbound.SERVICES and outbound.acceptable(service, value)
        except (ValueError, KeyError, TypeError):
            valid = False
        if not valid:
            return self.reply(400, {'status': 'error', 'content': 'Yêu cầu tra cứu không hợp lệ'})
        status, content = lookup(service, value)
        self.reply(200, {'status': status, 'content': content})

    def log_message(self, *_):
        pass  # không ghi mã băm, URL của khách hàng vào nhật ký


def deliver(mail, mailer):
    """Gửi một email. Trả về sent, skipped hoặc retry."""
    if mailer.demo_mode:
        return 'skipped'  # bật SMTP sau này cũng không gửi dồn email cũ
    connection = dbapi.connect()
    try:
        row = connection.execute("""SELECT l.file_name, l.analysis_result, u.email FROM analysis_logs l
            JOIN users u ON u.id = l.user_id WHERE l.id = ?""", (mail['analysis_id'],)).fetchone()
    finally:
        connection.close()
    if not row or not row['email']:
        return 'skipped'
    result = json.loads(row['analysis_result'])
    if mail['kind'] == 'alert':
        sent = mailer.send_threat_alert([row['email']], result, row['file_name'], result['threat_level'])
    else:
        name = os.path.basename((result.get('pdf_report') or {}).get('filename') or '')
        sent = mailer.send_report_email(row['email'], result, row['file_name'], os.path.join(REPORT_DIR, name) if name else None)
    return 'sent' if sent else 'retry'


def send_next(mailer):
    """Xử lý nhiều nhất một email. True nếu có việc."""
    mail = outbox.claim()
    if not mail:
        return False
    try:
        outcome = deliver(mail, mailer)
    except Exception:
        logger.exception('Không gửi được email của lượt %s', mail['analysis_id'])
        outcome = 'retry'
    logger.info('Email %s của lượt %s, lần %s: %s', mail['kind'], mail['analysis_id'], mail['attempts'], outcome)
    if outcome == 'retry':
        outbox.retry(mail)
    else:
        outbox.close(mail, outcome)
    return True


def main():
    global last_loop
    stopping = threading.Event()
    for name in (signal.SIGTERM, signal.SIGINT):
        signal.signal(name, lambda *_: stopping.set())
    threading.Thread(target=ThreadingHTTPServer(('', PORT), Handler).serve_forever, daemon=True).start()
    mailer, cleaned, ready = EmailAlerter.from_environment(), None, False
    logger.info('Gateway sẵn sàng, email %s, tra cứu %s', 'tắt' if mailer.demo_mode else 'bật', outbound.switches())
    while not stopping.is_set():
        last_loop = time.monotonic()
        try:
            if not ready:
                outbox.create_table()
                ready = True
            if cleaned is None or last_loop - cleaned > 3600:
                outbox.cleanup()
                cleaned = last_loop
            busy = send_next(mailer)
        except Exception:  # database gián đoạn: chờ rồi thử lại
            logger.exception('Vòng gửi email gặp lỗi, thử lại sau 5 giây')
            stopping.wait(5)
            continue
        if not busy:
            stopping.wait(POLL)


if __name__ == '__main__':
    logging.basicConfig(level=logging.INFO, format='%(asctime)s %(name)s %(levelname)s %(message)s', stream=sys.stdout)
    main()
