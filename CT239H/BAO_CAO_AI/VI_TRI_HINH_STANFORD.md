# Danh mục và nguồn tạo 10 hình Route Stanford

Toàn bộ 10 hình đã được sinh tự động và lưu tại `hinh_stanford/`, chèn trực tiếp vào báo cáo Word 7 chương.

| Số hình | Tên file | Nội dung |
| --- | --- | --- |
| 5.1 | 05_01_ban_do_stanford.png | Bản đồ Stanford tổng thể |
| 5.2 | 05_02_grid_city.png | Sơ đồ Grid City |
| 5.3 | 05_03_trang_thai_waypoints.png | Sơ đồ trạng thái waypoint |
| 6.1 | 06_01_duong_di_theo_tag.png | Tuyến theo tag ở cấu hình hiện tại |
| 6.2 | 06_02_kich_ban_thao_luan_mo_hinh.png | Kịch bản thảo luận giới hạn mô hình hóa |
| 6.3 | 06_03_duong_di_waypoints.png | Tuyến ghé hai waypoint |
| 6.4 | 06_04_so_sanh_ucs_straightline.png | So sánh không gian duyệt UCS và A* StraightLine |
| 6.5 | 06_05_so_sanh_ucs_nowaypoints.png | So sánh không gian duyệt và thời gian UCS vs A* NoWaypoints |
| 6.6 | 06_06_so_trang_thai_mo_rong.png | Biểu đồ số trạng thái mở rộng |
| 6.7 | 06_07_ket_qua_grader.png | Kết quả kiểm thử tự động grader.py |

## Hình 5.1: Bản đồ Stanford tổng thể

Lưu tại `hinh_stanford/05_01_ban_do_stanford.png`.

```bash
python3 CT239H/BAO_CAO_AI/chay_thuc_nghiem_stanford.py
```

Biểu diễn 8.193 nút, 19.284 cung có hướng, 14 địa danh landmark và các điểm dịch vụ.


## Hình 5.2: Sơ đồ Grid City

Lưu tại `hinh_stanford/05_02_grid_city.png`.

```bash
python3 CT239H/BAO_CAO_AI/chay_thuc_nghiem_stanford.py
```

Minh họa (0,0), đích (3,3) và chi phí bước đi tính tại trạng thái trước khi di chuyển.


## Hình 5.3: Sơ đồ trạng thái waypoint

Lưu tại `hinh_stanford/05_03_trang_thai_waypoints.png`.

```bash
python3 CT239H/BAO_CAO_AI/chay_thuc_nghiem_stanford.py
```

Minh họa (v,R) và phép loại các tag đã ghé; không áp đặt thứ tự waypoint.


## Hình 6.1: Tuyến theo tag ở cấu hình hiện tại

Lưu tại `hinh_stanford/06_01_duong_di_theo_tag.png`.

```bash
python3 CT239H/BAO_CAO_AI/chay_thuc_nghiem_stanford.py
```

Điểm đầu Gates (5060846126), đích Hoover Tower (6477408381), chi phí 672,76 m.


## Hình 6.2: Kịch bản thảo luận giới hạn mô hình hóa

Lưu tại `hinh_stanford/06_02_kich_ban_thao_luan_mo_hinh.png`.

```bash
python3 CT239H/BAO_CAO_AI/chay_thuc_nghiem_stanford.py
```

Phân tích truy vấn amenity=parking_entrance (qua cọc chắn 5553140614) và amenity=food.


## Hình 6.3: Tuyến ghé hai waypoint

Lưu tại `hinh_stanford/06_03_duong_di_waypoints.png`.

```bash
python3 CT239H/BAO_CAO_AI/chay_thuc_nghiem_stanford.py
```

Thứ tự tối ưu: Gates → Oval → Memorial Church → Hoover Tower (1.274,26 m).


## Hình 6.4: So sánh không gian duyệt UCS và A* StraightLine

Lưu tại `hinh_stanford/06_04_so_sanh_ucs_straightline.png`.

```bash
python3 CT239H/BAO_CAO_AI/chay_thuc_nghiem_stanford.py
```

Đối chiếu 1.879 trạng thái của UCS với 175 trạng thái của A* StraightLine.


## Hình 6.5: So sánh không gian duyệt và thời gian UCS vs A* NoWaypoints

Lưu tại `hinh_stanford/06_05_so_sanh_ucs_nowaypoints.png`.

```bash
python3 CT239H/BAO_CAO_AI/chay_thuc_nghiem_stanford.py
```

Đối chiếu 12.209 vs 2.692 trạng thái và tách thời gian tiền xử lý khỏi thời gian tìm kiếm.


## Hình 6.6: Biểu đồ số trạng thái mở rộng

Lưu tại `hinh_stanford/06_06_so_trang_thai_mo_rong.png`.

```bash
python3 CT239H/BAO_CAO_AI/chay_thuc_nghiem_stanford.py
```

Tách riêng hai kịch bản có không gian trạng thái khác nhau.


## Hình 6.7: Kết quả kiểm thử tự động grader.py

Lưu tại `hinh_stanford/06_07_ket_qua_grader.png`.

```bash
python3 CT239H/BAO_CAO_AI/chay_thuc_nghiem_stanford.py
```

Tổng hợp 36 ca kiểm thử: 21/21 ca basic đạt 15,5/15,5 điểm và 13/13 ca hidden dưới ngưỡng timeout.
