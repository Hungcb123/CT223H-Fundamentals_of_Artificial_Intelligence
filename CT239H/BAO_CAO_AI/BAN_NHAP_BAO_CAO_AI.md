# TÓM TẮT

Báo cáo trình bày hai project của môn Nền tảng Trí tuệ nhân tạo (CT223H): phân loại ảnh mô bệnh học tuyến vú BreaKHis và tìm đường thông minh trên bản đồ Stanford. Với BreaKHis, bài toán được giới hạn ở hai nhãn lành tính và ác tính. Quá trình thực hiện gồm khảo sát tám kiến trúc, chọn nhóm năm mô hình và đánh giá hai chiến lược học chuyển giao: đóng băng backbone trong các epoch đầu rồi fine-tune (Warmup), và mở khóa dần các nhóm lớp từ sâu đến nông (Gradual Unfreezing). Trong nhóm thực nghiệm, ConvNeXt-Tiny dùng Warmup đạt accuracy ảnh 88,07% và accuracy bệnh nhân 92,31%; ConvNeXt-Tiny dùng Gradual Unfreezing đạt test loss thấp nhất là 0,3440. Các giá trị này thuộc hai lượt huấn luyện khác nhau. Với Route Stanford trên đồ thị 8.193 vị trí và 19.284 cung có hướng, báo cáo trình bày mô hình trạng thái cho tìm đường theo nhãn, hành trình qua các waypoint không thứ tự và cách triển khai A* thông qua phép biến đổi chi phí về UCS. Thực nghiệm cho thấy cả UCS và A* đều tìm ra đúng chi phí cạnh gốc tối ưu (672,76 m trên kịch bản không waypoint và 1.274,26 m trên kịch bản hai waypoint), trong đó StraightLineHeuristic giảm 10,74 lần số trạng thái mở rộng (1.879 xuống 175) và NoWaypointsHeuristic giảm 4,54 lần số trạng thái mở rộng (12.209 xuống 2.692); bộ kiểm thử tự động đạt 15,5/15,5 điểm ở toàn bộ 21 ca basic. Phần thảo luận ghi nhận rõ giả thiết toán học, giới hạn mô hình hóa dữ liệu bản đồ và khác biệt cấu hình của từng project.

# CHƯƠNG 1. GIỚI THIỆU CHUNG

## 1.1. Bối cảnh và hai bài toán

Các phương pháp trí tuệ nhân tạo có thể được tiếp cận qua bài toán học từ dữ liệu và bài toán tìm kiếm trên mô hình đã xác định. Project BreaKHis sử dụng ảnh có nhãn để huấn luyện mô hình phân loại. Project Route Stanford biểu diễn mạng đường đi dưới dạng đồ thị và tìm một lộ trình thỏa mãn các điều kiện được yêu cầu. Hai project được trình bày độc lập, cùng hướng đến việc mô hình hóa bài toán, lựa chọn phương pháp và đánh giá kết quả theo tiêu chí cụ thể.

Trong project BreaKHis, đầu vào là ảnh mô bệnh học tuyến vú, đầu ra là nhãn lành tính hoặc ác tính. Phạm vi thực nghiệm là phân loại ảnh và tổng hợp dự đoán theo bệnh nhân trong bộ dữ liệu đã lưu. Nhãn lành tính không được diễn giải thành kết luận rằng một người không có bệnh. Các kết quả được dùng để học và đánh giá phương pháp, chưa phải kết luận phục vụ chẩn đoán lâm sàng.

Trong project Route, đầu vào gồm bản đồ, vị trí xuất phát, nhãn đích và các nhãn waypoint nếu có. Đầu ra là một chuỗi vị trí nối nhau, kèm chi phí đường đi. Phạm vi gồm các bài toán trong bộ Route Planning của Stanford CS221 và các kịch bản trên bản đồ Stanford đang được cấu hình trong mã nguồn [14].

## 1.2. Mục tiêu thực hiện

Project BreaKHis khảo sát tám kiến trúc đã được huấn luyện trong giai đoạn đầu; sau đó phân tích năm mô hình với hai chiến lược đóng băng. Các câu hỏi chính là: kết quả thay đổi như thế nào giữa hai chiến lược, sự thay đổi có giống nhau trên các backbone hay không, và khác biệt trong lịch mở khóa ảnh hưởng như thế nào đến cách diễn giải kết quả.

Project Route mô hình hóa trạng thái cho tìm đường cơ bản và waypoint không thứ tự; cài đặt phép biến đổi A* về UCS; xây dựng hai heuristic StraightLine và NoWaypoints; đồng thời chuẩn bị kiểm thử, trực quan hóa và so sánh số trạng thái mở rộng, chi phí đường đi, thời gian thực thi.

## 1.3. Phạm vi và cách đánh giá

BreaKHis được đánh giá bằng cross-entropy loss, accuracy ảnh và accuracy bệnh nhân trên các tập đã chia. Route được đánh giá bằng tính hợp lệ của đường đi, mức đáp ứng các điều kiện đích/waypoint và các chỉ số tìm kiếm. Hai nhóm chỉ số có ý nghĩa khác nhau và được phân tích riêng.

Các bảng BreaKHis trong báo cáo được tổng hợp từ JSON/CSV đã lưu. Những số liệu khảo sát chỉ còn trên biểu đồ được ghi là giá trị làm tròn của giai đoạn khảo sát. Với Route Stanford, toàn bộ hình trực quan hóa, bảng so sánh hiệu năng và bảng kiểm thử được trích xuất trực tiếp từ quá trình chạy mã nguồn thực tế trên dữ liệu OpenStreetMap khuôn viên Stanford, có tách bạch giữa thời gian khởi tạo heuristic và thời gian tìm kiếm thuần túy.

## 1.4. Tổ chức báo cáo

Chương 2 trình bày cơ sở lý thuyết. Chương 3 và 4 lần lượt trình bày phương pháp và kết quả BreaKHis. Chương 5 và 6 trình bày mô hình hóa, cài đặt và thực nghiệm Route. Chương 7 tổng kết hai project và nêu hướng phát triển.

# CHƯƠNG 2. CƠ SỞ LÝ THUYẾT

## 2.1. Phân loại ảnh và cấu trúc backbone–head

Mô hình phân loại ảnh có thể được tách thành backbone trích xuất đặc trưng và head dự đoán nhãn. Với ảnh x, backbone tạo véc-tơ z = f(x; θb), sau đó head tạo logits a = g(z; θh). Hàm softmax biến logits thành hai xác suất tương ứng hai nhãn. Dự đoán là nhãn có xác suất lớn hơn. θb và θh lần lượt là tập tham số backbone và head.

CNN học các bộ lọc tích chập trên vùng ảnh cục bộ và tổ chức đặc trưng qua nhiều lớp. Các mô hình Transformer thị giác biểu diễn ảnh bằng các phần tử đặc trưng và dùng cơ chế chú ý để kết hợp thông tin. Kiến trúc lai kết hợp các thành phần tích chập và chú ý. Đây là mô tả về cơ chế biểu diễn; kết quả trên BreaKHis vẫn cần được đánh giá bằng thực nghiệm, không suy ra trực tiếp từ tên kiến trúc.

## 2.2. Học chuyển giao và fine-tuning

Học chuyển giao sử dụng tham số đã được học từ dữ liệu nguồn làm điểm khởi tạo cho bài toán đích. Trong dự án, thư viện timm (PyTorch Image Models — thư viện chuẩn hóa các kiến trúc thị giác máy tính trên PyTorch) được dùng để khởi tạo backbone kèm trọng số tiền huấn luyện trên ImageNet; phần phân loại ban đầu được thay bằng head phục vụ hai nhãn của BreaKHis. Head mới cần học mối liên hệ giữa đặc trưng và nhãn đích, còn backbone có thể được giữ cố định hoặc tiếp tục cập nhật.

Fine-tuning là quá trình cập nhật một phần hoặc toàn bộ các tham số tiền huấn luyện bằng dữ liệu đích. Learning rate quyết định quy mô bước cập nhật. Khi head còn mới, gradient từ head có thể tác động đến các đặc trưng đã học trong backbone. Vì vậy, các cấu hình trong dự án sử dụng giai đoạn head-only hoặc lịch mở khóa từng nhóm để kiểm soát thời điểm backbone tham gia tối ưu. Cơ sở liên quan đến tính chuyển giao đặc trưng và fine-tuning được thảo luận trong [11]–[13]; các lịch cụ thể trong báo cáo là lựa chọn hiện thực của nhóm.

## 2.3. Đóng băng trọng số nghĩa là gì?

Một tham số được đóng băng khi nó không được cập nhật trong bước tối ưu. Trong PyTorch, dự án dùng requires_grad=False cho tham số backbone và xây dựng optimizer từ các tham số được phép học. Backbone vẫn thực hiện phép tính để tạo đặc trưng cho ảnh; đóng băng không có nghĩa là bỏ các lớp đó khỏi mô hình.

Trong cấu hình head-only, có thể mô tả bước cập nhật như sau:

θb(t+1) = θb(t);   θh(t+1) = θh(t) − η · ∂L/∂θh.

Đây là biểu diễn gradient descent nhằm giải thích việc giữ θb cố định; optimizer thực tế của dự án là AdamW. Khi mở khóa, đặt lại requires_grad=True và đưa tham số đó vào optimizer. Chỉ đổi cờ gradient mà không đưa tham số mới vào optimizer sẽ không tạo ra cập nhật như mong muốn.

Cần phân biệt tham số với trạng thái của module. BatchNorm còn có trung bình và phương sai tích lũy; các giá trị này có thể thay đổi trong chế độ train dù tham số affine bị đóng băng. Dropout cũng có hành vi khác giữa train và eval. Bản complete_v1 của dự án đưa các module đã đóng băng về eval, còn bốn lượt gradual legacy không dùng cùng quy ước đó. Khác biệt này được ghi nhận khi đối chiếu kết quả.

Đóng băng có thể giảm số tham số cần cập nhật và giảm một phần công việc tính gradient. Mức giảm bộ nhớ, thời gian và ảnh hưởng đến chất lượng phụ thuộc kiến trúc, pha huấn luyện và môi trường; báo cáo không quy đổi số tham số đóng băng thành một mức tăng tốc chưa được đo.

## 2.4. Chiến lược 1: đóng băng theo epoch — Warmup

Trong báo cáo, Warmup là giai đoạn đầu chỉ huấn luyện head, không phải learning-rate warmup. Nếu số epoch đóng băng là N, các epoch 0 đến N−1 giữ backbone cố định. Từ epoch N, toàn bộ backbone được mở khóa và tiếp tục fine-tune. Dự án dùng learning rate của backbone bằng 0,1 lần learning rate của head khi chuyển pha.

Ví dụ, ConvNeXt-Tiny đóng băng backbone trong epoch 0 và 1. Head học với learning rate cơ sở 1,5 × 10⁻⁴. Từ epoch 2, backbone được cập nhật với learning rate 1,5 × 10⁻⁵, còn head giữ learning rate cơ sở trước khi scheduler điều chỉnh. Optimizer và lịch cosine được tạo lại tại thời điểm mở khóa.

Ý tưởng của lịch này là cho head thích nghi trước khi cập nhật các đặc trưng nguồn. Cách tiếp cận có liên hệ với linear probing rồi fine-tuning trong [11], nhưng số epoch, learning rate và cấu hình của nhóm không được xem là bản tái lập nguyên vẹn bài báo đó. Việc mở toàn bộ backbone sớm cũng tạo nhiều epoch để các lớp cùng thích nghi; hiệu quả cần đọc từ kết quả của từng run.

