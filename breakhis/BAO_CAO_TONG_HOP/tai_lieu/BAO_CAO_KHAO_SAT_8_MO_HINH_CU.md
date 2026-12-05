# Khảo sát ban đầu 8 kiến trúc trên BreaKHis

Đợt khảo sát gồm CAFormer-S18, ConvNeXt-Tiny, Swin-Tiny, EVA02-Tiny, DeiT III-Small,
MaxViT-Tiny, ConvNeXt V2-Tiny và ResNet-50. MobileNetV4-Medium được bổ sung khi chọn
nhóm 5 cho hai chiến lược; nó không thuộc tập khảo sát 8 ban đầu.

## Bằng chứng còn lưu và cách đọc số liệu

Thư mục `models/train_log_named/` lưu các biểu đồ train. Chưa thấy đủ history CSV,
config JSON hoặc test summary tương ứng cho từng run của đợt khảo sát. Bảng sau
là **bản chép từ báo cáo khảo sát cũ/biểu đồ**, đã làm tròn; không được coi là bảng
metrics thô hoặc kết quả test. EVA02 và ConvNeXt V2 có nhiều biểu đồ run; không đếm
mỗi run như một kiến trúc khác và không suy ra bảng này là trung bình nhiều seed.

| Kiến trúc | Epoch ghi trong báo cáo cũ | Best val patient acc (đã làm tròn) | Best val image acc (đã làm tròn) | Min val loss (ước lượng) |
| --- | --- | --- | --- | --- |
| CAFormer-S18 | 15 | 100% | 95.3% | ~0.12 |
| ConvNeXt-Tiny | 10 | 100% | 94.8% | ~0.30 |
| Swin-Tiny | 9 | 100% | 94.1% | ~0.13 |
| EVA02-Tiny | 16 | 100% | 95.3% | ~0.15 |
| DeiT III-Small | 11 | 100% | 94.2% | ~0.18 |
| MaxViT-Tiny | 10 | 85.7% | 82.3% | ~0.42 |
| ConvNeXt V2-Tiny | 13 | 75.0% | 77.0% | ~0.60 |
| ResNet-50 | 11 | 91.7% | 93.3% | ~0.16 |

Báo cáo cũ ghi AdamW, LR cơ sở 3e-4, batch 32 (MaxViT 24), tối đa 30 epoch,
early-stop patience 8. Vì thiếu config gốc của từng run, đây là cấu hình được ghi
chép của giai đoạn khảo sát, chưa phải cấu hình được kiểm chứng cho từng biểu đồ.

## Chuyển sang nhóm rút gọn

Nhóm thực nghiệm tiếp theo chọn ConvNeXt, CAFormer, EVA02, ResNet và bổ sung
MobileNetV4, đại diện cho các kiểu backbone và quy mô khác nhau. Đây là quyết định
thiết kế thực nghiệm; không suy ra Swin/DeiT/MaxViT/ConvNeXt V2 luôn kém hơn ở mọi
cấu hình. Không ghép các validation accuracy khảo sát với test accuracy đợt đóng
băng để tạo một bảng xếp hạng chung.

Nhóm rút gọn hiện đã có đủ **5 Warmup + 5 Gradual**, sau khi bổ sung ResNet-50 gradual.
Bốn kiến trúc không chọn vào nhóm rút gọn không phải phần bắt buộc còn thiếu của
đối chiếu 5 × 2.

## Biểu đồ khảo sát gốc

![Khảo sát tám kiến trúc](../hinh_anh/models/train_log_named/all_8_models_training_curves.png)

![curve_caformer_s18](../hinh_anh/models/train_log_named/curve_caformer_s18.png)

![curve_convnext_tiny](../hinh_anh/models/train_log_named/curve_convnext_tiny.png)

![curve_convnextv2_tiny_run1](../hinh_anh/models/train_log_named/curve_convnextv2_tiny_run1.png)

![curve_convnextv2_tiny_run2](../hinh_anh/models/train_log_named/curve_convnextv2_tiny_run2.png)

![curve_deit3_small](../hinh_anh/models/train_log_named/curve_deit3_small.png)

![curve_eva02_tiny_run1](../hinh_anh/models/train_log_named/curve_eva02_tiny_run1.png)

![curve_eva02_tiny_run2](../hinh_anh/models/train_log_named/curve_eva02_tiny_run2.png)

![curve_maxvit_tiny](../hinh_anh/models/train_log_named/curve_maxvit_tiny.png)

![curve_resnet50](../hinh_anh/models/train_log_named/curve_resnet50.png)

![curve_swin_tiny](../hinh_anh/models/train_log_named/curve_swin_tiny.png)

## Giới hạn

Giá trị validation làm tròn và thiếu log gốc chỉ phù hợp để mô tả quá trình lựa
chọn thực nghiệm. Không khẳng định nguyên nhân dao động là GRN, kiến trúc ViT hay
sốc gradient nếu chưa có phép đo/ablation tương ứng. Dùng các JSON của nhóm rút
gọn cho bảng kết quả test chính thức.
