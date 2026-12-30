from flask import Flask, abort, request, jsonify, redirect, send_from_directory, session
import json
import hmac
from datetime import datetime
import os
import logging
import sys
import codecs
import platform
import re
import secrets
from functools import wraps

from werkzeug.middleware.proxy_fix import ProxyFix

import analysis
import dbapi
import jobs
import monitoring
from analysis import (
    UPLOAD_DIR, FileAnalyzer, audit_logger, email_alerter, pdf_generator, quarantine_manager, remove_old_samples,
    sample_path, virustotal)  # noqa: F401 - test dùng server.FileAnalyzer
from config import PRODUCTION, QUEUE_MODE, read_secret
from database import LOCKED, db
from email_alerter import DEFAULT_ALERT_CONFIG
from ioc_extractor import IOCExtractor
from paypal_api import PayPalAPI
from portals import only_mine, register_portals
from security import (
    MAX_FILE_SIZE, emails, init_security, login_by_account, login_by_ip, password_checks, server_error, too_many)

# Cấu hình logging với UTF-8 encoding
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s',
    handlers=[
        logging.StreamHandler(codecs.getwriter('utf-8')(sys.stdout.buffer)),
    ] + ([] if PRODUCTION else [logging.FileHandler('app.log', encoding='utf-8')])  # production: Docker giữ nhật ký
)
logger = logging.getLogger(__name__)

# Khởi tạo Flask app với thư mục static
app = Flask(__name__, static_folder='static', static_url_path='')

def load_secret_key(path='.secret_key'):
    """Lấy khóa ký session từ biến môi trường, hoặc tự tạo một khóa ngẫu nhiên và lưu lại."""
    if read_secret('SECRET_KEY'):
        return read_secret('SECRET_KEY')
    if not os.path.exists(path):
        with open(path, 'w', encoding='utf-8') as key_file:
            key_file.write(secrets.token_hex(32))
    with open(path, encoding='utf-8') as key_file:
        return key_file.read().strip()

app.secret_key = load_secret_key()

# Cấu hình session - Không lưu vĩnh viễn (đóng browser = mất session)
app.config['SESSION_PERMANENT'] = False
app.config['PERMANENT_SESSION_LIFETIME'] = 3600  # 1 giờ nếu không đóng browser
app.config['SESSION_COOKIE_SECURE'] = PRODUCTION  # production luôn chạy sau HTTPS
app.config['SESSION_COOKIE_HTTPONLY'] = True  # Bảo mật cookie
app.config['SESSION_COOKIE_SAMESITE'] = 'Lax'  # Trang khác không gửi kèm cookie khi POST

if PRODUCTION:
    # Nginx ghi đè các header này, nên chỉ tin đúng một lớp proxy
    app.wsgi_app = ProxyFix(app.wsgi_app, x_for=1, x_proto=1, x_host=1)

monitoring.init_monitoring(app)  # đăng ký trước để đo cả những yêu cầu bị chặn
init_security(app)

# Khởi tạo PayPalAPI (lazy loading)
paypal = None

def get_paypal():
    global paypal
    if paypal is None:
        try:
            paypal = PayPalAPI()
            logger.info("PayPal API initialized successfully")
        except Exception as e:
            logger.error(f"Failed to initialize PayPal API: {str(e)}")
            logger.warning("Server will run without PayPal integration")
    return paypal

# Khởi tạo các modules mới
ioc_extractor = IOCExtractor()

logger.info("All security modules initialized successfully")

def get_db():
    return dbapi.connect()

VALID_ROLES = ['admin', 'analyst', 'viewer']
STAFF_ROLES = ('admin', 'analyst')

@app.before_request
def refresh_session_user():
    """Đọc lại vai trò từ database, để đổi quyền hoặc xóa tài khoản có hiệu lực ngay."""
    if request.endpoint == 'static' or 'user_id' not in session:
        return
    user = db.get_user_by_id(session['user_id'])
    if not user or not hmac.compare_digest(session.get('fingerprint', ''), user['fingerprint']):
        session.clear()  # tài khoản đã bị xóa, hoặc mật khẩu đã đổi từ sau lần đăng nhập này
        return
    session['username'] = user['username']
    session['email'] = user['email'] or ''
    session['role'] = user['role']

def login_required(view):
    @wraps(view)
    def wrapper(*args, **kwargs):
        if 'user_id' not in session:
            return jsonify({'success': False, 'error': 'Unauthorized'}), 401
        return view(*args, **kwargs)
    return wrapper

def role_required(*roles):
    def decorator(view):
        @wraps(view)
        @login_required
        def wrapper(*args, **kwargs):
            if session.get('role') not in roles:
                return jsonify({'success': False, 'error': 'Forbidden'}), 403
            return view(*args, **kwargs)
        return wrapper
    return decorator

def get_accessible_analysis(analysis_id):
    """Lấy bản ghi phân tích nếu người dùng là chủ sở hữu hoặc là admin/analyst."""
    try:
        row = db.get_analysis(int(analysis_id))
    except (TypeError, ValueError):
        return None
    if row and (row['user_id'] == session.get('user_id') or session.get('role') in STAFF_ROLES):
        return row
    return None

def parse_analysis_result(raw):
    """Một số bản ghi cũ lưu chữ thường thay vì JSON."""
    try:
        return json.loads(raw)
    except (TypeError, ValueError):
        return {'message': raw}

def can_access_report(filename, mine=False):
    """Admin/analyst xem mọi báo cáo; người khác chỉ xem báo cáo do mình tạo."""
    if session.get('role') in STAFF_ROLES and not mine:
        return True
    conn = get_db()
    row = conn.execute(
        "SELECT 1 FROM audit_logs WHERE action_type = 'REPORT_GENERATION' AND resource_id = ? AND user_id = ?",
        (filename, session.get('user_id'))).fetchone()
    conn.close()
    return row is not None

