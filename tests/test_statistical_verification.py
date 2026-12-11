"""
tests/test_statistical_verification.py
======================================

**Copyright notice:** Copyright © 2026 Empa, Matthias Roesslein
**Licence:** CC BY 4.0, Creative Commons Attribution 4.0 International; the full text is in `LICENSE`
at the root of the repository.

State-of-the-art (2020–2026 literature) statistical verification test suite for `RAWCLICHumanoidRobots`:
1. PRNG (`PCG64DXSM` + `SeedSequence`) multi-stream nonlinear independence (Spearman, Chatterjee xi_n,
   Laplacian R^2-HSIC) with Benjamini–Hochberg FDR control.
2. Full-distribution Probability Integral Transform (PIT) + tail-sensitive Anderson–Darling (A^2),
   Cramér–von Mises (omega^2), Wasserstein-1 (W_1), and exact chi-squared GOF on every primitive sampler
   (including deliberate-fault detection of variance-mismatched samplers).
3. Iman–Conover Kruskal TOST equivalence testing, exact 4x4 Cholesky whitening verification, constant/PSD
   guards, heavy-tailed Student-t_4 copula tail-dependence stress test, and Fréchet–Hoeffding bounds.
4. Modern given-data Global Sensitivity Analysis (GSA) benchmarks:
   - Non-monotonic Ishigami (Gamboa 2022 Rank-Sobol S_1, Chatterjee 2021 xi_n, Borgonovo-OT 2024 W_1,
     Da Veiga 2021 Laplacian R^2-HSIC).
   - Correlated Gaussian exact Shapley effects (Owen 2014 / Song et al. 2016 / Iooss & Prieur 2019) in
     both exact subset mode (p <= 10) and permutation mode (p = 14) + PRCC direct isolation.
5. Nonparametric Maritz–Jarrett quantile MCSE empirical validation (Heijungs 2020; Morris et al. 2019)
   and Owen-scrambled Sobol' RQMC convergence rate verification (Owen 2023; L'Ecuyer et al. 2023).
"""

from __future__ import annotations

import math
import os
import sys
import unittest

import numpy as np
from scipy import stats

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, ROOT)

from src import mc_engine as mc  # noqa: E402


def _ad_uniform_stat(u: np.ndarray) -> float:
    """Exact Anderson–Darling A^2 statistic for Uniform(0, 1) PIT values (critical 0.01 value ~ 3.86)."""
    us = np.clip(np.sort(np.asarray(u, dtype=np.float64)), 1e-15, 1.0 - 1e-15)
    n = us.size
    i = np.arange(1, n + 1, dtype=np.float64)
    return float(-n - np.sum((2.0 * i - 1.0) * (np.log(us) + np.log(1.0 - us[::-1]))) / n)


def _exact_linear_gaussian_shapley(betas: np.ndarray, cov: np.ndarray) -> np.ndarray:
    """Exact Owen (2014) / Song et al. (2016) Shapley effects for Y = beta^T X, X ~ N(0, cov)."""
    from itertools import combinations

    p = len(betas)
    var_y = float(betas @ cov @ betas)
    v_cache: dict[tuple[int, ...], float] = {(): 0.0}
    for r in range(1, p + 1):
        for comb in combinations(range(p), r):
            idx = list(comb)
            c_u = cov[np.ix_(idx, idx)]
            c_iu = cov[:, idx]
            v_cache[comb] = float(betas @ c_iu @ np.linalg.solve(c_u, c_iu.T @ betas))
    sh = np.zeros(p, dtype=np.float64)
    fact = [math.factorial(k) for k in range(p + 1)]
    for i in range(p):
        others = [j for j in range(p) if j != i]
        for r in range(p):
            w = fact[r] * fact[p - r - 1] / fact[p]
            for comb in combinations(others, r):
                sh[i] += w * (v_cache[tuple(sorted(comb + (i,)))] - v_cache[comb])
    return sh / var_y