## 2.5. Chiến lược 2: mở khóa dần theo nhóm lớp — Gradual Unfreezing

Gradual Unfreezing mở lần lượt các nhóm backbone từ gần đầu ra về gần đầu vào. Head được học trước; các nhóm đã mở tiếp tục được cập nhật trong những pha sau. Trong dự án, các pha bắt đầu ở epoch 0, 4, 8, 12 và 16. Lịch này vận dụng ý tưởng mở khóa dần được trình bày trong ULMFiT [12], còn ULMFiT gốc là công trình về xử lý ngôn ngữ.

Sự khác nhau với Warmup nằm ở phạm vi backbone được phép học tại mỗi thời điểm. Warmup chuyển từ không nhóm backbone nào sang toàn bộ backbone. Gradual tăng dần tập nhóm được phép học. Trong cách xây optimizer hiện tại, head dùng learning rate cơ sở; các nhóm backbone theo thứ tự sâu đến nông dùng hệ số 0,1; 0,01; 0,001; 0,001. Mỗi pha tạo lại AdamW và scheduler, nên trạng thái động lượng của optimizer không được giữ xuyên suốt các lần tạo lại.

Một lịch được gọi là gradual không đồng nghĩa toàn bộ mạng đã được mở trước khi kết thúc huấn luyện. Điều đó còn phụ thuộc số nhóm và số pha. Bốn lượt legacy trong dự án còn giữ một phần backbone đóng băng sau 20 epoch. Lượt ResNet complete_v1 gộp backbone thành bốn nhóm bao phủ toàn bộ tham số, nên nhóm cuối được mở ở epoch 16. Lịch của từng lượt được trình bày ở Chương 3.

![Hình 2.1. Phạm vi cập nhật tham số theo epoch của hai lịch ResNet trong dự án; màu thể hiện nhóm được huấn luyện hoặc được giữ cố định.](hinh_breakhis/lich_dong_bang_resnet.png)

## 2.6. Hàm mất mát, chỉ số và lựa chọn checkpoint

Với hai nhãn, cross-entropy cho ảnh i là Lᵢ = −Σc yᵢc log pᵢc, trong đó y là nhãn dạng one-hot và p là xác suất softmax. Loss của tập là trung bình trên các ảnh. Accuracy ảnh là số ảnh dự đoán đúng chia cho số ảnh đánh giá.

Đối với bệnh nhân j có Nj ảnh, dự án tính p̄j = (1/Nj)Σi pji rồi lấy argmax để dự đoán nhãn bệnh nhân. Accuracy bệnh nhân là tỷ lệ bệnh nhân có nhãn dự đoán đúng. Đây không phải trung bình accuracy của các ảnh trong từng bệnh nhân. Với 13 bệnh nhân test, một bệnh nhân tương ứng khoảng 7,69 điểm phần trăm của chỉ số này.

Validation được dùng để chọn checkpoint: ưu tiên patient accuracy cao hơn; khi hòa, chọn validation loss thấp hơn. Sau đó đánh giá checkpoint đã chọn trên test. Vì vậy, best.pt có thể xuất hiện trước epoch cuối. Loss thấp hơn và accuracy cao hơn phản ánh các khía cạnh khác nhau của kết quả; không lấy hai chỉ số từ hai checkpoint khác nhau để mô tả như một mô hình duy nhất.

## 2.7. Mô hình bài toán tìm kiếm và UCS

Bài toán tìm kiếm được xác định bằng tập trạng thái S, trạng thái đầu s0, các hành động hợp lệ, hàm chuyển trạng thái, chi phí chuyển và điều kiện kết thúc. Một đường đi là chuỗi trạng thái nối với nhau bằng các hành động hợp lệ; chi phí đường đi bằng tổng chi phí các bước.

UCS sử dụng hàng đợi ưu tiên để chọn trạng thái có chi phí tích lũy g(s) nhỏ nhất. Khi phát hiện đường tốt hơn tới một trạng thái, thuật toán cập nhật mức ưu tiên và thông tin truy vết. Với chi phí không âm và các điều kiện kết thúc phù hợp của không gian tìm kiếm, có thể lập luận về tính tối ưu của UCS. Khi có cạnh âm, không áp dụng trực tiếp lập luận này. Trong Route, bộ máy UCS nằm trong util.py do bộ bài tập cung cấp; nhóm tập trung vào mô hình bài toán và heuristic.

## 2.8. A*, heuristic và nới lỏng ràng buộc

A* sử dụng f(s) = g(s) + h(s), với h(s) ước lượng chi phí còn lại. Heuristic admissible không lớn hơn chi phí còn lại tối ưu. Heuristic consistent thỏa h(s) ≤ c(s,s′) + h(s′) trên mỗi cạnh. Với h bằng 0 tại các đích, tính nhất quán cho phép biến đổi chi phí cạnh thành c′(s,s′) = c(s,s′) + h(s′) − h(s), không âm.

Tổng chi phí mới dọc đường từ s0 tới đích t là C′ = C + h(t) − h(s0). Vì h(t)=0, mọi đường đến một đích đều được dịch cùng một lượng −h(s0). Do đó thứ tự so sánh chi phí các đường tới đích được giữ trong phép biến đổi này. Đây là cơ sở cài đặt aStarReduction để dùng lại UCS, thay vì viết một bộ tìm kiếm riêng.

Nới lỏng bài toán là bỏ bớt ràng buộc để tạo một bài toán dễ hơn. NoWaypoints bỏ yêu cầu ghé waypoint khi tính h, nhưng bài toán gốc dùng để tìm kiếm vẫn giữ yêu cầu đó. Khoảng cách của bài toán đã nới lỏng là một cận dưới cho chi phí còn lại của bài toán có waypoint, với cùng đồ thị và chi phí.

# CHƯƠNG 3. BREAKHIS: DỮ LIỆU VÀ PHƯƠNG PHÁP

## 3.1. Dữ liệu và hai nhãn đầu ra

BreaKHis là bộ ảnh mô bệnh học tuyến vú do Spanhol và cộng sự giới thiệu [1]. Phiên bản dữ liệu dùng trong thực nghiệm có 7.909 ảnh, thuộc 81 bệnh nhân; ảnh RGB có kích thước gốc 700 × 460 pixel. Bốn độ phóng đại được dùng là 40X, 100X, 200X và 400X. Báo cáo chỉ xét phân loại lành tính/ác tính.

Theo dữ liệu đã lưu, nhóm lành tính có 2.480 ảnh và nhóm ác tính có 5.429 ảnh. Mất cân bằng số ảnh khiến accuracy tổng thể cần được đọc cùng với phân bố dữ liệu và chỉ số theo bệnh nhân. Các lượt huấn luyện dùng weighted random sampling trên train để điều chỉnh cơ hội lấy mẫu theo nhãn.

**Bảng 3.1.** Phân chia số ảnh và số bệnh nhân theo ba tập dữ liệu BreaKHis.

| Tập | Số ảnh | Số bệnh nhân |
|---|---|---|
| Huấn luyện | 5.336 | 56 |
| Validation | 1.291 | 12 |
| Test | 1.282 | 13 |

Patient ID được đọc từ thành phần year-slide_id trong tên ảnh. GroupShuffleSplit chia theo bệnh nhân để ảnh cùng người thuộc cùng fold; hàm này không tự bảo đảm phân tầng nhãn. Split ResNet gradual mới khớp 7.909 filename/fold của parquet EVA02 Warmup. Các lượt không lưu parquet riêng được ghi nhận là chưa đối chiếu trực tiếp split của chính lượt đó.

## 3.2. Tiền xử lý và pipeline

Pipeline gồm đọc ảnh, biến đổi ảnh, chuẩn hóa theo ModelSpec, trích xuất đặc trưng, head nhị phân, tính loss và cập nhật tham số được phép học. Năm model của nhóm so sánh dùng kích thước đầu vào 224 × 224 trong mã nguồn. Dữ liệu train dùng resize/pad/crop, lật, xoay, affine nhẹ, biến đổi màu hoặc stain jitter tùy phiên bản thư viện và Gaussian blur. Validation/test dùng resize/pad/center crop, không áp dụng lấy mẫu ngẫu nhiên như train.

Trong nhóm so sánh, không bật Macenko stain normalization. Việc jitter màu có trong augmentation là thao tác khác với chuẩn hóa stain bằng Macenko. Các thống kê chuẩn hóa của model factory được dùng nhất quán giữa train và đánh giá.

## 3.3. Các mô hình: bài báo và năm công bố

Tám kiến trúc khảo sát ban đầu là ResNet-50, ConvNeXt-Tiny, CAFormer-S18, EVA02-Tiny, Swin-Tiny, DeiT III-Small, MaxViT-Tiny và ConvNeXt V2-Tiny. MobileNetV4-Medium được bổ sung khi hình thành nhóm năm mô hình. Bảng sau phân biệt mốc bản công bố sớm và mốc hội nghị/tạp chí khi hai mốc khác nhau.

**Bảng 3.2.** Các kiến trúc mô hình được khảo sát và đối chiếu cùng bài báo gốc.

| Mô hình | Bài báo gốc | Mốc công bố |
| --- | --- | --- |
| ResNet-50 | Deep Residual Learning for Image Recognition [2] | arXiv 2015; CVPR 2016 |
| ConvNeXt-Tiny | A ConvNet for the 2020s [3] | CVPR 2022 |
| CAFormer-S18 | MetaFormer Baselines for Vision [4] | arXiv 2022; TPAMI 2024 |
| EVA02-Tiny | EVA-02: A Visual Representation for Neon Genesis [5] | arXiv 2023; Image and Vision Computing 2024 |
| Swin-Tiny | Swin Transformer: Hierarchical Vision Transformer using Shifted Windows [6] | ICCV 2021 |
| DeiT III-Small | DeiT III: Revenge of the ViT [7] | ECCV 2022 |
| MaxViT-Tiny | MaxViT: Multi-Axis Vision Transformer [8] | ECCV 2022 |
| ConvNeXt V2-Tiny | ConvNeXt V2: Co-designing and Scaling ConvNets with Masked Autoencoders [9] | CVPR 2023 |
| MobileNetV4-Medium | MobileNetV4: Universal Models for the Mobile Ecosystem [10] | ECCV 2024 |

### 3.3.1. Quy ước đếm tham số, mã định danh timm và số liệu tổng hợp

“Số lượng trọng số” trong bảng được hiểu là số tham số học được: trọng số, bias, hệ số normalization có thể học và embedding. Không cộng running mean, running variance hoặc bộ đếm BatchNorm vào số này. Với Linear(d, 2) có bias, số tham số head là 2d + 2. Với Conv2d, số trọng số là Kh·Kw·Cin·Cout/g, cộng Cout nếu có bias; g là số nhóm tích chập. Như vậy cần xét cả kích thước tensor và cấu hình layer khi đếm, không lấy dung lượng file .pt làm số tham số.

