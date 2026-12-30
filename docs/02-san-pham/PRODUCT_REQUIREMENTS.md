# Yêu cầu sản phẩm

## Phạm vi MVP (V1.0)

**Mục tiêu:** một lớp học dùng được BankSecure để phân tích file, hiểu kết quả, và quản trị viên vận hành được mà không cần mở database.

| Chức năng | Người dùng | Quản trị | Trạng thái |
|---|---|---|---|
| Đăng nhập riêng, trang tổng quan riêng | Có | Có | **Xong**, chưa tách phiên |
| Hồ sơ cá nhân | Có | Có | **Xong** phần email, mật khẩu |
| Phân tích file, xem lại, lịch sử | Có | Theo quyền | **Xong** phần khung, bộ phát hiện còn yếu |
| Quản lý tài khoản, nhật ký | | Có | **Xong**, thiếu khóa tài khoản |
| Giám sát hệ thống | | Có | Một phần |
| ClamAV, YARA, cập nhật chữ ký | Có | Có | Chưa |
| Hạn mức, một gói Free | Có | Có | Chưa |
| Yêu cầu hỗ trợ | Có | Có | Chưa |
| Hết lỗi P0 | | | **Xong** trong mã nguồn, chờ thu hồi khóa PayPal |

**Không làm trong V1.0:** thanh toán, workspace, API key, trợ lý AI, học máy trong sản phẩm, CMS, CRM, đa ngôn ngữ. Trong đặc tả có hơn 200 mục, và làm tất cả cùng lúc sẽ không có phần nào dùng được.

Chi tiết từng chức năng: [cổng người dùng](USER_PORTAL_REQUIREMENTS.md), [cổng quản trị](ADMIN_PORTAL_REQUIREMENTS.md), [website](PUBLIC_WEBSITE_REQUIREMENTS.md).

Ký hiệu trạng thái: **Có** (đang chạy), **Một phần**, **Giả lập**, **Chưa**. Cột GĐ là giai đoạn trong [lộ trình](../01-kinh-doanh/DEVELOPMENT_ROADMAP.md).

## 1. Yêu cầu chức năng

### 1.1. Tài khoản và quyền

| Mã | Yêu cầu | Trạng thái | GĐ | Tiêu chí nghiệm thu |
|---|---|---|---|---|
| FR-01 | Đăng ký, đăng nhập, đăng xuất | Có | 1 | Tài khoản tự đăng ký luôn là người xem |
| FR-02 | Băm mật khẩu bằng scrypt | Chưa | 1 | Tài khoản cũ đăng nhập được và được nâng cấp băm |
| FR-03 | Khóa tạm khi đăng nhập sai nhiều lần | Có | 1 | Lần thứ 6 trong 5 phút bị từ chối với mã 429 |
| FR-04 | Người dùng chỉ thấy dữ liệu của mình | Có | 1 | A không đọc được phân tích, báo cáo, cách ly của B |
| FR-05 | Xác thực hai lớp cho quản trị viên | Chưa | 4 | Admin chưa bật MFA không vào được trang quản trị |

### 1.2. Tiếp nhận file

| Mã | Yêu cầu | Trạng thái | GĐ | Tiêu chí nghiệm thu |
|---|---|---|---|---|
| FR-10 | Tải file tối đa 10 MB | Một phần | 1 | File 11 MB bị chặn với mã 413, không đọc hết vào bộ nhớ |
| FR-11 | Nhận dạng loại file bằng magic bytes | Có | 2 | `.txt` chứa mã PE được nhận là PE và có cảnh báo lệch đuôi |
| FR-12 | Tính MD5, SHA-1, SHA-256 | Có | 2 | Khớp với `Get-FileHash` |
| FR-13 | Tra kết quả theo SHA-256 | Chưa | 2 | Chỉ trả kết quả thuộc quyền của người hỏi |
| FR-14 | Hạn mức theo ngày | Chưa | 4 | Vượt hạn mức thì bị từ chối và báo giờ được dùng lại |
| FR-15 | Phân tích lại khi engine cập nhật | Chưa | 2 | Có lịch sử hai lần chạy kèm phiên bản |

### 1.3. Engine phát hiện

| Mã | Yêu cầu | Trạng thái | GĐ | Tiêu chí nghiệm thu |
|---|---|---|---|---|
| FR-20 | Giao diện engine thống nhất | Chưa | 2 | Mọi engine trả cùng một schema |
| FR-21 | Quét bằng ClamAV | Chưa | 2 | EICAR được nhận diện, hiện đúng tên chữ ký |
| FR-22 | Cập nhật chữ ký bằng FreshClam | Chưa | 2 | Hiện phiên bản và tuổi dữ liệu, cảnh báo khi quá 3 ngày |
| FR-23 | Quét bằng YARA | Chưa | 2 | Hiện tên luật, mức độ, vị trí khớp |
| FR-24 | Phân tích PE | Chưa | 2 | Hiện section, import, export, chữ ký số |
| FR-25 | Đối chiếu hash với danh sách nội bộ | Chưa | 2 | Có danh sách chặn và danh sách tin cậy |
| FR-26 | Entropy toàn file và từng section | Chưa | 3 | Khớp giá trị tính tay trên file chuẩn |
| FR-27 | Thống kê phân bố byte | Chưa | 3 | Có biểu đồ và so sánh theo loại file |
| FR-28 | So sánh tương đồng | Chưa | 3 | Hai bản sửa nhẹ của cùng file xếp gần nhau |
| FR-29 | Chấm điểm có giải thích | Một phần | 3 | Hiện đóng góp của từng tín hiệu, cộng lại đúng điểm cuối |
| FR-30 | Phân loại bằng học máy | Chưa | 5 | Hiện phiên bản mô hình và đặc trưng chính |
| FR-31 | Nhập báo cáo sandbox | Một phần | 5 | Đọc được ít nhất một định dạng có tài liệu công khai |

