# 📧 HƯỚNG DẪN SỬ DỤNG CHỨC NĂNG EMAIL

## NHẬN BÁO CÁO PHÂN TÍCH MÃ ĐỘC QUA EMAIL

---

## 🎯 TỔNG QUAN

Khi bạn phân tích file, hệ thống sẽ **TỰ ĐỘNG** gửi báo cáo về email của bạn!

### Bạn sẽ nhận được:
✅ **Email cảnh báo** - Khi phát hiện mã độc nguy hiểm (Threat ≥ 70%)  
✅ **Báo cáo PDF** - Chi tiết đầy đủ về file được phân tích  
✅ **Thông tin IOCs** - Các chỉ số nguy hiểm được phát hiện  
✅ **VirusTotal Results** - Kết quả từ 70+ antivirus engines

---

## 🚀 CÁCH SỬ DỤNG

### Bước 1: Đăng nhập với Email

1. Truy cập: `http://localhost:8000`
2. Đăng nhập bằng tài khoản đã có email:
   - Username: `admin`
   - Password: `admin123`

💡 **Lưu ý:** Email đã được lưu sẵn trong tài khoản admin. Nếu bạn đăng ký tài khoản mới, nhớ điền email!

---

### Bước 2: Upload File để Phân Tích

1. Nhấn **"Choose File"**
2. Chọn file bạn muốn kiểm tra
3. Nhấn **"Start Analysis"**

---

### Bước 3: Chờ Kết Quả

Hệ thống sẽ phân tích file (~10-30 giây) và hiển thị:
- Threat Level (Mức độ nguy hiểm)
- Kết quả VirusTotal
- IOCs được phát hiện
- Sandbox behavior

---

### Bước 4: Nhận Email Tự Động

#### Nếu File NGUY HIỂM (Threat ≥ 70%):

Bạn sẽ nhận **2 EMAILS**:

**Email 1: Cảnh Báo Khẩn Cấp** 🚨

```
Subject: 🚨 [CRITICAL] Malware Detected: filename.exe

⚠️ CẢNH BÁO: File nguy hiểm đã được phát hiện!

📁 Thông tin file:
   - Tên: filename.exe
   - Threat Level: 88/100 (CRITICAL)
   - Phát hiện lúc: 14:30:22

🦠 VirusTotal: 60/70 engines phát hiện mã độc

⚠️ IOCs (Chỉ số nguy hiểm):
   🌐 1 địa chỉ IP đáng ngờ
   💰 1 Bitcoin wallet (Ransomware!)
   🔑 1 Registry persistence key

🛡️ Khuyến nghị:
   1. ❌ KHÔNG mở file này
   2. 🔒 File đã được tự động cách ly
   3. 🔍 Kiểm tra các file tương tự
   4. 📧 Báo cáo cho IT department
```

**Email 2: Báo Cáo Chi Tiết + PDF** 📄

```
Subject: [BankSecure] ⚠️ MALICIOUS - Analysis Report: filename.exe

⚠️ FILE NGU Y HIỂM!
Threat Level: 88%

📁 Thông tin chi tiết:
   - File name: filename.exe
   - Phân tích lúc: 14:30:22
   - Status: MALICIOUS

🦠 VirusTotal: 60/70 engines detect

🔍 IOCs: 3 chỉ số nguy hiểm

📄 Đính kèm: report_filename_20241204_143022.pdf (200KB)

💡 Xem báo cáo PDF đính kèm để biết chi tiết đầy đủ!
```

---

#### Nếu File AN TOÀN (Threat < 70%):

Bạn sẽ nhận **1 EMAIL**:

**Báo Cáo An Toàn** ✅

```
Subject: [BankSecure] ✅ SAFE - Analysis Report: document.docx

✅ FILE AN TOÀN
Threat Level: 25%

📁 Thông tin:
   - File name: document.docx
   - Phân tích lúc: 14:35:10
   - Status: SAFE

🦠 VirusTotal: 0/70 engines detect

📄 Đính kèm: report_document_20241204_143510.pdf

File này có vẻ an toàn, nhưng vẫn nên cẩn thận!
```