Ở từng tiểu mục kiến trúc bên dưới, “Mã timm” là chuỗi định danh truyền trực tiếp vào hàm timm.create_model(...) của thư viện PyTorch Image Models (timm) để khởi tạo đúng biến thể kiến trúc và bộ trọng số tiền huấn luyện tương ứng. Chuỗi mã này thường mã hóa tên họ mô hình, quy mô biến thể (như tiny, small, medium), cấu hình patch hoặc cửa sổ chú ý (như patch14, window7), nguồn chuyển đổi trọng số nếu có (hậu tố _tf chỉ biến thể chuyển đổi từ bản gốc TensorFlow với quy ước đệm ảnh tương ứng) và độ phân giải đầu vào chuẩn (như 224). Việc ghi rõ mã định danh timm bảo đảm người đọc có thể tái lập chính xác cấu trúc tensor đã sử dụng.

Các số dưới đây được đếm bằng sum(p.numel() for p in model.parameters()) trên wrapper hai nhãn của repo. Backbone là toàn bộ model timm sau thao tác num_classes=0, bao gồm những normalization hoặc phép chiếu đặc trưng còn được giữ lại; head là Linear do wrapper thêm. Tổng bằng backbone cộng head. Phép kiểm kê dùng PyTorch 2.6.0 và timm 1.0.29, không tải trọng số mới và không huấn luyện lại.

**Bảng 3.3.** Số lượng tham số học được của backbone, head nhị phân và tổng mô hình trên wrapper hai nhãn.

| Mô hình | Backbone | Head hai nhãn | Tổng tham số | Số chiều vào head |
| --- | --- | --- | --- | --- |
| ResNet-50 | 23.508.032 | 4.098 | 23.512.130 | 2048 |
| ConvNeXt-Tiny | 27.820.128 | 1.538 | 27.821.666 | 768 |
| CAFormer-S18 | 23.237.936 | 1.026 | 23.238.962 | 512 |
| EVA02-Tiny | 5.502.144 | 386 | 5.502.530 | 192 |
| Swin-Tiny | 27.519.354 | 1.538 | 27.520.892 | 768 |
| DeiT III-Small | 21.674.496 | 770 | 21.675.266 | 384 |
| MaxViT-Tiny | 30.403.528 | 1.026 | 30.404.554 | 512 |
| ConvNeXt V2-Tiny | 27.866.496 | 1.538 | 27.868.034 | 768 |
| MobileNetV4-Medium | 8.434.512 | 2.562 | 8.437.074 | 1280 |

Dấu chấm trong bảng phân cách hàng nghìn; các giá trị là số nguyên tham số. Cấu trúc tensor của năm model ConvNeXt, CAFormer, EVA02, MobileNetV4 và ResNet đã được đối chiếu với checkpoint best lưu trong cả hai chiến lược. Đây là phép đối chiếu tên/kích thước tensor, không phải đánh giá lại accuracy. Bốn model Swin, DeiT III, MaxViT, ConvNeXt V2 chưa có checkpoint khảo sát tương ứng để kiểm tra; các số của chúng là tham chiếu tái dựng từ cấu hình hiện tại.

Các số này không đồng nhất với số tham số thường công bố cho model ImageNet vì phần classifier đã được thay đổi. Đóng băng cũng không làm tổng số tham số giảm: nó thay đổi tập tham số được cập nhật. Nếu lưu toàn bộ state_dict, các tham số đang đóng băng vẫn có trong checkpoint.

### 3.3.2. ResNet-50

Mã timm: resnet50. Wrapper có 23.512.130 tham số, gồm backbone 23.508.032 và head 4.098.

Kiến trúc ResNet-50 dùng stem tích chập 7 × 7, stride 2, rồi max-pooling để giảm kích thước ảnh. Backbone có bốn stage với 3, 4, 6 và 3 bottleneck; số kênh đầu ra lần lượt là 256, 512, 1.024 và 2.048. Mỗi bottleneck dùng chuỗi tích chập 1 × 1 → 3 × 3 → 1 × 1 và nhánh tắt. Khi kích thước đặc trưng khác nhau, nhánh tắt dùng phép chiếu để cộng được với nhánh chính. Khung residual có dạng y = F(x) + S(x), với S là nhánh tắt phù hợp kích thước [2].

Với đầu vào 224 × 224, bốn stage tạo các bản đồ đặc trưng kích thước không gian 56 → 28 → 14 → 7. Global average pooling tạo véc-tơ 2.048 chiều, sau đó wrapper của dự án áp dụng dropout và Linear(2048, 2). ResNet được giữ làm mô hình tham chiếu. Trong complete_v1, layer4 được mở trước, rồi layer3, layer2 và cuối cùng layer1 cùng stem; nhóm này được xác định theo các stage của backbone, không phải theo từng lớp tích chập riêng lẻ.

### 3.3.3. ConvNeXt-Tiny

Mã timm: convnext_tiny. Wrapper có 27.821.666 tham số, gồm backbone 27.820.128 và head 1.538.

ConvNeXt-Tiny sử dụng stem tích chập 4 × 4, stride 4. Bốn stage có số block 3, 3, 9, 3 và số kênh 96, 192, 384, 768; độ phân giải giảm 56 → 28 → 14 → 7 với ảnh 224 × 224. Một block dùng depthwise convolution 7 × 7 để xử lý không gian, LayerNorm, phép chiếu theo kênh mở rộng rồi thu hẹp và nhánh residual. Cách tổ chức này vẫn thuộc CNN, dù có một số lựa chọn thiết kế tương đồng với các mô hình thị giác dùng Transformer [3].

Đầu ra được pooling thành véc-tơ 768 chiều rồi đi qua head nhị phân mới. Các tham số normalization còn giữ trong phần timm được tính vào backbone. Stage 2 và stage 3 chứa phần lớn tham số; vì vậy mở một stage không có nghĩa chỉ mở một lượng nhỏ so với toàn mạng. Lịch legacy mở stage 3 → 2 → 1 → 0 nhưng vẫn để stem và normalization ngoài các nhóm đóng băng; bảng số lượng tham số theo pha bên dưới thể hiện hệ quả của cách chia này.

### 3.3.4. CAFormer-S18

Mã timm: caformer_s18. Wrapper có 23.238.962 tham số, gồm backbone 23.237.936 và head 1.026.

CAFormer-S18 trong timm có bốn stage với 3, 3, 9, 3 block và số kênh 64, 128, 320, 512. Hai stage đầu sử dụng SepConv làm token mixer, còn hai stage sau dùng self-attention. Trong mỗi block MetaFormer, token mixer kết hợp với normalization, nhánh MLP và các kết nối residual. SepConv ở đây là cơ chế tích chập phân tách, không được gọi thay bằng multi-head self-attention [4].

Với ảnh 224 × 224, kích thước không gian qua bốn stage là 56 → 28 → 14 → 7. Wrapper num_classes=0 loại phần phân loại của timm để lấy véc-tơ 512 chiều; head mới là Linear(512, 2). Đây là lý do cần đếm theo wrapper hiện tại thay vì chép số tham số của classifier ImageNet trong bài gốc. Khi gradual mở hai stage cuối trước, các khối self-attention được phép cập nhật trước các stage tích chập nông; bản legacy vẫn giữ stem và normalization cuối ngoài nhóm ở trạng thái đóng băng.

### 3.3.5. EVA02-Tiny

Mã timm: eva02_tiny_patch14_224. Wrapper có 5.502.530 tham số, gồm backbone 5.502.144 và head 386.

EVA02-Tiny dùng patch embedding kích thước 14 × 14; ảnh 224 × 224 tạo lưới 16 × 16 patch. Độ rộng embedding là 192 và backbone gồm 12 Transformer block với 3 attention head mỗi block. Phần hiện thực dùng self-attention, RoPE cho thông tin vị trí và nhánh feed-forward SwiGLU. Các block giữ độ dài chuỗi thay vì tạo bốn stage giảm độ phân giải như CNN phân cấp [5].

Code của dự án chọn global_pool="avg", nên đầu ra dùng để phân loại là đặc trưng trung bình theo các patch, qua normalization rồi tới dropout và Linear(192, 2). Cần phân biệt cấu trúc embedding/token trong backbone với số nhãn đầu ra. Lịch legacy ghép 12 block thành bốn nhóm nhưng thêm FC Norm thành một nhóm riêng; pha mở đầu chỉ mở normalization. Sau 20 epoch, nhóm block 0–2, patch embedding và các tham số token/vị trí ngoài nhóm vẫn chưa được mở.

### 3.3.6. Swin-Tiny

Mã timm: swin_tiny_patch4_window7_224. Wrapper có 27.520.892 tham số, gồm backbone 27.519.354 và head 1.538.

Swin-Tiny chia ảnh thành patch 4 × 4 và tạo embedding ban đầu 96 chiều. Bốn stage có số block 2, 2, 6, 2; số kênh lần lượt là 96, 192, 384, 768. Các stage dùng window attention với cửa sổ 7 × 7 và cơ chế dịch chuyển cửa sổ giữa các block. Patch merging giảm kích thước không gian đồng thời tăng số kênh, tạo chuỗi độ phân giải 56 → 28 → 14 → 7 cho ảnh 224 × 224 [6].

Phân biệt với ViT giữ một chuỗi ở cùng độ phân giải, Swin tổ chức biểu diễn phân cấp. Window attention giới hạn vùng tương tác trong một phép tính, còn cửa sổ dịch chuyển hỗ trợ kết nối qua ranh giới cửa sổ. Trong wrapper hai nhãn, normalization và average pooling tạo véc-tơ 768 chiều, tiếp theo là dropout và Linear(768, 2). Số tham số trong bảng là phép dựng lại cấu hình hiện tại, vì chưa có checkpoint gốc của run khảo sát Swin để đối chiếu.

### 3.3.7. DeiT III-Small

Mã timm: deit3_small_patch16_224. Wrapper có 21.675.266 tham số, gồm backbone 21.674.496 và head 770.

DeiT III-Small dùng patch 16 × 16, tạo 14 × 14 patch với ảnh 224 × 224. Backbone có 12 Transformer block, embedding 384 chiều và 6 attention head. Mỗi block kết hợp normalization, multi-head self-attention, nhánh MLP và residual; các patch có thể tương tác trên toàn chuỗi thay vì chỉ trong một cửa sổ. Công trình DeiT III còn nhấn mạnh quy trình huấn luyện có giám sát; không suy ra từ tên bài báo rằng dự án đã tái lập mọi thành phần huấn luyện gốc [7].

Wrapper hiện tại yêu cầu global_pool="avg" để tạo đặc trưng 384 chiều và gắn Linear(384, 2). Do đó không mô tả head của dự án như một classifier sử dụng trực tiếp class token nếu không xét lựa chọn pooling thực tế. DeiT III-Small thuộc giai đoạn khảo sát ban đầu; số tham số ở đây là số đếm của cấu hình tái dựng, chưa được xác nhận từ checkpoint của lần khảo sát đó.

### 3.3.8. MaxViT-Tiny

Mã timm: maxvit_tiny_tf_224. Wrapper có 30.404.554 tham số, gồm backbone 30.403.528 và head 1.026.

MaxViT-Tiny dùng stem tích chập và bốn stage với 2, 2, 5, 2 block; số kênh đầu ra là 64, 128, 256, 512. Mỗi block kết hợp MBConv, block attention và grid attention. Block attention xử lý các vùng cục bộ, còn grid attention dùng cách chia nhóm khác để liên kết thông tin theo phạm vi rộng hơn. Các thành phần được lặp trong một backbone phân cấp [8].

