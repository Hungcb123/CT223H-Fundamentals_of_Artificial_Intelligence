#!/usr/bin/env python3
"""Rebuild evidence-based reports, figures and a portable reporting bundle."""
import hashlib
import json
import re
import shutil
from pathlib import Path
import pandas as pd
from report_results import ROOT, MODELS, NAMES, GRADUAL_DIR, load_runs, result_rows, make_metric_chart, make_curve_chart

BUNDLE = ROOT / 'BAO_CAO_TONG_HOP'
CAVEAT = '''Các lượt gradual có hai phiên bản: ConvNeXt, CAFormer, MobileNetV4 và EVA02 dùng
`legacy`; ResNet-50 dùng `complete_v1`. Bản legacy giữ lại một phần backbone đóng
băng khi kết thúc 20 epoch; bản ResNet mở đủ backbone ở epoch 16 và giữ module đóng
băng ở chế độ eval. Vì vậy, đây là đối chiếu các cấu hình đã chạy, chưa phải thí
nghiệm cô lập hoàn toàn ảnh hưởng của chiến lược. Không đổi nhãn kết quả legacy
thành complete_v1 và không suy ra mô hình nào cũng đã fine-tune toàn bộ mạng.
'''
LIMITS = '''Tập test chỉ có 13 bệnh nhân; một bệnh nhân tương ứng khoảng 7,69 điểm phần trăm.
Chưa có nhiều seed/lần chạy độc lập hoặc kiểm định thống kê, nên không báo cáo
p-value hay khẳng định khác biệt có ý nghĩa thống kê. Ảnh của cùng bệnh nhân có
liên hệ với nhau; không coi 1.282 ảnh là 1.282 đơn vị bệnh nhân độc lập.
Cross-entropy thấp hơn không tự chứng minh hiệu chuẩn xác suất tốt hơn; chưa có
ECE, Brier score hoặc reliability diagram. Chưa đo gradient/feature drift để kết
luận loại bỏ gradient shock hay catastrophic forgetting. Kết quả này chưa xác
lập độ an toàn hoặc khả năng triển khai lâm sàng.
'''


def write(path, text):
    path = Path(path)
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(text.rstrip() + '\n', encoding='utf-8')


def table(headers, rows):
    return '\n'.join(['| ' + ' | '.join(headers) + ' |', '| ' + ' | '.join(['---'] * len(headers)) + ' |'] +
                     ['| ' + ' | '.join(map(str, row)) + ' |' for row in rows])


def metrics_table(runs, strategy):
    rows = []
    for m in MODELS:
        r = runs[strategy, m]; s = r['summary']
        rows.append([NAMES[m], f"{s['test_loss']:.4f}", f"{s['test_img_acc']*100:.2f}%",
                     f"{s['test_pat_acc']*100:.2f}% ({round(s['test_pat_acc']*13)}/13)",
                     s['epochs_run'], r['best_epoch'], r['version']])
    return table(['Mô hình', 'Test loss', 'Test image acc', 'Test patient acc', 'Epoch đã chạy', 'Best epoch (từ 0)', 'Phiên bản'], rows)


def deltas(runs):
    rows = []
    for m in MODELS:
        w = runs['warmup', m]['summary']; g = runs['gradual', m]['summary']
        rows.append(dict(model=m, model_name=NAMES[m], warmup_loss=w['test_loss'], gradual_loss=g['test_loss'],
            loss_change_percent=(g['test_loss']/w['test_loss']-1)*100,
            warmup_image_acc_percent=w['test_img_acc']*100, gradual_image_acc_percent=g['test_img_acc']*100,
            image_change_pp=(g['test_img_acc']-w['test_img_acc'])*100,
            warmup_patient_acc_percent=w['test_pat_acc']*100, gradual_patient_acc_percent=g['test_pat_acc']*100,
            patient_change_pp=(g['test_pat_acc']-w['test_pat_acc'])*100))
    return rows


def delta_table(runs):
    return table(['Mô hình', 'Loss Warmup → Gradual', 'Δ loss tương đối', 'Δ image acc (điểm %)', 'Δ patient acc (điểm %)'],
        [[d['model_name'], f"{d['warmup_loss']:.4f} → {d['gradual_loss']:.4f}", f"{d['loss_change_percent']:+.2f}%",
          f"{d['image_change_pp']:+.2f}", f"{d['patient_change_pp']:+.2f}"] for d in deltas(runs)])


def hyper_table(runs, strategy):
    rows = []
    for m in MODELS:
        r = runs[strategy, m]; c = r['config']
        rows.append([NAMES[m], f"{float(c['lr']):.1e}", f"{float(c['weight_decay']):.1e}", c['dropout'], c['batch_size'],
                     c.get('freeze_epochs', '4 epoch/pha'), c['epochs'], c['early_stop_patience']])
    return table(['Mô hình', 'LR head', 'Weight decay', 'Dropout', 'Batch', 'Warmup/chu kỳ', 'Epoch tối đa', 'Patience'], rows)


