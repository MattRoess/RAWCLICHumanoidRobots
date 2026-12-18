"""
tests/test_mc_engine.py
=======================

Unit and statistical verification tests for `src/mc_engine.py` (Phase 3 overhaul: R1, R2, R3, R6, R7).
"""

import math
import os
import sys
import unittest

import numpy as np
from scipy.stats import spearmanr

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, ROOT)

from src import mc_engine as mc  # noqa: E402


class TestSeedHierarchy(unittest.TestCase):

    def test_determinism_and_independence(self):
        a1 = mc.child_rng(42, 'stage02', 'type1', 'magnets').random(1000)
        a2 = mc.child_rng(42, 'stage02', 'type1', 'magnets').random(1000)
        b1 = mc.child_rng(42, 'stage02', 'type2', 'magnets').random(1000)
        self.assertTrue(np.array_equal(a1, a2))
        self.assertFalse(np.array_equal(a1, b1))
        self.assertLess(abs(float(np.corrcoef(a1, b1)[0, 1])), 0.1)

    def test_spawn_rng_map_unique_streams(self):
        m = mc.spawn_rng_map(7, ['N', 'H', 'SH', 'UH'], 'magnets')
        draws = {k: rng.random(500) for k, rng in m.items()}
        self.assertFalse(np.array_equal(draws['H'], draws['SH']))


class TestMarginals(unittest.TestCase):

    def test_linear_and_log_triangular(self):
        rng = mc.child_rng(1, 'marginals')
        # Narrow span (< 10x): linear triangular
        lin = mc.skewed_triangular_draw(rng, 1.0, 2.0, 4.0, 20000)
        self.assertAlmostEqual(float(lin.mean()), (1.0 + 2.0 + 4.0) / 3.0, delta=0.03)
        self.assertGreaterEqual(float(lin.min()), 1.0)
        self.assertLessEqual(float(lin.max()), 4.0)

        # Wide span (>= 10x): log-triangular (much lower mean than linear (1 + 10 + 100)/3 = 37)
        logt = mc.skewed_triangular_draw(rng, 1.0, 10.0, 100.0, 30000, span_threshold=10.0)
        self.assertGreaterEqual(float(logt.min()), 1.0)
        self.assertLessEqual(float(logt.max()), 100.0)
        # Symmetric in log space -> median == 10.0
        self.assertAlmostEqual(float(np.median(logt)), 10.0, delta=0.4)
        self.assertLess(float(logt.mean()), 22.0)

        # Degenerate constant
        c = mc.skewed_triangular_draw(rng, 5.0, 5.0, 5.0, 100)
        self.assertTrue(np.all(c == 5.0))

    def test_whole_numbers_draw(self):
        rng = mc.child_rng(2, 'whole')
        w = mc.whole_numbers_draw(rng, 1, 3, 12, 40000)
        self.assertEqual(int(w.min()), 1)
        self.assertEqual(int(w.max()), 12)
        self.assertAlmostEqual(float(w.mean()), (1 + 3 + 12) / 3.0, delta=0.06)


class TestImanConover(unittest.TestCase):

    def test_rank_correlation_preserves_exact_marginals(self):
        rng = mc.child_rng(3, 'ic')
        n = 10000
        x = rng.triangular(0.5, 0.65, 0.8, n)
        y = rng.triangular(18.0, 24.0, 32.0, n)
        x_c, y_c = mc.iman_conover_correlate([x, y], 0.75, rng)
        # Exact multiset preservation
        self.assertTrue(np.array_equal(np.sort(x), np.sort(x_c)))
        self.assertTrue(np.array_equal(np.sort(y), np.sort(y_c)))
        rho, _ = spearmanr(x_c, y_c)
        self.assertAlmostEqual(float(rho), 0.75, delta=0.025)

    def test_handles_constant_column(self):
        rng = mc.child_rng(4, 'ic_const')
        x = np.full(500, 3.0)
        y = rng.random(500)
        x_c, y_c = mc.iman_conover_correlate([x, y], 0.75, rng)
        self.assertTrue(np.all(x_c == 3.0))
        self.assertTrue(np.array_equal(np.sort(y), np.sort(y_c)))


class TestDirichletFleetWeights(unittest.TestCase):

    def test_simplex_zeros_and_mean(self):
        rng = mc.child_rng(5, 'dirichlet')
        priors = np.array([1.0, 1.0, 0.5, 0.15, 0.0, 0.0])
        w = mc.dirichlet_fleet_weights(rng, priors, concentration=10.0, n=15000)
        self.assertEqual(w.shape, (15000, 6))
        self.assertTrue(np.allclose(w.sum(axis=1), 1.0, atol=1e-12))
        self.assertTrue(np.all(w[:, 4:] == 0.0))
        self.assertTrue(np.all(w[:, :4] > 0.0))
        expected = priors / priors.sum()
        np.testing.assert_allclose(w.mean(axis=0), expected, atol=0.01)


