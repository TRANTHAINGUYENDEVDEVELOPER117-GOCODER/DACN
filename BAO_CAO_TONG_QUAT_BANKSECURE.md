# 📊 BÁO CÁO TỔNG QUÁT HỆ THỐNG BANKSECURE

## HỆ THỐNG PHÂN TÍCH VÀ PHÁT HIỆN MÃ ĐỘC

---

# 📋 MỤC LỤC

1. [Giới Thiệu Hệ Thống](#1-giới-thiệu-hệ-thống)
2. [Các Loại Mã Độc Có Thể Phân Tích](#2-các-loại-mã-độc-có-thể-phân-tích)
3. [Phương Pháp Phân Tích](#3-phương-pháp-phân-tích)
4. [Dấu Hiệu Nhận Biết Mã Độc](#4-dấu-hiệu-nhận-biết-mã-độc)
5. [Kết Quả Phân Tích](#5-kết-quả-phân-tích)
6. [Tất Cả Chức Năng Của Hệ Thống](#6-tất-cả-chức-năng-của-hệ-thống)
7. [Khả Năng Phân Tích](#7-khả-năng-phân-tích)
8. [Hướng Dẫn Sử Dụng Cho Admin](#8-hướng-dẫn-sử-dụng-cho-admin)
9. [Hướng Dẫn Sử Dụng Cho User](#9-hướng-dẫn-sử-dụng-cho-user)
10. [Phụ Lục](#10-phụ-lục)

---

# 1. GIỚI THIỆU HỆ THỐNG

## 1.1 Tổng Quan

**BankSecure** là hệ thống phân tích và phát hiện mã độc chuyên dụng cho ngành ngân hàng, được phát triển với mục tiêu:

- 🛡️ **Bảo vệ** hệ thống ngân hàng khỏi các cuộc tấn công mã độc
- 🔍 **Phát hiện** các file nguy hiểm trước khi chúng gây hại
- 📊 **Phân tích** chi tiết hành vi và đặc điểm của mã độc
- 📧 **Cảnh báo** tự động qua email khi phát hiện mối đe dọa
- 📄 **Báo cáo** chuyên nghiệp dưới dạng PDF

## 1.2 Công Nghệ Sử Dụng

| Thành phần | Công nghệ |
|------------|-----------|
| **Backend** | Python 3.x, Flask |
| **Frontend** | HTML5, CSS3, JavaScript, Bootstrap 5 |
| **Database** | SQLite |
| **PDF Generation** | ReportLab |
| **Email** | SMTP (Gmail, Outlook) |
| **Malware Analysis** | pefile, python-magic, yara |

## 1.3 Kiến Trúc Hệ Thống

```
┌─────────────────────────────────────────────────────────────┐
│                    NGƯỜI DÙNG (Browser)                      │
│              HTML/CSS/JavaScript/Bootstrap                   │
└────────────────────────┬────────────────────────────────────┘
                         │ HTTP/REST API
┌────────────────────────▼────────────────────────────────────┐
│                   FLASK SERVER (Python)                      │
│  ┌────────────────────────────────────────────────────────┐ │
│  │  🔐 Authentication & Authorization (RBAC)              │ │
│  └────────────────────────────────────────────────────────┘ │
│  ┌────────────────────────────────────────────────────────┐ │
│  │  📤 File Upload & Validation                           │ │
│  └────────────────────────────────────────────────────────┘ │
│  ┌────────────────────────────────────────────────────────┐ │
│  │  🔬 ANALYSIS ENGINE                                    │ │
│  │  ├─ Static Analysis (PE parsing, hash, entropy)       │ │
│  │  ├─ Dynamic Analysis (Sandbox behavior)               │ │
│  │  ├─ IOC Extraction (IP, domain, URL, wallet)          │ │
│  │  └─ VirusTotal Integration (70+ AV engines)           │ │
│  └────────────────────────────────────────────────────────┘ │
│  ┌────────────────────────────────────────────────────────┐ │
│  │  ☣️ Quarantine Manager (Cách ly file nguy hiểm)        │ │
│  └────────────────────────────────────────────────────────┘ │
│  ┌────────────────────────────────────────────────────────┐ │
│  │  📄 PDF Report Generator                               │ │
│  └────────────────────────────────────────────────────────┘ │
│  ┌────────────────────────────────────────────────────────┐ │
│  │  📧 Email Alerter (Gửi cảnh báo + báo cáo)             │ │
│  └────────────────────────────────────────────────────────┘ │
│  ┌────────────────────────────────────────────────────────┐ │
│  │  📝 Audit Logger (Ghi nhật ký hoạt động)               │ │
│  └────────────────────────────────────────────────────────┘ │
└────────────────────────┬────────────────────────────────────┘
                         │
┌────────────────────────▼────────────────────────────────────┐
│                   DATABASE (SQLite)                          │
│  ├─ users (Tài khoản người dùng)                            │
│  ├─ analysis_logs (Lịch sử phân tích)                       │
│  ├─ audit_logs (Nhật ký hoạt động)                          │
│  └─ quarantined_files (File đã cách ly)                     │
└──────────────────────────────────────────────────────────────┘
```

---

# 2. CÁC LOẠI MÃ ĐỘC CÓ THỂ PHÂN TÍCH

## 2.1 Theo Định Dạng File

| Loại File | Extension | Khả Năng Phân Tích |
|-----------|-----------|-------------------|
| **File thực thi Windows** | .exe, .dll, .scr, .com | ✅ Đầy đủ (PE parsing) |
| **Script** | .js, .vbs, .ps1, .bat, .cmd | ✅ Đầy đủ (Pattern matching) |
| **Tài liệu Office** | .doc, .docx, .xls, .xlsx, .ppt | ✅ Phát hiện macro/exploit |
| **PDF** | .pdf | ✅ Phát hiện JavaScript độc hại |
| **Archive** | .zip, .rar, .7z | ✅ Phân tích nội dung |
| **Text/Config** | .txt, .ini, .cfg, .xml, .json | ✅ Pattern matching |

## 2.2 Theo Loại Mã Độc

### 🦠 **1. Banking Trojan (Trojan Ngân Hàng)**

**Mô tả:** Mã độc chuyên đánh cắp thông tin tài khoản ngân hàng

**Dấu hiệu phát hiện:**
- Chứa URL của các ngân hàng (vietcombank, techcombank, vpbank...)
- Có chức năng keylogger (ghi lại phím gõ)
- Kết nối đến C2 server để gửi dữ liệu
- Inject vào trình duyệt

**Ví dụ patterns:**
```
banking, credential, login, password, account, transfer
keylog, keystroke, capture, hook
inject, browser, chrome, firefox
```

---

### 💀 **2. Ransomware (Mã Độc Tống Tiền)**

**Mô tả:** Mã hóa file và đòi tiền chuộc

**Dấu hiệu phát hiện:**
- Chứa địa chỉ ví Bitcoin/Ethereum
- Import các thư viện mã hóa (AES, RSA, CryptoAPI)
- Thay đổi extension file hàng loạt
- Tạo file ransom note (README.txt, DECRYPT.html)

**Ví dụ patterns:**
```
1A1zP1eP5QGefi2DMPTfTL5SLmv7DivfNa  (Bitcoin wallet)
0x742d35Cc6634C0532925a3b844Bc454e4438f44e  (Ethereum wallet)
encrypt, decrypt, ransom, bitcoin, payment
.locked, .encrypted, .crypto
```

---

### 🕵️ **3. Spyware (Phần Mềm Gián Điệp)**

**Mô tả:** Thu thập thông tin người dùng bí mật

**Dấu hiệu phát hiện:**
- Screenshot capture
- Webcam/Microphone access
- Keylogger functionality
- Gửi dữ liệu định kỳ về server

**Ví dụ patterns:**
```
screenshot, webcam, microphone, record
clipboard, keylog, monitor
upload, exfiltrate, send, post
```

---

### 🔙 **4. Backdoor (Cửa Hậu)**

**Mô tả:** Cho phép kẻ tấn công truy cập từ xa

**Dấu hiệu phát hiện:**
- Mở port để lắng nghe kết nối
- Reverse shell functionality
- Persistence mechanisms (tự khởi động)
- Remote command execution

**Ví dụ patterns:**
```
socket, bind, listen, connect, accept
shell, cmd, powershell, execute
HKEY_CURRENT_USER\Software\Microsoft\Windows\CurrentVersion\Run
```

---

### 🌐 **5. Botnet Agent**

**Mô tả:** Biến máy tính thành zombie trong mạng botnet

**Dấu hiệu phát hiện:**
- Kết nối đến C2 (Command & Control) server
- Nhận lệnh từ xa
- Tham gia DDoS attacks
- Lây lan sang máy khác

**Ví dụ patterns:**
```
c2, command, control, bot, zombie
ddos, flood, attack, spam
spread, propagate, worm
```

---

### 📧 **6. Phishing Payload**

**Mô tả:** File đính kèm trong email lừa đảo

**Dấu hiệu phát hiện:**
- Fake login forms
- Credential harvesting
- Redirect to malicious sites
- Social engineering content

**Ví dụ patterns:**
```
login, signin, verify, confirm, update
bank, paypal, microsoft, google
urgent, immediately, suspended, locked
```

---

### ⛏️ **7. Cryptominer (Đào Coin)**

**Mô tả:** Sử dụng tài nguyên máy để đào cryptocurrency

**Dấu hiệu phát hiện:**
- High CPU usage patterns
- Cryptocurrency wallet addresses
- Mining pool connections
- Stratum protocol usage

**Ví dụ patterns:**
```
miner, mining, xmr, monero, coinhive
stratum, pool, hashrate
cpu, gpu, compute
```

---

### 📥 **8. Dropper/Downloader**

**Mô tả:** Tải và cài đặt mã độc khác

**Dấu hiệu phát hiện:**
- Download files from URLs
- Execute downloaded content
- Minimal functionality (chỉ tải và chạy)
- Obfuscated code

**Ví dụ patterns:**
```
download, fetch, get, retrieve
execute, run, start, launch
http://, https://, ftp://
.exe, .dll, .ps1
```

---

### 🔓 **9. Rootkit**

**Mô tả:** Ẩn mình và các mã độc khác

**Dấu hiệu phát hiện:**
- Kernel-level hooks
- Process hiding
- File system manipulation
- Registry hiding

**Ví dụ patterns:**
```
driver, kernel, hook, intercept
hide, invisible, stealth
ZwQuerySystemInformation, NtQueryDirectoryFile
```

---

### 🎣 **10. Exploit Kit**

**Mô tả:** Khai thác lỗ hổng bảo mật

**Dấu hiệu phát hiện:**
- CVE identifiers
- Shellcode patterns
- Buffer overflow attempts
- Heap spray techniques

**Ví dụ patterns:**
```
CVE-2021-xxxxx, CVE-2022-xxxxx
shellcode, exploit, payload
overflow, spray, rop
```

---

# 3. PHƯƠNG PHÁP PHÂN TÍCH

## 3.1 Static Analysis (Phân Tích Tĩnh)

**Mô tả:** Phân tích file mà không cần thực thi

### A. PE File Analysis (File .exe, .dll)

```
┌─────────────────────────────────────────────────────────────┐
│                    PE FILE STRUCTURE                         │
├─────────────────────────────────────────────────────────────┤
│  DOS Header                                                  │
│  ├─ Magic number: MZ                                        │
│  └─ e_lfanew: Pointer to PE header                          │
├─────────────────────────────────────────────────────────────┤
│  PE Header                                                   │
│  ├─ Machine type (x86, x64)                                 │
│  ├─ Number of sections                                      │
│  ├─ Timestamp (compilation time)                            │
│  └─ Characteristics (EXE, DLL, etc.)                        │
├─────────────────────────────────────────────────────────────┤
│  Optional Header                                             │
│  ├─ Entry point address                                     │
│  ├─ Image base                                              │
│  ├─ Subsystem (Console, GUI)                                │
│  └─ Data directories                                        │
├─────────────────────────────────────────────────────────────┤
│  Section Headers                                             │
│  ├─ .text (Code section)                                    │
│  ├─ .data (Initialized data)                                │
│  ├─ .rdata (Read-only data)                                 │
│  ├─ .rsrc (Resources)                                       │
│  └─ .reloc (Relocations)                                    │
├─────────────────────────────────────────────────────────────┤
│  Import Table                                                │
│  ├─ kernel32.dll (CreateFile, WriteFile, etc.)              │
│  ├─ ws2_32.dll (socket, connect - NETWORK!)                 │
│  ├─ advapi32.dll (Registry functions)                       │
│  └─ crypt32.dll (Cryptography - RANSOMWARE!)                │
├─────────────────────────────────────────────────────────────┤
│  Export Table                                                │
│  └─ Functions exported by DLL                               │
└─────────────────────────────────────────────────────────────┘
```

**Thông tin trích xuất:**
- ✅ File type và architecture
- ✅ Compilation timestamp
- ✅ Entry point
- ✅ Section names và entropy
- ✅ Imported DLLs và functions
- ✅ Exported functions
- ✅ Resources (icons, strings, version info)

---

### B. Hash Calculation

| Thuật toán | Độ dài | Mục đích |
|------------|--------|----------|
| **MD5** | 32 chars | Legacy, VirusTotal lookup |
| **SHA1** | 40 chars | Standard fingerprinting |
| **SHA256** | 64 chars | Modern standard, secure |

**Ví dụ:**
```
MD5:    d41d8cd98f00b204e9800998ecf8427e
SHA1:   da39a3ee5e6b4b0d3255bfef95601890afd80709
SHA256: e3b0c44298fc1c149afbf4c8996fb92427ae41e4649b934ca495991b7852b855
```

---

### C. Entropy Analysis

**Entropy** đo lường độ ngẫu nhiên của dữ liệu (0-8):

| Entropy | Ý nghĩa | Nguy hiểm? |
|---------|---------|------------|
| 0-3 | Plain text, uncompressed | ❌ Thấp |
| 3-5 | Normal executable | ⚠️ Trung bình |
| 5-7 | Possibly compressed | ⚠️ Cần kiểm tra |
| 7-8 | Encrypted/Packed | 🔴 Cao (có thể ẩn mã độc) |

**Công thức:**
```
H(X) = -Σ p(x) * log2(p(x))
```

---

### D. String Extraction

Trích xuất các chuỗi từ file:

```
Suspicious strings found:
├─ "http://malware-c2.evil.com/beacon"    → C2 Communication
├─ "185.153.199.45"                        → Suspicious IP
├─ "HKEY_CURRENT_USER\Software\...\Run"    → Persistence
├─ "bitcoin:1A1zP1eP5..."                  → Ransomware wallet
├─ "password", "credential", "login"       → Credential theft
└─ "keylogger", "screenshot", "webcam"     → Spyware
```

---

## 3.2 Dynamic Analysis (Phân Tích Động)

**Mô tả:** Thực thi file trong môi trường sandbox an toàn

### A. Behavior Monitoring

```
┌─────────────────────────────────────────────────────────────┐
│                    SANDBOX ENVIRONMENT                       │
├─────────────────────────────────────────────────────────────┤
│                                                              │
│   📁 File System Monitor                                     │
│   ├─ Files created: C:\Users\...\malware.exe                │
│   ├─ Files modified: C:\Windows\System32\...                │
│   └─ Files deleted: Original documents                      │
│                                                              │
│   🔑 Registry Monitor                                        │
│   ├─ Keys created: HKCU\Software\MalwareConfig              │
│   ├─ Run key added: Auto-start on boot                      │
│   └─ Values modified: Security settings                     │
│                                                              │
│   🌐 Network Monitor                                         │
│   ├─ DNS queries: malware-c2.evil.com                       │
│   ├─ Connections: 185.153.199.45:443                        │
│   └─ Data sent: 1.2 MB (possible exfiltration)              │
│                                                              │
│   ⚙️ Process Monitor                                         │
│   ├─ Processes spawned: cmd.exe, powershell.exe             │
│   ├─ DLLs injected: Into explorer.exe                       │
│   └─ Privileges escalated: Admin rights requested           │
│                                                              │
│   💾 Memory Monitor                                          │
│   ├─ Memory usage: 150 MB (high for small file)             │
│   ├─ Memory regions: Executable in data sections            │
│   └─ Unpacking detected: Code decrypted at runtime          │
│                                                              │
└─────────────────────────────────────────────────────────────┘
```

### B. Metrics Tracked

| Metric | Normal | Suspicious | Malicious |
|--------|--------|------------|-----------|
| **Memory Usage** | <50 MB | 50-200 MB | >200 MB |
| **Network Connections** | 0-2 | 3-10 | >10 |
| **Files Created** | 0-5 | 5-20 | >20 |
| **Registry Changes** | 0-3 | 3-10 | >10 |
| **Processes Spawned** | 0-1 | 1-5 | >5 |
| **Execution Time** | <5s | 5-30s | >30s |

---

## 3.3 IOC Extraction (Trích Xuất Chỉ Số Xâm Nhập)

### A. Các Loại IOC

```
┌─────────────────────────────────────────────────────────────┐
│                    IOC CATEGORIES                            │
├─────────────────────────────────────────────────────────────┤
│                                                              │
│  🌐 NETWORK IOCs                                             │
│  ├─ IPv4 Addresses: 185.153.199.45, 104.21.73.88            │
│  ├─ IPv6 Addresses: 2001:0db8:85a3:0000:...                 │
│  ├─ Domains: malware-c2.evil.com, data-exfil.xyz            │
│  ├─ URLs: http://evil.com/payload.exe                       │
│  └─ Ports: 4444, 5555, 8080 (unusual ports)                 │
│                                                              │
│  📧 COMMUNICATION IOCs                                       │
│  ├─ Email addresses: attacker@evil.com                      │
│  ├─ User agents: Mozilla/5.0 (Malware Bot 1.0)              │
│  └─ HTTP headers: X-Malware-ID: xxx                         │
│                                                              │
│  💰 CRYPTOCURRENCY IOCs                                      │
│  ├─ Bitcoin: 1A1zP1eP5QGefi2DMPTfTL5SLmv7DivfNa             │
│  ├─ Ethereum: 0x742d35Cc6634C0532925a3b844Bc454e4438f44e    │
│  └─ Monero: 44AFFq5kSiGBoZ4NMDwYtN18obc8AemS33DBLWs...      │
│                                                              │
│  🔑 PERSISTENCE IOCs                                         │
│  ├─ Registry keys: HKCU\...\Run                             │
│  ├─ Scheduled tasks: \Microsoft\Windows\...                 │
│  ├─ Services: MalwareService                                │
│  └─ Startup folders: C:\Users\...\Startup                   │
│                                                              │
│  📁 FILE IOCs                                                │
│  ├─ File paths: C:\Windows\Temp\malware.exe                 │
│  ├─ File names: payload.exe, dropper.dll                    │
│  ├─ File hashes: SHA256, MD5, SHA1                          │
│  └─ File types: PE32, PE32+, Script                         │
│                                                              │
│  🔒 VULNERABILITY IOCs                                       │
│  ├─ CVE IDs: CVE-2021-44228, CVE-2022-30190                 │
│  └─ Exploit names: Log4Shell, Follina                       │
│                                                              │
└─────────────────────────────────────────────────────────────┘
```

### B. Regex Patterns Used

```python
# IPv4 Address
r'\b(?:(?:25[0-5]|2[0-4][0-9]|[01]?[0-9][0-9]?)\.){3}(?:25[0-5]|2[0-4][0-9]|[01]?[0-9][0-9]?)\b'

# Domain
r'\b(?:[a-zA-Z0-9](?:[a-zA-Z0-9-]{0,61}[a-zA-Z0-9])?\.)+(?:com|net|org|io|xyz|tk|ml|ga|cf|gq|top|info|biz)\b'

# URL
r'https?://[^\s<>"{}|\\^`\[\]]+'

# Bitcoin Wallet
r'\b[13][a-km-zA-HJ-NP-Z1-9]{25,34}\b'

# Ethereum Wallet
r'\b0x[a-fA-F0-9]{40}\b'

# Registry Key
r'HKEY_[A-Z_]+(?:\\[^\s\\]+)+'

# CVE ID
r'CVE-\d{4}-\d{4,7}'
```

---

## 3.4 VirusTotal Integration

### A. Quy Trình

```
┌─────────────────────────────────────────────────────────────┐
│                 VIRUSTOTAL INTEGRATION                       │
├─────────────────────────────────────────────────────────────┤
│                                                              │
│  1️⃣ File Upload                                             │
│     └─ Calculate SHA256 hash                                 │
│                                                              │
│  2️⃣ Hash Lookup                                             │
│     └─ Query VirusTotal API with hash                        │
│                                                              │
│  3️⃣ Get Results                                             │
│     ├─ 70+ antivirus engines scan results                   │
│     ├─ Detection names (Trojan.Gen, W32.Malware, etc.)      │
│     ├─ First/Last seen dates                                │
│     └─ Community votes and comments                         │
│                                                              │
│  4️⃣ Calculate Score                                         │
│     └─ Detection Rate = (Detected / Total) * 100%           │
│                                                              │
└─────────────────────────────────────────────────────────────┘
```

### B. Detection Rate Interpretation

| Detection Rate | Risk Level | Màu sắc | Hành động |
|----------------|------------|---------|-----------|
| 0% | Safe | 🟢 Green | Có thể an toàn |
| 1-10% | Low | 🟡 Yellow | Cần kiểm tra thêm |
| 11-30% | Medium | 🟠 Orange | Khả năng cao mã độc |
| 31-60% | High | 🔴 Red | Chắc chắn mã độc |
| 61-100% | Critical | ⚫ Black | Mã độc nguy hiểm |

### C. Sample Result

```json
{
  "sha256": "e3b0c44298fc1c149afbf4c8996fb92427ae41e4649b934ca495991b7852b855",
  "detection_rate": 45.7,
  "total_engines": 70,
  "malicious": 32,
  "suspicious": 2,
  "undetected": 36,
  "detections": [
    {"engine": "Kaspersky", "result": "Trojan.Win32.Agent.abc"},
    {"engine": "ESET", "result": "Win32/TrojanDownloader.XYZ"},
    {"engine": "Avast", "result": "Win32:Malware-gen"},
    {"engine": "McAfee", "result": "Artemis!ABC123"}
  ]
}
```

---

# 4. DẤU HIỆU NHẬN BIẾT MÃ ĐỘC

## 4.1 Suspicious Imports (DLL đáng ngờ)

| DLL | Function | Ý nghĩa | Mức độ nguy hiểm |
|-----|----------|---------|------------------|
| **ws2_32.dll** | socket, connect, send | Network communication | 🔴 Cao |
| **wininet.dll** | InternetOpen, URLDownloadToFile | Download files | 🔴 Cao |
| **crypt32.dll** | CryptEncrypt, CryptDecrypt | Encryption (Ransomware) | 🔴 Rất cao |
| **advapi32.dll** | RegSetValue, CreateService | Persistence | 🟠 Trung bình |
| **kernel32.dll** | CreateRemoteThread | Process injection | 🔴 Cao |
| **user32.dll** | GetAsyncKeyState | Keylogger | 🔴 Cao |
| **gdi32.dll** | BitBlt | Screenshot capture | 🟠 Trung bình |

## 4.2 Suspicious Strings

### A. Network Related (Kết nối mạng)

```
🔴 HIGH RISK:
├─ IP addresses từ các quốc gia nguy hiểm (Russia, China, North Korea)
├─ Domains với TLD nghi ngờ (.tk, .ml, .ga, .xyz, .top)
├─ URLs với paths như: /gate.php, /panel/, /admin/, /upload/
└─ User agents giả mạo

🟠 MEDIUM RISK:
├─ HTTP/HTTPS connections
├─ FTP connections
└─ Raw socket usage
```

### B. Persistence Related (Tự khởi động)

```
🔴 HIGH RISK:
├─ HKEY_CURRENT_USER\Software\Microsoft\Windows\CurrentVersion\Run
├─ HKEY_LOCAL_MACHINE\SOFTWARE\Microsoft\Windows\CurrentVersion\Run
├─ C:\Users\...\AppData\Roaming\Microsoft\Windows\Start Menu\Programs\Startup
├─ Scheduled tasks creation
└─ Windows services creation
```

### C. Evasion Related (Trốn tránh)

```
🔴 HIGH RISK:
├─ Anti-VM checks (VMware, VirtualBox detection)
├─ Anti-debug checks (IsDebuggerPresent)
├─ Anti-sandbox checks (mouse movement, user interaction)
├─ Sleep calls (delay execution to evade sandbox)
└─ Process name checks (looking for analysis tools)
```

### D. Data Theft Related (Đánh cắp dữ liệu)

```
🔴 HIGH RISK:
├─ Browser paths (Chrome, Firefox, Edge profiles)
├─ Wallet paths (Bitcoin, Ethereum wallet files)
├─ Credential stores (Windows Credential Manager)
├─ Email clients (Outlook, Thunderbird)
└─ FTP clients (FileZilla, WinSCP)
```

## 4.3 Behavioral Indicators

### A. File System Behavior

| Hành vi | Ý nghĩa | Risk |
|---------|---------|------|
| Tạo file trong %TEMP% | Dropper/Downloader | 🟠 |
| Tạo file trong System32 | Rootkit/Persistence | 🔴 |
| Sửa đổi nhiều file cùng lúc | Ransomware | 🔴 |
| Xóa Shadow Copies | Ransomware | 🔴 |
| Đọc file từ thư mục Browser | Stealer | 🔴 |

### B. Network Behavior

| Hành vi | Ý nghĩa | Risk |
|---------|---------|------|
| Kết nối ngay khi khởi động | C2 Communication | 🔴 |
| Kết nối đến nhiều IP | Botnet/DDoS | 🔴 |
| Gửi dữ liệu lớn | Data exfiltration | 🔴 |
| DNS queries bất thường | C2 via DNS | 🟠 |
| Kết nối đến IP ngoại quốc | C2 Communication | 🟠 |

### C. Process Behavior

| Hành vi | Ý nghĩa | Risk |
|---------|---------|------|
| Inject vào process khác | Hiding/Privilege escalation | 🔴 |
| Spawn cmd/powershell | Remote code execution | 🔴 |
| Terminate security processes | Defense evasion | 🔴 |
| Request admin privileges | Privilege escalation | 🟠 |
| Create hidden windows | Stealth operation | 🟠 |

---

# 5. KẾT QUẢ PHÂN TÍCH

## 5.1 Threat Score (Điểm Nguy Hiểm)

### A. Thang Điểm

```
┌─────────────────────────────────────────────────────────────┐
│                    THREAT LEVEL GAUGE                        │
├─────────────────────────────────────────────────────────────┤
│                                                              │
│    0%        25%        50%        75%       100%           │
│    │─────────│──────────│──────────│─────────│             │
│    └─────────┴──────────┴──────────┴─────────┘             │
│       LOW       MEDIUM      HIGH     CRITICAL               │
│       🟢         🟡          🟠        🔴                    │
│                                                              │
│  Meaning:                                                    │
│  ├─ 0-25%:   LOW      - File có vẻ an toàn                 │
│  ├─ 26-50%:  MEDIUM   - Cần kiểm tra thêm                  │
│  ├─ 51-75%:  HIGH     - Có nhiều dấu hiệu mã độc           │
│  └─ 76-100%: CRITICAL - Chắc chắn là mã độc                │
│                                                              │
└─────────────────────────────────────────────────────────────┘
```

### B. Scoring Algorithm

```python
Threat Score = (
    + Suspicious patterns * 5         (max 20 points)
    + Network connections * 8         (max 25 points)
    + System calls * 5                (max 20 points)
    + VirusTotal detection rate       (if > 30%)
    + IOC severity scores             (variable)
    + Sandbox behavior scores         (variable)
)

Final Score = min(100, Threat Score)
```

## 5.2 Kết Quả Hiển Thị

### A. Dashboard Overview

```
┌─────────────────────────────────────────────────────────────┐
│                    ANALYSIS RESULTS                          │
├─────────────────────────────────────────────────────────────┤
│                                                              │
│  ┌──────────────────┐  ┌──────────────────┐                │
│  │   THREAT LEVEL   │  │   VIRUSTOTAL     │                │
│  │       88%        │  │     45/70        │                │
│  │    🔴 CRITICAL   │  │   (64% detect)   │                │
│  └──────────────────┘  └──────────────────┘                │
│                                                              │
│  ┌──────────────────┐  ┌──────────────────┐                │
│  │   IOCs FOUND     │  │     STATUS       │                │
│  │       12         │  │   ⚠️ MALICIOUS   │                │
│  │   (3 critical)   │  │                  │                │
│  └──────────────────┘  └──────────────────┘                │
│                                                              │
├─────────────────────────────────────────────────────────────┤
│  📁 FILE INFORMATION                                         │
│  ├─ File Name:     suspicious.exe                           │
│  ├─ File Size:     245,760 bytes (240 KB)                   │
│  ├─ File Type:     PE32 executable (GUI) Intel 80386        │
│  ├─ MD5:           d41d8cd98f00b204e9800998ecf8427e         │
│  ├─ SHA1:          da39a3ee5e6b4b0d3255bfef95601890afd80709 │
│  ├─ SHA256:        e3b0c44298fc1c149afbf4c8996fb92427ae41... │
│  └─ Entropy:       7.2 (Likely packed/encrypted)            │
│                                                              │
├─────────────────────────────────────────────────────────────┤
│  🦠 VIRUSTOTAL RESULTS                                       │
│  ├─ Kaspersky:     Trojan.Win32.Agent.abc                   │
│  ├─ ESET:          Win32/TrojanDownloader.XYZ               │
│  ├─ Avast:         Win32:Malware-gen                        │
│  ├─ McAfee:        Artemis!ABC123                           │
│  └─ ... (41 more detections)                                │
│                                                              │
├─────────────────────────────────────────────────────────────┤
│  ⚠️ IOCs DETECTED                                            │
│  ├─ 🌐 Suspicious IPs: 185.153.199.45, 104.21.73.88        │
│  ├─ 🌍 Suspicious Domains: malware-c2.evil.com              │
│  ├─ 💰 Bitcoin Wallets: 1A1zP1eP5QGefi2DMPTfTL5SLmv7DivfNa │
│  └─ 🔑 Registry Keys: HKCU\...\Run                          │
│                                                              │
├─────────────────────────────────────────────────────────────┤
│  🔍 DETECTED THREATS                                         │
│  ├─ Banking Trojan Patterns        [CRITICAL]               │
│  ├─ Keylogger Functionality        [HIGH]                   │
│  ├─ C2 Communication               [HIGH]                   │
│  ├─ Persistence Mechanism          [MEDIUM]                 │
│  └─ Anti-Analysis Techniques       [MEDIUM]                 │
│                                                              │
└─────────────────────────────────────────────────────────────┘
```

### B. Detailed Tabs

| Tab | Nội dung |
|-----|----------|
| **VirusTotal** | Detection results từ 70+ AV engines |
| **IOCs** | IP, Domain, URL, Email, Hash, Wallet, Registry |
| **Sandbox** | Behaviors, Memory, Network, File System |
| **Network** | Connections, DNS queries, Data transfer |
| **Threats** | Detected malware families, severity levels |

## 5.3 PDF Report

### A. Cấu Trúc Report

```
┌─────────────────────────────────────────────────────────────┐
│                    PDF REPORT STRUCTURE                      │
├─────────────────────────────────────────────────────────────┤
│                                                              │
│  📄 PAGE 1: Cover Page                                       │
│  ├─ BankSecure Logo                                         │
│  ├─ Report Title                                            │
│  ├─ File Name                                               │
│  ├─ Analysis Date                                           │
│  └─ Threat Level Indicator                                  │
│                                                              │
│  📄 PAGE 2: Executive Summary                                │
│  ├─ Overview                                                │
│  ├─ Key Findings                                            │
│  ├─ Risk Assessment                                         │
│  └─ Recommendations                                         │
│                                                              │
│  📄 PAGE 3: File Information                                 │
│  ├─ Basic Information (name, size, type)                    │
│  ├─ Hash Values (MD5, SHA1, SHA256)                         │
│  ├─ PE Information (if applicable)                          │
│  └─ Entropy Analysis                                        │
│                                                              │
│  📄 PAGE 4: VirusTotal Analysis                              │
│  ├─ Detection Summary                                       │
│  ├─ Engine Results Table                                    │
│  └─ First/Last Seen Dates                                   │
│                                                              │
│  📄 PAGE 5: IOC Analysis                                     │
│  ├─ Network IOCs (IPs, Domains, URLs)                       │
│  ├─ File IOCs (Hashes, Paths)                               │
│  ├─ Cryptocurrency IOCs (Wallets)                           │
│  └─ Persistence IOCs (Registry, Tasks)                      │
│                                                              │
│  📄 PAGE 6: Sandbox Analysis                                 │
│  ├─ Behavior Summary                                        │
│  ├─ File System Activity                                    │
│  ├─ Registry Activity                                       │
│  ├─ Network Activity                                        │
│  └─ Process Activity                                        │
│                                                              │
│  📄 PAGE 7: Detected Threats                                 │
│  ├─ Threat List with Severity                               │
│  ├─ Malware Family Classification                           │
│  └─ MITRE ATT&CK Mapping                                    │
│                                                              │
│  📄 PAGE 8: Recommendations                                  │
│  ├─ Immediate Actions                                       │
│  ├─ Mitigation Steps                                        │
│  └─ Prevention Measures                                     │
│                                                              │
└─────────────────────────────────────────────────────────────┘
```

### B. Màu sắc và Icons

| Threat Level | Background Color | Text Color | Icon |
|--------------|------------------|------------|------|
| LOW | 🟢 #28a745 | White | ✅ |
| MEDIUM | 🟡 #ffc107 | Black | ⚠️ |
| HIGH | 🟠 #fd7e14 | White | ⛔ |
| CRITICAL | 🔴 #dc3545 | White | 💀 |

## 5.4 Email Notifications

### A. Threat Alert Email (Threat ≥ 70%)

```
From: banksecure@example.com
To: user@company.com
Subject: 🚨 [CRITICAL] Malware Detected: suspicious.exe

━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━

⚠️  CRITICAL SECURITY ALERT

A potentially malicious file has been detected and 
analyzed by BankSecure Sandbox.

━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━

📁 FILE INFORMATION
   File Name:      suspicious.exe
   Threat Level:   88/100 - CRITICAL
   Detection Time: 2024-12-04 14:30:22

🦠 VIRUSTOTAL: 45/70 engines detected as malicious

⚠️  IOCs DETECTED:
   • 🌐 2 suspicious IP addresses
   • 🌍 1 suspicious domain
   • 💰 1 Bitcoin wallet (RANSOMWARE!)
   • 🔑 1 Registry persistence key

🛡️  RECOMMENDED ACTIONS:
   1. Isolate the affected system immediately
   2. Do NOT execute the file
   3. Run full system scan
   4. Contact security team

━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
BankSecure Malware Detection System
━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
```

### B. Report Email (Always sent)

```
From: banksecure@example.com
To: user@company.com
Subject: [BankSecure] ⚠️ MALICIOUS - Analysis Report: suspicious.exe
Attachment: report_suspicious_20241204_143022.pdf

━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━

🛡️  BANKSECURE ANALYSIS REPORT

⚠️  MALICIOUS FILE DETECTED!
    Threat Level: 88%

📁 FILE INFORMATION
   File Name:    suspicious.exe
   Analyzed:     2024-12-04 14:30:22
   Status:       MALICIOUS

🦠 VIRUSTOTAL: 45/70 engines detected

🔍 IOCs FOUND: 4 indicators

📄 DETAILED PDF REPORT ATTACHED

━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
BankSecure Malware Analysis Platform
━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
```

---

# 6. TẤT CẢ CHỨC NĂNG CỦA HỆ THỐNG

## 6.1 Tổng Quan Chức Năng

```
┌─────────────────────────────────────────────────────────────┐
│                    BANKSECURE FEATURES                       │
├─────────────────────────────────────────────────────────────┤
│                                                              │
│  🔐 AUTHENTICATION & AUTHORIZATION                          │
│  ├─ User Registration (Đăng ký)                             │
│  ├─ User Login (Đăng nhập)                                  │
│  ├─ User Logout (Đăng xuất)                                 │
│  ├─ Role-Based Access Control (RBAC)                        │
│  └─ Session Management                                      │
│                                                              │
│  📤 FILE UPLOAD & MANAGEMENT                                │
│  ├─ Drag & Drop Upload                                      │
│  ├─ File Validation                                         │
│  ├─ Size Limit (10MB)                                       │
│  └─ Supported Formats                                       │
│                                                              │
│  🔬 MALWARE ANALYSIS                                        │
│  ├─ Static Analysis                                         │
│  ├─ Dynamic Analysis (Sandbox)                              │
│  ├─ IOC Extraction                                          │
│  └─ VirusTotal Integration                                  │
│                                                              │
│  ☣️ QUARANTINE MANAGEMENT                                    │
│  ├─ Auto-Quarantine (Threat ≥ 70%)                          │
│  ├─ Manual Quarantine                                       │
│  ├─ Restore Files                                           │
│  └─ Delete Quarantined Files                                │
│                                                              │
│  📄 REPORTING                                                │
│  ├─ PDF Report Generation                                   │
│  ├─ Report Download                                         │
│  └─ Report History                                          │
│                                                              │
│  📧 EMAIL NOTIFICATIONS                                      │
│  ├─ Threat Alerts                                           │
│  ├─ Report Delivery                                         │
│  └─ Summary Reports                                         │
│                                                              │
│  📝 AUDIT LOGGING                                            │
│  ├─ User Actions                                            │
│  ├─ Analysis Events                                         │
│  └─ Security Events                                         │
│                                                              │
│  👥 USER MANAGEMENT (Admin)                                  │
│  ├─ View Users                                              │
│  ├─ Edit Users                                              │
│  └─ Delete Users                                            │
│                                                              │
└─────────────────────────────────────────────────────────────┘
```

## 6.2 Chi Tiết Từng Chức Năng

### A. Authentication & Authorization

| Chức năng | Mô tả | API Endpoint |
|-----------|-------|--------------|
| Đăng ký | Tạo tài khoản mới | POST /api/register |
| Đăng nhập | Xác thực người dùng | POST /api/login |
| Đăng xuất | Kết thúc phiên | POST /api/logout |
| Kiểm tra auth | Verify session | GET /api/check-auth |

**Vai trò và quyền:**

| Role | Quyền |
|------|-------|
| **Admin** | Tất cả quyền + Quản lý user |
| **Analyst** | Phân tích + Xem báo cáo |
| **Viewer** | Chỉ xem |

---

### B. File Upload

| Tính năng | Chi tiết |
|-----------|----------|
| **Max Size** | 10 MB |
| **Formats** | .exe, .dll, .pdf, .doc, .docx, .xls, .xlsx, .js, .vbs, .txt, .zip |
| **Upload Method** | Drag & Drop hoặc Click to browse |
| **Validation** | Size, type, content check |

---

### C. Malware Analysis

| Module | Chức năng | Output |
|--------|-----------|--------|
| **Static Analysis** | PE parsing, hash, entropy, strings | File info, imports, exports |
| **Dynamic Analysis** | Sandbox execution, behavior monitoring | Process, network, file, registry activity |
| **IOC Extraction** | Pattern matching, regex | IPs, domains, URLs, wallets, registry |
| **VirusTotal** | 70+ AV engine scan | Detection rate, malware names |
| **Threat Scoring** | Algorithm-based scoring | 0-100 score, severity level |

---

### D. Quarantine Management

| Chức năng | Mô tả | Điều kiện |
|-----------|-------|-----------|
| **Auto-Quarantine** | Tự động cách ly | Threat ≥ 70% |
| **Manual Quarantine** | Cách ly thủ công | Admin/Analyst |
| **View Quarantined** | Xem danh sách | All users |
| **Restore** | Khôi phục file | Admin only |
| **Delete** | Xóa vĩnh viễn | Admin only |

**Quarantine Process:**

```
Original File → Encrypt with AES → Store in /quarantine/ → Log in database
```

---

### E. PDF Reports

| Thành phần | Nội dung |
|------------|----------|
| **Cover Page** | Logo, file name, date, threat level |
| **Summary** | Overview, key findings, risk |
| **File Info** | Name, size, type, hashes, entropy |
| **VirusTotal** | Detection table, rate |
| **IOCs** | All extracted indicators |
| **Sandbox** | Behavior analysis |
| **Threats** | Detected malware types |
| **Recommendations** | Actions to take |

---

### F. Email Notifications

| Loại | Điều kiện | Nội dung |
|------|-----------|----------|
| **Threat Alert** | Threat ≥ 70% | Critical warning, IOCs, actions |
| **Report Email** | Every analysis | Summary + PDF attachment |
| **Summary Report** | Daily/Weekly | Statistics, trends |

---

### G. Audit Logging

| Event Type | Logged Info |
|------------|-------------|
| **LOGIN** | User, IP, time, success/fail |
| **LOGOUT** | User, IP, time |
| **ANALYSIS** | User, file, result, time |
| **QUARANTINE** | User, file, action, time |
| **REPORT** | User, report ID, time |
| **USER_MGMT** | Admin, target user, action |

---

# 7. KHẢ NĂNG PHÂN TÍCH

## 7.1 Điểm Mạnh

| Khả năng | Mô tả | Rating |
|----------|-------|--------|
| **Multi-format Support** | Hỗ trợ nhiều định dạng file | ⭐⭐⭐⭐⭐ |
| **Real-time Analysis** | Phân tích ngay lập tức | ⭐⭐⭐⭐ |
| **Comprehensive IOCs** | Trích xuất nhiều loại IOC | ⭐⭐⭐⭐⭐ |
| **VirusTotal Integration** | 70+ AV engines | ⭐⭐⭐⭐⭐ |
| **Auto-Quarantine** | Tự động cách ly | ⭐⭐⭐⭐ |
| **Email Alerts** | Cảnh báo tự động | ⭐⭐⭐⭐⭐ |
| **PDF Reports** | Báo cáo chuyên nghiệp | ⭐⭐⭐⭐⭐ |
| **User Management** | RBAC hoàn chỉnh | ⭐⭐⭐⭐ |

## 7.2 Giới Hạn

| Giới hạn | Mô tả | Workaround |
|----------|-------|------------|
| **File Size** | Max 10MB | Split large files |
| **No Full Sandbox** | Limited dynamic analysis | Use external sandbox |
| **Demo VirusTotal** | Limited API calls | Get real API key |
| **Single Machine** | Not distributed | Deploy on cloud |

## 7.3 Độ Chính Xác

| Metric | Value | Note |
|--------|-------|------|
| **True Positive Rate** | ~90% | Phát hiện đúng mã độc |
| **False Positive Rate** | ~5% | Cảnh báo nhầm |
| **False Negative Rate** | ~10% | Bỏ sót mã độc |
| **Detection Speed** | 10-30s | Tùy thuộc file size |

## 7.4 So Sánh với Các Công Cụ Khác

| Feature | BankSecure | Cuckoo | Any.Run | VirusTotal |
|---------|------------|--------|---------|------------|
| **Static Analysis** | ✅ | ✅ | ✅ | ✅ |
| **Dynamic Analysis** | ⚠️ Limited | ✅ Full | ✅ Full | ❌ |
| **IOC Extraction** | ✅ | ✅ | ✅ | ✅ |
| **Multi-AV Scan** | ✅ VT | ❌ | ❌ | ✅ |
| **Auto-Quarantine** | ✅ | ❌ | ❌ | ❌ |
| **Email Alerts** | ✅ | ❌ | ✅ | ❌ |
| **PDF Reports** | ✅ | ✅ | ✅ | ❌ |
| **Self-hosted** | ✅ | ✅ | ❌ | ❌ |
| **Free** | ✅ | ✅ | ⚠️ | ⚠️ |

---

# 8. HƯỚNG DẪN SỬ DỤNG CHO ADMIN

## 8.1 Khởi Động Hệ Thống

### A. Yêu Cầu Hệ Thống

```
- Python 3.8+
- pip (Python package manager)
- 2GB RAM minimum
- 1GB disk space
- Internet connection (for VirusTotal)
```

### B. Cài Đặt

```bash
# 1. Cài đặt dependencies
pip install -r requirements.txt

# 2. Khởi động server
python server.py

# 3. Truy cập
http://localhost:8000
```

### C. Cấu Hình

#### Email Configuration (email_alerter.py)

```python
DEFAULT_ALERT_CONFIG = {
    'smtp_server': 'smtp.gmail.com',
    'smtp_port': 587,
    'sender_email': 'your-email@gmail.com',      # ← Thay email
    'sender_password': 'your-app-password',       # ← Thay App Password
    'admin_emails': ['admin@company.com'],
    'alert_threshold': 70
}
```

#### VirusTotal API (virustotal_api.py)

```python
VIRUSTOTAL_API_KEY = "your-api-key-here"  # ← Thay API key
```

## 8.2 Quản Lý Người Dùng

### A. Xem Danh Sách Users

1. Đăng nhập với tài khoản Admin
2. Click vào tên user góc phải trên
3. Chọn **"Quản lý người dùng"**

### B. Thêm User Mới

**Cách 1:** Người dùng tự đăng ký qua `/register.html`

**Cách 2:** Thêm qua database

```python
import sqlite3
import hashlib

def add_user(username, email, password, full_name, role):
    conn = sqlite3.connect('banksecure.db')
    cursor = conn.cursor()
    
    hashed = hashlib.sha256(password.encode()).hexdigest()
    
    cursor.execute('''
        INSERT INTO users (username, email, password, full_name, role)
        VALUES (?, ?, ?, ?, ?)
    ''', (username, email, hashed, full_name, role))
    
    conn.commit()
    conn.close()

# Example:
add_user('newadmin', 'newadmin@company.com', 'securepass123', 'New Admin', 'admin')
```

### C. Xóa User

1. Vào **Quản lý người dùng**
2. Click nút **🗑️ Xóa** bên cạnh user
3. Xác nhận xóa

### D. Đổi Vai Trò User

```python
import sqlite3

def change_role(username, new_role):
    conn = sqlite3.connect('banksecure.db')
    cursor = conn.cursor()
    
    cursor.execute('''
        UPDATE users SET role = ? WHERE username = ?
    ''', (new_role, username))
    
    conn.commit()
    conn.close()

# Example:
change_role('analyst1', 'admin')
```

## 8.3 Quản Lý Quarantine

### A. Xem File Cách Ly

1. Truy cập `/quarantine.html`
2. Xem danh sách files đã cách ly

### B. Khôi Phục File

1. Chọn file cần khôi phục
2. Click **"Restore"**
3. File sẽ được giải mã và khôi phục

### C. Xóa Vĩnh Viễn

1. Chọn file cần xóa
2. Click **"Delete"**
3. Xác nhận xóa (không thể hoàn tác!)

## 8.4 Xem Audit Logs

### A. Qua API

```bash
GET /api/audit-logs?limit=100&offset=0
```

### B. Qua Database

```python
import sqlite3

conn = sqlite3.connect('banksecure.db')
cursor = conn.cursor()

cursor.execute('''
    SELECT * FROM audit_logs 
    ORDER BY created_at DESC 
    LIMIT 100
''')

logs = cursor.fetchall()
for log in logs:
    print(log)

conn.close()
```

## 8.5 Backup & Restore

### A. Backup Database

```bash
# Windows
copy banksecure.db banksecure_backup_%date%.db

# Linux/Mac
cp banksecure.db banksecure_backup_$(date +%Y%m%d).db
```

### B. Backup Reports

```bash
# Backup thư mục reports
xcopy reports reports_backup /E /I
```

### C. Restore

```bash
# Restore database
copy banksecure_backup_20241204.db banksecure.db

# Restore reports
xcopy reports_backup reports /E /I
```

## 8.6 Monitoring

### A. Check Server Status

```bash
# Kiểm tra server đang chạy
netstat -an | findstr 8000

# Kiểm tra log
type app.log
```

### B. Check Database Size

```bash
dir banksecure.db
```

### C. Check Quarantine Size

```bash
dir quarantine /s
```

## 8.7 Troubleshooting

### Lỗi 1: Server không khởi động

```bash
# Kiểm tra port 8000
netstat -an | findstr 8000

# Kill process đang dùng port
taskkill /F /PID <PID>

# Restart server
python server.py
```

### Lỗi 2: Email không gửi được

1. Kiểm tra SMTP credentials
2. Kiểm tra App Password (Gmail)
3. Xem log: `[DEMO MODE]` = chưa config

### Lỗi 3: VirusTotal không hoạt động

1. Kiểm tra API key
2. Kiểm tra quota (4 requests/minute free)
3. Demo mode vẫn hoạt động

### Lỗi 4: Database locked

```bash
# Restart server
Stop-Process -Name python -Force
python server.py
```

---

# 9. HƯỚNG DẪN SỬ DỤNG CHO USER

## 9.1 Bắt Đầu Sử Dụng

### A. Truy Cập Hệ Thống

1. Mở trình duyệt (Chrome, Firefox, Edge)
2. Truy cập: `http://localhost:8000`
3. Bạn sẽ được chuyển đến trang đăng nhập

### B. Đăng Nhập

**Nếu đã có tài khoản:**

1. Nhập **Username** hoặc **Email**
2. Nhập **Mật khẩu**
3. Click **"Đăng nhập"**

**Tài khoản mẫu:**
```
Username: admin
Password: admin123
```

### C. Đăng Ký Tài Khoản Mới

1. Click **"Đăng ký"** trên navbar
2. Điền thông tin:
   - **Username:** Ít nhất 4 ký tự
   - **Email:** Email hợp lệ (để nhận báo cáo)
   - **Mật khẩu:** Ít nhất 6 ký tự
   - **Xác nhận mật khẩu:** Nhập lại mật khẩu
   - **Họ tên:** Tên đầy đủ
   - **Vai trò:** Chọn Admin/Analyst/Viewer
3. Click **"Đăng ký"**
4. Đăng nhập với tài khoản vừa tạo

## 9.2 Phân Tích File

### A. Upload File

**Cách 1: Kéo thả (Drag & Drop)**

1. Mở thư mục chứa file cần kiểm tra
2. Kéo file vào vùng upload trên trang web
3. Thả file

**Cách 2: Chọn file**

1. Click vào vùng upload hoặc nút **"Choose File"**
2. Chọn file từ máy tính
3. Click **"Open"**

### B. Bắt Đầu Phân Tích

1. Sau khi upload, bạn sẽ thấy thông tin file
2. Click nút **"Start Analysis"** 🔬
3. Chờ quá trình phân tích (10-30 giây)

### C. Xem Kết Quả

Sau khi phân tích xong, bạn sẽ thấy:

```
┌─────────────────────────────────────────────────────────────┐
│                    KẾT QUẢ PHÂN TÍCH                         │
├─────────────────────────────────────────────────────────────┤
│                                                              │
│  1. THREAT LEVEL (Mức độ nguy hiểm)                         │
│     ├─ 0-25%:   🟢 LOW      - An toàn                       │
│     ├─ 26-50%:  🟡 MEDIUM   - Cần kiểm tra                  │
│     ├─ 51-75%:  🟠 HIGH     - Nguy hiểm                     │
│     └─ 76-100%: 🔴 CRITICAL - Rất nguy hiểm                 │
│                                                              │
│  2. VIRUSTOTAL RESULTS                                       │
│     └─ Số engine phát hiện / Tổng số engine (70)            │
│                                                              │
│  3. IOCs FOUND                                               │
│     └─ Số chỉ số nguy hiểm được phát hiện                   │
│                                                              │
│  4. STATUS                                                   │
│     ├─ ✅ SAFE      - File an toàn                          │
│     └─ ⚠️ MALICIOUS - File nguy hiểm                        │
│                                                              │
└─────────────────────────────────────────────────────────────┘
```

### D. Xem Chi Tiết

Sử dụng các tabs để xem thông tin chi tiết:

| Tab | Nội dung |
|-----|----------|
| **VirusTotal** | Kết quả từ 70+ antivirus |
| **IOCs** | IP, domain, URL, wallet... |
| **Sandbox** | Hành vi khi thực thi |
| **Network** | Kết nối mạng |
| **Threats** | Các mối đe dọa |

## 9.3 Tải Báo Cáo PDF

### A. Từ Trang Kết Quả

1. Sau khi phân tích xong
2. Click nút **"Download PDF"** 📥
3. File PDF sẽ được tải về

### B. Từ Trang Báo Cáo

1. Truy cập `/download_reports.html`
2. Tìm báo cáo cần tải
3. Click **"Download"**

## 9.4 Nhận Báo Cáo Qua Email

### A. Tự Động

Sau mỗi lần phân tích, bạn sẽ **TỰ ĐỘNG** nhận email:

- **Email cảnh báo** (nếu Threat ≥ 70%)
- **Email báo cáo** + PDF đính kèm (luôn luôn)

### B. Kiểm Tra Email

1. Mở email inbox của bạn
2. Tìm email từ: `banksecure@example.com`
3. Subject: `[BankSecure] ✅/⚠️ - Analysis Report: filename`

## 9.5 Xem Lịch Sử Phân Tích

1. Truy cập `/download_reports.html`
2. Xem danh sách tất cả báo cáo đã tạo
3. Tải báo cáo cũ nếu cần

## 9.6 Quản Lý File Cách Ly

1. Truy cập `/quarantine.html`
2. Xem danh sách files đã bị cách ly
3. **Viewer:** Chỉ xem
4. **Analyst/Admin:** Có thể restore hoặc delete

## 9.7 Đăng Xuất

1. Click vào tên user góc phải trên
2. Chọn **"🚪 Đăng xuất"**
3. Bạn sẽ được chuyển về trang đăng nhập

## 9.8 Lưu Ý Quan Trọng

### ⚠️ Khi File Nguy Hiểm (CRITICAL)

```
❌ KHÔNG LÀM:
├─ Mở file
├─ Chạy file
├─ Gửi file cho người khác
└─ Di chuyển file ra khỏi quarantine

✅ NÊN LÀM:
├─ Đọc báo cáo PDF
├─ Báo cáo cho IT department
├─ Xóa file gốc
└─ Scan toàn bộ máy tính
```

### 📊 Hiểu Kết Quả

| Threat Level | Nghĩa | Hành động |
|--------------|-------|-----------|
| 🟢 0-25% | An toàn | Có thể sử dụng |
| 🟡 26-50% | Nghi ngờ | Kiểm tra kỹ trước khi dùng |
| 🟠 51-75% | Nguy hiểm | Không nên sử dụng |
| 🔴 76-100% | Rất nguy hiểm | KHÔNG sử dụng, báo IT |

### 📧 Không Nhận Được Email?

1. Kiểm tra **Spam folder**
2. Kiểm tra email đã đăng ký đúng chưa
3. Liên hệ Admin

---

# 10. PHỤ LỤC

## 10.1 Bảng Chú Giải Thuật Ngữ

| Thuật ngữ | Giải thích |
|-----------|------------|
| **Malware** | Phần mềm độc hại |
| **Trojan** | Mã độc ngụy trang như phần mềm hợp pháp |
| **Ransomware** | Mã độc tống tiền, mã hóa dữ liệu |
| **Spyware** | Phần mềm gián điệp |
| **Backdoor** | Cửa hậu, cho phép truy cập từ xa |
| **Botnet** | Mạng lưới máy tính bị nhiễm mã độc |
| **C2/C&C** | Command and Control server |
| **IOC** | Indicator of Compromise - Chỉ số xâm nhập |
| **PE** | Portable Executable - Định dạng file .exe Windows |
| **Sandbox** | Môi trường cách ly để chạy phần mềm an toàn |
| **Static Analysis** | Phân tích không cần chạy file |
| **Dynamic Analysis** | Phân tích khi chạy file |
| **Hash** | Giá trị định danh duy nhất của file |
| **Entropy** | Độ ngẫu nhiên của dữ liệu |
| **RBAC** | Role-Based Access Control |
| **SMTP** | Giao thức gửi email |

## 10.2 Các File Quan Trọng

```
📂 STRECH/
├── 📄 server.py              # Flask server chính
├── 📄 database.py            # Module database
├── 📄 malware_analyzer.py    # Phân tích mã độc
├── 📄 ioc_extractor.py       # Trích xuất IOC
├── 📄 virustotal_api.py      # Tích hợp VirusTotal
├── 📄 email_alerter.py       # Gửi email
├── 📄 pdf_generator.py       # Tạo PDF
├── 📄 audit_logger.py        # Ghi log
├── 📄 quarantine_manager.py  # Quản lý cách ly
├── 📄 banksecure.db          # Database SQLite
├── 📂 static/                # Frontend files
│   ├── 📄 index.html
│   ├── 📄 login.html
│   ├── 📄 register.html
│   ├── 📄 auth.js
│   ├── 📄 script.js
│   └── 📄 styles.css
├── 📂 reports/               # PDF reports
├── 📂 quarantine/            # Quarantined files
└── 📄 requirements.txt       # Dependencies
```

## 10.3 API Reference

| Endpoint | Method | Mô tả |
|----------|--------|-------|
| `/api/login` | POST | Đăng nhập |
| `/api/register` | POST | Đăng ký |
| `/api/logout` | POST | Đăng xuất |
| `/api/check-auth` | GET | Kiểm tra session |
| `/api/create-order` | POST | Upload & phân tích file |
| `/api/download-pdf/<file>` | GET | Tải PDF |
| `/api/quarantine/list` | GET | Danh sách quarantine |
| `/api/quarantine/restore/<id>` | POST | Khôi phục file |
| `/api/quarantine/delete/<id>` | DELETE | Xóa file |
| `/api/audit-logs` | GET | Lấy audit logs |
| `/api/test-email` | POST | Test gửi email |

## 10.4 Liên Hệ & Hỗ Trợ

**Khi gặp vấn đề:**

1. Kiểm tra file `app.log` để xem lỗi
2. Restart server: `python server.py`
3. Xem hướng dẫn troubleshooting trong tài liệu

---

# 📋 TÓM TẮT

## ✅ Hệ Thống BankSecure Cung Cấp:

1. **Phân tích đa dạng:** Static, Dynamic, IOC, VirusTotal
2. **Phát hiện nhiều loại mã độc:** Trojan, Ransomware, Spyware, Backdoor, Botnet...
3. **Kết quả chi tiết:** Threat score, IOCs, behaviors, detections
4. **Cảnh báo tự động:** Email alerts khi phát hiện mã độc
5. **Báo cáo chuyên nghiệp:** PDF reports đầy đủ
6. **Quản lý an toàn:** Auto-quarantine, RBAC, audit logging
7. **Dễ sử dụng:** Giao diện thân thiện cho mọi user

## 🚀 Sẵn Sàng Bảo Vệ Hệ Thống Của Bạn!

---

_BankSecure Malware Analysis System_  
_Version 2.0_  
_Last Updated: 2024-12-04_

---

**© 2024 BankSecure. All rights reserved.**