@app.route('/login')
@app.route('/login.html')
def login_page():
    # Nếu đã đăng nhập thì chuyển về trang chủ
    if 'user_id' in session:
        return redirect('/')
    return send_from_directory('static', 'login.html')

@app.route('/register')
@app.route('/register.html')
def register_page():
    # Nếu đã đăng nhập thì chuyển về trang chủ
    if 'user_id' in session:
        return redirect('/')
    return send_from_directory('static', 'register.html')

@app.route('/api/login', methods=['POST'])
def login():
    data = request.get_json(silent=True) or {}
    username_or_email = data.get('username') or data.get('email')  # Hỗ trợ cả username và email
    password = data.get('password')
    
    if not isinstance(username_or_email, str) or not isinstance(password, str) or not username_or_email or not password:
        return jsonify({'success': False, 'message': 'Vui lòng nhập tên đăng nhập và mật khẩu'}), 400
    
    ip_address = request.remote_addr
    user_agent = request.headers.get('User-Agent', '')
    
    # Lấy lượt trước khi kiểm tra mật khẩu, để nhiều yêu cầu gửi cùng lúc không vượt được giới hạn
    account_key = (username_or_email.strip().lower(), ip_address)
    wait = login_by_account.take(account_key)
    if not wait:
        wait = login_by_ip.take(ip_address)
        if wait:
            login_by_account.refund(account_key)
    if wait:
        logger.warning(f"Login blocked for '{username_or_email}' from {ip_address}: too many attempts")
        return too_many(wait)
    
    user = db.verify_user(username_or_email, password)
    if user:
        login_by_account.reset(account_key)
        login_by_ip.refund(ip_address)
    if user and data.get('portal') == 'admin' and user['role'] != 'admin':
        audit_logger.log_login(user_id=user['id'], username=username_or_email, ip_address=ip_address,
                               user_agent=user_agent, success=False)
        return jsonify({'success': False, 'message': 'Tài khoản này không có quyền quản trị'}), 403
    if user:
        # Xóa session cũ trước (nếu có)
        session.clear()
        
        # Lưu thông tin người dùng vào session (bao gồm email)
        session.permanent = False  # Session hết hạn khi đóng browser
        session['user_id'] = user['id']
        session['username'] = user['username']
        session['email'] = user.get('email', '')  # Lưu email vào session
        session['role'] = user['role']
        session['fingerprint'] = db.get_user_by_id(user['id'])['fingerprint']
        
        # Log successful login
        audit_logger.log_login(
            user_id=user['id'],
            username=username_or_email,
            ip_address=ip_address,
            user_agent=user_agent,
            success=True
        )
        
        logger.info(f"User '{username_or_email}' (email: {user.get('email', 'N/A')}) logged in from {ip_address}")
        
        return jsonify({
            'success': True,
            'user': user,
            'message': f'Welcome! Analysis reports will be sent to {user.get("email", "your email")}'
        })
    
    # Log failed login attempt
    audit_logger.log_login(
        user_id=None,
        username=username_or_email,
        ip_address=ip_address,
        user_agent=user_agent,
        success=False
    )
    
    logger.warning(f"Failed login attempt for '{username_or_email}' from {ip_address}")
    
    return jsonify({
        'success': False,
        'message': 'Tên đăng nhập hoặc mật khẩu không đúng'
    }), 401

@app.route('/api/logout', methods=['POST'])
def logout():
    # Log logout
    if 'user_id' in session and 'username' in session:
        audit_logger.log_logout(
            user_id=session['user_id'],
            username=session['username'],
            ip_address=request.remote_addr
        )
        logger.info(f"User '{session['username']}' logged out")
    
    # Xóa session
    session.clear()
    return jsonify({'success': True})

@app.route('/api/analysis/log', methods=['POST'])
@login_required
def log_analysis():
    data = request.get_json()
    user_id = session['user_id']
    file_name = data.get('fileName')
    file_size = data.get('fileSize')
    analysis_result = json.dumps(data.get('analysisResult'))
    
    db.log_analysis(user_id, file_name, file_size, analysis_result)
    return jsonify({'success': True})

@app.route('/api/analysis/logs', methods=['GET'])
@login_required
def get_logs():
    user_id = session['user_id'] if only_mine() else request.args.get('userId', type=int)
    logs = db.get_analysis_logs(user_id)
    
    formatted_logs = []
    for log in logs:
        formatted_logs.append({
            'id': log[0],
            'userId': log[1],
            'fileName': log[2],
            'fileSize': log[3],
            'analysisResult': parse_analysis_result(log[4]),
            'createdAt': log[5],
            'username': log[6],
            'fullName': log[7]
        })
    
    return jsonify({
        'success': True,
        'logs': formatted_logs
    })