def write_freezing_reports(runs):
    common = '''Bài toán nhị phân benign/malignant; dùng cả 40X, 100X, 200X, 400X.
Nguồn số liệu là `summary.json` và `history.csv` đã lưu, không phải số ước lượng
trên hình. Checkpoint được chọn bằng validation patient accuracy cao nhất; khi
bằng nhau chọn validation loss thấp hơn. Test dùng checkpoint tốt nhất, không
mặc định dùng epoch cuối. Accuracy bệnh nhân được tính bằng trung bình xác suất
softmax các ảnh của bệnh nhân rồi argmax, không phải trung bình accuracy từng ảnh.

Split tham chiếu: 5.336 ảnh/56 bệnh nhân train, 1.291 ảnh/12 bệnh nhân validation,
1.282 ảnh/13 bệnh nhân test. Split ResNet gradual mới khớp danh sách filename/fold
của EVA02 Warmup. Các lượt không có parquet riêng được ghi rõ trong bảng kiểm kê.
'''
    warmup = '# Báo cáo 5 mô hình đóng băng theo epoch — Warmup\n\n' + common + '''
## Phương pháp và cấu hình

Khởi tạo backbone bằng trọng số ImageNet qua timm và head nhị phân mới.
Đóng băng backbone 1–3 epoch đầu, sau đó mở toàn bộ backbone; LR backbone bằng
0,1 lần LR head. AdamW, cosine annealing, gradient clipping 1,0, weighted random
sampling trên train; không dùng Macenko stain normalization trong nhóm này.
Số epoch thực chạy phụ thuộc early stopping, không đồng nghĩa số epoch tối đa.

''' + hyper_table(runs, 'warmup') + '''

CAFormer Warmup không có config.json gốc đi kèm; các siêu tham số trong bảng lấy
từ generator notebook, không được trình bày như một config gốc đã tải về.

## Kết quả test

''' + metrics_table(runs, 'warmup') + '''

## Nhận xét

ConvNeXt-Tiny có accuracy ảnh và bệnh nhân cao nhất trong nhóm Warmup: 88,07%
và 92,31%. MobileNetV4 có loss thấp nhất trong nhóm này: 0,4285. Không ghép loss
của một lượt và accuracy của lượt khác thành kết quả của một checkpoint.

## Đường cong đã lưu

'''
    gradual = '# Báo cáo 5 mô hình đóng băng theo lớp — Gradual Unfreezing\n\n' + common + '''
## Phạm vi cập nhật

Đã bổ sung ResNet-50 từ `notebooks/missing/missing_v1/gradual_resnet50/`.
Nhóm này hiện có đủ 5 kiến trúc đối ứng với nhóm Warmup; không còn thiếu ResNet.

## Lịch mở khóa thực tế

Mỗi pha dài 4 epoch: head ở 0–3, rồi mở thêm một nhóm ở 4, 8, 12, 16.
Các nhóm đã mở vẫn tiếp tục được train; optimizer AdamW và cosine được tạo lại
mỗi pha. LR head là LR cấu hình; backbone sâu → nông dùng hệ số 0,1; 0,01;
0,001; 0,001 (có sàn 0,001).

''' + table(['Mô hình', 'Các nhóm mở thêm tại epoch 4 → 8 → 12 → 16', 'Phần còn đóng băng sau lịch 20 epoch'], [
        ['ConvNeXt-Tiny', 'Stage 3 → 2 → 1 → 0', 'Stem; tham số ngoài các nhóm nếu có'],
        ['CAFormer-S18', 'Stage 3 → 2 → 1 → 0', 'Stem; tham số ngoài các nhóm nếu có'],
        ['MobileNetV4-Medium', 'Conv head → block 4 → block 3 → block 2', 'Stem, block 0–1'],
        ['EVA02-Tiny', 'FC Norm → blocks 9–11 → 6–8 → 3–5', 'Patch embedding, blocks 0–2, token/positional params ngoài nhóm'],
        ['ResNet-50', 'Layer 4 → 3 → 2 → layer 1 + conv1 + bn1', 'Không; complete_v1 bao phủ toàn bộ tham số'],
    ]) + '\n\n' + CAVEAT + '\n## Cấu hình\n\n' + hyper_table(runs, 'gradual') + '\n\n## Kết quả test\n\n' + metrics_table(runs, 'gradual') + '''

## ResNet-50 vừa bổ sung

Train đủ 20 epoch. `best.pt` được chọn tại **epoch 11**, validation patient accuracy
100% và validation loss 0,3618. Epoch 11 mới mở layer4/layer3; checkpoint tốt nhất
không phải checkpoint đã mở toàn bộ backbone ở pha cuối. Kết quả test: loss
0,5969, accuracy ảnh 69,03%, accuracy bệnh nhân 76,92% (10/13). Warmup tương ứng
là 0,5005; 77,38%; 76,92%. Gradual không cải thiện accuracy bệnh nhân ở lượt này,
accuracy ảnh thấp hơn 8,35 điểm phần trăm và loss cao hơn khoảng 19,26%.

## Đường cong đã lưu

'''
    for strategy, text in [('warmup', warmup), ('gradual', gradual)]:
        for m in MODELS:
            r = runs[strategy, m]
            figure = ROOT / 'results/figures_warmup_and_gradual' / f'{strategy}_{m}.png'
            figure.parent.mkdir(parents=True, exist_ok=True)
            shutil.copy2(r['folder'] / 'training_curves.png', figure)
            text += f"![{NAMES[m]} — {strategy}](./{figure.relative_to(ROOT).as_posix()})\n\n"
        text += '## Giới hạn\n\n' + LIMITS
        filename = f"BAO_CAO_5_MO_HINH_DONG_BANG_{'WARMUP' if strategy == 'warmup' else 'THEO_LOP'}.md"
        write(ROOT / filename, text)
    write(ROOT / 'BAO_CAO_4_MO_HINH_DONG_BANG_THEO_LOP.md', '''# Báo cáo gradual đã được cập nhật thành 5 mô hình

Đã bổ sung kết quả ResNet-50 (20 epoch, complete_v1). Đọc bản đầy đủ tại
[Báo cáo 5 mô hình đóng băng theo lớp](BAO_CAO_5_MO_HINH_DONG_BANG_THEO_LOP.md).
Đây là đường dẫn chuyển tiếp giữ tương thích với tên file cũ.
''')
    comparison = '# So sánh Warmup và Gradual Unfreezing trên 5 mô hình\n\n' + common + '''
## Kết quả Warmup

''' + metrics_table(runs, 'warmup') + '\n\n## Kết quả Gradual\n\n' + metrics_table(runs, 'gradual') + '''

## Chênh lệch (Gradual trừ Warmup)

Δ loss là thay đổi tương đối; Δ accuracy dùng điểm phần trăm, không phải phần trăm tương đối.

''' + delta_table(runs) + '''

![So sánh ba chỉ số test của đủ 5 mô hình](./notebooks/gradual_unfreezing/result/comparison_warmup_vs_gradual.png)

![Train/validation của đủ 5 mô hình](./notebooks/gradual_unfreezing/result/curves_comparison_all5.png)

## Diễn giải kết quả

Gradual có loss thấp hơn Warmup ở ConvNeXt và CAFormer; loss cao hơn ở MobileNetV4,
EVA02 và ResNet. Warmup có accuracy ảnh cao hơn gradual ở cả 5 kiến trúc. Accuracy
bệnh nhân giữ nguyên ở CAFormer, MobileNetV4 và ResNet; giảm một bệnh nhân ở
ConvNeXt và EVA02. Do đó dữ liệu không cho thấy một chiến lược tốt hơn trên mọi
chỉ số. ConvNeXt Warmup có accuracy ảnh/bệnh nhân cao nhất trong 10 lượt của nhóm
rút gọn, còn ConvNeXt gradual có loss thấp nhất; hai kết quả thuộc hai checkpoint.

Việc bổ sung ResNet hoàn tất ma trận 5 × 2 lượt. Đây không phải bằng chứng rằng
Swin, DeiT, MaxViT hoặc ConvNeXt V2 cần phải chạy thêm để nhóm 5 được hoàn chỉnh;
các mô hình đó thuộc phần mở rộng ngoài nhóm rút gọn đã chọn.

## Khác biệt giao thức cần ghi khi viết báo cáo

''' + CAVEAT + '''
Các lượt Warmup có số epoch thực chạy khác nhau (13–25), gradual đều 20 epoch.
Thiếu config gốc CAFormer Warmup; không có toàn bộ thông tin phiên bản thư viện,
phần cứng và nhiều seed cho mọi run. Không dùng thời gian train giữa các phiên
như phép đo tốc độ kiến trúc được kiểm soát. Các đường cong có dao động; không
mô tả chúng là đơn điệu tuyệt đối hay không còn gradient shock.

## Giới hạn và bước tiếp theo

''' + LIMITS + '''
Nếu nghiên cứu tiếp, cần thống nhất lịch/phần module đóng băng, ngân sách epoch,
seed và môi trường; sau đó lặp nhiều lần. Kết quả hiện có đủ để báo cáo các lượt
đã chạy và phân tích đánh đổi giữa accuracy và loss.
'''
    write(ROOT / 'BAO_CAO_SO_SANH_DONG_BANG.md', comparison)


