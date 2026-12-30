"""Hàng đợi phân tích, lưu trong database nên không mất khi worker, Valkey hoặc cả máy chủ khởi động lại.

Trạng thái: queued -> running -> done hoặc failed.
Worker giữ job bằng một hạn (lease) và gia hạn đều. Worker chết thì hạn trôi qua và job trở lại hàng đợi.
Hai bộ đếm riêng: attempts là số lần chạy bị hỏng, waits là số lần phải chờ ClamAV.
"""
import os

import dbapi

LEASE = 60  # giây
MAX_ATTEMPTS = 3
MAX_WAITS = int(os.environ.get('CLAMAV_MAX_WAITS') or 20)  # với khoảng chờ bên dưới là khoảng 18 phút
PENDING_PER_USER = 20
PENDING_TOTAL = 500
KEEP_DAYS = 30

CRASHED = 'Tiến trình phân tích dừng đột ngột'
WAITING_CLAMAV = 'Đang chờ ClamAV sẵn sàng'


def _later(seconds):
    return dbapi.utc(seconds=-seconds)


def _run(sql, params=()):
    """Chạy một lệnh ghi trong giao dịch riêng, trả về các dòng nếu có RETURNING."""
    connection = dbapi.connect()
    try:
        cursor = connection.execute(sql, params)
        rows = [dict(row) for row in cursor.fetchall()] if 'RETURNING' in sql else cursor.rowcount
        connection.commit()
        return rows
    finally:
        connection.close()


def _read(sql, params=()):
    connection = dbapi.connect()
    try:
        return [dict(row) for row in connection.execute(sql, params).fetchall()]
    finally:
        connection.close()


def create_table():
    _run('''CREATE TABLE IF NOT EXISTS analysis_jobs (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        analysis_id INTEGER NOT NULL UNIQUE,
        user_id INTEGER NOT NULL,
        ip_address TEXT,
        status TEXT NOT NULL,
        attempts INTEGER NOT NULL DEFAULT 0,
        waits INTEGER NOT NULL DEFAULT 0,
        note TEXT,
        worker TEXT,
        run_after TIMESTAMP NOT NULL,
        lease_until TIMESTAMP,
        created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
        started_at TIMESTAMP,
        finished_at TIMESTAMP
    )''')
    _run('CREATE INDEX IF NOT EXISTS idx_jobs_pending ON analysis_jobs (status, run_after)')


def add(analysis_id, user_id, ip_address, worker=None):
    """Thêm job. Có worker nghĩa là nơi gọi tự chạy job này ngay, không để vào hàng đợi."""
    return _run("""INSERT INTO analysis_jobs (analysis_id, user_id, ip_address, status, worker, run_after, started_at)
        VALUES (?, ?, ?, ?, ?, ?, ?) RETURNING *""",
                (analysis_id, user_id, ip_address, 'running' if worker else 'queued', worker, dbapi.utc(),
                 dbapi.utc() if worker else None))[0]


def room(user_id):
    """Còn chỗ trong hàng đợi không. Trả về None, 'user' hoặc 'total'."""
    row = _read("""SELECT COUNT(*) AS total, COALESCE(SUM(CASE WHEN user_id = ? THEN 1 ELSE 0 END), 0) AS mine
        FROM analysis_jobs WHERE status IN ('queued', 'running')""", (user_id,))[0]
    return 'user' if row['mine'] >= PENDING_PER_USER else 'total' if row['total'] >= PENDING_TOTAL else None


def claim(worker):
    """Lấy job đến lượt lâu nhất. Hai worker không bao giờ lấy trùng."""
    lock = ' FOR UPDATE SKIP LOCKED' if dbapi.is_postgres else ''
    rows = _run(f"""UPDATE analysis_jobs SET status = 'running', worker = ?, lease_until = ?, started_at = ?, note = NULL
        WHERE id = (SELECT id FROM analysis_jobs WHERE status = 'queued' AND run_after <= ? ORDER BY run_after, id LIMIT 1{lock})
        RETURNING *""", (worker, _later(LEASE), dbapi.utc(), dbapi.utc()))
    return rows[0] if rows else None


def _mine(job):
    return " WHERE id = ? AND status = 'running' AND worker = ?", (job['id'], job['worker'])