---

## 📧 KIỂM TRA EMAIL

### Nơi Tìm Email:

1. **Inbox** - Email thường vào đây
2. **Spam/Junk** - Đôi khi Gmail filter nhầm, kiểm tra cả Spam folder
3. **Promotions/Updates** - Nếu dùng Gmail với tab tự động

### Nếu Không Thấy Email:

1. Đợi 1-2 phút (đôi khi email bị delay)
2. Kiểm tra **Spam folder**
3. Tìm kiếm email từ: `banksecure` hoặc sender email
4. Kiểm tra email đăng nhập có đúng không

---

## 🎨 TRÊN GIAO DIỆN WEB

### 1. Email Notification Status

Sau khi phân tích xong, trong phần **File Information** sẽ hiện:

```
┌─────────────────────────────────────┐
│ 📧 Email Notifications              │
├─────────────────────────────────────┤
│ ✅ Threat Alert Sent                │
│    to your-email@gmail.com          │
│    High threat detected (88%)       │
├─────────────────────────────────────┤
│ ✅ PDF Report Sent                  │
│    to your-email@gmail.com          │
│    Check your inbox!                │
└─────────────────────────────────────┘
```

---

### 2. Success Banner

Góc phải màn hình sẽ hiện banner xanh:

```
┌───────────────────────────────┐
│ ✉️ Email Sent Successfully!   │ [×]
├───────────────────────────────┤
│ ✅ Threat Alert sent          │
│ ✅ PDF Report sent            │
├───────────────────────────────┤
│ 📥 Check your email inbox     │
└───────────────────────────────┘
```

Banner tự động ẩn sau 10 giây.

---

## 💡 MẸO HỮU ÍCH

### 1. Đọc PDF Report

File PDF đính kèm chứa:
- ✅ Trang bìa với Threat Level
- ✅ Tóm tắt chính (Executive Summary)
- ✅ Thông tin file chi tiết
- ✅ Kết quả VirusTotal đầy đủ
- ✅ Sandbox analysis
- ✅ IOCs được phát hiện
- ✅ Khuyến nghị an toàn

**Mở bằng:** Adobe PDF Reader, Chrome, hoặc bất kỳ PDF viewer nào.

---

### 2. Lưu Email cho IT

Nếu làm việc trong công ty:
1. Forward email cảnh báo cho IT department
2. CC: manager của bạn (nếu cần)
3. Đính kèm PDF report
4. Giải thích ngữ cảnh (file từ đâu, làm sao nhận được)

---

### 3. Xử Lý File Nguy Hiểm

Nếu nhận được cảnh báo **CRITICAL**:

❌ **KHÔNG LÀM:**
- Mở file
- Chạy file
- Extract file (nếu là .zip, .rar)
- Gửi cho người khác

✅ **NÊN LÀM:**
- Để file ở chế độ quarantine (đã tự động)
- Báo cáo cho IT
- Xóa email nguồn (nếu file từ email lạ)
- Scan toàn bộ máy tính
- Đổi password (nếu nghi ngờ đã chạy file)

---

### 4. Kiểm Tra Email Đã Đăng Ký

Nếu muốn xem email hiện tại:

1. Đăng nhập vào hệ thống
2. Nhấn **F12** (DevTools)
3. Tab **Console**, gõ:

```javascript
fetch('/api/check-auth')
  .then(r => r.json())
  .then(d => console.log('Your email:', d.email));
```

Sẽ hiện: `Your email: your-email@gmail.com`

---

## 🔔 THÔNG BÁO EMAIL

### Bạn nhận email khi nào?

| Tình huống | Email Cảnh Báo | Email Báo Cáo |
|-----------|----------------|---------------|
| File nguy hiểm (Threat ≥ 70%) | ✅ Có | ✅ Có |
| File an toàn (Threat < 70%) | ❌ Không | ✅ Có |
| Mọi file được phân tích | Tùy threat | ✅ Luôn có |