Với biến thể maxvit_tiny_tf_224 và ảnh 224 × 224, độ phân giải sau các stage giảm 56 → 28 → 14 → 7. Pooling và phần chiếu đặc trưng còn giữ trong timm tạo véc-tơ 512 chiều; head ngoài của dự án là Linear(512, 2). Tổng backbone vẫn bao gồm phần chiếu/normalization ở đầu ra, không chỉ tổng tham số của các stage. Mô hình này thuộc giai đoạn khảo sát, nên số đếm hiện tại được ghi là tham chiếu tái dựng thay vì số đo trực tiếp từ checkpoint khảo sát.

### 3.3.9. ConvNeXt V2-Tiny

Mã timm: convnextv2_tiny. Wrapper có 27.868.034 tham số, gồm backbone 27.866.496 và head 1.538.

ConvNeXt V2-Tiny giữ cấu trúc phân cấp gồm stem 4 × 4, bốn stage 3, 3, 9, 3 block và độ rộng kênh 96, 192, 384, 768. So với ConvNeXt-Tiny, biến thể này bổ sung Global Response Normalization (GRN) trong block, liên quan đến cách điều chỉnh đáp ứng theo kênh. Công trình gốc đồng thiết kế kiến trúc với masked autoencoder; phần fine-tuning của dự án dùng trọng số đã cung cấp qua timm, không thực hiện lại quá trình tiền huấn luyện đó [9].

Đặc trưng cuối có kích thước không gian 7 × 7 với ảnh 224 × 224, sau pooling thành véc-tơ 768 chiều. Head mới là Linear(768, 2). Tổng tham số có chênh lệch với ConvNeXt-Tiny do các thành phần block khác nhau. Sự hiện diện của GRN không đủ để kết luận nó gây dao động trong run khảo sát; muốn xác định nguyên nhân cần phép so sánh kiểm soát. Số lượng tham số ở đây vẫn là phép dựng lại hiện tại do thiếu checkpoint khảo sát.

### 3.3.10. MobileNetV4-Medium

Mã timm: mobilenetv4_conv_medium. Wrapper có 8.437.074 tham số, gồm backbone 8.434.512 và head 2.562.

MobileNetV4-Medium trong dự án là biến thể Conv, không phải Hybrid. Stem tạo 32 kênh; năm nhóm blocks có số module 1, 2, 8, 11, 1 và số kênh đầu ra 48, 80, 160, 256, 960. Cấu trúc gồm fused inverted bottleneck, Universal Inverted Bottleneck và phép tích chập cuối. UIB cho phép tổ hợp depthwise convolution với các phép chiếu pointwise; không gán Mobile MQA của biến thể Hybrid cho model Conv đang dùng [10].

Đầu ra nhóm convolution có 960 kênh, nhưng đó chưa phải số chiều đầu vào head ngoài. Sau global average pooling, conv_head chiếu 960 → 1.280 và có normalization, nên Linear của wrapper là Linear(1280, 2). Phân biệt hai con số này tránh đếm thiếu tham số và mô tả sai đầu vào classifier. Lịch legacy mở conv_head trước, rồi block 4, 3, 2; stem và block 0–1 còn đóng băng. Kích thước tham số nhỏ hơn không được đổi thành kết luận chạy nhanh hơn nếu chưa đo trên cùng môi trường.

## 3.4. Từ khảo sát tám kiến trúc đến nhóm năm

Khảo sát ban đầu được dùng để quan sát diễn biến train/validation và lựa chọn các cấu hình để nghiên cứu tiếp. Nhóm rút gọn gồm ConvNeXt-Tiny, CAFormer-S18, MobileNetV4-Medium, EVA02-Tiny và ResNet-50. Nhóm này bao gồm CNN, Transformer và mô hình lai; ResNet được dùng làm kiến trúc tham chiếu, còn MobileNetV4 được bổ sung để có một kiến trúc hướng đến thiết bị di động.

Đây là quyết định tổ chức thực nghiệm, không phải kết luận rằng bốn kiến trúc không được chọn sẽ kém hơn trong mọi thiết lập. Tổng số lượt của nhóm rút gọn là năm Warmup và năm Gradual Unfreezing; tám kiến trúc khảo sát vẫn được báo cáo như một giai đoạn riêng.

## 3.5. Cấu hình Warmup

Các lượt dùng AdamW, gradient clipping ở mức 1,0 và cosine annealing. Backbone được khởi tạo bằng trọng số tiền huấn luyện qua timm. Sau giai đoạn head-only, toàn bộ backbone được mở với learning rate bằng 0,1 lần learning rate head.

**Bảng 3.4.** Cấu hình siêu tham số huấn luyện của năm mô hình trong chiến lược Warmup.

| Model | LR head | WD | Dropout | Batch | Epoch đóng băng | Epoch tối đa | Patience |
| --- | --- | --- | --- | --- | --- | --- | --- |
| ConvNeXt-Tiny | 1,5e-04 | 1,0e-03 | 0,25 | 32 | 2 | 25 | 10 |
| CAFormer-S18 | 1,0e-04 | 1,0e-02 | 0,3 | 32 | 2 | 25 | 10 |
| MobileNetV4-Medium | 2,0e-04 | 1,0e-03 | 0,2 | 32 | 2 | 25 | 10 |
| EVA02-Tiny | 8,0e-05 | 2,0e-02 | 0,3 | 32 | 3 | 25 | 12 |
| ResNet-50 | 3,0e-04 | 1,0e-04 | 0,2 | 32 | 1 | 20 | 8 |

Cột epoch tối đa là ngân sách cấu hình, không phải số epoch đã chạy. Các run Warmup kết thúc ở các thời điểm khác nhau do early stopping. CAFormer Warmup không có config.json gốc trong bộ kết quả; cấu hình trong bảng lấy từ template generator và được ghi là nguồn cấu hình tham khảo, không thay cho một config gốc đã lưu.

## 3.6. Lịch Gradual Unfreezing đã thực hiện

Năm lượt gradual có 20 epoch và mỗi pha dài 4 epoch. Epoch 0–3 chỉ huấn luyện head. Các pha sau mở thêm nhóm theo lịch dưới đây; các nhóm đã mở vẫn được học.

**Bảng 3.5.** Lịch mở khóa các nhóm lớp theo epoch trong năm lượt Gradual Unfreezing.

| Model | Nhóm mở tại epoch 4 → 8 → 12 → 16 | Trạng thái cuối lịch |
|---|---|---|
| ConvNeXt-Tiny | Stage 3 → Stage 2 → Stage 1 → Stage 0 | Stem và tham số ngoài nhóm nếu có vẫn đóng băng |
| CAFormer-S18 | Stage 3 → Stage 2 → Stage 1 → Stage 0 | Stem và tham số ngoài nhóm nếu có vẫn đóng băng |
| MobileNetV4-Medium | Conv head → Block 4 → Block 3 → Block 2 | Stem và Block 0–1 vẫn đóng băng |
| EVA02-Tiny | FC Norm → Blocks 9–11 → Blocks 6–8 → Blocks 3–5 | Patch embedding, Blocks 0–2 và tham số ngoài nhóm vẫn đóng băng |
| ResNet-50 | Layer 4 → Layer 3 → Layer 2 → Layer 1 + Conv1 + BN1 | Tất cả tham số backbone đã được mở |

Bốn dòng đầu là phiên bản legacy. ResNet dùng complete_v1, với bốn nhóm được kiểm tra bao phủ toàn bộ tham số backbone và module đóng băng ở eval. Vì số nhóm và cách xử lý module khác nhau, không mô tả năm lượt này như một ablation đã kiểm soát đồng nhất mọi yếu tố. Báo cáo giữ đúng nhãn phiên bản thay vì sửa lịch trong log cũ.

### 3.6.1. Số tham số được phép cập nhật theo từng pha

Bảng sau tính cả head và các nhóm backbone đã mở. Đơn vị là triệu tham số, hiển thị bốn chữ số thập phân; số nguyên đầy đủ nằm trong tham_so_theo_pha_gradual.csv. Các con số được suy ra từ nhóm tham số trong code và unfreeze_schedule.json, không suy ra từ độ dài đường cong loss.

**Bảng 3.6.** Số lượng tham số được phép cập nhật (đơn vị: triệu tham số) qua năm pha Gradual Unfreezing.

| Model | Epoch 0–3 | Epoch 4–7 | Epoch 8–11 | Epoch 12–15 | Epoch 16–19 |
| --- | --- | --- | --- | --- | --- |
| ConvNeXt-Tiny | 0,0015 | 15,4721 | 26,5851 | 27,5773 | 27,8152 |
| CAFormer-S18 | 0,0010 | 10,9198 | 22,3596 | 23,0617 | 23,2284 |
| MobileNetV4-Medium | 0,0026 | 1,2339 | 1,4816 | 6,8122 | 8,3332 |
| EVA02-Tiny | 0,0004 | 0,0008 | 1,3356 | 2,6703 | 4,0051 |
| ResNet-50 | 0,0041 | 14,9688 | 22,0672 | 23,2868 | 23,5121 |

Ở pha đầu, chỉ head được học: ResNet có 4.098, ConvNeXt 1.538, CAFormer 1.026, EVA02 386 và MobileNetV4 2.562 tham số. Đặc biệt, pha thứ hai của EVA02 legacy chỉ mở thêm FC Norm gồm 384 tham số, nên tổng được phép học lúc đó là 770; nó chưa tương đương mở một nhóm Transformer block.

Sau lịch 20 epoch, số tham số backbone còn đóng băng lần lượt là ConvNeXt-Tiny: 6.432, CAFormer-S18: 10.560, MobileNetV4-Medium: 103.840, EVA02-Tiny: 1.497.408, ResNet-50: 0. ResNet complete_v1 mở đủ tham số, còn các bản legacy giữ lại các phần nêu trong bảng lịch. Tổng tham số của model không thay đổi qua các pha.

Với ResNet, checkpoint tốt nhất được chọn ở epoch 11; tại pha này có 22.067.202 tham số được phép cập nhật. Con số đó khác tổng model 23.512.130 ở pha cuối. Đây là một ví dụ về việc cần đọc cả lịch mở khóa và epoch của checkpoint khi diễn giải kết quả test.

## 3.7. Lưu kết quả và khả năng tái lập

Mỗi lượt có summary.json và history CSV; các lượt gradual còn có unfreeze_schedule.json. best.pt là checkpoint được chọn bằng validation; last.pt là trọng số cuối quá trình train. File cuối không được xem là một trạng thái resume đầy đủ nếu thiếu optimizer và scheduler.

Các scripts tổng hợp đọc dữ liệu gốc thay vì nhập lại giá trị test bằng tay. Thông tin phiên bản thư viện và phần cứng không được lưu đầy đủ cho mọi lượt, nên thời gian trong history chỉ mô tả các phiên đã chạy. Báo cáo không lấy các thời gian này làm phép đo tốc độ kiến trúc trên cùng môi trường.

# CHƯƠNG 4. BREAKHIS: KẾT QUẢ VÀ THẢO LUẬN

## 4.1. Kết quả khảo sát tám kiến trúc

Các biểu đồ còn lưu thể hiện diễn biến huấn luyện của đợt khảo sát. Bảng sau chép lại các giá trị đã làm tròn trong ghi chép khảo sát; dấu xấp xỉ ở loss thể hiện mức độ bằng chứng. Chưa có đầy đủ history, config và summary tương ứng cho từng run của giai đoạn này, nên không dùng các giá trị đó như kết quả test của nhóm rút gọn.

