# Kiến trúc hệ thống

## 1. Quyết định chính

| Quyết định | Lựa chọn | Lý do | Khi nào xem lại |
|---|---|---|---|
| Framework web | Giữ **Flask**, chia blueprint | 214 kiểm thử và toàn bộ API đang chạy. Việc nặng nằm ở worker nên đổi sang FastAPI không giúp nhanh hơn | Khi cần nhiều kết nối thời gian thực |
| Giao diện | Giữ HTML, CSS, JavaScript hiện tại | Mới làm lại, chưa có bước build | Khi làm Learning Center hoặc hồ sơ điều tra (GĐ 6, 7) |
| Truy cập dữ liệu | Hiện dùng `dbapi.py` cho cả SQLite và PostgreSQL. Đích là SQLAlchemy và Alembic | Cần migration và chạy được cả SQLite lẫn PostgreSQL | |
| Hàng đợi | **Bảng `analysis_jobs` trong PostgreSQL**, thay cho RQ | Job và file không mất khi Valkey hỏng, chạy được cả trên Windows, không thêm nguồn dữ liệu thứ hai | Khi vượt khoảng vài chục job mỗi giây |
| Dữ liệu ngắn hạn | Valkey, không ghi ra đĩa | Bộ đếm dùng chung, nhịp worker, độ trễ. Mất cũng không ảnh hưởng dữ liệu | |
| Engine chữ ký | ClamAV chạy container riêng, gọi qua `clamd` | Cập nhật và khởi động lại độc lập, tách giấy phép | |
| Triển khai | Docker Compose trên một máy | Hợp ngân sách sinh viên | Khi một máy không đủ tải |

Kiến trúc production đang có: xem [DEPLOYMENT](../../DEPLOYMENT.md). Các mục dưới đây là thiết kế ban đầu, chỗ nào khác thì theo DEPLOYMENT.

## 2. Hiện tại

```mermaid
flowchart LR
    B[Trình duyệt] --> S[server.py]
    S --> P[PayPal sandbox]
    S --> R[Regex và IOC]
    S --> V[Bộ engine trong engines/]
    S --> E[Email]
    S --> F[PDF]
    S --> Q[Cách ly 7z]
    S --> D[(SQLite)]
```

Mọi bước nằm trong một yêu cầu web, nên bước chậm nhất quyết định thời gian chờ.

## 3. Mục tiêu

```mermaid
flowchart TD
    U[Trình duyệt] --> N[Nginx, HTTPS]
    N --> W[Flask, Gunicorn]
    W --> DB[(PostgreSQL)]
    W --> K[(Redis)]
    W --> O[(Kho mẫu riêng tư)]
    K --> A[Worker phân tích]
    O --> A
    A --> C[clamd]
    A --> Y[YARA]
    A --> PE[Phân tích PE]
    A --> M[Entropy và thống kê]
    A --> ML[Mô hình học máy]
    A --> TI[Tra hash bên ngoài]
    FC[FreshClam] --> C
    A --> G[Tổng hợp và chấm điểm]
    G --> DB
    subgraph NB["Mạng nội bộ không ra Internet"]
        A
        C
        Y
        PE
        M
        ML
        G
    end
```

Worker không có đường ra Internet. Vì vậy email và tra cứu bên ngoài chạy ở `gateway.py`. Gateway chỉ nhận mã băm, và nhận URL, tên miền, IP khi quản trị viên bật `ABUSECH_SEND_IOCS`. Nó không bao giờ nhận file.

## 4. Luồng phân tích

```mermaid
sequenceDiagram
    participant U as Trình duyệt
    participant W as Web
    participant O as Kho mẫu
    participant K as Hàng đợi
    participant A as Worker
    participant D as Database
    U->>W: POST /api/v1/analyses
    W->>W: Kiểm tra quyền, hạn mức, kích thước
    W->>O: Lưu mẫu theo mã ngẫu nhiên
    W->>D: Tạo bản ghi queued
    W->>K: Đưa mã phân tích vào hàng đợi
    W-->>U: 202 kèm mã phân tích
    A->>K: Nhận việc
    A->>O: Đọc mẫu
    A->>A: Chạy từng engine có giới hạn thời gian
    A->>D: Lưu kết quả từng engine, điểm, trạng thái
    loop Mỗi 2 giây
        U->>W: GET /api/v1/analyses/id
        W-->>U: Tiến độ từng engine
    end
```

## 5. Cấu trúc thư mục đề xuất

```
banksecure/
  __init__.py          create_app()
  config.py            đọc biến môi trường
  models.py            SQLAlchemy
  auth/                đăng nhập, quyền           <- server.py, database.py
  analyses/            API phân tích, báo cáo      <- server.py
  quarantine/          cách ly                     <- quarantine_manager.py
  admin/               người dùng, engine, nhật ký <- audit_logger.py
  engines/
    base.py            schema chung, giới hạn thời gian
    text_rules.py      <- threat_scoring.scan_static
    clamav.py  yara_engine.py  pe.py  statistics.py  hashes.py
    ioc.py             <- ioc_extractor.py
  scoring.py           <- threat_scoring.calculate_score
  reports/pdf.py       <- pdf_generator.py
  worker.py
migrations/  rules/yara/  static/  tests/  docs/
```

Chuyển từng module một. Kiểm thử hiện có phải đạt sau mỗi lần chuyển.

## 6. Ba khu vực giao diện

Một ứng dụng, một database, ba nhóm trang. Chưa tách thành ba dự án vì chỉ có một nhóm phát triển.

| Khu vực | Hiện tại | Khi có tên miền | Mã |
|---|---|---|---|
| Website | Chưa có | `banksecure.vn` | `templates/site/` |
| Người dùng | `/` | `app.banksecure.vn` | `portals.py`, `templates/user/` |
| Quản trị | `/admin` | `admin.banksecure.vn` | `portals.py`, `templates/admin/` |
| API | `/api` | `api.banksecure.vn` cho khách hàng | `server.py` |

Khi cổng quản trị có tên miền riêng, cookie không khai báo `Domain` chỉ thuộc về một địa chỉ. Hai cổng nhờ đó tự có phiên riêng, và Nginx có thể giới hạn IP cho cổng quản trị. Các tên miền trên chưa kiểm tra khả năng đăng ký.

Các module nghiệp vụ thêm sau: `billing/`, `support/`, `organizations/`, `notifications/`. Module chỉ gọi nhau qua hàm dịch vụ, không đọc thẳng bảng của nhau.

## 7. Khi có sự cố

| Sự cố | Hệ thống phản ứng |
|---|---|
| clamd tắt | Engine ghi `error`, kết quả là `partial`, giao diện hiện độ bao phủ giảm |
| Worker dừng giữa chừng | Job quá hạn được đưa lại hàng đợi, tối đa 2 lần |
| Redis tắt | Không nhận file mới, vẫn xem được kết quả cũ |
| Dịch vụ ngoài lỗi | Kết quả nội bộ vẫn đầy đủ |
| Kho mẫu đầy | Từ chối tải lên, cảnh báo quản trị viên |
