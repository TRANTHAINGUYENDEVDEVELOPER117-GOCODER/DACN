"""Giám sát và phục hồi. Chạy: python monitor.py

Docker tự chạy lại container bị thoát, nhưng không làm gì khi container còn chạy mà đã hỏng (unhealthy).
Phần này khởi động lại những container đó, tối đa MAX_RECOVERIES lần mỗi giờ, rồi dừng và báo quản trị viên.
Quyền với Docker đi qua docker-proxy: chỉ xem danh sách và khởi động lại container.
"""
import json
import logging
import os
import sys
import time
from datetime import datetime, timezone

import requests

import jobs
import monitoring
import outbox
import shared
from config import PUBLIC_URL
from email_alerter import EmailAlerter
from engines.clamav import ClamAV

logger = logging.getLogger('monitor')

INTERVAL = 15  # giây
MAX_RECOVERIES = 3
WINDOW = 3600
UNHEALTHY_ROUNDS = 2
RESTART_LOOP = 3  # số lần container tự thoát trong 10 phút thì cảnh báo
DISK_LIMIT, MEMORY_LIMIT = 85, 92  # phần trăm
BACKUP_MAX_AGE = 26 * 3600
QUEUE_MAX_AGE = 25 * 60  # dài hơn thời gian một job được phép chờ ClamAV

DOCKER = (os.environ.get('DOCKER_PROXY_URL') or 'http://docker-proxy:2375').rstrip('/')
PROJECT = os.environ.get('COMPOSE_PROJECT') or 'banksecure-prod'
STATE_FILE = os.environ.get('MONITOR_STATE') or 'monitor-state.json'
BACKUP_MARK = os.path.join(os.environ.get('BACKUP_DIR') or '/backups', 'last_success')
ALIVE_FILE = os.path.join(os.environ.get('TMPDIR') or os.environ.get('TEMP') or '/tmp', 'monitor-alive')
OWN = ('monitor', 'docker-proxy')  # khởi động lại hai phần này thì monitor tự cắt đường của mình


class Recovery:
    """Quyết định khi nào khởi động lại, tách riêng để kiểm thử được. Lưu ra file để không quên khi chạy lại."""

    def __init__(self, path=STATE_FILE):
        self.path, self.bad = path, {}
        try:
            with open(path, encoding='utf-8') as f:
                self.history = json.load(f)
        except (OSError, ValueError):
            self.history = {}

    def recent(self, service, now):
        return [t for t in self.history.get(service, []) if now - t < WINDOW]

    def decide(self, service, health, now):
        """Trả về restart, wait, limit hoặc None (không có gì phải làm)."""
        if health != 'unhealthy':
            self.bad.pop(service, None)
            return None
        self.bad[service] = self.bad.get(service, 0) + 1
        if self.bad[service] < UNHEALTHY_ROUNDS:
            return 'wait'
        recent = self.recent(service, now)
        if len(recent) >= MAX_RECOVERIES:
            return 'limit'
        if recent and now - recent[-1] < 60 * 2 ** len(recent):  # 2 rồi 4 phút
            return 'wait'
        return 'restart'

    def record(self, service, now):
        self.history[service] = self.recent(service, now) + [now]
        self.bad.pop(service, None)
        try:
            with open(self.path, 'w', encoding='utf-8') as f:
                json.dump(self.history, f)
        except OSError:
            logger.exception('Không lưu được lịch sử phục hồi')


class Docker:
    @staticmethod
    def services():
        filters = json.dumps({'label': [f'com.docker.compose.project={PROJECT}', 'com.docker.compose.oneoff=False']})
        reply = requests.get(f'{DOCKER}/containers/json', params={'all': 1, 'filters': filters}, timeout=10)
        reply.raise_for_status()
        rows = []
        for item in reply.json():
            detail = requests.get(f"{DOCKER}/containers/{item['Id']}/json", timeout=10).json()
            state = detail['State']
            rows.append({
                'id': item['Id'], 'service': item['Labels']['com.docker.compose.service'],
                'number': item['Labels'].get('com.docker.compose.container-number', '1'), 'state': state['Status'],
                'health': (state.get('Health') or {}).get('Status', 'none'), 'restarts': detail['RestartCount'],
                'started_at': state['StartedAt'][:19]})
        return sorted(rows, key=lambda r: (r['service'], r['number']))

    @staticmethod
    def restart(container_id):
        requests.post(f'{DOCKER}/containers/{container_id}/restart', params={'t': 20}, timeout=60).raise_for_status()


