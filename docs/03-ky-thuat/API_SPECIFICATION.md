# Đặc tả API

## 1. API hiện có

Phiên đăng nhập bằng cookie. Lỗi trả `{"success": false, "error": "..."}`; `/api/login` dùng khóa `message`, một số API cũ thiếu `success`.

| Phương thức, đường dẫn | Quyền | Ghi chú |
|---|---|---|
| POST `/api/register` | Công khai | Chỉ `admin` được chọn vai trò |
| POST `/api/login` | Công khai | `portal=admin` chỉ nhận vai trò `admin` |
| POST `/api/logout`, GET `/api/check-auth` | Công khai | |
| POST `/api/account/password` | Đăng nhập | **Mới** |
| POST `/api/user/update-email` | Đăng nhập | |
| POST `/api/create-order` | Đăng nhập | Tải file, tên cũ từ thời PayPal. Production trả 202 và `status=queued`, phát triển trả kết quả ngay. 429 khi có 20 file đang chờ, 503 khi hệ thống quá tải |
| GET `/api/analysis/status/<mã>` | Chủ, `analyst`, `admin` | `queued`, `processing`, `completed`, `failed`, kèm lý do chờ và số file phía trước |
| GET `/api/analysis/logs` | Đăng nhập | `scope=mine`. Người xem luôn chỉ thấy của mình |
| GET `/api/analysis/logs/<mã>` | Chủ, `analyst`, `admin` | **Mới**, 404 khi không có quyền |
| POST `/api/analyze` | Chủ, `analyst`, `admin` | Trùng chức năng với dòng trên |
| GET `/api/list-reports`, `/api/download-pdf/<tên>` | Người tạo, `analyst`, `admin` | |
| POST `/api/extract-iocs` | Đăng nhập | |
| GET `/api/quarantine/list`, `/statistics` | Đăng nhập | **Đã sửa**: người xem chỉ thấy của mình |
| POST `/api/quarantine/auto` | Chủ, `analyst`, `admin` | |
| POST `/api/quarantine/restore/<mã>` | `analyst`, `admin` | Luôn ghi vào `uploads/restored/`, bỏ qua đường dẫn do client gửi |
| DELETE `/api/quarantine/delete/<mã>` | `admin` | |
| GET `/api/users`, POST `/api/users/<mã>/role`, POST `/api/users/<mã>/password`, DELETE `/delete_user/<mã>` | `admin` | `password` trả mật khẩu mới một lần duy nhất |
| GET `/api/audit-logs` | `analyst`, `admin` | |
| GET `/api/admin/overview`, `/api/admin/system` | `admin` | **Mới**. `system.detectors` là tình trạng thật của từng engine |
| GET `/api/admin/monitoring` | `admin` | Máy chủ, dịch vụ, worker, hàng đợi, email chờ gửi, độ trễ, sự kiện |
| POST `/api/admin/jobs/<mã>/retry` | `admin` | Chạy lại một lượt đã lỗi |
| GET `/healthz` | Công khai | Cho dịch vụ kiểm tra từ bên ngoài |
| GET `/api/audit-statistics`, `/api/system-info`, `/api/email-config` | `admin` | Giao diện chưa dùng |
| POST `/api/virustotal-check` | Đăng nhập | Dữ liệu giả khi chưa có khóa |
| POST `/api/send-report-email/<mã>`, `/api/test-email` | Đăng nhập | Cần giới hạn (S7) |

**Đã gỡ:** `/api/quarantine/manual` (S3), `/save_user` (S2).

**Cần gỡ:** `/api/analysis/log` (S14), `/api/confirm-payment`.

## 2. Quy ước cho `/api/v1`

| Chủ đề | Quy ước |
|---|---|
| Mã đối tượng | UUID |
| Thời gian | ISO 8601, UTC |
| Phân trang | `?limit=20&cursor=...`, trả `next_cursor` |
| Lỗi | `{"error": {"code": "quota_exceeded", "message": "...", "request_id": "..."}}` |
| Chống gửi trùng | Header `Idempotency-Key` cho yêu cầu tạo mới |
| Giới hạn | 429 kèm `Retry-After` |
| Không có quyền với dữ liệu riêng | 404 |
| Thiếu quyền chức năng | 403 |

| Mã HTTP | Dùng khi |
|---|---|
| 202 | Đã nhận file, đang chờ phân tích |
| 400 | Dữ liệu sai |
| 401 | Chưa đăng nhập |
| 409 | Xung đột trạng thái, ví dụ đã cách ly |
| 413 | File quá lớn |
| 429 | Hết hạn mức hoặc gửi quá nhanh |

## 3. API đích

| Nhóm | Đường dẫn | Phiên bản |
|---|---|---|
| Phân tích | POST và GET `/analyses`, GET và DELETE `/analyses/{id}`, POST `/analyses/{id}/rerun` | V1.0 |
| | GET `/analyses/{id}/report`, `/analyses/{id}/iocs?format=csv` | V1.0 |
| Hash | GET `/hashes/{sha256}` | V1.0 |
| Cá nhân | GET và PATCH `/me`, GET `/me/sessions`, DELETE `/me/sessions/{id}`, POST `/me/export` | V1.0 đến V1.5 |
| Hạn mức | GET `/usage` | V1.0 |
| Hỗ trợ | POST và GET `/tickets`, POST `/tickets/{id}/messages` | V1.0 |
| Quản trị | `/admin/users`, `/admin/plans`, `/admin/engines`, `/admin/jobs`, `/admin/tickets`, `/admin/audit` | V1.0 |
| Gói, thanh toán | GET `/plans`, POST `/orders`, GET `/subscription`, POST `/webhooks/{provider}` | V2.0 |
| Workspace, khóa API | `/workspaces`, `/workspaces/{id}/members`, `/api-keys` | V2.0 |

## 4. Ví dụ

```http
POST /api/v1/analyses
Content-Type: multipart/form-data
Idempotency-Key: 6f1c...

HTTP/1.1 202 Accepted
Location: /api/v1/analyses/8d0e...

{"id": "8d0e...", "status": "queued", "quota": {"used": 2, "reserved": 1, "limit": 5}}
```

Schema kết quả của engine nằm ở [yêu cầu sản phẩm](../02-san-pham/PRODUCT_REQUIREMENTS.md#4-schema-kết-quả-chung-của-engine).

## 5. API cho khách hàng

- Khóa dạng `bs_live_...`, chỉ hiện một lần, lưu bằng SHA-256 vì khóa là chuỗi ngẫu nhiên dài.
- Phạm vi: `analyses:read`, `analyses:write`, `hashes:read`.
- Nhật ký yêu cầu không lưu nội dung file, khóa hay tên file.
- Đường dẫn quản trị không nhận khóa API.
- Đường dẫn cũ được giữ trong một phiên bản khi chuyển đổi.
