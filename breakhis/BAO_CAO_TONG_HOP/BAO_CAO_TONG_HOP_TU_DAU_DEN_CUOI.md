# Hồ sơ thực nghiệm BreaKHis từ đầu đến cuối

## 1. Mục tiêu và phạm vi

Nghiên cứu phân loại ảnh mô bệnh học tuyến vú BreaKHis bằng học chuyển giao.
Quá trình gồm baseline binary/subtype, khảo sát 8 kiến trúc, lựa chọn 5 kiến trúc
và so sánh Warmup với Gradual Unfreezing trên bài toán nhị phân. Đây là hồ sơ
số liệu và nội dung để nhóm soạn báo cáo môn CT223H; chưa phải bản thảo có thông
tin thành viên, giảng viên, mẫu trình bày hoặc lịch sử phân công của nhóm.

Các mốc là thứ tự thực nghiệm, không suy ra ngày chạy từng run từ ngày tải file.

| Giai đoạn | Nội dung | Bằng chứng |
|---|---|---|
| Baseline | ResNet-50/EfficientNet-B3 × binary/subtype: 4 checkpoint | Eval JSON, dự đoán NPZ |
| Khảo sát | 8 kiến trúc; các run EVA02/ConvNeXt V2 không phải kiến trúc mới | Biểu đồ gốc, ghi chép validation làm tròn |
| Rút gọn | ConvNeXt, CAFormer, MobileNetV4, EVA02, ResNet | 5 bộ summary/history Warmup |
| Gradual | 4 run legacy và ResNet complete_v1 | 5 bộ summary/history/schedule |
| So sánh | 10 lượt, đủ ma trận 5 × 2 | Bảng CSV và biểu đồ tạo từ JSON/log |

## 2. Dữ liệu và cách chia tập

Bản dùng trong repo gồm 7.909 ảnh, 81 bệnh nhân, ảnh gốc RGB 700 × 460; bốn mức
phóng đại 40X/100X/200X/400X. Binary dùng benign/malignant. Subtype gồm A, F, PT,
TA, DC, LC, MC, PC. Binary và subtype được đánh giá như hai bài toán riêng.

Phân chia theo patient_id year-slide_id trong filename; ảnh các độ phóng đại
cùng bệnh nhân thuộc cùng fold. Bộ tham chiếu lưu trong parquet:

| Tập | Ảnh | Bệnh nhân |
| --- | --- | --- |
| Train | 5336 | 56 |
| Validation | 1291 | 12 |
| Test | 1282 | 13 |

Đã đối chiếu toàn bộ filename/fold của ResNet gradual với parquet EVA02 Warmup:
khớp 7.909 dòng, không có bệnh nhân giao nhau giữa các tập. Các run khác thiếu
parquet riêng không được đánh dấu là đã kiểm chứng trực tiếp split của run đó.
Bảng kiểm tra nằm ở [split_audit.csv](bang_so_lieu/split_audit.csv).
GroupShuffleSplit theo bệnh nhân không bảo đảm phân tầng nhãn; do đó không gọi
cách chia của code là stratified chỉ vì truyền nhãn vào hàm split.

## 3. Pipeline huấn luyện và đánh giá

Khởi tạo backbone qua timm bằng trọng số ImageNet, thay head nhị phân/8 lớp.
Trong nhóm 5 × 2, ảnh đầu vào dùng cấu hình của model factory; augment theo
train_transform: resize/pad/crop, lật, xoay, affine nhẹ, color/stain jitter tùy
phiên bản thư viện, Gaussian blur và normalize. Eval dùng resize/pad/center crop.
Các lượt nhóm 5 không bật Macenko. WeightedRandomSampler chỉ áp dụng trên train;
validation và test không shuffle. Dùng cross-entropy, AdamW, cosine và AMP khi có GPU.