**Bảng 4.1.** Giá trị validation tốt nhất ghi nhận trong giai đoạn khảo sát tám kiến trúc.

| Model | Epoch ghi chép | Best val bệnh nhân | Best val ảnh | Min val loss ước lượng |
| --- | --- | --- | --- | --- |
| CAFormer-S18 | 15 | 100% | 95,3% | ≈0,12 |
| ConvNeXt-Tiny | 10 | 100% | 94,8% | ≈0,30 |
| Swin-Tiny | 9 | 100% | 94,1% | ≈0,13 |
| EVA02-Tiny | 16 | 100% | 95,3% | ≈0,15 |
| DeiT III-Small | 11 | 100% | 94,2% | ≈0,18 |
| MaxViT-Tiny | 10 | 85,7% | 82,3% | ≈0,42 |
| ConvNeXt V2-Tiny | 13 | 75,0% | 77,0% | ≈0,60 |
| ResNet-50 | 11 | 91,7% | 93,3% | ≈0,16 |

![Hình 4.1. Các giá trị validation tốt nhất được ghi chép cho tám kiến trúc, đã làm tròn; đây không phải kết quả test.](hinh_breakhis/khao_sat_8_mo_hinh.png)

CAFormer, ConvNeXt, Swin và EVA02 có các giá trị validation tương đối cao trong ghi chép này; một số đường cong ở các mô hình khác có dao động. Việc thiếu log gốc hạn chế khả năng so sánh chi tiết và xác định nguyên nhân. Không gán dao động cho một thành phần kiến trúc cụ thể nếu chưa có ablation tương ứng.

## 4.2. Kết quả năm mô hình dùng Warmup

**Bảng 4.2.** Kết quả đánh giá trên tập test của năm mô hình dùng chiến lược Warmup.

| Model | Test loss | Accuracy ảnh | Accuracy bệnh nhân | Epoch chạy | Best epoch (từ 0) |
| --- | --- | --- | --- | --- | --- |
| ConvNeXt-Tiny | 0,4424 | 88,07% | 92,31% (12/13) | 19 | 8 |
| CAFormer-S18 | 0,5131 | 84,24% | 84,62% (11/13) | 25 | 17 |
| MobileNetV4-Medium | 0,4285 | 81,20% | 84,62% (11/13) | 18 | 7 |
| EVA02-Tiny | 0,4876 | 81,05% | 76,92% (10/13) | 19 | 6 |
| ResNet-50 | 0,5005 | 77,38% | 76,92% (10/13) | 13 | 4 |

ConvNeXt-Tiny có accuracy ảnh 88,07% và accuracy bệnh nhân 92,31%, cao nhất trong năm lượt Warmup. MobileNetV4-Medium có loss 0,4285, thấp nhất trong nhóm Warmup. Hai nhận xét sử dụng các tiêu chí khác nhau; không quy thành một xếp hạng tổng hợp nếu chưa xác định cách ưu tiên các chỉ số.

## 4.3. Kết quả năm mô hình dùng Gradual Unfreezing

**Bảng 4.3.** Kết quả đánh giá trên tập test của năm mô hình dùng chiến lược Gradual Unfreezing.

| Model | Test loss | Accuracy ảnh | Accuracy bệnh nhân | Epoch chạy | Best epoch (từ 0) |
| --- | --- | --- | --- | --- | --- |
| ConvNeXt-Tiny | 0,3440 | 85,10% | 84,62% (11/13) | 20 | 8 |
| CAFormer-S18 | 0,4920 | 77,61% | 84,62% (11/13) | 20 | 14 |
| MobileNetV4-Medium | 0,5390 | 72,39% | 84,62% (11/13) | 20 | 9 |
| EVA02-Tiny | 0,6270 | 71,68% | 69,23% (9/13) | 20 | 13 |
| ResNet-50 | 0,5969 | 69,03% | 76,92% (10/13) | 20 | 11 |

ConvNeXt-Tiny có loss 0,3440 và accuracy ảnh 85,10%, còn CAFormer và MobileNetV4 cùng đạt accuracy bệnh nhân 84,62%. ResNet gradual đạt 69,03% theo ảnh và 76,92% theo bệnh nhân. Các kết quả được giữ nguyên, kể cả những trường hợp thấp hơn Warmup.

ResNet train đủ 20 epoch, nhưng best.pt được chọn tại epoch 11 với validation patient accuracy 100% và validation loss 0,3618. Tại thời điểm đó mới mở hai nhóm backbone sâu. Vì vậy cần phân biệt lịch train có pha mở toàn bộ với checkpoint thực sự được chọn để test.

## 4.4. So sánh hai chiến lược

**Bảng 4.4.** Chênh lệch chỉ số trên tập test của Gradual Unfreezing so với Warmup.

| Model | Δ loss tương đối | Δ accuracy ảnh (điểm %) | Δ accuracy bệnh nhân (điểm %) |
| --- | --- | --- | --- |
| ConvNeXt-Tiny | -22,24% | -2,96 | -7,69 |
| CAFormer-S18 | -4,11% | -6,63 | +0,00 |
| MobileNetV4-Medium | +25,78% | -8,81 | +0,00 |
| EVA02-Tiny | +28,59% | -9,36 | -7,69 |
| ResNet-50 | +19,26% | -8,35 | +0,00 |

![Hình 4.2. So sánh loss và accuracy test của năm mô hình. ResNet gradual dùng complete_v1, bốn lượt gradual còn lại dùng legacy.](hinh_breakhis/so_sanh_5_mo_hinh.png)

Warmup có accuracy ảnh cao hơn gradual ở cả năm kiến trúc trong các lượt đã chạy. Gradual có loss thấp hơn ở ConvNeXt và CAFormer, nhưng cao hơn ở MobileNetV4, EVA02 và ResNet. Accuracy bệnh nhân giữ nguyên ở ba model CAFormer, MobileNetV4, ResNet; giảm một bệnh nhân ở ConvNeXt và EVA02.

Riêng ResNet, loss tăng từ 0,5005 lên 0,5969, tương ứng khoảng 19,26%; accuracy ảnh giảm khoảng 8,35 điểm phần trăm, còn accuracy bệnh nhân giữ ở 10/13. Kết quả này không ủng hộ nhận xét rằng gradual cải thiện mọi backbone trong thiết lập hiện tại.

## 4.5. Đường cong học và cách diễn giải

![Hình 4.3. Loss và accuracy ảnh trên validation của hai chiến lược, kèm các mốc chuyển pha gradual.](hinh_breakhis/duong_cong_5_mo_hinh.png)

Các mốc mở khóa có thể đi kèm thay đổi của loss và accuracy, nhưng đường cong không đủ để xác định một nguyên nhân duy nhất. Đặc biệt, optimizer được tạo lại khi chuyển pha, learning rate thay đổi theo scheduler và phạm vi tham số được cập nhật cũng thay đổi. Đây là các yếu tố cần xét cùng nhau khi thảo luận.

Các lượt Warmup chạy 13–25 epoch, còn gradual chạy 20 epoch; vì vậy số epoch fine-tune của mỗi nhóm không đồng nhất. Loss test thấp hơn không tự xác lập calibration tốt hơn nếu chưa có phép đo phù hợp. Tương tự, không kết luận gradient shock đã bị loại bỏ khi chưa đo gradient hoặc đặc trưng.

## 4.6. Giới hạn và kết luận cho project BreaKHis

Tập test có 13 bệnh nhân nên accuracy bệnh nhân thay đổi theo những bước tương đối lớn. Các lượt chưa được lặp qua nhiều seed độc lập, và chưa có kiểm định thống kê cho các so sánh. Một số config/split gốc thiếu trong bộ kết quả, còn các lượt gradual có hai phiên bản hiện thực. Các giới hạn này làm giảm mức độ có thể quy kết chênh lệch chỉ cho chiến lược đóng băng.

Trong phạm vi dữ liệu đã lưu, ConvNeXt Warmup đạt accuracy ảnh và bệnh nhân cao nhất của nhóm so sánh; ConvNeXt gradual có loss thấp nhất. Hai cấu hình phù hợp với hai tiêu chí khác nhau. Kết quả cho thấy cần đánh giá từng cặp model–chiến lược bằng các chỉ số đã định, thay vì mặc định một lịch mở khóa phù hợp với mọi kiến trúc.

# CHƯƠNG 5. ROUTE STANFORD: MÔ HÌNH HÓA VÀ CÀI ĐẶT

## 5.1. Dữ liệu bản đồ và phạm vi đóng góp

Project sử dụng bộ Route Planning của Stanford CS221, bản đề Spring 2025 được lưu trong repo [14]. Đối tượng CityMap biểu diễn 8.193 vị trí địa lý (nút), 19.284 cung kết nối có hướng đối xứng chi phí và tập nhãn ngữ nghĩa gắn tại từng nút (gồm 14 địa danh landmark=*, 22 lối vào bãi đỗ xe amenity=parking_entrance, 4 điểm ăn uống amenity=food cùng các thuộc tính giao thông OpenStreetMap). Nhãn như landmark=gates và landmark=hoover_tower cho phép mô tả điểm xuất phát hoặc đích theo ý nghĩa sử dụng thay vì cố định một mã định danh nút duy nhất.

Bộ bài tập cung cấp UCS, hàng đợi ưu tiên, đọc bản đồ, grader và công cụ trực quan hóa. Phần cài đặt của nhóm trong submission.py gồm mô hình ShortestPathProblem, WaypointsShortestPathProblem, các cấu hình tuyến Stanford, aStarReduction và hai heuristic. Phân biệt này giúp xác định phần được sử dụng lại và phần nhóm thực hiện.

![Hình 5.1. Bản đồ Stanford được sử dụng trong thực nghiệm tìm đường.](hinh_stanford/05_01_ban_do_stanford.png)

## 5.2. Problem 1 — Grid City

Trạng thái là tọa độ nguyên (x,y). Từ mỗi vị trí có thể đi đông, tây, bắc hoặc nam một đơn vị. Xuất phát là (0,0), đích là (m,n) với m,n ≥ 0. Chi phí hành động được tính tại trạng thái trước khi di chuyển: c((x,y),a) = 1 + max(x,0).

Một đường đi có chi phí nhỏ nhất đi n bước về bắc khi x=0 rồi đi m bước về đông. Chi phí là C* = n + Σi=0..m−1 (1+i) = n + m(m+1)/2. Mọi lần tiến từ cột i sang i+1 để đạt x=m đều phải được trả chi phí tương ứng; di chuyển dọc khi x>0 đắt hơn khi x=0. Các bước vòng thêm có chi phí dương và không giảm các phần bắt buộc đó. Trong điều kiện m,n không âm của bài, đường đơn đi bắc trước rồi đi đông là đường đạt cận này; với m=0 hoặc n=0, đường rút về một đoạn thẳng. Thứ tự các hành động của đường tối ưu là duy nhất trong mô hình đã nêu.

![Hình 5.2. Minh họa Grid City, trạng thái xuất phát và chi phí trên một số bước di chuyển.](hinh_stanford/05_02_grid_city.png)

