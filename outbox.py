"""Email chờ gửi, lưu trong database nên không mất khi dịch vụ khởi động lại.

Worker chỉ ghi "lượt phân tích nào, loại email nào". Người nhận và nội dung do gateway.py tự lấy từ database.
Trạng thái: queued -> sending -> sent, failed hoặc skipped (chưa cấu hình SMTP, hoặc không còn người nhận).
"""
import dbapi
from jobs import _later, _read, _run

KINDS = ('alert', 'report')
DELAYS = (60, 300, 900, 3600)  # giây chờ trước lần thử thứ 2, 3, 4, 5
MAX_ATTEMPTS = len(DELAYS) + 1
LEASE = 300  # dài hơn một lần gửi. Quá hạn nghĩa là gateway đã dừng giữa chừng
KEEP_DAYS = 30


def create_table():
    _run('''CREATE TABLE IF NOT EXISTS outbound_emails (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        analysis_id INTEGER NOT NULL,
        kind TEXT NOT NULL,
        status TEXT NOT NULL DEFAULT 'queued',
        attempts INTEGER NOT NULL DEFAULT 0,
        run_after TIMESTAMP NOT NULL,
        lease_until TIMESTAMP,
        created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
        finished_at TIMESTAMP,
        UNIQUE (analysis_id, kind)
    )''')


def add(analysis_id, kind):
    """Gọi lại nhiều lần cho cùng một lượt cũng chỉ có một email."""
    assert kind in KINDS
    _run('INSERT INTO outbound_emails (analysis_id, kind, run_after) VALUES (?, ?, ?) ON CONFLICT DO NOTHING',
         (analysis_id, kind, dbapi.utc()))


def claim():
    now = dbapi.utc()
    _run("UPDATE outbound_emails SET status = 'failed', finished_at = ? WHERE status = 'sending' AND lease_until < ? AND attempts >= ?",
         (now, now, MAX_ATTEMPTS))
    lock = ' FOR UPDATE SKIP LOCKED' if dbapi.is_postgres else ''
    rows = _run(f"""UPDATE outbound_emails SET status = 'sending', attempts = attempts + 1, lease_until = ?
        WHERE id = (SELECT id FROM outbound_emails WHERE (status = 'queued' AND run_after <= ?)
            OR (status = 'sending' AND lease_until < ?) ORDER BY run_after, id LIMIT 1{lock})
        RETURNING *""", (_later(LEASE), now, now))
    return rows[0] if rows else None


def close(mail, status):
    _run('UPDATE outbound_emails SET status = ?, finished_at = ? WHERE id = ?', (status, dbapi.utc(), mail['id']))


def retry(mail):
    """Gửi hỏng. Hết lượt thì chuyển sang failed."""
    if mail['attempts'] >= MAX_ATTEMPTS:
        close(mail, 'failed')
    else:
        _run("UPDATE outbound_emails SET status = 'queued', run_after = ? WHERE id = ?",
             (_later(DELAYS[mail['attempts'] - 1]), mail['id']))


def cleanup():
    _run("DELETE FROM outbound_emails WHERE status IN ('sent', 'failed', 'skipped') AND finished_at < ?", (dbapi.utc(days=KEEP_DAYS),))


def summary():
    waiting = _read("SELECT COUNT(*) AS n FROM outbound_emails WHERE status IN ('queued', 'sending')")[0]['n']
    day = _read('SELECT status, COUNT(*) AS n FROM outbound_emails WHERE finished_at >= ? GROUP BY status', (dbapi.utc(days=1),))
    day = {row['status']: row['n'] for row in day}
    return {'waiting': waiting, 'sent_24h': day.get('sent', 0), 'failed_24h': day.get('failed', 0)}
