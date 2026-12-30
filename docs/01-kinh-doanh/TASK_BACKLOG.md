# Danh sách công việc

**Ưu tiên:** P0 làm ngay, P1 cần trước khi công khai, P2 tăng giá trị, P3 để sau.
**Độ phức tạp:** S là một chỗ sửa nhỏ, M là một module, L là nhiều module và có migration.

## P0

| Mã | Công việc | Hiện trạng và vấn đề | Giải pháp | File | Độ phức tạp | Phụ thuộc | Nghiệm thu và kiểm thử |
|---|---|---|---|---|---|---|---|
| T01 **(chờ chủ tài khoản)** | Thu hồi khóa PayPal | Khóa vẫn nằm trong lịch sử Git | **Chủ tài khoản tự làm** trên PayPal | | S | | Khóa cũ không lấy được token |
| T02 **(xong)** | Đưa bí mật ra biến môi trường | Viết cứng ở 3 file | `python-dotenv`, `.env.example` | `config.py`, `paypal_api.py`, `paypal.js`, `check_paypal.sh` | S | T01 | Quét bí mật không còn kết quả |
| T03 **(xong)** | Dọn file Git đang theo dõi | Database, mật khẩu, 800 file `node_modules` | `git rm --cached`, bổ sung `.gitignore` | `.gitignore` | S | T01 | File vẫn còn trên máy, `git ls-files` sạch |
| T04 **(xong)** | Chặn đường dẫn từ client | Xóa và ghi được file tùy ý | Gỡ `/api/quarantine/manual`, bỏ `restore_path` | `server.py`, `quarantine_manager.py` | S | | Gửi đường dẫn `banksecure.db`: file còn nguyên |
| T05 **(xong)** | Băm mật khẩu an toàn | SHA-256 không salt | scrypt, tự nâng cấp | `database.py`, `server.py`, `db_manager.py` | M | | Tài khoản cũ đăng nhập được, băm đổi định dạng |
| T06 **(xong)** | Gỡ `users.json` | Mật khẩu chữ thường | Gỡ `/save_user` và phần đọc file | `server.py` | S | T05 | Quản lý người dùng vẫn chạy |

## P1

