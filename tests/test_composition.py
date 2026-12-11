"""
Tests of 02_composition.py: what each robot type is made of, drawn at random (Monte Carlo).

**Copyright notice:** Copyright © 2026 Empa, Matthias Roesslein
**Licence:** CC BY 4.0, Creative Commons Attribution 4.0 International; the full text is in `LICENSE`
at the root of the repository.

Matthias, 2026-10-26: "I agree with the specification of 02_composition.py and 03_comparison.py and with the
recommendations a to g. Build it step by step, tests first, and test with few draws only." The specification is in
documentation/claude/HANDOVER.md; these tests are its points 12 and 13.

The tests draw the small workbook of tests/test_schemas.py (robot type 1: two parts and two materials; robot type 2: a
battery built from two cells), with its shared lists and element recipes, 2,000 times, into temporary folders: press
Run, nothing in the project is changed. A mean is compared with the triangle's mean within four standard errors, and a
frequency with its probability the same way; the seed is fixed, so a test that passes keeps passing.
"""

import contextlib
import csv
import importlib.util
import io
import math
import os
import sys
import tempfile
import unittest

import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
sys.path.insert(0, ROOT)
sys.path.insert(0, HERE)

import test_schemas as small  # noqa: E402  the small workbook, its shared lists and recipes; it loads 01 as `schemas`

_spec = importlib.util.spec_from_file_location('composition', os.path.join(ROOT, '02_composition.py'))
composition = importlib.util.module_from_spec(_spec)
sys.modules['composition'] = composition  # the dataclasses of 02 look their module up here while it loads
_spec.loader.exec_module(composition)

from src.params_schema import Params  # noqa: E402

DRAWS = 2000
# Robot type 1's two materials follow the small recipe 'Outer': its 'Iron part' 30 / 40 / 50 %, 'Inner' the rest.
RECIPE_ROWS = [(1, 'Aluminum alloys', 'Aluminium alloys', 'Outer', 'For the tests.'),
               (1, 'Copper conductors', 'Copper', 'Outer', 'For the tests.')]
# The energy per kg of the small cells, Wh/kg: Cell A 3.6 V × 2 Ah / 50 g, Cell B 3.6 V × 4 Ah / 90 g.
WH_PER_KG = (3.6 * 2 / 0.050, 3.6 * 4 / 0.090)
# The mass share of phosphorus in LiPF6, from the atomic masses of IUPAC 2024 (Li 6.94, P 30.974, F 18.998): the only
# compound of the small recipes that holds phosphorus, and only in the item 'Salt', which follows the cell's energy.
P_IN_LIPF6 = 30.974 / (6.94 + 30.974 + 6 * 18.998)
SALT = 0.1   # the mode of the item 'Salt' in the small 'Test recipe'
# The small register of the runs: two robots, neither taken apart (01's test register without its robot taken apart).
SMALL_REGISTER = [(1, 'Robot A', 34, 35, 36, '1', 'legs', '', ''), (2, 'Robot B', 59, 60, 61, '2', 'wheels', '', '')]


def triangle_mean(low: float, mode: float, high: float) -> float:
    """The mean of a triangular distribution."""
    return (low + mode + high) / 3


def triangle_sd(low: float, mode: float, high: float) -> float:
    """The standard deviation of a triangular distribution."""
    return math.sqrt((low * low + mode * mode + high * high - low * mode - low * high - mode * high) / 18)


class Drawn(unittest.TestCase):
    """Writes the small workbook, its shared lists and its element recipes into a temporary folder, and draws them."""

    def setUp(self):
        self.folder = tempfile.TemporaryDirectory()
        self.addCleanup(self.folder.cleanup)

    def write(self, battery=small.BATTERY, rows=RECIPE_ROWS, parts=None, materials=None, lists=None, splits=None,
              cells=None, changes=None, seed=1, recipe=None) -> Params:
        """The settings of a run on the small files, with every input and output in the temporary folder."""
        folder = self.folder.name
        params = Params()
        params.data.workbook = os.path.join(folder, 'small.xlsx')
        params.data.shared_lists = os.path.join(folder, 'lists.xlsx')
        params.data.element_recipes = os.path.join(folder, 'recipes.xlsx')
        params.composition.draws = DRAWS
        params.composition.seed = seed
        params.output.composition_dir = os.path.join(folder, 'consolidated')
        params.output.composition_figures_dir = os.path.join(folder, 'figures', 'composition')
        params.output.comparison_dir = os.path.join(folder, 'figures', 'comparison')
        small.build(params.data.workbook, changes)
        small.build_lists(params.data.shared_lists, parts, materials, lists, splits, battery)
        small.build_recipes(params.data.element_recipes, cells, recipe=recipe or small.RECIPE + small.NESTED,
                            rows=rows)
        # A small register without a robot taken apart: every robot type of the small workbook is drawn from it.
        params.data.register = os.path.join(folder, 'register.xlsx')
        small.build_register(params.data.register, rows=SMALL_REGISTER)
        return params

    def compose(self, **inputs) -> dict:
        """Each robot type of the small workbook drawn: its number -> its Composition."""
        params = self.write(**inputs)
        read = composition.read_inputs(params)
        self.assertEqual(composition.all_faults(read, params), [])
        return {c.number: composition.compose(c, read, params) for c in read.book.categories}

    def assertMean(self, draws, low, mode, high, msg=None):
        """The draws' mean within four standard errors of the triangle's mean, and every draw within its bounds."""
        self.assertAlmostEqual(draws.mean(), triangle_mean(low, mode, high),
                               delta=4 * triangle_sd(low, mode, high) / math.sqrt(len(draws)), msg=msg)
        self.assertGreaterEqual(draws.min(), low - 1e-12, msg)
        self.assertLessEqual(draws.max(), high + 1e-12, msg)


