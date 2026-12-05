# Nguồn tham khảo và cách hiện thực trong dự án

## Dữ liệu và phương pháp

- BreaKHis: [trang dữ liệu của UFPR](https://web.inf.ufpr.br/vri/databases/breast-cancer-histopathological-database-breakhis/).
  Dùng số lượng của chính split lưu trong repo: 7.909 ảnh/81 bệnh nhân; không trộn
  thông tin phiên bản khác trên trang dữ liệu vào bản thực nghiệm này.
- Howard và Ruder, *Universal Language Model Fine-tuning for Text Classification*,
  ACL 2018, 328–339: [ACL Anthology](https://aclanthology.org/P18-1031/).
  Bài gốc nghiên cứu NLP. Dự án vận dụng ý tưởng mở khóa từ sâu đến nông cho ảnh;
  lịch 4 epoch/pha và cách nhóm backbone là lựa chọn của dự án, không phải tái lập
  nguyên xi toàn bộ ULMFiT.
- Kumar và cộng sự, *Fine-Tuning can Distort Pretrained Features and Underperform
  Out-of-Distribution*, ICLR 2022: [bài gốc](https://openreview.net/pdf?id=UYneFzXSJWh).
  Warmup rồi fine-tune có liên hệ với cách tiếp cận LP-FT; số epoch/head và optimizer
  cụ thể ở đây không được xem là cài đặt nguyên bản của bài báo đó.

## Năm kiến trúc trong đối chiếu chính

| Kiến trúc | Công trình gốc / nguồn tác giả | Tên timm trong repo |
|---|---|---|
| ResNet-50 | [Deep Residual Learning for Image Recognition](https://arxiv.org/abs/1512.03385) | resnet50 |
| ConvNeXt-Tiny | [A ConvNet for the 2020s](https://arxiv.org/abs/2201.03545) | convnext_tiny |
| CAFormer-S18 | [MetaFormer Baselines for Vision — repo tác giả, TPAMI 2024](https://github.com/sail-sg/metaformer) | caformer_s18 |
| EVA02-Tiny | [EVA-02: A Visual Representation for Neon Genesis](https://arxiv.org/abs/2303.11331) | eva02_tiny_patch14_224 |
| MobileNetV4-Medium | [MobileNetV4: Universal Models for the Mobile Ecosystem, ECCV 2024](https://www.ecva.net/papers/eccv_2024/papers_ECCV/papers/05647.pdf) | mobilenetv4_conv_medium |

CAFormer trong tài liệu cũ bị gán CVPR 2023; sửa thành nguồn MetaFormer Baselines
for Vision, TPAMI 2024 theo repo tác giả. Không lấy số tham số của mô hình ImageNet
1000 lớp làm số tham số của wrapper nhị phân trong dự án. Số tham số phụ thuộc
phiên bản timm và cách tạo head; khi chưa lưu phép đếm cho run gốc thì không gán
một số ước lượng thành thông số đã đo của checkpoint.

## Các kiến trúc thuộc giai đoạn khác

- [EfficientNet](https://arxiv.org/abs/1905.11946): baseline binary/subtype.
- [Swin Transformer](https://arxiv.org/abs/2103.14030), [DeiT III](https://arxiv.org/abs/2204.07118),
  [MaxViT](https://arxiv.org/abs/2204.01697), [ConvNeXt V2](https://arxiv.org/abs/2301.00808):
  có trong khảo sát ban đầu, không thuộc đối chiếu 5 × 2 hiện tại.
- DenseNet121/FastViT-S12 trong thư mục 10 notebook là kế hoạch thực nghiệm khác;
  không ghi là đã hoàn tất nếu thiếu kết quả tương ứng.

## Hiện thực và lịch đã chạy

Warmup nằm ở `src/train.py`; gradual ở `src/gradual_train.py` và `src/unfreezing.py`.
Kết quả gradual gồm legacy và complete_v1; lịch thực tế phải lấy từ
`unfreeze_schedule.json` thay vì sơ đồ khái quát. Các báo cáo 5 mô hình đã ghi rõ
phần backbone còn đóng băng trong bản legacy. Không gọi kết quả train hiện tại là
bằng chứng lâm sàng hoặc bằng chứng loại bỏ quên tri thức nếu chưa đo trực tiếp.

Nguồn số liệu test là JSON/log nội bộ được dẫn trong từng báo cáo, không phải
accuracy công bố trong các bài báo kiến trúc.
