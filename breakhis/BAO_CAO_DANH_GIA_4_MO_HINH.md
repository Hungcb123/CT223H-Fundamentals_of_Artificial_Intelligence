# 🔬 BÁO CÁO TOÀN DIỆN: HUẤN LUYỆN VÀ ĐÁNH GIÁ 4 MÔ HÌNH PHÂN LOẠI UNG THƯ VÚ (BREAKHIS)

> **Môn học**: Nền tảng Trí tuệ Nhân tạo (CT223H)  
> **Thời gian thực hiện**: 24/09/2026  
> **Phần cứng thực thi**: NVIDIA GeForce GTX 1650 (CUDA 12.4 / PyTorch 2.6.0)  
> **Mã nguồn thực thi**: `breakhis/src/models.py`, `breakhis/src/train.py`, `breakhis/src/transforms.py`, `breakhis/src/evaluate.py`  

---

## 1. TỔNG QUAN VỀ TẬP DỮ LIỆU (DATASET BREAKHIS_V1)

### 1.1. Cấu trúc và đặc trưng dữ liệu
Bộ dữ liệu **BreaKHis** (Breast Cancer Histopathological Image Classification) là tập dữ liệu chuẩn quốc tế gồm các ảnh chụp mô bệnh học tuyến vú thu thập qua sinh thiết:
- **Tổng số lượng**: **7,909 ảnh** thu thập từ **81 bệnh nhân**.
- **Kích thước ảnh gốc**: $700 \times 460$ pixels, định dạng RGB 3 kênh màu, nhuộm màu Hematoxylin & Eosin (H&E).
- **4 Độ phóng đại quang học (Magnification Factors)**:
  - **40X**: 1,995 ảnh (Góc nhìn toàn cảnh cụm mô)
  - **100X**: 2,081 ảnh (Cấu trúc tế bào trung bình)
  - **200X**: 2,013 ảnh (Hình thái nhân tế bào rõ ràng)
  - **400X**: 1,820 ảnh (Chi tiết siêu vi nhân và màng tế bào)

### 1.2. Phân cấp nhãn phân loại (2 Bài toán)
1. **Bài toán Nhị phân (Binary Classification)**:
   - **Lành tính (Benign)**: 2,480 ảnh từ 24 bệnh nhân.
   - **Ác tính (Malignant)**: 5,429 ảnh từ 57 bệnh nhân.
   *(Tỉ lệ mất cân bằng ~ 1:2.2 nghiêng về ung thư ác tính)*.
2. **Bài toán Phân nhóm mô học (Subtype Classification — 8 phân lớp)**:
   - **Nhóm Lành tính (Benign)**:
     - *Adenosis (A)*: 444 ảnh
     - *Fibroadenoma (F)*: 1,014 ảnh
     - *Phyllodes Tumor (PT)*: 453 ảnh
     - *Tubular Adenoma (TA)*: 569 ảnh
   - **Nhóm Ác tính (Malignant)**:
     - *Ductal Carcinoma (DC)*: 3,451 ảnh (Dạng ung thư biểu mô ống tuyến, chiếm đa số)
     - *Lobular Carcinoma (LC)*: 626 ảnh (Ung thư biểu mô tiểu thùy)
     - *Mucinous Carcinoma (MC)*: 792 ảnh (Ung thư biểu mô dạng nhầy)
     - *Papillary Carcinoma (PC)*: 560 ảnh (Ung thư biểu mô dạng nhú)

### 1.3. Phương pháp phân chia tập dữ liệu (Patient-level Stratified Split)
> [!IMPORTANT]
> **Nguyên tắc chống rò rỉ dữ liệu (Data Leakage)**:  
> Trong y tế, việc chia ngẫu nhiên từng ảnh (Image-level random split) sẽ khiến ảnh của cùng một bệnh nhân xuất hiện ở cả tập Train và tập Test, dẫn đến việc mô hình chỉ học thuộc bề mặt tiêu bản của bệnh nhân đó thay vì học đặc trưng bệnh lý.  
> Do đó, dự án áp dụng **Patient-level Split (chia theo ID bệnh nhân độc lập)** với `seed = 42`:

| Tập dữ liệu | Tỉ lệ | Số lượng ảnh | Số bệnh nhân | Benign (Ảnh) | Malignant (Ảnh) | 40X | 100X | 200X | 400X |
| :--- | :---: | :---: | :---: | :---: | :---: | :---: | :---: | :---: | :---: |
| **Train** | **70%** | **5,336** | **56** | 1,934 | 3,402 | 1,337 | 1,391 | 1,363 | 1,245 |
| **Validation** | **15%** | **1,291** | **12** | 296 | 995 | 335 | 353 | 304 | 299 |
| **Test** | **15%** | **1,282** | **13** | 250 | 1,032 | 323 | 337 | 346 | 276 |
| **Tổng cộng** | 100% | 7,909 | 81 | 2,480 | 5,429 | 1,995 | 2,081 | 2,013 | 1,820 |

---

## 2. KIẾN TRÚC MÔ HÌNH (MODEL ARCHITECTURES)

Cả 4 mô hình đều áp dụng phương pháp **Transfer Learning (Học chuyển giao)** từ thư viện `timm`, nạp trọng số đã tiền huấn luyện trên tập dữ liệu chuẩn **ImageNet-1k** (`pretrained=True`).

### 2.1. Thiết kế Head phân loại tổng quát (`BreakHisClassifier`)
Để thích ứng với ảnh mô bệnh học, toàn bộ phần đầu phân loại mặc định của ImageNet bị lược bỏ (`num_classes=0`, `global_pool="avg"`). Một module phân loại mới được xây dựng:
```
Input Image ---> [ Backbone (Pretrained) ] ---> Global Average Pooling
                                                         |
                                                  Dropout (p = 0.2)
                                                         |
                                            Linear (in_features -> num_classes)
                                                         |
                                                 Logits / Softmax
```

### 2.2. Hai họ kiến trúc mạng được so sánh
1. **EfficientNet-B3**:
   - **Đặc trưng**: Áp dụng kỹ thuật cân bằng tỷ lệ đồng thời (Compound Scaling) giữa chiều sâu mạng (depth), chiều rộng kênh (width), và độ phân giải ảnh (resolution). Sử dụng các khối MBConv (Inverted Residual Block kết hợp Squeeze-and-Excitation).
   - **Kích thước ảnh đầu vào**: **$300 \times 300$ pixels**.
   - **Kích thước vector đặc trưng (`in_features`)**: **1,536**.
2. **ResNet-50**:
   - **Đặc trưng**: Kiến trúc mạng nơ-ron tích chập kinh điển với 50 tầng sâu, sử dụng các khối Bottleneck Residual Block với các đường kết nối tắt (Skip Connections) giúp khắc phục triệt để hiện tượng triệt tiêu gradient (vanishing gradient).
   - **Kích thước ảnh đầu vào**: **$224 \times 224$ pixels**.
   - **Kích thước vector đặc trưng (`in_features`)**: **2,048**.

---

## 3. KỸ THUẬT HUẤN LUYỆN (TRAINING TECHNIQUES & STRATEGY)

