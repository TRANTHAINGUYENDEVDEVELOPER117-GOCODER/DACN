# Đánh giá hiện trạng dự án BankSecure

Ngày đánh giá: 30/12/2026. Phạm vi: toàn bộ mã nguồn Python, giao diện trong `static/`, cơ sở dữ liệu `banksecure.db`, cấu hình và các file Git đang theo dõi. Số dòng dẫn chứng ứng với mã nguồn **trước khi tách hai cổng**, nên nay có thể lệch vài chục dòng.

> **Đã sửa sau đánh giá (30/12/2026), khi tách cổng người dùng và quản trị:**
> - S6: người xem chỉ thấy file cách ly của mình, API không trả đường dẫn máy chủ nữa.
> - F5: lịch sử của tài khoản đã xóa hiện lại trong cổng quản trị (145/145 lượt).
> - Nhật ký kiểm toán đã có giao diện. Người dùng tự đổi được mật khẩu.
>
> **Đã sửa nhóm P0 (30/12/2026), kiểm thử ở `tests/test_p0.py`:**
> - S1: khóa đọc từ `.env`, không còn trong mã nguồn. **Khóa cũ vẫn nằm trong lịch sử Git, chỉ hết nguy hiểm khi được thu hồi trên PayPal.**
> - S2: gỡ `/save_user` và mọi chỗ đọc `users.json`. Git ngừng theo dõi `users.json`, database, `.env`, `node_modules`. **Bản cũ vẫn nằm trong lịch sử Git.**
> - S3: gỡ `/api/quarantine/manual`.
> - S4: khôi phục chỉ ghi vào `uploads/restored/`, bỏ `restore_path`.
> - S5: mật khẩu băm bằng scrypt có salt, tài khoản cũ được nâng cấp tự động.
> - S15: `uploads/`, `quarantine/`, `reports/` đã nằm trong `.gitignore`.
>
> **Đã sửa nhóm P1 (30/12/2026), kiểm thử ở `tests/test_security.py`:**
> - S7 (một phần): mỗi tài khoản gửi tối đa 10 email một giờ. Vẫn gửi được tới địa chỉ bất kỳ.
> - S8: sai 5 lần trong 5 phút thì phải đợi, tính theo cặp tài khoản và IP. Mỗi IP tối đa 30 lần sai.
> - S9: từ chối yêu cầu quá lớn trước khi đọc nội dung.
> - S10: debug tắt, chỉ bật khi đặt `BANKSECURE_DEBUG=1`.
> - S11: gỡ CORS, chặn yêu cầu từ trang khác, thêm CSP.
> - S12: chi tiết lỗi chỉ ghi vào nhật ký.
>
> Còn lại: S13 (tài khoản mẫu `admin123`), S14 (tự ghi kết quả giả).

## 1. Kết luận

BankSecure hiện là một ứng dụng **quét văn bản bằng biểu thức chính quy**, có đăng nhập, phân quyền, cách ly và báo cáo PDF. Phần khung này dùng lại được. Phần phát hiện mã độc thì chưa đủ cơ sở để gọi là công cụ phân tích mã độc:

- File kiểm thử chuẩn EICAR được chấm **0 điểm**, tức là "không phát hiện dấu hiệu".
- File thực thi được đọc như văn bản UTF-8, chưa phân tích cấu trúc PE.
- Kết quả VirusTotal là dữ liệu giả lập. **Đã gỡ ngày 30/12/2026.**

**Chưa nên đưa lên Internet.** Có 5 vấn đề mức P0 ở mục 4 cần xử lý trước, trong đó khẩn cấp nhất là khóa PayPal và mật khẩu đang nằm trong Git.

## 2. Chức năng nào chạy thật

