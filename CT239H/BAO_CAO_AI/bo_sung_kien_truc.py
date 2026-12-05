"""Architecture prose and parameter tables for the joint Vietnamese report.

Counts come from the JSON produced by kiem_ke_kien_truc.py. The code is kept
separate from prose so model counts are not copied by hand into the manuscript.
"""
import json
from pathlib import Path
import pandas as pd

HERE=Path(__file__).resolve().parent
ORDER=['resnet50','convnext_tiny','caformer_s18','eva02_tiny','swin_tiny','deit3_small','maxvit_tiny','convnextv2_tiny','mobilenetv4_medium']
NAMES=dict(zip(ORDER,['ResNet-50','ConvNeXt-Tiny','CAFormer-S18','EVA02-Tiny','Swin-Tiny','DeiT III-Small','MaxViT-Tiny','ConvNeXt V2-Tiny','MobileNetV4-Medium']))
PROFILES={
'resnet50':[
'Kiến trúc ResNet-50 dùng stem tích chập 7 × 7, stride 2, rồi max-pooling để giảm kích thước ảnh. Backbone có bốn stage với 3, 4, 6 và 3 bottleneck; số kênh đầu ra lần lượt là 256, 512, 1.024 và 2.048. Mỗi bottleneck dùng chuỗi tích chập 1 × 1 → 3 × 3 → 1 × 1 và nhánh tắt. Khi kích thước đặc trưng khác nhau, nhánh tắt dùng phép chiếu để cộng được với nhánh chính. Khung residual có dạng y = F(x) + S(x), với S là nhánh tắt phù hợp kích thước [2].',
'Với đầu vào 224 × 224, bốn stage tạo các bản đồ đặc trưng kích thước không gian 56 → 28 → 14 → 7. Global average pooling tạo véc-tơ 2.048 chiều, sau đó wrapper của dự án áp dụng dropout và Linear(2048, 2). ResNet được giữ làm mô hình tham chiếu. Trong complete_v1, layer4 được mở trước, rồi layer3, layer2 và cuối cùng layer1 cùng stem; nhóm này được xác định theo các stage của backbone, không phải theo từng lớp tích chập riêng lẻ.'
],
'convnext_tiny':[
'ConvNeXt-Tiny sử dụng stem tích chập 4 × 4, stride 4. Bốn stage có số block 3, 3, 9, 3 và số kênh 96, 192, 384, 768; độ phân giải giảm 56 → 28 → 14 → 7 với ảnh 224 × 224. Một block dùng depthwise convolution 7 × 7 để xử lý không gian, LayerNorm, phép chiếu theo kênh mở rộng rồi thu hẹp và nhánh residual. Cách tổ chức này vẫn thuộc CNN, dù có một số lựa chọn thiết kế tương đồng với các mô hình thị giác dùng Transformer [3].',
'Đầu ra được pooling thành véc-tơ 768 chiều rồi đi qua head nhị phân mới. Các tham số normalization còn giữ trong phần timm được tính vào backbone. Stage 2 và stage 3 chứa phần lớn tham số; vì vậy mở một stage không có nghĩa chỉ mở một lượng nhỏ so với toàn mạng. Lịch legacy mở stage 3 → 2 → 1 → 0 nhưng vẫn để stem và normalization ngoài các nhóm đóng băng; bảng số lượng tham số theo pha bên dưới thể hiện hệ quả của cách chia này.'
],
'caformer_s18':[
'CAFormer-S18 trong timm có bốn stage với 3, 3, 9, 3 block và số kênh 64, 128, 320, 512. Hai stage đầu sử dụng SepConv làm token mixer, còn hai stage sau dùng self-attention. Trong mỗi block MetaFormer, token mixer kết hợp với normalization, nhánh MLP và các kết nối residual. SepConv ở đây là cơ chế tích chập phân tách, không được gọi thay bằng multi-head self-attention [4].',
'Với ảnh 224 × 224, kích thước không gian qua bốn stage là 56 → 28 → 14 → 7. Wrapper num_classes=0 loại phần phân loại của timm để lấy véc-tơ 512 chiều; head mới là Linear(512, 2). Đây là lý do cần đếm theo wrapper hiện tại thay vì chép số tham số của classifier ImageNet trong bài gốc. Khi gradual mở hai stage cuối trước, các khối self-attention được phép cập nhật trước các stage tích chập nông; bản legacy vẫn giữ stem và normalization cuối ngoài nhóm ở trạng thái đóng băng.'
],
'eva02_tiny':[
'EVA02-Tiny dùng patch embedding kích thước 14 × 14; ảnh 224 × 224 tạo lưới 16 × 16 patch. Độ rộng embedding là 192 và backbone gồm 12 Transformer block với 3 attention head mỗi block. Phần hiện thực dùng self-attention, RoPE cho thông tin vị trí và nhánh feed-forward SwiGLU. Các block giữ độ dài chuỗi thay vì tạo bốn stage giảm độ phân giải như CNN phân cấp [5].',
'Code của dự án chọn global_pool="avg", nên đầu ra dùng để phân loại là đặc trưng trung bình theo các patch, qua normalization rồi tới dropout và Linear(192, 2). Cần phân biệt cấu trúc embedding/token trong backbone với số nhãn đầu ra. Lịch legacy ghép 12 block thành bốn nhóm nhưng thêm FC Norm thành một nhóm riêng; pha mở đầu chỉ mở normalization. Sau 20 epoch, nhóm block 0–2, patch embedding và các tham số token/vị trí ngoài nhóm vẫn chưa được mở.'
],
'swin_tiny':[
'Swin-Tiny chia ảnh thành patch 4 × 4 và tạo embedding ban đầu 96 chiều. Bốn stage có số block 2, 2, 6, 2; số kênh lần lượt là 96, 192, 384, 768. Các stage dùng window attention với cửa sổ 7 × 7 và cơ chế dịch chuyển cửa sổ giữa các block. Patch merging giảm kích thước không gian đồng thời tăng số kênh, tạo chuỗi độ phân giải 56 → 28 → 14 → 7 cho ảnh 224 × 224 [6].',
'Phân biệt với ViT giữ một chuỗi ở cùng độ phân giải, Swin tổ chức biểu diễn phân cấp. Window attention giới hạn vùng tương tác trong một phép tính, còn cửa sổ dịch chuyển hỗ trợ kết nối qua ranh giới cửa sổ. Trong wrapper hai nhãn, normalization và average pooling tạo véc-tơ 768 chiều, tiếp theo là dropout và Linear(768, 2). Số tham số trong bảng là phép dựng lại cấu hình hiện tại, vì chưa có checkpoint gốc của run khảo sát Swin để đối chiếu.'
],
'deit3_small':[
'DeiT III-Small dùng patch 16 × 16, tạo 14 × 14 patch với ảnh 224 × 224. Backbone có 12 Transformer block, embedding 384 chiều và 6 attention head. Mỗi block kết hợp normalization, multi-head self-attention, nhánh MLP và residual; các patch có thể tương tác trên toàn chuỗi thay vì chỉ trong một cửa sổ. Công trình DeiT III còn nhấn mạnh quy trình huấn luyện có giám sát; không suy ra từ tên bài báo rằng dự án đã tái lập mọi thành phần huấn luyện gốc [7].',
'Wrapper hiện tại yêu cầu global_pool="avg" để tạo đặc trưng 384 chiều và gắn Linear(384, 2). Do đó không mô tả head của dự án như một classifier sử dụng trực tiếp class token nếu không xét lựa chọn pooling thực tế. DeiT III-Small thuộc giai đoạn khảo sát ban đầu; số tham số ở đây là số đếm của cấu hình tái dựng, chưa được xác nhận từ checkpoint của lần khảo sát đó.'
],
'maxvit_tiny':[
'MaxViT-Tiny dùng stem tích chập và bốn stage với 2, 2, 5, 2 block; số kênh đầu ra là 64, 128, 256, 512. Mỗi block kết hợp MBConv, block attention và grid attention. Block attention xử lý các vùng cục bộ, còn grid attention dùng cách chia nhóm khác để liên kết thông tin theo phạm vi rộng hơn. Các thành phần được lặp trong một backbone phân cấp [8].',
'Với biến thể maxvit_tiny_tf_224 và ảnh 224 × 224, độ phân giải sau các stage giảm 56 → 28 → 14 → 7. Pooling và phần chiếu đặc trưng còn giữ trong timm tạo véc-tơ 512 chiều; head ngoài của dự án là Linear(512, 2). Tổng backbone vẫn bao gồm phần chiếu/normalization ở đầu ra, không chỉ tổng tham số của các stage. Mô hình này thuộc giai đoạn khảo sát, nên số đếm hiện tại được ghi là tham chiếu tái dựng thay vì số đo trực tiếp từ checkpoint khảo sát.'
],
'convnextv2_tiny':[
'ConvNeXt V2-Tiny giữ cấu trúc phân cấp gồm stem 4 × 4, bốn stage 3, 3, 9, 3 block và độ rộng kênh 96, 192, 384, 768. So với ConvNeXt-Tiny, biến thể này bổ sung Global Response Normalization (GRN) trong block, liên quan đến cách điều chỉnh đáp ứng theo kênh. Công trình gốc đồng thiết kế kiến trúc với masked autoencoder; phần fine-tuning của dự án dùng trọng số đã cung cấp qua timm, không thực hiện lại quá trình tiền huấn luyện đó [9].',
'Đặc trưng cuối có kích thước không gian 7 × 7 với ảnh 224 × 224, sau pooling thành véc-tơ 768 chiều. Head mới là Linear(768, 2). Tổng tham số có chênh lệch với ConvNeXt-Tiny do các thành phần block khác nhau. Sự hiện diện của GRN không đủ để kết luận nó gây dao động trong run khảo sát; muốn xác định nguyên nhân cần phép so sánh kiểm soát. Số lượng tham số ở đây vẫn là phép dựng lại hiện tại do thiếu checkpoint khảo sát.'
],
'mobilenetv4_medium':[
'MobileNetV4-Medium trong dự án là biến thể Conv, không phải Hybrid. Stem tạo 32 kênh; năm nhóm blocks có số module 1, 2, 8, 11, 1 và số kênh đầu ra 48, 80, 160, 256, 960. Cấu trúc gồm fused inverted bottleneck, Universal Inverted Bottleneck và phép tích chập cuối. UIB cho phép tổ hợp depthwise convolution với các phép chiếu pointwise; không gán Mobile MQA của biến thể Hybrid cho model Conv đang dùng [10].',
'Đầu ra nhóm convolution có 960 kênh, nhưng đó chưa phải số chiều đầu vào head ngoài. Sau global average pooling, conv_head chiếu 960 → 1.280 và có normalization, nên Linear của wrapper là Linear(1280, 2). Phân biệt hai con số này tránh đếm thiếu tham số và mô tả sai đầu vào classifier. Lịch legacy mở conv_head trước, rồi block 4, 3, 2; stem và block 0–1 còn đóng băng. Kích thước tham số nhỏ hơn không được đổi thành kết luận chạy nhanh hơn nếu chưa đo trên cùng môi trường.'
],
}


