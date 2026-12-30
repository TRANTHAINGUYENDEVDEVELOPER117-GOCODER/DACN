import sqlite3
from tabulate import tabulate
import os
from datetime import datetime

from database import db  # tạo bảng nếu chưa có, băm mật khẩu theo cùng một cách với website

def clear_screen():
    os.system('cls' if os.name == 'nt' else 'clear')

def print_menu():
    print("\n=== QUẢN LÝ DỮ LIỆU BANKSECURE ===")
    print("1. Xem danh sách người dùng")
    print("2. Xem lịch sử phân tích")
    print("3. Thêm người dùng mới")
    print("4. Xóa người dùng")
    print("5. Xem chi tiết người dùng")
    print("6. Xem chi tiết phân tích")
    print("0. Thoát")
    print("================================")

def register_user():
    print("\n=== ĐĂNG KÝ NGƯỜI DÙNG MỚI ===")
    
    # Nhập thông tin người dùng
    while True:
        username = input("Username (ít nhất 4 ký tự): ").strip()
        if len(username) >= 4:
            break
        print("Username phải có ít nhất 4 ký tự!")
    
    while True:
        password = input("Password (ít nhất 6 ký tự): ").strip()
        if len(password) >= 6:
            break
        print("Password phải có ít nhất 6 ký tự!")
    
    confirm_password = input("Xác nhận password: ").strip()
    if password != confirm_password:
        print("Password không khớp!")
        return
    
    full_name = input("Họ tên: ").strip()
    
    # Chọn vai trò
    print("\nChọn vai trò:")
    print("1. Admin (Quản trị viên)")
    print("2. Analyst (Chuyên gia phân tích)")
    print("3. Viewer (Người xem)")
    
    while True:
        role_choice = input("Chọn vai trò (1-3): ")
        if role_choice == '1':
            role = 'admin'
            break
        elif role_choice == '2':
            role = 'analyst'
            break
        elif role_choice == '3':
            role = 'viewer'
            break
        else:
            print("Lựa chọn không hợp lệ!")
    
    # Kết nối database
    conn = sqlite3.connect('banksecure.db')
    cursor = conn.cursor()
    
    try:
        # Kiểm tra username đã tồn tại chưa
        cursor.execute('SELECT id FROM users WHERE username = ?', (username,))
        if cursor.fetchone():
            print("Username đã tồn tại!")
            return
        
        # Mã hóa password
        hashed_password = db.hash_password(password)
        
        # Thêm người dùng mới
        cursor.execute('''
        INSERT INTO users (username, password, full_name, role)
        VALUES (?, ?, ?, ?)
        ''', (username, hashed_password, full_name, role))
        
        conn.commit()
        print("\nĐăng ký thành công!")
        print(f"Username: {username}")
        print(f"Họ tên: {full_name}")
        print(f"Vai trò: {role}")
        
    except Exception as e:
        print(f"Lỗi khi đăng ký: {str(e)}")
    finally:
        conn.close()

def view_users():
    clear_screen()
    print("\n=== DANH SÁCH NGƯỜI DÙNG ===")
    
    # Lấy người dùng từ database
    try:
        conn = sqlite3.connect('banksecure.db')
        cursor = conn.cursor()
        cursor.execute('SELECT * FROM users')
        db_users = cursor.fetchall()
        conn.close()
    except:
        db_users = []
    
    # Kết hợp và loại bỏ trùng lặp
    all_users = []
    seen_ids = set()
    
    # Thêm người dùng từ database
    for user in db_users:
        if user[0] not in seen_ids:
            all_users.append([
                user[0],
                user[1],
                user[3],
                user[4]
            ])
            seen_ids.add(user[0])
    
    if all_users:
        print(tabulate(all_users, 
                      headers=['ID', 'Username', 'Họ tên', 'Vai trò'],
                      tablefmt='grid'))
    else:
        print("Không có dữ liệu người dùng!")

def view_analysis_logs():
    conn = sqlite3.connect('banksecure.db')
    cursor = conn.cursor()
    
    try:
        cursor.execute('''
        SELECT l.id, u.username, l.file_name, l.file_size, l.created_at
        FROM analysis_logs l
        JOIN users u ON l.user_id = u.id
        ORDER BY l.created_at DESC
        ''')
        
        logs = cursor.fetchall()
        if logs:
            headers = ['ID', 'Username', 'Tên file', 'Kích thước', 'Thời gian']
            print("\n=== LỊCH SỬ PHÂN TÍCH ===")
            print(tabulate(logs, headers=headers, tablefmt='grid'))
        else:
            print("\nChưa có lịch sử phân tích nào!")
    except sqlite3.OperationalError as e:
        print(f"\nLỗi khi truy vấn database: {str(e)}")
    except Exception as e:
        print(f"\nLỗi không xác định: {str(e)}")
    
    conn.close()

