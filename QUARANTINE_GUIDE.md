# 🔒 BankSecure - Quarantine Manager Guide

## 📋 Tổng Quan

**Quarantine Manager** là tính năng cách ly mã độc tự động, giúp bảo vệ hệ thống khỏi các file nguy hiểm.

### ✨ Tính Năng Chính

- ✅ **Tự động cách ly** file có threat level >= 70
- ✅ **Mã hóa file** khi cách ly (không thể execute)
- ✅ **Quản lý** danh sách file quarantine
- ✅ **Khôi phục** file an toàn
- ✅ **Xóa vĩnh viễn** file nguy hiểm
- ✅ **Audit logging** đầy đủ
- ✅ **Thống kê** quarantine

---

## 🔧 Cách Hoạt Động

### 1. Auto Quarantine (Tự Động)

Khi bạn upload file để phân tích:

```
1. File được phân tích → Threat level được tính
2. Nếu Threat Level >= 70 → Tự động cách ly
3. File được mã hóa và lưu vào folder quarantine/
4. Thông tin lưu vào database
5. Audit log được ghi lại
6. Email alert được gửi (nếu config)
```

**Ví dụ:**
```
File: malware.exe
Threat Level: 85/100
→ ⚠️ AUTO-QUARANTINED
→ Saved as: quarantine/20241118_143022_a1b2c3d4e5f6.qtn
```

### 2. Manual Quarantine (Thủ Công)

Admin/Analyst có thể cách ly file thủ công:

```bash
POST /api/quarantine/manual
{
  "file_path": "C:\\suspicious_file.exe",
  "threat_level": 100,
  "reason": "Phát hiện hành vi đáng ngờ"
}
```

---

## 🔐 Mã Hóa File

### Cơ Chế

File được mã hóa bằng **XOR encryption** với key:
- Key: `QUARANTINE_KEY_2024`
- Header: `QTNFILE_V1_`
- File không thể execute trực tiếp
- An toàn để lưu trữ

### Format File Quarantine

```
[QTNFILE_V1_][Encrypted Content]
  ↑            ↑
  Header       XOR encrypted data
```

---

## 📊 Database Schema

### Table: `quarantine_files`

```sql
CREATE TABLE quarantine_files (
    id INTEGER PRIMARY KEY,
    original_path TEXT,
    original_filename TEXT,
    quarantine_filename TEXT,
    file_size INTEGER,
    file_hash_sha256 TEXT,
    threat_level INTEGER,
    threat_details TEXT,
    quarantined_by_user_id INTEGER,
    quarantined_by_username TEXT,
    quarantine_reason TEXT,
    status TEXT,  -- 'quarantined', 'restored', 'deleted'
    created_at TIMESTAMP,
    restored_at TIMESTAMP,
    deleted_at TIMESTAMP
);
```

---

## 🔌 API Endpoints

### 1. Lấy Danh Sách File Quarantine

```http
GET /api/quarantine/list?status=quarantined&limit=100&offset=0
```

**Parameters:**
- `status`: quarantined, restored, deleted, all
- `limit`: Số lượng records (default: 100)
- `offset`: Pagination offset (default: 0)

**Response:**
```json
{
  "success": true,
  "files": [
    {
      "id": 1,
      "original_filename": "malware.exe",
      "quarantine_filename": "20241118_143022_a1b2c3d4.qtn",
      "file_size": 45678,
      "file_hash_sha256": "2c26b46b68ffc68ff99b...",
      "threat_level": 85,
      "threat_details": { /* analysis result */ },
      "quarantined_by_username": "admin",
      "quarantine_reason": "Auto-quarantine: Threat level 85/100",
      "status": "quarantined",
      "created_at": "2024-11-18 14:30:22"
    }
  ],
  "count": 15
}
```

---

### 2. Lấy Thống Kê Quarantine

```http
GET /api/quarantine/statistics
```

**Response:**
```json
{
  "success": true,
  "statistics": {
    "total_quarantined": 25,
    "total_restored": 5,
    "total_deleted": 3,
    "total_size_bytes": 12345678,
    "total_size_mb": 11.77,
    "average_threat_level": 82.5,
    "recent_quarantines_7days": 8
  }
}
```

---

### 3. Khôi Phục File

```http
POST /api/quarantine/restore/1
Content-Type: application/json

{
  "restore_path": "C:\\restored\\file.exe"  // Optional
}
```

