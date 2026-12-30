# Yêu cầu cổng quản trị

## 1. Bố cục đã triển khai

| Nhóm | Trang | Địa chỉ | Trạng thái |
|---|---|---|---|
| | Đăng nhập riêng | `/admin/login` | Có |
| | Tổng quan | `/admin` | Có |
| Khách hàng | Người dùng | `/admin/users` | Có |
| Vận hành | Lượt phân tích, chi tiết | `/admin/analyses`, `/admin/analyses/<mã>` | Có |
| | File cách ly | `/admin/quarantine` | Có |
| Hệ thống | Nhật ký | `/admin/audit` | Có |
| | Tình trạng | `/admin/system` | Có |

Người không phải quản trị viên bị đưa về cổng người dùng. API quản trị trả 403.

**Chưa có số liệu doanh thu** vì chưa có gói trả phí. Trang Tổng quan cố ý không hiện MRR hay tỷ lệ chuyển đổi bằng số giả.

## 2. Chức năng V1.0

### A1. Đăng nhập quản trị

| Mục | Nội dung |
|---|---|
| Trạng thái | Một phần: có trang riêng, chưa có phiên riêng và MFA |
| Mục tiêu nghiệp vụ | Giảm rủi ro chiếm tài khoản quyền cao |
| User story | Là quản trị viên, tôi muốn vào khu vực riêng, tách khỏi khách hàng |
| Tác nhân | Nhân viên |
| Quy tắc | Tài khoản không có quyền bị từ chối, không tạo phiên. MFA bắt buộc trước khi công khai |
| Điều kiện trước | Có vai trò nội bộ |
| Luồng chính | Nhập tài khoản → kiểm tra vai trò → vào Tổng quan |
| Luồng khác | Đã đăng nhập ở cổng người dùng với vai trò `admin` thì vào thẳng (sẽ bỏ khi tách phiên) |
| Ngoại lệ | Thử vào bằng tài khoản khách được ghi nhật ký là thất bại |
| Database | `users`, `audit_logs`, `mfa_secrets` (mới) |
| API | `POST /api/login` với `portal=admin` |
| Quyền | Công khai, nhưng chỉ vai trò `admin` vào được |
| Nghiệm thu | `viewer` và `analyst` nhận 403 |
| Kiểm thử | `test_admin_login_rejects_other_roles`, `test_admin_pages` |
| Ưu tiên | P1 cho MFA, phiên riêng 30 phút, nhập lại mật khẩu khi thao tác nhạy cảm |

### A2. Tổng quan điều hành