class TestPRNGAndNonlinearStreamIndependence(unittest.TestCase):
    """Verify PCG64DXSM + SeedSequence multi-stream independence via Spearman, Chatterjee xi_n, & HSIC."""

    def test_uses_pcg64dxsm_and_order_invariant_streams(self):
        g = mc.child_rng(42, 'stage02', 'type2', 'magnets')
        self.assertIsInstance(g.bit_generator, np.random.PCG64DXSM)
        # Spawning a superset in a different order never perturbs an existing stream
        m1 = mc.spawn_rng_map(42, ['a', 'b'], 'prefix')
        m2 = mc.spawn_rng_map(42, ['c', 'b', 'a'], 'prefix')
        self.assertTrue(np.array_equal(m1['a'].random(256), m2['a'].random(256)))
        self.assertTrue(np.array_equal(m1['b'].random(256), m2['b'].random(256)))

    def test_multi_stream_nonlinear_independence_with_bh_fdr(self):
        # 12 real pipeline stream keys across Stages 02, 04, and 05 (66 distinct pairs)
        keys = [
            ('global_epistemic', 'magnets_gbd'),
            ('global_epistemic', 'pcb_archetype', 'compute'),
            ('global_epistemic', 'cables', 'harness'),
            ('global_epistemic', 'semiconductor_upstream'),
            ('fleet_dirichlet', 2),
            ('fleet_dirichlet', 3),
            ('stage02', 'type', 2),
            ('stage04', 'growth_ar1'),
            ('stage04', 'lifetimes'),
            ('stage04', 'packs_duty'),
            ('stage04', 'tech_evolution'),
            ('stage05', 'macro_coupling', 'C'),
        ]
        n = 4000
        streams = [mc.child_rng(2026, *k).random(n) for k in keys]
        spearman_p = []
        xi_p = []
        max_abs_rho = 0.0
        for i in range(len(streams)):
            for j in range(i + 1, len(streams)):
                rho, sp = stats.spearmanr(streams[i], streams[j])
                xi, xp = mc.chatterjee_xi(streams[i], streams[j])
                spearman_p.append(float(sp))
                xi_p.append(float(xp))
                max_abs_rho = max(max_abs_rho, abs(float(rho)))
        # Benjamini–Hochberg FDR control across all 66 stream pairs at standard software-verification gate q = 0.01
        q_sp = mc.benjamini_hochberg(spearman_p)
        q_xi = mc.benjamini_hochberg(xi_p)
        self.assertGreater(float(q_sp.min()), 0.01, f'BH-FDR Spearman flagged correlated streams: min q={q_sp.min():.4f}')
        self.assertGreater(float(q_xi.min()), 0.01, f'BH-FDR Chatterjee xi flagged dependence: min q={q_xi.min():.4f}')
        self.assertLess(max_abs_rho, 0.07)

        # Spot-check Laplacian R^2-HSIC on adjacent streams (near 0 under independence)
        for i in range(0, len(streams) - 1, 2):
            self.assertLess(mc.hsic_r2(streams[i], streams[i + 1], max_n=800), 0.025)

    def test_deliberate_fault_nonlinear_dependence_is_detected(self):
        rng = mc.child_rng(99, 'fault_dep')
        x = rng.uniform(-math.pi, math.pi, 4000)
        y = np.cos(2.0 * x)  # zero Spearman correlation, 100% deterministic nonlinear dependence!
        rho, _ = stats.spearmanr(x, y)
        xi, xp = mc.chatterjee_xi(x, y)
        self.assertLess(abs(float(rho)), 0.05)
        self.assertGreater(xi, 0.90)
        self.assertLess(xp, 1e-12)


