# Hệ thống thiết kế

Nguồn chuẩn là `static/app.css`. Khi tài liệu và mã khác nhau, sửa tài liệu theo mã.

## 1. Nguyên tắc

1. Mục trên menu và nút bấm nào cũng phải có chức năng thật.
2. Mức độ nguy hiểm luôn có chữ đi kèm, không chỉ dùng màu.
3. Không dùng biểu tượng trang trí. Chỉ thêm khi giúp nhận ra chức năng nhanh hơn chữ.
4. Chuyển động nằm ở nền và lúc chuyển trạng thái, luôn tắt được.
5. Lỗi phải nói điều gì xảy ra và làm gì tiếp.

## 2. Hai cổng

| | Người dùng | Quản trị |
|---|---|---|
| Ưu tiên | Một việc chính trên mỗi trang | Nhiều thông tin, lọc nhanh |
| Khung | `templates/layout.html` dùng chung | Như bên trái, thêm nhãn "Quản trị" |
| Nền chuyển động | Cao ở trang Phân tích | Thấp, để nhường chỗ cho bảng |
| Bảng | Dòng thoáng | Dòng thấp hơn |
| Chân trang | Có liên hệ | Không |

## 3. Màu

| Vai trò | Biến | Sáng | Tối |
|---|---|---|---|
| Nền | `--bg` | `#F3F5F9` | `#0B1120` |
| Bề mặt | `--surface` | `#FFFFFF` | `#111827` |
| Chữ | `--ink` | `#111827` | `#E7ECF2` |
| Chữ phụ | `--muted` | `#556070` | `#9DABBC` |
| Chính | `--accent` | `#2563EB` | `#7FB0FB` |
| Thanh bên | `--side` | `#0B1120` | `#080D19` |

Dùng màu của đặc tả cho nền, bề mặt và màu chính. Hai chỗ khác, có lý do:

- **Màu chính ở nền tối** sáng hơn `#2563EB`, vì màu gốc trên `#111827` khó đọc.
- **Màu biểu đồ** không dùng bộ đỏ, vàng, xanh trong đặc tả. Vàng `#F59E0B` và xanh lá `#10B981` có tương phản dưới 3:1 trên nền trắng (2,15 và 2,54). Bản tối của cặp đỏ và vàng mà tôi thử (`#EF4444`, `#D08700`) khó phân biệt với người mù màu. Bộ `--chart-*` hiện tại đạt các phép kiểm này ở nền tối.

## 4. Chữ

Inter cho giao diện, IBM Plex Mono cho hash và dữ liệu kỹ thuật. Cỡ gốc 15 px. Tiêu đề trang 2 rem ở cổng người dùng, 1,625 rem ở cổng quản trị.

Phông đang tải từ Google Fonts và Bootstrap từ jsDelivr. Trước khi công khai cần đưa về máy chủ để dùng được chính sách CSP chặt.

## 5. Thành phần

| Thành phần | Trạng thái | Vị trí |
|---|---|---|
| Nút, ô nhập, chọn, nhãn | Có | `.button`, `.input`, `.tag` |
| Bảng, bộ lọc, tìm kiếm, phân trang | Có | `.data`, `.filters`, `.pager` |
| Khung, số tổng, hai cột | Có | `.panel`, `.totals`, `.columns` |
| Biểu đồ cột chồng, thanh phân bố | Có | `overview.js`, có bảng thay thế |
| Hộp thoại xác nhận, thông báo | Có | `confirmDialog`, `showToast` |
| Trạng thái rỗng, lỗi | Có | `.empty` |
| Khung chờ (skeleton) | Chưa, đang dùng chữ "Đang tải..." | Khi có trang tải trên 1 giây |
| Tab | Chưa | Cùng trang kết quả nhiều engine |
| Ngăn kéo (drawer) | Chưa | Khi cần xem nhanh ticket |
| Đa ngôn ngữ | Chưa | Tách chuỗi trước khi có trên 30 trang |

## 6. Thuật ngữ

| Dùng | Không dùng | Lý do |
|---|---|---|
| Không phát hiện dấu hiệu | An toàn, Sạch | Không ai bảo đảm được |
| Dấu hiệu | Virus | Chưa chắc là virus |
| Chỉ dấu | IOC (khi viết cho sinh viên) | Dễ hiểu hơn |
| Chưa tích hợp, Chưa cấu hình | Offline | Phân biệt chưa có với đang hỏng |

## 7. Kiểm tra trước khi nhận trang mới

- [ ] Dùng được ở 375 px, không cuộn ngang cả trang
- [ ] Đọc được ở nền sáng và nền tối
- [ ] Dùng được bằng bàn phím, thấy rõ vị trí đang chọn
- [ ] Có trạng thái đang tải, rỗng, lỗi
- [ ] Dữ liệu người dùng đi qua `escapeHtml`
- [ ] Không có lỗi trong console
