#!/usr/bin/env python3
"""Build the complete Vietnamese joint report (BreaKHis + Route Stanford) from saved evidence."""
import json
import re
import shutil
from pathlib import Path

import numpy as np
import pandas as pd
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
from matplotlib.colors import ListedColormap
from matplotlib.patches import Patch
from docx import Document
from docx.shared import Cm, Pt, RGBColor
from docx.enum.text import WD_ALIGN_PARAGRAPH
from docx.enum.table import WD_TABLE_ALIGNMENT, WD_ROW_HEIGHT_RULE, WD_CELL_VERTICAL_ALIGNMENT
from docx.oxml import OxmlElement
from docx.oxml.ns import qn
from docx.opc.constants import RELATIONSHIP_TYPE as RT
from bo_sung_kien_truc import architecture_section, phase_section

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
DATA = ROOT / 'breakhis/BAO_CAO_TONG_HOP/bang_so_lieu'
MODELS = ['convnext_tiny', 'caformer_s18', 'mobilenetv4_medium', 'eva02_tiny', 'resnet50']
NAMES = dict(zip(MODELS, ['ConvNeXt-Tiny', 'CAFormer-S18', 'MobileNetV4-Medium', 'EVA02-Tiny', 'ResNet-50']))

PAPERS = [
    ('ResNet-50', 'Deep Residual Learning for Image Recognition [2]', 'arXiv 2015; CVPR 2016'),
    ('ConvNeXt-Tiny', 'A ConvNet for the 2020s [3]', 'CVPR 2022'),
    ('CAFormer-S18', 'MetaFormer Baselines for Vision [4]', 'arXiv 2022; TPAMI 2024'),
    ('EVA02-Tiny', 'EVA-02: A Visual Representation for Neon Genesis [5]', 'arXiv 2023; Image and Vision Computing 2024'),
    ('Swin-Tiny', 'Swin Transformer: Hierarchical Vision Transformer using Shifted Windows [6]', 'ICCV 2021'),
    ('DeiT III-Small', 'DeiT III: Revenge of the ViT [7]', 'ECCV 2022'),
    ('MaxViT-Tiny', 'MaxViT: Multi-Axis Vision Transformer [8]', 'ECCV 2022'),
    ('ConvNeXt V2-Tiny', 'ConvNeXt V2: Co-designing and Scaling ConvNets with Masked Autoencoders [9]', 'CVPR 2023'),
    ('MobileNetV4-Medium', 'MobileNetV4: Universal Models for the Mobile Ecosystem [10]', 'ECCV 2024'),
]
REFS = [
    ('F. A. Spanhol, L. S. Oliveira, C. Petitjean và L. Heutte. A Dataset for Breast Cancer Histopathological Image Classification. IEEE Transactions on Biomedical Engineering, 63(7), 1455–1462, 2016. DOI: 10.1109/TBME.2015.2496264; trang dữ liệu UFPR (truy cập ngày 07/11/2026):', 'https://web.inf.ufpr.br/vri/databases/breast-cancer-histopathological-database-breakhis/'),
    ('K. He, X. Zhang, S. Ren và J. Sun. Deep Residual Learning for Image Recognition. CVPR, 2016; bản arXiv 1512.03385 công bố năm 2015.', 'https://arxiv.org/abs/1512.03385'),
    ('Z. Liu và cộng sự. A ConvNet for the 2020s. CVPR, 2022.', 'https://arxiv.org/abs/2201.03545'),
    ('W. Yu và cộng sự. MetaFormer Baselines for Vision. IEEE Transactions on Pattern Analysis and Machine Intelligence, 46(2), 896–912, 2024. DOI: 10.1109/TPAMI.2023.3329173; bản arXiv 2210.13452 năm 2022.', 'https://arxiv.org/abs/2210.13452'),
    ('Y. Fang và cộng sự. EVA-02: A Visual Representation for Neon Genesis. Image and Vision Computing, 149, 105171, 2024. DOI: 10.1016/j.imavis.2024.105171; bản arXiv năm 2023.', 'https://arxiv.org/abs/2303.11331'),
    ('Z. Liu và cộng sự. Swin Transformer: Hierarchical Vision Transformer using Shifted Windows. ICCV, 2021.', 'https://arxiv.org/abs/2103.14030'),
    ('H. Touvron, M. Cord và H. Jégou. DeiT III: Revenge of the ViT. ECCV, 2022.', 'https://www.ecva.net/papers/eccv_2022/papers_ECCV/papers/136840509.pdf'),
    ('Z. Tu và cộng sự. MaxViT: Multi-Axis Vision Transformer. ECCV, 2022.', 'https://www.ecva.net/papers/eccv_2022/papers_ECCV/papers/136840453.pdf'),
    ('S. Woo và cộng sự. ConvNeXt V2: Co-designing and Scaling ConvNets with Masked Autoencoders. CVPR, 2023.', 'https://arxiv.org/abs/2301.00808'),
    ('D. Qin và cộng sự. MobileNetV4: Universal Models for the Mobile Ecosystem. ECCV, 2024.', 'https://www.ecva.net/papers/eccv_2024/papers_ECCV/papers/05647.pdf'),
    ('A. Kumar, A. Raghunathan, R. Jones, T. Ma và P. Liang. Fine-Tuning can Distort Pretrained Features and Underperform Out-of-Distribution. ICLR, 2022.', 'https://arxiv.org/abs/2202.10054'),
    ('J. Howard và S. Ruder. Universal Language Model Fine-tuning for Text Classification. ACL, 328–339, 2018. DOI: 10.18653/v1/P18-1031.', 'https://aclanthology.org/P18-1031/'),
    ('J. Yosinski, J. Clune, Y. Bengio và H. Lipson. How transferable are features in deep neural networks? NeurIPS, 2014.', 'https://arxiv.org/abs/1411.1792'),
    ('Stanford CS221. Route Planning, Spring 2025, bản đề ngày 14/04/2025. Bản HTML và mã bài tập được lưu trong repo của nhóm.', 'https://stanford-cs221.github.io/spring2025/assignments/route/index.html'),
]
FIGURES = [
    ('5.1', '05_01_ban_do_stanford.png', 'Bản đồ Stanford tổng thể', 'python3 CT239H/BAO_CAO_AI/chay_thuc_nghiem_stanford.py', 'Biểu diễn 8.193 nút, 19.284 cung có hướng, 14 địa danh landmark và các điểm dịch vụ.'),
    ('5.2', '05_02_grid_city.png', 'Sơ đồ Grid City', 'python3 CT239H/BAO_CAO_AI/chay_thuc_nghiem_stanford.py', 'Minh họa (0,0), đích (3,3) và chi phí bước đi tính tại trạng thái trước khi di chuyển.'),
    ('5.3', '05_03_trang_thai_waypoints.png', 'Sơ đồ trạng thái waypoint', 'python3 CT239H/BAO_CAO_AI/chay_thuc_nghiem_stanford.py', 'Minh họa (v,R) và phép loại các tag đã ghé; không áp đặt thứ tự waypoint.'),
    ('6.1', '06_01_duong_di_theo_tag.png', 'Tuyến theo tag ở cấu hình hiện tại', 'python3 CT239H/BAO_CAO_AI/chay_thuc_nghiem_stanford.py', 'Điểm đầu Gates (5060846126), đích Hoover Tower (6477408381), chi phí 672,76 m.'),
    ('6.2', '06_02_kich_ban_thao_luan_mo_hinh.png', 'Kịch bản thảo luận giới hạn mô hình hóa', 'python3 CT239H/BAO_CAO_AI/chay_thuc_nghiem_stanford.py', 'Phân tích truy vấn amenity=parking_entrance (qua cọc chắn 5553140614) và amenity=food.'),
    ('6.3', '06_03_duong_di_waypoints.png', 'Tuyến ghé hai waypoint', 'python3 CT239H/BAO_CAO_AI/chay_thuc_nghiem_stanford.py', 'Thứ tự tối ưu: Gates → Oval → Memorial Church → Hoover Tower (1.274,26 m).'),
    ('6.4', '06_04_so_sanh_ucs_straightline.png', 'So sánh không gian duyệt UCS và A* StraightLine', 'python3 CT239H/BAO_CAO_AI/chay_thuc_nghiem_stanford.py', 'Đối chiếu 1.879 trạng thái của UCS với 175 trạng thái của A* StraightLine.'),
    ('6.5', '06_05_so_sanh_ucs_nowaypoints.png', 'So sánh không gian duyệt và thời gian UCS vs A* NoWaypoints', 'python3 CT239H/BAO_CAO_AI/chay_thuc_nghiem_stanford.py', 'Đối chiếu 12.209 vs 2.692 trạng thái và tách thời gian tiền xử lý khỏi thời gian tìm kiếm.'),
    ('6.6', '06_06_so_trang_thai_mo_rong.png', 'Biểu đồ số trạng thái mở rộng', 'python3 CT239H/BAO_CAO_AI/chay_thuc_nghiem_stanford.py', 'Tách riêng hai kịch bản có không gian trạng thái khác nhau.'),
    ('6.7', '06_07_ket_qua_grader.png', 'Kết quả kiểm thử tự động grader.py', 'python3 CT239H/BAO_CAO_AI/chay_thuc_nghiem_stanford.py', 'Tổng hợp 36 ca kiểm thử: 21/21 ca basic đạt 15,5/15,5 điểm và 13/13 ca hidden dưới ngưỡng timeout.'),
]


