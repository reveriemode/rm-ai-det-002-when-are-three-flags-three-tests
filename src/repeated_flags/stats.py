"""Clustered flag statistics: Beta-Binomial MLE, Blom rank-ICC, dust clamping, and lag variance."""

from __future__ import annotations

import math
from collections.abc import Sequence

import numpy as np
from scipy import optimize, special, stats


def beta_binomial_loglik(
    k: np.ndarray,
    n: np.ndarray,
    pi: float,
    rho: float,
) -> float:
    """Exact log-likelihood of Beta-Binomial(n_i, pi, rho) across grouped counts."""
    k_arr = np.asarray(k, dtype=np.float64)
    n_arr = np.asarray(n, dtype=np.float64)
    pi_c = min(max(float(pi), 1e-12), 1.0 - 1e-12)
    rho_c = min(max(float(rho), 0.0), 1.0 - 1e-9)

    comb = special.gammaln(n_arr + 1.0) - special.gammaln(k_arr + 1.0) - special.gammaln(
        n_arr - k_arr + 1.0
    )
    if rho_c <= 1e-12:
        return float(np.sum(comb + k_arr * math.log(pi_c) + (n_arr - k_arr) * math.log(1.0 - pi_c)))

    m = (1.0 - rho_c) / rho_c
    alpha = pi_c * m
    beta = (1.0 - pi_c) * m
    ll = (
        comb
        + special.betaln(k_arr + alpha, n_arr - k_arr + beta)
        - special.betaln(alpha, beta)
    )
    return float(np.sum(ll))


def beta_binomial_pmf(k: int, n: int, pi: float, rho: float) -> float:
    """Exact point mass P(Y = k) under Beta-Binomial(n, pi, rho)."""
    if k < 0 or k > n:
        return 0.0
    if pi <= 1e-12:
        return 1.0 if k == 0 else 0.0
    if pi >= 1.0 - 1e-12:
        return 1.0 if k == n else 0.0
    if rho <= 1e-9:
        return float(stats.binom.pmf(k, n, pi))
    ll = beta_binomial_loglik(np.array([k]), np.array([n]), pi, rho)
    return float(math.exp(max(-700.0, ll)))


def beta_binomial_tail_ge(k_min: int, n: int, pi: float, rho: float) -> float:
    """Exact upper tail probability P(Y >= k_min) under Beta-Binomial(n, pi, rho)."""
    if k_min <= 0:
        return 1.0
    if k_min > n:
        return 0.0
    total = sum(beta_binomial_pmf(k, n, pi, rho) for k in range(k_min, n + 1))
    return float(min(1.0, max(0.0, total)))


def beta_binomial_mle(
    k: Sequence[int],
    n: Sequence[int],
) -> dict[str, float]:
    """Maximum-likelihood estimate of (pi, rho) under Beta-Binomial(n_i, pi, rho)."""
    k_arr = np.asarray(k, dtype=np.float64)
    n_arr = np.asarray(n, dtype=np.float64)
    if len(k_arr) == 0 or np.sum(n_arr) == 0:
        return {"pi": 0.0, "rho": 0.0, "loglik": 0.0}
    tot_k = float(np.sum(k_arr))
    tot_n = float(np.sum(n_arr))
    if tot_k <= 0.0:
        return {"pi": 0.0, "rho": 0.0, "loglik": 0.0}
    if tot_k >= tot_n:
        return {"pi": 1.0, "rho": 0.0, "loglik": 0.0}

    pi0 = tot_k / tot_n

    def neg_ll(params: np.ndarray) -> float:
        return -beta_binomial_loglik(k_arr, n_arr, float(params[0]), float(params[1]))

    best_pi, best_rho = pi0, 0.0
    best_ll = beta_binomial_loglik(k_arr, n_arr, pi0, 0.0)
    for rho_init in (0.01, 0.05, 0.15, 0.35):
        res = optimize.minimize(
            neg_ll,
            x0=np.array([pi0, rho_init], dtype=np.float64),
            method="L-BFGS-B",
            bounds=[(1e-9, 1.0 - 1e-9), (0.0, 0.999)],
        )
        ll_val = -float(res.fun)
        if ll_val > best_ll:
            best_ll = ll_val
            best_pi = float(res.x[0])
            best_rho = float(res.x[1])
    return {"pi": best_pi, "rho": best_rho, "loglik": best_ll}


def clamp_floating_point_dust(scores: Sequence[float], floor: float = 1e-6) -> np.ndarray:
    """Clamp numerical dust (scores <= floor) to an exact tied 0.0 before rank transforms."""
    arr = np.asarray(scores, dtype=np.float64).copy()
    arr[arr <= floor] = 0.0
    return arr


def blom_rank_normal(scores: Sequence[float]) -> np.ndarray:
    """Apply Blom inverse-normal rank transformation with midrank tie handling."""
    arr = np.asarray(scores, dtype=np.float64)
    n = len(arr)
    if n == 0:
        return np.array([], dtype=np.float64)
    ranks = stats.rankdata(arr, method="average")
    u = (ranks - 0.375) / (n + 0.25)
    return stats.norm.ppf(u)