def baseline_report():
    evals = {}
    rows = []
    for p in sorted((ROOT / 'results/comparison_4').glob('*/eval_test.json')):
        d = json.loads(p.read_text()); evals[p.parent.name] = d
        backbone, task, _ = p.parent.name.rsplit('_', 2)
        rows.append([backbone, task, f"{d['image_level']['accuracy']*100:.2f}%", f"{d['image_level']['macro_f1']*100:.2f}%",
                     f"{d['patient_level']['accuracy']*100:.2f}%", f"{d['patient_level']['macro_f1']*100:.2f}%"])
    text = '''# Đợt baseline: 4 checkpoint của ResNet-50 và EfficientNet-B3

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

''' + table(['Backbone', 'Task', 'Image acc', 'Image macro F1', 'Patient acc', 'Patient macro F1'], rows)
    mag_rows = []
    for name, d in evals.items():
        for part in d['per_magnification']:
            mag_rows.append([name, str(part['magnification'])+'X', part['n_images'], f"{part['image_acc']*100:.2f}%", f"{part['patient_acc']*100:.2f}%"])
    text += '\n\n## Kết quả theo độ phóng đại\n\n' + table(['Checkpoint', 'Phóng đại', 'Số ảnh', 'Image acc', 'Patient acc'], mag_rows)
    text += '\n\n## Ma trận nhầm lẫn\n\nHàng là nhãn thật, cột là nhãn dự đoán; thứ tự lớp lấy nguyên từ JSON.\n\n'
    for name, d in evals.items():
        text += f'### {name}\n\n'
        for level in ['image_level', 'patient_level']:
            part = d[level]
            text += f"{level}:\n\n" + table(['True / Pred'] + part['classes'], [[label] + values for label, values in zip(part['classes'], part['confusion_matrix'])]) + '\n\n'
    text += '''## Nhận xét và mối liên hệ với các đợt sau

EfficientNet-B3 binary có accuracy bệnh nhân 92,31%, cao hơn ResNet binary 84,62%
trong đợt baseline. Với subtype, ResNet có accuracy bệnh nhân 46,15%, EfficientNet
38,46%; kết quả subtype thấp hơn binary và cần được phân tích như bài toán riêng.
Đợt sau khảo sát kiến trúc mới và chọn 5 model binary để so sánh hai cách đóng băng.
Baseline ResNet binary, ResNet Warmup và ResNet gradual là ba lượt khác nhau.

''' + LIMITS
    write(ROOT / 'BAO_CAO_DANH_GIA_4_MO_HINH.md', text)
    return evals


