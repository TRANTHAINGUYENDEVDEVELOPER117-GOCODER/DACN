# Lộ trình phát triển

Không ghi thời lượng vì phụ thuộc số người và thời gian mỗi tuần. Mỗi giai đoạn chỉ kết thúc khi đạt **cổng nghiệm thu**.

```mermaid
flowchart LR
    P1[1. Sửa nền móng] --> P2[2. Engine lõi]
    P2 --> P3[3. Toán học]
    P3 --> P4[4. Beta công khai]
    P2 --> P5[5. Học máy]
    P3 --> P6[6. Học thuật]
    P4 --> P6
    P4 --> P7[7. Kinh doanh]
```

## Bốn phiên bản phát hành

| Phiên bản | Gồm | Ai dùng được | Cổng nghiệm thu |
|---|---|---|---|
| **V1.0 MVP** | GĐ 1, GĐ 2, hai cổng, hạn mức, hỗ trợ | Nhóm và một lớp học, trong mạng nội bộ | [Tiêu chí V1.0](../04-van-hanh/TEST_PLAN.md#6-tiêu-chí-phát-hành) |
| **V1.5 Beta** | GĐ 3, GĐ 4, website, phân tích email | Người dùng thật, miễn phí | Đủ điều kiện [triển khai](../04-van-hanh/DEPLOYMENT_PLAN.md) |
| **V2.0 Thương mại** | Gói, thanh toán, workspace, API | Khách trả tiền | Có tư cách kinh doanh, có khách đồng ý trả |
| **V3.0 Mở rộng** | GĐ 5 trong sản phẩm, GĐ 6, trợ lý AI | Trường học, tổ chức | Có nhu cầu đã kiểm chứng |

**Khác với đề xuất ban đầu:** nghiên cứu học máy (GĐ 5) nên chạy song song từ sớm nếu dùng cho đồ án, nhưng chỉ đưa vào sản phẩm ở V3.0.

**Đã xong của V1.0:** hai cổng giao diện, phân quyền theo cổng, lịch sử, chi tiết, nhật ký, tài khoản.

**Lỗi P0:** đã sửa trong mã nguồn, còn chờ thu hồi khóa PayPal.

**Lỗi bảo mật P1:** đã xong T12 đến T15, T17 cũng đã xong, còn T11, T16, T19.

**Bộ phát hiện (30/12/2026):** đã có khung engine, PE, YARA-X, thống kê, hash nội bộ và ClamAV. Phần gọi abuse.ch đã viết nhưng mới thử với phản hồi giả lập.

**Hạ tầng (30/12/2026):** đã có hàng đợi, worker, PostgreSQL, Docker Compose, giám sát, sao lưu. Chưa triển khai lên VPS thật.

**Thứ tự tiếp theo:** tách tiến trình con cho engine, rồi hạn mức, cuối cùng là hỗ trợ.

## Các giai đoạn kỹ thuật

| GĐ | Mục tiêu | Kết quả | Cổng nghiệm thu |
|---|---|---|---|
| 1 | An toàn và gọn | Hết lỗi P0, tách PayPal, chia module, PDF đúng | Kiểm thử cũ đạt, thêm kiểm thử cho S1 đến S15 và F1 đến F6 |
| 2 | Phát hiện thật | ClamAV, YARA, PE, hash, IOC nhanh | Nhận diện EICAR. Tắt ClamAV thì không báo sạch |
| 3 | Giải thích được | Entropy, thống kê, tương đồng, điểm mới | Đóng góp cộng đúng bằng điểm cuối. Có báo cáo thực nghiệm M0 đến M3 |
| 4 | Dùng công khai | Worker, hàng đợi, PostgreSQL, Docker, giám sát | Đủ danh sách điều kiện trong [kế hoạch triển khai](../04-van-hanh/DEPLOYMENT_PLAN.md) |
| 5 | Nghiên cứu học máy | Mô hình, đánh giá, giải thích | Bốn điều kiện trong [kế hoạch ML](../03-ky-thuat/MACHINE_LEARNING_PLAN.md) |
| 6 | Dạy và học | Bài học, lab, lớp học | Một lớp thật dùng hết một bài |
| 7 | Mở rộng | Workspace, API, gói thuê bao | Có khách hàng thử nghiệm |

## Cắt phạm vi theo mục đích

**Chỉ để bảo vệ đồ án:** làm giai đoạn 1, 2, 3 và phần huấn luyện của giai đoạn 5. Đây là phần có đóng góp nghiên cứu. Demo trên máy cá nhân, không cần triển khai công khai.

**Muốn phục vụ cộng đồng:** thêm giai đoạn 4, rồi mới đến 6.

Giai đoạn 7 chỉ nên bắt đầu khi có người thật sự cần. Đặc tả gốc gộp công việc của nhiều sản phẩm, làm cùng lúc sẽ không phần nào xong.

## Thứ tự bên trong giai đoạn 2

1. Schema engine và bộ điều phối, bọc luật văn bản hiện có thành engine đầu tiên.
2. Hash và IOC, vì chỉ sửa mã có sẵn.
3. Phân tích PE.
4. YARA.
5. ClamAV và FreshClam.
6. Trang kết quả theo engine.

ClamAV đứng sau vì cần Docker, còn các bước trước chạy được ngay trên Windows.

## Rủi ro

| Rủi ro | Dấu hiệu sớm | Ứng phó |
|---|---|---|
| Phạm vi quá lớn | Hai giai đoạn cùng dở dang | Không mở giai đoạn mới khi chưa qua cổng |
| Máy yếu không chạy nổi ClamAV | Container bị dừng vì thiếu RAM | Dùng cấu hình tiết kiệm RAM, hoặc quét theo lô |
| Thiếu mẫu độc để đánh giá | Không tính được recall | Dùng tập đặc trưng công khai, ghi rõ giới hạn |
| Windows Defender xóa mẫu | File biến mất khi kiểm thử | Xử lý trong container, không tắt Defender |
| Thư viện chưa hỗ trợ Python 3.13 | Lỗi khi cài | Ghim phiên bản Python trong Docker |
| Nhà cung cấp khóa máy chủ | Thông báo vi phạm | Xin phép trước bằng văn bản |
