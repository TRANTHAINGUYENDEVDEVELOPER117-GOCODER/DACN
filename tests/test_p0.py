"""Năm lỗi P0: khóa trong mã nguồn, mật khẩu, đường dẫn file do client gửi."""
import hashlib
import os
import re
import subprocess

import pytest

import config
import database
from test_core import CLEAN, MALWARE, admin, analyst, login, server, upload, viewer  # noqa: F401

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))


def stored(username):
    conn = server.get_db()
    value = conn.execute('SELECT password FROM users WHERE username = ?', (username,)).fetchone()[0]
    conn.close()
    return value


def add_legacy_user(username, password):
    conn = server.get_db()
    conn.execute('DELETE FROM users WHERE username = ?', (username,))
    conn.execute("INSERT INTO users (username, email, password, full_name, role) VALUES (?, ?, ?, 'Cũ', 'viewer')",
                 (username, f'{username}@example.com', password))
    conn.commit()
    conn.close()


def try_login(username, password):
    return server.app.test_client().post(
        '/api/login', json={'username': username, 'password': password}).status_code


# ----- Mật khẩu -----
def test_old_hash_is_upgraded_and_still_logs_in(admin):
    old = hashlib.sha256('matkhaucu'.encode()).hexdigest()
    add_legacy_user('nguoicu', old)
    server.db.init_db()
    wrapped = stored('nguoicu')
    assert wrapped.startswith('sha256+scrypt:') and old not in wrapped
    server.db.init_db()  # chạy lại không được bọc thêm lần nữa
    assert stored('nguoicu') == wrapped

    assert try_login('nguoicu', 'sai') == 401
    assert try_login('nguoicu', old) == 401  # chuỗi băm bị lộ không dùng làm mật khẩu được
    assert stored('nguoicu') == wrapped
    assert try_login('nguoicu', 'matkhaucu') == 200
    assert stored('nguoicu').startswith('scrypt:')
    assert try_login('nguoicu', 'matkhaucu') == 200


def test_plaintext_password_is_removed(admin):
    add_legacy_user('chuthuong', 'matkhau-chu-thuong')
    server.db.init_db()
    assert stored('chuthuong') == database.LOCKED
    for password in ('matkhau-chu-thuong', '!', ''):
        assert try_login('chuthuong', password) in (400, 401)


def test_same_password_has_different_hashes():
    assert server.db.hash_password('giongnhau') != server.db.hash_password('giongnhau')


def test_unknown_user(admin):
    assert try_login('khong-co-ai', 'gi-cung-duoc') == 401


def test_users_json_is_gone(admin):
    assert admin.post('/save_user', json={'username': 'x', 'password': 'y'}).status_code in (404, 405)
    assert not os.path.exists('users.json')


# ----- Đường dẫn -----
def test_manual_quarantine_is_gone(admin):
    target = os.path.abspath('khong_duoc_xoa.txt')
    with open(target, 'w') as f:
        f.write('con nguyen')
    response = admin.post('/api/quarantine/manual', json={'file_path': target, 'reason': 'x', 'delete_original': True})
    assert response.status_code in (404, 405)
    assert open(target).read() == 'con nguyen'


def test_restore_ignores_client_path(admin, viewer):
    quarantine = upload(viewer, MALWARE, 'virus2.txt')['analysis_result']['quarantine']
    outside = os.path.abspath('ngoai_kho.txt')
    result = admin.post(f"/api/quarantine/restore/{quarantine['quarantine_id']}", json={'restore_path': outside}).get_json()
    assert result['success'] and not os.path.exists(outside)
    assert os.path.dirname(result['restored_path']) == server.quarantine_manager.restore_dir


@pytest.mark.parametrize('name', ['../../thoat.txt', r'..\..\thoat.txt', r'C:\thoat.txt', 'C:thoat.txt', '..'])
def test_restore_ignores_path_in_stored_name(name, admin, viewer):
    quarantine_id = upload(viewer, MALWARE, 'virus3.txt')['analysis_result']['quarantine']['quarantine_id']
    conn = server.get_db()
    conn.execute('UPDATE quarantine_files SET original_filename = ?, original_path = ? WHERE id = ?',
                 (name, os.path.abspath('goc.txt'), quarantine_id))
    conn.commit()
    conn.close()
    result = server.quarantine_manager.restore_file(quarantine_id)
    assert result['success'], result
    assert os.path.dirname(result['restored_path']) == server.quarantine_manager.restore_dir


# ----- Khóa -----
def test_placeholder_is_not_a_key(monkeypatch):
    monkeypatch.setenv('PAYPAL_CLIENT_ID', 'YOUR_ID')
    assert config.read_secret('PAYPAL_CLIENT_ID') == ''
    monkeypatch.setenv('PAYPAL_CLIENT_ID', ' abc ')
    assert config.read_secret('PAYPAL_CLIENT_ID') == 'abc'


def test_no_secrets_in_tracked_files():
    files = subprocess.run(['git', 'ls-files', '-co', '--exclude-standard', '-z'],
                           cwd=ROOT, capture_output=True, check=True).stdout.decode().split('\0')
    names = {os.path.basename(f) for f in files}
    assert not names & {'.env', '.secret_key', 'users.json', 'banksecure.db'}
    key = re.compile(rb'\b[AE][A-Za-z0-9_-]{70,}\b')
    found = [f for f in files if f and os.path.isfile(os.path.join(ROOT, f))
             and f.endswith(('.py', '.js', '.sh', '.md', '.html', '.json', '.txt', '.example'))
             and key.search(open(os.path.join(ROOT, f), 'rb').read())]
    assert found == []
