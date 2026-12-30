# Yêu cầu cổng người dùng

Mục 2 là các chức năng của V1.0, mô tả đầy đủ. Mục 3 là các chức năng về sau, sẽ được mô tả cùng mức chi tiết khi bắt đầu phiên bản đó, vì viết trước quá sớm thường phải viết lại.

## 1. Bố cục đã triển khai

| Nhóm | Trang | Địa chỉ | Trạng thái |
|---|---|---|---|
| | Tổng quan | `/` | Có |
| Phân tích | Phân tích file | `/scan` | Có |
| | Lịch sử, chi tiết | `/history`, `/history/<mã>` | Có |
| | Trích xuất chỉ dấu | `/iocs` | Có |
| Lưu trữ | Báo cáo PDF | `/reports` | Có |
| | File cách ly | `/quarantine` | Có |
| Cá nhân | Tài khoản | `/account` | Có |

Menu đề xuất trong đặc tả có hơn 20 mục. Hiện chỉ đưa vào các mục có chức năng thật. Mục mới được thêm vào menu cùng lúc với chức năng của nó.

## 2. Chức năng V1.0

### U1. Đăng ký và đăng nhập

| Mục | Nội dung |
|---|---|
| Trạng thái | Có, thiếu xác thực email và quên mật khẩu |
| Mục tiêu nghiệp vụ | Mỗi người có không gian riêng |
| User story | Là sinh viên, tôi muốn tạo tài khoản để lưu lại các lần phân tích |
| Tác nhân | Khách, người dùng |
| Quy tắc | Tự đăng ký luôn là `viewer`. Không cho biết email đã tồn tại ở trang quên mật khẩu |
| Điều kiện trước | Chưa đăng nhập |
| Luồng chính | Nhập thông tin → kiểm tra → tạo tài khoản → đăng nhập |
| Luồng khác | Đăng nhập bằng email. Đăng nhập Google (V1.5, cần tên miền thật) |
| Ngoại lệ | Sai 5 lần trong 5 phút thì tạm khóa (chưa có) |
| Database | `users`, `audit_logs`, `email_tokens` (mới) |
| API | `POST /api/register`, `/api/login`, `/api/logout` |
| Quyền | Công khai |
| Nghiệm thu | Gửi `role=admin` khi đăng ký vẫn thành `viewer`. Liên kết đặt lại mật khẩu dùng một lần, hết hạn sau 30 phút |
| Kiểm thử | Đã có cho đăng ký, đăng nhập, phân quyền. Cần thêm khóa tạm và token hết hạn |
| Ưu tiên | P0 cho băm mật khẩu và khóa tạm, P1 cho email |

### U2. Tổng quan

| Mục | Nội dung |
|---|---|
| Trạng thái | Có |
| Mục tiêu nghiệp vụ | Thấy ngay việc cần chú ý |
| User story | Là người dùng, tôi muốn biết gần đây có file nào nguy hiểm |
| Tác nhân | Người dùng |
| Quy tắc | Chỉ tính dữ liệu của tài khoản đang đăng nhập, kể cả khi là quản trị viên |
| Điều kiện trước | Đã đăng nhập |
| Luồng chính | Mở trang → 4 số tổng, 5 lượt gần nhất, 2 biểu đồ |
| Luồng khác | Chưa có dữ liệu thì mời phân tích file đầu tiên |
| Ngoại lệ | API lỗi thì hiện lý do, không hiện số 0 |
| Database | `analysis_logs`, `quarantine_files` |
| API | `GET /api/analysis/logs?scope=mine`, `/api/quarantine/statistics?scope=mine` |
| Quyền | Chủ dữ liệu |
| Nghiệm thu | Số tổng khớp với trang Lịch sử |
| Kiểm thử | `test_mine_scope_for_staff` |
| Ưu tiên | P1. Hạn mức còn lại thêm cùng U8 |

### U3. Phân tích file

| Mục | Nội dung |
|---|---|
| Trạng thái | Có, bộ phát hiện còn hạn chế |
| Mục tiêu nghiệp vụ | Giá trị cốt lõi của sản phẩm |
| User story | Là người dùng, tôi muốn biết file này có nguy hiểm không và vì sao |
| Tác nhân | Người dùng |
| Quy tắc | Không bao giờ chạy file. Không gửi file ra ngoài. Tối đa 10 MB |
| Điều kiện trước | Đã đăng nhập, còn hạn mức |
| Luồng chính | Chọn file → phân tích → xem điểm, bằng chứng, chỉ dấu, thông tin file |
| Luồng khác | Kéo thả. Điểm từ 70 thì tự động cách ly |
| Ngoại lệ | File rỗng, quá lớn, engine lỗi: nêu lý do, không trừ hạn mức |
| Database | `analysis_logs`, về sau `analyses`, `engine_results` |
| API | `POST /api/create-order`, về sau `POST /api/v1/analyses` |
| Quyền | Người dùng đã đăng nhập |
| Nghiệm thu | EICAR được nhận diện (**hiện chưa đạt**). Engine lỗi không ra kết quả "sạch" |
| Kiểm thử | Audit hook chứng minh không chạy file: đã có. EICAR: thêm cùng ClamAV |
| Ưu tiên | P1 |

