# 🔒 HƯỚNG DẪN SỬ DỤNG CHỨC NĂNG CÁCH LY MÃ ĐỘC

## 🎯 Tổng Quan

**Chức năng Cách Ly Mã Độc (Quarantine)** tự động bảo vệ hệ thống khỏi file nguy hiểm!

---

## ✨ Hoạt Động Như Thế Nào?

### 🔴 Tự Động Cách Ly:

```
Bạn upload file → Phân tích
  ↓
Threat Level được tính (0-100%)
  ↓
Nếu Threat >= 70% → TỰ ĐỘNG CÁCH LY
  ↓
File được:
  ✅ Mã hóa (không thể execute)
  ✅ Move vào folder quarantine/
  ✅ Lưu thông tin vào database
  ✅ Ghi audit log
  ✅ Gửi email alert (nếu có)
```

---

## 🚀 CÁCH SỬ DỤNG (CỰC ĐƠN GIẢN):

### Bước 1: Truy Cập Trang Quản Lý
```
http://localhost:8000/quarantine.html
```

### Bước 2: Xem Danh Sách File Bị Cách Ly
```
✅ Thấy tất cả file nguy hiểm đã bị cách ly
✅ Thông tin đầy đủ:
   - Tên file
   - Threat level (%)
   - Người cách ly
   - Thời gian
   - Lý do
```

### Bước 3: Hành Động
```
2 Nút cho mỗi file:

🔓 [Khôi Phục] - Restore file về vị trí gốc
🗑️ [Xóa] - Xóa vĩnh viễn file
```

---

## 📊 Thống Kê Hiển Thị:

```
┌─────────────────────────────────────────┐
│  📊 Tổng File: 15                       │
│  🔴 Đang Cách Ly: 10                    │
│  🟢 Đã Khôi Phục: 3                     │
│  ⚫ Đã Xóa: 2                            │
└─────────────────────────────────────────┘
```

---

## 🔍 Filter Files:

Dropdown menu để lọc:
- 🔴 **Đang Cách Ly** - File hiện đang bị cách ly
- 🟢 **Đã Khôi Phục** - File đã được restore
- ⚫ **Đã Xóa** - File đã bị xóa vĩnh viễn
- 📋 **Tất Cả** - Xem toàn bộ

---

## 🔓 Khôi Phục File (Restore):

### Khi Nào Cần Restore?
- File bị nhận dạng nhầm (false positive)
- Cần file để nghiên cứu thêm
- Xác định file an toàn

### Cách Thực Hiện:
```
1. Tìm file trong danh sách
2. Click nút "🔓 Khôi Phục"
3. Xác nhận 2 lần
4. ✅ File được restore về vị trí gốc
```

### Lưu Ý:
⚠️ **Chỉ Admin và Analyst** có quyền restore  
⚠️ **Cẩn thận:** File nguy hiểm có thể gây hại!  
⚠️ **Scan lại** file sau khi restore

---

## 🗑️ Xóa File Vĩnh Viễn (Delete):

### Khi Nào Cần Delete?
- Xác định chắc chắn là mã độc
- Không cần file nữa
- Dọn dẹp quarantine folder

### Cách Thực Hiện:
```
1. Tìm file trong danh sách
2. Click nút "🗑️ Xóa"
3. Xác nhận 2 lần (double confirm)
4. ✅ File bị xóa vĩnh viễn
```

### Lưu Ý:
⚠️ **Chỉ Admin** có quyền xóa vĩnh viễn  
⚠️ **Không thể hoàn tác** sau khi xóa!  
⚠️ **Thông tin** vẫn được giữ trong database (audit trail)

---

## 📂 File Được Lưu Ở Đâu?

### Quarantine Folder:
```
STRECH/
  └─ quarantine/
     ├─ 20251122_223045_abc123def456.qtn
     ├─ 20251122_223100_def789ghi012.qtn
     └─ 20251122_223200_jkl345mno678.qtn
```

### Format Tên File:
```
YYYYMMDD_HHMMSS_hash.qtn
   ↓        ↓      ↓
  Ngày    Giờ   Hash (12 ký tự đầu)
```

---

## 🔐 Mã Hóa File:

### File Quarantine Được Mã Hóa:
```
✅ Sử dụng XOR encryption
✅ Key: QUARANTINE_KEY_2024
✅ Header: QTNFILE_V1_
✅ Không thể execute trực tiếp
✅ An toàn để lưu trữ
```

### Cấu Trúc File .qtn:
```
[QTNFILE_V1_][Encrypted Content]
     ↑             ↑
   Header      Nội dung mã hóa
```

---

## 📋 Thông Tin Mỗi File:

### Hiển Thị:
```
┌────────────────────────────────────────┐
│ 📄 malware.exe                         │
│ 🔴 Đang Cách Ly | ⚠️ Threat: 85%      │
│                                        │
│ 👤 Cách ly bởi: admin                  │
│ 🕐 Thời gian: 22/11/2025 22:30:45     │
│ 💾 Kích thước: 2.5 MB                  │
│ 🔑 Hash: abc123def456...                │
│ ⚠️ Lý do: Malicious file detected     │
│                                        │
│        [🔓 Khôi Phục] [🗑️ Xóa]       │
└────────────────────────────────────────┘
```

