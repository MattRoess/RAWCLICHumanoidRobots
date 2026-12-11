"""
Tests of 01_schemas.py, the schema of each category of humanoid robot.

**Copyright notice:** Copyright © 2026 Empa, Matthias Roesslein
**Licence:** CC BY 4.0, Creative Commons Attribution 4.0 International; the full text is in `LICENSE`
at the root of the repository.

Matthias, 2026-10-26: "Draw a repective schema and the we will go through and do separate code for each
of the different categories."

Most tests build a small workbook of their own, in the layout of
data/raw/humanoid_robots_2040_workbook.xlsx (two categories, three parts), break one thing in it and
check that 01 reports exactly that fault: a check is only trusted once it has been seen to catch what it
guards. One test reads the real workbook and is skipped without it. Everything is written into temporary
folders: press Run, nothing in the project is changed.
"""

import glob
import importlib.util
import os
import re
import sys
import tempfile
import types
import unittest

from openpyxl import Workbook, load_workbook
from openpyxl.styles import PatternFill

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, ROOT)
_spec = importlib.util.spec_from_file_location('schemas', os.path.join(ROOT, '01_schemas.py'))
schemas = importlib.util.module_from_spec(_spec)
sys.modules['schemas'] = schemas  # the dataclasses of 01 look their module up here while it loads
_spec.loader.exec_module(schemas)

from src.params_schema import Params, absolute  # noqa: E402


def element_shares(recipes, recipe: str, choose: dict | None = None) -> dict:
    """The mass share of each element in `recipe`, every share at its mode and each remainder 1 minus the modes of the
    others; an item that is another recipe adds that recipe's elements; of alternatives `choose` names the one taken
    (the group's name -> the item's name), else the first. The tests' own reading of the recipes, at their modes (01
    draws them; since 2026-11-04 no longer 01's, which no stage called: "Yes, do the package", VERIFICATION.md
    V166)."""
    members: dict = {}
    for i in recipes.items:
        members.setdefault((i.recipe, i.within), []).append(i)

    def add(name: str, within: str, weight: float, out: dict) -> None:
        items = members.get((name, within), [])
        if items and items[0].probability is not None:
            wanted = (choose or {}).get(within, items[0].item)
            items = [next((i for i in items if i.item == wanted), items[0])]
            shares = {items[0].item: 1.0}
        else:
            others = sum(i.share[1] for i in items if not i.remainder)
            shares = {i.item: 1 - others if i.remainder else i.share[1] for i in items}
        for i in items:
            if i.compound in recipes.compounds:
                for element, share in schemas.composition(recipes.compounds[i.compound][0]).items():
                    out[element] = out.get(element, 0) + weight * shares[i.item] * share
            elif i.compound:
                add(i.compound, '', weight * shares[i.item], out)    # another recipe, from its top
            else:
                add(name, i.item, weight * shares[i.item], out)

    out: dict = {}
    add(recipe, '', 1.0, out)
    return out

HEADER = ['Category', 'BOM Anchor Robot', 'Subsystem', 'Component', 'Location / Joint', 'Qty',
          'Per-Unit Min (kg)', 'Per-Unit Mode (kg)', 'Per-Unit Max (kg)', 'Total Min (kg)', 'Total Mode (kg)',
          'Total Max (kg)', 'Primary Material Grade', 'Secondary / Mixed Material', 'EU Critical Raw Material',
          'Evidence', 'Source Reference']
D = '—'  # the workbook's dash for "not applicable"

# The small workbook: (category, anchor, subsystem, component, location, quantity, mass of one min/mode/max,
# mass of all min/mode/max, material, evidence). Category 1: two parts; category 2: one part, and an anchor
# robot that is 1 kg lighter than its parts. The header is row 3, so the rows below are rows 4 to 12.
ROWS = [
    ('1. Small', 'Robot A', 'Actuation', 'Knee actuator', 'Knees', 2, 1, 2, 3, 2, 4, 6, 'Aluminium', 'Estimate'),
    ('1. Small', 'Robot A', 'Structure', 'Frame', 'Torso', 1, 0.5, 1, 1.5, 0.5, 1, 1.5, 'Steel', 'Direct'),
    ('1. Small', 'Robot A', 'CATEGORY SUBTOTAL', 'Subtotal', 'All', 3, D, D, D, 2.5, 5, 7.5, 'Sum', 'Derived'),
    ('1. Small', 'Robot A', 'REPORTED ANCHOR MASS', 'Stated mass', 'Robot', 1, D, 5, D, D, 5, D, 'Spec', 'Direct'),
    ('1. Small', 'Robot A', 'RECONCILIATION CHECK', 'Difference', 'Check', D, D, D, D, D, 0, 0, 'K, L', 'Derived'),
    ('2. Large', "Notional 'B'", 'Energy', 'Battery', 'Torso', 4, 1, 1.5, 2, 4, 6, 8, 'Lithium cells', 'Derived'),
    ('2. Large', "Notional 'B'", 'CATEGORY SUBTOTAL', 'Subtotal', 'All', 4, D, D, D, 4, 6, 8, 'Sum', 'Derived'),
    ('2. Large', "Notional 'B'", 'REPORTED ANCHOR MASS', 'Stated mass', 'Robot', 1, D, 5, D, D, 5, D, 'Spec',
     'Estimate'),
    ('2. Large', "Notional 'B'", 'RECONCILIATION CHECK', 'Difference', 'Check', D, D, D, D, D, 1, 0.2, 'K, L',
     'Derived'),
]
GRAND = ('ALL 2 CATEGORIES', '2 robots', 'GRAND TOTAL (SUM OF 2 ANCHORS)', 'Sum', 'All', 7, D, D, D, 6.5, 11,
         15.5, 'Sum', 'Derived')
FILLS = {'Derived': 'FFFFF2CC', 'Estimate': 'FFFCE4D6'}   # Direct has no fill, as in the workbook's key
COLUMN = {name: i + 1 for i, name in enumerate(HEADER)}

# The materials of the small workbook, in the layout of 'Material Composition per Cat': (category, anchor, family,
# grade, minimum, mode, maximum, share, evidence). Category 1: 5 kg at the mode, all of its parts list; category
# 2: 4 kg, which leaves 2 kg of its 6 kg parts list and 1 kg of its 5 kg stated mass unallocated. The header is
# row 3, so the rows below are rows 4 to 10.
MATERIAL_HEADER = ['Category', 'BOM Anchor Robot', 'Material Family', 'Proposed Grade / Specification',
                   'Principal Allocation / Subsystem Role', 'Min (kg)', 'Mode (kg)', 'Max (kg)',
                   'Share of Category Material Mode (%)', 'Evidence', 'Source Reference']
MATERIAL_ROWS = [
    ('1. Small', 'Robot A', 'Aluminum alloys', 'Al 6061', 2, 3, 4.5, 0.6, 'Estimate'),
    ('1. Small', 'Robot A', 'Copper conductors', 'Copper', 1, 2, 3, 0.4, 'Estimate'),
    ('1. Small', 'Robot A', 'CATEGORY MATERIAL SUBTOTAL', 'Sum', 3, 5, 7.5, 1, 'Derived'),
    ('1. Small', 'Robot A', 'UNALLOCATED MATERIAL RESIDUAL', 'Gap', D, 0, 0, 1, 'Derived'),
    ('2. Large', "Notional 'B'", 'Battery materials', 'NMC', 3, 4, 5, 1, 'Estimate'),
    ('2. Large', "Notional 'B'", 'CATEGORY MATERIAL SUBTOTAL', 'Sum', 3, 4, 5, 1, 'Derived'),
    ('2. Large', "Notional 'B'", 'UNALLOCATED MATERIAL RESIDUAL', 'Gap', D, 2, 1, 1, 'Derived'),
]
MATERIAL_COLUMN = {name: i + 1 for i, name in enumerate(MATERIAL_HEADER)}

# The shared lists of the small workbook, in the layout of data/researched/shared_lists.xlsx.
LISTS = [('Part group', 'Joint drives'), ('Part group', 'Frame'), ('Part group', 'Battery'),
         ('Part group', 'Mixed'), ('Body region', 'Legs'), ('Body region', 'Torso'), ('Body region', 'Whole body'),
         ('Material', 'Aluminium alloys'), ('Material', 'Copper'), ('Material', 'Battery cells'),
         ('Material', 'Other'), ('Material', 'Not allocated')]
PLACED_PARTS = [(1, 4, 'Knee actuator', 'Joint drives', 'Legs', '', 2, 'The location names one region.'),
                (1, 5, 'Frame', 'Frame', 'Whole body', '', 0, 'Spread over the body.'),
                (2, 9, 'Battery', 'Battery', 'Torso', '', 0, 'The location names one region.')]
PLACED_MATERIALS = [('Aluminum alloys', 'Aluminium alloys', 'The name says the material.'),
                    ('Copper conductors', 'Copper', 'The name says the material.'),
                    ('Battery materials', 'Battery cells', 'The name says the material.')]


BATTERY_HEADINGS = ['Robot type', 'Battery row in the workbook', 'Kind', 'Cell or material', 'Cells in series',
                    'Cells in parallel', 'Packs', 'Pack voltage (V)', 'Pack capacity (Ah)', 'Pack energy (kWh)',
                    'Pack mass (kg)', 'Share min', 'Share mode', 'Share max', 'Remainder', 'Label', 'Basis', 'Decided']
# The battery of the small workbook's robot type 2 ('Battery materials', 3 / 4 / 5 kg), counted from its cells: a
# 36 V, 4 Ah pack of 'Cell A' (10 in series, 2 in parallel: 20 × 50 g = 1.0 kg) or of 'Cell B' (10 × 1: 10 × 90 g =
# 0.9 kg). The rest of the row goes to Not allocated.
BATTERY = [(2, 'Battery materials', 'Build', 'Cell A', 10, 2, 1, 36, 4, None, None, None, None, None, '', 'E', '', ''),
           (2, 'Battery materials', 'Build', 'Cell B', 10, 1, 1, 36, 4, None, None, None, None, None, '', 'E', '', ''),
           (2, 'Battery materials', 'Rest', 'Not allocated', None, None, None, None, None, None, None, None, None,
            None, 'Yes', 'E', '', '')]


def battery_row(kind, name, series=None, parallel=None, packs=None, volts=None, amp_hours=None, kwh=None,
                pack_kg=None, share=(None, None, None), remainder='', label='E'):
    """One row of the sheet Battery cells for robot type 2 of the small workbook."""
    return (2, 'Battery materials', kind, name, series, parallel, packs, volts, amp_hours, kwh, pack_kg, *share,
            remainder, label, '', '')


def build_lists(path, parts=None, materials=None, lists=None, splits=None, battery=None):
    """Write small shared lists to `path`: the rows of LISTS, PLACED_PARTS and PLACED_MATERIALS, or the ones
    given instead, a sheet Splits with the rows of `splits` and a sheet Battery cells with the rows of `battery`,
    each when it is given."""
    book = Workbook()
    sheet = book.active
    sheet.title = 'Lists'
    sheet.append(['List', 'Name', 'What it holds'])
    for kind, name in LISTS if lists is None else lists:
        sheet.append([kind, name, 'For the tests.'])
    sheet = book.create_sheet('Parts')
    sheet.append(['Robot type', 'Row', 'Part', 'Part group', 'Body region', 'Split by units', 'Motors', 'Why'])
    for row in PLACED_PARTS if parts is None else parts:
        sheet.append(list(row))
    sheet = book.create_sheet('Materials')
    sheet.append(['Material name in the workbook', 'Shared material', 'Why'])
    for row in PLACED_MATERIALS if materials is None else materials:
        sheet.append(list(row))
    if splits is not None:
        sheet = book.create_sheet('Splits')
        sheet.append(['Robot type', 'Material name in the workbook', 'Shared material', 'Share min', 'Share mode',
                      'Share max', 'Remainder', 'Label', 'Basis', 'Decided'])
        for row in splits:
            sheet.append(list(row))
    if battery is not None:
        sheet = book.create_sheet('Battery cells')
        sheet.append(BATTERY_HEADINGS)
        for row in battery:
            sheet.append(list(row))
    book.save(path)


# The element recipes of the tests, in the layout of data/researched/element_recipes.xlsx: two cells, a few
# compounds and one small recipe. 'Test recipe': a can of 20 %, either plain iron or nickel-plated (10 % nickel,
# iron the remainder), half and half; 10 % salt (LiPF6); the rest carbon.
CELL_HEADINGS = ['Cell', 'Chemistry', 'Format', 'Voltage (V)', 'Capacity (Ah)', 'Mass (g)', 'Energy (Wh)', 'Recipe',
                 'Source', 'Kind']
CELLS = [('Cell A', 'NMC', '18650', 3.6, 2.0, 50, None, 'Test recipe', 'For the tests.', 'Test'),
         ('Cell B', 'NMC', '21700', 3.6, 4.0, 90, None, 'Test recipe', 'For the tests.', 'Test')]
COMPOUND_HEADINGS = ['Compound', 'Composition', 'Basis']
COMPOUNDS = [('Iron', 'Fe', ''), ('Nickel', 'Ni', ''), ('Carbon', 'C', ''), ('LiPF6', 'LiPF6', ''),
             ('Half and half', 'C 0.5; H 0.5', '')]
RECIPE_HEADINGS = ['Recipe', 'Within', 'Item', 'Share min', 'Share mode', 'Share max', 'Remainder',
                   'Probability', 'Compound', 'Follows the energy', 'Label', 'Basis', 'As metal']
RECIPE = [('Test recipe', '', 'Can', 0.2, 0.2, 0.2, '', None, '', '', 'S', ''),
          ('Test recipe', 'Can', 'Iron can', None, None, None, '', 0.5, 'Iron', '', 'E', ''),
          ('Test recipe', 'Can', 'Plated can', None, None, None, '', 0.5, '', '', 'E', ''),
          ('Test recipe', 'Plated can', 'Plating', 0.05, 0.1, 0.15, '', None, 'Nickel', '', 'E', ''),
          ('Test recipe', 'Plated can', 'Steel', None, None, None, 'Yes', None, 'Iron', '', 'E', ''),
          ('Test recipe', '', 'Salt', 0.05, 0.1, 0.15, '', None, 'LiPF6', 'Yes', 'E', ''),
          ('Test recipe', '', 'Rest', None, None, None, 'Yes', None, 'Carbon', '', 'E', '')]


# A small recipe within a recipe: 'Inner' is half carbon, half 'Half and half'; 'Outer' holds 40 % iron and 'Inner' as
# its remainder.
NESTED = [('Inner', '', 'Coal', 0.5, 0.5, 0.5, '', None, 'Carbon', '', 'E', ''),
          ('Inner', '', 'Mix', None, None, None, 'Yes', None, 'Half and half', '', 'E', ''),
          ('Outer', '', 'Iron part', 0.3, 0.4, 0.5, '', None, 'Iron', '', 'E', ''),
          ('Outer', '', 'Inner part', None, None, None, 'Yes', None, 'Inner', '', 'E', '')]
ROW_HEADINGS = ['Robot type', 'Material name in the workbook', 'Shared material', 'Recipe', 'Basis']


def build_recipes(path, cells=None, compounds=None, recipe=None, rows=None):
    """Write small element recipes to `path`: the rows of CELLS, COMPOUNDS and RECIPE, or the ones given, and a
    sheet Rows with `rows` when it is given."""
    book = Workbook()
    book.active.title = 'About'
    book.active.append(['For the tests.'])
    for name, headings, rows in (('Cells', CELL_HEADINGS, CELLS if cells is None else cells),
                                 ('Compounds', COMPOUND_HEADINGS, COMPOUNDS if compounds is None else compounds),
                                 ('Recipe', RECIPE_HEADINGS, RECIPE if recipe is None else recipe)) + \
            ((('Rows', ROW_HEADINGS, rows),) if rows is not None else ()):
        sheet = book.create_sheet(name)
        sheet.append(headings)
        for row in rows:
            sheet.append(list(row))
    book.save(path)


def build(path, changes=None, taxonomy=None, coverage=3, material_changes=None):
    """Write the small workbook to `path`; `changes` maps (row, heading) of the parts to a value that replaces
    the one of ROWS, or to ('fill', ARGB) to recolour the row; `material_changes` does the same for
    MATERIAL_ROWS."""
    changes = changes or {}
    book = Workbook()
    sheet = book.active
    sheet.title = 'Taxonomy'
    sheet.append(['Category', 'Dominant Requirement & Definition', 'Working Boundary (Height & Mass)',
                  'Articulation (DoF) & Payload', 'BOM Anchor Robot'])
    for row in taxonomy or [('1. Small', 'For the tests.', 'Height: 1 m', 'DoF: 20', 'Robot A'),
                            ('2. Large', 'For the tests.', 'Height: 2 m', 'DoF: 40', "Notional 'B'")]:
        sheet.append(list(row))
    parts = book.create_sheet('Components & Materials')
    parts.append(['COMPONENT & MATERIAL BREAKDOWN'])
    parts.append([f'COVERAGE: {coverage} leaf component assemblies'])
    parts.append(HEADER)
    for values in ROWS + [GRAND]:
        cells = list(values[:13]) + ['', 'Yes', values[13], '[S01]']
        parts.append(cells)
        r = parts.max_row
        fill = FILLS.get(values[13])
        for (row, heading), value in changes.items():
            if row != r:
                continue
            if isinstance(value, tuple) and value[0] == 'fill':
                fill = value[1]
            else:
                parts.cell(row=r, column=COLUMN[heading], value=value)
        if fill:
            parts.cell(row=r, column=COLUMN['Component']).fill = PatternFill('solid', fgColor=fill)

    sheet = book.create_sheet('Material Composition per Cat')
    sheet.append(['MATERIAL COMPOSITION PER CATEGORY'])
    sheet.append(['NOTE: for the tests.'])
    sheet.append(MATERIAL_HEADER)
    for values in MATERIAL_ROWS:
        sheet.append(list(values[:4]) + ['For the tests.'] + list(values[4:]) + ['[S01]'])
        r = sheet.max_row
        fill = FILLS.get(values[8])
        for (row, heading), value in (material_changes or {}).items():
            if row != r:
                continue
            if isinstance(value, tuple) and value[0] == 'fill':
                fill = value[1]
            else:
                sheet.cell(row=r, column=MATERIAL_COLUMN[heading], value=value)
        sheet.cell(row=r, column=MATERIAL_COLUMN['Material Family']).fill = PatternFill('solid', fgColor=fill)
    book.save(path)



# The folders of the robot types taken apart (data/researched/<n>_<name>/parts_taken_apart.xlsx, since 2026-10-30).
TYPE_FOLDERS = {1: '1_compact_research_developer', 2: '2_full_scale_general_purpose_ai_research',
                3: '3_industrial_logistics_warehousing', 4: '4_service_healthcare_interaction',   # 3, 4: E11.7
                5: '5_heavy_duty_high_performance_hazardous_environment', 6: '6_defense_public_safety'}   # E15.7 E


def real_parts_file(robot_type: int = 1) -> str:
    """A robot type's parts file on disk: 00's `data.parts_taken_apart` with the type's folder."""
    return absolute(Params().data.parts_taken_apart.format(folder=TYPE_FOLDERS[robot_type]))

class Small(unittest.TestCase):
    """Builds, reads and checks the small workbook; each test changes one thing."""

    def faults(self, changes=None, **options):
        with tempfile.TemporaryDirectory() as folder:
            path = os.path.join(folder, 'small.xlsx')
            build(path, changes, **options)
            self.book = schemas.read_workbook(path, Params())
        return schemas.check_workbook(self.book, Params())

    def assertOneFault(self, faults, row, words):
        self.assertEqual(len(faults), 1, [f.text for f in faults])
        self.assertEqual(faults[0].row, row)
        self.assertIn(words, faults[0].text)


class TestReading(Small):

    def test_the_small_workbook_is_read_without_fault(self):
        self.assertEqual(self.faults(), [])
        self.assertEqual([c.number for c in self.book.categories], [1, 2])
        self.assertEqual([len(pl.parts) for pl in self.book.parts_lists.values()], [2, 1])
        small = self.book.parts_lists[1]
        self.assertEqual((small.sum_row, small.stated_row, small.difference_row), (6, 7, 8))
        self.assertEqual(small.parts[0].total_kg, (2, 4, 6))
        self.assertEqual(self.book.parts_lists[2].difference_share, 0.2)

    def test_the_notional_anchor_is_recognised(self):
        self.faults()
        self.assertTrue(schemas.is_notional(self.book.categories[1].anchor))
        self.assertFalse(schemas.is_notional(self.book.categories[0].anchor))


class TestFaults(Small):
    """Each check, seen to catch the fault it guards and nothing else."""

    def test_a_minimum_above_the_mode(self):
        faults = self.faults({(4, 'Per-Unit Min (kg)'): 2.5, (4, 'Total Min (kg)'): 5,
                              (6, 'Total Min (kg)'): 5.5, (13, 'Total Min (kg)'): 9.5})
        self.assertEqual(len(faults), 2, [f.text for f in faults])
        self.assertTrue(all(f.row == 4 and 'not in order' in f.text for f in faults))

    def test_a_mass_of_all_units_that_is_not_the_number_times_one(self):
        faults = self.faults({(4, 'Total Max (kg)'): 7, (6, 'Total Max (kg)'): 8.5, (13, 'Total Max (kg)'): 16.5})
        self.assertOneFault(faults, 4, 'is not the number 2 times the mass of one, 3 kg')

    def test_a_missing_mass(self):
        faults = self.faults({(5, 'Per-Unit Mode (kg)'): D})
        self.assertOneFault(faults, 5, 'the mode of the mass of one unit is missing')

    def test_a_sum_row_that_disagrees_with_its_parts(self):
        # The materials' unallocated row is measured against the sum row, so it moves with it.
        faults = self.faults({(6, 'Total Mode (kg)'): 5.5, (8, 'Total Mode (kg)'): 0.5, (13, 'Total Mode (kg)'): 11.5,
                              (8, 'Total Max (kg)'): 0.1}, material_changes={(7, 'Mode (kg)'): 0.5})
        self.assertOneFault(faults, 6, 'the mode of the parts adds up to 5 kg, but the sum row says 5.5 kg')

    def test_a_sum_row_with_the_wrong_number_of_units(self):
        faults = self.faults({(6, 'Qty'): 4, (13, 'Qty'): 8})
        self.assertOneFault(faults, 6, 'the parts add up to 3 units, but the sum row says 4')

    def test_a_difference_row_that_disagrees(self):
        faults = self.faults({(12, 'Total Mode (kg)'): 2})
        self.assertOneFault(faults, 12, 'the difference row says 2 kg')

    def test_a_difference_share_that_disagrees(self):
        faults = self.faults({(12, 'Total Max (kg)'): 0.25})
        self.assertOneFault(faults, 12, 'the difference row says 25.00% of the stated mass')

    def test_a_row_coloured_against_its_evidence(self):
        faults = self.faults({(5, 'Component'): ('fill', 'FFFCE4D6')})
        self.assertOneFault(faults, 5, 'its evidence, Direct, is coloured without fill')

    def test_an_evidence_that_is_not_in_the_key(self):
        faults = self.faults({(5, 'Evidence'): 'Measured'})
        self.assertOneFault(faults, 5, "the evidence 'Measured' is not one of")

    def test_a_last_row_that_disagrees_with_the_sum_rows(self):
        faults = self.faults({(13, 'Total Max (kg)'): 15})
        self.assertOneFault(faults, 13, 'the maximum of the sum rows adds up to 15.5 kg')

    def test_a_stated_number_of_parts_that_disagrees(self):
        faults = self.faults(coverage=4)
        self.assertOneFault(faults, 0, 'states 4 parts, but the sheet lists 3')

    def test_a_category_named_differently_in_the_two_sheets(self):
        # Once for the parts and once for the materials: both sheets name the category.
        faults = self.faults(taxonomy=[('1. Smaller', 'x', 'x', 'x', 'Robot A'),
                                       ('2. Large', 'x', 'x', 'x', "Notional 'B'")])
        self.assertEqual(sorted(f.sheet for f in faults), ['Components & Materials', 'Material Composition per Cat'])
        self.assertTrue(all("category 1 is called 'Smaller'" in f.text for f in faults))

    def test_a_category_without_a_parts_list(self):
        faults = self.faults(taxonomy=[('1. Small', 'x', 'x', 'x', 'A'), ('2. Large', 'x', 'x', 'x', 'B'),
                                       ('3. Extra', 'x', 'x', 'x', 'C')])
        self.assertEqual(len(faults), 2, [f.text for f in faults])
        self.assertIn('category 3 is in this sheet but has no parts list', faults[0].text)
        self.assertIn('category 3 is in this sheet but has no materials', faults[1].text)


class TestPages(Small):

    def test_every_page_is_drawn_also_with_a_fault(self):
        faults = self.faults({(4, 'Total Max (kg)'): 7, (6, 'Total Max (kg)'): 8.5, (13, 'Total Max (kg)'): 16.5})
        params = Params()
        with tempfile.TemporaryDirectory() as folder:
            reports = {1: '01_category_small_components.md', 2: None}
            pages = [('overview_1.png', schemas.overview_flow(None, None, params)),
                     ('overview_2.png', schemas.overview_types(self.book, faults, reports, None, params)),
                     ('notes.png', schemas.notes_page())]
            pages += [(f'faults_{k}.png', f) for k, f in enumerate(schemas.fault_pages(faults), 1)]
            schemas.draw_screen_pages(pages, folder, params)
            for category in self.book.categories:
                schemas.draw_category(category, self.book.parts_lists[category.number], reports[category.number],
                                      faults, os.path.join(folder, 'categories', schemas.file_name(category)),
                                      params)
            drawn = sorted(os.path.relpath(p, folder) for p in glob.glob(os.path.join(folder, '**', '*.png'),
                                                                         recursive=True))
        self.assertEqual(drawn[:2], ['categories/1_small.png', 'categories/2_large.png'])
        self.assertTrue({'faults_1.png', 'notes.png', 'overview_1.png', 'overview_2.png'} <= set(drawn))

    def test_the_faults_continue_on_the_next_page_and_each_page_is_a_screen(self):
        faults = [schemas.Fault('Sheet', k, f'a fault of the tests, number {k}, ' + 'long ' * 30) for k in range(40)]
        pages = schemas.fault_pages(faults)
        self.assertGreater(len(pages), 2)
        for figure in pages:
            self.assertEqual(tuple(figure.get_size_inches()), schemas.SCREEN_PAGE)
            schemas.plt.close(figure)

    def test_a_subsystem_split_in_the_sheet_is_shown_once(self):
        part = lambda row, subsystem: schemas.Part(row, subsystem, f'part {row}', '', 1, (1, 1, 1), (1, 1, 1),  # noqa: E731
                                                   '', 'Direct', None, '')
        groups = schemas.by_subsystem([part(1, 'Structure'), part(2, 'Energy'), part(3, 'Structure')])
        self.assertEqual([(name, [p.row for p in members]) for name, members in groups],
                         [('Structure', [1, 3]), ('Energy', [2])])

    def test_a_long_file_name_is_broken_after_underscores(self):
        lines = schemas.wrap_name('Report: ', '01_category_compact_research_developer_components_2040.md', 30)
        self.assertEqual(''.join(lines).replace('Report: ', ''), '01_category_compact_research_developer_'
                                                                  'components_2040.md')
        self.assertTrue(all(len(line) <= 30 for line in lines))
        self.assertTrue(all(line.endswith('_') for line in lines[:-1]))

    def test_the_overview_names_every_stage_of_the_project(self):
        files = sorted(os.path.basename(p) for p in glob.glob(os.path.join(ROOT, '[0-9][0-9]_*.py')))
        self.assertEqual([stage[0] for stage in schemas.STAGES], files)

    def test_the_overview_draws_its_stages_from_stages_03_among_them(self):
        # Matthias, 2026-11-05, "Yes, all ten" (open item 2): overview_1 draws a box for every stage of STAGES (one
        # list), 03 a stage with its own output, nothing "later"; overview_2's open line what is open now.
        from matplotlib.text import Text
        figure = schemas.overview_flow(None, None, Params())
        words = [t.get_text() for t in figure.findobj(Text)]
        for _, title, _ in schemas.STAGES:
            self.assertIn(title, words)
        self.assertIn('03 Comparison', words)
        self.assertIn('The comparison pages', words)
        self.assertNotIn('later', words)
        self.assertEqual(schemas.open_words(None, None), 'Open: nothing.')   # 04 built on 2026-11-06 (E42)
        self.assertIn('04 Stock and flow', words)
        self.assertIn('The robots and their elements in the world', ' '.join(words).replace('\n', ' '))   # it wraps


