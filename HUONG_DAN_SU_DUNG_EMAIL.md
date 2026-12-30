# 📧 HƯỚNG DẪN SỬ DỤNG TÍNH NĂNG EMAIL

## 🎯 Tổng Quan

Hệ thống BankSecure giờ đây hỗ trợ **đầy đủ tính năng email**:
- ✅ Đăng nhập bằng email
- ✅ Tự động gửi báo cáo phân tích về email
- ✅ Gửi cảnh báo khi phát hiện mã độc nguy hiểm
- ✅ Đính kèm PDF report trong email

---

## 🚀 Bước 1: Migration Database

Trước tiên, cần chạy migration để thêm cột email:

```bash
python migrate_add_email.py
```

**Output mong đợi:**
```
============================================================
BankSecure Database Migration
Adding email support to users table
============================================================

Adding email column to users table...
✓ Email column added successfully!
✓ Sample users updated with default emails

Default emails created:
  - admin: admin@banksecure.local
  - analyst: analyst@banksecure.local
  - viewer: viewer@banksecure.local

============================================================
Migration completed successfully! ✓

Next steps:
1. Users can now login with email
2. Analysis reports will be sent to user's email
3. Update user emails via registration or admin panel
============================================================
```

---

## 👤 Bước 2: Đăng Ký Với Email

### Giao Diện Đăng Ký Mới

Form đăng ký giờ bao gồm:
1. **Username** (bắt buộc, tối thiểu 4 ký tự)
2. **Email** (bắt buộc, format hợp lệ) ⭐ MỚI
3. **Password** (bắt buộc, tối thiểu 6 ký tự)
4. **Confirm Password** (phải khớp)
5. **Full Name** (bắt buộc)
6. **Role** (admin/analyst/viewer)

### Thông báo khi đăng ký:
```
✅ Đăng ký thành công!
✅ Analysis reports will be sent to your_email@example.com
Vui lòng đăng nhập.
```

---

## 🔐 Bước 3: Đăng Nhập

### Đăng nhập bằng Username hoặc Email

Bạn có thể đăng nhập bằng:
- **Username**: `admin`
- **Email**: `admin@banksecure.com`

### Label mới:
```
Tên đăng nhập hoặc Email
[username hoặc email@example.com]
ℹ️ Bạn có thể đăng nhập bằng tên đăng nhập hoặc email
```

### Thông báo khi đăng nhập thành công:
```json
{
  "success": true,
  "user": {
    "id": 1,
    "username": "admin",
    "email": "admin@banksecure.com",
    "fullName": "Administrator",
    "role": "admin"
  },
  "message": "Welcome! Analysis reports will be sent to admin@banksecure.com"
}
```

---

## 📊 Bước 4: Phân Tích File

### Khi Upload và Phân Tích File:

1. **File được phân tích**
2. **Threat level được tính toán**
3. **Tự động gửi email nếu:**
   - Threat level ≥ 70 (high/critical)
   - User có email trong hệ thống

### Email Gửi Tự Động:

#### 🚨 Email Cảnh Báo (nếu threat ≥ 70):
```
Subject: 🚨 [CRITICAL] Malware Detected: malware.exe

Content:
- Threat Level: 85%
- Status: MALICIOUS
- File Info
- VirusTotal Results
- IOCs Found
- Recommendations
```

#### 📄 Email Báo Cáo (luôn gửi):
```
Subject: [BankSecure] ⚠️ MALICIOUS - Analysis Report: malware.exe

Content:
- Executive Summary
- File Information
- Threat Level: 85%
- VirusTotal Analysis
- IOCs (IP, Domains, Crypto Wallets)
- PDF Report Attached ⭐

Attachment: report_malware_exe_20250122_143022.pdf
```

---

## 📧 Bước 5: API Gửi Email

### 5.1. Gửi Lại Báo Cáo Qua Email

**Endpoint:** `POST /api/send-report-email/<analysis_id>`

**Request:**
```json
{
  "email": "user@example.com"  // Optional, sẽ dùng email trong session nếu không có
}
```

**Response:**
```json
{
  "success": true,
  "message": "Report sent successfully to user@example.com",
  "email": "user@example.com"
}
```