@app.route('/api/register', methods=['POST'])
def register():
    data = request.get_json()
    
    # Kiểm tra dữ liệu đầu vào
    required_fields = ['username', 'email', 'password', 'full_name']
    for field in required_fields:
        if field not in data:
            return jsonify({'error': f'Thiếu trường {field}'}), 400
    
    username = data['username']
    email = data['email']
    password = data['password']
    full_name = data['full_name']
    # Tự đăng ký luôn là viewer; chỉ admin mới được tạo tài khoản với vai trò khác
    role = data.get('role', 'viewer') if session.get('role') == 'admin' else 'viewer'
    
    # Validate email format
    import re
    email_regex = r'^[a-zA-Z0-9._%+-]+@[a-zA-Z0-9.-]+\.[a-zA-Z]{2,}$'
    if not re.match(email_regex, email):
        return jsonify({'error': 'Email không hợp lệ'}), 400
    
    # Kiểm tra độ dài username và password
    if len(username) < 4:
        return jsonify({'error': 'Username phải có ít nhất 4 ký tự'}), 400
    if len(password) < 6:
        return jsonify({'error': 'Password phải có ít nhất 6 ký tự'}), 400
    
    # Kiểm tra vai trò hợp lệ
    if role not in VALID_ROLES:
        return jsonify({'error': 'Vai trò không hợp lệ'}), 400
    
    conn = get_db()
    cursor = conn.cursor()
    
    try:
        # Kiểm tra username đã tồn tại chưa
        cursor.execute('SELECT id FROM users WHERE username = ? OR email = ?', (username, email))
        if cursor.fetchone():
            return jsonify({'error': 'Username hoặc Email đã tồn tại'}), 400
        
        # Mã hóa password
        hashed_password = db.hash_password(password)
        
        # Thêm người dùng mới
        cursor.execute('''
        INSERT INTO users (username, email, password, full_name, role)
        VALUES (?, ?, ?, ?, ?)
        ''', (username, email, hashed_password, full_name, role))
        
        conn.commit()
        return jsonify({
            'message': 'Đăng ký thành công',
            'info': f'Analysis reports will be sent to {email}'
        }), 201
        
    except Exception as e:
        return server_error(e)
    finally:
        conn.close()

@app.route('/api/analysis/logs/<int:analysis_id>', methods=['GET'])
@login_required
def get_log(analysis_id):
    row = get_accessible_analysis(analysis_id)
    if not row:
        return jsonify({'success': False, 'error': 'Không tìm thấy lần phân tích này'}), 404
    owner = db.get_user_by_id(row['user_id'])
    return jsonify({'success': True, 'log': {
        'id': row['id'],
        'fileName': row['file_name'],
        'createdAt': row['created_at'],
        'username': owner['username'] if owner else None,
        'analysisResult': parse_analysis_result(row['analysis_result']),
        'sampleAvailable': os.path.exists(sample_path(analysis_id))
    }})

@app.route('/api/account/password', methods=['POST'])
@login_required
def change_password():
    data = request.get_json(silent=True) or {}
    current, new = data.get('current'), data.get('new')
    if not isinstance(current, str) or not isinstance(new, str):
        return jsonify({'success': False, 'error': 'Vui lòng nhập đủ hai mật khẩu'}), 400
    wait = password_checks.take(session['user_id'])
    if wait:
        return too_many(wait)
    if not db.verify_user(session['username'], current):
        return jsonify({'success': False, 'error': 'Mật khẩu hiện tại không đúng'}), 400
    password_checks.reset(session['user_id'])
    if len(new) < 6:
        return jsonify({'success': False, 'error': 'Mật khẩu mới phải có ít nhất 6 ký tự'}), 400
    conn = get_db()
    conn.execute('UPDATE users SET password = ? WHERE id = ?', (db.hash_password(new), session['user_id']))
    conn.commit()
    conn.close()
    session['fingerprint'] = db.get_user_by_id(session['user_id'])['fingerprint']  # giữ phiên này, các phiên khác hết hiệu lực
    audit_logger.log_user_management(
        session['user_id'], session['username'], 'changed password of', session['username'], request.remote_addr)
    return jsonify({'success': True})

@app.route('/delete_user/<int:user_id>', methods=['DELETE'])
@role_required('admin')
def delete_user(user_id):
    try:
        if user_id == session['user_id']:
            return jsonify({'success': False, 'error': 'Không thể tự xóa tài khoản của mình'}), 400
        user = db.get_user_by_id(user_id)
        if not user:
            return jsonify({'success': False, 'error': 'Không tìm thấy người dùng'}), 404
        
        # Xóa khỏi database
        conn = get_db()
        conn.execute('DELETE FROM users WHERE id = ?', (user_id,))
        conn.commit()
        conn.close()
        
        audit_logger.log_user_management(
            session['user_id'], session['username'], 'deleted', user['username'], request.remote_addr)
        return jsonify({'success': True})
    except Exception as e:
        return server_error(e)

@app.route('/api/users', methods=['GET'])
@role_required('admin')
def list_users():
    conn = get_db()
    rows = conn.execute('''SELECT u.id, u.username, u.email, u.full_name, u.role, u.created_at, u.password = ? AS locked,
        (SELECT COUNT(*) FROM analysis_logs l WHERE l.user_id = u.id) AS analyses,
        (SELECT MAX(created_at) FROM audit_logs a WHERE a.user_id = u.id AND a.action_type = 'LOGIN' AND a.status = 'SUCCESS') AS last_login
        FROM users u ORDER BY u.id''', (LOCKED,)).fetchall()
    conn.close()
    return jsonify({'success': True, 'users': [dict(row) for row in rows]})

@app.route('/api/users/<int:user_id>/role', methods=['POST'])
@role_required('admin')
def change_user_role(user_id):
    role = (request.get_json(silent=True) or {}).get('role')
    if role not in VALID_ROLES:
        return jsonify({'success': False, 'error': 'Vai trò không hợp lệ'}), 400
    if user_id == session['user_id']:
        return jsonify({'success': False, 'error': 'Không thể tự đổi vai trò của mình'}), 400
    user = db.get_user_by_id(user_id)
    if not user:
        return jsonify({'success': False, 'error': 'Không tìm thấy người dùng'}), 404
    
    conn = get_db()
    conn.execute('UPDATE users SET role = ? WHERE id = ?', (role, user_id))
    conn.commit()
    conn.close()
    audit_logger.log_user_management(
        session['user_id'], session['username'], f'set role {role} for', user['username'], request.remote_addr)
    return jsonify({'success': True})

