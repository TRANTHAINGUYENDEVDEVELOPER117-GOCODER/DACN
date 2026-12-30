# Kiến trúc bảo mật

Hệ thống cố ý nhận file nguy hiểm, nên coi mọi byte tải lên là thù địch. Danh sách lỗ hổng hiện có (S1 đến S15) nằm ở [bản đánh giá](../01-kinh-doanh/PROJECT_AUDIT.md#4-vấn-đề-bảo-mật).

## 1. Mô hình mối đe dọa

| Kẻ tấn công | Mục tiêu | Biện pháp chính |
|---|---|---|
| Người ngoài | Dò mật khẩu, làm quá tải | Giới hạn tần suất, khóa tạm, giới hạn kích thước |
| Người dùng thường | Xem dữ liệu người khác | Kiểm tra chủ sở hữu ở mọi truy vấn |
| Người gửi file độc | Khai thác lỗi của trình phân tích | Worker cách ly, không mạng, không quyền root |
| Người dùng để phát tán | Biến hệ thống thành nơi tải mã độc | Không có đường tải mẫu công khai |
| Tài khoản nội bộ bị chiếm | Xóa file máy chủ, đọc database | Không nhận đường dẫn từ client, MFA cho admin |
| Nội dung độc trong kết quả | XSS qua tên file, chuỗi, IOC | `escapeHtml` ở mọi nơi, CSP |

```mermaid
flowchart LR
    I[Internet] --> N[Nginx]
    N --> W[Web]
    subgraph T["Vùng tin cậy"]
        W --> D[(Database)]
        W --> R[(Redis)]
    end
    subgraph C1["Vùng cách ly, không Internet"]
        A[Worker] --> C[clamd]
        O[(Kho mẫu)]
    end
    R --> A
    W -- chỉ ghi --> O
    O -- chỉ đọc --> A
    A --> D
```

## 2. Danh tính và phiên

| Biện pháp | Chi tiết |
|---|---|
| Băm mật khẩu | scrypt qua `werkzeug.security`, có salt riêng |
| Nâng cấp băm cũ | Đã làm: băm SHA-256 cũ được bọc thêm scrypt ngay khi khởi động, rồi đổi hẳn sang scrypt ở lần đăng nhập đúng đầu tiên |
| Chính sách | Tối thiểu 10 ký tự, chặn mật khẩu phổ biến |
| Đăng nhập sai | 5 lần trong 5 phút theo cặp tài khoản và IP, 30 lần theo IP. Không khóa riêng theo tài khoản, để người lạ không khóa được tài khoản của người khác |
| Cookie | `Secure`, `HttpOnly`, `SameSite=Lax`, đổi phiên khi đăng nhập |
| CSRF | Từ chối yêu cầu thay đổi dữ liệu có `Sec-Fetch-Site` hoặc `Origin` của trang khác. Không mở CORS. Cách này bảo vệ cả trang đăng nhập và không cần token |
| MFA | TOTP cho quản trị viên (GĐ 4) |
| Tài khoản đầu tiên | Tạo bằng lệnh quản trị, bỏ `admin/admin123` |

## 3. Phân quyền

Bảng dưới là quyền của khách hàng. Quyền nhân viên nằm ở [ma trận vai trò](../02-san-pham/ROLE_PERMISSION_MATRIX.md).

| Hành động | Người xem | Chuyên viên | Quản trị |
|---|---|---|---|
| Phân tích file | Có | Có | Có |
| Xem phân tích của mình | Có | Có | Có |
| Xem phân tích của người khác | Không | Có | Có |
| Cách ly file của mình | Có | Có | Có |
| Xem danh sách cách ly | Của mình | Tất cả | Tất cả |
| Khôi phục | Không | Có | Có |
| Xóa vĩnh viễn, quản lý người dùng | Không | Không | Có |

"Chuyên viên xem tất cả" đúng với một lớp học, nhưng sai khi triển khai công khai. Từ giai đoạn 7, quyền này chỉ có trong phạm vi workspace. Trước lúc đó, không cấp vai trò chuyên viên cho người lạ.

Người dùng không có quyền nhận mã 404 thay vì 403 đối với phân tích của người khác, để không lộ là mã đó tồn tại.

## 4. Xử lý file

- Kiểm tra `MAX_CONTENT_LENGTH` trước khi đọc nội dung.
- Lưu theo mã ngẫu nhiên, không dùng tên gốc. Kho mẫu nằm ngoài thư mục web.
- API không bao giờ nhận đường dẫn máy chủ.
- Worker: người dùng không phải root, hệ thống file chỉ đọc, `no-new-privileges`, bỏ mọi capability, giới hạn CPU, RAM và số tiến trình.
- Giải nén (giai đoạn sau): tối đa 3 lớp, 100 file, 100 MB, tỷ lệ nén 100 lần, chặn đường dẫn có `..`.
- "Khôi phục" trên bản công khai chỉ đổi trạng thái, không ghi file ra đĩa máy chủ.

## 5. Dữ liệu

| Loại | Thời hạn mặc định | Ghi chú |
|---|---|---|
| Mẫu chưa cách ly | 24 giờ | Đúng với cơ chế hiện tại |
| Mẫu cách ly | 30 ngày | Lưu trong 7z có mật khẩu |
| Kết quả phân tích | Đến khi người dùng xóa | |
| Báo cáo PDF | 90 ngày | Tạo lại được từ kết quả |
| Nhật ký | 180 ngày | Không chứa mật khẩu, token, nội dung file |

Người dùng có quyền yêu cầu xóa dữ liệu. Trước khi mở công khai cần người am hiểu pháp luật Việt Nam về dữ liệu cá nhân xem lại chính sách này.

## 6. Bí mật trong Git: thứ tự xử lý

Trạng thái 30/12/2026: bước 3 và 4 đã xong, bước 1 và 2 chờ chủ tài khoản, bước 5 và 6 chưa làm.

1. **Thu hồi** khóa trên PayPal Developer Dashboard. Đây là bước quan trọng nhất: xóa file không làm khóa cũ hết hiệu lực.
2. Đổi mật khẩu các tài khoản có trong `users.json` và ở mọi nơi khác dùng chung mật khẩu đó.
3. Chuyển cấu hình sang biến môi trường, cung cấp `.env.example` không có giá trị thật.
4. Bỏ theo dõi: `.env`, `banksecure.db`, `users.json`, `*.log`, `__pycache__/`, `node_modules/`. Dùng `git rm --cached` để file vẫn còn trên máy.
5. Xóa khỏi lịch sử bằng `git filter-repo`. Việc này viết lại lịch sử, nên cần sao lưu và báo mọi người clone lại.
6. Thêm bước quét bí mật vào CI.

## 7. Header

Đang gửi kèm mọi trang, cấu hình ở `security.py`:

- `Content-Security-Policy`: chỉ chạy script của BankSecure, script trong trang phải có nonce mới cho mỗi lần tải. Bootstrap và phông chữ còn lấy từ CDN, mỗi thứ chỉ cho phép đúng địa chỉ đang dùng.
- `X-Content-Type-Options: nosniff`, `X-Frame-Options: DENY`, `Referrer-Policy: same-origin`.

Thêm khi có HTTPS: `Strict-Transport-Security: max-age=31536000` và cookie `Secure`.

## 8. Kiểm thử bảo mật

| Kiểm thử | Kỳ vọng |
|---|---|
| A đọc phân tích, báo cáo, cách ly của B | 404 |
| Gửi `file_path` hoặc `restore_path` | Bị bỏ qua hoặc 400 |
| Tên file `<img onerror=...>` | Hiện thành chữ |
| Tải 11 MB | 413 |
| 6 lần đăng nhập sai | 429 |
| Worker mở kết nối Internet | Thất bại |
| Khởi động production khi thiếu `SECRET_KEY` | Dừng và báo rõ |
