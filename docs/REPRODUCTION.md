# Reproduction Guide

Deterministic offline verification and data-provenance guide for `RM-AI-DET-002`. Every headline number in [`paper/main.tex`](../paper/main.tex) is verified programmatically against the locked aggregate JSON files in [`results/`](../results/).

---

## 1. Environment Setup & Fast Offline Verification (`$0`, `< 5s`)

Requires Python 3.10+ and [`uv`](https://docs.astral.sh/uv/).

```bash
uv sync --extra dev
uv run pytest -v
uv run ruff check src scripts tests
uv run python scripts/00_sanity.py
uv run python scripts/05_verify_paper_tables.py
```

- `pytest` runs unit tests verifying exact Beta-Binomial PMF/tail/MLE behavior, Figure 1B analytical tails, sub-`1e-6` dust clamping, exact algebraic lag-covariance variance decomposition, exact `-j` join-offset alignment, Intended Usage prose linting, edit-band validation, and policy rules.
- `05_verify_paper_tables.py` programmatically verifies headline counts, rates, correlations, operating points, and sanitization checks in `paper/main.tex` directly against `results/`.

---

## 2. Script Overview (`scripts/00` to `05`)

| Script | Scope | Cost |
| :--- | :--- | :--- |
| `00_sanity.py` | Verifies Figure 1B Beta-Binomial tails, `-j` join alignment, Clopper-Pearson bounds, and JSON integrity | `$0` |
| `01_kill_test.py` | Audits `configs/kill_test.json` and locked feasibility pilot Go-gate (`results/kill_test/report.json`) | `$0` |
| `02_run_main.py` | Audits `configs/main_study.json`, zero kill-test overlap, and frozen SHA-256 prompt hashes | `$0` |
| `03_analyze.py` | Prints locked aggregate summary across untouched baselines, RQ1 whole-doc ratios, and RQ3 matched rules | `$0` |
| `04_make_figures.py` | Rebuilds `assets/fig_wholedoc_and_roc.svg` and `results/main/interactive_showcase.json` from `results/` | `$0` |
| `05_verify_paper_tables.py` | Programmatically checks `paper/main.tex` cells against locked aggregate JSON outputs | `$0` |

---

## 3. Source Corpora & Licensing Terms

To respect upstream licenses, this repository distributes code, frozen manifests/configs, and locked aggregate JSON results only (zero raw or edited corpus texts and zero raw commercial API logs):

1. **Helsinki Open Theses (`CC BY 4.0`):** 75 pre-2022 theses across law, psychology, ecology, and health (`18` consecutive 85-to-100-word prose windows per thesis).
2. **PubMed Central Open Access (`CC BY 4.0`):** 75 pre-2022 biomedical articles (`18` consecutive 85-to-100-word prose windows per paper).
3. **Stack Exchange Data Dump (`CC BY-SA 4.0`, April 2024 release):** 200 pre-2022 single-editor authors (`5` answers across at least `3` tags, `250` to `295` words) filtered strictly by `SHA256(AccountId) mod 2 == 0` with writer IDs hashed via off-repo salted HMAC-SHA256.
4. **PELIC (`CC BY-NC-ND`, University of Pittsburgh ELI):** 175 learners (`version == 1` first drafts across `5` prompts). Zero original or edited PELIC texts are included or redistributed here.
5. **UKPLab AITDNA (`dycke2026aitdna`):** 362 controlled interactive co-writing sessions (`99` participants, `88` multi-session, `95` human-only sessions) obtained directly under upstream release terms.

All verbatim generation and claim-auditor system prompts (and their pre-scoring SHA-256 hashes) are recorded in `configs/gate3_prompt_freeze.json` and Appendix E of `paper/main.pdf`.

---

## 4. Rebuilding Figures and the LaTeX Manuscript

```bash
# Regenerate headline SVG and interactive showcase JSON
uv run python scripts/04_make_figures.py --config configs/main_study.json

# Compile paper/main.pdf cleanly (requires tectonic)
cd paper && tectonic main.tex
```
