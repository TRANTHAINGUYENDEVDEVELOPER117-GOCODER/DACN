# 📊 BÁO CÁO ĐỒ ÁN CHUYÊN NGÀNH 

## HỆ THỐNG PHÂN TÍCH VÀ PHÁT HIỆN MÃ ĐỘC

---

## 📋 THÔNG TIN ĐỒ ÁN

| Thông tin | Chi tiết |
|-----------|----------|
| **Tên đồ án** | Hệ Thống Phân Tích và Phát Hiện Mã Độc (Malware Analysis System) |
| **Mã đồ án** | STRECH |
| **Ngôn ngữ lập trình** | Python, JavaScript, HTML/CSS |
| **Framework** | Flask (Backend), Bootstrap (Frontend) |
| **Cơ sở dữ liệu** | SQLite |
| **Thời gian thực hiện** | 2024-2025 |

---

## 🎯 MỤC TIÊU ĐỒ ÁN

### 1. Mục Tiêu Chính
- Xây dựng hệ thống phân tích mã độc tự động
- Phát hiện và phân loại các loại mã độc phổ biến
- Cung cấp báo cáo chi tiết về mối đe dọa
- Quản lý và cách ly file nguy hiểm

### 2. Mục Tiêu Cụ Thể
- ✅ Phân tích tĩnh (Static Analysis)
- ✅ Phân tích động (Dynamic Analysis)
- ✅ Trích xuất IOC (Indicators of Compromise)
- ✅ Tích hợp VirusTotal API
- ✅ Hệ thống cách ly tự động (Quarantine)
- ✅ Gửi báo cáo qua email
- ✅ Quản lý người dùng và phân quyền

---

## 🏗️ KIẾN TRÚC HỆ THỐNG

### 1. Sơ Đồ Tổng Quan

```
┌─────────────────────────────────────────────────────────┐
│                    CLIENT (Browser)                      │
│              HTML/CSS/JavaScript/Bootstrap               │
└────────────────────┬────────────────────────────────────┘
                     │ HTTP/REST API
┌────────────────────▼────────────────────────────────────┐
│                  FLASK SERVER (Python)                   │
│  ┌──────────────────────────────────────────────────┐   │
│  │  Authentication & Authorization (RBAC)           │   │
│  └──────────────────────────────────────────────────┘   │
│  ┌──────────────────────────────────────────────────┐   │
│  │  File Upload & Validation                        │   │
│  └──────────────────────────────────────────────────┘   │
│  ┌──────────────────────────────────────────────────┐   │
│  │  Analysis Engine                                 │   │
│  │  - Static Analysis                               │   │
│  │  - Dynamic Analysis (Sandbox)                    │   │
│  │  - IOC Extraction                                │   │
│  │  - VirusTotal Integration                        │   │
│  └──────────────────────────────────────────────────┘   │
│  ┌──────────────────────────────────────────────────┐   │
│  │  Quarantine Manager                              │   │
│  └──────────────────────────────────────────────────┘   │
│  ┌──────────────────────────────────────────────────┐   │
│  │  Report Generator (PDF)                          │   │
│  └──────────────────────────────────────────────────┘   │
│  ┌──────────────────────────────────────────────────┐   │
│  │  Email Alerter (SMTP)                            │   │
│  └──────────────────────────────────────────────────┘   │
└────────────────────┬────────────────────────────────────┘
                     │
┌────────────────────▼────────────────────────────────────┐
│              DATABASE (SQLite)                           │
│  - Users                                                 │
│  - Analysis Reports                                      │
│  - Quarantined Files                                     │
│  - Audit Logs                                            │
└──────────────────────────────────────────────────────────┘
```

### 2. Các Module Chính

#### **A. Authentication & Authorization**
- **File:** `database.py`, `server.py`
- **Chức năng:**
  - Đăng ký/Đăng nhập người dùng
  - Quản lý session (non-persistent)
  - RBAC (Role-Based Access Control)
  - Session timeout (1 giờ)
  - Cookie bảo mật (HttpOnly, SameSite)

#### **B. File Analysis Engine**
- **File:** `malware_analyzer.py`
- **Chức năng:**
  - Phân tích tĩnh: PE headers, imports, exports, sections
  - Tính toán hash (MD5, SHA1, SHA256)
  - Phát hiện packer/obfuscation
  - Tính điểm rủi ro (0-100)
  - Phân loại mã độc (Trojan, Ransomware, Spyware, etc.)

