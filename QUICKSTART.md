# 🚀 BankSecure - Quick Start Guide

## ⚡ Bắt Đầu Trong 5 Phút

### 1️⃣ Cài Đặt (30 giây)

```bash
# Cài dependencies
pip install -r requirements.txt
```

### 2️⃣ Chạy Server (10 giây)

**Cách đơn giản nhất:** Double-click file `start_server.bat`

**Hoặc dùng command:**
```bash
python server.py
```

✅ Server chạy tại: http://localhost:8000

### 3️⃣ Đăng Nhập (20 giây)

Mở trình duyệt: http://localhost:8000

```
Username: admin
Password: admin123
```

### 4️⃣ Test Phân Tích (3 phút)

1. Click "Chọn File"
2. Upload file: `test_malware_advanced.txt`
3. Click "Bắt đầu phân tích"
4. Đợi kết quả...

### 🎉 Kết Quả Mong Đợi

✅ **Threat Level:** 85-95 (CRITICAL)  
✅ **VirusTotal:** Detection results (demo mode)  
✅ **IOCs Found:**
- 3+ suspicious IPs
- 5+ suspicious domains
- 2+ crypto wallets
- Registry keys
- Email addresses

✅ **PDF Report:** Auto-generated trong folder `reports/`  
✅ **Email Alert:** Log trong console (demo mode)  
✅ **Audit Log:** Recorded trong database

---

## 📋 Các Tài Khoản Test

| Role | Username | Password | Quyền |
|------|----------|----------|-------|
| 👑 Admin | admin | admin123 | Full access |
| 🔍 Analyst | analyst | analyst123 | Analysis + Reports |
| 👀 Viewer | viewer | viewer123 | Read only |

---

## 🔧 Cấu Hình Nâng Cao (Tùy chọn)

### VirusTotal API (Recommended)

1. Đăng ký tại: https://www.virustotal.com/
2. Lấy API key từ profile
3. Mở file `virustotal_api.py` line 17:
```python
self.api_key = "YOUR_API_KEY_HERE"
```

### Email Alerts

1. Mở file `email_alerter.py`
2. Update `DEFAULT_ALERT_CONFIG`:
```python
'smtp_server': 'smtp.gmail.com',
'sender_email': 'your@gmail.com',
'sender_password': 'your_app_password',  # Gmail App Password
'admin_emails': ['admin@company.com']
```

**Gmail App Password:**
- Settings → Security → 2-Step Verification → App Passwords
- Generate password cho "Mail" app

---

## 📊 Các Tính Năng Chính

### ✅ Đã Hoạt Động
- [x] Sandbox Analysis
- [x] VirusTotal Integration (demo mode)
- [x] IOC Extraction (IPs, domains, crypto wallets, etc.)
- [x] Email Alerts (demo mode)
- [x] PDF Report Generation
- [x] Audit Logging
- [x] User Authentication & RBAC
- [x] PayPal Integration (optional)

### 🔜 Coming Soon (Optional)
- [ ] Machine Learning Classification
- [ ] YARA Rules
- [ ] Real-time Dashboard with Charts
- [ ] WebSocket Updates
- [ ] Docker Sandbox
- [ ] Network Traffic Analysis

---

## 📁 File Structure

```
STRECH/
├── 🚀 start_server.bat          ← CHẠY FILE NÀY
├── 📝 server.py                  ← Main server
├── 📋 requirements.txt           ← Dependencies
├── 💾 banksecure.db             ← Database
│
├── 🆕 NEW MODULES:
│   ├── virustotal_api.py        ← VirusTotal integration
│   ├── ioc_extractor.py         ← IOC extraction
│   ├── email_alerter.py         ← Email alerts
│   ├── pdf_generator.py         ← PDF reports
│   └── audit_logger.py          ← Audit logging
│
├── 📄 Test Files:
│   ├── test_malware_advanced.txt ← DÙNG FILE NÀY ĐỂ TEST
│   ├── test_malware_2.txt
│   └── test_malware_3.txt
│
├── 📖 Documentation:
│   ├── README_FEATURES.md        ← Full documentation
│   ├── QUICKSTART.md            ← This file
│   └── config_template.py       ← Configuration template
│
└── 📊 Output:
    ├── reports/                  ← PDF reports
    ├── app.log                   ← Application logs
    └── audit.log                 ← Audit logs
```

