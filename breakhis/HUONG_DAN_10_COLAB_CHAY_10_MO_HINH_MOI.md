# 🚀 HƯỚNG DẪN ĐIỀU PHỐI 10 TÀI KHOẢN GOOGLE COLAB: HUẤN LUYỆN 10 MÔ HÌNH THỊ GIÁC ĐỈNH CAO (BREAKHIS BINARY)

> **Môn học**: Nền tảng Trí tuệ Nhân tạo (CT223H)  
> **Bài toán**: Phân loại Nhị phân Ung thư Vú (Benign vs Malignant) trên toàn bộ dữ liệu 7,909 ảnh (40X, 100X, 200X, 400X).  
> **Cơ chế an toàn**: Tự động lưu tức thời sang Google Drive mỗi khi có `best.pt`, có Early Stopping chống hao pin GPU.

---

## 🏛️ DANH SÁCH 10 MÔ HÌNH ĐƯỢC CHỌN LỌC (4 TRƯỜNG PHÁI KIẾN TRÚC HIỆN ĐẠI)

| STT | Tài khoản Colab | Tên mô hình | Trường phái / Đơn vị sáng tạo | Điểm đột phá công nghệ |
| :---: | :--- | :--- | :--- | :--- |
| **1** | **Colab 1** | **`swin_tiny`** | **Swin Transformer** (Microsoft - ICCV Best Paper) | Tự chú ý phân cấp với cửa sổ trượt (Shifted Windows), chuẩn mực SOTA trong mô bệnh học. |
| **2** | **Colab 2** | **`deit3_small`** | **DeiT III** (Meta AI / Touvron - ECCV 2022) | Vision Transformer thuần túy giải quyết triệt để bài toán thiếu dữ liệu lớn của ViT gốc. |
| **3** | **Colab 3** | **`eva02_tiny`** | **EVA-02** (BAAI - CVPR 2024) 🌟 | Thế hệ ViT mới nhất hiện nay dùng SwiGLU và RoPE (Rotary Position Embeddings), top bảng xếp hạng ImageNet. |
| **4** | **Colab 4** | **`maxvit_tiny`** | **MaxViT** (Google Research - ECCV 2022) 🌟 | Mô hình lai đa trục: kết hợp MBConv (cục bộ) + Block Attention + Grid Attention (toàn cục). |
| **5** | **Colab 5** | **`caformer_s18`** | **CAFormer** (Sea AI Lab / NUS - CVPR 2023) | Kiến trúc MetaFormer lai: 2 tầng đầu dùng Conv bắt chi tiết tế bào, 2 tầng sau dùng Self-Attention bắt quan hệ mô. |
| **6** | **Colab 6** | **`fastvit_s12`** | **FastViT** (Apple - ICCV 2023) | Mô hình lai tái tham số hóa RepMixer của Apple, tốc độ suy luận nhanh gấp 3 lần ViT thông thường. |
| **7** | **Colab 7** | **`convnext_tiny`** | **ConvNeXt** (Meta AI - CVPR 2022) | Tái thiết kế toàn bộ CNN theo triết lý Vision Transformer (Depthwise 7x7, LayerNorm, GELU). |
| **8** | **Colab 8** | **`convnextv2_tiny`** | **ConvNeXt V2** (Meta AI - CVPR 2023) 🌟 | Tích hợp cơ chế Global Response Normalization (GRN) từ Masked Autoencoder chống bão hòa kênh. |
| **9** | **Colab 9** | **`mobilenetv4_medium`** | **MobileNetV4** (Google - ECCV 2024) 🌟 | Kiến trúc siêu nhẹ mới nhất năm 2024 của Google với Universal Inverted Bottleneck (UIB). |
| **10** | **Colab 10** | **`densenet121`** | **DenseNet-121** (Stanford / CheXNet - CVPR) | Chuẩn mực vàng kinh điển trong giới y tế (Feature Reuse liên tục) dùng làm mốc quy chiếu đối chứng. |

---

## 📋 MÃ LỆNH 1-CLICK DÀNH CHO TỪNG TÀI KHOẢN COLAB

Trên mỗi tài khoản Colab, bạn chỉ cần mở 1 notebook mới, kết nối GPU T4, chạy phần chuẩn bị chung, sau đó dán đúng lệnh tương ứng của tài khoản đó.

### Phần chuẩn bị chung (Chạy ở mọi tài khoản):
```python
# 1. Kết nối Google Drive của tài khoản đó
from google.colab import drive
import os
drive.mount('/content/drive')

DRIVE_DIR = "/content/drive/MyDrive/breakhis_backup"
os.makedirs(DRIVE_DIR, exist_ok=True)

# 2. Cài thư viện & tải code
!pip install -q timm albumentations pandas scikit-learn matplotlib seaborn
!unzip -q colab_binary_payload.zip -d /content/breakhis

DATA_ROOT = "/content/breakhis/data/BreaKHis_v1/BreaKHis_v1"
```

---

### Lệnh chạy cụ thể cho từng tài khoản (Chạy Cell tiếp theo):

