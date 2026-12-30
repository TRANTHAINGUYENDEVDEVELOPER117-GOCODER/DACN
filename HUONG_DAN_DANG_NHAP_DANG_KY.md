# 🔐 HƯỚNG DẪN ĐĂNG NHẬP, ĐĂNG KÝ VÀ LƯU TRỮ TÀI KHOẢN

## HỆ THỐNG AUTHENTICATION CỦA BANKSECURE

---

## 📋 TỔNG QUAN

Hệ thống BankSecure có đầy đủ các chức năng:
- ✅ **Đăng nhập** (Login)
- ✅ **Đăng ký** (Register)
- ✅ **Đăng xuất** (Logout)
- ✅ **Phân quyền** (RBAC - Role-Based Access Control)
- ✅ **Lưu trữ dữ liệu** trong SQLite database (nằm trong project)

---

## 📁 NƠI LƯU TRỮ DỮ LIỆU

### Database File

```
📂 STRECH/
├── 📄 banksecure.db     ← FILE DATABASE SQLITE (LƯU TẤT CẢ DỮ LIỆU)
├── 📄 database.py       ← Module quản lý database
├── 📄 server.py         ← Server Flask
└── 📂 static/
    ├── 📄 login.html
    ├── 📄 register.html
    └── 📄 auth.js
```

### Bảng Dữ Liệu

File `banksecure.db` chứa các bảng:

| Bảng | Mô tả |
|------|-------|
| `users` | Lưu thông tin tài khoản người dùng |
| `analysis_logs` | Lưu lịch sử phân tích file |
| `audit_logs` | Lưu nhật ký hoạt động |
| `quarantined_files` | Lưu file đã cách ly |

### Schema Bảng Users

```sql
CREATE TABLE users (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    username TEXT UNIQUE NOT NULL,    -- Tên đăng nhập
    email TEXT UNIQUE,                 -- Email (dùng để đăng nhập + nhận báo cáo)
    password TEXT NOT NULL,            -- Mật khẩu (đã mã hóa SHA256)
    full_name TEXT,                    -- Họ tên đầy đủ
    role TEXT DEFAULT 'viewer',        -- Vai trò: admin/analyst/viewer
    created_at DATETIME DEFAULT CURRENT_TIMESTAMP
);
```

---

## 👤 TÀI KHOẢN MẪU

Hệ thống có sẵn 3 tài khoản mẫu:

| Username | Email | Password | Vai trò | Quyền |
|----------|-------|----------|---------|-------|
| `admin` | admin@banksecure.com | `admin123` | Admin | Tất cả quyền |
| `analyst` | analyst@banksecure.com | `analyst123` | Analyst | Phân tích + Xem báo cáo |
| `viewer` | viewer@banksecure.com | `viewer123` | Viewer | Chỉ xem |

---

## 🚪 CÁCH ĐĂNG NHẬP

### Bước 1: Truy cập trang Login

```
http://localhost:8000/login.html
```

Hoặc nhấn nút **"Đăng nhập"** trên navbar.

### Bước 2: Nhập thông tin

- **Tên đăng nhập hoặc Email:** Nhập `admin` hoặc `admin@banksecure.com`
- **Mật khẩu:** Nhập `admin123`

### Bước 3: Nhấn "Đăng nhập"

Nếu thành công, bạn sẽ được chuyển về trang chủ.

### Bước 4: Kiểm tra đăng nhập

Góc phải navbar sẽ hiển thị:
```
👤 admin [Admin] ▼
```

Nhấn vào để xem menu dropdown với các options:
- 📄 Xem báo cáo PDF
- ☣️ Quản lý cách ly
- ⚙️ Quản lý người dùng (Admin only)
- 🚪 Đăng xuất

---

## 📝 CÁCH ĐĂNG KÝ TÀI KHOẢN MỚI

### Bước 1: Truy cập trang Register

```
http://localhost:8000/register.html
```

Hoặc nhấn nút **"Đăng ký"** trên navbar.

### Bước 2: Điền thông tin

| Trường | Yêu cầu |
|--------|---------|
| **Tên đăng nhập** | Ít nhất 4 ký tự, không trùng |
| **Email** | Email hợp lệ, không trùng |
| **Mật khẩu** | Ít nhất 6 ký tự |
| **Xác nhận mật khẩu** | Phải khớp với mật khẩu |
| **Họ tên** | Tên đầy đủ của bạn |
| **Vai trò** | Chọn Admin/Analyst/Viewer |

### Bước 3: Nhấn "Đăng ký"

Nếu thành công:
```
✅ Đăng ký thành công!
📧 Báo cáo phân tích sẽ được gửi về email: your-email@example.com
Vui lòng đăng nhập.
```

