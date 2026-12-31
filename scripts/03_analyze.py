#!/usr/bin/env python3
"""Summarize locked aggregate Main-Study and Upgrade metrics from results/main/ ($0 offline)."""

from __future__ import annotations

import argparse
import json
import pathlib

ROOT = pathlib.Path(__file__).resolve().parents[1]


def main() -> None:
    parser = argparse.ArgumentParser(description="Summarize locked RM-AI-DET-002 analysis outputs.")
    parser.add_argument("--config", default=str(ROOT / "configs/main_study.json"))
    args = parser.parse_args()

    cfg = json.loads(pathlib.Path(args.config).read_text(encoding="utf-8"))
    o1 = json.loads((ROOT / cfg["results_paths"]["option1_upgrade"]).read_text(encoding="utf-8"))
    u150 = json.loads((ROOT / cfg["results_paths"]["untouched_solo_150"]).read_text(encoding="utf-8"))

    s1 = o1["section1_within_corpus_wholedoc_stratification"]
    s2 = o1["section2_paired_30_wholedoc_trio_and_crf_halo"]
    s5 = o1["section5_rq3_equal_fpr_and_partial_portfolios"]

    cov_half = next(
        x for x in s1["within_corpus_stratified_direct_score_ge_025_75_docs"]
        if x["rule"] == "at_least_50pct_windows"
    )
    any_half = next(
        x for x in s1["within_corpus_stratified_shuffle_audit_75_docs"]
        if x["rule"] == "at_least_50pct_windows"
    )
    b1 = s2["trio_arm_summaries_30_matched_papers"]["b1_untouched_original_30"]
    and_op = next(
        x for x in s5["equal_trigger_rate_single_detector_vs_double_flag"]["operating_points"]
        if x["rule"] == "two_detector_pangram_review_AND_sapling_05"
    )

    print("=== RM-AI-DET-002 Locked Aggregate Summary ===")
    print(f"  Untouched solo passages (Pangram 4.2): {u150['strata_summary']['all_150']['untouched_flag_review']}/150")
    print(f"  Untouched whole docs B1 (Pangram 4.2): {b1['docs_any_window_review']['k']}/{b1['n_docs']}")
    print(
        f"  Whole-doc E2 majority coverage >=50%: {cov_half['observed_groups']}/{cov_half['total_groups']} "
        f"({cov_half['within_corpus_inflation_ratio']:.2f}x two-corpus)"
    )
    print(
        f"  Whole-doc E2 any-touch >=50%: {any_half['observed_groups']}/{any_half['total_groups']} "
        f"({any_half['within_corpus_inflation_ratio']:.2f}x two-corpus)"
    )
    print(
        f"  Hypothetical binary AND (matched): {and_op['matched_e2_809_triggers']}/809 triggers, "
        f"{and_op['rb_1589_caught']}/1589 ({and_op['rb_1589_tpr']*100:.2f}%) recall"
    )


if __name__ == "__main__":
    main()
