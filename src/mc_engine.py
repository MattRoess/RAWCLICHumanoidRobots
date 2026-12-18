"""
src/mc_engine.py
================

**Copyright notice:** Copyright © 2026 Empa, Matthias Roesslein
**Licence:** CC BY 4.0, Creative Commons Attribution 4.0 International; the full text is in `LICENSE`
at the root of the repository.

Shared, vectorized Monte Carlo mathematical engine for `RAWCLICHumanoidRobots` (Phases 3–4 overhaul,
decisions R1–R8). Every stage (`02_composition.py`, `04_stock_and_flow.py`, `05_combined_stock_and_flow.py`)
draws random streams, skewed/log-triangular marginals, Iman–Conover rank couplings, Dirichlet fleet-mix
weights, smooth Weibull survivals, AR(1) growth trajectories, symmetric logistic-normal type-share
simplices, and Spearman/PRCC global sensitivity indices from this single tested module.
"""

from __future__ import annotations

import hashlib
from itertools import combinations
import math
from typing import Mapping, Sequence

import numpy as np
from scipy.special import betainc, ndtr, ndtri
from scipy.stats import qmc, rankdata, t as student_t, wasserstein_distance


# ------------------------------------------------------------------------------------------------------
# 1. Deterministic SeedSequence RNG hierarchy (R7: fixes [seed, 4] & seed + 7919 stream collisions)
# ------------------------------------------------------------------------------------------------------

def _key_to_uint64(key: int | str) -> int:
    """Convert a stable integer or string stream key to a deterministic 64-bit unsigned integer."""
    if isinstance(key, (int, np.integer)) and int(key) >= 0:
        return int(key)
    digest = hashlib.sha256(str(key).encode('utf-8')).digest()
    return int.from_bytes(digest[:8], 'little')


def child_seed_sequence(master_seed: int, *keys: int | str) -> np.random.SeedSequence:
    """Create a cryptographically independent `SeedSequence` keyed by `(master_seed, *keys)`.

    Using `SeedSequence([master_seed, ...])` with explicit non-overlapping integer/hashed keys guarantees
    statistically independent PCG64 streams across stages, robot types, material families, and subsystems
    regardless of call order or `PYTHONHASHSEED`.
    """
    entropy = [_key_to_uint64(master_seed)] + [_key_to_uint64(k) for k in keys]
    return np.random.SeedSequence(entropy)


def child_rng(master_seed: int, *keys: int | str) -> np.random.Generator:
    """Return a deterministic, statistically independent `PCG64DXSM` `Generator` for `(master_seed, *keys)`.

    Uses NumPy 2.x's `PCG64DXSM` bit generator (O'Neill 2019; improved 128-bit output mixing eliminating
    weak cross-stream correlations of legacy `PCG64`) seeded via `SeedSequence`.
    """
    return np.random.Generator(np.random.PCG64DXSM(child_seed_sequence(master_seed, *keys)))


def spawn_rng_map(master_seed: int, labels: Sequence[int | str], *prefix: int | str) -> dict:
    """Spawn a deterministic dict `{label: Generator}` using `SeedSequence` child streams."""
    return {label: child_rng(master_seed, *prefix, label) for label in labels}


# ------------------------------------------------------------------------------------------------------
# 2. Marginal distributions: triangular, log-triangular (>= 10x span), and discrete widened-triangle
# ------------------------------------------------------------------------------------------------------

def skewed_triangular_draw(
    rng: np.random.Generator,
    low: float,
    mode: float,
    high: float,
    n: int,
    span_threshold: float = 10.0,
) -> np.ndarray:
    """Draw `n` values on `[low, high]` with peak `mode`.

    Matches `RAWCLICDataCenters` statistical hygiene (R7):
    - When `high <= low`: constant array of `float(mode)`.
    - When `low > 0` and `high / low >= span_threshold` (order-of-magnitude trace assays): exact
      **log-triangular** distribution (`exp(triangular(ln(low), ln(mode), ln(high)))`), avoiding
      linear-triangular upward mean inflation on heavy-tailed trace metals.
    - Otherwise: standard linear triangular distribution on `(low, mode, high)`.
    """
    lo, mo, hi = float(low), float(mode), float(high)
    if hi <= lo:
        return np.full(n, mo, dtype=np.float64)
    mo = min(max(mo, lo), hi)
    if lo > 0.0 and (hi / lo) >= float(span_threshold):
        log_lo, log_mo, log_hi = math.log(lo), math.log(mo), math.log(hi)
        return np.exp(rng.triangular(log_lo, log_mo, log_hi, size=n))
    return rng.triangular(lo, mo, hi, size=n)


def whole_numbers_draw(
    rng: np.random.Generator,
    low: float,
    mode: float,
    high: float,
    n: int,
) -> np.ndarray:
    """Draw `n` whole numbers on `[int(low), int(high)]` using the widened-triangle integer rule.

    Preserves exact support at the endpoints (`low` and `high`) and exact triangular mean
    `(low + mode + high) / 3` (matching `02_composition.whole_numbers` and `RAWCLICDataCenters`).
    """
    lo, mo, hi = float(low), float(mode), float(high)
    if hi <= lo:
        return np.full(n, int(round(mo)), dtype=np.int64)
    values = np.arange(int(round(lo)), int(round(hi)) + 1, dtype=np.int64)
    left, right = lo - 0.5, hi + 0.5

    def _cdf(x: np.ndarray) -> np.ndarray:
        rising = (x - left) ** 2 / ((right - left) * max(mo - left, 1e-12))
        falling = 1.0 - (right - x) ** 2 / ((right - left) * max(right - mo, 1e-12))
        return np.clip(np.where(x <= mo, rising, falling), 0.0, 1.0)

    probs = _cdf(values + 0.5) - _cdf(values - 0.5)
    probs = np.maximum(probs, 0.0)
    probs /= probs.sum()
    return rng.choice(values, size=n, p=probs)


# ------------------------------------------------------------------------------------------------------
# 3. Iman–Conover (1982) exact marginal-preserving rank correlation (R2 PCB coupling & R7 macro coupling)
# ------------------------------------------------------------------------------------------------------

