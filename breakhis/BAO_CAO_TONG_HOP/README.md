# Bộ tài liệu làm báo cáo BreaKHis

**Hiện đã đủ 5 Warmup + 5 Gradual, có ResNet-50 gradual vừa tải về.**

Mở [BAO_CAO_TONG_HOP_TU_DAU_DEN_CUOI.md](BAO_CAO_TONG_HOP_TU_DAU_DEN_CUOI.md) trước.
Bản này trình bày từ dữ liệu → baseline → khảo sát 8 → chọn 5 → hai chiến lược
→ so sánh → thảo luận/giới hạn → nguồn số liệu, phù hợp làm nền để nhóm viết báo cáo.

## Đọc theo thứ tự

1. [Baseline: 4 checkpoint](tai_lieu/BAO_CAO_DANH_GIA_4_MO_HINH.md).
2. [Khảo sát 8 kiến trúc](tai_lieu/BAO_CAO_KHAO_SAT_8_MO_HINH_CU.md).
3. [Warmup: 5 mô hình](tai_lieu/BAO_CAO_5_MO_HINH_DONG_BANG_WARMUP.md).
4. [Gradual: 5 mô hình](tai_lieu/BAO_CAO_5_MO_HINH_DONG_BANG_THEO_LOP.md).
5. [So sánh hai chiến lược](tai_lieu/BAO_CAO_SO_SANH_DONG_BANG.md).
6. [Nguồn bài báo/phương pháp](tai_lieu/NGUON_GOC_BAI_BAO_VA_PHUONG_PHAP.md).
7. [Phụ lục kiến trúc baseline](tai_lieu/SO_SANH_KIEN_TRUC_RESNET50_VS_EFFICIENTNET_B3.md).

## Tra cứu để viết báo cáo

| Thư mục/file | Nội dung |
|---|---|
| tai_lieu/ | Các báo cáo đã cập nhật |
| bang_so_lieu/ | Metrics, chênh lệch, cấu hình, split, nguồn từng run |
| hinh_anh/ | Biểu đồ gốc và so sánh đủ 5 mô hình |
| ket_qua_goc/ | JSON/CSV/schedule/parquet/hình và prediction NPZ baseline |
| ma_nguon/ | Snapshot pipeline và scripts dựng báo cáo; notebook tái lập ResNet |
| GHI_CHU_CAP_NHAT.md | Thay đổi, giới hạn và phần chưa có dữ liệu |
| manifest_sha256.csv | Danh sách file và SHA-256 để kiểm tra gói |

Không sao chép trọng số/data ảnh vào gói viết báo cáo; xem checkpoint_index.csv
để tìm file .pt gốc trong repo. Gói và ZIP có thể chia sẻ độc lập để đọc tài liệu,
bảng và hình mà không cần môi trường train.

Phải ghi rõ **ResNet gradual complete_v1, bốn gradual khác legacy**. Không gộp
loss tốt nhất của một run với accuracy tốt nhất của run khác. Không dùng các
hình số liệu mô phỏng trong paper/ cũ cho kết quả thực nghiệm.

Các tài liệu/bảng/hình tổng hợp được tạo bởi build_report_bundle.py từ các nguồn
đã lưu; chỉnh nội dung báo cáo nên cập nhật script/template tương ứng nếu muốn
giữ khả năng dựng lại. Kết quả gốc trong repo không bị thay đổi.
