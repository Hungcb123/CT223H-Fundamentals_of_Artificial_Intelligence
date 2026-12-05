# Ghi chú cập nhật và mức độ bằng chứng

- Bổ sung ResNet-50 gradual complete_v1: 20 epoch, best epoch 11; loss 0,596927,
  image accuracy 0,690328, patient accuracy 0,769231.
- Đủ 5 Warmup + 5 Gradual. Đổi báo cáo gradual hiện hành sang tên 5 mô hình;
  tên 4 cũ chỉ là đường dẫn chuyển tiếp. Baseline 4 checkpoint vẫn giữ đúng phạm vi.
- Biểu đồ so sánh test và đường cong toàn nhóm đọc từ JSON/CSV, không hardcode metrics.
- Ghi rõ lịch legacy không mở hết backbone; không sửa dữ liệu lịch cũ.
- Giữ kết quả ResNet/EVA02/MobileNet không cải thiện; bỏ khẳng định thắng tuyệt đối,
  cải thiện calibration, loại bỏ gradient shock và p-value không có phép kiểm định.
- Khảo sát 8: phần còn lưu là biểu đồ/ghi chép, các số validation làm tròn không
  được dùng như metrics test thô. CAFormer Warmup thiếu config gốc, dùng template
  chỉ để tham khảo cấu hình và ghi nguồn cụ thể.
- Sửa nguồn CAFormer thành MetaFormer Baselines for Vision, TPAMI 2024.
- Không dùng PDF/hình paper/ cũ làm kết quả thật: script nguồn công khai ghi đó
  là số liệu mô phỏng. Không dùng test marker ước lượng từ script phục dựng
  plot_training_curves.py để thay JSON đánh giá baseline.
- Gói có báo cáo, hình, bảng và kết quả gốc dung lượng nhỏ. Checkpoint .pt và data
  ảnh ở nguyên nơi cũ trong repo; checkpoint_index.csv có đường dẫn và kích thước.
- Chưa có prediction từng ảnh/BN cho nhóm 5 trong kết quả đã tải. Không tạo confusion
  matrix, F1, AUC hay sensitivity giả từ ba số tổng hợp summary. Prediction NPZ và
  ma trận nhầm lẫn chỉ có cho đợt baseline và đã được giữ lại.
- Chưa train hoặc đánh giá lại checkpoint trong lần cập nhật báo cáo này; chỉ
  tổng hợp kết quả đã chạy và kiểm tra tính nhất quán của log/split/file.
