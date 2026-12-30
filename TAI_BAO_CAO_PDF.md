# 📥 HƯỚNG DẪN TẢI BÁO CÁO PDF

## 🎯 Cách Tải Báo Cáo Về Thư Mục Downloads

### ✅ Đã Cập Nhật Code!

Chức năng download PDF đã được thêm vào. Sau khi refresh browser, nút "Tải báo cáo chi tiết" sẽ hoạt động!

---

## 📥 Cách 1: Click Nút "Tải Báo Cáo Chi Tiết"

### Bước 1: Phân Tích File
```
1. Upload file
2. Click "Bắt đầu phân tích"
3. Chờ kết quả hiện ra
```

### Bước 2: Download PDF
```
4. Tìm nút "📥 Tải báo cáo chi tiết"
5. Click vào nút đó
6. ✅ File PDF tự động tải về thư mục Downloads!
```

### Vị Trí File:
```
C:\Users\Lenovo\Downloads\report_filename_20250122_143022.pdf
```

---

## 📥 Cách 2: Download Trực Tiếp Qua URL

### Get PDF Filename:

Sau khi analysis xong, xem Browser Console (F12):
```javascript
console.log(currentPDFFilename);
// Output: report_test_malware_advancedtxt_20250122_143022.pdf
```

### Download URL:
```
http://localhost:8000/api/download-pdf/report_filename.pdf
```

Copy URL vào browser → Enter → File tự động download!

---

## 📥 Cách 3: Download Từ Thư Mục Reports

### Tìm File PDF:

Trong thư mục project:
```
STRECH/reports/
```

Tất cả PDF reports được lưu ở đây. Copy file cần thiết ra Downloads.

---

## 🔧 Code Đã Thêm:

### JavaScript Function:

```javascript
function downloadReport() {
    if (!currentPDFFilename) {
        alert('Chưa có báo cáo PDF...');
        return;
    }
    
    // Download via direct URL
    window.location.href = `/api/download-pdf/${currentPDFFilename}`;
}
```

### Event Listener:

```javascript
document.addEventListener('DOMContentLoaded', () => {
    // Attach download handler to button
    const downloadReportBtns = document.querySelectorAll('.download-report-btn');
    downloadReportBtns.forEach(btn => {
        btn.addEventListener('click', downloadReport);
    });
});
```

---

## 🎯 Test Ngay:

### Bước 1: Refresh Browser
```
Ctrl + Shift + R
```

### Bước 2: Login
```
Email: admin@banksecure.com
Password: admin123
```

### Bước 3: Upload và Phân Tích
```
Upload: test_malware_advanced.txt
Click: "Bắt đầu phân tích"
Chờ: Kết quả hiện ra
```

### Bước 4: Download
```
Click: "📥 Tải báo cáo chi tiết"
→ File tự động download về Downloads folder!
```

---

## 📊 Tên File PDF:

Format tên file:
```
report_<filename>_<timestamp>.pdf

Ví dụ:
- report_malware_exe_20250122_143022.pdf
- report_test_malware_advancedtxt_20250122_150315.pdf
```

---

## 🔍 Kiểm Tra File Đã Download:

### Windows:
```
Explorer → Downloads
hoặc
Win + E → Quick access → Downloads
```

### Via Command:
```powershell
explorer C:\Users\Lenovo\Downloads
```

### List Files:
```powershell
dir C:\Users\Lenovo\Downloads\report_*.pdf
```

---

## 📧 Bonus: Nhận PDF Qua Email

Nếu bạn đã cấu hình email, PDF cũng được gửi về email!

### Cách Nhận PDF Qua Email:

1. **Đăng ký với email thật:**
   ```
   http://localhost:8000/register.html
   Email: your-real-email@gmail.com
   ```

2. **Upload và phân tích file**

3. **Check email inbox:**
   ```
   Subject: [BankSecure] Analysis Report: filename
   Attachment: report_filename.pdf
   ```

4. **Download từ email:**
   ```
   Click attachment → Save to Downloads
   ```

---

## 🎯 Cả 3 Cách Tải PDF:

### 📥 Cách 1: Click Nút (Khuyến Nghị)
```
Trang kết quả → Nút "Tải báo cáo chi tiết" → Click
→ Tự động download về Downloads folder
```

### 📥 Cách 2: Trực Tiếp URL
```
http://localhost:8000/api/download-pdf/report_filename.pdf
→ Paste vào browser → Enter
```

### 📥 Cách 3: Copy Từ Thư Mục
```
STRECH/reports/report_filename.pdf
→ Copy to Downloads
```

### 📧 Cách 4: Nhận Qua Email
```
Email inbox → Attachment → Download
```

---

## 🐛 Troubleshooting:

### Problem: Nút không work

**Solution:**
```
1. Ctrl + Shift + R (hard refresh)
2. Hoặc clear cache và reload
3. Hoặc dùng Incognito window
```

### Problem: File không tải về

**Check:**
```javascript
// F12 Console
console.log(currentPDFFilename);
// Should show: report_...pdf
```

**Solution:**
```
- Ensure analysis completed
- Check PDF generated (look for success message)
- Try direct URL method
```

### Problem: PDF không mở được

**Check:**
```
- File có đúng extension .pdf không?
- File size > 0 KB không?
- Thử mở bằng Adobe Reader/Browser
```

---

## 📋 Complete Flow:

```
1. Login
   ↓
2. Upload File
   ↓
3. Click "Phân tích"
   ↓
4. Chờ Analysis Complete
   ↓
5. Kết quả hiện ra
   ↓
6. Click "📥 Tải báo cáo chi tiết"
   ↓
7. ✅ PDF download về Downloads folder
   ↓
8. Mở file PDF và đọc báo cáo!
```

---

## 📄 Nội Dung PDF Report:

PDF bao gồm:
- 📊 Cover Page với Threat Level
- 📝 Executive Summary
- 📁 File Information (name, size, hashes)
- 🦠 VirusTotal Analysis (70+ engines)
- 🔍 IOC Extraction (IP, Domains, Wallets)
- 🎯 Sandbox Behavior Analysis
- ⚠️ Detected Threats Table
- 💡 Security Recommendations

**Professional format, ready to share! 💼**

---

## 🎉 Done!

**Sau khi refresh browser:**

✅ Nút "Tải báo cáo chi tiết" hoạt động  
✅ Click → PDF download về Downloads  
✅ File có tên rõ ràng với timestamp  
✅ Mở được bằng PDF reader  
✅ Nội dung đầy đủ, chuyên nghiệp  

**Refresh browser và test ngay! 🚀**

---

*Version: 1.0*  
*Feature: PDF Download to Downloads Folder*  
*Status: ✅ Ready*