class Monitor:
    def __init__(self, docker=Docker, recovery=None, mailer=None):
        self.docker, self.recovery = docker, recovery or Recovery()
        self.mailer = mailer or EmailAlerter.from_environment()
        self.recipients = [a.strip() for a in os.environ.get('ALERT_EMAIL', '').split(',') if a.strip()]
        self.active = {}  # khóa -> cảnh báo đang mở
        self.unsaved = []  # sự kiện chưa ghi được vì database đang lỗi
        self.exits = {}  # container -> [(lúc, số lần Docker đã chạy lại)]
        self.clamav = ClamAV()

    # ----- Cảnh báo -----
    def event(self, level, service, message):
        logger.log(logging.INFO if level == 'info' else logging.WARNING, '%s: %s', service, message)
        self.unsaved = (self.unsaved + [(level, service, message)])[-200:]
        while self.unsaved:
            try:
                monitoring.add_event(*self.unsaved[0])
            except Exception as error:
                logger.warning('Chưa ghi được sự kiện: %s', type(error).__name__)
                return
            self.unsaved.pop(0)

    def mail(self, subject, message):
        if self.mailer.demo_mode or not self.recipients:
            return
        self.mailer._send_email(self.recipients, f'[BankSecure] {subject}', f'{message}\n\n{PUBLIC_URL}/admin/monitoring')

    def update(self, found):
        """found: khóa -> (mức, dịch vụ, nội dung). Chỉ báo khi một vấn đề mới xuất hiện hoặc vừa hết."""
        for key, alert in found.items():
            if key not in self.active:
                self.event(*alert)
                self.mail(f'Cảnh báo: {alert[1]}', alert[2])
        for key in [k for k in self.active if k not in found]:
            _, service, message = self.active[key]
            self.event('info', service, f'Đã hết: {message}')
            self.mail(f'Đã hết: {service}', message)
        self.active = found

    # ----- Kiểm tra -----
    def check_services(self, rows, now):
        found = {}
        for row in rows:
            name = row['service'] if row['number'] == '1' else f"{row['service']}-{row['number']}"
            row['recoveries'] = len(self.recovery.recent(name, now))
            if row['state'] == 'exited' or row['state'] == 'dead':
                found[f'exited:{name}'] = ('critical', name, 'Dịch vụ đã dừng')
                continue
            exits = self.exits.setdefault(row['id'], [])
            exits.append((now, row['restarts']))
            while now - exits[0][0] > 600:
                exits.pop(0)
            if row['restarts'] - exits[0][1] >= RESTART_LOOP:
                found[f'loop:{name}'] = ('critical', name, 'Dịch vụ liên tục tự thoát, Docker đang chạy lại nhiều lần')
            if name in OWN:
                continue
            action = self.recovery.decide(name, row['health'], now)
            if action == 'limit':
                found[f'limit:{name}'] = (
                    'critical', name, f'Đã khởi động lại {MAX_RECOVERIES} lần trong một giờ mà vẫn hỏng. Cần quản trị viên kiểm tra')
            elif action == 'restart':
                self.recovery.record(name, now)
                row['recoveries'] += 1
                self.event('warning', name, f"Không khỏe, tự khởi động lại lần {row['recoveries']}/{MAX_RECOVERIES}")
                try:
                    self.docker.restart(row['id'])
                except requests.RequestException:
                    logger.exception('Khởi động lại %s thất bại', name)
                    self.event('critical', name, 'Khởi động lại không thành công')
        self.exits = {row['id']: self.exits[row['id']] for row in rows if row['id'] in self.exits}
        return found

    def check_rest(self, now):
        found, host = {}, monitoring.host()
        disk = host['disk_used'] / host['disk_total'] * 100
        memory = host['memory_used'] / host['memory_total'] * 100
        if disk > DISK_LIMIT:
            found['disk'] = ('critical', 'Máy chủ', f'Ổ đĩa đã dùng quá {DISK_LIMIT}%')
        if memory > MEMORY_LIMIT:
            found['memory'] = ('warning', 'Máy chủ', f'RAM đã dùng quá {MEMORY_LIMIT}%')

        backup = last_backup()
        if backup is None or now - backup > BACKUP_MAX_AGE:
            if now - self.started > 3600 or backup is not None:  # máy mới cài chưa có bản nào
                found['backup'] = ('warning', 'backup', 'Chưa có bản sao lưu thành công trong 26 giờ qua')

        if self.clamav.info().get('stale'):
            found['signatures'] = ('warning', 'freshclam', 'Chữ ký ClamAV đã quá 3 ngày chưa cập nhật')
        try:
            queue, emails = jobs.summary(), outbox.summary()
        except Exception:  # container postgres đã được theo dõi riêng
            return found
        if emails['failed_24h']:
            found['emails'] = ('warning', 'gateway', 'Có email báo cáo không gửi được trong 24 giờ qua')
        if queue['oldest']:
            created = datetime.strptime(queue['oldest'], '%Y-%m-%d %H:%M:%S').replace(tzinfo=timezone.utc)
            if now - created.timestamp() > QUEUE_MAX_AGE:
                found['queue'] = ('critical', 'worker', 'Có file chờ phân tích quá 25 phút')
        return found

    def round(self):
        now = time.time()
        try:
            rows = self.docker.services()
            found = self.check_services(rows, now)
        except requests.RequestException:
            rows, found = [], {'docker': ('critical', 'docker-proxy', 'Không đọc được trạng thái container')}
        found.update(self.check_rest(now))
        self.update(found)
        shared.put('monitor:status', {
            'services': [{k: v for k, v in row.items() if k != 'id'} for row in rows],
            'alerts': [{'level': a[0], 'service': a[1], 'message': a[2]} for a in self.active.values()],
            'max_recoveries': MAX_RECOVERIES, 'last_backup': last_backup(), 'seen': int(now),
            'email': not self.mailer.demo_mode and bool(self.recipients)}, 90)

    started = 0

    def run(self):
        self.started = time.time()
        self.event('info', 'monitor', 'Bắt đầu giám sát')
        while True:
            try:
                self.round()
            except Exception:
                logger.exception('Một lượt giám sát gặp lỗi')
            with open(ALIVE_FILE, 'w') as f:
                f.write(str(time.time()))
            time.sleep(INTERVAL)


def last_backup():
    try:
        with open(BACKUP_MARK, encoding='ascii') as f:
            return int(f.read().strip())
    except (OSError, ValueError):
        return None


if __name__ == '__main__':
    if sys.argv[1:] == ['health']:
        try:
            sys.exit(time.time() - os.path.getmtime(ALIVE_FILE) > 120)
        except OSError:
            sys.exit(1)
    logging.basicConfig(level=logging.INFO, format='%(asctime)s %(name)s %(levelname)s %(message)s', stream=sys.stdout)
    Monitor().run()