def vn_dec(val, fmt_str):
    return format(val, fmt_str).replace('.', ',')


def vn_num(val, decimals=2):
    s = f'{val:,.{decimals}f}'
    return s.replace(',', 'X').replace('.', ',').replace('X', '.')


def vn_int(val):
    return f'{int(val):,}'.replace(',', '.')


def mdtable(headers, rows):
    return '\n'.join(
        ['| ' + ' | '.join(headers) + ' |', '| ' + ' | '.join(['---'] * len(headers)) + ' |']
        + ['| ' + ' | '.join(map(str, r)) + ' |' for r in rows]
    )


def build_stanford_tables():
    perf_df = pd.read_csv(HERE / 'bang_so_lieu/stanford_hieu_nang.csv')
    prows = []
    for r in perf_df.itertuples():
        init_ms = f'{vn_dec(r.init_time_mean_s * 1000, ".2f")} ± {vn_dec(r.init_time_std_s * 1000, ".2f")}' if r.init_time_mean_s > 0 else '0,00'
        srch_ms = f'{vn_dec(r.search_time_mean_s * 1000, ".2f")} ± {vn_dec(r.search_time_std_s * 1000, ".2f")}'
        tot_ms = f'{vn_dec(r.total_time_mean_s * 1000, ".2f")} ± {vn_dec(r.total_time_std_s * 1000, ".2f")}'
        prows.append([
            r.scenario,
            r.algorithm,
            vn_num(r.cost_m, 2),
            f'{vn_int(r.states_explored)} ({vn_int(r.unique_locations)} vị trí)',
            init_ms,
            srch_ms,
            tot_ms,
        ])
    perf_tbl = mdtable(
        ['Kịch bản', 'Thuật toán', 'Chi phí gốc (m)', 'Trạng thái mở rộng', 'Khởi tạo h (ms)', 'Tìm kiếm (ms)', 'Tổng thời gian (ms)'],
        prows,
    )

    grader_df = pd.read_csv(HERE / 'bang_so_lieu/stanford_kiem_thu.csv')
    assert len(grader_df) == 36
    grows = [
        [
            'ShortestPathProblem (2a, 2b)',
            'Trạng thái đầu, nhiều vị trí mang nhãn đích, sinh cạnh hợp lệ và tuyến Stanford (672,76 m)',
            'Đạt 5/5 ca basic (2,5/2,5 điểm); 1/1 ca custom hợp lệ; 3/3 ca hidden hoàn tất ≤ 0,16 s (giới hạn 1 s)',
        ],
        [
            'WaypointsShortestPathProblem (3a, 3c)',
            'Nhãn tại điểm đầu, một nút thỏa nhiều nhãn, đủ waypoint trước đích và tuyến 2 waypoint (1.274,26 m)',
            'Đạt 7/7 ca basic (4,0/4,0 điểm); 1/1 ca custom hợp lệ; 4/4 ca hidden hoàn tất ≤ 1,41 s (giới hạn 3–5 s)',
        ],
        [
            'aStarReduction (4a)',
            'Biến đổi chi phí cạnh c′ = c + h(s′) − h(s) và giữ nguyên điều kiện đích trên lưới và bản đồ Stanford',
            'Đạt 3/3 ca basic (3,0/3,0 điểm); 1/1 ca hidden hoàn tất 0,15 s (giới hạn 2 s)',
        ],
        [
            'Heuristics: StraightLine & NoWaypoints (4b, 4c)',
            'Giá trị bằng 0 tại đích, tiền tính khoảng cách ngược từ đỉnh giả END và chạy A* trên bản đồ Stanford',
            'Đạt 6/6 ca basic (6,0/6,0 điểm); 5/5 ca hidden hoàn tất ≤ 1,15 s (giới hạn 1–10 s)',
        ],
    ]
    grader_tbl = mdtable(['Nhóm thành phần', 'Nội dung kiểm chứng', 'Kết quả thực tế từ grader.py'], grows)
    return perf_tbl, grader_tbl


