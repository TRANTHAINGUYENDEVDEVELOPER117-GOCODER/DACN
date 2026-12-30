# 🔌 BankSecure - API Documentation

## Base URL
```
http://localhost:8000
```

---

## 🔐 Authentication Endpoints

### Login
```http
POST /api/login
Content-Type: application/json

{
  "username": "admin",
  "password": "admin123"
}
```

**Response:**
```json
{
  "success": true,
  "user": {
    "id": 1,
    "username": "admin",
    "fullName": "Administrator",
    "role": "admin"
  }
}
```

---

### Logout
```http
POST /api/logout
```

**Response:**
```json
{
  "success": true
}
```

---

### Check Authentication
```http
GET /api/check-auth
```

**Response:**
```json
{
  "authenticated": true,
  "user": {
    "id": 1,
    "username": "admin",
    "full_name": "Administrator",
    "role": "admin"
  }
}
```

---

## 📝 User Management

### Register New User
```http
POST /api/register
Content-Type: application/json

{
  "username": "newuser",
  "password": "password123",
  "full_name": "New User",
  "role": "analyst"
}
```

**Roles:** `admin`, `analyst`, `viewer`

**Response:**
```json
{
  "message": "Đăng ký thành công"
}
```

---

## 🔍 File Analysis Endpoints

### Upload and Analyze File
```http
POST /api/create-order
Content-Type: multipart/form-data

file: [binary file data]
```

**Response:**
```json
{
  "success": true,
  "analysis_id": 123,
  "analysis_result": {
    "status": "completed",
    "is_malicious": true,
    "threat_level": 85,
    "details": {
      "file_size": 45678,
      "file_type": "text/plain",
      "file_extension": ".txt",
      "line_count": 234,
      "suspicious_patterns": 45,
      "network_connections": 12,
      "system_calls": 8,
      "sandbox_analysis": {
        "execution_time": "0.5s",
        "memory_usage": "2.3MB",
        "network_activity": true,
        "file_system_changes": false,
        "registry_changes": true,
        "suspicious_behavior": true,
        "detected_threats": [
          {
            "type": "Suspicious Code Pattern",
            "pattern": "eval(",
            "description": "Sử dụng eval() - có thể thực thi mã độc",
            "severity": "High",
            "line": 45
          }
        ]
      }
    },
    "file_hashes": {
      "md5": "5d41402abc4b2a76b9719d911017c592",
      "sha1": "aaf4c61ddcc5e8a2dabede0f3b482cd9aea9434d",
      "sha256": "2c26b46b68ffc68ff99b453c1d30413413422d706..."
    },
    "virustotal": {
      "found": true,
      "malicious": true,
      "detection_rate": 85.5,
      "stats": {
        "malicious": 61,
        "suspicious": 3,
        "undetected": 7,
        "harmless": 0
      },
      "total_engines": 71,
      "detections": [
        {
          "engine": "Kaspersky",
          "result": "HEUR:Trojan.Win32.Generic",
          "category": "malicious"
        }
      ],
      "reputation": -50,
      "tags": ["trojan", "banker"]
    },
    "iocs": {
      "ipv4": [
        {
          "ip": "185.153.199.45",
          "line": 23,
          "is_private": false,
          "is_suspicious": true
        }
      ],
      "domains": [
        {
          "domain": "banking-secure.tk",
          "line": 25,
          "tld": ".tk",
          "is_suspicious": true
        }
      ],
      "urls": [
        {
          "url": "http://data-exfil.xyz/upload",
          "line": 30,
          "scheme": "http",
          "domain": "data-exfil.xyz",
          "is_suspicious": true
        }
      ],
      "emails": ["hacker@malicious-domain.com"],
      "file_hashes": {
        "md5": [],
        "sha1": [],
        "sha256": []
      },
      "crypto_wallets": {
        "bitcoin": ["1A1zP1eP5QGefi2DMPTfTL5SLmv7DivfNa"],
        "ethereum": ["0x742d35Cc6634C0532925a3b844Bc9e7595f0bEb"]
      },
      "registry_keys": [
        "HKEY_CURRENT_USER\\Software\\Microsoft\\Windows\\CurrentVersion\\Run"
      ],
      "suspicious_indicators": [
        {
          "type": "Suspicious IP",
          "value": "185.153.199.45",
          "reason": "Known malicious IP range",
          "severity": "Critical"
        },
        {
          "type": "Cryptocurrency Wallet",
          "value": "1A1zP1eP5QGefi2DMPTfTL5SLmv7DivfNa",
          "reason": "Bitcoin wallet address found - potential ransomware",
          "severity": "Critical"
        }
      ],
      "statistics": {
        "total_ips": 3,
        "suspicious_ips": 2,
        "total_domains": 5,
        "suspicious_domains": 3,
        "total_urls": 8,
        "suspicious_urls": 6,
        "total_crypto_wallets": 2,
        "total_registry_keys": 1,
        "total_suspicious": 12
      }
    },
    "pdf_report": {
      "generated": true,
      "path": "reports/report_test_file_20241118_143022.pdf",
      "filename": "report_test_file_20241118_143022.pdf"
    },
    "email_alert_sent": true
  }
}
```