#### 💻 TÀI KHOẢN 1: Swin Transformer Tiny
```python
!python -m src.train \
    --data-root "$DATA_ROOT" \
    --backbone swin_tiny \
    --task binary \
    --epochs 30 --batch-size 32 --lr 3e-4 \
    --early-stop-patience 8 \
    --sync-dir "$DRIVE_DIR/swin_tiny" \
    --out models/swin_tiny
```

#### 💻 TÀI KHOẢN 2: DeiT III Small (Meta AI ViT)
```python
!python -m src.train \
    --data-root "$DATA_ROOT" \
    --backbone deit3_small \
    --task binary \
    --epochs 30 --batch-size 32 --lr 3e-4 \
    --early-stop-patience 8 \
    --sync-dir "$DRIVE_DIR/deit3_small" \
    --out models/deit3_small
```

#### 💻 TÀI KHOẢN 3: EVA-02 Tiny (SOTA ViT 2024)
```python
!python -m src.train \
    --data-root "$DATA_ROOT" \
    --backbone eva02_tiny \
    --task binary \
    --epochs 30 --batch-size 32 --lr 3e-4 \
    --early-stop-patience 8 \
    --sync-dir "$DRIVE_DIR/eva02_tiny" \
    --out models/eva02_tiny
```

#### 💻 TÀI KHOẢN 4: MaxViT Tiny (Google Multi-Axis ViT)
```python
!python -m src.train \
    --data-root "$DATA_ROOT" \
    --backbone maxvit_tiny \
    --task binary \
    --epochs 30 --batch-size 24 --lr 3e-4 \
    --early-stop-patience 8 \
    --sync-dir "$DRIVE_DIR/maxvit_tiny" \
    --out models/maxvit_tiny
```

#### 💻 TÀI KHOẢN 5: CAFormer S18 (MetaFormer Conv+Attention)
```python
!python -m src.train \
    --data-root "$DATA_ROOT" \
    --backbone caformer_s18 \
    --task binary \
    --epochs 30 --batch-size 32 --lr 3e-4 \
    --early-stop-patience 8 \
    --sync-dir "$DRIVE_DIR/caformer_s18" \
    --out models/caformer_s18
```

#### 💻 TÀI KHOẢN 6: FastViT S12 (Apple RepMixer)
```python
!python -m src.train \
    --data-root "$DATA_ROOT" \
    --backbone fastvit_s12 \
    --task binary \
    --epochs 30 --batch-size 32 --lr 3e-4 \
    --early-stop-patience 8 \
    --sync-dir "$DRIVE_DIR/fastvit_s12" \
    --out models/fastvit_s12
```

#### 💻 TÀI KHOẢN 7: ConvNeXt Tiny (Next-Gen ConvNet)
```python
!python -m src.train \
    --data-root "$DATA_ROOT" \
    --backbone convnext_tiny \
    --task binary \
    --epochs 30 --batch-size 32 --lr 3e-4 \
    --early-stop-patience 8 \
    --sync-dir "$DRIVE_DIR/convnext_tiny" \
    --out models/convnext_tiny
```

#### 💻 TÀI KHOẢN 8: ConvNeXt V2 Tiny (Meta AI 2023 with GRN)
```python
!python -m src.train \
    --data-root "$DATA_ROOT" \
    --backbone convnextv2_tiny \
    --task binary \
    --epochs 30 --batch-size 32 --lr 3e-4 \
    --early-stop-patience 8 \
    --sync-dir "$DRIVE_DIR/convnextv2_tiny" \
    --out models/convnextv2_tiny
```

#### 💻 TÀI KHOẢN 9: MobileNetV4 Medium (Google 2024)
```python
!python -m src.train \
    --data-root "$DATA_ROOT" \
    --backbone mobilenetv4_medium \
    --task binary \
    --epochs 30 --batch-size 32 --lr 3e-4 \
    --early-stop-patience 8 \
    --sync-dir "$DRIVE_DIR/mobilenetv4_medium" \
    --out models/mobilenetv4_medium
```

#### 💻 TÀI KHOẢN 10: DenseNet-121 (Medical Standard Baseline)
```python
!python -m src.train \
    --data-root "$DATA_ROOT" \
    --backbone densenet121 \
    --task binary \
    --epochs 30 --batch-size 32 --lr 3e-4 \
    --early-stop-patience 8 \
    --sync-dir "$DRIVE_DIR/densenet121" \
    --out models/densenet121
```

---

## 🏆 KẾT QUẢ ĐẠT ĐƯỢC KHI HOÀN THÀNH

* **Không bao giờ mất dữ liệu**: Cứ mỗi epoch hoặc khi có điểm số cao hơn, checkpoint được copy thẳng về Google Drive của từng tài khoản.
* **Thời gian hoàn thành**: Nhờ chạy song song trên 10 máy, bạn chỉ mất **khoảng 25 - 40 phút** là có trọn vẹn kết quả của cả 10 mô hình SOTA!
* **Báo cáo đồ án AI đẳng cấp**: Bài thuyết trình của bạn sẽ có bảng đối đầu giữa 10 mô hình thuộc đủ 4 trường phái công nghệ (ViT thuần, ViT phân cấp, CNN thế hệ mới 2022-2024, và Mô hình lai của Apple/Google).
