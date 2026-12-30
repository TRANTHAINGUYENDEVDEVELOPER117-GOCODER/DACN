"""Nhóm lỗi P1: giới hạn tần suất, tải lên, CSRF, header, lỗi nội bộ, debug."""
import io
import os
import re
import runpy
import threading

import flask
import pytest

import security
from test_core import admin, analyst, login, register, server, upload, user_id, viewer  # noqa: F401

LIMITERS = (security.login_by_account, security.login_by_ip, security.password_checks, security.emails)
CROSS_SITE = [
    {'Origin': 'https://ke-xau.example'},
    {'Origin': 'http://localhost:9999'},
    {'Origin': 'null'},
    {'Sec-Fetch-Site': 'cross-site'},
    {'Sec-Fetch-Site': 'same-site', 'Origin': 'http://localhost'},
]


@pytest.fixture(autouse=True)
def fresh_limits():
    for limiter in LIMITERS:
        limiter.hits.clear()
    yield
    for limiter in LIMITERS:
        limiter.hits.clear()


def attempt(username, password, ip='127.0.0.1'):
    return server.app.test_client().post(
        '/api/login', json={'username': username, 'password': password}, environ_base={'REMOTE_ADDR': ip})


# ----- Đăng nhập -----
def test_sixth_wrong_password_is_blocked():
    assert [attempt('admin', 'sai').status_code for _ in range(6)] == [401] * 5 + [429]
    blocked = attempt('ADMIN', 'admin123')  # mật khẩu đúng cũng phải chờ
    assert blocked.status_code == 429 and 0 < int(blocked.headers['Retry-After']) <= 300
    assert 'phút' in blocked.get_json()['message']
    assert attempt('admin', 'admin123', ip='10.0.0.9').status_code == 200  # người khác không khóa được tài khoản
    assert attempt('viewer', 'viewer123').status_code == 200


def test_lock_expires(monkeypatch):
    for _ in range(5):
        attempt('admin', 'sai')
    later = security.time.monotonic() + 301
    monkeypatch.setattr(security.time, 'monotonic', lambda: later)
    assert attempt('admin', 'admin123').status_code == 200


def test_success_resets_count():
    for _ in range(3):
        assert [attempt('admin', 'sai').status_code for _ in range(4)] == [401] * 4
        assert attempt('admin', 'admin123').status_code == 200


def test_one_ip_cannot_try_many_accounts():
    codes = [attempt(f'nguoi{i}', 'sai').status_code for i in range(31)]
    assert codes == [401] * 30 + [429]
    assert not security.login_by_account.hits.get(('nguoi30', '127.0.0.1'))


def test_logins_do_not_use_up_ip_limit():
    assert {attempt('viewer', 'viewer123').status_code for _ in range(35)} == {200}


def test_parallel_requests_cannot_pass_limit():
    limiter, results = security.RateLimiter(5, 60), []
    threads = [threading.Thread(target=lambda: results.append(limiter.take('x'))) for _ in range(40)]
    for thread in threads:
        thread.start()
    for thread in threads:
        thread.join()
    assert results.count(0) == 5


def test_change_password_is_limited(admin):
    register(admin, 'domatkhau')
    client = login('domatkhau', 'matkhau1')
    change = lambda current: client.post('/api/account/password', json={'current': current, 'new': 'matkhau2'}).status_code
    assert [change('sai') for _ in range(6)] == [400] * 5 + [429]
    assert change('matkhau1') == 429


def test_email_is_limited(viewer, admin, monkeypatch):
    sent = []
    monkeypatch.setattr(server.email_alerter, 'send_report_email', lambda **kw: sent.append(kw) or True)
    send = lambda client: client.post('/api/test-email', json={}).status_code
    assert [send(viewer) for _ in range(11)] == [200] * 10 + [429]
    assert len(sent) == 10
    assert send(admin) == 200


# ----- Tải lên -----
def test_upload_size(viewer):
    limit = security.MAX_FILE_SIZE
    post = lambda size: viewer.post('/api/create-order', data={'file': (io.BytesIO(b'a' * size), 'to.txt')})
    for size in (limit + 1, limit + 1024 * 1024):
        response = post(size)
        assert response.status_code == 413 and '10 MB' in response.get_json()['error']
    assert viewer.post('/api/extract-iocs', json={'content': 'a' * (limit + 1024 * 1024)}).status_code == 413