class TestDraws(Drawn):
    """Point 13: the same seed gives the same draws; the means agree with the triangles'; a discrete state is drawn
    about as often as its probability."""

    def test_the_same_seed_gives_the_same_draws(self):
        one, again, other = (self.compose(seed=seed) for seed in (7, 7, 8))
        for n in (1, 2):
            for table in composition.TABLES:
                np.testing.assert_array_equal(one[n].tables[table][1], again[n].tables[table][1])
            self.assertFalse(np.array_equal(one[n].column('total', 'Total'), other[n].column('total', 'Total')))

    def test_a_part_and_a_material_have_their_triangles_mean(self):
        one = self.compose()[1]
        self.assertMean(one.column('part_groups', 'Joint drives'), 2, 4, 6)
        self.assertMean(one.column('body_regions', 'Whole body'), 0.5, 1, 1.5)
        self.assertMean(one.column('materials', 'Aluminium alloys'), 2, 3, 4.5)

    def test_a_part_split_by_units_gives_each_region_its_units(self):
        # The knee actuator's two units, one in the legs and one in the torso: each region half of the part.
        parts = [(1, 4, 'Knee actuator', 'Joint drives', '', 'Legs 1; Torso 1', 2, 'Split.')] + small.PLACED_PARTS[1:]
        one = self.compose(parts=parts)[1]
        np.testing.assert_allclose(one.column('body_regions', 'Legs'), one.column('body_regions', 'Torso'), rtol=1e-12)
        np.testing.assert_allclose(one.column('body_regions', 'Legs') * 2, one.column('part_groups', 'Joint drives'),
                                   rtol=1e-12)
        self.assertEqual(composition.draw_faults(one), [])

    def test_every_build_is_drawn_about_equally_often(self):
        two = self.compose()[2]
        self.assertEqual(set(two.build), {0, 1})
        self.assertAlmostEqual((two.build == 0).mean(), 0.5, delta=4 * math.sqrt(0.25 / DRAWS))

    def test_an_alternative_is_drawn_about_as_often_as_its_probability(self):
        # The can of the small recipe is plain iron or nickel-plated, half and half: nickel only in a plated can.
        plated = self.compose()[2].column('elements', 'Ni') > 0
        self.assertAlmostEqual(plated.mean(), 0.5, delta=4 * math.sqrt(0.25 / DRAWS))

    def test_a_recipe_used_twice_is_drawn_once_in_each_draw(self):
        # Robot type 1's aluminium and copper both follow 'Outer'. Its iron share is one quantity, drawn once per draw,
        # so the iron of both over their kilograms is the triangle 30 / 40 / 50 % itself. Drawn for each row on its
        # own, it would be a weighted mean of two draws, with a standard deviation near 0.030 instead of 0.041.
        one = self.compose()[1]
        iron = one.column('recipe_elements', 'Fe') / (one.column('materials', 'Aluminium alloys')
                                                      + one.column('materials', 'Copper'))
        self.assertMean(iron, 0.3, 0.4, 0.5)
        self.assertAlmostEqual(iron.std(), triangle_sd(0.3, 0.4, 0.5), delta=0.003)


