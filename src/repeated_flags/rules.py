"""Multi-flag decision rules compared in RM-AI-DET-002 (whole-document and 5-essay portfolios)."""

from __future__ import annotations

from collections.abc import Sequence

import numpy as np


def evaluate_paper_count_rule(window_flags: Sequence[int | bool], k_min: int) -> bool:
    """Escalate a paper when at least k_min constituent windows trigger."""
    return sum(int(bool(x)) for x in window_flags) >= int(k_min)


def evaluate_localized_window_mean(
    window_scores: Sequence[float],
    width: int,
    threshold: float,
) -> tuple[bool, float]:
    """Escalate when the maximum contiguous width-window mean score exceeds threshold."""
    arr = np.asarray(window_scores, dtype=np.float64)
    if width <= 0 or len(arr) == 0:
        return False, 0.0
    eff_w = min(int(width), len(arr))
    kernel = np.ones(eff_w, dtype=np.float64) / float(eff_w)
    means = np.convolve(arr, kernel, mode="valid")
    peak = float(np.max(means))
    return bool(peak > threshold), peak


def evaluate_two_detector_and(
    pangram_review: bool,
    sapling_score: float,
    sapling_threshold: float = 0.5,
) -> bool:
    """Hypothetical binary two-detector confirmation rule: Pangram Review AND Sapling >= 0.5."""
    return bool(pangram_review and (float(sapling_score) >= sapling_threshold))


def evaluate_portfolio_segment_rule(
    num_ai_segments_per_doc: Sequence[int],
    min_docs: int = 1,
) -> bool:
    """Escalate a multi-submission portfolio when at least min_docs contain an AI-Generated segment."""
    hits = sum(1 for cnt in num_ai_segments_per_doc if int(cnt) >= 1)
    return hits >= int(min_docs)