### Bước 4: Đăng nhập với tài khoản mới

Hệ thống sẽ chuyển bạn về trang login.

---

## 🚪 CÁCH ĐĂNG XUẤT

### Cách 1: Dùng Menu

1. Nhấn vào tên user góc phải trên
2. Chọn **"🚪 Đăng xuất"**

### Cách 2: Dùng URL

Truy cập:
```
http://localhost:8000/logout.html
```

### Sau khi đăng xuất

- Bạn sẽ được chuyển về trang login
- Session được xóa sạch
- Cần đăng nhập lại để sử dụng hệ thống

---

## 👥 PHÂN QUYỀN (ROLES)

### 1️⃣ Admin (Quản trị viên)

**Quyền hạn:**
- ✅ Xem logs
- ✅ Phân tích file
- ✅ Quản lý người dùng
- ✅ Xem dashboard
- ✅ Xóa file
- ✅ Export báo cáo
- ✅ Quản lý hệ thống

**Badge:** 🔴 Đỏ

---

### 2️⃣ Analyst (Chuyên gia phân tích)

**Quyền hạn:**
- ✅ Xem logs
- ✅ Phân tích file
- ✅ Xem dashboard
- ✅ Export báo cáo
- ❌ Không quản lý user
- ❌ Không xóa file

**Badge:** 🔵 Xanh dương

---

### 3️⃣ Viewer (Người xem)

**Quyền hạn:**
- ✅ Xem logs
- ✅ Xem dashboard
- ❌ Không phân tích file
- ❌ Không export báo cáo

**Badge:** ⚪ Xám

---

## 🎨 GIAO DIỆN NAVBAR

### Khi CHƯA đăng nhập:

```
┌────────────────────────────────────────────────────────────────┐
│ 🛡️ BankSecure Sandbox    | Trang chủ | Giới thiệu | Tính năng |
│                          [Đăng nhập] [Đăng ký]                 │
└────────────────────────────────────────────────────────────────┘
```

### Khi ĐÃ đăng nhập:

```
┌────────────────────────────────────────────────────────────────┐
│ 🛡️ BankSecure Sandbox    | Trang chủ | Báo cáo | Cách ly      │
│                          👤 admin [Admin] ▼                    │
│                          ├─ 📄 Xem báo cáo PDF                 │
│                          ├─ ☣️ Quản lý cách ly                 │
│                          ├─ ⚙️ Quản lý người dùng (Admin)      │
│                          └─ 🚪 Đăng xuất                       │
└────────────────────────────────────────────────────────────────┘
```

---

## 💾 QUẢN LÝ DATABASE

### Xem Database bằng DB Browser

1. Tải **DB Browser for SQLite**: https://sqlitebrowser.org/
2. Mở file `banksecure.db` trong project
3. Tab **Browse Data** → Chọn bảng `users`
4. Xem danh sách tất cả tài khoản

### Xem Database bằng Python

```python
import sqlite3

conn = sqlite3.connect('banksecure.db')
cursor = conn.cursor()

# Xem tất cả users
cursor.execute('SELECT id, username, email, role FROM users')
users = cursor.fetchall()

for user in users:
    print(f"ID: {user[0]}, Username: {user[1]}, Email: {user[2]}, Role: {user[3]}")

conn.close()
```

### Reset Toàn Bộ Users

```python
import sqlite3
import hashlib

def hash_password(password):
    return hashlib.sha256(password.encode()).hexdigest()

conn = sqlite3.connect('banksecure.db')
cursor = conn.cursor()

# Xóa tất cả users
cursor.execute('DELETE FROM users')

# Thêm lại users mẫu
sample_users = [
    ('admin', 'admin@banksecure.com', hash_password('admin123'), 'Administrator', 'admin'),
    ('analyst', 'analyst@banksecure.com', hash_password('analyst123'), 'Security Analyst', 'analyst'),
    ('viewer', 'viewer@banksecure.com', hash_password('viewer123'), 'Viewer', 'viewer')
]

for username, email, password, full_name, role in sample_users:
    cursor.execute('''
        INSERT INTO users (username, email, password, full_name, role)
        VALUES (?, ?, ?, ?, ?)
    ''', (username, email, password, full_name, role))

conn.commit()
conn.close()
print("✅ Users reset successfully!")
```

---

## 🔧 API ENDPOINTS

### 1. Login API

```bash
POST /api/login
Content-Type: application/json

{
  "username": "admin",  // hoặc email
  "password": "admin123"
}
```

