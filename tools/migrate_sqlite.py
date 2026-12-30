"""Chuyển dữ liệu từ file SQLite sang PostgreSQL, giữ nguyên mã số. Chạy một lần, trước khi có người dùng mới.

Cách dùng: python /app/tools/migrate_sqlite.py /import/banksecure.db
File SQLite chỉ được đọc. Đích phải là hệ thống vừa cài, nếu không sẽ dừng và không ghi gì.
"""
import sqlite3
import sys

import analysis  # noqa: F401 - tạo đủ các bảng ở đích
import dbapi
from config import read_secret
from database import LOCKED, db, password_matches

TABLES = ('users', 'analysis_logs', 'audit_logs', 'quarantine_files')
DEFAULT_PASSWORDS = ('admin123', 'analyst123', 'viewer123', '123456')


def migrate(path):
    if not dbapi.is_postgres:
        raise SystemExit('Đích chưa phải PostgreSQL: cần đặt DATABASE_URL')
    source = sqlite3.connect(f'file:{path}?mode=ro', uri=True)
    source.row_factory = sqlite3.Row
    target = dbapi.connect()
    try:
        used = target.execute('SELECT (SELECT COUNT(*) FROM users) - 1 + (SELECT COUNT(*) FROM analysis_logs)').fetchone()[0]
        if used > 0:
            raise SystemExit('Hệ thống đích đã có dữ liệu, dừng lại để không ghi đè')
        target.execute('DELETE FROM users')  # quản trị viên được tạo tự động lúc cài
        target.execute('DELETE FROM audit_logs')
        for table in TABLES:
            known = dbapi.columns(target, table)
            rows = source.execute(f'SELECT * FROM {table} ORDER BY id').fetchall()
            names = [n for n in rows[0].keys() if n in known] if rows else []
            for row in rows:
                target.execute(f"INSERT INTO {table} ({', '.join(names)}) VALUES ({', '.join('?' * len(names))})",
                               [row[n] for n in names])
            target.execute(f"SELECT setval(pg_get_serial_sequence('{table}', 'id'), "
                           f'(SELECT COALESCE(MAX(id), 0) + 1 FROM {table}), false)')
            copied = target.execute(f'SELECT COUNT(*) FROM {table}').fetchone()[0]
            if copied != len(rows):
                raise SystemExit(f'{table}: đọc {len(rows)} dòng nhưng ghi được {copied}')
            print(f'{table}: {copied} dòng')

        for user in target.execute('SELECT id, username, password FROM users').fetchall():
            if any(password_matches(user['password'], p) for p in DEFAULT_PASSWORDS if user['password'] != LOCKED):
                new = db.hash_password(read_secret('ADMIN_PASSWORD')) if user['username'] == 'admin' else LOCKED
                target.execute('UPDATE users SET password = ? WHERE id = ?', (new, user['id']))
                print(f"{user['username']}: mật khẩu mặc định, " + (
                    'đã đổi sang mật khẩu trong secrets/admin_password' if new != LOCKED else 'đã khóa, cần quản trị viên cấp lại'))
        target.commit()
    finally:
        target.close()
        source.close()
    connection = dbapi.connect()
    db.upgrade_passwords(connection.cursor())
    connection.commit()
    connection.close()
    print('Hoàn tất. Giữ lại file SQLite cho đến khi đã kiểm tra hệ thống mới.')


if __name__ == '__main__':
    if len(sys.argv) != 2:
        raise SystemExit(__doc__)
    migrate(sys.argv[1])
