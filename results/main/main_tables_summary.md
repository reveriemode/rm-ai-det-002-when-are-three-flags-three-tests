# Paper 002 (Three Flags Are Not Three Tests): Pre-Registered Main-Study Results Summary

- **UTC timestamp:** `2026-12-30T10:47:43Z`
- **Frozen `analyze_main_002.py` SHA-256 verified:** `99b13fb375217c09013c8407ec268dea38596cc3a7e31d8eb978ba4c124f380a` (`PASS`)
- **Frozen `main_scoring_queue.jsonl` SHA-256 verified:** `c97fe0bd88667991ab621c9cb8dd7ab78fc06b130fda46053a4a1dfa5f2c64c5` (`PASS`)
- **Version Sentinels (`105` calls = `245` credits across Batches `1..7`):** `all_version_4_2 = True`, `max_abs_score_drift = 0.000000`, `label_mismatches = 0`

## 1. Primary Holm-Bonferroni Hypothesis Family (`H0: ICC <= 0.05` on Pangram 4.2 `ai_assistance_score` in `E2`)

| Primary Level (`E2`, Claude) | Rank-Norm Score ICC (95% Boot CI) | One-Sided 95% L (Boot) | Raw p vs `0.05` | Holm p-value | Reject `H0: ICC <= 0.05` | Dose-Adj ICC |
|:--|:--|:--|:--|:--|:--|:--|
| `rq1_long_doc_solo_windows_150x18` | `0.0782` (`[0.0512, 0.1050]`) | `0.0557` | `0.010854` | `0.021708` | **`YES`** | `0.0780` (Holm p=`0.022340`) |
| `rq2_stack_exchange_authors_200x5` | `0.0356` (`[-0.0097, 0.0810]`) | `-0.0027` | `0.704873` | `0.704873` | **`NO`** | `0.0369` (Holm p=`0.687637`) |
| `rq2_pelic_students_175x5` | `0.1609` (`[0.0967, 0.2211]`) | `0.1066` | `0.000102` | `0.000306` | **`YES`** | `0.1659` (Holm p=`0.000162`) |

## 2. Paired 75-Document Whole-Document vs Solo-Window Decomposition (`rho_doc - rho_solo`)

- **Paired documents / windows:** `75` documents / `1338` paired 100-word `E2` windows
- **Solo-window rank-norm score ICC (`rho_solo`):** `0.0617` (95% boot CI `[0.022832, 0.099609]`)
- **Whole-document rank-norm score ICC (`rho_doc`):** `0.3010` (95% boot CI `[0.216248, 0.381081]`)
- **Detector CRF smoothing increment (`rho_doc - rho_solo`):** `+0.2393` (paired 95% boot CI `[0.158485, 0.318792]`, paired p=`0.000000`, smoothing share of `rho_doc` = `0.7951`)
- **Binary `Flag_Review` Beta-Binomial `rho` (`solo` vs `whole-doc`):** `0.030384` (`rate = 10.54%`) vs `0.267648` (`rate = 20.33%`)

## 3. Table 7 Panel A: Main Clustering Results (`RQ1`, `RQ2`, and Rule-Breaker Miss Clustering)