def fmt(n):return f'{int(n):,}'.replace(',','.')


def table(headers,rows):
    return '\n'.join(['| '+' | '.join(headers)+' |','| '+' | '.join(['---']*len(headers))+' |']+['| '+' | '.join(map(str,r))+' |' for r in rows])


def architecture_section():
    records=json.loads((HERE/'bang_so_lieu/kiem_ke_kien_truc.json').read_text())
    data={r['model']:r for r in records}
    text='''### 3.3.1. Quy ước đếm tham số, mã định danh timm và số liệu tổng hợp

“Số lượng trọng số” trong bảng được hiểu là số tham số học được: trọng số, bias, hệ số normalization có thể học và embedding. Không cộng running mean, running variance hoặc bộ đếm BatchNorm vào số này. Với Linear(d, 2) có bias, số tham số head là 2d + 2. Với Conv2d, số trọng số là Kh·Kw·Cin·Cout/g, cộng Cout nếu có bias; g là số nhóm tích chập. Như vậy cần xét cả kích thước tensor và cấu hình layer khi đếm, không lấy dung lượng file .pt làm số tham số.

Ở từng tiểu mục kiến trúc bên dưới, “Mã timm” là chuỗi định danh truyền trực tiếp vào hàm timm.create_model(...) của thư viện PyTorch Image Models (timm) để khởi tạo đúng biến thể kiến trúc và bộ trọng số tiền huấn luyện tương ứng. Chuỗi mã này thường mã hóa tên họ mô hình, quy mô biến thể (như tiny, small, medium), cấu hình patch hoặc cửa sổ chú ý (như patch14, window7), nguồn chuyển đổi trọng số nếu có (hậu tố _tf chỉ biến thể chuyển đổi từ bản gốc TensorFlow với quy ước đệm ảnh tương ứng) và độ phân giải đầu vào chuẩn (như 224). Việc ghi rõ mã định danh timm bảo đảm người đọc có thể tái lập chính xác cấu trúc tensor đã sử dụng.

Các số dưới đây được đếm bằng sum(p.numel() for p in model.parameters()) trên wrapper hai nhãn của repo. Backbone là toàn bộ model timm sau thao tác num_classes=0, bao gồm những normalization hoặc phép chiếu đặc trưng còn được giữ lại; head là Linear do wrapper thêm. Tổng bằng backbone cộng head. Phép kiểm kê dùng PyTorch 2.6.0 và timm 1.0.29, không tải trọng số mới và không huấn luyện lại.

[[BANG:3.3|Số lượng tham số học được của backbone, head nhị phân và tổng mô hình trên wrapper hai nhãn.]]
'''
    rows=[]
    for m in ORDER:
        r=data[m]
        assert r['total_params']==r['backbone_params']+r['head_params']
        assert r['head_params']==r['feature_dim']*2+2
        rows.append([NAMES[m],fmt(r['backbone_params']),fmt(r['head_params']),fmt(r['total_params']),r['feature_dim']])
    text+=table(['Mô hình','Backbone','Head hai nhãn','Tổng tham số','Số chiều vào head'],rows)
    text+='''

Dấu chấm trong bảng phân cách hàng nghìn; các giá trị là số nguyên tham số. Cấu trúc tensor của năm model ConvNeXt, CAFormer, EVA02, MobileNetV4 và ResNet đã được đối chiếu với checkpoint best lưu trong cả hai chiến lược. Đây là phép đối chiếu tên/kích thước tensor, không phải đánh giá lại accuracy. Bốn model Swin, DeiT III, MaxViT, ConvNeXt V2 chưa có checkpoint khảo sát tương ứng để kiểm tra; các số của chúng là tham chiếu tái dựng từ cấu hình hiện tại.

Các số này không đồng nhất với số tham số thường công bố cho model ImageNet vì phần classifier đã được thay đổi. Đóng băng cũng không làm tổng số tham số giảm: nó thay đổi tập tham số được cập nhật. Nếu lưu toàn bộ state_dict, các tham số đang đóng băng vẫn có trong checkpoint.

'''
    for i,m in enumerate(ORDER,2):
        r=data[m]
        text+=f'### 3.3.{i}. {NAMES[m]}\n\n'
        text+=f"Mã timm: {r['timm_name']}. Wrapper có {fmt(r['total_params'])} tham số, gồm backbone {fmt(r['backbone_params'])} và head {fmt(r['head_params'])}.\n\n"
        text+='\n\n'.join(PROFILES[m])+'\n\n'
    return text.rstrip()