class TestScreenPages(unittest.TestCase):
    """Matthias, 2026-10-29: "I told you the 01 figures are shit", "Also the overview acn be done nicer!!", then "Yes,
    build it": every page of 01 a screen's shape with its smallest text at least 18 pixels tall fit to a 1920 × 1080
    screen; plain words; robot type 1 as 02 draws it, every robot of the parts file in its table."""

    SCREEN, SMALLEST_PX = (1920, 1080), 18
    # Words of the project that a page must not show (his rule: no code names, no project jargon).
    PROJECT_WORDS = schemas.PROJECT_WORDS
    FAULT_PAGE_WORDS = tuple(w for w in PROJECT_WORDS if w != 'sheet ')   # the faults pages say where a fault is

    @classmethod
    def setUpClass(cls):
        params = Params()
        paths = [real_parts_file(), absolute(params.data.register),
                 absolute(params.data.workbook)]
        if not all(os.path.exists(p) for p in paths):
            raise unittest.SkipTest('the parts file, the register or the workbook is not on disk')
        cls.params = params
        cls.apart = schemas.read_parts_taken_apart(paths[0])
        cls.register = schemas.read_register(paths[1])
        cls.book = schemas.read_workbook(paths[2], params)

    def pages(self) -> list:
        reports = {c.number: None for c in self.book.categories}
        return ([schemas.overview_flow(self.register, {1: self.apart}, self.params),
                 schemas.overview_types(self.book, [], reports, {1: self.apart}, self.params, self.register),
                 schemas.notes_page(),
                 schemas.robot_type_page(self.apart)] + schemas.robots_table_pages(self.apart))

    def test_every_page_is_readable_fit_to_a_screen(self):
        import matplotlib.image
        from matplotlib.text import Text
        with tempfile.TemporaryDirectory() as folder:
            for k, figure in enumerate(self.pages() + schemas.fault_pages([])):
                figure.canvas.draw()
                sizes = [t.get_fontsize() for t in figure.findobj(Text) if t.get_visible() and t.get_text().strip()]
                path = os.path.join(folder, f'{k}.png')
                figure.savefig(path, dpi=self.params.output.dpi, facecolor='white')
                schemas.plt.close(figure)
                height, width = matplotlib.image.imread(path).shape[:2]
                scale = min(self.SCREEN[0] / width, self.SCREEN[1] / height)
                self.assertEqual((width, height), (16 * self.params.output.dpi, 9 * self.params.output.dpi))
                self.assertGreaterEqual(min(sizes) * self.params.output.dpi / 72 * scale, self.SMALLEST_PX, msg=k)

    def test_no_project_words_on_the_overview_the_notes_and_robot_type_1s_pages(self):
        from matplotlib.text import Text
        for figure in self.pages():
            words = ' '.join(t.get_text() for t in figure.findobj(Text))
            schemas.plt.close(figure)
            for word in self.PROJECT_WORDS:
                self.assertNotIn(word, words)

    def test_no_project_words_on_the_faults_pages_but_sheet_names(self):
        from matplotlib.text import Text
        for figure in schemas.fault_pages([]):
            words = ' '.join(' '.join(t.get_text() for t in figure.findobj(Text)).split())
            schemas.plt.close(figure)
            for word in self.FAULT_PAGE_WORDS:
                self.assertNotIn(word, words)

    def test_the_table_of_robot_type_1_lists_every_robot_of_the_parts_file(self):
        rows = schemas.robots_table_rows(self.apart)
        self.assertEqual(sorted(r.name for r in rows), sorted(self.apart.robots))
        by_name = {r.name: r for r in rows}
        g1 = by_name['Unitree G1']
        self.assertEqual((g1.height, g1.mass, g1.joints, round(g1.battery_wh)), (1.32, (34, 35, 36), 23, 421))
        self.assertEqual(round(by_name['Noetix E1'].battery_wh), 480)   # 12 Wh per kg of its 40 kg
        self.assertNotIn('PrimeBOT Q1', by_name)   # listed only since 2026-11-01: no mass stated (E12.4)

    def test_the_table_groups_the_robots_by_what_their_joints_rest_on_lightest_first(self):
        rows = schemas.robots_table_rows(self.apart)
        groups: dict = {}
        for r in rows:
            groups.setdefault(r.group, []).append(r)
        # Type 1 has no robot on wheels (its groups on wheels, since 2026-10-30, E9.7 point 8, are type 2's).
        self.assertEqual(list(groups), [g for g in schemas.JOINT_GROUPS if not g.startswith('wheels')])
        self.assertEqual([r.name for r in groups['weighed']], ['Unitree G1', 'Unitree G1+'])
        self.assertEqual({r.name for r in groups['stated']},
                         {'AgiBot X1', 'ROBOTIS AI Sapiens K1', 'ROBOTIS K0', 'EngineAI PM01',
                          'RoboParty Roboto Origin', 'RoboParty RP1'})
        # Since E14 (2026-11-01, "Yes, build it"): the Booster T2 from its model file, the Bumi and the E1 from their
        # pages' torques, off the template.
        self.assertEqual({r.name for r in groups['torques']},
                         {'Fourier N1', 'Menlo Asimov 1', 'Menlo Asimov 2', 'Booster T1', 'Booster K1 5 Ah',
                          'Booster K1 2 Ah', 'Unitree R1', 'Booster T2', 'Noetix Bumi', 'Noetix E1'})
        self.assertEqual(len(groups['shares']), 13)   # the PrimeBOT Q1 out (E12.6 point 4); three off by E14
        for members in groups.values():
            self.assertEqual([r.mass[1] for r in members], sorted(r.mass[1] for r in members))
        # The mark of joints drawn as a share of the robot's mass on the robots of that group and no other.
        self.assertTrue(all(r.shares == (r.group == 'shares') for r in rows))

    def test_each_robots_five_cells_say_where_its_numbers_come_from(self):
        by_name = {r.name: r for r in schemas.robots_table_rows(self.apart)}
        self.assertEqual(by_name['Unitree G1'].bases,
                         {'Mass': ('maker',), 'Joints': ('weighed', 'estimated'), 'Battery': ('third party',),
                          'Boards': ('weighed', 'estimated'), 'Frame and shell': ('estimated',)})
        self.assertEqual(by_name['AgiBot X1'].bases['Joints'], ('maker',))
        self.assertEqual(by_name['Booster T1'].bases['Battery'], ('third party', 'estimated'))
        self.assertEqual(by_name['Booster T1'].bases['Boards'], ('maker', 'estimated'))
        self.assertEqual(by_name['Noetix E1'].bases['Battery'], ('estimated',))
        self.assertEqual(by_name['Noetix E1'].bases['Mass'], ('maker',))   # NOEe "整机重量40kg" since E14
        # No robot with an estimated mass is drawn (2026-11-01, "A stated mass": the PrimeBOT Q1 listed only).
        self.assertFalse([name for name, r in by_name.items() if r.bases['Mass'] == ('estimated',)])

    def test_a_rows_label_and_its_first_source_decide_where_it_comes_from(self):
        base = lambda label, sources: schemas.row_base(self.apart, label, sources)  # noqa: E731
        self.assertEqual(base('S', 'U1 "About 35kg"; U3 adds up to 35.115 kg'), 'maker')
        self.assertEqual(base('S', 'DM1: 1375 and 375 g'), 'maker')          # the actuators' maker
        self.assertEqual(base('S, E', 'HG "42 kg" ("Not Verified")'), 'third party')
        self.assertEqual(base('S', 'BT1b 10.5 Ah (third party)'), 'third party')   # BT1b, not the maker's BT1
        self.assertEqual(base('W, E', 'T1 slides 11, 43'), 'weighed')
        self.assertEqual(base('E', 'U1'), 'estimated')

    def test_every_stated_number_behind_the_cells_names_a_source_of_the_sheet_sources(self):
        for robot in self.apart.robots:
            for cell, rows in schemas.cell_rows(self.apart, robot).items():
                for label, sources in rows:
                    if label.startswith('S'):
                        self.assertIsNotNone(schemas.first_source(self.apart, sources), (robot, cell, sources))

    def test_the_table_pages_show_every_robot_once_and_no_text_overlaps_another(self):
        from matplotlib.text import Text
        pages = schemas.robots_table_pages(self.apart)
        shown = []
        for figure in pages:
            figure.canvas.draw()
            renderer = figure.canvas.get_renderer()
            texts = [t for t in figure.findobj(Text) if t.get_visible() and t.get_text().strip()]
            shown += [t.get_text() for t in texts if t.get_text() in self.apart.robots]
            boxes = [t.get_window_extent(renderer) for t in texts]
            page = figure.bbox
            for k, b in enumerate(boxes):
                self.assertTrue(page.x0 <= b.x0 and b.x1 <= page.x1 and page.y0 <= b.y0 and b.y1 <= page.y1,
                                texts[k].get_text())
                for j in range(k):
                    self.assertFalse(b.overlaps(boxes[j]), (texts[k].get_text(), texts[j].get_text()))
            schemas.plt.close(figure)
        self.assertEqual(sorted(shown), sorted(self.apart.robots))


def readable_pages(test: unittest.TestCase, pages: list) -> None:
    """Every page (name, figure) readable fit to a screen (its smallest text at least SMALLEST_PX pixels tall),
    every text inside the page, none overlapping another, no project words; each figure closed."""
    from matplotlib.text import Text
    dpi, screen = Params().output.dpi, TestScreenPages.SCREEN
    for name, figure in pages:
        figure.canvas.draw()
        renderer = figure.canvas.get_renderer()
        texts = [t for t in figure.findobj(Text) if t.get_visible() and t.get_text().strip()]
        sizes = [t.get_fontsize() for t in texts]
        test.assertGreaterEqual(min(sizes) * dpi / 72 * min(screen[0] / (16 * dpi), screen[1] / (9 * dpi)),
                                TestScreenPages.SMALLEST_PX, msg=name)
        boxes = [t.get_window_extent(renderer) for t in texts]
        page = figure.bbox
        for k, b in enumerate(boxes):
            test.assertTrue(page.x0 <= b.x0 and b.x1 <= page.x1 and page.y0 <= b.y0 and b.y1 <= page.y1,
                            (name, texts[k].get_text()))
            for j in range(k):
                test.assertFalse(b.overlaps(boxes[j]), (name, texts[k].get_text(), texts[j].get_text()))
        words = ' '.join(t.get_text() for t in texts)
        for word in schemas.PROJECT_WORDS:
            test.assertNotIn(word, words, msg=name)
        schemas.plt.close(figure)


class TestTypeTwoPages(unittest.TestCase):
    """01's pages of robot type 2 as robot type 1's (Matthias, 2026-10-30: "Why the hell do thw 01 figures of type 2
    look like this the 1 look much better", then "Yes, as type 1's"): its robots' table and where its kinds of part
    sit, drawn for every type with a parts file; the former pages of the workbook's anchor robot no longer for it."""

    PROJECT_WORDS = schemas.PROJECT_WORDS
    SCREEN, SMALLEST_PX = TestScreenPages.SCREEN, TestScreenPages.SMALLEST_PX

    @classmethod
    def setUpClass(cls):
        # The files as their builders write them now, in a temporary folder (2026-10-30, the entry of batch 2): the
        # pages are checked before they are drawn from the files on disk.
        def load(name, path):
            spec = importlib.util.spec_from_file_location(name, os.path.join(ROOT, path))
            module = importlib.util.module_from_spec(spec)
            sys.modules[name] = module
            spec.loader.exec_module(module)
            return module

        params = Params()
        parts = load('make_parts_taken_apart_2', os.path.join('tools', '2_full_scale_general_purpose_ai_research',
                                                               'make_parts_taken_apart.py'))
        register = load('make_humanoid_register', os.path.join('tools', 'make_humanoid_register.py'))
        if not os.path.exists(absolute(params.data.humanoid_guide)):
            raise unittest.SkipTest('the humanoid.guide catalogue, which the register is built from, is not on disk')
        with tempfile.TemporaryDirectory() as folder:
            parts.build(os.path.join(folder, 'parts.xlsx'))
            register.build(os.path.join(folder, 'register.xlsx'), params)
            cls.apart = schemas.read_parts_taken_apart(os.path.join(folder, 'parts.xlsx'))
            cls.register = schemas.read_register(os.path.join(folder, 'register.xlsx'))
        cls.params = params

    def pages(self) -> list:
        return schemas.taken_apart_type_pages('categories/2_type', self.apart, 2, self.register)

    def title(self, figure) -> str:
        # The page's title: its text in the heading's size (until 2026-11-13 found by its bold, which the titles lost
        # with "I do not like the bold titles. It looks gross and very dominant").
        from matplotlib.text import Text
        return next(t.get_text() for t in figure.findobj(Text) if t.get_fontsize() == schemas.SCREEN_HEADING
                    and t.get_text())

    def test_its_pages_are_type_1s_with_its_own_title(self):
        pages = self.pages()
        # Batches 1, 2, 2b and since 2026-10-30 the robots on wheels: 96 robots, 102 rows, on pages of T_LINES lines.
        # Since 2026-11-13 ("Yes, all") the robot page is followed by the page of what each kind of part holds.
        tables = len(pages) - 2
        self.assertEqual([name for name, _ in pages], [f'categories/2_type_robots_{k}.png' for k in range(1, tables + 1)]
                         + ['categories/2_type_robot.png', 'categories/2_type_kinds_of_part.png'])
        # Since 2026-10-30 (E10.1 point 4): only the robots with a mass are counted; the Xialan S0 is not in it.
        self.assertEqual(self.title(pages[0][1]), 'Robot type 2: all its 96 robots with a mass, each drawn from its '
                                                  f'own parts (1 of {tables})')
        self.assertEqual(self.title(pages[-2][1]), 'Robot type 2: where its kinds of part sit')
        self.assertEqual(self.title(pages[-1][1]), 'Robot type 2: what each kind of part holds')
        for _, figure in pages:
            schemas.plt.close(figure)

    def test_its_card_and_its_words_on_the_overview_count_only_the_robots_with_a_mass(self):
        # Matthias, 2026-10-30, "Yes, build it" (EVIDENCE.md E10.1 points 4 and 5): type 2 counts its robots with a mass
        # and names the one without, which is not in the evaluation; types 3 and 4, listed in the register, are drawn
        # from the workbook; a type without a sheet keeps its card as before (None here).
        self.assertEqual(schemas.type_card_text(2, 'Anchor', self.apart, self.register, True),
                         'Its 96 robots of the register with a mass: each drawn from its own parts; their masses 29 to '
                         '396 kg. The Xialan S0 with no mass is not in the evaluation. Most of its robots rest on '
                         'templates: the joints of 64 of its 102 robots and versions; the battery of 59.')
        # 64 and 59 since Dec 2026 Phase 2 overhaul: Tesla Optimus Gen 2/V2.5/Gen 3 have explicit 14+14 actuator
        # teardowns + 2.3 kWh battery, and Figure 03 has explicit 48 V 2.3 kWh battery.
        # 168 since 2026-11-01: the Reflex's catalogue "0.0" is not a mass (CLAUDE.md §7, VERIFICATION V126); 164 since
        # batch 3 (E15.7 point 5), and type 4's 124: the seven of E15.4 have no stated mass.
        self.assertEqual(schemas.type_card_text(3, 'Anchor', None, self.register, True),
                         'Its 181 robots of the register listed, 164 with a mass; drawn from the workbook until they '
                         'are taken apart.')
        self.assertEqual(schemas.type_card_text(4, 'Anchor', None, self.register, True),   # 129 since E12.6
                         'Its 135 robots of the register listed, 124 with a mass; drawn from the workbook until they '
                         'are taken apart.')
        self.assertIsNone(schemas.type_card_text(5, 'Anchor', None, self.register, False))
        self.assertEqual(schemas.taken_count(2, self.register, self.apart)[:2], (96, 96))

    def test_its_robots_on_wheels_in_sections_of_their_own_with_their_base_and_lift(self):
        # E9.7 point 8: the robots on wheels in sections of their own, each row its base and its lift.
        rows = {r.name: r for r in schemas.robots_table_rows(self.apart)}
        self.assertEqual(rows['Toyota CUE7'].group, 'wheels shares')
        self.assertEqual(rows['Dexmate Vega 1 Pro'].group, 'wheels own')
        self.assertEqual(rows['ROBOTIS AI Worker'].group, 'wheels own')
        self.assertEqual(schemas.JOINT_GROUPS['wheels own'], 'On wheels, every joint from its maker')
        self.assertEqual(schemas.JOINT_GROUPS['wheels shares'], "On wheels, joints a share of the robot's mass")
        self.assertEqual((rows['Toyota CUE7'].base, rows['Toyota CUE7'].lift), ('2 wheels', False))
        self.assertEqual((rows['AgiBot G2'].base, rows['AgiBot G2'].lift), ('4 steered wheels', False))
        self.assertEqual((rows['Unitree H2-D Flagship'].base, rows['Unitree H2-D Flagship'].lift),
                         ('2 wheels, 2 casters', True))
        self.assertEqual(rows['PAL TIAGo Pro'].base, '4 omni wheels')
        self.assertEqual(rows['Unitree H2'].base, '')
        groups = [r.group for r in schemas.robots_table_rows(self.apart)]
        self.assertGreater(groups.index('wheels own'), max(k for k, g in enumerate(groups) if not g.startswith('wheels')))

    def test_where_its_kinds_sit_with_a_base_on_wheels(self):
        # E9.7 point 9, open points B and C: twelve kinds, the two of a robot on wheels drawn beside the feet for a type
        # that has them; type 1's drawing unchanged. "Boards and computers" since E19 point 6 (one parts vocabulary).
        self.assertEqual([name for name, _ in schemas.KINDS.values()],
                         ['Hip joints', 'Knee joints', 'Ankle joints', 'Waist joints', 'Arm joints and hands',
                          'Head joints', 'Battery pack', 'Boards and computers', 'Head', 'Cables', 'Frame and shell',
                          'Wheeled base', 'Lift column',
                          'Hydraulic power unit, oil and hoses'])   # the last since E27.7; head joints since E38
        self.assertEqual({schemas.JOINT_KIND[w] for w in ('wheel', 'steering', 'lift')}, {'base', 'lift'})
        self.assertTrue({'wheel', 'steering', 'lift', 'hand', 'gripper'} <= schemas.TEMPLATE_OUTSIDE)
        self.assertEqual(set(schemas.kinds_of(self.apart)), set(schemas.KINDS) - {'hydraulics'})   # no hydraulic robot
        figure, axes = schemas.plt.subplots()
        schemas.draw_kinds(axes, {}, 10, set(schemas.KINDS))
        with_base = len(axes.patches)
        schemas.plt.close(figure)
        figure, axes = schemas.plt.subplots()
        schemas.draw_kinds(axes, {}, 10, set(schemas.KINDS) - {'base', 'lift'})
        self.assertLess(len(axes.patches), with_base)
        schemas.plt.close(figure)

    def test_they_are_readable_fit_to_a_screen_with_no_overlap_and_no_project_words(self):
        readable_pages(self, self.pages())

    def test_every_stated_number_behind_the_cells_names_a_source_of_the_sheet_sources(self):
        # As type 1's (2026-10-30, batch 2b's entry: its source codes were first missing from the sheet Sources, so its
        # makers' numbers showed as a third party's): a stated number names a code of the sheet Sources first.
        for robot in self.apart.robots:
            for cell, rows in schemas.cell_rows(self.apart, robot).items():
                for label, sources in rows:
                    if label.startswith('S'):
                        self.assertIsNotNone(schemas.first_source(self.apart, sources), (robot, cell, sources))

    def test_the_former_pages_only_for_a_type_with_no_parts_file(self):
        self.assertEqual(schemas.former_page_types((1, 2), {1: None, 2: self.apart}), [])
        self.assertEqual(schemas.former_page_types((1, 2, 3), {1: None, 2: self.apart}), [3])


class TestTypesThreeAndFourPages(unittest.TestCase):
    """01's pages of robot types 3 and 4 (Matthias, 2026-10-30, "Yes, build it", EVIDENCE.md E11.7 open point B: pages
    for types 1 to 4), each type over its robots of every parts file, as type 2's: readable, every text inside the
    page, none overlapping another."""

    @classmethod
    def setUpClass(cls):
        # The register and the four parts files as their builders write them now, in a temporary folder.
        def load(name, path):
            spec = importlib.util.spec_from_file_location(name, os.path.join(ROOT, path))
            module = importlib.util.module_from_spec(spec)
            sys.modules[name] = module
            spec.loader.exec_module(module)
            return module

        params = Params()
        if not os.path.exists(absolute(params.data.humanoid_guide)):
            raise unittest.SkipTest('the humanoid.guide catalogue, which the register is built from, is not on disk')
        register = load('make_humanoid_register', os.path.join('tools', 'make_humanoid_register.py'))
        with tempfile.TemporaryDirectory() as folder:
            files = {}
            for n, name in TYPE_FOLDERS.items():
                builder = load(f'make_parts_taken_apart_{n}', os.path.join('tools', name, 'make_parts_taken_apart.py'))
                builder.build(os.path.join(folder, f'{n}.xlsx'))
                files[n] = schemas.read_parts_taken_apart(os.path.join(folder, f'{n}.xlsx'))
            register.build(os.path.join(folder, 'register.xlsx'), params)
            cls.register = schemas.read_register(os.path.join(folder, 'register.xlsx'))
        cls.views = {n: schemas.type_parts(files, cls.register, n) for n in (3, 4, 5)}

    def test_they_are_readable_fit_to_a_screen_with_no_overlap_and_no_project_words(self):
        for n, view in self.views.items():
            readable_pages(self, schemas.taken_apart_type_pages(f'categories/{n}_type', view, n, self.register))

    def test_how_many_rest_on_templates_and_its_words(self):
        # E13 rules 2 and 4 (Matthias, 2026-11-01, "Yes, agree E13"; E12.6 point 6): over a type's robots and versions
        # drawn, those whose joints are the template's share of their mass and those whose battery is the template's
        # energy per kg; "most of its robots" where either is above half.
        # Since E14 (2026-11-01, "Yes, build it", E14.6): its robots with their makers' joint data off the template.
        # Since types 5 and 6's entry (E16.6): the DR02 and Pro off the joint template, the Kaleido 9 and the Moby on
        # both, the Phantom MK1 on neither (its joints from its torques; it carries no battery).
        # Since batch 3 (E15.7 point 6): type 3 137 of 172 (E15.5's arithmetic said 139: its 11 robots of type 3 from a
        # stated joint or a model, as E15.3's rows give them), type 4 103 and 98 of 137 (E15.5 said 99: the Tau
        # Humanoid has the G1's battery, as its row gives it).
        # Since E27.7 (2026-11-04) Neo1 too, on neither template: 173. Since Dec 2026 Phase 2 overhaul: Optimus Gen 3 &
        # V2.5 left joint template; Optimus Gen 3/V2.5, Figure 03 & Atlas gained stated batteries -> (135, 120, 173).
        self.assertEqual(schemas.template_shares(self.views[3]), (135, 120, 173))
        self.assertEqual(schemas.template_shares(self.views[4]), (103, 98, 137))
        self.assertEqual(schemas.template_words(self.views[3]), 'Most of its robots rest on templates: the joints of '
                                                                '135 of its 173 robots and versions; the battery of '
                                                                '120.')
        self.assertIn(schemas.template_words(self.views[4]),
                      schemas.type_card_text(4, 'Anchor', self.views[4], self.register, True))

    def test_the_neo1_an_outlier_marked_in_the_tables_and_left_out_of_what_is_drawn(self):
        # Matthias, 2026-11-04: "Ok it is neo. It should be out. Mark it as outlier."; 2026-11-05, "Yes, 3 to 5"
        # (EVIDENCE.md E30). Point 5: 01's robots table of type 3 keeps it, marked an outlier, not drawn (type 5's the
        # same, where it stands too). Point 1: what 01 says is drawn is without it: the table's title, the cards, the
        # kinds of part, the templates; it stays in the parts file (point 2).
        params = Params()
        outliers = schemas.outlier_robots(self.register, params)
        self.assertEqual([(r.number, r.name, r.taken_apart) for r in outliers], [(208, 'Neo1', 'NeodraDynamics Neo1')])
        names = schemas.outlier_names(outliers, params)
        self.assertEqual(names, {'NeodraDynamics Neo1': 'built as a few, never in large numbers'})
        counted = [r for r in self.register if r not in outliers]
        for n, robots in ((3, 163), (5, 10)):
            full, drawn = self.views[n], schemas.without_robots(self.views[n], names)
            self.assertIn('NeodraDynamics Neo1', full.robots)
            self.assertNotIn('NeodraDynamics Neo1', drawn.robots)
            self.assertEqual(len(drawn.robots), len(full.robots) - 1)
            for rows in (drawn.joints, drawn.parts, drawn.boards, drawn.sensors):
                self.assertFalse([x for x in rows if x.robot == 'NeodraDynamics Neo1'], msg=n)
            self.assertNotIn('NeodraDynamics Neo1', drawn.constants)
            # The table: every robot of the file, the Neo1 marked; its title counts the robots drawn.
            rows = schemas.robots_table_rows(full, names)
            self.assertEqual(len(rows), len(full.robots))
            self.assertEqual([r.name for r in rows if r.outlier], ['NeodraDynamics Neo1'], msg=n)
            pages = schemas.taken_apart_type_pages(f'categories/{n}_type', full, n, counted, names, drawn)
            from matplotlib.text import Text
            texts = {name: [t.get_text() for t in figure.findobj(Text)] for name, figure in pages}
            marked = [name for name, words in texts.items() if 'NeodraDynamics Neo1 *' in words]
            self.assertEqual(len(marked), 1, msg=n)
            self.assertTrue(any('* an outlier, not drawn: built as a few, never in large numbers.' in t
                                for t in texts[marked[0]]), msg=n)
            self.assertTrue(any(f'all its {robots} robots with a mass' in t for t in texts[marked[0]]), msg=n)
            self.assertFalse(any('an outlier' in t for name, words in texts.items() if name not in marked
                                 for t in words), msg=n)
            readable_pages(self, pages)
            # The card: the robots drawn and their masses without it, and the sentence saying so.
            card = schemas.type_card_text(n, 'Anchor', drawn, counted, True, [r for r in outliers if n in r.types])
            self.assertIn(f'Its {robots} robots of the register with a mass: each drawn from its own parts', card)
            self.assertIn('The Neo1, an outlier, is not drawn and not counted.', card)
            self.assertNotIn('1200', card)
            self.assertEqual(schemas.taken_count(n, counted, drawn)[:2], (robots, robots))
        # Its templates: neither (E27.7), so 172 robots and versions of type 3 drawn, not 173.
        self.assertEqual(schemas.template_shares(schemas.without_robots(self.views[3], names)), (135, 120, 172))
        # No outlier: the type as it was.
        self.assertIs(schemas.without_robots(self.views[4], names), self.views[4])
        self.assertEqual(schemas.type_card_text(4, 'Anchor', self.views[4], counted, True, []),
                         schemas.type_card_text(4, 'Anchor', self.views[4], self.register, True))


    def test_the_outlier_row_as_every_row(self):
        # Matthias, 2026-11-05, "Yes, all ten" (open item 4): the Neo1's 1,200 kg ran the mass's scale of the robots
        # tables of types 3 and 5 to 1,600 kg; the scale runs to the largest robot drawn, the Neo1's row its mass
        # written, no bar, no dot.
        from matplotlib.text import Text
        from matplotlib.lines import Line2D
        names = schemas.outlier_names(schemas.outlier_robots(self.register, Params()), Params())
        for n in (3, 5):
            rows = schemas.robots_table_rows(self.views[n], names)
            pages = schemas.robots_table_pages(self.views[n], n, outliers=names)
            figure = next(f for f in pages if 'NeodraDynamics Neo1 *' in [t.get_text() for t in f.findobj(Text)])
            words = [t.get_text() for t in figure.findobj(Text)]
            self.assertIn('1200', words, msg=n)
            self.assertNotIn('1600', words, msg=n)
            lines = schemas.table_pages(rows)[pages.index(figure)]
            dots = [line for line in figure.findobj(Line2D) if line.get_marker() == 'o']
            self.assertEqual(len(dots), sum(1 for line in lines if line[0] == 'robot' and not line[1].outlier),
                             msg=n)