| Level and Detector | Groups / Units | Strict Rate | Review / Flag Rate | Binary Flag (or Miss) BB `rho` [Profile 95% CI] | Score ICC [95% Boot CI] | Dose/Cov-Adj Score ICC |
|:--|:--|:--|:--|:--|:--|:--|
| RQ1 `E2` Solo Windows: Pangram 4.2 (`rho_solo`) | `150 / 2677` | `0.07%` | `11.24%` | `0.046 [0.026, 0.074]` | `0.078 [0.051, 0.105]` | `0.078 [0.051, 0.105]` |
| RQ1 `E2` Whole Document (75 paired): Pangram 4.2 (`rho_doc`) | `75 / 1338` | `0.00%` | `20.33%` | `0.268 [0.192, 0.364]` | `0.301 [0.216, 0.381]` | `0.300 [0.216, 0.383]` |
| RQ1 `E2` Solo Windows: Sapling `20261210` | `150 / 2677` | `n/a` | `11.69%` | `0.030 [0.013, 0.054]` | `0.108 [0.076, 0.140]` | `0.109 [0.078, 0.143]` |
| RQ1 `E2` Solo Windows: AI or Not | `150 / 2677` | `n/a` | `40.42%` | `0.057 [0.036, 0.084]` | `0.103 [0.074, 0.134]` | `0.103 [0.075, 0.133]` |
| RQ1 `E2` Solo Windows: EditLens-RoBERTa (Pangram lineage) | `150 / 2677` | `n/a` | `2.80%` | `0.049 [0.023, 0.095]` | `0.242 [0.187, 0.291]` | `0.243 [0.190, 0.294]` |
| RQ1 `E2` Solo Windows: EditLens-Qwen3-4B (Pangram lineage) | `150 / 2677` | `n/a` | `3.51%` | `0.044 [0.021, 0.083]` | `0.377 [0.323, 0.427]` | `0.380 [0.326, 0.431]` |
| RQ1 `E2` Solo Windows: ModernBERT-RAID (`p[:,1]`) | `150 / 2677` | `n/a` | `1.16%` | `0.011 [0.000, 0.044]` | `0.107 [0.071, 0.146]` | `0.108 [0.074, 0.145]` |
| RQ1 `E2` Solo Windows: Binoculars (published low-FPR) | `150 / 2677` | `n/a` | `0.45%` | `0.000 [0.000, 0.022]` | `0.117 [0.082, 0.154]` | `0.116 [0.081, 0.152]` |
| RQ1 `E2` Solo Windows: Fast-DetectGPT | `150 / 2677` | `n/a` | `0.45%` | `0.006 [0.000, 0.060]` | `0.152 [0.112, 0.188]` | `0.149 [0.109, 0.188]` |
| RQ2 `E2` Stack Exchange (200 authors): Pangram 4.2 | `200 / 985` | `0.00%` | `17.56%` | `0.020 [0.000, 0.075]` | `0.036 [-0.010, 0.081]` | `0.037 [-0.011, 0.086]` |
| RQ2 `E2` Stack Exchange Cross-Site Stratum (40 authors): Pangram 4.2 | `40 / 195` | `0.00%` | `20.51%` | `0.041 [0.000, 0.191]` | `0.055 [-0.039, 0.147]` | `0.066 [-0.032, 0.162]` |
| RQ2 `E2` PELIC (175 students, overall): Pangram 4.2 | `175 / 840` | `0.00%` | `16.55%` | `0.071 [0.013, 0.144]` | `0.161 [0.097, 0.221]` | `0.166 [0.104, 0.228]` |
| RQ2 `E2` PELIC (within `level_id x L1` cells): Pangram 4.2 | `175 / 840` | `0.00%` | `16.55%` | `ANOVA 0.040 [-0.013, 0.098]` | `0.125 [0.062, 0.182]` | `0.166 [0.104, 0.228]` |
| RQ2 `AITDNA` Real Sessions (99 participants, 362 sessions): Pangram 4.2 | `99 / 362` | `36.46%` | `66.57%` | `0.000 [0.000, 0.022]` | `-0.011 [-0.116, 0.084]` | `0.138 [0.032, 0.236]` |
| RQ2 `E2` Stack Exchange: Sapling `20261210` | `200 / 985` | `n/a` | `28.83%` | `0.115 [0.060, 0.179]` | `0.208 [0.146, 0.267]` | `0.210 [0.147, 0.267]` |
| RQ2 `E2` PELIC: Sapling `20261210` | `175 / 840` | `n/a` | `36.43%` | `0.124 [0.064, 0.192]` | `0.219 [0.145, 0.291]` | `0.222 [0.149, 0.297]` |
| RQ2 `AITDNA`: Sapling `20261210` | `99 / 362` | `n/a` | `67.13%` | `0.000 [0.000, 0.020]` | `-0.036 [-0.117, 0.039]` | `0.142 [0.044, 0.237]` |
| RQ2 `E2` Stack Exchange: EditLens-RoBERTa | `200 / 985` | `n/a` | `1.12%` | `0.042 [0.000, 0.245]` | `0.222 [0.154, 0.281]` | `0.222 [0.155, 0.284]` |
| RQ2 `E2` PELIC: EditLens-RoBERTa | `175 / 840` | `n/a` | `5.60%` | `0.139 [0.053, 0.268]` | `0.260 [0.180, 0.341]` | `0.260 [0.182, 0.338]` |
| RQ2 `E2` Stack Exchange: EditLens-Qwen3-4B | `200 / 985` | `n/a` | `7.41%` | `0.116 [0.047, 0.211]` | `0.188 [0.127, 0.246]` | `0.190 [0.127, 0.248]` |
| RQ2 `E2` PELIC: EditLens-Qwen3-4B | `175 / 840` | `n/a` | `30.36%` | `0.235 [0.163, 0.315]` | `0.244 [0.174, 0.306]` | `0.240 [0.172, 0.304]` |
| RQ2 `E2` Stack Exchange: ModernBERT-RAID | `200 / 985` | `n/a` | `0.00%` | `n/a` | `0.073 [0.018, 0.126]` | `0.074 [0.024, 0.127]` |
| RQ2 `E2` PELIC: ModernBERT-RAID | `175 / 840` | `n/a` | `7.02%` | `0.085 [0.020, 0.183]` | `0.214 [0.139, 0.278]` | `0.216 [0.149, 0.282]` |
| RQ2 `E2` Stack Exchange: Binoculars | `200 / 985` | `n/a` | `0.00%` | `n/a` | `0.143 [0.082, 0.202]` | `0.148 [0.087, 0.212]` |
| RQ2 `E2` PELIC: Binoculars | `175 / 840` | `n/a` | `0.00%` | `n/a` | `0.189 [0.118, 0.256]` | `0.192 [0.116, 0.260]` |
| RQ2 `E2` Stack Exchange: Fast-DetectGPT | `200 / 985` | `n/a` | `0.41%` | `0.000 [0.000, 0.281]` | `0.220 [0.157, 0.282]` | `0.222 [0.159, 0.282]` |
| RQ2 `E2` PELIC: Fast-DetectGPT | `175 / 840` | `n/a` | `1.55%` | `0.029 [0.000, 0.194]` | `0.206 [0.138, 0.275]` | `0.209 [0.134, 0.275]` |
| Rule-Breaker `RB-Complete` Windows (`rho_evade` on misses): Pangram 4.2 | `30 / 521` | `6.14%` | `85.03%` | `0.077 [0.027, 0.168]` | `0.038 [-0.006, 0.081]` | `0.026 [-0.014, 0.065]` |
| Rule-Breaker `RB-Complete` SE Writers (`rho_evade` on misses): Pangram 4.2 | `55 / 263` | `0.00%` | `100.00%` | `n/a` | `0.022 [-0.072, 0.111]` | `0.029 [-0.049, 0.103]` |
| Rule-Breaker `RB-Rewrite` Windows (`rho_evade` on misses): Pangram 4.2 | `30 / 539` | `17.07%` | `97.22%` | `0.061 [0.010, 0.232]` | `0.109 [0.046, 0.163]` | `0.106 [0.043, 0.149]` |
| Rule-Breaker `RB-Rewrite` SE Writers (`rho_evade` on misses): Pangram 4.2 | `55 / 266` | `51.88%` | `100.00%` | `n/a` | `0.261 [0.143, 0.365]` | `0.289 [0.178, 0.385]` |

