# So sánh Warmup và Gradual Unfreezing trên 5 mô hình

Bài toán nhị phân benign/malignant; dùng cả 40X, 100X, 200X, 400X.
Nguồn số liệu là `summary.json` và `history.csv` đã lưu, không phải số ước lượng
trên hình. Checkpoint được chọn bằng validation patient accuracy cao nhất; khi
bằng nhau chọn validation loss thấp hơn. Test dùng checkpoint tốt nhất, không
mặc định dùng epoch cuối. Accuracy bệnh nhân được tính bằng trung bình xác suất
softmax các ảnh của bệnh nhân rồi argmax, không phải trung bình accuracy từng ảnh.

Split tham chiếu: 5.336 ảnh/56 bệnh nhân train, 1.291 ảnh/12 bệnh nhân validation,
1.282 ảnh/13 bệnh nhân test. Split ResNet gradual mới khớp danh sách filename/fold
của EVA02 Warmup. Các lượt không có parquet riêng được ghi rõ trong bảng kiểm kê.

## Kết quả Warmup

| Mô hình | Test loss | Test image acc | Test patient acc | Epoch đã chạy | Best epoch (từ 0) | Phiên bản |
| --- | --- | --- | --- | --- | --- | --- |
| ConvNeXt-Tiny | 0.4424 | 88.07% | 92.31% (12/13) | 19 | 8 | warmup |
| CAFormer-S18 | 0.5131 | 84.24% | 84.62% (11/13) | 25 | 17 | warmup |
| MobileNetV4-Medium | 0.4285 | 81.20% | 84.62% (11/13) | 18 | 7 | warmup |
| EVA02-Tiny | 0.4876 | 81.05% | 76.92% (10/13) | 19 | 6 | warmup |
| ResNet-50 | 0.5005 | 77.38% | 76.92% (10/13) | 13 | 4 | warmup |

## Kết quả Gradual

| Mô hình | Test loss | Test image acc | Test patient acc | Epoch đã chạy | Best epoch (từ 0) | Phiên bản |
| --- | --- | --- | --- | --- | --- | --- |
| ConvNeXt-Tiny | 0.3440 | 85.10% | 84.62% (11/13) | 20 | 8 | legacy |
| CAFormer-S18 | 0.4920 | 77.61% | 84.62% (11/13) | 20 | 14 | legacy |
| MobileNetV4-Medium | 0.5390 | 72.39% | 84.62% (11/13) | 20 | 9 | legacy |
| EVA02-Tiny | 0.6270 | 71.68% | 69.23% (9/13) | 20 | 13 | legacy |
| ResNet-50 | 0.5969 | 69.03% | 76.92% (10/13) | 20 | 11 | complete_v1 |

## Chênh lệch (Gradual trừ Warmup)

Δ loss là thay đổi tương đối; Δ accuracy dùng điểm phần trăm, không phải phần trăm tương đối.

| Mô hình | Loss Warmup → Gradual | Δ loss tương đối | Δ image acc (điểm %) | Δ patient acc (điểm %) |
| --- | --- | --- | --- | --- |
| ConvNeXt-Tiny | 0.4424 → 0.3440 | -22.24% | -2.96 | -7.69 |
| CAFormer-S18 | 0.5131 → 0.4920 | -4.11% | -6.63 | +0.00 |
| MobileNetV4-Medium | 0.4285 → 0.5390 | +25.78% | -8.81 | +0.00 |
| EVA02-Tiny | 0.4876 → 0.6270 | +28.59% | -9.36 | -7.69 |
| ResNet-50 | 0.5005 → 0.5969 | +19.26% | -8.35 | +0.00 |

![So sánh ba chỉ số test của đủ 5 mô hình](../hinh_anh/notebooks/gradual_unfreezing/result/comparison_warmup_vs_gradual.png)

![Train/validation của đủ 5 mô hình](../hinh_anh/notebooks/gradual_unfreezing/result/curves_comparison_all5.png)

## Diễn giải kết quả

Gradual có loss thấp hơn Warmup ở ConvNeXt và CAFormer; loss cao hơn ở MobileNetV4,
EVA02 và ResNet. Warmup có accuracy ảnh cao hơn gradual ở cả 5 kiến trúc. Accuracy
bệnh nhân giữ nguyên ở CAFormer, MobileNetV4 và ResNet; giảm một bệnh nhân ở
ConvNeXt và EVA02. Do đó dữ liệu không cho thấy một chiến lược tốt hơn trên mọi
chỉ số. ConvNeXt Warmup có accuracy ảnh/bệnh nhân cao nhất trong 10 lượt của nhóm
rút gọn, còn ConvNeXt gradual có loss thấp nhất; hai kết quả thuộc hai checkpoint.

Việc bổ sung ResNet hoàn tất ma trận 5 × 2 lượt. Đây không phải bằng chứng rằng
Swin, DeiT, MaxViT hoặc ConvNeXt V2 cần phải chạy thêm để nhóm 5 được hoàn chỉnh;
các mô hình đó thuộc phần mở rộng ngoài nhóm rút gọn đã chọn.

## Khác biệt giao thức cần ghi khi viết báo cáo

Các lượt gradual có hai phiên bản: ConvNeXt, CAFormer, MobileNetV4 và EVA02 dùng
`legacy`; ResNet-50 dùng `complete_v1`. Bản legacy giữ lại một phần backbone đóng
băng khi kết thúc 20 epoch; bản ResNet mở đủ backbone ở epoch 16 và giữ module đóng
băng ở chế độ eval. Vì vậy, đây là đối chiếu các cấu hình đã chạy, chưa phải thí
nghiệm cô lập hoàn toàn ảnh hưởng của chiến lược. Không đổi nhãn kết quả legacy
thành complete_v1 và không suy ra mô hình nào cũng đã fine-tune toàn bộ mạng.

Các lượt Warmup có số epoch thực chạy khác nhau (13–25), gradual đều 20 epoch.
Thiếu config gốc CAFormer Warmup; không có toàn bộ thông tin phiên bản thư viện,
phần cứng và nhiều seed cho mọi run. Không dùng thời gian train giữa các phiên
như phép đo tốc độ kiến trúc được kiểm soát. Các đường cong có dao động; không
mô tả chúng là đơn điệu tuyệt đối hay không còn gradient shock.

## Giới hạn và bước tiếp theo

Tập test chỉ có 13 bệnh nhân; một bệnh nhân tương ứng khoảng 7,69 điểm phần trăm.
Chưa có nhiều seed/lần chạy độc lập hoặc kiểm định thống kê, nên không báo cáo
p-value hay khẳng định khác biệt có ý nghĩa thống kê. Ảnh của cùng bệnh nhân có
liên hệ với nhau; không coi 1.282 ảnh là 1.282 đơn vị bệnh nhân độc lập.
Cross-entropy thấp hơn không tự chứng minh hiệu chuẩn xác suất tốt hơn; chưa có
ECE, Brier score hoặc reliability diagram. Chưa đo gradient/feature drift để kết
luận loại bỏ gradient shock hay catastrophic forgetting. Kết quả này chưa xác
lập độ an toàn hoặc khả năng triển khai lâm sàng.

Nếu nghiên cứu tiếp, cần thống nhất lịch/phần module đóng băng, ngân sách epoch,
seed và môi trường; sau đó lặp nhiều lần. Kết quả hiện có đủ để báo cáo các lượt
đã chạy và phân tích đánh đổi giữa accuracy và loss.