class TestMaterialFaults(Small):
    """The checks of the sheet 'Material Composition per Cat', each seen to catch the fault it guards."""

    def test_a_materials_sum_row_that_disagrees(self):
        faults = self.faults(material_changes={(6, 'Max (kg)'): 8})
        self.assertOneFault(faults, 6, 'the maximum of the materials adds up to 7.5 kg, but the sum row says 8 kg')

    def test_a_share_that_disagrees(self):
        faults = self.faults(material_changes={(4, 'Share of Category Material Mode (%)'): 0.5})
        self.assertOneFault(faults, 4, 'Aluminum alloys: the share says 50.00%, but its mode is 60.00% of the sum')

    def test_an_unallocated_row_that_disagrees_with_the_parts(self):
        faults = self.faults(material_changes={(10, 'Mode (kg)'): 3})
        self.assertOneFault(faults, 10, "the unallocated row says 3 kg against the parts' sum")

    def test_an_unallocated_row_that_disagrees_with_the_stated_mass(self):
        faults = self.faults(material_changes={(10, 'Max (kg)'): 2})
        self.assertOneFault(faults, 10, 'the unallocated row says 2 kg against the stated mass')

    def test_a_material_out_of_order(self):
        faults = self.faults(material_changes={(5, 'Min (kg)'): 2.5, (6, 'Min (kg)'): 4.5})
        self.assertOneFault(faults, 5, 'Copper conductors: not in order')

    def test_a_material_coloured_against_its_evidence(self):
        faults = self.faults(material_changes={(4, 'Material Family'): ('fill', 'FFFFF2CC')})
        self.assertOneFault(faults, 4, 'its evidence, Estimate, is coloured FFFCE4D6')


class SmallLists(Small):
    """Builds the small workbook and its shared lists, and checks both."""

    def lists_faults(self, parts=None, materials=None, lists=None, splits=None, battery=None, cells=None,
                     rows=None):
        """The faults of the small workbook and its shared lists; with `battery`, also of its sheet Battery cells,
        checked against the small element recipes (with `cells` instead of CELLS when given); with `rows`, also of
        the sheet Rows of the recipes."""
        with tempfile.TemporaryDirectory() as folder:
            build(os.path.join(folder, 'small.xlsx'))
            build_lists(os.path.join(folder, 'lists.xlsx'), parts, materials, lists, splits, battery)
            build_recipes(os.path.join(folder, 'recipes.xlsx'), cells, recipe=RECIPE + NESTED, rows=rows)
            self.book = schemas.read_workbook(os.path.join(folder, 'small.xlsx'), Params())
            self.lists = schemas.read_shared_lists(os.path.join(folder, 'lists.xlsx'))
            self.recipes = schemas.read_element_recipes(os.path.join(folder, 'recipes.xlsx'))
        faults = schemas.check_workbook(self.book, Params()) + schemas.check_shared_lists(self.book, self.lists,
                                                                                          Params())
        if battery is not None:
            faults += schemas.check_battery_cells(self.book, self.lists, self.recipes, Params())
        if rows is not None:
            faults += schemas.check_material_recipes(self.book, self.lists, self.recipes, Params())
        return faults

    def assertFaultSays(self, faults, words):
        self.assertEqual(len(faults), 1, [f.text for f in faults])
        self.assertIn(words, faults[0].text)


class TestSharedLists(SmallLists):

    def test_the_small_lists_are_read_without_fault_and_add_up(self):
        self.assertEqual(self.lists_faults(), [])
        one, two = self.book.parts_lists[1], self.book.parts_lists[2]
        self.assertEqual(schemas.by_view(one, self.lists, 'group'), {'Joint drives': 4, 'Frame': 1})
        self.assertEqual(schemas.by_view(one, self.lists, 'region'), {'Legs': 4, 'Whole body': 1})
        self.assertEqual(schemas.by_material(self.book.materials_lists[1], self.lists), {'Aluminium alloys': 3, 'Copper': 2})
        self.assertEqual(schemas.by_material(self.book.materials_lists[2], self.lists),
                         {'Battery cells': 4, 'Not allocated': 2})
        self.assertEqual(schemas.motors_of(one, self.lists), 2)
        self.assertEqual(schemas.motors_of(two, self.lists), 0)

    def test_a_split_counts_the_mass_of_one_unit_per_unit(self):
        parts = [(1, 4, 'Knee actuator', 'Joint drives', '', 'Legs 1; Torso 1', 2, 'Split.')] + PLACED_PARTS[1:]
        self.assertEqual(self.lists_faults(parts), [])
        regions = schemas.by_view(self.book.parts_lists[1], self.lists, 'region')
        self.assertEqual(regions, {'Legs': 2, 'Torso': 2, 'Whole body': 1})

    def test_a_part_not_placed(self):
        self.assertFaultSays(self.lists_faults(PLACED_PARTS[:1] + PLACED_PARTS[2:]), 'Frame (row 5')

    def test_a_part_placed_twice(self):
        self.assertFaultSays(self.lists_faults(PLACED_PARTS + PLACED_PARTS[:1]), 'placed a second time')

    def test_a_part_under_another_name(self):
        parts = [(1, 4, 'Knee motor', 'Joint drives', 'Legs', '', 2, '')] + PLACED_PARTS[1:]
        self.assertFaultSays(self.lists_faults(parts), "row 4 is 'Knee actuator' in the workbook, not 'Knee motor'")

    def test_a_part_under_another_robot_type(self):
        parts = [(2, 4, 'Knee actuator', 'Joint drives', 'Legs', '', 2, '')] + PLACED_PARTS[1:]
        self.assertFaultSays(self.lists_faults(parts), 'robot type 2, but the workbook has it in 1')

    def test_a_part_group_not_in_the_lists(self):
        parts = [(1, 4, 'Knee actuator', 'Motors', 'Legs', '', 2, '')] + PLACED_PARTS[1:]
        self.assertFaultSays(self.lists_faults(parts), "the part group 'Motors' is not in the sheet Lists")

    def test_a_body_region_not_in_the_lists(self):
        parts = [(1, 4, 'Knee actuator', 'Joint drives', 'Feet', '', 2, '')] + PLACED_PARTS[1:]
        self.assertFaultSays(self.lists_faults(parts), "the body region 'Feet' is not in the sheet Lists")

    def test_a_region_and_a_split_at_once(self):
        parts = [(1, 4, 'Knee actuator', 'Joint drives', 'Legs', 'Legs 2', 2, '')] + PLACED_PARTS[1:]
        self.assertFaultSays(self.lists_faults(parts), 'give either one body region or a split by units')

    def test_a_split_that_does_not_add_up(self):
        parts = [(1, 4, 'Knee actuator', 'Joint drives', '', 'Legs 1; Torso 2', 2, '')] + PLACED_PARTS[1:]
        self.assertFaultSays(self.lists_faults(parts), 'the split adds up to 3 units, but the part has 2')

    def test_more_motors_than_units(self):
        parts = [(1, 4, 'Knee actuator', 'Joint drives', 'Legs', '', 3, '')] + PLACED_PARTS[1:]
        self.assertFaultSays(self.lists_faults(parts), 'the number of motors must be a whole number from 0 to its 2')

    def test_a_material_name_not_placed(self):
        self.assertFaultSays(self.lists_faults(materials=PLACED_MATERIALS[:1] + PLACED_MATERIALS[2:]),
                             "'Copper conductors'")

    def test_a_shared_material_not_in_the_lists(self):
        materials = [('Aluminum alloys', 'Brass', '')] + PLACED_MATERIALS[1:]
        self.assertFaultSays(self.lists_faults(materials=materials), "the shared material 'Brass' is not")

    def test_a_material_placed_in_not_allocated(self):
        materials = [('Aluminum alloys', 'Not allocated', '')] + PLACED_MATERIALS[1:]
        self.assertFaultSays(self.lists_faults(materials=materials), "the shared material 'Not allocated'")

    def test_a_material_name_the_workbook_does_not_have(self):
        materials = PLACED_MATERIALS + [('Gold', 'Copper', '')]
        self.assertFaultSays(self.lists_faults(materials=materials), "'Gold' is not a material name of the workbook")

    def test_the_page_of_a_robot_type_is_drawn(self):
        self.lists_faults()
        with tempfile.TemporaryDirectory() as folder:
            path = os.path.join(folder, 'categories', '1_small_shared_lists.png')
            schemas.draw_shared_lists(self.book.categories[0], self.book.parts_lists[1],
                                      self.book.materials_lists[1], self.lists, [], path, Params())
            self.assertTrue(os.path.exists(path))


class TestSplits(SmallLists):
    """A material name split by an estimate (point 9 of SHARED_LISTS.md). In the small workbook, robot type 1's
    'Copper conductors' (1 / 2 / 3 kg) is split into electronics (10 / 20 / 30 %) and copper as the remainder."""

    LISTS = LISTS + [('Material', 'Boards and components')]
    MATERIALS = [PLACED_MATERIALS[0], ('Copper conductors', 'Split', 'Point 9.'), PLACED_MATERIALS[2]]
    SPLIT = [(1, 'Copper conductors', 'Boards and components', 0.1, 0.2, 0.3, '', 'E', 'Basis.', 'Decided.'),
             (1, 'Copper conductors', 'Copper', None, None, None, 'Yes', 'E', 'The rest.', 'Decided.')]

    def split_faults(self, splits=None, materials=None):
        return self.lists_faults(materials=self.MATERIALS if materials is None else materials, lists=self.LISTS,
                                 splits=self.SPLIT if splits is None else splits)

    def test_a_split_is_read_and_adds_back_to_the_material(self):
        self.assertEqual(self.split_faults(), [])
        materials = self.book.materials_lists[1]
        totals = schemas.by_material(materials, self.lists)
        self.assertEqual(set(totals), {'Aluminium alloys', 'Copper', 'Boards and components'})
        self.assertAlmostEqual(totals['Boards and components'], 0.4)
        self.assertAlmostEqual(totals['Copper'], 1.6)
        self.assertAlmostEqual(sum(totals.values()), 5)
        rows = schemas.material_rows(materials, self.lists)
        for name, expected in (('Boards and components', (0.1, 0.4, 0.9)), ('Copper', (0.7, 1.6, 2.7))):
            for got, want in zip(rows[name][0], expected):
                self.assertAlmostEqual(got, want, msg=name)

    def test_a_split_without_a_remainder(self):
        self.assertFaultSays(self.split_faults(self.SPLIT[:1]), 'exactly one remainder, not 0')

    def test_a_split_with_two_remainders(self):
        two = [self.SPLIT[1], (1, 'Copper conductors', 'Boards and components', None, None, None, 'Yes', 'E', '', '')]
        self.assertFaultSays(self.split_faults(two), 'exactly one remainder, not 2')

    def test_shares_out_of_order(self):
        rows = [(1, 'Copper conductors', 'Boards and components', 0.3, 0.2, 0.4, '', 'E', '', ''), self.SPLIT[1]]
        self.assertFaultSays(self.split_faults(rows), 'the shares must be in order between 0 and 1')

    def test_shares_that_leave_the_remainder_below_zero(self):
        rows = [(1, 'Copper conductors', 'Boards and components', 0.5, 0.8, 1.0, '', 'E', '', ''),
                (1, 'Copper conductors', 'Aluminium alloys', 0.1, 0.1, 0.2, '', 'E', '', ''), self.SPLIT[1]]
        self.assertFaultSays(self.split_faults(rows), 'the largest shares add up to 1.2')

    def test_a_split_not_labelled_as_an_estimate(self):
        rows = [(1, 'Copper conductors', 'Boards and components', 0.1, 0.2, 0.3, '', 'Direct', '', ''), self.SPLIT[1]]
        self.assertFaultSays(self.split_faults(rows), "labelled 'E', not 'Direct'")

    def test_a_piece_in_mixed(self):
        rows = [(1, 'Copper conductors', 'Other', 0.1, 0.2, 0.3, '', 'E', '', ''), self.SPLIT[1]]
        self.assertFaultSays(self.split_faults(rows), "the piece 'Other' is not a material")

    def test_a_split_whose_material_row_does_not_say_split(self):
        self.assertFaultSays(self.split_faults(materials=PLACED_MATERIALS), "does not say 'Split'")

    def test_a_material_row_saying_split_without_a_split(self):
        self.assertFaultSays(self.split_faults(splits=[]), "it says 'Split', but the sheet Splits has no rows")

    def test_the_pages_show_the_split(self):
        self.split_faults()
        with tempfile.TemporaryDirectory() as folder:
            for draw, name in ((schemas.draw_shared_lists, 'lists.png'), (schemas.draw_robot, 'robot.png')):
                path = os.path.join(folder, name)
                args = (self.book.categories[0], self.book.parts_lists[1], self.book.materials_lists[1], self.lists)
                draw(*args, [], path, Params()) if draw is schemas.draw_shared_lists else draw(*args, path, Params())
                self.assertTrue(os.path.exists(path))


class TestElementRecipes(unittest.TestCase):
    """The element recipes (data/researched/element_recipes.xlsx): Matthias, 2026-10-26, "I agree with the element
    recipe of the NMC and LFP cylindrical cells as proposed in E1.7i"."""

    def recipe_faults(self, compounds=None, recipe=None):
        with tempfile.TemporaryDirectory() as folder:
            build_recipes(os.path.join(folder, 'recipes.xlsx'), compounds=compounds, recipe=recipe)
            self.recipes = schemas.read_element_recipes(os.path.join(folder, 'recipes.xlsx'))
        return schemas.check_element_recipes(self.recipes, Params())

    def assertFaultSays(self, faults, words):
        self.assertEqual(len(faults), 1, [f.text for f in faults])
        self.assertIn(words, faults[0].text)

    def test_a_formula_gives_the_mass_shares_of_its_elements(self):
        shares = schemas.composition('LiFePO4')
        self.assertAlmostEqual(shares['Fe'], 55.845 / (6.94 + 55.845 + 30.974 + 4 * 15.999))
        self.assertAlmostEqual(sum(shares.values()), 1)
        self.assertAlmostEqual(schemas.composition('SiO0.64')['Si'], 28.085 / (28.085 + 0.64 * 15.999))
        self.assertEqual(schemas.composition('C 0.9; H 0.1'), {'C': 0.9, 'H': 0.1})

    def test_the_small_recipe_is_read_without_fault_and_adds_up(self):
        self.assertEqual(self.recipe_faults(), [])
        iron = element_shares(self.recipes, 'Test recipe', {'Can': 'Iron can'})
        plated = element_shares(self.recipes, 'Test recipe', {'Can': 'Plated can'})
        lipf6 = schemas.composition('LiPF6')
        for shares in (iron, plated):
            self.assertAlmostEqual(sum(shares.values()), 1)
            self.assertAlmostEqual(shares['C'], 0.7)
            self.assertAlmostEqual(shares['F'], 0.1 * lipf6['F'])
        self.assertAlmostEqual(iron['Fe'], 0.2)
        self.assertAlmostEqual(plated['Ni'], 0.02)
        self.assertAlmostEqual(plated['Fe'], 0.18)

    def test_an_item_as_metal_is_read_and_only_one_elements_metal(self):
        # EVIDENCE.md E17 (Matthias, 2026-11-02, "Yes, agree E17"): an item marked 'As metal' is a part of its
        # element's own metal (a copper part, a foil, a nickel strip); every other item's elements are bound in alloys
        # and compounds. Only an item made of one element's compound can be so.
        pure = [('Pure iron', '', 'Fe', None, None, None, 'Yes', None, 'Iron', '', 'S', '', 'Yes')]
        self.assertEqual(self.recipe_faults(recipe=RECIPE + pure), [])
        marked = {(i.recipe, i.item): i.as_metal for i in self.recipes.items}
        self.assertTrue(marked[('Pure iron', 'Fe')])
        self.assertFalse(marked[('Test recipe', 'Plating')])
        mixed = [('Mixed', '', 'Mix', None, None, None, 'Yes', None, 'Half and half', '', 'E', '', 'Yes')]
        self.assertFaultSays(self.recipe_faults(recipe=RECIPE + mixed), "one element's metal")
        group = [(*RECIPE[0][:12], 'Yes')] + RECIPE[1:]
        self.assertFaultSays(self.recipe_faults(recipe=group), "one element's metal")
        wrong = [(*pure[0][:12], 'Maybe')]
        self.assertFaultSays(self.recipe_faults(recipe=RECIPE + wrong), "'Yes' or empty")

    def test_a_composition_that_does_not_add_up(self):
        compounds = COMPOUNDS[:4] + [('Half and half', 'C 0.5; H 0.4', '')]
        self.assertFaultSays(self.recipe_faults(compounds=compounds), 'add up to 0.9, not 1')

    def test_a_composition_that_cannot_be_read(self):
        compounds = COMPOUNDS[:4] + [('Half and half', 'carbon and hydrogen', '')]
        self.assertFaultSays(self.recipe_faults(compounds=compounds), 'cannot be read')

    def test_an_element_that_has_no_atomic_mass(self):
        compounds = COMPOUNDS[:4] + [('Half and half', 'Xy2', '')]
        self.assertFaultSays(self.recipe_faults(compounds=compounds), "'Xy'")

    def test_a_compound_not_in_the_sheet_compounds(self):
        recipe = RECIPE[:6] + [('Test recipe', '', 'Rest', None, None, None, 'Yes', None, 'Graphene', '', 'E', '')]
        self.assertFaultSays(self.recipe_faults(recipe=recipe), "the compound 'Graphene' is not in the sheet")

    def test_a_group_with_two_remainders(self):
        recipe = RECIPE[:5] + [('Test recipe', '', 'Salt', None, None, None, 'Yes', None, 'LiPF6', '', 'E', ''),
                               RECIPE[6]]
        self.assertFaultSays(self.recipe_faults(recipe=recipe), 'exactly one remainder, not 2')

    def test_alternatives_whose_probabilities_do_not_add_up_to_one(self):
        recipe = RECIPE[:1] + [RECIPE[1][:7] + (0.6,) + RECIPE[1][8:]] + RECIPE[2:]
        self.assertFaultSays(self.recipe_faults(recipe=recipe), 'probabilities add up to 1.1')

    def test_shares_out_of_order(self):
        recipe = RECIPE[:5] + [('Test recipe', '', 'Salt', 0.15, 0.1, 0.2, '', None, 'LiPF6', '', 'E', '')] + RECIPE[6:]
        self.assertFaultSays(self.recipe_faults(recipe=recipe), 'in order between 0 and 1')

    def test_shares_that_leave_the_remainder_below_zero(self):
        recipe = RECIPE[:5] + [('Test recipe', '', 'Salt', 0.5, 0.7, 0.9, '', None, 'LiPF6', '', 'E', '')] + RECIPE[6:]
        self.assertFaultSays(self.recipe_faults(recipe=recipe), 'the largest shares add up to 1.1')

    def test_an_item_within_an_item_that_does_not_exist(self):
        recipe = RECIPE + [('Test recipe', 'Lid', 'Rivet', 0.1, 0.1, 0.1, '', None, 'Iron', '', 'E', '')]
        self.assertFaultSays(self.recipe_faults(recipe=recipe), "within 'Lid', which is not an item")

    def test_a_recipe_within_a_recipe(self):
        self.assertEqual(self.recipe_faults(recipe=RECIPE + NESTED), [])
        shares = element_shares(self.recipes, 'Outer')
        self.assertAlmostEqual(shares['Fe'], 0.4)
        self.assertAlmostEqual(shares['C'], 0.6 * (0.5 + 0.5 * 0.5))
        self.assertAlmostEqual(shares['H'], 0.6 * 0.5 * 0.5)
        self.assertAlmostEqual(sum(shares.values()), 1)

    def test_recipes_that_contain_each_other(self):
        recipe = RECIPE + NESTED[:1] + [('Inner', '', 'Mix', None, None, None, 'Yes', None, 'Outer', '', 'E', '')] + \
            NESTED[2:]
        self.assertFaultSays(self.recipe_faults(recipe=recipe), 'contain themselves')

    def test_a_name_that_is_both_a_compound_and_a_recipe(self):
        recipe = RECIPE + [('Carbon', '', 'Coal', None, None, None, 'Yes', None, 'Iron', '', 'E', '')]
        self.assertFaultSays(self.recipe_faults(recipe=recipe), "'Carbon' is both a compound and a recipe")


class TestMaterialRecipes(SmallLists):
    """Which recipe each workbook row of a shared material follows (sheet Rows of element_recipes.xlsx): Matthias,
    2026-10-26, "Yes, enter the plastics recipe now as laid out"."""

    ROWS = [(1, 'Copper conductors', 'Copper', 'Outer', 'For the tests.')]
    REST = [battery_row('Rest', 'Copper', share=(0.1, 0.2, 0.3)), battery_row('Rest', 'Not allocated', remainder='Yes')]

    def test_every_piece_has_its_recipe(self):
        self.assertEqual(self.lists_faults(rows=self.ROWS), [])

    def test_a_piece_of_a_covered_material_without_a_row(self):
        faults = self.lists_faults(battery=BATTERY[:2] + self.REST, rows=self.ROWS)
        self.assertFaultSays(faults, "robot type 2: 'Battery materials' in Copper has no row in the sheet Rows")

    def test_a_row_for_a_piece_that_does_not_exist(self):
        rows = self.ROWS + [(1, 'Gold', 'Copper', 'Outer', '')]
        self.assertFaultSays(self.lists_faults(rows=rows), "robot type 1 has no piece 'Gold' in Copper")

    def test_a_row_naming_a_recipe_that_does_not_exist(self):
        rows = [(1, 'Copper conductors', 'Copper', 'Bronze', '')]
        self.assertFaultSays(self.lists_faults(rows=rows), "the recipe 'Bronze' is not in the sheet Recipe")

    def test_a_piece_with_two_rows(self):
        self.assertFaultSays(self.lists_faults(rows=self.ROWS * 2), 'has a second row')


class TestBatteryCells(SmallLists):
    """The battery as cells only, counted from each pack's voltage and capacity: Matthias, 2026-10-26, "The number of
    cells, which also defines the cell mass depends on the voltage, which these batteries have and the robots use"."""

    def test_the_cells_are_counted_and_the_rest_goes_to_not_allocated(self):
        self.assertEqual(self.lists_faults(battery=BATTERY), [])
        materials = self.book.materials_lists[2]
        cells = schemas.battery_cells(materials, self.lists, self.recipes)
        for got, want in zip(cells, (0.9, 0.95, 1.0)):
            self.assertAlmostEqual(got, want)
        totals = schemas.by_material(materials, self.lists, self.recipes)
        self.assertAlmostEqual(totals['Battery cells'], 0.95)
        self.assertAlmostEqual(totals['Not allocated'], 2 + 4 - 0.95)
        self.assertAlmostEqual(sum(totals.values()), 6)
        # Without the recipes, the workbook's row as it is.
        self.assertEqual(schemas.by_material(materials, self.lists), {'Battery cells': 4, 'Not allocated': 2})

    def test_a_rest_split_among_materials_adds_back_to_the_row(self):
        rest = [battery_row('Rest', 'Copper', share=(0.1, 0.2, 0.3)), battery_row('Rest', 'Aluminium alloys', remainder='Yes')]
        self.assertEqual(self.lists_faults(battery=BATTERY[:2] + rest), [])
        totals = schemas.by_material(self.book.materials_lists[2], self.lists, self.recipes)
        self.assertAlmostEqual(totals['Copper'], 0.2 * (4 - 0.95))
        self.assertAlmostEqual(totals['Aluminium alloys'], 0.8 * (4 - 0.95))
        self.assertAlmostEqual(sum(totals.values()), 6)
        rows = schemas.material_rows(self.book.materials_lists[2], self.lists, self.recipes)
        for got, want in zip(rows['Copper'][0], (0.1 * (3 - 1.0), 0.2 * (4 - 0.95), 0.3 * (5 - 0.9))):
            self.assertAlmostEqual(got, want)

    def test_a_cell_not_in_the_sheet_cells(self):
        battery = [battery_row('Build', 'Cell Z', 10, 2, 1, 36, 4)] + BATTERY[2:]
        self.assertFaultSays(self.lists_faults(battery=battery), "the cell 'Cell Z' is not in the sheet Cells")

    def test_cells_in_parallel_that_miss_the_capacity(self):
        battery = [battery_row('Build', 'Cell A', 10, 1, 1, 36, 4)] + BATTERY[2:]
        self.assertFaultSays(self.lists_faults(battery=battery), 'is 50 % off the pack\'s 4 Ah')

    def test_cells_in_series_that_miss_the_voltage(self):
        battery = [battery_row('Build', 'Cell A', 12, 2, 1, 36, 4)] + BATTERY[2:]
        self.assertFaultSays(self.lists_faults(battery=battery), "more than one cell's voltage from the pack's 36 V")

    def test_cells_heavier_than_the_pack_allows(self):
        battery = [battery_row('Build', 'Cell A', 10, 2, 1, 36, 4, pack_kg=1.0)] + BATTERY[2:]
        self.assertFaultSays(self.lists_faults(battery=battery), "more than 85 % of the pack's 1 kg")

    def test_a_build_with_neither_cells_in_series_nor_an_energy(self):
        battery = [battery_row('Build', 'Cell A')] + BATTERY[2:]
        self.assertFaultSays(self.lists_faults(battery=battery), 'give the cells in series, in parallel and the packs')

    def test_a_build_from_the_energy_counts_whole_cells(self):
        battery = [battery_row('Build', 'Cell A', kwh=0.1)] + BATTERY[2:]   # 0.1 kWh / 7.2 Wh = 13.9: 14 cells
        self.assertEqual(self.lists_faults(battery=battery), [])
        self.assertAlmostEqual(schemas.battery_cells(self.book.materials_lists[2], self.lists, self.recipes)[1], 0.7)

    def test_a_rest_without_a_remainder(self):
        battery = BATTERY[:2] + [battery_row('Rest', 'Not allocated')]
        self.assertFaultSays(self.lists_faults(battery=battery), 'exactly one remainder, not 0')

    def test_a_rest_to_a_material_that_can_fall_below_zero(self):
        cells = [('Cell A', 'NMC', '18650', 3.6, 2.0, 200, None, 'Test recipe', '', 'Test')] + CELLS[1:]
        rest = [battery_row('Rest', 'Copper', remainder='Yes')]
        self.assertFaultSays(self.lists_faults(battery=BATTERY[:2] + rest, cells=cells), 'can fall below zero')

    def test_a_battery_row_both_kept_and_built(self):
        battery = BATTERY + [battery_row('Kept', '')]
        self.assertFaultSays(self.lists_faults(battery=battery), 'both kept and built')

    def test_a_kept_battery_row_names_the_recipe_of_its_cells(self):
        # Matthias, 2026-10-26: "Robot types 2 and 6 both get NMC cells with a liquid electrolyte, using the car file's
        # NMC recipe" (EVIDENCE.md E1.7e). A kept row's cells follow the recipe it names, for 02_composition.py.
        self.assertEqual(self.lists_faults(battery=[battery_row('Kept', 'Test recipe')]), [])
        for name in ('', 'Bronze'):
            faults = self.lists_faults(battery=[battery_row('Kept', name)])
            self.assertFaultSays(faults, f"a kept battery row names the recipe its cells follow; '{name}' is not in "
                                         'the sheet Recipe')

    def test_a_battery_row_without_any_row_in_the_sheet(self):
        self.assertFaultSays(self.lists_faults(battery=[]), "no row in the sheet Battery cells")

    def test_a_build_not_labelled_as_an_estimate(self):
        battery = [battery_row('Build', 'Cell A', 10, 2, 1, 36, 4, label='Direct')] + BATTERY[2:]
        self.assertFaultSays(self.lists_faults(battery=battery), "labelled 'E', not 'Direct'")

    def test_the_robot_page_shows_the_cells(self):
        self.lists_faults(battery=BATTERY)
        with tempfile.TemporaryDirectory() as folder:
            path = os.path.join(folder, '2_robot.png')
            schemas.draw_robot(self.book.categories[1], self.book.parts_lists[2], self.book.materials_lists[2],
                               self.lists, path, Params(), recipes=self.recipes)
            self.assertTrue(os.path.exists(path))


