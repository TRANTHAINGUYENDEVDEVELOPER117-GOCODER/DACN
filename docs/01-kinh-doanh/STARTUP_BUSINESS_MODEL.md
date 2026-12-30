# Mô hình kinh doanh

Tài liệu này không đưa ra số liệu thị trường hay giá bán, vì chưa có khảo sát. Những chỗ cần số thật đều được ghi rõ.

## 1. Tóm tắt trên một trang

| Mục | Nội dung | Mức chắc chắn |
|---|---|---|
| Vấn đề | Sinh viên và nhân viên IT nhận kết quả "độc hại" mà không hiểu vì sao | Giả thuyết |
| Khách hàng đầu tiên | Lớp học an toàn thông tin tại trường của nhóm | Dễ tiếp cận nhất |
| Giải pháp | Phân tích tĩnh có bằng chứng, giải thích bằng tiếng Việt, dữ liệu riêng tư | Đang chạy một phần |
| Khác biệt | Giải thích và giảng dạy, không phải tỷ lệ phát hiện | Giả thuyết |
| Kênh | Giảng viên, câu lạc bộ, báo cáo mẫu công khai | |
| Doanh thu | Gói cho lớp học, sau đó gói cá nhân chuyên nghiệp | Chưa kiểm chứng |
| Chi phí chính | Máy chủ đủ RAM cho ClamAV, công sức hỗ trợ | |
| Rủi ro lớn nhất | Người dùng miễn phí không chuyển thành khách trả tiền | |

**Không cạnh tranh trực tiếp với VirusTotal về phát hiện.** Dịch vụ đó tổng hợp hàng chục engine. BankSecure nên thắng ở phần học và hiểu.

## 2. Kiểm chứng trước khi xây

| Câu hỏi | Cách thử rẻ nhất | Đi tiếp khi |
|---|---|---|
| Sinh viên có dùng không? | Một lớp dùng miễn phí 4 tuần | Từ 40% sinh viên quay lại ở tuần 4 |
| Giảng viên có cần không? | Phỏng vấn 10 giảng viên | Từ 3 người đồng ý dùng trong môn học |
| Có ai trả tiền không? | Trang giá kèm nút đăng ký quan tâm | Từ 5 đơn vị đồng ý mức giá cụ thể |

Ngưỡng do nhóm tự đặt, có thể chỉnh trước khi thử, không chỉnh sau khi đã thấy kết quả.

## 3. Gói dịch vụ

| Gói | Dành cho | Quyền lợi | Mở bán |
|---|---|---|---|
| Free | Mọi người | Hạn mức ngày thấp, lưu lịch sử ngắn | V1.5 |
| Student | Sinh viên có email trường | Hạn mức cao hơn, báo cáo học thuật | V2.0 |
| Professional | Chuyên viên | Xuất IOC, hồ sơ điều tra, API | V2.0 |
| Education | Trường, lớp | Quản lý lớp, tính theo số sinh viên | V2.0, theo hợp đồng |
| Team, Enterprise | Tổ chức | Workspace, chính sách lưu dữ liệu | Khi có khách cụ thể |

Bắt đầu với **Free và Education**. Sáu gói cùng lúc làm khách khó chọn và tăng số tổ hợp phải kiểm thử.

## 4. Chỉ số

| Chỉ số | Định nghĩa | Hiện tính được? |
|---|---|---|
| Người dùng mới | Tài khoản tạo trong kỳ | Có |
| Người dùng đã đăng nhập | Số tài khoản khác nhau đăng nhập thành công trong kỳ | Có |
| Tỷ lệ kích hoạt | Người có ít nhất 1 lượt phân tích trong 7 ngày đầu / người đăng ký | Có dữ liệu, chưa hiện |
| MRR | Tổng giá trị thuê bao đang hoạt động quy về tháng, sau giảm giá, chưa gồm thuế và khoản thu một lần | Không |
| ARR | MRR × 12 | Không |
| Tỷ lệ chuyển đổi | Khách trả phí / người dùng **đã kích hoạt** | Không |
| Tỷ lệ hủy tháng | Khách hủy trong tháng / khách trả phí đầu tháng | Không |
| Chi phí mỗi lượt | Chi phí phân bổ cho phân tích / số lượt hoàn tất | Không |
| Tỷ lệ hoàn tất | Lượt xong / lượt đã tạo | Không, vì lượt lỗi chưa được lưu |

