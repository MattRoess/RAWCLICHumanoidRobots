"""
Tests of 04_stock_and_flow.py (Phase 4 overhaul: Option 1 dating, hierarchical R1 fleet inputs, R5 active-swap
packs & vintage lightweighting, R6 smooth Weibull + coupled retirement + NMC/LFP mixture + E46.1 EoL collection +
resource_limits.csv, R7 AR(1) growth + symmetric logistic-normal simplex + sensitivity_summary.csv, R8 local refs
with pinned USGS 2025 year, R9 printed A4 landscape KDE figures with 0 FigureTests v0.8.0 faults).

**Copyright notice:** Copyright © 2026 Empa, Matthias Roesslein
**Licence:** CC BY 4.0, Creative Commons Attribution 4.0 International; the full text is in `LICENSE`
at the root of the repository.
"""

import csv
import dataclasses
import importlib.util
import os
import sys
import tempfile
import unittest
from contextlib import redirect_stdout
from io import StringIO
from pathlib import Path

import figure_tests as ft
import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
sys.path.insert(0, ROOT)
sys.path.insert(0, HERE)

_spec = importlib.util.spec_from_file_location('stock_and_flow', os.path.join(ROOT, '04_stock_and_flow.py'))
stock_and_flow = importlib.util.module_from_spec(_spec)
sys.modules['stock_and_flow'] = stock_and_flow
_spec.loader.exec_module(stock_and_flow)

from src.params_schema import ParameterError, Params, absolute, validate  # noqa: E402

S = stock_and_flow
ARTICLE = {
    2024: 8.62e6, 2025: 10e6, 2026: 11.6e6, 2027: 13.3e6, 2028: 15.3e6, 2029: 18.2e6, 2030: 23e6,
    2031: 35.7e6, 2032: 72e6, 2033: 170e6, 2034: 423e6, 2035: 1.0e9, 2036: 2.26e9, 2037: 5.28e9,
    2038: 12.5e9, 2039: 29.7e9, 2040: 70e9,
}


def changed(**settings) -> Params:
    params = Params()
    params.stock_and_flow = dataclasses.replace(params.stock_and_flow, **settings)
    return params


class TestTheSettings(unittest.TestCase):
    """Overhauled StockFlowParams hold Option 1 Plan A + R5–R8 values and reject invalid configurations."""

    def test_the_agreed_table(self):
        flow = Params().stock_and_flow
        self.assertEqual(dict(flow.robots), ARTICLE)
        self.assertEqual(flow.robot_lifetime_years, (5.0, 7.0, 10.0))
        self.assertEqual(flow.joint_life_hours, (6000.0, 12000.0, 22000.0))
        self.assertEqual(flow.battery_cycles_to_80, (400.0, 800.0, 1500.0))
        self.assertEqual(flow.lfp_cycles_to_80, (1500.0, 3000.0, 5000.0))
        self.assertEqual(flow.battery_replaced_below, (0.75, 0.80, 0.85))
        self.assertEqual(flow.charge_time_hours, (0.15, 0.75, 2.0))
        self.assertEqual(flow.pack_buffer_factor, (1.05, 1.15, 1.30))
        self.assertEqual(flow.battery_wh_per_kg_2040, (320.0, 420.0, 550.0))
        self.assertEqual(flow.lightweighting_realization, (0.25, 0.50, 0.80))
        self.assertEqual(flow.weibull_shape, (2.5, 3.5, 5.0))
        self.assertEqual(flow.eol_collection_b2b, (0.20, 0.70, 0.95))
        self.assertEqual(flow.eol_collection_dispersed, (0.12, 0.39, 0.65))
        self.assertEqual(flow.growth_ar1_rho, 0.85)
        self.assertEqual(flow.growth_ar1_sigma, 0.04)
        self.assertEqual(flow.macro_dc_robot_rho, (0.30, 0.60, 0.85))
        self.assertEqual(flow.usgs_reference_year, 2025)

    def test_what_cannot_be_counted_is_refused(self):
        for settings in (
            {'robots': ((2025, 10e6), (2027, 13.3e6))},
            {'robots': ((2025, 10e6), (2026, 0.0))},
            {'robot_lifetime_years': (7.0, 5.0, 10.0)},
            {'joint_life_hours': (0.0, 12000.0, 22000.0)},
            {'battery_cycles_to_80': (800.0, 800.0, 800.0)},
            {'lfp_cycles_to_80': (3000.0, 2000.0, 5000.0)},
            {'battery_replaced_below': (0.75, 0.80, 1.0)},
            {'weibull_shape': (3.5, 3.5, 3.5)},
            {'eol_collection_b2b': (0.20, 0.70, 1.0)},
            {'lightweighting_realization': (0.25, 0.50, 1.0)},
            {'growth_ar1_rho': 1.0},
            {'growth_ar1_sigma': -0.01},
            {'usgs_reference_year': 1990},
        ):
            with self.assertRaises(ParameterError, msg=settings):
                validate(changed(**settings))