def resolved_text():
    metrics = pd.read_csv(DATA / 'freezing_10_runs.csv')
    hp = pd.read_csv(DATA / 'hyperparameters.csv')
    delta = pd.read_csv(DATA / 'warmup_vs_gradual.csv')
    s = (HERE / 'NOI_DUNG_BAO_CAO.md').read_text(encoding='utf-8')
    s = s.replace('{{MODEL_PAPERS}}', mdtable(['Mô hình', 'Bài báo gốc', 'Mốc công bố'], PAPERS))
    s = s.replace('{{MODEL_ARCHITECTURES}}', architecture_section())
    s = s.replace('{{PHASE_PARAMETER_COUNTS}}', phase_section())

    hrows = []
    for m in MODELS:
        r = hp[hp.run == f'warmup_{m}'].iloc[0]
        hrows.append([
            NAMES[m],
            vn_dec(r.lr, '.1e'),
            vn_dec(r.weight_decay, '.1e'),
            vn_dec(r.dropout, 'g'),
            int(r.batch_size),
            int(r.freeze_epochs),
            int(r.epochs),
            int(r.early_stop_patience),
        ])
    s = s.replace('{{HYPERPARAMETERS}}', mdtable(['Model', 'LR head', 'WD', 'Dropout', 'Batch', 'Epoch đóng băng', 'Epoch tối đa', 'Patience'], hrows))

    for strategy, marker in [('warmup', '{{WARMUP_RESULTS}}'), ('gradual', '{{GRADUAL_RESULTS}}')]:
        rows = []
        for m in MODELS:
            r = metrics[(metrics.model == m) & (metrics.strategy == strategy)].iloc[0]
            rows.append([
                NAMES[m],
                vn_dec(r.test_loss, '.4f'),
                f"{vn_dec(r.test_img_acc * 100, '.2f')}%",
                f"{vn_dec(r.test_pat_acc * 100, '.2f')}% ({round(r.test_pat_acc * 13)}/13)",
                int(r.epochs_run),
                int(r.best_epoch),
            ])
        s = s.replace(marker, mdtable(['Model', 'Test loss', 'Accuracy ảnh', 'Accuracy bệnh nhân', 'Epoch chạy', 'Best epoch (từ 0)'], rows))

    s = s.replace(
        '{{DELTAS}}',
        mdtable(
            ['Model', 'Δ loss tương đối', 'Δ accuracy ảnh (điểm %)', 'Δ accuracy bệnh nhân (điểm %)'],
            [
                [
                    r.model_name,
                    f"{vn_dec(r.loss_change_percent, '+.2f')}%",
                    vn_dec(r.image_change_pp, '+.2f'),
                    vn_dec(r.patient_change_pp, '+.2f'),
                ]
                for r in delta.itertuples()
            ],
        ),
    )

    screen = [
        ('CAFormer-S18', 15, '100%', '95,3%', '≈0,12'),
        ('ConvNeXt-Tiny', 10, '100%', '94,8%', '≈0,30'),
        ('Swin-Tiny', 9, '100%', '94,1%', '≈0,13'),
        ('EVA02-Tiny', 16, '100%', '95,3%', '≈0,15'),
        ('DeiT III-Small', 11, '100%', '94,2%', '≈0,18'),
        ('MaxViT-Tiny', 10, '85,7%', '82,3%', '≈0,42'),
        ('ConvNeXt V2-Tiny', 13, '75,0%', '77,0%', '≈0,60'),
        ('ResNet-50', 11, '91,7%', '93,3%', '≈0,16'),
    ]
    s = s.replace('{{SCREENING}}', mdtable(['Model', 'Epoch ghi chép', 'Best val bệnh nhân', 'Best val ảnh', 'Min val loss ước lượng'], screen))

    perf_tbl, grader_tbl = build_stanford_tables()
    s = s.replace('{{STANFORD_PERF_TABLE}}', perf_tbl)
    s = s.replace('{{STANFORD_GRADER_TABLE}}', grader_tbl)

    refs = '\n\n'.join(f'[{i}] {text} {url}' for i, (text, url) in enumerate(REFS, 1))
    s = s.replace('{{REFERENCES}}', refs)
    assert '{{' not in s

    # Write clean readable Markdown with resolved image/table tags
    md_out = re.sub(
        r'^\[\[BANG:([^|]+)\|(.+)\]\]$',
        r'**Bảng \1.** \2\n',
        s,
        flags=re.M,
    )
    md_out = re.sub(
        r'^\[\[HINH:([^|]+)\|([^|]+)\|(.+)\]\]$',
        r'![Hình \1. \3](hinh_stanford/\2)',
        md_out,
        flags=re.M,
    )
    (HERE / 'BAN_NHAP_BAO_CAO_AI.md').write_text(md_out, encoding='utf-8')

    dest = HERE / 'bang_so_lieu'
    dest.mkdir(exist_ok=True)
    for old, new in [
        ('freezing_10_runs.csv', 'nguon_10_luot.csv'),
        ('warmup_vs_gradual.csv', 'so_sanh_dong_bang.csv'),
        ('hyperparameters.csv', 'sieu_tham_so.csv'),
        ('split_audit.csv', 'kiem_tra_split.csv'),
    ]:
        shutil.copy2(DATA / old, dest / new)
    pd.DataFrame([dict(model=m, paper=p, publication=y) for m, p, y in PAPERS]).to_csv(dest / 'bai_bao_mo_hinh.csv', index=False)
    return s, metrics