Đối với các nhận định về UCS trong Problem 1b: (i) “không dừng vì có vô hạn trạng thái” là sai: mỗi bước có chi phí ít nhất 1, nên chỉ hữu hạn trạng thái có thể xuất hiện trước một nghiệm hữu hạn theo giới hạn chi phí; (ii) “chỉ xét hình chữ nhật nối đầu và đích” là sai vì UCS xét theo chi phí, có thể mở rộng vị trí ngoài vùng đó; (iii) “các trạng thái được mở rộng trước khi kết thúc có chi phí đã đi không vượt C*” là đúng dưới quy tắc chọn mức ưu tiên nhỏ nhất, có thể bao gồm các trạng thái đồng chi phí do cách xử lý hòa.

Với Problem 1c trên đồ thị tổng quát: thêm một cạnh không làm tăng giá trị tối ưu khi các đường cũ vẫn được giữ và chi phí tối ưu có nghĩa. Làm một cạnh rất rẻ không suy ra cạnh đó nằm trên nghiệm, vì nó có thể nằm ở nhánh không dẫn đến đích; cạnh âm còn làm mất điều kiện áp dụng UCS thông thường. Cộng 1 vào mọi cạnh có thể đổi đường tối ưu: đường trực tiếp chi phí 2,5 ban đầu kém đường hai cạnh 1+1, nhưng sau phép cộng có chi phí 3,5 so với 4. Ba nhận định tương ứng là đúng, sai, sai với các điều kiện nêu trên.

## 5.3. Problem 2 — tìm đường tới vị trí mang nhãn đích

ShortestPathProblem biểu diễn một trạng thái bằng location. startState trả vị trí xuất phát; isEnd kiểm tra endTag có trong tập nhãn của location hiện tại hay không. Mỗi vị trí kề sinh một bộ (hành động, trạng thái mới, chi phí cạnh). Trong bài này, hành động là ID của vị trí kế tiếp.

Một endTag có thể xuất hiện ở nhiều địa điểm. Vì vậy, đích là tập vị trí thỏa nhãn, không bắt buộc là một ID duy nhất. Cấu hình hiện tại đi từ landmark=gates đến một vị trí mang landmark=hoover_tower. UCS được dùng để tìm đường trên mô hình này.

Bản đồ chỉ thể hiện các thuộc tính đã được nạp. Một đường ngắn theo tổng khoảng cách có thể chưa phù hợp nếu yêu cầu thực tế liên quan đến bậc thang, thời gian mở cửa, khả năng tiếp cận hoặc tình trạng lối đi mà dữ liệu chưa biểu diễn. Khi báo cáo một trường hợp như vậy, cần chỉ ra thuộc tính thiếu từ quan sát của nhóm, không suy đoán lỗi bản đồ từ độ dài đường đi.

## 5.4. Problem 3 — waypoint không có thứ tự bắt buộc

Nếu chỉ lưu location, thuật toán không phân biệt hai lần tới cùng vị trí nhưng đã ghé các waypoint khác nhau. Dự án dùng trạng thái s=(v,R), trong đó v là vị trí hiện tại và R là tập tag còn phải ghé. Trong code, R được biểu diễn bằng tuple có thứ tự chuẩn để dùng làm một phần định danh trạng thái.

Trạng thái đầu loại khỏi R các tag đã được thỏa ngay tại điểm xuất phát. Khi chuyển tới v′, cập nhật R′ = R \ tags(v′). Một vị trí có thể đồng thời thỏa nhiều tag. Điều kiện kết thúc gồm hai phần: R rỗng và v mang nhãn đích. Cách biểu diễn này ghi nhớ thông tin cần cho ràng buộc, không lưu toàn bộ lịch sử các vị trí đã đi qua.

![Hình 5.3. Minh họa cập nhật tập tag còn lại khi đường đi ghé một waypoint.](hinh_stanford/05_03_trang_thai_waypoints.png)

Nếu đồ thị có N vị trí và k waypoint tag, có nhiều nhất N·2^k trạng thái theo cách biểu diễn này, vì mỗi vị trí kết hợp với một tập con các tag còn lại. Đây là cận trên số trạng thái, không phải mọi tổ hợp đều đạt được. Với hai waypoint, có tối đa bốn tập con R cho một vị trí.

Cấu hình hiện tại có điểm xuất phát Gates, hai waypoint Oval và Memorial Church, đích Hoover Tower. Thuật toán được phép chọn thứ tự ghé waypoint; báo cáo thứ tự thực tế từ đường tìm được, không ấn định trước bằng thứ tự trong danh sách đầu vào.

## 5.5. Problem 4 — A* thông qua phép biến đổi về UCS

aStarReduction giữ nguyên trạng thái đầu và điều kiện kết thúc. Hàm sinh kế tiếp đổi chi phí thành c′ = c + h(s′) − h(s). Khi heuristic nhất quán và bằng 0 tại đích, lập luận ở mục 2.8 cho phép dùng UCS trên chi phí mới để tìm đường theo tiêu chí ban đầu. Việc hai thuật toán cho cùng độ dài trong một ca thử chỉ là bằng chứng của ca đó, không thay cho lập luận về điều kiện của heuristic.

Trong trường hợp chạy reduction, pathCost của UCS là tổng chi phí đã biến đổi. Khi trình bày độ dài đường đi thực, cần cộng lại các cạnh gốc; demo_p4.py dùng getTotalCost để làm việc này. Không lấy trực tiếp chi phí biến đổi làm số mét của tuyến trên bản đồ.

## 5.6. StraightLineHeuristic

Heuristic này lấy khoảng cách địa lý trực tiếp nhỏ nhất từ vị trí hiện tại tới các vị trí mang endTag. Tập tọa độ đích được chuẩn bị trước; mỗi lần đánh giá lấy giá trị nhỏ nhất qua các đích. Nếu không có vị trí đích phù hợp trong danh sách, code trả 0, nhưng điều đó không tạo ra một đường tới đích vốn không có trong mô hình.

Nếu mỗi chi phí cạnh đường đi không nhỏ hơn khoảng cách trực tiếp giữa hai đầu cạnh và khoảng cách trực tiếp thỏa bất đẳng thức tam giác, h(s) ≤ c(s,s′)+h(s′). Đây là các giả thiết cần nêu khi dùng heuristic làm cận dưới. Khoảng cách trực tiếp không biểu diễn vật cản hoặc ràng buộc waypoint, nên nó không được xem là chiều dài thực của tuyến cần tìm.

## 5.7. NoWaypointsHeuristic

NoWaypoints tính khoảng cách ngắn nhất tới một đích khi bỏ yêu cầu ghé waypoint. Code thêm một trạng thái END nối chi phí 0 tới mọi vị trí đích, rồi chạy UCS để tiền tính khoảng cách. Bản hiện tại dùng các cạnh theo giả thiết chi phí đối xứng. Nếu mở rộng sang đồ thị có hướng, cần xây đúng các cạnh đảo thay vì giữ nguyên phép duyệt này.

Với cùng đồ thị, đường từ v đến đích sau khi bỏ ràng buộc không đắt hơn đường còn phải ghé đủ waypoint. Ngoài ra, khoảng cách ngắn nhất thỏa h(v) ≤ c(v,v′)+h(v′), nên heuristic phù hợp với lập luận nhất quán trên các trạng thái (v,R). Thuật toán tìm kiếm vẫn dùng WaypointsShortestPathProblem; chỉ phép ước lượng h bỏ ràng buộc. Kết quả đầu ra vẫn cần đi qua các waypoint.

Tiền xử lý giúp tra cứu h nhanh hơn trong quá trình tìm kiếm nhưng có chi phí riêng. Do đó cần nêu thời gian bao gồm hay loại trừ tiền xử lý. Với các truy vấn lặp dùng cùng tập đích, việc tái sử dụng có ý nghĩa khác với một truy vấn duy nhất; báo cáo chỉ so sánh trong phạm vi đã đo.

# CHƯƠNG 6. ROUTE STANFORD: KIỂM THỬ VÀ THỰC NGHIỆM

## 6.1. Thiết lập môi trường và phương pháp đo

Thực nghiệm Route Stanford được thực thi trên máy trạm trang bị vi xử lý Intel(R) Core(TM) i5-10300H CPU @ 2.50GHz (8 luồng xử lý), bộ nhớ RAM khả dụng 11 GiB trên hệ điều hành Linux 6.18.33.2-microsoft-standard-WSL2 và môi trường Python 3.10.12. Dữ liệu đầu vào là bản đồ data/stanford.pbf kết hợp tệp địa danh data/stanford-landmarks.json. Để giảm nhiễu hệ thống khi đo thời gian thực thi, mỗi kịch bản được chạy khởi động 1 lần trước khi đo lặp 10 lần liên tiếp bằng đồng hồ độ phân giải cao time.perf_counter(), từ đó báo cáo giá trị trung bình và độ lệch chuẩn mẫu.

Bộ bài tập cung cấp công cụ grader.py gồm 36 ca kiểm thử (21 ca basic có chấm điểm tự động, 2 ca custom sinh lộ trình trên bản đồ Stanford và 13 ca hidden). Cần phân biệt phạm vi xác nhận của từng nhóm: các ca basic đối chiếu trực tiếp tính đúng đắn của nghiệm và giá trị heuristic, trong khi các ca hidden ở chế độ chạy cục bộ chỉ xác nhận chương trình không phát sinh ngoại lệ và hoàn tất trong giới hạn thời gian cho phép.

Kịch bản A đối chiếu UCS với A* StraightLineHeuristic trên bài toán tìm đường không có waypoint (không gian trạng thái S = V). Kịch bản B đối chiếu UCS với A* NoWaypointsHeuristic trên bài toán có 2 waypoint không thứ tự (không gian trạng thái S = V × 2^k). Hai kịch bản có không gian trạng thái khác nhau nên được phân tích trên hai hệ quy chiếu riêng; với bài toán có waypoint, nhiều trạng thái mở rộng có thể trùng vị trí bản đồ v nhưng khác tập nhãn còn lại R.

## 6.2. Trực quan hóa tìm đường theo tag và thảo luận mô hình

![Hình 6.1. Tuyến ngắn nhất từ Gates Building đến vị trí mang nhãn Hoover Tower trong kịch bản cấu hình mặc định.](hinh_stanford/06_01_duong_di_theo_tag.png)

Ở kịch bản cấu hình thứ nhất của Problem 2b (Hình 6.1), điểm xuất phát là tòa nhà Gates Building (nút 5060846126, mang nhãn landmark=gates) và nhãn đích là endTag = landmark=hoover_tower. Thuật toán UCS tìm được tuyến tối ưu kết thúc tại lối vào Hoover Tower (nút 6477408381, mang nhãn entrance=yes và landmark=hoover_tower) gồm 32 nút (31 cạnh nối tiếp) với tổng chi phí cạnh gốc 672,76 m. Lộ trình đi dọc trục đường chính ngang qua các trạm dừng xe buýt nội khu Marguerite (Packard Electrical Engineering, Gates Building, Main Quad 6883032634, Stanford Campus Oval 6489123692) và bùng binh nhỏ 5969785426 trước khi rẽ vào sảnh tháp. Tuyến đường ngắn gọn, trực quan và phù hợp tốt với nhu cầu đi bộ giữa hai tòa nhà trung tâm.

![Hình 6.2. Hai kịch bản truy vấn bổ sung trên bản đồ Stanford minh họa sự chênh lệch giữa mô hình khoảng cách thuần túy và điều kiện di chuyển thực tế.](hinh_stanford/06_02_kich_ban_thao_luan_mo_hinh.png)