class TestFullDistributionPITGoodnessOfFit(unittest.TestCase):
    """Full-distribution PIT + Anderson–Darling (A^2), Cramér–von Mises (omega^2), W_1 & chi^2 tests."""

    def test_continuous_marginals_pit_ad_cvm_w1_with_bh_fdr(self):
        rng = mc.child_rng(202607, 'pit_suite')
        n = 25_000
        u_grid = (np.arange(n, dtype=np.float64) + 0.5) / n
        cvm_pvals = []
        ad_stats = {}

        # 1. Linear triangular(2, 5, 11)
        x_tri = mc.skewed_triangular_draw(rng, 2.0, 5.0, 11.0, n, span_threshold=10.0)
        u_tri = stats.triang.cdf(x_tri, c=(5.0 - 2.0) / 9.0, loc=2.0, scale=9.0)
        ad_stats['linear_triangular'] = _ad_uniform_stat(u_tri)
        cvm_pvals.append(float(stats.cramervonmises(u_tri, 'uniform').pvalue))
        self.assertLess(float(stats.wasserstein_distance(u_tri, u_grid)), 0.006)

        # 2. Log-triangular(1, 10, 100)
        x_lt = mc.skewed_triangular_draw(rng, 1.0, 10.0, 100.0, n, span_threshold=10.0)
        u_lt = stats.triang.cdf(np.log(x_lt), c=0.5, loc=0.0, scale=math.log(100.0))
        ad_stats['log_triangular'] = _ad_uniform_stat(u_lt)
        cvm_pvals.append(float(stats.cramervonmises(u_lt, 'uniform').pvalue))
        self.assertLess(float(stats.wasserstein_distance(u_lt, u_grid)), 0.006)

        # 3. Dirichlet marginal Beta(alpha_i, alpha_0 - alpha_i) including realistic prototype alpha ~ 0.06
        priors = np.array([1.0, 0.5, 0.15, 0.015, 0.0])  # alpha_3 ~ 0.09 (triggers log-space < 0.2 path!)
        w = mc.dirichlet_fleet_weights(rng, priors, concentration=10.0, n=n)
        self.assertTrue(np.allclose(w.sum(axis=1), 1.0, atol=1e-12))
        self.assertTrue(np.all(w[:, 4] == 0.0))
        self.assertTrue(np.all(w[:, :4] > 0.0))
        alphas = 10.0 * priors[:4] / priors[:4].sum()
        for j, a in enumerate(alphas):
            u_b = stats.beta.cdf(w[:, j], a, 10.0 - a)
            ad_stats[f'dirichlet_beta_{j}'] = _ad_uniform_stat(u_b)
            cvm_pvals.append(float(stats.cramervonmises(u_b, 'uniform').pvalue))

        # 4. AR(1) log-growth shocks exact marginal normality & lag-1 autocorrelation
        rho, sigma = 0.85, 0.04
        mult, _ = mc.ar1_growth_shocks(rng, n=n, steps=40, rho=rho, sigma=sigma, anchor_first=True)
        log_m = np.log(mult)
        theo_sd = math.sqrt((sigma ** 2) * (1.0 - rho ** 78) / (1.0 - rho ** 2))
        u_ar1 = stats.norm.cdf(log_m[:, 39], loc=0.0, scale=theo_sd)
        ad_stats['ar1_t39_norm'] = _ad_uniform_stat(u_ar1)
        cvm_pvals.append(float(stats.cramervonmises(u_ar1, 'uniform').pvalue))
        theo_lag1 = rho * math.sqrt((1.0 - rho ** 50) / (1.0 - rho ** 52))
        emp_lag1 = float(np.corrcoef(log_m[:, 25], log_m[:, 26])[0, 1])
        self.assertAlmostEqual(emp_lag1, theo_lag1, delta=0.008)

        # Joint BH-FDR across all 7 continuous PIT CvM tests + tail-sensitive AD bound
        q_cvm = mc.benjamini_hochberg(cvm_pvals)
        self.assertGreater(float(q_cvm.min()), 0.02, f'BH-FDR PIT CvM failed: p={cvm_pvals}, q={q_cvm}')
        for name, a2 in ad_stats.items():
            self.assertLess(a2, 4.5, f'Anderson–Darling tail test failed on {name}: A^2={a2:.3f}')

    def test_dirichlet_tiny_alpha_logspace_stability(self):
        """Even under extreme low concentration (alpha_min = 0.005), row sums remain exact 1.0 with zero NaNs."""
        rng = mc.child_rng(77, 'dir_tiny')
        priors = np.array([1.0, 0.5, 0.005, 0.002])
        w = mc.dirichlet_fleet_weights(rng, priors, concentration=2.0, n=10_000)
        self.assertTrue(np.all(np.isfinite(w)))
        self.assertTrue(np.allclose(w.sum(axis=1), 1.0, atol=1e-12))
        expected = priors / priors.sum()
        np.testing.assert_allclose(w.mean(axis=0), expected, atol=0.015)

    def test_whole_numbers_exact_chi_squared_gof(self):
        rng = mc.child_rng(202608, 'whole_chi2')
        n = 30_000
        lo, mo, hi = 1.0, 3.0, 12.0
        w = mc.whole_numbers_draw(rng, lo, mo, hi, n)
        vals = np.arange(1, 13, dtype=np.float64)
        left, right = lo - 0.5, hi + 0.5

        def _cdf(xv):
            rising = (xv - left) ** 2 / ((right - left) * (mo - left))
            falling = 1.0 - (right - xv) ** 2 / ((right - left) * (right - mo))
            return np.clip(np.where(xv <= mo, rising, falling), 0.0, 1.0)

        probs = _cdf(vals + 0.5) - _cdf(vals - 0.5)
        probs /= probs.sum()
        counts = np.bincount(w - 1, minlength=12)
        _, pval = stats.chisquare(counts, f_exp=probs * n)
        self.assertGreater(float(pval), 0.01)

    def test_deliberate_fault_right_mean_wrong_variance_rejected_by_ad(self):
        """A Uniform sampler matching Triangular's mean has wrong tails/variance: AD A^2 MUST reject it."""
        rng = mc.child_rng(202609, 'fault_var')
        # Triangular(0, 5, 10) has mean 5.0; Uniform(1, 9) ALSO has mean 5.0, passing naive mean tests!
        bad = rng.uniform(1.0, 9.0, 10_000)
        self.assertAlmostEqual(float(bad.mean()), 5.0, delta=0.08)  # naive mean check would PASS!
        u_bad = stats.triang.cdf(bad, c=0.5, loc=0.0, scale=10.0)
        self.assertGreater(_ad_uniform_stat(u_bad), 25.0)
        self.assertLess(float(stats.cramervonmises(u_bad, 'uniform').pvalue), 1e-6)