@app.route('/api/users/<int:user_id>/password', methods=['POST'])
@role_required('admin')
def reset_user_password(user_id):
    """Tạo mật khẩu ngẫu nhiên cho tài khoản khác. Mật khẩu chỉ trả về một lần, không ghi vào nhật ký."""
    if user_id == session['user_id']:
        return jsonify({'success': False, 'error': 'Đổi mật khẩu của chính mình ở trang Tài khoản'}), 400
    user = db.get_user_by_id(user_id)
    if not user:
        return jsonify({'success': False, 'error': 'Không tìm thấy người dùng'}), 404
    
    alphabet = 'abcdefghjkmnpqrstuvwxyzABCDEFGHJKLMNPQRSTUVWXYZ23456789'  # bỏ các ký tự dễ đọc nhầm
    password = ''.join(secrets.choice(alphabet) for _ in range(12))
    conn = get_db()
    conn.execute('UPDATE users SET password = ? WHERE id = ?', (db.hash_password(password), user_id))
    conn.commit()
    conn.close()
    audit_logger.log_user_management(
        session['user_id'], session['username'], 'reset password of', user['username'], request.remote_addr)
    response = jsonify({'success': True, 'username': user['username'], 'password': password})
    response.headers['Cache-Control'] = 'no-store'
    return response

@app.route('/api/create-order', methods=['POST'])
def create_order():
    try:
        # Kiểm tra đăng nhập
        if 'user_id' not in session:
            return jsonify({'error': 'Unauthorized'}), 401
            
        # Lấy thông tin file từ request
        file = request.files.get('file')
        if not file:
            return jsonify({'error': 'No file provided'}), 400
            
        # Kiểm tra kích thước file (giới hạn 10MB)
        file.seek(0, os.SEEK_END)
        if file.tell() > MAX_FILE_SIZE:
            abort(413)
        file.seek(0)

        # Bỏ phần thư mục trong tên file để không thể ghi ra ngoài thư mục tạm
        file.filename = re.split(r'[\\/]', file.filename or '')[-1]
        file.filename = re.sub(r'[<>:"|?*\x00-\x1f]', '_', file.filename).strip(' .') or 'unknown_file'
        
        full = jobs.room(session['user_id'])
        if full:
            message = ('Bạn đang có nhiều file chờ phân tích. Vui lòng đợi các file này xong' if full == 'user'
                       else 'Hệ thống đang quá tải. Vui lòng thử lại sau vài phút')
            return jsonify({'success': False, 'error': message}), 429 if full == 'user' else 503

        # PayPal không bắt buộc: chưa cấu hình hoặc lỗi thì vẫn phân tích
        pp = get_paypal()
        order = pp.create_order() if pp else {}
        if not order.get('success'):
            order = {'success': False, 'order_id': None, 'status': 'SKIPPED'}
        extra = {'paypal_order': {key: order.get(key) for key in ('order_id', 'status')}}

        data = file.read()
        job = analysis.submit(session['user_id'], file.filename, data, request.remote_addr, extra,
                              worker=None if QUEUE_MODE else 'web')
        if QUEUE_MODE:
            return jsonify({'success': True, 'analysis_id': job['analysis_id'], 'status': 'queued'}), 202

        remove_old_samples()
        if analysis.run_job(job, data) != 'done':
            return jsonify({'success': False, 'error': analysis.BROKEN}), 500
        return jsonify({
            'success': True,
            'analysis_id': job['analysis_id'],
            'status': 'completed',
            'analysis_result': parse_analysis_result(db.get_analysis(job['analysis_id'])['analysis_result']),
            'paypal_order': order
        })
    except Exception as e:
        return server_error(e)

@app.route('/api/analyze', methods=['POST'])
@login_required
def analyze_file():
    try:
        data = request.get_json()
        analysis_id = data.get('analysis_id')
        
        if not analysis_id:
            return jsonify({'error': 'Missing analysis_id'}), 400
            
        # Lấy thông tin phân tích từ database
        analysis = get_accessible_analysis(analysis_id)
        
        if not analysis:
            return jsonify({'error': 'Analysis not found'}), 404
            
        # Lấy kết quả phân tích từ database
        analysis_result = parse_analysis_result(analysis['analysis_result'])
        
        # Trả về kết quả phân tích
        return jsonify({
            'success': True,
            'analysis_result': analysis_result
        })
        
    except Exception as e:
        return server_error(e)

@app.route('/api/analysis/status/<analysis_id>', methods=['GET'])
@login_required
def get_analysis_status(analysis_id):
    """Trạng thái thật của một lượt phân tích: queued, processing, completed hoặc failed."""
    row = get_accessible_analysis(analysis_id)
    if not row:
        return jsonify({'success': False, 'error': 'Không tìm thấy lần phân tích này'}), 404
    job = jobs.of_analysis(row['id'])
    if not job:  # bản ghi có từ trước khi có hàng đợi
        return jsonify({'success': True, 'status': 'completed'})
    status = {'running': 'processing', 'done': 'completed'}.get(job['status'], job['status'])
    return jsonify({'success': True, 'status': status, 'note': job['note'], 'attempts': job['attempts'],
                    'ahead': job.get('ahead', 0)})

