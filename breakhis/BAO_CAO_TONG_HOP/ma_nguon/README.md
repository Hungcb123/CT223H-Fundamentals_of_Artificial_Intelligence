# Mã nguồn đi kèm hồ sơ

src/ là snapshot mã hiện tại; legacy và complete_v1 là hai đường chạy khác nhau.
Không gán snapshot này thành lịch sử phiên bản thư viện của các run cũ.
Notebook Colab bổ sung được giữ để tái lập ResNet; run đã hoàn tất, không cần chạy
lại để có đủ bảng kết quả. Notebook all_missing là lựa chọn mở rộng lịch sử.

Muốn dựng lại hồ sơ: chạy python3 breakhis/build_report_bundle.py trong repo gốc.
Các đường dẫn đầu vào là kết quả gốc trong repo, không phải các file checkpoint
trong gói này (gói không nhân bản trọng số). Các scripts báo cáo dùng pandas,
pyarrow, matplotlib, numpy. Không gọi script make_figures.py của paper/ cũ để
thay thế số liệu thực nghiệm.