def make_figures(metrics):
    out = HERE / 'hinh_breakhis'
    out.mkdir(exist_ok=True)
    plt.rcParams.update({'font.family': 'DejaVu Sans', 'font.size': 11})

    screen_names = ['CAFormer-S18', 'ConvNeXt-Tiny', 'Swin-Tiny', 'EVA02-Tiny', 'DeiT III-Small', 'MaxViT-Tiny', 'ConvNeXt V2-Tiny', 'ResNet-50']
    fig, axes = plt.subplots(1, 2, figsize=(11, 6.5), layout='constrained')
    for ax, values, title in zip(
        axes,
        [[100, 100, 100, 100, 100, 85.7, 75, 91.7], [95.3, 94.8, 94.1, 95.3, 94.2, 82.3, 77, 93.3]],
        ['Accuracy bệnh nhân validation (%)', 'Accuracy ảnh validation (%)'],
    ):
        bars = ax.barh(np.arange(8), values, color='#2563eb')
        ax.set_yticks(range(8), screen_names)
        ax.invert_yaxis()
        ax.set_xlim(0, 112)
        ax.set_title(title, fontsize=11)
        ax.bar_label(bars, labels=[vn_dec(v, '.1f') for v in values], padding=3, fontsize=10)
        ax.grid(axis='x', alpha=.2)
        ax.set_axisbelow(True)
    fig.suptitle('Khảo sát tám kiến trúc — các giá trị tốt nhất được ghi chép, đã làm tròn', fontsize=12)
    fig.savefig(out / 'khao_sat_8_mo_hinh.png', dpi=180)
    plt.close(fig)

    fig, axes = plt.subplots(3, 1, figsize=(9.2, 11), layout='constrained')
    x = np.arange(5)
    for ax, key, title, scale in zip(
        axes,
        ['test_loss', 'test_img_acc', 'test_pat_acc'],
        ['Hàm mất mát trên tập test', 'Độ chính xác ảnh trên tập test (%)', 'Độ chính xác bệnh nhân trên tập test (%)'],
        [1, 100, 100],
    ):
        for off, st, color, label in [(-.19, 'warmup', '#2563eb', 'Warmup'), (.19, 'gradual', '#15803d', 'Mở khóa dần')]:
            vals = [metrics[(metrics.model == m) & (metrics.strategy == st)].iloc[0][key] * scale for m in MODELS]
            bars = ax.bar(x + off, vals, .38, color=color, label=label)
            fmt_s = '.3f' if scale == 1 else '.2f'
            ax.bar_label(bars, labels=[vn_dec(v, fmt_s) for v in vals], padding=3, fontsize=9.8)
        ax.set_xticks(x, [NAMES[m].replace('-Medium', '-M') for m in MODELS], rotation=12)
        ax.set_ylim(0, .73 if scale == 1 else 108)
        ax.set_title(title)
        ax.legend(fontsize=10)
        ax.grid(axis='y', alpha=.2)
        ax.set_axisbelow(True)
    fig.suptitle('Hai chiến lược trên năm mô hình\nResNet gradual: complete_v1; bốn gradual khác: legacy', fontsize=12)
    fig.savefig(out / 'so_sanh_5_mo_hinh.png', dpi=180)
    plt.close(fig)

    fig, axes = plt.subplots(5, 2, figsize=(11, 13), layout='constrained')
    for row, m in enumerate(MODELS):
        for strategy, color, label in [('warmup', '#2563eb', 'Warmup'), ('gradual', '#15803d', 'Mở khóa dần')]:
            r = metrics[(metrics.model == m) & (metrics.strategy == strategy)].iloc[0]
            files = list((ROOT / 'breakhis' / r.source).glob('history*.csv'))
            assert len(files) == 1
            h = pd.read_csv(files[0])
            for col, key, title, scale in [(0, 'val_loss', 'Loss validation', 1), (1, 'val_img_acc', 'Accuracy ảnh validation (%)', 100)]:
                ax = axes[row, col]
                ax.plot(h.epoch, h[key] * scale, color=color, label=label)
                if strategy == 'gradual':
                    for ep in [4, 8, 12, 16]:
                        ax.axvline(ep, color='gray', ls=':', alpha=.4)
                ax.set_title(NAMES[m] + ' — ' + title, fontsize=11)
                ax.set_xlabel('Epoch (từ 0)')
                ax.grid(alpha=.2)
                ax.legend(fontsize=9)
                if scale == 100:
                    ax.set_ylim(0, 105)
    fig.savefig(out / 'duong_cong_5_mo_hinh.png', dpi=160)
    plt.close(fig)

    fig, axes = plt.subplots(2, 1, figsize=(11, 5.5), layout='constrained')
    epochs = np.arange(20)
    for ax, strategy, title in zip(
        axes,
        ['warmup', 'gradual'],
        ['ResNet Warmup: mở từ epoch 1; run dừng sớm sau 13 epoch', 'ResNet mở khóa dần complete_v1: mở nhóm ở epoch 4, 8, 12, 16'],
    ):
        mask = np.ones((5, 20), dtype=float)
        for row in range(1, 5):
            mask[row] = epochs >= (1 if strategy == 'warmup' else row * 4)
        run_epochs = int(metrics[(metrics.model == 'resnet50') & (metrics.strategy == strategy)].iloc[0].epochs_run)
        mask[:, run_epochs:] = np.nan
        cmap = ListedColormap(['#e2e8f0', '#2563eb'])
        cmap.set_bad('#ffffff')
        ax.imshow(mask, aspect='auto', interpolation='nearest', cmap=cmap, vmin=0, vmax=1)
        ax.set_yticks(range(5), ['Head', 'Layer 4', 'Layer 3', 'Layer 2', 'Layer 1 + stem'])
        ax.set_xticks(range(20))
        ax.set_xlabel('Epoch (từ 0)')
        ax.set_title(title, fontsize=11)
        ax.set_xticks(np.arange(-.5, 20, 1), minor=True)
        ax.set_yticks(np.arange(-.5, 5, 1), minor=True)
        ax.grid(which='minor', color='white', lw=.7)
        ax.tick_params(which='minor', length=0)
    fig.legend(
        handles=[
            Patch(color='#e2e8f0', label='Giữ cố định tham số'),
            Patch(color='#2563eb', label='Cho phép cập nhật tham số'),
            Patch(facecolor='white', edgecolor='gray', label='Ngoài lượt train'),
        ],
        loc='outside lower center',
        ncol=3,
    )
    fig.savefig(out / 'lich_dong_bang_resnet.png', dpi=180)
    plt.close(fig)


