"""Test hai cổng: ai vào được trang nào và thấy dữ liệu của ai."""
import pytest

from test_core import CLEAN, MALWARE, admin, analyst, login, register, server, upload, user_id, viewer  # noqa: F401

USER_PAGES = ['/', '/scan', '/history', '/history/1', '/iocs', '/reports', '/quarantine', '/account']
ADMIN_PAGES = ['/admin', '/admin/users', '/admin/analyses', '/admin/analyses/1', '/admin/quarantine', '/admin/audit', '/admin/system']


@pytest.mark.parametrize('url', USER_PAGES)
def test_user_pages(url, viewer):
    assert server.app.test_client().get(url).headers['Location'] == '/login'
    page = viewer.get(url)
    assert page.status_code == 200 and 'href="/admin' not in page.get_data(as_text=True)


@pytest.mark.parametrize('url', ADMIN_PAGES)
def test_admin_pages(url, admin, analyst, viewer):
    assert server.app.test_client().get(url).headers['Location'] == '/admin/login'
    assert viewer.get(url).headers['Location'] == '/'
    assert analyst.get(url).headers['Location'] == '/'
    assert admin.get(url).status_code == 200


@pytest.mark.parametrize('url', ['/api/admin/overview', '/api/admin/system'])
def test_admin_api(url, admin, analyst, viewer):
    assert server.app.test_client().get(url).status_code == 401
    assert viewer.get(url).status_code == analyst.get(url).status_code == 403
    assert admin.get(url).get_json()['success']


def test_admin_login_rejects_other_roles():
    client = server.app.test_client()
    body = {'username': 'viewer', 'password': 'viewer123', 'portal': 'admin'}
    assert client.post('/api/login', json=body).status_code == 403
    assert client.get('/api/check-auth').get_json()['authenticated'] is False
    assert client.post('/api/login', json={'username': 'admin', 'password': 'admin123', 'portal': 'admin'}).status_code == 200


@pytest.mark.parametrize('old,new', [('/index.html', '/'), ('/quarantine.html', '/quarantine'), ('/download_reports.html', '/reports')])
def test_old_addresses(old, new, viewer):
    assert viewer.get(old).headers['Location'] == new


def test_quarantine_belongs_to_owner(admin, viewer):
    register(admin, 'nguoikhac')
    other = login('nguoikhac', 'matkhau1')
    quarantine_id = upload(other, MALWARE, 'cua_nguoi_khac.txt')['analysis_result']['quarantine']['quarantine_id']

    def ids(client, query=''):
        return {f['id'] for f in client.get(f'/api/quarantine/list?status=all&limit=1000{query}').get_json()['files']}

    assert quarantine_id in ids(other) and quarantine_id in ids(admin)
    assert quarantine_id not in ids(viewer) and quarantine_id not in ids(viewer, '&scope=all')
    assert quarantine_id not in ids(admin, '&scope=mine')
    assert other.get('/api/quarantine/statistics').get_json()['statistics']['total_quarantined'] == 1
    assert 'original_path' not in other.get('/api/quarantine/list').get_json()['files'][0]


def test_one_analysis_is_private(admin, viewer):
    other, own = upload(admin, CLEAN)['analysis_id'], upload(viewer, CLEAN)['analysis_id']
    assert viewer.get(f'/api/analysis/logs/{other}').status_code == 404
    log = viewer.get(f'/api/analysis/logs/{own}').get_json()['log']
    assert log['username'] == 'viewer' and log['sampleAvailable']


def test_mine_scope_for_staff(admin, viewer):
    upload(viewer, CLEAN)
    pdf = upload(viewer, CLEAN, 'rieng.txt')['analysis_result']['pdf_report']['filename']
    assert {log['username'] for log in admin.get('/api/analysis/logs?scope=mine').get_json()['logs']} <= {'admin'}
    assert pdf not in [r['filename'] for r in admin.get('/api/list-reports?scope=mine').get_json()['reports']]


def test_history_survives_deleted_account(admin):
    register(admin, 'sapxoa')
    analysis_id = upload(login('sapxoa', 'matkhau1'), CLEAN)['analysis_id']
    admin.delete(f"/delete_user/{user_id(admin, 'sapxoa')}")
    log = next(l for l in admin.get('/api/analysis/logs').get_json()['logs'] if l['id'] == analysis_id)
    assert log['username'] is None


def test_change_password(admin):
    register(admin, 'doimatkhau')
    client = login('doimatkhau', 'matkhau1')
    change = lambda current, new: client.post('/api/account/password', json={'current': current, 'new': new}).status_code
    assert change('sai', 'matkhau2') == 400
    assert change('matkhau1', 'ngan') == 400
    assert change('matkhau1', 'matkhau2') == 200
    login('doimatkhau', 'matkhau2')


def test_admin_resets_password(admin, viewer, analyst):
    register(admin, 'quenmatkhau')
    uid = user_id(admin, 'quenmatkhau')
    url = f'/api/users/{uid}/password'
    assert server.app.test_client().post(url).status_code == 401
    assert viewer.post(url).status_code == analyst.post(url).status_code == 403
    login('quenmatkhau', 'matkhau1')  # người không có quyền không làm đổi mật khẩu

    response = admin.post(url)
    password = response.get_json()['password']
    assert response.status_code == 200 and len(password) == 12 and response.headers['Cache-Control'] == 'no-store'
    login('quenmatkhau', password)
    old = {'username': 'quenmatkhau', 'password': 'matkhau1'}
    assert server.app.test_client().post('/api/login', json=old).status_code == 401
    assert admin.post(url).get_json()['password'] != password

    logs = admin.get('/api/audit-logs').get_data(as_text=True)
    assert 'reset password of' in logs and password not in logs
    own = next(u['id'] for u in admin.get('/api/users').get_json()['users'] if u['username'] == admin.get('/api/check-auth').get_json()['username'])
    assert admin.post(f'/api/users/{own}/password').status_code == 400
    assert admin.post('/api/users/999999/password').status_code == 404


def test_reset_unlocks_account(admin):
    register(admin, 'bikhoa')
    conn = server.get_db()
    conn.execute("UPDATE users SET password = '!' WHERE username = 'bikhoa'")
    conn.commit()
    conn.close()
    find = lambda: next(u for u in admin.get('/api/users').get_json()['users'] if u['username'] == 'bikhoa')
    assert find()['locked'] and 'password' not in find()
    login('bikhoa', admin.post(f"/api/users/{find()['id']}/password").get_json()['password'])
    assert not find()['locked']
