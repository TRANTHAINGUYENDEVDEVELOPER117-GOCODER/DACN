# Kế hoạch kiểm thử

## 1. Hiện có

214 kiểm thử, chạy ngày 30/12/2026:

| Môi trường | Đạt | Bỏ qua |
|---|---|---|
| Windows, SQLite | 213 | 1, cần Valkey |
| Linux, PostgreSQL 17 và Valkey 8 | 211 | 3, phụ thuộc Windows hoặc môi trường container |

Chạy: `python -m pytest tests`. `tests/conftest.py` chuyển sang thư mục tạm trước khi nạp mã. Chạy trên PostgreSQL: đặt `DATABASE_URL` trỏ tới một database **trống**, vì kiểm thử ghi dữ liệu vào đó.

| File | Số lượng | Phạm vi |
|---|---|---|
| `tests/test_core.py` | 40 | Đăng nhập, phân quyền, cách ly, chấm điểm, không chạy file tải lên |
| `tests/test_portals.py` | 28 | Quyền vào từng trang, API quản trị, cô lập dữ liệu, đổi mật khẩu |
| `tests/test_p0.py` | 14 | Mật khẩu, đường dẫn file, khóa trong mã |
| `tests/test_security.py` | 40 | Giới hạn đăng nhập sai, tải lên, CSRF, header |
| `tests/test_engines.py` | 46 | Các engine phân tích tĩnh |
| `tests/test_production.py` | 46 | Hàng đợi, worker chết, chờ ClamAV, gateway và email, giới hạn phục hồi, cảnh báo, cấu hình production |

Kiểm thử dùng thư mục tạm, không đụng dữ liệu thật.

### Kiểm thử sự cố trên staging

Ngày 30/12/2026, cùng image và cấu hình production, chạy trên Docker Desktop. "VPS giả" là một container chạy Docker bên trong, bị tắt rồi bật lại.

| Sự cố | Kết quả |
|---|---|
| EICAR qua HTTPS, hàng đợi, worker, ClamAV | 90 điểm, tự cách ly, xong sau 2 giây |
| Giết clamd khi có file mới | File chờ với trạng thái "Đang chờ ClamAV sẵn sàng", xong sau 16 giây, đủ engine |
| Giết worker khi đang phân tích, 3 file khác đang chờ | Cả 4 file xong. File bị ngắt chờ 60 giây rồi chạy lại |
| Ngắt mạng Valkey | Vẫn tải lên và phân tích được |
| Ngắt mạng PostgreSQL 12 giây khi 3 file đang chờ | Website báo lỗi tạm thời, sau đó cả 3 file xong, worker không phải khởi động lại |
| Giết backend | Trả lời lại sau khoảng 2 giây, phiên đăng nhập còn dùng được |
| Treo nginx (SIGSTOP) | monitor phát hiện và khởi động lại, khỏe sau 109 giây |
| Khởi động lại "VPS" khi 6 file chưa xong | Website trả lời sau 1 giây, 6/6 file xong, 10/10 dịch vụ khỏe sau 58 giây |
| Mất điện đột ngột khi 6 file chưa xong | Website trả lời sau 6 giây, 6/6 file xong, 10/10 dịch vụ khỏe sau 71 giây |
| Worker thử ra Internet (1.1.1.1, tên miền ngoài, DNS, máy chủ email) | Đều bị chặn. Gateway thì ra được |
| Máy chủ email dừng khi có file mới | Phân tích xong bình thường. Email chờ, gửi được ở lần 2 khi máy chủ email có lại |
| Gateway bị treo rồi bị giết khi có file mới | Phân tích đủ engine. Docker chạy lại gateway, email đến nơi |
| Khôi phục bản sao lưu khi có gateway | Gateway đọc được báo cáo cũ và gửi được email mới |
| Chữ ký mới (28210 lên 28226) | clamd tự nạp, không khởi động lại |
| Xóa bảng và file rồi khôi phục từ bản sao | Đủ số lượt, file cách ly và báo cáo, mất 17 giây |
| Chuyển bản sao dữ liệu thật sang PostgreSQL | 371 dòng khớp từng cột, chỉ khác mật khẩu mặc định đã khóa |

