"""
Tests of 00_parameters.py and the settings in src/params_schema.py.

**Copyright notice:** Copyright © 2026 Empa, Matthias Roesslein
**Licence:** CC BY 4.0, Creative Commons Attribution 4.0 International; the full text is in `LICENSE`
at the root of the repository.

The settings as written must pass their own checks, a setting that cannot be used must stop with a
ParameterError, and the register must list every setting. Press Run: the register is written into a
temporary folder, nothing in the project is changed.
"""

import os
import sys
import tempfile
import unittest

import pandas as pd

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, ROOT)

from src.params_io import reference, save  # noqa: E402
from src.params_schema import ParameterError, Params, current, flatten, validate  # noqa: E402

# Every setting the project has; a new one must be added here, so that its arrival is a decision.
KEYS = {
    'data.workbook', 'data.taxonomy_sheet', 'data.components_sheet', 'data.materials_sheet',
    'data.sources_dir', 'data.shared_lists', 'data.element_recipes', 'data.parts_taken_apart',
    'data.humanoid_guide', 'data.register', 'data.rawclic_materials', 'data.element_reference',
    'data.usgs_commodities', 'data.data_center_stock_and_flow_source', 'data.data_center_draws_dir',
    'checks.tolerance_kg',
    'composition.draws', 'composition.seed', 'composition.nmc_wh_per_kg_min', 'composition.nmc_wh_per_kg_mode',
    'composition.nmc_wh_per_kg_max', 'composition.type_one_lowest_kg', 'composition.outliers',
    'composition.min_robot_mass_kg', 'composition.max_standard_mass_kg', 'composition.fleet_dirichlet_concentration',
    'composition.gbd_adoption_share', 'composition.pcb_iman_conover_rho', 'composition.braked_joint_probability',
    'composition.log_triangular_span_threshold',
    'stock_and_flow.robots', 'stock_and_flow.robot_lifetime_years', 'stock_and_flow.lifetime_factor',
    'stock_and_flow.hours_a_day', 'stock_and_flow.joint_life_hours', 'stock_and_flow.battery_cycles_to_80',
    'stock_and_flow.lfp_cycles_to_80', 'stock_and_flow.battery_replaced_below', 'stock_and_flow.runtime_2025_hours',
    'stock_and_flow.research_share', 'stock_and_flow.type_share_spread', 'stock_and_flow.operating_power_w',
    'stock_and_flow.duty_hours_by_type', 'stock_and_flow.charge_time_hours', 'stock_and_flow.pack_buffer_factor',
    'stock_and_flow.battery_wh_per_kg_2040', 'stock_and_flow.lightweighting_realization',
    'stock_and_flow.weibull_shape', 'stock_and_flow.eol_collection_b2b', 'stock_and_flow.eol_collection_dispersed',
    'stock_and_flow.growth_ar1_rho', 'stock_and_flow.growth_ar1_sigma', 'stock_and_flow.macro_dc_robot_rho',
    'stock_and_flow.usgs_reference_year',
    'output.schemas_dir', 'output.composition_dir', 'output.composition_figures_dir', 'output.comparison_dir',
    'output.parts_dir', 'output.parts_figures_dir', 'output.robot_types_with_pages',
    'output.stock_and_flow_dir', 'output.stock_and_flow_figures_dir', 'output.combined_dir',
    'output.combined_figures_dir', 'output.dpi', 'output.font', 'output.font_folder', 'output.figures_only',
}


class TestSettings(unittest.TestCase):

    def test_the_settings_as_written_are_valid(self):
        self.assertIsInstance(current(), Params)

    def test_every_setting_is_listed_with_a_description(self):
        rows = flatten(current())
        self.assertEqual({key for _, _, key, _ in rows}, KEYS)
        for name, description, key, _ in rows:
            self.assertTrue(description.strip(), f'{key} has no description')

    def test_a_setting_that_cannot_be_used_stops(self):
        for section, name, value in (('data', 'workbook', 'workbook.csv'),
                                     ('data', 'shared_lists', 'lists.csv'),
                                     ('data', 'element_recipes', 'recipes.csv'),
                                     ('data', 'parts_taken_apart', 'apart.csv'),
                                     ('data', 'rawclic_materials', 'rawclic.csv'),
                                     ('data', 'element_reference', 'ref.csv'),
                                     ('data', 'usgs_commodities', 'usgs.xlsx'),
                                     ('data', 'data_center_stock_and_flow_source', 'relative/draws.csv'),
                                     ('composition', 'fleet_dirichlet_concentration', 0.0),
                                     ('composition', 'pcb_iman_conover_rho', 1.2),
                                     ('composition', 'gbd_adoption_share', (0.8, 0.5, 0.9)),
                                     ('stock_and_flow', 'usgs_reference_year', 1990),
                                     ('stock_and_flow', 'growth_ar1_rho', 1.0),
                                     ('output', 'figures_only', 'yes'),
                                     ('output', 'parts_dir', ' '),
                                     ('data', 'components_sheet', ' '),
                                     ('data', 'materials_sheet', ''),
                                     ('checks', 'tolerance_kg', 0),
                                     ('checks', 'tolerance_kg', 0.08),
                                     ('composition', 'draws', 50),
                                     ('composition', 'draws', 2_000_000),
                                     ('composition', 'seed', -1),
                                     ('composition', 'nmc_wh_per_kg_mode', 300.0),
                                     ('composition', 'outliers', 208),
                                     ('composition', 'outliers', (208,)),
                                     ('composition', 'outliers', (('208', 'a reason'),)),
                                     ('composition', 'outliers', ((0, 'a reason'),)),
                                     ('composition', 'outliers', ((208, ' '),)),
                                     ('composition', 'outliers', ((208, 'a reason'), (208, 'another'))),
                                     ('output', 'composition_dir', ' '),
                                     ('output', 'dpi', 10),
                                     ('output', 'robot_types_with_pages', ()),
                                     ('output', 'robot_types_with_pages', (1, 1)),
                                     ('output', 'robot_types_with_pages', (7,)),
                                     ('output', 'robot_types_with_pages', 1)):
            params = Params()
            setattr(getattr(params, section), name, value)
            with self.assertRaises(ParameterError, msg=f'{section}.{name} = {value!r}'):
                validate(params)

    def test_the_neo1_the_one_outlier(self):
        # Matthias, 2026-11-04: "Ok it is neo. It should be out. Mark it as outlier."; 2026-11-05, "Yes, 3 to 5"
        # (EVIDENCE.md E30 point 3): one setting, the register number and the reason in his words; Neo1 only (point 6).
        self.assertEqual(current().composition.outliers, ((208, 'built as a few, never in large numbers'),))
        params = Params()
        params.composition.outliers = ()   # none left out: a valid setting
        validate(params)


class TestRegister(unittest.TestCase):

    def test_the_register_holds_every_setting(self):
        params = current()
        with tempfile.TemporaryDirectory() as folder:
            path = os.path.join(folder, 'params.xlsx')
            save(params, path)
            frame = pd.read_excel(path)
        self.assertEqual(set(frame['key']), KEYS)

    def test_the_markdown_reference_names_every_setting(self):
        text = reference(current())
        for key in KEYS:
            self.assertIn(f'`{key}`', text)


if __name__ == '__main__':
    unittest.main()