def iman_conover_correlate(
    columns: Sequence[np.ndarray],
    target_corr: np.ndarray | float,
    rng: np.random.Generator,
) -> list[np.ndarray]:
    """Reorder each marginal array in `columns` via Iman–Conover (1982) to match `target_corr`.

    Every returned column contains the EXACT multiset of values of its input column (zero distortion of
    marginal min/mode/max/median/quantiles), while the pairwise Spearman rank correlation matrix of the
    returned columns matches `target_corr` (to within finite-sample rank discretization).

    Constant columns (zero variance) are returned untouched without introducing `NaN`s.
    """
    k = len(columns)
    arrays = [np.asarray(col, dtype=np.float64) for col in columns]
    if k < 2:
        return [a.copy() for a in arrays]
    n = arrays[0].shape[0]
    if any(a.shape != (n,) for a in arrays):
        raise ValueError('iman_conover_correlate: all columns must be 1-D arrays of equal length.')
    if n < 3:
        return [a.copy() for a in arrays]

    if np.ndim(target_corr) == 0:
        if k != 2:
            raise ValueError('Scalar target_corr is only valid for exactly 2 columns.')
        rho = float(target_corr)
        corr = np.array([[1.0, rho], [rho, 1.0]], dtype=np.float64)
    else:
        corr = np.asarray(target_corr, dtype=np.float64)
        if corr.shape != (k, k):
            raise ValueError(f'target_corr shape {corr.shape} does not match {k} columns.')

    # Identify active (non-constant) columns so constant arrays never cause singular Cholesky or NaNs.
    active = [j for j, a in enumerate(arrays) if np.ptp(a) > 0.0]
    if len(active) < 2:
        return [a.copy() for a in arrays]

    sub_corr = corr[np.ix_(active, active)].copy()
    # Ensure exact symmetry and unit diagonal before Kruskal Spearman -> Gaussian-copula conversion:
    # rho_norm = 2 * sin(pi * rho_s / 6) (Kruskal 1958; Iman & Conover 1982).
    sub_corr = 0.5 * (sub_corr + sub_corr.T)
    sub_corr = np.clip(sub_corr, -1.0, 1.0)
    np.fill_diagonal(sub_corr, 1.0)
    sub_norm = 2.0 * np.sin(np.pi * sub_corr / 6.0)
    np.fill_diagonal(sub_norm, 1.0)

    # Ensure numerical positive-definiteness AFTER Kruskal conversion (in k >= 3 dimensions, element-wise
    # 2*sin(pi*rho/6) on a boundary PSD matrix can produce a tiny negative eigenvalue).
    try:
        P = np.linalg.cholesky(sub_norm)
    except np.linalg.LinAlgError:
        eigvals, eigvecs = np.linalg.eigh(sub_norm)
        eigvals = np.maximum(eigvals, 1e-8)
        sub_norm = eigvecs @ np.diag(eigvals) @ eigvecs.T
        d = np.sqrt(np.diag(sub_norm))
        sub_norm = sub_norm / np.outer(d, d)
        np.fill_diagonal(sub_norm, 1.0)
        P = np.linalg.cholesky(sub_norm)

    m = len(active)
    # Van der Waerden normal scores: Phi^-1(r / (n + 1)), shuffled independently per column.
    base_scores = ndtri(np.arange(1, n + 1, dtype=np.float64) / (n + 1.0))
    S = np.empty((n, m), dtype=np.float64)
    for j in range(m):
        S[:, j] = rng.permutation(base_scores)

    # Exact whitening: Cov(S_white) = I where T = Q Q^T => S_white = S @ Q^{-T} = solve(Q, S.T).T,
    # then Z = S_white @ P^T has exact sample correlation P P^T = sub_norm to machine precision.
    S -= S.mean(axis=0, keepdims=True)
    T = (S.T @ S) / n
    try:
        Q = np.linalg.cholesky(T)
        S_white = np.linalg.solve(Q, S.T).T
    except np.linalg.LinAlgError:
        S_white = S
    Z = S_white @ P.T

    out = [a.copy() for a in arrays]
    for idx_m, col_idx in enumerate(active):
        sorted_col = np.sort(arrays[col_idx])
        order = np.argsort(Z[:, idx_m], kind='mergesort')
        ranks = np.empty(n, dtype=np.int64)
        ranks[order] = np.arange(n, dtype=np.int64)
        out[col_idx] = sorted_col[ranks]
    return out


# ------------------------------------------------------------------------------------------------------
# 4. Hierarchical Dirichlet fleet-mix weighting (R1 Option A)
# ------------------------------------------------------------------------------------------------------

def dirichlet_fleet_weights(
    rng: np.random.Generator,
    prior_weights: Sequence[float] | np.ndarray,
    concentration: float,
    n: int,
) -> np.ndarray:
    """Draw an `(n, M)` matrix of fleet market-share weights on the simplex from `Dirichlet(concentration * p)`.

    - `prior_weights`: non-negative prior weight per catalogue robot (`1.0` commercial, `0.5` early commercial,
      `0.15` prototype or heavy wheeled kiosk > 200 kg, `0.0` excluded lab/retired/sub-15 kg rigs).
    - `concentration`: total Dirichlet concentration $\\alpha_0 > 0$ (default `10.0`, yielding realistic
      oligopolistic effective fleet diversity $N_{\\text{eff}} \\approx 6\\text{--}15$ consistent with
      Counterpoint/IDC 2025–2026 top-5 market concentration).
    - Active robots ($w_i > 0$) receive strictly positive weights summing to `1.0` in every draw; excluded
      robots ($w_i = 0$) receive exact `0.0` in every draw.
    """
    w = np.asarray(prior_weights, dtype=np.float64)
    if w.ndim != 1 or w.size == 0:
        raise ValueError('prior_weights must be a non-empty 1-D sequence.')
    if (w < 0).any():
        raise ValueError('prior_weights must be non-negative.')
    active = w > 0.0
    if not active.any():
        raise ValueError('prior_weights must have at least one strictly positive entry.')
    if concentration <= 0.0:
        raise ValueError('concentration must be strictly positive.')

    p_active = w[active] / w[active].sum()
    alphas = concentration * p_active
    n_active = int(active.sum())

    # Draw independent Gamma(alpha_i, 1) variates in log-space for small alpha (< 0.2) to prevent float64
    # underflow to exact 0.0 when concentration is small (Stan/SciPy Ahrens-Dieter log-gamma + logsumexp idiom).
    if float(np.min(alphas)) >= 0.2:
        gammas = np.empty((n, n_active), dtype=np.float64)
        for j, a in enumerate(alphas):
            gammas[:, j] = rng.gamma(shape=a, scale=1.0, size=n)
        row_sums = gammas.sum(axis=1, keepdims=True)
        act_weights = gammas / row_sums
    else:
        log_g = np.empty((n, n_active), dtype=np.float64)
        for j, a in enumerate(alphas):
            if a >= 0.2:
                g = np.maximum(rng.gamma(shape=a, scale=1.0, size=n), 1e-300)
                log_g[:, j] = np.log(g)
            else:
                g1 = np.maximum(rng.gamma(shape=a + 1.0, scale=1.0, size=n), 1e-300)
                u = np.maximum(rng.random(n), 1e-300)
                log_g[:, j] = np.log(g1) + np.log(u) / a
        row_max = log_g.max(axis=1, keepdims=True)
        shifted = np.exp(log_g - row_max)
        act_weights = shifted / shifted.sum(axis=1, keepdims=True)

    weights = np.zeros((n, w.size), dtype=np.float64)
    weights[:, active] = act_weights
    return weights


