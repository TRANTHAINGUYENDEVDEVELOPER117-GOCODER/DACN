"""Cấu hình web server trong container."""
import os

bind = '0.0.0.0:8000'
workers = int(os.environ.get('WEB_WORKERS') or 2)
threads = 4
timeout = 60
graceful_timeout = 25
preload_app = True  # nạp mã một lần rồi tách tiến trình, đỡ tốn RAM và không tạo bảng hai lần
max_requests, max_requests_jitter = 2000, 200
worker_tmp_dir = '/dev/shm'
accesslog = None  # Nginx đã ghi