#### **C. IOC Extractor**
- **File:** `ioc_extractor.py`
- **Chức năng:**
  - Trích xuất IP addresses
  - Trích xuất domain names
  - Trích xuất URLs
  - Trích xuất email addresses
  - Trích xuất file hashes
  - Trích xuất crypto wallets
  - Trích xuất registry keys
  - Trích xuất CVE IDs

#### **D. Sandbox API**
- **File:** `sandbox_api.py`
- **Chức năng:**
  - Submit file để phân tích
  - Lấy kết quả phân tích
  - Phân tích hành vi động
  - Phát hiện network activity

#### **E. VirusTotal Integration**
- **File:** `virustotal_checker.py`
- **Chức năng:**
  - Kiểm tra hash trên VirusTotal
  - Upload file để scan
  - Lấy detection ratio
  - Lấy thông tin chi tiết từ các AV engines

#### **F. Quarantine System**
- **File:** `quarantine_manager.py`
- **Chức năng:**
  - Cách ly file nguy hiểm
  - Mã hóa file (XOR encryption)
  - Lưu metadata
  - Khôi phục file
  - Xóa vĩnh viễn file

#### **G. Report Generator**
- **File:** `pdf_generator.py`
- **Chức năng:**
  - Tạo PDF báo cáo chuyên nghiệp
  - Bao gồm biểu đồ và thống kê
  - Thông tin IOC chi tiết
  - VirusTotal scan results
  - Khuyến nghị xử lý

#### **H. Email Alerter**
- **File:** `email_alerter.py`
- **Chức năng:**
  - Gửi cảnh báo mã độc
  - Đính kèm PDF report
  - Template HTML chuyên nghiệp
  - Hỗ trợ SMTP/Gmail

#### **I. Audit Logger**
- **File:** `audit_logger.py`
- **Chức năng:**
  - Ghi log mọi hoạt động
  - Login/Logout tracking
  - File analysis tracking
  - Quarantine actions tracking
  - Security events

---

## 💻 CÔNG NGHỆ SỬ DỤNG

### 1. Backend

| Công nghệ | Phiên bản | Mục đích |
|-----------|-----------|----------|
| **Python** | 3.8+ | Ngôn ngữ chính |
| **Flask** | 2.x | Web framework |
| **SQLite** | 3.x | Database |
| **pefile** | 2023.x | PE file analysis |
| **requests** | 2.x | HTTP requests |
| **reportlab** | 4.x | PDF generation |
| **Pillow** | 10.x | Image processing |

### 2. Frontend

| Công nghệ | Phiên bản | Mục đích |
|-----------|-----------|----------|
| **HTML5** | - | Cấu trúc |
| **CSS3** | - | Styling |
| **JavaScript** | ES6+ | Logic |
| **Bootstrap** | 5.x | UI Framework |
| **Chart.js** | 4.x | Data visualization |
| **Font Awesome** | 6.x | Icons |

### 3. APIs & Services

| Service | Mục đích |
|---------|----------|
| **VirusTotal API** | Multi-AV scanning |
| **PayPal Sandbox** | Sandbox analysis |
| **Gmail SMTP** | Email notifications |

---

## 🔍 CHỨC NĂNG CHÍNH

### 1. Quản Lý Người Dùng

#### Đăng Ký (Register)
```python
- Input: username, password, email
- Validation: email format, password strength
- Hash: bcrypt password hashing
- Output: User account created
```

#### Đăng Nhập (Login)
```python
- Input: username/email, password
- Authentication: Database verification
- Session: Non-persistent (closes on browser exit)
- Timeout: 1 hour of inactivity
- Output: JWT-like session token
```

#### Phân Quyền (RBAC)
```python
- Roles: admin, analyst, viewer
- admin: Full access
- analyst: Analysis + Reports
- viewer: Read-only
```

### 2. Phân Tích File

#### Upload File
- Hỗ trợ: EXE, DLL, PDF, DOC, ZIP, etc.
- Giới hạn: 50MB
- Validation: File type, size, signature

