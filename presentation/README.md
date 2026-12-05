# Web quay clip CT223H

Mở `start.cmd` trên Windows. Script dùng Python để chạy web và mở trình duyệt tại [127.0.0.1:8765](http://127.0.0.1:8765/). Giữ cửa sổ lệnh trong lúc quay. Web đã kiểm tra với Python 3.11 và dùng thư viện chuẩn.

Nếu chạy bằng PowerShell, đứng tại thư mục gốc của repo và nhập:

```powershell
python .\presentation\serve.py --open
```

Có thể thêm `--port 8766` nếu cổng mặc định đang dùng.

| Project | Thao tác demo |
| --- | --- |
| BreaKHis | Chọn một ảnh mẫu hoặc tải PNG/JPEG, chọn ResNet-50 nhị phân hoặc 8 lớp và bấm **Chạy phân loại ảnh**. Demo bên dưới đổi ca test, mô hình và độ phóng đại để xem cách gộp xác suất theo bệnh nhân. |
| Route Planning | Mở **Xem toàn bộ câu hỏi**, chọn một câu và bấm **Chạy code** hoặc **Xem đáp án**. Các tuyến theo báo cáo và theo mã nguồn đều có trong bộ câu hỏi. |
| Logic | Mở **Xem toàn bộ câu hỏi**. Mở một câu lập trình để chạy công thức, suy luận hoặc parser kèm grader. Các câu tự luận 6 và 7 có đáp án theo PDF. |

Dùng thanh bên để chuyển trang hoặc dùng **← / →**, **0–3** khi đang ngoài ô nhập liệu. Có thể dùng **F11** trên Chrome hoặc Edge để ẩn thanh công cụ trình duyệt. Trang tổng quan có mục **Kiến thức đã học**. Mỗi project có mục **Gợi ý lời dẫn**.

## Dữ liệu và mã chạy demo

- **BreaKHis** dùng hàm dự đoán trong `../Project_UngThuVu/app.py`, môi trường `.venv` của dự án đó và hai checkpoint ResNet-50 trong `models/`. Bộ ảnh mẫu dùng `test_app_8_lop/`. Demo theo bệnh nhân đọc `breakhis-cases.json` trích từ hồ sơ baseline và tính lại trung bình trên lựa chọn hiện tại.
- **Route Planning** tái tạo đồ thị từ `route/readableStanfordMap.txt` rồi gọi các lớp trong `route/submission.py` và `route/util.py`. `route/mapUtil.py` chỉ cần nạp `osmium` khi đọc trực tiếp dữ liệu PBF.
- **Logic** gọi `Logic/submission.py`, `Logic/logic.py` và `Logic/nlparser.py`. Nút **Chạy code** cũng khởi chạy các ca tương ứng của `Logic/grader.py`, dùng bộ bản mẫu trong `Logic/models/`.