**JavaScript Example:**
```javascript
async function resendReport(analysisId) {
  const response = await fetch(`/api/send-report-email/${analysisId}`, {
    method: 'POST',
    headers: {
      'Content-Type': 'application/json'
    },
    body: JSON.stringify({
      email: 'custom@email.com'  // Optional
    }),
    credentials: 'include'
  });
  
  const data = await response.json();
  if (data.success) {
    alert(`✅ Report sent to ${data.email}`);
  }
}
```

### 5.2. Cập Nhật Email

**Endpoint:** `POST /api/user/update-email`

**Request:**
```json
{
  "email": "newemail@example.com"
}
```

**Response:**
```json
{
  "success": true,
  "message": "Email updated successfully",
  "email": "newemail@example.com"
}
```

### 5.3. Kiểm Tra Authentication

**Endpoint:** `GET /api/check-auth`

**Response:**
```json
{
  "authenticated": true,
  "user_id": 1,
  "username": "admin",
  "email": "admin@banksecure.com",
  "role": "admin"
}
```

---

## ⚙️ Bước 6: Cấu Hình SMTP (Optional)

### Demo Mode vs Production Mode

**Demo Mode** (Default):
- Không gửi email thật
- Log vào console và file log
- Không cần cấu hình SMTP
- Phù hợp cho testing

**Production Mode:**
- Gửi email thật
- Cần cấu hình SMTP server

### Cấu Hình SMTP:

**File: `email_alerter.py`**

```python
DEFAULT_ALERT_CONFIG = {
    'smtp_server': 'smtp.gmail.com',
    'smtp_port': 587,
    'sender_email': 'your-email@gmail.com',
    'sender_password': 'your_app_password',  # Gmail App Password
    'admin_emails': ['admin@example.com'],
    'alert_threshold': 70,
    'use_tls': True
}
```

### Gmail App Password:

1. Truy cập: https://myaccount.google.com/security
2. Bật "2-Step Verification"
3. Vào "App passwords"
4. Tạo password mới cho "Mail"
5. Copy password và dán vào config

### Test SMTP:

```python
from email_alerter import EmailAlerter

alerter = EmailAlerter(
    smtp_server='smtp.gmail.com',
    smtp_port=587,
    sender_email='your-email@gmail.com',
    sender_password='your_app_password',
    use_tls=True
)

# Test
success = alerter._send_email(
    recipient_emails=['test@example.com'],
    subject='Test Email',
    content='This is a test',
    is_html=False
)

print(f"Email sent: {success}")
```

---

## 📋 Bước 7: Test Toàn Bộ Flow

### Test Case 1: Đăng Ký và Đăng Nhập

```
1. Truy cập: http://localhost:8000/register.html
2. Điền form:
   - Username: testuser
   - Email: testuser@gmail.com
   - Password: password123
   - Confirm: password123
   - Full Name: Test User
   - Role: analyst
3. Click "Đăng ký"
4. Xác nhận thông báo: "Analysis reports will be sent to testuser@gmail.com"
5. Đăng nhập với email: testuser@gmail.com
6. Hoặc đăng nhập với username: testuser
```

### Test Case 2: Upload và Nhận Email

```
1. Đăng nhập
2. Upload file mã độc test (test_malware_advanced.txt)
3. Click "Start Analysis"
4. Chờ phân tích hoàn tất
5. Kiểm tra log:
   - ✓ "Sending PDF report to testuser@gmail.com..."
   - ✓ "PDF report sent to testuser@gmail.com"
6. Check email inbox (nếu production mode)
```

### Test Case 3: Gửi Lại Báo Cáo

```javascript
// Trong browser console
fetch('/api/send-report-email/1', {
  method: 'POST',
  headers: {'Content-Type': 'application/json'},
  credentials: 'include'
})
.then(r => r.json())
.then(console.log);

// Expected: {success: true, message: "Report sent...", email: "..."}
```

### Test Case 4: Cập Nhật Email

```javascript
fetch('/api/user/update-email', {
  method: 'POST',
  headers: {'Content-Type': 'application/json'},
  body: JSON.stringify({email: 'newemail@example.com'}),
  credentials: 'include'
})
.then(r => r.json())
.then(console.log);
```

---