Chọn `best.pt` theo validation patient accuracy, rồi validation loss khi hòa.
Test chỉ đánh giá checkpoint đã chọn; không dùng test để chọn epoch. Accuracy
ảnh tính theo nhãn argmax của mỗi ảnh. Accuracy bệnh nhân tính từ argmax trung
bình xác suất các ảnh của người đó. Hai đại lượng không thể hoán đổi.

## 4. Đợt baseline: bốn checkpoint

| Checkpoint | Image acc | Patient acc | Image macro F1 | Patient macro F1 |
| --- | --- | --- | --- | --- |
| efficientnet_b3_binary_all | 84.09% | 92.31% | 79.62% | 90.23% |
| efficientnet_b3_subtype_all | 31.28% | 38.46% | 19.60% | 20.95% |
| resnet50_binary_all | 78.86% | 84.62% | 73.25% | 81.94% |
| resnet50_subtype_all | 41.89% | 46.15% | 23.04% | 26.19% |

EfficientNet-B3 binary cao hơn ResNet binary về hai accuracy trong đợt này.
ResNet subtype cao hơn EfficientNet subtype, nhưng các accuracy subtype đều
thấp hơn binary. Không coi các run baseline là Warmup hoặc Gradual chỉ vì có
cùng tên backbone.
Chi tiết và ma trận nhầm lẫn: [báo cáo baseline](tai_lieu/BAO_CAO_DANH_GIA_4_MO_HINH.md).

## 5. Khảo sát 8 và lựa chọn nhóm 5

Tám kiến trúc khảo sát là CAFormer, ConvNeXt, Swin, EVA02, DeiT III, MaxViT,
ConvNeXt V2 và ResNet. Phần còn lưu chủ yếu là biểu đồ; các số validation trong
báo cáo khảo sát là số làm tròn/ước lượng, không phải test metrics và không có
đủ log thô để kiểm toán từng run. Giữ nguyên sự khác biệt mức độ bằng chứng này.

Chọn ConvNeXt, CAFormer, EVA02, ResNet và bổ sung MobileNetV4 để thực nghiệm tiếp.
Nhóm 5 không bao gồm Swin/DeiT/MaxViT/ConvNeXt V2; việc không có hai chiến lược cho
bốn kiến trúc đó không làm ma trận nhóm rút gọn bị thiếu.
Chi tiết: [khảo sát 8](tai_lieu/BAO_CAO_KHAO_SAT_8_MO_HINH_CU.md).

## 6. Chiến lược Warmup

Đóng băng backbone trong 1–3 epoch đầu, chỉ train classifier head; sau đó mở toàn
bộ backbone với LR bằng 0,1 × LR head. Các cấu hình và ngân sách epoch khác nhau
được ghi trong bảng siêu tham số và config gốc. CAFormer Warmup thiếu config gốc,
cấu hình tương ứng chỉ được khôi phục từ template generator và có đánh dấu.

| Mô hình | Test loss | Test image acc | Test patient acc | Epoch đã chạy | Best epoch (từ 0) | Phiên bản |
| --- | --- | --- | --- | --- | --- | --- |
| ConvNeXt-Tiny | 0.4424 | 88.07% | 92.31% (12/13) | 19 | 8 | warmup |
| CAFormer-S18 | 0.5131 | 84.24% | 84.62% (11/13) | 25 | 17 | warmup |
| MobileNetV4-Medium | 0.4285 | 81.20% | 84.62% (11/13) | 18 | 7 | warmup |
| EVA02-Tiny | 0.4876 | 81.05% | 76.92% (10/13) | 19 | 6 | warmup |
| ResNet-50 | 0.5005 | 77.38% | 76.92% (10/13) | 13 | 4 | warmup |

Chi tiết: [Warmup](tai_lieu/BAO_CAO_5_MO_HINH_DONG_BANG_WARMUP.md).

## 7. Chiến lược Gradual Unfreezing

Head train trong epoch 0–3; mở thêm nhóm từ sâu đến nông ở epoch 4/8/12/16, tạo lại
optimizer/scheduler mỗi pha. Dùng lịch trong unfreeze_schedule.json làm nguồn.