def screening_report():
    records = [
        ('caformer_s18', 15, '100%', '95.3%', '~0.12'), ('convnext_tiny', 10, '100%', '94.8%', '~0.30'),
        ('swin_tiny', 9, '100%', '94.1%', '~0.13'), ('eva02_tiny', 16, '100%', '95.3%', '~0.15'),
        ('deit3_small', 11, '100%', '94.2%', '~0.18'), ('maxvit_tiny', 10, '85.7%', '82.3%', '~0.42'),
        ('convnextv2_tiny', 13, '75.0%', '77.0%', '~0.60'), ('resnet50', 11, '91.7%', '93.3%', '~0.16'),
    ]
    names = dict(NAMES, swin_tiny='Swin-Tiny', deit3_small='DeiT III-Small', maxvit_tiny='MaxViT-Tiny', convnextv2_tiny='ConvNeXt V2-Tiny')
    text = '''# Khảo sát ban đầu 8 kiến trúc trên BreaKHis

Đợt khảo sát gồm CAFormer-S18, ConvNeXt-Tiny, Swin-Tiny, EVA02-Tiny, DeiT III-Small,
MaxViT-Tiny, ConvNeXt V2-Tiny và ResNet-50. MobileNetV4-Medium được bổ sung khi chọn
nhóm 5 cho hai chiến lược; nó không thuộc tập khảo sát 8 ban đầu.

## Bằng chứng còn lưu và cách đọc số liệu

Thư mục `models/train_log_named/` lưu các biểu đồ train. Chưa thấy đủ history CSV,
config JSON hoặc test summary tương ứng cho từng run của đợt khảo sát. Bảng sau
là **bản chép từ báo cáo khảo sát cũ/biểu đồ**, đã làm tròn; không được coi là bảng
metrics thô hoặc kết quả test. EVA02 và ConvNeXt V2 có nhiều biểu đồ run; không đếm
mỗi run như một kiến trúc khác và không suy ra bảng này là trung bình nhiều seed.

''' + table(['Kiến trúc', 'Epoch ghi trong báo cáo cũ', 'Best val patient acc (đã làm tròn)', 'Best val image acc (đã làm tròn)', 'Min val loss (ước lượng)'],
            [[names[m], ep, pa, ia, loss] for m, ep, pa, ia, loss in records]) + '''

Báo cáo cũ ghi AdamW, LR cơ sở 3e-4, batch 32 (MaxViT 24), tối đa 30 epoch,
early-stop patience 8. Vì thiếu config gốc của từng run, đây là cấu hình được ghi
chép của giai đoạn khảo sát, chưa phải cấu hình được kiểm chứng cho từng biểu đồ.

## Chuyển sang nhóm rút gọn

Nhóm thực nghiệm tiếp theo chọn ConvNeXt, CAFormer, EVA02, ResNet và bổ sung
MobileNetV4, đại diện cho các kiểu backbone và quy mô khác nhau. Đây là quyết định
thiết kế thực nghiệm; không suy ra Swin/DeiT/MaxViT/ConvNeXt V2 luôn kém hơn ở mọi
cấu hình. Không ghép các validation accuracy khảo sát với test accuracy đợt đóng
băng để tạo một bảng xếp hạng chung.

Nhóm rút gọn hiện đã có đủ **5 Warmup + 5 Gradual**, sau khi bổ sung ResNet-50 gradual.
Bốn kiến trúc không chọn vào nhóm rút gọn không phải phần bắt buộc còn thiếu của
đối chiếu 5 × 2.

## Biểu đồ khảo sát gốc

![Khảo sát tám kiến trúc](./models/train_log_named/all_8_models_training_curves.png)

'''
    for p in sorted((ROOT / 'models/train_log_named').glob('curve_*.png')):
        text += f'![{p.stem}](./{p.relative_to(ROOT).as_posix()})\n\n'
    text += '''## Giới hạn

Giá trị validation làm tròn và thiếu log gốc chỉ phù hợp để mô tả quá trình lựa
chọn thực nghiệm. Không khẳng định nguyên nhân dao động là GRN, kiến trúc ViT hay
sốc gradient nếu chưa có phép đo/ablation tương ứng. Dùng các JSON của nhóm rút
gọn cho bảng kết quả test chính thức.
'''
    write(ROOT / 'BAO_CAO_KHAO_SAT_8_MO_HINH_CU.md', text)
    return records