#### Static Analysis
```python
1. File Information
   - Name, Size, Type
   - MD5, SHA1, SHA256 hashes
   - Entropy calculation

2. PE Analysis (for executables)
   - Headers (DOS, NT, Optional)
   - Sections (.text, .data, .rdata, etc.)
   - Imports (DLLs and functions)
   - Exports
   - Resources
   - Compiler/Linker info

3. Suspicious Patterns
   - Packer detection (UPX, ASPack, etc.)
   - Obfuscation techniques
   - Anti-debugging
   - Anti-VM
   - Suspicious strings
```

#### Dynamic Analysis (Sandbox)
```python
1. Behavioral Analysis
   - Process creation
   - File system activity
   - Registry modifications
   - Network connections
   - API calls

2. Network Analysis
   - DNS queries
   - HTTP/HTTPS requests
   - IP connections
   - Downloaded files
```

#### IOC Extraction
```python
Extracted IOCs:
- IP Addresses (IPv4/IPv6)
- Domain Names
- URLs
- Email Addresses
- File Hashes (MD5/SHA1/SHA256)
- Crypto Wallets (Bitcoin, Ethereum)
- Registry Keys
- File Paths
- CVE IDs
```

#### VirusTotal Check
```python
- Hash lookup
- File upload
- Detection ratio (X/70+ engines)
- Individual AV results
- Community comments
```

#### Threat Scoring
```python
Score Calculation (0-100):
- Base score: 0
- PE anomalies: +10-20
- Suspicious imports: +5-15
- Packer detected: +15-25
- IOCs found: +10-30
- VirusTotal detections: +20-40
- Behavioral indicators: +10-30

Classification:
- 0-30: Low Risk (Green)
- 31-60: Medium Risk (Yellow)
- 61-80: High Risk (Orange)
- 81-100: Critical Risk (Red)
```

### 3. Quarantine System

#### Auto Quarantine
```python
Trigger Conditions:
- Threat score > 60
- VirusTotal detection ratio > 30%
- Known malware hash
- Dangerous behavior detected

Actions:
1. Copy file to quarantine folder
2. XOR encrypt (key: 0xAA)
3. Save metadata to database
4. Delete original file (optional)
5. Log action
```

#### Manual Quarantine
```python
- User can manually quarantine any file
- Specify reason
- Same encryption process
- Audit logged
```

#### Restore from Quarantine
```python
1. Decrypt file (XOR)
2. Restore to original/custom location
3. Update database status
4. Log restore action
```

#### Delete from Quarantine
```python
1. Permanent deletion
2. Secure file removal
3. Update database
4. Log deletion
```

### 4. Reporting System

#### PDF Reports
```python
Report Contents:
1. Executive Summary
   - File name, hash, size
   - Threat level (color-coded)
   - Detection summary

2. Analysis Details
   - Static analysis results
   - PE structure (if applicable)
   - Suspicious patterns found

3. IOC Information
   - All extracted IOCs
   - Categorized by type
   - Threat intelligence

4. VirusTotal Results
   - Detection ratio
   - Top AV detections
   - Scan date

5. Recommendations
   - Action to take
   - Remediation steps
   - Prevention tips

Features:
- Professional design
- Charts and graphs
- Color-coded threat levels
- Downloadable as PDF
```

#### Email Alerts
```python
Auto-send when:
- High/Critical threat detected
- Threshold exceeded

Email includes:
- HTML formatted alert
- Threat summary
- PDF report attachment
- Timestamp and user info

SMTP Configuration:
- Gmail SMTP support
- Custom SMTP server
- TLS/SSL encryption
```

### 5. Audit Logging

```python
Logged Events:
- User login/logout
- File uploads
- Analysis performed
- Quarantine actions
- Report generation
- Email sent
- Configuration changes

Log Fields:
- Timestamp
- User ID/Username
- Action type
- Description
- IP address
- Resource ID
- Result (success/failure)

Storage:
- SQLite database
- Persistent logs
- Searchable
- Exportable
```

---

## 📊 CƠ SỞ DỮ LIỆU

### 1. Schema Design

#### Table: users
```sql
CREATE TABLE users (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    username TEXT UNIQUE NOT NULL,
    password TEXT NOT NULL,  -- bcrypt hashed
    email TEXT UNIQUE NOT NULL,
    role TEXT DEFAULT 'analyst',
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    last_login TIMESTAMP
);
```

#### Table: analysis_reports
```sql
CREATE TABLE analysis_reports (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    user_id INTEGER,
    filename TEXT NOT NULL,
    file_hash TEXT NOT NULL,
    file_size INTEGER,
    threat_level TEXT,
    threat_score INTEGER,
    analysis_date TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    report_path TEXT,
    iocs TEXT,  -- JSON
    virustotal_result TEXT,  -- JSON
    FOREIGN KEY (user_id) REFERENCES users(id)
);
```