## 4. `E1` Permitted Clarity Polish & Cross-Editor (`GPT`, `Qwen`) `E2` Replication (Pangram 4.2)

| Arm and Level | Groups / Units | Strict Rate | Review Rate | Flag BB `rho` [Profile 95% CI] | Score ICC [95% Boot CI] | Dose-Adj Score ICC |
|:--|:--|:--|:--|:--|:--|:--|
| `E1` (15..25%) Solo Windows (40 docs) | `40 / 717` | `0.00%` | `1.95%` | `0.014 [0.000, 0.090]` | `0.043 [0.004, 0.084]` | `0.047 [0.002, 0.091]` |
| `E1` (15..25%) Stack Exchange (60 authors) | `60 / 300` | `0.00%` | `1.00%` | `0.000 [0.000, 0.385]` | `0.002 [-0.069, 0.071]` | `0.012 [-0.063, 0.087]` |
| `E1` (15..25%) PELIC (50 students) | `50 / 243` | `0.00%` | `0.41%` | `0.000 [0.000, 0.858]` | `0.155 [0.033, 0.267]` | `0.154 [0.031, 0.265]` |
| `E2_GPT` Solo Windows (30 docs) | `30 / 423` | `0.24%` | `10.17%` | `0.000 [0.000, 0.052]` | `0.044 [-0.002, 0.089]` | `0.047 [0.001, 0.092]` |
| `E2_GPT` Stack Exchange (55 authors) | `55 / 226` | `0.00%` | `7.52%` | `0.000 [0.000, 0.118]` | `0.021 [-0.085, 0.119]` | `0.020 [-0.076, 0.121]` |
| `E2_QWEN` Solo Windows (30 docs) | `30 / 410` | `0.00%` | `24.63%` | `0.025 [0.000, 0.094]` | `0.041 [-0.017, 0.104]` | `0.040 [-0.015, 0.090]` |
| `E2_QWEN` Stack Exchange (55 authors) | `55 / 262` | `0.00%` | `72.14%` | `0.086 [0.000, 0.209]` | `0.126 [0.020, 0.228]` | `0.119 [0.010, 0.205]` |

