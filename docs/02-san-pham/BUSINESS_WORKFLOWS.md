# Quy trình nghiệp vụ

## 1. Vòng đời khách hàng

```mermaid
stateDiagram-v2
    [*] --> visitor
    visitor --> registered: Đăng ký
    registered --> verified: Xác thực email
    verified --> activated: Phân tích đầu tiên
    activated --> paying: Mua gói
    paying --> paying: Gia hạn
    paying --> activated: Hết hạn hoặc hủy
    activated --> dormant: 60 ngày không dùng
    dormant --> activated: Quay lại
    activated --> deleted: Yêu cầu xóa
    paying --> deleted: Yêu cầu xóa
```

"Kích hoạt" được tính từ **lần phân tích đầu tiên hoàn tất**, không phải từ lúc đăng ký. Hiện có: đăng ký và phân tích. Chưa có: xác thực email, gói trả phí.

## 2. Thanh toán

```mermaid
sequenceDiagram
    participant K as Khách hàng
    participant W as BankSecure
    participant P as Cổng thanh toán
    K->>W: Chọn gói
    W->>W: Tạo đơn, chốt giá và phiên bản gói
    W-->>K: Chuyển sang trang thanh toán
    K->>P: Trả tiền
    P->>W: Webhook có chữ ký
    W->>W: Kiểm chữ ký, số tiền, mã đơn, chống trùng
    W->>W: Kích hoạt gói trong cùng giao dịch database
    W-->>P: Đã nhận
    P-->>K: Quay lại BankSecure
    K->>W: Xem trạng thái đơn
```

| Tình huống | Xử lý |
|---|---|
| Khách quay lại trước khi webhook tới | Hiện "đang xác nhận", không kích hoạt theo địa chỉ quay lại |
| Webhook gửi hai lần | Mã sự kiện là duy nhất, lần hai trả "đã nhận" và không làm gì |
| Số tiền không khớp | Không kích hoạt, đưa vào danh sách đối soát |
| Webhook không tới | Tác vụ đối soát hỏi lại cổng thanh toán các đơn chờ quá 15 phút |

## 3. Phân tích

```mermaid
flowchart TD
    A["Tải file"] --> B{"Đăng nhập, quyền, kích thước"}
    B -- "Không đạt" --> X["Từ chối, nêu lý do"]
    B -- "Đạt" --> C["Giữ chỗ 1 lượt hạn mức"]
    C -- "Hết lượt" --> X
    C --> D["Lưu vào kho riêng, tạo job"]
    D --> E["Worker chạy các engine"]
    E --> F{"Kết quả"}
    F -- "Hoàn tất hoặc một phần" --> G["Trừ lượt đã giữ"]
    F -- "Lỗi hệ thống" --> H["Trả lại lượt"]
    G --> I["Báo cáo, thông báo"]
    I --> J["Xóa mẫu theo thời hạn"]
```

Giữ chỗ là một câu lệnh cập nhật có điều kiện, nên 10 yêu cầu cùng lúc cũng không vượt hạn mức. Lượt giữ quá 30 phút tự được trả lại.

## 4. Hỗ trợ khách hàng

`Mới → Đã giao → Đang xử lý → Chờ khách → Đã giải quyết → Đóng`

- Khách trả lời khi ticket "Đã giải quyết" thì ticket mở lại. Sau 7 ngày không phản hồi thì đóng.
- Đồng hồ SLA dừng khi ở trạng thái "Chờ khách".
- Ticket kèm mã phân tích thì nhân viên chỉ thấy metadata. Muốn xem nội dung phải theo quy trình truy cập có lý do.

## 5. Nhận diện sai

```mermaid
flowchart LR
    A["Khách báo sai"] --> B["Phân loại"]
    B --> C["Chuyên viên kiểm bằng chứng"]
    C --> D{"Sai thật?"}
    D -- "Không" --> E["Giải thích cho khách"]
    D -- "Có" --> F["Sửa luật hoặc thêm danh sách tin cậy"]
    F --> G["Chạy lại tập file sạch và tập kiểm thử"]
    G -- "Đạt" --> H["Người thứ hai duyệt, phát hành"]
    G -- "Không đạt" --> F
    H --> E
```

## 6. Sự cố

`Phát hiện → Ghi nhận → Đánh giá → Giao việc → Khoanh vùng → Khôi phục → Rút kinh nghiệm → Đóng`

| Mức | Ví dụ | Hành động đầu tiên |
|---|---|---|
| 1 | Lộ dữ liệu, mất database | Khoanh vùng ngay, bật chế độ bảo trì, giữ nguyên nhật ký |
| 2 | Không phân tích được file nào | Kiểm tra hàng đợi và worker |
| 3 | Một engine lỗi, kết quả "một phần" | Khởi động lại engine, thông báo trên trang trạng thái |

Sự cố liên quan dữ liệu cá nhân có nghĩa vụ thông báo theo luật. Thời hạn cụ thể cần đối chiếu với văn bản luật, xem [mô hình kinh doanh](../01-kinh-doanh/STARTUP_BUSINESS_MODEL.md#6-pháp-lý).

## 7. Xóa tài khoản theo yêu cầu

Nhập lại mật khẩu → tài khoản bị khóa ngay → chờ 7 ngày để đổi ý → xóa mẫu, kết quả, báo cáo → ẩn danh nhật ký → gửi xác nhận. Chứng từ thanh toán được giữ theo thời hạn kế toán.
