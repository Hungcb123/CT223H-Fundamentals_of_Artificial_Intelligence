# Kiểm kê kết quả — đã hoàn tất nhóm 5 × 2

Cập nhật sau khi tải đủ bộ ResNet-50 gradual từ Colab. Hiện có **5 Warmup + 5
Gradual = 10 lượt**, không còn thiếu mô hình nào trong nhóm rút gọn hai chiến lược.

| Kiến trúc | Warmup | Gradual | Trạng thái |
| --- | --- | --- | --- |
| ConvNeXt-Tiny | Có | Có | Đủ cặp kết quả |
| CAFormer-S18 | Có | Có | Đủ cặp kết quả |
| MobileNetV4-Medium | Có | Có | Đủ cặp kết quả |
| EVA02-Tiny | Có | Có | Đủ cặp kết quả |
| ResNet-50 | Có | Có | Đủ cặp kết quả |

ResNet gradual gốc nằm ở `notebooks/missing/missing_v1/gradual_resnet50/`: 20 epoch,
loss 0,5969, image accuracy 69,03%, patient accuracy 76,92%, phiên bản complete_v1.
Không cần chạy lại notebook bổ sung để hoàn thiện nhóm này.

## Phân biệt các đợt

1. Baseline: 2 kiến trúc ResNet/EfficientNet × 2 task = 4 checkpoint. Tên báo cáo
   baseline “4 mô hình” nói về đợt này, không phải gradual.
2. Khảo sát: 8 kiến trúc, có biểu đồ/log khảo sát. Không phải yêu cầu chạy cả 8
   với cả hai chiến lược.
3. Nhóm rút gọn: ConvNeXt, CAFormer, MobileNetV4, EVA02, ResNet; đủ 5 × 2.

Swin, DeiT III, MaxViT và ConvNeXt V2 không nằm trong nhóm rút gọn. Nếu chủ động
mở rộng cả 8 kiến trúc sang hai chiến lược thì đó là **8 lượt mở rộng tùy chọn**,
không gọi là phần còn thiếu của nhóm 5. Các tùy chọn trong notebook bổ sung ban đầu
được giữ để tái lập/mở rộng; trạng thái hiện tại phải lấy từ bảng này.

## Bộ hồ sơ dùng làm báo cáo

Mở [BAO_CAO_TONG_HOP/README.md](BAO_CAO_TONG_HOP/README.md).
Báo cáo gradual hiện hành là
[BAO_CAO_5_MO_HINH_DONG_BANG_THEO_LOP.md](BAO_CAO_5_MO_HINH_DONG_BANG_THEO_LOP.md).
Bản tên 4 cũ chỉ giữ làm đường dẫn chuyển tiếp. Đã ghi khác biệt legacy/complete_v1,
không sửa lịch cũ thành lịch mới trong dữ liệu gốc.
