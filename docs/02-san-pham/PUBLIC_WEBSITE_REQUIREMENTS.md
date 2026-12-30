# Yêu cầu website giới thiệu

**Trạng thái: chưa làm.** Địa chỉ gốc hiện chuyển thẳng tới trang đăng nhập.

## 1. Mục tiêu

Khách mới hiểu BankSecure làm gì, tin tưởng để tải file, và đăng ký. Chỉ số chính là tỷ lệ khách truy cập thực hiện lần phân tích đầu tiên.

## 2. Trang theo phiên bản

| Trang | Phiên bản | Nội dung | Điều kiện |
|---|---|---|---|
| Trang chủ | V1.5 | Giá trị, cách hoạt động, báo cáo mẫu, câu hỏi thường gặp | |
| Quyền riêng tư, Điều khoản, Sử dụng hợp lệ, Thời hạn lưu dữ liệu | V1.5 | **Bắt buộc trước khi mở đăng ký công khai** | Người có chuyên môn pháp lý xem lại |
| Báo lỗ hổng, Liên hệ | V1.5 | Email tiếp nhận, `security.txt` | Có người trực hộp thư |
| Trạng thái hệ thống | V1.5 | Tình trạng từng dịch vụ | Chạy ngoài máy chủ chính |
| Bảng giá | V2.0 | So sánh gói lấy từ database | Có gói thật |
| Tài liệu API | V2.0 | Sinh từ OpenAPI | Có API công khai |
| Blog, thư viện kiến thức | V2.0 | Tối thiểu 10 bài trước khi mở mục | Có người viết |
| Giải pháp theo nhóm khách hàng | V3.0 | | Có khách hàng thật từng nhóm |
| Tuyển dụng, Đối tác | Khi cần | | |

Không mở trang cho sản phẩm chưa có. Trang "sắp ra mắt" cho 8 sản phẩm làm giảm niềm tin hơn là một sản phẩm chạy tốt.

## 3. Đặc tả trang chủ

| Mục | Nội dung |
|---|---|
| Mục tiêu nghiệp vụ | Chuyển khách truy cập thành người dùng đăng ký |
| User story | Là khách mới, tôi muốn xem một kết quả thật trước khi tạo tài khoản |
| Tác nhân | Khách chưa đăng nhập |
| Quy tắc | Chỉ nêu tính năng đang chạy. Số liệu phải có nguồn. Báo cáo mẫu ghi rõ là mẫu |
| Điều kiện trước | Không |
| Luồng chính | Đọc giá trị → xem báo cáo mẫu → bấm bắt đầu → đăng ký |
| Luồng khác | Đã đăng nhập thì nút chính dẫn tới Tổng quan |
| Ngoại lệ | Dịch vụ bảo trì thì trang chủ vẫn mở được |
| Database | Không, nội dung là template tĩnh |
| API | Không |
| Quyền | Công khai |
| Nghiệm thu | Đọc được khi tắt JavaScript, dùng tốt ở 375 px, có tiêu đề và mô tả riêng |
| Kiểm thử | Kiểm tra link hỏng, tương phản, tốc độ tải |
| Ưu tiên | P1 |

**Tra hash ở trang chủ:** chỉ mở khi đã có nguồn dữ liệu được phép dùng công khai. Kết quả từ phân tích của người dùng không bao giờ hiện ở đây.

## 4. Kỹ thuật

Dùng chung ứng dụng Flask, thư mục `templates/site/`. Chưa cần CMS: 5 đến 8 trang sửa trong mã nhanh hơn xây trang quản trị nội dung.