### U4. Xem lại kết quả

| Mục | Nội dung |
|---|---|
| Trạng thái | Có |
| Mục tiêu nghiệp vụ | Kết quả dùng lại được sau khi rời trang |
| User story | Là người dùng, tôi muốn mở lại kết quả tuần trước |
| Tác nhân | Chủ phân tích, chuyên viên |
| Quy tắc | Hiện đúng kết quả đã lưu, không tính lại điểm |
| Điều kiện trước | Phân tích tồn tại |
| Luồng chính | Lịch sử → bấm tên file → xem chi tiết → tải PDF hoặc cách ly |
| Luồng khác | Bản ghi cũ thiếu chi tiết thì nói rõ |
| Ngoại lệ | Không có quyền thì trả 404 để không lộ mã tồn tại |
| Database | `analysis_logs` |
| API | `GET /api/analysis/logs/<mã>` |
| Quyền | Chủ dữ liệu, `analyst`, `admin` |
| Nghiệm thu | Nút cách ly chỉ hiện khi file còn trên máy chủ |
| Kiểm thử | `test_one_analysis_is_private` |
| Ưu tiên | Chia tab: P2, khi đã có engine thật |

### U5. Lịch sử

| Mục | Nội dung |
|---|---|
| Trạng thái | Có, thiếu so sánh và xóa |
| Mục tiêu nghiệp vụ | Tìm lại kết quả cũ |
| User story | Là người dùng, tôi muốn lọc các file nguy hiểm trong 30 ngày |
| Tác nhân | Người dùng |
| Quy tắc | Chuyên viên phải chủ động chọn "Của mọi người" |
| Điều kiện trước | Đã đăng nhập |
| Luồng chính | Tìm theo tên hoặc SHA-256, lọc đánh giá, thời gian, chuyển trang |
| Luồng khác | Không khớp thì nói rõ là do bộ lọc |
| Ngoại lệ | Tải lỗi thì hiện lý do |
| Database | `analysis_logs` |
| API | `GET /api/analysis/logs` |
| Quyền | Chủ dữ liệu, `analyst`, `admin` |
| Nghiệm thu | Lọc và tìm cho đúng số lượt |
| Kiểm thử | Trình duyệt. Khi trên 1.000 lượt phải lọc ở máy chủ |
| Ưu tiên | P1 cho xóa, P2 cho so sánh |

### U6. File cách ly

| Mục | Nội dung |
|---|---|
| Trạng thái | Có |
| Mục tiêu nghiệp vụ | Giữ file nguy hiểm ở nơi không mở nhầm được |
| User story | Là người dùng, tôi muốn biết file nào của tôi đang bị giữ |
| Tác nhân | Người dùng, chuyên viên |
| Quy tắc | Nén 7z có mật khẩu. Người xem không khôi phục được |
| Điều kiện trước | File thuộc phân tích của mình |
| Luồng chính | Xem danh sách → lọc trạng thái |
| Luồng khác | Chuyên viên khôi phục, quản trị viên xóa vĩnh viễn, đều phải xác nhận |
| Ngoại lệ | File tạm đã hết hạn 24 giờ thì yêu cầu phân tích lại |
| Database | `quarantine_files` |
| API | `GET /api/quarantine/list`, `/statistics`, `POST /auto`, `/restore/<mã>` |
| Quyền | Theo [ma trận](ROLE_PERMISSION_MATRIX.md) |
| Nghiệm thu | Người xem không thấy file của người khác, không thấy đường dẫn máy chủ |
| Kiểm thử | `test_quarantine_belongs_to_owner` |
| Ưu tiên | P0 cho việc bỏ tham số đường dẫn (S3, S4) |

### U7. Báo cáo PDF

| Mục | Nội dung |
|---|---|
| Trạng thái | Có, còn lỗi nội dung |
| Mục tiêu nghiệp vụ | Chia sẻ kết quả ra ngoài hệ thống |
| User story | Là sinh viên, tôi muốn nộp báo cáo phân tích |
| Tác nhân | Người dùng |
| Quy tắc | Kết luận trong PDF phải giống giao diện |
| Điều kiện trước | Có phân tích |
| Luồng chính | Danh sách → tìm → tải |
| Luồng khác | Tải từ trang chi tiết |
| Ngoại lệ | File không còn thì báo, cho tạo lại (chưa có) |
| Database | `audit_logs`, về sau `reports` |
| API | `GET /api/list-reports`, `/api/download-pdf/<tên>` |
| Quyền | Người tạo báo cáo |
| Nghiệm thu | Đúng dấu tiếng Việt, không ghi "CLEAN" cho file 40 điểm (**hiện chưa đạt**) |
| Kiểm thử | Đọc chữ trong PDF và so với giao diện |
| Ưu tiên | P1 (F1, F2, F3) |

### U8. Hạn mức