| Mã | Công việc | Giải pháp | File | Độ phức tạp | Phụ thuộc | Nghiệm thu và kiểm thử |
|---|---|---|---|---|---|---|
| T10 **(xong)** | Lọc danh sách cách ly theo chủ sở hữu | Người xem chỉ thấy file của mình, bỏ `original_path` | `server.py`, `quarantine_manager.py` | S | | A không thấy file của B |
| T11 | Tách PayPal khỏi phân tích | Gỡ lời gọi trong `create_order`, gỡ `confirm_payment` | `server.py` | S | | Ngắt mạng vẫn phân tích được |
| T12 **(xong)** | Giới hạn đăng nhập sai, gửi email | Bộ đếm trong bộ nhớ, chuyển sang Redis khi chạy nhiều tiến trình | `security.py` | S | | Lần thứ 6 trả 429 |
| T13 **(xong)** | Giới hạn kích thước tải lên | `MAX_CONTENT_LENGTH` | `server.py` | S | | 11 MB trả 413 |
| T14 **(xong)** | CSRF, gỡ CORS, header bảo mật | Kiểm tra `Sec-Fetch-Site` và `Origin`, CSP dùng nonce. Chưa đưa Bootstrap và phông chữ về máy chủ | `security.py`, `templates/` | M | | Yêu cầu từ trang khác bị từ chối |
| T15 **(xong)** | Tắt debug theo môi trường, ẩn lỗi nội bộ | Trình xử lý lỗi chung | `server.py` | S | | Lỗi 500 không lộ chi tiết |
| T16 | Sửa PDF | Phông Unicode, dùng chung hàm kết luận với giao diện, tên file theo UUID | `pdf_generator.py` | M | | Đúng dấu, 40 điểm không ghi "CLEAN", không ghi đè |
| T17 | Gỡ VirusTotal giả lập. **Xong**: đã gỡ, không có khóa thì tắt | Không có khóa thì trả `skipped` | `virustotal_api.py`, `pdf_generator.py`, `email_alerter.py` | S | | Không còn dữ liệu giả trong PDF |
| T18 | Vô hiệu hóa thay vì xóa người dùng (lịch sử đã không còn mất) | `disabled_at`, ẩn danh | `database.py`, `server.py` | M | T20 | Lịch sử không mất |
| T19 | Gỡ API tự ghi kết quả và tài khoản mẫu. **Một phần**: production không có tài khoản mẫu, API chưa gỡ | Xóa `/api/analysis/log`, tạo admin bằng lệnh | `server.py`, `database.py` | S | | Database mới không có `admin123` |
| T20 | Chia module, thêm migration | Blueprint, SQLAlchemy, Alembic | Theo [kiến trúc](../03-ky-thuat/SYSTEM_ARCHITECTURE.md#5-cấu-trúc-thư-mục-đề-xuất) | L | T04, T11 | 122 kiểm thử hiện có đạt, số bản ghi không đổi |
| T21 | Giao diện engine và điều phối. **Một phần**: có khung chung, chưa tách tiến trình con | Tiến trình con, giới hạn thời gian | `engines/base.py` | M | T20 | Engine treo bị dừng, engine khác vẫn chạy |
| T22 | IOC nhanh, IPv6, URL an toàn | `bisect`, `ipaddress` | `ioc_extractor.py`, `static/script.js` | M | | 10 MB dưới 5 giây |
| T23 | Phân tích PE. **Xong** | `pefile` | `engines/pe.py` | M | T21 | Kết quả của `notepad.exe` đúng, PE hỏng không làm dừng |
| T24 | YARA. **Một phần**: 18 luật YARA-X riêng, luật regex vẫn chạy song song | `yara-python`, chuyển luật regex | `engines/yara_engine.py`, `rules/` | M | T21 | Ít file sạch bị điểm hơn mức nền 68% |
| T25 | ClamAV và FreshClam. **Xong**: đã nhận diện EICAR bằng ClamAV 1.5.5 thật | Container, `clamd` | `engines/clamav.py`, Compose | M | T21 | EICAR được nhận diện, tắt dịch vụ thì `partial` |
| T26 | Hash nội bộ, tra theo SHA-256. **Một phần**: danh sách bằng file CSV | Danh sách chặn và tin cậy | `engines/hashes.py` | S | T20 | Không lộ việc người khác đã tải file |
| T27 | Hàng đợi và worker. **Xong** | Bảng `analysis_jobs`, worker riêng | `jobs.py`, `worker.py` | L | T21 | Tải lên trả 202 trong 2 giây |
| T28 | Docker, PostgreSQL, HTTPS, CI. **Một phần**: chưa có CI | Compose, Nginx, Gunicorn | Gốc dự án | L | T27 | Kiểm thử EICAR trong CI |
| T29 | Sao lưu, giám sát. **Xong** trên staging | Theo [kế hoạch triển khai](../04-van-hanh/DEPLOYMENT_PLAN.md) | | M | T28 | Diễn tập khôi phục thành công |

Mức nền 68% là tỷ lệ file hệ thống Windows sạch hiện bị chấm trên 0 điểm (136/200).

## P2

| Mã | Công việc | Giải pháp | Độ phức tạp | Phụ thuộc | Nghiệm thu và kiểm thử |
|---|---|---|---|---|---|
| T30 | Entropy và biểu đồ theo vị trí. **Một phần**: có entropy và chi bình phương, chưa có biểu đồ | NumPy | M | T21 | Khớp bảng giá trị kiểm tra |
| T31 | Thống kê byte, tập tham chiếu | Phân vị theo loại file | M | T30 | Loại file thiếu mẫu trả `skipped` |
| T32 | Điểm rủi ro mới | Nhóm, bao phủ, điểm sàn | M | T23 đến T25 | Đúng ví dụ A, B, C, đóng góp cộng đúng |
| T33 | Kết quả chia tab, chế độ học tập | Chỉ hiện tab có dữ liệu thật | M | T32 | Dùng được ở 375 px |
| T34 | Tương đồng | Fuzzy hash, Jaccard | M | T23 | Hai bản sửa nhẹ xếp gần nhau |
| T35 | Thực nghiệm M0 đến M3 | Script chạy lại được | M | T32 | Có khoảng tin cậy |
| T36 | Huấn luyện mô hình | EMBER2024, LightGBM | L | Kiểm tra giấy phép | Tốt hơn baseline trên tập test theo thời gian |
| T37 | Đưa mô hình vào hệ thống | Chạy thử song song trước | M | T36, T23 | Đặc trưng hai phía khớp nhau |
| T38 | Tình báo mối đe dọa thật. **Một phần**: mã xong, chưa thử với Auth-Key thật, chưa có cache | Chỉ gửi hash, có cache | M | T27 | Dịch vụ ngoài lỗi vẫn có kết quả |
| T39 | Trạng thái engine, nhật ký. **Xong** | Trang quản trị | M | T25 | Hiện tuổi dữ liệu chữ ký |
| T40 | Bài học và trắc nghiệm | 3 bài đầu: hash, entropy, PE | L | T33 | Hoàn thành và lưu tiến độ |
| T41 | Dọn mã và tài liệu không dùng | Hỏi chủ dự án trước khi xóa | S | | Kiểm thử đạt, không link hỏng |

## P3

| Mã | Công việc | Độ phức tạp | Phụ thuộc | Nghiệm thu |
|---|---|---|---|---|
| T50 | Lớp học và bài tập | L | T40 | Giảng viên chỉ thấy lớp mình |
| T51 | Hồ sơ điều tra | M | T32 | Gom nhiều phân tích, có ghi chú |
| T52 | Báo cáo sandbox và ATT&CK | L | T21 | Tách rõ quan sát và suy luận |
| T53 | PDF, Office, script, ZIP | L | T27 | Bom nén bị chặn |
| T54 | Workspace và API key | L | T28 | Cách ly dữ liệu giữa các workspace |
| T55 | Tiếng Anh | M | T33 | Không còn chuỗi viết cứng |
| T56 | Gói thuê bao | L | T54 | Lỗi thanh toán không ảnh hưởng phân tích |
| T57 | APK, ELF | L | T21 | Theo nhu cầu người dùng |

## Việc của hướng SaaS

| Mã | Công việc | Ưu tiên | Phiên bản | Độ phức tạp | Phụ thuộc | Nghiệm thu |
|---|---|---|---|---|---|---|
| T60 **(xong)** | Tách cổng người dùng và quản trị | P1 | V1.0 | M | | `tests/test_portals.py` đạt |
| T61 | Kiểm tra theo tên quyền thay cho vai trò | P1 | V1.0 | M | T20 | Mọi API có kiểm thử 4 trường hợp |
| T62 | Phiên quản trị riêng, MFA | P1 | V1.5 | M | T05 | Phiên khách không vào được cổng quản trị |
| T63 | Xác thực email, quên mật khẩu | P1 | V1.5 | M | SMTP | Liên kết dùng một lần, hết hạn 30 phút |
| T64 | Đổi mật khẩu thì hủy các phiên khác. **Xong** | P1 | V1.0 | S | T05 | Phiên cũ nhận 401 |
| T65 | Hạn mức và gói Free | P1 | V1.0 | M | T20 | 20 yêu cầu song song, còn 5 lượt: đúng 5 thành công |
| T66 | Ticket hỗ trợ, báo nhận diện sai | P1 | V1.0 | M | T20 | Khách chỉ thấy ticket của mình |
| T67 | Website, trang pháp lý | P1 | V1.5 | M | Người xem pháp lý | Đọc được khi tắt JavaScript |
| T68 | Truy cập dữ liệu khách có lý do | P1 | V1.5 | M | T61 | Không có lý do thì 403, có nhật ký |
| T69 | Xuất và xóa dữ liệu cá nhân | P1 | V1.5 | M | T18 | Tài khoản xóa xong không còn mẫu, báo cáo |
| T70 | Phân tích file `.eml` | P2 | V1.5 | M | T21 | File đính kèm được phân tích như file thường |
| T71 | Bộ lọc kỳ, tỷ lệ kích hoạt, chi phí mỗi lượt | P2 | V1.5 | M | T27 | Khớp truy vấn trực tiếp |
| T72 | Gói, đơn hàng, một cổng thanh toán | P2 | V2.0 | L | T65, tư cách kinh doanh | Đủ kiểm thử thanh toán |
| T73 | Quản lý giao dịch, hoàn tiền | P2 | V2.0 | M | T72 | Người tạo không tự duyệt |
| T74 | Trợ lý AI giải thích kết quả | P3 | V3.0 | L | T32 | Mọi nhận định dẫn tới bằng chứng có thật |
| T75 | CRM, CMS, khuyến mãi | P3 | V2.0 trở đi | L | Có nhu cầu | |

T54 (workspace, khóa API) thuộc V2.0, T50 (lớp học) thuộc V3.0.

## Bắt đầu từ đâu

Còn lại T11, T16 và T19 chỉ sửa mã hiện có và không cần cài dịch vụ mới. T01 phải do chủ tài khoản PayPal thực hiện.
