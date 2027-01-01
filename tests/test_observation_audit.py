"""Regression tests for the bounded, offline observation-level audit."""

from __future__ import annotations

import copy
import importlib.util
from pathlib import Path

import pytest

MODULE_PATH = (
    Path(__file__).resolve().parents[1]
    / "scripts"
    / "06_audit_observation_level_002.py"
)
SPEC = importlib.util.spec_from_file_location("observation_audit_002", MODULE_PATH)
assert SPEC is not None and SPEC.loader is not None
observation_audit = importlib.util.module_from_spec(SPEC)
SPEC.loader.exec_module(observation_audit)


def score_row(
    arm: str,
    base_unit_id: str,
    *,
    group_id: str,
    unit_index: int,
    score: float,
    text_sha256: str | None = None,
    corpus: str = "se",
) -> dict:
    """Construct the retained fields used by the audit, without raw text."""
    unit_id = f"{corpus}_{base_unit_id}"
    return {
        "arm": arm,
        "base_unit_id": base_unit_id,
        "corpus": corpus,
        "group_id": group_id,
        "queue_id": f"{arm.lower()}__{group_id}_{unit_id}_{unit_index}",
        "score": score,
        "text_sha256": text_sha256 or f"{arm.lower()}-{group_id}-{unit_id}-{unit_index}",
        "unit_id": unit_id,
        "unit_index": unit_index,
    }


def crosslink(rows: list[dict]) -> list[dict]:
    """Use separate detector copies so lineage checks remain observable."""
    pangram = copy.deepcopy(rows)
    # A Pangram score must not leak into the explicitly Sapling-only contrasts.
    for row in pangram:
        row["score"] = 0.0
    return observation_audit.link_score_rows(pangram, copy.deepcopy(rows))


def test_audit_requires_equal_unique_and_matching_source_ids() -> None:
    rows = [
        score_row("E1", "u0", group_id="complete", unit_index=0, score=0.1),
        score_row("E1", "u1", group_id="complete", unit_index=1, score=0.9),
        score_row("E2", "u0", group_id="complete", unit_index=0, score=0.6),
        score_row("E2", "u1", group_id="complete", unit_index=1, score=0.6),
        score_row("E1", "u0", group_id="unequal", unit_index=0, score=0.1),
        score_row("E1", "u1", group_id="unequal", unit_index=1, score=0.1),
        score_row("E2", "u0", group_id="unequal", unit_index=0, score=0.6),
        score_row("E1", "u0", group_id="duplicate", unit_index=0, score=0.1),
        score_row("E1", "u0", group_id="duplicate", unit_index=1, score=0.1),
        score_row("E2", "u0", group_id="duplicate", unit_index=0, score=0.6),
        score_row("E2", "u1", group_id="duplicate", unit_index=1, score=0.6),
        score_row("E1", "u0", group_id="mismatched", unit_index=0, score=0.1),
        score_row("E1", "u1", group_id="mismatched", unit_index=1, score=0.1),
        score_row("E2", "u0", group_id="mismatched", unit_index=0, score=0.6),
        score_row("E2", "u2", group_id="mismatched", unit_index=1, score=0.6),
    ]

    result = observation_audit.audit(crosslink(rows), draws=20)

    assert result["group_count"]["se"] == 1
    assert result["source_group_coverage"]["se"] == 4
    assert result["excluded_source_group_counts_by_reason"]["se"] == {
        "Missing arm or unequal source-group sizes": 1,
        "Duplicate source-unit identifiers within an arm": 1,
        "Different source-unit identifiers despite equal row counts": 1,
    }
    block = result["per_source"]["se"]
    assert block["n_source_groups"] == 1
    assert block["e1_score_gte_05_rate"] == pytest.approx(0.5)
    assert block["e2_score_gte_05_rate"] == pytest.approx(1.0)
    assert block["e2_minus_e1_pp"] == pytest.approx(50.0)
    assert block["n_rows_per_arm"] == 2
    assert result["pooled_matched_e1_e2_difference_pp"] == pytest.approx(50.0)
    assert result["pooled_matched_e1_e2_source_group_bootstrap_95_ci_pp"] == [50.0, 50.0]


def test_audit_rejects_source_matches_with_different_protocol_positions() -> None:
    rows = [
        score_row("E1", "u0", group_id="position", unit_index=0, score=0.1),
        score_row("E1", "u1", group_id="position", unit_index=1, score=0.1),
        score_row("E2", "u0", group_id="position", unit_index=0, score=0.6),
        score_row("E2", "u1", group_id="position", unit_index=2, score=0.6),
    ]

    result = observation_audit.audit(crosslink(rows), draws=20)

    assert result["group_count"]["se"] == 0
    assert result["pooled_matched_e1_e2_difference_pp"] is None
    assert result["pooled_matched_e1_e2_source_group_bootstrap_95_ci_pp"] is None
    assert result["excluded_source_group_counts_by_reason"]["se"] == {
        "Different protocol identifiers or positions between matched arms": 1
    }


def test_cross_detector_link_requires_unique_keys_and_identical_lineage() -> None:
    row = score_row("E1", "u0", group_id="linked", unit_index=0, score=0.1)
    with pytest.raises(ValueError, match="lineage key is not unique"):
        observation_audit.link_score_rows([row, copy.deepcopy(row)], [row])

    other_lineage = copy.deepcopy(row)
    other_lineage["group_id"] = "different"
    with pytest.raises(ValueError, match="Source lineage mismatch"):
        observation_audit.link_score_rows([row], [other_lineage])

    other_text = copy.deepcopy(row)
    other_text["text_sha256"] = "different-text"
    with pytest.raises(ValueError, match="no identical edited-text Pangram link"):
        observation_audit.link_score_rows([row], [other_text])
