# 🏛️ SO SÁNH CHUYÊN SÂU KIẾN TRÚC MÔ HÌNH: RESNET-50 VS EFFICIENTNET-B3 TRONG BÀI TOÁN PHÂN LOẠI ẢNH MÔ BỆNH HỌC (BREAKHIS)

> **Môn học**: Nền tảng Trí tuệ Nhân tạo (CT223H)
> **Dự án**: Phân loại ung thư vú trên bộ dữ liệu BreaKHis
> **Tác giả tài liệu**: Báo cáo kỹ thuật đối sánh kiến trúc Deep Learning

---

## 1. TỔNG QUAN VÀ BỐI CẢNH LỊCH SỬ

| Đặc điểm                                        | ResNet-50                                                                                                               | EfficientNet-B3                                                                                                              |
| :-------------------------------------------------- | :---------------------------------------------------------------------------------------------------------------------- | :--------------------------------------------------------------------------------------------------------------------------- |
| **Công bố bởi**                            | Kaiming He et al. (Microsoft Research)                                                                                  | Mingxing Tan & Quoc V. Le (Google Research)                                                                                  |
| **Hội nghị / Năm**                         | **CVPR 2016** (Best Paper Award)                                                                                  | **ICML 2019**                                                                                                          |
| **Bài báo gốc**                            | *"Deep Residual Learning for Image Recognition"*                                                                      | *"EfficientNet: Rethinking Model Scaling for Convolutional Neural Networks"*                                               |
| **Đột phá cốt lõi**                      | Giải quyết vấn đề**suy biến gradient** (vanishing gradient) bằng **Identity Shortcut Connections**.  | Giải quyết bài toán**tối ưu hóa quy mô mô hình** bằng **Compound Scaling** và **MBConv + SE**. |
| **Số lượng tham số (Params)**             | **23,512,130** (~23.5M)                                                                                           | **10,699,306** (~10.7M) *(Ít hơn **54.5%**)*                                                                 |
| **Kích thước ảnh đầu vào**             | **$224 \times 224$ pixels** | **$300 \times 300$ pixels** *(Độ phân giải cao hơn **79%**)* |                                                                                                                              |
| **Số chiều đặc trưng (`in_features`)** | **2,048**                                                                                                         | **1,536**                                                                                                              |
| **Hàm kích hoạt (Activation)**             | **ReLU**                                                                                                          | **SiLU (Swish)**                                                                                                       |
| **Cơ chế Chú ý (Attention)**              | Không có (Vanilla Convolution)                                                                                        | **Squeeze-and-Excitation (SE)** ở mọi block                                                                          |

---

## 2. BẢNG SO SÁNH THÔNG SỐ KỸ THUẬT ĐỐI ĐẦU (HEAD-TO-HEAD SPECIFICATIONS)

```
+----------------------------------------------------------------------------------------------------+
| TIÊU CHÍ                  | RESNET-50                           | EFFICIENTNET-B3                  |
+---------------------------+-------------------------------------+----------------------------------+
| Khối xây dựng cơ sở       | Bottleneck Residual Block           | MBConv Block (Inverted Residual) |
| Kiểu tích chập            | Standard 2D Convolution             | Depthwise Separable Convolution  |
| Cơ chế Attention          | Không có                            | Squeeze-and-Excitation (SE 0.25) |
| Phương pháp Mở rộng       | Mở rộng đơn chiều (chỉ tăng Depth)  | Compound Scaling (Depth-Width-Res)|
| Số tầng tích chập sâu     | 50 tầng                             | 26 khối MBConv (~130+ sub-layers)|
| Trọng số bộ nhớ (Weights) | ~90 MB                              | ~42 MB (Gọn nhẹ hơn gấp 2.1 lần) |
| Flops lý thuyết           | ~4.1 GFLOPs                         | ~1.8 GFLOPs (Tiết kiệm >56%)     |
| Điểm móc Grad-CAM         | layer4[-1] (Bottleneck cuối)        | conv_head (Conv 1x1 trước pool)  |
+----------------------------------------------------------------------------------------------------+
```

---

## 3. PHÂN TÍCH CHI TIẾT KHỐI XÂY DỰNG CỐT LÕI (CORE BUILDING BLOCKS)