Mẫu số của tỷ lệ chuyển đổi là người đã kích hoạt. Nếu tính trên mọi tài khoản, đăng ký ảo sẽ làm sai con số. Trang quản trị chỉ hiện chỉ số có dữ liệu thật.

## 5. Chi phí và điểm hòa vốn

$$c = \frac{\text{chi phí máy chủ phân bổ}}{\text{số lượt}} + \text{phí API mỗi lượt} + \text{lưu trữ mỗi lượt}$$

$$\text{Số khách hòa vốn} = \left\lceil \frac{F + n_{free}\cdot q_{free}\cdot c}{P(1-f) - q_{paid}\cdot c} \right\rceil$$

$F$: chi phí cố định tháng. $P$: giá gói. $f$: phí cổng thanh toán. $q$: số lượt dùng mỗi tháng. $c$: chi phí **biến đổi** mỗi lượt (không gồm máy chủ cố định đã tính trong $F$, tránh tính hai lần).

Ví dụ với **số giả định, không phải báo giá**: $F$ = 1.000.000đ, 500 người miễn phí × 10 lượt × 20đ = 100.000đ, $P$ = 50.000đ, $f$ = 3%, khách trả phí dùng 100 lượt × 20đ = 2.000đ. Kết quả: 1.100.000 / 46.500 = 23,7, cần **24 khách**.

Để thay bằng số thật cần: báo giá máy chủ, thời gian worker trung bình, biểu phí cổng thanh toán.

## 6. Pháp lý

Phần này giúp chuẩn bị câu hỏi, không thay cho tư vấn của luật sư.

| Vấn đề | Điều đã tra được | Việc cần làm |
|---|---|---|
| Dữ liệu cá nhân | [Luật 91/2025/QH15](https://thuvienphapluat.vn/van-ban/Bo-may-hanh-chinh/Luat-Bao-ve-du-lieu-ca-nhan-2025-so-91-2025-QH15-625628.aspx) có hiệu lực từ 01/01/2026 | Lập chính sách, quy trình xóa và xuất dữ liệu trước khi mở đăng ký |
| Ưu đãi cho doanh nghiệp nhỏ và khởi nghiệp | Theo [KPMG](https://assets.kpmg.com/content/dam/kpmg/vn/pdf/2025/06/new-pdp-law-vi.pdf), được chọn thực hiện hay không một số nghĩa vụ trong 5 năm | **Có điều kiện loại trừ**, ví dụ khi kinh doanh dịch vụ xử lý dữ liệu. Phải đọc luật và nghị định hướng dẫn |
| Đăng ký kinh doanh | [MoMo](https://www.momo.vn/tin-tuc/thong-cao-bao-chi/momo-cap-nhat-moi-nhat-ve-giai-phap-nhan-tien-8587) dành tài khoản đối tác cho doanh nghiệp và hộ kinh doanh | Có tư cách kinh doanh trước khi làm thanh toán |
| Lưu mẫu mã độc | Chưa tra được quy định riêng | Hỏi luật sư và nhà cung cấp máy chủ |
| Nhãn hiệu | Tên "BankSecure" dễ gây hiểu nhầm là dịch vụ của ngân hàng | Tra cứu nhãn hiệu và cân nhắc tên trước khi mua tên miền |
| Dữ liệu bên thứ ba | [VirusTotal công khai không cho dùng thương mại](https://docs.virustotal.com/reference/getting-started) | Tắt khi bán dịch vụ, hoặc mua gói Premium |

## 7. Vận hành khi còn ít người

Một người có thể giữ mọi vai trò, nhưng nên có người thứ hai cho hai việc: duyệt luật phát hiện mới, và giữ quyền khôi phục hệ thống khi người kia vắng mặt.