#### Table: quarantined_files
```sql
CREATE TABLE quarantined_files (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    original_filename TEXT NOT NULL,
    original_path TEXT,
    file_hash TEXT NOT NULL,
    threat_level TEXT,
    threat_details TEXT,  -- JSON
    quarantined_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    quarantined_by INTEGER,
    encrypted_path TEXT NOT NULL,
    status TEXT DEFAULT 'quarantined',
    reason TEXT,
    FOREIGN KEY (quarantined_by) REFERENCES users(id)
);
```

#### Table: audit_logs
```sql
CREATE TABLE audit_logs (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    timestamp TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    user_id INTEGER,
    username TEXT,
    action_type TEXT NOT NULL,
    action_description TEXT,
    ip_address TEXT,
    resource_type TEXT,
    resource_id TEXT,
    result TEXT DEFAULT 'success',
    FOREIGN KEY (user_id) REFERENCES users(id)
);
```

### 2. Sample Data

```python
# Default Users
admin:admin123 (role: admin, email: admin@example.com)
analyst1:analyst123 (role: analyst, email: analyst@example.com)
viewer1:viewer123 (role: viewer, email: viewer@example.com)
```

---

## 🎨 GIAO DIỆN NGƯỜI DÙNG

### 1. Trang Đăng Nhập (Login Page)
```
Features:
- Clean, modern design
- Username/Email + Password
- Remember me option
- Link to registration
- Error messages
- Security icons
```

### 2. Trang Đăng Ký (Register Page)
```
Features:
- Username field
- Email field (with validation)
- Password field (strength indicator)
- Confirm password
- Success/Error messages
```

### 3. Trang Chủ (Dashboard)
```
Features:
- File upload section
- Drag & drop support
- File type icons
- Recent analyses
- Quick statistics
- Navigation menu
- User info display
- Logout button
```

### 4. Trang Phân Tích (Analysis Page)
```
Features:
- File information card
- Threat score gauge
- Analysis progress
- Result sections (tabbed)
  - Static Analysis
  - Dynamic Analysis
  - IOCs
  - VirusTotal
- Action buttons
  - Download Report
  - Send Email
  - Quarantine
```

### 5. Trang Báo Cáo (Reports Page)
```
Features:
- Table of all reports
- Sortable columns
- Search/Filter
- Download buttons
- View details
- Date range filter
```

### 6. Trang Cách Ly (Quarantine Page)
```
Features:
- List of quarantined files
- Threat level indicators
- Action buttons (Restore/Delete)
- Search functionality
- Details modal
```

---

## 🔐 BẢO MẬT

### 1. Authentication Security

```python
✅ Password Hashing (bcrypt)
✅ Session Management (non-persistent)
✅ Session Timeout (1 hour)
✅ Secure Cookies (HttpOnly, SameSite)
✅ CSRF Protection
✅ Login Rate Limiting
✅ Account Lockout (after failed attempts)
```

### 2. Authorization (RBAC)

```python
Roles and Permissions:
┌──────────┬──────────┬──────────┬──────────┐
│ Feature  │  Admin   │ Analyst  │  Viewer  │
├──────────┼──────────┼──────────┼──────────┤
│ Upload   │    ✅    │    ✅    │    ❌    │
│ Analyze  │    ✅    │    ✅    │    ❌    │
│ Reports  │    ✅    │    ✅    │    ✅    │
│ Quarant. │    ✅    │    ✅    │    ❌    │
│ Users    │    ✅    │    ❌    │    ❌    │
│ Config   │    ✅    │    ❌    │    ❌    │
│ Audit    │    ✅    │    ✅    │    ❌    │
└──────────┴──────────┴──────────┴──────────┘
```

### 3. File Security

```python
✅ File type validation
✅ File size limits (50MB)
✅ Signature verification
✅ Sandbox execution
✅ Quarantine encryption (XOR)
✅ Secure file deletion
✅ Path traversal prevention
```

### 4. Database Security

```python
✅ SQL injection prevention (parameterized queries)
✅ Input sanitization
✅ Database encryption (optional)
✅ Backup and recovery
✅ Transaction management
```

### 5. Network Security