Sự khác biệt căn bản nhất giữa ResNet-50 và EfficientNet-B3 nằm ở cấu trúc của từng khối xử lý đặc trưng.

### 3.1. Khối Bottleneck của ResNet-50 (Thu hẹp rồi mở rộng)

Khối Bottleneck của ResNet-50 sử dụng nguyên lý "nén - tích chập - mở rộng" để giảm chi phí tính toán cho phép tích chập $3 \times 3$:

```mermaid
graph TD
    Input[Input: C kênh] --> Conv1[Conv 1x1: Nén về C/4 kênh + BN + ReLU]
    Conv1 --> Conv2[Conv 3x3: Trích xuất không gian + BN + ReLU]
    Conv2 --> Conv3[Conv 1x1: Khôi phục lại C kênh + BN]
    Input -->|Identity Shortcut| Add(( + ))
    Conv3 --> Add
    Add --> Out[Output: ReLU]
```

- **Công thức toán học**:
  $$
  y = \mathcal{F}(x, \{W_i\}) + x$$  
  Nếu kích thước không khớp, một phép chiếu tuyến tính $1 \times 1$ được áp dụng cho nhánh shortcut: $y = \mathcal{F}(x, \{W_i\}) + W_s x$.
  $$
- **Ưu điểm**: Đường truyền tín hiệu thẳng (identity mapping) giúp đạo hàm lan truyền trực tiếp về các tầng đầu tiên mà không bị suy hao.

---

### 3.2. Khối MBConv của EfficientNet-B3 (Inverted Residual + Depthwise + SE)

EfficientNet đảo ngược hoàn toàn triết lý của ResNet: **"Mở rộng - Tích chập chiều sâu - Chú ý kênh - Nén tuyến tính"**.

```mermaid
graph TD
    Input[Input: C kênh] --> Exp[Conv 1x1 Expansion: Mở rộng lên 6*C kênh + BN + SiLU]
    Exp --> DW[Depthwise Conv 3x3 hoặc 5x5: Tích chập theo từng kênh độc lập + BN + SiLU]
    DW --> SE[Module Squeeze-and-Excitation: Tự động đánh trọng số kênh quan trọng]
    SE --> Proj[Conv 1x1 Projection: Nén tuyến tính về C' kênh - KHÔNG ReLU]
    Input -->|Residual Shortcut nếu cùng kích thước| Add(( + ))
    Proj --> Add
    Add --> Out[Output]
```

- **3 Đột phá kỹ thuật trong MBConv**:
  1. **Depthwise Separable Convolution**: Tách phép tích chập thành 2 bước (Depthwise quét không gian từng kênh + Pointwise $1 \times 1$ tổ hợp các kênh). Giúp giảm khối lượng tính toán từ $K \times K \times C_{in} \times C_{out}$ xuống còn:
     $$
     \text{Chi phí} = K \times K \times C_{in} + C_{in} \times C_{out}
     $$

     *(Giảm từ 8 đến 9 lần chi phí tính toán so với tích chập thông thường)*.
  2. **Cơ chế Squeeze-and-Excitation (SE Attention)**: Đánh giá mức độ quan trọng của từng kênh đặc trưng.
  3. **Linear Bottleneck**: Tầng chiếu cuối cùng không sử dụng hàm kích hoạt phi tuyến (như ReLU) để tránh làm phá hủy các thông tin đặc trưng giá trị âm.

---

## 4. CƠ CHẾ CHÚ Ý KÊNH (SQUEEZE-AND-EXCITATION ATTENTION) TRÊN EFFICIENTNET

Khác với ResNet-50 xem mọi kênh đặc trưng có tầm quan trọng như nhau, EfficientNet-B3 tích hợp module SE trong từng khối MBConv:

1. **Bước 1: Squeeze (Nén toàn cục)**Sử dụng Global Average Pooling để nén bản đồ không gian $H \times W \times C$ thành một vector mô tả toàn cục $1 \times 1 \times C$:
   $$
   z_c = \frac{1}{H \times W} \sum_{i=1}^H \sum_{j=1}^W u_c(i, j)
   $$