class TestTheLifetimes(unittest.TestCase):
    """Smooth Weibull survival, coupled parent-robot retirement, and exact NMC/LFP chemistry mixture (R6)."""

    def test_weibull_median_and_smoothness(self):
        life = (5.0, 7.0, 10.0)
        med = S.triangle_median(life)
        self.assertAlmostEqual(float(S.survival(0.0, life, shape=3.5)), 1.0)
        self.assertAlmostEqual(float(S.survival(med, life, shape=3.5)), 0.5, places=12)
        # Smooth tail: still positive slightly past 10 yr (no artificial triangular cliff), zero at extreme age
        self.assertGreater(float(S.survival(10.0, life, shape=3.5)), 0.05)
        self.assertEqual(float(S.survival(50.0, life, shape=3.5)), 0.0)

    def test_coupled_parent_robot_retirement(self):
        age = np.array([0.5, 2.0, 5.0, 8.0])
        r_surv = S.robot_survival(age, np.array([1.0, 0.7]), (5.0, 7.0, 10.0), shape=np.array([3.5, 3.5]))
        j_raw = S.joint_survival(age, np.array([12.0, 12.0]), (6000.0, 12000.0, 22000.0),
                                 factor=np.array([1.0, 1.0]), shape=np.array([3.5, 3.5]))
        j_eff = S.joint_survival(age, np.array([12.0, 12.0]), (6000.0, 12000.0, 22000.0),
                                 factor=np.array([1.0, 1.0]), shape=np.array([3.5, 3.5]), parent_survival=r_surv)
        np.testing.assert_allclose(j_eff, j_raw * r_surv, rtol=1e-12)
        self.assertTrue((j_eff <= j_raw + 1e-15).all())
        self.assertTrue((j_eff <= r_surv + 1e-15).all())

    def test_nmc_lfp_mixture_survival(self):
        age = np.array([1.0, 2.0, 4.0])
        s_nmc = S.pack_mixture_survival(age, np.array([0.80]), (400, 800, 1500), (1500, 3000, 5000),
                                        lfp_share=np.array([0.0]), cycles_per_day=np.array([1.5]))
        s_lfp = S.pack_mixture_survival(age, np.array([0.80]), (400, 800, 1500), (1500, 3000, 5000),
                                        lfp_share=np.array([1.0]), cycles_per_day=np.array([1.5]))
        s_mix = S.pack_mixture_survival(age, np.array([0.80]), (400, 800, 1500), (1500, 3000, 5000),
                                        lfp_share=np.array([0.4]), cycles_per_day=np.array([1.5]))
        self.assertTrue((s_lfp > s_nmc).all())
        np.testing.assert_allclose(s_mix, 0.6 * s_nmc + 0.4 * s_lfp, rtol=1e-12)