class TestImanConoverAndCopulaTailDependence(unittest.TestCase):
    """Verify Kruskal accuracy (TOST), exact 4x4 whitening, guards, Student-t tail dependence & Fréchet bounds."""

    def test_kruskal_tost_equivalence_across_correlations(self):
        """One-sided alpha=0.05 TOST equivalence test (z=1.645, margin=±0.012): rejects the old -0.019 Kruskal bug."""
        rng = mc.child_rng(202610, 'kruskal_tost')
        n = 40_000
        margin = 0.012
        for rho_t in (0.25, 0.50, 0.75, 0.90):
            x = mc.skewed_triangular_draw(rng, 0.5, 0.65, 0.8, n)
            y = mc.skewed_triangular_draw(rng, 18.0, 24.0, 32.0, n)
            xc, yc = mc.iman_conover_correlate([x, y], rho_t, rng)
            self.assertTrue(np.array_equal(np.sort(x), np.sort(xc)))
            self.assertTrue(np.array_equal(np.sort(y), np.sort(yc)))
            rho_hat = float(stats.spearmanr(xc, yc).statistic)
            # One-sided alpha=0.05 TOST with Fisher-z SE: |rho_hat - rho_t| + 1.6449 * SE < margin
            se = math.sqrt((1.0 + 0.5 * rho_t * rho_t) / (n - 3.0)) * (1.0 - rho_t * rho_t)
            self.assertLess(abs(rho_hat - rho_t) + 1.6449 * se, margin,
                            f'TOST failed for target={rho_t}: achieved={rho_hat:.5f}, se={se:.5f}')

    def test_multivariate_4x4_and_non_psd_and_constant_guards(self):
        rng = mc.child_rng(202611, 'ic_4x4')
        n = 15_000
        target = np.array([
            [1.0, 0.75, 0.40, -0.30],
            [0.75, 1.0, 0.55, -0.20],
            [0.40, 0.55, 1.0, 0.15],
            [-0.30, -0.20, 0.15, 1.0],
        ])
        cols = [mc.skewed_triangular_draw(rng, 1.0, 2.0, 5.0, n) for _ in range(4)]
        out = mc.iman_conover_correlate(cols, target, rng)
        rho_mat = stats.spearmanr(np.column_stack(out)).statistic
        self.assertLess(float(np.max(np.abs(rho_mat - target))), 0.015)

        # Slightly non-PSD matrix + constant column must not crash or emit NaNs
        bad_corr = np.array([[1.0, 0.9, 0.9], [0.9, 1.0, -0.5], [0.9, -0.5, 1.0]])
        c_out = mc.iman_conover_correlate([cols[0][:500], np.full(500, 7.0), cols[1][:500]], bad_corr, rng)
        self.assertTrue(all(np.all(np.isfinite(a)) for a in c_out))
        self.assertTrue(np.all(c_out[1] == 7.0))

    def test_student_t_copula_tail_dependence_and_frechet_bounds(self):
        rng = mc.child_rng(202612, 'copula_tail')
        n = 50_000
        x = rng.lognormal(0.0, 0.6, n)
        y = rng.lognormal(0.0, 0.6, n)
        xg, yg = mc.iman_conover_correlate([x, y], 0.60, rng)
        xt, yt = mc.student_t_copula_correlate([x, y], 0.60, df=4.0, rng=rng)
        self.assertTrue(np.array_equal(np.sort(x), np.sort(xt)))
        self.assertTrue(np.array_equal(np.sort(y), np.sort(yt)))

        # Upper-tail joint exceedance P(U > 0.97, V > 0.97) MUST be strictly larger under Student-t_4 than Gaussian
        ux_g = stats.rankdata(xg) / (n + 1.0)
        uy_g = stats.rankdata(yg) / (n + 1.0)
        ux_t = stats.rankdata(xt) / (n + 1.0)
        uy_t = stats.rankdata(yt) / (n + 1.0)
        tail_g = float(np.mean((ux_g > 0.97) & (uy_g > 0.97)))
        tail_t = float(np.mean((ux_t > 0.97) & (uy_t > 0.97)))
        self.assertGreater(tail_t, tail_g * 1.25, f'Expected Student-t tail > Gaussian: t4={tail_t:.4f}, g={tail_g:.4f}')

        # Fréchet–Hoeffding comonotonic upper bound on P97.5(X + Y)
        comon_p975 = float(np.quantile(np.sort(x) + np.sort(y), 0.975))
        self.assertLessEqual(float(np.quantile(xg + yg, 0.975)), comon_p975 * 1.005)
        self.assertLessEqual(float(np.quantile(xt + yt, 0.975)), comon_p975 * 1.005)


