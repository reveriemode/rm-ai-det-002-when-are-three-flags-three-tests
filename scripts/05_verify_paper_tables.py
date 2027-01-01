#!/usr/bin/env python3
"""Programmatically verify key numbers in paper/main.tex directly against locked results/ JSONs."""

from __future__ import annotations

import json
import pathlib
import sys

ROOT = pathlib.Path(__file__).resolve().parents[1]


def fmt_pct(x: float, digits: int = 2) -> str:
    return f"{x * 100:.{digits}f}\\%"


def main() -> None:
    tex = (ROOT / "paper/main.tex").read_text(encoding="utf-8")
    o1 = json.loads((ROOT / "results/main/option1_upgrade_results.json").read_text(encoding="utf-8"))
    ma = json.loads((ROOT / "results/main/main_analysis_results.json").read_text(encoding="utf-8"))
    u150 = json.loads((ROOT / "results/main/untouched_solo_150_summary.json").read_text(encoding="utf-8"))
    kt = json.loads((ROOT / "results/kill_test/report.json").read_text(encoding="utf-8"))
    observation = json.loads(
        (ROOT / "results/main/cold_review_observation_audit.json").read_text(encoding="utf-8")
    )

    checks: list[tuple[str, str, bool]] = []

    def check_in_tex(label: str, needle: str) -> None:
        checks.append((label, needle, needle in tex))

    # 1. Untouched baselines
    u_all = u150["strata_summary"]["all_150"]
    assert u_all["untouched_flag_review"] == 0 and u_all["n"] == 150
    check_in_tex("Untouched solo 0 of 150", "0 of 150")
    check_in_tex("Paired E2 22/150", f"{u_all['paired_e2_flag_review']}/150")

    s2 = o1["section2_paired_30_wholedoc_trio_and_crf_halo"]
    b1 = s2["trio_arm_summaries_30_matched_papers"]["b1_untouched_original_30"]
    assert b1["docs_any_window_review"]["k"] == 0 and b1["n_docs"] == 30
    check_in_tex("B1 untouched 0/30", "0 of 30 untouched whole docs")
    check_in_tex("B1 segments/doc 1.1", f"{b1['returned_segments_per_doc_mean']:.1f}")

    # 2. RQ1 Whole-doc vs solo
    s1 = o1["section1_within_corpus_wholedoc_stratification"]
    a75 = s1["all_75_paired_docs"]
    check_in_tex("Whole-doc 260/1338 review", f"{a75['whole_window_flag_review_count']} of 1,338")
    check_in_tex("Whole-doc review rate 19.43%", fmt_pct(a75["whole_window_flag_review_rate"]))
    check_in_tex("Whole-doc binary rho 0.261*", f"{a75['whole_binary_clustering']['beta_binomial_rho_mle']:.3f}*")
    check_in_tex("Solo paired review rate 10.54%", fmt_pct(a75["solo_window_flag_review_rate"]))
    check_in_tex("Solo paired binary rho 0.030", f"{a75['solo_binary_clustering']['beta_binomial_rho_mle']:.3f}")

    cov_half = next(
        x for x in s1["within_corpus_stratified_direct_score_ge_025_75_docs"]
        if x["rule"] == "at_least_50pct_windows"
    )
    any_half = next(
        x for x in s1["within_corpus_stratified_shuffle_audit_75_docs"]
        if x["rule"] == "at_least_50pct_windows"
    )
    check_in_tex("Coverage >=50% 5 of 75", f"{cov_half['observed_groups']} of {cov_half['total_groups']}")
    check_in_tex("Coverage 2-corpus ratio 14.77", f"{cov_half['within_corpus_inflation_ratio']:.2f}")
    check_in_tex("Any-touch >=50% 9 of 75", f"{any_half['observed_groups']} of {any_half['total_groups']}")
    check_in_tex("Any-touch 2-corpus ratio 6.03", f"{any_half['within_corpus_inflation_ratio']:.2f}")

    hel = s1["helsinki_38_paired_docs"]
    pmc = s1["pmc_37_paired_docs"]
    check_in_tex("Helsinki 10.59%", fmt_pct(hel["whole_window_flag_review_rate"]))
    check_in_tex("PMC 28.57%", fmt_pct(pmc["whole_window_flag_review_rate"]))

    # 3. Section-boundary spill & lag correlations
    spill = s2["section_boundary_spill_summary_60_edges"]
    check_in_tex("Boundary spill 18 of 60", f"{spill['edges_crossed_by_flagged_segment']} of {spill['n_section_edges']}")
    check_in_tex("Spill median 253 chars", f"{int(spill['spill_chars_inside_d1_window_median'])}")
    check_in_tex("Spill max 667 chars", f"{int(spill['spill_chars_inside_d1_window_max'])}")

    s4 = o1["section4_coded_scores_dust_clamping_and_twoscale_variance"]
    lag_buckets = ("lag_1", "lag_2", "lag_3", "lag_4", "lag_5_to_9", "lag_10_to_17")
    lags = [
        row for row in s4["join_aligned_lag_correlation_profile_75_docs"]
        if row["lag_bucket"] in lag_buckets
    ]
    for row in lags:
        check_in_tex(f"Lag {row['lag_bucket']} rank r", f"{row['whole_doc_rank_score_r']:.3f}")
        check_in_tex(f"Lag {row['lag_bucket']} flag r", f"{row['whole_doc_any_touch_flag_r']:.3f}")

    # 4. Dust clamping & pre-specified primary Holm family
    dust = s4["dust_clamping_and_estimator_sensitivity"]
    check_in_tex("Solo 150 clamped ICC 0.050", f"{dust['rq1_solo_windows_150_docs']['clamped_1e6_blom_rank_icc']['clamped_rank_icc']['rho_rank_norm']:.3f}")
    check_in_tex("SE 200 clamped ICC 0.019", f"{dust['rq2_se_authors_200']['clamped_1e6_blom_rank_icc']['clamped_rank_icc']['rho_rank_norm']:.3f}")
    check_in_tex("PELIC 175 clamped ICC 0.087", f"{dust['rq2_pelic_learners_175']['clamped_1e6_blom_rank_icc']['clamped_rank_icc']['rho_rank_norm']:.3f}")

    raw_holm = ma["primary_holm_bonferroni_family_raw"]["tests"]
    for row in raw_holm:
        if row["level"] == "rq1_long_doc_solo_windows_150x18":
            check_in_tex("Pre-spec solo ICC 0.078", f"{row['rho_rank_norm']:.3f}")
        elif row["level"] == "rq2_stack_exchange_authors_200x5":
            check_in_tex("Pre-spec SE ICC 0.036", f"{row['rho_rank_norm']:.3f}")
        elif row["level"] == "rq2_pelic_students_175x5":
            check_in_tex("Pre-spec PELIC ICC 0.161", f"{row['rho_rank_norm']:.3f}")

    # 5. RQ2 Editing tools & Sapling
    s3 = o1["section3_editing_tool_submodels_and_persistence"]
    tools = s3["three_tool_matched_55_se_authors"]
    check_in_tex("GPT unit review 7.52%", fmt_pct(tools["gpt_codex"]["pangram_unit_flag_review_rate"]))
    check_in_tex("Claude unit review 15.56%", fmt_pct(tools["claude_e2"]["pangram_unit_flag_review_rate"]))
    check_in_tex("Qwen unit review 72.14%", fmt_pct(tools["qwen3_4b"]["pangram_unit_flag_review_rate"]))

    sap_rq2 = ma["rq2_documents_by_writer"]
    sap_se = sap_rq2["stack_exchange_e2_200_authors_by_detector"]["sapling_20261210"]
    sap_pe = sap_rq2["pelic_e2_175_students_overall_and_within_level_l1"]["sapling_20261210"]
    check_in_tex("Sapling SE 28.83%", fmt_pct(sap_se["flag_review_rate"]))
    check_in_tex("Sapling SE 284 of 985", f"{sap_se['flag_review_count']} of {sap_se['n_units']}")
    check_in_tex("Sapling PELIC 36.43%", fmt_pct(sap_pe["flag_review_rate"]))
    check_in_tex("Sapling PELIC 306 of 840", f"{sap_pe['flag_review_count']} of {sap_pe['n_units']}")

    # 6. RQ3 Matched 809 vs 1,589 operating points
    s5 = o1["section5_rq3_equal_fpr_and_partial_portfolios"]
    roc = s5["roc_operating_curves_matched_809_vs_1589"]
    check_in_tex("Pangram AUROC 0.946", f"{roc['pangram_42_single_detector']['auroc_matched_809_vs_1589']:.3f}")
    check_in_tex("Sapling AUROC 0.791", f"{roc['sapling_20261210_single_detector']['auroc_matched_809_vs_1589']:.3f}")

    ops = {x["rule"]: x for x in s5["equal_trigger_rate_single_detector_vs_double_flag"]["operating_points"]}
    and_op = ops["two_detector_pangram_review_AND_sapling_05"]
    check_in_tex("Hyp AND triggers 43/809", f"{and_op['matched_e2_809_triggers']}/809")
    check_in_tex("Hyp AND recall 57.65%", fmt_pct(and_op["rb_1589_tpr"]))
    check_in_tex("Hyp AND 916 of 1,589", f"{and_op['rb_1589_caught']} of 1,589")
    check_in_tex("Pooled double-flag 302 of 4,502", f"{and_op['all_e2_4502_triggers']} of 4,502")
    check_in_tex("Pooled double-flag 6.71%", fmt_pct(and_op["all_e2_4502_rate"]))

    # 8. New Sapling source-group audit and explicit exclusions
    assert observation["status"].startswith("PARTIAL:")
    matched = observation["matched_operating_audit"]
    assert observation["free_parameters"]["detector"] == "Sapling v20261210 response.score"
    assert matched["scope"].startswith("Sapling response.score")
    assert sum(matched["group_count"].values()) == 129
    assert observation["retained_row_counts"]["crosslinked_sapling_E1_E2"] == 5_762
    assert matched["excluded_source_group_counts_by_reason"]["pmc"][
        "Different source-unit identifiers despite equal row counts"
    ] == 2
    source_names = {"helsinki": "Helsinki", "pmc": "PMC", "se": "Stack Exchange", "pelic": "PELIC"}
    for source, name in source_names.items():
        block = matched["per_source"][source]
        low, high = block["e2_minus_e1_source_group_bootstrap_95_ci_pp"]
        check_in_tex(
            f"Sapling audit {name}",
            f"{block['e2_minus_e1_pp']:.2f}~pp [{low:.2f}, {high:.2f}] on {name}",
        )
    pooled_low, pooled_high = matched["pooled_matched_e1_e2_source_group_bootstrap_95_ci_pp"]
    check_in_tex(
        "Sapling audit pooled interval",
        f"{matched['pooled_matched_e1_e2_difference_pp']:.2f}~pp "
        f"[{pooled_low:.2f}, {pooled_high:.2f}]",
    )
    count_parts = [
        f"{matched['group_count'][source]} {name}" for source, name in source_names.items()
    ]
    counts = ", ".join(count_parts[:-1]) + ", and " + count_parts[-1]
    check_in_tex(f"Sapling audit 129 groups: {counts}", f"129 complete groups comprise {counts} groups")
    first_two = matched["per_source"]
    position_parts = [
        f"{first_two[source]['first_two_protocol_positions']['e1_groups_with_any_flag']} versus "
        f"{first_two[source]['first_two_protocol_positions']['e2_groups_with_any_flag']} on {name}"
        for source, name in source_names.items()
    ]
    first_two_counts = ", ".join(position_parts[:-1]) + ", and " + position_parts[-1]
    check_in_tex("Protocol-position counts", f"positions number {first_two_counts}")
    check_in_tex("Sapling not Pangram contrasts", "no Pangram score enters these contrasts")
    check_in_tex("Matched score audit appendix", "\\label{app:matched_score_audit}")

    expected_mismatches = {
        "pmc_D1_p05": ("pmc_D1_p05_w10", "pmc_D1_p05_w09"),
        "pmc_D1_r2_00": ("pmc_D1_r2_00_w08", "pmc_D1_r2_00_w09"),
    }
    actual_mismatches = {}
    for row in observation["matched_operating_audit"]["source_identity_exclusions"]:
        actual_mismatches[row["group_id"]] = (
            tuple(sorted(set(row["e1_sources"]) - set(row["e2_sources"]))),
            tuple(sorted(set(row["e2_sources"]) - set(row["e1_sources"]))),
        )
    assert actual_mismatches == {
        group: ((e1_only,), (e2_only,))
        for group, (e1_only, e2_only) in expected_mismatches.items()
    }
    assert matched["source_group_coverage"] == {
        "helsinki": 75, "pelic": 175, "pmc": 75, "se": 200,
    }
    assert matched["excluded_source_group_counts_by_reason"]["pmc"] == {
        "Missing arm or unequal source-group sizes": 56,
        "Different source-unit identifiers despite equal row counts": 2,
    }

    # 9. Kill-test numbers in Appendix Table
    kt_c = kt["measure_C_flag_clustering"]["flag_review_40x15"]
    check_in_tex("Kill-test Pangram 44 review", f"{kt_c['flagged_units']} ({kt_c['flag_rate']*100:.2f}\\%)")
    kt_b = kt["measure_B_primary_score_clustering"]["primary_40_docs_x_15_windows"]
    check_in_tex("Kill-test Pangram ICC 0.107", f"{kt_b['rho_rank_norm']:.3f}")

    # 10. Affiliation & punctuation hygiene inside main.tex
    for forbidden in ("\u2014", "\u2013"):
        checks.append((f"No unicode dash {forbidden!r}", forbidden, forbidden not in tex))
    check_in_tex("Reverie Mode affiliation", "Reverie Mode")
    check_in_tex("Author email sameer@reveriemode.org", "sameer@reveriemode.org")
    check_in_tex("PDF author metadata", "pdfauthor={Mohammed Sameer Khan}")

    failed = [(lbl, needle) for lbl, needle, ok in checks if not ok]
    print(f"Verified {len(checks) - len(failed)} / {len(checks)} paper-to-results assertions.")
    if failed:
        for lbl, needle in failed:
            print(f"  FAIL: {lbl} (expected {needle!r})")
        sys.exit(1)
    print("ALL PAPER TABLE VERIFICATION CHECKS PASSED.")


if __name__ == "__main__":
    main()