def add_user():
    print("\n=== THÊM NGƯỜI DÙNG MỚI ===")
    username = input("Username: ")
    password = input("Password: ")
    full_name = input("Họ tên: ")
    role = input("Vai trò (admin/analyst/viewer): ")
    
    conn = sqlite3.connect('banksecure.db')
    cursor = conn.cursor()
    
    try:
        cursor.execute('''
        INSERT INTO users (username, password, full_name, role)
        VALUES (?, ?, ?, ?)
        ''', (username, db.hash_password(password), full_name, role))
        conn.commit()
        print("Thêm người dùng thành công!")
    except sqlite3.IntegrityError:
        print("Lỗi: Username đã tồn tại!")
    except Exception as e:
        print(f"Lỗi: {str(e)}")
    
    conn.close()

def delete_user():
    print("\n=== XÓA NGƯỜI DÙNG ===")
    user_id = input("Nhập ID người dùng cần xóa: ")
    
    conn = sqlite3.connect('banksecure.db')
    cursor = conn.cursor()
    
    try:
        cursor.execute('DELETE FROM users WHERE id = ?', (user_id,))
        if cursor.rowcount > 0:
            conn.commit()
            print("Xóa người dùng thành công!")
        else:
            print("Không tìm thấy người dùng!")
    except Exception as e:
        print(f"Lỗi: {str(e)}")
    
    conn.close()

def view_user_details():
    print("\n=== CHI TIẾT NGƯỜI DÙNG ===")
    user_id = input("Nhập ID người dùng: ")
    
    conn = sqlite3.connect('banksecure.db')
    cursor = conn.cursor()
    
    cursor.execute('''
    SELECT id, username, full_name, role, created_at
    FROM users
    WHERE id = ?
    ''', (user_id,))
    
    user = cursor.fetchone()
    if user:
        print("\nThông tin người dùng:")
        print(f"ID: {user[0]}")
        print(f"Username: {user[1]}")
        print(f"Họ tên: {user[2]}")
        print(f"Vai trò: {user[3]}")
        print(f"Ngày tạo: {user[4]}")
        
        # Xem lịch sử phân tích của người dùng
        cursor.execute('''
        SELECT id, file_name, file_size, created_at
        FROM analysis_logs
        WHERE user_id = ?
        ORDER BY created_at DESC
        ''', (user_id,))
        
        logs = cursor.fetchall()
        if logs:
            print("\nLịch sử phân tích:")
            headers = ['ID', 'Tên file', 'Kích thước', 'Thời gian']
            print(tabulate(logs, headers=headers, tablefmt='grid'))
        else:
            print("\nChưa có lịch sử phân tích")
    else:
        print("Không tìm thấy người dùng!")
    
    conn.close()

def view_analysis_details():
    print("\n=== CHI TIẾT PHÂN TÍCH ===")
    log_id = input("Nhập ID phân tích: ")
    
    conn = sqlite3.connect('banksecure.db')
    cursor = conn.cursor()
    
    cursor.execute('''
    SELECT l.*, u.username, u.full_name
    FROM analysis_logs l
    JOIN users u ON l.user_id = u.id
    WHERE l.id = ?
    ''', (log_id,))
    
    log = cursor.fetchone()
    if log:
        print("\nThông tin phân tích:")
        print(f"ID: {log[0]}")
        print(f"Người dùng: {log[7]} ({log[6]})")
        print(f"Tên file: {log[2]}")
        print(f"Kích thước: {log[3]} bytes")
        print(f"Thời gian: {log[5]}")
        print("\nKết quả phân tích:")
        print(log[4])
    else:
        print("Không tìm thấy thông tin phân tích!")
    
    conn.close()

def main():
    while True:
        print_menu()
        choice = input("Chọn chức năng (0-6): ")
        
        if choice == '1':
            view_users()
        elif choice == '2':
            view_analysis_logs()
        elif choice == '3':
            add_user()
        elif choice == '4':
            delete_user()
        elif choice == '5':
            view_user_details()
        elif choice == '6':
            view_analysis_details()
        elif choice == '0':
            print("Tạm biệt!")
            break
        else:
            print("Lựa chọn không hợp lệ!")
        
        input("\nNhấn Enter để tiếp tục...")
        clear_screen()

if __name__ == '__main__':
    main() 