class TestOption1CohortsAndPhysics(unittest.TestCase):
    """Option 1 dating (2024 Q1–2039 Q4), exact mass balance, vintage lightweighting, active-swap packs, and simplex."""

    def test_option1_targets_and_times(self):
        self.assertEqual(S.FLOW_FIRST, 2024)
        self.assertEqual(S.FIRST, 2025)
        self.assertEqual(S.LAST, 2040)
        self.assertEqual(S.QUARTERS, 64)
        self.assertAlmostEqual(S.start_robots(ARTICLE), 8.62e6)
        q = S.targets(ARTICLE)
        self.assertEqual(q.shape, (64,))
        self.assertAlmostEqual(q[3], 10e6)       # end of 2024 Q4 = 1 Jan 2025
        self.assertAlmostEqual(q[7], 11.6e6)     # end of 2025 Q4 = 1 Jan 2026
        self.assertAlmostEqual(q[63], 70e9)      # end of 2039 Q4 = 1 Jan 2040
        self.assertAlmostEqual(S.mid_times()[0], 2024.125)
        self.assertAlmostEqual(S.end_times()[-1], 2040.0)
        self.assertEqual(S.SHARE_TIMES.size, 65)

    def test_cohort_and_vintage_lightweighting_exact_mass_balance(self):
        span = 40 + S.QUARTERS
        surv = S.robot_survival(S.ages(span), np.array([0.9, 1.1]), (5.0, 7.0, 10.0), shape=np.array([3.5, 4.0]))
        tgt = np.broadcast_to(S.targets(ARTICLE), (2, S.QUARTERS))
        f = S.cohorts(surv, 8.62e6, 10e6 / 8.62e6, target=tgt)
        before = np.concatenate([f.start[:, None], f.stock[:, :-1]], axis=1)
        np.testing.assert_allclose(before + f.built - f.gone, f.stock, rtol=1e-11)
        # Vintage lightweighting factor ramping 1.0 -> 0.70 still conserves mass identically!
        vf = np.linspace(1.0, 0.70, S.QUARTERS)
        fl = S.vintage_scaled_flows(f, surv, vf)
        before_l = np.concatenate([fl.start[:, None], fl.stock[:, :-1]], axis=1)
        np.testing.assert_allclose(before_l + fl.built - fl.gone, fl.stock, rtol=1e-11)
        self.assertLess(fl.stock[0, -1], f.stock[0, -1])

    def test_active_swap_packs_and_cycles_by_hand(self):
        # Single-pack overnight case: 2.0 kWh / 0.4 kW = 5.0 h runtime, 4 h duty, 1 h charge -> 1.0 pack, 0.8 cyc/day
        packs, trun, cpd = S.active_swap_packs_and_cycles(
            np.array([2.0]), np.array([400.0]), np.array([4.0]),
            np.array([1.0]), np.array([1.15]), np.array([[1.0]]))
        self.assertAlmostEqual(float(trun[0, 0]), 5.0)
        self.assertAlmostEqual(float(packs[0, 0]), 1.0)
        self.assertAlmostEqual(float(cpd[0, 0]), 0.8)
        # Continuous multi-shift swap case: 2.0 kWh / 0.5 kW = 4.0 h runtime, 20 h duty, 1 h charge, 1.15 buf
        # Little's Law: (1 + 1/4) * 1.15 = 1.4375 packs; cpd = 20 / (4 * 1.4375) = 3.47826 cyc/day
        packs2, trun2, cpd2 = S.active_swap_packs_and_cycles(
            np.array([2.0]), np.array([500.0]), np.array([20.0]),
            np.array([1.0]), np.array([1.15]), np.array([[1.0, 2.0]]))
        self.assertAlmostEqual(float(packs2[0, 0]), 1.4375)
        self.assertAlmostEqual(float(cpd2[0, 0]), 20.0 / (4.0 * 1.4375))
        # At 2x energy density: runtime doubles to 8 h -> fewer packs & fewer cycles/day
        self.assertAlmostEqual(float(trun2[0, 1]), 8.0)
        self.assertAlmostEqual(float(packs2[0, 1]), (1.0 + 1.0 / 8.0) * 1.15)
        self.assertLess(float(cpd2[0, 1]), float(cpd2[0, 0]))

    def test_symmetric_logistic_normal_shares(self):
        params = Params()
        shares, _ = S.workbook_rows(params)
        rng = np.random.default_rng(11)
        got = S.draw_type_shares_chunk(params, shares, 6000, rng, S.SHARE_TIMES)
        self.assertEqual(got.shape, (6000, 65, 6))
        np.testing.assert_allclose(got.sum(axis=2), 1.0, atol=1e-12)
        self.assertTrue((got > 0.0).all())
        # Temporal coherence > 0.99
        for k in range(6):
            self.assertGreater(float(np.corrcoef(got[:, 10, k], got[:, 11, k])[0, 1]), 0.99)
        # Symmetric spread in 2025 (~10 %) and 2040 (~30 %) across all 6 types
        modes = S.type_modes(params, shares, S.SHARE_TIMES)
        for k in range(6):
            p025, p975 = np.percentile(got[:, -1, k], (2.5, 97.5))
            rel_half = (p975 - p025) / (2.0 * modes[k, -1])
            self.assertAlmostEqual(rel_half, 0.30, delta=0.05)