def source_report():
    write(ROOT / 'NGUON_GOC_BAI_BAO_VA_PHUONG_PHAP.md', '''# Nguồn tham khảo và cách hiện thực trong dự án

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
''')


def inventory_report():
    rows = [[NAMES[m], 'Có', 'Có', 'Đủ cặp kết quả'] for m in MODELS]
    write(ROOT / 'KIEM_KE_MO_HINH_CON_THIEU.md', '''# Kiểm kê kết quả — đã hoàn tất nhóm 5 × 2

Cập nhật sau khi tải đủ bộ ResNet-50 gradual từ Colab. Hiện có **5 Warmup + 5
Gradual = 10 lượt**, không còn thiếu mô hình nào trong nhóm rút gọn hai chiến lược.

''' + table(['Kiến trúc', 'Warmup', 'Gradual', 'Trạng thái'], rows) + '''

ResNet gradual gốc nằm ở `notebooks/missing/missing_v1/gradual_resnet50/`: 20 epoch,
loss 0,5969, image accuracy 69,03%, patient accuracy 76,92%, phiên bản complete_v1.
Không cần chạy lại notebook bổ sung để hoàn thiện nhóm này.

## Phân biệt các đợt

1. Baseline: 2 kiến trúc ResNet/EfficientNet × 2 task = 4 checkpoint. Tên báo cáo
   baseline “4 mô hình” nói về đợt này, không phải gradual.
2. Khảo sát: 8 kiến trúc, có biểu đồ/log khảo sát. Không phải yêu cầu chạy cả 8
   với cả hai chiến lược.
3. Nhóm rút gọn: ConvNeXt, CAFormer, MobileNetV4, EVA02, ResNet; đủ 5 × 2.

Swin, DeiT III, MaxViT và ConvNeXt V2 không nằm trong nhóm rút gọn. Nếu chủ động
mở rộng cả 8 kiến trúc sang hai chiến lược thì đó là **8 lượt mở rộng tùy chọn**,
không gọi là phần còn thiếu của nhóm 5. Các tùy chọn trong notebook bổ sung ban đầu
được giữ để tái lập/mở rộng; trạng thái hiện tại phải lấy từ bảng này.

## Bộ hồ sơ dùng làm báo cáo

Mở [BAO_CAO_TONG_HOP/README.md](BAO_CAO_TONG_HOP/README.md).
Báo cáo gradual hiện hành là
[BAO_CAO_5_MO_HINH_DONG_BANG_THEO_LOP.md](BAO_CAO_5_MO_HINH_DONG_BANG_THEO_LOP.md).
Bản tên 4 cũ chỉ giữ làm đường dẫn chuyển tiếp. Đã ghi khác biệt legacy/complete_v1,
không sửa lịch cũ thành lịch mới trong dữ liệu gốc.
''')


def main_report(runs, evals):
    baseline_rows = []
    for name, d in evals.items():
        baseline_rows.append([name, f"{100*d['image_level']['accuracy']:.2f}%", f"{100*d['patient_level']['accuracy']:.2f}%",
                              f"{100*d['image_level']['macro_f1']:.2f}%", f"{100*d['patient_level']['macro_f1']:.2f}%"])
    return '''# Hồ sơ thực nghiệm BreaKHis từ đầu đến cuối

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

''' + table(['Tập', 'Ảnh', 'Bệnh nhân'], [['Train', 5336, 56], ['Validation', 1291, 12], ['Test', 1282, 13]]) + '''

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

''' + table(['Checkpoint', 'Image acc', 'Patient acc', 'Image macro F1', 'Patient macro F1'], baseline_rows) + '''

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

''' + metrics_table(runs, 'warmup') + '''

Chi tiết: [Warmup](tai_lieu/BAO_CAO_5_MO_HINH_DONG_BANG_WARMUP.md).

## 7. Chiến lược Gradual Unfreezing

Head train trong epoch 0–3; mở thêm nhóm từ sâu đến nông ở epoch 4/8/12/16, tạo lại
optimizer/scheduler mỗi pha. Dùng lịch trong unfreeze_schedule.json làm nguồn.

''' + CAVEAT + '\n' + metrics_table(runs, 'gradual') + '''

ResNet vừa bổ sung train 20 epoch nhưng best checkpoint ở epoch 11, trước pha
mở toàn bộ. Vì vậy, báo cáo đúng rằng lịch train mở đủ mạng, còn checkpoint test
được chọn ở thời điểm chỉ mở hai nhóm backbone sâu. Không đổi epoch tốt nhất sang
19 để làm lịch trông đầy đủ.
Chi tiết: [Gradual](tai_lieu/BAO_CAO_5_MO_HINH_DONG_BANG_THEO_LOP.md).

## 8. Đối chiếu kết quả hai chiến lược

''' + delta_table(runs) + '''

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

''' + LIMITS + '''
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
'''


