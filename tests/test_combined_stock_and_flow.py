"""
Tests of tools/copy_data_center_draws.py and 05_combined_stock_and_flow.py (Phase 4 overhaul: Option 1 zero-shift
alignment, strict regex D2/D3 parser, 64 KB tail seek, scenario-subset & NaN guards, marginal-preserving positive
DC–Robot macro coupling, 3 combined layers, combined resource_limits.csv, and 0 FigureTests v0.8.0 faults).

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


def load(name: str, path: str):
    spec = importlib.util.spec_from_file_location(name, os.path.join(ROOT, path))
    module = importlib.util.module_from_spec(spec)
    sys.modules[name] = module
    spec.loader.exec_module(module)
    return module


C = load('combined_stock_and_flow', '05_combined_stock_and_flow.py')
T = load('copy_data_center_draws', os.path.join('tools', 'copy_data_center_draws.py'))
from src.params_schema import Params, absolute  # noqa: E402

N = 40
ROBOT_ELEMENTS = ['Li', 'Al', 'Cu', 'Nd']
CENTRE_ELEMENTS = ['Cu', 'Al', 'Sr', 'Ga', 'Si_11N']
DC_UP_ELEMENTS = ['Ga', 'Si_11N', 'Pt']
ROB_UP_ELEMENTS = ['Si_11N', 'Ga', 'In']
YEARS = 16


def centre_inside_val(s, d, y, f, e):
    return (s + 1) * (1.0 + d / N) * (y + 1) * (f + 1) * (e + 1) * 1e3


def centre_total_val(s, d, y, f, e):
    # Cu (0) adds D2 campus power (+500 * (y + 1))
    extra = 500.0 * (y + 1) * (f + 1) if CENTRE_ELEMENTS[e] == 'Cu' else 0.0
    return centre_inside_val(s, d, y, f, e) + extra


def robot_val(d, y, p, e):
    return 0.0 if ROBOT_ELEMENTS[e] == 'Nd' else (1.0 + d) * (y + 1) * (p + 1) * (e + 1) * 10.0


def write_inputs(params: Params, draws: int = N, years: int = YEARS, scenarios=('A', 'B', 'C'),
                 zero_macro: bool = False) -> None:
    """Write synthetic Option 1 DC copy (3 layers + h100e_stock) and synthetic stage 04 outputs."""
    copy_dir = absolute(params.data.data_center_draws_dir)
    os.makedirs(copy_dir, exist_ok=True)
    n_s = len(scenarios)
    s, d, y, f, e = np.meshgrid(*(np.arange(k) for k in (n_s, draws, years, 4, len(CENTRE_ELEMENTS))), indexing='ij')
    inside = centre_inside_val(s, d, y, f, e).astype(np.float32)
    total = np.vectorize(centre_total_val)(s, d, y, f, e).astype(np.float32)
    np.save(os.path.join(copy_dir, C.COPY_DRAWS), total)
    np.save(os.path.join(copy_dir, C.COPY_INSIDE_DRAWS), inside)
    up_dc = np.full((n_s, draws, years, 3, len(DC_UP_ELEMENTS)), 200.0, dtype=np.float32)
    np.save(os.path.join(copy_dir, C.COPY_UPSTREAM_DRAWS), up_dc)
    h100e = (np.ones((n_s, draws, years)) * 1e6 if zero_macro
             else np.broadcast_to((1e6 + np.arange(draws)[None, :, None] * 1e4)
                                  * (1.0 + np.arange(years)[None, None, :]), (n_s, draws, years)))
    np.save(os.path.join(copy_dir, C.COPY_H100E), h100e.astype(np.float32))
    with open(os.path.join(copy_dir, C.COPY_ELEMENTS), 'w', encoding='utf-8') as fh:
        fh.write('\n'.join(CENTRE_ELEMENTS) + '\n')
    with open(os.path.join(copy_dir, C.COPY_UPSTREAM_ELEMENTS), 'w', encoding='utf-8') as fh:
        fh.write('\n'.join(DC_UP_ELEMENTS) + '\n')
    with open(os.path.join(copy_dir, C.COPY_SCENARIOS), 'w', encoding='utf-8') as fh:
        fh.write('\n'.join(scenarios) + '\n')
    with open(os.path.join(copy_dir, C.COPY_SOURCE), 'w', encoding='utf-8') as fh:
        fh.write('source: /made/up/stock_flow_draws.csv\nmodified: 2026-12-11 08:00:00\n'
                 'copied: 2026-12-11 08:05:00\nyears: 2025 to 2040\n')

    flows_dir = absolute(params.output.stock_and_flow_dir)
    os.makedirs(flows_dir, exist_ok=True)
    with open(os.path.join(flows_dir, C.flow.ELEMENTS_FILE), 'w', encoding='utf-8') as fh:
        fh.write('\n'.join(ROBOT_ELEMENTS) + '\n')
    with open(os.path.join(flows_dir, C.flow.UPSTREAM_ELEMENTS_FILE), 'w', encoding='utf-8') as fh:
        fh.write('\n'.join(ROB_UP_ELEMENTS) + '\n')
    d, y, p, e = np.meshgrid(*(np.arange(k) for k in (N, YEARS, len(C.flow.PARTS), len(ROBOT_ELEMENTS))), indexing='ij')
    base_r = np.vectorize(robot_val)(d, y, p, e)
    for k, name in enumerate(C.flow.ELEMENT_FILES):
        np.save(os.path.join(flows_dir, f'{name}.npy'), ((k + 1) * base_r).astype(np.float32))
    for k, name in enumerate(C.flow.UPSTREAM_FILES):
        np.save(os.path.join(flows_dir, f'{name}.npy'), np.full((N, YEARS, len(ROB_UP_ELEMENTS)), 50.0 * (k + 1),
                                                                dtype=np.float32))
    macro = np.zeros(N, dtype=np.float64) if zero_macro else np.linspace(-0.2, 0.2, N)
    np.save(os.path.join(flows_dir, C.flow.MACRO_SHOCK_FILE), macro)
    np.save(os.path.join(flows_dir, 'article_stock.npy'), np.full((N, YEARS), 1e7, dtype=np.float32))


def settings(folder: str) -> Params:
    params = Params()
    where = lambda name: os.path.join(folder, name)  # noqa: E731
    params.data = dataclasses.replace(
        params.data,
        data_center_draws_dir=where('copy'),
        data_center_stock_and_flow_source=where('missing_dc.csv'),
    )
    params.output = dataclasses.replace(
        params.output,
        composition_dir=where('consolidated'),
        stock_and_flow_dir=where('flows'),
        combined_dir=where('combined'),
        combined_figures_dir=where('figures'),
        dpi=100,
    )
    return params


class TestTheCopy(unittest.TestCase):
    """tools/copy_data_center_draws.py: strict D2/D3 regex separation, 64 KB seek, scenario subsets, NaN guard."""

    def write_csv(self, path: str, scenarios=('A', 'C'), rows_left_out=(), row_twice=None,
                  nan_cell=None, extra_wide_pad: int = 0, upstream_flows=None) -> None:
        inside_els = ['Cu', 'Al', 'Ga', 'Si_11N', 'C_graphite']
        campus_els = ['Cu']
        upstream_els = ['Ga', 'Si_11N']
        up_flows = T.UPSTREAM_FLOWS if upstream_flows is None else upstream_flows
        header = (['scenario', 'draw', 'year', 'h100e_stock', 'twh']
                  + [f'pad_{i}' for i in range(extra_wide_pad)]
                  + [f'{e}_kg_{f}' for e in inside_els for f in T.FLOWS]
                  + [f'{e}_kg_campus_power_{f}' for e in campus_els for f in T.FLOWS]
                  + [f'{e}_kg_total_with_campus_{f}' for e in campus_els for f in T.FLOWS]
                  + [f'{e}_upstream_kg_{f}' for e in upstream_els for f in up_flows])
        with open(path, 'w', encoding='utf-8') as fh:
            fh.write(','.join(header) + '\n')
            for s_i, scen in enumerate(scenarios):
                for d in range(4):
                    for year in range(2022, 2041):
                        if (scen, d, year) in rows_left_out:
                            continue
                        # Option 1: 2022 flows are NaN/empty — must be skipped cleanly without error!
                        if year == 2022:
                            vals = ['' if c.endswith(('_in', '_out', '_collected')) else '10.0' for c in header[3:]]
                        else:
                            vals = []
                            for col in header[3:]:
                                if nan_cell == (scen, d, year) and col == 'Cu_kg_in':
                                    vals.append('')
                                elif col == 'h100e_stock':
                                    vals.append(f'{(s_i + 1) * 1e6 + d * 1e4 + (year - 2024) * 1e3:g}')
                                elif '_campus_power_' in col:
                                    vals.append('50')
                                elif '_total_with_campus_' in col:
                                    vals.append(f'{(s_i + 1) * 100 + d * 10 + (year - 2025) + 50:g}')
                                elif '_upstream_kg_' in col:
                                    vals.append(f'{(s_i + 1) * 5 + d + (year - 2025):g}')
                                else:
                                    vals.append(f'{(s_i + 1) * 100 + d * 10 + (year - 2025):g}')
                        line = ','.join([scen, str(d), str(year)] + vals) + '\n'
                        fh.write(line)
                        if row_twice == (scen, d, year):
                            fh.write(line)

    def test_strict_regex_separates_inside_campus_upstream_and_handles_wide_rows(self):
        with tempfile.TemporaryDirectory() as folder:
            src = os.path.join(folder, 'stock_flow_draws.csv')
            # 300 padding columns -> row length > 5 KB (tests 64 KB tail seek vs old 4 KB truncation!)
            self.write_csv(src, scenarios=('A', 'C'), extra_wide_pad=300)
            out_dir = os.path.join(folder, 'copy')
            path = T.copy(src, out_dir)
            tot = np.load(path)
            ins = np.load(os.path.join(out_dir, T.INSIDE_DRAWS_FILE))
            up = np.load(os.path.join(out_dir, T.UPSTREAM_DRAWS_FILE))
            h100 = np.load(os.path.join(out_dir, T.H100E_FILE))

            self.assertEqual(tot.shape, (2, 4, 16, 4, 5))     # scenarios A & C, 4 draws, 2025..2040, 4 flows, 5 elements
            self.assertEqual(ins.shape, (2, 4, 16, 4, 5))
            self.assertEqual(up.shape, (2, 4, 16, 3, 2))
            self.assertEqual(h100.shape, (2, 4, 16))
            with open(os.path.join(out_dir, T.ELEMENTS_FILE), encoding='utf-8') as fh:
                self.assertEqual(fh.read().split(), ['Cu', 'Al', 'Ga', 'Si_11N', 'C_graphite'])
            with open(os.path.join(out_dir, T.UPSTREAM_ELEMENTS_FILE), encoding='utf-8') as fh:
                self.assertEqual(fh.read().split(), ['Ga', 'Si_11N'])
            with open(os.path.join(out_dir, T.SCENARIOS_FILE), encoding='utf-8') as fh:
                self.assertEqual(fh.read().split(), ['A', 'C'])
            # Cu total-with-campus == Cu inside + 50; Al total == Al inside
            np.testing.assert_allclose(tot[:, :, :, :, 0] - ins[:, :, :, :, 0], 50.0, atol=1e-4)
            np.testing.assert_allclose(tot[:, :, :, :, 1], ins[:, :, :, :, 1], atol=1e-4)
            self.assertTrue(T.source_matches(src, out_dir))

    def test_option_a_dc08_inflow_only_upstream_columns_copy_cleanly(self):
        """Option A P0-5 DC 08 emits only `<El>_upstream_kg_in` (no `_stock` or `_out`): copy() must accept it and
        zero-fill the omitted upstream flow slices cleanly."""
        with tempfile.TemporaryDirectory() as folder:
            src = os.path.join(folder, 'stock_flow_draws.csv')
            self.write_csv(src, scenarios=('A', 'B', 'C'), upstream_flows=('in',))
            out_dir = os.path.join(folder, 'copy')
            T.copy(src, out_dir)
            up = np.load(os.path.join(out_dir, T.UPSTREAM_DRAWS_FILE))
            self.assertEqual(up.shape, (3, 4, 16, 3, 2))
            self.assertTrue((up[:, :, :, 0, :] > 0).all())
            np.testing.assert_array_equal(up[:, :, :, 1:, :], 0.0)
            with open(os.path.join(out_dir, T.SOURCE_FILE), encoding='utf-8') as fh:
                self.assertIn('upstream_flows: in', fh.read())

    def test_missing_duplicate_or_nan_row_stops_it(self):
        for kwargs in (
            {'rows_left_out': {('C', 3, 2031)}},
            {'row_twice': ('A', 1, 2026)},
            {'nan_cell': ('A', 2, 2025)},
        ):
            with tempfile.TemporaryDirectory() as folder:
                src = os.path.join(folder, 'stock_flow_draws.csv')
                self.write_csv(src, scenarios=('A', 'C'), **kwargs)
                with self.assertRaises(ValueError, msg=kwargs):
                    T.copy(src, os.path.join(folder, 'copy'))
                self.assertFalse(os.path.exists(os.path.join(folder, 'copy', T.SOURCE_FILE)))


class TestTheCombination(unittest.TestCase):
    """05 on Option 1 synthetic inputs: zero-shift exact sums, positive macro coupling, 3 layers, 0 FigureTests faults."""

    @classmethod
    def setUpClass(cls):
        from test_all_figures import SETTINGS
        cls.folder = tempfile.TemporaryDirectory()
        cls.params = settings(cls.folder.name)
        write_inputs(cls.params, zero_macro=False)
        out = StringIO()
        with ft.FigureCheck(SETTINGS, root=Path(cls.folder.name)) as cls.check, redirect_stdout(out):
            cls.check.stage('05_combined_stock_and_flow.py')
            cls.code = C.run(cls.params, auto_sync=False)
        cls.printed = out.getvalue()

    @classmethod
    def tearDownClass(cls):
        cls.folder.cleanup()

    def test_runs_with_zero_figure_faults_and_positive_macro_coupling(self):
        self.assertEqual(self.code, 0, self.printed)
        faults = self.check.faults.get('05_combined_stock_and_flow.py', [])
        self.assertEqual(faults, [], ft.fault_report(faults))
        self.assertGreater(len(self.check.figures.get('05_combined_stock_and_flow.py', [])), 10)
        # Positive coupling verified via saved bijection permutation
        perms = np.load(os.path.join(self.params.output.combined_dir, C.COUPLING_FILE))
        self.assertEqual(perms.shape, (3, N))
        for s in range(3):
            # Exact bijection (every DC draw appears once -> zero marginal distortion!)
            np.testing.assert_array_equal(np.sort(perms[s]), np.arange(N))
            rho = float(np.corrcoef(np.arange(N), perms[s])[0, 1])
            self.assertGreater(rho, 0.25)

    def test_three_layers_exact_zero_shift_sums(self):
        elements = C.composition.element_order(set(ROBOT_ELEMENTS) | set(CENTRE_ELEMENTS))
        perms = np.load(os.path.join(self.params.output.combined_dir, C.COUPLING_FILE))
        for s_idx, scen in enumerate(C.SCENARIOS):
            s_dir = os.path.join(self.params.output.combined_dir, scen)
            perm = perms[s_idx]
            for f_idx, fname in enumerate(C.flow.ELEMENT_FILES):
                tot = np.load(os.path.join(s_dir, f'{fname}.npy')).astype(np.float64)
                ins = np.load(os.path.join(s_dir, f'inside_{fname}.npy')).astype(np.float64)
                self.assertEqual(tot.shape, (N, YEARS, len(elements)))
                cu_k = elements.index('Cu')
                # Verify Cu total-with-campus == Cu inside + 500 * (y + 1) * (f + 1)
                expected_campus = 500.0 * (np.arange(YEARS) + 1) * (f_idx + 1)
                np.testing.assert_allclose(tot[:, :, cu_k] - ins[:, :, cu_k],
                                           np.broadcast_to(expected_campus[None, :], (N, YEARS)), rtol=1e-4)
                # Verify exact sum using Option 1 year y with year y (SHIFT = 0) and macro permutation perm[d]
                exp_ins = np.zeros((N, YEARS))
                for d in range(N):
                    for y in range(YEARS):
                        exp_ins[d, y] = (
                            centre_inside_val(s_idx, int(perm[d]), y, f_idx, CENTRE_ELEMENTS.index('Cu'))
                            + (f_idx + 1) * sum(robot_val(d, y, p, ROBOT_ELEMENTS.index('Cu'))
                                                for p in range(len(C.flow.PARTS)))
                        )
                np.testing.assert_allclose(ins[:, :, cu_k], exp_ins, rtol=1e-5)

            # Layer 3: separate D3 upstream (Ga = 200 DC + 50*(f+1) Robot)
            with open(os.path.join(s_dir, C.flow.UPSTREAM_ELEMENTS_FILE), encoding='utf-8') as fh:
                up_els = fh.read().split()
            self.assertEqual(set(up_els), {'Pt', 'Ga', 'In', 'Si_11N'})
            up_in = np.load(os.path.join(s_dir, 'upstream_in.npy')).astype(np.float64)
            np.testing.assert_allclose(up_in[:, :, up_els.index('Ga')], 250.0, rtol=1e-5)
            np.testing.assert_allclose(up_in[:, :, up_els.index('Pt')], 200.0, rtol=1e-5)
            np.testing.assert_allclose(up_in[:, :, up_els.index('In')], 50.0, rtol=1e-5)

    def test_summary_and_resource_limits(self):
        with open(os.path.join(self.params.output.combined_dir, C.SUMMARY), newline='', encoding='utf-8') as fh:
            rows = list(csv.DictReader(fh))
        scopes = {r['scope'] for r in rows}
        self.assertEqual(scopes, {'total_with_campus', 'inside_fence', 'upstream_primary'})
        self.assertTrue(all(r['dating'] == C.flow.DATING for r in rows))
        with open(os.path.join(self.params.output.combined_dir, C.RESOURCE_LIMITS_FILE), newline='', encoding='utf-8') as fh:
            lrows = list(csv.DictReader(fh))
        self.assertTrue(any(r['scope'] == 'total_with_campus' and r['element'] == 'Cu' for r in lrows))
        self.assertTrue(any(r['scope'] == 'upstream_primary' and r['element'] == 'Si_11N' for r in lrows))


class TestResiduesAndGuards(unittest.TestCase):
    """1 mg residue floor & strict Option 1 input guards (mismatched draws, stale 17-year copy, missing copy)."""

    def test_residue_below_1mg_not_held_but_raw_sum_kept(self):
        with tempfile.TemporaryDirectory() as folder:
            params = settings(folder)
            write_inputs(params, zero_macro=True)
            p_tot = os.path.join(absolute(params.data.data_center_draws_dir), C.COPY_DRAWS)
            arr = np.load(p_tot)
            cu, out_f = CENTRE_ELEMENTS.index('Cu'), C.FLOWS.index('out')
            arr[:, :N // 2, 0, out_f, cu] = 1e-11
            arr[:, N // 2:, 0, out_f, cu] = 5.0
            np.save(p_tot, arr)
            with redirect_stdout(StringIO()):
                code = C.run(params, auto_sync=False)
            self.assertEqual(code, 0)
            with open(os.path.join(params.output.combined_dir, C.SUMMARY), newline='', encoding='utf-8') as fh:
                rows = list(csv.DictReader(fh))
            row = next(r for r in rows if (r['scope'], r['scenario'], r['element'], r['source'], r['flow'], r['year'])
                       == ('total_with_campus', 'A', 'Copper', C.DATA_CENTRES, 'out', '2025'))
            self.assertEqual(row['held in % of the runs'], '50.0')
            self.assertAlmostEqual(float(row['median']), 5.0, places=5)

    def test_mismatched_draws_or_stale_17_year_copy_stops(self):
        for kwargs, words in (({'draws': N + 1}, 'do not pair draw by draw'),
                              ({'years': 17}, 'Option 1 years'),
                              ({'years': 15}, 'Option 1 years')):
            with tempfile.TemporaryDirectory() as folder:
                params = settings(folder)
                write_inputs(params, **kwargs)
                out = StringIO()
                with redirect_stdout(out):
                    code = C.run(params, auto_sync=False)
                self.assertEqual(code, 1, out.getvalue())
                self.assertIn(words, out.getvalue())
                self.assertFalse(os.path.exists(params.output.combined_dir))

    def test_missing_copy_stops(self):
        with tempfile.TemporaryDirectory() as folder:
            params = settings(folder)
            write_inputs(params)
            os.remove(os.path.join(absolute(params.data.data_center_draws_dir), C.COPY_DRAWS))
            out = StringIO()
            with redirect_stdout(out):
                self.assertEqual(C.run(params, auto_sync=False), 1)
            self.assertIn('copy_data_center_draws.py', out.getvalue())


if __name__ == '__main__':
    unittest.main()