@app.route('/api/confirm-payment', methods=['POST'])
@login_required
def confirm_payment():
    try:
        data = request.get_json()
        order_id = data.get('order_id')
        analysis_id = data.get('analysis_id')
        
        if not order_id or not analysis_id:
            return jsonify({'error': 'Missing order_id or analysis_id'}), 400
        
        if not get_accessible_analysis(analysis_id):
            return jsonify({'error': 'Analysis not found'}), 404
        
        pp = get_paypal()
        if not pp:
            return jsonify({'error': 'PayPal not available'}), 503
            
        # Xác nhận thanh toán với PayPal
        capture_result = pp.capture_payment(order_id)
        
        if capture_result['status'] == 'COMPLETED':
            # Cập nhật trạng thái phân tích
            db.update_analysis_status(analysis_id, 'completed')
            
            return jsonify({
                'success': True,
                'message': 'Payment completed successfully'
            })
        else:
            return jsonify({
                'error': 'Payment not completed'
            }), 400
            
    except Exception as e:
        return server_error(e)

@app.route('/<path:path>')
def serve_static(path):
    return send_from_directory('static', path)

# ===== CÁC API ENDPOINTS MỚI =====

@app.route('/api/download-pdf/<report_filename>', methods=['GET'])
def download_pdf(report_filename):
    """Download báo cáo PDF"""
    try:
        # Kiểm tra authentication
        if 'user_id' not in session:
            return jsonify({'error': 'Unauthorized'}), 401
        
        # Security: chỉ cho phép tên file an toàn
        if not report_filename.endswith('.pdf') or '/' in report_filename or '\\' in report_filename:
            return jsonify({'error': 'Invalid filename'}), 400
        
        reports_dir = os.path.abspath(pdf_generator.output_dir)
        file_path = os.path.join(reports_dir, report_filename)
        
        if not os.path.exists(file_path) or not can_access_report(report_filename):
            return jsonify({'error': 'File not found'}), 404
        
        return send_from_directory(reports_dir, report_filename, as_attachment=True)
        
    except Exception as e:
        return server_error(e)


@app.route('/api/list-reports', methods=['GET'])
def list_reports():
    """List all available PDF reports"""
    try:
        # Kiểm tra authentication
        if 'user_id' not in session:
            return jsonify({'error': 'Unauthorized'}), 401
        
        reports_dir = os.path.abspath(pdf_generator.output_dir)
        
        if not os.path.exists(reports_dir):
            return jsonify({'reports': []})
        
        # Get all PDF files
        pdf_files = []
        for filename in os.listdir(reports_dir):
            if filename.endswith('.pdf') and can_access_report(filename, only_mine()):
                file_path = os.path.join(reports_dir, filename)
                file_stat = os.stat(file_path)
                pdf_files.append({
                    'filename': filename,
                    'size': file_stat.st_size,
                    'created': datetime.fromtimestamp(file_stat.st_ctime).isoformat()
                })
        
        # Sort by created time (newest first)
        pdf_files.sort(key=lambda x: x['created'], reverse=True)
        
        return jsonify({
            'success': True,
            'reports': pdf_files,
            'count': len(pdf_files)
        })
        
    except Exception as e:
        return server_error(e)


# ===== EMAIL REPORT API =====
@app.route('/api/send-report-email/<int:analysis_id>', methods=['POST'])
def send_report_email_api(analysis_id):
    """
    API để gửi lại báo cáo phân tích qua email
    User có thể request gửi lại báo cáo nếu cần
    """
    try:
        # Kiểm tra đăng nhập
        if 'user_id' not in session:
            return jsonify({'error': 'Unauthorized'}), 401
        
        # Lấy email từ request hoặc session
        data = request.get_json(silent=True) or {}
        recipient_email = data.get('email') or session.get('email')
        
        if not recipient_email:
            # Lấy từ database nếu không có trong session
            user_info = db.get_user_by_id(session.get('user_id'))
            if user_info:
                recipient_email = user_info.get('email', '')
        
        if not recipient_email:
            return jsonify({'error': 'Email not provided'}), 400
        
        # Lấy thông tin analysis từ database
        conn = get_db()
        cursor = conn.cursor()
        cursor.execute('''
            SELECT file_name, file_size, analysis_result 
            FROM analysis_logs 
            WHERE id = ? AND user_id = ?
        ''', (analysis_id, session.get('user_id')))
        
        result = cursor.fetchone()
        conn.close()
        
        if not result:
            return jsonify({'error': 'Analysis not found'}), 404
        
        file_name = result['file_name']
        analysis_result = parse_analysis_result(result['analysis_result'])
        if 'threat_level' not in analysis_result:
            return jsonify({'error': 'Lượt này chưa có kết quả để gửi'}), 409
        
        # Tìm PDF report nếu có
        pdf_path = None
        if analysis_result.get('pdf_report', {}).get('generated'):
            # Chỉ lấy tên file, vì đường dẫn đã lưu có thể đến từ máy khác
            pdf_path = os.path.join(pdf_generator.output_dir, analysis_result['pdf_report']['filename'])
        
        wait = emails.take(session['user_id'])
        if wait:
            return too_many(wait)
        
        # Gửi email
        logger.info(f"Sending report email to {recipient_email} for analysis #{analysis_id}")
        
        try:
            success = email_alerter.send_report_email(
                recipient_email=recipient_email,
                analysis_result=analysis_result,
                file_name=file_name,
                pdf_path=pdf_path
            )
            
            if success:
                # Log action
                audit_logger.log_action(
                    action_type='EMAIL_REPORT_SENT',
                    action_description=f"Report for '{file_name}' sent to {recipient_email}",
                    user_id=session.get('user_id'),
                    username=session.get('username', 'Unknown'),
                    resource_type='ANALYSIS',
                    resource_id=str(analysis_id),
                    ip_address=request.remote_addr,
                    status='SUCCESS'
                )
                
                return jsonify({
                    'success': True,
                    'message': f'Report sent successfully to {recipient_email}',
                    'email': recipient_email
                })
            else:
                return jsonify({
                    'success': False,
                    'error': 'Failed to send email'
                }), 500
                
        except Exception as e:
            return server_error(e)
            
    except Exception as e:
        return server_error(e)


