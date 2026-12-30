# Mô hình toán học

## 1. Shannon Entropy

$$H(X) = -\sum_{x=0}^{255} p(x)\log_2 p(x), \qquad p(x) = \frac{\text{số lần byte } x \text{ xuất hiện}}{n}$$

Quy ước $0\log_2 0 = 0$. Kết quả nằm trong khoảng 0 đến 8 bit/byte.

### Giá trị để kiểm tra cài đặt

| Dữ liệu | Entropy |
|---|---|
| `AAAA` | 0 |
| `AABB` | 1 |
| Đủ 256 giá trị byte, mỗi giá trị một lần | 8 |

### Giá trị đo trên file của dự án

| File | Entropy |
|---|---|
| `server.py` | 4,69 |
| `static/index.html` | 5,04 |
| `notepad.exe` | 6,48 |
| Hai file 7z trong `quarantine/` (539 và 295 byte) | 7,51 và 6,99 |

Hai file 7z được mã hóa mà entropy vẫn dưới 8, vì chúng quá ngắn. Mô phỏng dữ liệu ngẫu nhiên hoàn toàn cho thấy rõ điều này:

| Số byte | 64 | 256 | 1.024 | 4.096 | 65.536 |
|---|---|---|---|---|---|
| Entropy trung bình đo được | 5,76 | 7,17 | 7,81 | 7,95 | 8,00 |

**Quy tắc rút ra:** không dùng một ngưỡng cố định cho mọi kích thước. Vùng nhỏ hơn 1 KB không kết luận bằng entropy. Biểu đồ entropy theo vị trí dùng cửa sổ 4 KB, bước 2 KB.

Entropy cao **không** đồng nghĩa mã độc: ZIP, JPEG, DOCX đều cao. Tín hiệu có ý nghĩa là cao hơn bình thường **so với cùng loại file**.

## 2. Thống kê phân bố byte

Với tần suất quan sát $O_i$ của từng giá trị byte $i$:

$$\bar{x} = \frac{1}{n}\sum_{i=0}^{255} i\,O_i, \qquad s^2 = \frac{1}{n}\sum_{i=0}^{255} O_i (i-\bar{x})^2$$

$$\chi^2 = \sum_{i=0}^{255} \frac{(O_i - E_i)^2}{E_i}$$

- So với phân bố đều ($E_i = n/256$): phân biệt dữ liệu ngẫu nhiên với dữ liệu nén. Chỉ dùng khi $E_i \ge 5$, tức $n \ge 1280$ byte.
- $\chi^2$ tăng theo $n$, nên không so trực tiếp hai file khác kích thước. Dùng dạng chuẩn hóa $\chi^2/n$.
- So với phân bố tham chiếu của cùng loại file: dùng khoảng cách Jensen–Shannon, vì luôn nằm trong 0 đến 1 và không lỗi khi có tần suất bằng 0:

$$JSD(P\|Q) = H\!\left(\tfrac{P+Q}{2}\right) - \tfrac{H(P)+H(Q)}{2}$$

### Chuyển thành điểm tín hiệu

Điểm bất thường là thứ hạng phần trăm của giá trị đo được trong tập tham chiếu file sạch **cùng loại**. Dưới phân vị 95 thì điểm 0, từ 95 đến 100 tăng tuyến tính tới 1:

$$S_{stat} = \max\left(0,\ \frac{F_{type}(v) - 0{,}95}{0{,}05}\right)$$

Loại file chưa có ít nhất 200 mẫu tham chiếu thì engine trả `skipped`.

## 3. Độ tương đồng

| Phương pháp | Áp dụng trên | Trả lời câu hỏi |
|---|---|---|
| Jaccard: $J(A,B) = \frac{\lvert A\cap B\rvert}{\lvert A\cup B\rvert}$ | Tập hàm import, tập chuỗi | Hai file dùng chung bao nhiêu thành phần? |
| Cosine: $\cos\theta = \frac{a\cdot b}{\lVert a\rVert\lVert b\rVert}$ | Histogram byte, vector đặc trưng | Phân bố có giống nhau không? |
| Fuzzy hash | Nội dung file | Có phải bản sửa nhẹ của file kia không? |

Jaccard trên tập quá nhỏ dễ đánh lừa: hai file cùng chỉ import `LoadLibrary` và `GetProcAddress` cho $J = 1$. Chỉ tính khi mỗi tập có từ 10 phần tử.

Tương đồng dùng để gom nhóm và gợi ý điều tra. Nó chỉ góp điểm khi file kia đã được xác minh là mã độc.

## 4. Điểm rủi ro

### 4.1. Vấn đề của công thức ban đầu

$$R = 100\cdot\frac{\sum w_i S_i}{\sum w_i}$$

Với trọng số đề xuất, file chỉ khớp chữ ký ClamAV ($S=1$, các tín hiệu khác bằng 0) được **30 điểm**. Một mã độc đã biết chắc chắn lại bị xếp "đáng ngờ". Trung bình có trọng số làm loãng bằng chứng mạnh, nên cần thêm ba quy tắc.

### 4.2. Công thức đề xuất

**Bước 1. Gom bằng chứng tương quan.** Trong mỗi nhóm $g$, chỉ lấy giá trị cao nhất:

$$S_g = \max_{e \in g} S_e$$

Ví dụ: ClamAV và danh sách hash nội bộ cùng nhận ra một file thì thuộc cùng nhóm `known_malware` và chỉ tính một lần.