def one_way_anova_icc(groups: Sequence[Sequence[float]]) -> dict[str, float]:
    """One-way random-effects ICC(1) with exact unbalanced group-size denominator n0."""
    valid = [np.asarray(g, dtype=np.float64) for g in groups if len(g) >= 1]
    k_groups = len(valid)
    if k_groups < 2:
        return {"icc": 0.0, "n0": 0.0, "f_stat": 0.0}
    sizes = np.array([len(g) for g in valid], dtype=np.float64)
    n_tot = float(np.sum(sizes))
    if n_tot <= k_groups:
        return {"icc": 0.0, "n0": 0.0, "f_stat": 0.0}

    all_vals = np.concatenate(valid)
    grand_mean = float(np.mean(all_vals))
    ss_between = sum(len(g) * (float(np.mean(g)) - grand_mean) ** 2 for g in valid)
    ss_within = sum(float(np.sum((g - float(np.mean(g))) ** 2)) for g in valid)
    ms_between = ss_between / (k_groups - 1.0)
    ms_within = ss_within / (n_tot - k_groups)

    n0 = (n_tot - float(np.sum(sizes**2)) / n_tot) / (k_groups - 1.0)
    denom = ms_between + (n0 - 1.0) * ms_within
    icc = 0.0 if denom <= 0.0 else (ms_between - ms_within) / denom
    f_stat = 0.0 if ms_within <= 0.0 else ms_between / ms_within
    return {"icc": float(icc), "n0": float(n0), "f_stat": float(f_stat)}


def kish_effective_sample_size(n: int, rho: float) -> float:
    """Kish effective sample size n_eff = n / [1 + (n - 1) * rho]."""
    if n <= 0:
        return 0.0
    denom = 1.0 + (n - 1.0) * float(rho)
    if denom <= 0.0:
        return float(n)
    return float(n) / denom


def exact_lag_variance_decomposition(
    matrix: np.ndarray,
    short_lag_max: int = 4,
) -> dict[str, float]:
    """Exact algebraic lag-covariance decomposition of population sum variance Var(sum_i Y_i).

    Given an (N_groups, n_windows) matrix Y, satisfies:
        Var_pop(sum_i Y_i) == sum_i Var_pop(Y_i)
                             + 2 * sum_{d=1}^{short_lag_max} sum_i Cov_pop(Y_i, Y_{i+d})
                             + 2 * sum_{d=short_lag_max+1}^{n-1} sum_i Cov_pop(Y_i, Y_{i+d})
    """
    y = np.asarray(matrix, dtype=np.float64)
    if y.ndim != 2 or y.shape[0] < 2 or y.shape[1] < 2:
        raise ValueError("Expected 2D matrix with at least 2 groups and 2 windows.")
    n_groups, n_win = y.shape
    row_sums = np.sum(y, axis=1)
    total_var_pop = float(np.var(row_sums, ddof=0))
    total_var_sample = float(np.var(row_sums, ddof=1))

    centered = y - np.mean(y, axis=0, keepdims=True)
    cov = (centered.T @ centered) / float(n_groups)

    diag_sum = float(np.trace(cov))
    short_cov = 0.0
    long_cov = 0.0
    for d in range(1, n_win):
        lag_sum = 2.0 * float(np.sum(np.diag(cov, k=d)))
        if d <= short_lag_max:
            short_cov += lag_sum
        else:
            long_cov += lag_sum

    p_hat = float(np.mean(y))
    binom_var = float(n_win * p_hat * (1.0 - p_hat))
    excess = total_var_pop - diag_sum
    short_share = (short_cov / excess) if abs(excess) > 1e-12 else 0.0
    return {
        "total_var_pop": total_var_pop,
        "total_var_sample": total_var_sample,
        "diag_var_sum": diag_sum,
        "short_lag_cov_sum": short_cov,
        "long_lag_cov_sum": long_cov,
        "reconstructed_var_pop": diag_sum + short_cov + long_cov,
        "binomial_var": binom_var,
        "short_lag_share_of_excess": short_share,
    }


def repeat_flag_lift(groups_flags: Sequence[Sequence[int]]) -> dict[str, float | None]:
    """Conditional repeat-flag rate P(Y_j=1 | Y_i=1, i!=j) divided by marginal base rate."""
    valid = [np.asarray(g, dtype=np.int32) for g in groups_flags if len(g) >= 2]
    n_tot = sum(len(g) for g in valid)
    tot_f = sum(int(np.sum(g)) for g in valid)
    if n_tot == 0 or tot_f == 0:
        return {"base_rate": 0.0, "cond_rate": 0.0, "lift": None}
    base = tot_f / float(n_tot)
    num = sum(int(np.sum(g)) * (int(np.sum(g)) - 1) / float(len(g) - 1) for g in valid)
    cond = num / float(tot_f)
    return {"base_rate": base, "cond_rate": cond, "lift": cond / base}


def haldane_likelihood_ratio(
    k_viol: int,
    n_viol: int,
    k_comp: int,
    n_comp: int,
) -> float:
    """Haldane-Anscombe (+0.5 / +1.0) continuity-corrected likelihood ratio LR+."""
    tpr = (k_viol + 0.5) / (n_viol + 1.0)
    fpr = (k_comp + 0.5) / (n_comp + 1.0)
    return float(tpr / fpr)


def clopper_pearson_ci(
    k: int,
    n: int,
    alpha: float = 0.05,
) -> dict[str, float]:
    """Exact two-sided and one-sided 95% Clopper-Pearson binomial confidence bounds."""
    if n <= 0:
        return {"rate": 0.0, "ci_lo": 0.0, "ci_hi": 1.0, "one_sided_lb": 0.0, "one_sided_ub": 1.0}
    lo2 = 0.0 if k == 0 else float(stats.beta.ppf(alpha / 2.0, k, n - k + 1))
    hi2 = 1.0 if k == n else float(stats.beta.ppf(1.0 - alpha / 2.0, k + 1, n - k))
    lb1 = 0.0 if k == 0 else float(stats.beta.ppf(alpha, k, n - k + 1))
    ub1 = 1.0 if k == n else float(stats.beta.ppf(1.0 - alpha, k + 1, n - k))
    return {
        "rate": k / float(n),
        "ci_lo": lo2,
        "ci_hi": hi2,
        "one_sided_lb": lb1,
        "one_sided_ub": ub1,
    }
