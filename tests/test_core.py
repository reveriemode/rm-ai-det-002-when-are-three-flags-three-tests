"""Unit tests for RM-AI-DET-002 statistical estimators, join alignment, prose linting, and rules."""

from __future__ import annotations

import numpy as np
import pytest
from scipy import stats

from repeated_flags.alignment import align_paragraph_join_spans, map_segments_to_windows
from repeated_flags.prose_lint import (
    billing_words,
    check_edit_band,
    lint_running_prose,
    pangram_credits,
    se_account_in_even_split,
    word_levenshtein_ratio,
)
from repeated_flags.rules import (
    evaluate_localized_window_mean,
    evaluate_paper_count_rule,
    evaluate_portfolio_segment_rule,
    evaluate_two_detector_and,
)
from repeated_flags.stats import (
    beta_binomial_mle,
    beta_binomial_pmf,
    beta_binomial_tail_ge,
    blom_rank_normal,
    clamp_floating_point_dust,
    clopper_pearson_ci,
    exact_lag_variance_decomposition,
    haldane_likelihood_ratio,
    kish_effective_sample_size,
    one_way_anova_icc,
    repeat_flag_lift,
)


def test_beta_binomial_matches_binomial_at_zero_rho() -> None:
    """When rho == 0, Beta-Binomial reduces exactly to Binomial(n, pi)."""
    for k in range(11):
        bb = beta_binomial_pmf(k, 10, 0.025, 0.0)
        bn = float(stats.binom.pmf(k, 10, 0.025))
        assert abs(bb - bn) < 1e-12

    # Figure 1B analytical tails at pi = 0.025, n = 10, k >= 5:
    t0 = beta_binomial_tail_ge(5, 10, 0.025, 0.0)
    t05 = beta_binomial_tail_ge(5, 10, 0.025, 0.05)
    t10 = beta_binomial_tail_ge(5, 10, 0.025, 0.10)
    t25 = beta_binomial_tail_ge(5, 10, 0.025, 0.25)
    assert abs(t0 - 2.2e-6) < 0.2e-6
    assert t0 < t05 < t10 < t25
    assert abs(t10 - 0.0027) < 0.0003
    assert abs(t25 - 0.012) < 0.001

    # Opposite tail movement: P(Y >= 1) shrinks as rho rises
    any0 = beta_binomial_tail_ge(1, 10, 0.025, 0.0)
    any25 = beta_binomial_tail_ge(1, 10, 0.025, 0.25)
    assert abs(any0 - 0.2237) < 0.002
    assert abs(any25 - 0.114) < 0.002
    assert any25 < any0


def test_beta_binomial_mle_recovers_clustering() -> None:
    """MLE detects positive clustering when flags clump into a subset of groups."""
    k_clumped = [0] * 40 + [4, 5, 5, 4, 5, 4, 5, 5, 4, 5]
    n_groups = [5] * 50
    fit = beta_binomial_mle(k_clumped, n_groups)
    assert 0.15 < fit["pi"] < 0.22
    assert fit["rho"] > 0.60


def test_dust_clamping_removes_spurious_rank_icc() -> None:
    """Clamping sub-1e-6 numerical dust removes artificial between-group rank ordering."""
    # Ten groups whose scores are all numerical dust < 1e-6, but ordered by group id
    groups_raw = [[(g + 1) * 1e-12 + 1e-15 * j for j in range(5)] for g in range(10)]
    flat_raw = [x for grp in groups_raw for x in grp]
    blom_raw = blom_rank_normal(flat_raw)
    icc_raw = one_way_anova_icc([blom_raw[i * 5 : (i + 1) * 5] for i in range(10)])["icc"]
    assert icc_raw > 0.90

    clamped = clamp_floating_point_dust(flat_raw, floor=1e-6)
    assert np.all(clamped == 0.0)
    blom_clamped = blom_rank_normal(clamped)
    icc_clamped = one_way_anova_icc([blom_clamped[i * 5 : (i + 1) * 5] for i in range(10)])["icc"]
    assert abs(icc_clamped) < 1e-12


def test_exact_lag_variance_decomposition_identity() -> None:
    """Algebraic lag-covariance sum reproduces exact population sum variance to machine precision."""
    rng = np.random.default_rng(20261231)
    y = rng.integers(0, 2, size=(64, 18)).astype(np.float64)
    # Inject short-lag positive coupling
    for i in range(1, 18):
        mask = rng.random(64) < 0.35
        y[mask, i] = y[mask, i - 1]
    res = exact_lag_variance_decomposition(y, short_lag_max=4)
    assert abs(res["total_var_pop"] - res["reconstructed_var_pop"]) < 1e-12
    assert res["short_lag_cov_sum"] > 0.0
    assert kish_effective_sample_size(18, 0.25) == pytest.approx(18.0 / 5.25)


