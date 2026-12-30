# 📧 HƯỚNG DẪN CẤU HÌNH EMAIL API

## HỆ THỐNG GỬI BÁO CÁO TỰ ĐỘNG QUA EMAIL

---

## 🎯 TỔNG QUAN

Hệ thống sẽ **TỰ ĐỘNG** gửi báo cáo phân tích mã độc về email của bạn sau khi phân tích xong, bao gồm:

✅ **Email cảnh báo** - Khi phát hiện mã độc nguy hiểm (Threat ≥ 70%)  
✅ **Báo cáo PDF** - File PDF chi tiết kèm theo mọi phân tích  
✅ **Thông tin IOCs** - Các chỉ số compromise được phát hiện  
✅ **VirusTotal Results** - Kết quả quét từ 70+ antivirus engines

---

## 🔧 CÁCH 1: SỬ DỤNG GMAIL (KHUYẾN NGHỊ)

### Bước 1: Tạo Gmail App Password

1. **Truy cập Google Account:**
   - Vào: https://myaccount.google.com/
   - Đăng nhập với Gmail của bạn

2. **Bật 2-Step Verification (nếu chưa có):**
   - Vào **Security** → **2-Step Verification**
   - Nhấn **Get Started** và làm theo hướng dẫn

3. **Tạo App Password:**
   - Vào **Security** → **App passwords**
   - Chọn **Select app** → **Mail**
   - Chọn **Select device** → **Windows Computer**
   - Nhấn **Generate**
   - **Sao chép 16 ký tự** (ví dụ: `abcd efgh ijkl mnop`)

### Bước 2: Cấu hình trong Code

Mở file `email_alerter.py` và cập nhật:

```python
# Dòng 22-30 trong email_alerter.py
def __init__(
    self,
    smtp_server: str = "smtp.gmail.com",
    smtp_port: int = 587,
    sender_email: str = "",
    sender_password: str = "",
    use_tls: bool = True
):
    self.smtp_server = smtp_server
    self.smtp_port = smtp_port
    self.sender_email = sender_email or "your-email@gmail.com"  # ← Thay email của bạn
    self.sender_password = sender_password or "abcdefghijklmnop"  # ← Thay App Password (16 ký tự, không có dấu cách)
```

### Bước 3: Cập nhật Config Default

Mở file `email_alerter.py`, tìm dòng **644-653** và cập nhật:

```python
DEFAULT_ALERT_CONFIG = {
    'smtp_server': 'smtp.gmail.com',
    'smtp_port': 587,
    'sender_email': 'your-email@gmail.com',        # ← Email Gmail của bạn
    'sender_password': 'abcdefghijklmnop',         # ← App Password
    'admin_emails': ['your-email@gmail.com'],      # ← Email nhận cảnh báo
    'alert_threshold': 70,
    'send_summary': True,
    'summary_schedule': 'daily'
}
```

### Bước 4: Khởi động lại Server

```bash
python server.py
```

---

## 🔧 CÁCH 2: SỬ DỤNG OUTLOOK/HOTMAIL

### Cấu hình Outlook:

```python
# Trong email_alerter.py
self.smtp_server = "smtp-mail.outlook.com"
self.smtp_port = 587
self.sender_email = "your-email@outlook.com"
self.sender_password = "your-outlook-password"
```

### Cấu hình Hotmail:

```python
self.smtp_server = "smtp.live.com"
self.smtp_port = 587
self.sender_email = "your-email@hotmail.com"
self.sender_password = "your-hotmail-password"
```

---

## 🔧 CÁCH 3: SỬ DỤNG CUSTOM SMTP SERVER

Nếu bạn có SMTP server riêng:

```python
self.smtp_server = "smtp.your-domain.com"
self.smtp_port = 587  # hoặc 465 cho SSL
self.sender_email = "noreply@your-domain.com"
self.sender_password = "your-password"
self.use_tls = True  # False nếu dùng SSL
```

---

## 📧 DEMO MODE (KHÔNG CẦN CẤU HÌNH)

Nếu **CHƯA cấu hình SMTP**, hệ thống sẽ chạy ở **DEMO MODE**:

- ✅ Tất cả chức năng hoạt động bình thường
- ✅ Email được "mô phỏng" và ghi vào log
- ✅ Báo cáo PDF vẫn được tạo
- ❌ Không gửi email thật

**Log Demo Mode:**
```
[DEMO MODE] Would send email to user@example.com
[DEMO MODE] Subject: [BankSecure] ⚠️ MALICIOUS - Analysis Report: test.exe
[DEMO MODE] Email content prepared successfully
```

---

## 🧪 KIỂM TRA CẤU HÌNH

### Test 1: Kiểm tra Email trong Session