def test_upload_exactly_at_limit(viewer, monkeypatch):
    monkeypatch.setattr(server.FileAnalyzer, 'analyze_file', lambda self, path, data=None: {
        'threat_level': 0, 'is_malicious': False, 'size': len(data),
        'details': {'file_size': 0, 'file_type': 'text/plain', 'sandbox_analysis': {'detected_threats': []}}})
    assert upload(viewer, b'a' * security.MAX_FILE_SIZE, 'vua.txt')['analysis_result']['size'] == security.MAX_FILE_SIZE


# ----- CSRF -----
@pytest.mark.parametrize('headers', CROSS_SITE)
def test_cross_site_requests_are_blocked(headers, admin):
    register(admin, 'nannhan')
    uid = user_id(admin, 'nannhan')
    assert admin.delete(f'/delete_user/{uid}', headers=headers).status_code == 403
    assert admin.post(f'/api/users/{uid}/role', json={'role': 'admin'}, headers=headers).status_code == 403
    assert user_id(admin, 'nannhan') == uid
    assert server.app.test_client().post(
        '/api/login', json={'username': 'admin', 'password': 'admin123'}, headers=headers).status_code == 403
    assert admin.get('/admin', headers=headers).status_code == 200  # bấm liên kết từ trang khác vẫn mở được
    admin.delete(f'/delete_user/{uid}')


@pytest.mark.parametrize('headers', [
    {'Origin': 'http://localhost', 'Sec-Fetch-Site': 'same-origin'}, {'Origin': 'http://localhost'}, {}])
def test_own_pages_are_allowed(headers, viewer):
    assert viewer.post('/api/extract-iocs', json={'content': 'x'}, headers=headers).status_code == 200


def test_no_cors(viewer):
    response = viewer.get('/api/check-auth', headers={'Origin': 'https://ke-xau.example'})
    assert not [name for name in response.headers.keys() if name.lower().startswith('access-control')]


# ----- Header -----
@pytest.mark.parametrize('url', ['/login', '/logout.html', '/register', '/admin', '/admin/login', '/', '/scan', '/iocs',
                                 '/account', '/reports', '/history/1', '/admin/audit', '/admin/system', '/admin/users'])
def test_pages_run_only_their_own_scripts(url, admin):
    client = server.app.test_client() if url in ('/login', '/register', '/admin/login') else admin
    first, second = client.get(url), client.get(url)
    policy, html = first.headers['Content-Security-Policy'], first.get_data(as_text=True)
    assert first.status_code == 200
    assert "'unsafe-inline'" not in policy.split('script-src')[1].split(';')[0]
    assert policy != second.headers['Content-Security-Policy']  # nonce mới cho mỗi lần tải
    nonce = re.search(r"'nonce-([^']+)'", policy)[1]
    for attributes in re.findall(r'<script\b([^>]*)>', html):
        assert 'src=' in attributes or f'nonce="{nonce}"' in attributes
    assert not re.search(r'<[^>]+\son[a-z]+=', html)


def test_security_headers_on_api():
    headers = server.app.test_client().get('/api/check-auth').headers
    assert headers['X-Content-Type-Options'] == 'nosniff' and headers['X-Frame-Options'] == 'DENY'


# ----- Lỗi và debug -----
def test_internal_errors_are_hidden(admin, monkeypatch):
    def broken(*args, **kwargs):
        raise RuntimeError(r'bi-mat C:\duong\dan')
    monkeypatch.setattr(server.ioc_extractor, 'extract_all', broken)
    monkeypatch.setattr(server.db, 'get_analysis_logs', broken)
    for response in (admin.post('/api/extract-iocs', json={'content': 'x'}), admin.get('/api/analysis/logs')):
        assert response.status_code == 500
        assert response.get_json()['error'] == security.INTERNAL_ERROR
        assert 'bi-mat' not in response.get_data(as_text=True)
    result = upload(admin, b'xin chao', 'loi-ioc.txt')
    assert 'bi-mat' not in str(result)


def test_client_errors_stay_client_errors(admin):
    response = admin.post('/api/extract-iocs', data='{hong', content_type='application/json')
    assert response.status_code == 400 and response.get_json()['success'] is False
    assert admin.get('/api/khong-co').get_json()['error']


@pytest.mark.parametrize('value,expected', [(None, False), ('', False), ('0', False), ('1', True)])
def test_debug_is_off_unless_asked(value, expected, monkeypatch):
    if value is None:
        monkeypatch.delenv('BANKSECURE_DEBUG', raising=False)
    else:
        monkeypatch.setenv('BANKSECURE_DEBUG', value)
    called = {}
    monkeypatch.setattr(flask.Flask, 'run', lambda self, **kw: called.update(kw))
    runpy.run_path(server.__file__, run_name='__main__')
    assert called['debug'] is expected and called['host'] == 'localhost'
