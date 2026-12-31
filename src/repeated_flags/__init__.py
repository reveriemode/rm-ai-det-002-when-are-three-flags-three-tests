"""Core statistical, prose-linting, alignment, and policy-rule utilities for RM-AI-DET-002."""

from repeated_flags.alignment import (
    WindowSpan,
    align_paragraph_join_spans,
    map_segments_to_windows,
)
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
    beta_binomial_loglik,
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

__all__ = [
    "WindowSpan",
    "align_paragraph_join_spans",
    "beta_binomial_loglik",
    "beta_binomial_mle",
    "beta_binomial_pmf",
    "beta_binomial_tail_ge",
    "billing_words",
    "blom_rank_normal",
    "check_edit_band",
    "clamp_floating_point_dust",
    "clopper_pearson_ci",
    "evaluate_localized_window_mean",
    "evaluate_paper_count_rule",
    "evaluate_portfolio_segment_rule",
    "evaluate_two_detector_and",
    "exact_lag_variance_decomposition",
    "haldane_likelihood_ratio",
    "kish_effective_sample_size",
    "lint_running_prose",
    "map_segments_to_windows",
    "one_way_anova_icc",
    "pangram_credits",
    "repeat_flag_lift",
    "se_account_in_even_split",
    "word_levenshtein_ratio",
]