class TestLocalReferencesAndUnits(unittest.TestCase):
    """Local data/raw/ references (B4 pinned 2025 year) and `mg` mass formatting (R9)."""

    def test_local_references_cover_expanded_elements(self):
        values, notes = S.references(Params())
        for sym in ('Cu', 'Al', 'Li', 'Nd', 'Dy', 'Tb', 'Mg', 'Ti', 'V', 'In', 'Ga', 'Si_11N', 'Si_met',
                    'C_graphite', 'P', 'Cr', 'Mo', 'Zn', 'Ba', 'Sb', 'Br'):
            self.assertIn(sym, values, f'Missing local reference for {sym}')
        self.assertEqual(values['Cu']['production'][1], 23e9)
        self.assertIn('reserves', values['Mg'])
        self.assertIn('reserves', values['Ti'])
        # Dedicated 45 kt electronic-grade polysilicon (not overwritten by 4.6 Mt Si_metal!)
        self.assertAlmostEqual(values['Si_11N']['production'][1], 45e6)
        self.assertAlmostEqual(values['Si_met']['production'][1], 5e9)
        # No duplicate notes on In
        self.assertEqual(len(notes.get('In', [])), len(set(notes.get('In', []))))

    def test_mass_label_supports_mg(self):
        self.assertEqual(S.mass_label(1e-6), '1\u00a0mg')
        self.assertEqual(S.mass_label(1e-4), '100\u00a0mg')
        self.assertEqual(S.mass_label(1e-3), '1\u00a0g')
        self.assertEqual(S.mass_label(1e6), '1\u00a0kt')
        self.assertEqual(S.mass_text(5e-5), '50\u00a0mg')
        self.assertEqual(S.element_file('Si_11N'), 'Silicon_electronic_grade.png')


N = 40
ELEMENTS = ['Li', 'Al', 'Cu', 'Nd']


