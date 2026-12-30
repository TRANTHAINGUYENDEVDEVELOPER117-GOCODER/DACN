# Nguồn luật YARA

| Thư mục | Nguồn | Giấy phép |
|---|---|---|
| `banksecure/` | Viết riêng cho dự án này, không chép từ bộ luật nào | Theo giấy phép của dự án |

Muốn thêm bộ luật ngoài: tạo thư mục riêng, ghi nguồn, phiên bản và giấy phép vào bảng trên. Bộ [Yara-Rules/rules](https://github.com/Yara-Rules/rules) dùng GPLv2 nên cần xem điều kiện trước khi phân phối kèm sản phẩm.

Mỗi luật phải có `description`, `severity` (critical, high, medium, low) và `group`. Hai bằng chứng cùng `group` chỉ tính điểm một lần. Nhóm `known_malware` có điểm sàn 90, chỉ dùng cho mẫu nhận diện chính xác.