@app.route('/api/user/update-email', methods=['POST'])
def update_user_email():
    """
    API để user cập nhật email của mình
    """
    try:
        # Kiểm tra đăng nhập
        if 'user_id' not in session:
            return jsonify({'error': 'Unauthorized'}), 401
        
        data = request.get_json()
        new_email = data.get('email')
        
        if not new_email:
            return jsonify({'error': 'Email is required'}), 400
        
        # Validate email format
        import re
        email_regex = r'^[a-zA-Z0-9._%+-]+@[a-zA-Z0-9.-]+\.[a-zA-Z]{2,}$'
        if not re.match(email_regex, new_email):
            return jsonify({'error': 'Invalid email format'}), 400
        
        # Update email in database
        conn = get_db()
        cursor = conn.cursor()
        
        try:
            cursor.execute('''
                UPDATE users 
                SET email = ? 
                WHERE id = ?
            ''', (new_email, session.get('user_id')))
            
            conn.commit()
            
            # Update session
            session['email'] = new_email
            
            # Log action
            audit_logger.log_action(
                action_type='USER_UPDATE_EMAIL',
                action_description=f"Email updated to {new_email}",
                user_id=session.get('user_id'),
                username=session.get('username', 'Unknown'),
                resource_type='USER',
                resource_id=str(session.get('user_id')),
                ip_address=request.remote_addr,
                status='SUCCESS'
            )
            
            return jsonify({
                'success': True,
                'message': 'Email updated successfully',
                'email': new_email
            })
            
        except dbapi.IntegrityError:
            return jsonify({'error': 'Email already in use'}), 400
        finally:
            conn.close()
            
    except Exception as e:
        return server_error(e)


@app.route('/api/check-auth', methods=['GET'])
def check_auth():
    """
    API để kiểm tra trạng thái authentication
    """
    if 'user_id' in session:
        return jsonify({
            'authenticated': True,
            'user_id': session.get('user_id'),
            'username': session.get('username'),
            'email': session.get('email', ''),
            'role': session.get('role')
        })
    else:
        return jsonify({
            'authenticated': False
        })

@app.route('/api/test-email', methods=['POST'])
def test_email_api():
    """API để test cấu hình email"""
    try:
        # Kiểm tra đăng nhập
        if 'user_id' not in session:
            return jsonify({'error': 'Unauthorized'}), 401
        
        data = request.get_json()
        test_email = data.get('email') or session.get('email')
        
        if not test_email:
            return jsonify({
                'success': False,
                'error': 'No email address provided'
            }), 400
        
        wait = emails.take(session['user_id'])
        if wait:
            return too_many(wait)
        
        # Tạo test analysis result
        test_result = {
            'threat_level': 50,
            'is_malicious': False,
            'details': {
                'file_size': 1024,
                'file_type': 'text/plain',
                'sandbox_analysis': {
                    'network_activity': False,
                    'detected_threats': []
                }
            }
        }
        
        logger.info(f"Sending test email to {test_email}...")
        
        # Gửi test email
        success = email_alerter.send_report_email(
            recipient_email=test_email,
            analysis_result=test_result,
            file_name='test_email.txt',
            pdf_path=None
        )
        
        if success:
            return jsonify({
                'success': True,
                'message': f'Test email sent successfully to {test_email}',
                'demo_mode': email_alerter.demo_mode
            })
        else:
            return jsonify({
                'success': False,
                'error': 'Failed to send test email',
                'demo_mode': email_alerter.demo_mode
            }), 500
            
    except Exception as e:
        return server_error(e)

@app.route('/api/email-config', methods=['GET'])
def get_email_config():
    """Lấy thông tin cấu hình email (không bao gồm password)"""
    try:
        # Kiểm tra đăng nhập
        if 'user_id' not in session:
            return jsonify({'error': 'Unauthorized'}), 401
        
        # Chỉ admin mới xem được config
        if session.get('role') != 'admin':
            return jsonify({'error': 'Forbidden - Admin only'}), 403
        
        return jsonify({
            'success': True,
            'config': {
                'smtp_server': email_alerter.smtp_server,
                'smtp_port': email_alerter.smtp_port,
                'sender_email': email_alerter.sender_email,
                'use_tls': email_alerter.use_tls,
                'demo_mode': email_alerter.demo_mode,
                'alert_threshold': DEFAULT_ALERT_CONFIG['alert_threshold']
            }
        })
        
    except Exception as e:
        return server_error(e)

@app.route('/api/audit-logs', methods=['GET'])
def get_audit_logs():
    """Lấy audit logs (Admin only)"""
    try:
        # Kiểm tra authentication và authorization
        if 'user_id' not in session:
            return jsonify({'error': 'Unauthorized'}), 401
        
        if session.get('role') not in ['admin', 'analyst']:
            return jsonify({'error': 'Forbidden - Admin or Analyst only'}), 403
        
        # Lấy parameters
        user_id = request.args.get('user_id', type=int)
        action_type = request.args.get('action_type')
        start_date = request.args.get('start_date')
        end_date = request.args.get('end_date')
        limit = request.args.get('limit', default=100, type=int)
        offset = request.args.get('offset', default=0, type=int)
        
        # Lấy logs
        logs = audit_logger.get_logs(
            user_id=user_id,
            action_type=action_type,
            start_date=start_date,
            end_date=end_date,
            limit=limit,
            offset=offset
        )
        
        return jsonify({
            'success': True,
            'logs': logs,
            'count': len(logs)
        })
        
    except Exception as e:
        return server_error(e)