def set_font(run, size=13, bold=None, color=None):
    run.font.name = 'Times New Roman'
    run.font.size = Pt(size)
    run._element.get_or_add_rPr().rFonts.set(qn('w:eastAsia'), 'Times New Roman')
    if bold is not None:
        run.bold = bold
    if color:
        run.font.color.rgb = RGBColor.from_string(color)


def add_link(p, label, url):
    rel = p.part.relate_to(url, RT.HYPERLINK, is_external=True)
    h = OxmlElement('w:hyperlink')
    h.set(qn('r:id'), rel)
    r = OxmlElement('w:r')
    pr = OxmlElement('w:rPr')
    col = OxmlElement('w:color')
    col.set(qn('w:val'), '1D4ED8')
    pr.append(col)
    fonts = OxmlElement('w:rFonts')
    fonts.set(qn('w:ascii'), 'Times New Roman')
    fonts.set(qn('w:hAnsi'), 'Times New Roman')
    pr.append(fonts)
    r.append(pr)
    t = OxmlElement('w:t')
    t.text = label
    r.append(t)
    h.append(r)
    p._p.append(h)


def add_text(p, text):
    for part in re.split(r'(https?://\S+)', text):
        if part.startswith(('http://', 'https://')):
            add_link(p, part, part)
        elif part:
            set_font(p.add_run(part))


