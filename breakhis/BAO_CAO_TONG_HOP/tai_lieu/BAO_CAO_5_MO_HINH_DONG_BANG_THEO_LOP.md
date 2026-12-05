# Báo cáo 5 mô hình đóng băng theo lớp — Gradual Unfreezing

Bài toán nhị phân benign/malignant; dùng cả 40X, 100X, 200X, 400X.
Nguồn số liệu là `summary.json` và `history.csv` đã lưu, không phải số ước lượng
trên hình. Checkpoint được chọn bằng validation patient accuracy cao nhất; khi
bằng nhau chọn validation loss thấp hơn. Test dùng checkpoint tốt nhất, không
mặc định dùng epoch cuối. Accuracy bệnh nhân được tính bằng trung bình xác suất
softmax các ảnh của bệnh nhân rồi argmax, không phải trung bình accuracy từng ảnh.

Split tham chiếu: 5.336 ảnh/56 bệnh nhân train, 1.291 ảnh/12 bệnh nhân validation,
1.282 ảnh/13 bệnh nhân test. Split ResNet gradual mới khớp danh sách filename/fold
của EVA02 Warmup. Các lượt không có parquet riêng được ghi rõ trong bảng kiểm kê.

## Phạm vi cập nhật

Đã bổ sung ResNet-50 từ `notebooks/missing/missing_v1/gradual_resnet50/`.
Nhóm này hiện có đủ 5 kiến trúc đối ứng với nhóm Warmup; không còn thiếu ResNet.

## Lịch mở khóa thực tế

Mỗi pha dài 4 epoch: head ở 0–3, rồi mở thêm một nhóm ở 4, 8, 12, 16.
Các nhóm đã mở vẫn tiếp tục được train; optimizer AdamW và cosine được tạo lại
mỗi pha. LR head là LR cấu hình; backbone sâu → nông dùng hệ số 0,1; 0,01;
0,001; 0,001 (có sàn 0,001).

| Mô hình | Các nhóm mở thêm tại epoch 4 → 8 → 12 → 16 | Phần còn đóng băng sau lịch 20 epoch |
| --- | --- | --- |
| ConvNeXt-Tiny | Stage 3 → 2 → 1 → 0 | Stem; tham số ngoài các nhóm nếu có |
| CAFormer-S18 | Stage 3 → 2 → 1 → 0 | Stem; tham số ngoài các nhóm nếu có |
| MobileNetV4-Medium | Conv head → block 4 → block 3 → block 2 | Stem, block 0–1 |
| EVA02-Tiny | FC Norm → blocks 9–11 → 6–8 → 3–5 | Patch embedding, blocks 0–2, token/positional params ngoài nhóm |
| ResNet-50 | Layer 4 → 3 → 2 → layer 1 + conv1 + bn1 | Không; complete_v1 bao phủ toàn bộ tham số |

Các lượt gradual có hai phiên bản: ConvNeXt, CAFormer, MobileNetV4 và EVA02 dùng
`legacy`; ResNet-50 dùng `complete_v1`. Bản legacy giữ lại một phần backbone đóng
băng khi kết thúc 20 epoch; bản ResNet mở đủ backbone ở epoch 16 và giữ module đóng
băng ở chế độ eval. Vì vậy, đây là đối chiếu các cấu hình đã chạy, chưa phải thí
nghiệm cô lập hoàn toàn ảnh hưởng của chiến lược. Không đổi nhãn kết quả legacy
thành complete_v1 và không suy ra mô hình nào cũng đã fine-tune toàn bộ mạng.

## Cấu hình

| Mô hình | LR head | Weight decay | Dropout | Batch | Warmup/chu kỳ | Epoch tối đa | Patience |
| --- | --- | --- | --- | --- | --- | --- | --- |
| ConvNeXt-Tiny | 1.5e-04 | 1.0e-03 | 0.25 | 32 | 4 epoch/pha | 20 | 20 |
| CAFormer-S18 | 1.0e-04 | 1.0e-02 | 0.3 | 32 | 4 epoch/pha | 20 | 20 |
| MobileNetV4-Medium | 2.0e-04 | 1.0e-03 | 0.2 | 32 | 4 epoch/pha | 20 | 20 |
| EVA02-Tiny | 8.0e-05 | 2.0e-02 | 0.3 | 32 | 4 epoch/pha | 20 | 20 |
| ResNet-50 | 3.0e-04 | 1.0e-04 | 0.2 | 32 | 4 epoch/pha | 20 | 20 |

## Kết quả test

| Mô hình | Test loss | Test image acc | Test patient acc | Epoch đã chạy | Best epoch (từ 0) | Phiên bản |
| --- | --- | --- | --- | --- | --- | --- |
| ConvNeXt-Tiny | 0.3440 | 85.10% | 84.62% (11/13) | 20 | 8 | legacy |
| CAFormer-S18 | 0.4920 | 77.61% | 84.62% (11/13) | 20 | 14 | legacy |
| MobileNetV4-Medium | 0.5390 | 72.39% | 84.62% (11/13) | 20 | 9 | legacy |
| EVA02-Tiny | 0.6270 | 71.68% | 69.23% (9/13) | 20 | 13 | legacy |
| ResNet-50 | 0.5969 | 69.03% | 76.92% (10/13) | 20 | 11 | complete_v1 |

## ResNet-50 vừa bổ sung

Train đủ 20 epoch. `best.pt` được chọn tại **epoch 11**, validation patient accuracy
100% và validation loss 0,3618. Epoch 11 mới mở layer4/layer3; checkpoint tốt nhất
không phải checkpoint đã mở toàn bộ backbone ở pha cuối. Kết quả test: loss
0,5969, accuracy ảnh 69,03%, accuracy bệnh nhân 76,92% (10/13). Warmup tương ứng
là 0,5005; 77,38%; 76,92%. Gradual không cải thiện accuracy bệnh nhân ở lượt này,
accuracy ảnh thấp hơn 8,35 điểm phần trăm và loss cao hơn khoảng 19,26%.

## Đường cong đã lưu

![ConvNeXt-Tiny — gradual](../hinh_anh/results/figures_warmup_and_gradual/gradual_convnext_tiny.png)

![CAFormer-S18 — gradual](../hinh_anh/results/figures_warmup_and_gradual/gradual_caformer_s18.png)

![MobileNetV4-Medium — gradual](../hinh_anh/results/figures_warmup_and_gradual/gradual_mobilenetv4_medium.png)

![EVA02-Tiny — gradual](../hinh_anh/results/figures_warmup_and_gradual/gradual_eva02_tiny.png)

![ResNet-50 — gradual](../hinh_anh/results/figures_warmup_and_gradual/gradual_resnet50.png)

## Giới hạn

Tập test chỉ có 13 bệnh nhân; một bệnh nhân tương ứng khoảng 7,69 điểm phần trăm.
Chưa có nhiều seed/lần chạy độc lập hoặc kiểm định thống kê, nên không báo cáo
p-value hay khẳng định khác biệt có ý nghĩa thống kê. Ảnh của cùng bệnh nhân có
liên hệ với nhau; không coi 1.282 ảnh là 1.282 đơn vị bệnh nhân độc lập.
Cross-entropy thấp hơn không tự chứng minh hiệu chuẩn xác suất tốt hơn; chưa có
ECE, Brier score hoặc reliability diagram. Chưa đo gradient/feature drift để kết
luận loại bỏ gradient shock hay catastrophic forgetting. Kết quả này chưa xác
lập độ an toàn hoặc khả năng triển khai lâm sàng.