class TestSums(Drawn):
    """Point 12, in every draw: materials plus Not allocated equal the parts' sum; the elements of the recipes add up to
    the materials that have recipes, the elements of interest to the materials they come from (E19 point 3); cells plus
    rest equal the battery row; no mass below zero except Not allocated."""

    def test_every_draw_adds_up(self):
        for c in self.compose().values():
            self.assertEqual(composition.draw_faults(c), [], c.number)
            total = c.column('total', 'Total')
            for table in ('materials', 'part_groups', 'body_regions'):
                np.testing.assert_allclose(c.tables[table][1].sum(axis=1), total, rtol=1e-12, err_msg=table)
            np.testing.assert_allclose(c.tables['elements'][1].sum(axis=1), c.in_elements.sum(axis=1), rtol=1e-9)
            np.testing.assert_allclose(c.tables['recipe_elements'][1].sum(axis=1), c.in_recipes.sum(axis=1),
                                       rtol=1e-3)

    def test_a_draw_that_does_not_add_up_is_caught(self):
        # A check is only trusted once it has been seen to catch what it guards: each sum of point 12, broken in one
        # draw, and a mass below zero. A column by its place, or by its name.
        for robot, table, column, change, words in (
                (1, 'materials', 'Not allocated', 0.1,
                 'the materials and Not allocated do not add up to the parts in 1 draw'),
                (1, 'part_groups', 0, 0.1, 'the part groups do not add up to the parts in 1 draw'),
                (1, 'body_regions', 0, 0.1, 'the body regions do not add up to the parts in 1 draw'),
                (1, 'recipe_elements', 0, 0.1,
                 'the elements do not add up to the materials that have recipes in 1 draw'),
                (1, 'elements', 0, 0.1,
                 'the elements of interest do not add up to the materials they come from in 1 draw'),
                (2, 'battery', 'rest', 0.1, 'the cells and the rest do not add up to the battery row in 1 draw')):
            c = self.compose()[robot]
            if table == 'battery':
                c.battery[column][5] += change
            else:
                at = column if isinstance(column, int) else c.tables[table][0].index(column)
                c.tables[table][1][5, at] += change
            faults = composition.draw_faults(c)
            expected = f'robot type {robot}: {words}.'
            if table == 'elements':
                self.assertIn(expected, faults, table)
            else:
                self.assertEqual(faults, [expected], table)

    def test_a_material_not_its_element_whole_or_giving_more_than_it_is_caught(self):
        # E19 point 3: copper is its copper whole; the battery cells never give more elements of interest than they
        # weigh. Each broken in one draw, Not allocated taking the difference so that the materials still add up to
        # the parts. (The aluminium alloys were their aluminium whole until E24, 2026-11-02.)
        one = self.compose()[1]
        columns, kg = one.tables['materials']
        kg[5, columns.index('Copper')] += 0.1
        kg[5, columns.index(composition.NOT_ALLOCATED)] -= 0.1
        self.assertEqual(composition.draw_faults(one),
                         ['robot type 1: Copper is not its element Cu whole in 1 draw.'])
        two = self.compose()[2]
        columns, kg = two.tables['materials']
        cells, rest = columns.index('Battery cells'), columns.index(composition.NOT_ALLOCATED)
        less = kg[5, cells] - 0.5 * two.in_elements[5, cells]
        kg[5, cells] -= less
        kg[5, rest] += less
        self.assertEqual(composition.draw_faults(two),
                         ['robot type 2: the elements of interest of Battery cells are more than it in 1 draw.'])
        one = self.compose()[1]
        one.tables['part_groups'][1][5, 0] *= -1
        one.tables['part_groups'][1][5, 1] -= 2 * one.tables['part_groups'][1][5, 0]
        self.assertEqual(composition.draw_faults(one), ['robot type 1: Joint drives is below zero in 1 draw.'])

    def test_below_zero_where_a_remainder_is_below_zero_is_reported_not_stopped(self):
        # Matthias, 2026-11-02: "A, as recommended" (EVIDENCE.md E21): in a draw where a remainder of the robot drawn
        # (its frame, a weighed pack's housing, a joint's structure) is below zero, a part group, body region, material
        # or element below zero is reported, not a fault (CLAUDE.md §7: a remainder below zero keeps its negative
        # draws, which show a fault); below zero in any other draw still stops 02.
        one = self.compose()[1]
        groups = one.tables['part_groups'][1]
        for k in (5, 6):
            groups[k, 0] *= -1
            groups[k, 1] -= 2 * groups[k, 0]
        one.remainder_below = np.zeros(len(groups), dtype=bool)
        one.remainder_below[5] = True
        self.assertEqual(composition.draw_faults(one), ['robot type 1: Joint drives is below zero in 1 draw.'])
        self.assertEqual(composition.remainder_reports(one),
                         [f'the part group Joint drives is below zero in 1 draw ({100 / len(groups):.2g} % of the '
                          'draws), where a remainder of the robot drawn is below zero'])
        one.remainder_below[6] = True
        self.assertEqual(composition.draw_faults(one), [])
        self.assertEqual(len(composition.remainder_reports(one)), 1)

    def test_a_type_of_the_workbook_has_no_remainder_to_excuse(self):
        for c in self.compose().values():
            self.assertIsNone(c.remainder_below)
            self.assertEqual(composition.remainder_reports(c), [])

    def test_the_cells_and_the_rest_add_up_to_the_battery_row(self):
        two = self.compose()[2]
        np.testing.assert_allclose(two.battery['cells'] + two.battery['rest'], two.battery['row'], rtol=1e-12)
        # Cell A: 10 in series × 2 in parallel × 50 g = 1.0 kg; Cell B: 10 × 1 × 90 g = 0.9 kg.
        np.testing.assert_allclose(two.battery['cells'], np.where(two.build == 0, 1.0, 0.9), rtol=1e-12)
        np.testing.assert_allclose(two.column('materials', 'Battery cells'), two.battery['cells'], rtol=1e-12)
        self.assertMean(two.battery['row'], 3, 4, 5)
        # The rest goes to Not allocated; the battery is the robot's one part (4 / 6 / 8 kg) and its one material.
        np.testing.assert_allclose(two.column('materials', 'Not allocated'),
                                   two.column('total', 'Total') - two.battery['cells'], rtol=1e-12)

    def test_not_allocated_may_fall_below_zero_and_is_reported(self):
        # Robot type 1: the parts 2.5 / 5 / 7.5 kg and the materials 3 / 5 / 7.5 kg, drawn independently, so the
        # materials exceed the parts in about half of the draws (recommendation b).
        one = self.compose()[1]
        below = one.column('materials', 'Not allocated') < 0
        self.assertGreater(below.mean(), 0.2)
        row = next(r for r in composition.summary(one) if r['Name'] == composition.NOT_ALLOCATED)
        self.assertAlmostEqual(row['Draws below zero (%)'], below.mean() * 100)
        for table in ('materials', 'elements', 'part_groups', 'body_regions'):
            columns, array = one.tables[table]
            kept = [i for i, name in enumerate(columns) if name != composition.NOT_ALLOCATED]
            self.assertGreaterEqual(array[:, kept].min(), 0, table)


