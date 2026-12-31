"""Exact -j join-offset alignment for Pangram 4.2 whole-document segment indices."""

from __future__ import annotations

from collections.abc import Sequence
from dataclasses import dataclass


@dataclass(frozen=True)
class WindowSpan:
    """Character span of a constituent window inside a double-newline joined whole document."""

    window_index: int
    raw_start: int
    raw_end: int
    aligned_start: int
    aligned_end: int

    @property
    def length(self) -> int:
        return max(0, self.aligned_end - self.aligned_start)


def align_paragraph_join_spans(windows: Sequence[str]) -> tuple[str, list[WindowSpan]]:
    """Join windows with double newlines and compute exact -j Pangram segment coordinate spans.

    Pangram 4.2 collapses each '\\n\\n' paragraph join to a single newline character when
    computing segment start_index and end_index, so:
        last_end == len(joined_text) - (len(windows) - 1)
    and constituent window j shifts by -j characters in segment index space.
    """
    joined = "\n\n".join(windows)
    spans: list[WindowSpan] = []
    raw_pos = 0
    for j, w in enumerate(windows):
        raw_start = raw_pos
        raw_end = raw_start + len(w)
        spans.append(
            WindowSpan(
                window_index=j,
                raw_start=raw_start,
                raw_end=raw_end,
                aligned_start=raw_start - j,
                aligned_end=raw_end - j,
            )
        )
        raw_pos = raw_end + 2
    return joined, spans


def map_segments_to_windows(
    spans: Sequence[WindowSpan],
    segments: Sequence[dict[str, object]],
) -> list[dict[str, object]]:
    """Map Pangram returned segments onto aligned window spans.

    Computes per-window character-weighted score, any-touch flag (>= 1 non-human char),
    majority-window coverage flag (score >= 0.25), and strict flag (score > 0.75).
    """
    out: list[dict[str, object]] = []
    for sp in spans:
        wlen = sp.length
        weighted_sum = 0.0
        non_human_chars = 0
        has_ai_generated_segment = False
        for seg in segments:
            s0 = int(seg["start_index"])
            s1 = int(seg["end_index"])
            ov = min(sp.aligned_end, s1) - max(sp.aligned_start, s0)
            if ov <= 0:
                continue
            score = float(seg.get("ai_assistance_score", 0.0))
            label = str(seg.get("label", "Human Written"))
            weighted_sum += ov * score
            if label != "Human Written" or score > 0.0:
                non_human_chars += ov
            if label in ("AI Generated", "AI-Generated", "AI Detected"):
                has_ai_generated_segment = True

        win_score = (weighted_sum / float(wlen)) if wlen > 0 else 0.0
        out.append(
            {
                "window_index": sp.window_index,
                "score": win_score,
                "non_human_chars": non_human_chars,
                "any_touch": non_human_chars >= 1,
                "coverage_ge_025": win_score >= 0.25,
                "strict_gt_075": win_score > 0.75,
                "has_ai_generated_segment": has_ai_generated_segment,
            }
        )
    return out