def set_cell(cell, text, header=False, small=False):
    p = cell.paragraphs[0]
    p.paragraph_format.space_after = Pt(3)
    p.paragraph_format.space_before = Pt(3)
    p.paragraph_format.line_spacing = 1.05
    set_font(p.add_run(text), 10.0 if small else 11, bold=header)
    cell.vertical_alignment = WD_CELL_VERTICAL_ALIGNMENT.CENTER
    if header:
        shading = OxmlElement('w:shd')
        shading.set(qn('w:fill'), 'E8EEF5')
        cell._tc.get_or_add_tcPr().append(shading)


def add_table_caption(doc, number, caption):
    p = doc.add_paragraph(style='Caption')
    p.alignment = WD_ALIGN_PARAGRAPH.CENTER
    p.paragraph_format.keep_with_next = True
    p.paragraph_format.space_before = Pt(6)
    p.paragraph_format.space_after = Pt(4)
    set_font(p.add_run(f'Bảng {number}. '), 11, bold=True)
    set_font(p.add_run(caption), 11, bold=False)


def add_table(doc, lines):
    rows = [[c.strip() for c in line.strip().strip('|').split('|')] for line in lines]
    rows = [row for row in rows if not all(re.fullmatch(r':?-+:?', c) for c in row)]
    n = len(rows[0])
    t = doc.add_table(rows=0, cols=n)
    t.style = 'Table Grid'
    t.alignment = WD_TABLE_ALIGNMENT.CENTER
    for i, values in enumerate(rows):
        row = t.add_row()
        trPr = row._tr.get_or_add_trPr()
        keep = OxmlElement('w:cantSplit')
        trPr.append(keep)
        if i == 0:
            repeat = OxmlElement('w:tblHeader')
            trPr.append(repeat)
        for c, value in zip(row.cells, values):
            set_cell(c, value, i == 0, n >= 6)
    doc.add_paragraph()


def add_placeholder(doc, number, filename, caption):
    path = HERE / 'hinh_stanford' / filename
    if path.is_file():
        add_image(doc, path, caption=f'Hình {number}. {caption}')
        return
    t = doc.add_table(rows=1, cols=1)
    t.style = 'Table Grid'
    t.alignment = WD_TABLE_ALIGNMENT.CENTER
    row = t.rows[0]
    row.height = Cm(3.8)
    row.height_rule = WD_ROW_HEIGHT_RULE.AT_LEAST
    cell = row.cells[0]
    cell.vertical_alignment = WD_CELL_VERTICAL_ALIGNMENT.CENTER
    p = cell.paragraphs[0]
    p.alignment = WD_ALIGN_PARAGRAPH.CENTER
    set_font(p.add_run(f'[CHÈN HÌNH {number} TẠI ĐÂY]\n{filename}'), 11, color='64748B')
    p = doc.add_paragraph(f'Hình {number}. {caption}', style='Caption')
    p.alignment = WD_ALIGN_PARAGRAPH.CENTER
    p.paragraph_format.keep_with_next = False
    for run in p.runs:
        set_font(run, 11)