| Mục | Nội dung |
|---|---|
| Trạng thái | Có, chưa có tài chính |
| Mục tiêu nghiệp vụ | Người điều hành biết tình hình trong một phút |
| User story | Là người sáng lập, tôi muốn biết tháng này có thêm bao nhiêu người dùng |
| Tác nhân | Quản trị viên |
| Quy tắc | Mỗi số có định nghĩa trong [mô hình kinh doanh](../01-kinh-doanh/STARTUP_BUSINESS_MODEL.md#4-chỉ-số) |
| Điều kiện trước | Đăng nhập quản trị |
| Luồng chính | Mở trang → 5 chỉ số so với kỳ trước, biểu đồ, hoạt động gần đây |
| Luồng khác | Chọn kỳ 7, 30, 90 ngày (chưa có) |
| Ngoại lệ | API lỗi thì hiện lý do |
| Database | `users`, `analysis_logs`, `audit_logs`, `quarantine_files` |
| API | `GET /api/admin/overview` |
| Quyền | `admin` |
| Nghiệm thu | Số khớp với câu truy vấn trực tiếp trên database |
| Kiểm thử | `test_admin_api`. Cần thêm kiểm thử giá trị theo kỳ |
| Ưu tiên | P2 cho bộ lọc kỳ, P1 cho chỉ số tài chính khi có gói |

### A3. Người dùng

| Mục | Nội dung |
|---|---|
| Trạng thái | Có, thiếu khóa tài khoản |
| Mục tiêu nghiệp vụ | Quản lý vòng đời tài khoản |
| User story | Là quản trị viên, tôi muốn đổi vai trò hoặc dừng một tài khoản |
| Tác nhân | Quản trị viên |
| Quy tắc | Không tự xóa, không tự đổi vai trò mình. Cấp quyền quản trị phải xác nhận. Mật khẩu cấp lại do hệ thống tạo ngẫu nhiên, chỉ hiện một lần, không ghi vào nhật ký |
| Điều kiện trước | Đăng nhập quản trị |
| Luồng chính | Tìm → đổi vai trò, thêm, cấp lại mật khẩu, xóa → có hiệu lực ngay |
| Luồng khác | Khóa thay cho xóa (chưa có) |
| Ngoại lệ | Tên hoặc email trùng thì báo lỗi |
| Database | `users`, `audit_logs` |
| API | `GET /api/users`, `POST /api/users/<mã>/role`, `POST /api/users/<mã>/password`, `POST /api/register`, `DELETE /delete_user/<mã>` |
| Quyền | `admin` |
| Nghiệm thu | Người bị xóa mất quyền ở yêu cầu kế tiếp, lịch sử vẫn còn |
| Kiểm thử | `test_role_change_and_delete_apply_immediately`, `test_history_survives_deleted_account`, `test_admin_resets_password`, `test_reset_unlocks_account` |
| Ưu tiên | P1 cho khóa tài khoản |

### A4. Lượt phân tích

| Mục | Nội dung |
|---|---|
| Trạng thái | Có |
| Mục tiêu nghiệp vụ | Theo dõi chất lượng dịch vụ |
| User story | Là quản trị viên, tôi muốn xem các lượt cho kết quả bất thường |
| Tác nhân | Quản trị viên, chuyên viên |
| Quy tắc | Danh sách chỉ nên hiện metadata. Mở chi tiết của khách cần lý do (**chưa có**) |
| Điều kiện trước | Đăng nhập quản trị |
| Luồng chính | Lọc → mở chi tiết |
| Luồng khác | Lượt của tài khoản đã xóa được ghi rõ |
| Ngoại lệ | Bản ghi cũ thiếu dữ liệu |
| Database | `analysis_logs` |
| API | `GET /api/analysis/logs` |
| Quyền | `admin` |
| Nghiệm thu | Đếm đủ cả lượt mồ côi (145/145) |
| Kiểm thử | `test_history_survives_deleted_account` |
| Ưu tiên | P1 cho truy cập có lý do, P1 cho trạng thái job khi có hàng đợi |

### A5. Engine và cập nhật chữ ký

| Mục | Nội dung |
|---|---|
| Trạng thái | Một phần: chỉ xem trạng thái cấu hình |
| Mục tiêu nghiệp vụ | Phát hiện lỗi trước khách hàng |
| User story | Là quản trị viên, tôi muốn biết dữ liệu ClamAV đã cũ mấy ngày |
| Tác nhân | Security Admin, DevOps |
| Quy tắc | Luật mới phải qua tập file sạch trước khi bật. Quay lui được |
| Điều kiện trước | Có ClamAV và YARA |
| Luồng chính | Xem phiên bản, tuổi dữ liệu, lỗi gần nhất → bấm cập nhật |
| Luồng khác | Tự cập nhật theo lịch |
| Ngoại lệ | Cập nhật lỗi thì giữ bản cũ và cảnh báo |
| Database | `engine_versions`, `yara_rules` |
| API | `GET /api/v1/admin/engines`, `POST /api/v1/admin/engines/clamav/update` |
| Quyền | `engines.view`, `engines.update` |
| Nghiệm thu | Cảnh báo khi dữ liệu quá 3 ngày |
| Kiểm thử | Tắt `clamd`: trạng thái đổi trong 1 phút |
| Ưu tiên | P1 |

### A6. Gói và hạn mức

| Mục | Nội dung |
|---|---|
| Trạng thái | Chưa |
| Mục tiêu nghiệp vụ | Đổi hạn mức mà không cần sửa mã |
| User story | Là quản trị viên, tôi muốn gói Free có 5 lượt mỗi ngày |
| Tác nhân | Business Manager |
| Quy tắc | Sửa gói tạo phiên bản mới. Khách đang dùng giữ quyền lợi cũ đến hết kỳ |
| Điều kiện trước | Có U8 |
| Luồng chính | Tạo bản nháp → xem trước → phát hành |
| Luồng khác | Tặng thêm lượt cho một khách, có lý do |
| Ngoại lệ | Hạ hạn mức dưới mức đã dùng: áp dụng từ kỳ sau |
| Database | `plans`, `plan_versions`, `quota_grants` |
| API | `/api/v1/admin/plans` |
| Quyền | `plans.update`, `plans.approve` |
| Nghiệm thu | Khách cũ không mất quyền lợi khi gói đổi |
| Kiểm thử | Đổi gói giữa kỳ |
| Ưu tiên | P1 cho một gói Free, P2 cho nhiều gói |

### A7. Nhật ký

| Mục | Nội dung |
|---|---|
| Trạng thái | Có |
| Mục tiêu nghiệp vụ | Truy vết ai đã làm gì |
| User story | Là quản trị viên, tôi muốn biết ai đã xóa file cách ly |
| Tác nhân | Quản trị viên, Auditor |
| Quy tắc | Không sửa, không xóa. Không ghi mật khẩu hay nội dung file |
| Điều kiện trước | Đăng nhập quản trị |
| Luồng chính | Lọc theo hành động, ngày → chuyển trang |
| Luồng khác | Lọc theo người dùng, xuất CSV (chưa có) |
| Ngoại lệ | Ghi nhật ký lỗi thì thao tác nhạy cảm bị hủy (chưa có) |
| Database | `audit_logs` |
| API | `GET /api/audit-logs` |
| Quyền | `admin`, `analyst` |
| Nghiệm thu | Mọi thao tác nhạy cảm trong [ma trận](ROLE_PERMISSION_MATRIX.md) đều có bản ghi |
| Kiểm thử | Thử từng thao tác và đếm bản ghi |
| Ưu tiên | P2 |

### A8. Tình trạng hệ thống

| Mục | Nội dung |
|---|---|
| Trạng thái | Có. Thêm trang Giám sát, cảnh báo qua email khi có SMTP |
| Mục tiêu nghiệp vụ | Biết thành phần nào chưa hoạt động |
| User story | Là quản trị viên, tôi muốn biết còn bao nhiêu dung lượng |
| Tác nhân | Quản trị viên, DevOps |
| Quy tắc | Ghi đúng "Chưa tích hợp", không ghi "Online" khi chưa có |
| Điều kiện trước | Đăng nhập quản trị |
| Luồng chính | Xem dịch vụ, dung lượng, ổ đĩa |
| Luồng khác | Không |
| Ngoại lệ | API lỗi thì hiện lý do |
| Database | Không |
| API | `GET /api/admin/system` |
| Quyền | `admin` |
| Nghiệm thu | Chưa có khóa VirusTotal thì hiện "Chưa cấu hình" |
| Kiểm thử | `test_admin_api` |
| Ưu tiên | CPU, RAM, hàng đợi, cảnh báo: đã có |

### A9. Xử lý yêu cầu hỗ trợ

| Mục | Nội dung |
|---|---|
| Trạng thái | Chưa |
| Mục tiêu nghiệp vụ | Trả lời khách đúng hạn |
| User story | Là nhân viên hỗ trợ, tôi muốn thấy ticket nào sắp quá hạn |
| Tác nhân | Support, Analyst |
| Quy tắc | Chỉ thấy metadata của phân tích đính kèm |
| Điều kiện trước | Có U10 |
| Luồng chính | Nhận → trả lời → giải quyết |
| Luồng khác | Chuyển cho chuyên viên khi là nhận diện sai |
| Ngoại lệ | Hai người cùng trả lời: báo có tin mới trước khi gửi |
| Database | `tickets`, `ticket_messages`, `ticket_events` |
| API | `/api/v1/admin/tickets` |
| Quyền | `tickets.view`, `tickets.update` |
| Nghiệm thu | Đồng hồ SLA dừng khi chờ khách |
| Kiểm thử | Tính SLA qua ngày nghỉ |
| Ưu tiên | P1 |

## 3. Chức năng về sau

| Chức năng | Phiên bản | Khi nào thật sự cần |
|---|---|---|
| Bảo trì, thông báo toàn hệ thống | V1.5 | Khi có người dùng ngoài |
| Quản lý nhân viên, vai trò chi tiết | V1.5 | Khi có người thứ hai |
| Báo cáo nhận diện sai | V1.5 | Cùng lúc với ticket |
| Doanh thu, giao dịch, hóa đơn, hoàn tiền | V2.0 | Khi có thanh toán |
| CRM, tổ chức, hợp đồng | V2.0 | Khi có khách tổ chức. Trước đó bảng tính là đủ |
| Chi phí mỗi lượt phân tích | V1.5 | Khi thuê máy chủ. Cần đo thời gian worker trước |
| Mã giảm giá, giới thiệu bạn bè | V2.0 | Sau khi có khách trả phí đầu tiên |
| CMS | V3.0 | Khi người viết không sửa được mã |
| Quản lý mô hình, lớp học, chứng nhận | V3.0 | Cùng lúc với tính năng tương ứng |
| Nhập khóa API qua giao diện | Không khuyến nghị | Dùng biến môi trường. Lưu khóa trong database làm tăng hậu quả khi lộ database |
