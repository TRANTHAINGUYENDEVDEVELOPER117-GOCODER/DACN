# Gói dịch vụ và thanh toán

**Trạng thái: chưa có.** PayPal sandbox trong mã hiện tại chạy ở mọi lượt phân tích và không thu tiền. Phần đó cần được gỡ (T11), không phải nâng cấp.

## 1. Nguyên tắc

1. Chỉ webhook đã kiểm chữ ký mới kích hoạt gói. Trang "thanh toán thành công" không có quyền kích hoạt.
2. Giá và quyền lợi được chốt vào đơn hàng lúc tạo.
3. Mỗi sự kiện thanh toán chỉ xử lý một lần.
4. Tiền lưu bằng số nguyên theo đơn vị nhỏ nhất, kèm mã tiền tệ.
5. Lỗi thanh toán không ảnh hưởng tới phân tích.
6. BankSecure không nhận và không lưu số thẻ.

## 2. Dữ liệu

```mermaid
erDiagram
    plans ||--|{ plan_versions : "có"
    plan_versions ||--o{ orders : "được chốt vào"
    plan_versions ||--o{ subscriptions : "áp dụng"
    users ||--o{ orders : "đặt"
    users ||--o{ subscriptions : "có"
    orders ||--o{ payments : "được trả bởi"
    payments ||--o{ refunds : "hoàn"
    subscriptions ||--o{ usage_counters : "đếm"
    usage_counters ||--o{ usage_reservations : "giữ chỗ"

    plan_versions {
        int id PK
        int plan_id FK
        int price
        string currency
        string period
        json limits
        datetime published_at
    }
    orders {
        uuid id PK
        int user_id FK
        int plan_version_id FK
        int amount
        string status
        datetime expires_at
    }
    payments {
        int id PK
        uuid order_id FK
        string provider
        string provider_ref UK
        int amount
        string status
    }
    subscriptions {
        int id PK
        int user_id FK
        int plan_version_id FK
        string status
        datetime period_end
        bool cancel_at_period_end
    }
    usage_counters {
        int id PK
        int subscription_id FK
        date day
        int used
        int reserved
    }
    refunds {
        int id PK
        int payment_id FK
        int amount
        int requested_by FK
        int approved_by FK
    }
```

Thêm bảng `payment_events` với UNIQUE(`provider`, `event_id`) để chống xử lý trùng.

## 3. Trạng thái thuê bao

```mermaid
stateDiagram-v2
    [*] --> active: Thanh toán được xác minh
    active --> active: Gia hạn
    active --> past_due: Đến hạn chưa trả
    past_due --> active: Trả trong 7 ngày
    past_due --> expired: Quá 7 ngày
    active --> expired: Đã hủy gia hạn và hết kỳ
    expired --> active: Mua lại
```

Khi hết hạn, tài khoản về gói Free. Lịch sử không bị xóa, chỉ không tạo thêm vượt mức Free.

| Thay đổi | Áp dụng |
|---|---|
| Nâng gói | Ngay, trừ phần còn lại của kỳ cũ |
| Hạ gói | Từ kỳ sau |
| Hủy | Dùng đến hết kỳ đã trả |
| Quản trị viên đổi giá | Khách hiện tại giữ giá đến hết kỳ, được báo trước khi gia hạn |

## 4. Hạn mức

```sql
UPDATE usage_counters SET reserved = reserved + 1
WHERE id = :id AND used + reserved < :limit;
```

Không có dòng nào được cập nhật nghĩa là đã hết lượt. Một câu lệnh có điều kiện nên không cần khóa riêng. Phân tích xong thì chuyển từ `reserved` sang `used`, lỗi hệ thống thì giảm `reserved`.

## 5. Cổng thanh toán

| Cổng | Nhận định | Thứ tự |
|---|---|---|
| Chuyển khoản, VietQR | Không cần tích hợp phức tạp, xác nhận thủ công | 1, đủ cho 20 đơn đầu |
| VNPay hoặc MoMo | Quen thuộc với khách Việt Nam. MoMo yêu cầu [doanh nghiệp hoặc hộ kinh doanh](https://www.momo.vn/tin-tuc/thong-cao-bao-chi/momo-cap-nhat-moi-nhat-ve-giai-phap-nhan-tien-8587). Điều kiện và kỹ thuật của VNPay phải hỏi trực tiếp | 2, chọn **một** |
| PayPal | Có mã cũ nhưng phải viết lại | Khi có khách nước ngoài |
| Stripe | Có [nguồn thứ ba](https://dodopayments.com/blogs/merchant-of-record-vietnam) nói chưa hỗ trợ doanh nghiệp đăng ký tại Việt Nam. **Chưa xác minh được với Stripe** | Không lên kế hoạch lúc này |

Mỗi cổng cài cùng một giao diện: `create_payment`, `verify_webhook`, `fetch_status`, `refund`.

## 6. Hóa đơn

"Biên nhận" do hệ thống tạo không phải hóa đơn điện tử hợp lệ. Hóa đơn cần nhà cung cấp được cơ quan thuế chấp nhận. Hỏi kế toán trước khi mở bán.

## 7. Kiểm thử bắt buộc

| Trường hợp | Kỳ vọng |
|---|---|
| Webhook sai chữ ký | 400, không đổi dữ liệu, có cảnh báo |
| Cùng webhook gửi 5 lần song song | Kích hoạt đúng một lần |
| Trả thiếu 1 đồng | Không kích hoạt, vào danh sách đối soát |
| Webhook đến trước khi khách quay lại | Trang hiện "đã kích hoạt" |
| Hoàn tiền hai lần | Lần hai bị từ chối |
| Người tạo tự duyệt hoàn tiền | 403 |
| 20 yêu cầu song song, còn 5 lượt | Đúng 5 yêu cầu thành công |

## 8. Điều kiện bắt đầu

Có tư cách kinh doanh, chính sách hoàn tiền, và ít nhất một khách đồng ý trả tiền. Nếu chưa đủ, việc xây thanh toán là quá sớm.