**Response:**
```json
{
  "success": true,
  "restored_path": "C:\\restored\\file_restored_20241118_143500.exe",
  "message": "File has been restored successfully"
}
```

**Permissions:** Admin, Analyst

---

### 4. Xóa Vĩnh Viễn

```http
DELETE /api/quarantine/delete/1
```

**Response:**
```json
{
  "success": true,
  "message": "File has been permanently deleted"
}
```

**Permissions:** Admin only

---

### 5. Cách Ly Thủ Công

```http
POST /api/quarantine/manual
Content-Type: application/json

{
  "file_path": "C:\\suspicious\\file.exe",
  "threat_level": 100,
  "reason": "Manual quarantine by security team"
}
```

**Response:**
```json
{
  "success": true,
  "quarantine_id": 26,
  "quarantine_filename": "20241118_143755_x1y2z3.qtn",
  "original_filename": "file.exe",
  "file_hash": "sha256_hash_here",
  "message": "File has been quarantined successfully"
}
```

**Permissions:** Admin, Analyst

---

## 🎯 Use Cases

### Scenario 1: Upload File Nguy Hiểm

```
User: Uploads "trojan.exe"
System: 
  1. Analyze file → Threat: 90/100
  2. Auto-quarantine → Success
  3. Generate PDF report
  4. Send email alert
  5. Log action

Result: 
  ✅ File quarantined
  📄 Report available
  📧 Alert sent
  📝 Audit logged
```

### Scenario 2: False Positive - Restore File

```
Analyst: Reviews quarantine
Action: Restores file ID 5
System:
  1. Decrypt file
  2. Restore to original/specified path
  3. Update status to 'restored'
  4. Log action

Result:
  ✅ File restored safely
  📝 Audit trail maintained
```

### Scenario 3: Confirmed Malware - Delete

```
Admin: Reviews analysis
Action: Permanently delete file ID 3
System:
  1. Delete physical file from quarantine/
  2. Update database status to 'deleted'
  3. Log action

Result:
  ✅ File removed permanently
  📝 Record kept for audit
```

---

## 🛡️ Security Features

### 1. Mã Hóa
- File được XOR encrypt
- Không thể execute trực tiếp
- Safe storage

### 2. Access Control
| Action | Admin | Analyst | Viewer |
|--------|-------|---------|--------|
| View List | ✅ | ✅ | ✅ |
| Quarantine | ✅ | ✅ | ❌ |
| Restore | ✅ | ✅ | ❌ |
| Delete | ✅ | ❌ | ❌ |

### 3. Audit Trail
Mọi hành động được log:
- `QUARANTINE_AUTO` - Tự động cách ly
- `QUARANTINE_MANUAL` - Cách ly thủ công
- `QUARANTINE_RESTORE` - Khôi phục file
- `QUARANTINE_DELETE` - Xóa file

---

## ⚙️ Configuration

### Threshold Settings

```python
# server.py - Line ~967
threat_threshold=70  # Tự động cách ly nếu threat >= 70
```

**Recommended Thresholds:**
- **Conservative:** 80 (chỉ cách ly threats rất cao)
- **Balanced:** 70 (default)
- **Aggressive:** 60 (cách ly nhiều hơn)

### Directory Settings

```python
# quarantine_manager.py - Line 17
quarantine_dir = "quarantine"  # Thư mục lưu file
```

---

## 📁 File Structure

```
STRECH/
├── quarantine/                    ← Quarantine files here
│   ├── 20241118_143022_a1b2.qtn
│   ├── 20241118_143500_x3y4.qtn
│   └── ...
├── quarantine_manager.py         ← Quarantine module
└── banksecure.db                 ← Database
    └── quarantine_files table
```

---

## 🧪 Testing

### Test Auto-Quarantine

```bash
# 1. Login
POST /api/login
{"username": "admin", "password": "admin123"}

# 2. Upload malicious file
POST /api/create-order
file: test_malware_advanced.txt

# 3. Check response
{
  "analysis_result": {
    "threat_level": 85,
    "quarantine": {
      "auto_quarantined": true,
      "quarantine_id": 1,
      "message": "File has been quarantined"
    }
  }
}

# 4. Verify quarantine
GET /api/quarantine/list
```

### Test Manual Quarantine

```bash
# Create test file
echo "test malware" > test.txt

# Quarantine manually
POST /api/quarantine/manual
{
  "file_path": "test.txt",
  "threat_level": 90,
  "reason": "Testing manual quarantine"
}
```

### Test Restore