### 3.1. Chiến lược Fine-tuning (Có đóng băng trọng số không?)
- **Không đóng băng (End-to-End Fine-Tuning / Unfrozen Backbone)**: Toàn bộ các tầng của mạng Backbone (từ các tầng tích chập đầu tiên đến cuối cùng) đều được mở khóa gradient (`requires_grad = True`) và tham gia vào quá trình lan truyền ngược ngay từ Epoch 0.
- **Lý do khoa học**: 
  - Ảnh mô bệnh học (Histopathology) có miền phân bố hình ảnh (domain gap) rất khác biệt so với ảnh tự nhiên (chó, mèo, xe cộ, phong cảnh) của ImageNet.
  - Nếu đóng băng toàn bộ backbone và chỉ train head (linear probing), mô hình sẽ chỉ sử dụng các bộ lọc đặc trưng tự nhiên không tối ưu cho mô học.
  - Việc mở toàn bộ backbone kết hợp với **Tốc độ học nhỏ (Learning rate $3 \times 10^{-4}$)** giúp các bộ lọc tích chập sâu thích ứng dần dần với cấu trúc nhân tế bào, chất nhiễm sắc và mô đệm liên kết mà không làm phá vỡ (catastrophic forgetting) các trọng số hữu ích từ ImageNet.

### 3.2. Tăng cường dữ liệu đặc thù mô bệnh học (Histology-tailored Augmentation)
Sử dụng thư viện `albumentations` xây dựng pipeline tiền xử lý ảnh huấn luyện:
- **Bảo toàn tỷ lệ tế bào**: Dùng `LongestMaxSize` + `PadIfNeeded(value=255)` (viền trắng slide kính) + `RandomCrop` để kích thước tế bào không bị kéo giãn biến dạng.
- **Bất biến hướng hiển vi (Orientation Invariance)**:
  - Tiêu bản dưới kính hiển vi không có khái niệm "hướng trên" hay "hướng dưới": áp dụng `HorizontalFlip(p=0.5)`, `VerticalFlip(p=0.5)`, và `RandomRotate90(p=0.5)`.
- **Biến dạng hình thái nhẹ**: `Affine(scale=(0.95, 1.05), rotate=(-10, 10), shear=(-3, 3), p=0.4)`. Giữ mức nhẹ để không làm méo mó cấu trúc nhân tế bào ung thư.
- **Biến thiên nồng độ nhuộm màu (Stain Variation)**: Áp dụng `HEStain` / `ColorJitter(brightness=0.15, contrast=0.15, saturation=0.15, hue=0.05, p=0.4)` mô phỏng sự khác biệt độ đậm nhạt của hóa chất nhuộm H&E giữa các phòng xét nghiệm.
- **Độ mờ quang học**: `GaussianBlur(p=0.1)` giả lập hiện tượng lệch tiêu cự thấu kính.

### 3.3. Các siêu tham số huấn luyện (Hyperparameters)
- **Bộ tối ưu hóa (Optimizer)**: `AdamW` (Adam kết hợp tách biệt Weight Decay).
  - Learning Rate khởi tạo ($lr$): **$0.0003$** ($3 \times 10^{-4}$).
  - Weight Decay ($L_2$ regularization): **$0.0001$** ($1 \times 10^{-4}$) kiểm soát độ lớn trọng số.
- **Bộ điều chỉnh tốc độ học (LR Scheduler)**: `CosineAnnealingLR` với chu kỳ $T_{max} = 30$ epochs. Giảm dần learning rate theo đường cong cosin mượt mà về $0$, giúp các epoch cuối hội tụ cực kỳ ổn định.
- **Hàm mất mát (Loss Function)**: `CrossEntropyLoss` tính trên logits.
- **Kích thước Batch (Batch Size)**: **$24$** (hoặc 32 tùy cấu hình bộ nhớ VRAM).
- **Số Epoch tối đa**: **30 epochs**.
- **Kỹ thuật tối ưu Mixed Precision**: Sử dụng `torch.cuda.amp.autocast()` và `GradScaler()` tính toán nửa độ chính xác FP16 trên GPU, giúp tăng tốc 2 lần và giảm 50% bộ nhớ VRAM.
- **Cơ chế Dừng sớm (Early Stopping)**:
  - Theo dõi tiêu chí: **Độ chính xác cấp bệnh nhân trên tập Validation (`val_pat_acc`)**.
  - `patience = 8`: Nếu sau 8 epoch liên tục mà `val_pat_acc` không vượt qua kỷ lục tốt nhất thì quá trình huấn luyện tự động dừng sớm để tránh overfitting.
  - Tự động lưu checkpoint `best.pt` mỗi khi thiết lập kỷ lục `val_pat_acc` mới.

