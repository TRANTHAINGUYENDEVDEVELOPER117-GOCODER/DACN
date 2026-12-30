"""Hàng đợi, worker, phục hồi dịch vụ và cấu hình production."""
import io
import json
import os
import re
import subprocess
import sys
import threading
import time

import pytest
import requests

import analysis
import dbapi
import gateway
import jobs
import monitor
import monitoring
import outbound
import outbox
import shared
import worker
from test_core import CLEAN, MALWARE, ROOT, admin, analyst, login, register, server, upload, user_id, viewer  # noqa: F401


@pytest.fixture(autouse=True)
def queue(monkeypatch):
    """Chế độ hàng đợi với ClamAV sẵn sàng, hàng đợi trống."""
    monkeypatch.setattr(server, 'QUEUE_MODE', True)
    monkeypatch.setattr(monitoring, 'QUEUE_MODE', True)
    monkeypatch.setattr(analysis, 'clamav_ready', lambda: True)
    jobs._run('DELETE FROM analysis_jobs')


def send(client, content=CLEAN, name='mau.txt'):
    response = client.post('/api/create-order', data={'file': (io.BytesIO(content), name)})
    assert response.status_code == 202, response.get_data(as_text=True)
    return response.get_json()['analysis_id']


def status(client, analysis_id):
    return client.get(f'/api/analysis/status/{analysis_id}').get_json()


def result(analysis_id):
    return json.loads(analysis.db.get_analysis(analysis_id)['analysis_result'])


def hurry():
    """Bỏ thời gian chờ giữa hai lần thử."""
    jobs._run("UPDATE analysis_jobs SET run_after = ? WHERE status = 'queued'", (dbapi.utc(seconds=1),))


def expire():
    jobs._run("UPDATE analysis_jobs SET lease_until = ? WHERE status = 'running'", (dbapi.utc(seconds=5),))


def broken(*_args, **_kwargs):
    raise RuntimeError('hỏng')


# ----- Hàng đợi -----
def test_upload_waits_for_worker(viewer):
    analysis_id = send(viewer)
    assert status(viewer, analysis_id)['status'] == 'queued'
    assert result(analysis_id) == {'status': 'queued', 'paypal_order': {'order_id': None, 'status': 'SKIPPED'}}
    assert worker.Worker().step()
    assert status(viewer, analysis_id)['status'] == 'completed'
    done = result(analysis_id)
    assert done['threat_level'] == 0 and done['pdf_report']['generated']
    assert os.path.exists(server.sample_path(analysis_id))
    assert not worker.Worker().step()


def test_worker_quarantines_malware(viewer):
    analysis_id = send(viewer, MALWARE, 'virus.txt')
    worker.Worker().step()
    quarantine = result(analysis_id)['quarantine']
    assert quarantine['auto_quarantined'] and quarantine['original_filename'] == 'virus.txt'
    assert not os.path.exists(server.sample_path(analysis_id))


def test_oldest_job_goes_first(viewer):
    ids = [send(viewer) for _ in range(3)]
    assert status(viewer, ids[2])['ahead'] == 2
    assert [jobs.claim('w')['analysis_id'] for _ in ids] == ids


def test_two_workers_never_share_a_job(viewer):
    ids = {send(viewer) for _ in range(6)}
    taken, errors = [], []

    def take(name):
        try:
            for _ in range(3):
                job = jobs.claim(name)
                if job:
                    taken.append(job['analysis_id'])
        except Exception as error:
            errors.append(error)

    threads = [threading.Thread(target=take, args=(f'w{i}',)) for i in range(4)]
    [t.start() for t in threads]
    [t.join() for t in threads]
    assert not errors and sorted(taken) == sorted(ids)


def test_status_is_private(viewer, admin):
    register(admin, 'hangxom')
    analysis_id = send(viewer)
    assert login('hangxom', 'matkhau1').get(f'/api/analysis/status/{analysis_id}').status_code == 404
    assert admin.get(f'/api/analysis/status/{analysis_id}').status_code == 200
    assert server.app.test_client().get(f'/api/analysis/status/{analysis_id}').status_code == 401