class TestRobotPage(SmallLists):
    """The one-view schema of a robot type: Matthias, 2026-10-26, "I want theat one can understand the robot and
    its compostion and parts in one vew"."""

    def category(self, anchor, height_and_mass):
        return schemas.Category(1, 'Small', '', height_and_mass, '', anchor, 2)

    def test_the_height_of_the_anchor_robot_where_the_workbook_gives_it(self):
        height, note = schemas.robot_height(self.category('Unitree G1 (China)\n1.32 m | 35.0 kg', 'Height: 1–2 m'))
        self.assertEqual((height, note), (1.32, ''))

    def test_otherwise_the_middle_of_the_category_range_said_on_the_page(self):
        height, note = schemas.robot_height(self.category('Atlas (US)', 'Height: ~1.73–1.85 m\nMass: 73–90 kg'))
        self.assertAlmostEqual(height, 1.79)
        self.assertIn('middle of the category\'s height range, 1.73–1.85 m', note)

    def test_without_any_height_the_tallest(self):
        height, note = schemas.robot_height(self.category('Robot', 'Mass: 50 kg'))
        self.assertEqual(height, schemas.TALLEST)
        self.assertTrue(note)

    def test_labels_keep_their_order_and_their_distance(self):
        placed = schemas.spread([5.0, 1.0, 1.1, 1.15], 0.5, 1.0, 6.0)
        self.assertEqual(placed[1:], [1.0, 1.5, 2.0])
        self.assertEqual(placed[0], 5.0)
        crowded = schemas.spread([5.9, 5.95, 6.0], 0.5, 1.0, 6.0)
        self.assertEqual(crowded, [5.0, 5.5, 6.0])

    def test_the_motors_of_a_split_part_follow_its_units(self):
        parts = [(1, 4, 'Knee actuator', 'Joint drives', '', 'Legs 1; Torso 1', 2, 'Split.')] + PLACED_PARTS[1:]
        self.lists_faults(parts)
        self.assertEqual(schemas.motors_by_region(self.book.parts_lists[1], self.lists), {'Legs': 1, 'Torso': 1})

    def test_bounds_add_up_the_minimums_and_the_maximums(self):
        self.assertEqual(schemas.bounds([(1, 2, 3), (0.5, 1, 1.5), (None, 4, None)]), (1.5, 4.5))

    def test_the_page_is_drawn(self):
        self.lists_faults()
        with tempfile.TemporaryDirectory() as folder:
            for n in (1, 2):
                path = os.path.join(folder, 'categories', f'{n}_robot.png')
                schemas.draw_robot(self.book.categories[n - 1], self.book.parts_lists[n],
                                   self.book.materials_lists[n], self.lists, path, Params())
                self.assertTrue(os.path.exists(path))


class TestTheWorkbook(unittest.TestCase):
    """The real workbook, as 01 reads it; skipped where the workbook is not on disk."""

    def test_six_categories_68_parts_and_no_fault(self):
        params = Params()
        path = absolute(params.data.workbook)
        if not os.path.exists(path):
            self.skipTest(f'{params.data.workbook} is not on disk')
        book = schemas.read_workbook(path, params)
        self.assertEqual([c.number for c in book.categories], [1, 2, 3, 4, 5, 6])
        self.assertEqual(sum(len(pl.parts) for pl in book.parts_lists.values()), 68)
        self.assertEqual(schemas.check_workbook(book, params), [])
        # The two numbers the overview leans on, read by hand from the workbook (rows 77 and 78).
        heavy = book.parts_lists[5]
        self.assertEqual((heavy.sum_kg[1], heavy.stated_mass_kg), (103.4, 90.0))
        self.assertTrue(re.match(r'Notional', book.categories[5].anchor))
        self.assertEqual(sum(len(ml.materials) for ml in book.materials_lists.values()), 59)

    def test_the_shared_lists_place_everything_and_add_up(self):
        params = Params()
        if not (os.path.exists(absolute(params.data.workbook)) and os.path.exists(absolute(params.data.shared_lists))):
            self.skipTest('the workbook or the shared lists are not on disk')
        book = schemas.read_workbook(absolute(params.data.workbook), params)
        lists = schemas.read_shared_lists(absolute(params.data.shared_lists))
        self.assertEqual(schemas.check_shared_lists(book, lists, params), [])
        self.assertEqual((len(lists.parts), len(lists.materials)), (68, 35))
        for n, parts_list in book.parts_lists.items():
            mode = parts_list.sum_kg[1]
            for totals in (schemas.by_view(parts_list, lists, 'group'), schemas.by_view(parts_list, lists, 'region'),
                           schemas.by_material(book.materials_lists[n], lists)):
                self.assertAlmostEqual(sum(totals.values()), mode, places=6, msg=f'robot type {n}')
        self.assertEqual([schemas.motors_of(book.parts_lists[n], lists) for n in range(1, 7)], [23, 31, 52, 30, 28, 14])
        # Point 9: robot type 3's 'Electrical & magnetics group' (4.2 kg at the mode), split by the shares of robot
        # types 2, 4 and 5: magnets 30 %, electronics 20 %, copper the remaining 50 %.
        three = schemas.by_material(book.materials_lists[3], lists)
        for name, mode in (('NdFeB magnets', 1.26), ('Boards and components', 0.84), ('Copper', 2.1), ('Other', 2.3)):
            self.assertAlmostEqual(three[name], mode, places=6, msg=name)

    def test_the_materials_are_e19s_one_list(self):
        # EVIDENCE.md E19 (Matthias, 2026-11-02, "Yes, agree E19"): one fixed list of materials, each name what it is,
        # and every name of the workbook standing for one of them (question 5).
        params = Params()
        lists = schemas.read_shared_lists(absolute(params.data.shared_lists))
        self.assertEqual(lists.names[schemas.MATERIAL],
                         ['Copper', 'Brass', 'Nickel', 'Aluminium alloys', 'Magnesium alloys', 'Titanium alloy', 'Steel',
                          'Stainless steel', 'Electrical steel', 'NdFeB magnets', 'Battery cells', 'Boards and components',
                          'Plastics', 'Fibre composites', 'Ceramics', 'Other', 'Not allocated'])
        stands = {family: shared[0] for family, shared in lists.materials.items()}
        for family, material in (('Aluminum alloys', 'Aluminium alloys'), ('Titanium alloys', 'Titanium alloy'),
                                 ('Electrical steel', 'Electrical steel'), ('Gear steel', 'Steel'),
                                 ('Permanent magnets', 'NdFeB magnets'), ('Battery active materials', 'Battery cells'),
                                 ('Control electronics', 'Boards and components'), ('Miscellaneous / solder', 'Other'),
                                 ('Copper conductors', 'Copper')):
            self.assertEqual(stands[family], material, msg=family)

    def test_the_element_recipes_reproduce_what_matthias_agreed(self):
        params = Params()
        if not os.path.exists(absolute(params.data.element_recipes)):
            self.skipTest(f'{params.data.element_recipes} is not on disk')
        recipes = schemas.read_element_recipes(absolute(params.data.element_recipes))
        self.assertEqual(schemas.check_element_recipes(recipes, params), [])
        # EVIDENCE.md E1.7i + Dec 2026 Phase 2 overhaul (12.5 wt% electrolyte + NMC 622 / NCMA / LFP modern),
        # the recipes at their modes, % of the cell, for each can.
        expected = {('NMC cylindrical', 'Nickel-plated steel'): {'C': 28.10, 'Ni': 18.04, 'O': 17.21, 'Fe': 14.49,
                                                                 'Cu': 9.00, 'Al': 4.59, 'Li': 2.48, 'Co': 1.29},
                    ('NMC cylindrical', 'Stainless steel 304'): {'Ni': 18.97, 'Fe': 10.92, 'Cr': 2.68},
                    ('NMC 622 cylindrical', 'Nickel-plated steel'): {'C': 28.10, 'Ni': 12.58, 'Co': 4.09, 'Mn': 3.85,
                                                                     'Li': 2.49},
                    ('NCMA cylindrical', 'Nickel-plated steel'): {'C': 28.10, 'Ni': 18.00, 'Al': 5.06, 'Co': 1.04,
                                                                  'Li': 2.49},
                    ('LFP cylindrical', 'Nickel-plated steel'): {'Fe': 29.97, 'C': 25.40, 'O': 20.10, 'P': 7.83,
                                                                 'Li': 1.75, 'Ni': 0.30},
                    ('LFP cylindrical', 'Stainless steel 304'): {'Fe': 25.92, 'Ni': 1.36, 'Cr': 3.04},
                    ('LFP modern', 'Nickel-plated steel'): {'C': 27.21, 'Fe': 26.15, 'O': 21.70, 'P': 7.90,
                                                            'Cu': 7.80, 'Al': 3.93, 'Li': 1.77},
                    ('LFP modern', 'Aluminium prismatic can'): {'C': 27.21, 'Al': 16.93, 'Fe': 13.42, 'O': 21.70,
                                                                'P': 7.90, 'Cu': 7.80, 'Li': 1.77}}
        # The table was computed from the car file's cathode shares as EVIDENCE.md prints them (three decimals); the
        # workbook holds them to five, which moves a share by up to 0.02 percentage points. The compounds written as
        # mass shares are rounded to five decimals, so the elements add up to 1 within 0.00001.
        for (recipe, can), elements in expected.items():
            shares = element_shares(recipes, recipe, {'Can and cap': can})
            self.assertAlmostEqual(sum(shares.values()), 1, places=5)
            for element, percent in elements.items():
                self.assertAlmostEqual(shares[element] * 100, percent, delta=0.03, msg=f'{recipe}, {can}, {element}')

    def test_the_elements_as_metal_as_agreed(self):
        # EVIDENCE.md E17 (Matthias, 2026-11-02, "Yes, agree E17"; "The foils are recycled to the elements"): as metal
        # the copper of the material Copper (its recipe 'Copper metal'), the battery's nickel strips, and in the cells their
        # copper and aluminium foils and their nickel and aluminium tabs; everything else bound. The workbook's copper
        # of every robot type follows the recipe 'Copper metal' (question 8).
        params = Params()
        if not os.path.exists(absolute(params.data.element_recipes)):
            self.skipTest(f'{params.data.element_recipes} is not on disk')
        recipes = schemas.read_element_recipes(absolute(params.data.element_recipes))
        self.assertEqual(schemas.check_element_recipes(recipes, params), [])
        cells = ({(rec, item) for rec in ('NMC cylindrical', 'NMC 622 cylindrical', 'NCMA cylindrical')
                  for item in ('Copper foil', 'Aluminium foil', 'Nickel tabs', 'Aluminium tabs')}
                 | {(rec, item) for rec in ('LFP cylindrical', 'LFP modern')
                    for item in ('Copper foil', 'Aluminium foil')})   # LFP recipes: no tabs
        self.assertEqual({(i.recipe, i.item) for i in recipes.items if i.as_metal},
                         cells | {('Copper metal', 'Cu'), ('Nickel strip', 'Ni')})
        self.assertEqual(element_shares(recipes, 'Copper metal'), {'Cu': 1.0})
        rows = {(r.robot, r.family, r.shared): r.recipe for r in recipes.rows}
        for robot_type, family in ((1, 'Copper conductors'), (2, 'Copper conductors'),
                                   (3, 'Electrical & magnetics group'), (4, 'Electrical conductors'),
                                   (5, 'Copper conductors'), (6, 'Copper conductors')):
            self.assertEqual(rows[(robot_type, family, 'Copper')], 'Copper metal', msg=robot_type)

    def test_the_battery_cells_reproduce_what_matthias_agreed(self):
        params = Params()
        paths = [absolute(p) for p in (params.data.workbook, params.data.shared_lists, params.data.element_recipes)]
        if not all(os.path.exists(p) for p in paths):
            self.skipTest('the workbook, the shared lists or the element recipes are not on disk')
        book = schemas.read_workbook(paths[0], params)
        lists = schemas.read_shared_lists(paths[1])
        recipes = schemas.read_element_recipes(paths[2])
        self.assertEqual(schemas.check_battery_cells(book, lists, recipes, params), [])
        # EVIDENCE.md E1.7j and E1.7k: min / mode (the median of the builds) / max, kg.
        for n, expected in ((1, (1.74, 1.81, 1.95)), (3, (7.20, 7.335, 7.335)), (4, (2.60, 2.755, 2.92)),
                            (5, (9.80, 10.39, 11.03))):
            for got, want in zip(schemas.battery_cells(book.materials_lists[n], lists, recipes), expected):
                self.assertAlmostEqual(got, want, delta=0.006, msg=f'robot type {n}')
        for n in (2, 6):
            self.assertIsNone(schemas.battery_cells(book.materials_lists[n], lists, recipes))
            # E1.7e: their kept rows' cells follow the NMC recipe.
            self.assertEqual([(b.kind, b.name) for b in lists.battery if b.robot == n], [('Kept', 'NMC cylindrical')])
        # Cells only change where the kilograms sit, never how many there are.
        for n, parts_list in book.parts_lists.items():
            totals = schemas.by_material(book.materials_lists[n], lists, recipes)
            self.assertAlmostEqual(sum(totals.values()), parts_list.sum_kg[1], places=6, msg=f'robot type {n}')
        one = schemas.by_material(book.materials_lists[1], lists, recipes)
        rest = 2.5 - 1.81
        self.assertAlmostEqual(one['Battery cells'], 1.81, delta=0.006)
        self.assertAlmostEqual(one['Boards and components'], 0.5 + 0.165 * rest, delta=0.006)

    def test_the_plastics_recipes_reproduce_what_matthias_agreed(self):
        params = Params()
        paths = [absolute(p) for p in (params.data.workbook, params.data.shared_lists, params.data.element_recipes)]
        if not all(os.path.exists(p) for p in paths):
            self.skipTest('the workbook, the shared lists or the element recipes are not on disk')
        book = schemas.read_workbook(paths[0], params)
        lists = schemas.read_shared_lists(paths[1])
        recipes = schemas.read_element_recipes(paths[2])
        self.assertEqual(schemas.check_material_recipes(book, lists, recipes, params), [])
        # EVIDENCE.md E1.8c with the six values of E1.8d, % of each row at the modes (the TPU's soft segment taken as
        # the first alternative, polyester, as in the sandbox of V25). One decimal, so within 0.06.
        expected = {'Plastics, robot type 1, Engineering polymers': {'C': 75.2, 'O': 11.0, 'H': 7.8, 'N': 6.0},
                    'PC/ABS': {'C': 78.8, 'O': 13.2, 'H': 6.3, 'N': 1.7},
                    'Plastics, robot type 2, Engineering plastics': {'C': 71.8, 'N': 2.7, 'Si': 1.9, 'Ca': 1.1},
                    'Plastics, robot type 3, Engineering plastics': {'C': 61.1, 'O': 19.0, 'N': 5.1, 'P': 0.5},
                    'Plastics, robot type 4, Polymers & elastomers': {'C': 62.3, 'O': 21.0, 'N': 4.8, 'Si': 2.5},
                    'Plastics, robot type 5, Composites & polymers': {'C': 64.7, 'N': 4.6, 'Si': 3.7, 'Ca': 2.2},
                    'Plastics, robot type 5, Sealing elastomers': {'C': 44.7, 'O': 26.7, 'Si': 19.8, 'N': 2.0},
                    'Plastics, robot type 6, Reinforced polymers': {'C': 64.7, 'N': 4.6, 'Al': 1.1},
                    'Plastics, robot type 6, Protective ballistic fibers': {'C': 78.1, 'H': 9.3, 'O': 6.7, 'N': 5.9}}
        for recipe, elements in expected.items():
            shares = element_shares(recipes, recipe)
            self.assertAlmostEqual(sum(shares.values()), 1, places=6, msg=recipe)
            for element, percent in elements.items():
                self.assertAlmostEqual(shares[element] * 100, percent, delta=0.06, msg=f'{recipe}, {element}')

    def test_the_fibre_composite_recipes_reproduce_what_matthias_agreed(self):
        params = Params()
        paths = [absolute(p) for p in (params.data.workbook, params.data.shared_lists, params.data.element_recipes)]
        if not all(os.path.exists(p) for p in paths):
            self.skipTest('the workbook, the shared lists or the element recipes are not on disk')
        book = schemas.read_workbook(paths[0], params)
        lists = schemas.read_shared_lists(paths[1])
        recipes = schemas.read_element_recipes(paths[2])
        self.assertEqual(schemas.check_element_recipes(recipes, params), [])
        self.assertEqual(schemas.check_material_recipes(book, lists, recipes, params), [])
        rows = {(r.robot, r.family): r.recipe for r in recipes.rows if r.shared == 'Fibre composites'}
        self.assertEqual(set(rows), {(1, 'Carbon-fiber composite'), (2, 'Carbon-fiber composite'), (3, 'Fiber composites')})
        # EVIDENCE.md E1.9c, % of each row at the modes, with each of the two epoxies. One decimal, so within 0.06.
        expected = {('CFRP', 'Aromatic amine'): {'C': 87.2, 'O': 6.6, 'H': 2.5, 'N': 2.4, 'S': 1.3},
                    ('CFRP', 'Cycloaliphatic amine'): {'C': 89.0, 'O': 5.4, 'H': 3.3, 'N': 2.4},
                    (rows[(3, 'Fiber composites')], 'Aromatic amine'): {'C': 54.1, 'O': 22.5, 'Si': 8.7, 'Ca': 5.1,
                                                                         'S': 1.2},
                    (rows[(3, 'Fiber composites')], 'Cycloaliphatic amine'): {'C': 55.7, 'O': 21.4, 'Si': 8.7,
                                                                               'H': 2.9}}
        self.assertEqual(rows[(1, 'Carbon-fiber composite')], 'CFRP')
        for (recipe, epoxy), elements in expected.items():
            shares = element_shares(recipes, recipe, {'Epoxy system': epoxy})
            self.assertAlmostEqual(sum(shares.values()), 1, places=6, msg=recipe)
            self.assertEqual('S' in shares, epoxy == 'Aromatic amine', msg=recipe)
            for element, percent in elements.items():
                self.assertAlmostEqual(shares[element] * 100, percent, delta=0.06, msg=f'{recipe}, {epoxy}, {element}')

    def test_the_aluminium_recipes_reproduce_what_matthias_agreed(self):
        # Matthias, 2026-10-27: "I agree with the aluminium recipe as proposed in E1.1c, including its choices.", then,
        # with its modes set again by his rule (standards and commercial labs first): "I agree with the modes of E1.1e
        # and E1.2d, including their choices." and "Yes, enter both".
        params = Params()
        paths = [absolute(p) for p in (params.data.workbook, params.data.shared_lists, params.data.element_recipes)]
        if not all(os.path.exists(p) for p in paths):
            self.skipTest('the workbook, the shared lists or the element recipes are not on disk')
        book = schemas.read_workbook(paths[0], params)
        lists = schemas.read_shared_lists(paths[1])
        recipes = schemas.read_element_recipes(paths[2])
        self.assertEqual(schemas.check_element_recipes(recipes, params), [])
        self.assertEqual(schemas.check_material_recipes(book, lists, recipes, params), [])
        rows = {(r.robot, r.family): r.recipe for r in recipes.rows if r.shared == 'Aluminium alloys'}
        self.assertEqual(set(rows), {(n, 'Aluminum alloys') for n in range(1, 7)})
        # EVIDENCE.md E1.1e with ADC12 from its combined analyses (E1.1f), % of each robot type's aluminium at the modes,
        # with each die-cast alloy. Two decimals, so within 0.006.
        expected = {(1, 'A380'): {'Al': 92.94, 'Si': 2.18, 'Zn': 1.60, 'Cu': 1.28, 'Mg': 1.20, 'Fe': 0.41},
                    (1, 'ADC12'): {'Al': 92.72, 'Si': 2.66, 'Zn': 1.65, 'Mg': 1.24, 'Cu': 0.98, 'Fe': 0.39},
                    (2, 'A380'): {'Al': 90.70, 'Zn': 3.19, 'Si': 2.05, 'Cu': 1.66, 'Mg': 1.64, 'Fe': 0.36},
                    (2, 'ADC12'): {'Al': 90.48, 'Zn': 3.24, 'Si': 2.53, 'Mg': 1.67, 'Cu': 1.36, 'Fe': 0.33},
                    (3, 'A380'): {'Al': 92.25, 'Si': 2.14, 'Zn': 2.08, 'Cu': 1.40, 'Mg': 1.34, 'Fe': 0.40},
                    (3, 'ADC12'): {'Al': 92.03, 'Si': 2.62, 'Zn': 2.13, 'Mg': 1.37, 'Cu': 1.10, 'Fe': 0.37},
                    (4, 'A380'): {'Al': 91.38, 'Zn': 2.70, 'Si': 2.09, 'Cu': 1.54, 'Mg': 1.50, 'Fe': 0.37},
                    (4, 'ADC12'): {'Al': 91.17, 'Zn': 2.75, 'Si': 2.57, 'Mg': 1.54, 'Cu': 1.24, 'Fe': 0.35},
                    (5, 'A380'): {'Al': 90.52, 'Zn': 3.32, 'Si': 2.04, 'Cu': 1.69, 'Mg': 1.67, 'Fe': 0.35},
                    (5, 'ADC12'): {'Al': 90.30, 'Zn': 3.37, 'Si': 2.52, 'Mg': 1.70, 'Cu': 1.39, 'Fe': 0.32},
                    (6, 'A380'): {'Al': 91.07, 'Zn': 2.92, 'Si': 2.08, 'Cu': 1.60, 'Mg': 1.56, 'Fe': 0.37},
                    (6, 'ADC12'): {'Al': 90.86, 'Zn': 2.97, 'Si': 2.55, 'Mg': 1.60, 'Cu': 1.30, 'Fe': 0.34}}
        for (n, alloy), elements in expected.items():
            shares = element_shares(recipes, rows[(n, 'Aluminum alloys')], {'Alloy': alloy})
            self.assertAlmostEqual(sum(shares.values()), 1, places=9, msg=f'robot type {n}, {alloy}')
            self.assertEqual('Pb' in shares, alloy == 'ADC12', msg=f'robot type {n}, {alloy}')
            for element, percent in elements.items():
                self.assertAlmostEqual(shares[element] * 100, percent, delta=0.006,
                                       msg=f'robot type {n}, {alloy}, {element}')

    def test_the_magnesium_recipes_reproduce_what_matthias_agreed(self):
        # Matthias, 2026-10-27: "I agree with the modes of E1.1e and E1.2d, including their choices." and "Yes, enter
        # both: ... the magnesium recipe of E1.2c (its AM share, AM60B or AM50A half and half, robot type 3 as AZ91D
        # alone) with the modes of E1.2d."
        params = Params()
        paths = [absolute(p) for p in (params.data.workbook, params.data.shared_lists, params.data.element_recipes)]
        if not all(os.path.exists(p) for p in paths):
            self.skipTest('the workbook, the shared lists or the element recipes are not on disk')
        book = schemas.read_workbook(paths[0], params)
        lists = schemas.read_shared_lists(paths[1])
        recipes = schemas.read_element_recipes(paths[2])
        self.assertEqual(schemas.check_element_recipes(recipes, params), [])
        self.assertEqual(schemas.check_material_recipes(book, lists, recipes, params), [])
        rows = {(r.robot, r.family): r.recipe for r in recipes.rows if r.shared == 'Magnesium alloys'}
        self.assertEqual(set(rows), {(n, 'Magnesium alloys') for n in (2, 3, 4, 6)})
        self.assertEqual(rows[(3, 'Magnesium alloys')], 'Magnesium AZ91D')
        # EVIDENCE.md E1.2d with the university-only elements combined (E1.2e), % of each robot type's magnesium at the
        # modes, with each AM alloy. Within 0.006.
        expected = {(2, 'AM60B'): {'Mg': 91.38, 'Al': 7.71, 'Zn': 0.463, 'Mn': 0.386},
                    (2, 'AM50A'): {'Mg': 92.00, 'Al': 7.24, 'Zn': 0.416, 'Mn': 0.300},
                    (3, 'AM60B'): {'Mg': 89.94, 'Al': 9.00, 'Zn': 0.700, 'Mn': 0.300},
                    (4, 'AM60B'): {'Mg': 91.42, 'Al': 7.68, 'Zn': 0.458, 'Mn': 0.388},
                    (4, 'AM50A'): {'Mg': 92.04, 'Al': 7.20, 'Zn': 0.410, 'Mn': 0.300},
                    (6, 'AM60B'): {'Mg': 91.62, 'Al': 7.50, 'Zn': 0.425, 'Mn': 0.400},
                    (6, 'AM50A'): {'Mg': 92.33, 'Al': 6.96, 'Zn': 0.370, 'Mn': 0.300}}
        for (n, alloy), elements in expected.items():
            shares = element_shares(recipes, rows[(n, 'Magnesium alloys')], {'AM alloy': alloy})
            self.assertAlmostEqual(sum(shares.values()), 1, places=9, msg=f'robot type {n}, {alloy}')
            for element, percent in elements.items():
                self.assertAlmostEqual(shares[element] * 100, percent, delta=0.006,
                                       msg=f'robot type {n}, {alloy}, {element}')


