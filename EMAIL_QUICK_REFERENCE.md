# 📧 EMAIL FEATURES - QUICK REFERENCE CARD

## 🚀 TL;DR (Quá Dài; Không Đọc)

```bash
# 1. Server đã chạy? ✅ YES (background)
# 2. Email support? ✅ YES (đã tích hợp)
# 3. Migration needed? ✅ NO (tự động rồi)
# 4. Cần làm gì? → Chỉ cần dùng thôi!
```

---

## 🎯 Quick Start (30 giây):

### Step 1: Register (15 giây)
```
http://localhost:8000/register.html
→ Username: test
→ Email: your@email.com  ⭐
→ Password: test123
→ Click "Đăng ký"
```

### Step 2: Login (5 giây)
```
→ Email: your@email.com
→ Password: test123
→ Click "Đăng nhập"
```

### Step 3: Analyze (10 giây)
```
→ Upload: test_malware_advanced.txt
→ Click "Start Analysis"
→ ✅ Email sent to your@email.com!
```

**Total: 30 giây!** ⏱️

---

## 📊 Cheat Sheet:

### Default Accounts:
| Email | Password | Role |
|-------|----------|------|
| admin@banksecure.com | admin123 | admin |
| analyst@banksecure.com | analyst123 | analyst |
| viewer@banksecure.com | viewer123 | viewer |

### URLs:
| Page | URL |
|------|-----|
| Login | http://localhost:8000/login.html |
| Register | http://localhost:8000/register.html |
| Dashboard | http://localhost:8000 |

### APIs:
| Endpoint | Method | Purpose |
|----------|--------|---------|
| `/api/login` | POST | Login (email/username) |
| `/api/register` | POST | Register (email required) |
| `/api/send-report-email/<id>` | POST | Resend report |
| `/api/user/update-email` | POST | Update email |
| `/api/check-auth` | GET | Check login status |

---

## 📧 Email Content:

### Subject Line:
```
[BankSecure] ⚠️ MALICIOUS - Analysis Report: filename.exe
```

### Bao Gồm:
- ✅ Threat Level
- ✅ File Information
- ✅ VirusTotal Results
- ✅ IOCs (IP, Domains, Wallets)
- ✅ PDF Report (attached)
- ✅ Recommendations

---

## 🔧 Config:

### Demo Mode (Hiện Tại):
```python
# email_alerter.py - Line 30
sender_password = "your_app_password"  # Not configured
→ Demo mode ✅
→ Logs to console only
→ Perfect for testing!
```

### Production Mode:
```python
# email_alerter.py - Line 29-30
sender_email = "your-email@gmail.com"
sender_password = "abcd efgh ijkl mnop"  # Gmail App Password
→ Real emails sent ✅
```

---

## 🐛 Troubleshooting:

| Problem | Solution |
|---------|----------|
| Server không chạy | `python server.py` |
| Email không gửi | Check `app.log` |
| User không có email | Re-register với email |
| PDF không attach | Check PDF generated |

---

## 📝 Common Tasks:

### Task 1: Add Email to Existing User
```sql
sqlite3 banksecure.db
UPDATE users SET email = 'user@email.com' WHERE username = 'username';
.exit
```

### Task 2: Check User Emails
```sql
sqlite3 banksecure.db
SELECT username, email FROM users;
.exit
```

### Task 3: View Email Logs
```bash
grep "Sending.*email" app.log
grep "sent to" app.log
```

### Task 4: Resend Report
```javascript
fetch('/api/send-report-email/1', {
  method: 'POST',
  credentials: 'include'
});
```

---

## 💡 Pro Tips:

### Tip 1: Use Real Email
```
Đăng ký với email thật của bạn
→ Nhận báo cáo ngay vào inbox
→ Tiện hơn download PDF manual
```

### Tip 2: Gmail App Password
```
Không dùng password Gmail thật
→ Tạo App Password riêng
→ An toàn hơn
→ Revoke được khi cần
```

### Tip 3: Check Spam
```
Email có thể vào spam folder
→ Check cả Spam/Junk
→ Mark as "Not Spam"
→ Add to whitelist
```

---

## 📋 Testing Script:

### Complete Test in 2 Minutes:

```bash
# 1. Check server (5s)
curl http://localhost:8000/api/check-auth

# 2. Register (15s)
# Via UI: http://localhost:8000/register.html

# 3. Login (10s)
# Via UI: http://localhost:8000/login.html

# 4. Upload file (30s)
# Via UI: Upload test_malware_advanced.txt

# 5. Check logs (30s)
grep "email" app.log | tail -10

# 6. Verify (30s)
# Check console for email logs
```

---

## 🎯 Expected Results:

### After Analysis:
```log
INFO - High threat detected (85), sending email alert to user@email.com...
INFO - Sending PDF report to user@email.com...
INFO - [DEMO MODE] Would send email to ['user@email.com']
INFO - [DEMO MODE] Subject: [BankSecure] Analysis Report: file.exe
INFO - ✓ PDF report sent to user@email.com
```

### In Database:
```sql
SELECT * FROM users WHERE username = 'test';
→ Shows email column populated
```

---

## 📚 Full Documentation:

| File | Purpose | Read Time |
|------|---------|-----------|
| `QUICKFIX_README.md` | **READ FIRST** | 2 min |
| `EMAIL_FEATURE_SUMMARY.md` | Complete overview | 5 min |
| `HUONG_DAN_SU_DUNG_EMAIL.md` | Detailed guide | 10 min |
| `EMAIL_QUICK_REFERENCE.md` | This file | 1 min |

---

## ✅ Status:

```
Database Migration:     ✅ AUTO (Done)
Server Running:         ✅ YES (Port 8000)
Email Support:          ✅ FULL
Login with Email:       ✅ YES
Auto-send Reports:      ✅ YES
PDF Attachment:         ✅ YES
Demo Mode:              ✅ ACTIVE
Production Ready:       ✅ YES (config SMTP)
```

---

## 🎉 ONE-LINE SUMMARY:

**Server chạy ✅, Email tích hợp ✅, Tự động gửi báo cáo ✅, Sẵn sàng dùng ✅!**

---

*Quick Reference v1.0*  
*For BankSecure Email Features*  
*Last Updated: 2025-01-22*