# ------------------------------------------------------------------------------------------------------
# 5. Coherent mass-budget simplex repair (R3 / B8: guarantees 0% negative remainders)
# ------------------------------------------------------------------------------------------------------

def enforce_positive_frame_budget(
    robot_mass: np.ndarray,
    component_masses: Mapping[str, np.ndarray],
    min_frame_fraction: float = 0.05,
) -> tuple[dict[str, np.ndarray], np.ndarray, np.ndarray]:
    """Ensure non-frame parts never exceed `(1 - min_frame_fraction) * robot_mass` in any draw.

    In rare extreme-tail draws where independently sampled parts (joints + battery + shell + electronics)
    would sum above `(1 - min_frame_fraction) * robot_mass`, proportionately scales ONLY those tail draws'
    non-frame components down to `(1 - min_frame_fraction) * robot_mass` so the structural frame remainder
    stays strictly positive (`>= min_frame_fraction * robot_mass`) while preserving exact mass conservation
    `sum(parts) + frame == robot_mass` to machine precision (`< 1e-12`).

    Returns `(scaled_components, frame_mass, scale_factor)` where `scale_factor == 1.0` for untouched draws
    and `< 1.0` strictly on repaired tail draws (transparently logged for diagnostics).
    """
    m_tot = np.asarray(robot_mass, dtype=np.float64)
    n = m_tot.shape[0]
    total_non_frame = sum((np.asarray(v, dtype=np.float64) for v in component_masses.values()), np.zeros(n))
    max_allowed = (1.0 - float(min_frame_fraction)) * m_tot
    exceeds = total_non_frame > max_allowed
    scale = np.ones(n, dtype=np.float64)
    if exceeds.any():
        scale[exceeds] = max_allowed[exceeds] / total_non_frame[exceeds]
    scaled = {k: np.asarray(v, dtype=np.float64) * scale for k, v in component_masses.items()}
    frame = m_tot - total_non_frame * scale
    return scaled, frame, scale


# ------------------------------------------------------------------------------------------------------
# 6. Smooth Weibull survival & coupled parent-robot retirement (R6 Option A)
# ------------------------------------------------------------------------------------------------------

def weibull_scale_from_median(median_life: np.ndarray | float, shape: np.ndarray | float) -> np.ndarray:
    """Convert median lifetime `L_50` and Weibull shape `beta` to Weibull scale `lambda = L_50 / (ln 2)^(1/beta)`."""
    med = np.asarray(median_life, dtype=np.float64)
    beta = np.asarray(shape, dtype=np.float64)
    return med / (math.log(2.0) ** (1.0 / beta))


def weibull_survival(
    age: np.ndarray | float,
    scale: np.ndarray | float,
    shape: np.ndarray | float,
    tail_cutoff: float = 1e-6,
) -> np.ndarray:
    """Evaluate smooth Weibull survival $S(t) = \\exp(-(t / \\lambda)^\\beta)$ with exact `1.0` at $t \\le 0$.

    Values below `tail_cutoff` are cleanly zeroed to avoid numerical dust in retired cohorts.
    """
    t = np.asarray(age, dtype=np.float64)
    lam = np.maximum(np.asarray(scale, dtype=np.float64), 1e-12)
    beta = np.asarray(shape, dtype=np.float64)
    positive = t > 0.0
    ratio = np.where(positive, np.maximum(t, 0.0) / lam, 0.0)
    # Cap exponent to prevent float64 overflow in power
    exponent = np.minimum(np.power(ratio, beta), 700.0)
    surv = np.where(positive, np.exp(-exponent), 1.0)
    if tail_cutoff > 0.0:
        surv = np.where(surv < tail_cutoff, 0.0, surv)
    return surv


def coupled_survival(part_survival: np.ndarray, parent_survival: np.ndarray) -> np.ndarray:
    """Effective component survival under coupled parent-robot retirement: $S_{\\text{eff}} = S_{\\text{part}} S_{\\text{robot}}$."""
    return np.asarray(part_survival, dtype=np.float64) * np.asarray(parent_survival, dtype=np.float64)


# ------------------------------------------------------------------------------------------------------
# 7. AR(1) fleet growth shocks & symmetric logistic-normal AR(1) type-share simplex (R7 Option A)
# ------------------------------------------------------------------------------------------------------

def ar1_growth_shocks(
    rng: np.random.Generator,
    n: int,
    steps: int,
    rho: float,
    sigma: float,
    anchor_first: bool = True,
) -> tuple[np.ndarray, np.ndarray]:
    """Generate `(multipliers, macro_shock)` for quarterly AR(1) log-growth uncertainty around a baseline trajectory.

    - `z[:, t] = rho * z[:, t-1] + sigma * eps[:, t]`, with `z[:, 0] = 0` when `anchor_first=True` (anchoring
      1 Jan 2024 historical stock exactly).
    - `multipliers = exp(z - 0.5 * Var(z))` (or median-centered `exp(z)` so the median equals the Plan A baseline
      exactly at every quarter!). We median-center `z` (`z -= median(z, axis=0)`) so median trajectory equals Plan A
      identically while uncertainty fans out smoothly to ~+/-25-35% by 2040.
    - `macro_shock`: terminal standardized log-shock `z[:, -1]` (length `n`) for positive DC–Robot coupling in 05.
    """
    if steps < 1:
        raise ValueError('steps must be >= 1.')
    z = np.zeros((n, steps), dtype=np.float64)
    if sigma > 0.0 and steps > 1:
        eps = rng.standard_normal((n, steps))
        start = 1 if anchor_first else 0
        if not anchor_first:
            z[:, 0] = (sigma / math.sqrt(max(1.0 - rho * rho, 1e-6))) * eps[:, 0]
        for t in range(max(start, 1), steps):
            z[:, t] = rho * z[:, t - 1] + sigma * eps[:, t]
        # Exact median centering so median(multipliers[:, t]) == 1.0 at every step
        z -= np.median(z, axis=0, keepdims=True)
    mult = np.exp(z)
    macro_shock = z[:, -1].copy()
    return mult, macro_shock