**Bước 2. Chỉ tính engine chạy thành công.** Gọi $K$ là tập engine được bật và áp dụng được cho loại file, $OK \subseteq K$ là tập chạy thành công:

$$R_0 = 100\cdot\frac{\sum_{i\in OK} w_i S_i}{\sum_{i\in OK} w_i}, \qquad C = \frac{\sum_{i\in OK} w_i}{\sum_{i\in K} w_i}$$

$C$ là **độ bao phủ**, luôn hiện cạnh điểm.

**Bước 3. Điểm sàn cho bằng chứng tin cậy cao:**

$$R = \max(R_0,\ F)$$

| Bằng chứng | Điểm sàn $F$ |
|---|---|
| Khớp chữ ký mã độc hoặc hash đã xác minh | 90 |
| Luật YARA mức nghiêm trọng, đã qua kiểm định báo nhầm | 70 |
| Không có | 0 |

### 4.3. Trọng số khởi đầu

| Nhóm | Chữ ký | YARA | Phân tích tĩnh | Học máy | Tình báo | Thống kê |
|---|---|---|---|---|---|---|
| $w$ | 30 | 20 | 15 | 15 | 15 | 5 |

Đây là giả thuyết, chưa có dữ liệu ủng hộ.

### 4.4. Ví dụ tính tay

**A. Khớp chữ ký ClamAV, các engine khác không thấy gì.** $R_0 = 30$, $F = 90$, nên $R = 90$: Malicious.

**B. ClamAV lỗi, chưa bật học máy và tình báo.** YARA 0,6; phân tích tĩnh 0,5; thống kê 0,8.

$$R_0 = 100\cdot\frac{20(0{,}6)+15(0{,}5)+5(0{,}8)}{40} = 58{,}75, \qquad C = \frac{40}{70} = 57\%$$

Kết luận: High Risk, trạng thái `partial`, kèm ghi chú "ClamAV không chạy được".

**C. ClamAV lỗi, các engine còn lại bằng 0.** $R = 0$ và $C = 57\%$. Kết luận là **Inconclusive**, không phải "không phát hiện".

### 4.5. Kết luận

| Điều kiện, xét từ trên xuống | Kết luận |
|---|---|
| Không engine nào chạy được | Analysis Failed |
| $R \ge 85$ | Malicious |
| $R > 50$ | High Risk |
| $R > 20$ | Suspicious |
| $C < 70\%$ | Inconclusive |
| $R > 0$ | Low Risk |
| $R = 0$ | No Threat Detected |

Ngưỡng 20 và 50 giữ như hiện tại để lịch sử không đổi nghĩa. Điểm **không phải xác suất** và giao diện không được ghi "85% là mã độc".

### 4.6. Giải thích điểm

Đóng góp của tín hiệu $i$ là $100\, w_i S_i / \sum_{OK} w$. Tổng các đóng góp cộng phần nâng lên do điểm sàn phải bằng đúng điểm cuối. Đây là một kiểm thử bắt buộc.

## 5. Hiệu chỉnh

1. Chia dữ liệu có nhãn thành phần hiệu chỉnh và phần kiểm tra cuối. Phần kiểm tra cuối chỉ dùng một lần.
2. Học trọng số bằng hồi quy logistic có ràng buộc không âm trên các $S_i$.
3. So với trọng số khởi đầu bằng PR-AUC. Chỉ thay khi khoảng tin cậy của chênh lệch không chứa 0.
4. Chọn ngưỡng theo tỷ lệ báo nhầm chấp nhận được, không theo F1.
5. Mỗi bộ trọng số có `scoring_version`.

## 6. Thiết kế thực nghiệm

| Mô hình | Thành phần |
|---|---|
| M1 | ClamAV |
| M2 | ClamAV và YARA |
| M3 | Phân tích tĩnh và thống kê |
| M4 | Học máy |
| M5 | Kết hợp tất cả |
| M0 | Bộ luật regex hiện tại, làm mốc so sánh |

Giả thuyết: ở cùng tỷ lệ báo nhầm, M5 bỏ sót ít hơn M1.

**Vấn đề dữ liệu cần giải quyết trước.** M1, M2, M3 cần file thật, còn EMBER2024 chỉ có đặc trưng. Hai hướng:

- **Hướng A, khuyến nghị cho đồ án:** so sánh M4 trên tập đặc trưng công khai. So sánh M0 đến M3 và M5 trên tập nhỏ gồm file sạch và file kiểm thử vô hại.
- **Hướng B:** xin quyền dùng mẫu thật trong phòng lab cách ly của trường, có giảng viên phụ trách. Không tải mẫu thật về máy cá nhân.

Kết luận của hướng A phải ghi rõ hai phần dùng hai tập dữ liệu khác nhau nên không so trực tiếp với nhau.

**Đo lường:** precision, recall, F1, PR-AUC, ROC-AUC, tỷ lệ báo nhầm, tỷ lệ bỏ sót, thời gian p50/p95, RAM tối đa. Khoảng tin cậy 95% bằng bootstrap. So sánh từng cặp mô hình trên cùng file bằng kiểm định McNemar, có hiệu chỉnh Holm.

**Cỡ mẫu:** nếu không có báo nhầm nào trong $n$ file sạch, cận trên 95% của tỷ lệ báo nhầm xấp xỉ $3/n$. Muốn khẳng định dưới 0,1% cần khoảng 3.000 file sạch. Phép đo 200 file hiện tại chưa đủ cho khẳng định đó.