---

### Nội dung Email

| Loại Email | Nội dung | Đính kèm |
|-----------|----------|----------|
| 🚨 Cảnh Báo | File info, IOCs, Threats, Actions | ❌ Không |
| 📄 Báo Cáo | Summary, VirusTotal, IOCs | ✅ PDF Report |

---

## ❓ CÂU HỎI THƯỜNG GẶP

### Q1: Tại sao tôi không nhận được email?

**A:** Có thể do:
- Email chưa được cấu hình trong hệ thống
- Email bị filter vào Spam
- Hệ thống đang chạy Demo Mode (chưa config SMTP)

**Giải pháp:**
1. Kiểm tra email đã đăng ký đúng chưa
2. Xem Spam folder
3. Liên hệ admin để kiểm tra cấu hình

---

### Q2: Email có bị lộ cho người khác không?

**A:** KHÔNG!
- Email chỉ gửi đến chính người dùng đăng nhập
- Không ai khác thấy được email của bạn
- Admin không thấy nội dung email của bạn

---

### Q3: Tôi có thể đổi email không?

**A:** CÓ!

**Cách 1:** Liên hệ admin để cập nhật

**Cách 2:** Sử dụng API (nếu biết code):

```javascript
fetch('/api/user/update-email', {
  method: 'POST',
  headers: {'Content-Type': 'application/json'},
  body: JSON.stringify({email: 'new-email@gmail.com'})
}).then(r=>r.json()).then(console.log);
```

Sau đó đăng nhập lại.

---

### Q4: PDF report có chứa virus không?

**A:** KHÔNG!
- PDF chỉ chứa **báo cáo TEXT và HÌNH ẢNH**
- Không chứa file gốc
- An toàn để mở và đọc
- Được tạo bởi ReportLab (thư viện Python tin cậy)

---

### Q5: Tôi có thể tắt email không?

**A:** Hiện tại KHÔNG có option tắt email trong UI.

Nếu thật sự cần, liên hệ admin để:
- Tắt email cho tài khoản của bạn
- Hoặc tăng threshold (chỉ gửi khi threat rất cao)

---

### Q6: Email có được mã hóa không?

**A:** CÓ (phần nào):
- Kết nối SMTP dùng **TLS/STARTTLS**
- Email trong quá trình gửi được mã hóa
- Gmail/Outlook tự động mã hóa email lưu trữ

**Lưu ý:** Email vẫn là text, nên không gửi thông tin nhạy cảm trong subject/body.

---

## 📞 HỖ TRỢ

### Nếu gặp vấn đề:

1. **Kiểm tra Spam folder** - 90% trường hợp email ở đây
2. **Đợi 2-3 phút** - Email đôi khi bị delay
3. **Kiểm tra email đăng ký** - Đảm bảo đúng email
4. **Liên hệ Admin** - Báo lỗi chi tiết

### Thông tin cần cung cấp khi báo lỗi:

- ✅ Username đăng nhập
- ✅ Email đã đăng ký
- ✅ Tên file đã phân tích
- ✅ Thời gian phân tích
- ✅ Screenshot kết quả (nếu có)

---

## 🎉 KẾT LUẬN

Chức năng email giúp bạn:
- ✅ **Tiện lợi** - Nhận báo cáo tự động
- ✅ **Nhanh chóng** - Email gửi trong vài giây
- ✅ **Chi tiết** - PDF report đầy đủ
- ✅ **Chuyên nghiệp** - Template đẹp, dễ đọc
- ✅ **An toàn** - File gốc không được gửi kèm

**Chỉ cần upload file và đợi email - Đơn giản vậy thôi!** 📧✨

---

_Hướng dẫn sử dụng - BankSecure Malware Analysis System_  
_Version 2.0 - Email Integration_  
_Last Updated: 2024-12-04_

