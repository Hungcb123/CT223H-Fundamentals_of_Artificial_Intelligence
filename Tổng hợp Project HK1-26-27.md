**Project 1: Object Classification**

1\. Vào Web [https://www.cancerimagingarchive.net](https://www.cancerimagingarchive.net)

2\. Xem dataset: ( nhãn dữ liệu )  
\- Mấy bệnh ?  
\- Bệnh gì ?  
\- Đặc điểm của bệnh theo hình ?

3\. GG Scholar   
\- Xem có bài báo nào công bố sử dụng dataset này ?  
\- Xem có kèm code không ?

\=\> Soạn Word báo cáo tiến độ hàng tuần   
File word báo cáo: 

\* Có thể làm Segmentation hoặc Detection

Dataset: [BreakHis](https://www.kaggle.com/datasets/ambarish/breakhis)  
Link github: [https://github.com/nurnabi-boop/BreakHis-MultiMagnification-BreastCancer-Classifier](https://github.com/nurnabi-boop/BreakHis-MultiMagnification-BreastCancer-Classifier)

**Project: Breast Cancer Histopathological Image Classification.** 

BreaKHis (Breast Cancer Histopathological Database) là bộ dữ liệu ảnh mô bệnh học ung thư vú được xây dựng bởi Spanhol và cộng sự nhằm phục vụ nghiên cứu các phương pháp phân loại ảnh bằng học máy và học sâu. Bộ dữ liệu gồm các ảnh sinh thiết mô vú đã được nhuộm bằng phương pháp Hematoxylin & Eosin (H\&E) và chụp dưới kính hiển vi quang học ở bốn mức phóng đại: 40×, 100×, 200× và 400×. Đây là một trong những bộ dữ liệu chuẩn được sử dụng rộng rãi trong các nghiên cứu về phân loại ung thư vú trên ảnh mô bệnh học.

BreaKHis bao gồm 9.109 ảnh thu thập từ 82 bệnh nhân, được chia thành 8 lớp tương ứng với 8 loại tổn thương mô vú. Các lớp được phân thành hai nhóm chính là lành tính (Benign) và ác tính (Malignant). Trong nghiên cứu này, bài toán được xây dựng dưới dạng phân loại ảnh 8 lớp (8-class image classification), trong đó mô hình có nhiệm vụ dự đoán chính xác loại tổn thương từ ảnh đầu vào.

### **1\. Nhóm tổn thương lành tính (Benign)**

\- Nhóm lành tính gồm bốn loại tổn thương có đặc điểm chung là tế bào tăng sinh nhưng chưa có khả năng xâm lấn sang các mô lân cận.

**Adenosis (A)**

Adenosis là tình trạng tăng sinh số lượng các tuyến sữa. Trên ảnh mô bệnh học, bệnh được nhận biết bởi nhiều cấu trúc tuyến nhỏ có dạng hình tròn, phân bố khá đồng đều và vẫn giữ được kiến trúc mô bình thường. Nhân tế bào có kích thước nhỏ, màu tím nhạt và mật độ không quá dày.

**Fibroadenoma (F)**

Fibroadenoma là khối u lành tính phổ biến nhất ở vú. Đặc điểm nổi bật trên ảnh H\&E là sự phát triển mạnh của mô sợi màu hồng (collagen), trong khi các ống tuyến bị chèn ép thành các khe dài. Ranh giới giữa khối u và mô xung quanh khá rõ ràng, đồng thời hình thái tế bào tương đối đồng nhất.

**Phyllodes Tumor (PT)**

Phyllodes Tumor là loại u hiếm có đặc trưng bởi cấu trúc phân nhánh giống hình chiếc lá. Trên ảnh mô bệnh học có thể quan sát thấy các nhánh mô kéo dài, khoảng rỗng giữa các nhánh rõ và mô đệm phát triển mạnh. Đây là đặc điểm giúp phân biệt với các loại u lành tính khác.

**Tubular Adenoma (TA)**

Tubular Adenoma được nhận dạng bởi mật độ rất cao của các ống tuyến nhỏ. Các ống tuyến có kích thước gần như đồng đều, sắp xếp sát nhau và ít xuất hiện biến dạng hình học. Kiến trúc mô nhìn chung vẫn giữ được tính trật tự của mô lành tính.

### **2\. Nhóm tổn thương ác tính (Malignant)**

Nhóm ác tính gồm bốn loại ung thư vú có khả năng xâm lấn và phá vỡ cấu trúc mô bình thường. Đây là nhóm quan trọng nhất trong bài toán phân loại.

**Ductal Carcinoma (DC)**

Ductal Carcinoma là loại ung thư xuất hiện với tần suất cao nhất trong bộ dữ liệu. Đặc điểm nhận dạng gồm nhân tế bào lớn, nhuộm tím đậm, hình dạng không đồng đều và mật độ tế bào rất cao. Kiến trúc tuyến bình thường gần như biến mất và được thay thế bởi các cụm tế bào sắp xếp hỗn loạn.

**Lobular Carcinoma (LC)**

Lobular Carcinoma có đặc điểm nổi bật là các tế bào ung thư nhỏ, xếp thành từng hàng mảnh (single-file pattern) và xâm nhập mô theo chiều dài. Khác với Ductal Carcinoma, loại ung thư này ít hình thành cấu trúc tuyến rõ rệt mà chủ yếu biểu hiện qua cách sắp xếp tế bào.

**Mucinous Carcinoma (MC)**

Mucinous Carcinoma được nhận biết nhờ sự xuất hiện của các hồ chất nhầy (mucin pools) chiếm diện tích lớn trong ảnh. Nền ảnh thường có màu hồng nhạt hoặc trắng sáng, trong khi các tế bào ung thư phân bố rải rác bên trong lớp chất nhầy này.

**Papillary Carcinoma (PC)**

Papillary Carcinoma có cấu trúc dạng nhú đặc trưng. Các nhánh mô giống hình ngón tay nhô vào khoảng rỗng, bên trong chứa lõi mô sợi và bên ngoài được bao phủ bởi nhiều lớp tế bào ung thư. Kiến trúc dạng nhú là đặc điểm quan trọng giúp phân biệt với các loại carcinoma khác.

**3\. Các bài báo có sử dụng dataset này**

1\.  [https://journals.plos.org/plosone/article?id=10.1371%2Fjournal.pone.0232127](https://journals.plos.org/plosone/article?id=10.1371%2Fjournal.pone.0232127)  
\- Sử dụng BreaKHis để phân loại Benign vs Malignant bằng CNN cải tiến (DenseNet \+ SENet), so sánh với nhiều mô hình CNN khác và cho thấy cải thiện độ chính xác trên BreaKHis. 

2\.  [https://www.sciencedirect.com/science/article/abs/pii/S0045790622005997](https://www.sciencedirect.com/science/article/abs/pii/S0045790622005997)  
\- Trích xuất đặc trưng bằng CNN rồi phân loại bằng mô hình Gradient Boosting Ensemble, thực hiện trên toàn bộ 7,909 ảnh BreaKHis. 

3\. [https://www.sciencedirect.com/science/article/pii/S2153353924000166?via%3Dihub](https://www.sciencedirect.com/science/article/pii/S2153353924000166?via%3Dihub)  
\- Đánh giá MobileNetV3 trên BreaKHis, nhấn mạnh ưu điểm mô hình nhẹ, phù hợp thiết bị tài nguyên thấp và sử dụng cả 8 lớp cùng 4 mức phóng đại. 

4\.  [https://link.springer.com/article/10.1007/s00432-024-06002-y](https://link.springer.com/article/10.1007/s00432-024-06002-y)  
\- Phân loại đa lớp (8 classes), kết hợp CNN và attention trong mạng hai giai đoạn và dùng BreaKHis làm tập huấn luyện chính. 

5\. [https://www.frontiersin.org/journals/oncology/articles/10.3389/fonc.2025.1626785/full](https://www.frontiersin.org/journals/oncology/articles/10.3389/fonc.2025.1626785/full)  
\- Vision Transformer có khả năng giải thích (Explainable AI), thực hiện cả 2-class và 8-class trên BreaKHis, đồng thời áp dụng Mixup để tăng dữ liệu. 

1. Không phải Open Access

Dataset: [https://www.cancerimagingarchive.net/collection/brain-tr-gammaknife/](https://www.cancerimagingarchive.net/collection/brain-tr-gammaknife/)  
Paper: [https://www.nature.com/articles/s41597-023-02683-1](https://www.nature.com/articles/s41597-023-02683-1)  
Code: [https://github.com/siolmsstate/brain\_mri](https://github.com/siolmsstate/brain_mri)

2. Source code đã quá cũ

Dataset: https://www.cancerimagingarchive.net/collection/pancreas-ct/  
Paper: https://link.springer.com/chapter/10.1007/978-3-319-24553-9\_68  
Code: https://github.com/198808xc/OrganSegC2F  