```python
✅ HTTPS support
✅ CORS configuration
✅ API rate limiting
✅ Input validation
✅ Output encoding
✅ Security headers
```

---

## 📈 PHÂN TÍCH MÃ ĐỘC ĐƯỢC HỖ TRỢ

### 1. Windows Executables (PE Files)
```
✅ EXE - Executable files
✅ DLL - Dynamic Link Libraries
✅ SYS - System drivers
✅ SCR - Screen savers
✅ COM - Command files
```

### 2. Documents
```
✅ PDF - Portable Document Format
✅ DOC/DOCX - Microsoft Word
✅ XLS/XLSX - Microsoft Excel
✅ PPT/PPTX - Microsoft PowerPoint
✅ RTF - Rich Text Format
```

### 3. Scripts
```
✅ JS - JavaScript
✅ VBS - VBScript
✅ PS1 - PowerShell
✅ BAT - Batch files
✅ CMD - Command scripts
```

### 4. Archives
```
✅ ZIP - ZIP archives
✅ RAR - RAR archives
✅ 7Z - 7-Zip archives
✅ TAR/GZ - TAR archives
```

### 5. Malware Types Detected

| Malware Type | Detection Method | Examples |
|--------------|------------------|----------|
| **Trojan** | PE analysis, behavior | Remote Access Trojans |
| **Ransomware** | Encryption patterns, IOCs | WannaCry, Locky |
| **Spyware** | Keylogging, network | Keyloggers, infostealers |
| **Adware** | Ad injection, tracking | Browser hijackers |
| **Rootkit** | Kernel hooks, hiding | Bootkits, kernel rootkits |
| **Worm** | Self-replication | Network worms |
| **Backdoor** | Remote access, C&C | RATs, backdoors |
| **Downloader** | Download behavior | Droppers, downloaders |
| **Cryptominer** | CPU usage, mining pools | Coinhive, XMRig |
| **Botnet** | C&C communication | Mirai, Zeus |

---

## ⚙️ CÀI ĐẶT & TRIỂN KHAI

### 1. Yêu Cầu Hệ Thống

```
Operating System: Windows 10/11, Linux, macOS
Python: 3.8 or higher
RAM: Minimum 4GB (8GB recommended)
Disk Space: 500MB + space for samples
Browser: Chrome, Edge, Firefox (latest versions)
```

### 2. Installation

```bash
# Clone repository
git clone https://github.com/username/malware-analysis-system.git
cd malware-analysis-system

# Install dependencies
pip install -r requirements.txt

# Initialize database
python database.py

# Configure settings
# Edit config.py with your API keys and settings

# Run server
python server.py
```

### 3. Configuration

```python
# config.py
VIRUSTOTAL_API_KEY = "your-vt-api-key"
SANDBOX_API_KEY = "your-sandbox-key"
EMAIL_HOST = "smtp.gmail.com"
EMAIL_PORT = 587
EMAIL_USERNAME = "your-email@gmail.com"
EMAIL_PASSWORD = "your-app-password"
```

### 4. Usage

```
1. Start server: python server.py
2. Open browser: http://localhost:8000
3. Login with default account: admin / admin123
4. Upload file for analysis
5. View results and download report
```

---

## 🧪 TESTING

### 1. Unit Tests
```python
- test_malware_analyzer.py
- test_ioc_extractor.py
- test_quarantine_manager.py
- test_database.py
- test_authentication.py
```

### 2. Integration Tests
```python
- test_file_upload.py
- test_analysis_workflow.py
- test_quarantine_workflow.py
- test_email_sending.py
```

### 3. Test Samples
```
Safe Samples:
- EICAR test file
- Clean PE files
- Legitimate documents

Malicious Samples (in controlled environment):
- WannaCry sample (encrypted)
- Locky sample (encrypted)
- Generic malware samples
```

---

## 📚 TÀI LIỆU THAM KHẢO

### 1. Documentation Files

```
- README.md - Project overview
- README_FEATURES.md - Features documentation
- GIAO_DIEN_MOI.md - UI guide
- HUONG_DAN_SU_DUNG_EMAIL.md - Email guide
- HUONG_DAN_TAI_PDF.md - PDF report guide
- HUONG_DAN_CACH_LY.md - Quarantine guide
- TAT_CA_CHUC_NANG.md - All features guide
- __START_HERE__.md - Getting started
```

### 2. External Resources

