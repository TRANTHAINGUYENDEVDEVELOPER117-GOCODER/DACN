# Kế hoạch Machine Learning

Hiện trạng: **chưa có mô hình nào**. Giao diện cũ từng ghi "AI/ML" và "độ chính xác 99%", nội dung đó đã được gỡ vì không có căn cứ.

## 1. Phạm vi

Phân loại nhị phân file **PE** thành sạch hoặc độc hại, dựa trên đặc trưng tĩnh. Kết quả là một tín hiệu trong điểm rủi ro, không tự quyết định kết luận.

Ngoài phạm vi: nhận dạng họ mã độc, định dạng khác PE, tự học từ dữ liệu người dùng.

## 2. Dữ liệu

| Tập | Điều đã biết | Quyết định |
|---|---|---|
| [EMBER2024](https://arxiv.org/abs/2506.05074) | Hơn 3,2 triệu file, 6 định dạng, đa số là PE. Có đặc trưng, nhãn và tập thử thách 6.315 file độc từng qua mặt mọi engine trên VirusTotal | **Lựa chọn chính** |
| EMBER 2018 | Phiên bản cũ, nhiều nghiên cứu dùng | Dùng khi cần so với bài báo cũ |
| SOREL-20M | Chưa xác minh điều khoản | Chưa dùng |

EMBER2024 có gói `thrember` trích đặc trưng [dựa trên `pefile`](https://huggingface.co/datasets/joyce8/EMBER2024/blob/main/README.md), trùng với thư viện chọn cho engine PE. Giấy phép trên Hugging Face ghi Apache-2.0, cần đối chiếu với repo gốc trước khi dùng.

Bắt đầu với một phần nhỏ, lấy mẫu phân tầng theo thời gian và nhãn, vì máy cá nhân khó xử lý toàn bộ.

### Chia dữ liệu

```mermaid
flowchart LR
    A[Loại trùng theo SHA-256] --> B[Sắp theo thời gian]
    B --> C[Cũ nhất: train]
    B --> D[Ở giữa: validation]
    B --> E[Mới nhất: test]
    E --> F[Tập thử thách riêng]
```

Chia theo thời gian, không chia ngẫu nhiên, vì ngoài thực tế mô hình luôn phải đoán file mới hơn dữ liệu đã học.

### Phòng rò rỉ dữ liệu

- Loại trùng **trước** khi chia. Kiểm tra gần trùng bằng fuzzy hash nếu có.
- Mọi bước chuẩn hóa chỉ được `fit` trên train.
- Không dùng đặc trưng sinh ra từ nhãn, như số engine VirusTotal phát hiện.
- Kiểm tra đặc trưng mốc thời gian trong PE header vì có thể trùng với cách chia.

## 3. Đặc trưng

| Nhóm | Ví dụ |
|---|---|
| Tổng quát | Kích thước, số section, số import, số export |
| Entropy | Toàn file, lớn nhất, trung bình theo section |
| Phân bố byte | Histogram 256 giá trị |
| Chuỗi | Số lượng, độ dài trung bình, số URL, số đường dẫn |
| Header | Loại máy, subsystem, cờ DLL |
| Import | Băm tên thư viện và tên hàm vào vector cố định |
| Chữ ký số | Có hay không |

Dùng **một** hàm trích đặc trưng cho cả huấn luyện lẫn khi chạy thật. Có kiểm thử so hai đầu ra trên cùng file. Sai khác ở đây là lỗi rất khó phát hiện.

## 4. Mô hình

| Thứ tự | Mô hình | Vai trò |
|---|---|---|
| 1 | Luôn đoán lớp đa số | Mốc thấp nhất |
| 2 | Logistic Regression | Baseline |
| 3 | Decision Tree | Dễ giải thích khi trình bày |
| 4 | Random Forest | So sánh |
| 5 | LightGBM hoặc XGBoost | Ứng viên chính |
| 6 | Isolation Forest, chỉ học trên file sạch | Phát hiện bất thường, đánh giá riêng |

Chọn siêu tham số trên validation với ngân sách thử bằng nhau cho mỗi mô hình. Báo cáo trung bình của ít nhất 3 seed.

## 5. Đánh giá

- **Chỉ số chính:** recall tại tỷ lệ báo nhầm 0,1% và 1%. Accuracy dễ gây hiểu nhầm khi dữ liệu mất cân bằng.
- Chỉ số phụ: precision, F1, PR-AUC, ROC-AUC, ma trận nhầm lẫn, thời gian suy luận.
- Kết quả trên tập thử thách báo cáo **riêng**.
- Hiệu năng theo từng tháng của tập test để thấy mô hình cũ đi thế nào.
- Hiệu chuẩn bằng isotonic trên validation. Chỉ khi biểu đồ hiệu chuẩn đạt mới được gọi đầu ra là xác suất.

**Hệ quả của tỷ lệ gốc.** Giả sử 1% file tải lên là độc, recall 95%, báo nhầm 1%:

$$\text{Precision} = \frac{0{,}01\times0{,}95}{0{,}01\times0{,}95+0{,}99\times0{,}01} \approx 49\%$$

Nghĩa là một nửa cảnh báo sẽ sai. Đây là lý do học máy chỉ là một tín hiệu.

## 6. Đưa vào hệ thống

| Việc | Cách làm |
|---|---|
| Định dạng mô hình | Định dạng gốc của LightGBM hoặc ONNX. **Không nạp pickle** từ nguồn ngoài vì có thể chạy mã |
| Phiên bản | Lưu mã băm mô hình, phiên bản dữ liệu, commit, tham số, chỉ số |
| Chạy thử | Chạy song song, ghi kết quả nhưng chưa tính vào điểm |
| Quay lui | Đổi phiên bản đang dùng trong cấu hình |
| Theo dõi độ lệch | PSI của đặc trưng chính so với tập train, theo tuần |
| Giải thích | SHAP cho mô hình cây, hiện 5 đặc trưng đóng góp lớn nhất |

Giải thích SHAP cho biết mô hình dựa vào đâu, không chứng minh đó là nguyên nhân khiến file độc hại. Giao diện cần nói rõ điều này.

## 7. Dữ liệu người dùng

Mặc định không dùng. Nếu người dùng đồng ý, chỉ lấy vector đặc trưng, không lấy file. Nhãn phải được chuyên viên xác minh. Phản hồi chưa xác minh không bao giờ tự động vào huấn luyện, vì kẻ xấu có thể cố ý gửi nhãn sai.

## 8. Điều kiện hoàn thành

1. Chạy lại từ đầu bằng một lệnh cho cùng kết quả trong sai số đã nêu.
2. Mô hình chính tốt hơn Logistic Regression, khoảng tin cậy của chênh lệch không chứa 0.
3. Có model card ghi dữ liệu, giới hạn, chỉ số.
4. Đặc trưng lúc huấn luyện và lúc chạy khớp nhau.