1. Đăng nhập vào hệ thống
2. Mở **Chrome DevTools** → **Console**
3. Gõ: `fetch('/api/check-auth').then(r=>r.json()).then(console.log)`
4. Kiểm tra field `email` có giá trị không

### Test 2: Phân tích File Mẫu

1. Upload file có nội dung sau (lưu thành `test_malware.txt`):

```text
// Simulated banking trojan
const c2Server = "185.153.199.45";
const wallet = "1A1zP1eP5QGefi2DMPTfTL5SLmv7DivfNa";
function keylogger() { /* capture keystrokes */ }
HKEY_CURRENT_USER\Software\Microsoft\Windows\CurrentVersion\Run
```

2. Nhấn **Start Analysis**
3. Chờ kết quả (Threat Level sẽ cao, ~85-95%)
4. Kiểm tra:
   - ✅ Email cảnh báo được gửi? (nếu threat ≥ 70)
   - ✅ Báo cáo PDF được tạo?
   - ✅ Email báo cáo được gửi?

### Test 3: Kiểm tra Log

```bash
# Trong terminal server
# Tìm dòng này:
[INFO] Sending PDF report to your-email@gmail.com...
[INFO] ✓ PDF report sent to your-email@gmail.com

# Hoặc nếu Demo Mode:
[DEMO MODE] Would send email to your-email@gmail.com
```

---

## ⚙️ TÙY CHỈNH NÂNG CAO

### 1. Thay đổi Ngưỡng Cảnh Báo (Alert Threshold)

Mặc định: Chỉ gửi email cảnh báo nếu **Threat Level ≥ 70%**

Để thay đổi, cập nhật trong `email_alerter.py`:

```python
DEFAULT_ALERT_CONFIG = {
    'alert_threshold': 50,  # ← Thay đổi thành 50 để gửi cảnh báo sớm hơn
    # ...
}
```

### 2. Gửi Email cho Nhiều Người

```python
DEFAULT_ALERT_CONFIG = {
    'admin_emails': [
        'admin@company.com',
        'security@company.com',
        'manager@company.com'
    ],
    # ...
}
```

### 3. Tắt Tự Động Gửi Email Cảnh Báo (chỉ gửi báo cáo)

Trong file `server.py`, dòng **961-978**, comment lại đoạn code gửi cảnh báo:

```python
# if user_email and threat_level >= DEFAULT_ALERT_CONFIG['alert_threshold']:
#     logger.info(f"High threat detected ({threat_level}), sending email alert to {user_email}...")
#     try:
#         email_alerter.send_threat_alert(...)
```

### 4. Tùy Chỉnh Template Email

Email template được định nghĩa trong `email_alerter.py`:

- **Threat Alert:** `_create_threat_email_html()` - Dòng 251
- **Report Email:** `_create_report_email_html()` - Dòng 432

---

## 🔒 BẢO MẬT

### ⚠️ QUAN TRỌNG:

1. **KHÔNG commit** `email_alerter.py` với password thật lên Git
2. Sử dụng **App Password**, không dùng password chính
3. Bật **2-Factor Authentication** cho Gmail
4. Kiểm tra **App Permissions** định kỳ

### Cách Bảo Mật Tốt Hơn:

Tạo file `.env`:

```bash
# .env
SMTP_EMAIL=your-email@gmail.com
SMTP_PASSWORD=abcdefghijklmnop
SMTP_SERVER=smtp.gmail.com
SMTP_PORT=587
```

Cập nhật `email_alerter.py`:

```python
import os
from dotenv import load_dotenv

load_dotenv()

def __init__(self, ...):
    self.sender_email = os.getenv('SMTP_EMAIL', 'default@example.com')
    self.sender_password = os.getenv('SMTP_PASSWORD', '')
    self.smtp_server = os.getenv('SMTP_SERVER', 'smtp.gmail.com')
    self.smtp_port = int(os.getenv('SMTP_PORT', 587))
```

Cài đặt `python-dotenv`:

```bash
pip install python-dotenv
```

---

## 🐛 TROUBLESHOOTING

### Lỗi: "SMTP Authentication failed"

**Nguyên nhân:**
- Email hoặc App Password sai
- 2-Step Verification chưa bật
- "Less secure app access" đã tắt (Gmail cũ)

**Giải pháp:**
1. Kiểm tra lại email và App Password
2. Bật 2-Step Verification: https://myaccount.google.com/signinoptions/two-step-verification
3. Tạo lại App Password mới

---

### Lỗi: "Connection timed out"

**Nguyên nhân:**
- Firewall chặn port 587
- SMTP server sai

**Giải pháp:**
1. Kiểm tra firewall
2. Thử port 465 (SSL) thay vì 587 (TLS):
```python
self.smtp_port = 465
self.use_tls = False  # SSL không dùng TLS
```

