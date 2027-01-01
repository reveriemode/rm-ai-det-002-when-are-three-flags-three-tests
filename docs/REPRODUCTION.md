# Verification and Evidence Limits

`RM-AI-DET-002` measures clustering in detector scores and operational labels. It does not turn them into independent authorship tests or prove misconduct. This guide distinguishes aggregate verification from raw-experiment reconstruction.

## 1. Offline checks

From this repository's root, with the existing pinned `uv` environment:

```bash
uv run --offline pytest -q
uv run --offline ruff check src scripts tests
uv run --offline python scripts/00_sanity.py
uv run --offline python scripts/05_verify_paper_tables.py
```

These commands spend no money and make no commercial detector calls. If the environment is absent, `uv sync --extra dev` installs it first; package installation may require public downloads. No detector credentials are needed.

- `pytest` covers beta-binomial and lag calculations, alignment, score cleaning, rules, and the new source-group regression tests.
- `00_sanity.py` checks selected analytical calculations and aggregate integrity.
- `05_verify_paper_tables.py` compares paper assertions with stored aggregate values and the new matched-score audit. It is not independent scientific reproduction.
- `01_kill_test.py`, `02_run_main.py`, `03_analyze.py`, and `04_make_figures.py` audit manifests or create summaries and figures from supplied results; they do not rerun the raw commercial experiment.

## 2. Corrected source-group audit

This analysis uses the retained, crosslinked `E1` and `E2` score records only. Sapling `response.score >= 0.5` defines `F=1`. Pangram appears solely in the input crosslink, not as the Sapling score. A protocol `unit_id` or `unit_index` locates a passage in a scored set; it is not writing chronology, verified authorship, or an operational escalation.

The audit excludes unequal arms, duplicate identifiers within an arm, and mismatched source-unit identifiers or protocol positions. Equal arm sizes alone do not establish a match. Exactly two equal-sized PMC groups fail that check: `pmc_D1_p05`, where position 10 is only in E1 and position 09 is only in E2; and `pmc_D1_r2_00`, where position 08 is only in E1 and position 09 is only in E2. No rows are imputed or sorted across those positions to create a match.

The 129 usable groups are: Helsinki 16, PMC 17, Stack Exchange 57, PELIC 39. Using 4,000 source-group resamples with seeds 101, 103, and 107, the descriptive Sapling E2-minus-E1 differences are:

| Source | Difference in percentage points | Source-group 95% bootstrap interval |
|---|---:|---:|
| Helsinki | 6.60 | [3.47, 10.07] |
| PMC | 6.54 | [2.29, 11.44] |
| Stack Exchange | 18.25 | [13.68, 23.16] |
| PELIC | 19.49 | [12.82, 26.67] |
| Equal-weight pooled | 15.63 | [12.43, 18.75] |

Pooled weighting assigns equal weight to each retained group, not to each row. These intervals do not repair small selected slices, unequal source sizes, coupled model, prompt, and pipeline conditions, protocol attrition, or selection after other protocol inspection. A negative difference remains possible in each source; PELIC includes a retained zero-count. The appendix `app:matched_score_audit` supplies the complete inventory and exclusions. The generated JSON is `results/main/cold_review_observation_audit.json`.

To rerun the audit with separately retained local score rows:

```bash
uv run --offline python scripts/06_audit_observation_level_002.py \
  --scores <LOCAL_SCORES_DIR> \
  --output results/main/cold_review_observation_audit.json
```

The auditor saves both score-file SHA-256 hashes in the JSON. It does not repair joined offsets, reconstruct missing source text, or supply held-out ROC/PR evaluation. A valid audit rerun must reproduce the 129-group and 5,762-crosslinked-row counts and identity exclusions, not merely equal arm totals.

## 3. Public release and missing experiments

The release contains locked result JSON, Markdown summaries, frozen protocol configurations, figure assets, and checking code. It does not contain raw or edited corpus texts, raw commercial calls, raw generated passages, or per-window records complete enough to regenerate every beta-binomial fit, join, threshold, fold, or policy result.

Aggregate checks therefore do not close these review requirements: row-level release; a frozen clamp validated out of sample; randomized matched-editor comparison; blind semantic-equivalence ratings; fresh varied violation geometry; source-family fold snapshots; temporal submission analysis; conditional sensitivity and specificity; and policy-risk/workload validation. The 95 asymmetric human-only singleton sessions are controls, not 95 dependent writer trajectories. The 30-source, six-window result is a selected-geometry demonstration, not deployment validation. Pooled trigger rates and order statistics are not calibrated posterior misconduct probabilities or legal evidence.

Where zero events are observed, retain uncertainty and the sampling unit. A one-sided 95% independent-binomial zero-event bound is approximately 3.92% for 0/75 and 9.50% for 0/30. Dependence between windows or repeated source use prevents interpreting every row as an independent paper or writer. No observed flags means exactly that, not zero population risk.

## 4. Source corpora and licensing

1. **Helsinki Open Theses (`CC BY 4.0`):** 75 pre-2022 theses across law, psychology, ecology, and health; 18 consecutive prose windows per retained protocol document.
2. **PubMed Central Open Access (`CC BY 4.0`):** 75 pre-2022 biomedical articles; 18 windows per retained protocol document.
3. **Stack Exchange Data Dump (`CC BY-SA 4.0`):** 200 pre-2022 authors across 5 answers, with protocol-specific attrition.
4. **PELIC (`CC BY-NC-ND`, University of Pittsburgh ELI):** 175 learners across five first-draft prompts. Raw and edited PELIC text is excluded from the release.
5. **UKPLab AITDNA:** 362 controlled co-writing sessions, 99 participants, 88 multi-session participants, and 95 human-only singleton controls.

Frozen prompt text and hashes are in `configs/gate3_prompt_freeze.json` and the paper's prompt appendix. A source license may authorize lawful retention without authorizing publication of every observation. Do not interpret a text-free request as permission to erase separately required raw-data governance and retention.

## 5. Assets and PDF

```bash
uv run --offline python scripts/04_make_figures.py --config configs/main_study.json
tectonic --keep-logs --keep-intermediates main.tex
pdftotext -layout main.pdf main.txt
```

Run Tectonic from `paper/`. If its dependency cache is empty, it may download public font packages. `pdftotext` comes from Poppler. Rebuild the standalone arXiv archive only as a separate, explicitly checked artifact update; no archive is published by these commands.