| Chức năng | Trạng thái | Dẫn chứng |
|---|---|---|
| Đăng nhập, phân quyền 3 vai trò | Hoạt động | `server.py:112-150`, kiểm thử trong `tests/test_core.py` |
| Quét mẫu bằng regex và chấm điểm | Hoạt động, năng lực hạn chế | `threat_scoring.py`, 26 luật tự viết |
| Trích xuất IOC | Hoạt động, chưa có IPv6 | `ioc_extractor.py` |
| Cách ly bằng 7z có mật khẩu | Hoạt động | `quarantine_manager.py` |
| Báo cáo PDF | Hoạt động nhưng sai nội dung và mất dấu tiếng Việt | Mục 5 |
| Nhật ký kiểm toán | Hoạt động, có giao diện ở `/admin/audit` | `audit_logger.py`, `/api/audit-logs` |
| Giao diện, biểu đồ, lịch sử | Hoạt động, dùng dữ liệu thật | `static/` |
| Tra cứu VirusTotal | Đã gỡ phần giả lập, tắt khi chưa có khóa API | `virustotal_api.py:65, 150` |
| Gửi email | **Giả lập** khi chưa cấu hình SMTP | `email_alerter.py:32, 165` |
| Thanh toán PayPal | Sandbox, chạy ở mọi lượt phân tích, không thu tiền | `server.py:627` |
| YARA-X, phân tích PE, entropy | Có từ 30/12/2026 | `engines/` |
| ClamAV | Có từ 30/12/2026, chạy bằng Docker | `engines/clamav.py` |
| Học máy, phát hiện bất thường | **Chưa có** | |
| Phân tích hành vi | Chỉ nhận một dạng JSON tự quy ước | `threat_scoring.py`, `_scan_behavior_report` |
| Hàng đợi, worker, Docker, PostgreSQL, giám sát | Có từ 30/12/2026, chưa chạy trên VPS thật | `jobs.py`, `worker.py`, `monitor.py`, `docker-compose.prod.yml` |
| CI | **Chưa có** | |
| Lớp học, bài lab, hồ sơ điều tra, workspace, API key | **Chưa có** | |

## 3. Số liệu đo được

Các phép đo dưới đây chỉ đọc file, không chạy file nào.

### 3.1. Bộ luật hiện tại trên 200 file hệ thống Windows

Mẫu gồm 200 file `.exe` và `.dll` lấy ngẫu nhiên (seed 1) từ `C:\Windows\System32`, kích thước 10 KB đến 1 MB. Giả định đây đều là file sạch.

| Kết quả | Số file | Tỷ lệ |
|---|---|---|
| Trên 50 điểm (Nguy hiểm) | 1 | 0,5% (khoảng tin cậy 95%: 0,1% đến 2,8%) |
| 21 đến 50 (Cần xem xét) | 7 | 3,5% |
| 1 đến 20 (Rủi ro thấp) | 128 | 64% |
| 0 điểm | 64 | 32% |

Hai luật gây nhiễu nhất:

- `sandbox_evasion` khớp 127/200 file, vì `IsDebuggerPresent` là hàm có trong rất nhiều chương trình Windows bình thường.
- `kw_c2` khớp 42/200 file, vì `C2` trùng với chuỗi byte ngẫu nhiên.

**Đo lại sau khi thêm bộ engine (30/12/2026, ClamAV chưa chạy).** Cột "Mẫu 1" là đúng 200 file ở bảng trên. "Mẫu 2" lấy bằng seed 2 và không dùng khi sửa luật, nên khách quan hơn. Điểm mới tính cả chỉ dấu trích xuất, điểm cũ chỉ tính luật regex.

| Kết quả | Mẫu 1, luật cũ | Mẫu 1, engine mới | Mẫu 2, luật cũ | Mẫu 2, engine mới |
|---|---|---|---|---|
| Trên 50 | 1 | 0 | 0 | 0 |
| 21 đến 50 | 8 | 0 | 9 | 2 |
| 1 đến 20 | 127 | 1 | 133 | 0 |
| 0 điểm | 64 | 199 | 58 | 198 |

Hai file còn báo nhầm ở mẫu 2 là `cmdl32.exe` và `wow64.dll`. Trên 200 file Python và 199 file JS, HTML, Markdown sạch, không file nào trên 50 điểm; còn 2 file Python ở mức 21 đến 50.

ClamAV 1.5.5 (dữ liệu 28226) quét 198 file của mẫu 2, không báo nhầm file nào, trung vị 229 ms mỗi file.

Giới hạn: mẫu nhỏ, chỉ từ một máy, và **chưa đo tỷ lệ bỏ sót** vì chưa có tập mã độc có nhãn.

