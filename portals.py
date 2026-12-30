"""Hai cổng giao diện: người dùng (/) và quản trị (/admin). Trang chỉ là khung, dữ liệu lấy qua API có kiểm tra quyền."""
import os
import shutil

from flask import Blueprint, jsonify, redirect, render_template, request, session

import dbapi
import engines
import threat_scoring

portals = Blueprint('portals', __name__)

ROLE_NAMES = {'admin': 'Quản trị viên', 'analyst': 'Chuyên viên phân tích', 'viewer': 'Người xem'}

USER_NAV = [
    ('', [('/', 'Tổng quan')]),
    ('Phân tích', [('/history', 'Lịch sử'), ('/iocs', 'Trích xuất chỉ dấu')]),
    ('Lưu trữ', [('/reports', 'Báo cáo PDF'), ('/quarantine', 'File cách ly')]),
]
ADMIN_NAV = [
    ('', [('/admin', 'Tổng quan')]),
    ('Khách hàng', [('/admin/users', 'Người dùng')]),
    ('Vận hành', [('/admin/analyses', 'Lượt phân tích'), ('/admin/quarantine', 'File cách ly')]),
    ('Hệ thống', [('/admin/monitoring', 'Giám sát'), ('/admin/system', 'Engine và lưu trữ'), ('/admin/audit', 'Nhật ký')]),
]


def user_page(url, template, active=None):
    def view(**params):
        if 'user_id' not in session:
            return redirect('/login')
        return render_template(f'user/{template}.html', nav=USER_NAV, active=active or url, portal='user',
                               role_name=ROLE_NAMES.get(session['role'], session['role']), **params)
    portals.add_url_rule(url, f'user_{template}', view)


def admin_page(url, template, active=None):
    def view(**params):
        if 'user_id' not in session:
            return redirect('/admin/login')
        if session.get('role') != 'admin':
            return redirect('/')
        return render_template(f'admin/{template}.html', nav=ADMIN_NAV, active=active or url, portal='admin',
                               role_name=ROLE_NAMES['admin'], **params)
    portals.add_url_rule(url, f'admin_{template}', view)


user_page('/', 'dashboard')
user_page('/scan', 'scan')
user_page('/history', 'history')
user_page('/history/<int:analysis_id>', 'analysis', active='/history')
user_page('/iocs', 'iocs')
user_page('/reports', 'reports')
user_page('/quarantine', 'quarantine')
user_page('/account', 'account')

admin_page('/admin', 'overview')
admin_page('/admin/users', 'users')
admin_page('/admin/analyses', 'analyses')
admin_page('/admin/analyses/<int:analysis_id>', 'analysis', active='/admin/analyses')
admin_page('/admin/quarantine', 'quarantine')
admin_page('/admin/audit', 'audit')
admin_page('/admin/monitoring', 'monitoring')
admin_page('/admin/system', 'system')


@portals.route('/admin/login')
def admin_login():
    if session.get('role') == 'admin':
        return redirect('/admin')
    return render_template('admin/login.html')


# Địa chỉ cũ
OLD_PAGES = {'/index.html': '/', '/quarantine.html': '/quarantine', '/download_reports.html': '/reports'}
for old in OLD_PAGES:
    portals.add_url_rule(old, 'old_' + old.strip('/').replace('.', '_'), lambda: redirect(OLD_PAGES[request.path]))


def only_mine():
    """Người xem chỉ thấy dữ liệu của mình. Admin và chuyên viên thấy tất cả, trừ khi trang yêu cầu scope=mine."""
    return session.get('role') not in ('admin', 'analyst') or request.args.get('scope') == 'mine'


def folder_usage(path):
    files = [entry for entry in os.scandir(path) if entry.is_file()] if os.path.isdir(path) else []
    return {'files': len(files), 'bytes': sum(entry.stat().st_size for entry in files)}


def register_portals(app, *, role_required, get_db, virustotal, email_alerter, upload_dir, reports_dir, quarantine_dir):
    app.register_blueprint(portals)

    @app.route('/api/admin/overview')
    @role_required('admin')
    def admin_overview():
        """Số liệu vận hành. Mỗi giá trị theo kỳ gồm 30 ngày gần nhất và 30 ngày trước đó."""
        conn = get_db()

        def periods(what, table, where='1=1'):
            return [conn.execute(
                f"SELECT {what} FROM {table} WHERE {where} AND created_at >= ? AND created_at < ?",
                window).fetchone()[0] for window in ((dbapi.utc(days=30), dbapi.utc(days=-1)), (dbapi.utc(days=60), dbapi.utc(days=30)))]

        data = {
            'users_total': conn.execute('SELECT COUNT(*) FROM users').fetchone()[0],
            'users_new': periods('COUNT(*)', 'users'),
            'users_active': periods('COUNT(DISTINCT user_id)', 'audit_logs', "action_type = 'LOGIN' AND status = 'SUCCESS'"),
            'analyses_total': conn.execute('SELECT COUNT(*) FROM analysis_logs').fetchone()[0],
            'analyses': periods('COUNT(*)', 'analysis_logs'),
            'failed_logins': periods('COUNT(*)', 'audit_logs', "action_type = 'LOGIN' AND status = 'FAILED'"),
            'quarantined': conn.execute("SELECT COUNT(*) FROM quarantine_files WHERE status = 'quarantined'").fetchone()[0],
        }
        conn.close()
        return jsonify({'success': True, 'overview': data})

    @app.route('/api/admin/system')
    @role_required('admin')
    def admin_system():
        disk = shutil.disk_usage('.')
        return jsonify({'success': True, 'system': {
            'engines': {
                'rules': len(threat_scoring.STATIC_RULES),
                'virustotal': virustotal.enabled,
                'email': not email_alerter.demo_mode,
            },
            'detectors': engines.status(),
            'storage': {
                'samples': folder_usage(upload_dir),
                'quarantine': folder_usage(quarantine_dir),
                'reports': folder_usage(reports_dir),
                'database': {'files': 1, 'bytes': dbapi.size()},
            },
            'disk': {'total': disk.total, 'free': disk.free},
        }})
