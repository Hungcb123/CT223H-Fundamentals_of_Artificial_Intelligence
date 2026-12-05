# Biên bản kiểm tra báo cáo sau khi rà soát và hoàn thiện

- **Cấu trúc tổng thể**: 7 chương nội dung, 12 bảng đánh số (`Bảng 3.1` – `Bảng 6.2`), 14 hình minh họa (`Hình 2.1`, `4.1`–`4.3`, `5.1`–`5.3`, `6.1`–`6.7`), `Mục lục`, `Danh mục hình`, `Danh mục bảng`, 14 tài liệu tham khảo và 3 phụ lục.
- **Định dạng hình thức**:
  - Đã xóa dòng chữ `"Bản nháp"` trên header mọi trang Word, đổi thành `"CT223H • Báo cáo Nền tảng Trí tuệ nhân tạo"`.
  - Đã đồng bộ quy ước số tiếng Việt trên toàn bộ văn bản, bảng số liệu và nhãn biểu đồ: dấu chấm `.` phân cách hàng nghìn (`23.512.130`, `12.209`) và dấu phẩy `,` cho phần thập phân (`88,07%`, `0,3440`, `672,76 m`, `1.274,26 m`).
  - Đã cập nhật thông tin Trường Đại học Cần Thơ — Trường CNTT&TT, học phần `CT223H`, Học kỳ 1 năm học 2026–2027, Nhóm 02 (`Cao Tường Hưng — B2303873`).
- **Phần BreaKHis (Chương 2, 3, 4)**:
  - Đã bổ sung giải thích rõ thư viện `timm` (*PyTorch Image Models*) ở mục 2.2 và ý nghĩa chuỗi **Mã `timm`** (tên họ mô hình, quy mô, cấu hình patch/window, hậu tố `_tf` từ TensorFlow và độ phân giải đầu vào) ở mục 3.3.1.
  - Đã bổ sung trích dẫn bài báo gốc BreaKHis của Spanhol và cộng sự (*IEEE TBME*, 2016) vào tài liệu tham khảo `[1]`.
  - Khớp chính xác 10 bộ chỉ số loss/accuracy và bảng đếm tham số của 9 kiến trúc.
- **Phần Route Stanford (Chương 5, 6)**:
  - Đã chạy thực tế trên bản đồ `stanford.pbf` (`8.193` nút, `19.284` cung có hướng) và nhúng đủ **10/10 hình thật** vào Word (không còn khung chờ `[CHÈN HÌNH ...]`).
  - Đã bổ sung kịch bản thảo luận giới hạn mô hình hóa ở mục 6.2 dựa trên dữ liệu OSM thực tế (`amenity=parking_entrance` đi qua cọc chắn `5553140614` có `barrier=bollard, motor_vehicle=private`; và `amenity=food` chỉ có 4 điểm gắn nhãn trên toàn bản đồ).
  - Đã phân tích chuỗi nút thực tế của lộ trình 2 waypoint (`Gates → Oval → Memorial Church → Hoover Tower`, `1.274,26 m`, 77 nút, gồm cả đoạn đi vào và quay đầu tại nhánh `Memorial Church`).
  - Đã điền bảng hiệu năng đo lặp 10 lần (`Bảng 6.1`), tách riêng thời gian khởi tạo heuristic và thời gian tìm kiếm thuần túy, cùng kết quả kiểm thử 36 ca từ `grader.py` (`21/21` ca basic đạt `15,5/15,5` điểm, `13/13` ca hidden hoàn tất dưới ngưỡng timeout).
