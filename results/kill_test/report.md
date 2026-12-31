# Gate 1 Kill-Test Report: Paper 002 (Three Flags Are Not Three Tests)

**Pre-Registered Outcome:** **`GO`**
**Completed UTC:** `2026-12-29T16:28:18Z`
**Paper 002 Spend:** `840` Pangram 4.2 credits (`$42.00` of `$42.00` cap) and `$2.4395` Sapling `20261210` (`487,904` characters of `$2.50` cap; `$0.00` cash).
**Detector Versions Verified:** Pangram `4.2`, Sapling `20261210` (`zero_retention: true`).

## 1. Fixed Pre-Registered Decision Table Evaluation

Evaluated strictly against the fixed table in `KILL-TEST.md` (no rule or threshold changed after scoring):

| Quantity | Symbol | Observed Value | Go Condition | Kill Condition | Status |
|:--|:--|:--|:--|:--|:--|
| Pangram 4.2 `Flag_Review` count across 680 `E2` units | `R` | **`45 / 680` (`6.62%`)** | `R >= 34` (`5.0%`) | `R <= 6` (`< 1.0%`) | `R >= 34` is `True` (`R <= 6` is `False`) |
| Within-document rank-normalized ICC of `ai_assistance_score` (40 docs x 15 windows) | `rho` | **`0.1072`** (raw `0.0591`) | `rho >= 0.05` | n/a | `rho >= 0.05` is `True` |
| One-sided 95% lower bound on `rho` (exact ANOVA F; bootstrap `0.0538`) | `L` | **`0.0608`** | `L > 0` | n/a | `L > 0` is `True` |
| One-sided 95% upper bound on `rho` (exact ANOVA F; bootstrap `0.1595`) | `U` | **`0.1801`** | n/a | `U < 0.05` | `U < 0.05` is `False` |
| **Pre-Registered Verdict** | | **`GO`** (bootstrap cross-check: **`GO`**) | All 3 Go checks true | Either Kill check true | Move to Gate 2 of PLAN.md (corpus build and freeze), then the main study. |

## 2. Measure A: Pangram 4.2 Flag Counts and Multi-Flag Rule Audit

`Flag_Strict` counts units labeled `AI` (`AI-Generated`). `Flag_Review` counts units labeled `AI` or `Mixed` (`AI-Assisted`).

| Stratum | Groups x Units | Units | `Flag_Strict` (`AI`) | `Mixed` Only | `Flag_Review` (`AI` + `Mixed`) | Mean `ai_assistance_score` (Median, P90) |
|:--|:--|:--|:--|:--|:--|:--|
| **All Kill-Test Units** | `60` groups | `680` | `0` (`0.00%`) | `45` (`6.62%`) | **`45` (`6.62%`)** | `0.0295` (`0.0000`, `0.0000`) |
| Long-Doc Solo Windows | `40 x 15` | `600` | `0` (`0.00%`) | `44` (`7.33%`) | `44` (`7.33%`) | `0.0328` (`0.0000`, `0.0000`) |
| Helsinki Thesis Windows | `20 x 15` | `300` | `0` (`0.00%`) | `17` (`5.67%`) | `17` (`5.67%`) | `0.0244` (`0.0000`, `0.0000`) |
| PubMed Central Windows | `20 x 15` | `300` | `0` (`0.00%`) | `27` (`9.00%`) | `27` (`9.00%`) | `0.0412` (`0.0000`, `0.0000`) |
| History SE Answers (tag-disjoint) | `20 x 4` | `80` | `0` (`0.00%`) | `1` (`1.25%`) | `1` (`1.25%`) | `0.0047` (`0.0000`, `0.0000`) |

### Document-Level Multi-Flag Accumulation on the 40 Long Documents (`Flag_Review`, 10,000-shuffle independence baseline)

