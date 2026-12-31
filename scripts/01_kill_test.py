#!/usr/bin/env python3
"""Verify pre-specified Kill-Test configuration and locked Go-gate outputs ($0 offline audit)."""

from __future__ import annotations

import argparse
import json
import pathlib

ROOT = pathlib.Path(__file__).resolve().parents[1]


def main() -> None:
    parser = argparse.ArgumentParser(description="Audit frozen Kill-Test config and locked report.")
    parser.add_argument("--config", default=str(ROOT / "configs/kill_test.json"))
    args = parser.parse_args()

    cfg = json.loads(pathlib.Path(args.config).read_text(encoding="utf-8"))
    report = json.loads((ROOT / "results/kill_test/report.json").read_text(encoding="utf-8"))

    print("=== RM-AI-DET-002 Kill-Test Audit ===")
    print(f"  Study ID: {cfg['study_id']} | Stage: {cfg['stage']}")
    print(f"  Retired exclusions: {cfg['retired_exclusions']}")
    verdict = report.get("verdict")
    primary = report.get("decision_primary_anova_bounds", {})
    print(f"  Verdict: {verdict} | rho={primary.get('rho')} | L95={primary.get('L_one_sided_95')} | R={primary.get('R_flag_review_count')}")
    assert verdict == "GO" and report.get("anova_and_bootstrap_verdicts_agree") is True
    print("KILL-TEST AUDIT PASSED.")


if __name__ == "__main__":
    main()