def add_image(doc, path, caption):
    from PIL import Image
    with Image.open(path) as im:
        w, h = im.size
    width = min(14.8, 17.5 * w / h)
    p = doc.add_paragraph()
    p.alignment = WD_ALIGN_PARAGRAPH.CENTER
    p.paragraph_format.keep_with_next = True
    p.add_run().add_picture(str(path), width=Cm(width))
    p = doc.add_paragraph(caption, style='Caption')
    p.alignment = WD_ALIGN_PARAGRAPH.CENTER
    for run in p.runs:
        set_font(run, 11)


def word_report(text):
    doc = Document()
    sec = doc.sections[0]
    sec.page_width = Cm(21)
    sec.page_height = Cm(29.7)
    sec.top_margin = Cm(2.5)
    sec.bottom_margin = Cm(2.5)
    sec.left_margin = Cm(3.5)
    sec.right_margin = Cm(2)
    normal = doc.styles['Normal']
    normal.font.name = 'Times New Roman'
    normal.font.size = Pt(13)
    normal.paragraph_format.line_spacing = 1.15
    normal.paragraph_format.space_after = Pt(6)
    normal.paragraph_format.alignment = WD_ALIGN_PARAGRAPH.JUSTIFY
    for sty, size in [('Heading 1', 15), ('Heading 2', 13), ('Heading 3', 13), ('Caption', 11)]:
        st = doc.styles[sty]
        st.font.name = 'Times New Roman'
        st.font.size = Pt(size)
        st.font.color.rgb = RGBColor(0, 0, 0)
        if sty.startswith('Heading'):
            st.font.bold = True
            st.paragraph_format.keep_with_next = True
    settings = doc.settings.element
    update = OxmlElement('w:updateFields')
    update.set(qn('w:val'), 'true')
    settings.append(update)

    p = sec.footer.paragraphs[0]
    p.alignment = WD_ALIGN_PARAGRAPH.CENTER
    fld = OxmlElement('w:fldSimple')
    fld.set(qn('w:instr'), 'PAGE')
    p._p.append(fld)

    header = sec.header.paragraphs[0]
    header.alignment = WD_ALIGN_PARAGRAPH.RIGHT
    set_font(header.add_run('CT223H • Báo cáo Nền tảng Trí tuệ nhân tạo'), 9, color='64748B')

    cover_titles = [
        ('TRƯỜNG ĐẠI HỌC CẦN THƠ', 13, 4),
        ('TRƯỜNG CÔNG NGHỆ THÔNG TIN VÀ TRUYỀN THÔNG', 13, 36),
        ('BÁO CÁO ĐỒ ÁN MÔN HỌC', 18, 12),
        ('NỀN TẢNG TRÍ TUỆ NHÂN TẠO (CT223H)', 16, 18),
        ('Phân loại ảnh mô bệnh học tuyến vú BreaKHis\nvà tìm đường thông minh trên bản đồ Stanford', 14, 36),
    ]
    for text_, size, sp_after in cover_titles:
        p = doc.add_paragraph()
        p.alignment = WD_ALIGN_PARAGRAPH.CENTER
        p.paragraph_format.space_after = Pt(sp_after)
        set_font(p.add_run(text_), size, bold=True)

    for text_ in [
        'Giảng viên hướng dẫn: [Điền tên giảng viên]',
        'Nhóm thực hiện: Nhóm 02',
        'Sinh viên thực hiện: Cao Tường Hưng — MSSV: B2303873',
        'Cần Thơ, Học kỳ 1 — Năm học 2026–2027',
    ]:
        p = doc.add_paragraph()
        p.alignment = WD_ALIGN_PARAGRAPH.CENTER
        p.paragraph_format.space_after = Pt(8)
        add_text(p, text_)

    doc.add_page_break()
    p = doc.add_paragraph('MỤC LỤC', style='Heading 1')
    p = doc.add_paragraph()
    field = OxmlElement('w:fldSimple')
    field.set(qn('w:instr'), 'TOC \\o "1-3" \\h \\z \\u')
    p._p.append(field)
    p = doc.add_paragraph('Mở bằng Microsoft Word và chọn Update Field (F9) để tự động cập nhật số trang mục lục.')
    p.paragraph_format.space_after = Pt(12)

    p_fig_hd = doc.add_heading('DANH MỤC HÌNH', 1)
    for run in p_fig_hd.runs:
        set_font(run, 15, bold=True)
    for line in text.splitlines():
        m = re.fullmatch(r'\[\[HINH:([^|]+)\|([^|]+)\|(.+)\]\]', line)
        img = re.fullmatch(r'!\[(.+)\]\((.+)\)', line)
        if m:
            add_text(doc.add_paragraph(), f'Hình {m[1]}. {m[3]}')
        elif img:
            add_text(doc.add_paragraph(), img[1])

    p_tbl_hd = doc.add_heading('DANH MỤC BẢNG', 1)
    for run in p_tbl_hd.runs:
        set_font(run, 15, bold=True)
    for line in text.splitlines():
        tb = re.fullmatch(r'\[\[BANG:([^|]+)\|(.+)\]\]', line.strip())
        if tb:
            add_text(doc.add_paragraph(), f'Bảng {tb[1]}. {tb[2]}')

    doc.add_page_break()
    lines = text.splitlines()
    i = 0
    while i < len(lines):
        line = lines[i].strip()
        if not line:
            i += 1
            continue
        if line.startswith('# '):
            title = line[2:]
            if title.startswith(('CHƯƠNG', 'TÀI LIỆU', 'PHỤ LỤC')):
                doc.add_page_break()
            p = doc.add_heading(title, 1)
            for run in p.runs:
                set_font(run, 15, bold=True)
        elif line.startswith('## '):
            p = doc.add_heading(line[3:], 2)
            for run in p.runs:
                set_font(run, 13, bold=True)
        elif line.startswith('### '):
            p = doc.add_heading(line[4:], 3)
            for run in p.runs:
                set_font(run, 13, bold=True)
        elif (tb := re.fullmatch(r'\[\[BANG:([^|]+)\|(.+)\]\]', line)):
            add_table_caption(doc, tb[1], tb[2])
        elif line.startswith('|'):
            block = []
            while i < len(lines) and lines[i].strip().startswith('|'):
                block.append(lines[i].strip())
                i += 1
            add_table(doc, block)
            continue
        elif (m := re.fullmatch(r'\[\[HINH:([^|]+)\|([^|]+)\|(.+)\]\]', line)):
            add_placeholder(doc, *m.groups())
        elif (m := re.fullmatch(r'!\[(.+)\]\((.+)\)', line)):
            add_image(doc, HERE / m[2], m[1])
        else:
            p = doc.add_paragraph()
            add_text(p, line)
            if line.startswith('[ĐIỀN'):
                for run in p.runs:
                    run.font.color.rgb = RGBColor.from_string('64748B')
        i += 1

    doc.core_properties.title = 'Báo cáo Nền tảng Trí tuệ nhân tạo: BreaKHis và Route Stanford'
    doc.core_properties.subject = 'Phân loại lành tính/ác tính; tìm kiếm không gian trạng thái'
    doc.core_properties.author = 'Nhóm 02 — CT223H'
    doc.save(HERE / 'BAN_NHAP_BAO_CAO_AI.docx')


