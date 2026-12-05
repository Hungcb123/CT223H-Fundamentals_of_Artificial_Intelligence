# 🧪 KỊCH BẢN THỬ NGHIỆM HUẤN LUYỆN BINARY: CHIẾN LƯỢC ĐÓNG BĂNG TRỌNG SỐ (WEIGHT FREEZING STRATEGIES)

> **Môn học**: Nền tảng Trí tuệ Nhân tạo (CT223H)  
> **Bài toán**: Phân loại Nhị phân Ung thư Vú (Benign vs Malignant) trên BreaKHis  
> **Tập trung**: So sánh hiệu năng và độ ổn định của các chiến lược Transfer Learning trên nhiều kiến trúc mạng.

---

## 1. MỤC TIÊU VÀ CƠ SỞ KHOA HỌC

Trong Transfer Learning (Học chuyển giao), mô hình đã được nạp trọng số huấn luyện sẵn từ **ImageNet** (tập dữ liệu gồm 1.2 triệu ảnh tự nhiên: động vật, đồ vật, phương tiện...). Tuy nhiên, ảnh mô bệnh học tế bào (Histopathology) có đặc trưng hoàn toàn khác biệt so với ảnh tự nhiên. 

Việc thử nghiệm **chiến lược đóng băng trọng số** nhằm trả lời các câu hỏi nghiên cứu quan trọng:
1. **Trọng số ImageNet có đủ tốt nếu không tinh chỉnh?** (Feature Extraction / Frozen)
2. **Việc "làm ấm" Head phân loại (Warmup) có giúp ổn định quá trình hội tụ và tránh làm hỏng trọng số ImageNet ban đầu không?**
3. **Kiến trúc nào (CNN vs Transformer) thích ứng tốt nhất với từng chiến lược?**

---

## 2. BA KỊCH BẢN THỬ NGHIỆM ĐỐI SÁNH

```mermaid
graph LR
    subgraph Kịch bản 1: Frozen
        A1[Epoch 0 - 25] -->|Đóng băng 100% Backbone| B1[Chỉ cập nhật Linear Head]
    end

    subgraph Kịch bản 2: Warmup
        A2[Epoch 0 - 2] -->|Khóa Backbone| B2[Warmup Head ngẫu nhiên]
        B2 --> A3[Epoch 3 - 25] -->|Rã đông toàn bộ| B3[Fine-Tuning vi sai: Backbone 0.1x LR, Head 1x LR]
    end

    subgraph Kịch bản 3: Unfrozen
        A4[Epoch 0 - 25] -->|Mở khóa 100% ngay từ đầu| B4[End-to-End Fine-Tuning với LR 3e-4]
    end
```

| Tiêu chí | Kịch bản 1: `frozen` (Đóng băng hoàn toàn) | Kịch bản 2: `warmup` (Đóng băng 3 epoch đầu) | Kịch bản 3: `unfrozen` (Mở khóa toàn bộ) |
| :--- | :--- | :--- | :--- |
| **Cơ chế hoạt động** | Khóa `requires_grad = False` cho toàn bộ Backbone suốt quá trình train. Chỉ train tầng Linear Head mới. | Khóa Backbone ở 3 epoch đầu. Từ epoch 4 trở đi, rã đông toàn bộ mạng và dùng Learning rate vi sai. | Toàn bộ tham số mở khóa ngay từ Epoch 0 (`requires_grad = True`). |
| **Số tham số huấn luyện** | **Chỉ ~0.02%** (~4,000 tham số của Head phân loại). | **0.02%** ở 3 epoch đầu, sau đó **100%** tham số. | **100% tham số** (~10.7M đến ~28.5M tham số). |
| **Tốc độ huấn luyện** | **Siêu nhanh** (tiết kiệm ~70% thời gian, GPU chỉ tính forward cho backbone). | **Nhanh vừa**, tránh hiện tượng phá vỡ trọng số ImageNet lúc đầu. | **Tiêu chuẩn**, mô hình học sâu vào miền dữ liệu mô bệnh học. |
| **Rủi ro Overfitting** | **Rất thấp** (vì số lượng tham số cần học rất ít). | **Thấp - Trung bình** (tối ưu hóa ổn định). | **Trung bình** (cần Dropout và Augmentation kiểm soát). |

---

## 3. DANH SÁCH MÔ HÌNH THỬ NGHIỆM

