#!/usr/bin/env python3
"""Plot recorded histories for all five models and the ConvNeXt/CAFormer subset."""
from report_results import GRADUAL_DIR, load_runs, make_curve_chart

if __name__ == "__main__":
    runs = load_runs()
    for name, models in [("curves_comparison_all5.png", None),
                         ("curves_comparison_top2.png", ["convnext_tiny", "caformer_s18"])]:
        target = GRADUAL_DIR / name
        make_curve_chart(runs, target, models)
        print(target)