Chưa thử: VPS thật, chứng chỉ Let's Encrypt, SMTP của nhà cung cấp thật (mới thử với máy chủ email giả), tra cứu abuse.ch thật qua gateway, tải lớn.

Chưa có: kiểm thử trình duyệt tự động, tải, bảo mật chuyên sâu, chất lượng phát hiện, CI.

## 2. Các tầng

| Tầng | Công cụ | Chạy khi |
|---|---|---|
| Đơn vị: điểm, entropy, IOC, hạn mức | pytest | Mỗi lần sửa |
| API và quyền | Flask test client | Mỗi lần sửa |
| Database | pytest trên SQLite và PostgreSQL | Mỗi pull request |
| Engine thật | Docker Compose, EICAR | Mỗi pull request |
| Giao diện | Playwright, 5 luồng chính | Mỗi pull request |
| Bảo mật | Quét bí mật, thư viện, ZAP | Hằng tuần và trước phát hành |
| Tải | Locust hoặc k6 | Trước phát hành |
| Khôi phục | Diễn tập | Mỗi quý |

## 3. Luồng giao diện phải tự động hóa

1. Đăng ký → phân tích file → xem kết quả → tải PDF.
2. File nguy hiểm → tự động cách ly → chuyên viên khôi phục.
3. Người dùng A mở địa chỉ kết quả của B → không thấy gì.
4. Quản trị viên khóa tài khoản đang đăng nhập → tài khoản mất quyền ngay.
5. Hết hạn mức → thấy thông báo và giờ dùng lại.

## 4. Quy tắc phân quyền

Mỗi API mới phải có 4 kiểm thử: chưa đăng nhập, đúng quyền, sai vai trò, đúng vai trò nhưng dữ liệu của người khác. Danh sách API nên được lấy từ `app.url_map`, để API mới chưa có kiểm thử sẽ làm CI báo lỗi.

## 5. Chất lượng phát hiện

| Tập | Mục đích | Trạng thái |
|---|---|---|
| EICAR | Đường ống chữ ký chạy được | Hiện chấm 0 điểm |
| File hệ thống Windows sạch | Tỷ lệ báo nhầm | Đo 200 file: 1 bị báo nguy hiểm. Mục tiêu 3.000 file |
| PE hỏng, bom nén, file rỗng | Engine không treo | Chưa có |
| File gây chậm regex | Thời gian tối đa | Đã thấy IOC chậm ở 1,9 MB |
| Mẫu độc có nhãn | Tỷ lệ bỏ sót | Theo [mô hình toán học](../03-ky-thuat/MATHEMATICAL_MODEL.md#6-thiết-kế-thực-nghiệm) |

Mỗi lần đổi luật phải chạy lại tập sạch. Tỷ lệ báo nhầm tăng thì không phát hành.

## 6. Tiêu chí phát hành

| Phiên bản | Điều kiện |
|---|---|
| V1.0 | Kiểm thử đạt, không còn lỗi P0, EICAR được nhận diện, 5 luồng giao diện đạt |
| V1.5 | Thêm: hết S1 đến S15, đã thử tải, đã diễn tập khôi phục, có người ngoài nhóm thử tấn công |
| V2.0 | Thêm: mọi trường hợp ở [thanh toán](../02-san-pham/SUBSCRIPTION_BILLING.md#7-kiểm-thử-bắt-buộc), đối soát khớp 7 ngày liên tiếp trên môi trường thử |

## 7. Mức độ lỗi

| Mức | Ví dụ | Xử lý |
|---|---|---|
| Chặn | Lộ dữ liệu, chạy file tải lên, sai tiền | Dừng phát hành |
| Nặng | Báo "không phát hiện" khi engine lỗi | Sửa trước phát hành |
| Vừa | Lọc sai, PDF lỗi chữ | Sửa trong phiên bản kế tiếp |
| Nhẹ | Lệch khoảng cách | Khi tiện |