2. **Bước 2: Excitation (Kích thích & Học tương quan kênh)**Đưa vector $z$ qua 2 tầng Fully Connected với hệ số giảm chiều $r = 0.25$ để học mối tương quan phi tuyến giữa các kênh:
   $$
   s = \sigma\left(W_2 \cdot \text{SiLU}(W_1 \cdot z)\right)$$  
   với $\sigma$ là hàm Sigmoid, trả về vector trọng số $s \in [0, 1]^C$.
   $$
3. **Bước 3: Scale (Tái định cỡ)**
   Nhân bản đồ đặc trưng ban đầu với trọng số chú ý tương ứng:
   $$
   \tilde{x}_c = s_c \cdot u_c
   $$

> [!TIP]
> **Ý nghĩa thực tế trên ảnh mô bệnh học (Histopathology)**:
> Thuốc nhuộm H&E tạo ra các vùng đệm màu hồng (Eosin) và nhân tế bào màu xanh tím (Hematoxylin). Module SE cho phép mạng tự động gán trọng số cao cho các kênh phản ứng mạnh với nhân dị dạng ung thư và giảm trọng số các kênh chứa khoảng trắng hoặc chất nền liên kết bình thường.

---

## 5. TRIẾT LÝ QUY MÔ MÔ HÌNH: ĐƠN CHIỀU VS PHỨC HỢP (COMPOUND SCALING)

### 5.1. ResNet: Mở rộng đơn chiều (Single-dimension Scaling)

Khi muốn tăng sức mạnh cho ResNet, cách tiếp cận truyền thống là **chỉ tăng số tầng sâu (Depth)**:

- ResNet-18 $\to$ ResNet-34 $\to$ ResNet-50 $\to$ ResNet-101 $\to$ ResNet-152.
- **Hạn chế**: Khi mạng quá sâu mà không tăng độ phân giải ảnh hoặc số kênh, các tầng sau cùng sẽ gặp hiện tượng bão hòa thông tin (diminishing returns).

### 5.2. EfficientNet: Cân bằng đồng thời (Compound Scaling)

Tan & Le (2019) chứng minh rằng: để đạt hiệu năng tối đa trên một mức tài nguyên tính toán (FLOPS), 3 yếu tố phải tăng một cách cân bằng theo công thức:

- **Độ sâu (Depth)**: $d = \alpha^\phi$
- **Độ rộng kênh (Width)**: $w = \beta^\phi$
- **Độ phân giải (Resolution)**: $r = \gamma^\phi$

Thỏa mãn điều kiện: $\alpha \cdot \beta^2 \cdot \gamma^2 \approx 2$ và $\alpha \ge 1, \beta \ge 1, \gamma \ge 1$.

Với **EfficientNet-B3**, hệ số quy mô được tối ưu để:

- Tăng độ sâu mạng lên $\times 1.4$
- Tăng số kênh đặc trưng lên $\times 1.2$
- **Tăng độ phân giải đầu vào lên $300 \times 300$** (thay vì $224 \times 224$ như ResNet-50).

---

## 6. SO SÁNH HÀNH VI VÀ KẾT QUẢ THỰC TẾ TRÊN TẬP DỮ LIỆU BREAKHIS

Từ kết quả đánh giá thực tế của dự án trên tập kiểm thử **1,282 ảnh / 13 bệnh nhân**, hai mô hình bộc lộ các ưu nhược điểm rõ rệt:

| Bài toán                       | Chỉ số đánh giá       |          ResNet-50          |       EfficientNet-B3       |      Chênh lệch (EffNet vs ResNet)      |
| :------------------------------- | :------------------------- | :-------------------------: | :-------------------------: | :---------------------------------------: |
| **Binary (Lành vs Ác)**  | **Patient Accuracy** | **84.62%** (11/13 BN) | **92.31%** (12/13 BN) |  **+7.69%** (EffNet vượt trội)  |
|                                  | **Patient Macro F1** |           81.94%           |      **90.23%**      |             **+8.29%**             |
|                                  | **Image Accuracy**   |           78.86%           |      **84.09%**      |             **+5.23%**             |
| **Subtype (8 phân lớp)** | **Patient Accuracy** | **46.15%** (6/13 BN) |      38.46% (5/13 BN)      | **-7.69%** (ResNet ổn định hơn) |
|                                  | **Patient Macro F1** |      **26.19%**      |           20.95%           |             **-5.24%**             |
|                                  | **Image Accuracy**   |      **41.89%**      |           31.28%           |             **-10.61%**             |