def write_synthetic_fleet_draws(params: Params) -> None:
    """Write Phase 3-format hierarchical fleet outputs (`fleet_taken_apart.npy`, `fleet_pack_kwh.npy`,
    `fleet_chemistry_share.npy`, `fleet_upstream.npy`) into temp folders for exact hand verification."""
    book = S.schemas.read_workbook(absolute(params.data.workbook), params)
    unit_parts = [
        'robots: Frame',
        'robots: PCB',
        'joint sets: Motor windings and steel',
        'joint sets: Small PCB',
        'battery packs: Cells',
        'battery packs: Small PCB',
    ]
    for category in book.categories:
        t, folder = category.number, S.composition.folder_name(category)
        comp_dir = os.path.join(params.output.composition_dir, folder)
        os.makedirs(comp_dir, exist_ok=True)
        with open(os.path.join(comp_dir, 'elements.txt'), 'w', encoding='utf-8') as fh:
            fh.write('\n'.join(ELEMENTS) + '\n')
        with open(os.path.join(comp_dir, 'fleet_elements.txt'), 'w', encoding='utf-8') as fh:
            fh.write('\n'.join(ELEMENTS) + '\n')
        with open(os.path.join(comp_dir, 'fleet_unit_parts.txt'), 'w', encoding='utf-8') as fh:
            fh.write('\n'.join(unit_parts) + '\n')
        draw = np.arange(N, dtype=np.float64) / N
        arr = np.zeros((N, len(unit_parts), len(ELEMENTS)), dtype=np.float32)
        arr[:, 0, ELEMENTS.index('Al')] = t * (1.0 + draw)    # Body Frame Al (subject to lightweighting)
        arr[:, 1, ELEMENTS.index('Cu')] = 0.25                # Electronics PCB Cu (non-Body)
        arr[:, 2, ELEMENTS.index('Cu')] = 1.5                 # Joint motors Cu
        arr[:, 3, ELEMENTS.index('Cu')] = 0.2                 # Joint driver PCB Cu
        arr[:, 4, ELEMENTS.index('Li')] = 2.0                 # Battery Cells Li
        arr[:, 5, ELEMENTS.index('Cu')] = 0.1                 # Battery BMS PCB Cu
        np.save(os.path.join(comp_dir, 'fleet_taken_apart.npy'), arr)
        np.save(os.path.join(comp_dir, 'fleet_pack_kwh.npy'), np.full(N, 1.5 + 0.2 * t, dtype=np.float32))
        chem = np.column_stack([np.full(N, 0.7), np.full(N, 0.3)]).astype(np.float32)
        np.save(os.path.join(comp_dir, 'fleet_chemistry_share.npy'), chem)
        up = np.column_stack([np.full(N, 0.05), np.full(N, 0.002), np.full(N, 0.001)]).astype(np.float32)
        np.save(os.path.join(comp_dir, 'fleet_upstream.npy'), up)