Các lượt gradual có hai phiên bản: ConvNeXt, CAFormer, MobileNetV4 và EVA02 dùng
`legacy`; ResNet-50 dùng `complete_v1`. Bản legacy giữ lại một phần backbone đóng
băng khi kết thúc 20 epoch; bản ResNet mở đủ backbone ở epoch 16 và giữ module đóng
băng ở chế độ eval. Vì vậy, đây là đối chiếu các cấu hình đã chạy, chưa phải thí
nghiệm cô lập hoàn toàn ảnh hưởng của chiến lược. Không đổi nhãn kết quả legacy
thành complete_v1 và không suy ra mô hình nào cũng đã fine-tune toàn bộ mạng.

| Mô hình | Test loss | Test image acc | Test patient acc | Epoch đã chạy | Best epoch (từ 0) | Phiên bản |
| --- | --- | --- | --- | --- | --- | --- |
| ConvNeXt-Tiny | 0.3440 | 85.10% | 84.62% (11/13) | 20 | 8 | legacy |
| CAFormer-S18 | 0.4920 | 77.61% | 84.62% (11/13) | 20 | 14 | legacy |
| MobileNetV4-Medium | 0.5390 | 72.39% | 84.62% (11/13) | 20 | 9 | legacy |
| EVA02-Tiny | 0.6270 | 71.68% | 69.23% (9/13) | 20 | 13 | legacy |
| ResNet-50 | 0.5969 | 69.03% | 76.92% (10/13) | 20 | 11 | complete_v1 |

ResNet vừa bổ sung train 20 epoch nhưng best checkpoint ở epoch 11, trước pha
mở toàn bộ. Vì vậy, báo cáo đúng rằng lịch train mở đủ mạng, còn checkpoint test
được chọn ở thời điểm chỉ mở hai nhóm backbone sâu. Không đổi epoch tốt nhất sang
19 để làm lịch trông đầy đủ.
Chi tiết: [Gradual](tai_lieu/BAO_CAO_5_MO_HINH_DONG_BANG_THEO_LOP.md).

## 8. Đối chiếu kết quả hai chiến lược

| Mô hình | Loss Warmup → Gradual | Δ loss tương đối | Δ image acc (điểm %) | Δ patient acc (điểm %) |
| --- | --- | --- | --- | --- |
| ConvNeXt-Tiny | 0.4424 → 0.3440 | -22.24% | -2.96 | -7.69 |
| CAFormer-S18 | 0.5131 → 0.4920 | -4.11% | -6.63 | +0.00 |
| MobileNetV4-Medium | 0.4285 → 0.5390 | +25.78% | -8.81 | +0.00 |
| EVA02-Tiny | 0.4876 → 0.6270 | +28.59% | -9.36 | -7.69 |
| ResNet-50 | 0.5005 → 0.5969 | +19.26% | -8.35 | +0.00 |

![So sánh test của đủ năm kiến trúc](hinh_anh/notebooks/gradual_unfreezing/result/comparison_warmup_vs_gradual.png)

![Train và validation của đủ năm kiến trúc](hinh_anh/notebooks/gradual_unfreezing/result/curves_comparison_all5.png)

Warmup có image accuracy cao hơn gradual ở cả năm kiến trúc. Gradual giảm loss
ở ConvNeXt/CAFormer nhưng tăng loss ở ba model còn lại. Patient accuracy giữ
nguyên ở CAFormer/MobileNetV4/ResNet và giảm một bệnh nhân ở ConvNeXt/EVA02.
Không có chiến lược thắng mọi chỉ số. Không kết hợp loss 0,3440 của ConvNeXt
gradual với patient accuracy 92,31% của ConvNeXt Warmup như một kết quả duy nhất.

ResNet gradual có loss 0,5969 và image accuracy 69,03%, thấp hơn Warmup về chất
lượng trên hai chỉ số đó; patient accuracy bằng nhau ở 10/13. Kết quả bất lợi
này được giữ trong cả bảng lẫn biểu đồ.

