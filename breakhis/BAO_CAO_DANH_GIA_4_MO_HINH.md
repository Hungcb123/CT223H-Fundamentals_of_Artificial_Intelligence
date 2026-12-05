# Đợt baseline: 4 checkpoint của ResNet-50 và EfficientNet-B3

Đợt đầu có **2 kiến trúc × 2 bài toán** (binary và subtype 8 lớp), tạo thành 4
checkpoint. Số 4 ở đây vẫn đúng; đây không phải nhóm gradual nay đã có 5 mô hình.
Nguồn số liệu: `results/comparison_4/*/eval_test.json` và file dự đoán NPZ tương ứng.
Các kết quả đánh giá dưới đây được lấy từ JSON gốc, không lấy các dấu test ước lượng
trong script phục dựng biểu đồ `plot_training_curves.py`.

## Dữ liệu và quy trình

BreaKHis dùng 7.909 ảnh, 81 bệnh nhân trong bản dữ liệu thực nghiệm; 4 độ phóng đại
40X/100X/200X/400X. Nhãn binary benign/malignant và nhãn subtype 8 lớp là hai nhiệm
vụ khác nhau, không gộp chúng vào cùng bảng xếp hạng accuracy.
Patient ID là year-slide_id trong filename. Code dùng GroupShuffleSplit theo bệnh
nhân; GroupShuffleSplit không bảo đảm stratification, dù một số mô tả cũ dùng từ
“stratified”. Test có 1.282 ảnh và 13 bệnh nhân. Accuracy bệnh nhân: trung bình
xác suất của các ảnh cùng bệnh nhân rồi argmax. Macro F1 là trung bình F1 theo lớp.

## Kết quả test

| Backbone | Task | Image acc | Image macro F1 | Patient acc | Patient macro F1 |
| --- | --- | --- | --- | --- | --- |
| efficientnet_b3 | binary | 84.09% | 79.62% | 92.31% | 90.23% |
| efficientnet_b3 | subtype | 31.28% | 19.60% | 38.46% | 20.95% |
| resnet50 | binary | 78.86% | 73.25% | 84.62% | 81.94% |
| resnet50 | subtype | 41.89% | 23.04% | 46.15% | 26.19% |

## Kết quả theo độ phóng đại

| Checkpoint | Phóng đại | Số ảnh | Image acc | Patient acc |
| --- | --- | --- | --- | --- |
| efficientnet_b3_binary_all | 40X | 323 | 82.35% | 84.62% |
| efficientnet_b3_binary_all | 100X | 337 | 85.46% | 92.31% |
| efficientnet_b3_binary_all | 200X | 346 | 84.39% | 92.31% |
| efficientnet_b3_binary_all | 400X | 276 | 84.06% | 92.31% |
| efficientnet_b3_subtype_all | 40X | 323 | 26.63% | 38.46% |
| efficientnet_b3_subtype_all | 100X | 337 | 37.39% | 46.15% |
| efficientnet_b3_subtype_all | 200X | 346 | 35.84% | 46.15% |
| efficientnet_b3_subtype_all | 400X | 276 | 23.55% | 30.77% |
| resnet50_binary_all | 40X | 323 | 73.99% | 76.92% |
| resnet50_binary_all | 100X | 337 | 84.87% | 84.62% |
| resnet50_binary_all | 200X | 346 | 79.19% | 92.31% |
| resnet50_binary_all | 400X | 276 | 76.81% | 84.62% |
| resnet50_subtype_all | 40X | 323 | 41.18% | 38.46% |
| resnet50_subtype_all | 100X | 337 | 51.04% | 46.15% |
| resnet50_subtype_all | 200X | 346 | 43.64% | 46.15% |
| resnet50_subtype_all | 400X | 276 | 29.35% | 38.46% |

## Ma trận nhầm lẫn

Hàng là nhãn thật, cột là nhãn dự đoán; thứ tự lớp lấy nguyên từ JSON.

### efficientnet_b3_binary_all

image_level:

| True / Pred | benign | malignant |
| --- | --- | --- |
| benign | 239 | 11 |
| malignant | 193 | 839 |

patient_level:

| True / Pred | benign | malignant |
| --- | --- | --- |
| benign | 3 | 0 |
| malignant | 1 | 9 |