Để kiểm tra giới hạn của giả thiết mô hình hóa theo yêu cầu phần viết 2b, nhóm khảo sát thêm hai truy vấn xuất phát từ cùng nút Gates Building (5060846126) trên Hình 6.2:

Trường hợp thứ nhất đặt endTag = amenity=parking_entrance nhằm tìm lối vào bãi đỗ xe gần nhất trong số 22 điểm có nhãn này trên bản đồ (Hình 6.2a). Thuật toán trả về lộ trình dài 224,68 m (12 nút) dẫn tới lối xuống hầm đỗ xe tại nút 6239344432 (mang nhãn amenity=parking_entrance và parking=underground). Tuy nhiên, ngay tại nút thứ hai trên lộ trình là 5553140614, dữ liệu OpenStreetMap ghi nhận tổ hợp nhãn barrier=bollard, bollard=rising, motor_vehicle=private, foot=yes và bicycle=yes (cọc chắn nâng hạ tự động chỉ cho phép xe nội bộ được cấp quyền, cấm ô tô cá nhân). Do mô hình ShortestPathProblem hiện chỉ lấy khoảng cách hình học trên các cạnh của cityMap.distances mà chưa lọc theo loại phương tiện hay rào chắn vật lý, đường đi ngắn nhất tìm được không khả dụng nếu người dùng đang lái ô tô cá nhân đi tìm chỗ đỗ.

Trường hợp thứ hai đặt endTag = amenity=food (Hình 6.2b). Trên toàn bộ 8.193 nút của bản đồ, chỉ có 4 nút được gắn nhãn amenity=food, khiến tuyến ngắn nhất dài 659,15 m (38 nút) dẫn người dùng tới nút 314071068 tại bảo tàng Cantor Arts Center thay vì các quầy cà phê nằm gần cụm tòa nhà kỹ thuật nhưng chưa được gắn nhãn trong dữ liệu nguồn. Ngoài độ phủ nhãn chưa đầy đủ, mô hình cũng chưa biểu diễn giờ mở cửa của bảo tàng, mức giá hay sức chứa phục vụ.

## 6.3. Trực quan hóa tìm đường có waypoint không thứ tự

![Hình 6.3. Tuyến tối ưu xuất phát từ Gates Building, ghé đủ hai waypoint Oval và Memorial Church trước khi kết thúc tại Hoover Tower.](hinh_stanford/06_03_duong_di_waypoints.png)

Ở kịch bản Problem 3c (Hình 6.3), bài toán yêu cầu xuất phát từ Gates Building (5060846126), ghé qua cả hai nhãn waypoint không thứ tự gồm landmark=oval và landmark=memorial_church, rồi kết thúc tại vị trí mang nhãn landmark=hoover_tower. Thay vì ấn định trước thứ tự ghé thăm, không gian trạng thái s = (v, R) cho phép thuật toán tự xác định trình tự có tổng quãng đường nhỏ nhất: lộ trình đi từ Gates sang phía đông bắc để ghé landmark=oval trước tại nút 5802970977 (bước thứ 25, cập nhật R từ ('landmark=memorial_church', 'landmark=oval') thành ('landmark=memorial_church',)), sau đó đi dọc trục trung tâm xuống phía nam để ghé landmark=memorial_church tại nút 5648594209 (bước thứ 59, cập nhật R thành rỗng ()), rồi vòng sang phía đông kết thúc tại Hoover Tower 6477408381 (bước thứ 76). Tổng lộ trình gồm 77 nút (76 bước chuyển) với chi phí cạnh gốc là 1.274,26 m.

Đối chiếu chuỗi nút thực tế trong log cho thấy một đặc điểm hình học đáng chú ý tại khu vực Memorial Church: nút mang nhãn địa danh 5648594209 nằm ở đầu một lối vào ngắn, nên đường đi tiến vào theo chuỗi nút 6538294581 → 5648594208 → 6467577614 → 5648594209 để xóa nhãn còn lại trong R, rồi lập tức quay ngược ra qua đúng các nút 6467577614 → 5648594208 → 6538294581 để hướng về Hoover Tower. Hành vi đi vào rồi quay ra trên cùng đoạn đường này hoàn toàn hợp lệ và minh chứng trực tiếp lý do không thể chỉ dùng location làm trạng thái: tại lượt đi vào các nút này mang R = ('landmark=memorial_church',), còn ở lượt đi ra chúng mang R = (), nên được UCS xử lý như hai trạng thái phân biệt.

## 6.4. So sánh hiệu năng giữa UCS và A*

![Hình 6.4. Đối chiếu vùng không gian các vị trí được mở rộng giữa UCS và A* StraightLineHeuristic trên Kịch bản A (không có waypoint).](hinh_stanford/06_04_so_sanh_ucs_straightline.png)

![Hình 6.5. Đối chiếu vùng vị trí mở rộng và phân rã thời gian tiền xử lý — tìm kiếm giữa UCS và A* NoWaypointsHeuristic trên Kịch bản B (có 2 waypoint).](hinh_stanford/06_05_so_sanh_ucs_nowaypoints.png)

**Bảng 6.1.** So sánh chi phí đường đi, số trạng thái mở rộng và thời gian thực thi (trung bình ± độ lệch chuẩn qua 10 lần chạy) giữa UCS và A*.

| Kịch bản | Thuật toán | Chi phí gốc (m) | Trạng thái mở rộng | Khởi tạo h (ms) | Tìm kiếm (ms) | Tổng thời gian (ms) |
| --- | --- | --- | --- | --- | --- | --- |
| A: không waypoint | UCS | 672,76 | 1.879 (1.879 vị trí) | 0,00 | 14,37 ± 8,84 | 14,37 ± 8,84 |
| A: không waypoint | A* StraightLine | 672,76 | 175 (175 vị trí) | 0,81 ± 0,06 | 2,25 ± 0,18 | 3,06 ± 0,21 |
| B: có waypoint | UCS | 1.274,26 | 12.209 (5.692 vị trí) | 0,00 | 111,54 ± 17,48 | 111,54 ± 17,48 |
| B: có waypoint | A* NoWaypoints | 1.274,26 | 2.692 (1.628 vị trí) | 48,53 ± 12,40 | 26,95 ± 8,03 | 75,48 ± 13,26 |

Bảng 6.1 tách riêng thời gian khởi tạo đối tượng heuristic và thời gian giải bài toán tìm kiếm sau khi đã có heuristic, đồng thời cung cấp tổng thời gian thực thi cho một truy vấn độc lập. Toàn bộ phép đo lặp 10 lần trên cùng đối tượng bản đồ đã nạp trong bộ nhớ.

![Hình 6.6. Biểu đồ so sánh số trạng thái mở rộng giữa UCS và A* trên hai kịch bản độc lập.](hinh_stanford/06_06_so_trang_thai_mo_rong.png)

Từ Bảng 6.1 và các Hình 6.4–6.6, có thể rút ra ba nhận xét thực nghiệm chính:

Thứ nhất, về tính tối ưu của nghiệm: trong cả hai kịch bản, A* thông qua phép biến đổi chi phí aStarReduction đều tìm ra lộ trình có tổng chi phí cạnh gốc trùng khớp với UCS (672,76 m ở Kịch bản A và 1.274,26 m ở Kịch bản B). Kết quả thực nghiệm này hoàn toàn nhất quán với chứng minh lý thuyết ở mục 2.8 và mục 5.5 khi sử dụng các hàm heuristic nhất quán và bằng 0 tại đích.

Thứ hai, về mức thu hẹp không gian duyệt: ở Kịch bản A, UCS mở rộng đẳng phí ra xung quanh với 1.879 trạng thái, trong khi A* StraightLineHeuristic định hướng tìm kiếm dọc hành lang nối Gates với Hoover Tower và chỉ mở rộng 175 trạng thái (giảm 90,69%, tương đương 10,74 lần). Ở Kịch bản B, không gian trạng thái mở rộng theo tổ hợp tập con waypoint khiến UCS phải duyệt 12.209 trạng thái trên 5.692 vị trí bản đồ; việc nới lỏng ràng buộc bằng NoWaypointsHeuristic giúp A* giảm xuống còn 2.692 trạng thái trên 1.628 vị trí (giảm 77,95%, tương đương 4,54 lần).

Thứ ba, về thời gian thực thi và chi phí tiền xử lý: ở Kịch bản A, việc khởi tạo StraightLineHeuristic chỉ quét danh sách tọa độ đích nên tốn 0,81 ± 0,06 ms, giúp tổng thời gian giảm từ 14,37 ± 8,84 ms của UCS xuống 3,06 ± 0,21 ms (nhanh hơn khoảng 4,70 lần). Ở Kịch bản B, NoWaypointsHeuristic phải chạy một lượt UCS ngược từ đỉnh giả END tới toàn bộ đồ thị đối xứng, tiêu tốn trung bình 48,53 ± 12,40 ms cho bước khởi tạo, trong khi pha tìm kiếm A* sau đó chỉ mất 26,95 ± 8,03 ms. Tính gộp cho một truy vấn đơn lẻ, A* mất 75,48 ± 13,26 ms so với 111,54 ± 17,48 ms của UCS (nhanh hơn 1,48 lần); nếu bảng pastCosts của cùng một nhãn đích được tái sử dụng cho nhiều truy vấn liên tiếp, riêng pha tìm kiếm A* nhanh hơn UCS khoảng 4,14 lần.

## 6.5. Kiểm thử tính đúng đắn

![Hình 6.7. Tổng hợp kết quả chạy 36 ca kiểm thử tự động trong grader.py và tỷ lệ thời gian thực thi so với ngưỡng cho phép.](hinh_stanford/06_07_ket_qua_grader.png)

**Bảng 6.2.** Tổng hợp kết quả kiểm thử tự động 36 ca trong grader.py theo từng nhóm thành phần.

| Nhóm thành phần | Nội dung kiểm chứng | Kết quả thực tế từ grader.py |
| --- | --- | --- |
| ShortestPathProblem (2a, 2b) | Trạng thái đầu, nhiều vị trí mang nhãn đích, sinh cạnh hợp lệ và tuyến Stanford (672,76 m) | Đạt 5/5 ca basic (2,5/2,5 điểm); 1/1 ca custom hợp lệ; 3/3 ca hidden hoàn tất ≤ 0,16 s (giới hạn 1 s) |
| WaypointsShortestPathProblem (3a, 3c) | Nhãn tại điểm đầu, một nút thỏa nhiều nhãn, đủ waypoint trước đích và tuyến 2 waypoint (1.274,26 m) | Đạt 7/7 ca basic (4,0/4,0 điểm); 1/1 ca custom hợp lệ; 4/4 ca hidden hoàn tất ≤ 1,41 s (giới hạn 3–5 s) |
| aStarReduction (4a) | Biến đổi chi phí cạnh c′ = c + h(s′) − h(s) và giữ nguyên điều kiện đích trên lưới và bản đồ Stanford | Đạt 3/3 ca basic (3,0/3,0 điểm); 1/1 ca hidden hoàn tất 0,15 s (giới hạn 2 s) |
| Heuristics: StraightLine & NoWaypoints (4b, 4c) | Giá trị bằng 0 tại đích, tiền tính khoảng cách ngược từ đỉnh giả END và chạy A* trên bản đồ Stanford | Đạt 6/6 ca basic (6,0/6,0 điểm); 5/5 ca hidden hoàn tất ≤ 1,15 s (giới hạn 1–10 s) |