### 3.2. Thời gian trích xuất IOC

| Kích thước nội dung | Thời gian |
|---|---|
| 473 KB | 0,42 giây |
| 950 KB | 1,54 giây |
| 1.906 KB | 8,7 giây |

Dữ liệu thử có nhiều URL và IP. Thời gian tăng nhanh hơn kích thước vì mỗi IOC lại đếm số dòng từ đầu file (`ioc_extractor.py:141, 169, 196`). File 10 MB được thiết kế có chủ đích có thể giữ máy chủ bận nhiều phút.

### 3.3. Cơ sở dữ liệu

| Bảng | Số bản ghi | Ghi chú |
|---|---|---|
| `users` | 12 | 7 admin, 2 analyst, 3 viewer |
| `analysis_logs` | 145 | **70 bản ghi mồ côi** do chủ sở hữu đã bị xóa, nên giao diện chỉ hiện 75 |
| `quarantine_files` | 33 | 8 đang cách ly, 25 đã xóa |
| `audit_logs` | 177 | |

Khóa ngoại không được bật (`PRAGMA foreign_keys = 0`). Bảng `analysis_logs` chưa có index cho `user_id` và `created_at`.

## 4. Vấn đề bảo mật

### P0: xử lý trước mọi việc khác

| Mã | Vấn đề | Dẫn chứng | Hậu quả | Cách sửa |
|---|---|---|---|---|
| S1 (đã sửa) | Khóa PayPal viết thẳng trong mã và đã commit | `config.py`, `paypal.js`, `check_paypal.sh`; `.env` cũng được theo dõi | Ai đọc được repo đều dùng được khóa | Thu hồi khóa trên PayPal, chuyển sang biến môi trường, xóa khỏi lịch sử Git |
| S2 (đã sửa) | Mật khẩu dạng chữ thường trong `users.json`, và cả `banksecure.db` nằm trong Git | 4 tài khoản, gồm 1 admin | Lộ tài khoản, lộ dữ liệu phân tích | Bỏ theo dõi, đổi mật khẩu, gỡ `/save_user` (`server.py:414`) |
| S3 (đã sửa) | API cách ly thủ công nhận đường dẫn tùy ý trên máy chủ | `server.py:1603-1616` | Analyst có thể nén rồi **xóa bất kỳ file nào** của máy chủ, kể cả database | Gỡ endpoint, chỉ cách ly theo `analysis_id` |
| S4 (đã sửa) | API khôi phục nhận `restore_path` tùy ý | `server.py:1484` | Analyst có thể ghi mẫu độc vào thư mục bất kỳ | Bỏ tham số, chỉ khôi phục vào kho riêng |
| S5 (đã sửa) | Mật khẩu băm bằng SHA-256 không có salt | `server.py:105`, `database.py:83` | Dò ngược rất nhanh khi lộ database | Dùng `werkzeug.security` (scrypt), tự nâng cấp khi đăng nhập |

### P1: bắt buộc trước khi triển khai công khai

| Mã | Vấn đề | Dẫn chứng |
|---|---|---|
| S6 (đã sửa) | Người xem thấy danh sách cách ly của **mọi người**, kèm đường dẫn trên máy chủ | `server.py:1417`, không lọc theo người dùng |
| S7 (một phần) | Gửi email tới địa chỉ bất kỳ, không giới hạn số lần | `server.py:987, 1165` |
| S8 (đã sửa) | Không giới hạn số lần đăng nhập sai. Cấu hình `max_login_attempts` có nhưng không được dùng | `config.py`, `server.py` |
| S9 (đã sửa) | Đọc cả file vào bộ nhớ rồi mới kiểm tra 10 MB, chưa có `MAX_CONTENT_LENGTH` | `server.py:608` |
| S10 (đã sửa) | `debug=True` | `server.py:1676` |
| S11 (đã sửa) | CORS mở cho mọi nguồn, chưa có token CSRF | `server.py:67` |
| S12 (đã sửa) | Trả nội dung lỗi nội bộ cho người dùng (`str(e)`) | Hầu hết các endpoint |
| S13 | Tạo sẵn tài khoản `admin/admin123` khi database trống | `database.py:68` |
| S14 | Người dùng tự ghi được kết quả phân tích giả | `POST /api/analysis/log`, `server.py:300` |
| S15 (đã sửa) | `uploads/`, `quarantine/`, `reports/` chưa có trong `.gitignore` | Có thể vô tình đẩy mẫu độc lên Git |

