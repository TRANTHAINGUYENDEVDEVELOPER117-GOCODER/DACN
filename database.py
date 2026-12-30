import hashlib
import json
import logging
import re

from werkzeug.security import check_password_hash, generate_password_hash

import dbapi
from config import PRODUCTION, read_secret

logger = logging.getLogger(__name__)

# Mật khẩu cũ băm SHA-256 không salt được bọc thêm scrypt ngay, rồi đổi hẳn sang scrypt khi người dùng đăng nhập
WRAPPED = 'sha256+'
LOCKED = '!'  # không mật khẩu nào khớp


def sha256(password):
    return hashlib.sha256(password.encode()).hexdigest()


def password_matches(stored, password):
    if stored.startswith(WRAPPED):
        return check_password_hash(stored[len(WRAPPED):], sha256(password))
    return stored != LOCKED and check_password_hash(stored, password)


def fingerprint(stored):
    """Lưu trong phiên đăng nhập. Đổi mật khẩu thì giá trị này đổi, các phiên cũ hết hiệu lực."""
    return sha256(stored)[:16]


DUMMY_HASH = generate_password_hash('khong-ai-dung-mat-khau-nay')


class Database:
    def __init__(self, db_file="banksecure.db"):
        self.db_file = db_file
        dbapi.wait_until_ready()
        self.init_db()

    def init_db(self):
        """Khởi tạo database và tạo bảng nếu chưa tồn tại"""
        conn = dbapi.connect(self.db_file)
        cursor = conn.cursor()

        # Tạo bảng users
        cursor.execute('''
        CREATE TABLE IF NOT EXISTS users (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            username TEXT UNIQUE NOT NULL,
            email TEXT UNIQUE,
            password TEXT NOT NULL,
            full_name TEXT NOT NULL,
            role TEXT NOT NULL,
            created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
        )
        ''')

        # Tạo bảng analysis_logs
        cursor.execute('''
        CREATE TABLE IF NOT EXISTS analysis_logs (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            user_id INTEGER,
            file_name TEXT NOT NULL,
            file_size INTEGER,
            analysis_result TEXT,
            created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
            FOREIGN KEY (user_id) REFERENCES users (id)
        )
        ''')

        # Auto-migration: Add email column if not exists
        if 'email' not in dbapi.columns(conn, 'users'):
            print("⚙️  Auto-migration: Adding email column...")
            try:
                cursor.execute("ALTER TABLE users ADD COLUMN email TEXT")
                # Update existing users with default emails
                cursor.execute("SELECT id, username FROM users")
                for user_id, username in cursor.fetchall():
                    cursor.execute("UPDATE users SET email = ? WHERE id = ?", 
                                  (f"{username}@banksecure.com", user_id))
                print("✓ Email column added and users updated!")
            except Exception as e:
                print(f"⚠️  Migration warning: {e}")

        # Thêm dữ liệu mẫu nếu bảng users trống
        cursor.execute("SELECT COUNT(*) FROM users")
        if cursor.fetchone()[0] == 0:
            if PRODUCTION:
                self.add_first_admin(cursor)
            else:
                self.add_sample_users(cursor)

        self.upgrade_passwords(cursor)

        conn.commit()
        conn.close()

    def add_first_admin(self, cursor):
        """Production không có tài khoản mẫu, chỉ một quản trị viên với mật khẩu lấy từ secret."""
        password = read_secret('ADMIN_PASSWORD')
        if len(password) < 12:
            raise SystemExit('ADMIN_PASSWORD phải có ít nhất 12 ký tự để tạo quản trị viên đầu tiên')
        cursor.execute('INSERT INTO users (username, email, password, full_name, role) VALUES (?, ?, ?, ?, ?)',
                       ('admin', read_secret('ADMIN_EMAIL') or None, self.hash_password(password), 'Quản trị viên', 'admin'))
        logger.info('Đã tạo quản trị viên đầu tiên: admin')

    def add_sample_users(self, cursor):
        """Thêm dữ liệu người dùng mẫu"""
        sample_users = [
            ('admin', 'admin@banksecure.com', 'admin123', 'Administrator', 'admin'),
            ('analyst', 'analyst@banksecure.com', 'analyst123', 'Security Analyst', 'analyst'),
            ('viewer', 'viewer@banksecure.com', 'viewer123', 'Viewer', 'viewer')
        ]
        
        for username, email, password, full_name, role in sample_users:
            hashed_password = self.hash_password(password)
            cursor.execute('''
            INSERT INTO users (username, email, password, full_name, role)
            VALUES (?, ?, ?, ?, ?)
            ''', (username, email, hashed_password, full_name, role))

    def hash_password(self, password):
        """Băm mật khẩu bằng scrypt, mỗi mật khẩu một salt"""
        return generate_password_hash(password)

    def upgrade_passwords(self, cursor):
        """Không để lại băm SHA-256 trần hoặc mật khẩu chữ thường trong database"""
        for user_id, stored in cursor.execute('SELECT id, password FROM users').fetchall():
            if stored == LOCKED or stored.startswith((WRAPPED, 'scrypt:')):
                continue
            if re.fullmatch(r'[0-9a-f]{64}', stored):
                upgraded = WRAPPED + generate_password_hash(stored)
            else:
                # Mật khẩu chữ thường do công cụ cũ ghi, vốn không đăng nhập được. Xóa đi, tài khoản cần được cấp lại
                upgraded = LOCKED
            cursor.execute('UPDATE users SET password = ? WHERE id = ? AND password = ?', (upgraded, user_id, stored))

    def verify_user(self, username_or_email, password):
        """Xác thực người dùng (có thể dùng username hoặc email)"""
        conn = dbapi.connect(self.db_file)
        cursor = conn.cursor()
        
        # Kiểm tra xem input là email hay username
        cursor.execute('''
        SELECT id, username, email, full_name, role, password
        FROM users
        WHERE username = ? OR email = ?
        ''', (username_or_email, username_or_email))
        
        rows = cursor.fetchall()
        user = next((row for row in rows if password_matches(row[5], password)), None)
        if not rows:
            password_matches(DUMMY_HASH, password)  # thời gian trả lời không cho biết tài khoản có tồn tại hay không
        elif user and user[5].startswith(WRAPPED):
            cursor.execute('UPDATE users SET password = ? WHERE id = ? AND password = ?',
                           (self.hash_password(password), user[0], user[5]))
            conn.commit()
        conn.close()
        
        if user:
            return {
                'id': user[0],
                'username': user[1],
                'email': user[2],
                'fullName': user[3],
                'role': user[4]
            }
        return None

    def add_user(self, username, email, password, full_name, role):
        """Thêm người dùng mới"""
        try:
            conn = dbapi.connect(self.db_file)
            cursor = conn.cursor()
            
            cursor.execute('''
            INSERT INTO users (username, email, password, full_name, role)
            VALUES (?, ?, ?, ?, ?)
            ''', (username, email, self.hash_password(password), full_name, role))
            
            conn.commit()
            conn.close()
            return True
        except dbapi.IntegrityError:
            return False
    
    def get_user_by_id(self, user_id):
        """Lấy thông tin user theo ID"""
        conn = dbapi.connect(self.db_file)
        cursor = conn.cursor()
        
        cursor.execute('''
        SELECT id, username, email, full_name, role, password
        FROM users
        WHERE id = ?
        ''', (user_id,))
        
        user = cursor.fetchone()
        conn.close()
        
        if user:
            return {
                'id': user[0],
                'username': user[1],
                'email': user[2],
                'fullName': user[3],
                'role': user[4],
                'fingerprint': fingerprint(user[5])
            }
        return None

    def log_analysis(self, user_id, file_name, file_size, analysis_result):
        """Ghi log phân tích"""
        conn = dbapi.connect(self.db_file)
        cursor = conn.cursor()
        
        cursor.execute('''
        INSERT INTO analysis_logs (user_id, file_name, file_size, analysis_result)
        VALUES (?, ?, ?, ?)
        ''', (user_id, file_name, file_size, analysis_result))
        
        analysis_id = cursor.lastrowid
        conn.commit()
        conn.close()
        return analysis_id

    def get_analysis(self, analysis_id):
        conn = dbapi.connect(self.db_file)
        row = conn.execute('SELECT * FROM analysis_logs WHERE id = ?', (analysis_id,)).fetchone()
        conn.close()
        return row

    def update_analysis_result(self, analysis_id, analysis_result):
        """Ghi đè kết quả phân tích (chuỗi JSON)"""
        conn = dbapi.connect(self.db_file)
        conn.execute('UPDATE analysis_logs SET analysis_result = ? WHERE id = ?', (analysis_result, analysis_id))
        conn.commit()
        conn.close()

    def get_analysis_logs(self, user_id=None):
        """Lấy lịch sử phân tích"""
        conn = dbapi.connect(self.db_file)
        cursor = conn.cursor()
        
        if user_id:
            cursor.execute('''
            SELECT l.*, u.username, u.full_name
            FROM analysis_logs l
            JOIN users u ON l.user_id = u.id
            WHERE l.user_id = ?
            ORDER BY l.created_at DESC
            ''', (user_id,))
        else:
            cursor.execute('''
            SELECT l.*, u.username, u.full_name
            FROM analysis_logs l
            LEFT JOIN users u ON l.user_id = u.id
            ORDER BY l.created_at DESC
            ''')
        
        logs = cursor.fetchall()
        conn.close()
        return logs

    def update_analysis_status(self, analysis_id, status):
        """Cập nhật trạng thái phân tích"""
        conn = dbapi.connect(self.db_file)
        cursor = conn.cursor()
        
        # Lấy kết quả phân tích hiện tại
        cursor.execute('SELECT analysis_result FROM analysis_logs WHERE id = ?', (analysis_id,))
        result = cursor.fetchone()
        
        if result:
            # Cập nhật trạng thái trong kết quả
            analysis_result = json.loads(result[0])
            analysis_result['status'] = status
            
            # Cập nhật vào database
            cursor.execute('''
            UPDATE analysis_logs
            SET analysis_result = ?
            WHERE id = ?
            ''', (json.dumps(analysis_result), analysis_id))
            
            conn.commit()
            conn.close()
            return True
            
        conn.close()
        return False

# Khởi tạo database khi import module
db = Database() 