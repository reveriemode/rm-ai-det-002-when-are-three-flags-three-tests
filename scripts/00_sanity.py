#!/usr/bin/env python3
"""Fast $0 local sanity check for RM-AI-DET-002 math, alignment, and locked result artifacts."""

from __future__ import annotations

import json
import pathlib

from repeated_flags.alignment import align_paragraph_join_spans
from repeated_flags.stats import (
    beta_binomial_tail_ge,
    clopper_pearson_ci,
    kish_effective_sample_size,
)

ROOT = pathlib.Path(__file__).resolve().parents[1]


def main() -> None:
    print("=== RM-AI-DET-002 Local Sanity Check ($0) ===")
    # 1. Analytical Figure 1B opposite-tail check (n=10 windows, p=0.025)
    for rho in (0.00, 0.05, 0.10, 0.25):
        tail_5 = beta_binomial_tail_ge(5, 10, 0.025, rho)
        any_1 = beta_binomial_tail_ge(1, 10, 0.025, rho)
        neff = kish_effective_sample_size(10, rho)
        print(f"  rho={rho:0.2f} -> P(Y>=5)={tail_5:0.6f} | P(Y>=1)={any_1:0.4f} | n_eff={neff:0.2f}")

    # 2. Exact -j join-offset identity check
    joined, spans = align_paragraph_join_spans(["Alpha sentence.", "Beta sentence.", "Gamma sentence."])
    assert spans[-1].aligned_end == len(joined) - 2
    print(f"  Join-offset identity verified: len(joined)={len(joined)}, aligned_end={spans[-1].aligned_end}")

    # 3. Untouched Clopper-Pearson upper bounds
    ub_30 = clopper_pearson_ci(0, 30)["one_sided_ub"]
    ub_150 = clopper_pearson_ci(0, 150)["one_sided_ub"]
    print(f"  0/30 95% UB = {ub_30 * 100:.2f}% | 0/150 95% UB = {ub_150 * 100:.2f}%")

    # 4. Locked aggregate result files present and valid JSON
    required = [
        "configs/kill_test.json",
        "configs/main_study.json",
        "results/kill_test/report.json",
        "results/main/main_analysis_results.json",
        "results/main/option1_upgrade_results.json",
        "results/main/cold_review_supplement.json",
        "results/main/untouched_solo_150_summary.json",
    ]
    for rel in required:
        p = ROOT / rel
        assert p.exists(), f"Missing required artifact: {rel}"
        json.loads(p.read_text(encoding="utf-8"))
    print(f"  All {len(required)} locked config/result JSON files validated.")
    print("SANITY CHECK PASSED.")


if __name__ == "__main__":
    main()