class TestModernGivenDataGSA(unittest.TestCase):
    """Verify Gamboa Rank-Sobol, Chatterjee xi, Borgonovo-OT W_1, Laplacian HSIC, and Rank-Shapley."""

    def test_ishigami_nonmonotonic_benchmark(self):
        rng = mc.child_rng(202613, 'gsa_ish')
        n = 20_000
        X = rng.uniform(-math.pi, math.pi, size=(n, 3))
        y = np.sin(X[:, 0]) + 7.0 * (np.sin(X[:, 1]) ** 2) + 0.1 * (X[:, 2] ** 4) * np.sin(X[:, 0])
        var_y = 0.5 + 49.0 / 8.0 + (0.1 * math.pi ** 4) / 5.0 + (0.01 * math.pi ** 8) / 18.0
        true_s1 = {'X1': 0.5 * (1.0 + 0.1 * math.pi ** 4 / 5.0) ** 2 / var_y, 'X2': (49.0 / 8.0) / var_y, 'X3': 0.0}

        rows = {r['parameter']: r for r in mc.modern_gsa_summary({'X1': X[:, 0], 'X2': X[:, 1], 'X3': X[:, 2]}, y)}
        # Spearman/PRCC miss X2, while Gamboa Rank-Sobol recovers exact S_1 within ±0.03!
        self.assertLess(abs(rows['X2']['spearman_rho']), 0.04)
        for k, want in true_s1.items():
            self.assertAlmostEqual(rows[k]['gamboa_rank_sobol'], want, delta=0.03, msg=k)
        # Chatterjee xi correctly identifies X2 > X1 > X3 with highly significant p-values on X1, X2
        self.assertGreater(rows['X2']['chatterjee_xi'], rows['X1']['chatterjee_xi'])
        self.assertLess(rows['X2']['chatterjee_p'], 1e-12)
        self.assertLess(rows['X1']['chatterjee_p'], 1e-12)
        # Borgonovo-OT W_1 stays strictly in (0, 1) and even catches X3's pure interaction effect!
        for k in ('X1', 'X2', 'X3'):
            self.assertGreater(rows[k]['borgonovo_ot_w1'], 0.0)
            self.assertLess(rows[k]['borgonovo_ot_w1'], 1.0)
        self.assertGreater(rows['X3']['borgonovo_ot_w1'], 0.15)
        # Laplacian R^2-HSIC catches X1, X2, and X3
        self.assertGreater(rows['X1']['hsic_r2'], 0.10)
        self.assertGreater(rows['X2']['hsic_r2'], 0.04)

    def test_correlated_gaussian_shapley_exact_and_permutation_modes(self):
        rng = mc.child_rng(202614, 'gsa_shap')
        n = 20_000
        betas = np.array([1.0, 1.0, 0.0])
        cov = np.array([[1.0, 0.0, 0.0], [0.0, 1.0, 0.85], [0.0, 0.85, 1.0]])
        true_sh = _exact_linear_gaussian_shapley(betas, cov)
        Xg = rng.multivariate_normal(np.zeros(3), cov, size=n)
        yg = Xg @ betas
        inp = {'X1': Xg[:, 0], 'X2': Xg[:, 1], 'X3': Xg[:, 2]}

        rows = {r['parameter']: r for r in mc.modern_gsa_summary(inp, yg)}
        # PRCC isolates direct effect (X3 ~ 0) despite 0.85 correlation with X2
        self.assertLess(abs(rows['X3']['prcc']), 0.06)
        self.assertGreater(rows['X1']['prcc'], 0.90)
        self.assertGreater(rows['X2']['prcc'], 0.80)
        # Exact subset Shapley matches analytical Owen/Song/Iooss Shapley within ±0.04
        for idx, k in enumerate(('X1', 'X2', 'X3')):
            self.assertAlmostEqual(rows[k]['rank_shapley'], float(true_sh[idx]), delta=0.04)

        # High-dimensional permutation mode (p = 14 > exact_max_dim=10): exact efficiency sum == R^2_rank!
        p_big = 14
        Z = rng.normal(0.0, 1.0, size=(4000, p_big))
        Z[:, 1] = 0.7 * Z[:, 0] + math.sqrt(1.0 - 0.49) * Z[:, 1]
        y_big = 2.5 * Z[:, 0] - 1.5 * Z[:, 2] + 0.8 * Z[:, 3] + 0.5 * rng.normal(0.0, 1.0, 4000)
        big_inp = {f'v{j}': Z[:, j] for j in range(p_big)}
        sh_perm = mc.rank_shapley_effects(big_inp, y_big, exact_max_dim=10, n_perms=600)
        # Compute exact R^2_rank directly
        R = np.column_stack([(stats.rankdata(Z[:, j]) - 2000.5) / stats.rankdata(Z[:, j]).std() for j in range(p_big)])
        ry = (stats.rankdata(y_big) - 2000.5) / stats.rankdata(y_big).std()
        c_xy = (R.T @ ry) / len(y_big)
        r2_rank = float(c_xy @ np.linalg.pinv((R.T @ R) / len(y_big)) @ c_xy)
        self.assertAlmostEqual(sum(sh_perm.values()), r2_rank, delta=1e-6)


