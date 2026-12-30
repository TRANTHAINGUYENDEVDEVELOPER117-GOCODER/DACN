"""Test đăng nhập, phân quyền, cách ly và chấm điểm. Chạy: python -m pytest tests

Mọi dữ liệu (database, uploads, quarantine, reports) nằm trong thư mục tạm, không đụng dữ liệu thật.
"""
import io
import json
import os
import re
import sys
import time

import pytest

import server
import threat_scoring

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))

server.get_paypal = lambda: None  # không gọi PayPal thật
MALWARE = open(os.path.join(ROOT, 'test_malware_advanced.txt'), 'rb').read()
CLEAN = b'Xin chao, day la bai tap ve nha.'


def login(username, password):
    client = server.app.test_client()
    assert client.post('/api/login', json={'username': username, 'password': password}).status_code == 200
    return client


@pytest.fixture
def admin():
    return login('admin', 'admin123')


@pytest.fixture
def analyst():
    return login('analyst', 'analyst123')


@pytest.fixture
def viewer():
    return login('viewer', 'viewer123')


def upload(client, content, name='mau.txt'):
    response = client.post('/api/create-order', data={'file': (io.BytesIO(content), name)})
    assert response.status_code == 200, response.get_data(as_text=True)
    return response.get_json()


def register(client, name, **extra):
    return client.post('/api/register', json={
        'username': name, 'email': f'{name}@example.com', 'password': 'matkhau1', 'full_name': name, **extra})


def user_id(admin, name):
    return next(u['id'] for u in admin.get('/api/users').get_json()['users'] if u['username'] == name)


# ----- Đăng nhập -----
@pytest.mark.parametrize('body,status', [
    ({'username': 'admin', 'password': 'sai'}, 401),
    ({'username': 'admin'}, 400),
    ({}, 400),
    ({'username': 'admin', 'password': 123}, 400),
])
def test_bad_login(body, status):
    assert server.app.test_client().post('/api/login', json=body).status_code == status


def test_login_by_email():
    login('admin@banksecure.com', 'admin123')


# ----- Phân quyền -----
def test_self_registration_is_always_viewer(admin):
    assert register(server.app.test_client(), 'tudangky', role='admin').status_code == 201
    assert login('tudangky', 'matkhau1').get('/api/check-auth').get_json()['role'] == 'viewer'
    assert register(admin, 'adminmoi', role='analyst').status_code == 201
    assert login('adminmoi', 'matkhau1').get('/api/check-auth').get_json()['role'] == 'analyst'


@pytest.mark.parametrize('method,url', [
    ('delete', '/delete_user/1'), ('get', '/api/users'), ('post', '/api/users/1/role')])
def test_admin_only(method, url, viewer, analyst):
    assert getattr(server.app.test_client(), method)(url, json={}).status_code == 401
    assert getattr(viewer, method)(url, json={}).status_code == 403
    assert getattr(analyst, method)(url, json={}).status_code == 403


@pytest.mark.parametrize('method,url', [
    ('get', '/api/analysis/logs'), ('post', '/api/analysis/log'), ('post', '/api/analyze'),
    ('post', '/api/confirm-payment'), ('post', '/api/quarantine/auto'), ('get', '/api/quarantine/list')])
def test_login_required(method, url):
    assert getattr(server.app.test_client(), method)(url, json={}).status_code == 401


def test_role_change_and_delete_apply_immediately(admin):
    register(admin, 'nhanvien')
    client, uid = login('nhanvien', 'matkhau1'), user_id(admin, 'nhanvien')
    assert client.get('/api/audit-logs').status_code == 403
    assert admin.post(f'/api/users/{uid}/role', json={'role': 'analyst'}).status_code == 200
    assert client.get('/api/audit-logs').status_code == 200
    assert admin.delete(f'/delete_user/{uid}').status_code == 200
    assert client.get('/api/audit-logs').status_code == 401


def test_admin_cannot_lock_self_out(admin):
    uid = user_id(admin, 'admin')
    assert admin.delete(f'/delete_user/{uid}').status_code == 400
    assert admin.post(f'/api/users/{uid}/role', json={'role': 'viewer'}).status_code == 400


def test_viewer_sees_only_own_data(admin, viewer):
    other, own = upload(admin, CLEAN, 'cua_admin.txt'), upload(viewer, CLEAN, 'cua_viewer.txt')
    assert viewer.post('/api/analyze', json={'analysis_id': other['analysis_id']}).status_code == 404
    assert viewer.post('/api/analyze', json={'analysis_id': own['analysis_id']}).status_code == 200
    assert viewer.post('/api/quarantine/auto', json={'analysis_id': other['analysis_id']}).status_code == 404
    assert {log['username'] for log in viewer.get('/api/analysis/logs?userId=1').get_json()['logs']} == {'viewer'}
    pdf = [r['analysis_result']['pdf_report']['filename'] for r in (other, own)]
    assert viewer.get(f'/api/download-pdf/{pdf[0]}').status_code == 404
    assert viewer.get(f'/api/download-pdf/{pdf[1]}').status_code == 200
    names = [r['filename'] for r in viewer.get('/api/list-reports').get_json()['reports']]
    assert pdf[1] in names and pdf[0] not in names


def test_logs_with_old_plain_text_result(admin):
    server.db.log_analysis(1, 'cu.txt', 1, 'File an toàn')
    assert admin.get('/api/analysis/logs').status_code == 200


# ----- Cách ly -----
def archive_of(quarantine):
    return os.path.join(server.quarantine_manager.quarantine_dir, quarantine['quarantine_filename'])