class TestBattery(Drawn):
    """The battery as cells (E1.7j, E1.7k) and the NMC cell's parts that follow its energy per kg (E1.7i)."""

    def test_the_cells_follow_the_drawn_build_and_its_energy(self):
        # The salt follows the energy: its share is its mode × the drawn cell's Wh/kg over the mode of the NMC cells.
        two = self.compose()[2]
        f = np.where(two.build == 0, WH_PER_KG[0], WH_PER_KG[1]) / Params().composition.nmc_wh_per_kg_mode
        np.testing.assert_allclose(two.column('recipe_elements', 'P'), two.battery['cells'] * SALT * f * P_IN_LIPF6,
                                   rtol=1e-9)

    def test_a_kept_battery_follows_its_recipe_with_the_energy_drawn(self):
        # Recommendation f: where the battery row is kept, the energy per kg is drawn from the NMC triangle.
        two = self.compose(battery=[small.battery_row('Kept', 'Test recipe')])[2]
        self.assertIsNone(two.build)
        row = two.column('materials', 'Battery cells')
        self.assertMean(row, 3, 4, 5)
        settings = Params().composition
        low, mode, high = settings.nmc_wh_per_kg_min, settings.nmc_wh_per_kg_mode, settings.nmc_wh_per_kg_max
        self.assertMean(two.column('recipe_elements', 'P') / (row * SALT * P_IN_LIPF6) * mode, low, mode, high)
        np.testing.assert_allclose(two.column('materials', 'Not allocated'), two.column('total', 'Total') - row,
                                   rtol=1e-12)

    def test_a_rest_split_among_materials_adds_back_to_the_row(self):
        rest = [small.battery_row('Rest', 'Copper', share=(0.1, 0.2, 0.3)),
                small.battery_row('Rest', 'Aluminium alloys', remainder='Yes')]
        two = self.compose(battery=small.BATTERY[:2] + rest, rows=None)[2]
        copper, aluminium = two.column('materials', 'Copper'), two.column('materials', 'Aluminium alloys')
        np.testing.assert_allclose(copper + aluminium, two.battery['row'] - two.battery['cells'], rtol=1e-12)
        self.assertMean(copper / (copper + aluminium), 0.1, 0.2, 0.3)
        self.assertGreater(aluminium.min(), 0)


class TestSplits(Drawn):
    """A material name split by an estimate (sheet Splits): robot type 1's 'Copper conductors' (1 / 2 / 3 kg) into
    electronics (10 / 20 / 30 %) and copper as the remainder."""

    def test_a_split_adds_back_to_its_row(self):
        one = self.compose(lists=small.TestSplits.LISTS, materials=small.TestSplits.MATERIALS,
                           splits=small.TestSplits.SPLIT, rows=None)[1]
        electronics, copper = one.column('materials', 'Boards and components'), one.column('materials', 'Copper')
        self.assertMean(electronics + copper, 1, 2, 3)
        self.assertMean(electronics / (electronics + copper), 0.1, 0.2, 0.3)


