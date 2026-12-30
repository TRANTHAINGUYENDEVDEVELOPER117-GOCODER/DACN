"""Số liệu vận hành thật cho trang giám sát, và bảng sự kiện dùng chung với monitor.py."""
import json
import os
import shutil
import time

import psutil
from flask import g, jsonify, request, session

import dbapi
import engines
import jobs
import outbox
import shared
from config import QUEUE_MODE

LEVELS = ('info', 'warning', 'critical')


def create_table():
    connection = dbapi.connect()
    connection.execute('''CREATE TABLE IF NOT EXISTS system_events (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        level TEXT NOT NULL,
        service TEXT,
        message TEXT NOT NULL,
        created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
    )''')
    connection.commit()
    connection.close()


def add_event(level, service, message):
    assert level in LEVELS
    connection = dbapi.connect()
    connection.execute('INSERT INTO system_events (level, service, message) VALUES (?, ?, ?)', (level, service, message))
    connection.commit()
    connection.close()


def recent_events(limit=30):
    connection = dbapi.connect()
    rows = connection.execute('SELECT level, service, message, created_at FROM system_events ORDER BY id DESC LIMIT ?', (limit,)).fetchall()
    connection.close()
    return [dict(row) for row in rows]


def host():
    """Số liệu của cả máy chủ. Trong container, psutil vẫn đọc CPU, RAM và thời gian chạy của máy thật."""
    memory, disk = psutil.virtual_memory(), shutil.disk_usage('.')
    return {
        'cpu': psutil.cpu_percent(interval=0.2), 'cores': psutil.cpu_count(),
        'memory_used': memory.total - memory.available, 'memory_total': memory.total,
        'disk_used': disk.used, 'disk_total': disk.total,
        'uptime': int(time.time() - psutil.boot_time()),
    }


def snapshot():
    clamav = next(row for row in engines.status() if row['name'] == 'clamav')
    monitor = shared.get('monitor:status')
    return {
        'mode': 'queue' if QUEUE_MODE else 'inline',
        'database': 'PostgreSQL' if dbapi.is_postgres else 'SQLite',
        'shared': shared.state(),
        'clamav': clamav,
        'host': host(),
        'monitor': monitor,  # None khi monitor.py không chạy
        'workers': shared.get_all('worker:'),
        'queue': jobs.summary(),
        'emails': outbox.summary(),
        'latency': shared.latency(),
        'events': recent_events(),
        'now': int(time.time()),
    }


def init_monitoring(app):
    create_table()

    @app.before_request
    def start_clock():
        g.started = time.perf_counter()

    @app.after_request
    def stop_clock(response):
        if request.path.startswith('/api/') and 'started' in g:
            shared.record_request((time.perf_counter() - g.started) * 1000, response.status_code >= 500)
        return response

    @app.route('/healthz')
    def healthz():
        """Tiến trình web còn trả lời. Không kiểm tra database, vì khởi động lại web không sửa được database."""
        return jsonify({'status': 'ok'})


def register_api(app, role_required, audit_logger):
    import analysis  # ở đây để monitor.py không phải nạp cả phần phân tích

    @app.route('/api/admin/monitoring')
    @role_required('admin')
    def admin_monitoring():
        return jsonify({'success': True, 'monitoring': snapshot()})

    @app.route('/api/admin/jobs/<int:job_id>/retry', methods=['POST'])
    @role_required('admin')
    def retry_job(job_id):
        failed = next((j for j in jobs.summary()['failures'] if j['id'] == job_id), None)
        if not failed:
            return jsonify({'success': False, 'error': 'Không tìm thấy lượt bị lỗi này'}), 404
        if not QUEUE_MODE:
            return jsonify({'success': False, 'error': 'Chỉ chạy lại được khi có worker'}), 409
        row = analysis.db.get_analysis(failed['analysis_id'])
        if not row or not os.path.exists(analysis.sample_path(failed['analysis_id'])):
            return jsonify({'success': False, 'error': analysis.NO_SAMPLE}), 409
        result = json.loads(row['analysis_result'])
        result.pop('error', None)
        analysis.db.update_analysis_result(row['id'], json.dumps({**result, 'status': 'queued'}))
        jobs.requeue(job_id)
        audit_logger.log_action(
            action_type='JOB_RETRY', action_description=f"Retried analysis #{row['id']}", user_id=session['user_id'],
            username=session['username'], resource_type='ANALYSIS', resource_id=str(row['id']),
            ip_address=request.remote_addr, status='SUCCESS')
        return jsonify({'success': True})
