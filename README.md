<p align="center">
  <img src="assets/poster-1600x900.png" alt="Reverie Mode RM-AI-DET-002: Dependence in Repeated AI-Detector Flags" width="100%" />
</p>

<p align="center">
  <strong>Reverie Mode Technical Report <code>RM-AI-DET-002</code></strong><br />
  <a href="https://reveriemode.org/research/ai-detection/002-when-are-three-flags-three-tests"><strong>Research Page</strong></a> &middot;
  <a href="https://reveriemode.org/research/ai-detection/002-when-are-three-flags-three-tests/course"><strong>Interactive Course</strong></a> &middot;
  <a href="paper/main.pdf"><strong>Paper (PDF)</strong></a> &middot;
  <a href="docs/ARCHITECTURE.md"><strong>Code Docs</strong></a> &middot;
  <a href="docs/REPRODUCTION.md"><strong>Reproduction</strong></a> &middot;
  <a href="#citation"><strong>BibTeX</strong></a>
</p>

<p align="center">
  <a href="LICENSE"><img src="https://img.shields.io/badge/License-MIT-6E1423.svg" alt="License: MIT" /></a>
  <a href="pyproject.toml"><img src="https://img.shields.io/badge/Python-3.10%2B-1C1113.svg" alt="Python 3.10+" /></a>
  <a href="https://reveriemode.org"><img src="https://img.shields.io/badge/Reverie%20Mode-reveriemode.org-100306.svg" alt="Reverie Mode" /></a>
</p>

---

## Overview

Single AI-detector flags can be wrong, so schools and conferences often wait for multiple flags across a paper or writer portfolio, or pair two detectors. Across `525` pre-2022 groups, `60` joined-document controls, and `362` controlled `AITDNA` co-writing sessions scored across eight detectors, this measurement study tests when repeated detector outputs stay near independent and when they cluster.

**Short answer:** untouched prose produces zero flags on the tested Pangram 4.2 samples, and isolated single-tool copyedit portfolios stay near independent after sub-`1e-6` dust clamping. Dependence concentrates flags under joined-document scanning, copyedit-sensitive Sapling scores, and hypothetical two-detector binary `AND` confirmation. Because detector labels reflect constructed editing states rather than observed policies or misconduct, repeated flags still require human and source-aware review.