| Document Rule (out of 15 solo windows) | Observed Documents | Observed Share | Independence Expected Docs (Share) | Rule Inflation Ratio |
|:--|:--|:--|:--|:--|
| `any_window_flagged_ge_1_of_15` | `22 / 40` | `55.00%` | `27.38` (`68.45%`) | `0.80x` |
| `three_windows_flagged_ge_3_of_15` | `4 / 40` | `10.00%` | `3.62` (`9.05%`) | `1.10x` |
| `half_windows_flagged_ge_8_of_15` | `0 / 40` | `0.00%` | `0.00` (`0.00%`) | `n/a` |
| `eighty_pct_windows_flagged_ge_12_of_15` | `0 / 40` | `0.00%` | `0.00` (`0.00%`) | `n/a` |

## 3. Measures B, C, and D: Within-Document Score Clustering, Flag Clustering, and Edit-Dose Adjustment

| Measure & Subset | Rank-Norm ICC (`rho`) | Raw ICC | One-Sided 95% ANOVA (`L`, `U`) | Two-Sided 95% ANOVA CI | One-Sided 95% Boot (`L`, `U`) | One-Sided `p` vs `0` (`p` vs `0.05`) |
|:--|:--|:--|:--|:--|:--|:--|
| **Measure B Primary: Pangram 4.2 `ai_assistance_score` (40 docs x 15)** | **`0.1072`** | `0.0591` | **`0.0608`, `0.1801`** | `[0.0533, 0.1967]` | `0.0538`, `0.1595` | `0.000000` (`0.017501`) |
| Measure B: Helsinki Theses Only (`20 x 15`) | `0.0535` | `-0.0043` | `0.0091`, `0.1434` | `[0.0026, 0.1665]` | `-0.0033`, `0.1070` | `0.018101` (`0.423542`) |
| Measure B: PubMed Central Only (`20 x 15`) | `0.1588` | `0.0933` | `0.0831`, `0.2953` | `[0.0715, 0.3271]` | `0.0755`, `0.2351` | `0.000000` (`0.004256`) |
| **Measure D: Adjusted for `word_edit_ratio` (`R^2 = 0.0038`)** | **`0.1064`** | `0.1064` | `0.0602`, `0.1790` | `[0.0527, 0.1956]` | `0.0515`, `0.1563` | `0.000000` (`0.018672`) |
| **Measure D: Adjusted for `word_edit_ratio + billing_words` (`R^2 = 0.0040`)** | **`0.1061`** | `0.1061` | `0.0599`, `0.1786` | `[0.0525, 0.1952]` | `0.0513`, `0.1556` | `0.000000` (`0.019198`) |

### Measure C: Within-Document Binary Flag Clustering (`40 x 15` Long-Doc Windows)

| Cut-Off | Flagged Windows | Beta-Binomial MLE `rho` (Profile 95% CI) | GEE Exchangeable `rho` | ANOVA Binary ICC (Boot 95% CI) | Repeat-Flag Lift |
|:--|:--|:--|:--|:--|:--|
| `Flag_Review` (`AI` or `Mixed`) | `44 / 600` (`7.33%`) | `0.0562` (`[0.0108, 0.1475]`) | `0.0505` | `0.0533` (`[0.0062, 0.0982]`) | `1.638x` |
| `Flag_Strict` (`AI`) | `0 / 600` (`0.00%`) | n/a (degenerate count) | n/a | n/a | n/a |

### Measure D Details: Realized `E2` Word Edit Distance

- **All 680 units:** min `25.00%`, p10 `29.66%`, median `34.04%`, mean `33.86%` (SD `3.16%`), p90 `37.93%`, max `40.00%` (100% of units strictly inside `25.0%` to `40.0%`).
- **600 long-doc windows:** min `25.00%`, median `34.07%`, mean `34.00%`, max `40.00%`. Within-document ICC of realized `word_edit_ratio` itself is `-0.0138`, and Spearman correlation between `word_edit_ratio` and Pangram `ai_assistance_score` is `-0.0708`.
- **80 History SE answers:** min `25.62%`, median `32.12%`, mean `32.84%`, max `40.00%`.

## 4. Measure E: Sapling `20261210` and Cross-Detector Dependence