class TestPositiveFrameBudget(unittest.TestCase):

    def test_repairs_only_exceeding_draws_and_conserves_mass(self):
        m = np.array([50.0, 50.0, 50.0])
        comps = {'joints': np.array([20.0, 40.0, 48.0]), 'battery': np.array([10.0, 15.0, 12.0])}
        scaled, frame, factor = mc.enforce_positive_frame_budget(m, comps, min_frame_fraction=0.05)
        # Draw 0 untouched (30 <= 47.5); draws 1 & 2 scaled to 47.5 so frame == 2.5
        self.assertEqual(float(factor[0]), 1.0)
        self.assertLess(float(factor[1]), 1.0)
        self.assertLess(float(factor[2]), 1.0)
        self.assertTrue(np.all(frame >= 0.05 * m - 1e-12))
        tot = scaled['joints'] + scaled['battery'] + frame
        np.testing.assert_allclose(tot, m, atol=1e-12)


class TestWeibullAndDynamics(unittest.TestCase):

    def test_weibull_median_and_coupled_survival(self):
        lam = mc.weibull_scale_from_median(7.0, 3.5)
        s_med = mc.weibull_survival(7.0, lam, 3.5)
        self.assertAlmostEqual(float(s_med), 0.5, places=10)
        self.assertEqual(float(mc.weibull_survival(0.0, lam, 3.5)), 1.0)
        s_eff = mc.coupled_survival(np.array([0.8, 0.5]), np.array([0.9, 0.6]))
        np.testing.assert_allclose(s_eff, [0.72, 0.30])

    def test_ar1_growth_shocks_median_centered(self):
        rng = mc.child_rng(6, 'ar1')
        mult, shock = mc.ar1_growth_shocks(rng, n=10000, steps=64, rho=0.85, sigma=0.04)
        self.assertEqual(mult.shape, (10000, 64))
        self.assertTrue(np.all(mult[:, 0] == 1.0))
        np.testing.assert_allclose(np.median(mult, axis=0), 1.0, atol=1e-12)
        self.assertGreater(float(np.std(shock)), 0.05)

    def test_symmetric_logistic_normal_simplex(self):
        rng = mc.child_rng(7, 'simplex')
        T = 16
        m0 = np.array([0.10, 0.15, 0.38, 0.25, 0.07, 0.05])
        m1 = np.array([0.05, 0.12, 0.45, 0.28, 0.06, 0.04])
        modes = np.linspace(m0, m1, T)
        spreads = np.linspace(0.10, 0.30, T)
        s = mc.symmetric_logistic_normal_simplex(rng, modes, spreads, n=12000, rho_time=0.995)
        self.assertEqual(s.shape, (12000, T, 6))
        self.assertTrue(np.all(s > 0.0))
        np.testing.assert_allclose(s.sum(axis=2), 1.0, atol=1e-12)
        # Check relative 95% half-width around +-10% at t=0 and +-30% at t=-1 for ALL 6 types symmetrically
        for t, want in ((0, 0.10), (T - 1, 0.30)):
            p025 = np.percentile(s[:, t, :], 2.5, axis=0)
            p975 = np.percentile(s[:, t, :], 97.5, axis=0)
            rel_hw = 0.5 * (p975 - p025) / modes[t]
            for k in range(6):
                self.assertAlmostEqual(float(rel_hw[k]), want, delta=0.045, msg=(t, k, rel_hw))
        # Adjacent-quarter temporal correlation >= 0.99
        for k in range(6):
            r = float(np.corrcoef(s[:, 5, k], s[:, 6, k])[0, 1])
            self.assertGreater(r, 0.99, msg=k)


class TestSensitivity(unittest.TestCase):

    def test_spearman_and_prcc_ranking(self):
        rng = mc.child_rng(8, 'sens')
        n = 5000
        x1 = rng.normal(0, 1, n)
        x2 = rng.normal(0, 1, n)
        x3 = rng.normal(0, 1, n)
        y = 5.0 * x1 - 2.0 * x2 + 0.1 * x3
        rows = mc.spearman_prcc_sensitivity({'big_pos': x1, 'med_neg': x2, 'noise': x3}, y)
        self.assertEqual([r['parameter'] for r in rows], ['big_pos', 'med_neg', 'noise'])
        self.assertGreater(rows[0]['prcc'], 0.95)
        self.assertLess(rows[1]['prcc'], -0.90)
        self.assertLess(abs(rows[2]['spearman_rho']), 0.1)

    def test_chatterjee_xi_zero_inflated_and_split_half_gmd(self):
        rng = mc.child_rng(20261217, 'xi_ties_hr')
        n = 4000
        x_sorted = np.repeat(np.array([0.0, 1.0]), n // 2)
        y_zero_inf = np.where(rng.random(n) < 0.08, rng.exponential(5.0, size=n), 0.0)
        xi, p_val = mc.chatterjee_xi(x_sorted, y_zero_inf)
        self.assertGreaterEqual(xi, -1.0)
        self.assertLessEqual(xi, 1.0)
        self.assertLess(abs(xi), 0.06)
        self.assertGreater(p_val, 0.01)
        s1 = mc.gamboa_rank_sobol(x_sorted, y_zero_inf)
        self.assertLess(abs(s1), 0.05)
        summary = mc.quantile_mcse(y_zero_inf, positive_only=False)
        self.assertIn('split_half_w1_over_gmd', summary)
        self.assertTrue(np.isfinite(summary['split_half_w1_over_gmd']))
        self.assertLess(summary['split_half_w1_over_gmd'], 0.15)


if __name__ == '__main__':
    unittest.main()
