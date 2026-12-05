# ResNet-50 và EfficientNet-B3 trong đợt baseline

Tài liệu này giải thích hai backbone của giai đoạn baseline, không phải bảng so
sánh ResNet Warmup/Gradual. Kết quả đánh giá lấy từ eval_test.json đã lưu.

## Cấu trúc và cách dùng trong dự án

| Thành phần | ResNet-50 | EfficientNet-B3 |
|---|---|---|
| Block chính | Bottleneck residual: conv 1×1 → 3×3 → 1×1 và nhánh tắt | MBConv: expansion → depthwise conv → projection, kèm squeeze-and-excitation |
| Tổ chức | Các stage residual layer1 đến layer4 | Các nhóm inverted bottleneck |
| Đầu vào theo ModelSpec trong repo | 224 × 224 | 300 × 300 |
| Head dự án | timm bỏ classifier cũ → dropout → linear binary/8 lớp | Cùng wrapper |

Nguồn: [bài gốc ResNet](https://arxiv.org/abs/1512.03385),
[bài gốc EfficientNet](https://arxiv.org/abs/1905.11946), và src/models.py.
Số tham số phụ thuộc cấu hình/phiên bản timm; không lấy head ImageNet 1000 lớp
làm số đo wrapper dự án. Chưa có phép đo tốc độ trên cùng môi trường để kết luận
một kiến trúc nhanh hơn chỉ từ kích thước mạng.

## Kết quả thật của bốn checkpoint baseline

| Checkpoint | Image accuracy | Patient accuracy |
|---|---|---|
| EfficientNet-B3 binary | 84,09% | 92,31% |
| ResNet-50 binary | 78,86% | 84,62% |
| EfficientNet-B3 subtype | 31,28% | 38,46% |
| ResNet-50 subtype | 41,89% | 46,15% |

EfficientNet-B3 cao hơn về accuracy ở binary; ResNet-50 cao hơn ở subtype trong
đợt baseline đã đánh giá. Không dùng khác biệt này để kết luận một block mạng là
nguyên nhân duy nhất: kích thước ảnh, quá trình tối ưu và checkpoint chọn cũng
có thể ảnh hưởng. Chưa có ablation hoặc nhiều run để tách các yếu tố đó.

## Vai trò của ResNet ở đợt đóng băng

ResNet-50 tiếp tục được dùng trong nhóm rút gọn: Warmup cho image accuracy 77,38%
và patient accuracy 76,92%; Gradual complete_v1 cho 69,03% và 76,92%. Đây là các
run khác với baseline ResNet binary (78,86% và 84,62%). Giữ cả ba kết quả với
đúng nhãn thí nghiệm, không thay số baseline bằng số Warmup/Gradual.

Xem [so sánh hai chiến lược](BAO_CAO_SO_SANH_DONG_BANG.md) và
[đánh giá baseline](BAO_CAO_DANH_GIA_4_MO_HINH.md) để lấy bảng đầy đủ.