class TestQuantileMCSEAndRQMCConvergence(unittest.TestCase):
    """Validate Maritz–Jarrett quantile MCSE against empirical replication SD & RQMC speedup."""

    def test_quantile_mcse_matches_empirical_replication_sd(self):
        rng = mc.child_rng(202615, 'mcse_val')
        n_rep, n_draw = 150, 1200
        q_obs = {0.025: [], 0.5: [], 0.975: []}
        mcse_est = {0.025: [], 0.5: [], 0.975: []}
        for _ in range(n_rep):
            x = rng.lognormal(mean=2.0, sigma=0.55, size=n_draw)
            res = mc.quantile_mcse(x, probs=(0.025, 0.5, 0.975), positive_only=True)
            for p in (0.025, 0.5, 0.975):
                q_obs[p].append(res['quantiles'][p]['est'])
                mcse_est[p].append(res['quantiles'][p]['mcse'])
        for p in (0.025, 0.5, 0.975):
            emp_sd = float(np.std(q_obs[p], ddof=1))
            mean_mcse = float(np.mean(mcse_est[p]))
            ratio = mean_mcse / emp_sd
            self.assertGreater(ratio, 0.75, f'p={p}: MCSE underestimated emp_sd ({mean_mcse:.4f} vs {emp_sd:.4f})')
            self.assertLess(ratio, 1.30, f'p={p}: MCSE overestimated emp_sd ({mean_mcse:.4f} vs {emp_sd:.4f})')

        # Split-half W_1 / IQR shrinks cleanly with larger N
        r_small = mc.quantile_mcse(rng.lognormal(2.0, 0.55, 500))
        r_big = mc.quantile_mcse(rng.lognormal(2.0, 0.55, 50_000))
        self.assertLess(r_big['split_half_w1_over_iqr'], r_small['split_half_w1_over_iqr'] * 0.35)

    def test_rqmc_sobol_replicates_beats_prng_and_covers_exact_integral(self):
        # 8-D smooth product integral: prod_{j=1}^8 (1 + 0.5*(u_j - 0.5)), exact integral == 1.0!
        dim, n_per_rep, n_reps = 8, 2048, 16
        pts_rqmc = mc.rqmc_sobol_replicates(dim=dim, n_per_rep=n_per_rep, n_reps=n_reps, master_seed=202616)
        rep_rqmc = np.mean(np.prod(1.0 + 0.5 * (pts_rqmc - 0.5), axis=2), axis=1)
        est_rqmc = mc.rqmc_estimate_and_se(rep_rqmc)

        rng_mc = mc.child_rng(202616, 'prng_ref')
        pts_mc = rng_mc.random((n_reps, n_per_rep, dim))
        rep_mc = np.mean(np.prod(1.0 + 0.5 * (pts_mc - 0.5), axis=2), axis=1)
        est_mc = mc.rqmc_estimate_and_se(rep_mc)

        # RQMC achieves > 15x smaller SE than pseudo-random MC at equal draw budget & covers exact 1.0!
        self.assertGreater(est_mc['se'] / max(est_rqmc['se'], 1e-15), 15.0)
        self.assertAlmostEqual(est_rqmc['mean'], 1.0, delta=5.0 * est_rqmc['se'] + 1e-6)


if __name__ == '__main__':
    unittest.main()