def phase_section():
    df=pd.read_csv(HERE/'bang_so_lieu/tham_so_theo_pha_gradual.csv')
    order=['convnext_tiny','caformer_s18','mobilenetv4_medium','eva02_tiny','resnet50']
    rows=[]
    for m in order:
        part=df[df.model==m].sort_values('start_epoch')
        assert len(part)==5
        rows.append([NAMES[m]]+[f'{v/1e6:.4f}'.replace('.',',') for v in part.trainable_total_params])
    text='''### 3.6.1. Số tham số được phép cập nhật theo từng pha

Bảng sau tính cả head và các nhóm backbone đã mở. Đơn vị là triệu tham số, hiển thị bốn chữ số thập phân; số nguyên đầy đủ nằm trong tham_so_theo_pha_gradual.csv. Các con số được suy ra từ nhóm tham số trong code và unfreeze_schedule.json, không suy ra từ độ dài đường cong loss.

[[BANG:3.6|Số lượng tham số được phép cập nhật (đơn vị: triệu tham số) qua năm pha Gradual Unfreezing.]]
'''+table(['Model','Epoch 0–3','Epoch 4–7','Epoch 8–11','Epoch 12–15','Epoch 16–19'],rows)
    end=df[df.start_epoch==16].set_index('model')
    text+=f"\n\nỞ pha đầu, chỉ head được học: ResNet có {fmt(4098)}, ConvNeXt {fmt(1538)}, CAFormer {fmt(1026)}, EVA02 {fmt(386)} và MobileNetV4 {fmt(2562)} tham số. Đặc biệt, pha thứ hai của EVA02 legacy chỉ mở thêm FC Norm gồm 384 tham số, nên tổng được phép học lúc đó là 770; nó chưa tương đương mở một nhóm Transformer block.\n\n"
    text+='Sau lịch 20 epoch, số tham số backbone còn đóng băng lần lượt là '+', '.join(f"{NAMES[m]}: {fmt(end.loc[m,'frozen_backbone_params'])}" for m in order)+'. ResNet complete_v1 mở đủ tham số, còn các bản legacy giữ lại các phần nêu trong bảng lịch. Tổng tham số của model không thay đổi qua các pha.\n\n'
    text+='Với ResNet, checkpoint tốt nhất được chọn ở epoch 11; tại pha này có '+fmt(df[(df.model=='resnet50')&(df.start_epoch==8)].iloc[0].trainable_total_params)+' tham số được phép cập nhật. Con số đó khác tổng model '+fmt(end.loc['resnet50','total_params'])+' ở pha cuối. Đây là một ví dụ về việc cần đọc cả lịch mở khóa và epoch của checkpoint khi diễn giải kết quả test.'
    return text