class TestRecipes(Drawn):
    """Which materials are in the elements, and where an item that follows the energy may sit."""

    def test_materials_without_a_recipe_are_named(self):
        # Point 9: without the sheet Rows, robot type 1's materials have no recipe; their kilograms are drawn, their
        # elements by a recipe are not. Copper and the aluminium alloys are still their element whole (EVIDENCE.md E19
        # point 3), which needs no recipe, and the summary says so; the battery cells give their lithium and nickel.
        drawn = self.compose(rows=None)
        one = drawn[1]
        rows = {r['Name']: r for r in composition.summary(one) if r['Kind'] == 'Material'}
        self.assertEqual((rows['Aluminium alloys']['In the elements'], rows['Copper']['In the elements']),
                         ('Yes', 'Yes'))
        self.assertEqual(one.tables['recipe_elements'][1].sum(), 0)
        np.testing.assert_allclose(one.column('elements', 'Al'), one.column('materials', 'Aluminium alloys'), rtol=1e-12)
        rows = {r['Name']: r for r in composition.summary(drawn[2]) if r['Kind'] == 'Material'}
        self.assertEqual(rows['Battery cells']['In the elements'], 'Partly')
        self.assertEqual(rows[composition.NOT_ALLOCATED]['In the elements'], 'No')

    def test_a_cell_recipe_that_follows_the_energy_of_cells_other_than_nmc_stops(self):
        cells = [small.CELLS[0], ('Cell B', 'LFP') + small.CELLS[1][2:]]
        params = self.write(cells=cells)
        faults = composition.all_faults(composition.read_inputs(params), params)
        self.assertEqual(len(faults), 1, [f.text for f in faults])
        self.assertIn("Cell B: its recipe 'Test recipe' follows the energy per kg of NMC/NCMA cells", faults[0].text)

    def test_a_row_whose_recipe_follows_the_energy_stops(self):
        params = self.write(rows=[(1, 'Copper conductors', 'Copper', 'Test recipe', '')])
        faults = composition.all_faults(composition.read_inputs(params), params)
        self.assertEqual(len(faults), 1, [f.text for f in faults])
        self.assertIn("'Test recipe' follows the energy of a cell", faults[0].text)


class TestOneRunAtATime(Drawn):
    """One run of 02 at a time (Matthias, 2026-11-15, after two runs of 02, one in a terminal and one in Positron's
    console, wrote into the same staging folders and the second stopped on a file the first had moved: "Damit these are
    bugs!!!"): while a run of 02 is going, a second stops before it touches anything and says so; the mark of a run
    whose process is gone (killed) does not stop the next; the mark goes when the run ends."""

    @staticmethod
    def mark_of(params) -> str:
        return composition.run_mark(params)

    def test_a_second_run_stops_while_one_is_going(self):
        import subprocess
        params = self.write()
        other = subprocess.Popen([sys.executable, '-c', 'import time; time.sleep(60)'])   # the run going: a Python
        try:
            with open(self.mark_of(params), 'w', encoding='utf-8') as file:
                file.write(f'{other.pid} 2026-11-15 09:00:00')
            staging = composition.absolute(params.output.composition_dir).rstrip(os.sep) + '.writing'
            os.makedirs(staging)
            with open(os.path.join(staging, 'its_file.txt'), 'w', encoding='utf-8') as file:
                file.write('written by the run going')
            said = io.StringIO()
            with contextlib.redirect_stderr(said), contextlib.redirect_stdout(io.StringIO()):
                self.assertEqual(composition.run(params), 1)
            self.assertIn(f'02 is already running (process {other.pid}', said.getvalue())
            with open(os.path.join(staging, 'its_file.txt'), encoding='utf-8') as file:   # its files untouched
                self.assertEqual(file.read(), 'written by the run going')
            self.assertFalse(os.path.exists(os.path.join(params.output.composition_dir, '1_small')))
            self.assertTrue(os.path.exists(self.mark_of(params)))          # the mark of the run going kept
        finally:
            other.kill()
            other.wait()

    def test_the_mark_of_a_run_gone_does_not_stop_the_next(self):
        import subprocess
        params = self.write()
        gone = subprocess.Popen([sys.executable, '-c', 'pass'])
        gone.wait()                                                         # its process has ended
        with open(self.mark_of(params), 'w', encoding='utf-8') as file:
            file.write(f'{gone.pid} 2026-11-15 09:00:00')
        with contextlib.redirect_stdout(io.StringIO()), contextlib.redirect_stderr(io.StringIO()):
            self.assertEqual(composition.run(params), 0)
        self.assertTrue(os.path.exists(os.path.join(params.output.composition_dir, '1_small', 'materials.npy')))
        self.assertFalse(os.path.exists(self.mark_of(params)))

    def test_the_mark_goes_when_the_run_ends(self):
        params = self.write()
        with contextlib.redirect_stdout(io.StringIO()), contextlib.redirect_stderr(io.StringIO()):
            self.assertEqual(composition.run(params), 0)
        self.assertFalse(os.path.exists(self.mark_of(params)))