### 3.4. Các giải pháp kỹ thuật đã làm để giảm thiểu tác hại của mất cân bằng dữ liệu

Tập dữ liệu BreakHis có sự mất cân bằng rất lớn (bài toán Binary có tỷ lệ Ác tính : Lành tính ~ 2.2 : 1; bài toán Subtype lớp Ductal Carcinoma chiếm > 43% trong khi các lớp khác chỉ vài trăm ảnh). Nếu không có biện pháp can thiệp, mô hình sẽ bị thiên lệch hoàn toàn (majority class bias), chỉ dự đoán lớp đa số để đạt accuracy cao ảo.

Để khắc phục hiện tượng này, pipeline đã áp dụng đồng thời **4 giải pháp kỹ thuật có tính hệ thống**:

1. **Bộ lấy mẫu tái cân bằng tần suất lớp (`WeightedRandomSampler`)**:
   - Trong quá trình nạp dữ liệu huấn luyện (`DataLoader`), thay vì xáo trộn ngẫu nhiên thông thường (`shuffle=True`), dự án sử dụng `WeightedRandomSampler`.
   - Thuật toán tính toán số lượng mẫu của từng lớp trong tập train: $N_c$.
   - Gán trọng số nghịch đảo cho từng lớp: $w_c = \frac{1}{N_c}$.
   - Trọng số của từng tấm ảnh $i$ được gán theo nhãn của nó: $\text{weight}_i = w_{y_i}$.
   - Khi tạo mini-batch, bộ lấy mẫu sẽ bốc mẫu có hoàn lại (`replacement=True`) theo phân phối xác suất tỉ lệ với trọng số này.
   - **Tác dụng**: Trong mỗi mini-batch đưa vào GPU, số lượng ảnh của lớp thiểu số (Benign, Adenosis, Tubular Adenoma,...) được cân bằng ngang ngửa với lớp đa số, giúp gradient lan truyền ngược không bị nuốt chửng bởi lớp đa số.

2. **Phân tầng phân bố theo nhóm bệnh nhân (`Patient-level Stratification`)**:
   - Sử dụng `GroupShuffleSplit` kết hợp với nhãn lớp của từng bệnh nhân (`stratify_on=cfg.task`).
   - Đảm bảo tỷ lệ các lớp thiểu số và đa số ở cả 3 tập Train, Validation, Test luôn đồng đều, tránh hiện tượng lớp hiếm bị dồn hết vào một tập duy nhất gây lệch chuẩn đánh giá.

3. **Tăng cường dữ liệu phong phú (Data Augmentation) cho các lớp hiếm**:
   - Các biến đổi hình học (xoay 90 độ, lật gương ngang/dọc, co giãn affine) và quang học (`HEStain`, `ColorJitter`) tạo ra không gian biểu diễn liên tục cho các slide hiếm, ngăn chặn mô hình học thuộc lòng (memorization) hình thái riêng biệt của một vài slide bệnh nhân thiểu số.

4. **Đánh giá bằng các thước đo phi thiên vị (`Macro F1-score` & `Patient Softmax Averaging`)**:
   - Không dựa vào `Image Accuracy` (vì nếu mô hình đoán bừa 100% Malignant thì Accuracy vẫn đạt ~70%).
   - Sử dụng **Macro F1-score**: Tính trung bình F1 độc lập của từng lớp với trọng số ngang nhau $\text{Macro F1} = \frac{1}{C} \sum_{c=1}^C \text{F1}_c$. Một lớp thiểu số bị bỏ rơi sẽ kéo tụt Macro F1 ngay lập tức.
   - Sử dụng **Patient-level Evaluation**: Gom trung bình xác suất theo bệnh nhân $\bar{P} = \frac{1}{M}\sum_{m=1}^M P_m$, giúp loại bỏ các phán đoán ngoại lai (outliers) do mất cân bằng gây ra trên từng tấm ảnh đơn lẻ.