def figure_guide():
    text = '# Danh mục và nguồn tạo 10 hình Route Stanford\n\nToàn bộ 10 hình đã được sinh tự động và lưu tại `hinh_stanford/`, chèn trực tiếp vào báo cáo Word 7 chương.\n\n'
    text += mdtable(['Số hình', 'Tên file', 'Nội dung'], [[number, filename, title] for number, filename, title, _, _ in FIGURES])
    for number, filename, title, command, note in FIGURES:
        text += f'\n\n## Hình {number}: {title}\n\nLưu tại `hinh_stanford/{filename}`.\n\n'
        text += f'```bash\n{command}\n```\n\n{note}\n'
    (HERE / 'VI_TRI_HINH_STANFORD.md').write_text(text, encoding='utf-8')
    (HERE / 'hinh_stanford').mkdir(exist_ok=True)


def audit(text):
    for term in [
        '8 lớp', 'tám lớp', 'subtype', 'multi-class', 'multiclass',
        'đảm bảo tuyệt đối', 'tuyệt đối đảm bảo', 'vượt trội hoàn toàn',
        'chính xác tuyệt đối', 'loại bỏ hoàn toàn', '[điền]', '[điền từ log]', '[điền ',
    ]:
        assert term not in text.lower(), term
    assert len(re.findall(r'^# CHƯƠNG ', text, re.M)) == 7
    stanford_imgs = re.findall(r'^\[\[HINH:([^|]+)\|([^|]+)\|(.+)\]\]$', text, re.M)
    assert len(stanford_imgs) == 10
    for _, fn, _ in stanford_imgs:
        assert (HERE / 'hinh_stanford' / fn).is_file(), f'Missing Stanford figure: {fn}'
    assert len(re.findall(r'^\[\[BANG:', text, re.M)) == 12
    citations = set()
    for hit in re.findall(r'\[(\d+)\]', text.split('# TÀI LIỆU THAM KHẢO')[0]):
        citations.add(int(hit))
    assert set(range(1, 15)) <= citations, citations
    assert '69,03%' in text and '0,5969' in text
    assert '672,76' in text and '1.274,26' in text


def main():
    text, metrics = resolved_text()
    audit(text)
    make_figures(metrics)
    figure_guide()
    word_report(text)
    print('Report:', HERE / 'BAN_NHAP_BAO_CAO_AI.docx')
    print('Vietnamese report words:', len(text.split()))
    print('Chapters: 7; Tables: 12; Figures: 14 (4 BreaKHis + 10 Stanford); References:', len(REFS))


if __name__ == '__main__':
    main()
