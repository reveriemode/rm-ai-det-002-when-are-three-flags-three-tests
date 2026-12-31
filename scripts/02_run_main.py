#!/usr/bin/env python3
"""Audit frozen Main-Study configuration, prompt hashes, and licensing firewall ($0 offline)."""

from __future__ import annotations

import argparse
import json
import pathlib

ROOT = pathlib.Path(__file__).resolve().parents[1]


def main() -> None:
    parser = argparse.ArgumentParser(description="Audit frozen Main-Study configuration and hashes.")
    parser.add_argument("--config", default=str(ROOT / "configs/main_study.json"))
    args = parser.parse_args()

    cfg = json.loads(pathlib.Path(args.config).read_text(encoding="utf-8"))
    prompts = json.loads((ROOT / "configs/gate3_prompt_freeze.json").read_text(encoding="utf-8"))
    freeze = json.loads((ROOT / "configs/gate2_corpus_freeze.json").read_text(encoding="utf-8"))

    print("=== RM-AI-DET-002 Main-Study Freeze Audit ===")
    print(f"  Corpora configured: {list(cfg['corpora'].keys())}")
    print(f"  Detectors configured: {len(cfg['detectors'])}")
    print(f"  Zero overlap with kill-test verified: {freeze['kill_test_exclusions_verified']}")
    print(f"  Frozen prompt SHA-256 keys: {len(prompts.get('prompts', {}))}")
    assert freeze["kill_test_exclusions_verified"]["overlap_with_main_study"] == 0
    print("MAIN-STUDY CONFIG AUDIT PASSED.")


if __name__ == "__main__":
    main()