# Robot type 1 taken apart (data/researched/1_compact_research_developer/parts_taken_apart.xlsx): Matthias, 2026-10-27,
# "Yes. Show me the steps and then we move step by step through them", step 3: 01 checks the file; then, on "Yes, build
# points 1 to 8 as specified, tests first" (EVIDENCE.md E2.8e), one file for every robot of the type: a sheet Robots and
# a column Robot. The headings of each sheet, as the file has them.
APART = {
    'Robots': ['Robot', 'Maker', 'Type', 'Height (m)', 'Stated mass (kg)', 'Sources'],
    'Joints': ['Robot', 'Number', 'Joint', 'Joints in the robot', 'Module', 'Torque limit (N·m)',
               'Module mass, min (kg)', 'mode (kg)', 'max (kg)', 'Share of the joint modules', 'Cooling', 'Heat group',
               'Body region', 'Sources', 'Basis'],
    'MagnetGrades': ['Heat group', 'Grade class', 'Probability', 'Label', 'Basis'],
    'JointParts': ['Component', 'Small joint, weighed (g)', 'Small joints not weighed: times min', 'times mode',
                   'times max', 'Material (one material only)', 'Grade', 'Large joint: factor min', 'factor mode',
                   'factor max', 'Why the factor', 'Label', 'Sources'],
    'Parts': ['Robot', 'Part', 'Number in the robot', "Kind (the figure's row)", 'Body region',
              'Mass of one, min (kg)', 'mode (kg)', 'max (kg)', 'Material (one material only)', 'Grade',
              'Remainder of, or computed from', 'Label', 'Sources'],
    'Shares': ['Part or component', 'Material', 'Grade', 'Share min', 'Share mode', 'Share max', 'Remainder', 'Label',
               'Basis'],
    'Boards': ['Robot', 'Board', 'Number in the robot', "Kind (the figure's row)", 'Body region',
               'Area of one, min (cm2)', 'mode (cm2)', 'max (cm2)', 'Mass from',
               'Car board category (RAWCLICVehicleElectronics 04_)', 'Label', 'Sources'],
    'Sensors': ['Robot', 'Sensor', 'Number in the robot', "Kind (the figure's row)", 'Body region',
                'Mass of one, min (g)', 'mode (g)', 'max (g)', 'Label', 'Sources'],
    'SensorElements': ['Sensor', 'Car sensor type (RAWCLICVehicleElectronics 07_, sheet Sensor Details)',
                       'Units in one sensor'],
    'Constants': ['Robot', 'Quantity', 'Min', 'Mode', 'Max', 'Unit', 'Label', 'Source'],
    'Sources': ['Code', 'Source', 'Link', 'What it is'],
}
# The small file: two robots of type 1. Robot A as the G1 (its joints follow the weighed joint parts, no module
# masses): one large joint kind (2 hips) and one small (2 ankles), four parts, one board, one sensor. Robot B as the X1
# (module masses given): 2 large hips and 2 small arm joints, its joint modules and frame, one board, one sensor. Every
# constant 01 needs, the shared ones once for all.
SMALL_APART = {
    'Robots': [('Robot A', 'Maker A', 1, 1.32, 35, 'U1'), ('Robot B', 'Maker B', 1, 1.30, 33, 'X1b')],
    'Joints': [('Robot A', 1, 'Hip', 2, 'large', 88, None, None, None, None, 'passive', 'Hips', 'Legs', 'U3',
                'For the tests.'),
               ('Robot A', 2, 'Ankle', 2, 'small', 35, None, None, None, None, 'passive', 'Ankles', 'Legs', 'U3',
                'For the tests.'),
               ('Robot B', 1, 'Hip', 2, 'large', 150, 1.22, 1.28, 1.34, None, '', 'Hips', 'Legs', 'X1b',
                'For the tests.'),
               ('Robot B', 2, 'Elbow', 2, 'small', 19, 0.43, 0.45, 0.47, None, '', 'Elbows and wrists', 'Arms', 'X1b',
                'For the tests.')],
    # The magnets' grade classes by heat group (Matthias, 2026-10-28, "Accept as proposed"; EVIDENCE.md E2.11).
    'MagnetGrades': [('Hips', 'SH', 0.5, 'E', ''), ('Hips', 'UH', 0.4, 'E', ''), ('Hips', 'EH', 0.1, 'E', ''),
                     ('Ankles', 'SH', 0.6, 'E', ''), ('Ankles', 'UH', 0.4, 'E', ''),
                     ('Elbows and wrists', 'H', 0.7, 'E', ''), ('Elbows and wrists', 'SH', 0.3, 'E', '')],
    'JointParts': [('Motor stator', 100, 0.5, 1, 1.5, '', '', 1.0, 1.78, 2.67, 'the area', 'W; E', 'T1'),
                   ('Housing', 80, 0.5, 1, 1.5, 'Aluminium alloys', '', 1.0, 1.39, 2.09, 'the surface', 'W; E', 'T1')],
    'Parts': [('Robot A', 'Joint module, small', 2, 'Ankles', 'Legs', None, None, None, '', '',
               'the sum of JointParts', 'W, E', 'T1'),
              ('Robot A', 'Joint module, large', 2, 'Hips', 'Legs', None, None, None, '', '', 'the sum of JointParts',
               'E', 'T1'),
              ('Robot A', 'Screws', 1, 'Frame and shell', 'Whole body', 0.2, 0.5, 1.0, 'Steel', '42CrMo4', '', 'E',
               'no source'),
              ('Robot A', 'Frame', 1, 'Frame and shell', 'Whole body', None, None, None, 'Aluminium alloys', '',
               'the robot (Constants), less every other part', 'E', 'T1'),
              ('Robot B', 'Joint module, small', 2, 'Arms', 'Arms', None, None, None, '', '',
               "the Joints' module masses", 'S', 'X1b'),
              ('Robot B', 'Joint module, large', 2, 'Hips', 'Legs', None, None, None, '', '',
               "the Joints' module masses", 'S', 'X1b'),
              ('Robot B', 'Frame', 1, 'Frame and shell', 'Whole body', None, None, None, 'Aluminium alloys', '',
               'the robot (Constants), less every other part', 'E', 'X1a')],
    'Shares': [('Motor stator', 'Copper', '', 0.23, 0.36, 0.45, '', 'S', 'For the tests.'),
               ('Motor stator', 'Steel', 'M19 or M27', None, None, None, 'Yes', 'E', 'For the tests.')],
    'Boards': [('Robot A', 'Driver board, small joint', 2, 'Ankles', 'Legs', 11.5, 22.9, 28.3, 'JointParts', 'PE_HVS',
                'W, E', 'T1'),
               ('Robot B', 'Mini PC board', 1, 'Boards', 'Torso', 60, 120, 180,
                'area times Constants board mass per cm2', 'ITC', 'E', 'X1a')],
    'Sensors': [('Robot A', 'Motion sensor', 1, 'Boards', 'Torso', 1, 2, 5, 'E', 'U3'),
                ('Robot B', 'Motion sensor, YIS320', 2, 'Boards', 'Torso', 1, 2, 5, 'E', 'X1a')],
    'SensorElements': [('Motion sensor', 'IMU', 1), ('Motion sensor, YIS320', 'IMU', 1)],
    'Constants': [('all', 'Board mass per cm2 (boards not weighed)', 0.28, 0.56, 0.84, 'g/cm2', 'E', 'E2.8'),
                  ('all', "Copper share of a board's mass", 0.125, 0.2, 0.287, 'share', 'S', 'Bizzo'),
                  ('all', 'Power conductor cross-section (2 conductors)', 0.52, 0.82, 1.31, 'mm2', 'S', 'TME'),
                  ('all', 'Signal conductor cross-section (2 conductors)', 0.065, 0.13, 0.2, 'mm2', 'E', 'E2.8'),
                  ('all', 'Copper density', 8.96, 8.96, 8.96, 'g/cm3', 'S', 'copper'),
                  ('all', 'Insulation and jackets, per mass of copper', 0.5, 1.0, 1.5, 'times', 'E', 'E2.8'),
                  ('Robot A', 'Robot mass, with battery', 34, 35, 36, 'kg', 'S', 'U1'),
                  ('Robot A', 'Battery voltage', 46.8, 46.8, 46.8, 'V', 'S', 'T1'),
                  ('Robot A', 'Battery capacity', 8.55, 9.0, 9.45, 'Ah', 'S', 'T1'),
                  ('Robot A', 'Cable length (four conductors)', 3, 6, 10, 'm', 'E', 'T1'),
                  ('Robot B', 'Robot mass, with battery', 32, 33, 34, 'kg', 'S', 'X1b'),
                  ('Robot B', 'Battery voltage', 43.2, 44.4, 48, 'V', 'S', 'X1a'),
                  ('Robot B', 'Battery capacity', 8, 8, 8, 'Ah', 'S', 'X1a'),
                  ('Robot B', 'Cable length (four conductors)', 10, 11, 12, 'm', 'S', 'X1a'),
                  # Last, so that the rows the tests change by their number stay where they were (points 3c, 3b).
                  ('all', 'Sensor housing, aluminium share', 0.25, 0.5, 0.75, 'share', 'E', 'point 3c'),
                  ('all', 'Board rest, glass fibre share', 0.4, 0.55, 0.7, 'share', 'S, E', 'E5.21'),
                  ('all', 'Board rest, bromine share', 0.044, 0.088, 0.132, 'share', 'E', 'E5.21'),
                  # The joints' ceramic capacitors (E38 point 4), last too.
                  ('all', "Ceramic capacitors in a driver board (the G1's small joint's, weighed)", 8, 16, 24,
                   'capacitors', 'E', 'E38 point 4'),
                  ('all', 'Ceramic capacitor, its barium titanate', 14.44, 39.67, 72.49, 'mg', 'S', 'E38 point 4'),
                  # The large capacitors (E51), as the builders write them.
                  ('all', 'Large capacitors on a joint driver board', 0, 2, 4, 'capacitors', 'S, E', 'E51'),
                  ('all', 'Large capacitor of a joint driver board, its mass', 0.68, 1.5, 2.6, 'g', 'S, E', 'E51'),
                  ('all', 'Capacitors on a capacitor board', 2, 5, 8, 'capacitors', 'S, E', 'E51'),
                  ('all', 'Capacitor of a capacitor board, its mass', 2.6, 5.3, 8.0, 'g', 'S', 'E51')]
                 + [('all', f'{kind}, {what} share', 0.01, 0.02, 0.03, 'share', 'S, E', 'E51')
                    for kind, whats in (('Liquid electrolytic capacitor', ('aluminium', 'iron', 'copper', 'tin',
                                                                            'kaolinite')),
                                        ('Hybrid polymer capacitor', ('aluminium', 'iron', 'chromium', 'copper', 'tin',
                                                                      'glass fibre')))
                    for what in whats],
    'Sources': [('T1', 'China Post Securities, teardown', 'https://example.org', 'A teardown')],
}
APART_LISTS = [('Body region', 'Legs'), ('Body region', 'Arms'), ('Body region', 'Torso'), ('Body region', 'Head'),
               ('Body region', 'Whole body'), ('Body region', 'Base'), ('Part group', 'Joint drives'),
               ('Material', 'Aluminium alloys'),
               ('Material', 'Copper'), ('Material', 'Brass'), ('Material', 'Steel'), ('Material', 'Plastics'),
               ('Material', 'Other'), ('Material', 'Not allocated')]


def build_apart(path, changes=None, drop=None, one_robot_layout=False):
    """Write the small parts-taken-apart file to `path`. `changes` maps (sheet, row index, column index) to a new
    value, or (sheet, row index) to None to leave the row out or to a tuple to add it; `drop` names a sheet to leave
    out; `one_robot_layout` writes the sheet Joints without its column Robot, as the file was before it held more than
    one robot."""
    book = Workbook()
    book.active.title = 'About'
    book.active.append(['For the tests.'])
    for name, headings in APART.items():
        if name == drop:
            continue
        rows = [list(r) for r in SMALL_APART[name]]
        for key, value in (changes or {}).items():
            if key[0] != name:
                continue
            if len(key) == 3:
                rows[key[1]][key[2]] = value
            elif value is None:
                rows[key[1]] = None
            else:
                rows.append(list(value))
        sheet = book.create_sheet(name)
        sheet.append(headings)
        for row in rows:
            if row is not None:
                sheet.append(row)
        if one_robot_layout and name == 'Joints':
            sheet.delete_cols(1)
    book.save(path)


class TestPartsTakenApart(unittest.TestCase):
    """01's checks of the file of robot type 1 taken apart; each test breaks one thing in the small file."""

    def faults(self, changes=None):
        with tempfile.TemporaryDirectory() as folder:
            build_apart(os.path.join(folder, 'apart.xlsx'), changes)
            build_lists(os.path.join(folder, 'lists.xlsx'), parts=[], materials=[], lists=APART_LISTS)
            apart = schemas.read_parts_taken_apart(os.path.join(folder, 'apart.xlsx'))
            lists = schemas.read_shared_lists(os.path.join(folder, 'lists.xlsx'))
        return schemas.check_parts_taken_apart(apart, lists, Params())

    def assertFaultSays(self, faults, words):
        self.assertEqual(len(faults), 1, [f.text for f in faults])
        self.assertIn(words, faults[0].text)

    def test_the_small_file_is_read_without_fault(self):
        self.assertEqual([f.text for f in self.faults()], [])

    def test_a_missing_sheet_stops_the_reading(self):
        for sheet in ('Shares', 'Robots'):
            with tempfile.TemporaryDirectory() as folder:
                build_apart(os.path.join(folder, 'apart.xlsx'), drop=sheet)
                with self.assertRaises(schemas.WorkbookError, msg=sheet):
                    schemas.read_parts_taken_apart(os.path.join(folder, 'apart.xlsx'))

    def test_the_one_robot_layout_is_refused(self):
        with tempfile.TemporaryDirectory() as folder:
            build_apart(os.path.join(folder, 'apart.xlsx'), one_robot_layout=True)
            with self.assertRaises(schemas.WorkbookError):
                schemas.read_parts_taken_apart(os.path.join(folder, 'apart.xlsx'))

    def test_a_robot_not_in_the_sheet_robots(self):
        self.assertFaultSays(self.faults({('Parts', 2, 0): 'Robot Z'}), "'Robot Z'")

    def test_a_robot_without_its_rows_on_a_sheet(self):
        faults = self.faults({('Boards', 1): None})
        self.assertFaultSays(faults, 'Robot B')
        self.assertIn('Boards', faults[0].text)

    def test_a_minimum_above_the_mode(self):
        self.assertFaultSays(self.faults({('Parts', 2, 5): 0.6}), 'in order')

    def test_an_estimate_narrower_than_half_to_one_and_a_half_times_its_mode(self):
        faults = self.faults({('Parts', 2, 5): 0.4, ('Parts', 2, 7): 0.6})
        self.assertFaultSays(faults, 'half to 1.5 times')

    def test_a_large_joint_factor_below_one_is_a_fault(self):
        self.assertFaultSays(self.faults({('JointParts', 1, 7): 0.6}), 'below 1')

    def test_a_group_of_shares_without_its_remainder(self):
        self.assertFaultSays(self.faults({('Shares', 1, 6): ''}), 'exactly one remainder')

    def test_shares_that_leave_the_remainder_below_zero(self):
        faults = self.faults({('Shares', 2): ('Motor stator', 'Plastics', 'coating', 0.3, 0.6, 0.9, '', 'E', '')})
        self.assertFaultSays(faults, 'below zero')

    def test_a_material_not_in_the_shared_lists(self):
        self.assertFaultSays(self.faults({('Parts', 2, 8): 'Kevlar'}), "'Kevlar'")

    def test_shares_of_a_part_that_does_not_exist(self):
        faults = self.faults({('Shares', 2): ('Rotor', 'Steel', '', None, None, None, 'Yes', 'E', '')})
        self.assertFaultSays(faults, "'Rotor'")

    def test_a_part_with_neither_one_material_nor_shares(self):
        self.assertFaultSays(self.faults({('JointParts', 1, 5): ''}), "'Housing'")

    def test_joints_that_do_not_match_the_joint_modules(self):
        faults = self.faults({('Joints', 0, 3): 3})
        self.assertFaultSays(faults, 'joint modules')
        self.assertIn('Robot A', faults[0].text)

    def test_a_joint_number_given_twice_in_one_robot(self):
        self.assertFaultSays(self.faults({('Joints', 1, 1): 1}), 'number 1')

    def test_a_module_mass_given_in_part(self):
        self.assertFaultSays(self.faults({('Joints', 2, 6): None}), 'module mass')

    def test_a_module_mass_out_of_order(self):
        self.assertFaultSays(self.faults({('Joints', 2, 6): 1.5}), 'in order')

    def test_a_magnet_grade_that_is_not_a_class(self):
        self.assertFaultSays(self.faults({('MagnetGrades', 0, 1): 'XX'}), "'XX'")

    def test_a_joint_whose_heat_group_has_no_grades(self):
        self.assertFaultSays(self.faults({('Joints', 0, 11): 'Feet'}), "'Feet'")

    def test_a_heat_groups_probabilities_that_do_not_add_up_to_one(self):
        self.assertFaultSays(self.faults({('MagnetGrades', 0, 2): 0.6}), 'add up to 1')

    def test_a_grade_class_given_twice_in_one_heat_group(self):
        self.assertFaultSays(self.faults({('MagnetGrades', 2, 1): 'SH', ('MagnetGrades', 1, 2): 0.4}), 'twice')

    def test_a_heat_group_that_no_joint_has(self):
        self.assertFaultSays(self.faults({('MagnetGrades', 7): ('Neck', 'H', 1.0, 'E', '')}), "'Neck'")

    def test_the_old_grade_columns_are_refused(self):
        # The sheet Joints with its base grade class and its scenarios, as it was before 2026-10-28: the old goes
        # entirely, and its headings stop the reading.
        with tempfile.TemporaryDirectory() as folder:
            path = os.path.join(folder, 'apart.xlsx')
            build_apart(path)
            book = load_workbook(path)
            book['Joints'].cell(1, 12).value = 'Magnet grade class (base)'
            book.save(path)
            with self.assertRaises(schemas.WorkbookError):
                schemas.read_parts_taken_apart(path)

    def test_a_sensor_element_of_a_sensor_not_listed(self):
        self.assertFaultSays(self.faults({('SensorElements', 0, 0): 'Camera'}), "'Camera'")

    def test_a_shared_constant_that_is_missing(self):
        self.assertFaultSays(self.faults({('Constants', 4): None}), "'Copper density'")

    def test_a_robots_own_constant_that_is_missing(self):
        faults = self.faults({('Constants', 10): None})
        self.assertFaultSays(faults, "'Robot mass, with battery'")
        self.assertIn('Robot B', faults[0].text)

    # A sensor whose number no source states (EVIDENCE.md E31 point 3; Matthias, 2026-11-05, "Yes, build 1 to 5", "Yes,
    # A to H"): its row in Sensors without a number, its number drawn by 02 from the robot's own constant
    # 'Number: <sensor>', a minimum, mode and maximum, each a whole number from 1 up (never 0: a robot with cameras has
    # one at least). 01 refuses the row without its constant, the constant without its row, a number beside it, and a
    # count that is not whole or starts at 0.
    DRAWN = {('Sensors', 2): ('Robot A', 'Cameras (number not stated)', None, 'Head', 'Head', None, None, None, 'E',
                              'E31 point 3'),
             ('SensorElements', 2): ('Cameras (number not stated)', 'CMOS image sensor', 1),
             ('Constants', 99): ('Robot A', schemas.NUMBER_OF + 'Cameras (number not stated)', 1, 3, 12, 'sensors', 'E',
                                 'E31 point 3')}

    def drawn(self, **changes):
        """DRAWN, changed: `sensor` a new Sensors row, `number` a new Constants row, either None to leave it out."""
        given = dict(self.DRAWN)
        for key, value in changes.items():
            sheet = {'sensor': ('Sensors', 2), 'number': ('Constants', 99)}[key]
            if value is None:
                del given[sheet]
            else:
                given[sheet] = value
        return self.faults(given)

    def test_a_sensor_of_a_drawn_number_is_read_without_fault(self):
        self.assertEqual(self.drawn(), [])

    def test_a_sensor_without_a_number_and_without_its_drawn_number(self):
        faults = self.drawn(number=None)
        self.assertFaultSays(faults, "'Number: Cameras (number not stated)'")
        self.assertIn('Robot A', faults[0].text)

    def test_a_drawn_number_of_no_sensor(self):
        faults = self.drawn(sensor=None)
        self.assertEqual(len(faults), 2, [f.text for f in faults])   # the constant without its row, and the element
        self.assertTrue(any("no sensor 'Cameras (number not stated)'" in f.text for f in faults), [f.text for f in faults])

    def test_a_drawn_number_beside_a_stated_number(self):
        sensor = list(self.DRAWN[('Sensors', 2)])
        sensor[2] = 2
        self.assertFaultSays(self.drawn(sensor=tuple(sensor)), 'not both')

    def test_a_drawn_number_not_whole(self):
        number = list(self.DRAWN[('Constants', 99)])
        number[3] = 3.5
        self.assertFaultSays(self.drawn(number=tuple(number)), 'whole numbers from 1 up')

    def test_a_drawn_number_from_zero(self):
        number = list(self.DRAWN[('Constants', 99)])
        number[2] = 0
        self.assertFaultSays(self.drawn(number=tuple(number)), 'whole numbers from 1 up')

    # Matthias, 2026-10-29, "Yes, build it" (the entry of type 1's research, point 7: 01 checks the new rows, tests
    # first, a planted fault for each): the joints as shares of the robot's mass (E5.17 point 1), the battery's energy
    # per kg of robot (point 2), a pack drawn from its energy (E5.14 point 3), the shell a share of the robot (point 6),
    # the housing aluminium or plastics (E5.19 point 1).
    SHARES = {('Joints', 2, 6): None, ('Joints', 2, 7): None, ('Joints', 2, 8): None, ('Joints', 2, 9): 0.75,
              ('Joints', 3, 6): None, ('Joints', 3, 7): None, ('Joints', 3, 8): None, ('Joints', 3, 9): 0.25,
              ('Constants', 14): ('all', 'Joint modules, share of the robot mass', 0.245, 0.49, 0.735, 'share', 'E',
                                  'E5.17')}

    def test_a_robot_whose_joints_are_shares_of_its_mass(self):
        self.assertEqual([f.text for f in self.faults(self.SHARES)], [])

    def test_joint_shares_that_do_not_add_up_to_one(self):
        self.assertFaultSays(self.faults({**self.SHARES, ('Joints', 3, 9): 0.2}), 'add up to 0.95')

    def test_a_robot_with_shares_for_some_of_its_joints_only(self):
        # Robot B the only robot with shares, and not for all its joints: no template in the file to take them from.
        changes = {**self.SHARES, ('Joints', 3, 6): 0.43, ('Joints', 3, 7): 0.45, ('Joints', 3, 8): 0.47,
                   ('Joints', 3, 9): None, ('Joints', 2, 9): 1.0}
        self.assertFaultSays(self.faults(changes), 'no robot of the file has all its joints as shares')

    # Matthias, 2026-10-30, "Yes, build it" (the entry of type 2's batch 2, open point A): a robot whose joints are
    # shares may have stated joints beside them: its hands or grippers, outside the template (EVIDENCE.md E7.4 counts
    # body joints only), and joints that replace a group of the template (the JingChu's knees, E7.5 point 2). Its
    # shares must then be the template's (a robot of the file with all its joints as shares) less the groups its
    # stated body joints replace, exactly; nothing is rescaled. Robot B is the template (SHARES); Robot A its hips
    # stated, its other joints the template's elbow share.
    MIXED_JOINTS = {**SHARES, ('Joints', 0, 6): 1.0, ('Joints', 0, 7): 1.1, ('Joints', 0, 8): 1.2,
                    ('Joints', 1, 2): 'Elbow', ('Joints', 1, 4): 'small', ('Joints', 1, 5): 19, ('Joints', 1, 9): 0.25,
                    ('Joints', 1, 11): 'Elbows and wrists', ('Joints', 1, 12): 'Arms'}
    # No joint is an ankle any more: the ankles' grade classes go with it (01 faults a heat group no joint has).
    NO_ANKLES = {('MagnetGrades', 3): None, ('MagnetGrades', 4): None}
    MIXED = {**MIXED_JOINTS, **NO_ANKLES}

    def test_stated_joints_beside_the_templates_other_shares(self):
        self.assertEqual([f.text for f in self.faults(self.MIXED)], [])

    def test_a_hand_beside_the_whole_template(self):
        # Robot A: the template's two shares, and a hand with its mass: the hand is outside the template.
        changes = {**self.SHARES, ('Joints', 0, 9): 0.75, ('Joints', 0, 5): None,
                   ('Joints', 1, 2): 'Hand (six joints)', ('Joints', 1, 4): 'small', ('Joints', 1, 5): None,
                   ('Joints', 1, 6): 0.2, ('Joints', 1, 7): 0.4, ('Joints', 1, 8): 0.6,
                   ('Joints', 1, 11): 'Elbows and wrists', ('Joints', 1, 12): 'Arms',
                   ('Joints', 9): ('Robot A', 3, 'Elbow', 2, 'small', None, None, None, None, 0.25, 'passive',
                                   'Elbows and wrists', 'Arms', 'U3', 'grades'),
                   ('Parts', 0, 2): 4, **self.NO_ANKLES}
        self.assertEqual([f.text for f in self.faults(changes)], [])

    # Matthias, 2026-10-30, "Yes, build it" (EVIDENCE.md E9.7 point 7): two templates in one file, type 2's on legs
    # (E7.4) and its on wheels (E9.6), each robot of a template alike the others of its own, named by what its rows
    # average; the wheels, steering and lift motors outside it, as hands are. Robot B the template on legs (SHARES);
    # Robot A on wheels: its two shares of the wheeled template and two hub motors with their masses.
    ON_WHEELS = {**SHARES, ('Joints', 0, 2): 'Hip (as the robots on wheels)', ('Joints', 0, 9): 0.6,
                 ('Joints', 0, 5): None,
                 ('Joints', 1, 2): 'Elbow (as the robots on wheels)', ('Joints', 1, 4): 'small', ('Joints', 1, 5): None,
                 ('Joints', 1, 9): 0.4, ('Joints', 1, 11): 'Elbows and wrists', ('Joints', 1, 12): 'Arms',
                 ('Joints', 9): ('Robot A', 3, 'Wheel hub motor', 2, 'large', None, 1.875, 3.75, 5.625, None, '',
                                 'Hips', 'Base', 'U3', 'E9.6'),
                 ('Parts', 1, 2): 4,
                 ('Constants', 98): ('all', 'Joint modules, share of the robot mass, on wheels', 0.078, 0.156, 0.234,
                                     'share', 'E', 'E9.6'),
                 ('MagnetGrades', 3): None, ('MagnetGrades', 4): None}

    def test_two_templates_each_alike_within_itself(self):
        self.assertEqual([f.text for f in self.faults(self.ON_WHEELS)], [])

    def test_a_wheeled_template_needs_its_own_shared_share(self):
        without = {key: value for key, value in self.ON_WHEELS.items() if key != ('Constants', 98)}
        self.assertFaultSays(self.faults(without), "'Joint modules, share of the robot mass, on wheels'")

    # E9.7 point 7: a robot on wheels drives on at least one wheel; its lift column and its lift motor come together.
    STEERED_ONLY = {**ON_WHEELS, ('Joints', 9): ('Robot A', 3, 'Steering motor', 2, 'large', None, 1.875, 3.75, 5.625,
                                                 None, '', 'Hips', 'Base', 'U3', 'E9.6')}
    LIFT_MOTOR = {('Joints', 10): ('Robot A', 4, 'Lift column motor', 1, 'small', None, 0.445, 0.89, 1.335, None, '',
                                   'Elbows and wrists', 'Torso', 'U3', 'E9.6'), ('Parts', 0, 2): 3}
    LIFT_COLUMN = {('Parts', 7): ('Robot A', 'Lift column', 1, 'Lift column', 'Torso', 2, 4, 6, 'Aluminium alloys', '', '', 'E',
                                  'E9.6')}

    def test_a_robot_on_wheels_with_no_drive_wheel(self):
        self.assertFaultSays(self.faults(self.STEERED_ONLY), 'no drive wheel')

    def test_a_lift_column_and_its_motor_come_together(self):
        self.assertEqual([f.text for f in self.faults({**self.ON_WHEELS, **self.LIFT_MOTOR, **self.LIFT_COLUMN})], [])
        self.assertFaultSays(self.faults({**self.ON_WHEELS, **self.LIFT_MOTOR}), 'no lift column')
        self.assertFaultSays(self.faults({**self.ON_WHEELS, **self.LIFT_COLUMN}), 'no lift motor')

    def test_a_mixed_robots_shares_unlike_the_templates(self):
        self.assertFaultSays(self.faults({**self.MIXED, ('Joints', 1, 9): 0.2}), "not the template's")

    def test_a_mixed_robots_stated_joints_not_the_groups_it_leaves_out(self):
        # It leaves out the template's hips, but the joint it states is an ankle.
        changes = {**self.MIXED_JOINTS, ('Joints', 0, 2): 'Ankle', ('Joints', 0, 11): 'Ankles'}
        self.assertFaultSays(self.faults(changes), 'leaves out')

    def test_a_joint_with_a_module_mass_and_a_share(self):
        faults = self.faults({**self.SHARES, ('Joints', 3, 6): 0.43, ('Joints', 3, 7): 0.45, ('Joints', 3, 8): 0.47})
        self.assertFaultSays(faults, 'not both')

    def test_joint_shares_without_the_shared_share(self):
        without = {key: value for key, value in self.SHARES.items() if key[0] != 'Constants'}
        self.assertFaultSays(self.faults(without), "'Joint modules, share of the robot mass'")

    def test_board_rest_shares_that_could_leave_no_epoxy(self):
        # 2026-10-29, "Yes, enter them" (point 3b): epoxy is the remainder of a board's rest, 1 less its glass and its
        # bromine; their maxima must leave it above zero (rows 15 and 16 of the small file).
        self.assertEqual([f.text for f in self.faults()], [])
        self.assertFaultSays(self.faults({('Constants', 15, 4): 0.9}), 'the epoxy, their remainder')

    def test_a_battery_voltage_without_its_capacity(self):
        faults = self.faults({('Constants', 12): None})
        self.assertFaultSays(faults, 'not only its battery voltage')
        self.assertIn('Robot B', faults[0].text)

    def test_a_battery_without_voltage_and_capacity_needs_the_energy_per_kg_of_robot(self):
        neither = {('Constants', 11): None, ('Constants', 12): None}
        self.assertFaultSays(self.faults(neither), "'Battery energy per kg of robot'")
        given = {**neither, ('Constants', 14): ('all', 'Battery energy per kg of robot', 6, 12, 18, 'Wh/kg', 'E', '')}
        self.assertEqual([f.text for f in self.faults(given)], [])

    def test_a_pack_with_no_mass_has_its_housing_a_share_of_its_cells(self):
        # Matthias, 2026-11-02: "A, as recommended" (EVIDENCE.md E20): a pack no source weighs has its housing a share
        # of its cells, never the pack's remainder (02 has no pack mass to take it from), and the share's row is given.
        pack = ('Robot B', 'Battery pack', 1, 'Battery pack', 'Torso', None, None, None, '', '',
                'its cells, its management board and its housing', 'S, E', '')
        remainder = {('Parts', 7): pack,
                     ('Parts', 8): ('Robot B', 'Battery housing', 1, 'Battery pack', 'Torso', None, None, None, 'Other',
                                    '', 'the battery pack, less its cells and its management board', 'E', '')}
        self.assertFaultSays(self.faults(remainder), 'a share of its cells')
        share = {('Parts', 7): pack,
                 ('Parts', 8): ('Robot B', 'Battery housing', 1, 'Battery pack', 'Torso', None, None, None, 'Other', '',
                                "a share of its cells: Constants' Battery housing, share of its cells (packs not "
                                'weighed)', 'E', '')}
        self.assertFaultSays(self.faults(share), "'Battery housing, share of its cells (packs not weighed)'")
        given = {**share, ('Constants', 14): ('all', 'Battery housing, share of its cells (packs not weighed)', 0.207,
                                              0.414, 0.859, 'share', 'S, E', '')}
        self.assertEqual([f.text for f in self.faults(given)], [])

    def test_a_part_that_is_a_share_of_the_robot_needs_the_shell_share(self):
        shell = {('Parts', 7): ('Robot B', 'Shell', 1, 'Frame and shell', 'Whole body', None, None, None, 'Plastics',
                                '', "a share of the robot's mass: Constants' Shell, share of the robot mass", 'E', '')}
        self.assertFaultSays(self.faults(shell), "'Shell, share of the robot mass'")
        given = {**shell, ('Constants', 14): ('all', 'Shell, share of the robot mass', 0.0575, 0.115, 0.1725, 'share',
                                              'E', '')}
        self.assertEqual([f.text for f in self.faults(given)], [])

    def test_a_material_written_as_either_of_two(self):
        self.assertEqual([f.text for f in self.faults({('Shares', 1, 1): 'Steel or Aluminium alloys'})], [])
        self.assertFaultSays(self.faults({('Shares', 1, 1): 'Steel or Kevlar'}), "'Kevlar'")

    def test_a_label_that_is_not_known(self):
        self.assertFaultSays(self.faults({('Parts', 2, 11): 'X'}), "'X'")

    def test_two_parts_that_take_the_robots_remainder(self):
        faults = self.faults({('Parts', 7): ('Robot A', 'Shell', 1, 'Frame and shell', 'Whole body', None, None, None,
                                             'Plastics', '', 'the robot (Constants), less every other part', 'E',
                                             'T1')})
        self.assertFaultSays(faults, 'remainder of the robot')

    def test_a_body_region_not_in_the_lists(self):
        self.assertFaultSays(self.faults({('Sensors', 0, 4): 'Tail'}), "'Tail'")

    def test_the_real_file_holds_together(self):
        params = Params()
        paths = [real_parts_file(), absolute(params.data.shared_lists)]
        if not all(os.path.exists(p) for p in paths):
            self.skipTest('the parts taken apart or the shared lists are not on disk')
        apart = schemas.read_parts_taken_apart(paths[0])
        lists = schemas.read_shared_lists(paths[1])
        self.assertEqual([f.text for f in schemas.check_parts_taken_apart(apart, lists, params)], [])
        # Every robot of type 1 with rows of its own since 2026-10-29 ("Yes, build it"): 32, the K1 in two versions;
        # 31 since batch 2 (E12.6, 2026-11-01): the PrimeBOT Q1's rows out, its mass not stated (E12.4).
        # EVIDENCE.md E2.8 and E2.8e, as agreed by Matthias on 2026-10-27, for the three taken apart first. The G1: 23
        # joints in 12 kinds, 9 large;
        # the small joint's weighed parts add up to 525 g (China Post Securities, slide 43), the large joint's at the
        # factors' modes to 1,011.717 g (by hand: 154.1 g of motor x 1.78, 155.2 g of gears x 2.33, 12.8 g of board x
        # 3.56, 11 g of bearings x 1.78, 79.3 g of housing x 1.39, 23.7 + 50.8 + 38.1 g x 1.78). The X1: 29 joints
        # (R86-3 x 6, R86-2 x 9, R52 x 10, L28 x 4), 15 large, their modes adding up to 20.27 kg (AgiBot), and its two
        # grippers as small joints of 0.43 kg since 2026-10-29 (E5.19 point 2): 31 joints, 21.13 kg. The N1: 23
        # joints (90 N·m x 4, 54 N·m x 7, 30 N·m x 12), 11 large, their modes from the fit as E2.8e rounds them
        # (0.88, 0.70, 0.54 kg) adding up to 4 x 0.88 + 7 x 0.70 + 12 x 0.54 = 14.90 kg.
        self.assertEqual(len(apart.robots), 31)
        self.assertTrue({'AgiBot X1', 'Fourier N1', 'Unitree G1'} <= set(apart.robots))
        joints = lambda robot: [j for j in apart.joints if j.robot == robot]  # noqa: E731
        self.assertEqual((len(joints('Unitree G1')), sum(j.count for j in joints('Unitree G1'))), (12, 23))
        self.assertEqual(sum(j.count for j in joints('Unitree G1') if j.module == 'large'), 9)
        self.assertEqual(sum(j.count for j in joints('AgiBot X1')), 31)
        self.assertEqual(sum(j.count for j in joints('AgiBot X1') if j.module == 'large'), 15)
        self.assertAlmostEqual(sum(j.count * j.module_mass[1] for j in joints('AgiBot X1')), 21.13, places=6)
        self.assertEqual(sum(j.count for j in joints('Fourier N1')), 23)
        self.assertEqual(sum(j.count for j in joints('Fourier N1') if j.module == 'large'), 11)
        self.assertAlmostEqual(sum(j.count * j.module_mass[1] for j in joints('Fourier N1')), 14.90, places=6)
        self.assertAlmostEqual(sum(c.grams for c in apart.joint_parts), 525.0, places=6)
        self.assertAlmostEqual(sum(c.grams * c.factor[1] for c in apart.joint_parts), 1011.717, places=6)