Bộ script hỗ trợ 4 họ kiến trúc mạng tiêu biểu:
1. **`resnet50`**: Kiến trúc CNN kinh điển (Residual Connections).
2. **`efficientnet_b3`**: Kiến trúc CNN tối ưu hóa quy mô đa chiều (MBConv + SE Attention).
3. **`swin_tiny`**: Kiến trúc Vision Transformer hiện đại (Shifted Windows Self-Attention).
4. **`densenet121`**: Kiến trúc DenseNet kết nối dày đặc, chuẩn mực trong chẩn đoán y tế.

---

## 4. HƯỚNG DẪN THỰC THI (MÃ NGUỒN CÓ SẴN)

Bộ điều phối tự động đã được lập trình sẵn tại file [run_binary_experiments.py](file:///mnt/d/Project_CT223H_N%E1%BB%81n%20t%E1%BA%A3ng%20tr%C3%AD%20tu%E1%BB%87%20nh%C3%A2n%20t%E1%BA%A1o/breakhis/run_binary_experiments.py).

### 4.1. Chạy trên máy cục bộ (Local)

```bash
# Kiểm tra danh sách các lệnh sẽ chạy (Dry-run không tốn thời gian train):
python3 breakhis/run_binary_experiments.py --dry-run

# Chạy thử nghiệm 2 mô hình (ResNet-50 & EfficientNet-B3) với cả 3 kịch bản đóng băng:
python3 breakhis/run_binary_experiments.py \
    --backbones resnet50 efficientnet_b3 \
    --scenarios frozen warmup unfrozen \
    --epochs 25 --batch-size 32

# Hoặc chạy thử nhanh 1 mô hình đóng băng hoàn toàn (chạy cực nhanh):
python3 -m src.train \
    --data-root data/BreaKHis_v1 \
    --backbone resnet50 \
    --task binary \
    --freeze-backbone \
    --epochs 15 \
    --out models/resnet50_binary_frozen
```

---

### 4.2. Chạy trên Google Colab (Khuyên dùng GPU T4 miễn phí)

Tạo một Cell mới trên Google Colab và dán đoạn mã sau:

```python
# 1. Chạy bộ thí nghiệm đa mô hình Binary với 3 chiến lược đóng băng trọng số
!python run_binary_experiments.py \
    --data-root /content/breakhis/data/BreaKHis_v1/BreaKHis_v1 \
    --backbones resnet50 efficientnet_b3 swin_tiny \
    --scenarios frozen warmup unfrozen \
    --epochs 20 \
    --batch-size 32

# 2. Sau khi chạy xong, nén toàn bộ kết quả và checkpoint về máy
!zip -r binary_experiments_results.zip models/*_binary_* results/
```

---

## 5. Ý NGHĨA KHOA HỌC DÙNG CHO BÁO CÁO VÀ THUYẾT TRÌNH

Khi đưa kết quả thử nghiệm này vào báo cáo môn học, bạn có thể phân tích 3 luận điểm đắt giá:

1. **Hiệu quả tính toán**:
   * Kịch bản `frozen` chứng minh thời gian huấn luyện mỗi epoch giảm đáng kể (từ ~160 giây/epoch xuống còn ~20-30 giây/epoch) vì GPU không cần tính toán và lưu đạo hàm cho hàng chục tầng tích chập sâu.
2. **Đánh giá mức độ chuyển giao miền dữ liệu (Domain Adaptation)**:
   * Nếu kịch bản `frozen` đạt độ chính xác tương đối cao (ví dụ $>80\%$), điều đó chứng minh bộ lọc hình ảnh của ImageNet có tính tổng quát rất tốt ngay cả với ảnh tế bào ung thư.
   * Chênh lệch giữa `frozen` và `unfrozen` phản ánh giá trị thặng dư thực sự của việc Fine-Tuning đối với đặc trưng mô bệnh học.
3. **Ưu thế của Warmup (2-Phase Training)**:
   * Khi khởi tạo ngẫu nhiên một Head phân loại mới, các gradient ban đầu rất hỗn loạn. Kịch bản `warmup` giúp bảo vệ các tầng trích xuất đặc trưng của Backbone khỏi bị "nhiễu" ở các epoch đầu tiên, thường mang lại điểm hội tụ mượt mà và kết quả Test ổn định hơn.