def symmetric_logistic_normal_simplex(
    rng: np.random.Generator,
    modes_t: np.ndarray,
    spread_t: np.ndarray,
    n: int,
    rho_time: float = 0.995,
) -> np.ndarray:
    """Draw `(n, T, K)` strictly positive market-share trajectories summing identically to `1.0` with zero asymmetry.

    Replaces the legacy asymmetric rearrangement/residual-type-3 algorithm (R7 Option A):
    - `modes_t`: `(T, K)` baseline share vectors summing to `1.0` at every quarter `t`.
    - `spread_t`: `(T,)` desired relative 95 % half-width (e.g. `0.10` in 2025 linearly rising to `0.30` in 2040).
    - Generates stationary zero-sum centered log-ratio (CLR) Gaussian AR(1) innovations $\\eta_{d,t,k}$ across
      all `K` types symmetrically (no type is treated as `1 - sum(others)`, eliminating both the correlation
      sign-flip discontinuity and the `-0.25` singularity!).
    - At each quarter `t`, calibrates the CLR log-scale $\\sigma_{t,k}$ so that the softmax output
      $s_{d,t,k} = m_{t,k} \\exp(\\sigma_{t,k} \\eta_{d,t,k}) / \\sum_j m_{t,j} \\exp(\\sigma_{t,j} \\eta_{d,t,j})$
      preserves the baseline modes at the median (`s_median ≈ m_t`), keeps adjacent-quarter correlation
      `>= 0.99`, achieves ~`±spread_t` 95 % relative half-width across all `K` types symmetrically, and
      guarantees $s_{d,t,k} > 0$ and $\\sum_k s_{d,t,k} = 1$ to machine precision in every draw and quarter.
    """
    modes = np.asarray(modes_t, dtype=np.float64)
    spreads = np.asarray(spread_t, dtype=np.float64)
    if modes.ndim != 2:
        raise ValueError('modes_t must have shape (T, K).')
    T, K = modes.shape
    if spreads.shape != (T,):
        raise ValueError(f'spread_t shape {spreads.shape} does not match T={T}.')
    if (modes <= 0).any():
        raise ValueError('modes_t must be strictly positive.')
    modes = modes / modes.sum(axis=1, keepdims=True)

    # Generate K independent standard-normal AR(1) paths, then project onto the zero-sum CLR subspace
    # symmetrically (each component has variance (K - 1) / K, rescaled to unit marginal variance 1.0).
    raw = np.empty((n, T, K), dtype=np.float64)
    raw[:, 0, :] = rng.standard_normal((n, K))
    innov_scale = math.sqrt(max(1.0 - rho_time * rho_time, 0.0))
    for t in range(1, T):
        raw[:, t, :] = rho_time * raw[:, t - 1, :] + innov_scale * rng.standard_normal((n, K))

    # Zero-sum symmetric projection across the K types; rescale each coordinate to exact unit variance.
    eta = raw - raw.mean(axis=2, keepdims=True)
    eta /= math.sqrt((K - 1.0) / K)

    # First-order Jacobian of softmax around mode m: d(ln s_k) = d(z_k) - sum_j m_j d(z_j).
    # For isotropic unit-variance zero-sum eta (Cov(eta_i, eta_j) = -1/(K-1) for i != j):
    # Var(eta_k - m . eta) = (1 - 2 m_k) + sum_j m_j^2 - (1/(K-1)) * (1 - 2 m_k - (1 - sum_j m_j^2))
    # Computing the exact variance numerically from the symmetric covariance matrix Sigma_eta is 3 lines and exact!
    Sigma = np.full((K, K), -1.0 / (K - 1.0), dtype=np.float64)
    np.fill_diagonal(Sigma, 1.0)

    out = np.empty((n, T, K), dtype=np.float64)
    z95 = 1.959963984540054
    for t in range(T):
        m = modes[t]
        sp = float(spreads[t])
        if sp <= 0.0:
            out[:, t, :] = m
            continue
        # Target log-std so that 95 % relative half-width (exp(z95*sd) - exp(-z95*sd))/2 ≈ sp:
        # sinh(z95 * sd) = sp => sd = arcsinh(sp) / z95
        target_sd = math.asinh(sp) / z95
        # Softmax Jacobian J = I - 1 m^T; marginal variance of (J @ diag(c) @ eta)_k
        # Start with uniform c = target_sd / sqrt(diag(J Sigma J^T)) and do 4 fixed-point iterations so all K
        # types hit target_sd simultaneously (exact symmetric calibration!).
        J = np.eye(K) - np.outer(np.ones(K), m)
        c = np.full(K, target_sd, dtype=np.float64)
        for _ in range(6):
            M_cov = (J * c[None, :]) @ Sigma @ (J * c[None, :]).T
            sd_now = np.sqrt(np.maximum(np.diag(M_cov), 1e-12))
            c *= target_sd / sd_now
        log_w = np.log(m)[None, :] + eta[:, t, :] * c[None, :]
        log_w -= log_w.max(axis=1, keepdims=True)
        w = np.exp(log_w)
        out[:, t, :] = w / w.sum(axis=1, keepdims=True)
    return out


# ------------------------------------------------------------------------------------------------------
# 8. Rearrangement algorithm utility (Puccetti & Rüschendorf 2012)
# ------------------------------------------------------------------------------------------------------

def rearrange_simplex(columns: Sequence[np.ndarray], max_iter: int = 12) -> list[np.ndarray]:
    """Puccetti–Rüschendorf rearrangement minimizing variance of the row sum across `columns`."""
    cols = [np.asarray(c, dtype=np.float64).copy() for c in columns]
    k = len(cols)
    if k < 2:
        return cols
    total = sum(cols)
    prev_var = float(np.var(total))
    for _ in range(max_iter):
        for j in range(k):
            rest = total - cols[j]
            order = np.argsort(rest, kind='mergesort')
            sorted_col = np.sort(cols[j])[::-1]
            rearranged = np.empty_like(cols[j])
            rearranged[order] = sorted_col
            total = rest + rearranged
            cols[j] = rearranged
        cur_var = float(np.var(total))
        if abs(prev_var - cur_var) <= 1e-12 * max(prev_var, 1.0):
            break
        prev_var = cur_var
    return cols


# ------------------------------------------------------------------------------------------------------
# 9. Global sensitivity analysis: Spearman rank correlation & Partial Rank Correlation Coefficient (PRCC)
# ------------------------------------------------------------------------------------------------------