@app.route('/api/audit-statistics', methods=['GET'])
def get_audit_statistics():
    """Lấy thống kê audit logs (Admin only)"""
    try:
        # Kiểm tra authentication và authorization
        if 'user_id' not in session:
            return jsonify({'error': 'Unauthorized'}), 401
        
        if session.get('role') != 'admin':
            return jsonify({'error': 'Forbidden - Admin only'}), 403
        
        # Lấy parameters
        start_date = request.args.get('start_date')
        end_date = request.args.get('end_date')
        
        # Lấy statistics
        stats = audit_logger.get_statistics(
            start_date=start_date,
            end_date=end_date
        )
        
        return jsonify({
            'success': True,
            'statistics': stats
        })
        
    except Exception as e:
        return server_error(e)

@app.route('/api/virustotal-check', methods=['POST'])
def virustotal_check():
    """Kiểm tra file hash với VirusTotal"""
    try:
        # Kiểm tra authentication
        if 'user_id' not in session:
            return jsonify({'error': 'Unauthorized'}), 401
        
        data = request.get_json()
        file_hash = data.get('hash')
        
        if not file_hash:
            return jsonify({'error': 'Missing hash parameter'}), 400
        
        if not virustotal.enabled:
            return jsonify({'error': 'Chưa cấu hình VirusTotal'}), 503
        if not re.fullmatch(r'[0-9a-fA-F]{32}|[0-9a-fA-F]{40}|[0-9a-fA-F]{64}', str(file_hash)):
            return jsonify({'error': 'Mã băm không hợp lệ'}), 400
        result = virustotal.check_file_hash(file_hash)
        
        return jsonify({
            'success': True,
            'result': result
        })
        
    except Exception as e:
        return server_error(e)

@app.route('/api/extract-iocs', methods=['POST'])
def extract_iocs():
    """Trích xuất IOCs từ text content"""
    try:
        # Kiểm tra authentication
        if 'user_id' not in session:
            return jsonify({'error': 'Unauthorized'}), 401
        
        data = request.get_json()
        content = data.get('content')
        
        if not content:
            return jsonify({'error': 'Missing content parameter'}), 400
        
        iocs = ioc_extractor.extract_all(content)
        
        return jsonify({
            'success': True,
            'iocs': iocs
        })
        
    except Exception as e:
        return server_error(e)

@app.route('/api/system-info', methods=['GET'])
def get_system_info():
    """Lấy thông tin hệ thống (Admin only)"""
    try:
        # Kiểm tra authentication và authorization
        if 'user_id' not in session:
            return jsonify({'error': 'Unauthorized'}), 401
        
        if session.get('role') != 'admin':
            return jsonify({'error': 'Forbidden - Admin only'}), 403
        
        # Lấy thông tin hệ thống
        info = {
            'platform': platform.system(),
            'platform_release': platform.release(),
            'platform_version': platform.version(),
            'architecture': platform.machine(),
            'processor': platform.processor(),
            'python_version': platform.python_version(),
            'modules_loaded': {
                'virustotal': virustotal.enabled,
                'ioc_extractor': ioc_extractor is not None,
                'email_alerter': email_alerter is not None,
                'pdf_generator': pdf_generator is not None,
                'audit_logger': audit_logger is not None,
                'quarantine_manager': quarantine_manager is not None,
                'paypal': get_paypal() is not None
            }
        }
        
        return jsonify({
            'success': True,
            'info': info
        })
        
    except Exception as e:
        return server_error(e)

# ===== QUARANTINE MANAGEMENT ENDPOINTS =====

@app.route('/api/quarantine/list', methods=['GET'])
def get_quarantine_list():
    """Lấy danh sách file đã cách ly"""
    try:
        # Kiểm tra authentication
        if 'user_id' not in session:
            return jsonify({'error': 'Unauthorized'}), 401
        
        # Get parameters
        status = request.args.get('status', 'quarantined')
        limit = request.args.get('limit', default=100, type=int)
        offset = request.args.get('offset', default=0, type=int)
        
        # Get quarantined files
        files = quarantine_manager.get_quarantined_files(
            status=status,
            limit=limit,
            offset=offset,
            user_id=session['user_id'] if only_mine() else None
        )
        
        # Không bao giờ trả mật khẩu file nén qua danh sách
        for quarantined in files:
            quarantined.pop('archive_password', None)
            quarantined.pop('original_path', None)
        
        return jsonify({
            'success': True,
            'files': files,
            'count': len(files)
        })
        
    except Exception as e:
        return server_error(e)

@app.route('/api/quarantine/statistics', methods=['GET'])
def get_quarantine_statistics():
    """Lấy thống kê quarantine"""
    try:
        # Kiểm tra authentication
        if 'user_id' not in session:
            return jsonify({'error': 'Unauthorized'}), 401
        
        stats = quarantine_manager.get_statistics(session['user_id'] if only_mine() else None)
        
        return jsonify({
            'success': True,
            'statistics': stats
        })
        
    except Exception as e:
        return server_error(e)