### efficientnet_b3_subtype_all

image_level:

| True / Pred | A | F | PT | TA | DC | LC | MC | PC |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| A | 15 | 34 | 1 | 1 | 0 | 0 | 5 | 5 |
| F | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| PT | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| TA | 2 | 39 | 26 | 49 | 27 | 0 | 0 | 46 |
| DC | 14 | 11 | 14 | 0 | 256 | 77 | 1 | 165 |
| LC | 12 | 7 | 8 | 0 | 74 | 53 | 0 | 43 |
| MC | 104 | 19 | 9 | 0 | 70 | 11 | 28 | 56 |
| PC | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |

patient_level:

| True / Pred | A | F | PT | TA | DC | LC | MC | PC |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| A | 0 | 1 | 0 | 0 | 0 | 0 | 0 | 0 |
| F | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| PT | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| TA | 0 | 1 | 0 | 1 | 0 | 0 | 0 | 0 |
| DC | 0 | 0 | 0 | 0 | 4 | 0 | 0 | 1 |
| LC | 0 | 0 | 0 | 0 | 1 | 0 | 0 | 1 |
| MC | 1 | 0 | 0 | 0 | 0 | 0 | 0 | 2 |
| PC | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |

### resnet50_binary_all

image_level:

| True / Pred | benign | malignant |
| --- | --- | --- |
| benign | 212 | 38 |
| malignant | 233 | 799 |

patient_level:

| True / Pred | benign | malignant |
| --- | --- | --- |
| benign | 3 | 0 |
| malignant | 2 | 8 |

### resnet50_subtype_all

image_level:

| True / Pred | A | F | PT | TA | DC | LC | MC | PC |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| A | 0 | 30 | 8 | 11 | 0 | 0 | 1 | 11 |
| F | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| PT | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| TA | 0 | 51 | 3 | 101 | 19 | 0 | 0 | 15 |
| DC | 7 | 11 | 18 | 1 | 320 | 110 | 7 | 64 |
| LC | 7 | 6 | 13 | 2 | 102 | 54 | 3 | 10 |
| MC | 26 | 37 | 3 | 17 | 83 | 30 | 62 | 39 |
| PC | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |

patient_level:

| True / Pred | A | F | PT | TA | DC | LC | MC | PC |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| A | 0 | 1 | 0 | 0 | 0 | 0 | 0 | 0 |
| F | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| PT | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| TA | 0 | 1 | 0 | 1 | 0 | 0 | 0 | 0 |
| DC | 0 | 0 | 0 | 0 | 4 | 0 | 0 | 1 |
| LC | 0 | 0 | 0 | 0 | 2 | 0 | 0 | 0 |
| MC | 0 | 0 | 0 | 0 | 1 | 0 | 1 | 1 |
| PC | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |

## Nhận xét và mối liên hệ với các đợt sau

EfficientNet-B3 binary có accuracy bệnh nhân 92,31%, cao hơn ResNet binary 84,62%
trong đợt baseline. Với subtype, ResNet có accuracy bệnh nhân 46,15%, EfficientNet
38,46%; kết quả subtype thấp hơn binary và cần được phân tích như bài toán riêng.
Đợt sau khảo sát kiến trúc mới và chọn 5 model binary để so sánh hai cách đóng băng.
Baseline ResNet binary, ResNet Warmup và ResNet gradual là ba lượt khác nhau.

Tập test chỉ có 13 bệnh nhân; một bệnh nhân tương ứng khoảng 7,69 điểm phần trăm.
Chưa có nhiều seed/lần chạy độc lập hoặc kiểm định thống kê, nên không báo cáo
p-value hay khẳng định khác biệt có ý nghĩa thống kê. Ảnh của cùng bệnh nhân có
liên hệ với nhau; không coi 1.282 ảnh là 1.282 đơn vị bệnh nhân độc lập.
Cross-entropy thấp hơn không tự chứng minh hiệu chuẩn xác suất tốt hơn; chưa có
ECE, Brier score hoặc reliability diagram. Chưa đo gradient/feature drift để kết
luận loại bỏ gradient shock hay catastrophic forgetting. Kết quả này chưa xác
lập độ an toàn hoặc khả năng triển khai lâm sàng.
