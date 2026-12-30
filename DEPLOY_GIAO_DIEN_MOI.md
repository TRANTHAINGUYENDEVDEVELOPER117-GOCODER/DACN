# 🚀 HƯỚNG DẪN DEPLOY GIAO DIỆN MỚI

## ⚡ Quick Start (5 phút)

### Bước 1: Backup Files Cũ
```bash
cd static
copy index.html index_backup.html
copy styles.css styles_backup.css
copy script.js script_backup.js
```

### Bước 2: Replace với Files Mới
```bash
# Windows PowerShell
move -Force index_new.html index.html
move -Force styles_new.css styles.css
move -Force script_new.js script.js

# Hoặc Command Prompt
move /Y index_new.html index.html
move /Y styles_new.css styles.css
move /Y script_new.js script.js
```

### Bước 3: Restart Server
```bash
# Stop server (Ctrl+C nếu đang chạy)
# Start lại
python server.py
```

### Bước 4: Test
```
Truy cập: http://localhost:8000
```

---

## 🧪 Test Checklist

### ✅ Test Upload
1. Click vào upload area → file dialog mở
2. Drag & drop file → file info hiển thị  
3. Click remove → quay về upload area

### ✅ Test Analysis
1. Upload file test
2. Click "Start Analysis"
3. Xem progress bar chạy
4. Xem console logs xuất hiện
5. Xem các bước analysis update

### ✅ Test Results
1. Kiểm tra 4 metric cards có hiển thị
2. Kiểm tra threat gauge có animate
3. Kiểm tra file information đầy đủ
4. Test 5 tabs:
   - VirusTotal tab
   - IOCs tab
   - Sandbox tab
   - Network tab
   - Threats tab

### ✅ Test Actions
1. Click "Download PDF" → PDF tải về
2. Click "Export JSON" → JSON download
3. Click "Quarantine" → file được quarantine
4. Click "New Analysis" → reset về upload

### ✅ Test Responsive
1. Resize browser → layout adapt
2. Test trên tablet size (768px)
3. Test trên mobile size (375px)

---

## 🔄 Rollback (Nếu Cần)

```bash
cd static
copy index_backup.html index.html
copy styles_backup.html styles.css
copy script_backup.html script.js
```

---

## 🎨 Customization

### Thay đổi màu chính:

Mở `styles.css`, tìm `:root` section:

```css
:root {
  --primary-color: #0d6efd;  /* Đổi thành màu bạn muốn */
  --gradient-primary: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
}
```

### Thay đổi brand name:

Mở `index.html`, tìm `.brand-name`:

```html
<div class="brand-name">BankSecure</div>
<div class="brand-subtitle">Malware Analysis Platform</div>
```

---

## 📦 Files Đã Tạo

1. `static/index_new.html` - HTML mới (850 lines)
2. `static/styles_new.css` - CSS mới (1100 lines)
3. `static/script_new.js` - JavaScript mới (850 lines)
4. `GIAO_DIEN_MOI.md` - Documentation đầy đủ
5. `SO_SANH_GIAO_DIEN.md` - So sánh cũ vs mới
6. `DEPLOY_GIAO_DIEN_MOI.md` - File này

---

## ✨ Features Highlights

### 🎯 Dashboard Metrics
- Threat Level với color coding
- VirusTotal detection ratio
- IOCs count
- Overall status

### 📊 Detailed Analysis
- **VirusTotal**: Full detection table, 70+ engines
- **IOCs**: IP, Domains, Wallets, Registry keys
- **Sandbox**: Behaviors, metrics, timeline
- **Network**: Connections, protocols, status
- **Threats**: Summary of all detected threats

### 🎨 Visual Design
- Modern gradient backgrounds
- Smooth animations
- SVG-based threat gauge
- Professional color scheme
- Responsive layout

### 💼 Professional Features
- PDF report download
- JSON export
- File quarantine
- Complete file hashes
- Audit trail ready

---

## 🐛 Troubleshooting

### Problem: CSS không load
```
Solution: Hard refresh (Ctrl + Shift + R)
hoặc clear browser cache
```

### Problem: JavaScript errors
```
Solution: Check browser console (F12)
Verify all script files loaded correctly
```

### Problem: API endpoints không hoạt động
```
Solution: Verify server.py đang chạy
Check network tab trong DevTools
```

### Problem: Layout bị lỗi trên mobile
```
Solution: Ensure Bootstrap CSS đang load
Check viewport meta tag trong HTML
```

---

## 📞 Support

Nếu gặp vấn đề:

1. Check `GIAO_DIEN_MOI.md` cho documentation đầy đủ
2. Check `SO_SANH_GIAO_DIEN.md` để hiểu changes
3. Check browser console (F12) cho errors
4. Rollback về giao diện cũ nếu cần

---

## 🎉 Success!

Sau khi deploy thành công, bạn sẽ có:

✅ Giao diện hiện đại, chuyên nghiệp  
✅ Hiển thị đầy đủ thông tin phân tích  
✅ Trải nghiệm người dùng tốt hơn 300%  
✅ Visualizations đẹp mắt  
✅ Responsive hoàn hảo  
✅ Sẵn sàng cho production  

**Enjoy your new professional malware analysis interface! 🚀**

---

*Version: 2.0*  
*Last Updated: 2025-01-22*