def test_queue_is_limited(viewer, monkeypatch):
    monkeypatch.setattr(jobs, 'PENDING_PER_USER', 1)
    send(viewer)
    form = lambda: {'file': (io.BytesIO(CLEAN), 'mau.txt')}
    assert viewer.post('/api/create-order', data=form()).status_code == 429
    monkeypatch.setattr(jobs, 'PENDING_TOTAL', 1)
    monkeypatch.setattr(jobs, 'PENDING_PER_USER', 9)
    assert viewer.post('/api/create-order', data=form()).status_code == 503


# ----- ClamAV chưa sẵn sàng -----
def test_job_waits_for_clamav(viewer, monkeypatch):
    analysis_id = send(viewer)
    monkeypatch.setattr(analysis, 'clamav_ready', lambda: False)
    worker.Worker().step()
    now = status(viewer, analysis_id)
    assert now['status'] == 'queued' and now['note'] == jobs.WAITING_CLAMAV and now['attempts'] == 0
    assert 'threat_level' not in result(analysis_id)
    assert not worker.Worker().step()  # chưa đến giờ thử lại
    monkeypatch.setattr(analysis, 'clamav_ready', lambda: True)
    hurry()
    worker.Worker().step()
    assert status(viewer, analysis_id)['status'] == 'completed'


def test_waiting_for_clamav_is_limited(viewer, monkeypatch):
    monkeypatch.setenv('CLAMAV_PORT', '1')
    monkeypatch.setattr(analysis, 'clamav_ready', lambda: False)
    monkeypatch.setattr(jobs, 'MAX_WAITS', 2)
    analysis_id = send(viewer)
    for _ in range(2):
        worker.Worker().step()
        assert status(viewer, analysis_id)['status'] == 'queued'
        hurry()
    worker.Worker().step()
    done = result(analysis_id)
    assert done['status'] == 'completed'
    assert done['coverage']['status'] == 'partial' and 'ClamAV' in done['coverage']['failed']  # nói rõ là thiếu


def test_clamav_dies_during_scan(viewer, monkeypatch):
    monkeypatch.setenv('CLAMAV_PORT', '1')
    ready = iter([True, False])
    monkeypatch.setattr(analysis, 'clamav_ready', lambda: next(ready))
    analysis_id = send(viewer)
    worker.Worker().step()
    assert status(viewer, analysis_id)['status'] == 'queued' and 'threat_level' not in result(analysis_id)


# ----- Worker hỏng -----
def test_crashed_worker_gives_job_back(viewer):
    analysis_id = send(viewer)
    dead = jobs.claim('da-chet')
    assert not jobs.recover() and status(viewer, analysis_id)['status'] == 'processing'  # còn hạn thì không ai giành
    expire()
    jobs.recover()
    assert status(viewer, analysis_id)['status'] == 'queued'
    assert not jobs.extend(dead) and not jobs.finish(dead)  # worker cũ tỉnh lại không ghi đè được
    hurry()
    worker.Worker().step()
    assert status(viewer, analysis_id)['status'] == 'completed'


def test_file_that_always_crashes_is_given_up(viewer, admin):
    analysis_id = send(viewer)
    alive = worker.Worker()
    for _ in range(jobs.MAX_ATTEMPTS):
        hurry()
        assert jobs.claim('da-chet')
        expire()
        alive.step()
    assert status(viewer, analysis_id)['status'] == 'failed'
    assert result(analysis_id)['status'] == 'failed' and result(analysis_id)['error'] == jobs.CRASHED
    assert jobs.summary()['failures'][0]['analysis_id'] == analysis_id


def test_error_is_retried_then_failed(viewer, monkeypatch):
    monkeypatch.setattr(analysis.FileAnalyzer, 'analyze_file', broken)
    analysis_id = send(viewer)
    for attempt in range(jobs.MAX_ATTEMPTS):
        assert status(viewer, analysis_id)['status'] == 'queued'
        hurry()
        worker.Worker().step()
    assert status(viewer, analysis_id)['status'] == 'failed'
    assert 'hỏng' not in result(analysis_id)['error']  # không lộ lỗi nội bộ