---

### Get Analysis History
```http
GET /api/analysis/logs?userId=1
```

**Response:**
```json
{
  "success": true,
  "logs": [
    {
      "id": 123,
      "userId": 1,
      "fileName": "malware.txt",
      "fileSize": 45678,
      "analysisResult": { /* full result */ },
      "createdAt": "2024-11-18 14:30:45",
      "username": "admin",
      "fullName": "Administrator"
    }
  ]
}
```

---

## 📄 PDF Report Endpoints

### Download PDF Report
```http
GET /api/download-pdf/<report_filename>
```

**Example:**
```
GET /api/download-pdf/report_test_file_20241118_143022.pdf
```

**Response:** PDF file download

---

## 🔍 VirusTotal Endpoints

### Check File Hash
```http
POST /api/virustotal-check
Content-Type: application/json

{
  "hash": "2c26b46b68ffc68ff99b453c1d30413413422d706..."
}
```

**Response:**
```json
{
  "success": true,
  "result": {
    "found": true,
    "malicious": true,
    "detection_rate": 85.5,
    "stats": {
      "malicious": 61,
      "suspicious": 3,
      "undetected": 7,
      "harmless": 0
    },
    "total_engines": 71,
    "detections": [...]
  }
}
```

---

## 🔎 IOC Extraction Endpoints

### Extract IOCs from Text
```http
POST /api/extract-iocs
Content-Type: application/json

{
  "content": "Sample text with IP 192.168.1.1 and domain example.com"
}
```

**Response:**
```json
{
  "success": true,
  "iocs": {
    "ipv4": [...],
    "domains": [...],
    "urls": [...],
    "emails": [...],
    "crypto_wallets": {...},
    "statistics": {...}
  }
}
```

---

## 📋 Audit Log Endpoints

### Get Audit Logs (Admin/Analyst Only)
```http
GET /api/audit-logs?user_id=1&action_type=LOGIN&start_date=2024-01-01&limit=100&offset=0
```

**Query Parameters:**
- `user_id` (optional): Filter by user
- `action_type` (optional): LOGIN, LOGOUT, FILE_ANALYSIS, etc.
- `start_date` (optional): YYYY-MM-DD
- `end_date` (optional): YYYY-MM-DD
- `limit` (default: 100): Number of records
- `offset` (default: 0): Pagination offset

**Response:**
```json
{
  "success": true,
  "logs": [
    {
      "id": 1,
      "user_id": 1,
      "username": "admin",
      "action_type": "LOGIN",
      "action_description": "User 'admin' logged in",
      "resource_type": null,
      "resource_id": null,
      "ip_address": "127.0.0.1",
      "user_agent": "Mozilla/5.0...",
      "status": "SUCCESS",
      "details": null,
      "created_at": "2024-11-18 14:30:00"
    }
  ],
  "count": 50
}
```

---

### Get Audit Statistics (Admin Only)
```http
GET /api/audit-statistics?start_date=2024-01-01&end_date=2024-12-31
```

**Response:**
```json
{
  "success": true,
  "statistics": {
    "total_actions": 1250,
    "actions_by_type": {
      "LOGIN": 450,
      "FILE_ANALYSIS": 350,
      "REPORT_GENERATION": 250,
      "LOGOUT": 200
    },
    "top_users": {
      "admin": 500,
      "analyst": 350,
      "viewer": 150
    },
    "failed_actions": 25,
    "security_events": 5
  }
}
```