`node_modules/` (800 file) và `__pycache__/` cũng đang nằm trong Git. Không có mã nào đang chạy cần `node_modules`.

## 5. Lỗi chức năng

| Mã | Lỗi | Dẫn chứng |
|---|---|---|
| F1 | PDF hiện ô đen thay cho chữ có dấu: "Xóa b■n sao l■u h■ th■ng" | Đã tạo báo cáo thử. `pdf_generator.py` không đăng ký phông Unicode |
| F2 | PDF ghi **"CLEAN"** cho file 40 điểm có dấu hiệu mức Critical | `pdf_generator.py:222` |
| F3 | Hai người phân tích file trùng tên trong cùng một giây thì báo cáo **ghi đè nhau** và cả hai đều tải được | `pdf_generator.py:97-99`, `server.py:159` |
| F4 | `confirm_payment` truyền `analysis_id` vào tham số `user_id` | `server.py:896` |
| F5 (đã sửa) | Xóa người dùng làm lịch sử phân tích biến mất khỏi giao diện | `server.py:436`, `database.py:182` |
| F6 | Mỗi lượt phân tích gọi PayPal đồng bộ, PayPal chậm thì phân tích cũng chậm | `server.py:627` |
| F7 | Khi dùng khóa VirusTotal thật, yêu cầu web phải ngủ tới 15 giây | `virustotal_api.py:25-33` |
| F8 | Lỗi tra cứu và kết quả âm tính không được phân biệt trong điểm số | `threat_scoring.py` |
| F9 | Chuỗi UTF-16, phổ biến trong file Windows, không được quét | `server.py:497` |

## 6. Kiến trúc

- `server.py` dài 1.675 dòng, chứa định tuyến, phân tích, email, PDF và cách ly. Hàm `create_order` làm tất cả trong một yêu cầu web.
- Câu lệnh SQL nằm rải ở `server.py`, `database.py`, `audit_logger.py`, `quarantine_manager.py`.
- `server.py` và `database.py` mỗi nơi có một hàm băm mật khẩu riêng.
- Kết quả phân tích lưu thành một chuỗi JSON (trung bình 6,6 KB), nên không truy vấn được theo IOC hay theo luật.
- Mã không được dùng: `sandbox_api.py`, `db_manager.py`, `config_template.py`, `paypal.js`, `index_new.html`, `script_new.js`, `styles_new.css`, `styles.css`, `b.html`, `theodoimang.html`.
- Hơn 35 file hướng dẫn `.md` ở thư mục gốc, nhiều file mô tả tính năng không còn hoặc chưa từng có.

## 7. Phần nên giữ lại

| Thành phần | Lý do |
|---|---|
| Phân quyền và `refresh_session_user` | Đổi quyền có hiệu lực ngay, đã có kiểm thử |
| `ioc_extractor.py` | Tách module tốt, chỉ cần sửa hiệu năng và thêm IPv6 |
| `quarantine_manager.py` | Dùng 7z có mật khẩu ngẫu nhiên, cần thu hẹp đầu vào |
| Nguyên tắc "mỗi luật chỉ tính một lần" và trần điểm theo nhóm | Đúng tinh thần tránh cộng trùng bằng chứng |
| `audit_logger.py` | Đã có index và API |
| `tests/test_core.py` | 41 kiểm thử, có kiểm tra file tải lên không bao giờ bị chạy |
| Giao diện mới | Dùng dữ liệu thật, hỗ trợ sáng/tối và điện thoại |

## 8. Những điều chưa đánh giá được

- Repo GitHub đang công khai hay riêng tư. Dù là trường hợp nào vẫn nên thu hồi khóa.
- Khóa PayPal còn hiệu lực hay không. Tôi không thử khóa.
- Tỷ lệ bỏ sót mã độc, vì chưa có tập mẫu có nhãn.
- Khả năng chịu tải nhiều người dùng.
