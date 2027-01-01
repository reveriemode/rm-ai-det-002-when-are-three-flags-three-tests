"""Recompute bounded RM-AI-DET-002 score diagnostics without detector calls.

The score files contain edited-text hashes and source lineage, not source text.
This post-hoc audit uses Sapling scores. Pangram rows verify cross-detector
lineage and repeated-sentinel exclusions; Pangram scores do not enter the
reported source-group differences. Editing states are protocol assignments,
not author labels, policy determinations, or misconduct observations.
"""
from __future__ import annotations

import argparse
import collections
import hashlib
import json
from pathlib import Path

import numpy as np

SOURCES = ("helsinki", "pmc", "se", "pelic")
LINK_FIELDS = ("unit_id", "base_unit_id", "group_id", "corpus", "unit_index")


def load(path: Path) -> list[dict]:
    return [json.loads(line) for line in path.read_text().splitlines() if line.strip()]


def file_sha256(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()


def source_label(row: dict) -> str:
    if row["corpus"] in {"stackexchange", "se"} or str(row["corpus"]).startswith("se_"):
        return "se"
    return row["corpus"]


def link_score_rows(pangram_rows: list[dict], sapling_rows: list[dict]) -> list[dict]:
    """Verify same-edited-text lineage independently of either detector score."""
    pg = [row for row in pangram_rows if row["arm"] in {"E1", "E2"}]
    sp = [row for row in sapling_rows if row["arm"] in {"E1", "E2"}]

    def key(row: dict) -> tuple[str, str, str]:
        return row["text_sha256"], row["arm"], row["queue_id"]

    by_key = {key(row): row for row in pg}
    if len(by_key) != len(pg) or len({key(row) for row in sp}) != len(sp):
        raise ValueError("Detector lineage key is not unique")

    rows = []
    for sapling in sp:
        lookup = key(sapling)
        if lookup not in by_key:
            raise ValueError("Sapling row has no identical edited-text Pangram link")
        pangram = by_key.pop(lookup)
        for field in LINK_FIELDS:
            if pangram[field] != sapling[field]:
                raise ValueError(f"Source lineage mismatch in {field}")
        # This assertion concerns text identity, never score equality.
        if pangram["text_sha256"] != sapling["text_sha256"]:
            raise ValueError("Edited-text hash mismatch")
        rows.append({
            **{field: pangram[field] for field in LINK_FIELDS},
            "arm": pangram["arm"],
            "queue_id": pangram["queue_id"],
            "text_sha256": pangram["text_sha256"],
            "sapling_score": float(sapling["score"]),
            "source": source_label(pangram),
        })
    if by_key or len(rows) != len(pg):
        raise ValueError("Pangram and Sapling E1/E2 rows do not crosslink one-to-one")
    return rows


def booleans(rows: list[dict]) -> list[bool]:
    return [row["sapling_score"] >= 0.5 for row in rows]


def bootstrap(values: list[float], draws: int, seed: int) -> list[float]:
    """Resample complete source groups, never rows or scores within groups."""
    if draws < 1:
        raise ValueError("Bootstrap draws must be positive")
    array = np.asarray(values, dtype=float)
    if len(array) == 0:
        raise ValueError("No complete source groups")
    resamples = np.random.default_rng(seed).choice(
        array, (draws, len(array)), replace=True
    )
    return np.quantile(resamples.mean(axis=1), [0.025, 0.975]).tolist()


def summarize(blocks: list[dict], draws: int) -> dict:
    e1 = np.asarray([block["e1_flag_rate"] for block in blocks])
    e2 = np.asarray([block["e2_flag_rate"] for block in blocks])
    lead_e1 = np.asarray([block["e1_first_two_any_flag"] for block in blocks], dtype=float)
    lead_e2 = np.asarray([block["e2_first_two_any_flag"] for block in blocks], dtype=float)
    positions = {"e1_zero_e2_one": 0, "e1_one_e2_zero": 0, "both": 0, "neither": 0}
    n_rows = 0
    for block in blocks:
        for name in positions:
            positions[name] += block["position_counts"][name]
        n_rows += block["n_texts_per_arm"]
    return {
        "n_source_groups": len(blocks),
        "group_size": sorted({block["n_texts_per_arm"] for block in blocks}),
        "e1_score_gte_05_rate": float(e1.mean()),
        "e2_score_gte_05_rate": float(e2.mean()),
        "e2_minus_e1_pp": float(100 * (e2 - e1).mean()),
        "e2_minus_e1_source_group_bootstrap_95_ci_pp": (
            100 * np.asarray(bootstrap((e2 - e1).tolist(), draws, 101))
        ).tolist(),
        "n_rows_per_arm": n_rows,
        "protocol_position_counts_not_text_pairs": positions,
        "first_two_protocol_positions": {
            "e1_groups_with_any_flag": int(lead_e1.sum()),
            "e2_groups_with_any_flag": int(lead_e2.sum()),
            "n_groups": len(blocks),
            "e2_minus_e1_group_rate_difference_95_ci": bootstrap(
                (lead_e2 - lead_e1).tolist(), draws, 103
            ),
            "definition": (
                "Descriptive first two deterministic protocol positions, not the missing "
                "independent-writer replay or a likelihood ratio"
            ),
        },
    }


def audit(rows: list[dict], draws: int) -> dict:
    grouped = collections.defaultdict(lambda: collections.defaultdict(list))
    for row in rows:
        grouped[(row["source"], row["group_id"])][row["arm"]].append(row)

    per_source: dict[str, list[dict]] = {source: [] for source in SOURCES}
    source_group_counts = collections.Counter()
    excluded = collections.defaultdict(collections.Counter)
    identity_exclusions = []
    for (source, group_id), arms in sorted(grouped.items()):
        source_group_counts[source] += 1
        if source not in SOURCES:
            excluded[source]["Unsupported source label"] += 1
            continue
        if set(arms) != {"E1", "E2"} or len(arms["E1"]) != len(arms["E2"]):
            excluded[source]["Missing arm or unequal source-group sizes"] += 1
            continue

        e1_by_base = {row["base_unit_id"]: row for row in arms["E1"]}
        e2_by_base = {row["base_unit_id"]: row for row in arms["E2"]}
        if len(e1_by_base) != len(arms["E1"]) or len(e2_by_base) != len(arms["E2"]):
            excluded[source]["Duplicate source-unit identifiers within an arm"] += 1
            continue
        if set(e1_by_base) != set(e2_by_base):
            reason = "Different source-unit identifiers despite equal row counts"
            excluded[source][reason] += 1
            identity_exclusions.append({
                "source": source,
                "group_id": group_id,
                "reason": reason,
                "e1_sources": sorted(e1_by_base),
                "e2_sources": sorted(e2_by_base),
            })
            continue
        if any(
            e1_by_base[base]["unit_id"] != e2_by_base[base]["unit_id"]
            or e1_by_base[base]["unit_index"] != e2_by_base[base]["unit_index"]
            for base in e1_by_base
        ):
            excluded[source]["Different protocol identifiers or positions between matched arms"] += 1
            continue

        # Match the same base source, then order by its deterministic protocol index.
        base_ids = sorted(e1_by_base, key=lambda base: (e1_by_base[base]["unit_index"], base))
        e1 = [e1_by_base[base] for base in base_ids]
        e2 = [e2_by_base[base] for base in base_ids]
        e1_flags = booleans(e1)
        e2_flags = booleans(e2)
        per_source[source].append({
            "source": source,
            "group_id": group_id,
            "n_texts_per_arm": len(e1),
            "position_counts": {
                "e1_zero_e2_one": sum(not a and b for a, b in zip(e1_flags, e2_flags, strict=True)),
                "e1_one_e2_zero": sum(a and not b for a, b in zip(e1_flags, e2_flags, strict=True)),
                "both": sum(a and b for a, b in zip(e1_flags, e2_flags, strict=True)),
                "neither": sum(not a and not b for a, b in zip(e1_flags, e2_flags, strict=True)),
            },
            "e1_flag_rate": float(np.mean(e1_flags)),
            "e2_flag_rate": float(np.mean(e2_flags)),
            "e1_first_two_any_flag": any(e1_flags[:2]),
            "e2_first_two_any_flag": any(e2_flags[:2]),
        })

    all_blocks = [block for source in SOURCES for block in per_source[source]]
    differences = [block["e2_flag_rate"] - block["e1_flag_rate"] for block in all_blocks]
    pooled_difference = 100 * float(np.mean(differences)) if differences else None
    pooled_interval = (
        (100 * np.asarray(bootstrap(differences, draws, 107))).tolist()
        if differences
        else None
    )
    return {
        "scope": (
            "Sapling response.score >= 0.5 on frozen constructed E1/E2 arms. "
            "Post-hoc, not a validated authorship or misconduct classifier."
        ),
        "resampling_unit": (
            "Complete source group, with all source-matched rows retained. This is a linkage "
            "and resampling unit, not a count of independent writers or misconduct cases."
        ),
        "source_group_coverage": dict(source_group_counts),
        "excluded_source_group_counts_by_reason": {
            source: dict(reasons) for source, reasons in sorted(excluded.items())
        },
        "source_identity_exclusions": identity_exclusions,
        "group_count": {source: len(per_source[source]) for source in SOURCES},
        "per_source": {
            source: summarize(per_source[source], draws)
            for source in SOURCES
            if per_source[source]
        },
        "pooled_matched_e1_e2_difference_pp": pooled_difference,
        "pooled_matched_e1_e2_source_group_bootstrap_95_ci_pp": pooled_interval,
        "pooled_weighting": "Equal weight per retained source group, not per text or source corpus",
        "protocol_order_note": (
            "Rows align by base_unit_id, then deterministic unit_index. E1/E2 edited texts "
            "are not asserted identical, positions are not chronological writing history, "
            "and frozen E1/E2 generation rules differ. No likelihood ratio is inferred."
        ),
        "not_established": [
            "Five joined PELIC units and nine joined Helsinki/PMC units are not equal-size input units. They must not be exchanged as matched absolute joins.",
            "Joined whole-document Sapling AUROC and nine-span Pangram location features cannot be reconstructed from these solo-window scores.",
            "The protocol E1/E2 slots share generators and repeated sources; they do not establish independent-writer escalation.",
            "Cross-corpus or cross-editor E2/E1 rankings are not genuine-writer estimates.",
            "Maximum nine-segment Pangram miss rates are not calibrated false-positive guarantees for long-session workflows.",
            "Kish effective sizes describe a count model, not authors, misconduct observations, or independent students.",
        ],
    }


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("--scores", type=Path, required=True)
    parser.add_argument("--output", type=Path, required=True)
    parser.add_argument("--draws", type=int, default=4000)
    args = parser.parse_args()
    pg_path = args.scores / "pangram_main_9780.jsonl"
    sp_path = args.scores / "sapling_main_14175.jsonl"
    pangram = load(pg_path)
    sapling = load(sp_path)
    rows = link_score_rows(pangram, sapling)
    sentinels = [row for row in pangram if row["arm"] == "VERSION_SENTINEL_E2"]

    digest_inputs = hashlib.sha256()
    for path in (pg_path, sp_path):
        digest_inputs.update(path.name.encode("utf-8"))
        digest_inputs.update(b"\0")
        digest_inputs.update(file_sha256(path).encode("ascii"))
        digest_inputs.update(b"\0")
    results = {
        "status": (
            "PARTIAL: retained observation-level scores support bounded source-group "
            "diagnostics; raw commercial responses and joined-text reconstruction are "
            "not established by this artifact"
        ),
        "input_type": (
            "Processed per-call score records with edited-text hashes and source lineage. "
            "These are not raw commercial request/response archives."
        ),
        "input_sha256": {path.name: file_sha256(path) for path in (pg_path, sp_path)},
        "audit_code_and_inputs_sha256": hashlib.sha256(
            Path(__file__).read_bytes() + digest_inputs.digest()
        ).hexdigest(),
        "free_parameters": {
            "estimand": (
                "Equal-weight mean within-source-group E2-minus-E1 difference in Sapling "
                "score >= 0.5 rates; constructed scores are not misconduct observations"
            ),
            "detector": "Sapling v20261210 response.score",
            "score_threshold": 0.5,
            "source_group_resamples": args.draws,
            "bootstrap_seeds": {
                "rate_difference": 101,
                "first_two_position_difference": 103,
                "pooled_rate_difference": 107,
            },
        },
        "retained_row_counts": {
            "pangram": len(pangram),
            "sapling": len(sapling),
            "crosslinked_sapling_E1_E2": len(rows),
            "distinct_crosslinked_edited_text_hashes": len({row["text_sha256"] for row in rows}),
        },
        "lineage_verification": {
            "cross_detector_same_text": (
                "Pangram and Sapling rows match on text_sha256, arm, queue_id, and five "
                "source-lineage fields; no detector score is used to establish identity"
            ),
            "E1_E2_source_matching": (
                "Arms match on base_unit_id, unit_id, and unit_index. Equal group sizes alone "
                "are insufficient; groups with different source-unit sets or protocol positions "
                "are excluded without imputation."
            ),
            "pangram_score_role": "No Pangram score enters the E2-minus-E1 calculations",
        },
        "repeated_sentinel_records": {
            "n_records": len(sentinels),
            "n_distinct_texts": len({row["text_sha256"] for row in sentinels}),
            "handling": "Excluded from content-ID crosslinks; saved lineage preserved",
        },
        "observable_definitions": {
            "D_review": "Pangram prediction_short AI or Mixed, a detector label",
            "D_pangram_strict": "Pangram prediction_short AI, a second detector label",
            "D_operating_point": "Sapling response.score >= 0.5 on solo edited texts",
            "H_local_edit": "Protocol-assigned E1/E2 condition, not observed natural collaboration",
            "P_applicable_policy": "Unobserved. Assessed semester, institution, permitted assistance, and policy are unknown",
            "A_workflow_action": "Unobserved. No review, sanction, or institutional decision occurred",
        },
        "matched_operating_audit": audit(rows, args.draws),
        "not_reconstructed": [
            "Original five-window writer-feature records, exact two-prior-position intersections, and their projection onto new documents",
            "E2 joined whole-document location scores and their alignment to Pangram public-window segmentation",
            "Fresh validation on real writer histories and human semantic-preservation ratings",
            "No universal escalation, count, span, text-reach, or score rule follows",
        ],
    }
    args.output.parent.mkdir(parents=True, exist_ok=True)
    args.output.write_text(json.dumps(results, indent=2) + "\n")
    compact = {
        "status": results["status"],
        "retained_row_counts": results["retained_row_counts"],
        "group_count": results["matched_operating_audit"]["group_count"],
        "per_source": results["matched_operating_audit"]["per_source"],
        "pooled_pp": results["matched_operating_audit"]["pooled_matched_e1_e2_difference_pp"],
    }
    print(json.dumps(compact, indent=2))


if __name__ == "__main__":
    main()
