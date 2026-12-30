# 🔒 CÁCH LY MÃ ĐỘC - QUICK START (30 GIÂY)

## 🎯 TL;DR

File nguy hiểm (Threat ≥ 70%) → **Tự động bị cách ly** → Xem và quản lý tại trang quarantine!

---

## ⚡ TRUY CẬP NGAY:

```
http://localhost:8000/quarantine.html
```

**Thế thôi!** Bạn sẽ thấy tất cả file nguy hiểm đã bị cách ly!

---

## 📋 3 BƯỚC SỬ DỤNG:

### 1️⃣ Mở Trang Quarantine (5 giây)
```
http://localhost:8000/quarantine.html
```

### 2️⃣ Xem Danh Sách (10 giây)
```
✅ Thấy file bị cách ly
✅ Thông tin: Tên, Threat %, Thời gian
✅ 2 nút: Khôi Phục | Xóa
```

### 3️⃣ Hành Động (15 giây)
```
Chọn file → Click nút:
🔓 [Khôi Phục] - Nếu file an toàn
🗑️ [Xóa] - Nếu chắc chắn là mã độc
```

**Total: 30 giây!** ⏱️

---

## 🤖 Tự Động Cách Ly:

### Khi Upload File:
```
File analyzed → Threat = 85%
→ ⚠️ Threat >= 70%
→ ✅ AUTO QUARANTINED!
→ 📧 Email alert sent
→ 📝 Logged
```

### Thông Báo:
```
"⚠️ File auto-quarantined: malware.exe (Threat: 85/100)"
```

---

## 📊 Giao Diện:

```
╔════════════════════════════════════════╗
║  🔒 Quản Lý Cách Ly Mã Độc            ║
╠════════════════════════════════════════╣
║                                        ║
║  📊 Statistics:                        ║
║  ┌────────┬────────┬────────┬────────┐║
║  │ Total  │  🔴 10 │  🟢 3  │  ⚫ 2  │║
║  │   15   │ Cách Ly│ Restore│  Xóa   │║
║  └────────┴────────┴────────┴────────┘║
║                                        ║
║  Filter: [🔴 Đang Cách Ly ▼] [🔄]    ║
║                                        ║
║  ┌──────────────────────────────────┐ ║
║  │ 📄 malware.exe                   │ ║
║  │ 🔴 Cách Ly | ⚠️ Threat: 85%     │ ║
║  │ 👤 admin | 🕐 22/11 22:30       │ ║
║  │                                  │ ║
║  │     [🔓 Khôi Phục] [🗑️ Xóa]    │ ║
║  └──────────────────────────────────┘ ║
║                                        ║
║  ... (more files) ...                  ║
║                                        ║
╚════════════════════════════════════════╝
```

---

## 🎯 Use Cases:

### Case 1: File Mã Độc → Xóa
```
malware.exe (Threat: 95%)
→ Cách ly tự động ✅
→ Review: Chắc chắn là mã độc
→ Action: Click "Xóa" 🗑️
→ Confirm 2 lần
→ ✅ Deleted!
```

### Case 2: False Positive → Restore
```
safe_file.exe (Threat: 75%)
→ Cách ly tự động ✅
→ Review: Nhầm, file này an toàn
→ Action: Click "Khôi Phục" 🔓
→ Confirm
→ ✅ Restored!
```

### Case 3: Chưa Chắc → Giữ Lại
```
suspicious.dll (Threat: 70%)
→ Cách ly tự động ✅
→ Review: Cần kiểm tra thêm
→ Action: Không làm gì
→ Để trong quarantine để sau
```

---

## 🔑 Permissions:

| Action | Viewer | Analyst | Admin |
|--------|--------|---------|-------|
| View List | ✅ | ✅ | ✅ |
| View Stats | ✅ | ✅ | ✅ |
| Restore | ❌ | ✅ | ✅ |
| Delete | ❌ | ❌ | ✅ |

---

## 💡 Pro Tips:

### Tip 1: Regular Cleanup
```
Hàng tuần:
- Xem quarantine list
- Xóa file đã confirm là mã độc
- Archive logs cũ
```

### Tip 2: Export Data
```
Trước khi xóa file:
- Download PDF report
- Export analysis JSON
- Keep for records
```

### Tip 3: Monitor Trends
```
Check statistics:
- Bao nhiêu file bị cách ly/tuần?
- Threat level trung bình?
- False positive rate?
```

---

## 🚀 TEST NOW:

```bash
# 1. Upload file test
http://localhost:8000
→ Upload: test_malware_advanced.txt
→ Analyze
→ ✅ Auto quarantined!

# 2. View quarantine
http://localhost:8000/quarantine.html
→ See the file listed
→ Test Restore or Delete
```

---

## 📞 Quick Reference:

| Task | URL/Action |
|------|------------|
| **Xem Quarantine** | http://localhost:8000/quarantine.html |
| **Upload File** | http://localhost:8000 |
| **Xem Báo Cáo** | http://localhost:8000/download_reports.html |
| **Trang Chủ** | http://localhost:8000 |

---

## ✅ Summary:

```
✅ Tự động cách ly file nguy hiểm
✅ UI đẹp, dễ sử dụng
✅ Restore và Delete đơn giản
✅ Thống kê đầy đủ
✅ An toàn với mã hóa
✅ Audit trail complete
```

---

## 🎉 GO!

**MỞ NGAY:**
```
http://localhost:8000/quarantine.html
```

**Xem các file nguy hiểm đã bị cách ly! 🔒**

---

*Quick Start Guide - Quarantine Manager*  
*30 seconds to master!*

