"""Analysis worker: lấy job trong hàng đợi và phân tích tĩnh. Chạy: python worker.py

Mỗi tiến trình xử lý một file một lúc. Cần nhanh hơn thì chạy thêm worker.
"""
import logging
import os
import signal
import socket
import sys
import threading
import time

import analysis
import jobs
import shared
from config import PRODUCTION

logger = logging.getLogger('worker')

JOB_TIMEOUT = 300  # giây, quá mức này coi như engine bị treo
POLL = 1
ALIVE_FILE = os.path.join(os.environ.get('TMPDIR') or os.environ.get('TEMP') or '/tmp', 'worker-alive')


class Worker:
    def __init__(self):
        self.name = f'{socket.gethostname()}-{os.getpid()}'
        self.started = int(time.time())
        self.stopping = threading.Event()
        self.job, self.job_since = None, 0
        self.last_loop = time.monotonic()
        self.finished = self.failed = 0

    def beat(self):
        """Báo còn sống và gia hạn job đang giữ. Engine bị treo thì tự thoát để container chạy lại từ đầu."""
        now, job = time.monotonic(), self.job
        if job and now - self.job_since > JOB_TIMEOUT:
            logger.critical('Job %s treo quá %s giây, khởi động lại worker', job['id'], JOB_TIMEOUT)
            os._exit(1)
        if job:
            jobs.extend(job)
        if job or now - self.last_loop < 30:
            with open(ALIVE_FILE, 'w') as f:
                f.write(str(time.time()))
        shared.put(f'worker:{self.name}', {
            'name': self.name, 'started': self.started, 'job': job['analysis_id'] if job else None,
            'busy_seconds': round(now - self.job_since) if job else 0,
            'finished': self.finished, 'failed': self.failed, 'seen': int(time.time())}, 45)

    def keep_beating(self):
        while True:  # vẫn gia hạn job cuối cùng sau khi nhận lệnh dừng
            time.sleep(10)
            try:
                self.beat()
            except Exception:
                logger.exception('Không gửi được nhịp')

    def step(self):
        """Xử lý nhiều nhất một job. Trả về True nếu có việc."""
        self.last_loop = time.monotonic()
        for lost in jobs.recover():
            analysis.mark_failed(lost['analysis_id'], jobs.CRASHED)
        job = jobs.claim(self.name)
        if not job:
            return False
        self.job_since, self.job = time.monotonic(), job
        try:
            logger.info('Bắt đầu lượt %s, lần thử %s', job['analysis_id'], job['attempts'] + 1)
            outcome = analysis.run_job(job)
            logger.info('Lượt %s: %s', job['analysis_id'], outcome)
            self.finished += outcome == 'done'
            self.failed += outcome == 'failed'
        finally:
            self.job = None
        return True

    def run(self):
        self.beat()
        threading.Thread(target=self.keep_beating, daemon=True).start()
        cleaned = 0
        while not self.stopping.is_set():
            try:
                if time.monotonic() - cleaned > 3600 or not cleaned:
                    cleaned = time.monotonic()
                    jobs.cleanup()
                    analysis.remove_old_samples()
                busy = self.step()
            except Exception:  # database hoặc mạng gián đoạn: chờ rồi thử lại, không thoát
                logger.exception('Vòng lặp gặp lỗi, thử lại sau 5 giây')
                self.stopping.wait(5)
                continue
            if not busy:
                self.stopping.wait(POLL)

    def stop(self, *_):
        logger.info('Nhận lệnh dừng, làm xong job hiện tại rồi thoát')
        self.stopping.set()


def healthy():
    try:
        return time.time() - os.path.getmtime(ALIVE_FILE) < 60
    except OSError:
        return False


if __name__ == '__main__':
    if sys.argv[1:] == ['health']:
        sys.exit(not healthy())
    logging.basicConfig(level=logging.INFO, format='%(asctime)s %(name)s %(levelname)s %(message)s', stream=sys.stdout)
    worker = Worker()
    signal.signal(signal.SIGTERM, worker.stop)
    signal.signal(signal.SIGINT, worker.stop)
    logger.info('Worker %s sẵn sàng, production=%s', worker.name, PRODUCTION)
    worker.run()