---

## ⚙️ System Information

### Get System Info (Admin Only)
```http
GET /api/system-info
```

**Response:**
```json
{
  "success": true,
  "info": {
    "platform": "Windows",
    "platform_release": "10",
    "platform_version": "10.0.26200",
    "architecture": "AMD64",
    "processor": "Intel64 Family 6...",
    "python_version": "3.11.0",
    "modules_loaded": {
      "virustotal": true,
      "ioc_extractor": true,
      "email_alerter": true,
      "pdf_generator": true,
      "audit_logger": true,
      "paypal": true
    }
  }
}
```

---

## 🔒 Authorization & Permissions

### Role Permissions

| Endpoint | Admin | Analyst | Viewer |
|----------|-------|---------|--------|
| Login/Logout | ✅ | ✅ | ✅ |
| Upload & Analyze | ✅ | ✅ | ❌ |
| View Results | ✅ | ✅ | ✅ |
| Download PDF | ✅ | ✅ | ✅ |
| Audit Logs | ✅ | ✅ | ❌ |
| Audit Statistics | ✅ | ❌ | ❌ |
| System Info | ✅ | ❌ | ❌ |
| User Management | ✅ | ❌ | ❌ |

---

## ⚠️ Error Responses

### 401 Unauthorized
```json
{
  "error": "Unauthorized"
}
```

### 403 Forbidden
```json
{
  "error": "Forbidden - Admin only"
}
```

### 400 Bad Request
```json
{
  "error": "Missing required parameter"
}
```

### 500 Internal Server Error
```json
{
  "error": "Internal server error message"
}
```

---

## 📊 Action Types for Audit Logs

- `LOGIN` - User login
- `LOGOUT` - User logout
- `FILE_ANALYSIS` - File analysis performed
- `REPORT_GENERATION` - PDF report generated
- `USER_MANAGEMENT` - User created/updated/deleted
- `CONFIG_CHANGE` - Configuration changed
- `SECURITY_EVENT` - Security-related event

---

## 🧪 Testing with cURL

### Login
```bash
curl -X POST http://localhost:8000/api/login \
  -H "Content-Type: application/json" \
  -d '{"username":"admin","password":"admin123"}' \
  -c cookies.txt
```

### Upload File
```bash
curl -X POST http://localhost:8000/api/create-order \
  -F "file=@test_malware_advanced.txt" \
  -b cookies.txt
```

### Get Audit Logs
```bash
curl -X GET "http://localhost:8000/api/audit-logs?limit=10" \
  -b cookies.txt
```

---

## 📚 SDK Examples

### Python
```python
import requests

# Login
session = requests.Session()
response = session.post('http://localhost:8000/api/login', json={
    'username': 'admin',
    'password': 'admin123'
})

# Upload file
with open('test_file.txt', 'rb') as f:
    response = session.post('http://localhost:8000/api/create-order',
        files={'file': f}
    )
    result = response.json()
    
print(f"Threat Level: {result['analysis_result']['threat_level']}")
```

### JavaScript
```javascript
// Login
const response = await fetch('http://localhost:8000/api/login', {
  method: 'POST',
  headers: { 'Content-Type': 'application/json' },
  body: JSON.stringify({
    username: 'admin',
    password: 'admin123'
  }),
  credentials: 'include'
});

// Upload file
const formData = new FormData();
formData.append('file', fileInput.files[0]);

const analysisResponse = await fetch('http://localhost:8000/api/create-order', {
  method: 'POST',
  body: formData,
  credentials: 'include'
});

const result = await analysisResponse.json();
console.log('Threat Level:', result.analysis_result.threat_level);
```

---

## 🔄 Rate Limiting

Currently no rate limiting implemented. Recommended for production:
- **Login attempts:** 5 per 15 minutes per IP
- **File uploads:** 10 per hour per user
- **API calls:** 100 per minute per user

---

## 📝 Notes

- All endpoints require authentication except `/api/login` and `/api/register`
- Session-based authentication with cookies
- Response format: JSON
- Timestamps in UTC
- File size limit: 10MB (default)

---

*Last Updated: 2024-11-18*