```
- VirusTotal API Documentation
- PE File Format Specification
- MITRE ATT&CK Framework
- YARA Rules Documentation
- Flask Security Best Practices
```

---

## 🚀 TÍNH NĂNG NỔI BẬT

### 1. ✅ Phân Tích Toàn Diện
- Static + Dynamic analysis
- Multiple detection methods
- IOC extraction
- VirusTotal integration

### 2. ✅ Tự Động Hóa Cao
- Auto-quarantine
- Auto-reporting
- Email alerts
- Threat scoring

### 3. ✅ Giao Diện Chuyên Nghiệp
- Modern UI/UX
- Responsive design
- Interactive charts
- Easy to use

### 4. ✅ Bảo Mật Tốt
- RBAC system
- Session management
- Encrypted storage
- Audit logging

### 5. ✅ Báo Cáo Chi Tiết
- PDF generation
- Professional layout
- IOC listing
- Recommendations

---

## 📊 KẾT QUẢ ĐẠT ĐƯỢC

### 1. Chức Năng Hoàn Thành

| Module | Hoàn Thành | Ghi Chú |
|--------|------------|---------|
| Authentication | ✅ 100% | Login, Register, Session |
| Authorization | ✅ 100% | RBAC, Permissions |
| File Upload | ✅ 100% | Validation, Storage |
| Static Analysis | ✅ 100% | PE, IOC, Hashing |
| Dynamic Analysis | ✅ 90% | Sandbox integration |
| VirusTotal | ✅ 100% | API integration |
| Quarantine | ✅ 100% | Encrypt, Restore, Delete |
| PDF Reports | ✅ 100% | Generation, Download |
| Email Alerts | ✅ 100% | SMTP, Attachments |
| Audit Logging | ✅ 100% | All events logged |
| UI/UX | ✅ 100% | Modern, Responsive |

### 2. Metrics

```
Total Lines of Code: ~15,000+
Python Files: 15+
JavaScript Files: 5+
HTML/CSS Files: 10+
Database Tables: 4
API Endpoints: 30+
Features Implemented: 50+
```

---

## 🔮 HƯỚNG PHÁT TRIỂN

### 1. Tính Năng Mới
```
🔄 Machine Learning Detection
🔄 Behavioral Analysis Enhancement
🔄 Multi-file Analysis
🔄 Real-time Monitoring
🔄 YARA Rules Integration
🔄 Cuckoo Sandbox Integration
🔄 API for External Tools
```

### 2. Cải Tiến
```
🔄 Performance Optimization
🔄 Database Migration to PostgreSQL
🔄 Docker Containerization
🔄 Kubernetes Deployment
🔄 CI/CD Pipeline
🔄 Advanced Reporting
```

---

## 🎓 KẾT LUẬN

Đồ án **Hệ Thống Phân Tích và Phát Hiện Mã Độc** đã hoàn thành xuất sắc với đầy đủ các chức năng:

### ✅ Đạt Được
1. Xây dựng thành công hệ thống phân tích mã độc tự động
2. Tích hợp đa dạng phương pháp phát hiện
3. Giao diện người dùng chuyên nghiệp và dễ sử dụng
4. Hệ thống bảo mật cao với RBAC
5. Tự động hóa quy trình phân tích và báo cáo
6. Tích hợp email alerts và PDF reports
7. Quarantine system hiệu quả

### 🎯 Giá Trị Thực Tiễn
- Có thể sử dụng trong môi trường thực tế
- Giúp phát hiện và xử lý mã độc hiệu quả
- Tiết kiệm thời gian phân tích
- Báo cáo chuyên nghiệp cho quản lý

### 📈 Kinh Nghiệm Thu Được
- Kỹ năng phân tích mã độc
- Lập trình web với Flask
- Bảo mật ứng dụng web
- Tích hợp API
- Database design
- UI/UX design

---

## 👥 THÔNG TIN LIÊN HỆ

**Sinh viên thực hiện:** [Tên sinh viên]  
**MSSV:** [Mã số sinh viên]  
**Lớp:** [Lớp]  
**Khoa:** [Khoa Công Nghệ Thông Tin]  
**Giảng viên hướng dẫn:** [Tên giảng viên]

---

**Ngày hoàn thành:** December 2024  
**Version:** 1.0.0  
**License:** MIT

---

*Báo cáo được tạo tự động bởi Malware Analysis System*