def test_resume_does_not_repeat_finished_steps(viewer, monkeypatch):
    analysis_id = send(viewer, MALWARE, 'virus.txt')
    keep = analysis.quarantine_manager.auto_quarantine_if_dangerous
    monkeypatch.setattr(analysis.os, 'remove', broken)  # chết sau khi cách ly, trước khi xong job
    worker.Worker().step()
    first = result(analysis_id)
    assert first['quarantine']['auto_quarantined'] and first['status'] == 'processing'
    monkeypatch.undo()
    monkeypatch.setattr(analysis, 'clamav_ready', lambda: True)
    monkeypatch.setattr(analysis.quarantine_manager, 'auto_quarantine_if_dangerous', broken)
    monkeypatch.setattr(analysis.FileAnalyzer, 'analyze_file', broken)
    hurry()
    worker.Worker().step()
    second = result(analysis_id)
    assert second['status'] == 'completed' and keep
    assert second['quarantine'] == first['quarantine'] and second['pdf_report'] == first['pdf_report']


def test_missing_sample_is_reported(viewer):
    analysis_id = send(viewer)
    os.remove(server.sample_path(analysis_id))
    worker.Worker().step()
    assert status(viewer, analysis_id) == {
        'success': True, 'status': 'failed', 'note': analysis.NO_SAMPLE, 'attempts': 0, 'ahead': 0}


def test_admin_can_run_failed_job_again(viewer, admin, monkeypatch):
    analysis_id = send(viewer)
    job = jobs.claim('w')
    jobs.fail(job, analysis.BROKEN)
    analysis.mark_failed(analysis_id, analysis.BROKEN)
    url = f"/api/admin/jobs/{job['id']}/retry"
    assert viewer.post(url).status_code == 403
    assert admin.post(url).get_json()['success']
    assert admin.post(url).status_code == 404  # không còn là lượt lỗi
    worker.Worker().step()
    assert result(analysis_id)['status'] == 'completed' and 'error' not in result(analysis_id)


def test_worker_survives_database_outage(monkeypatch):
    w, calls = worker.Worker(), []

    def step():
        calls.append(1)
        if len(calls) == 1:
            raise dbapi.sqlite3.OperationalError('mất kết nối')
        w.stopping.set()

    monkeypatch.setattr(w, 'step', step)
    monkeypatch.setattr(w.stopping, 'wait', lambda seconds: None)
    monkeypatch.setattr(threading.Thread, 'start', lambda self: None)
    w.run()
    assert len(calls) == 2


def test_stuck_worker_exits(viewer, monkeypatch):
    exits = []
    monkeypatch.setattr(worker.os, '_exit', lambda code: exits.append(code))
    send(viewer)
    w = worker.Worker()
    w.job, w.job_since = jobs.claim(w.name), time.monotonic()
    w.beat()
    assert not exits
    w.job_since -= worker.JOB_TIMEOUT + 1
    w.beat()
    assert exits == [1]


# ----- Tự phục hồi dịch vụ -----
class FakeDocker:
    def __init__(self, **row):
        self.row = {'id': 'a' * 64, 'service': 'clamav', 'number': '1', 'state': 'running', 'health': 'unhealthy',
                    'restarts': 0, 'started_at': '2026-12-30T00:00:00', **row}
        self.restarted = 0

    def services(self):
        return [dict(self.row)]

    def restart(self, _id):
        self.restarted += 1


class FakeMail:
    demo_mode = False

    def __init__(self):
        self.sent = []

    def _send_email(self, to, subject, content):
        self.sent.append(subject)


