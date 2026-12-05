# Báo cáo 5 mô hình đóng băng theo epoch — Warmup

Bài toán nhị phân benign/malignant; dùng cả 40X, 100X, 200X, 400X.
Nguồn số liệu là `summary.json` và `history.csv` đã lưu, không phải số ước lượng
trên hình. Checkpoint được chọn bằng validation patient accuracy cao nhất; khi
bằng nhau chọn validation loss thấp hơn. Test dùng checkpoint tốt nhất, không
mặc định dùng epoch cuối. Accuracy bệnh nhân được tính bằng trung bình xác suất
softmax các ảnh của bệnh nhân rồi argmax, không phải trung bình accuracy từng ảnh.

Split tham chiếu: 5.336 ảnh/56 bệnh nhân train, 1.291 ảnh/12 bệnh nhân validation,
1.282 ảnh/13 bệnh nhân test. Split ResNet gradual mới khớp danh sách filename/fold
của EVA02 Warmup. Các lượt không có parquet riêng được ghi rõ trong bảng kiểm kê.

## Phương pháp và cấu hình

Khởi tạo backbone bằng trọng số ImageNet qua timm và head nhị phân mới.
Đóng băng backbone 1–3 epoch đầu, sau đó mở toàn bộ backbone; LR backbone bằng
0,1 lần LR head. AdamW, cosine annealing, gradient clipping 1,0, weighted random
sampling trên train; không dùng Macenko stain normalization trong nhóm này.
Số epoch thực chạy phụ thuộc early stopping, không đồng nghĩa số epoch tối đa.

| Mô hình | LR head | Weight decay | Dropout | Batch | Warmup/chu kỳ | Epoch tối đa | Patience |
| --- | --- | --- | --- | --- | --- | --- | --- |
| ConvNeXt-Tiny | 1.5e-04 | 1.0e-03 | 0.25 | 32 | 2 | 25 | 10 |
| CAFormer-S18 | 1.0e-04 | 1.0e-02 | 0.3 | 32 | 2 | 25 | 10 |
| MobileNetV4-Medium | 2.0e-04 | 1.0e-03 | 0.2 | 32 | 2 | 25 | 10 |
| EVA02-Tiny | 8.0e-05 | 2.0e-02 | 0.3 | 32 | 3 | 25 | 12 |
| ResNet-50 | 3.0e-04 | 1.0e-04 | 0.2 | 32 | 1 | 20 | 8 |

CAFormer Warmup không có config.json gốc đi kèm; các siêu tham số trong bảng lấy
từ generator notebook, không được trình bày như một config gốc đã tải về.

## Kết quả test

| Mô hình | Test loss | Test image acc | Test patient acc | Epoch đã chạy | Best epoch (từ 0) | Phiên bản |
| --- | --- | --- | --- | --- | --- | --- |
| ConvNeXt-Tiny | 0.4424 | 88.07% | 92.31% (12/13) | 19 | 8 | warmup |
| CAFormer-S18 | 0.5131 | 84.24% | 84.62% (11/13) | 25 | 17 | warmup |
| MobileNetV4-Medium | 0.4285 | 81.20% | 84.62% (11/13) | 18 | 7 | warmup |
| EVA02-Tiny | 0.4876 | 81.05% | 76.92% (10/13) | 19 | 6 | warmup |
| ResNet-50 | 0.5005 | 77.38% | 76.92% (10/13) | 13 | 4 | warmup |

## Nhận xét

ConvNeXt-Tiny có accuracy ảnh và bệnh nhân cao nhất trong nhóm Warmup: 88,07%
và 92,31%. MobileNetV4 có loss thấp nhất trong nhóm này: 0,4285. Không ghép loss
của một lượt và accuracy của lượt khác thành kết quả của một checkpoint.

## Đường cong đã lưu

![ConvNeXt-Tiny — warmup](../hinh_anh/results/figures_warmup_and_gradual/warmup_convnext_tiny.png)

![CAFormer-S18 — warmup](../hinh_anh/results/figures_warmup_and_gradual/warmup_caformer_s18.png)

![MobileNetV4-Medium — warmup](../hinh_anh/results/figures_warmup_and_gradual/warmup_mobilenetv4_medium.png)

![EVA02-Tiny — warmup](../hinh_anh/results/figures_warmup_and_gradual/warmup_eva02_tiny.png)

![ResNet-50 — warmup](../hinh_anh/results/figures_warmup_and_gradual/warmup_resnet50.png)

## Giới hạn

Tập test chỉ có 13 bệnh nhân; một bệnh nhân tương ứng khoảng 7,69 điểm phần trăm.
Chưa có nhiều seed/lần chạy độc lập hoặc kiểm định thống kê, nên không báo cáo
p-value hay khẳng định khác biệt có ý nghĩa thống kê. Ảnh của cùng bệnh nhân có
liên hệ với nhau; không coi 1.282 ảnh là 1.282 đơn vị bệnh nhân độc lập.
Cross-entropy thấp hơn không tự chứng minh hiệu chuẩn xác suất tốt hơn; chưa có
ECE, Brier score hoặc reliability diagram. Chưa đo gradient/feature drift để kết
luận loại bỏ gradient shock hay catastrophic forgetting. Kết quả này chưa xác
lập độ an toàn hoặc khả năng triển khai lâm sàng.
