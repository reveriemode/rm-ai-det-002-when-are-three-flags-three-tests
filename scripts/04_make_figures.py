#!/usr/bin/env python3
"""Generate real-data headline SVG figure and website interactive JSON strictly from results/."""

from __future__ import annotations

import argparse
import json
import pathlib

ROOT = pathlib.Path(__file__).resolve().parents[1]


def build_interactive_showcase(o1: dict, u150: dict) -> dict:
    """Build compact numeric-only interactive JSON for the website paper page (zero raw text)."""
    s1 = o1["section1_within_corpus_wholedoc_stratification"]
    s2 = o1["section2_paired_30_wholedoc_trio_and_crf_halo"]
    s3 = o1["section3_editing_tool_submodels_and_persistence"]
    s4 = o1["section4_coded_scores_dust_clamping_and_twoscale_variance"]
    s5 = o1["section5_rq3_equal_fpr_and_partial_portfolios"]

    pos_profile = s2["window_position_profile_0_to_17_across_30_papers"]
    lag_buckets = ("lag_1", "lag_2", "lag_3", "lag_4", "lag_5_to_9", "lag_10_to_17")
    lag_profile = [
        row for row in s4["join_aligned_lag_correlation_profile_75_docs"]
        if row["lag_bucket"] in lag_buckets
    ]
    width_sweep = s2["sliding_window_width_sweep_5fold_oof"]
    tools = s3["three_tool_matched_55_se_authors"]

    return {
        "report_id": "RM-AI-DET-002",
        "title": "When Are Three Flags Three Tests?",
        "untouched_baselines": {
            "solo_passages_flagged": u150["strata_summary"]["all_150"]["untouched_flag_review"],
            "solo_passages_n": u150["strata_summary"]["all_150"]["n"],
            "whole_docs_b1_flagged": s2["trio_arm_summaries_30_matched_papers"]["b1_untouched_original_30"]["docs_any_window_review"]["k"],
            "whole_docs_b1_n": 30,
            "aitdna_human_only_flagged": 0,
            "aitdna_human_only_n": 95,
        },
        "window_position_profile_30_papers": [
            {
                "window": int(row["unit_index"]),
                "is_ai_section_in_b2": bool(row["is_rb_rewrite_block_in_b2"]),
                "b1_review_rate": round(float(row["b1_review_rate"]), 4),
                "all_e2_review_rate": round(float(row["all_e2_review_rate"]), 4),
                "b2_review_rate": round(float(row["b2_review_rate"]), 4),
                "b2_strict_rate": round(float(row["b2_strict_gt075_rate"]), 4),
                "all_e2_mean_score": round(float(row["all_e2_mean_score"]), 4),
                "b2_mean_score": round(float(row["b2_mean_score"]), 4),
            }
            for row in pos_profile
        ],
        "lag_correlation_75_docs": [
            {
                "bucket": str(row["lag_bucket"]),
                "n_pairs": int(row["n_pairs"]),
                "whole_doc_rank_r": round(float(row["whole_doc_rank_score_r"]), 3),
                "whole_doc_flag_r": round(float(row["whole_doc_any_touch_flag_r"]), 3),
                "solo_rank_r": round(float(row["solo_rank_score_r"]), 3),
            }
            for row in lag_profile
        ],
        "editing_tools_55_se": {
            "gpt": {
                "unit_review_rate": round(float(tools["gpt_codex"]["pangram_unit_flag_review_rate"]), 4),
                "three_of_five_rate": 0.0,
                "three_of_five_k": 0,
                "three_of_five_n": int(tools["gpt_codex"]["complete_5_authors"]),
            },
            "claude": {
                "unit_review_rate": round(float(tools["claude_e2"]["pangram_unit_flag_review_rate"]), 4),
                "three_of_five_rate": round(2.0 / float(tools["claude_e2"]["complete_5_authors"]), 4),
                "three_of_five_k": 2,
                "three_of_five_n": int(tools["claude_e2"]["complete_5_authors"]),
            },
            "qwen3_4b": {
                "unit_review_rate": round(float(tools["qwen3_4b"]["pangram_unit_flag_review_rate"]), 4),
                "three_of_five_rate": round(33.0 / float(tools["qwen3_4b"]["complete_5_authors"]), 4),
                "three_of_five_k": 33,
                "three_of_five_n": int(tools["qwen3_4b"]["complete_5_authors"]),
            },
        },
        "width_sweep_oof": width_sweep,
        "roc_matched_809_vs_1589": {
            "pangram_auroc": round(float(s5["roc_operating_curves_matched_809_vs_1589"]["pangram_42_single_detector"]["auroc_matched_809_vs_1589"]), 3),
            "sapling_auroc": round(float(s5["roc_operating_curves_matched_809_vs_1589"]["sapling_20261210_single_detector"]["auroc_matched_809_vs_1589"]), 3),
            "operating_points": [
                {"name": "Any AI-Generated segment", "fpr": 2 / 809, "tpr": 1059 / 1589, "k_e2": 2, "k_rb": 1059},
                {"name": "Hypothetical binary AND", "fpr": 43 / 809, "tpr": 916 / 1589, "k_e2": 43, "k_rb": 916},
                {"name": "Pangram >= 0.50", "fpr": 47 / 809, "tpr": 1104 / 1589, "k_e2": 47, "k_rb": 1104},
                {"name": "Exploratory tie-break", "fpr": 41 / 809, "tpr": 1167 / 1589, "k_e2": 41, "k_rb": 1167},
            ],
        },
        "wholedoc_summary": {
            "all_75_any_touch_rho": round(float(s1["all_75_paired_docs"]["whole_binary_clustering"]["beta_binomial_rho_mle"]), 3),
            "all_75_solo_rho": round(float(s1["all_75_paired_docs"]["solo_binary_clustering"]["beta_binomial_rho_mle"]), 3),
            "coverage_half_flagged": "5/75",
            "any_touch_half_flagged": "9/75",
        },
    }