class TestTheRun(unittest.TestCase):
    """End-to-end run of overhauled 04_stock_and_flow.py on synthetic hierarchical fleet draws + FigureTests v0.8.0."""

    @classmethod
    def setUpClass(cls):
        from test_all_figures import SETTINGS
        cls.folder = tempfile.TemporaryDirectory()
        params = Params()
        where = lambda name: os.path.join(cls.folder.name, name)  # noqa: E731
        params.output = dataclasses.replace(
            params.output,
            composition_dir=where('consolidated'),
            parts_dir=where('parts_taken_apart'),
            stock_and_flow_dir=where('data'),
            stock_and_flow_figures_dir=where('figures'),
            dpi=100,
        )
        write_synthetic_fleet_draws(params)
        cls.params = params
        out = StringIO()
        with ft.FigureCheck(SETTINGS, root=Path(cls.folder.name)) as cls.check, redirect_stdout(out):
            cls.check.stage('04_stock_and_flow.py')
            cls.code = S.run(params)
        cls.printed = out.getvalue()
        data_dir = params.output.stock_and_flow_dir
        cls.files = {name: np.load(os.path.join(data_dir, f'{name}.npy'))
                     for name in S.UNIT_FILES + S.ELEMENT_FILES + S.UPSTREAM_FILES + S.ARTICLE_FILES}

    @classmethod
    def tearDownClass(cls):
        cls.folder.cleanup()

    def test_it_runs_and_passes_figure_tests_zero_faults(self):
        self.assertEqual(self.code, 0, self.printed)
        self.assertEqual(self.files['units_stock'].shape, (N, 16, 3, 6))
        self.assertEqual(self.files['units_collected'].shape, (N, 16, 3, 6))
        self.assertEqual(self.files['elements_collected'].shape, (N, 16, 14, 4))
        self.assertEqual(self.files['upstream_in'].shape, (N, 16, 3))
        faults = self.check.faults.get('04_stock_and_flow.py', [])
        self.assertEqual(faults, [], ft.fault_report(faults))
        self.assertGreater(len(self.check.figures.get('04_stock_and_flow.py', [])), 5)

    def test_exact_accounting_and_collection_bounds(self):
        # Non-Body electronics, joints, and battery cells match exact unit × composition product
        cu, li, al = ELEMENTS.index('Cu'), ELEMENTS.index('Li'), ELEMENTS.index('Al')
        p_pcb = S.PARTS.index('PCB')
        p_mot = S.PARTS.index('Motor windings and steel')
        p_spcb = S.PARTS.index('Small PCB')
        p_cell = S.PARTS.index('Cells')
        p_frame = S.PARTS.index('Frame')

        for u_name, e_name in zip(S.UNIT_FILES, S.ELEMENT_FILES):
            units = self.files[u_name].astype(np.float64)
            kg = self.files[e_name].astype(np.float64)
            robots, joints, packs = units[:, :, 0, :], units[:, :, 1, :], units[:, :, 2, :]
            np.testing.assert_allclose(kg[:, :, p_pcb, cu], robots.sum(axis=2) * 0.25, rtol=1e-5)
            np.testing.assert_allclose(kg[:, :, p_mot, cu], joints.sum(axis=2) * 1.5, rtol=1e-5)
            np.testing.assert_allclose(kg[:, :, p_spcb, cu], joints.sum(axis=2) * 0.2 + packs.sum(axis=2) * 0.1,
                                       rtol=1e-5)
            np.testing.assert_allclose(kg[:, :, p_cell, li], packs.sum(axis=2) * 2.0, rtol=1e-5)
            # Body Frame Al is strictly <= un-lightweighted mass (vintage lightweighting active after 2025)
            unlight_al = (robots * (np.array(S.TYPES)[None, :] * (1.0 + np.arange(N) / N)[:, None])[:, None, :]).sum(axis=2)
            self.assertTrue((kg[:, :, p_frame, al] <= unlight_al * (1.0 + 1e-5)).all())
            self.assertLess(kg[:, -1, p_frame, al].mean(), unlight_al[:, -1].mean())

        # EoL collection strictly within [0, out]
        self.assertTrue((self.files['elements_collected'] >= 0).all())
        self.assertTrue((self.files['elements_collected'] <= self.files['elements_out'] * (1.0 + 1e-5)).all())
        # Separate D3 upstream equals robot units × 0.05 kg Si_11N
        rob_in = self.files['units_in'][:, :, 0, :].sum(axis=2).astype(np.float64)
        np.testing.assert_allclose(self.files['upstream_in'][:, :, 0], rob_in * 0.05, rtol=1e-5)

    def test_outputs_summary_limits_sensitivity_and_macro_shock(self):
        data_dir = self.params.output.stock_and_flow_dir
        macro = np.load(os.path.join(data_dir, S.MACRO_SHOCK_FILE))
        self.assertEqual(macro.shape, (N,))
        with open(os.path.join(data_dir, S.SUMMARY), newline='', encoding='utf-8') as fh:
            rows = list(csv.DictReader(fh))
        self.assertTrue(any(r['flow'] == 'collected' for r in rows))
        self.assertTrue(any('upstream primary' in r['quantity'] for r in rows))
        self.assertTrue(all(r['dating'] == S.DATING for r in rows))
        with open(os.path.join(data_dir, S.RESOURCE_LIMITS_FILE), newline='', encoding='utf-8') as fh:
            lrows = list(csv.DictReader(fh))
        cu_gross = next(r for r in lrows if r['element'] == 'Cu' and r['limit'] == 'reserves_gross')
        cu_net = next(r for r in lrows if r['element'] == 'Cu' and r['limit'] == 'reserves_net')
        self.assertLessEqual(float(cu_net['ratio_2040_median_to_limit']),
                             float(cu_gross['ratio_2040_median_to_limit']))
        with open(os.path.join(data_dir, S.SENSITIVITY_FILE), newline='', encoding='utf-8') as fh:
            srows = list(csv.DictReader(fh))
        self.assertTrue(any(r['target'] == 'Cu_cum_in' for r in srows))

    def test_missing_inputs_stop_cleanly(self):
        params = dataclasses.replace(self.params)
        params.output = dataclasses.replace(self.params.output, composition_dir=os.path.join(self.folder.name, 'none'),
                                            parts_dir=os.path.join(self.folder.name, 'none'))
        out = StringIO()
        with redirect_stdout(out):
            self.assertEqual(S.run(params), 1)
        self.assertIn('04 stopped', out.getvalue())


if __name__ == '__main__':
    unittest.main()