### 6.1. Tại sao EfficientNet-B3 áp đảo ở bài toán Binary?

1. **Lợi thế từ độ phân giải $300 \times 300$**: Ảnh mô học có cấu trúc tế bào vi mô. Input $300 \times 300$ giữ lại được nhiều chi tiết màng nhân và chất nhiễm sắc hơn nhiều so với $224 \times 224$ của ResNet-50.
2. **Cơ chế SE loại bỏ nhiễu thuốc nhuộm**: SE Attention giúp EfficientNet-B3 tập trung vào vùng tế bào tăng sinh bất thường, đạt **100% Specificity** và **90% Sensitivity**.
3. **Hiệu suất tham số cao gấp đôi**: Chỉ cần 10.7M tham số (bằng 45% của ResNet), EfficientNet-B3 vẫn khái quát hóa ranh giới mô lành tính vs ác tính tốt hơn.

### 6.2. Tại sao ResNet-50 lại vượt lên ở bài toán Subtype 8 lớp?

1. **Kháng Overfitting trên tập mẫu siêu nhỏ**: Trong 8 phân lớp của BreakHis, một số phân lớp chỉ có rất ít bệnh nhân. Kiến trúc của ResNet-50 với hàm kích hoạt **ReLU** và cấu trúc tích chập chuẩn có không gian tham số ổn định, không bị phụ thuộc vào các trọng số chú ý SE phức tạp.
2. **Hàm SiLU và SE của EfficientNet dễ bẫy vào Local Minima**: Khi dữ liệu bị mất cân bằng trầm trọng (lớp DC chiếm >43%), các khối SE trong EfficientNet có xu hướng khuếch đại tín hiệu của lớp đa số, khiến mô hình khó nhận diện các phân nhóm ung thư hiếm gặp (LC, MC, TA).

---

## 7. BẢNG TỔNG KẾT ƯU / NHƯỢC ĐIỂM VÀ KHUYẾN NGHỊ THỰC TIỄN

### ResNet-50

- **Ưu điểm**:
  - Kiến trúc kinh điển, cực kỳ ổn định, hội tụ tốt trên dữ liệu đa lớp mất cân bằng nặng.
  - Tương thích tốt với mọi phần cứng và thư viện tăng tốc (TensorRT, ONNX, OpenVINO).
- **Nhược điểm**:
  - Kích thước mô hình lớn (~23.5M params, file nặng ~90MB).
  - Thiếu cơ chế chú ý (attention) để lọc nhiễu không gian tế bào.

### EfficientNet-B3

- **Ưu điểm**:
  - Gọn nhẹ (~10.7M params, file chỉ ~42MB, tiết kiệm bộ nhớ).
  - Khả năng trích xuất đặc trưng vượt trội ở bài toán nhị phân nhờ độ phân giải $300 \times 300$ và SE Attention.
  - Tốc độ suy luận nhanh, tiêu thụ ít FLOPs.
- **Nhược điểm**:
  - Dễ bị thiên lệch (bias) hơn ResNet khi huấn luyện trên các bài toán đa lớp có số lượng mẫu cực kỳ ít nếu không có kỹ thuật phạt mất cân bằng chuyên biệt.

### Khuyến nghị cho đồ án / ứng dụng thực tế:

- **Hệ thống sàng lọc tuyến đầu (Triaging - Lành tính vs Ác tính)**: Chọn **EfficientNet-B3** vì độ chính xác bệnh nhân cao nhất (**92.31%**), kích thước nhẹ, tải nhanh trên các máy tính phòng khám.
- **Hệ thống phân định chi tiết phân nhóm mô học (Subtyping)**: Chọn **ResNet-50** kết hợp các kỹ thuật kết hợp đa độ phóng đại (Multi-magnification fusion) để đảm bảo tính ổn định cao nhất.