class TestRun(Drawn):
    """Point 10, 11 and 16: 02 run as by pressing Run, on the small files."""

    def test_each_robot_type_is_written_as_its_draws(self):
        params = self.write()
        self.assertEqual(composition.run(params), 0)
        for folder in ('1_small', '2_large'):
            path = os.path.join(params.output.composition_dir, folder)
            arrays = {}
            for table in composition.TABLES:
                arrays[table] = np.load(os.path.join(path, f'{table}.npy'))
                with open(os.path.join(path, f'{table}.txt'), encoding='utf-8') as file:
                    columns = file.read().splitlines()
                self.assertEqual(arrays[table].dtype, np.float32, table)
                self.assertEqual(arrays[table].shape, (DRAWS, len(columns)), table)
            # Row i is the same draw in every array.
            for table in ('materials', 'part_groups', 'body_regions'):
                np.testing.assert_allclose(arrays[table].sum(axis=1), arrays['total'][:, 0], rtol=1e-5)
            with open(os.path.join(path, 'summary.csv'), encoding='utf-8', newline='') as file:
                rows = list(csv.DictReader(file))
            self.assertEqual(rows[0].keys(), set(composition.SUMMARY_HEADINGS))
            self.assertEqual({r['Kind'] for r in rows}, {'Material', 'Element', 'Copper'})   # Copper since E25
            self.assertTrue(os.path.exists(os.path.join(path, 'summary.xlsx')))

    def test_a_page_is_drawn_for_each_robot_type_the_setting_names(self):
        # Point 14: kg by material and kg by element, each with its 95 % interval; since 2026-10-29 only for the robot
        # types of `output.robot_types_with_pages` (Matthias: "Type 1 only"), the draws of all of them written.
        params = self.write()
        params.output.robot_types_with_pages = (1,)
        self.assertEqual(composition.run(params), 0)
        figures = params.output.composition_figures_dir
        self.assertGreater(os.path.getsize(os.path.join(figures, '1_small.png')), 0)
        self.assertFalse(os.path.exists(os.path.join(figures, '2_large.png')))
        self.assertTrue(os.path.exists(os.path.join(params.output.composition_dir, '2_large', 'materials.npy')))
        params.output.robot_types_with_pages = (1, 2)
        self.assertEqual(composition.run(params), 0)
        for name in ('1_small.png', '2_large.png'):
            self.assertGreater(os.path.getsize(os.path.join(figures, name)), 0)

    def test_its_steps_are_said_as_they_happen_with_their_times(self):
        # Matthias, 2026-10-30: "Information on the working of 02 is poor", "Yes, build them" (points 1 to 7): each step
        # said when it begins and its time when it ends, in the order they run, and the whole run's time last.
        params = self.write()
        out = io.StringIO()
        with contextlib.redirect_stdout(out):
            self.assertEqual(composition.run(params), 0)
        lines = out.getvalue().splitlines()
        # Since 2026-11-13 one robot type after another, each checked as it is drawn (02's MEMORY), then the draws of
        # every type written and moved into the output folders.
        steps = ('Reading the inputs', '  read in ', 'Checking every input', '  no fault, in ', 'Robot type 1: drawing',
                 '  done in ', 'Robot type 1: checking that its draws add up', '  they add up, in ',
                 'Robot type 2: drawing', 'Robot type 2: checking that its draws add up',
                 'Robot type 1: writing its draws', 'Robot type 2: writing its draws',
                 'Moving what is written into the output folders', '02 done in ')
        found = [next((k for k, line in enumerate(lines) if line.startswith(step)), None) for step in steps]
        self.assertNotIn(None, found, dict(zip(steps, found)))
        self.assertEqual(found, sorted(found), lines)
        self.assertRegex(lines[-1], r'^02 done in [0-9.]+ s\.$')

    def test_a_fault_says_when_02_stopped(self):
        params = self.write(changes={(5, 'Evidence'): 'Measured'})
        err = io.StringIO()
        with contextlib.redirect_stdout(io.StringIO()), contextlib.redirect_stderr(err):
            self.assertEqual(composition.run(params), 1)
        self.assertRegex(err.getvalue().splitlines()[-1], r'^02 stopped after [0-9.]+ s: nothing is written\.$')

    def test_a_time_in_plain_words(self):
        self.assertEqual([composition.duration(s) for s in (0.44, 12.3, 220, 3725)],
                         ['0.4 s', '12 s', '3 min 40 s', '1 h 2 min'])

    def test_small_masses_keep_three_significant_figures(self):
        # An element of a few grams or less must not be printed as 0 kg.
        values = (104.04, 11.97, 6.114, 0.04789, 0.15, 0.4599996, 0.014, 0.000474, 0.0000474, -0.0312, 0)
        self.assertEqual([composition.mass(value) for value in values],
                         ['104', '12.0', '6.11', '0.0479', '0.150', '0.460', '0.0140', '0.000474', '0.0000474',
                          '-0.0312', '0'])

    def test_every_element_has_its_plain_name(self):
        # Every element the recipes can name (01's atomic masses) is written in plain words on the pages.
        for symbol in composition.schemas.ATOMIC_MASS:
            self.assertIn(symbol, composition.ELEMENT_NAMES, symbol)

    def test_a_fault_stops_before_anything_is_written(self):
        params = self.write(changes={(5, 'Evidence'): 'Measured'})
        self.assertEqual(composition.run(params), 1)
        self.assertFalse(os.path.exists(params.output.composition_dir))
        self.assertFalse(os.path.exists(params.output.composition_figures_dir))

    def test_a_register_without_its_sheet_type_1_stops_before_anything_is_written(self):
        # 02 draws robot type 1 over the robots of the register's sheet Type 1 (Matthias, 2026-10-29); without it,
        # nothing is drawn: a robot taken apart (Robot A) that no sheet of its types lists stops it (since 2026-10-30).
        params = self.write()
        taken = [(1, 'Robot A', 34, 35, 36, '1', 'legs', '', 'Unitree G1')] + SMALL_REGISTER[1:]
        small.build_register(params.data.register, rows=taken, without_type_one=True)
        self.assertEqual(composition.run(params), 1)
        self.assertFalse(os.path.exists(params.output.composition_dir))

    def test_a_sheet_type_1_that_misses_a_robot_of_type_1_stops_before_anything_is_written(self):
        params = self.write()
        small.build_register(params.data.register, rows=SMALL_REGISTER, type_one=[])
        self.assertEqual(composition.run(params), 1)
        self.assertFalse(os.path.exists(params.output.composition_dir))