# Local public RAWCLICMaterials workbook (`data.rawclic_materials`) & USGS reference helpers for TestSiblingData.
def build_local_materials(folder, pcb_cats=None, archetypes=None, sensors=None, magnets=None, gbd=None,
                          missing_sheets=()):
    """Write a minimal valid local rawclic_materials_local.xlsx + element_reference.xlsx + MCS2026 CSV in `folder`."""
    mat_path = os.path.join(folder, 'rawclic_materials_local.xlsx')
    book = Workbook()
    book.remove(book.active)
    metals = schemas.BOARD_METALS
    pcb_header = ['SheetGroup', 'Level2', 'Category', 'SourceQuality'] + [
        f'{el}_{side}_wtPct' for el in metals for side in ('Low', 'High')]
    default_cats = pcb_cats if pcb_cats is not None else [
        ('PCBElectronics', 'PCBAAutomotive', 'automotiveECU', 'High'),
        ('PowerElectronics', 'inverterPCBA', 'VFDMotorDriveBoard', 'High'),
        ('PCBWithSensors', 'PCBWithMEMSSensors', 'MEMSIMUModule', 'High'),
        ('PCBWithSensors', 'PCBWithMagneticSensors', 'HallEffectSensorBoard', 'High'),
    ]
    pcb_rows = [list(c) + [val for _ in metals for val in (0.1, 1.0)] for c in default_cats]
    arch_rows = archetypes if archetypes is not None else [
        ('PE_HVS', 'Driver', 'VFDMotorDriveBoard', 1.0, None, 0.0, 0.50, 0.65, 0.80, 0.75, 'yes', 'yes'),
        ('ITC', 'Compute', 'automotiveECU', 1.0, None, 0.0, 0.75, 1.05, 1.45, 0.75, 'no', 'no'),
        ('BMS', 'BMS', 'automotiveECU', 1.0, None, 0.0, 0.50, 0.65, 0.80, 0.75, 'no', 'no'),
        ('VCC', 'Small', 'automotiveECU', 1.0, None, 0.0, 0.35, 0.45, 0.55, 0.75, 'no', 'no'),
    ]
    sensor_rows = sensors if sensors is not None else [
        ('IMU', 'MEMSIMUModule', 0.08, 0.25, 0.60, 'test'),
        ('angle sensor', 'HallEffectSensorBoard', 0.08, 0.20, 0.50, 'test'),
    ]
    magnet_rows = magnets if magnets is not None else [
        ('H', 'Sintered', 'N35H', 20, 26),
        ('SH', 'Sintered', 'N42SH', 20, 26),
        ('UH', 'Sintered', 'N40UH', 20, 26),
        ('EH', 'Sintered', 'N38EH', 20, 26),
    ]
    gbd_rows = gbd if gbd is not None else [('gbd_adoption_share', 0.30, 0.60, 0.85, 'share', 'test')]
    all_sheets = {
        'PCBElectronics': (pcb_header, pcb_rows),
        'PCBArchetypes': (['BoardClass', 'Description', 'RAWCLIC_Category_1', 'Weight_1', 'RAWCLIC_Category_2',
                           'Weight_2', 'ArealMass_Min_g_cm2', 'ArealMass_Mode_g_cm2', 'ArealMass_Max_g_cm2',
                           'ImanConover_Rho', 'E51_Cap_Deduplicated', 'E38_BaTiO3_Deduplicated'], arch_rows),
        'SensorMapping': (['SensorType', 'RAWCLIC_Category', 'Mass_Min_g', 'Mass_Mode_g', 'Mass_Max_g', 'Basis'],
                          sensor_rows),
        'PermanentMagnets': (['TempClass', 'Level4', 'Grade', 'Nd_Low', 'Nd_High'], magnet_rows),
        'GBD_Parameters': (['Parameter', 'Min', 'Mode', 'Max', 'Unit', 'Basis'], gbd_rows),
        'CableTypes': (['CableCode', 'Group', 'CableType'], [('C1', 'Power', 'Servo')]),
        'SemiconductorUpstream': (['Item', 'Element', 'Min_g', 'Mode_g', 'Max_g'], [('SoC', 'Si_11N', 1, 2, 3)]),
    }
    for sname, (hdr, srows) in all_sheets.items():
        if sname in missing_sheets:
            continue
        sh = book.create_sheet(sname)
        sh.append(hdr)
        for r in srows:
            sh.append(list(r))
    book.save(mat_path)

    ref_path = os.path.join(folder, 'element_reference.xlsx')
    rbook = Workbook()
    rsh = rbook.active
    rsh.title = 'ElementReference'
    rsh.append(['Element', 'Quantity', 'Min', 'Mode', 'Max', 'Unit'])
    rsh.append(['Cu', 'production', 20000000, 23000000, 25000000, 't'])
    rbook.save(ref_path)

    usgs_path = os.path.join(folder, 'MCS2026.csv')
    with open(usgs_path, 'w') as fh:
        fh.write('Commodity,Year,Value\nCopper,2025,23000000\n')

    params = Params()
    params.data.rawclic_materials = mat_path
    params.data.element_reference = ref_path
    params.data.usgs_commodities = usgs_path
    return params


class TestSiblingData(unittest.TestCase):
    """Local public RAWCLICMaterials workbook (`data.rawclic_materials`) and USGS reference validation (R2 / R4 / R8)."""

    def faults(self, apart_changes=None, **local_kwargs):
        with tempfile.TemporaryDirectory() as folder:
            build_apart(os.path.join(folder, 'apart.xlsx'), apart_changes)
            apart = schemas.read_parts_taken_apart(os.path.join(folder, 'apart.xlsx'))
            params = build_local_materials(folder, **local_kwargs)
            return schemas.check_local_material_data(apart, params)

    def assertFaultSays(self, faults, words):
        self.assertEqual(len(faults), 1, [f.text for f in faults])
        self.assertIn(words, faults[0].text)

    def test_everything_named_is_there(self):
        self.assertEqual([f.text for f in self.faults()], [])

    def test_a_magnet_grade_class_a_part_names_that_the_local_magnets_do_not_have(self):
        faults = self.faults({('Parts', 2, 8): 'NdFeB magnets', ('Parts', 2, 9): 'N'})
        self.assertFaultSays(faults, "the magnet grade class 'N' is not in")

    def test_a_board_category_not_in_pcb_archetypes(self):
        self.assertFaultSays(self.faults({('Boards', 0, 9): 'XYZ'}), "'XYZ'")

    def test_a_sensor_type_not_in_sensor_mapping(self):
        self.assertFaultSays(self.faults({('SensorElements', 0, 1): 'radar'}), "'radar'")

    def test_a_magnet_grade_class_missing_from_permanent_magnets(self):
        magnets = [('H', 'Sintered', 'N35H', 20, 26), ('SH', 'Sintered', 'N42SH', 20, 26),
                   ('EH', 'Sintered', 'N38EH', 20, 26)]
        self.assertFaultSays(self.faults(magnets=magnets), "'UH'")

    def test_a_missing_sheet_in_local_materials(self):
        self.assertFaultSays(self.faults(missing_sheets=('CableTypes',)), "'CableTypes'")

    def test_a_local_file_that_is_not_there(self):
        with tempfile.TemporaryDirectory() as folder:
            build_apart(os.path.join(folder, 'apart.xlsx'))
            apart = schemas.read_parts_taken_apart(os.path.join(folder, 'apart.xlsx'))
            params = build_local_materials(folder)
            params.data.element_reference = os.path.join(folder, 'gone.xlsx')
            self.assertFaultSays(schemas.check_local_material_data(apart, params), 'data.element_reference')

    def test_the_real_local_files_hold_what_robot_type_1_names(self):
        params = Params()
        paths = [absolute(params.data.rawclic_materials), absolute(params.data.element_reference),
                 absolute(params.data.usgs_commodities), real_parts_file()]
        if not all(os.path.exists(p) for p in paths):
            self.skipTest('a local reference file or the parts taken apart are not on disk')
        apart = schemas.read_parts_taken_apart(paths[-1])
        self.assertEqual([f.text for f in schemas.check_local_material_data(apart, params)], [])


class TestGrades(unittest.TestCase):
    """Every steel, stainless, electrical steel, titanium, brass or nickel part names a recipe of local
    element_recipes.xlsx; magnet parts may name a grade class; battery cells may name a cell recipe."""

    RECIPES = ('42CrMo4', 'GCr15', 'M19', 'M27', 'M250', 'Type 304', '316L', '1010', 'Brass', 'E-glass', 'Epoxy')

    def faults(self, changes=None, recipes=None):
        with tempfile.TemporaryDirectory() as folder:
            build_apart(os.path.join(folder, 'apart.xlsx'), changes)
            apart = schemas.read_parts_taken_apart(os.path.join(folder, 'apart.xlsx'))
            params = Params()
            recipes = types.SimpleNamespace(
                items=[types.SimpleNamespace(recipe=r) for r in (recipes or self.RECIPES)],
                cells={'test': types.SimpleNamespace(recipe='NMC cylindrical')},
            )
            return schemas.check_grades(apart, recipes, params)

    def assertFaultSays(self, faults, words):
        self.assertEqual(len(faults), 1, [f.text for f in faults])
        self.assertIn(words, faults[0].text)

    def test_the_small_files_grades_are_all_known(self):
        self.assertEqual([f.text for f in self.faults()], [])

    def test_a_steel_part_without_its_grade(self):
        self.assertFaultSays(self.faults({('Parts', 2, 9): ''}), 'give its grade')

    def test_a_grade_that_is_not_a_recipe(self):
        self.assertFaultSays(self.faults({('Parts', 2, 9): 'S355'}), "'S355'")

    def test_either_of_two_grades_each_known(self):
        self.assertEqual([f.text for f in self.faults({('Parts', 2, 9): '42CrMo4 or GCr15'})], [])
        self.assertFaultSays(self.faults({('Shares', 1, 2): 'M19 or M99'}), "'M99'")

    def test_a_grade_on_a_material_that_has_none(self):
        self.assertFaultSays(self.faults({('JointParts', 1, 6): 'GCr15'}), "not for 'Aluminium alloys'")

    def test_a_brass_part_names_its_recipe_and_copper_none(self):
        self.assertEqual([f.text for f in self.faults({('Shares', 0, 1): 'Brass', ('Shares', 0, 2): 'Brass'})], [])
        self.assertFaultSays(self.faults({('Shares', 0, 2): 'Brass'}), "not for 'Copper'")

    def test_the_recipes_of_the_boards_rest_must_be_there(self):
        without = tuple(r for r in self.RECIPES if r != 'Epoxy')
        self.assertFaultSays(self.faults(recipes=without), "the recipe 'Epoxy' of the boards' rest")

    def test_a_part_of_magnets_may_name_its_grade_class(self):
        magnets = {('Parts', 2, 8): 'NdFeB magnets'}
        self.assertEqual([f.text for f in self.faults({**magnets, ('Parts', 2, 9): 'N'})], [])
        self.assertFaultSays(self.faults({**magnets, ('Parts', 2, 9): 'N52'}), 'a grade of magnets is a grade class')

    def test_a_joints_magnets_take_their_heat_groups_class(self):
        self.assertFaultSays(self.faults({('JointParts', 1, 5): 'NdFeB magnets', ('JointParts', 1, 6): 'N'}),
                             "in a joint its heat group's")

    def test_the_real_grades_can_all_be_drawn(self):
        params = Params()
        paths = [real_parts_file(), absolute(params.data.element_recipes)]
        if not all(os.path.exists(p) for p in paths):
            self.skipTest('the parts file or the element recipes are not on disk')
        apart = schemas.read_parts_taken_apart(paths[0])
        recipes = schemas.read_element_recipes(paths[1])
        self.assertEqual([f.text for f in schemas.check_grades(apart, recipes, params)], [])


# --- The register of every known humanoid robot (data/researched/humanoid_register.xlsx) ------------------------------

REGISTER_HEADINGS = ['Number', 'Robot', 'Maker', 'Country', 'Status', 'Height (cm)', 'Mass (kg), stated',
                     'Mass min (kg)', 'Mass mode (kg)', 'Mass max (kg)', 'Mass basis', 'Types', 'Form', 'Entry',
                     'Taken apart as', 'Decided in', 'Source', 'Commercial tier', 'Fleet prior weight']
# A small register: (number, robot, mass min, mode, max, types, form, entry, taken apart as). Rows 2 to 6.
REGISTER_ROWS = [
    (1, 'Robot A', 34, 35, 36, '1', 'legs', '', 'Unitree G1'),
    (2, 'Robot B', 59, 60, 61, '3, 4', 'wheels', '', ''),
    (3, 'Robot B again', 59, 60, 61, '', 'wheels', 'the same robot as 2', ''),
    (4, 'Arm C', None, None, None, '', 'two arms', 'not assigned: arms only', ''),
    (5, 'Robot D', None, None, None, '6', 'not stated', '', ''),
]


def register_cells(n, robot, low, mode, high, types, form, entry, apart):
    """The cells of one robot of the small register, in the order of REGISTER_HEADINGS."""
    tier = 'prototype' if (types and apart) else 'not_in_run'
    weight = 0.15 if tier == 'prototype' else 0.0
    return [n, robot, 'Maker', 'China', 'Prototype', '150', '' if mode is None else str(mode), low, mode, high,
            'the stated mass +- 1 kg', types, form, entry, apart, 'E4.1', 'https://example.org', tier, weight]


def in_the_run(row, any_apart: bool = True) -> str:
    """What a sheet Type n says of a robot in 02's run, as the register's builder writes it: drawn with its own parts
    (taken apart); where none of its type is taken apart (`any_apart` false), its type drawn from the workbook; else not
    drawn, its mass not stated, or not yet taken apart (since 2026-10-30)."""
    n, robot, low, mode, high, types, form, entry, apart = row
    if apart:
        return 'drawn: its own parts'
    if mode is None:     # since 2026-10-30, also while its type is drawn from the workbook (E10.1 point 4)
        return 'not drawn: no mass stated'
    return schemas.IN_RUN_WORKBOOK if not any_apart else schemas.IN_RUN_LATER


def build_register(path, rows=None, headings=None, type_one=None, without_type_one=False, type_two=None, others=None):
    """A small register in the layout of data/researched/humanoid_register.xlsx: the sheet Robots, and the sheet Type 1
    with every robot of type 1 and what the run does with it. `type_one` replaces the rows of the sheet Type 1 (each a
    row of REGISTER_ROWS and its 'In the run'); `without_type_one` leaves the sheet out; `type_two`, where given, the
    rows of a sheet Type 2 (as `type_one`); `others` the rows of more sheets, robot type -> rows (as `type_one`)."""
    rows = REGISTER_ROWS if rows is None else rows
    book = Workbook()
    book.active.title = 'About'
    sheet = book.create_sheet('Robots')
    sheet.append(headings or REGISTER_HEADINGS)
    for row in rows:
        sheet.append(register_cells(*row))
    if not without_type_one:
        listed = book.create_sheet('Type 1')
        listed.append(REGISTER_HEADINGS + ['In the run'])
        typed = [r for r in rows if '1' in [t.strip() for t in r[5].split(',')]]
        of_type = [(r, in_the_run(r, any(t[8] for t in typed))) for r in typed]
        for row, run in (of_type if type_one is None else type_one):
            listed.append(register_cells(*row) + [run])
    typed = ({2: type_two} if type_two is not None else {}) | (others or {})
    for robot_type, typed_rows in sorted(typed.items()):
        listed = book.create_sheet(f'Type {robot_type}')
        listed.append(REGISTER_HEADINGS + ['In the run'])
        for row, run in typed_rows:
            listed.append(register_cells(*row) + [run])
    book.save(path)


class TestRegister(unittest.TestCase):
    """01 reads the register and reports each fault it guards against (EVIDENCE.md E4 to E4.11)."""

    def faults(self, rows=None, apart_names=('Unitree G1', 'AgiBot X1', 'Fourier N1')):
        with tempfile.TemporaryDirectory() as folder:
            path = os.path.join(folder, 'register.xlsx')
            build_register(path, rows)
            register = schemas.read_register(path)
        return schemas.check_register(register, Params(), {1: list(apart_names)})

    def assertFaultSays(self, faults, words):
        self.assertTrue(any(words in f.text for f in faults), msg=[f.text for f in faults])

    def changed(self, k, **values):
        rows = [list(r) for r in REGISTER_ROWS]
        keys = ['number', 'robot', 'low', 'mode', 'high', 'types', 'form', 'entry', 'apart']
        for key, value in values.items():
            rows[k][keys.index(key)] = value
        return [tuple(r) for r in rows]

    def test_a_register_that_holds_together(self):
        self.assertEqual([f.text for f in self.faults()], [])

    def test_it_is_read_robot_by_robot(self):
        with tempfile.TemporaryDirectory() as folder:
            path = os.path.join(folder, 'register.xlsx')
            build_register(path)
            register = schemas.read_register(path)
        self.assertEqual([r.number for r in register], [1, 2, 3, 4, 5])
        self.assertEqual(register[1].types, (3, 4))
        self.assertEqual(register[0].mass, (34, 35, 36))
        self.assertEqual(register[4].mass, (None, None, None))
        self.assertEqual(register[0].taken_apart, 'Unitree G1')

    def test_other_headings_are_refused(self):
        with tempfile.TemporaryDirectory() as folder:
            path = os.path.join(folder, 'register.xlsx')
            build_register(path, headings=REGISTER_HEADINGS[:-1] + ['Link'])
            with self.assertRaises(schemas.WorkbookError):
                schemas.read_register(path)

    def test_a_number_given_twice(self):
        self.assertFaultSays(self.faults(self.changed(1, number=1)), 'number 1')

    def test_three_types(self):
        self.assertFaultSays(self.faults(self.changed(1, types='3, 4, 5')), 'at most two')

    def test_a_type_that_does_not_exist(self):
        self.assertFaultSays(self.faults(self.changed(1, types='7')), "'7'")

    def test_the_same_type_twice(self):
        self.assertFaultSays(self.faults(self.changed(1, types='3, 3')), 'twice')

    def test_a_robot_without_a_type_nor_why(self):
        self.assertFaultSays(self.faults(self.changed(1, types='')), 'no type')

    def test_a_robot_left_out_that_has_types(self):
        self.assertFaultSays(self.faults(self.changed(3, types='3')), 'no types')

    def test_an_entry_that_is_not_known(self):
        self.assertFaultSays(self.faults(self.changed(3, entry='maybe later')), "'maybe later'")

    def test_the_same_robot_as_one_that_is_not_there(self):
        self.assertFaultSays(self.faults(self.changed(2, entry='the same robot as 9')), '9')

    def test_the_same_robot_as_a_second_entry(self):
        rows = self.changed(3, entry='the same robot as 3', types='', form='two arms')
        self.assertFaultSays(self.faults(rows), 'second entry')

    def test_a_form_that_is_not_known(self):
        self.assertFaultSays(self.faults(self.changed(1, form='hovers')), "'hovers'")

    def test_a_mass_out_of_order(self):
        self.assertFaultSays(self.faults(self.changed(1, low=70)), 'in order')

    def test_a_mass_given_in_part(self):
        self.assertFaultSays(self.faults(self.changed(1, high=None)), 'min, mode and max')

    def test_a_robot_of_type_1_below_its_lowest_mass(self):
        rows = self.changed(0, low=9, mode=10, high=11)
        self.assertFaultSays(self.faults(rows), '15')

    def test_a_robot_taken_apart_that_the_parts_file_does_not_have(self):
        self.assertFaultSays(self.faults(self.changed(0, apart='Unitree G2')), "'Unitree G2'")

    def test_a_robot_in_two_versions(self):
        # "Taken apart as" may name several robots of the parts file, each drawn as often (the K1's two batteries).
        self.assertEqual([f.text for f in self.faults(self.changed(0, apart='Unitree G1; AgiBot X1'))], [])
        self.assertFaultSays(self.faults(self.changed(0, apart='Unitree G1; Unitree G2')), "'Unitree G2'")

    def test_a_robot_taken_apart_in_the_file_of_another_type(self):
        # Robot B is of types 3 and 4; the AgiBot X1 is a robot of type 1's parts file (since 2026-10-30 one file per
        # type: a robot taken apart is a robot of the file of one of its types).
        self.assertFaultSays(self.faults(self.changed(1, apart='AgiBot X1')), 'parts file of its robot types (3, 4)')

    def test_the_real_register_holds_together(self):
        # Against every parts file on disk (types 1 to 4, since 2026-10-30; 5 and 6 since E15.7, open point E: their
        # robots hold together against all six files), every sheet Type n.
        params = Params()
        path, files = absolute(params.data.register), {n: real_parts_file(n) for n in TYPE_FOLDERS}
        if not all(os.path.exists(p) for p in [path, *files.values()]):
            self.skipTest('the register or the parts taken apart are not on disk')
        named = {n: list(schemas.read_parts_taken_apart(f).robots) for n, f in files.items()}
        register = schemas.read_register(path)
        self.assertEqual([f.text for f in schemas.check_register(register, params, named)], [])
        self.assertEqual([f.text for f in schemas.check_type_sheets(path, register, params, named)], [])