def extend(job):
    """Gia hạn. False nghĩa là job đã bị giao cho worker khác."""
    where, params = _mine(job)
    return _run('UPDATE analysis_jobs SET lease_until = ?' + where, (_later(LEASE), *params)) == 1


def finish(job):
    where, params = _mine(job)
    return _run("UPDATE analysis_jobs SET status = 'done', note = NULL, finished_at = ?" + where, (dbapi.utc(), *params)) == 1


def fail(job, note):
    where, params = _mine(job)
    return _run("UPDATE analysis_jobs SET status = 'failed', note = ?, finished_at = ?" + where,
                (note, dbapi.utc(), *params)) == 1


def wait_for_clamav(job):
    """Trả job về hàng đợi mà không tính là một lần hỏng. Chờ 5, 10, 20, 40 rồi 60 giây."""
    where, params = _mine(job)
    _run("UPDATE analysis_jobs SET status = 'queued', waits = waits + 1, note = ?, run_after = ?" + where,
         (WAITING_CLAMAV, _later(min(60, 5 * 2 ** job['waits'])), *params))


def retry(job, note):
    """Một lần chạy bị hỏng. True nếu còn được thử lại, False nếu đã hết lượt và job chuyển sang failed."""
    if job['attempts'] + 1 >= MAX_ATTEMPTS:
        fail(job, note)
        _run('UPDATE analysis_jobs SET attempts = ? WHERE id = ?', (MAX_ATTEMPTS, job['id']))
        return False
    where, params = _mine(job)
    _run("UPDATE analysis_jobs SET status = 'queued', attempts = attempts + 1, note = ?, run_after = ?" + where,
         (note, _later(10 * 3 ** job['attempts']), *params))
    return True


def recover():
    """Thu lại job của worker đã chết. Trả về những job vừa hết lượt thử."""
    expired = _read("SELECT * FROM analysis_jobs WHERE status = 'running' AND lease_until < ?", (dbapi.utc(),))
    return [job for job in expired if not retry(job, CRASHED)]


def requeue(job_id):
    """Quản trị viên cho chạy lại một job đã hỏng."""
    rows = _run("""UPDATE analysis_jobs SET status = 'queued', attempts = 0, waits = 0, note = NULL, finished_at = NULL,
        run_after = ? WHERE id = ? AND status = 'failed' RETURNING *""", (dbapi.utc(), job_id))
    return rows[0] if rows else None


def cleanup():
    _run("DELETE FROM analysis_jobs WHERE status IN ('done', 'failed') AND finished_at < ?", (dbapi.utc(days=KEEP_DAYS),))


def of_analysis(analysis_id):
    rows = _read('SELECT * FROM analysis_jobs WHERE analysis_id = ?', (analysis_id,))
    if not rows:
        return None
    job = rows[0]
    if job['status'] == 'queued':
        job['ahead'] = _read("SELECT COUNT(*) AS n FROM analysis_jobs WHERE status = 'queued' AND id < ?", (job['id'],))[0]['n']
    return job


def summary():
    """Số liệu hàng đợi cho trang giám sát."""
    counts = {row['status']: row['n'] for row in _read('SELECT status, COUNT(*) AS n FROM analysis_jobs GROUP BY status')}
    day = _read("""SELECT status, COUNT(*) AS n FROM analysis_jobs WHERE finished_at >= ? GROUP BY status""", (dbapi.utc(days=1),))
    day = {row['status']: row['n'] for row in day}
    return {
        'queued': counts.get('queued', 0), 'running': counts.get('running', 0),
        'waiting_clamav': _read("SELECT COUNT(*) AS n FROM analysis_jobs WHERE status = 'queued' AND note = ?", (WAITING_CLAMAV,))[0]['n'],
        'done_24h': day.get('done', 0), 'failed_24h': day.get('failed', 0),
        'oldest': _read("SELECT MIN(created_at) AS t FROM analysis_jobs WHERE status = 'queued'")[0]['t'],
        'failures': _read("""SELECT j.id, j.analysis_id, j.note, j.attempts, j.finished_at, l.file_name, u.username
            FROM analysis_jobs j LEFT JOIN analysis_logs l ON l.id = j.analysis_id LEFT JOIN users u ON u.id = j.user_id
            WHERE j.status = 'failed' ORDER BY j.finished_at DESC LIMIT 20"""),
    }
