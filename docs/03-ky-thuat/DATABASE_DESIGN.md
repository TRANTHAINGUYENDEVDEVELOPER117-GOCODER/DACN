# Thiết kế cơ sở dữ liệu

## 1. Nguyên tắc

- Chỉ tạo bảng khi giai đoạn đó cần. Danh sách 30 bảng trong đặc tả là đích đến, không phải bước đầu tiên.
- Thời gian lưu UTC có múi giờ. Mã công khai dùng UUID để không đoán được.
- Phần cần tìm kiếm có cột riêng. Chi tiết thay đổi theo engine lưu JSON.
- Xóa người dùng là **vô hiệu hóa và ẩn danh**, không xóa dòng, để không tạo thêm bản ghi mồ côi.

## 2. ERD cho giai đoạn 1 đến 4

```mermaid
erDiagram
    users ||--o{ analyses : "tạo"
    samples ||--o{ analyses : "được phân tích"
    analyses ||--o{ engine_results : "gồm"
    analyses ||--o{ analysis_indicators : "tìm thấy"
    indicators ||--o{ analysis_indicators : "xuất hiện"
    analyses ||--o{ reports : "xuất"
    analyses ||--o{ analysis_notes : "có"
    users ||--o{ analysis_notes : "viết"
    samples ||--o{ quarantine_records : "bị cách ly"
    users ||--o{ audit_logs : "thực hiện"
    engine_versions ||--o{ engine_results : "dùng"

    users {
        int id PK
        string username UK
        string email UK
        string password_hash
        string role
        datetime disabled_at
    }
    samples {
        int id PK
        string sha256 UK
        string sha1
        string md5
        int size
        string mime_type
        string storage_key
        datetime expires_at
        datetime purged_at
    }
    analyses {
        uuid id PK
        int user_id FK
        int sample_id FK
        string file_name
        string status
        int score
        string verdict
        float coverage
        json score_breakdown
        string scoring_version
        datetime created_at
        datetime finished_at
    }
    engine_versions {
        int id PK
        string engine
        string version
        string data_version
        datetime data_updated_at
    }
    engine_results {
        int id PK
        uuid analysis_id FK
        int engine_version_id FK
        string status
        float score
        json evidence
        int duration_ms
        string error
    }
    indicators {
        int id PK
        string type
        string value
    }
    analysis_indicators {
        uuid analysis_id FK
        int indicator_id FK
        string context
        int position
        string confidence
    }
    quarantine_records {
        int id PK
        int sample_id FK
        uuid analysis_id FK
        string storage_key
        string encrypted_password
        string status
    }
    reports {
        uuid id PK
        uuid analysis_id FK
        string format
        string storage_key
        datetime created_at
    }
    analysis_notes {
        int id PK
        uuid analysis_id FK
        int user_id FK
        string body
        datetime created_at
    }
    audit_logs {
        int id PK
        int user_id FK
        string action_type
        string resource_id
        string status
        datetime created_at
    }
```

`samples` dùng chung theo hash để tiết kiệm dung lượng. Quyền xem luôn kiểm tra trên `analyses`, không bao giờ trên `samples`.

## 3. Ràng buộc và index

| Bảng | Ràng buộc hoặc index | Dùng cho |
|---|---|---|
| `samples` | UNIQUE(`sha256`) | Chống lưu trùng |
| `analyses` | (`user_id`, `created_at` DESC) | Lịch sử cá nhân |
| `analyses` | (`status`) với trạng thái chưa xong | Tìm job bị treo |
| `analyses` | (`sample_id`, `created_at` DESC) | So sánh nhiều lần phân tích |
| `engine_results` | UNIQUE(`analysis_id`, `engine_version_id`) | Mỗi engine một kết quả |
| `indicators` | UNIQUE(`type`, `value`) | Khử trùng IOC |
| `analysis_indicators` | PK(`analysis_id`, `indicator_id`) | Tìm file có cùng IOC |
| `audit_logs` | (`created_at`), (`user_id`), (`action_type`) | Đã có sẵn |

## 4. Bảng của các giai đoạn sau

| Giai đoạn | Bảng |
|---|---|
| 2 | `yara_rules` (nguồn, giấy phép, phiên bản, bật/tắt), `known_hashes` (chặn hoặc tin cậy, nguồn) |
| 3 | `sample_features` (vector đặc trưng, phiên bản bộ trích xuất) |
| 4 | `usage_quotas`, `threat_intel_cache` (nguồn, hạn hiệu lực) |
| 5 | `dataset_versions`, `model_versions`, `behavior_reports` |
| 6 | `classes`, `class_members`, `lessons`, `exercises`, `submissions`, `learning_progress` |
| 7 | `workspaces`, `workspace_members`, `cases`, `case_items`, `api_keys`, `subscriptions` |

Bảng cho hướng SaaS:

| Phiên bản | Bảng |
|---|---|
| V1.0 | `plans`, `plan_versions`, `usage_counters`, `usage_reservations`, `tickets`, `ticket_messages`, `ticket_events` |
| V1.5 | `email_tokens`, `mfa_secrets`, `staff_roles`, `role_permissions`, `data_access_grants`, `false_positive_reports` |
| V2.0 | `orders`, `payments`, `payment_events`, `subscriptions`, `refunds`, `expenses`. Quan hệ ở [thanh toán](../02-san-pham/SUBSCRIPTION_BILLING.md#2-dữ-liệu) |

V1.0 dùng ba vai trò hiện có. `role_permissions` thêm ở V1.5, khi có nhân viên thứ hai. `organizations` gộp vào `workspaces` cho đến khi có một tổ chức cần nhiều workspace.

## 5. Chuyển dữ liệu cũ

| Nguồn | Đích | Lưu ý |
|---|---|---|
| `users` (12) | `users` | Giữ băm SHA-256 cũ với tiền tố nhận dạng, nâng cấp khi đăng nhập |
| `analysis_logs` (145) | `analyses` | `scoring_version = legacy`, **không tính lại điểm** |
| 70 bản ghi mồ côi | `analyses` | Gán cho một tài khoản "đã xóa" bị vô hiệu hóa để không mất dữ liệu |
| `analysis_result.iocs` | `indicators` | Bản ghi không phải JSON được giữ nguyên trong phần chi tiết |
| `quarantine_files` (33) | `quarantine_records` | Mật khẩu 7z được mã hóa bằng khóa máy chủ |
| `audit_logs` (177) | `audit_logs` | Giữ nguyên |

Các bước:

1. Sao chép `banksecure.db` sang file có ngày tháng.
2. Chạy migration trên **bản sao**.
3. So số bản ghi từng bảng và mở thử 10 phân tích bất kỳ.
4. Chạy trên bản thật, giữ bản sao đến hết giai đoạn 2.

SQLite dùng khi phát triển và kiểm thử. Chuyển sang PostgreSQL ở giai đoạn 4, khi có worker ghi song song. CI chạy kiểm thử trên cả hai để phát hiện khác biệt sớm.