| Mục | Nội dung |
|---|---|
| Trạng thái | Chưa |
| Mục tiêu nghiệp vụ | Kiểm soát chi phí và là cơ sở để bán gói |
| User story | Là người dùng, tôi muốn biết hôm nay còn bao nhiêu lượt |
| Tác nhân | Người dùng |
| Quy tắc | Giữ chỗ trước, trừ khi hoàn tất, trả lại khi hệ thống lỗi |
| Điều kiện trước | Có gói (mặc định Free) |
| Luồng chính | Tải file → giữ lượt → phân tích → trừ lượt |
| Luồng khác | Nhiều yêu cầu cùng lúc không được vượt mức |
| Ngoại lệ | Hết lượt thì trả 429 và giờ dùng lại |
| Database | `plans`, `usage_counters`, `usage_reservations` |
| API | `GET /api/v1/usage` |
| Quyền | Chủ tài khoản |
| Nghiệm thu | 20 yêu cầu song song với hạn mức 5: đúng 5 yêu cầu thành công |
| Kiểm thử | Kiểm thử song song trên PostgreSQL |
| Ưu tiên | P1 |

### U9. Tài khoản

| Mục | Nội dung |
|---|---|
| Trạng thái | Có email và đổi mật khẩu |
| Mục tiêu nghiệp vụ | Người dùng tự quản lý thông tin |
| User story | Là người dùng, tôi muốn đổi mật khẩu mà không cần hỏi quản trị viên |
| Tác nhân | Người dùng |
| Quy tắc | Đổi mật khẩu cần mật khẩu hiện tại |
| Điều kiện trước | Đã đăng nhập |
| Luồng chính | Nhập mật khẩu cũ và mới → lưu → ghi nhật ký |
| Luồng khác | Đổi email phải xác nhận qua email mới (chưa có) |
| Ngoại lệ | Sai mật khẩu cũ thì từ chối |
| Database | `users`, `audit_logs` |
| API | `POST /api/account/password`, `/api/user/update-email` |
| Quyền | Chủ tài khoản |
| Nghiệm thu | Đổi mật khẩu xong, các phiên khác bị đăng xuất (**chưa có**) |
| Kiểm thử | `test_change_password` |
| Ưu tiên | P1 cho hủy phiên khác, P1 cho xóa tài khoản và xuất dữ liệu |

### U10. Yêu cầu hỗ trợ

| Mục | Nội dung |
|---|---|
| Trạng thái | Chưa |
| Mục tiêu nghiệp vụ | Nhận phản hồi và báo cáo nhận diện sai |
| User story | Là người dùng, tôi muốn báo file bị đánh giá sai |
| Tác nhân | Người dùng, nhân viên hỗ trợ |
| Quy tắc | Không đính kèm file nghi nhiễm vào ticket, chỉ gắn mã phân tích |
| Điều kiện trước | Đã đăng nhập |
| Luồng chính | Chọn loại → mô tả → gửi → theo dõi trả lời |
| Luồng khác | Gửi trực tiếp từ trang kết quả, tự gắn mã phân tích |
| Ngoại lệ | Quá 10 ticket mỗi ngày thì từ chối |
| Database | `tickets`, `ticket_messages` |
| API | `POST /api/v1/tickets`, `GET /api/v1/tickets/<mã>` |
| Quyền | Chủ ticket, nhân viên được giao |
| Nghiệm thu | Người khác mở mã ticket nhận 404 |
| Kiểm thử | Phân quyền, giới hạn tần suất, XSS trong nội dung |
| Ưu tiên | P1 |

## 3. Chức năng về sau

| Chức năng | Phiên bản | Phụ thuộc | Lưu ý quyết định |
|---|---|---|---|
| Chọn mục đích sử dụng khi đăng ký | V1.5 | U1 | Một câu hỏi, được bỏ qua |
| Email Analyzer | V1.5 | Engine | Phân tích file `.eml`: header, liên kết, file đính kèm. Không đọc hộp thư |
| URL, domain, IP | V1.5 | Nguồn dữ liệu có giấy phép | Máy chủ không tự mở URL, tránh bị lợi dụng để truy cập mạng nội bộ (SSRF) |
| QR Scanner | V1.5 | URL | Giải mã ngay trên trình duyệt, chỉ gửi URL |
| Gói, thanh toán | V2.0 | U8 | Xem [thanh toán](SUBSCRIPTION_BILLING.md) |
| Workspace | V2.0 | Mô hình quyền mới | Thêm `workspace_id` vào mọi truy vấn |
| API key | V2.0 | U8 | Chỉ lưu băm của khóa, hiện khóa đúng một lần |
| Hồ sơ điều tra, theo dõi, quét lại | V2.0 | Workspace | |
| Chia sẻ báo cáo bằng liên kết | V2.0 | U7 | Có hạn, thu hồi được, không cho máy tìm kiếm đọc |
| Trợ lý AI | V3.0 | Kết quả có cấu trúc | Chỉ gửi bằng chứng đã rút gọn, xin đồng ý trước. Nội dung file là dữ liệu không tin cậy, có thể chứa câu lệnh lừa mô hình |
| Học tập, lab, chứng nhận | V3.0 | Nội dung | Cần người biên soạn, không chỉ lập trình |