## 9. Thảo luận, giới hạn và kết luận thực nghiệm

Tập test chỉ có 13 bệnh nhân; một bệnh nhân tương ứng khoảng 7,69 điểm phần trăm.
Chưa có nhiều seed/lần chạy độc lập hoặc kiểm định thống kê, nên không báo cáo
p-value hay khẳng định khác biệt có ý nghĩa thống kê. Ảnh của cùng bệnh nhân có
liên hệ với nhau; không coi 1.282 ảnh là 1.282 đơn vị bệnh nhân độc lập.
Cross-entropy thấp hơn không tự chứng minh hiệu chuẩn xác suất tốt hơn; chưa có
ECE, Brier score hoặc reliability diagram. Chưa đo gradient/feature drift để kết
luận loại bỏ gradient shock hay catastrophic forgetting. Kết quả này chưa xác
lập độ an toàn hoặc khả năng triển khai lâm sàng.

Số epoch, thời điểm early stopping, lịch nhóm và chế độ module giữa các run chưa
đồng nhất. Phần cứng/phần mềm từng phiên không được lưu đầy đủ; thời gian trong
history chỉ dùng mô tả run, không để kết luận model nào nhanh nhất. Khảo sát 8
thiếu log gốc; CAFormer Warmup thiếu config gốc. Những thiếu hụt này được ghi trong
provenance thay vì điền một kết quả giả định.

Trong nhóm hiện tại, ConvNeXt Warmup đạt accuracy ảnh/bệnh nhân cao nhất và
ConvNeXt gradual đạt loss thấp nhất. CAFormer/MobileNetV4 giữ cùng patient accuracy
qua hai chiến lược; ResNet cung cấp baseline đối chiếu và không cải thiện khi
chuyển sang cấu hình gradual này. Nếu ưu tiên lựa chọn để khảo sát tiếp, cần nêu
rõ mục tiêu (accuracy, loss, kích thước hoặc thời gian đã đo), không gọi một mô
hình là tốt nhất toàn diện theo dữ liệu hiện có.

Bước tiếp theo có thể thống nhất giao thức và seed, chạy lặp độc lập, đánh giá
calibration và xuất dự đoán từng ảnh/bệnh nhân cho nhóm 5. Các gợi ý này là hướng
phát triển, không phải phần bắt buộc còn thiếu của ma trận thực nghiệm hiện tại.

## 10. Nguồn số liệu và tài liệu để viết báo cáo

- [Bảng metrics đủ 10 lượt](bang_so_lieu/freezing_10_runs.csv), giá trị accuracy dạng 0–1.
- [Bảng chênh lệch](bang_so_lieu/warmup_vs_gradual.csv), accuracy theo % và chênh lệch điểm %.
- [Siêu tham số và nguồn config](bang_so_lieu/hyperparameters.csv).
- [Nguồn từng run](bang_so_lieu/provenance.json), [kiểm tra split](bang_so_lieu/split_audit.csv).
- `ket_qua_goc/` giữ JSON/CSV/schedule/parquet/hình gốc; không sửa nội dung metrics.
- [Chỉ mục trọng số](bang_so_lieu/checkpoint_index.csv) dẫn đến checkpoint gốc trong repo;
  không nhân bản file .pt hay ảnh dữ liệu vào hồ sơ viết báo cáo.
- [Nguồn bài báo/phương pháp](tai_lieu/NGUON_GOC_BAI_BAO_VA_PHUONG_PHAP.md).
- [Ghi chú chất lượng và thay đổi](GHI_CHU_CAP_NHAT.md).

Các biểu đồ/PDF trong `paper/` cũ có số liệu mô phỏng theo chính phần mô tả của
script make_figures.py; không dùng chúng làm kết quả thực nghiệm của nhóm. Bộ hồ
sơ này không đưa các hình mô phỏng đó vào phần kết quả.