Toàn bộ 21 ca kiểm thử basic có chấm điểm đều vượt qua chính xác và đạt tổng điểm tối đa 15,5/15,5 (gồm các trường hợp lưới nhỏ, nhiều vị trí cùng thỏa nhãn đích, một vị trí đồng thời thỏa nhiều nhãn waypoint, điểm xuất phát đã chứa sẵn nhãn waypoint và kiểm tra đơn vị giá trị heuristic). Hai ca custom (2b-custom và 3c-custom) sinh tệp path.json hợp lệ phục vụ trực quan hóa. Mười ba ca hidden đều kết thúc an toàn với thời gian thực thi cao nhất là 1,41 giây (ca 3a-11-hidden, giới hạn 5 giây; tương ứng dưới 35% thời gian tối đa cho phép ở mọi ca). Báo cáo giữ đúng ranh giới xác nhận của công cụ: điểm 15,5/15,5 xác nhận tính đúng đắn trên tập basic, còn kết quả trên tập hidden xác nhận độ ổn định và hiệu năng thời gian trong giới hạn của bộ chấm cục bộ.

## 6.6. Giới hạn mô hình và tác động xã hội

Mục tiêu khoảng cách ngắn không mô hình hóa đầy đủ trải nghiệm di chuyển. Nếu thời gian mở cửa, bậc thang, khả năng tiếp cận hoặc tắc nghẽn không xuất hiện trong trạng thái/chi phí, thuật toán không đánh giá các thuộc tính đó. Đường hợp lệ trên đồ thị vì vậy cần được phân biệt với lựa chọn phù hợp cho một người trong điều kiện thực tế.

Theo câu hỏi thảo luận của bộ bài tập [14], một rủi ro khi nhiều người cùng dùng định tuyến là lưu lượng có thể tập trung vào một số lối đi; người dùng gặp chậm trễ, còn người không dùng hệ thống có thể chịu tiếng ồn hoặc mất thuận tiện trong khu vực. Đây là tác động cần xem xét, chưa phải hiện tượng đã được đo trên bản đồ của nhóm. Các hướng giảm chênh lệch mô hình gồm bổ sung thông tin khả năng tiếp cận và giới hạn lưu lượng khi có dữ liệu phù hợp.

Với ứng dụng tài xế, waypoint có thể gợi ý điểm nghỉ, nhà vệ sinh hoặc trạm sạc. Việc chọn điểm cần xét thời gian làm việc và nhu cầu do tài xế chủ động cung cấp, cùng quyền từ chối gợi ý. Cùng tính năng đó có thể bị dùng để ghép thêm nhiệm vụ làm giảm thời gian nghỉ; việc thu thập thông tin cá nhân cũng đặt ra yêu cầu về sự đồng ý và tối thiểu hóa dữ liệu. Đây là phân tích khả năng sử dụng của công nghệ, không mô tả một tính năng đã được triển khai trong project.

# CHƯƠNG 7. KẾT LUẬN VÀ HƯỚNG PHÁT TRIỂN

## 7.1. Tổng kết project BreaKHis

Project đã hình thành mạch thực nghiệm gồm khảo sát tám kiến trúc và đối chiếu năm mô hình theo hai chiến lược đóng băng cho bài toán lành tính/ác tính. Kết quả lưu cho thấy Warmup có accuracy ảnh cao hơn ở cả năm cặp; gradual giảm test loss ở ConvNeXt và CAFormer, nhưng không có cùng xu hướng ở ba model còn lại. Lịch legacy và complete_v1 khác nhau, nên các so sánh được giới hạn ở những cấu hình đã thực hiện.

Đóng góp thực hành nằm ở tổ chức dữ liệu theo bệnh nhân, cài đặt và theo dõi lịch đóng/mở tham số, lựa chọn checkpoint bằng validation và tổng hợp kết quả có nguồn. Chưa có cơ sở từ các lượt hiện tại để khẳng định một lịch tốt hơn cho mọi kiến trúc hoặc dữ liệu khác.

## 7.2. Tổng kết project Route Stanford

Project biểu diễn bài toán tìm đường theo nhãn và hành trình qua các waypoint không thứ tự bằng cấu trúc trạng thái tinh gọn s = (v, R), đồng thời cài đặt A* thông qua phép biến đổi chi phí về UCS cùng hai hàm ước lượng StraightLineHeuristic và NoWaypointsHeuristic. Kết quả thực nghiệm trên bản đồ Stanford (8.193 nút) xác nhận A* giữ nguyên độ dài đường đi tối ưu như UCS trong cả hai kịch bản (672,76 m và 1.274,26 m), giảm 10,74 lần số trạng thái mở rộng ở bài toán không waypoint và giảm 4,54 lần ở bài toán có hai waypoint, đồng thời vượt qua toàn bộ 21/21 ca kiểm thử basic với 15,5/15,5 điểm. Các phân tích kịch bản thực tế cũng chỉ rõ sự cần thiết của việc bổ sung ràng buộc phương tiện, rào chắn vật lý và độ phủ nhãn khi đưa mô hình vào ứng dụng thực tiễn.

## 7.3. Hướng phát triển

Với BreaKHis, hướng tiếp theo là thống nhất lịch gradual và quy ước module đóng băng, lưu đầy đủ cấu hình/môi trường, chạy nhiều seed và bổ sung dự đoán từng ảnh/bệnh nhân cho phân tích lỗi. Với Route, có thể tách thời gian tiền xử lý khỏi thời gian tìm kiếm, thử nhiều cặp xuất phát–đích và mở rộng dữ liệu chi phí khi muốn xét thêm yêu cầu di chuyển. Các hướng này phục vụ đánh giá rộng hơn thay vì thay thế những kết quả đã có.

# TÀI LIỆU THAM KHẢO

[1] F. A. Spanhol, L. S. Oliveira, C. Petitjean và L. Heutte. A Dataset for Breast Cancer Histopathological Image Classification. IEEE Transactions on Biomedical Engineering, 63(7), 1455–1462, 2016. DOI: 10.1109/TBME.2015.2496264; trang dữ liệu UFPR (truy cập ngày 07/11/2026): https://web.inf.ufpr.br/vri/databases/breast-cancer-histopathological-database-breakhis/

[2] K. He, X. Zhang, S. Ren và J. Sun. Deep Residual Learning for Image Recognition. CVPR, 2016; bản arXiv 1512.03385 công bố năm 2015. https://arxiv.org/abs/1512.03385

[3] Z. Liu và cộng sự. A ConvNet for the 2020s. CVPR, 2022. https://arxiv.org/abs/2201.03545

[4] W. Yu và cộng sự. MetaFormer Baselines for Vision. IEEE Transactions on Pattern Analysis and Machine Intelligence, 46(2), 896–912, 2024. DOI: 10.1109/TPAMI.2023.3329173; bản arXiv 2210.13452 năm 2022. https://arxiv.org/abs/2210.13452

[5] Y. Fang và cộng sự. EVA-02: A Visual Representation for Neon Genesis. Image and Vision Computing, 149, 105171, 2024. DOI: 10.1016/j.imavis.2024.105171; bản arXiv năm 2023. https://arxiv.org/abs/2303.11331

[6] Z. Liu và cộng sự. Swin Transformer: Hierarchical Vision Transformer using Shifted Windows. ICCV, 2021. https://arxiv.org/abs/2103.14030

[7] H. Touvron, M. Cord và H. Jégou. DeiT III: Revenge of the ViT. ECCV, 2022. https://www.ecva.net/papers/eccv_2022/papers_ECCV/papers/136840509.pdf

[8] Z. Tu và cộng sự. MaxViT: Multi-Axis Vision Transformer. ECCV, 2022. https://www.ecva.net/papers/eccv_2022/papers_ECCV/papers/136840453.pdf

[9] S. Woo và cộng sự. ConvNeXt V2: Co-designing and Scaling ConvNets with Masked Autoencoders. CVPR, 2023. https://arxiv.org/abs/2301.00808

[10] D. Qin và cộng sự. MobileNetV4: Universal Models for the Mobile Ecosystem. ECCV, 2024. https://www.ecva.net/papers/eccv_2024/papers_ECCV/papers/05647.pdf

[11] A. Kumar, A. Raghunathan, R. Jones, T. Ma và P. Liang. Fine-Tuning can Distort Pretrained Features and Underperform Out-of-Distribution. ICLR, 2022. https://arxiv.org/abs/2202.10054

[12] J. Howard và S. Ruder. Universal Language Model Fine-tuning for Text Classification. ACL, 328–339, 2018. DOI: 10.18653/v1/P18-1031. https://aclanthology.org/P18-1031/

[13] J. Yosinski, J. Clune, Y. Bengio và H. Lipson. How transferable are features in deep neural networks? NeurIPS, 2014. https://arxiv.org/abs/1411.1792

[14] Stanford CS221. Route Planning, Spring 2025, bản đề ngày 14/04/2025. Bản HTML và mã bài tập được lưu trong repo của nhóm. https://stanford-cs221.github.io/spring2025/assignments/route/index.html

# PHỤ LỤC A. CHỈ DẪN NGUỒN SỐ LIỆU BREAKHIS

Bảng kết quả nhóm năm được đọc từ summary.json và history CSV tương ứng. Bốn gradual legacy nằm trong breakhis/notebooks/gradual_unfreezing/result/. ResNet gradual nằm trong breakhis/notebooks/missing/missing_v1/gradual_resnet50/. Warmup nằm trong breakhis/notebooks/5_selected_models/, có một số thư mục lồng cùng tên model. Bảng nguồn kèm theo ở bang_so_lieu/nguon_10_luot.csv.

Những số liệu khảo sát làm tròn có nguồn là báo cáo khảo sát cũ và các biểu đồ trong models/train_log_named/. Config CAFormer Warmup không có bản gốc; không coi cấu hình khôi phục từ template như một file config run gốc. Các ảnh dữ liệu và checkpoint không được nhân bản vào thư mục bản thảo để tránh làm nặng gói viết báo cáo.

# PHỤ LỤC B. CHỈ DẪN NGUỒN SỐ LIỆU VÀ HÌNH ẢNH ROUTE STANFORD

Toàn bộ mười hình minh họa và biểu đồ của phần Route Stanford được lưu trong hinh_stanford/ (xem chi tiết tại VI_TRI_HINH_STANFORD.md) và được sinh tự động từ kịch bản thực nghiệm chay_thuc_nghiem_stanford.py chạy trực tiếp trên mã nguồn route/submission.py, route/grader.py và dữ liệu bản đồ route/data/stanford.pbf. Dữ liệu số đo hiệu năng (10 lần lặp), kết quả 36 ca kiểm thử tự động và chi tiết chuỗi nút của các tuyến đường được lưu đối chiếu tại bang_so_lieu/stanford_hieu_nang.csv, bang_so_lieu/stanford_kiem_thu.csv và bang_so_lieu/stanford_tuyen_duong.json.

# PHỤ LỤC C. THÔNG TIN THỰC HIỆN

Học phần: Nền tảng Trí tuệ nhân tạo (CT223H) — Học kỳ 1, Năm học 2026–2027.

Đơn vị: Trường Công nghệ Thông tin và Truyền thông, Trường Đại học Cần Thơ.

Nhóm thực hiện: Nhóm 02 — Sinh viên: Cao Tường Hưng (MSSV: B2303873) [Bổ sung thông tin giảng viên hướng dẫn và các thành viên khác của nhóm nếu có].
