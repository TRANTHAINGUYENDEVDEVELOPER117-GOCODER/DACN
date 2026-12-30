# Kế hoạch triển khai

> Hướng dẫn cài đặt thật nằm ở [DEPLOYMENT.md](../../DEPLOYMENT.md). Tài liệu này giữ các điều kiện trước khi mở ra Internet và lộ trình.

## 1. Điều kiện trước khi mở ra Internet

- [ ] Xử lý hết S1 đến S15 trong [bản đánh giá](../01-kinh-doanh/PROJECT_AUDIT.md#4-vấn-đề-bảo-mật).
- [ ] Khóa PayPal cũ đã bị thu hồi.
- [x] Phân tích chạy ở worker cách ly, không có Internet (đã thử trên staging).
- [ ] Không còn dữ liệu giả lập trong production.
- [x] Đã diễn tập khôi phục từ bản sao lưu (trên staging, chưa làm trên VPS).
- [ ] Nhà cung cấp máy chủ cho phép lưu mẫu mã độc phục vụ nghiên cứu. **Hỏi bằng văn bản trước khi thuê**, vì nhiều nơi khóa máy khi phát hiện mã độc.
- [ ] Có trang điều khoản sử dụng, quyền riêng tư, và địa chỉ báo cáo lạm dụng.

## 2. Môi trường

| | Phát triển | Thử nghiệm | Production |
|---|---|---|---|
| Chạy bằng | `python server.py` hoặc Compose | Compose | Compose |
| Database | SQLite | PostgreSQL | PostgreSQL |
| Debug | Bật | Tắt | Tắt |
| Dữ liệu | Tự tạo | Tự tạo | Thật |
| Truy cập | localhost | Giới hạn IP | Công khai |

## 3. Dịch vụ

| Dịch vụ | Mạng | Ước lượng RAM | Ghi chú |
|---|---|---|---|
| `nginx` | Công khai, web | Nhỏ | HTTPS, giới hạn kích thước và tần suất |
| `web` | Web, dữ liệu | Vừa | Gunicorn |
| `worker` | Cách ly, dữ liệu | Theo số job song song | Bắt đầu với 1 worker |
| `clamd` | Cách ly | [Từ 3 GiB](https://docs.clamav.net/manual/Installing/Docker.html) | Khoản tốn RAM nhất |
| `freshclam` | Ra Internet có giới hạn | Nhỏ | Chia sẻ ổ dữ liệu chữ ký với `clamd` |
| `postgres`, `redis` | Dữ liệu | Vừa | Không mở cổng ra ngoài |

Tổng thể nên bắt đầu với máy 8 GB RAM, đo rồi mới điều chỉnh. Kho mẫu ban đầu là một volume riêng. MinIO chỉ cần khi có nhiều máy.

Khung `docker-compose.yml` dự kiến:

```yaml
services:
  worker:
    build: .
    command: python -m banksecure.worker
    user: "10001"
    read_only: true
    tmpfs: ["/tmp:size=256m,noexec"]
    cap_drop: [ALL]
    security_opt: ["no-new-privileges:true"]
    mem_limit: 1g
    pids_limit: 128
    networks: [isolated, data]
    volumes: ["samples:/samples:ro"]
networks:
  isolated: {internal: true}
  data: {internal: true}
volumes:
  samples: {}
```

## 4. Cấu hình

| Biến | Bắt buộc | Ghi chú |
|---|---|---|
| `SECRET_KEY` | Có | Thiếu thì không khởi động |
| `DATABASE_URL`, `REDIS_URL` | Có | |
| `CLAMD_HOST` | Có | |
| `VT_API_KEY`, `ABUSECH_AUTH_KEY` | Không | Trống thì engine trả `skipped` |
| `SMTP_*` | Không | Trống thì ẩn tính năng email |

## 5. CI/CD

1. Kiểm tra cú pháp Python và JavaScript.
2. Chạy kiểm thử trên SQLite và PostgreSQL.
3. Quét bí mật, quét thư viện có lỗ hổng.
4. Dựng image, chạy Compose, gửi EICAR qua API và kiểm tra kết quả.
5. Triển khai lên môi trường thử nghiệm.
6. Người phụ trách bấm duyệt để lên production.

`requests`, `Werkzeug` trong `requirements.txt` đang ghim phiên bản cũ. Bước 3 sẽ cho biết phiên bản nào cần nâng.

## 6. Giám sát

| Theo dõi | Cảnh báo khi |
|---|---|
| Tuổi dữ liệu ClamAV | Trên 3 ngày |
| Job chờ lâu nhất | Trên 5 phút |
| Tỷ lệ `partial` và `failed` | Trên 5% trong 1 giờ |
| Lỗi 5xx | Trên 1% trong 10 phút |
| Dung lượng đĩa | Trên 80% |
| Đăng nhập sai | Tăng đột biến |

Các ngưỡng này là điểm khởi đầu, chỉnh lại sau tháng đầu vận hành.

## 7. Sao lưu và quay lui

- Database: sao lưu hằng ngày, mã hóa, lưu ở nơi khác, giữ 14 bản.
- **Không** sao lưu kho mẫu. Mẫu có thời hạn ngắn và nguy hiểm.
- Diễn tập khôi phục mỗi quý, ghi lại thời gian thực tế.
- Mỗi image gắn mã commit. Quay lui bằng cách chạy lại image trước.
- Migration phải tương thích với phiên bản ngay trước: thêm cột trước, xóa cột ở bản sau.
