# 🔐 HƯỚNG DẪN ĐĂNG NHẬP BẮT BUỘC

## ✅ Đã Hoàn Thành

### 1. **Bắt Buộc Đăng Nhập Trước Khi Sử Dụng**
   - Tất cả các trang phân tích, tải báo cáo, cách ly đều YÊU CẦU đăng nhập
   - Nếu chưa đăng nhập → Tự động chuyển về trang `/login.html`
   - Không thể truy cập bất kỳ chức năng nào khi chưa đăng nhập

### 2. **Nút Đăng Xuất**
   - **Trang chủ** (index.html): Có nút "Logout" ở góc trên bên phải
   - **Trang tải báo cáo** (download_reports.html): Có nút "Đăng Xuất" màu đỏ
   - **Trang cách ly** (quarantine.html): Có nút "Đăng Xuất" màu đỏ
   - Click nút → Logout → Quay về trang đăng nhập

---

## 🚀 CÁCH SỬ DỤNG

### **Bước 1: Khởi Động Server**
```bash
python server.py
```

### **Bước 2: Đăng Xuất Khỏi Tài Khoản Admin Hiện Tại**

Truy cập: **http://localhost:8000/logout.html**

Hoặc click nút **"Đăng Xuất"** trên bất kỳ trang nào.

### **Bước 3: Đăng Nhập Hoặc Đăng Ký**

#### **Đăng Nhập:**
- URL: http://localhost:8000/login.html
- Nhập **username hoặc email** + **mật khẩu**
- Click **"Đăng Nhập"**

#### **Đăng Ký Tài Khoản Mới:**
- URL: http://localhost:8000/register.html
- Điền đầy đủ:
  - Username
  - Email
  - Password
  - Confirm Password
- Click **"Đăng Ký"**

### **Bước 4: Sử Dụng Hệ Thống**

Sau khi đăng nhập thành công:
- ✅ Phân tích mã độc
- ✅ Xem lịch sử phân tích
- ✅ Tải báo cáo PDF
- ✅ Quản lý file cách ly
- ✅ Đăng xuất bất kỳ lúc nào

---

## 🔒 BẢO MẬT

### **Các Trang Được Bảo Vệ (Yêu Cầu Đăng Nhập):**
- `/` - Trang chủ
- `/index.html` - Trang phân tích
- `/download_reports.html` - Tải báo cáo
- `/quarantine.html` - Quản lý cách ly

### **Các Trang Công Khai:**
- `/login.html` - Đăng nhập
- `/register.html` - Đăng ký
- `/logout.html` - Đăng xuất

### **Tự Động Chuyển Hướng:**
- Chưa đăng nhập + truy cập trang bảo vệ → `/login.html`
- Đã đăng nhập + truy cập `/login.html` → `/` (trang chủ)

---

## 🧪 KIỂM TRA

### **Test 1: Truy Cập Khi Chưa Đăng Nhập**
```
1. Mở trình duyệt ẩn danh (Incognito)
2. Truy cập: http://localhost:8000
3. Kết quả: Tự động chuyển về http://localhost:8000/login.html ✅
```

### **Test 2: Đăng Nhập Thành Công**
```
1. Truy cập: http://localhost:8000/login.html
2. Đăng nhập với tài khoản hợp lệ
3. Kết quả: Chuyển về trang chủ + Hiển thị tên user ✅
```

### **Test 3: Đăng Xuất**
```
1. Click nút "Đăng Xuất" (hoặc truy cập /logout.html)
2. Kết quả: Quay về trang login
3. Thử truy cập /: Tự động redirect về /login.html ✅
```

---

## 📝 GHI CHÚ

- Session được lưu trên server và browser
- Đóng browser = Mất session (phải đăng nhập lại)
- Mỗi user có session riêng biệt
- Admin có thể xem audit log để theo dõi hoạt động đăng nhập/đăng xuất

---

## 🐛 XỬ LÝ LỖI

### **Lỗi: Vẫn đăng nhập tự động khi truy cập `http://localhost:8000`**

**Nguyên nhân:** Session cũ vẫn còn trong browser

**Giải pháp:**
```
1. Truy cập: http://localhost:8000/logout.html
2. Hoặc xóa cookies trong browser:
   - Chrome: F12 → Application → Cookies → localhost:8000 → Xóa tất cả
3. Refresh trang: Ctrl + Shift + R
```

### **Lỗi: "Not Found" khi truy cập `/logout.html`**

**Nguyên nhân:** File logout.html nằm sai vị trí

**Giải pháp:**
```
File phải nằm tại: static/logout.html
```

---

## ✨ TÍNH NĂNG MỚI

✅ Bắt buộc đăng nhập trước khi sử dụng  
✅ Nút đăng xuất trên mọi trang  
✅ Tự động redirect về login khi chưa authenticate  
✅ Bảo vệ tất cả endpoint quan trọng  
✅ Session-based authentication  
✅ Tích hợp audit logging cho login/logout  

---

**Chúc bạn sử dụng BankSecure an toàn và hiệu quả! 🚀🔒**