class TestGradeRecipes(unittest.TestCase):
    """The steels, the titanium, the brass and the nickel of type 1 in the real element recipes (Matthias, 2026-10-29:
    "I agree with the steel and titanium proposal of E5.18 ..." and "I agree with the Mixed proposal of E5.19 ..."),
    at their agreed modes, each adding up with its remainder."""

    # Recipe -> {element: (min, mode, max)} as agreed (EVIDENCE.md E5.18, E5.19), mass fractions; the remainder apart.
    AGREED = {
        '20CrMnTi': {'C': (0.0017, 0.002, 0.0023), 'Cr': (0.01, 0.0115, 0.013), 'Ti': (0.0004, 0.0007, 0.001),
                     'Mn': (0.008, 0.0095, 0.011)},
        'GCr15': {'C': (0.0095, 0.01, 0.0105), 'Cr': (0.014, 0.01525, 0.0165), 'Ni': (0, 0.0015, 0.003)},
        '42CrMo4': {'Cr': (0.009, 0.0105, 0.012), 'Mo': (0.0015, 0.00225, 0.003)},
        'C45': {'C': (0.0042, 0.0046, 0.005), 'Ni': (0, 0.002, 0.004), 'Mo': (0, 0.0005, 0.001)},
        'P20': {'Cr': (0.014, 0.017, 0.02), 'Mo': (0.003, 0.00425, 0.0055)},
        '17-4PH': {'Cr': (0.15, 0.16, 0.17), 'Ni': (0.03, 0.04, 0.05), 'Cu': (0.03, 0.04, 0.05),
                   'Nb': (0.0015, 0.003, 0.0045)},
        'Ti-6Al-4V': {'Al': (0.055, 0.06125, 0.0675), 'V': (0.035, 0.04, 0.045)},
        'Brass': {'Cu': (0.58, 0.62, 0.65)},
    }
    REMAINDER = {'20CrMnTi': 'Fe', 'GCr15': 'Fe', '42CrMo4': 'Fe', 'C45': 'Fe', 'P20': 'Fe', '17-4PH': 'Fe',
                 'Ti-6Al-4V': 'Ti', 'Brass': 'Zn', 'Nickel strip': 'Ni'}

    @classmethod
    def setUpClass(cls):
        path = absolute(Params().data.element_recipes)
        if not os.path.exists(path):
            raise unittest.SkipTest('the element recipes are not on disk')
        cls.recipes = schemas.read_element_recipes(path)

    def test_every_grade_has_its_recipe_at_the_agreed_values(self):
        items = {}
        for i in self.recipes.items:
            items.setdefault(i.recipe, []).append(i)
        for recipe, elements in self.AGREED.items():
            self.assertIn(recipe, items, msg=recipe)
            for element, bounds in elements.items():
                found = next(i for i in items[recipe] if i.item == element)
                self.assertEqual(found.share, bounds, msg=f'{recipe} {element}')
        for recipe, rest in self.REMAINDER.items():
            remainder = [i for i in items[recipe] if i.remainder]
            self.assertEqual([i.item for i in remainder], [rest], msg=recipe)

    def test_at_the_modes_each_adds_up_to_one(self):
        for recipe in self.REMAINDER:
            shares = element_shares(self.recipes, recipe)
            self.assertAlmostEqual(sum(shares.values()), 1.0, places=9, msg=recipe)


class TestTypeOneSheet(unittest.TestCase):
    """The sheet Type 1 of the register (Matthias, 2026-10-29: "There has to be an excel sheet where all the robots of
    the different types are fully listed. For now it has to be just all for type 1."): 01 reads it and reports each
    way it can fail to list every robot of type 1 of the sheet Robots, as it is there, with what the run does with
    it."""

    def faults(self, rows=None, type_one=None):
        with tempfile.TemporaryDirectory() as folder:
            path = os.path.join(folder, 'register.xlsx')
            build_register(path, rows, type_one=type_one)
            register, listed = schemas.read_register(path), schemas.read_type_sheet(path, 1)
        return schemas.check_type_sheet(register, listed, 1, Params(), self.APART)

    def assertFaultSays(self, faults, words):
        self.assertTrue(any(words in f.text for f in faults), msg=[f.text for f in faults])

    # The robots of the small type 1's parts file, and of a small type 2's (since 2026-10-30, one file per type).
    APART = {'Unitree G1', 'AgiBot X1', 'Fourier N1'}
    APART_TWO = {'Robot G parts'}

    # The small register with two more robots of type 1: one with a mass and its own rows in two versions, one
    # without a mass (rows 7 and 8).
    ROWS = REGISTER_ROWS + [(6, 'Robot E', 29, 30, 31, '4, 1', 'legs', '', 'AgiBot X1; Fourier N1'),
                            (7, 'Robot F', None, None, None, '1', 'legs', '', '')]

    def listed(self, rows=None):
        """The rows of the sheet Type 1 as the builder writes them, from `rows` (default ROWS)."""
        rows = self.ROWS if rows is None else rows
        return [(r, in_the_run(r)) for r in rows if '1' in [t.strip() for t in r[5].split(',')]]

    def test_a_sheet_that_lists_every_robot_of_type_1(self):
        self.assertEqual([f.text for f in self.faults(self.ROWS)], [])

    # Two robots of type 2, none taken apart (2026-10-29, "Yes, as proposed": a sheet for type 2 as for type 1).
    TYPE_TWO = [(8, 'Robot G', 64, 65, 66, '2', 'legs', '', ''), (9, 'Robot H', 69, 70, 71, '2, 3', 'wheels', '', '')]

    def type_two_faults(self, runs):
        """01's check of the whole register (every sheet Type n it holds), its sheet Type 2 the two robots with
        `runs`."""
        with tempfile.TemporaryDirectory() as folder:
            path = os.path.join(folder, 'register.xlsx')
            build_register(path, self.ROWS + self.TYPE_TWO, type_two=list(zip(self.TYPE_TWO, runs)))
            self.assertEqual(schemas.type_sheet_numbers(path), [1, 2])
            return schemas.check_type_sheets(path, schemas.read_register(path), Params(), {1: self.APART})

    def partly_faults(self, runs, apart_two=None):
        """As type_two_faults, Robot G taken apart (its rows 'Robot G parts' in type 2's file), Robot H not."""
        two = [(8, 'Robot G', 64, 65, 66, '2', 'legs', '', 'Robot G parts'), self.TYPE_TWO[1]]
        with tempfile.TemporaryDirectory() as folder:
            path = os.path.join(folder, 'register.xlsx')
            build_register(path, self.ROWS + two, type_two=list(zip(two, runs)))
            return schemas.check_type_sheets(path, schemas.read_register(path), Params(),
                                             {1: self.APART, 2: self.APART_TWO if apart_two is None else apart_two})

    def test_a_type_partly_taken_apart(self):
        # Since 2026-10-30 (Q2, Q4): a robot with a mass of a type some of whose robots are taken apart, itself not yet,
        # is not drawn, its type drawn from the workbook until all are.
        self.assertEqual([f.text for f in self.partly_faults([schemas.IN_RUN_OWN, schemas.IN_RUN_LATER])], [])
        self.assertFaultSays(self.partly_faults([schemas.IN_RUN_OWN, schemas.IN_RUN_WORKBOOK]),
                             "9 Robot H: 'In the run' is '" + schemas.IN_RUN_WORKBOOK + "', but a robot with a mass")
        # Its rows not in its type's parts file: not taken apart, and its type then none of whose robots is.
        self.assertFaultSays(self.partly_faults([schemas.IN_RUN_OWN, schemas.IN_RUN_LATER], apart_two=set()),
                             "8 Robot G: 'In the run' is 'drawn: its own parts', but none of the type's robots")

    def test_a_robot_taken_apart_that_no_sheet_lists(self):
        # Robot A, taken apart, is of type 1; a register whose sheet Type 1 leaves it out says so twice: missing from
        # the sheet, and taken apart in no sheet of its types (without it, type 1 would be drawn from the workbook).
        with tempfile.TemporaryDirectory() as folder:
            path = os.path.join(folder, 'register.xlsx')
            build_register(path, self.ROWS, type_one=self.listed()[1:])
            faults = schemas.check_type_sheets(path, schemas.read_register(path), Params(), {1: self.APART})
        self.assertFaultSays(faults, '1 Robot A: taken apart, but no sheet of its robot types (1) lists it.')

    def test_a_type_none_of_whose_robots_is_taken_apart_is_drawn_from_the_workbook(self):
        self.assertEqual([f.text for f in self.type_two_faults([schemas.IN_RUN_WORKBOOK] * 2)], [])
        self.assertFaultSays(self.type_two_faults([schemas.IN_RUN_WORKBOOK, schemas.IN_RUN_OWN]),
                             "9 Robot H: 'In the run' is 'drawn: its own parts'")

    # Matthias, 2026-10-30, "Yes, build it" (EVIDENCE.md E11.7 point 5): Robot E, of types 4 and 1, has its own parts in
    # type 1's file: the sheet Type 4 draws it with them, and type 4 is drawn part by part; Robot B (3, 4) waits.
    def type_four(self, runs):
        four = [r for r in self.ROWS if '4' in [t.strip() for t in r[5].split(',')]]
        with tempfile.TemporaryDirectory() as folder:
            path = os.path.join(folder, 'register.xlsx')
            build_register(path, self.ROWS, others={4: list(zip(four, runs))})
            return (schemas.check_type_sheets(path, schemas.read_register(path), Params(), {1: self.APART}),
                    schemas.types_taken_apart(path))

    def test_a_robot_with_its_own_parts_in_another_of_its_types(self):
        faults, types = self.type_four([schemas.IN_RUN_LATER, schemas.IN_RUN_OWN])
        self.assertEqual([f.text for f in faults], [])
        self.assertEqual(types, [1, 4])
        faults, _ = self.type_four([schemas.IN_RUN_WORKBOOK, schemas.IN_RUN_OWN])
        self.assertFaultSays(faults, "2 Robot B: 'In the run' is '" + schemas.IN_RUN_WORKBOOK + "', but")
        self.assertFalse(hasattr(schemas, 'IN_RUN_ELSEWHERE'))   # E11.7 open point C: the wording of E10.1 goes

    def outlier_sheet(self, outlier_run: str, params: Params) -> list:
        """01's check of the sheet Type 1 of the small register, Robot E (6, taken apart in two versions) saying
        `outlier_run`, the others as the builder writes them, with the settings `params`."""
        listed = [(r, outlier_run if r[0] == 6 else run) for r, run in self.listed()]
        with tempfile.TemporaryDirectory() as folder:
            path = os.path.join(folder, 'register.xlsx')
            build_register(path, self.ROWS, type_one=listed)
            register, sheet = schemas.read_register(path), schemas.read_type_sheet(path, 1)
        return schemas.check_type_sheet(register, sheet, 1, params, self.APART)

    def test_an_outlier_says_it_is_not_drawn(self):
        # Matthias, 2026-11-04: "Ok it is neo. It should be out. Mark it as outlier."; 2026-11-05, "Yes, 3 to 5"
        # (EVIDENCE.md E30 points 2 and 3): a robot of the setting composition.outliers stays in every sheet of its
        # types and says it is not drawn, also where it is taken apart (Robot E: its own rows in type 1's file).
        params = Params()
        params.composition.outliers = ((6, 'built as a few'),)
        self.assertEqual([f.text for f in self.outlier_sheet(schemas.IN_RUN_OUTLIER, params)], [])
        self.assertFaultSays(self.outlier_sheet(schemas.IN_RUN_OWN, params),
                             "6 Robot E: 'In the run' is '" + schemas.IN_RUN_OWN + "', but an outlier is not drawn")
        # The outlier's words where the setting does not name it: a fault too.
        self.assertFaultSays(self.outlier_sheet(schemas.IN_RUN_OUTLIER, Params()),
                             "6 Robot E: 'In the run' is '" + schemas.IN_RUN_OUTLIER + "', but a robot taken apart")

    def test_an_outlier_of_the_setting_not_in_the_register(self):
        # E30 point 3: the setting names robots of the register by their numbers; one not there is a fault of 01's.
        with tempfile.TemporaryDirectory() as folder:
            path = os.path.join(folder, 'register.xlsx')
            build_register(path, self.ROWS)
            register = schemas.read_register(path)
        self.assertFaultSays(schemas.check_outliers(register, Params()),
                             '208: an outlier of composition.outliers (src/params_schema.py), but no robot of the '
                             'register has this number.')
        params = Params()
        params.composition.outliers = ((6, 'built as a few'),)
        self.assertEqual(schemas.check_outliers(register, params), [])
        self.assertEqual([(r.number, r.name) for r in schemas.outlier_robots(register, params)], [(6, 'Robot E')])
        self.assertEqual(schemas.outlier_names(schemas.outlier_robots(register, params), params),
                         {'AgiBot X1': 'built as a few', 'Fourier N1': 'built as a few'})

    def test_template_quantities_of_types_3_and_4_have_names_of_their_own(self):
        # E11.7 point 2: a robot of a file of type 3 or 4 takes "…, types 3 and 4"; of types 1 and 2 as before.
        with tempfile.TemporaryDirectory() as folder:
            build_apart(os.path.join(folder, 'apart.xlsx'), {('Robots', 0, 2): 3})
            apart = schemas.read_parts_taken_apart(os.path.join(folder, 'apart.xlsx'))
        self.assertEqual(schemas.template_quantity(apart, 'Robot A', schemas.JOINT_SHARE),
                         'Joint modules, share of the robot mass, types 3 and 4')
        self.assertEqual(schemas.template_quantity(apart, 'Robot B', schemas.ENERGY_PER_KG),
                         'Battery energy per kg of robot')

    def test_a_robot_without_a_mass_is_not_drawn_while_its_type_is_drawn_from_the_workbook(self):
        # "If there is no mass then it should not be taken into the evaluation" (2026-10-30; E10.1 point 4): Robot D,
        # of type 6, no mass.
        six = [r for r in self.ROWS if r[5] == '6']
        for run in (schemas.IN_RUN_NOT, schemas.IN_RUN_WORKBOOK):
            with tempfile.TemporaryDirectory() as folder:
                path = os.path.join(folder, 'register.xlsx')
                build_register(path, self.ROWS, others={6: [(six[0], run)]})
                faults = schemas.check_type_sheets(path, schemas.read_register(path), Params(), {1: self.APART})
            if run == schemas.IN_RUN_NOT:
                self.assertEqual([f.text for f in faults], [])
            else:
                self.assertFaultSays(faults, "5 Robot D: 'In the run' is '" + schemas.IN_RUN_WORKBOOK + "', but")

    def test_a_robot_of_type_2_missing_from_its_sheet(self):
        with tempfile.TemporaryDirectory() as folder:
            path = os.path.join(folder, 'register.xlsx')
            build_register(path, self.ROWS + self.TYPE_TWO, type_two=[(self.TYPE_TWO[0], schemas.IN_RUN_WORKBOOK)])
            faults = schemas.check_type_sheets(path, schemas.read_register(path), Params(), {1: self.APART})
        self.assertFaultSays(faults, '9 Robot H: a robot of type 2')

    def test_it_is_read_robot_by_robot_with_what_the_run_does(self):
        with tempfile.TemporaryDirectory() as folder:
            path = os.path.join(folder, 'register.xlsx')
            build_register(path, self.ROWS)
            listed = schemas.read_type_sheet(path, 1)
        self.assertEqual([r.number for r in listed], [1, 6, 7])
        self.assertEqual([r.in_run for r in listed], ['drawn: its own parts', 'drawn: its own parts',
                                                      'not drawn: no mass stated'])
        self.assertEqual(listed[1].types, (4, 1))
        self.assertEqual(listed[1].mass, (29, 30, 31))

    def test_a_register_without_the_sheet_is_refused(self):
        with tempfile.TemporaryDirectory() as folder:
            path = os.path.join(folder, 'register.xlsx')
            build_register(path, without_type_one=True)
            with self.assertRaises(schemas.WorkbookError):
                schemas.read_type_sheet(path, 1)

    def test_a_robot_of_type_1_missing_from_the_sheet(self):
        self.assertFaultSays(self.faults(self.ROWS, self.listed()[:-1]), '7 Robot F')

    def test_a_robot_listed_that_is_not_of_type_1(self):
        other = (REGISTER_ROWS[1], 'drawn: its own parts')
        self.assertFaultSays(self.faults(self.ROWS, self.listed() + [other]), '2 Robot B')

    def test_a_robot_listed_twice(self):
        self.assertFaultSays(self.faults(self.ROWS, self.listed() + self.listed()[:1]), 'twice')

    def test_a_robot_listed_otherwise_than_in_the_sheet_robots(self):
        changed = [((6, 'Robot E', 29, 32, 35, '4, 1', 'legs', '', ''), self.listed()[1][1])]
        self.assertFaultSays(self.faults(self.ROWS, self.listed()[:1] + changed + self.listed()[2:]), 'Mass mode')

    def test_a_robot_without_a_mass_said_to_be_drawn(self):
        wrong = [(self.listed()[2][0], self.listed()[1][1])]
        self.assertFaultSays(self.faults(self.ROWS, self.listed()[:2] + wrong), 'not drawn')

    def test_a_robot_with_a_mass_said_not_to_be_drawn(self):
        wrong = [(self.listed()[1][0], 'not drawn: no mass stated')]
        self.assertFaultSays(self.faults(self.ROWS, self.listed()[:1] + wrong + self.listed()[2:]), 'its own parts')

    def test_a_robot_of_type_1_with_a_mass_and_no_rows_of_its_own(self):
        # Since 2026-10-29 (the entry, decision C) a robot is drawn from its own rows only; since 2026-10-30 (Q4) one
        # with a mass and no rows of its own is not yet taken apart, and its sheet must say so.
        rows = [list(r) for r in self.ROWS]
        rows[5][8] = ''
        rows = [tuple(r) for r in rows]
        listed = [(r, 'drawn: its own parts') for r in rows if '1' in [t.strip() for t in r[5].split(',')]]
        self.assertFaultSays(self.faults(rows, listed), 'no rows of its own in its type\'s parts file is not yet '
                                                        'taken apart')
        listed = [(r, in_the_run(r)) for r in rows if '1' in [t.strip() for t in r[5].split(',')]]
        self.assertEqual([run for _, run in listed], ['drawn: its own parts', schemas.IN_RUN_LATER,
                                                      'not drawn: no mass stated'])
        self.assertEqual([f.text for f in self.faults(rows, listed)], [])

    def test_a_robot_taken_apart_said_not_to_be_drawn(self):
        wrong = [(self.listed()[0][0], 'not drawn: no mass stated')]
        self.assertFaultSays(self.faults(self.ROWS, wrong + self.listed()[1:]), 'its own parts')


if __name__ == '__main__':
    unittest.main()


class TestOverviewBoxes(unittest.TestCase):
    """Matthias, 2026-11-02: "Sorry overview_1 is bad. You should have found this", then "Yes, build it": on 01's
    overview pages, drawn with every robot type taken apart, every text inside the box it starts in; the robot types'
    counts on the cards of overview_2, and its line of what is open counted from the register."""

    @classmethod
    def setUpClass(cls):
        params = Params()
        paths = [real_parts_file(n) for n in TYPE_FOLDERS] + [absolute(params.data.register),
                                                              absolute(params.data.workbook)]
        if not all(os.path.exists(p) for p in paths):
            raise unittest.SkipTest('the parts files, the register or the workbook are not on disk')
        cls.params = params
        cls.register = schemas.read_register(absolute(params.data.register))
        cls.book = schemas.read_workbook(absolute(params.data.workbook), params)
        files = {n: schemas.read_parts_taken_apart(real_parts_file(n)) for n in TYPE_FOLDERS}
        cls.views = {n: v for n in files if (v := schemas.type_parts(files, cls.register, n)) is not None}

    def pages(self) -> list:
        reports = {c.number: None for c in self.book.categories}
        return [schemas.overview_flow(self.register, self.views, self.params),
                schemas.overview_types(self.book, [], reports, self.views, self.params, self.register)]

    def test_every_text_inside_its_box(self):
        from matplotlib.patches import Rectangle
        from matplotlib.text import Text
        for k, figure in enumerate(self.pages()):
            figure.canvas.draw()
            renderer = figure.canvas.get_renderer()
            boxes = [p.get_window_extent(renderer) for p in figure.axes[0].patches if isinstance(p, Rectangle)]
            for t in figure.findobj(Text):
                if not t.get_text().strip():
                    continue
                e = t.get_window_extent(renderer)
                inside = [b for b in boxes if b.x0 <= e.x0 + 1 <= b.x1 and b.y0 <= e.y1 - 1 <= b.y1]
                if inside:
                    b = min(inside, key=lambda b: b.width * b.height)
                    self.assertTrue(e.x1 <= b.x1 + 1 and e.y0 >= b.y0 - 1, msg=f'page {k + 1}: {t.get_text()[:60]}')
            schemas.plt.close(figure)

    def test_the_open_line_counted_from_the_register(self):
        from matplotlib.text import Text
        figure = self.pages()[1]
        words = ' '.join(t.get_text() for t in figure.findobj(Text))
        schemas.plt.close(figure)
        self.assertNotIn('robot types 3 and 4 together', words)
        self.assertIn('Open:', words)
        for n, view in self.views.items():
            taken, of, _ = schemas.taken_count(n, self.register, view)
            if taken < of:
                self.assertIn(f'{n} ({of - taken})', words, msg=n)


class TestHydraulicsKind(unittest.TestCase):
    """EVIDENCE.md E27.7 points 8 and 9.7 (Matthias, 2026-11-04, "Yes, agree E27.7", "Yes, build it"): the hydraulic
    power unit, its manifold, the oil and the hoses one kind of part of their own, "Hydraulic power unit, oil and
    hoses", its colour of the same published palette (Paul Tol's discrete rainbow) as the others, unused before; a
    hydraulic actuator in the row of its place, the ankles' too."""

    TOL_DISCRETE_RAINBOW = {'#E8ECFB', '#D9CCE3', '#D1BBD7', '#CAACCB', '#BA8DB4', '#AE76A3', '#AA6F9E', '#994F88',
                            '#882E72', '#1965B0', '#437DBF', '#5289C7', '#6195CF', '#7BAFDE', '#4EB265', '#90C987',
                            '#CAE0AB', '#F7F056', '#F7CB45', '#F6C141', '#F4A736', '#F1932D', '#EE8026', '#E8601C',
                            '#E65518', '#DC050C', '#A5170E', '#72190E', '#42150A'}

    def test_the_kind_and_its_colour(self):
        name, colour = schemas.KINDS['hydraulics']
        self.assertEqual(name, 'Hydraulic power unit, oil and hoses')
        self.assertIn(colour, self.TOL_DISCRETE_RAINBOW)
        self.assertNotIn(colour, {c for k, (_, c) in schemas.KINDS.items() if k != 'hydraulics'})
        self.assertEqual(schemas.PART_KIND['Hydraulics'], 'hydraulics')
        self.assertEqual(schemas.PART_KIND['Ankles'], 'ankles')
        for table in (schemas.SPOTS, schemas.MARKS, schemas.KIND_HOLDS):
            self.assertIn('hydraulics', table)


class TestTableHeadingsInsideTheBand(unittest.TestCase):
    """Matthias, 2026-11-04, "Yes, do the package" (the robots tables' "Frame and shell" heading touched the right edge
    of its band: 1.3 px past it on every type's table, V166): every heading of the band at least 0.1 inch inside it."""

    def test_every_heading_inside_the_band(self):
        from matplotlib.colors import to_rgb
        from matplotlib.patches import Rectangle
        from matplotlib.text import Text
        params = Params()
        paths = [real_parts_file(n) for n in TYPE_FOLDERS] + [absolute(params.data.register)]
        if not all(os.path.exists(p) for p in paths):
            self.skipTest('the parts files or the register are not on disk')
        register = schemas.read_register(absolute(params.data.register))
        files = {n: schemas.read_parts_taken_apart(real_parts_file(n)) for n in TYPE_FOLDERS}
        for n in files:
            figure = schemas.robots_table_pages(schemas.type_parts(files, register, n), n)[0]
            figure.canvas.draw()
            renderer = figure.canvas.get_renderer()
            band = next(p for p in figure.axes[0].patches if isinstance(p, Rectangle)
                        and p.get_facecolor()[:3] == to_rgb(schemas.TABLE_HEAD)).get_window_extent(renderer)
            band.y0 -= (schemas.T_BAND[1] - schemas.T_BAND[0] - schemas.T_TIER) * figure.dpi   # and its light tier
            for t in figure.findobj(Text):
                e = t.get_window_extent(renderer)
                if t.get_text().strip() and band.y0 <= (e.y0 + e.y1) / 2 <= band.y1:
                    self.assertLessEqual(e.x1, band.x1 - 0.1 * figure.dpi, msg=(n, t.get_text()))
                    self.assertGreaterEqual(e.x0, band.x0, msg=(n, t.get_text()))
            schemas.plt.close(figure)