**Response Success:**
```json
{
  "success": true,
  "user": {
    "id": 1,
    "username": "admin",
    "email": "admin@banksecure.com",
    "role": "admin",
    "full_name": "Administrator"
  },
  "message": "Welcome! Analysis reports will be sent to admin@banksecure.com"
}
```

---

### 2. Register API

```bash
POST /api/register
Content-Type: application/json

{
  "username": "newuser",
  "email": "newuser@example.com",
  "password": "password123",
  "full_name": "New User",
  "role": "analyst"
}
```

**Response Success:**
```json
{
  "success": true,
  "message": "Đăng ký thành công!",
  "info": "Báo cáo phân tích sẽ được gửi về email: newuser@example.com"
}
```

---

### 3. Logout API

```bash
POST /api/logout
```

**Response Success:**
```json
{
  "success": true,
  "message": "Logged out successfully"
}
```

---

### 4. Check Auth API

```bash
GET /api/check-auth
```

**Response (Đã đăng nhập):**
```json
{
  "authenticated": true,
  "user_id": 1,
  "username": "admin",
  "email": "admin@banksecure.com",
  "role": "admin"
}
```

**Response (Chưa đăng nhập):**
```json
{
  "authenticated": false
}
```

---

## 🛡️ BẢO MẬT

### Password Hashing

- Mật khẩu được mã hóa bằng **SHA256** trước khi lưu
- Database không lưu mật khẩu thô (plaintext)

### Session Management

- Sử dụng **Flask session** với secret key
- Session timeout: 1 giờ
- Session cookies: HttpOnly, SameSite=Lax
- Session **KHÔNG persistent** - Đóng browser sẽ cần đăng nhập lại

### RBAC (Role-Based Access Control)

- Mỗi user có 1 role
- Role quyết định quyền truy cập
- Server kiểm tra quyền trước mỗi action

---

## 📂 FILES LIÊN QUAN

### Backend (Python)

| File | Chức năng |
|------|-----------|
| `server.py` | API endpoints: login, register, logout, check-auth |
| `database.py` | Database module: users table, CRUD operations |
| `banksecure.db` | SQLite database file |

### Frontend (HTML/JS)

| File | Chức năng |
|------|-----------|
| `static/login.html` | Trang đăng nhập |
| `static/register.html` | Trang đăng ký |
| `static/auth.js` | JavaScript xử lý authentication |
| `static/index.html` | Trang chủ với navbar |
| `static/index_new.html` | Trang chủ mới (redesign) |

---

## 🧪 TEST NHANH

### Test 1: Đăng nhập Admin

```bash
curl -X POST http://localhost:8000/api/login \
  -H "Content-Type: application/json" \
  -d '{"username":"admin","password":"admin123"}'
```

### Test 2: Đăng ký User Mới

```bash
curl -X POST http://localhost:8000/api/register \
  -H "Content-Type: application/json" \
  -d '{"username":"testuser","email":"test@test.com","password":"test123","full_name":"Test User","role":"analyst"}'
```

### Test 3: Kiểm tra Auth (trong browser console)

```javascript
fetch('/api/check-auth')
  .then(r => r.json())
  .then(console.log);
```

---

## ❓ FAQ

### Q1: Quên mật khẩu thì sao?

**A:** Hiện tại chưa có chức năng reset password. Bạn cần:
1. Mở file `banksecure.db` bằng DB Browser
2. Cập nhật password trực tiếp (hash bằng SHA256)

### Q2: Làm sao thêm user qua database?

**A:** Chạy script Python ở phần "Quản lý Database" bên trên.

### Q3: User bị khóa?

**A:** Hiện chưa có chức năng lockout. Mọi user đều active.

### Q4: Có thể đăng nhập bằng email không?

**A:** CÓ! Hệ thống hỗ trợ đăng nhập bằng:
- Username (ví dụ: `admin`)
- Email (ví dụ: `admin@banksecure.com`)

---

## 🎯 TÓM TẮT

| Chức năng | URL | Phương thức |
|-----------|-----|-------------|
| 🔐 Đăng nhập | `/login.html` | GET |
| 📝 Đăng ký | `/register.html` | GET |
| 🚪 Đăng xuất | `/logout.html` hoặc API | GET/POST |
| ✅ Kiểm tra auth | `/api/check-auth` | GET |
| 💾 Database | `banksecure.db` | SQLite |

---

## 🚀 SẴN SÀNG SỬ DỤNG!

1. **Chạy server:** `python server.py`
2. **Truy cập:** `http://localhost:8000`
3. **Đăng nhập:** `admin / admin123`
4. **Bắt đầu phân tích!**

---

_Hướng dẫn Đăng nhập/Đăng ký - BankSecure Malware Analysis System_  
_Version: 2.0_  
_Last Updated: 2024-12-04_

