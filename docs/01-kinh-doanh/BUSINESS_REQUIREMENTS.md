# Yêu cầu nghiệp vụ

## 1. Bài toán

Sinh viên và người làm an toàn thông tin cần biết **vì sao** một file bị xem là nguy hiểm, không chỉ là có hay không. Các dịch vụ lớn cho kết luận nhanh nhưng ít giải thích bằng tiếng Việt, và file gửi lên có thể được chia sẻ với bên thứ ba.

**Giá trị của BankSecure:** phân tích riêng tư, có bằng chứng, có giải thích bằng tiếng Việt, dùng được cho cả học tập lẫn điều tra.

Điều BankSecure **không** cam kết: thay thế phần mềm diệt virus, hoặc khẳng định một file an toàn tuyệt đối.

## 2. Người dùng

| Nhóm | Nhu cầu chính | Có từ giai đoạn |
|---|---|---|
| Khách | Xem báo cáo mẫu, đọc kiến thức | 6 |
| Sinh viên | Phân tích trong hạn mức, xem giải thích, xuất báo cáo | 1 đến 3 |
| Chuyên viên phân tích | Bằng chứng kỹ thuật, so sánh, ghi chú, xuất IOC | 2 đến 3 |
| Giảng viên | Lớp học, bài tập, theo dõi tiến độ | 6 |
| Tổ chức | Workspace riêng, thành viên, API | 7 |
| Quản trị viên | Người dùng, trạng thái engine, chữ ký, lạm dụng | 1 đến 4 |

Ánh xạ từ vai trò hiện có: `viewer` thành sinh viên, `analyst` và `admin` giữ nguyên. Giảng viên và tổ chức là vai trò **trong phạm vi lớp hoặc workspace**, không phải vai trò toàn hệ thống.

## 3. Quy trình chính

```mermaid
flowchart TD
    A[Đăng nhập] --> B{Tải file hay nhập SHA-256?}
    B -- SHA-256 --> C[Tra kết quả đã có]
    B -- File --> D[Kiểm tra quyền, hạn mức, kích thước]
    D -- Không đạt --> X[Từ chối và nêu lý do]
    D -- Đạt --> E[Tính hash]
    E --> F{Đã có kết quả cùng phiên bản engine?}
    F -- Có --> G[Trả kết quả đã lưu]
    F -- Không --> H[Tạo job và đưa vào hàng đợi]
    H --> I[Worker chạy từng engine]
    I --> J[Tổng hợp bằng chứng và chấm điểm]
    J --> K[Lưu kết quả kèm phiên bản công cụ]
    K --> L[Hiển thị, ghi chú, xuất báo cáo]
    L --> M[Xóa file theo thời hạn lưu]
```

Dùng lại kết quả theo hash phải giữ riêng tư: người dùng chỉ được biết "có kết quả" từ lần phân tích của chính mình hoặc workspace của mình. Nếu không, một người có thể dò xem ai đó đã tải file nào.

## 4. Quy tắc nghiệp vụ

| Mã | Quy tắc |
|---|---|
| BR1 | File tải lên không bao giờ được thực thi trên máy chủ web hoặc worker |
| BR2 | Phân tích mặc định là riêng tư |
| BR3 | Không gửi file ra dịch vụ ngoài. Chỉ gửi hash, và chỉ khi quản trị viên bật |
| BR4 | Mọi kết luận phải kèm bằng chứng, engine, phiên bản và thời điểm |
| BR5 | Engine lỗi phải hiện là lỗi, không được tính là "sạch" |
| BR6 | Không công bố độ chính xác khi chưa có thực nghiệm |
| BR7 | Không hiển thị dữ liệu giả lập trong môi trường production |
| BR8 | Thanh toán không nằm trong luồng phân tích |
| BR9 | Dữ liệu người dùng chỉ được dùng huấn luyện khi họ đồng ý rõ ràng |
| BR10 | File bị xóa sau thời hạn, kết quả phân tích được giữ lại |

## 5. Mô hình kinh doanh

Gói dịch vụ, chỉ số, chi phí và pháp lý nằm ở [mô hình kinh doanh](STARTUP_BUSINESS_MODEL.md).

### Giấy phép ảnh hưởng đến thương mại hóa

| Thành phần | Điều đã xác nhận | Việc cần làm |
|---|---|---|
| VirusTotal Public API | 500 yêu cầu/ngày, 4 yêu cầu/phút, [không được dùng trong sản phẩm hoặc dịch vụ thương mại](https://docs.virustotal.com/reference/getting-started) | Tắt mặc định. Muốn bán dịch vụ thì cần Premium |
| MalwareBazaar, URLhaus, ThreatFox | [Cần Auth-Key](https://bazaar.abuse.ch/api/), miễn phí theo nguyên tắc sử dụng hợp lý. [Mục đích thương mại có thể cần thuê bao](https://bazaar.abuse.ch/faq/) | Đọc điều khoản từng nguồn trước khi bán |
| EMBER2024 | Bản trên Hugging Face [ghi Apache-2.0](https://huggingface.co/datasets/joyce8/EMBER2024/blob/main/README.md) | Đối chiếu với file LICENSE trong repo gốc |
| SOREL-20M | Chưa tra được điều khoản | Không dùng cho đến khi xác minh |
| ClamAV, YARA, pefile, LIEF | Mã nguồn mở, chưa rà từng giấy phép | Ghi lại giấy phép theo phiên bản. Chạy ClamAV thành dịch vụ riêng, không nhúng vào mã |
| Bộ luật YARA cộng đồng | Mỗi bộ một giấy phép | Lưu nguồn và giấy phép cho từng luật |

### Cách tính chi phí mỗi lượt phân tích

```
Chi phí = (thời gian worker × đơn giá CPU/RAM) + (dung lượng × số ngày lưu × đơn giá lưu trữ) + phí API ngoài
```

Chưa điền con số vì chưa đo thời gian worker và chưa chọn nhà cung cấp. Khoản cố định lớn nhất dự kiến là RAM cho ClamAV: tài liệu chính thức khuyến nghị [tối thiểu 3 GiB](https://docs.clamav.net/manual/Installing/Docker.html).

## 6. Chỉ số thành công

| Chỉ số | Cách đo |
|---|---|
| Tỷ lệ báo nhầm trên file sạch | Tập file sạch cố định, chạy lại ở mỗi phiên bản |
| Tỷ lệ phân tích hoàn tất | Job xong chia cho job đã tạo |
| Thời gian chờ p50 và p95 | Từ lúc tải lên đến lúc có kết quả |
| Độ bao phủ engine | Số engine chạy thành công chia cho số engine được bật |
| Hiểu kết quả | Khảo sát sinh viên sau bài lab |

Ngưỡng mục tiêu chỉ nên đặt sau khi có số đo nền ở giai đoạn 2.