class TestHowARobotIsTakenApart(unittest.TestCase):
    """Matthias, 2026-11-08: "I want a detailed list of the component, so it is easy to understand and establish a
    recycling to know how to take it apart!!!", the four groups in his words, "Also the joints the can be split up in
    smaller parts. I waht schemas for this. So that you have documented this once for all!!", "Yes do it": the one list
    of four groups and their parts (TAKEN_APART), the rule that places every row in a part (taken_part) and the page that
    draws them (taken_apart_page)."""

    def test_the_four_groups_and_their_parts(self):
        self.assertEqual(list(schemas.TAKEN_APART), ['Joints', 'Battery', 'Electronics', 'Body'])
        self.assertEqual(schemas.TAKEN_PARTS, [
            'Magnets', 'Motor windings and steel', 'Gears and bearings', 'Housings and other parts', 'Hydraulics',
            'Cells', 'Housing, busbars and wires', 'PCB', 'Small PCB', 'Wires', 'Sensors', 'Frame', 'Shell',
            'Screws, pins and bearings'])
        self.assertEqual(len(set(schemas.TAKEN_PARTS)), 14)                 # each part once
        self.assertEqual(set(schemas.GROUP_COLOURS), set(schemas.TAKEN_APART))
        # Every kind of part in a group: nothing of a robot outside the four.
        self.assertEqual(set(schemas.KIND_GROUP), set(schemas.KINDS))
        self.assertTrue(set(schemas.PART_KIND.values()) <= set(schemas.KIND_GROUP))

    def test_every_row_goes_where_he_said(self):
        # By hand, row by row, each in his words: the joints with the wheels and the hydraulics; sensors, fans, boards
        # and wires the electronics wherever they sit; the battery; the body with its screws.
        rows = [
            (dict(kind='hips', item='Motor rotor', material='NdFeB magnets'), 'Magnets'),
            (dict(kind='base', item='Magnet carrier', material='NdFeB magnets'), 'Magnets'),          # a wheel's motor
            (dict(kind='hydraulics', item='Hydraulic power unit', material='NdFeB magnets'), 'Magnets'),
            (dict(kind='knees', item='Motor stator', material='Copper'), 'Motor windings and steel'),
            (dict(kind='lift', item='Motor rotor', material='Electrical steel'), 'Motor windings and steel'),
            (dict(kind='waist', item='Gear stage 1, sun gear', material='Steel'), 'Gears and bearings'),
            (dict(kind='arms', item='Two small bearings', material='Steel'), 'Gears and bearings'),
            (dict(kind='ankles', item='Output flange', material='Steel'), 'Housings and other parts'),
            (dict(kind='base', item='Casters', material=''), 'Housings and other parts'),
            (dict(kind='lift', item='Lift column: aluminium profile', material=''), 'Housings and other parts'),
            (dict(kind='hips', item='Hydraulic actuators, hips'), 'Hydraulics'),
            (dict(kind='headjoints', item='Servo valves, head'), 'Hydraulics'),
            (dict(kind='knees', item='Actuator bodies, rods and seals, knees', material='Titanium alloy'), 'Hydraulics'),
            (dict(kind='hydraulics', item='Hydraulic oil', material='Other'), 'Hydraulics'),
            (dict(kind='hips', item='Hip fan'), 'PCB'),                                             # "Fans are parts
            (dict(kind='boards', item='Main board fan'), 'PCB'),                                    # of the electronic"
            (dict(kind='boards', item='Main board heat sink: heat pipes and fins', material='Copper'), 'PCB'),
            (dict(kind='boards', component='circuit boards'), 'PCB'),
            (dict(kind='hips', component='circuit boards'), 'Small PCB'),                           # a driver board
            (dict(kind='battery', component='circuit boards'), 'Small PCB'),                        # its management
            (dict(kind='head', component='circuit boards'), 'Small PCB'),
            (dict(kind='cables', component='circuit boards'), 'Small PCB'),                         # the legs' boards
            (dict(kind='cables', component='cables', material='Copper'), 'Wires'),
            (dict(kind='cables', component='connectors'), 'Wires'),
            (dict(kind='hips', component='other sensors'), 'Sensors'),                              # an encoder
            (dict(kind='head', component='cameras'), 'Sensors'),
            (dict(kind='head', item='Camera, head', material='Aluminium alloys', sensor=True), 'Sensors'),
            (dict(kind='battery', item='Battery cells', material='Battery cells'), 'Cells'),
            (dict(kind='battery', item='Auxiliary battery cells (30 V)'), 'Cells'),
            (dict(kind='battery', item='Battery housing, busbars and wires', material='Aluminium alloys'),
             'Housing, busbars and wires'),
            (dict(kind='frame', item='Frame', material='Aluminium alloys'), 'Frame'),
            (dict(kind='frame', item='Frame and shell'), 'Frame'),
            (dict(kind='frame', item='Shell: ABS composite', material='Plastics'), 'Shell'),
            (dict(kind='frame', item='Magnets in the covers, N52 (80)', material='NdFeB magnets'), 'Shell'),
            (dict(kind='frame', item='Screws, grade 12.9 (753)', material='Steel'), 'Screws, pins and bearings'),
            (dict(kind='frame', item='Bearings outside the actuators (9)'), 'Screws, pins and bearings'),
        ]
        for how, part in rows:
            self.assertEqual(schemas.taken_part(**how), part, msg=how)

    def test_a_row_it_cannot_place_stops(self):
        for how in (dict(kind='frame', item='Gold-plated widget'), dict(kind='hips', item='Housing of the frame'),
                    dict(kind='head', item='Hydraulic actuators, head'),     # a head actuator is a head joint
                    dict(kind='nowhere', item='Frame'), dict(kind='boards', component='fans')):
            with self.assertRaises(ValueError, msg=how):
                schemas.taken_part(**how)

    def test_the_page_draws_the_list_and_nothing_else(self):
        figure = schemas.taken_apart_page()
        texts = [t.get_text().replace('\n', ' ') for t in figure.axes[0].texts]
        joined = ' '.join(texts)
        self.assertEqual(texts[0], 'How a humanoid robot is taken apart: four groups and their parts')
        for group, (what, parts) in schemas.TAKEN_APART.items():
            self.assertIn(group, texts)
            self.assertIn(what, joined)
            for part, holds in parts:
                self.assertIn(part, texts)
                self.assertIn(holds, joined)
        for word in schemas.PROJECT_WORDS:
            self.assertNotIn(word, joined)
        # Every box on the page and above the note at its foot; no text below 14 points; no text beyond its box.
        renderer = figure.canvas.get_renderer()
        note = next(t for t in figure.axes[0].texts if t.get_text().startswith('Every element'))
        boxes = [p.get_window_extent(renderer) for p in figure.axes[0].patches]
        page = figure.bbox
        for box in boxes:
            self.assertGreaterEqual(box.y0, note.get_window_extent(renderer).y1)
            self.assertLessEqual(box.y1, page.y1)
        for t in figure.axes[0].texts:
            self.assertGreaterEqual(t.get_fontsize(), schemas.SCREEN_TEXT)
            e = t.get_window_extent(renderer)
            self.assertLessEqual(e.x1, page.x1)
            if t is not note and texts.index(t.get_text().replace('\n', ' ')) > 0:
                inside = [b for b in boxes if b.x0 <= e.x0 <= b.x1 and b.y0 <= e.y1 <= b.y1 + 1]
                self.assertTrue(inside, msg=t.get_text())
                self.assertLessEqual(e.x1, max(b.x1 for b in inside), msg=t.get_text())
                self.assertGreaterEqual(e.y0, min(b.y0 for b in inside) - 1, msg=t.get_text())
        schemas.plt.close(figure)


class TestBoxTitles(unittest.TestCase):
    """Matthias, 2026-11-13, on 01's boxes: "I do not want any normal text in white. So this has to be bright. But the
    title band should be darker"; "The titles can and should be white, if the background is darker. ... You had rules
    for contrast, which you are not using at all"; "Try to be consistent"; "There are color schemas, which address the
    topic"; "The titles are finally good, but not the subboxes under joints, batteries etcs. They look more important
    than the titles"; to the example in the U.S. Web Design System's colours: "This is perfect. Now put the rules and
    test together". Each fault he found, a test:
    1. every box colour one of the published scheme's (USWDS, grade 60), none made up;
    2. every box title white, on a band of the box's colour at full strength, 4.5 : 1 at least (the contrast rule);
    3. one rule for every box: no title dark on one box and white on another;
    4. the rest of a box light (the colour at BODY_SHARE), its text dark, no normal text in white;
    5. a part's box below its group's title, lighter: its name dark on the group's light shade, never on a band as
       strong as the group's."""

    # USWDS system tokens of grade 60, as listed on designsystem.digital.gov/design-tokens/color/system-tokens/ (read
    # 2026-11-13 through a fetching agent): white text on them 6.1 to 7.0 : 1.
    USWDS_60 = {'blue-60': '#2c608a', 'blue-60v': '#005ea2', 'cyan-60': '#2a646d', 'cyan-60v': '#00687d',
                'mint-60': '#286846', 'mint-60v': '#146947', 'green-60': '#4c6424', 'green-60v': '#466c04',
                'gold-60': '#6b5947', 'gold-60v': '#7a591a', 'yellow-60': '#6b5a39', 'yellow-60v': '#776017',
                'orange-60': '#775540', 'orange-60v': '#8c471c', 'red-60': '#a23737', 'red-60v': '#b50909',
                'magenta-60': '#8b4566', 'magenta-60v': '#ab2165', 'violet-60': '#665190', 'violet-60v': '#783cb9',
                'indigo-60': '#4d52af', 'indigo-60v': '#4a50c4', 'gray-60': '#5c5c5c'}

    def colours(self) -> list:
        return list(schemas.BOX_COLOURS.values()) + list(schemas.GROUP_COLOURS.values())

    def test_1_every_colour_from_the_scheme(self):
        for colour in self.colours():
            self.assertIn(colour.lower(), self.USWDS_60.values(), msg=colour)

    def test_2_to_4_a_box_of_each_colour(self):
        from matplotlib.colors import to_rgba
        for colour in self.colours():
            figure, axes = schemas.screen_page()
            schemas.screen_box(axes, 1.0, 1.0, 5.0, 'A title', 'its words on the rest of the box', colour, 1.5)
            body, band = axes.patches
            title, words = axes.texts
            self.assertEqual(band.get_facecolor(), to_rgba(colour), msg=colour)               # full strength
            self.assertEqual(to_rgba(title.get_color()), to_rgba('white'), msg=colour)         # 2 and 3: white
            self.assertGreaterEqual(schemas.contrast_ratio('white', colour), 4.5, msg=colour)
            self.assertEqual(body.get_facecolor(), to_rgba(colour, schemas.BODY_SHARE), msg=colour)   # 4: light,
            self.assertEqual(to_rgba(words.get_color()), to_rgba(schemas.SCREEN_INK), msg=colour)     # dark text
            shown = tuple(schemas.BODY_SHARE * c + 1 - schemas.BODY_SHARE for c in to_rgba(colour)[:3])
            self.assertGreaterEqual(schemas.contrast_ratio(schemas.SCREEN_INK, shown), 7.0, msg=colour)
            schemas.plt.close(figure)

    def test_5_how_a_robot_is_taken_apart(self):
        from matplotlib.colors import to_rgba
        figure = schemas.taken_apart_page()
        axes = figure.axes[0]

        def band_under(text):
            x, y = text.get_position()
            under = [p for p in axes.patches if p.get_x() <= x <= p.get_x() + p.get_width()
                     and p.get_y() <= y <= p.get_y() + p.get_height()]
            return max(under, key=lambda p: p.get_zorder())                    # the patch drawn on top, under it
        for group, colour in schemas.GROUP_COLOURS.items():
            title = next(t for t in axes.texts if t.get_text() == group)
            self.assertEqual(band_under(title).get_facecolor(), to_rgba(colour), msg=group)
            self.assertEqual(to_rgba(title.get_color()), to_rgba('white'), msg=group)
        for part, group in schemas.TAKEN_GROUP.items():
            name = next(t for t in axes.texts if t.get_text().replace('\n', ' ') == part)
            self.assertEqual(band_under(name).get_facecolor(), to_rgba(schemas.GROUP_COLOURS[group], schemas.BODY_SHARE),
                             msg=part)                                          # the group's light shade, not its band
            self.assertEqual(to_rgba(name.get_color()), to_rgba(schemas.SCREEN_INK), msg=part)
        # no normal text in white: only the four groups' titles
        for t in axes.texts:
            if t.get_text() not in schemas.GROUP_COLOURS:
                self.assertGreaterEqual(schemas.contrast_ratio(t.get_color(), 'white'), 12.0, msg=t.get_text()[:40])
        schemas.plt.close(figure)


class TestRobotsTables(unittest.TestCase):
    """The rule "Tables on a page" (the GitHub folder's CLAUDE.md §5), from Matthias, 2026-11-13: "These tables are very
    very bad. The table hearder is just shit", "Text goes into other field. There are units and the header has units.
    Especially the scales are not understandable", "NO NO NO, why are there now no scales. You can do it better", "It is
    a waste of space", "Aligne the header damit!!!", "Define rules and test damit!!". One test for each point, on every
    page of every robot type: 1 a unit once, in its title; 2 each bar with a scale (a line, its ticks, their numbers
    from 0, its lines down the rows) and its bars on it; 3 every text inside its field; 4 the heading white on the dark
    tier, each title where its column starts or as its entries align, every text of a tier on one baseline; 5 the
    groups' headings dark on the light tier; 6 no width left empty: the bars take it."""

    @classmethod
    def setUpClass(cls):
        params = Params()
        paths = [real_parts_file(n) for n in TYPE_FOLDERS] + [absolute(params.data.register)]
        if not all(os.path.exists(p) for p in paths):
            raise unittest.SkipTest('the parts files or the register are not on disk')
        register = schemas.read_register(absolute(params.data.register))
        files = {n: schemas.read_parts_taken_apart(real_parts_file(n)) for n in TYPE_FOLDERS}
        cls.tables = {}
        for n in TYPE_FOLDERS:
            view = schemas.type_parts(files, register, n)
            rows = schemas.robots_table_rows(view)
            cls.tables[n] = (rows, schemas.table_fields(rows, schemas.base_marks(rows)),
                             schemas.robots_table_pages(view, n))

    @classmethod
    def tearDownClass(cls):
        for _, _, pages in getattr(cls, 'tables', {}).values():
            for figure in pages:
                schemas.plt.close(figure)

    def texts(self, figure, top: float, foot: float) -> list:
        # the texts between `top` and `foot` inches from the page's top
        return [t for t in figure.axes[0].texts if t.get_text().strip() and top <= t.get_position()[1] <= foot]

    def bars(self, fields) -> list:
        return [f for f in fields if f.entry is None]

    def test_1_a_unit_once_in_its_title(self):
        for n, (rows, fields, pages) in self.tables.items():
            self.assertEqual([f.title for f in fields if '(' in f.title], ['Height (m)', 'Mass (kg)', 'Battery (Wh)'])
            for figure, lines in zip(pages, schemas.table_pages(rows)):
                bottom = schemas.T_TOP + len(lines) * schemas.T_ROW
                for t in self.texts(figure, schemas.T_TOP, bottom):
                    self.assertFalse(re.search(r'\d\s*(m|kg|Wh)$', t.get_text()), msg=(n, t.get_text()))

    def test_2_each_bar_has_its_scale_and_its_bars_on_it(self):
        from matplotlib.colors import to_rgb
        for n, (rows, fields, pages) in self.tables.items():
            for figure, lines in zip(pages, schemas.table_pages(rows)):
                axes = figure.axes[0]
                bottom = schemas.T_TOP + len(lines) * schemas.T_ROW
                light = self.texts(figure, schemas.T_BAND[0] + schemas.T_TIER, schemas.T_BAND[1])
                for bar in self.bars(fields):
                    # its line along the light tier's foot, the field's width
                    self.assertTrue([l for l in axes.lines if list(l.get_xdata()) == [bar.left, bar.right]
                                     and l.get_ydata()[0] == l.get_ydata()[1]], msg=(n, bar.title))
                    numbers = sorted((t for t in light if bar.left - 1e-9 <= t.get_position()[0] <= bar.right + 1e-9),
                                     key=lambda t: t.get_position()[0])
                    values = [float(t.get_text()) for t in numbers]
                    self.assertGreaterEqual(len(values), 2, msg=(n, bar.title))
                    self.assertEqual(values[0], 0, msg=(n, bar.title))
                    self.assertEqual(values, sorted(values), msg=(n, bar.title))
                    self.assertAlmostEqual(numbers[0].get_position()[0], bar.left, msg=(n, bar.title))
                    self.assertAlmostEqual(numbers[-1].get_position()[0], bar.right, msg=(n, bar.title))
                    for t in numbers:                                   # each number's tick and its line down the rows
                        x = t.get_position()[0]
                        self.assertTrue([l for l in axes.lines if list(l.get_xdata()) == [x, x]
                                         and max(l.get_ydata()) >= bottom - 1e-9], msg=(n, bar.title, t.get_text()))
                # every bar inside its field: the mass's from its lowest to its highest, the battery's from 0
                for patch in axes.patches:
                    if patch.get_facecolor()[:3] == to_rgb(schemas.TABLE_BAR):
                        field = next(b for b in self.bars(fields)
                                     if b.left - 1e-6 <= patch.get_x() <= b.right + 1e-6)
                        self.assertLessEqual(patch.get_x() + patch.get_width(), field.right + 1e-6, msg=n)
            # an outlier's row: its mass written, no bar; the mass's scale to the largest robot drawn
            self.assertFalse(any(r.outlier for r in rows))

    def test_3_every_text_inside_its_field(self):
        for n, (rows, fields, pages) in self.tables.items():
            for figure, lines in zip(pages, schemas.table_pages(rows)):
                figure.canvas.draw()
                renderer = figure.canvas.get_renderer()
                to_page = figure.axes[0].transData.inverted()
                bottom = schemas.T_TOP + len(lines) * schemas.T_ROW              # the page's rows end; the key below
                for t in figure.axes[0].texts:
                    x, y = t.get_position()
                    if not t.get_text().strip() or not schemas.T_TOP <= y <= bottom or x > fields[-1].right:
                        continue
                    if t.get_text().replace(' (continued)', '') in schemas.JOINT_GROUPS.values():
                        continue                                                # a group's heading spans the row
                    box = t.get_window_extent(renderer)
                    left, right = sorted(to_page.transform([(box.x0, 0), (box.x1, 0)])[:, 0])
                    k = next(k for k, f in enumerate(fields) if f.left - 1e-6 <= x <= f.right + 1e-6)
                    # 'no battery' from its bar's start over its number's field, both empty in its row
                    last = k + 1 if t.get_text() == 'no battery' else k
                    self.assertGreaterEqual(left, fields[k].left - 0.01, msg=(n, t.get_text()))
                    self.assertLessEqual(right, fields[last].right + 0.01, msg=(n, t.get_text()))

    def test_3_a_name_too_long_stops_it(self):
        # A deliberate fault: a robot's name so long that the columns cannot fit before the cells.
        from dataclasses import replace
        rows, fields, _ = self.tables[2]
        long = replace(rows[0], name='A robot whose name is far too long for any table of this page at all')
        with self.assertRaises(ValueError):
            schemas.table_fields(rows + [long], schemas.base_marks(rows))

    def test_4_the_heading(self):
        from matplotlib.colors import to_rgba
        for n, (rows, fields, pages) in self.tables.items():
            figure = pages[0]
            tier = schemas.T_BAND[0] + schemas.T_TIER
            dark = self.texts(figure, schemas.T_BAND[0], tier)
            titles = {t.get_text(): t for t in dark}
            for f in fields:
                if not f.title:
                    continue
                t = titles[f.title]
                self.assertEqual(to_rgba(t.get_color()), to_rgba('white'), msg=(n, f.title))
                where = (f.left, 'left') if f.entry is None else (f.at, f.align)   # a bar's title where it starts
                self.assertEqual((t.get_position()[0], t.get_horizontalalignment()), where, msg=(n, f.title))
            self.assertEqual(to_rgba(titles['Where its numbers come from'].get_color()), to_rgba('white'))
            light = self.texts(figure, tier, schemas.T_BAND[1])
            for tier_texts in (dark, light):                                  # one baseline a tier
                self.assertEqual(len({round(t.get_position()[1], 6) for t in tier_texts}), 1, msg=n)
                self.assertEqual({t.get_verticalalignment() for t in tier_texts}, {'baseline'}, msg=n)

    def test_5_the_groups_headings(self):
        from matplotlib.colors import to_rgba
        for n, (rows, fields, pages) in self.tables.items():
            figure = pages[0]
            for t in figure.axes[0].texts:
                if t.get_text().replace(' (continued)', '') in schemas.JOINT_GROUPS.values():
                    x, y = t.get_position()
                    band = max((p for p in figure.axes[0].patches if p.get_y() <= y <= p.get_y() + p.get_height()
                                and p.get_x() <= x <= p.get_x() + p.get_width()), key=lambda p: p.get_zorder())
                    self.assertEqual(band.get_facecolor(), to_rgba(schemas.TABLE_HEAD, schemas.TABLE_SUB), msg=n)
                    self.assertEqual(to_rgba(t.get_color()), to_rgba(schemas.SCREEN_INK), msg=n)

    def test_7_the_bases_as_a_footnote(self):
        # Matthias, 2026-11-13: "the base column is a wast of space, as it is hard applicable. Have it as a footnote for
        # the few robots": no column of the base; a robot on wheels its base's mark after its name, the most common base
        # ¹; each page's key names the bases of its rows with their marks, and no other.
        from matplotlib.text import Text
        for n, (rows, fields, pages) in self.tables.items():
            self.assertNotIn('Base', [f.title for f in fields], msg=n)
            marks = schemas.base_marks(rows)
            counts = [sum(r.base == b for r in rows) for b in marks]
            self.assertEqual(counts, sorted(counts, reverse=True), msg=n)
            for figure, lines in zip(pages, schemas.table_pages(rows)):
                words = [t.get_text() for t in figure.findobj(Text)]
                key = next((w for w in words if w.startswith(schemas.TABLE_KEY[:30])), '').replace('\n', ' ')
                on_page = {line[1].base for line in lines if line[0] == 'robot' and line[1].base}
                for line in lines:
                    if line[0] == 'robot':
                        r = line[1]
                        self.assertIn(r.name + (f' {schemas.OUTLIER_MARK}' if r.outlier else '')
                                      + marks.get(r.base, ''), words, msg=(n, r.name))
                for base, mark in marks.items():
                    self.assertEqual(f'{mark} {base}' in key, base in on_page, msg=(n, base))

    def test_8_the_foot_names_the_marks_of_its_page(self):
        # Matthias, 2026-11-15, "Do the fixes" (Table foot: page's marks only): a page's foot explains † (joints a share
        # of the mass) and ‡ (a lift column) only where a row of that page carries the mark, as it names only the bases
        # of its rows (test 7).
        from matplotlib.text import Text
        for n, (rows, fields, pages) in self.tables.items():
            for figure, lines in zip(pages, schemas.table_pages(rows)):
                words = [t.get_text() for t in figure.findobj(Text)]
                key = next((w for w in words if w.startswith(schemas.TABLE_KEY[:30])), '').replace('\n', ' ')
                robots = [line[1] for line in lines if line[0] == 'robot']
                self.assertEqual(schemas.TABLE_KEY_SHARES in key, any(r.shares for r in robots), msg=(n, key[-120:]))
                self.assertEqual(schemas.TABLE_KEY_WHEELS in key, any(r.lift for r in robots), msg=(n, key[-120:]))

    def test_6_no_width_left_empty(self):
        for n, (rows, fields, pages) in self.tables.items():
            self.assertAlmostEqual(fields[-1].right + schemas.TABLE_GAP, schemas.T_CELLS[0] - schemas.T_CELL[0] / 2,
                                   msg=n)
            for a, b in zip(fields, fields[1:]):
                gap = schemas.BAR_PAD if a.entry is None else schemas.TABLE_GAP
                self.assertAlmostEqual(b.left - a.right, gap, msg=(n, a.title, b.title))
            first, second = self.bars(fields)
            self.assertAlmostEqual(first.right - first.left, second.right - second.left, msg=n)


class TestCapacitorBoards(unittest.TestCase):
    """EVIDENCE.md E51 ("Yes, enter 1 to 8"): which boards carry large capacitors, a robot's own count of them, and the
    checks of the new constants."""

    def test_which_boards_carry_large_capacitors(self):
        for name in ('Capacitor buffer board', 'Capacitor board RBE-PWR-CAP', 'Motor capacitor board RBE-PWR-MCAP'):
            self.assertTrue(schemas.is_capacitor_board(name), name)
        for name in ('Driver board, small joint', 'Main control board (RK3588S, core board)',
                     'Battery management board', "Ceramic capacitors in a driver board (the G1's small joint's, "
                                                 'weighed)'):
            self.assertFalse(schemas.is_capacitor_board(name), name)

    def test_the_component_is_a_small_pcb(self):
        self.assertEqual(schemas.taken_part('hips', component='capacitors'), 'Small PCB')
        self.assertEqual(schemas.taken_part('cables', component='capacitors'), 'Small PCB')


class TestTheFont(unittest.TestCase):
    """Matthias, 2026-11-13: "These titles look ugly. Font terrible why the hell such a bold", "Do research which fonds
    are designe for best readability", then "All Luciole" and "fonts/Luciole/, in git": every page of every stage in
    Luciole, its files in the project, set by 01 when it is loaded (font_style, FONT_STYLE)."""

    def test_every_text_in_the_font_of_the_settings(self):
        params = Params()
        self.assertEqual(params.output.font, 'Luciole')
        self.assertTrue(glob.glob(os.path.join(absolute(params.output.font_folder), '*.ttf')))
        self.assertTrue(os.path.exists(os.path.join(absolute(params.output.font_folder), 'LICENSE.txt')))
        self.assertEqual(schemas.matplotlib.rcParams['font.family'], [params.output.font, schemas.FALLBACK_FONT])
        figure = schemas.plt.figure()
        texts = [figure.text(0.1, 0.1, 'Copper 0.8 kg'), figure.text(0.1, 0.3, 'Head', fontweight='bold')]
        figure.canvas.draw()
        self.assertEqual([t.get_fontname() for t in texts], [params.output.font] * 2)
        schemas.plt.close(figure)

    def test_every_letter_of_the_robots_names_has_a_glyph(self):
        # Matthias, 2026-11-13, "Yes, fix ψ first": Luciole has no ψ, and "PsiBot ψ-SynRobot" showed an empty box on
        # type 2's pages; the letters it lacks are drawn in FALLBACK_FONT. Every letter of every robot's name in the
        # register and in the parts files (the names the pages draw; the makers' names, some in Chinese letters, no page
        # draws), drawn, without matplotlib's warning of a glyph missing; the ψ itself first, so that the test stands
        # without the files too.
        import warnings
        params = Params()
        names = {'PsiBot ψ-SynRobot'}
        register = absolute(params.data.register)
        if os.path.exists(register):
            names |= {r.name for r in schemas.read_register(register) if r.name}
        for n in TYPE_FOLDERS:
            if os.path.exists(real_parts_file(n)):
                names |= set(schemas.read_parts_taken_apart(real_parts_file(n)).robots)
        letters = ''.join(sorted(set(''.join(names)) - set(' \n')))
        figure = schemas.plt.figure()
        figure.text(0.05, 0.5, letters, fontsize=10)
        figure.text(0.05, 0.3, letters, fontsize=10, fontweight='bold')
        with warnings.catch_warnings(record=True) as caught:
            warnings.simplefilter('always')
            figure.canvas.draw()
        schemas.plt.close(figure)
        self.assertEqual([str(w.message) for w in caught if 'missing from font' in str(w.message)], [])

    def test_no_font_file_stops_it(self):
        # A deliberate fault: the settings name a folder without a font file.
        params = Params()
        with tempfile.TemporaryDirectory() as folder:
            params.output.font_folder = folder
            with self.assertRaises(schemas.ParameterError) as caught:
                schemas.font_style(params)
        self.assertIn('no font file', str(caught.exception))


class TestPhase2CrossChecks(unittest.TestCase):
    """Dec 2026 Phase 2 overhaul: register-vs-PTA mass reconciliation, encoder-vs-joint consistency,
    and register Commercial tier / Fleet prior weight validation."""

    def test_real_register_and_pta_pass_new_cross_checks(self):
        params = Params()
        reg_path = absolute(params.data.register)
        files = {n: real_parts_file(n) for n in TYPE_FOLDERS}
        if not all(os.path.exists(p) for p in [reg_path, *files.values()]):
            self.skipTest('register or parts files not on disk')
        register = schemas.read_register(reg_path)
        aparts = {n: schemas.read_parts_taken_apart(p) for n, p in files.items()}
        self.assertEqual([f.text for f in schemas.check_register_pta_mass(register, aparts, params)], [])
        for n, apart in aparts.items():
            self.assertEqual([f.text for f in schemas.check_encoder_joint_consistency(apart)], [], msg=n)

    def test_register_pta_mass_mismatch_is_caught(self):
        import dataclasses
        params = Params()
        reg_path = absolute(params.data.register)
        p1 = real_parts_file(1)
        if not (os.path.exists(reg_path) and os.path.exists(p1)):
            self.skipTest('register or type 1 parts file not on disk')
        register = schemas.read_register(reg_path)
        apart = schemas.read_parts_taken_apart(p1)
        # Perturb first taken-apart type 1 robot mass in register by +10 kg
        perturbed = []
        changed = False
        for r in register:
            if not changed and r.taken_apart and r.taken_apart in apart.robots and None not in r.mass:
                perturbed.append(dataclasses.replace(r, mass=(r.mass[0] + 10, r.mass[1] + 10, r.mass[2] + 10)))
                changed = True
            else:
                perturbed.append(r)
        self.assertTrue(changed)
        faults = schemas.check_register_pta_mass(perturbed, {1: apart}, params)
        self.assertEqual(len(faults), 1)
        self.assertIn('differs from parts_taken_apart.xlsx mean', faults[0].text)

    def test_stale_encoder_count_is_caught(self):
        import dataclasses
        p1 = real_parts_file(1)
        if not os.path.exists(p1):
            self.skipTest('type 1 parts file not on disk')
        apart = schemas.read_parts_taken_apart(p1)
        enc = next(s for s in apart.sensors if s.name == 'Encoder' and s.count is not None
                   and all(j.share is None for j in apart.joints if j.robot == s.robot))
        bad_sensors = [dataclasses.replace(s, count=s.count + 10) if s is enc else s for s in apart.sensors]
        bad_apart = dataclasses.replace(apart, sensors=bad_sensors)
        faults = schemas.check_encoder_joint_consistency(bad_apart)
        self.assertTrue(any(enc.robot in f.text and 'encoders' in f.text for f in faults), faults)

    def test_invalid_commercial_tier_and_prior_weight_caught(self):
        import openpyxl
        params = Params()
        with tempfile.TemporaryDirectory() as folder:
            path = os.path.join(folder, 'register.xlsx')
            build_register(path)
            wb = openpyxl.load_workbook(path)
            ws = wb['Robots']
            ws.cell(2, 18, 'bogus_tier')
            ws.cell(2, 19, 1.5)
            wb.save(path)
            reg = schemas.read_register(path)
        faults = [f.text for f in schemas.check_register(reg, params, {})]
        self.assertTrue(any('commercial tier' in t.lower() for t in faults), faults)
        self.assertTrue(any('fleet prior weight' in t.lower() for t in faults), faults)