---

## 🧪 Testing Workflow

### Scenario 1: Malicious File (Test file provided)

```
1. Login as: admin/admin123
2. Upload: test_malware_advanced.txt
3. Wait for analysis...
4. Expected result:
   - Threat Level: 85-95 (CRITICAL)
   - Multiple IOCs detected
   - PDF report generated
   - Email alert (if configured)
```

### Scenario 2: Clean File

```
1. Create a simple text file: hello.txt
2. Upload and analyze
3. Expected result:
   - Threat Level: 0-20 (LOW)
   - Few or no IOCs
   - Clean verdict
```

---

## 📞 API Endpoints

### Authentication
```bash
POST /api/login
POST /api/logout
GET  /api/check-auth
```

### File Analysis
```bash
POST /api/create-order          # Upload & analyze file
GET  /api/analysis/logs         # Get analysis history
```

### New Features
```bash
GET  /api/download-pdf/<filename>  # Download PDF report
GET  /api/audit-logs               # Get audit logs (admin)
GET  /api/audit-statistics         # Get statistics (admin)
POST /api/virustotal-check         # Check hash
POST /api/extract-iocs             # Extract IOCs from text
GET  /api/system-info              # System information
```

---

## 🐛 Troubleshooting

### ❌ "Module not found"
```bash
pip install -r requirements.txt
```

### ❌ PDF không tạo được
```bash
pip install reportlab==4.0.7
```

### ❌ Port 8000 đã được sử dụng
```python
# Edit server.py, line cuối:
app.run(host='localhost', port=8001, debug=True)
```

### ❌ Email không gửi được
- Demo mode: Chỉ log ra console
- Production: Cần config SMTP credentials

---

## 📈 Next Steps

### Level 1: Basic Usage ✅
- [x] Run server
- [x] Login
- [x] Upload & analyze files
- [x] View results

### Level 2: Configuration ⚙️
- [ ] Setup VirusTotal API key
- [ ] Configure email alerts
- [ ] Customize threat detection rules
- [ ] Setup admin users

### Level 3: Advanced 🚀
- [ ] Enable ML classification
- [ ] Add YARA rules
- [ ] Setup SIEM integration
- [ ] Deploy to production server

---

## 💡 Pro Tips

1. **First Run:** Test với `test_malware_advanced.txt` để thấy đầy đủ features
2. **PDF Reports:** Tự động tạo trong folder `reports/`
3. **Audit Logs:** Xem trong database hoặc qua API
4. **Demo Mode:** Hoạt động ngay mà không cần API keys
5. **Production:** Đổi `SECRET_KEY` và passwords mặc định

---

## 📚 More Information

- **Full Documentation:** `README_FEATURES.md`
- **Configuration:** `config_template.py`
- **API Docs:** Section trong README_FEATURES.md

---

## ⚠️ Important Notes

1. ✅ Test files an toàn - chỉ chứa text patterns
2. ✅ Demo mode hoạt động mà không cần API keys
3. ✅ Database tự động khởi tạo khi chạy lần đầu
4. ⚠️ Đổi passwords mặc định trước khi deploy production
5. ⚠️ Use HTTPS trong production

---

## 🎓 Learning Path

```
Beginner     → Run server + Test basic analysis
   ↓
Intermediate → Configure VirusTotal + Email
   ↓
Advanced     → ML models + YARA + SIEM integration
   ↓
Expert       → Custom modules + Production deployment
```

---

## ✅ Checklist

Quick verification:

- [ ] Server starts without errors
- [ ] Can login with admin/admin123
- [ ] Can upload test file
- [ ] Analysis completes successfully
- [ ] PDF report generated
- [ ] Can view analysis history
- [ ] Audit logs recording

If all checked ✅ → System is working perfectly!

---

## 🎉 Success!

Bạn đã sẵn sàng để:
- ✅ Phân tích malware
- ✅ Trích xuất IOCs
- ✅ Tạo báo cáo PDF
- ✅ Monitor security events

**Happy Malware Hunting! 🛡️**

---

*For detailed information, see `README_FEATURES.md`*