def test_join_offset_alignment_exact_minus_j() -> None:
    """Exact -j join-offset shift aligns Pangram collapsed-newline coordinates onto each window."""
    windows = [
        "First clean sentence in window zero.",
        "Second clean sentence in window one.",
        "Third clean sentence in window two.",
    ]
    joined, spans = align_paragraph_join_spans(windows)
    collapsed = joined.replace("\n\n", "\n")

    assert spans[-1].aligned_end == len(joined) - (len(windows) - 1)
    assert spans[-1].aligned_end == len(collapsed)
    for sp, w in zip(spans, windows, strict=True):
        assert collapsed[sp.aligned_start : sp.aligned_end] == w

    segments = [
        {"start_index": spans[0].aligned_start, "end_index": spans[0].aligned_end, "ai_assistance_score": 0.0, "label": "Human Written"},
        {"start_index": spans[1].aligned_start, "end_index": spans[1].aligned_end, "ai_assistance_score": 0.5, "label": "AI Assisted"},
        {"start_index": spans[2].aligned_start, "end_index": spans[2].aligned_end, "ai_assistance_score": 1.0, "label": "AI Generated"},
    ]
    mapped = map_segments_to_windows(spans, segments)
    assert not mapped[0]["any_touch"] and not mapped[0]["coverage_ge_025"]
    assert mapped[1]["any_touch"] and mapped[1]["coverage_ge_025"] and not mapped[1]["strict_gt_075"]
    assert mapped[2]["strict_gt_075"] and mapped[2]["has_ai_generated_segment"]


def test_prose_lint_edit_band_and_firewall() -> None:
    """Intended Usage prose linter, Levenshtein band checks, and SE account split behave cleanly."""
    clean = "The committee reviewed three manuscripts before issuing its annual report."
    assert lint_running_prose(clean) == []
    assert billing_words(clean) == 10
    assert pangram_credits(clean) == 1

    dirty = "## Heading\nSee https://example.org (Smith, 2024):"
    issues = set(lint_running_prose(dirty))
    assert {"contains_markdown", "contains_url_or_doi", "contains_citation", "dangling_colon"} <= issues

    orig = "one two three four five six seven eight nine ten."
    e1 = "one two three four five six seven eight ALPHA BETA."
    e2 = "one two three four five six seven ALPHA BETA GAMMA."
    assert word_levenshtein_ratio(orig, e1) == pytest.approx(0.20)
    assert check_edit_band(orig, e1, "E1")["passed"]
    assert check_edit_band(orig, e2, "E2")["passed"]
    assert not check_edit_band(orig, e1, "E2")["passed"]

    # Deterministic mod-2 split partitions accounts cleanly
    even_count = sum(se_account_in_even_split(i) for i in range(100))
    assert 35 <= even_count <= 65


def test_rules_clopper_pearson_and_lift() -> None:
    """Policy rules, Haldane LR, Clopper-Pearson bounds, and repeat-flag lift agree with math."""
    assert evaluate_paper_count_rule([1, 1, 0, 1], k_min=3)
    assert not evaluate_paper_count_rule([1, 0, 0, 1], k_min=3)

    fired, peak = evaluate_localized_window_mean([0.0, 0.0, 0.8, 0.9, 0.8, 0.0], width=3, threshold=0.7)
    assert fired and peak == pytest.approx((0.8 + 0.9 + 0.8) / 3.0)

    assert evaluate_two_detector_and(True, 0.50)
    assert not evaluate_two_detector_and(True, 0.49)
    assert evaluate_portfolio_segment_rule([0, 0, 1, 0, 0], min_docs=1)

    cp = clopper_pearson_ci(0, 150)
    assert cp["rate"] == 0.0
    assert abs(cp["one_sided_ub"] - 0.01978) < 0.001

    lr = haldane_likelihood_ratio(1059, 1589, 2, 809)
    assert lr > 200.0

    lift = repeat_flag_lift([[1, 1, 1, 0], [0, 0, 0, 0], [0, 0, 0, 0]])
    assert lift["lift"] == pytest.approx(2.6666666667, rel=1e-4)