### 1.4. Kết quả và điều tra

| Mã | Yêu cầu | Trạng thái | GĐ | Tiêu chí nghiệm thu |
|---|---|---|---|---|
| FR-40 | Trích xuất IOC | Một phần | 2 | Có IPv6, file 10 MB xử lý dưới 5 giây |
| FR-41 | Hiện URL dạng an toàn | Chưa | 2 | `hxxp://`, không bấm được |
| FR-42 | Xuất IOC ra JSON, CSV | Chưa | 2 | Mở CSV bằng Excel không chạy công thức |
| FR-43 | Báo cáo PDF đúng dữ liệu | Một phần | 1 | Đúng dấu tiếng Việt, cùng kết luận với giao diện |
| FR-44 | Cách ly và khôi phục | Một phần | 1 | Chỉ nhận `analysis_id`, không nhận đường dẫn |
| FR-45 | Ghi chú của chuyên viên | Chưa | 3 | Lưu người viết và thời điểm |
| FR-46 | Hồ sơ điều tra | Chưa | 7 | Gom nhiều phân tích vào một hồ sơ |
| FR-47 | Ánh xạ MITRE ATT&CK | Chưa | 5 | Mỗi kỹ thuật có dẫn chứng, ghi rõ quan sát hay suy luận |

### 1.5. Học tập và quản trị

| Mã | Yêu cầu | Trạng thái | GĐ | Tiêu chí nghiệm thu |
|---|---|---|---|---|
| FR-50 | Bài học, trắc nghiệm, tiến độ | Chưa | 6 | Hoàn thành một bài từ đầu đến cuối |
| FR-51 | Lớp học và bài tập | Chưa | 6 | Giảng viên chỉ thấy sinh viên lớp mình |
| FR-52 | Chế độ học tập và chuyên nghiệp | Chưa | 3 | Đổi chế độ không làm thay đổi kết quả |
| FR-60 | Trang trạng thái engine | Chưa | 2 | Thấy engine nào lỗi, từ lúc nào |
| FR-61 | Trang nhật ký kiểm toán | Có, thiếu lọc theo người dùng | 4 | Lọc theo người dùng, hành động, ngày |
| FR-62 | Tiếng Việt và tiếng Anh | Chưa | 6 | Không còn chuỗi viết cứng trong giao diện |

## 2. Yêu cầu phi chức năng

| Mã | Yêu cầu | Cách kiểm tra |
|---|---|---|
| NFR-01 | Không thực thi file tải lên | Kiểm thử bằng audit hook, đã có trong `tests/test_core.py` |
| NFR-02 | Tải lên trả lời trong 2 giây, phân tích chạy nền | Kiểm thử tải |
| NFR-03 | Mỗi engine có thời gian chờ tối đa và giới hạn bộ nhớ | Engine giả ngủ quá hạn phải bị dừng |
| NFR-04 | Một engine lỗi không làm hỏng cả lượt phân tích | Tắt ClamAV rồi phân tích |
| NFR-05 | Không có bí mật trong Git | Quét bí mật trong CI |
| NFR-06 | Khôi phục được từ bản sao lưu | Diễn tập trên môi trường thử |
| NFR-07 | Giao diện dùng được ở bề rộng 375 px, có thể tắt chuyển động | Kiểm tra trình duyệt |

## 3. Trạng thái của một lượt phân tích

```mermaid
stateDiagram-v2
    [*] --> queued
    queued --> running
    queued --> cancelled
    running --> completed
    running --> partial: Có engine lỗi
    running --> failed: Không engine nào chạy được
    running --> queued: Worker dừng đột ngột, còn lượt thử lại
    completed --> [*]
    partial --> [*]
    failed --> [*]
    cancelled --> [*]
```

## 4. Schema kết quả chung của engine

```json
{
  "engine": "clamav",
  "engine_version": "...",
  "data_version": "...",
  "status": "ok | error | timeout | skipped",
  "started_at": "2026-12-30T07:00:00Z",
  "duration_ms": 120,
  "score": 1.0,
  "confidence": "high | medium | low",
  "evidence": [
    {
      "id": "clamav:Eicar-Signature",
      "group": "known_malware",
      "title": "Khớp chữ ký EICAR",
      "severity": "critical",
      "location": {"offset": 0, "line": null, "section": null},
      "explanation": "...",
      "limitation": "..."
    }
  ],
  "error": null
}
```

`score` nằm trong khoảng 0 đến 1, và là `null` khi `status` khác `ok`. Trường `group` dùng để tránh cộng trùng bằng chứng (xem [mô hình toán học](../03-ky-thuat/MATHEMATICAL_MODEL.md)).

## 5. API

Xem [đặc tả API](../03-ky-thuat/API_SPECIFICATION.md).