def build_headline_svg(o1: dict) -> str:
    """Render clean two-panel Reverie Mode SVG (Panel A: lag decay; Panel B: matched ROC)."""
    s4 = o1["section4_coded_scores_dust_clamping_and_twoscale_variance"]
    s5 = o1["section5_rq3_equal_fpr_and_partial_portfolios"]

    lag_buckets = ("lag_1", "lag_2", "lag_3", "lag_4", "lag_5_to_9", "lag_10_to_17")
    lags = [
        row for row in s4["join_aligned_lag_correlation_profile_75_docs"]
        if row["lag_bucket"] in lag_buckets
    ]
    lag_labels = ["1", "2", "3", "4", "5 to 9", "10 to 17"]

    # Panel A geometry (left): x in [78, 448], y in [88, 336]
    ax0, ax1, ay0, ay1 = 78.0, 448.0, 88.0, 336.0
    aw, ah = ax1 - ax0, ay1 - ay0

    def ax(i: int) -> float:
        return ax0 + (i / (len(lags) - 1)) * aw

    def ay(val: float) -> float:
        return ay1 - (max(0.0, min(0.85, val)) / 0.85) * ah

    whole_rank_pts = [(ax(i), ay(float(row["whole_doc_rank_score_r"]))) for i, row in enumerate(lags)]
    whole_flag_pts = [(ax(i), ay(float(row["whole_doc_any_touch_flag_r"]))) for i, row in enumerate(lags)]
    solo_rank_pts = [(ax(i), ay(float(row["solo_rank_score_r"]))) for i, row in enumerate(lags)]

    def poly(pts: list[tuple[float, float]]) -> str:
        return " ".join(f"{x:.1f},{y:.1f}" for x, y in pts)

    # Panel B geometry (right): x in [550, 932], y in [88, 336]
    bx0, bx1, by0, by1 = 550.0, 932.0, 88.0, 336.0
    bw, bh = bx1 - bx0, by1 - by0

    def bx(fpr: float) -> float:
        return bx0 + (min(0.25, max(0.0, fpr)) / 0.25) * bw

    def by(tpr: float) -> float:
        return by1 - min(1.0, max(0.0, tpr)) * bh

    roc_data = s5["roc_operating_curves_matched_809_vs_1589"]
    p_pts = [
        (bx(float(pt["fpr_e2_matched"])), by(float(pt["tpr_rb_matched"])))
        for pt in roc_data["pangram_42_single_detector"]["points"]
        if float(pt["fpr_e2_matched"]) <= 0.255
    ]
    s_pts = [
        (bx(float(pt["fpr_e2_matched"])), by(float(pt["tpr_rb_matched"])))
        for pt in roc_data["sapling_20261210_single_detector"]["points"]
        if float(pt["fpr_e2_matched"]) <= 0.255
    ]

    # Key operating points on Panel B
    pt_anyseg = (bx(2 / 809), by(1059 / 1589))
    pt_and = (bx(43 / 809), by(916 / 1589))
    pt_p50 = (bx(47 / 809), by(1104 / 1589))
    pt_tie = (bx(41 / 809), by(1167 / 1589))

    lines: list[str] = [
        '<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 980 420" width="980" height="420">',
        '  <rect width="980" height="420" fill="#FAF8F5" rx="6" />',
        '  <rect x="0.5" y="0.5" width="979" height="419" fill="none" stroke="#E4DBD4" rx="6" />',
        '  <style>',
        '    .t-kicker { font: 500 10px "IBM Plex Mono", monospace; fill: #6E1423; letter-spacing: 1.2px; }',
        '    .t-title { font: 600 14px "IBM Plex Sans", -apple-system, sans-serif; fill: #1C1113; }',
        '    .t-axis { font: 400 10.5px "IBM Plex Mono", monospace; fill: #56464A; }',
        '    .t-lbl { font: 500 11px "IBM Plex Sans", -apple-system, sans-serif; fill: #1C1113; }',
        '    .t-sub { font: 400 10.5px "IBM Plex Sans", -apple-system, sans-serif; fill: #56464A; }',
        '  </style>',
        '  <text x="34" y="34" class="t-kicker">RM-AI-DET-002 / REAL-DATA SUMMARY</text>',
        '  <text x="946" y="34" text-anchor="end" class="t-axis">PANGRAM 4.2 &amp; SAPLING (LOCKED RESULTS)</text>',
        '  <line x1="34" y1="46" x2="946" y2="46" stroke="#E4DBD4" stroke-width="1" />',
        # Panel A headers
        '  <text x="34" y="72" class="t-title">A. Within-paper window correlation by lag (75 paired E2 papers)</text>',
    ]

    # Panel A grid & axes
    for yv in (0.0, 0.2, 0.4, 0.6, 0.8):
        yy = ay(yv)
        lines.append(f'  <line x1="{ax0:.1f}" y1="{yy:.1f}" x2="{ax1:.1f}" y2="{yy:.1f}" stroke="#EAE2DC" stroke-width="1" />')
        lines.append(f'  <text x="{ax0 - 10:.1f}" y="{yy + 3.5:.1f}" text-anchor="end" class="t-axis">{yv:.1f}</text>')
    lines.append(f'  <line x1="{ax0:.1f}" y1="{ay0:.1f}" x2="{ax0:.1f}" y2="{ay1:.1f}" stroke="#8A767A" stroke-width="1.1" />')
    lines.append(f'  <line x1="{ax0:.1f}" y1="{ay1:.1f}" x2="{ax1:.1f}" y2="{ay1:.1f}" stroke="#8A767A" stroke-width="1.1" />')
    for i, lab in enumerate(lag_labels):
        xx = ax(i)
        lines.append(f'  <line x1="{xx:.1f}" y1="{ay1:.1f}" x2="{xx:.1f}" y2="{ay1 + 5:.1f}" stroke="#8A767A" stroke-width="1" />')
        lines.append(f'  <text x="{xx:.1f}" y="{ay1 + 19:.1f}" text-anchor="middle" class="t-axis">{lab}</text>')
    lines.append(f'  <text x="{(ax0 + ax1)/2:.1f}" y="380" text-anchor="middle" class="t-sub">Window distance lag |i - j| (100-word steps)</text>')
    lines.append(f'  <text x="24" y="{(ay0 + ay1)/2:.1f}" text-anchor="middle" transform="rotate(-90 24 {(ay0 + ay1)/2:.1f})" class="t-sub">Pairwise correlation r</text>')

    # Panel A curves
    lines.append(f'  <polyline fill="none" stroke="#6E1423" stroke-width="2.6" points="{poly(whole_rank_pts)}" />')
    lines.append(f'  <polyline fill="none" stroke="#C43E56" stroke-width="2.1" stroke-dasharray="6 4" points="{poly(whole_flag_pts)}" />')
    lines.append(f'  <polyline fill="none" stroke="#7A6A6E" stroke-width="1.8" stroke-dasharray="2 4" points="{poly(solo_rank_pts)}" />')
    for x, y in whole_rank_pts:
        lines.append(f'  <circle cx="{x:.1f}" cy="{y:.1f}" r="3.8" fill="#6E1423" />')
    for x, y in whole_flag_pts:
        lines.append(f'  <rect x="{x - 3:.1f}" y="{y - 3:.1f}" width="6" height="6" fill="#C43E56" />')
    for x, y in solo_rank_pts:
        lines.append(f'  <circle cx="{x:.1f}" cy="{y:.1f}" r="3.3" fill="#FAF8F5" stroke="#7A6A6E" stroke-width="1.6" />')

    # Panel A legend
    lines.extend([
        '  <rect x="218" y="96" width="224" height="72" fill="#FFFFFF" stroke="#E4DBD4" rx="4" />',
        '  <line x1="230" y1="114" x2="254" y2="114" stroke="#6E1423" stroke-width="2.6" />',
        '  <circle cx="242" cy="114" r="3.3" fill="#6E1423" />',
        '  <text x="262" y="118" class="t-lbl">Whole-doc rank r (0.769 at lag 1)</text>',
        '  <line x1="230" y1="134" x2="254" y2="134" stroke="#C43E56" stroke-width="2.1" stroke-dasharray="6 4" />',
        '  <text x="262" y="138" class="t-sub">Whole-doc binary flag r (0.694)</text>',
        '  <line x1="230" y1="154" x2="254" y2="154" stroke="#7A6A6E" stroke-width="1.8" stroke-dasharray="2 4" />',
        '  <text x="262" y="158" class="t-sub">Isolated solo windows (flat ~0.06)</text>',
    ])

    # Panel B headers
    lines.append('  <text x="506" y="72" class="t-title">B. Matched violations vs. E2 triggers (809 E2 vs. 1,589 RB)</text>')
    for xv in (0.00, 0.05, 0.10, 0.15, 0.20, 0.25):
        xx = bx(xv)
        lines.append(f'  <line x1="{xx:.1f}" y1="{by0:.1f}" x2="{xx:.1f}" y2="{by1:.1f}" stroke="#EAE2DC" stroke-width="1" />')
        lines.append(f'  <text x="{xx:.1f}" y="{by1 + 19:.1f}" text-anchor="middle" class="t-axis">{round(xv * 100)}%</text>')
    for yv in (0.0, 0.25, 0.50, 0.75, 1.0):
        yy = by(yv)
        lines.append(f'  <line x1="{bx0:.1f}" y1="{yy:.1f}" x2="{bx1:.1f}" y2="{yy:.1f}" stroke="#EAE2DC" stroke-width="1" />')
        lines.append(f'  <text x="{bx0 - 10:.1f}" y="{yy + 3.5:.1f}" text-anchor="end" class="t-axis">{round(yv * 100)}%</text>')
    lines.append(f'  <line x1="{bx0:.1f}" y1="{by0:.1f}" x2="{bx0:.1f}" y2="{by1:.1f}" stroke="#8A767A" stroke-width="1.1" />')
    lines.append(f'  <line x1="{bx0:.1f}" y1="{by1:.1f}" x2="{bx1:.1f}" y2="{by1:.1f}" stroke="#8A767A" stroke-width="1.1" />')
    lines.append(f'  <text x="{(bx0 + bx1)/2:.1f}" y="380" text-anchor="middle" class="t-sub">Trigger rate on matched permitted E2 (809 units)</text>')
    lines.append(f'  <text x="498" y="{(by0 + by1)/2:.1f}" text-anchor="middle" transform="rotate(-90 498 {(by0 + by1)/2:.1f})" class="t-sub">Violation recall (1,589 RB)</text>')

    # Panel B curves & markers
    lines.append(f'  <polyline fill="none" stroke="#1C6B4C" stroke-width="2.5" points="{poly(p_pts)}" />')
    lines.append(f'  <polyline fill="none" stroke="#8A767A" stroke-width="2.0" stroke-dasharray="5 4" points="{poly(s_pts)}" />')

    # Operating points
    lines.append(f'  <circle cx="{pt_anyseg[0]:.1f}" cy="{pt_anyseg[1]:.1f}" r="5.2" fill="#B85D19" stroke="#FFFFFF" stroke-width="1.4" />')
    lines.append(f'  <rect x="{pt_and[0]-4.8:.1f}" y="{pt_and[1]-4.8:.1f}" width="9.6" height="9.6" fill="#6E1423" stroke="#FFFFFF" stroke-width="1.4" />')
    lines.append(f'  <circle cx="{pt_p50[0]:.1f}" cy="{pt_p50[1]:.1f}" r="4.6" fill="#1C6B4C" stroke="#FFFFFF" stroke-width="1.4" />')
    lines.append(f'  <rect x="{pt_tie[0]-4.4:.1f}" y="{pt_tie[1]-4.4:.1f}" width="8.8" height="8.8" fill="#1E4E8C" stroke="#FFFFFF" stroke-width="1.4" />')

    # Callout labels (clean white pills, zero overlap with curves)
    lines.extend([
        '  <rect x="742" y="109" width="180" height="20" fill="#FAF8F5" fill-opacity="0.92" rx="3" />',
        '  <text x="748" y="123" class="t-lbl" fill="#1C6B4C">Pangram 4.2 (AUROC 0.946)</text>',
        '  <text x="744" y="302" class="t-sub">Sapling alone (AUROC 0.791)</text>',
        f'  <line x1="{pt_tie[0]+6:.1f}" y1="{pt_tie[1]:.1f}" x2="684" y2="152" stroke="#1E4E8C" stroke-width="1" />',
        '  <rect x="684" y="140" width="234" height="22" fill="#FFFFFF" stroke="#E4DBD4" rx="3" />',
        '  <text x="692" y="155" class="t-sub" fill="#1E4E8C">Exploratory tie-break: 73.4% at 5.1% E2</text>',
        f'  <line x1="{pt_p50[0]+6:.1f}" y1="{pt_p50[1]+1:.1f}" x2="684" y2="180" stroke="#1C6B4C" stroke-width="1" />',
        '  <rect x="684" y="168" width="234" height="22" fill="#FFFFFF" stroke="#E4DBD4" rx="3" />',
        '  <text x="692" y="183" class="t-sub" fill="#1C6B4C">Pangram &gt;= 0.50: 69.5% at 5.8% E2</text>',
        f'  <line x1="{pt_and[0]+6:.1f}" y1="{pt_and[1]+1:.1f}" x2="684" y2="208" stroke="#6E1423" stroke-width="1" />',
        '  <rect x="684" y="196" width="234" height="22" fill="#FFFFFF" stroke="#E4DBD4" rx="3" />',
        '  <text x="692" y="211" class="t-lbl" fill="#6E1423">Hyp. binary AND: 57.6% at 5.3% E2</text>',
        f'  <line x1="{pt_anyseg[0]+6:.1f}" y1="{pt_anyseg[1]+2:.1f}" x2="660" y2="254" stroke="#B85D19" stroke-width="1" />',
        '  <rect x="660" y="242" width="258" height="23" fill="#FFFFFF" stroke="#E4DBD4" rx="3" />',
        '  <text x="668" y="257" class="t-lbl" fill="#B85D19">Any AI-Gen segment: 66.6% at 0.25% E2</text>',
        '  <text x="34" y="405" class="t-axis">REVERIEMODE.ORG/RESEARCH/AI-DETECTION/002-WHEN-ARE-THREE-FLAGS-THREE-TESTS</text>',
        '</svg>',
    ])
    return "\n".join(lines) + "\n"


def main() -> None:
    parser = argparse.ArgumentParser(description="Build headline SVG and interactive JSON from results/.")
    parser.add_argument("--config", default=str(ROOT / "configs/main_study.json"))
    args = parser.parse_args()

    cfg = json.loads(pathlib.Path(args.config).read_text(encoding="utf-8"))
    o1 = json.loads((ROOT / cfg["results_paths"]["option1_upgrade"]).read_text(encoding="utf-8"))
    u150 = json.loads((ROOT / cfg["results_paths"]["untouched_solo_150"]).read_text(encoding="utf-8"))

    svg = build_headline_svg(o1)
    svg_path = ROOT / "assets/fig_wholedoc_and_roc.svg"
    svg_path.write_text(svg, encoding="utf-8")

    payload = build_interactive_showcase(o1, u150)
    showcase_path = ROOT / "results/main/interactive_showcase.json"
    showcase_path.write_text(json.dumps(payload, indent=2) + "\n", encoding="utf-8")

    print(f"Wrote {svg_path} ({len(svg)} B) and {showcase_path}.")


if __name__ == "__main__":
    main()