def spearman_prcc_sensitivity(
    inputs: Mapping[str, np.ndarray],
    output: np.ndarray,
    ridge: float = 1e-9,
) -> list[dict]:
    """Compute Spearman rank correlation (`spearman_rho`) and PRCC (`prcc`) of `output` against every input.

    Filters to finite draws (`np.isfinite`), drops constant inputs (`std == 0`), computes exact rank matrices,
    and solves the precision matrix of the standardized rank correlation matrix with tiny ridge regularization
    (`ridge * I`) for numerical stability even when inputs are strongly correlated.

    Returns rows sorted descending by `abs(prcc)`:
    `[{'parameter', 'spearman_rho', 'prcc', 'abs_prcc', 'n_valid'}, ...]`.
    """
    y = np.asarray(output, dtype=np.float64)
    if y.ndim != 1 or y.size < 4:
        return []
    valid = np.isfinite(y)
    names = list(inputs.keys())
    arrays = []
    for name in names:
        arr = np.asarray(inputs[name], dtype=np.float64)
        if arr.shape != y.shape:
            raise ValueError(f"Input '{name}' shape {arr.shape} != output shape {y.shape}.")
        valid &= np.isfinite(arr)
        arrays.append(arr)

    n_valid = int(valid.sum())
    if n_valid < 4:
        return []

    y_v = y[valid]
    if np.ptp(y_v) <= 0.0:
        return [
            {'parameter': name, 'spearman_rho': 0.0, 'prcc': 0.0, 'abs_prcc': 0.0, 'n_valid': n_valid}
            for name in names
        ]

    active_names = []
    rank_cols = []
    dropped_names = []
    for name, arr in zip(names, arrays):
        a_v = arr[valid]
        if np.ptp(a_v) <= 0.0:
            dropped_names.append(name)
        else:
            active_names.append(name)
            rank_cols.append(rankdata(a_v))

    ry = rankdata(y_v)
    results = []
    if active_names:
        # Stack [X_ranks, y_ranks] -> shape (n_valid, p + 1)
        M = np.column_stack(rank_cols + [ry])
        M -= M.mean(axis=0, keepdims=True)
        stds = M.std(axis=0, keepdims=True)
        stds = np.where(stds > 0.0, stds, 1.0)
        M /= stds
        C = (M.T @ M) / n_valid
        # Spearman rho is directly the last column of C!
        spearman_vec = np.clip(C[:-1, -1], -1.0, 1.0)
        # PRCC via precision matrix P = (C + ridge * I)^-1: PRCC_i = -P_{i, y} / sqrt(P_{i, i} * P_{y, y})
        p = len(active_names)
        C_reg = C + ridge * np.eye(p + 1, dtype=np.float64)
        try:
            P = np.linalg.inv(C_reg)
        except np.linalg.LinAlgError:
            P = np.linalg.pinv(C_reg)
        pyy = max(float(P[-1, -1]), 1e-18)
        for j, name in enumerate(active_names):
            pjj = max(float(P[j, j]), 1e-18)
            prcc = float(np.clip(-P[j, -1] / math.sqrt(pjj * pyy), -1.0, 1.0))
            rho = float(spearman_vec[j])
            results.append({
                'parameter': name,
                'spearman_rho': rho,
                'prcc': prcc,
                'abs_prcc': abs(prcc),
                'n_valid': n_valid,
            })

    for name in dropped_names:
        results.append({
            'parameter': name,
            'spearman_rho': 0.0,
            'prcc': 0.0,
            'abs_prcc': 0.0,
            'n_valid': n_valid,
        })

    results.sort(key=lambda r: (-r['abs_prcc'], -abs(r['spearman_rho']), r['parameter']))
    return results


# ------------------------------------------------------------------------------------------------------
# 10. State-of-the-art UQ, MCSE, Modern Given-Data GSA, RQMC & Heavy-Tailed Copulas (2020–2026 SOTA)
# ------------------------------------------------------------------------------------------------------