if __name__ == '__main__':
    unittest.main()


class TestZeroNotInDistribution(unittest.TestCase):
    """Matthias, 2026-11-01: "It can not be that median is 0. If a value is 0 then it is NOT part of the distribution",
    "Check for all with 0 values. There needs to be a rule" (CLAUDE.md §7, "A 0 is not part of a distribution"): every
    statistic of 02 and 03 over the draws that are not 0, with the share of the draws that hold it; a remainder below
    zero keeps its negative draws; a quantity 0 in every draw has none."""

    def test_the_statistics_leave_out_the_zeros(self):
        s = composition.statistics_of(np.array([0.0, 0.0, 1.0, 2.0, 3.0]))
        self.assertEqual((s['Mean (kg)'], s['Median (kg)']), (2.0, 2.0))
        self.assertEqual((s['2.5 % (kg)'], s['97.5 % (kg)']), tuple(np.percentile([1.0, 2.0, 3.0], [2.5, 97.5])))
        self.assertEqual(s['Held in (% of the draws)'], 60.0)
        self.assertIn('Held in (% of the draws)', composition.SUMMARY_HEADINGS)

    def test_a_remainder_below_zero_keeps_its_negative_draws(self):
        s = composition.statistics_of(np.array([-1.0, 0.0, 2.0, 5.0]))
        self.assertEqual(s['Mean (kg)'], 2.0)
        self.assertEqual(s['Held in (% of the draws)'], 75.0)
        self.assertEqual(s['Draws below zero (%)'], 25.0)   # a share of all the draws, as before

    def test_a_quantity_0_in_every_draw_has_no_statistics(self):
        s = composition.statistics_of(np.zeros(4))
        self.assertEqual([s[h] for h in ('Mean (kg)', 'Median (kg)', '2.5 % (kg)', '97.5 % (kg)')], [None] * 4)
        self.assertEqual(s['Held in (% of the draws)'], 0.0)

    def test_a_page_row_held_in_some_draws_says_so_and_is_drawn_over_those_draws(self):
        held = np.r_[np.zeros(60), np.linspace(1.0, 3.0, 40)]          # held in 40 % of the draws
        rows = [('Held in some', held), ('Held in all', np.linspace(1.0, 2.0, 100)), ('Never', np.zeros(100))]
        figure, page = composition.schemas.new_page(composition.PAGE_WIDTH, 4)
        composition.interval_chart(figure, page, 4, composition.MARGIN, 0.3, 'Title', 'What', rows)
        texts = [t.get_text() for t in page.texts]
        composition.plt.close(figure)
        self.assertIn(composition.mass(2.0), texts)                    # its mean over the 40 draws, not 0.8
        self.assertIn('40 %', texts)
        self.assertEqual(texts.count('40 %'), 1)                       # nothing written for the row held in all
        self.assertIn('–', texts)
        self.assertNotIn(composition.mass(0.8), texts)


class TestRecipeFamiliesOfEveryType(unittest.TestCase):
    """Every robot type drawn part by part names the recipes of its aluminium, plastics and magnesium in the project's
    element recipes (RECIPE_FAMILY; types 5 and 6 since 2026-11-01, EVIDENCE.md E16.6, type 5's magnesium type 3's)."""

    def test_each_family_has_its_row(self):
        params = Params()
        path = os.path.join(ROOT, params.data.element_recipes)
        if not os.path.exists(path):
            raise unittest.SkipTest('the element recipes are not on disk')
        recipes = small.schemas.read_element_recipes(path)
        rows = {(r.robot, r.family, r.shared) for r in recipes.rows}
        self.assertEqual(sorted(composition.RECIPE_FAMILY), [1, 2, 3, 4, 5, 6])
        for robot_type, families in composition.RECIPE_FAMILY.items():
            for shared, family in families.items():
                self.assertIn(composition.recipe_key(robot_type, shared, family), rows, msg=(robot_type, shared))
        self.assertEqual(composition.recipe_key(5, 'Magnesium alloys', (3, 'Magnesium alloys')),
                         (3, 'Magnesium alloys', 'Magnesium alloys'))