## 5. Table 7 Panel B (`RQ3`): Cross-Detector Dependence on `E2` Single-Unit Texts

| Detector Pair (`E2` Pooled Single-Unit Texts) | Units | Score Spearman `r` | Both Flag (`E2`) | Product of Single Rates | Double-Flag Ratio | Double-Flag LR (Observed / Indep) |
|:--|:--|:--|:--|:--|:--|:--|
| Pangram 4.2 and Sapling 20261210 | `4502` | `0.4801` | `6.71%` | `2.73%` | `2.46x` | `8.59 / 20.13` |
| Pangram 4.2 and AI or Not | `4502` | `0.3705` | `10.22%` | `5.27%` | `1.94x` | `n/a` |
| Pangram 4.2 and EditLens (shared lineage) | `4502` | `0.0297` | `0.62%` | `0.40%` | `1.55x` | `19.02 / 28.57` |
| Pangram 4.2 and EditLens-Qwen3-4B (shared lineage) | `4502` | `0.1722` | `2.64%` | `1.28%` | `2.07x` | `14.43 / 28.46` |
| Pangram 4.2 and ModernBERT-RAID | `4502` | `0.0100` | `0.22%` | `0.27%` | `0.82x` | `8.50 / 6.96` |
| Pangram 4.2 and Binoculars | `4502` | `0.0262` | `0.04%` | `0.04%` | `1.22x` | `22.68 / 34.29` |
| Pangram 4.2 and Fast-DetectGPT | `4502` | `0.0512` | `0.00%` | `0.09%` | `0.00x` | `n/a` |
| Sapling 20261210 and AI or Not | `4502` | `0.5453` | `14.24%` | `7.76%` | `1.83x` | `n/a` |
| Sapling 20261210 and EditLens | `4502` | `0.2908` | `1.07%` | `0.59%` | `1.80x` | `5.43 / 12.03` |
| Sapling 20261210 and ModernBERT-RAID | `4502` | `0.1158` | `0.73%` | `0.40%` | `1.83x` | `0.69 / 2.93` |
| Sapling 20261210 and Binoculars | `4502` | `0.0860` | `0.04%` | `0.05%` | `0.83x` | `1.42 / 14.44` |
| Sapling 20261210 and Fast-DetectGPT | `4502` | `0.1108` | `0.24%` | `0.13%` | `1.89x` | `0.77 / 6.83` |

## 6. Table 8 (Part 1): Multi-Flag Rule Inflation Audits (`H0: Ratio <= 2.0x`, Pangram 4.2 `Flag_Review`)

