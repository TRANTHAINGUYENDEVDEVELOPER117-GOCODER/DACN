# 🚀 BẮT ĐẦU NGAY - HƯỚNG DẪN NHANH

## ✅ ĐÃ FIX XONG!

Bây giờ website **BẮT BUỘC PHẢI ĐĂNG NHẬP** và có **NÚT ĐĂNG XUẤT** rồi!

---

## 🎯 CÁCH SỬ DỤNG (3 BƯỚC)

### **Bước 1: Đăng Xuất Khỏi Admin**

Truy cập URL này để đăng xuất:

```
http://localhost:8000/logout.html
```

Hoặc click nút **"Logout"** / **"Đăng Xuất"** trên bất kỳ trang nào.

---

### **Bước 2: Kiểm Tra Bảo Mật**

Sau khi đăng xuất, thử truy cập:

```
http://localhost:8000
```

**Kết quả:** Tự động chuyển về trang login! ✅

---

### **Bước 3: Đăng Nhập Lại**

#### **Tùy chọn A: Đăng nhập với tài khoản Admin**
- Username: `admin`
- Password: `admin123`

#### **Tùy chọn B: Đăng ký tài khoản mới**
1. Click **"Đăng Ký"** ở trang login
2. Điền thông tin:
   - Username
   - Email
   - Password
   - Confirm Password
3. Click **"Đăng Ký"**

---

## 🔒 CÁC TRANG BẢO MẬT

Những trang này **YÊU CẦU ĐĂNG NHẬP**:

| Trang | URL | Mô Tả |
|-------|-----|-------|
| Trang chủ | `http://localhost:8000/` | Phân tích mã độc |
| Tải báo cáo | `http://localhost:8000/download_reports.html` | Download PDF |
| Cách ly | `http://localhost:8000/quarantine.html` | Quản lý file cách ly |

Nếu chưa đăng nhập → **Tự động chuyển về `/login.html`**

---

## 🔓 CÁC TRANG CÔNG KHAI

Những trang này **KHÔNG CẦN ĐĂNG NHẬP**:

| Trang | URL |
|-------|-----|
| Đăng nhập | `http://localhost:8000/login.html` |
| Đăng ký | `http://localhost:8000/register.html` |
| Đăng xuất | `http://localhost:8000/logout.html` |

---

## 🧪 TEST NGAY

### **Test 1: Kiểm tra bảo mật**
```
1. Mở trình duyệt ẩn danh (Ctrl + Shift + N trong Chrome)
2. Truy cập: http://localhost:8000
3. Kết quả mong đợi: Tự động chuyển về login ✅
```

### **Test 2: Đăng nhập**
```
1. Đăng nhập với admin/admin123
2. Kết quả: Vào được trang phân tích + hiển thị username ✅
```

### **Test 3: Đăng xuất**
```
1. Click nút "Logout" ở góc trên bên phải
2. Kết quả: Quay về trang login
3. Thử vào http://localhost:8000 lại → Bị chặn ✅
```

---

## 📍 VỊ TRÍ NÚT ĐĂNG XUẤT

### **Trang Chủ (index.html)**
- Navbar ở trên cùng
- Góc phải
- Nút màu trắng: **"Logout"**

### **Trang Tải Báo Cáo (download_reports.html)**
- Dưới danh sách báo cáo
- Nút màu đỏ: **"Đăng Xuất"**

### **Trang Cách Ly (quarantine.html)**
- Dưới bộ lọc
- Nút màu đỏ: **"Đăng Xuất"**

---

## 🐛 NẾU GẶP VẤN ĐỀ

### **Vấn đề: Vẫn tự động đăng nhập admin**

**Giải pháp 1:** Truy cập để đăng xuất
```
http://localhost:8000/logout.html
```

**Giải pháp 2:** Xóa cookies
```
1. Mở DevTools: F12
2. Application tab
3. Cookies → http://localhost:8000
4. Xóa tất cả cookies
5. Refresh: Ctrl + Shift + R
```

**Giải pháp 3:** Dùng trình duyệt ẩn danh
```
Chrome: Ctrl + Shift + N
Edge: Ctrl + Shift + P
Firefox: Ctrl + Shift + P
```

---

## ✨ NHỮNG GÌ ĐÃ FIX

✅ **Bắt buộc đăng nhập** - Không login = không vào được  
✅ **Nút đăng xuất** - Có ở tất cả các trang  
✅ **Tự động redirect** - Chưa login → về trang login  
✅ **Session-based** - An toàn và bảo mật  
✅ **Route protection** - Server kiểm tra session  
✅ **JavaScript check** - Client cũng kiểm tra  

---

## 📚 TÀI LIỆU CHI TIẾT

Xem thêm trong file: **`HUONG_DAN_DANG_NHAP.md`**

---

**Chúc bạn sử dụng BankSecure an toàn! 🔐🚀**