def package(runs, evals):
    for name in ['tai_lieu', 'bang_so_lieu', 'hinh_anh', 'ket_qua_goc', 'ma_nguon']:
        (BUNDLE / name).mkdir(parents=True, exist_ok=True)
    docs = ['BAO_CAO_DANH_GIA_4_MO_HINH.md', 'BAO_CAO_KHAO_SAT_8_MO_HINH_CU.md',
            'BAO_CAO_5_MO_HINH_DONG_BANG_WARMUP.md', 'BAO_CAO_5_MO_HINH_DONG_BANG_THEO_LOP.md',
            'BAO_CAO_SO_SANH_DONG_BANG.md', 'NGUON_GOC_BAI_BAO_VA_PHUONG_PHAP.md',
            'SO_SANH_KIEN_TRUC_RESNET50_VS_EFFICIENTNET_B3.md']
    for name in docs:
        text = (ROOT / name).read_text()
        def rehome(match):
            label, target = match.groups()
            if target.startswith(('http:', 'https:', '#')):
                return match.group(0)
            path = (ROOT / target).resolve()
            if path.is_file() and path.suffix.lower() in ['.png', '.jpg', '.svg']:
                relative = path.relative_to(ROOT)
                dst = BUNDLE / 'hinh_anh' / relative
                dst.parent.mkdir(parents=True, exist_ok=True)
                shutil.copy2(path, dst)
                return f'[{label}](../hinh_anh/{relative.as_posix()})'
            return match.group(0)
        text = re.sub(r'\[([^\]]*)\]\(([^)]+)\)', rehome, text)
        write(BUNDLE / 'tai_lieu' / name, text)
    write(BUNDLE / 'BAO_CAO_TONG_HOP_TU_DAU_DEN_CUOI.md', main_report(runs, evals))
    pd.DataFrame(result_rows(runs)).to_csv(BUNDLE / 'bang_so_lieu/freezing_10_runs.csv', index=False)
    pd.DataFrame(deltas(runs)).to_csv(BUNDLE / 'bang_so_lieu/warmup_vs_gradual.csv', index=False)
    hp = []; provenance = []; checkpoint_index = []
    for (strategy, m), r in runs.items():
        tag = f'{strategy}_{m}'
        dest = BUNDLE / 'ket_qua_goc' / 'nhom_5' / tag
        dest.mkdir(parents=True, exist_ok=True)
        for source in r['folder'].iterdir():
            if source.suffix in ['.json', '.csv', '.png', '.parquet']:
                shutil.copy2(source, dest / source.name)
            if source.suffix == '.pt':
                checkpoint_index.append(dict(run=tag, checkpoint=source.name,
                    repo_path=source.relative_to(ROOT).as_posix(), size_bytes=source.stat().st_size))
        config = dict(r['config']); config.update(run=tag, config_source=r['config_source'])
        hp.append(config)
        provenance.append(dict(run=tag, source=r['folder'].relative_to(ROOT).as_posix(),
            copied_to=f'ket_qua_goc/nhom_5/{tag}', config_source=r['config_source'],
            schedule_version=r['version'], best_epoch_from_history=r['best_epoch'],
            test_summary='summary.json', history_file=r['history_file'].name))
        if not (r['folder'] / 'config.json').exists():
            write(dest / 'CONFIG_MISSING.md', 'Config JSON gốc không có. Siêu tham số trong hyperparameters.csv lấy từ template generator, không phải config run gốc.')
    pd.DataFrame(hp).to_csv(BUNDLE / 'bang_so_lieu/hyperparameters.csv', index=False)
    write(BUNDLE / 'bang_so_lieu/provenance.json', json.dumps(provenance, ensure_ascii=False, indent=2))
    for p in (ROOT / 'results/comparison_4').glob('*/eval_test*'):
        dest = BUNDLE / 'ket_qua_goc/baseline' / p.parent.name / p.name
        dest.parent.mkdir(parents=True, exist_ok=True)
        shutil.copy2(p, dest)
    shutil.copy2(ROOT / 'results/comparison_4/model_comparison.csv', BUNDLE / 'bang_so_lieu/baseline_4_checkpoints.csv')
    for p in (ROOT / 'models').glob('*_all/best.pt'):
        checkpoint_index.append(dict(run=p.parent.name, checkpoint=p.name, repo_path=p.relative_to(ROOT).as_posix(), size_bytes=p.stat().st_size))
    pd.DataFrame(checkpoint_index).to_csv(BUNDLE / 'bang_so_lieu/checkpoint_index.csv', index=False)
    # Independent split check for every saved run that actually has a parquet.
    ref = pd.read_parquet(ROOT / 'notebooks/5_selected_models/eva02_tiny/splits_seed42.parquet')
    expected = ref.set_index('filename')['__split__'].sort_index()
    audit = []
    for (strategy, m), r in runs.items():
        paths = list(r['folder'].glob('splits_seed*.parquet'))
        status = 'not_available'
        if paths:
            part = pd.read_parquet(paths[0])
            ids = [set(part.loc[part['__split__'] == fold, 'patient_id']) for fold in ['train', 'val', 'test']]
            assert all(not (ids[i] & ids[j]) for i in range(3) for j in range(i))
            assert not part.filename.duplicated().any()
            assert part.set_index('filename')['__split__'].sort_index().equals(expected)
            status = 'exact_match_no_patient_leakage'
        audit.append(dict(run=f'{strategy}_{m}', split_check=status, source=paths[0].relative_to(ROOT).as_posix() if paths else ''))
    pd.DataFrame(audit).to_csv(BUNDLE / 'bang_so_lieu/split_audit.csv', index=False)
    ref.groupby('__split__').agg(images=('filename','size'), patients=('patient_id','nunique')).to_csv(BUNDLE / 'bang_so_lieu/split_counts.csv')
    ref.drop(columns='path').to_csv(BUNDLE / 'bang_so_lieu/reference_split_by_filename.csv', index=False)
    ref.groupby(['binary', 'subtype', 'magnification']).size().rename('n_images').to_csv(BUNDLE / 'bang_so_lieu/dataset_counts.csv')
    for source in (ROOT / 'src').glob('*.py'):
        dest = BUNDLE / 'ma_nguon/src' / source.name
        dest.parent.mkdir(parents=True, exist_ok=True)
        shutil.copy2(source, dest)
    for name in ['report_results.py', 'build_report_bundle.py', 'generate_comparison_chart.py',
                 'generate_curves_comparison.py', 'generate_missing_colab.py', 'generate_gradual_notebooks.py', 'requirements.txt']:
        shutil.copy2(ROOT / name, BUNDLE / 'ma_nguon' / name)
    # Known-clean generated Colab file, with no credentials/output history.
    nb_source = ROOT / 'notebooks/colab_missing_freezing_models.ipynb'
    nb = json.loads(nb_source.read_text())
    for cell in nb['cells']:
        if cell['cell_type'] == 'code':
            cell['outputs'] = []; cell['execution_count'] = None
    write(BUNDLE / 'ma_nguon/colab_resnet50_gradual.ipynb', json.dumps(nb, ensure_ascii=False, indent=2))
    write(BUNDLE / 'ma_nguon/README.md', '''# Mã nguồn đi kèm hồ sơ

src/ là snapshot mã hiện tại; legacy và complete_v1 là hai đường chạy khác nhau.
Không gán snapshot này thành lịch sử phiên bản thư viện của các run cũ.
Notebook Colab bổ sung được giữ để tái lập ResNet; run đã hoàn tất, không cần chạy
lại để có đủ bảng kết quả. Notebook all_missing là lựa chọn mở rộng lịch sử.

Muốn dựng lại hồ sơ: chạy python3 breakhis/build_report_bundle.py trong repo gốc.
Các đường dẫn đầu vào là kết quả gốc trong repo, không phải các file checkpoint
trong gói này (gói không nhân bản trọng số). Các scripts báo cáo dùng pandas,
pyarrow, matplotlib, numpy. Không gọi script make_figures.py của paper/ cũ để
thay thế số liệu thực nghiệm.
''')
    write(BUNDLE / 'GHI_CHU_CAP_NHAT.md', '''# Ghi chú cập nhật và mức độ bằng chứng

- Bổ sung ResNet-50 gradual complete_v1: 20 epoch, best epoch 11; loss 0,596927,
  image accuracy 0,690328, patient accuracy 0,769231.
- Đủ 5 Warmup + 5 Gradual. Đổi báo cáo gradual hiện hành sang tên 5 mô hình;
  tên 4 cũ chỉ là đường dẫn chuyển tiếp. Baseline 4 checkpoint vẫn giữ đúng phạm vi.
- Biểu đồ so sánh test và đường cong toàn nhóm đọc từ JSON/CSV, không hardcode metrics.
- Ghi rõ lịch legacy không mở hết backbone; không sửa dữ liệu lịch cũ.
- Giữ kết quả ResNet/EVA02/MobileNet không cải thiện; bỏ khẳng định thắng tuyệt đối,
  cải thiện calibration, loại bỏ gradient shock và p-value không có phép kiểm định.
- Khảo sát 8: phần còn lưu là biểu đồ/ghi chép, các số validation làm tròn không
  được dùng như metrics test thô. CAFormer Warmup thiếu config gốc, dùng template
  chỉ để tham khảo cấu hình và ghi nguồn cụ thể.
- Sửa nguồn CAFormer thành MetaFormer Baselines for Vision, TPAMI 2024.
- Không dùng PDF/hình paper/ cũ làm kết quả thật: script nguồn công khai ghi đó
  là số liệu mô phỏng. Không dùng test marker ước lượng từ script phục dựng
  plot_training_curves.py để thay JSON đánh giá baseline.
- Gói có báo cáo, hình, bảng và kết quả gốc dung lượng nhỏ. Checkpoint .pt và data
  ảnh ở nguyên nơi cũ trong repo; checkpoint_index.csv có đường dẫn và kích thước.
- Chưa có prediction từng ảnh/BN cho nhóm 5 trong kết quả đã tải. Không tạo confusion
  matrix, F1, AUC hay sensitivity giả từ ba số tổng hợp summary. Prediction NPZ và
  ma trận nhầm lẫn chỉ có cho đợt baseline và đã được giữ lại.
- Chưa train hoặc đánh giá lại checkpoint trong lần cập nhật báo cáo này; chỉ
  tổng hợp kết quả đã chạy và kiểm tra tính nhất quán của log/split/file.
''')
    write(BUNDLE / 'README.md', '''# Bộ tài liệu làm báo cáo BreaKHis

**Hiện đã đủ 5 Warmup + 5 Gradual, có ResNet-50 gradual vừa tải về.**

Mở [BAO_CAO_TONG_HOP_TU_DAU_DEN_CUOI.md](BAO_CAO_TONG_HOP_TU_DAU_DEN_CUOI.md) trước.
Bản này trình bày từ dữ liệu → baseline → khảo sát 8 → chọn 5 → hai chiến lược
→ so sánh → thảo luận/giới hạn → nguồn số liệu, phù hợp làm nền để nhóm viết báo cáo.

## Đọc theo thứ tự

1. [Baseline: 4 checkpoint](tai_lieu/BAO_CAO_DANH_GIA_4_MO_HINH.md).
2. [Khảo sát 8 kiến trúc](tai_lieu/BAO_CAO_KHAO_SAT_8_MO_HINH_CU.md).
3. [Warmup: 5 mô hình](tai_lieu/BAO_CAO_5_MO_HINH_DONG_BANG_WARMUP.md).
4. [Gradual: 5 mô hình](tai_lieu/BAO_CAO_5_MO_HINH_DONG_BANG_THEO_LOP.md).
5. [So sánh hai chiến lược](tai_lieu/BAO_CAO_SO_SANH_DONG_BANG.md).
6. [Nguồn bài báo/phương pháp](tai_lieu/NGUON_GOC_BAI_BAO_VA_PHUONG_PHAP.md).
7. [Phụ lục kiến trúc baseline](tai_lieu/SO_SANH_KIEN_TRUC_RESNET50_VS_EFFICIENTNET_B3.md).

## Tra cứu để viết báo cáo

| Thư mục/file | Nội dung |
|---|---|
| tai_lieu/ | Các báo cáo đã cập nhật |
| bang_so_lieu/ | Metrics, chênh lệch, cấu hình, split, nguồn từng run |
| hinh_anh/ | Biểu đồ gốc và so sánh đủ 5 mô hình |
| ket_qua_goc/ | JSON/CSV/schedule/parquet/hình và prediction NPZ baseline |
| ma_nguon/ | Snapshot pipeline và scripts dựng báo cáo; notebook tái lập ResNet |
| GHI_CHU_CAP_NHAT.md | Thay đổi, giới hạn và phần chưa có dữ liệu |
| manifest_sha256.csv | Danh sách file và SHA-256 để kiểm tra gói |

Không sao chép trọng số/data ảnh vào gói viết báo cáo; xem checkpoint_index.csv
để tìm file .pt gốc trong repo. Gói và ZIP có thể chia sẻ độc lập để đọc tài liệu,
bảng và hình mà không cần môi trường train.

Phải ghi rõ **ResNet gradual complete_v1, bốn gradual khác legacy**. Không gộp
loss tốt nhất của một run với accuracy tốt nhất của run khác. Không dùng các
hình số liệu mô phỏng trong paper/ cũ cho kết quả thực nghiệm.

Các tài liệu/bảng/hình tổng hợp được tạo bởi build_report_bundle.py từ các nguồn
đã lưu; chỉnh nội dung báo cáo nên cập nhật script/template tương ứng nếu muốn
giữ khả năng dựng lại. Kết quả gốc trong repo không bị thay đổi.
''')
    # File hashes make copied evidence auditable; exclude the manifest itself.
    files = []
    for p in sorted(BUNDLE.rglob('*')):
        if p.is_file() and p.name != 'manifest_sha256.csv':
            files.append(dict(path=p.relative_to(BUNDLE).as_posix(), size_bytes=p.stat().st_size,
                              sha256=hashlib.sha256(p.read_bytes()).hexdigest()))
    pd.DataFrame(files).to_csv(BUNDLE / 'manifest_sha256.csv', index=False)
    archive = shutil.make_archive(str(BUNDLE), 'zip', root_dir=ROOT, base_dir=BUNDLE.name)
    print(f'Bundle: {BUNDLE}\nArchive: {archive}\nFiles: {len(files) + 1}')


def main():
    runs = load_runs()
    make_metric_chart(runs, GRADUAL_DIR / 'comparison_warmup_vs_gradual.png')
    make_curve_chart(runs, GRADUAL_DIR / 'curves_comparison_all5.png')
    make_curve_chart(runs, GRADUAL_DIR / 'curves_comparison_top2.png', ['convnext_tiny', 'caformer_s18'])
    write_freezing_reports(runs)
    evals = baseline_report()
    screening_report()
    source_report()
    inventory_report()
    package(runs, evals)


if __name__ == '__main__':
    main()