---

## 🎯 Use Cases:

### Scenario 1: File Mã Độc Thật
```
1. Upload malware → Threat: 95%
2. ✅ Tự động cách ly
3. Xem trong quarantine.html
4. Quyết định: XÓA vĩnh viễn
5. Click "Xóa" → Confirm → Done
```

### Scenario 2: False Positive
```
1. Upload file an toàn → Threat: 75% (nhầm)
2. ✅ Tự động cách ly (do >= 70)
3. Xem trong quarantine.html
4. Quyết định: KHÔI PHỤC
5. Click "Khôi Phục" → File về vị trí gốc
```

### Scenario 3: Nghiên Cứu Mã Độc
```
1. Upload sample mã độc → Threat: 100%
2. ✅ Tự động cách ly
3. Xem trong quarantine.html
4. Giữ file để nghiên cứu thêm
5. Không làm gì (để trong quarantine)
```

---

## 🔧 APIs Available:

| Endpoint | Method | Chức Năng |
|----------|--------|-----------|
| `/api/quarantine/list` | GET | Danh sách file |
| `/api/quarantine/statistics` | GET | Thống kê |
| `/api/quarantine/restore/<id>` | POST | Khôi phục file |
| `/api/quarantine/delete/<id>` | DELETE | Xóa vĩnh viễn |
| `/api/quarantine/manual` | POST | Cách ly thủ công |

---

## 🎨 UI Features:

### Trang quarantine.html có:
- ✅ 4 stat cards (Total, Quarantined, Restored, Deleted)
- ✅ Filter dropdown (lọc theo status)
- ✅ Danh sách file chi tiết
- ✅ Actions buttons (Restore, Delete)
- ✅ Color-coded badges
- ✅ Responsive design
- ✅ Animations

---

## 💡 Best Practices:

### ✅ DO (Nên):
- Review file trước khi restore
- Backup database thường xuyên
- Dọn dẹp quarantine định kỳ
- Keep audit logs
- Scan file sau khi restore

### ❌ DON'T (Không nên):
- Restore file mà chưa xác minh
- Xóa file khi chưa chắc
- Disable auto-quarantine
- Modify quarantine files manually
- Execute quarantined files

---

## 🔍 Troubleshooting:

### Problem: Không thấy file nào
```
Solution:
- Upload file có threat >= 70%
- File sẽ tự động bị cách ly
- Reload trang quarantine.html
```

### Problem: Không restore được
```
Solution:
- Check quyền user (cần Admin/Analyst)
- Verify file còn trong quarantine folder
- Check logs: app.log
```

### Problem: Không xóa được
```
Solution:
- Check quyền user (cần Admin)
- File có đang được sử dụng không?
- Check permissions của folder
```

---

## 🎯 QUICK START:

```
1. Mở: http://localhost:8000/quarantine.html
2. Login (nếu chưa): admin@banksecure.com / admin123
3. Xem danh sách file bị cách ly
4. Chọn hành động:
   - Khôi phục: Click "Khôi Phục"
   - Xóa: Click "Xóa"
   - Giữ: Không làm gì
```

---

## 📊 Ví Dụ Thực Tế:

### Sau khi phân tích malware.exe:

```
File: test_malware_advanced.txt
Threat Level: 85%
Status: 🔴 Tự động cách ly!

Thông tin trong quarantine.html:
━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
📄 test_malware_advanced.txt
🔴 Đang Cách Ly | ⚠️ Threat: 85%

👤 Cách ly bởi: admin
🕐 Thời gian: 22/11/2025 22:45:30
💾 Kích thước: 1.2 KB
🔑 Hash: de7dc5c75f41...
⚠️ Lý do: Malicious file detected - Auto-quarantined

[🔓 Khôi Phục] [🗑️ Xóa]
━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
```

---

## ✅ Security Features:

### Bảo Vệ An Toàn:
- 🔒 File được mã hóa ngay khi cách ly
- 🔑 Không thể execute từ quarantine folder
- 📝 Mọi hành động được log
- 👥 Role-based access control
- ⚠️ Double confirm trước khi xóa
- 📧 Email alert khi có file mới bị cách ly

---

## 🎉 TRY NOW!

**Mở browser và truy cập:**
```
http://localhost:8000/quarantine.html
```

**Bạn sẽ thấy:**
- ✅ Giao diện đẹp, chuyên nghiệp
- ✅ Danh sách file bị cách ly
- ✅ Thống kê chi tiết
- ✅ Actions dễ sử dụng
- ✅ Tất cả thông tin cần thiết

**Rất đơn giản và an toàn! 🛡️**

---

*Hướng dẫn sử dụng Quarantine Manager*  
*Version 1.0 - 2025-01-22*