```bash
# Restore file ID 1
POST /api/quarantine/restore/1
{
  "restore_path": "restored_file.txt"
}

# Check file exists
ls restored_file.txt
```

---

## 📊 Monitoring & Maintenance

### Daily Tasks

1. **Review Quarantine List**
```bash
GET /api/quarantine/list?status=quarantined
```

2. **Check Statistics**
```bash
GET /api/quarantine/statistics
```

3. **Review Recent Auto-Quarantines**
```bash
GET /api/audit-logs?action_type=QUARANTINE_AUTO
```

### Weekly Tasks

1. Review false positives
2. Restore legitimate files
3. Delete confirmed malware
4. Update threat thresholds if needed

### Monthly Tasks

1. Cleanup old deleted records:
```python
quarantine_manager.cleanup_old_deleted(days=30)
```

2. Archive statistics
3. Review quarantine policies

---

## 🚨 Troubleshooting

### Issue: File không được cách ly

**Check:**
1. Threat level có >= 70?
2. Module quarantine_manager initialized?
3. Check logs: `app.log`

```python
# Debug
logger.info(f"Threat level: {threat_level}")
logger.info(f"Quarantine threshold: 70")
```

### Issue: Không restore được file

**Solutions:**
1. Check file exists in quarantine/
2. Check permissions
3. Verify quarantine_id
4. Check database status

```bash
# Verify file exists
ls quarantine/filename.qtn

# Check database
SELECT * FROM quarantine_files WHERE id = 1;
```

### Issue: Lỗi mã hóa/giải mã

**Common causes:**
- File bị corrupt
- Wrong file format
- Missing header

**Fix:**
```python
# Verify header
with open('quarantine/file.qtn', 'rb') as f:
    header = f.read(11)
    print(header)  # Should be: b'QTNFILE_V1_'
```

---

## 💡 Best Practices

### 1. Threshold Management
- Start với threshold = 70
- Monitor false positives
- Adjust dần dần

### 2. Regular Reviews
- Check quarantine daily
- Restore false positives promptly
- Delete confirmed malware

### 3. Storage Management
- Monitor quarantine folder size
- Archive old quarantines
- Cleanup deleted records

### 4. Documentation
- Document why files restored
- Keep audit trail
- Note false positive patterns

---

## 🔄 Workflow Diagram

```
Upload File
    ↓
Analyze
    ↓
[Threat >= 70?]
    ↓ Yes        ↓ No
Quarantine    Normal Result
    ↓
Encrypt & Store
    ↓
Update DB
    ↓
Log Action
    ↓
Email Alert
    ↓
PDF Report
```

---

## 📚 Advanced Usage

### Custom Quarantine Logic

```python
# Custom threshold per file type
def custom_threshold(file_type, threat_level):
    thresholds = {
        'application/x-executable': 60,  # Stricter for .exe
        'text/plain': 80,                # Looser for text
        'application/pdf': 70             # Normal for PDF
    }
    return threat_level >= thresholds.get(file_type, 70)
```

### Bulk Operations

```python
# Restore multiple files
for file_id in [1, 2, 3, 4, 5]:
    result = quarantine_manager.restore_file(file_id)
    print(f"File {file_id}: {result['message']}")
```

### Integration với SIEM

```python
# Send quarantine events to SIEM
def send_to_siem(event_data):
    requests.post(SIEM_ENDPOINT, json={
        'event_type': 'quarantine',
        'severity': 'high',
        'data': event_data
    })
```

---

## ✅ Checklist

### Implementation Complete
- [x] Module `quarantine_manager.py` created
- [x] Database table initialized
- [x] API endpoints added
- [x] Auto-quarantine integrated
- [x] Audit logging integrated
- [x] Documentation created

### Next Steps (Optional)
- [ ] Add UI for quarantine management
- [ ] Implement scheduled cleanup
- [ ] Add notification system
- [ ] Create quarantine reports
- [ ] Add file preview feature

---

## 🎉 Summary

**Quarantine Manager** giờ đây hoạt động hoàn toàn tự động:

✅ **Tự động cách ly** threats >= 70  
✅ **Mã hóa** an toàn  
✅ **Quản lý** đầy đủ  
✅ **Audit trail** complete  
✅ **API endpoints** ready  

**Status: PRODUCTION READY! 🚀**

---

*Last Updated: 2024-11-18*  
*Module: `quarantine_manager.py` (554 lines)*  
*API Endpoints: 5 endpoints*  
*Database: 1 table + 2 indexes*