def test_dangerous_file_is_quarantined_and_restorable(admin, viewer):
    first, second = (upload(viewer, MALWARE, 'virus.txt')['analysis_result']['quarantine'] for _ in range(2))
    assert first['auto_quarantined'] and second['auto_quarantined']
    assert first['quarantine_filename'] != second['quarantine_filename']
    assert os.path.exists(archive_of(first)) and os.path.exists(archive_of(second))
    assert MALWARE[:60] not in open(archive_of(first), 'rb').read()

    assert viewer.post(f"/api/quarantine/restore/{first['quarantine_id']}", json={}).status_code == 403
    restored = admin.post(f"/api/quarantine/restore/{first['quarantine_id']}", json={}).get_json()
    assert restored['success'], restored
    assert open(restored['restored_path'], 'rb').read() == MALWARE

    assert admin.delete(f"/api/quarantine/delete/{second['quarantine_id']}").get_json()['success']
    assert not os.path.exists(archive_of(second))


def test_quarantine_button(admin, viewer):
    result = upload(viewer, CLEAN, 'ghi chú.txt')
    assert not result['analysis_result']['quarantine']['auto_quarantined']
    body = {'analysis_id': result['analysis_id']}
    quarantine = viewer.post('/api/quarantine/auto', json=body).get_json()
    assert quarantine['success'] and quarantine['original_filename'] == 'ghi chú.txt'
    assert not os.path.exists(server.sample_path(result['analysis_id']))
    assert viewer.post('/api/quarantine/auto', json=body).get_json()['already_quarantined']
    restored = admin.post(f"/api/quarantine/restore/{quarantine['quarantine_id']}").get_json()
    if not restored.get('success'):  # frontend gọi không kèm body
        pytest.fail(str(restored))
    assert open(restored['restored_path'], 'rb').read() == CLEAN


def test_quarantine_list_hides_password(admin, viewer):
    upload(viewer, MALWARE)
    for client in (admin, viewer):
        files = client.get('/api/quarantine/list').get_json()['files']
        assert files and all('archive_password' not in f for f in files)


def test_upload_name_cannot_escape_temp_dir(viewer):
    result = upload(viewer, CLEAN, '..\\..\\thoat.txt')
    assert result['analysis_result']['pdf_report']['generated']
    assert viewer.get('/api/analysis/logs').get_json()['logs'] and '..' not in str(
        [log['fileName'] for log in viewer.get('/api/analysis/logs').get_json()['logs']])


def test_old_sample_cleanup_keeps_other_files():
    old, keep = server.sample_path(999999), os.path.join(server.UPLOAD_DIR, 'cua_toi.txt')
    for path in (old, keep):
        open(path, 'w').close()
        os.utime(path, (time.time() - 10 * 86400,) * 2)
    server.remove_old_samples()
    assert not os.path.exists(old) and os.path.exists(keep)


# ----- Chấm điểm -----
def score(text):
    threats = threat_scoring.scan_static(text)
    for item in server.ioc_extractor.extract_all(text)['suspicious_indicators']:
        threats.append({'type': item['type'], 'severity': item['severity']})
    return threat_scoring.calculate_score(threats)


@pytest.mark.parametrize('text', [
    'Nguyen Van A\nEmail: a@example.com\nhttps://example.com\nKinh nghiem: internet banking',
    "fetch('/api/user').then(r=>r.json())\nconsole.log('initializing')\n" * 200,
    'import requests, subprocess\npassword = "abcd1234"\nsubprocess.run(["ls"])\nrequests.get("https://example.com")',
    'Bai viet ve trojan, keylogger, ransomware, C&C va stolen data trong ngan hang.',
    'Tai tai https://example.com/download/bot va https://example.org/shell',
])
def test_normal_files_are_not_malicious(text):
    assert score(text) <= threat_scoring.MALICIOUS_THRESHOLD


def test_malware_sample_scores_high():
    assert score(MALWARE.decode('utf-8')) >= 70


@pytest.mark.parametrize('family', ['BACKDOOR', 'BANKING_MALWARE', 'CRYPTOMINER', 'WORM', 'SPYWARE'])
def test_behavior_report_scores_high(family):
    report = {'family': family, 'keywords_detected': ['x'], 'behavior_summary': ['hành vi']}
    assert score(json.dumps(report)) >= 70
    assert score(json.dumps({'family': 'Nguyen', 'behavior_summary': ['x']})) == 0


def test_repeating_a_pattern_does_not_raise_score():
    assert score('eval(x)\n') == score('eval(x)\n' * 500)


def test_demo_virustotal_is_ignored():
    vt = {'malicious': True, 'detection_rate': 85.5, 'stats': {'malicious': 61}}
    assert threat_scoring.calculate_score([], vt) >= 70
    assert threat_scoring.calculate_score([], {**vt, 'demo_mode': True}) == 0


# ----- Không bao giờ chạy file tải lên -----
_spawned = []
sys.addaudithook(lambda event, args: _spawned.append((event, args)) if event in (
    'subprocess.Popen', 'os.system', 'os.startfile', 'os.exec', 'os.posix_spawn', 'os.spawn') else None)


@pytest.mark.skipif(os.name != 'nt', reason='cần file .exe của Windows')
@pytest.mark.parametrize('name', ['whoami.exe', 'doi_ten.txt'])
def test_executable_is_never_run(viewer, name):
    exe = open(os.path.join(os.environ['SystemRoot'], 'System32', 'whoami.exe'), 'rb').read()
    _spawned.clear()
    result = upload(viewer, exe, name)['analysis_result']
    assert _spawned == []
    assert result['details']['file_type'] in ('application/x-dosexec', 'application/x-executable')
    assert result['details']['sandbox_analysis']['executed'] is False
    assert result['pdf_report']['generated'] and result['threat_level'] < 50


def test_audit_hook_detects_a_spawn():
    import subprocess
    _spawned.clear()
    subprocess.run([sys.executable, '-c', ''], check=True)
    assert _spawned