# --- Harmonized 38-element scope (R4 Option A: 31 shared with DataCenters + 5 DC-only + Mg + V) ---
E19_INTEREST = composition.mm.ELEMENTS_38


class TestElementsOfInterest(Drawn):
    """EVIDENCE.md E19 point 3: copper, nickel and the aluminium, magnesium and titanium alloys each their element whole;
    the battery cells their Li, Ni, Co and Mn and the Cu and Al of their foils and tabs; steel, plastics and the rest no
    element. The small workbook: robot type 1's aluminium and copper (following 'Outer', iron and carbon by the recipe),
    robot type 2's battery cells ('Test recipe': a can of iron or nickel-plated steel, LiPF6, carbon)."""

    def test_only_elements_of_interest(self):
        for c in self.compose().values():
            self.assertTrue(set(c.tables['elements'][0]) <= set(E19_INTEREST), c.tables['elements'][0])
            self.assertEqual(composition.draw_faults(c), [], c.number)

    def test_a_whole_material_is_its_element(self):
        # Copper its copper whole. The aluminium alloys since E24 (Matthias, 2026-11-02: "I need both alloy mass and
        # then also the Al mass", "Yes do it as writen in A") the aluminium their recipe holds: the small recipe 'Outer'
        # holds none, so no Al; the alloys keep their whole mass as a material.
        one = self.compose()[1]
        self.assertFalse(one.column('elements', 'Al').any() if 'Al' in one.tables['elements'][0] else False)
        self.assertTrue(one.column('materials', 'Aluminium alloys').all())
        np.testing.assert_allclose(one.column('elements', 'Cu'), one.column('materials', 'Copper'), rtol=1e-12)
        self.assertNotIn('Fe', one.tables['elements'][0])
        # Their recipe's elements are still drawn (the recipes add up), but not declared.
        self.assertTrue(one.column('recipe_elements', 'Fe').min() > 0)

    def test_the_battery_cells_give_their_lithium_and_nickel(self):
        two = self.compose()[2]
        np.testing.assert_allclose(two.column('elements', 'Li'), two.column('recipe_elements', 'Li'), rtol=1e-12)
        np.testing.assert_allclose(two.column('elements', 'Ni'), two.column('recipe_elements', 'Ni'), rtol=1e-12)
        np.testing.assert_allclose(two.column('elements', 'P'), two.column('recipe_elements', 'P'), rtol=1e-12)
        for left in ('Fe', 'C', 'F'):
            self.assertNotIn(left, two.tables['elements'][0])

    def test_the_summary_and_the_draws_say_so(self):
        params = self.write()
        self.assertEqual(composition.run(params), 0)
        drawn = self.compose()
        rows = {r['Name']: r for r in composition.summary(drawn[1]) if r['Kind'] == 'Material'}
        # The aluminium alloys give the aluminium their recipe holds (E24): the small recipe 'Outer' holds none.
        self.assertEqual((rows['Aluminium alloys']['In the elements'], rows['Copper']['In the elements']),
                         ('No', 'Yes'))
        rows = {r['Name']: r for r in composition.summary(drawn[2]) if r['Kind'] == 'Material'}
        self.assertEqual(rows['Battery cells']['In the elements'], 'Partly')
        with open(os.path.join(params.output.composition_dir, '1_small', 'elements.txt'), encoding='utf-8') as file:
            self.assertTrue(set(file.read().splitlines()) <= set(E19_INTEREST))


class TestCopperSplitOfTheWorkbook(Drawn):
    """EVIDENCE.md E25: a robot type of the workbook writes its copper too: recycled as copper (the element Cu), fixed in
    alloys, and the inflow, adding up in every draw."""

    def test_the_copper_table(self):
        for c in self.compose().values():
            columns, draws = c.tables['copper']
            self.assertEqual(columns, list(composition.COPPER_COLUMNS))
            recycled = c.column('elements', 'Cu') if 'Cu' in c.tables['elements'][0] else np.zeros(len(draws))
            np.testing.assert_allclose(draws[:, 0], recycled, rtol=1e-12)
            np.testing.assert_allclose(draws[:, 0] + draws[:, 1], draws[:, 2], rtol=1e-12)
            self.assertEqual(composition.draw_faults(c), [], c.number)

    def test_it_is_written(self):
        params = self.write()
        self.assertEqual(composition.run(params), 0)
        folder = os.path.join(params.output.composition_dir, '1_small')
        with open(os.path.join(folder, 'copper.txt'), encoding='utf-8') as file:
            self.assertEqual(file.read().splitlines(), list(composition.COPPER_COLUMNS))
        self.assertEqual(np.load(os.path.join(folder, 'copper.npy')).shape[1], 3)
