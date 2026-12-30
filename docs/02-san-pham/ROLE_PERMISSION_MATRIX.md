# Ma trận vai trò và quyền

## 1. Hiện trạng

| Vai trò trong database | Cổng người dùng | Cổng quản trị |
|---|---|---|
| `viewer` (mặc định khi tự đăng ký) | Dữ liệu của mình | Không |
| `analyst` | Dữ liệu của mình, chuyển được sang xem của mọi người, khôi phục file | Không |
| `admin` | Dữ liệu của mình | Toàn bộ |

Quyền được kiểm tra ở máy chủ, có kiểm thử trong `tests/test_portals.py` và `tests/test_core.py`.

**Hạn chế:** một cột `role` đang gánh cả khách hàng lẫn nhân viên. `admin` đọc được mọi kết quả phân tích, trái với nguyên tắc "quyền quản trị không mặc định cho đọc dữ liệu khách hàng".

## 2. Mô hình đích

Tách hai loại danh tính:

- **Khách hàng:** quyền đến từ gói dịch vụ và vai trò trong workspace (Chủ sở hữu, Quản lý, Thành viên, Chỉ xem).
- **Nhân viên:** quyền đến từ vai trò nội bộ, đăng nhập ở cổng quản trị, bắt buộc MFA.

Mã kiểm tra **quyền**, không kiểm tra tên vai trò. Ví dụ `customers.update`. Thêm vai trò mới chỉ cần đổi dữ liệu.

```mermaid
flowchart LR
    U["Nhân viên"] --> R["Vai trò"]
    R --> P["Quyền: đối tượng và hành động"]
    P --> C{"Có quyền?"}
    C -- "Không" --> D["403, ghi nhật ký"]
    C -- "Có" --> S{"Dữ liệu riêng tư?"}
    S -- "Không" --> OK["Cho phép"]
    S -- "Có" --> L["Bắt buộc nhập lý do, có thời hạn, ghi nhật ký"]
    L --> OK
```

## 3. Ma trận nhân viên

Ký hiệu: **X** xem, **T** tạo, **S** sửa, **Xo** xóa, **D** duyệt, **Xu** xuất, **QL** toàn quyền. Ô trống là không có quyền.

| Đối tượng | Super Admin | Business | Security Admin | Analyst | Support | Finance | Content | Education | DevOps | Auditor |
|---|---|---|---|---|---|---|---|---|---|---|
| Khách hàng | QL | X S Xu | X | | X | X | | | | X |
| Khóa tài khoản | QL | | S | | | | | | | X |
| Nhân viên, vai trò | QL | | | | | | | | | X |
| Gói, giá, hạn mức | D | X T S | | | X | X | | | | X |
| Giao dịch, hóa đơn | X | X | | | | X T Xu | | | | X |
| Hoàn tiền | D | | | | T | T D | | | | X |
| Job phân tích (metadata) | X | X | X | X | X | | | | X S | X |
| Nội dung phân tích của khách | Theo lý do | | Theo lý do | Theo lý do | | | | | | |
| Engine, chữ ký, luật YARA | D | | X S D | X T | | | | | X S | X |
| Báo cáo nhận diện sai | X | | D | X S | T | | | | | X |
| Mô hình học máy | D | | D | X T | | | | | X | X |
| Ticket hỗ trợ | X | X | | X | X T S | | | | | X |
| Nội dung website | X | X | | | | | QL | | | X |
| Khóa học, lớp học | X | X | | | | | | QL | | X |
| Hạ tầng, sao lưu | X | | X | | | | | | QL | X |
| Nhật ký kiểm toán | X | | X | | | | | | | X Xu |

## 4. Quy tắc

1. Người tạo yêu cầu hoàn tiền không được tự duyệt yêu cầu đó.
2. Không ai tự đổi vai trò hoặc tự khóa mình (đã có với `admin`).
3. Luôn còn ít nhất một Super Admin hoạt động.
4. Xem nội dung riêng tư cần lý do, hết hạn sau 1 giờ và khách hàng có thể được thông báo.
5. Nhật ký chỉ được thêm, không sửa hay xóa qua giao diện.
6. Thu hồi quyền có hiệu lực ở yêu cầu kế tiếp (đã có qua `refresh_session_user`).

## 5. Lộ trình áp dụng

| Phiên bản | Vai trò |
|---|---|
| V1.0 | Giữ 3 vai trò hiện có, chuyển kiểm tra sang tên quyền |
| V1.5 | Thêm Support và Security Admin |
| V2.0 | Thêm Finance, Business, Auditor |
| Khi tuyển người | Các vai trò còn lại |

Không nên tạo 10 vai trò khi mới có một người vận hành: mỗi vai trò thêm vào là thêm một bộ kiểm thử phân quyền.