> **New to clustered detection statistics?** Read the visual overview and zero-background interactive course on [reveriemode.org/research/ai-detection/002-when-are-three-flags-three-tests](https://reveriemode.org/research/ai-detection/002-when-are-three-flags-three-tests).

---

## Key Findings

1. **Untouched observations are bounds, not safety guarantees; isolated writer results depend on score cleaning.** Pangram 4.2 flags `0 of 30` untouched whole papers (`B1`, `0/540` windows), `0 of 150` stratified untouched solo passages (95% UB `2.0%`, vs. `22/150` paired `E2`), and `0 of 95` human-only `AITDNA` sessions. After clamping sub-`1e-6` floating-point dust post-hoc, `0 of 3` isolated primary tests reject `rho <= 0.05` (`0.050`, `0.019`, `0.087`, down from `2 of 3` unclamped).
2. **Whole-document scanning couples adjacent windows (`RQ1`).** Scanning `75` heavy-copyedited (`E2`) papers whole yields `0 of 1,338` strict `> 0.75` flags while lifting clamped score ICC from `0.038` to `0.289*` (`78.2%` of excess variance sits in lags `1 to 4`, `n_eff = 3.80`). Under exact `-j` join alignment, majority coverage (`score >= 0.25`) pushes `5 of 75` papers (`6.7%`, all biomedical, `0/38` Helsinki, `5/37` PMC, `14.77x*` two-corpus, `4.07x` 12-cell) past half-flagged at review level (`9 of 75` [`12.0%`, `6.03x*`] under any-touch). Planting a six-window (about 530-word) AI section (`B2`) spills segments across `18 of 60` boundaries into `d = 1`, with a suggestive non-spilling rise at `d = 2` (`8/60` to `14/60` windows across `7/30` to `13/30` papers, unadjusted `p = 0.031`).
3. **Copyedit-associated Sapling clusters and condition-specific segment rules (`RQ2`).** Sapling flags `284 of 985` (`28.83%`) Stack Exchange and `306 of 840` (`36.43%`) PELIC copyedits (`rho = 0.115*` and `0.124*`, pushing `53 of 175` [`30.3%`] learners past three of five). Across `55` matched Stack Exchange authors at `30.9% to 32.1%` passage edits, three-of-five Pangram review triggers track the editing setup (`0/20` GPT, `2/52` Claude, `33/44` `Qwen3-4B`). On violations, whole-text `AI` missed all `263/263` half-AI completions and `128/266` (`48.1%`, `rho_evade = 0.259*`) rewrites, whereas checking `any AI-Generated segment` caught `263/263` (`100%`) completions and `221/266` (`83.1%`) rewrites at `10/4,502` (`0.22%`) Claude `E2` triggers.
4. **Operating-point comparison and localized diagnostics (`RQ3`, `RQ4`).** On `809` matched `E2` vs. `1,589` constructed `RB` texts, hypothetical `Pangram Review AND Sapling >= 0.5` (`43/809` [`5.32%`] triggers, `916/1,589` [`57.65%`] recall) catches fewer cases at higher trigger rates than Pangram's `any AI-Generated segment` check (`2/809` [`0.25%`] triggers, `1,059/1,589` [`66.65%`] recall), though unequal group sizes prevent claiming a universal rule. Paper-wide count `k >= 11` (`5/75` `All-E2`) catches `12 of 30` (`40.0%`) single-section `B2` cases, zero-trigger segment or `> 0.50` window checks catch `17 to 19 of 30` (`56.7% to 63.3%`), an exploratory width-matched six-window diagnostic catches `29 of 30` (`96.7%`) at `4/75` OOF, and post-flag Appeal Replay adds zero AUROC.

---

## Results at a Glance

<p align="center">
  <img src="assets/fig_wholedoc_and_roc.svg" alt="Within-paper lag correlation decay and matched 809 E2 vs 1,589 RB operating curves" width="96%" />
</p>

Selected headline metrics from locked [`results/main/`](results/main/). Full Tables 1 to 4 and Appendix Tables 5 to 17 appear in [`paper/main.pdf`](paper/main.pdf).

| Setting or Decision Rule | Untouched | Constructed `E2` | Constructed `RB` / Multi-Flag Tail |
| :--- | ---: | ---: | :--- |
| Pangram 4.2 untouched baselines (`B1` whole / solo / `AITDNA`) | `0/30`, `0/150`, `0/95` | `22/150` paired flagged `E2` | Zero observed, not zero population risk |
| Whole-doc `E2` majority coverage (`>= 0.25`, `75` papers) | `0/30` (`0.0%`) | `5/75` (`6.7%`) half-flagged | `14.77x*` two-corpus (`4.07x` 12-cell), `0` strict |
| Whole-doc `E2` any-touch (`-j` aligned, `75` papers) | `0/30` (`0.0%`) | `9/75` (`12.0%`) half-flagged | `6.03x*` two-corpus (`rho = 0.261*`), `0` strict |
| Sapling (`>= 0.5`) PELIC L2 copyedits (`175` learners, `840`u) | `2/875` (`0.23%`) | `306/840` (`36.43%`) | `53/175` (`30.3%`) at 3 of 5 (`rho = 0.124*`) |
| Hypothetical binary `AND` (`809 E2` vs. `1,589 RB`) | n/a | `43/809` (`5.32%`) | `916/1,589` (`57.65%`) recall (`LR+ = 10.85`) |
| **Pangram `any AI-Generated segment` (`809 E2` vs. `1,589 RB`)** | `0/150`, `0/30` | **`2/809` (`0.25%`)** | **`1,059/1,589` (`66.65%`)** recall (`LR+ = 269.6`) |
| Whole-doc paper count `k >= 11` (`75 All-E2` vs. `30 B2`) | `0/30` (`0.0%`) | `5/75` (`6.7%`) | `12/30` (`40.0%`) single-section `B2` recall |
| **Whole-doc `any AI-Gen` / `max window > 0.50` (`75` vs. `30`)** | `0/30` (`0.0%`) | **`0/75` (`0.0%`)** | **`17/30` (`56.7%`) / `19/30` (`63.3%`)** `B2` recall |

---

## Quickstart

Requires Python 3.10+ and [`uv`](https://docs.astral.sh/uv/).

```bash
# 1. Install pinned offline environment ($0, no commercial API calls)
uv sync --extra dev

# 2. Run statistical, alignment, prose-lint, and rule unit tests plus lint
uv run pytest -q
uv run ruff check src scripts tests

# 3. Verify Beta-Binomial tails, join-offset alignment, and locked JSONs
uv run python scripts/00_sanity.py

# 4. Programmatically verify paper/main.tex numbers against locked results/
uv run python scripts/05_verify_paper_tables.py
```

For full corpus provenance, `PELIC` (`CC BY-NC-ND`) licensing firewall terms, figure rebuilding, and LaTeX compilation, see [`docs/REPRODUCTION.md`](docs/REPRODUCTION.md). For module layout and exact `-j` alignment contracts, see [`docs/ARCHITECTURE.md`](docs/ARCHITECTURE.md).

---

## Repository Structure

```text
├── assets/                   # README brand poster and real-data headline SVG figure
├── configs/                  # Pre-specified experiment configs & SHA-256 prompt hashes
├── docs/                     # Codebase documentation (ARCHITECTURE.md, REPRODUCTION.md)
├── paper/                    # LaTeX source (main.tex, references.bib, main.pdf, arxiv tarball)
├── results/                  # Locked aggregate JSON/Markdown summaries (zero raw corpus texts)
├── scripts/                  # Deterministic offline verification, audit & figure scripts (00..06)
├── src/repeated_flags/       # Core package (stats, alignment, prose_lint, rules)
└── tests/                    # Pytest suite verifying math, dust clamping, alignment & rules
```

---

## Citation

```bibtex
@misc{khan2027threeflags,
  title         = {Dependence in Repeated AI-Detector Flags: A Multi-Level Measurement Study of Documents, Writers, and Detector Pairs},
  author        = {Khan, Mohammed Sameer},
  year          = {2027},
  howpublished  = {Reverie Mode Technical Report RM-AI-DET-002},
  url           = {https://reveriemode.org/research/ai-detection/002-when-are-three-flags-three-tests}
}
```

## License

MIT License. See [`LICENSE`](LICENSE). Zero raw or edited `PELIC` (`CC BY-NC-ND`) student essays or third-party copyrighted texts are distributed in this repository.
