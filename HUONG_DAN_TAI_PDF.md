# 📥 HƯỚNG DẪN TẢI BÁO CÁO PDF VỀ MÁY

## 🎯 3 CÁCH ĐƠN GIẢN:

---

## ✅ CÁCH 1: Trang Tải Báo Cáo Chuyên Dụng (KHUYẾN NGHỊ)

### Truy cập:
```
http://localhost:8000/download_reports.html
```

### Bạn sẽ thấy:
- ✅ Danh sách TẤT CẢ báo cáo PDF đã tạo
- ✅ Thông tin: Tên file, kích thước, ngày tạo
- ✅ Nút "Tải Về" to đùng bên cạnh mỗi báo cáo
- ✅ Click là tải ngay về thư mục **Downloads**!

### Chi Tiết:
```
1. Mở browser
2. Vào: http://localhost:8000/download_reports.html
3. Thấy danh sách báo cáo
4. Click nút "Tải Về" màu xanh
5. ✅ File tự động download về:
   C:\Users\Lenovo\Downloads\report_xxx.pdf
```

---

## ✅ CÁCH 2: Từ Kết Quả Phân Tích

### Sau khi phân tích file xong:

```
1. Upload file → Click "Bắt đầu phân tích"
2. Chờ kết quả hiện ra
3. Tìm nút "📥 Tải báo cáo chi tiết" 
   (Ở trong card "Đánh giá chung")
4. Click nút đó
5. ✅ PDF tải về Downloads!
```

---

## ✅ CÁCH 3: Download Trực Tiếp (Nếu Biết Tên File)

### Nếu bạn biết tên file PDF:

**Ví dụ:** `report_test_malware_advancedtxt_20251122_223045.pdf`

**URL:**
```
http://localhost:8000/api/download-pdf/report_test_malware_advancedtxt_20251122_223045.pdf
```

Copy URL vào browser → Enter → Download ngay!

---

## 📂 Tìm File Đã Tải:

### Windows:

**Cách 1: Shortcut**
```
Windows + E → Click "Downloads" (sidebar trái)
```

**Cách 2: Trực tiếp**
```
C:\Users\Lenovo\Downloads\
```

**Cách 3: Browser**
```
Ctrl + J (Chrome/Edge)
→ Xem danh sách downloads
→ Click "Show in folder"
```

---

## 🎯 TEST NGAY:

### Bước 1: Mở Trang Download
```
http://localhost:8000/download_reports.html
```

### Bước 2: Xem Danh Sách
```
✅ Thấy các file PDF đã tạo
✅ Mỗi file có nút "Tải Về"
```

### Bước 3: Download
```
Click "Tải Về" → File download về Downloads folder
```

### Bước 4: Mở File
```
Windows + E → Downloads → Double-click file PDF
```

---

## 📊 UI Trang Download:

```
┌──────────────────────────────────────────┐
│  📄 Tải Báo Cáo PDF Về Máy               │
├──────────────────────────────────────────┤
│  ℹ️ Hướng dẫn:                           │
│  1. Danh sách tất cả báo cáo PDF         │
│  2. Click "Tải Về" để download           │
│  3. File tự động về Downloads            │
├──────────────────────────────────────────┤
│                                          │
│  📄 Báo cáo #1                           │
│  report_malware_20251122.pdf             │
│  📅 22/11/2025 22:30 | 💾 245 KB         │
│                          [Tải Về ▼]      │
│  ─────────────────────────────────────   │
│  📄 Báo cáo #2                           │
│  report_test_20251122.pdf                │
│  📅 22/11/2025 22:15 | 💾 198 KB         │
│                          [Tải Về ▼]      │
│  ─────────────────────────────────────   │
│  📄 Báo cáo #3                           │
│  report_virus_20251122.pdf               │
│  📅 22/11/2025 22:00 | 💾 312 KB         │
│                          [Tải Về ▼]      │
│                                          │
├──────────────────────────────────────────┤
│  [🔄 Làm Mới] [🏠 Trang Chủ] [📂 Mở DL] │
└──────────────────────────────────────────┘
```

---

## 🔧 Troubleshooting:

### Problem: Trang không load
```
Solution: 
1. Check server đang chạy
2. Refresh: Ctrl + Shift + R
3. Try incognito: Ctrl + Shift + N
```

### Problem: Không thấy file nào
```
Solution:
1. Phân tích một file trước
2. Chờ analysis xong (tạo PDF)
3. Refresh trang download_reports.html
```

### Problem: Click "Tải Về" không download
```
Solution:
1. Check browser console (F12)
2. Allow downloads in browser settings
3. Try right-click → "Save link as"
```

### Problem: File download bị block
```
Solution:
1. Browser có thể block download
2. Click icon ⬇️ trên address bar
3. Allow download from localhost
```

---

## 💡 PRO TIPS:

### Tip 1: Bookmark Trang Download
```
Ctrl + D khi ở trang:
http://localhost:8000/download_reports.html

→ Dễ truy cập sau này!
```

### Tip 2: Multiple Downloads
```
Có thể tải nhiều báo cáo cùng lúc
→ Click "Tải Về" trên từng báo cáo
→ Tất cả về Downloads folder
```

### Tip 3: Organize Downloads
```
Tạo subfolder trong Downloads:
Downloads/
  └─ BankSecure_Reports/
     ├─ report_1.pdf
     ├─ report_2.pdf
     └─ report_3.pdf
```

---

## 🎉 DONE!

**Giờ bạn có 3 cách tải PDF:**

1. ⭐ **Trang download chuyên dụng** (khuyến nghị)
2. 📊 Nút trong kết quả phân tích
3. 🔗 URL trực tiếp

**Tất cả đều download về:** `C:\Users\Lenovo\Downloads\`

---

## 🚀 TRY NOW:

```
http://localhost:8000/download_reports.html
```

**Click "Tải Về" và kiểm tra thư mục Downloads! 📥**

---

*Hướng dẫn chi tiết - 2025-01-22*
