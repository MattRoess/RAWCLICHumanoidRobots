"""
tests/test_material_models.py
=============================

Independent unit and physical sanity tests for `src/material_models.py` (Phase 3: R2, R4, B5, B6).
"""

import os
import sys
import unittest

import numpy as np
from scipy.stats import spearmanr

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, ROOT)

from src import material_models as mm  # noqa: E402
from src.params_schema import Params, absolute  # noqa: E402


class TestLocalMaterialModels(unittest.TestCase):

    @classmethod
    def setUpClass(cls):
        cls.lib = mm.load_local_materials(absolute(Params().data.rawclic_materials))

    def test_38_elements_and_underscore_free_display_labels(self):
        self.assertEqual(len(mm.ELEMENTS_38), 38)
        self.assertEqual(len(set(mm.ELEMENTS_38)), 38)
        for el in mm.ELEMENTS_38:
            if '_' in el:
                self.assertIn(el, mm.DISPLAY_ELEMENT_LABELS)
                self.assertNotIn('_', mm.DISPLAY_ELEMENT_LABELS[el])

    def test_native_bulk_vs_gbd_magnets_mass_balance_and_hree_reduction(self):
        n = 6000
        fracs, diag = mm.draw_magnets_native(self.lib, ('N', 'H', 'SH', 'UH', 'EH'), n, seed=1)
        for klass, (cols, mat) in fracs.items():
            self.assertEqual(cols, list(mm.MAGNET_ELEMENTS_ORDER))
            self.assertEqual(mat.shape, (n, 11))
            np.testing.assert_allclose(mat.sum(axis=1), 1.0, atol=1e-12, err_msg=klass)
            self.assertTrue(np.all(mat >= 0.0), msg=klass)
        # Verify GBD significantly reduces Dy+Tb in SH/UH grades compared to bulk draws
        cols, sh = fracs['SH']
        dy_tb = sh[:, cols.index('Dy')] + sh[:, cols.index('Tb')]
        gbd_mask = diag['gbd_active'] > 0.5
        self.assertLess(float(dy_tb[gbd_mask].mean()), 0.55 * float(dy_tb[~gbd_mask].mean()))
        # Verify 78/22 PrNd split on LREE
        nd, pr = sh[:, cols.index('Nd')], sh[:, cols.index('Pr')]
        pr_ratio = pr / (nd + pr)
        self.assertAlmostEqual(float(pr_ratio.mean()), 0.22, delta=0.01)

    def test_pcb_archetypes_iman_conover_and_deduplication(self):
        n = 6000
        draws, _ = mm.draw_pcb_archetypes(self.lib, ('ITC', 'PE_HVS', 'BMS', 'MCU', 'VCC'), n, seed=1)
        for bc, d in draws.items():
            rho, _ = spearmanr(d['g_per_cm2'], d['assays']['Cu'])
            self.assertAlmostEqual(float(rho), 0.75, delta=0.04, msg=bc)
            self.assertLessEqual(float(sum(d['assays'].values()).max()), 0.75 + 1e-12, msg=bc)
        # Native Ta present on ITC/BMS/MCU/VCC (decoupled from DataCenters, B5); absent on 48V PE_HVS drives
        for bc in ('ITC', 'BMS', 'MCU', 'VCC'):
            self.assertIn('Ta', draws[bc]['assays'], msg=bc)
        self.assertNotIn('Ta', draws['PE_HVS']['assays'])
        # Explicit E51 & E38 deduplication on PE_HVS driver boards
        self.assertNotIn('Al', draws['PE_HVS']['assays'])
        self.assertNotIn('Ba', draws['PE_HVS']['assays'])
        self.assertNotIn('Ti', draws['PE_HVS']['assays'])
        # Non-deduplicated boards keep Al
        self.assertIn('Al', draws['ITC']['assays'])

    def test_sensor_mapping_and_cables_and_upstream(self):
        n = 2000
        sensors = mm.draw_sensor_types_native(self.lib, list(self.lib.sensor_mapping), n, seed=1)
        self.assertEqual(len(sensors), 18)
        for st, d in sensors.items():
            el_sum = sum(d['elements'].values(), np.zeros(n)) + d['semi_si11n_kg']
            self.assertTrue(np.all(el_sum <= d['mass_kg']), msg=st)
        self.assertGreater(float(sensors['CMOS image sensor']['semi_si11n_kg'].mean()), 0.0)
        self.assertGreater(float(sensors['laser diode array']['elements']['Ga'].mean()), 0.0)

        cables = mm.draw_cable_ratios_native(self.lib, n, seed=1)
        self.assertGreater(float(cables['four_conductor']['insulation_per_cu'].mean()), 0.3)
        self.assertGreater(float(cables['ethernet']['al_shield_per_cu'].mean()), 0.01)

        up = mm.draw_semiconductor_upstream(self.lib, n, seed=1)
        self.assertAlmostEqual(float(up['multipliers']['Si_11N'].mean()), 10.0, delta=0.2)
        self.assertAlmostEqual(float(up['multipliers']['Ga'].mean()), 7.2, delta=0.2)
        self.assertAlmostEqual(float(up['multipliers']['In'].mean()), 6.5, delta=0.2)

    def test_p1_3_global_epistemic_factors_preserve_bom_spread(self):
        import importlib.util
        from types import SimpleNamespace
        spec = importlib.util.spec_from_file_location('comp_p13', os.path.join(ROOT, '02_composition.py'))
        comp = importlib.util.module_from_spec(spec)
        sys.modules['comp_p13'] = comp
        spec.loader.exec_module(comp)

        n = 3000
        rng = mm.mc.child_rng(42, 'p13_test')
        magnets, _ = mm.draw_magnets_native(self.lib, ('SH',), n, seed=42)
        pcb, _ = mm.draw_pcb_archetypes(self.lib, ('ITC', 'PE_HVS', 'BMS'), n, seed=42)
        semi = mm.draw_semiconductor_upstream(self.lib, n, seed=42)
        dummy_shared = SimpleNamespace(
            wh_per_kg=mm.mc.skewed_triangular_draw(rng, 220.0, 260.0, 300.0, n),
            pcb_archetypes=pcb,
            semi_bom=semi['bom_kg'],
            ep_rotor_ndfeb=mm.mc.skewed_triangular_draw(rng, 0.25, 0.50, 0.75, n),
            ep_stator_cu=mm.mc.skewed_triangular_draw(rng, 0.23, 0.36, 0.45, n),
            ep_joint_al=mm.mc.skewed_triangular_draw(rng, 1.00, 1.39, 2.09, n),
            ep_frame_al=1.0 - mm.mc.skewed_triangular_draw(rng, 0.10, 0.20, 0.30, n),
            epistemic_diag={},
        )
        G, _ = comp._build_global_epistemic_factors(dummy_shared, magnets, n)
        el_idx = {e: i for i, e in enumerate(mm.ELEMENTS_38)}
        # Unit-mean normalization holds across every populated epistemic factor
        for u in range(3):
            for el in ('Cu', 'Al', 'Nd', 'Dy', 'Li'):
                self.assertAlmostEqual(float(G[:, u, el_idx[el]].mean()), 1.0, delta=0.01, msg=(u, el))
        # Rotor NdFeB, stator Cu, and joint/frame Al no longer collapse to constant 1.0 (std > 0.04)
        self.assertGreater(float(G[:, 1, el_idx['Nd']].std()), 0.18)
        self.assertGreater(float(G[:, 1, el_idx['Cu']].std()), 0.10)
        self.assertGreater(float(G[:, 1, el_idx['Al']].std()), 0.12)
        self.assertGreater(float(G[:, 0, el_idx['Al']].std()), 0.04)


if __name__ == '__main__':
    unittest.main()