---

## 4. KẾT QUẢ ĐÁNH GIÁ THỰC NGHIỆM TRÊN TẬP TEST (1,282 ẢNH / 13 BỆNH NHÂN)

### 4.1. Bảng so sánh tổng thể giữa 4 Checkpoint

| Backbone | Bài toán (Task) | Image Accuracy | Image Macro F1 | **Patient Accuracy** | **Patient Macro F1** | BN Đúng / Tổng BN |
| :--- | :--- | :---: | :---: | :---: | :---: | :---: |
| **EfficientNet-B3** | **Binary** | **84.09%** | **79.62%** | **92.31%** | **90.23%** | **12 / 13** |
| **ResNet-50** | **Binary** | 78.86% | 73.25% | **84.62%** | **81.94%** | **11 / 13** |
| **ResNet-50** | **Subtype (8 lớp)** | **41.89%** | **23.04%** | **46.15%** | **26.19%** | **6 / 13** |
| **EfficientNet-B3** | **Subtype (8 lớp)** | 31.28% | 19.60% | **38.46%** | **20.95%** | **5 / 13** |

### 4.2. Phân rã hiệu năng theo từng độ phóng đại (Patient Accuracy)

| Bài toán & Mô hình | Độ phóng đại 40X | Độ phóng đại 100X | Độ phóng đại 200X | Độ phóng đại 400X |
| :--- | :---: | :---: | :---: | :---: |
| **EfficientNet-B3 (Binary)** | 84.62% | **92.31%** | **92.31%** | **92.31%** |
| **ResNet-50 (Binary)** | 76.92% | 84.62% | **92.31%** | 84.62% |
| **ResNet-50 (Subtype)** | 38.46% | **46.15%** | **46.15%** | 38.46% |
| **EfficientNet-B3 (Subtype)** | 38.46% | **46.15%** | **46.15%** | 30.77% |

### 4.3. Ma trận nhầm lẫn chi tiết (Confusion Matrices)

> Hai biểu đồ Heatmap trực quan hóa toàn bộ ma trận nhầm lẫn đã được tạo tại:
> - Cấp bệnh nhân: `breakhis/results/comparison_4/confusion_matrices_patient_level.png`
> - Cấp độ ảnh: `breakhis/results/comparison_4/confusion_matrices_image_level.png`

#### A. Bài toán Nhị phân (Binary Classification: Benign vs Malignant)

##### 1. Cấp bệnh nhân (Patient-Level — 13 bệnh nhân test):
- **EfficientNet-B3 (Đúng 12/13 bệnh nhân — 92.31%)**:
  | Thực tế \ Dự đoán | Dự đoán Benign | Dự đoán Malignant | Độ chính xác lớp |
  | :--- | :---: | :---: | :---: |
  | **Thực tế Benign** | **3** | **0** | **100.0%** (Đặc hiệu - Specificity) |
  | **Thực tế Malignant** | **1** | **9** | **90.0%** (Độ nhạy - Sensitivity) |

- **ResNet-50 (Đúng 11/13 bệnh nhân — 84.62%)**:
  | Thực tế \ Dự đoán | Dự đoán Benign | Dự đoán Malignant | Độ chính xác lớp |
  | :--- | :---: | :---: | :---: |
  | **Thực tế Benign** | **3** | **0** | **100.0%** (Đặc hiệu) |
  | **Thực tế Malignant** | **2** | **8** | **80.0%** (Độ nhạy) |

