# Codebase Architecture

Engineering reference for `repeated_flags` (`RM-AI-DET-002`). For paper prose and statistical derivations, see [`paper/main.pdf`](../paper/main.pdf). For a zero-background interactive walkthrough, visit [reveriemode.org/research/ai-detection/002-when-are-three-flags-three-tests/course](https://reveriemode.org/research/ai-detection/002-when-are-three-flags-three-tests/course).

---

## 1. Package Map (`src/repeated_flags/`)

| Module | Responsibility | Key Entry Points |
| :--- | :--- | :--- |
| `stats.py` | Beta-Binomial exact PMF, upper tail, and MLE, floating-point dust clamping, Blom inverse-normal rank transform, one-way ANOVA ICC(1), Kish `n_eff`, exact algebraic lag-covariance variance decomposition, repeat-flag lift, Haldane LR+, and Clopper-Pearson bounds. | `beta_binomial_loglik`, `beta_binomial_pmf`, `beta_binomial_tail_ge`, `beta_binomial_mle`, `clamp_floating_point_dust`, `blom_rank_normal`, `one_way_anova_icc`, `kish_effective_sample_size`, `exact_lag_variance_decomposition`, `repeat_flag_lift`, `haldane_likelihood_ratio`, `clopper_pearson_ci` |
| `alignment.py` | Exact `-j` join-offset coordinate alignment for Pangram 4.2 double-newline paragraph joins, plus segment-to-window mapping (`any_touch`, `coverage_ge_025`, `strict_gt_075`, `has_ai_generated_segment`). | `WindowSpan`, `align_paragraph_join_spans`, `map_segments_to_windows` |
| `prose_lint.py` | Intended Usage clean running-prose linter, conservative `billing_words` and `pangram_credits` calculation, word-level Levenshtein edit-ratio validator (`E1`, `E2`, `RB-Rewrite`), and deterministic SHA-256 mod-2 Stack Exchange account firewall. | `billing_words`, `pangram_credits`, `word_levenshtein_ratio`, `check_edit_band`, `lint_running_prose`, `se_account_in_even_split` |
| `rules.py` | Multi-flag escalation policy evaluators: paper-wide window counts, localized contiguous `k`-window means, hypothetical two-detector binary `AND`, and multi-submission `AI-Generated` segment rules. | `evaluate_paper_count_rule`, `evaluate_localized_window_mean`, `evaluate_two_detector_and`, `evaluate_portfolio_segment_rule` |

---

## 2. Exact Join-Offset Contract (`-j` Alignment)

When constituent windows $w_0, \dots, w_{K-1}$ are joined by double newlines (`"\n\n".join(windows)`), Pangram 4.2 collapses each `"\n\n"` separator to a single character when emitting segment `start_index` and `end_index`, giving the exact boundary identity verified on all `135/135` whole documents in the study:

```text
last_end == len(joined_text) - (K - 1)
aligned_start(j) = raw_start(j) - j
aligned_end(j)   = raw_end(j)   - j
```

`align_paragraph_join_spans` and `map_segments_to_windows` implement this exact coordinate map and are unit-tested in [`tests/test_core.py`](../tests/test_core.py).

---

## 3. Exact Algebraic Lag-Variance Identity

For an `(N_groups, n_windows)` binary indicator matrix $Y$, `exact_lag_variance_decomposition` satisfies:

```text
Var_pop(sum_i Y_i) == sum_i Var_pop(Y_i)
                    + 2 * sum_{d=1..4} sum_i Cov_pop(Y_i, Y_{i+d})
                    + 2 * sum_{d=5..n-1} sum_i Cov_pop(Y_i, Y_{i+d})
```

Across the `64` complete 18-window whole-document `E2` papers, short lags (`d = 1..4`) account for `78.2%` of excess sum variance above the binomial baseline (`12.33 = 2.64 + 7.57 + 2.11`).

---

## 4. Data & Licensing Firewall (`results/` and `configs/`)

- **`PELIC` (`CC BY-NC-ND`) Compliance:** Zero raw or edited PELIC student essays, zero third-party copyrighted corpora, and zero raw commercial detector response dumps are committed to this repository.
- **`configs/`:** Frozen study configurations (`kill_test.json`, `main_study.json`), corpus freeze metadata (`gate2_corpus_freeze.json`), and SHA-256 prompt registries (`gate3_prompt_freeze.json`, `e2_prompt_freeze.json`, `kill_test_manifest_lock.json`).
- **`results/kill_test/`:** Locked feasibility pilot metrics (`report.json`, `report.md`) across 40 retired papers and 20 History Stack Exchange authors (zero overlap with the main study).
- **`results/main/`:** Locked aggregate statistical results (`main_analysis_results.json`, `option1_upgrade_results.json`, `cold_review_supplement.json`, `untouched_solo_150_summary.json`, `option1_wholedoc_receipt.json`, `self_prose_gate_002.json`, `interactive_showcase.json`, and markdown summaries).