---

### Email không gửi nhưng không báo lỗi

**Nguyên nhân:**
- Đang chạy Demo Mode
- User email không được lưu trong session

**Giải pháp:**
1. Kiểm tra log: `[DEMO MODE]` có xuất hiện không?
2. Kiểm tra email trong session:
```javascript
// DevTools Console
fetch('/api/check-auth').then(r=>r.json()).then(console.log)
```
3. Đăng xuất và đăng nhập lại
4. Đảm bảo đã điền email khi đăng ký

---

### Lỗi: "User email not found"

**Nguyên nhân:**
- User chưa có email trong database
- Session không lưu email

**Giải pháp:**

**1. Cập nhật email cho user hiện tại:**

```sql
-- Mở file banksecure.db bằng DB Browser for SQLite
-- Chạy câu lệnh:
UPDATE users SET email = 'your-email@gmail.com' WHERE username = 'admin';
```

**2. Hoặc dùng API:**

```bash
curl -X POST http://localhost:8000/api/user/update-email \
  -H "Content-Type: application/json" \
  -d '{"email": "your-email@gmail.com"}'
```

**3. Hoặc đăng nhập lại với email mới**

---

## 📊 WORKFLOW GỬI EMAIL TỰ ĐỘNG

```
┌─────────────────────────────────────────────────────────┐
│  1. USER ĐĂNG NHẬP                                      │
│     ↓                                                   │
│  2. Email được lưu vào SESSION                          │
│     ↓                                                   │
│  3. USER UPLOAD FILE                                    │
│     ↓                                                   │
│  4. HỆ THỐNG PHÂN TÍCH FILE                             │
│     ├─ Static Analysis                                  │
│     ├─ Dynamic Analysis                                 │
│     ├─ VirusTotal Check                                 │
│     └─ IOC Extraction                                   │
│     ↓                                                   │
│  5. TẠO BÁO CÁO PDF                                     │
│     ↓                                                   │
│  6. KIỂM TRA THREAT LEVEL                               │
│     ↓                                                   │
│  ┌──┴──────────────────────────────────┐               │
│  │  Threat ≥ 70?                       │               │
│  └──┬────────────────┬─────────────────┘               │
│     │ YES            │ NO                              │
│     ↓                ↓                                  │
│  7a. GỬI EMAIL       │                                 │
│      CẢNH BÁO         │                                 │
│     (⚠️ MALICIOUS)    │                                 │
│     ↓                ↓                                  │
│  8. GỬI EMAIL BÁO CÁO PDF (✅ hoặc ⚠️)                  │
│     ↓                                                   │
│  9. USER NHẬN EMAIL TRONG HỘP THƯLÀM VIỆC!          │
└─────────────────────────────────────────────────────────┘
```

---

## 📧 MẪU EMAIL SẼ NHẬN ĐƯỢC

### Email 1: Cảnh Báo Threat Cao (nếu Threat ≥ 70%)

**Subject:** `🚨 [CRITICAL] Malware Detected: test_malware.txt`

**Nội dung:**
- ⚠️ Critical Security Alert
- 📁 File Information (tên, kích thước, threat level)
- 🦠 VirusTotal Analysis (detection rate)
- ⚠️ Indicators of Compromise
- 🔍 Detected Threats (top 5)
- 📊 Sandbox Analysis Summary
- 🛡️ Recommended Actions

---

### Email 2: Báo Cáo Phân Tích + PDF

**Subject:** `[BankSecure] ⚠️ MALICIOUS - Analysis Report: test_malware.txt`

**Nội dung:**
- ✅/⚠️ File Status (SAFE hoặc MALICIOUS)
- 📁 File Information
- 🦠 VirusTotal Results
- 🔍 IOCs Found
- 📄 **PDF Report Đính Kèm**
- 💡 Recommendations

**Attachment:** `report_test_malware_20241204_143022.pdf` (Chi tiết đầy đủ)

---

## 🎯 KẾT LUẬN

Sau khi cấu hình xong:

✅ **Đăng nhập** → Email được lưu tự động  
✅ **Upload file** → Phân tích tự động  
✅ **Nhận email** → Báo cáo + PDF tự động gửi về  
✅ **An toàn** → File nguy hiểm tự động bị cách ly

**KHÔNG CẦN LÀM GÌ THÊM** - Mọi thứ đều tự động!

---

## 📞 HỖ TRỢ

Nếu gặp vấn đề:

1. Kiểm tra log trong terminal server
2. Xem file `app.log`
3. Đọc lại phần Troubleshooting
4. Đảm bảo đã làm đúng 3 bước cấu hình Gmail

**Good luck! 🚀**