@pytest.fixture
def make_monitor(tmp_path, monkeypatch):
    monkeypatch.setenv('ALERT_EMAIL', 'admin@example.com')
    monkeypatch.setattr(monitor.Monitor, 'check_rest', lambda self, now: {})
    clock = [1_800_000_000.0]
    monkeypatch.setattr(monitor.time, 'time', lambda: clock[0])

    def make(docker):
        m = monitor.Monitor(docker, monitor.Recovery(str(tmp_path / 'state.json')), FakeMail())

        def pass_time(seconds):
            for _ in range(int(seconds // monitor.INTERVAL)):
                m.round()
                clock[0] += monitor.INTERVAL
        return m, pass_time
    return make


def test_recovery_is_limited_and_admin_is_told(make_monitor):
    docker = FakeDocker()
    m, pass_time = make_monitor(docker)
    m.round()
    assert docker.restarted == 0  # một lần kiểm tra hỏng chưa đủ để khởi động lại
    pass_time(1800)
    assert docker.restarted == monitor.MAX_RECOVERIES
    assert [s for s in m.mailer.sent if 'clamav' in s] == ['[BankSecure] Cảnh báo: clamav']  # báo một lần, không lặp
    messages = [e['message'] for e in monitoring.recent_events(10)]
    assert any('3/3' in text for text in messages) and any('quản trị viên' in text for text in messages)

    docker.row['health'] = 'healthy'
    pass_time(30)
    assert m.mailer.sent[-1] == '[BankSecure] Đã hết: clamav'


def test_limit_survives_monitor_restart(make_monitor):
    docker = FakeDocker()
    make_monitor(docker)[1](1200)
    assert docker.restarted == monitor.MAX_RECOVERIES
    make_monitor(docker)[1](600)
    assert docker.restarted == monitor.MAX_RECOVERIES


@pytest.mark.parametrize('row,restarts,alert', [
    ({'health': 'healthy'}, 0, False),
    ({'health': 'starting'}, 0, False),
    ({'health': 'none', 'state': 'exited'}, 0, True),  # quản trị viên có thể đã cố ý dừng, chỉ báo
    ({'service': 'docker-proxy'}, 0, False),
])
def test_when_not_to_restart(row, restarts, alert, make_monitor):
    docker = FakeDocker(**row)
    m, pass_time = make_monitor(docker)
    pass_time(300)
    assert docker.restarted == restarts and bool(m.active) == alert


def test_restart_loop_is_reported(make_monitor):
    docker = FakeDocker(health='starting')
    m, pass_time = make_monitor(docker)
    pass_time(15)
    docker.row['restarts'] = 5
    pass_time(15)
    assert any(key.startswith('loop') for key in m.active) and docker.restarted == 0


def test_monitor_without_docker_or_database(make_monitor, monkeypatch):
    class NoDocker(FakeDocker):
        def services(self):
            raise requests.ConnectionError
    m, _ = make_monitor(NoDocker())
    saved = monitoring.add_event
    monkeypatch.setattr(monitoring, 'add_event', broken)
    m.round()
    assert 'docker' in m.active and m.unsaved
    monkeypatch.setattr(monitoring, 'add_event', saved)
    m.event('info', 'monitor', 'có lại database')
    assert not m.unsaved


# ----- Gateway: email và tra cứu bên ngoài -----
class FakeMailer:
    demo_mode = False

    def __init__(self, works=True):
        self.works, self.sent = works, []

    def send_threat_alert(self, to, result, name, level):
        self.sent.append(('alert', to[0], name))
        return self.works

    def send_report_email(self, to, result, name, pdf):
        self.sent.append(('report', to, os.path.exists(pdf)))
        return self.works


def emails():
    return jobs._read('SELECT * FROM outbound_emails ORDER BY id')


@pytest.fixture
def isolated_worker(monkeypatch):
    """Worker như trong production: có gateway, và gửi thẳng ra ngoài là lỗi."""
    jobs._run('DELETE FROM outbound_emails')
    monkeypatch.setattr(outbound, 'GATEWAY', 'http://127.0.0.1:1')
    monkeypatch.setattr(outbound, '_status', {'at': time.monotonic(), 'value': dict.fromkeys(outbound.switches(), False)})
    monkeypatch.setattr(analysis.email_alerter, '_send_email', lambda *a, **k: pytest.fail('worker tự gửi email'))


def test_worker_leaves_emails_to_gateway(viewer, isolated_worker):
    clean, bad = send(viewer), send(viewer, MALWARE, 'virus.txt')
    while worker.Worker().step():
        pass
    assert result(clean)['status'] == result(bad)['status'] == 'completed'
    assert [(e['analysis_id'], e['kind']) for e in emails()] == [(clean, 'report'), (bad, 'alert'), (bad, 'report')]
    analysis.process(bad)  # chạy lại sau sự cố không tạo thêm email
    assert len(emails()) == 3

    mailer = FakeMailer()
    while gateway.send_next(mailer):
        pass
    address = mailer.sent[0][1]
    assert '@' in address and mailer.sent == [('report', address, True), ('alert', address, 'virus.txt'), ('report', address, True)]
    assert {e['status'] for e in emails()} == {'sent'} and outbox.summary()['sent_24h'] == 3


def test_email_retry_is_limited(isolated_worker, viewer):
    send(viewer)
    worker.Worker().step()
    mailer = FakeMailer(works=False)
    for attempt in range(1, outbox.MAX_ATTEMPTS + 1):
        assert gateway.send_next(mailer)
        assert not gateway.send_next(mailer)  # phải chờ trước lần sau
        assert emails()[0]['attempts'] == attempt
        jobs._run("UPDATE outbound_emails SET run_after = ? WHERE status = 'queued'", (dbapi.utc(seconds=1),))
    assert emails()[0]['status'] == 'failed' and len(mailer.sent) == outbox.MAX_ATTEMPTS
    assert outbox.summary()['failed_24h'] == 1


def test_email_survives_gateway_crash(isolated_worker, viewer):
    send(viewer)
    worker.Worker().step()
    assert outbox.claim() and not outbox.claim()  # gateway chết ngay sau khi nhận
    jobs._run("UPDATE outbound_emails SET lease_until = ?", (dbapi.utc(seconds=5),))
    assert gateway.send_next(FakeMailer()) and emails()[0]['status'] == 'sent'


def test_no_smtp_means_no_backlog(isolated_worker, viewer):
    send(viewer)
    worker.Worker().step()
    mailer = FakeMailer()
    mailer.demo_mode = True
    assert gateway.send_next(mailer) and not mailer.sent
    assert emails()[0]['status'] == 'skipped' and outbox.summary()['waiting'] == 0


@pytest.fixture
def running_gateway(monkeypatch):
    http = gateway.ThreadingHTTPServer(('127.0.0.1', 0), gateway.Handler)
    threading.Thread(target=http.serve_forever, daemon=True).start()
    monkeypatch.setattr(outbound, 'GATEWAY', f'http://127.0.0.1:{http.server_port}')
    monkeypatch.setattr(outbound, '_status', {'at': None, 'value': {}})
    yield outbound.GATEWAY
    http.shutdown()
    http.server_close()


def test_gateway_only_accepts_narrow_lookups(running_gateway, monkeypatch):
    asked = []
    monkeypatch.setattr(gateway, 'lookup', lambda service, value: asked.append(value) or ('ok', {'query_status': 'ok'}))
    sha = 'a' * 64
    for service, value in [('malwarebazaar', 'nội dung file'), ('malwarebazaar', sha + '\n'), ('urlhaus', 'http://a.example/?khoa=1'),
                           ('urlhaus', 'http://ten:matkhau@a.example/'), ('threatfox', '10.0.0.5'), ('threatfox', '169.254.169.254'),
                           ('http://ke-xau.example', sha), (['urlhaus'], sha), ('malwarebazaar', {'a': 1})]:
        assert requests.post(running_gateway + '/lookup', json={'service': service, 'value': value}).status_code == 400, value
    assert requests.post(running_gateway + '/lookup', data=b'x' * 20000).status_code == 400
    assert requests.get(running_gateway + '/').status_code == requests.post(running_gateway + '/khac').status_code == 404
    assert not asked
    assert outbound.abuse_ch('malwarebazaar', sha) == {'query_status': 'ok'} and asked == [sha]


@pytest.mark.parametrize('answer,error', [(('skipped', 'tắt'), outbound.Skipped), (('timeout', ''), TimeoutError),
                                          (('error', 'hỏng'), outbound.Unavailable)])
def test_gateway_errors_reach_the_worker(running_gateway, monkeypatch, answer, error):
    monkeypatch.setattr(gateway, 'lookup', lambda *_: answer)
    with pytest.raises(error):
        outbound.abuse_ch('malwarebazaar', 'a' * 64)


def test_gateway_switches_follow_its_own_keys(monkeypatch):
    for name in ('ABUSECH_AUTH_KEY', 'ABUSECH_SEND_IOCS', 'VIRUSTOTAL_API_KEY'):
        monkeypatch.setenv(name, '')
    monkeypatch.setattr(requests, 'post', lambda *a, **k: pytest.fail('gọi mạng khi đang tắt'))
    assert gateway.lookup('malwarebazaar', 'a' * 64)[0] == gateway.lookup('virustotal', 'a' * 64)[0] == 'skipped'
    monkeypatch.setenv('ABUSECH_AUTH_KEY', 'khoa-thu')
    assert gateway.lookup('urlhaus', 'http://a.example/')[0] == 'skipped'  # chỉ dấu có công tắc riêng


def test_gateway_down_is_not_reported_as_clean(monkeypatch):
    import engines
    monkeypatch.setattr(outbound, 'GATEWAY', 'http://127.0.0.1:1')
    monkeypatch.setattr(outbound, '_status', {'at': None, 'value': {}})
    bazaar = next(e for e in engines.run(engines.Sample(CLEAN)) if e['engine'] == 'malwarebazaar')
    assert bazaar['status'] == 'error' and bazaar['error'] == outbound.NO_GATEWAY
    # Đã biết là đang tắt thì gateway chết không làm kết quả thành thiếu
    monkeypatch.setattr(outbound, '_status', {'at': 0, 'value': dict.fromkeys(outbound.switches(), False)})
    assert next(e for e in engines.run(engines.Sample(CLEAN)) if e['engine'] == 'malwarebazaar')['status'] == 'skipped'


# ----- Trang giám sát -----
def test_monitoring_api(admin, analyst, viewer):
    url = '/api/admin/monitoring'
    assert server.app.test_client().get(url).status_code == 401
    assert viewer.get(url).status_code == analyst.get(url).status_code == 403
    send(viewer)
    worker.Worker().beat()
    data = admin.get(url).get_json()['monitoring']
    assert data['queue']['queued'] == 1 and data['workers'][0]['job'] is None
    assert data['host']['memory_total'] > 0 and data['host']['uptime'] > 0
    assert data['latency']['recent']['count'] > 0
    assert {'version', 'data_version', 'state'} <= set(data['clamav'])


def test_latency_percentiles():
    assert shared.percentile({}, 0.95) is None
    group = {'count': 100, '10': 50, '100': 45, '5000': 5}
    assert (shared.percentile(group, 0.5), shared.percentile(group, 0.95), shared.percentile(group, 0.99)) == (10, 100, 5000)


def test_healthz_needs_no_login():
    assert server.app.test_client().get('/healthz').get_json() == {'status': 'ok'}


# ----- Phiên đăng nhập -----
def test_password_change_ends_other_sessions(admin):
    register(admin, 'doimatkhau')
    here, there = login('doimatkhau', 'matkhau1'), login('doimatkhau', 'matkhau1')
    assert here.post('/api/account/password', json={'current': 'matkhau1', 'new': 'matkhau2'}).status_code == 200
    assert here.get('/api/analysis/logs').status_code == 200
    assert there.get('/api/analysis/logs').status_code == 401
    admin.post(f"/api/users/{user_id(admin, 'doimatkhau')}/password")
    assert here.get('/api/analysis/logs').status_code == 401


# ----- Cấu hình production -----
def run_python(code, tmp_path, **env):
    clean = {k: v for k, v in os.environ.items() if k not in ('DATABASE_URL', 'REDIS_URL', 'SECRET_KEY')}
    return subprocess.run([sys.executable, '-c', code], cwd=tmp_path, capture_output=True, text=True, encoding='utf-8',
                          env={**clean, 'PYTHONPATH': ROOT, 'PYTHONIOENCODING': 'utf-8', **env})


def test_production_refuses_missing_secrets(tmp_path):
    done = run_python('import config', tmp_path, BANKSECURE_ENV='production', SECRET_KEY='', DATABASE_URL='')
    assert done.returncode != 0 and 'SECRET_KEY' in done.stderr and 'DATABASE_URL' in done.stderr
    done = run_python('import config', tmp_path, BANKSECURE_ENV='production', SECRET_KEY='x', DATABASE_URL='y', BANKSECURE_DEBUG='1')
    assert done.returncode != 0 and 'DEBUG' in done.stderr


def test_production_has_no_sample_accounts(tmp_path):
    secret = tmp_path / 'admin_password'
    secret.write_text('mot-mat-khau-dai-2026\n', encoding='utf-8')
    code = ('import config; config.PRODUCTION = True\n'
            'from database import db; import dbapi\n'
            "print([r[0] for r in dbapi.connect().execute('SELECT username FROM users')],"
            " bool(db.verify_user('admin', 'admin123')), bool(db.verify_user('admin', 'mot-mat-khau-dai-2026')))")
    assert run_python(code, tmp_path, ADMIN_PASSWORD_FILE=str(secret)).stdout.strip() == "['admin'] False True"
    os.remove(tmp_path / 'banksecure.db')
    secret.write_text('ngan')
    assert run_python(code, tmp_path, ADMIN_PASSWORD_FILE=str(secret)).returncode != 0


def test_sql_translation():
    assert dbapi.translate("SELECT '5%' WHERE a = ?") == "SELECT '5%%' WHERE a = %s"
    table = dbapi.translate('''CREATE TABLE IF NOT EXISTS t (id INTEGER PRIMARY KEY AUTOINCREMENT,
        at TIMESTAMP DEFAULT CURRENT_TIMESTAMP, u INTEGER, FOREIGN KEY (u) REFERENCES users (id))''')
    assert 'GENERATED BY DEFAULT AS IDENTITY' in table and 'TIMESTAMP(0) DEFAULT CURRENT_TIMESTAMP' in table
    assert 'FOREIGN KEY' not in table


def test_compose_keeps_internal_services_private():
    text = open(os.path.join(ROOT, 'docker-compose.prod.yml'), encoding='utf-8').read()
    services = dict(re.findall(r'^  ([a-z-]+):\n((?:    .*\n|\n)+)', text[text.index('\nservices:'):text.index('\nnetworks:')], re.M))
    assert set(services) == {'nginx', 'certbot', 'backend', 'worker', 'clamav', 'freshclam', 'postgres', 'valkey',
                             'monitor', 'docker-proxy', 'backup', 'gateway'}
    assert [name for name, body in services.items() if 'ports:' in body] == ['nginx']
    assert [name for name, body in services.items() if '- /var/run/docker.sock' in body] == ['docker-proxy']
    assert all('<<: *service' in body or '<<: *app' in body for body in services.values())  # có restart: unless-stopped
    assert [name for name, body in services.items() if 'healthcheck:' not in body] == ['certbot']
    assert 'networks: [scan]' in services['clamav'] and 'scan: {internal: true}' in text
    assert 'CLAMAV_HOST: clamav' in text and 'CLAMAV_PORT: "3310"' in text


def test_worker_has_no_way_out():
    text = open(os.path.join(ROOT, 'docker-compose.prod.yml'), encoding='utf-8').read()
    body = re.search(r'^  worker:\n((?:    .*\n|\n)+)', text, re.M).group(1)
    networks = re.search(r'networks: \[(.+?)\]', body).group(1).split(', ')
    assert networks and all(re.search(rf'^  {name}: {{internal: true}}', text, re.M) for name in networks)
    assert 'secrets: [postgres_password, valkey_password]' in body and 'OUTBOUND_URL: http://gateway:8080' in body
    assert not re.search('SMTP|ABUSECH|VIRUSTOTAL|PAYPAL|ADMIN_PASSWORD', body)


def test_abuse_ch_is_off_by_default():
    example = open(os.path.join(ROOT, '.env.production.example'), encoding='utf-8').read()
    assert re.search(r'^ABUSECH_SEND_IOCS=$', example, re.M)
    assert 'abusech_auth_key' in open(os.path.join(ROOT, 'deploy', 'setup.sh'), encoding='utf-8').read()


@pytest.mark.skipif(not shared._client, reason='chỉ chạy khi có Valkey')
def test_limits_are_shared_between_processes():
    import security
    one, two = (security.RateLimiter(2, 60, 'thu') for _ in range(2))
    one.reset('k')
    assert (one.take('k'), two.take('k')) == (0, 0)
    assert 0 < one.take('k') <= 60 and two.take('k')
    two.reset('k')
    assert one.take('k') == 0