| Rule Suite & Threshold | Observed Groups | Observed Rate | Independence Rate | Rule Inflation Ratio [95% Boot CI] | Reject `H0: Ratio <= 2.0x` |
|:--|:--|:--|:--|:--|:--|
| RQ1 `E2` Solo (150 docs): `any_window_flagged` | `119 / 150` | `79.33%` | `88.1803%` | `0.90x (0.84x..0.96x)` | **`NO`** |
| RQ1 `E2` Solo (150 docs): `at_least_50pct_windows` | `1 / 150` | `0.67%` | `0.0048%` | `138.89x (0.00x..546.81x)` | **`NO`** |
| RQ1 `E2` Solo (150 docs): `at_least_80pct_windows` | `0 / 150` | `0.00%` | `0.0000%` | `n/a` | **`NO`** |
| RQ1 `E2` Solo (150 docs): `at_least_90pct_windows` | `0 / 150` | `0.00%` | `0.0000%` | `n/a` | **`NO`** |
| RQ1 `E2` Whole-Doc (75 docs): `any_window_flagged` | `50 / 75` | `66.67%` | `98.3057%` | `0.68x (0.58x..0.78x)` | **`NO`** |
| RQ1 `E2` Whole-Doc (75 docs): `at_least_50pct_windows` | `10 / 75` | `13.33%` | `0.4384%` | `30.41x (8.95x..121.62x)` | **`YES`** |
| RQ1 `E2` Whole-Doc (75 docs): `at_least_80pct_windows` | `0 / 75` | `0.00%` | `0.0000%` | `n/a` | **`NO`** |
| RQ1 `E2` Whole-Doc (75 docs): `at_least_90pct_windows` | `0 / 75` | `0.00%` | `0.0000%` | `n/a` | **`NO`** |
| RQ2 `E2` SE (200 authors): `any_1_doc` | `120 / 200` | `60.00%` | `61.3804%` | `0.98x (0.91x..1.04x)` | **`NO`** |
| RQ2 `E2` SE (200 authors): `two_flagged_docs` | `42 / 200` | `21.00%` | `20.8441%` | `1.01x (0.85x..1.17x)` | **`NO`** |
| RQ2 `E2` SE (200 authors): `three_flagged_docs` | `10 / 200` | `5.00%` | `3.8812%` | `1.29x (0.63x..1.91x)` | **`NO`** |
| RQ2 `E2` PELIC (175 students): `any_1_doc` | `90 / 175` | `51.43%` | `57.9689%` | `0.89x (0.82x..0.96x)` | **`NO`** |
| RQ2 `E2` PELIC (175 students): `two_flagged_docs` | `40 / 175` | `22.86%` | `18.0850%` | `1.26x (1.08x..1.47x)` | **`NO`** |
| RQ2 `E2` PELIC (175 students): `three_flagged_docs` | `8 / 175` | `4.57%` | `3.0971%` | `1.48x (0.69x..2.38x)` | **`NO`** |
| RQ2 `E2` Pooled Writers (375): `any_1_doc` | `210 / 375` | `56.00%` | `59.7738%` | `0.94x (0.89x..0.99x)` | **`NO`** |
| RQ2 `E2` Pooled Writers (375): `two_flagged_docs` | `82 / 375` | `21.87%` | `19.5647%` | `1.12x (0.99x..1.24x)` | **`NO`** |
| RQ2 `E2` Pooled Writers (375): `three_flagged_docs` | `18 / 375` | `4.80%` | `3.5160%` | `1.36x (0.87x..1.88x)` | **`NO`** |

## 7. Table 8 (Part 2): Evidence Per Flag `LR(k)` Combining `rho_follow` and `rho_evade`

| Comparison & `k` Flags | Emp RB Rate | Emp RF Rate | Empirical `LR(k)` (Haldane) | Beta-Binomial `LR(k)` | Independence-Assumed `LR(k)` | Overstatement (Indep / BB) |
|:--|:--|:--|:--|:--|:--|:--|
| RQ1 18-Window Paper (`RB` vs `E2`): `k >= 1/18` | `100.00%` | `79.84%` | `1.252 (1.243)` | `1.27` | `1.132` | `0.89x` |
| RQ1 18-Window Paper (`RB` vs `E2`): `k >= 5/18` | `100.00%` | `9.30%` | `10.75 (10.294)` | `10.147` | `22.744` | `2.24x` |
| RQ1 18-Window Paper (`RB` vs `E2`): `k >= 9/18` | `100.00%` | `0.78%` | `129.0 (85.782)` | `257.809` | `18615.004` | `72.20x` |
| RQ1 18-Window Paper (`RB` vs `E2`): `k >= 15/18` | `91.67%` | `0.00%` | `None (236.122)` | `469189.124` | `275109773902.87` | `586351.56x` |
| RQ1 18-Window Paper (`RB` vs `E2`): `k >= 17/18` | `72.92%` | `0.00%` | `None (188.367)` | `21851499.086` | `443003331302926.56` | `20273361.09x` |
| RQ2 5-Doc SE Writer (`RB` vs `E2`): `k >= 1/5` | `100.00%` | `59.89%` | `1.67 (1.663)` | `1.657` | `1.615` | `0.97x` |
| RQ2 5-Doc SE Writer (`RB` vs `E2`): `k >= 2/5` | `100.00%` | `21.39%` | `4.675 (4.618)` | `4.561` | `4.679` | `1.03x` |
| RQ2 5-Doc SE Writer (`RB` vs `E2`): `k >= 3/5` | `100.00%` | `4.81%` | `20.778 (19.689)` | `20.382` | `24.445` | `1.20x` |
| RQ2 5-Doc SE Writer (`RB` vs `E2`): `k >= 4/5` | `100.00%` | `0.53%` | `187.0 (124.694)` | `156.713` | `244.537` | `1.56x` |
| RQ2 5-Doc SE Writer (`RB` vs `E2`): `k >= 5/5` | `100.00%` | `0.00%` | `None (374.082)` | `2655.898` | `5983.354` | `2.25x` |

