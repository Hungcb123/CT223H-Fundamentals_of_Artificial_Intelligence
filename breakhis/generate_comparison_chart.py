#!/usr/bin/env python3
"""Generate five-model comparisons from the ten saved summaries."""
from report_results import GRADUAL_DIR, load_runs, make_metric_chart

if __name__ == "__main__":
    target = GRADUAL_DIR / "comparison_warmup_vs_gradual.png"
    make_metric_chart(load_runs(), target)
    print(target)