@app.route('/api/quarantine/restore/<int:quarantine_id>', methods=['POST'])
def restore_quarantine_file(quarantine_id):
    """Khôi phục file từ quarantine"""
    try:
        # Kiểm tra authentication
        if 'user_id' not in session:
            return jsonify({'error': 'Unauthorized'}), 401
        
        # Only admin and analyst can restore
        if session.get('role') not in ['admin', 'analyst']:
            return jsonify({'error': 'Forbidden - Admin or Analyst only'}), 403
        
        # Restore file
        result = quarantine_manager.restore_file(quarantine_id)
        
        # Log action
        if result['success']:
            audit_logger.log_action(
                action_type='QUARANTINE_RESTORE',
                action_description=f"User '{session['username']}' restored file from quarantine",
                user_id=session['user_id'],
                username=session['username'],
                resource_type='QUARANTINE',
                resource_id=str(quarantine_id),
                ip_address=request.remote_addr,
                status='SUCCESS'
            )
        
        return jsonify(result)
        
    except Exception as e:
        return server_error(e)

@app.route('/api/quarantine/delete/<int:quarantine_id>', methods=['DELETE'])
def delete_quarantine_file(quarantine_id):
    """Xóa vĩnh viễn file từ quarantine"""
    try:
        # Kiểm tra authentication
        if 'user_id' not in session:
            return jsonify({'error': 'Unauthorized'}), 401
        
        # Only admin can permanently delete
        if session.get('role') != 'admin':
            return jsonify({'error': 'Forbidden - Admin only'}), 403
        
        # Delete file
        result = quarantine_manager.delete_permanently(quarantine_id)
        
        # Log action
        if result['success']:
            audit_logger.log_action(
                action_type='QUARANTINE_DELETE',
                action_description=f"User '{session['username']}' permanently deleted file from quarantine",
                user_id=session['user_id'],
                username=session['username'],
                resource_type='QUARANTINE',
                resource_id=str(quarantine_id),
                ip_address=request.remote_addr,
                status='SUCCESS'
            )
        
        return jsonify(result)
        
    except Exception as e:
        return server_error(e)

@app.route('/api/quarantine/auto', methods=['POST'])
@login_required
def auto_quarantine():
    """Cách ly file của một lần phân tích (nút "Cách ly" trên trang kết quả)"""
    try:
        try:
            analysis_id = int((request.get_json(silent=True) or {}).get('analysis_id'))
        except (TypeError, ValueError):
            return jsonify({'success': False, 'error': 'Thiếu analysis_id hợp lệ'}), 400
        
        analysis = get_accessible_analysis(analysis_id)
        if not analysis:
            return jsonify({'success': False, 'error': 'Không tìm thấy lần phân tích này'}), 404
        
        analysis_result = parse_analysis_result(analysis['analysis_result'])
        previous = analysis_result.get('quarantine') or {}
        if previous.get('success'):
            return jsonify({**previous, 'already_quarantined': True})
        
        path = sample_path(analysis_id)
        if not os.path.exists(path):
            return jsonify({
                'success': False,
                'error': 'File không còn được lưu trên máy chủ. Vui lòng phân tích lại.'
            }), 404
        
        result = quarantine_manager.quarantine_file(
            file_path=path,
            original_filename=analysis['file_name'],
            threat_level=analysis_result.get('threat_level', 0),
            threat_details={'analysis_id': analysis_id, 'manual': True},
            user_id=session['user_id'],
            username=session['username'],
            reason='Người dùng yêu cầu cách ly từ trang kết quả',
            compress_in_place=False
        )
        if not result.get('success'):
            return jsonify(result), 500
        
        analysis_result['quarantine'] = result
        db.update_analysis_result(analysis_id, json.dumps(analysis_result))
        audit_logger.log_action(
            action_type='QUARANTINE_MANUAL',
            action_description=f"User '{session['username']}' quarantined '{analysis['file_name']}'",
            user_id=session['user_id'],
            username=session['username'],
            resource_type='QUARANTINE',
            resource_id=str(result['quarantine_id']),
            ip_address=request.remote_addr,
            status='SUCCESS',
            details={'analysis_id': analysis_id}
        )
        return jsonify(result)
        
    except Exception as e:
        return server_error(e)

monitoring.register_api(app, role_required, audit_logger)
register_portals(
    app, role_required=role_required, get_db=get_db, virustotal=virustotal, email_alerter=email_alerter,
    upload_dir=UPLOAD_DIR, reports_dir=pdf_generator.output_dir, quarantine_dir=quarantine_manager.quarantine_dir)

if __name__ == '__main__':
    logger.info("Khởi động server...")
    logger.info("Server đang chạy tại http://localhost:8000")
    logger.info("=" * 60)
    logger.info("CÁC TÍNH NĂNG MỚI ĐÃ ĐƯỢC TÍCH HỢP:")
    logger.info("✅ VirusTotal API - Kiểm tra danh tiếng file")
    logger.info("✅ IOC Extraction - Trích xuất indicators of compromise")
    logger.info("✅ Email Alerts - Cảnh báo qua email cho threats cao")
    logger.info("✅ PDF Reports - Tạo báo cáo PDF chuyên nghiệp")
    logger.info("✅ Audit Logging - Ghi lại mọi hành động người dùng")
    logger.info("✅ Quarantine Manager - Cách ly mã độc tự động")
    logger.info("=" * 60)
    logger.info("QUARANTINE SETTINGS:")
    logger.info("📁 Quarantine Directory: quarantine/")
    logger.info("⚠️  Auto-quarantine threshold: Threat Level >= 70")
    logger.info("🔒 Files are encrypted when quarantined")
    logger.info("=" * 60)
    # Debug cho phép chạy lệnh trên máy chủ khi có lỗi, chỉ bật trên máy cá nhân lúc phát triển
    app.run(host='localhost', port=8000, debug=os.environ.get('BANKSECURE_DEBUG') == '1') 