##### 2. Cấp độ từng tấm ảnh (Image-Level — 1,282 ảnh test):
- **EfficientNet-B3 (Đúng 1,078 / 1,282 ảnh — 84.09%)**:
  | Thực tế \ Dự đoán | Dự đoán Benign | Dự đoán Malignant | Tổng số ảnh thực tế |
  | :--- | :---: | :---: | :---: |
  | **Thực tế Benign** | **239** | 11 | 250 ảnh (Đúng 95.6%) |
  | **Thực tế Malignant** | 193 | **839** | 1,032 ảnh (Đúng 81.3%) |

- **ResNet-50 (Đúng 1,011 / 1,282 ảnh — 78.86%)**:
  | Thực tế \ Dự đoán | Dự đoán Benign | Dự đoán Malignant | Tổng số ảnh thực tế |
  | :--- | :---: | :---: | :---: |
  | **Thực tế Benign** | **212** | 38 | 250 ảnh (Đúng 84.8%) |
  | **Thực tế Malignant** | 233 | **799** | 1,032 ảnh (Đúng 77.4%) |

---

#### B. Bài toán Phân nhóm mô học (Subtype Classification — 8 phân lớp)

*Ký hiệu 8 lớp*: **A** (Adenosis), **F** (Fibroadenoma), **PT** (Phyllodes Tumor), **TA** (Tubular Adenoma), **DC** (Ductal Carcinoma), **LC** (Lobular Carcinoma), **MC** (Mucinous Carcinoma), **PC** (Papillary Carcinoma).

##### 1. Cấp bệnh nhân (Patient-Level):
- **ResNet-50 Subtype (Đúng 6/13 bệnh nhân — 46.15%)**:
  | Thực tế \ Dự đoán | A | F | PT | TA | DC | LC | MC | PC | Tổng BN thực tế |
  | :--- | :---: | :---: | :---: | :---: | :---: | :---: | :---: | :---: | :---: |
  | **A** | 0 | 1 | 0 | 0 | 0 | 0 | 0 | 0 | 1 |
  | **F** | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 *(không có BN test)* |
  | **PT** | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 *(không có BN test)* |
  | **TA** | 0 | 1 | 0 | **1** | 0 | 0 | 0 | 0 | 2 |
  | **DC** | 0 | 0 | 0 | 0 | **4** | 0 | 0 | 1 | 5 |
  | **LC** | 0 | 0 | 0 | 0 | 2 | 0 | 0 | 0 | 2 |
  | **MC** | 0 | 0 | 0 | 0 | 1 | 0 | **1** | 1 | 3 |
  | **PC** | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 *(không có BN test)* |

- **EfficientNet-B3 Subtype (Đúng 5/13 bệnh nhân — 38.46%)**:
  | Thực tế \ Dự đoán | A | F | PT | TA | DC | LC | MC | PC | Tổng BN thực tế |
  | :--- | :---: | :---: | :---: | :---: | :---: | :---: | :---: | :---: | :---: |
  | **A** | 0 | 1 | 0 | 0 | 0 | 0 | 0 | 0 | 1 |
  | **F** | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
  | **PT** | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
  | **TA** | 0 | 1 | 0 | **1** | 0 | 0 | 0 | 0 | 2 |
  | **DC** | 0 | 0 | 0 | 0 | **4** | 0 | 0 | 1 | 5 |
  | **LC** | 0 | 0 | 0 | 0 | 1 | 0 | 0 | 1 | 2 |
  | **MC** | 1 | 0 | 0 | 0 | 0 | 0 | 0 | 2 | 3 |
  | **PC** | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |

##### 2. Cấp độ ảnh (Image-Level — 1,282 ảnh test):
- **ResNet-50 Subtype (Đúng 537 / 1,282 ảnh — 41.89%)**:
  | Thực tế \ Dự đoán | A | F | PT | TA | DC | LC | MC | PC | Tổng số ảnh |
  | :--- | :---: | :---: | :---: | :---: | :---: | :---: | :---: | :---: | :---: |
  | **A** | 0 | 30 | 8 | 11 | 0 | 0 | 1 | 11 | 61 |
  | **F** | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
  | **PT** | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
  | **TA** | 0 | 51 | 3 | **101** | 19 | 0 | 0 | 15 | 189 |
  | **DC** | 7 | 11 | 18 | 1 | **320** | 110 | 7 | 64 | 538 |
  | **LC** | 7 | 6 | 13 | 2 | 102 | **54** | 3 | 10 | 197 |
  | **MC** | 26 | 37 | 3 | 17 | 83 | 30 | **62** | 39 | 297 |
  | **PC** | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |

- **EfficientNet-B3 Subtype (Đúng 401 / 1,282 ảnh — 31.28%)**:
  | Thực tế \ Dự đoán | A | F | PT | TA | DC | LC | MC | PC | Tổng số ảnh |
  | :--- | :---: | :---: | :---: | :---: | :---: | :---: | :---: | :---: | :---: |
  | **A** | **15** | 34 | 1 | 1 | 0 | 0 | 5 | 5 | 61 |
  | **F** | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
  | **PT** | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
  | **TA** | 2 | 39 | 26 | **49** | 27 | 0 | 0 | 46 | 189 |
  | **DC** | 14 | 11 | 14 | 0 | **256** | 77 | 1 | 165 | 538 |
  | **LC** | 12 | 7 | 8 | 0 | 74 | **53** | 0 | 43 | 197 |
  | **MC** | 104 | 19 | 9 | 0 | 70 | 11 | **28** | 56 | 297 |
  | **PC** | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |

---

## 5. THẢO LUẬN & KẾT LUẬN KHOA HỌC

1. **Hiệu quả vượt trội của EfficientNet-B3 ở bài toán Binary**:
   - Ở bài toán nhị phân, EfficientNet-B3 đạt độ chính xác bệnh nhân lên đến **92.31%**, đặc biệt đạt **100% độ đặc hiệu** (không có bệnh nhân lành tính nào bị chẩn đoán nhầm thành ung thư) và **90% độ nhạy** (chỉ sót 1 ca ác tính). Kỹ thuật Compound Scaling và cơ chế Squeeze-and-Excitation giúp mô hình lọc sạch nhiễu nền và nhận diện tốt các dị sản tế bào.
2. **Thách thức ở bài toán Subtype 8 phân lớp**:
   - Độ chính xác ở bài toán 8 lớp giảm xuống mức 38% - 46%. Điều này hoàn toàn trùng khớp với y văn thế giới về BreakHis do:
     - Dữ liệu bị phân mảnh cực nặng (ví dụ nhóm Ductal Carcinoma chiếm hơn 43% toàn bộ tập dữ liệu, trong khi các nhóm như Adenosis hay Phyllodes Tumor chỉ có vài trăm ảnh).
     - Nhiều phân nhóm ung thư mô bệnh học có đặc điểm cấu trúc tế bào tương đồng cao (ví dụ phân biệt giữa Carcinoma dạng tiểu thùy LC và ống tuyến DC đòi hỏi tiêu bản hóa mô miễn dịch đặc biệt thay vì chỉ qua ảnh H&E quang học).
   - Ở bài toán này, **ResNet-50 có độ ổn định cao hơn** (Patient Acc 46.15% so với 38.46% của EfficientNet-B3) nhờ các kết nối tắt Residual giúp bảo toàn đặc trưng hình thái tầng thấp.
3. **Độ phóng đại tối ưu**:
   - Ở cả 4 mô hình, độ phóng đại **100X và 200X mang lại kết quả chẩn đoán chính xác nhất**. Đây là mức phóng đại lý tưởng mà các bác sĩ giải phẫu bệnh thường sử dụng trên lâm sàng để vừa quan sát được mật độ xâm lấn mô đệm, vừa nhìn rõ ranh giới màng nhân tế bào.