## 8. RQ4 Repair 1: 5-Fold Cross-Fitted Clustering-Adjusted Thresholds & `1-in-1,000` Projections

| Level | OOF Rate at `1-in-20` (`5%` target: Adj / Naive) | OOF Rate at `1-in-50` (`2%` target: Adj / Naive) | `1-in-1,000` BB Tail Projection `min k` [Profile CI] (Naive `k`) | RB Pooled Caught OOF (`1-in-20` / `1-in-50`) |
|:--|:--|:--|:--|:--|
| RQ1 Solo Windows (`n=18`) (`N=129`) | `3.88% / 9.30%` | `1.55% / 3.88%` | `k=11` [`9..12`] (naive `8`, tail@all=`0.00%`) | `100.00% / 100.00%` |
| RQ1 Whole-Doc Windows (`n=18`) (`N=64`) | `1.56% / 21.88%` | `0.00% / 15.62%` | `k=None` [`17..None`] (naive `10`, tail@all=`0.10%`) | `n/a` |
| RQ2 SE Authors (`n=5`) (`N=187`) | `4.28% / 4.81%` | `0.53% / 0.53%` | `k=5` [`5..None`] (naive `5`, tail@all=`0.03%`) | `100.00% / 100.00%` |
| RQ2 PELIC Students (`n=5`) (`N=144`) | `0.69% / 4.86%` | `0.69% / 0.69%` | `k=None` [`5..None`] (naive `5`, tail@all=`0.10%`) | `n/a` |
| RQ2 Pooled Writers (`n=5`) (`N=331`) | `3.02% / 4.83%` | `0.60% / 0.60%` | `k=5` [`5..None`] (naive `5`, tail@all=`0.06%`) | `100.00% / 100.00%` |

## 9. RQ4 Repair 2: 5-Fold Cross-Fitted Appeal Replay & Red-Team Evaluation

- **Validation writers (`N`):** `54` complete writers (`writer_e2_score_icc = 0.0356`, useful gate `> 0.05` = **`False`**)
- **Archive-to-submitted `E2` prediction:** Pearson `r = -0.0297` (`R^2 = 0.0009`), Spearman `rho = -0.0959`, flag-rate `r = -0.1586`
- **Cross-fitted clearance among flagged submissions:** Rule-followers cleared = `12 / 15` (`80.00%`); Rule-breakers wrongly cleared = `0.00%` (`RB-Complete`: `0.00%` of `54`; `RB-Rewrite`: `0.00%` of `54`)
- **AUROC (`RB` vs `RF`):** Appeal Replay = **`0.9964`** vs Submitted Score Only = `0.9974` (delta `-0.0010`, 95% boot CI `[-0.0038, 0.0]`) vs Submitted Flag Count Only = `0.9632`
- **Red-Team Forged-Draft Attack (`40` cases):** wrongly cleared WITHOUT `Tier-P1` provenance = **`0.00%`**, WITH `Tier-P1` provenance = **`0.00%`**
- **Red-Team Prompt-Inflation Attack (`40` cases):** wrongly cleared WITHOUT submission-time declaration + `40%` edit cap = **`0.00%`**, WITH submission-time declaration + `40%` edit cap = **`0.00%`**