- **Sapling `20261210` flag rate (`score >= 0.5`):** `48 / 680` (`7.06%`) overall; `46 / 600` (`7.67%`) on long-document windows; `2 / 80` (`2.50%`) on History SE answers.
- **Sapling within-document score ICC (`40 x 15` windows):** rank-normalized `rho = 0.0779` (one-sided 95% ANOVA `L = 0.0382`, `U = 0.1417`; dose-adjusted `rho_adj = 0.0763`).
- **Sapling binary `score >= 0.5` flag clustering (`40 x 15` windows):** Beta-Binomial MLE `rho = 0.0212` (profile 95% CI `[0.0, 0.08499]`), GEE exchangeable `rho = 0.0179`, repeat-flag lift `1.215x`.

### Cross-Detector Dependence Across All 680 `E2` Units

| Detector Pair | Spearman Score Corr | Detector A Flag Rate | Detector B Flag Rate | Observed Double-Flag Rate | Independence Product | Double-Flag Ratio |
|:--|:--|:--|:--|:--|:--|:--|
| Pangram 4.2 (Flag_Review) vs Sapling 20261210 (>= 0.5) | `0.3118` | `6.62%` | `7.06%` | `9 / 680` (`1.32%`) | `0.47%` | `2.83x` |
| Pangram 4.2 (Flag_Strict) vs Sapling 20261210 (>= 0.5) | `0.3118` | `0.00%` | `7.06%` | `0 / 680` (`0.00%`) | `0.00%` | `n/a` |
| Pangram 4.2 vs EditLens (shared Pangram lineage) | `0.0412` | n/a | n/a | n/a | n/a | n/a |
| Pangram 4.2 vs ModernBERT-RAID (p[:, 1]) | `-0.0221` | n/a | n/a | n/a | n/a | n/a |
| Sapling 20261210 vs ModernBERT-RAID (p[:, 1]) | `0.1458` | n/a | n/a | n/a | n/a | n/a |

## 5. Measure F: Tag-Disjoint History Stack Exchange Authors (`20 x 4 = 80` Units, Descriptive Only)

Per `KILL-TEST.md`, `20` authors x `4` answers have about `21%` power at true ICC `0.08` and are reported strictly as pipeline and base-rate description on `250 to 295`-word units where each author's 4 answers share zero topic tags:

- **Pangram 4.2 flags (`80` answers):** `Flag_Strict = 0 / 80` (`0.00%`), `Flag_Review = 1 / 80` (`1.25%`).
- **Pangram 4.2 within-author `ai_assistance_score` ICC (`20 x 4`):** rank-normalized `rho = 0.1403` (one-sided 95% ANOVA `L = -0.0158`, `U = 0.3623`; dose-adjusted `rho_adj = 0.1406`).
- **Pangram 4.2 `Flag_Review` clustering (`20 x 4`):** Beta-Binomial MLE `rho = 0.0000` (profile 95% CI `[0.0, 0.872472]`), GEE exchangeable `rho = -0.0127`, repeat-flag lift `0.000x`.
- **Sapling `20261210` (`20 x 4`):** `2 / 80` (`2.50%`) flagged at `>= 0.5`; within-author rank-normalized score ICC `rho = 0.1553` (`L = -0.0039`, `U = 0.3784`).
- **Local open detectors on `E2`-edited SE answers (`20 x 4`):** EditLens (Pangram lineage) `rho = 0.2061`; ModernBERT-RAID (`p[:, 1]`) `rho = 0.1005`.

## 6. Advisory Pre-Check 4: Local Open Detectors on the 600 `E2`-Edited Long-Doc Windows (`$0.00`)

- **EditLens (`ml-resources/editlens_roberta-large`, Pangram lineage):** mean score shifted from `0.1303` (original) to `0.2048` (`E2`-edited); within-document rank-normalized ICC on edited windows `rho = 0.2545` (`L = 0.1806`, `U = 0.3584`).
- **ModernBERT-RAID (`p[:, 1] = 1 - p[:, 0]`):** mean score shifted from `0.1452` (original) to `0.1097` (`E2`-edited); within-document rank-normalized ICC on edited windows `rho = 0.0771` (`L = 0.0376`, `U = 0.1406`).