def quantile_mcse(
    samples: np.ndarray,
    probs: Sequence[float] = (0.025, 0.5, 0.975),
    positive_only: bool = False,
) -> dict:
    """Compute exact nonparametric Maritz–Jarrett (1978) Beta order-statistic MCSE & split-half convergence.

    Directly implements Heijungs (2020) and Morris, White & Crowther (2019) best practice: never report
    Monte Carlo sample size `N` without reporting Monte Carlo Standard Error (MCSE) on headline quantiles
    (`P2.5`, `P50`, `P97.5`) and a distribution-wide split-half Wasserstein-1 convergence metric (`W1 / IQR`).

    Evaluates exact regularized incomplete Beta weights `I_{i/n}(p(n+1), (1-p)(n+1))` localized to
    `±7.5 * sqrt(n * p * (1 - p))` around the target order statistic so even `N = 200,000` runs in `< 5 ms`.
    """
    arr = np.asarray(samples, dtype=np.float64)
    arr = arr[np.isfinite(arr)]
    n_total = int(arr.size)
    if positive_only:
        arr = arr[arr > 0.0]
    n = int(arr.size)
    held_pct = 100.0 * n / n_total if n_total > 0 else 0.0

    out: dict = {'n_total': n_total, 'n_used': n, 'held_pct': held_pct, 'quantiles': {}}
    if n < 10:
        for p in probs:
            est = float(np.quantile(arr, p)) if n > 0 else 0.0
            out['quantiles'][float(p)] = {'est': est, 'mcse': float('nan'), 'rel_mcse_pct': float('nan')}
        out['split_half_w1_over_iqr'] = float('nan')
        out['split_half_w1_over_gmd'] = float('nan')
        return out

    xs = np.sort(arr)
    for p in probs:
        pf = float(p)
        est = float(np.quantile(xs, pf))
        a = pf * (n + 1.0)
        b = (1.0 - pf) * (n + 1.0)
        sd_k = math.sqrt(max(n * pf * (1.0 - pf), 1.0))
        lo = max(0, int(math.floor(a - 7.5 * sd_k)) - 2)
        hi = min(n, int(math.ceil(a + 7.5 * sd_k)) + 3)
        edges = np.arange(lo, hi + 1, dtype=np.float64) / float(n)
        cdf_vals = betainc(a, b, np.clip(edges, 0.0, 1.0))
        w = np.maximum(np.diff(cdf_vals), 0.0)
        w_sum = float(w.sum())
        if w_sum > 0.0:
            w /= w_sum
            seg = xs[lo:hi]
            # Shift by median of segment for catastrophic-cancellation-free float64 variance
            c0 = float(seg[len(seg) // 2])
            d = seg - c0
            mu_d = float(np.dot(w, d))
            var_q = max(float(np.dot(w, d * d)) - mu_d * mu_d, 0.0)
            mcse = math.sqrt(var_q)
        else:
            mcse = 0.0
        rel = (100.0 * mcse / abs(est)) if abs(est) > 1e-18 else float('nan')
        out['quantiles'][pf] = {'est': est, 'mcse': mcse, 'rel_mcse_pct': rel}

    # Split-half Wasserstein-1 distance normalized by IQR and GMD (multimodal-safe distribution-wide convergence)
    half = n // 2
    q25, q75 = float(np.quantile(xs, 0.25)), float(np.quantile(xs, 0.75))
    iqr = q75 - q25
    idx_g = np.arange(1, n + 1, dtype=np.float64)
    gmd = float(2.0 * np.sum((2.0 * idx_g - float(n) - 1.0) * xs) / (float(n) * float(n)))
    w1 = float(wasserstein_distance(arr[:half], arr[half:2 * half])) if half >= 10 else float('nan')
    if half >= 10 and iqr > 1e-18:
        out['split_half_w1_over_iqr'] = w1 / iqr
    else:
        out['split_half_w1_over_iqr'] = 0.0 if iqr <= 1e-18 else float('nan')
    if half >= 10 and gmd > 1e-18:
        out['split_half_w1_over_gmd'] = w1 / gmd
    else:
        out['split_half_w1_over_gmd'] = 0.0 if gmd <= 1e-18 else float('nan')
    return out


def chatterjee_xi(x: np.ndarray, y: np.ndarray) -> tuple[float, float]:
    """Chatterjee (2021, JASA Eq. 1.1 & Theorem 2.2) rank correlation `xi_n` and exact tie-adjusted asymptotic
    independence p-value (seeded uniform random tie-breaking on X; maximum ranks on Y).

    Consistent for ANY functional dependence `Y = f(X)` (monotonic or strongly non-monotonic/periodic),
    computed in `O(N log N)` time. Under `H0: X independent of Y`, `sqrt(n) * xi_n -> N(0, tau_n^2)`.
    """
    xv = np.asarray(x, dtype=np.float64)
    yv = np.asarray(y, dtype=np.float64)
    valid = np.isfinite(xv) & np.isfinite(yv)
    xv, yv = xv[valid], yv[valid]
    n = int(xv.size)
    if n < 5 or np.ptp(xv) <= 0.0 or np.ptp(yv) <= 0.0:
        return 0.0, 1.0
    rng_tie = np.random.Generator(np.random.PCG64DXSM(0xC4A77E21EE))
    order = np.lexsort((rng_tie.random(n), xv))
    yo = yv[order]
    r = rankdata(yo, method='max')
    l_desc = rankdata(-yo, method='max')
    den = 2.0 * float(np.sum(l_desc * (n - l_desc)))
    if den <= 0.0:
        return 0.0, 1.0
    nf = float(n)
    xi = float(1.0 - (nf * float(np.sum(np.abs(np.diff(r))))) / den)
    u = np.sort(r)
    idx = np.arange(1, n + 1, dtype=np.float64)
    an = float(np.sum((2.0 * (nf - idx) + 1.0) * (u * u))) / (nf ** 4)
    v = np.cumsum(u)
    bn = float(np.sum((v + (nf - idx) * u) ** 2)) / (nf ** 5)
    cn = float(np.sum((2.0 * (nf - idx) + 1.0) * u)) / (nf ** 3)
    dn = den / (2.0 * (nf ** 3))
    tau2 = max((an - 2.0 * bn + cn * cn) / max(dn * dn, 1e-18), 1e-12)
    z = xi * math.sqrt(nf / tau2)
    pval = float(1.0 - ndtr(z))
    return xi, pval


def gamboa_rank_sobol(x: np.ndarray, y: np.ndarray) -> float:
    """Gamboa, Gremaud, Klein & Lagnoux (2022, SIAM/ASA JUQ) tuning-free Rank-Sobol first-order `S_1`.

    Estimates `Var(E[Y | X]) / Var(Y)` directly from given Monte Carlo draws in `O(N log N)` time with
    ZERO tuning parameters (no arbitrary `n_bins`), using seeded uniform random tie-breaking on discrete `X`.
    """
    xv = np.asarray(x, dtype=np.float64)
    yv = np.asarray(y, dtype=np.float64)
    valid = np.isfinite(xv) & np.isfinite(yv)
    xv, yv = xv[valid], yv[valid]
    n = int(xv.size)
    if n < 5 or np.ptp(xv) <= 0.0:
        return 0.0
    rng_tie = np.random.Generator(np.random.PCG64DXSM(0x6A4B0A2022))
    order = np.lexsort((rng_tie.random(n), xv))
    ys = yv[order]
    yc = ys - float(np.mean(ys))
    var_y = float(np.mean(yc * yc))
    if var_y <= 1e-24:
        return 0.0
    cov_nn = float(np.mean(yc * np.roll(yc, -1)))
    return float(np.clip(cov_nn / var_y, 0.0, 1.0))


def borgonovo_ot_w1(x: np.ndarray, y: np.ndarray, n_bins: int = 20) -> float:
    """Borgonovo, Figalli, Plischke & Savaré (2024, Management Science) Optimal-Transport `W_1` GSA index.

    Normalized by the sharp Gini Mean Difference upper bound `GMD(Y) = E|Y - Y'|`, yielding an affine-invariant
    index in `[0, 1]` that equals `0` iff `Y` is independent of `X` and `1` iff `Y = f(X)` almost surely.
    Detects full-distribution, tail, and higher-order interaction shifts missed by variance-only indices.
    """
    xv = np.asarray(x, dtype=np.float64)
    yv = np.asarray(y, dtype=np.float64)
    valid = np.isfinite(xv) & np.isfinite(yv)
    xv, yv = xv[valid], yv[valid]
    n = int(xv.size)
    if n < 20 or np.ptp(xv) <= 0.0 or np.ptp(yv) <= 0.0:
        return 0.0
    y_sorted = np.sort(yv)
    idx = np.arange(1, n + 1, dtype=np.float64)
    # Exact Gini Mean Difference: E|Y - Y'| = (2 / n^2) * sum_k (2k - n - 1) * y_(k)
    gmd = float(2.0 * np.sum((2.0 * idx - n - 1.0) * y_sorted) / (float(n) * float(n)))
    if gmd <= 1e-24:
        return 0.0

    r = rankdata(xv, method='average')
    eff_bins = max(4, min(int(n_bins), n // 15))
    bins = np.minimum((eff_bins * (r - 1.0) / n).astype(int), eff_bins - 1)
    use_quantile_grid = n > 20_000
    if use_quantile_grid:
        u_grid = (np.arange(1000, dtype=np.float64) + 0.5) / 1000.0
        q_y = np.quantile(y_sorted, u_grid)

    w1_sum = 0.0
    w_tot = 0.0
    for b in range(eff_bins):
        yb = yv[bins == b]
        if yb.size >= 2:
            w = float(yb.size) / float(n)
            if use_quantile_grid:
                dist = float(np.mean(np.abs(q_y - np.quantile(yb, u_grid))))
            else:
                dist = float(wasserstein_distance(y_sorted, yb))
            w1_sum += w * dist
            w_tot += w
    if w_tot <= 0.0:
        return 0.0
    return float(np.clip((w1_sum / w_tot) / gmd, 0.0, 1.0))


def hsic_r2(
    x: np.ndarray,
    y: np.ndarray,
    max_n: int = 1200,
    bandwidth: float = 0.25,
    seed: int = 17,
) -> float:
    """Da Veiga (2015, 2021, SIAM/ASA JUQ) scale-invariant rank-space Laplacian `R^2`-HSIC index.

    Transforms `(x, y)` to uniform rank margins `u = rank / (n + 1)` and evaluates the normalized
    Hilbert–Schmidt Independence Criterion with the characteristic Laplacian kernel `exp(-|u - v| / bw)`,
    cleanly detecting monotonic, periodic/non-monotonic, and interaction dependencies.
    """
    xv = np.asarray(x, dtype=np.float64)
    yv = np.asarray(y, dtype=np.float64)
    valid = np.isfinite(xv) & np.isfinite(yv)
    xv, yv = xv[valid], yv[valid]
    n = int(xv.size)
    if n < 10 or np.ptp(xv) <= 0.0 or np.ptp(yv) <= 0.0:
        return 0.0
    if n > max_n:
        sub_rng = np.random.Generator(np.random.PCG64DXSM(seed))
        sub = sub_rng.choice(n, size=max_n, replace=False)
        xv, yv = xv[sub], yv[sub]
        n = max_n
    ux = rankdata(xv) / (n + 1.0)
    uy = rankdata(yv) / (n + 1.0)
    K = np.exp(-np.abs(ux[:, None] - ux[None, :]) / float(bandwidth))
    L = np.exp(-np.abs(uy[:, None] - uy[None, :]) / float(bandwidth))
    Kc = K - K.mean(axis=0, keepdims=True) - K.mean(axis=1, keepdims=True) + float(K.mean())
    Lc = L - L.mean(axis=0, keepdims=True) - L.mean(axis=1, keepdims=True) + float(L.mean())
    hsic_xy = float(np.sum(Kc * Lc))
    hsic_xx = float(np.sum(Kc * Kc))
    hsic_yy = float(np.sum(Lc * Lc))
    if hsic_xx <= 1e-24 or hsic_yy <= 1e-24:
        return 0.0
    return float(np.clip(hsic_xy / math.sqrt(hsic_xx * hsic_yy), 0.0, 1.0))


def rank_shapley_effects(
    inputs: Mapping[str, np.ndarray],
    output: np.ndarray,
    exact_max_dim: int = 10,
    n_perms: int = 1500,
    seed: int = 23,
) -> dict[str, float]:
    """Owen (2014) / Song, Nelson & Staum (2016) / Iooss & Prieur (2019) rank-space Shapley effects.

    Allocates rank-regression variance `R^2_rank` axiomatically across correlated inputs so
    `sum_i Sh_i == R^2_rank` identically. Uses exact `2^p` subset enumeration when `p <= exact_max_dim`,
    and exact-efficiency permutation Shapley (Castro–Gómez–Tejada 2009) for `p > exact_max_dim`.
    """
    y = np.asarray(output, dtype=np.float64)
    names = list(inputs.keys())
    if y.ndim != 1 or y.size < 5 or not names:
        return {nm: 0.0 for nm in names}
    valid = np.isfinite(y)
    arrays = []
    for nm in names:
        arr = np.asarray(inputs[nm], dtype=np.float64)
        valid &= np.isfinite(arr)
        arrays.append(arr)
    y_v = y[valid]
    if y_v.size < 5 or np.ptp(y_v) <= 0.0:
        return {nm: 0.0 for nm in names}

    active_names = []
    r_cols = []
    for nm, arr in zip(names, arrays):
        av = arr[valid]
        if np.ptp(av) > 0.0:
            r = rankdata(av)
            r = (r - float(r.mean())) / (float(r.std()) + 1e-15)
            active_names.append(nm)
            r_cols.append(r)

    out = {nm: 0.0 for nm in names}
    p = len(active_names)
    if p == 0:
        return out

    ry = rankdata(y_v)
    ry = (ry - float(ry.mean())) / (float(ry.std()) + 1e-15)
    R = np.column_stack(r_cols)
    n_v = float(y_v.size)
    C_xx = (R.T @ R) / n_v
    c_xy = (R.T @ ry) / n_v

    if p <= exact_max_dim:
        v_cache: dict[tuple[int, ...], float] = {(): 0.0}
        for r_sz in range(1, p + 1):
            for comb in combinations(range(p), r_sz):
                idx = list(comb)
                sub_c = C_xx[np.ix_(idx, idx)]
                sub_xy = c_xy[idx]
                v_cache[comb] = float(np.clip(sub_xy @ np.linalg.pinv(sub_c) @ sub_xy, 0.0, 1.0))
        fact = [math.factorial(k) for k in range(p + 1)]
        for i, nm in enumerate(active_names):
            others = [j for j in range(p) if j != i]
            val = 0.0
            for r_sz in range(p):
                w = fact[r_sz] * fact[p - r_sz - 1] / fact[p]
                for comb in combinations(others, r_sz):
                    with_i = tuple(sorted(comb + (i,)))
                    val += w * (v_cache[with_i] - v_cache[comb])
            out[nm] = float(max(val, 0.0))
        return out

    # Permutation Shapley with exact Gram-Schmidt orthogonalization of C_xx per permutation (exact sum == R^2!)
    perm_rng = np.random.Generator(np.random.PCG64DXSM(seed))
    # Cholesky factor of C_xx (regularized if collinear) so C_xx = B^T B, then R^2(subset) = ||proj(v_y)||^2
    eigvals, eigvecs = np.linalg.eigh(C_xx)
    eigvals = np.maximum(eigvals, 1e-12)
    B = np.diag(np.sqrt(eigvals)) @ eigvecs.T  # columns b_j satisfy b_i . b_j = C_xx[i, j]
    # Solve B^T v_y = c_xy -> v_y = diag(1/sqrt(eigvals)) @ eigvecs.T @ c_xy
    v_y = (eigvecs.T @ c_xy) / np.sqrt(eigvals)

    accum = np.zeros(p, dtype=np.float64)
    for _ in range(int(n_perms)):
        perm = perm_rng.permutation(p)
        # Modified Gram-Schmidt on B[:, perm]
        Q_basis = np.empty((p, p), dtype=np.float64)
        n_basis = 0
        for j in perm:
            vec = B[:, j].copy()
            if n_basis > 0:
                proj = Q_basis[:, :n_basis].T @ vec
                vec -= Q_basis[:, :n_basis] @ proj
            norm = float(np.linalg.norm(vec))
            if norm > 1e-10:
                q_vec = vec / norm
                Q_basis[:, n_basis] = q_vec
                n_basis += 1
                contrib = float(np.dot(q_vec, v_y)) ** 2
                accum[j] += contrib
    accum /= float(n_perms)
    for i, nm in enumerate(active_names):
        out[nm] = float(max(accum[i], 0.0))
    return out


def modern_gsa_summary(
    inputs: Mapping[str, np.ndarray],
    output: np.ndarray,
    ridge: float = 1e-9,
    n_bins: int = 20,
    hsic_max_n: int = 1000,
) -> list[dict]:
    """Unified 2020–2026 given-data Global Sensitivity Analysis combining complementary indices:

    - `spearman_rho`, `prcc`, `abs_prcc`: directional / direct partial effect under correlated inputs.
    - `gamboa_rank_sobol`: Gamboa et al. (2022) tuning-free `O(N log N)` non-monotonic first-order `S_1`.
    - `chatterjee_xi`, `chatterjee_p`: Chatterjee (2021) functional dependence index & exact null p-value.
    - `borgonovo_ot_w1`: Borgonovo et al. (2024) GMD-normalized Optimal-Transport `W_1` full-distribution index.
    - `hsic_r2`: Da Veiga (2021) rank-space Laplacian `R^2`-HSIC kernel dependence index.
    - `rank_shapley`: Owen/Song/Iooss rank-space Shapley effect (`sum == R^2_rank` under correlation).
    """
    base_rows = spearman_prcc_sensitivity(inputs, output, ridge=ridge)
    if not base_rows:
        return []
    y = np.asarray(output, dtype=np.float64)
    shap = rank_shapley_effects(inputs, y)
    for rec in base_rows:
        nm = rec['parameter']
        x = np.asarray(inputs[nm], dtype=np.float64)
        xi, xi_p = chatterjee_xi(x, y)
        rec['gamboa_rank_sobol'] = gamboa_rank_sobol(x, y)
        rec['chatterjee_xi'] = xi
        rec['chatterjee_p'] = xi_p
        rec['borgonovo_ot_w1'] = borgonovo_ot_w1(x, y, n_bins=n_bins)
        rec['hsic_r2'] = hsic_r2(x, y, max_n=hsic_max_n)
        rec['rank_shapley'] = shap.get(nm, 0.0)
    return base_rows


def rqmc_sobol_replicates(
    dim: int,
    n_per_rep: int,
    n_reps: int = 16,
    master_seed: int = 42,
) -> np.ndarray:
    """Generate `n_reps` independent Owen-scrambled Sobol' point sets of shape `(n_reps, n_per_rep, dim)`.

    Implements Owen (2023) & L'Ecuyer et al. (2023) Randomized Quasi-Monte Carlo (RQMC): each replicate is an
    unbiased, independent Owen-scrambled `(t, m, d)`-net (`n_per_rep` must be a power of 2), enabling exact
    unbiased variance & Student-t confidence interval estimation across replicates via `rqmc_estimate_and_se`.
    """
    if dim < 1:
        raise ValueError('dim must be >= 1.')
    if n_per_rep < 2 or (n_per_rep & (n_per_rep - 1)) != 0:
        raise ValueError(f'n_per_rep must be a power of 2 >= 2, got {n_per_rep}.')
    if n_reps < 2:
        raise ValueError('n_reps must be >= 2 for unbiased replicate SE estimation.')
    m_pow = int(round(math.log2(n_per_rep)))
    out = np.empty((n_reps, n_per_rep, dim), dtype=np.float64)
    for r in range(n_reps):
        eng = qmc.Sobol(d=dim, scramble=True, rng=child_rng(master_seed, 'rqmc_sobol', r))
        out[r] = eng.random_base2(m=m_pow)
    return out


def rqmc_estimate_and_se(rep_estimates: Sequence[float] | np.ndarray, alpha: float = 0.05) -> dict:
    """Compute exact unbiased RQMC mean, replicate SE, and Student-t confidence interval (L'Ecuyer et al. 2023)."""
    vals = np.asarray(rep_estimates, dtype=np.float64)
    r = int(vals.size)
    if r < 2:
        raise ValueError('Need at least 2 independent RQMC replicates.')
    mean = float(np.mean(vals))
    se = float(np.std(vals, ddof=1) / math.sqrt(r))
    t_crit = float(student_t.ppf(1.0 - 0.5 * alpha, df=r - 1))
    return {'mean': mean, 'se': se, 'ci_low': mean - t_crit * se, 'ci_high': mean + t_crit * se, 'n_reps': r}


def student_t_copula_correlate(
    columns: Sequence[np.ndarray],
    target_corr: np.ndarray | float,
    df: float,
    rng: np.random.Generator,
) -> list[np.ndarray]:
    """Reorder marginal arrays in `columns` via a heavy-tailed Student-t copula (positive tail dependence).

    Preserves the EXACT multiset of values of every input column (zero marginal distortion) while inducing
    strictly positive upper/lower tail dependence `lambda_U = 2 * t_{df+1}(-sqrt((df+1)*(1-rho)/(1+rho))) > 0`
    for copula tail-stress testing against Gaussian copulas (`lambda_U = 0`).
    """
    if df <= 0.0:
        raise ValueError('Student-t copula df must be > 0.')
    k = len(columns)
    arrays = [np.asarray(col, dtype=np.float64) for col in columns]
    if k < 2:
        return [a.copy() for a in arrays]
    n = arrays[0].shape[0]
    if any(a.shape != (n,) for a in arrays):
        raise ValueError('student_t_copula_correlate: all columns must be 1-D arrays of equal length.')
    if n < 3:
        return [a.copy() for a in arrays]

    if np.ndim(target_corr) == 0:
        if k != 2:
            raise ValueError('Scalar target_corr is only valid for exactly 2 columns.')
        rho = float(target_corr)
        corr = np.array([[1.0, rho], [rho, 1.0]], dtype=np.float64)
    else:
        corr = np.asarray(target_corr, dtype=np.float64)

    active = [j for j, a in enumerate(arrays) if np.ptp(a) > 0.0]
    if len(active) < 2:
        return [a.copy() for a in arrays]

    sub_corr = corr[np.ix_(active, active)].copy()
    sub_corr = 0.5 * (sub_corr + sub_corr.T)
    sub_corr = np.clip(sub_corr, -1.0, 1.0)
    np.fill_diagonal(sub_corr, 1.0)
    sub_norm = 2.0 * np.sin(np.pi * sub_corr / 6.0)
    np.fill_diagonal(sub_norm, 1.0)
    try:
        P = np.linalg.cholesky(sub_norm)
    except np.linalg.LinAlgError:
        eigvals, eigvecs = np.linalg.eigh(sub_norm)
        eigvals = np.maximum(eigvals, 1e-8)
        sub_norm = eigvecs @ np.diag(eigvals) @ eigvecs.T
        d = np.sqrt(np.diag(sub_norm))
        sub_norm = sub_norm / np.outer(d, d)
        np.fill_diagonal(sub_norm, 1.0)
        P = np.linalg.cholesky(sub_norm)

    m = len(active)
    Z_gauss = rng.standard_normal((n, m)) @ P.T
    chi2_scale = np.sqrt(rng.chisquare(df=float(df), size=n) / float(df))
    T_scores = Z_gauss / chi2_scale[:, None]

    out = [a.copy() for a in arrays]
    for idx_m, col_idx in enumerate(active):
        sorted_col = np.sort(arrays[col_idx])
        order = np.argsort(T_scores[:, idx_m], kind='mergesort')
        ranks = np.empty(n, dtype=np.int64)
        ranks[order] = np.arange(n, dtype=np.int64)
        out[col_idx] = sorted_col[ranks]
    return out


def benjamini_hochberg(p_values: Sequence[float] | np.ndarray) -> np.ndarray:
    """Exact Benjamini–Hochberg step-up FDR-adjusted q-values for multiple hypothesis testing."""
    p = np.asarray(p_values, dtype=np.float64)
    m = int(p.size)
    if m == 0:
        return np.array([], dtype=np.float64)
    order = np.argsort(p, kind='mergesort')
    ranked_p = p[order]
    q_sorted = ranked_p * float(m) / np.arange(1, m + 1, dtype=np.float64)
    q_sorted = np.minimum.accumulate(q_sorted[::-1])[::-1]
    q_sorted = np.clip(q_sorted, 0.0, 1.0)
    q = np.empty(m, dtype=np.float64)
    q[order] = q_sorted
    return q
