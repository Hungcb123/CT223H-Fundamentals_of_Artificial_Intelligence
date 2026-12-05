# Báo cáo đồ án hai project (BreaKHis & Route Stanford)

Mở **BAN_NHAP_BAO_CAO_AI.docx** bằng Microsoft Word để xem, điền tên giảng viên hướng dẫn (và bổ sung thành viên nhóm nếu có), rồi nhấn **Update Field (F9)** trên Mục lục để cập nhật số trang. Báo cáo gồm 7 chương bằng tiếng Việt, 12 bảng số liệu có đánh số và 14 hình minh họa đầy đủ (4 hình BreaKHis + 10 hình Route Stanford).

## Các file chính

- `BAN_NHAP_BAO_CAO_AI.docx`: bản Word hoàn chỉnh gồm trang bìa, mục lục tự động, danh mục hình, danh mục bảng, 7 chương nội dung, 14 mục tài liệu tham khảo và 3 phụ lục.
- `BAN_NHAP_BAO_CAO_AI.md`: bản Markdown đã điền đầy đủ bảng và liên kết hình để đọc nhanh.
- `NOI_DUNG_BAO_CAO.md`: bản nguồn nội dung; các marker bảng/tham khảo do script thay thế tự động từ CSV/JSON.
- `hinh_breakhis/`: 4 hình biểu đồ khoa học của phần BreaKHis.
- `hinh_stanford/`: 10 hình bản đồ, sơ đồ mô hình trạng thái, phân rã hiệu năng UCS vs A* và kết quả kiểm thử tự động của phần Route Stanford.
- `bang_so_lieu/`: toàn bộ dữ liệu CSV/JSON đối chiếu của cả BreaKHis (metrics, siêu tham số, kiểm kê kiến trúc 9 model, tham số từng pha gradual) và Route Stanford (`stanford_hieu_nang.csv`, `stanford_kiem_thu.csv`, `stanford_tuyen_duong.json`).
- `chay_thuc_nghiem_stanford.py`: chạy thực nghiệm lặp 10 lần trên bản đồ Stanford, chạy `grader.py` (36 ca kiểm thử) và sinh tự động toàn bộ 10 hình trong `hinh_stanford/`.
- `bo_sung_kien_truc.py`: giải thích quy ước đếm tham số, mã định danh `timm`, chi tiết stage/block và bảng tham số từng pha.
- `kiem_ke_kien_truc.py`: đếm tham số và đối chiếu tên/kích thước tensor với checkpoint đã lưu.
- `tao_bao_cao.py`: dựng lại tệp Word, Markdown hoàn chỉnh và đồng bộ bảng/hình.

## Dựng lại báo cáo từ mã nguồn

Chạy từ thư mục gốc của repo:

```bash
python3 CT239H/BAO_CAO_AI/chay_thuc_nghiem_stanford.py
python3 CT239H/BAO_CAO_AI/tao_bao_cao.py
```

## Phần thông tin cá nhân cần kiểm tra trước khi nộp

- Điền tên **Giảng viên hướng dẫn** trên trang bìa và Phụ lục C.
- Kiểm tra danh sách thành viên **Nhóm 02** (đã điền sẵn `Cao Tường Hưng — MSSV: B2303873`; bổ sung các thành viên còn lại nếu làm theo nhóm nhiều người).
- Bấm chuột phải vào **Mục lục** trong Word → **Update Field** → **Update entire table** trước khi xuất PDF nộp bài.