## 📊 Logs và Debugging

### Log Messages:

**Khi đăng nhập:**
```
INFO - User 'admin@banksecure.com' (email: admin@banksecure.com) logged in from 127.0.0.1
```

**Khi phân tích:**
```
INFO - Checking if file should be sent to user email...
INFO - User email: testuser@gmail.com
INFO - High threat detected (85), sending email alert to testuser@gmail.com...
INFO - Sending PDF report to testuser@gmail.com...
INFO - ✓ PDF report sent to testuser@gmail.com
```

**Demo Mode:**
```
INFO - [DEMO MODE] Would send email to ['testuser@gmail.com']
INFO - [DEMO MODE] Subject: [BankSecure] Analysis Report: malware.exe
INFO - [DEMO MODE] Email content prepared successfully
```

### Check Logs:

```bash
# Server log
tail -f app.log

# Grep email-related logs
grep -i "email" app.log
grep -i "sending.*email" app.log
```

---

## 🎯 Features Summary

### ✅ Hoàn Thành:

1. **Database Migration**
   - Thêm cột email vào bảng users
   - Update sample users với default emails

2. **API Updates**
   - Login hỗ trợ cả username và email
   - Register bắt buộc nhập email
   - API gửi báo cáo qua email
   - API cập nhật email
   - API check authentication

3. **Email Integration**
   - Tự động gửi email alert khi threat ≥ 70
   - Tự động gửi PDF report về email user
   - Template email chuyên nghiệp (HTML)
   - Attach PDF file vào email

4. **UI Updates**
   - Login form hỗ trợ email
   - Register form có trường email
   - Validation email format
   - Thông báo rõ ràng

---

## 💡 Tips & Best Practices

### 1. Email Security:
- ✅ Luôn dùng App Password, không dùng password thật
- ✅ Enable 2FA cho email account
- ✅ Dùng TLS/SSL cho SMTP
- ✅ Validate email format ở cả client và server

### 2. User Experience:
- ✅ Thông báo rõ ràng khi gửi email thành công
- ✅ Cho phép user cập nhật email
- ✅ Cho phép gửi lại báo cáo nếu cần
- ✅ Log đầy đủ để debug

### 3. Performance:
- ✅ Gửi email async để không block analysis
- ✅ Timeout hợp lý cho SMTP connection
- ✅ Retry mechanism cho failed emails
- ✅ Queue system cho high volume (optional)

---

## 🔧 Troubleshooting

### Problem: Email không gửi được

**Check:**
```python
# 1. Verify config
from email_alerter import EmailAlerter
alerter = EmailAlerter()
print(f"Demo mode: {alerter.demo_mode}")
print(f"Sender: {alerter.sender_email}")

# 2. Check logs
grep "Error sending email" app.log
```

**Solution:**
- Verify SMTP credentials
- Check firewall/network
- Verify email not in spam
- Use demo mode for testing

### Problem: User email not found

**Check:**
```sql
sqlite3 banksecure.db "SELECT id, username, email FROM users;"
```

**Solution:**
- Run migration script
- Update user email manually
- Re-register user

### Problem: PDF không attach được

**Check:**
```python
import os
pdf_path = "reports/report_xxx.pdf"
print(f"PDF exists: {os.path.exists(pdf_path)}")
```

**Solution:**
- Verify PDF generated successfully
- Check file permissions
- Check path trong email_alerter

---

## 📞 Support

Nếu cần hỗ trợ:
1. Check logs: `app.log`
2. Check email config: `email_alerter.py`
3. Verify database: `sqlite3 banksecure.db`
4. Test SMTP connection
5. Enable debug logging

---

## 🎉 Kết Luận

Hệ thống email đã được tích hợp hoàn chỉnh:

✅ **Login bằng email** - Flexible authentication  
✅ **Auto-send reports** - User nhận báo cáo tự động  
✅ **PDF attachment** - Complete report in email  
✅ **Alert system** - Instant notification for threats  
✅ **Professional templates** - HTML emails đẹp mắt  
✅ **Demo mode** - Test mà không cần SMTP  

**Your malware analysis system is now production-ready with full email support! 📧🛡️**

---

*Version: 1.0*  
*Last Updated: 2025-01-22*

