"""
01_schemas.py
=============

**Copyright notice:** Copyright © 2026 Empa, Matthias Roesslein
**Licence:** CC BY 4.0, Creative Commons Attribution 4.0 International; the full text is in `LICENSE`
at the root of the repository.

The schemas of this project: what the workbook defines for each category of humanoid robot, before
anything is drawn at random. Press Run. No arguments; every setting is in `src/params_schema.py`. Run
`00_parameters.py` first.

Matthias, 2026-10-26: "As far as I understand the new research there are four or five different type of
categrories for humanoid robots. Draw a repective schema and the we will go through and do separate code
for each of the different categories." The research has six categories; asked the same day, he chose to
draw all six.

WHAT IT READS
-------------
The workbook named by the setting `data.workbook` (`data/raw/humanoid_robots_2040_workbook.xlsx`), only
reading it:

  Taxonomy                  the definition of each category: what it is for, its height and mass, its
                            joints (degrees of freedom) and payload, its anchor robot (the robot whose
                            parts list stands for the category).
  Components & Materials    the parts list of each anchor robot: per part the quantity, the mass of one
                            unit and of all units (minimum, mode, maximum, in kg), the main material and
                            the evidence (Direct, Derived, Estimate); per category the sum of the parts,
                            the stated mass of the anchor robot and the difference between the two.
  Material Composition per Cat
                            the materials of each anchor robot: per material its grade, minimum, mode and
                            maximum in kg, its share of the category and its evidence; per category their sum
                            and the kilograms they leave unallocated against the parts list and against the
                            stated mass.

It also reads `data.shared_lists` (`data/researched/shared_lists.xlsx`): where every part and every material
name goes in the shared part groups, body regions and materials (decided by Matthias on 2026-10-26,
documentation/claude/SHARED_LISTS.md), and, in its sheet 'Battery cells', each robot type's battery row as cells
only. It reads `data.element_recipes` (`data/researched/element_recipes.xlsx`): the datasheets of the cells, the
compounds and the recipe of each cell down to its elements (documentation/claude/EVIDENCE.md, E1.7i to E1.7k). It
reads `data.parts_taken_apart` (`data/researched/<n>_<name>/parts_taken_apart.xlsx`, one file for each robot type
whose robots are taken apart): every robot of type 1, part by part, the Unitree G1, the AgiBot X1 and the Fourier N1
as taken apart (EVIDENCE.md E2.8 to E2.8e, agreed by Matthias on 2026-10-27) and the others from their own sources
(E5, agreed 2026-10-29), the robots of type 2 (E6 to E9, agreed 2026-10-30) and batch 1 of types 3 and 4 (E11.6, entered
on "Yes, build it", E11.7), and checks each file against the sibling
projects' files it names (`data.vehicle_pcb_composition`, `data.vehicle_sensor_composition`,
`data.data_center_element_composition`, `data.traction_motor_magnets`, `data.traction_motor_steels`), read where they
lie, and its grades against the element recipes. It reads the register `data.register`
(`data/researched/humanoid_register.xlsx`, written by tools/make_humanoid_register.py): its sheet Robots, every known
humanoid robot with its robot types, and its sheets Type 1 to Type 6, every robot of that type with what 02's run
does with it, checked against the sheet Robots (`check_register`, `check_type_sheets`); the outliers of
`composition.outliers`, robots of the register not drawn (the Neo1, EVIDENCE.md E30), against it (`check_outliers`),
each marked in its type's robots table and left out of what the pages say is drawn. And it looks in
`data.sources_dir` (`documentation/sources/`) for the report of each category.

WHAT IT CHECKS
--------------
Before drawing, `check_workbook` tests that the workbook agrees with itself, `check_shared_lists` that every
part and material name is placed once, under its own name, on the shared lists, `check_element_recipes` that the
recipes hold together, `check_battery_cells` that every battery is kept or built from cells that fit its packs and
`check_parts_taken_apart` that the robots of each type part by part hold together, `check_sibling_data` that the
sibling projects' files hold what they name and `check_grades` that every grade can be drawn (the list is in
`CHECKS_DONE`):
every minimum, mode and maximum in order, every mass of all units equal to the number times the mass of one,
every sum row equal to the sum of its rows, every difference and unallocated row equal to what it should be, the
colour of every row matching its evidence, the same categories in every sheet. A fault does not stop the drawing:
it is drawn in red, listed on faults.png and counted on the overview.

WHAT IT DRAWS
-------------
Into `output.schemas_dir` (`figures/schemas/`), every page 16 × 9 inches with no text below 14 points (Matthias,
2026-10-29: "I told you the 01 figures are shit", "Also the overview acn be done nicer!!", then "Yes, build it"):

  overview_1.png               how the model works: its inputs (Matthias's and the sibling projects'), its stages
                               and what they write, as boxes joined by arrows.
  overview_2.png               the six robot types, those whose steps have begun in colour, the others grey; the
                               faults found and what is open.
  notes.png                    how to read these pages, once.
  taken_apart.png              how a humanoid robot is taken apart: the four groups (joints, battery, electronics,
                               body) and their parts, each with what it holds; the one list 02 books every element
                               to and 04 splits and lists the elements in use by (TAKEN_APART).
  faults_<k>.png               every fault found, with where it is, or "No fault found"; what was checked and what
                               the checks cannot tell; as many pages as they need.
  categories/1_<name>_robots_<k>.png
                               robot type 1's robots, as 02 draws them: each robot's maker, mass (min / mode /
                               max), joints, battery and what of it rests most on estimates.
  categories/1_<name>_robot.png
                               robot type 1's kinds of part, where they sit on the robot (as on 02's figures), each
                               in the colour of its group.
  categories/1_<name>_kinds_of_part.png
                               what each of its kinds of part holds (since 2026-11-13, beside the robot until then).

Only the robot types `output.robot_types_with_pages` names get pages ("Type 1 only", 2026-10-29). A robot type whose
steps have not begun, when named there, gets its former pages of the workbook's anchor robot: categories/<n>_<name>.png
(its parts list), _shared_lists.png (its placements on the shared lists) and _robot.png (the robot and its materials
at the mode); they are redone by his figure rules when its steps begin.

The numbers are the workbook's minimum, mode and maximum, not draws. It needs no Monte Carlo run.

Where it sits: after 00_parameters.py. 02_composition.py follows it and reads the workbook, the shared lists and
the element recipes through the functions here (`read_workbook`, `read_shared_lists`, `read_element_recipes`, and
every check), so that what it draws is what these pages show.
"""

from __future__ import annotations

import math
import os
import re
import statistics
import sys
import textwrap
from dataclasses import dataclass, field

# Run from anywhere, and put the project root on the path, so that `src` imports. Must come before any
# import of src.
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

import matplotlib  # noqa: E402

matplotlib.use('Agg')  # draw into files only: no window opens, also in a terminal without a screen
import matplotlib.pyplot as plt  # noqa: E402
from matplotlib.colors import to_rgb, to_rgba  # noqa: E402  (the ink of a text on a colour, ink_on)
from matplotlib.patches import Circle, FancyArrowPatch, Rectangle  # noqa: E402
from matplotlib.font_manager import FontProperties  # noqa: E402  (a label's width as drawn, robots_table_pages)
from matplotlib.textpath import TextToPath  # noqa: E402
from matplotlib.ticker import MaxNLocator  # noqa: E402
from openpyxl import load_workbook  # noqa: E402

from src.params_schema import ParameterError, Params, absolute, current  # noqa: E402

# ------------------------------------------------------------------------------------------------------
# The font of every page of every stage (Matthias, 2026-11-13: "These titles look ugly. Font terrible why the hell such
# a bold", then "All Luciole"). Every stage loads this file (02 directly, 03 to 05 through 02), so the font is set here
# once, when it is loaded. No text of a page is bold, titles and headings included ("I do not like the bold titles. It
# looks gross and very dominant"); only the marks of the kinds of part on the robot, one number or letter each.
# ------------------------------------------------------------------------------------------------------
# The font of a letter the page's font lacks: matplotlib's own DejaVu Sans, which comes with matplotlib and so is on
# every computer that draws the pages. Luciole has no ψ and no non-breaking hyphen, and "PsiBot ψ-SynRobot" showed an
# empty box on robot type 2's pages (Matthias, 2026-11-13: "Yes, fix ψ first"); every other letter stays Luciole.
FALLBACK_FONT = 'DejaVu Sans'


def font_style(params: Params) -> dict:
    """The font of every page as matplotlib's settings: params.output.font, its files in params.output.font_folder
    registered with matplotlib, so that every computer draws the pages in it (a font matplotlib cannot find falls back
    to another without a word: FigureTests' rule font catches it), a letter it lacks in FALLBACK_FONT; the powers of ten
    written as math ($10^{6}$) in it too. Raises ParameterError where the folder holds no font file."""
    import glob
    from matplotlib import font_manager
    folder = absolute(params.output.font_folder)
    files = sorted(glob.glob(os.path.join(folder, '*.ttf')))
    if not files:
        raise ParameterError(f'{folder}: no font file (.ttf) of the font {params.output.font} (output.font_folder).')
    for path in files:
        font_manager.fontManager.addfont(path)
    font = params.output.font
    # every font of matplotlib's math in it, its calligraphic and monospace ones too (their defaults, 'cursive' and
    # 'monospace', are not installed everywhere: matplotlib warned "Failed to find font weight normal")
    return {'font.family': [font, FALLBACK_FONT], 'mathtext.fontset': 'custom', 'mathtext.rm': font, 'mathtext.it': font,
            'mathtext.sf': font, 'mathtext.cal': font, 'mathtext.tt': font, 'mathtext.bf': f'{font}:bold'}


FONT_STYLE = font_style(current())       # the settings of src/params_schema.py, when this file is loaded
matplotlib.rcParams.update(FONT_STYLE)

# ------------------------------------------------------------------------------------------------------
# What the overview says about the project
# ------------------------------------------------------------------------------------------------------

# The stages of the project, in the order they are run, as the overview page shows them: its file, the title of its
# box and the words in it ({draws}: the setting composition.draws). overview_1 draws its stage boxes from this list
# (Matthias, 2026-11-05, "Yes, all ten", open item 2: until then a list of its own, 03 among the outputs as "later").
# A test (tests/test_schemas.py) compares this list with the numbered files at the top of the project, so that a
# stage cannot be added without the overview saying what it does.
STAGES = [
    ('00_parameters.py', '00 Settings', '00_parameters.py: every setting, checked'),
    ('01_schemas.py', '01 Checks', '01_schemas.py: every input checked, these pages'),
    ('02_composition.py', '02 Monte Carlo', '02_composition.py: {draws} model runs, each robot by its parts'),
    ('03_comparison.py', '03 Comparison', '03_comparison.py: the six robot types side by side'),
    # Since 2026-11-06 (Matthias: "Use the numbers in the article", "Yes, build it", "Yes, replace joints";
    # EVIDENCE.md E42, E43): the robots of ai-2040.com Plan A, their joint sets and battery packs, and the elements in
    # them, each robot one of 02's draws of its type.
    ('04_stock_and_flow.py', '04 Stock and flow', '04_stock_and_flow.py: all robots in use, ai-2040.com'),
    # Since 2026-11-08 (Matthias: "write 05 combination of results of 04 and 07 with the distributions", "Yes, build
    # it"; EVIDENCE.md E52): the AI data centres of RAWCLICDataCenters' 08 and the humanoid robots of 04 together.
    ('05_combined_stock_and_flow.py', '05 Together', '05_combined_stock_and_flow.py: with the AI data centres'),
]

# What check_workbook tests, in plain words, for faults.png and documentation/claude/VERIFICATION.md.
CHECKS_DONE = [
    'Every part has a number above zero and a minimum, mode and maximum for the mass of one unit and of '
    'all units.',
    'Every minimum is at most its mode, and every mode at most its maximum.',
    'For every part, the mass of all units is the number times the mass of one unit (minimum, mode and '
    'maximum).',
    "Every row's evidence is Direct, Derived or Estimate, and its colour is the one the workbook's colour "
    'key gives that evidence.',
    "For every category, the sum row equals the sum of the parts' masses and of their numbers.",
    "For every category, the difference row equals the sum's mode minus the stated mass of the anchor "
    'robot, in kg and as a share.',
    "The last row equals the sum of the categories' sum rows.",
    'The number of parts equals the number stated at the top of the sheet.',
    'The same categories, with the same numbers and names, are in all three sheets, and every category has its '
    'parts, its materials and their closing rows.',
    "Materials: every minimum is at most its mode and every mode at most its maximum; the sum row equals the sum "
    "of the materials; every share equals the material's mode over the sum's mode.",
    "Materials: the unallocated row equals the parts' sum minus the materials' sum at the mode, and the stated "
    "mass minus the materials' sum.",
    'Shared lists: every part of the workbook is placed exactly once, under its own name and robot type, in a '
    'part group and a body region of the sheet Lists; a split adds up to the units of the part; the number of '
    'motors is a whole number from 0 to the units.',
    'Shared lists: every material name of the workbook is placed exactly once, in a material of the sheet Lists.',
    "Shared lists: every material name marked 'Split' has its pieces in the sheet Splits: exactly one remainder, "
    'the shares of the others in order between 0 and 1 and their largest adding up to at most 1, each piece '
    "labelled E and in a material of the sheet Lists.",
    'Element recipes: every compound can be read and its mass shares add up to 1; every item of a recipe sits within '
    'an item of the same recipe and is a compound, another recipe or a group; no name is both a compound and a recipe, '
    'and no recipe contains itself; the items of a group are shares with exactly one remainder, in order and leaving '
    'it above zero, or alternatives whose probabilities add up to 1; every cell has its recipe, its mass and its '
    'energy.',
    "Battery cells: every robot type's battery row is kept or built from cells, not both; a kept row names the "
    "recipe its cells follow; each build's cell is in the sheet Cells, its cells in series within one cell's voltage "
    "of the pack's, its cells in parallel within 12 % of the pack's capacity, its cells at most 85 % of the packs' "
    'mass; the rest of the row has exactly one remainder, shares in order, materials of the sheet Lists, and never '
    'falls below zero where it goes to a material.',
    'Material recipes: every piece of a shared material that has recipes (so far aluminium, magnesium, plastics and '
    'fibre composites, the rest of a battery row included) has exactly one row in the sheet Rows, naming a recipe of '
    'the sheet Recipe, and every row names a piece that exists.',
    "Robot type 1 part by part (its 31 robots, the K1 in two versions): every robot named in the sheet Robots and "
    'with rows of its own on every sheet that is per robot; every min, mode and max in order, and every estimate '
    "at least half to 1.5 times its mode, cut only at 100 % for a share and at 1 for a large joint's factor; every "
    "label W, S or E; every "
    'group of shares with exactly one remainder that never falls below zero; every material and body region on the '
    'shared lists; every part or component of one material, of shares, or computed; for each robot its joints adding '
    'up to its joint modules, each number once, its module masses all three or none and in order, exactly one part '
    "taking its remainder, and its own constants there; every joint in a heat group of the sheet MagnetGrades, each "
    'group a distribution over known grade classes, each class once, its probabilities adding up to 1, and used by a '
    'joint; every sensor element of a listed sensor; every shared constant there; the layout of one robot only and '
    'the old grade columns refused. A robot whose joint modules are a share of its mass: every joint its share, above '
    '0 and at most 1, no module mass beside it, the shares adding up to 1, the shared share there. Every robot its '
    'battery voltage and capacity both, or neither and the shared energy per kg of robot; a pack with no mass and a '
    "housing, the shared pack energy per kg; a part that is a share of the robot's mass, the shared shell share. A "
    "material written 'A or B': each on the shared lists.",
    "Robot type 1's grades: every part or component of steel or titanium has a grade, a copper part may, no other has "
    "one; every grade ('A or B': each) is a recipe of the element recipes or a steel of RAWCLICVehicleTractionMotor's "
    'element workbook, read where it lies, with every minimum at most its maximum and a remainder.',
    "Robot type 1 part by part, against the sibling projects' files it reads where they lie: every car board category "
    "with its gold, silver, palladium, tin, nickel, aluminium, zinc, iron and lead (RAWCLICVehicleElectronics' car "
    "boards), every car sensor type (its car sensors), a tantalum row (RAWCLICDataCenters' element composition), every "
    "magnet grade class a heat group can be given (RAWCLICVehicleTractionMotor's element workbook), its sheets of "
    'steels.',
    'The register of every known humanoid robot: every number once; a robot with types has one or two different '
    'robot types of the six, a robot without has an entry saying why (not assigned, or the same robot as an entry '
    'with types); every form known; every mass min, mode and max or none, in order; no robot of type 1 below its '
    'lowest mass (15 kg); every robot it names taken apart (each version) in the parts file and of type 1.',
    "The register's sheets Type 1 and Type 2: every robot of the type of the sheet Robots, leading or second type, "
    'listed once and nothing else, every cell as in the sheet Robots; its "In the run" what 02 does with it: its own '
    'parts for a robot with rows in the parts file, not drawn for a robot without a mass, or drawn from the workbook '
    'while none of its type is taken apart; a robot with a mass and no rows of its own is a fault where any robot of '
    'its type has rows.',
]

# What the checks cannot tell, said on faults.png so that "No fault found" is not read as more than it is.
NOT_CHECKED = ('The checks test whether the workbook agrees with itself, whether every part and material is '
               'placed on the shared lists, and whether the battery cells and the element recipes hold together. '
               'They do not test whether the numbers are right, which needs the sources, report by report (the '
               'research report), nor whether a placement is right, which is Matthias\'s check of '
               'the shared-lists pages.')

# ------------------------------------------------------------------------------------------------------
# How the workbook is laid out
# ------------------------------------------------------------------------------------------------------

# The headings of the sheet 'Components & Materials' that the parse needs, by the start of their text (the
# workbook writes the unit after some of them, as in 'Per-Unit Min (kg)'). Each must start exactly one
# heading of the header row.
PART_COLUMNS = {
    'category': 'Category', 'anchor': 'BOM Anchor Robot', 'subsystem': 'Subsystem',
    'component': 'Component', 'location': 'Location', 'quantity': 'Qty',
    'unit_min': 'Per-Unit Min', 'unit_mode': 'Per-Unit Mode', 'unit_max': 'Per-Unit Max',
    'total_min': 'Total Min', 'total_mode': 'Total Mode', 'total_max': 'Total Max',
    'material': 'Primary Material', 'evidence': 'Evidence', 'sources': 'Source',
}

# The headings of the sheet 'Taxonomy' that the parse needs, by the start of their text.
TAXONOMY_COLUMNS = {
    'category': 'Category', 'definition': 'Dominant Requirement', 'height_and_mass': 'Working Boundary',
    'joints_and_payload': 'Articulation', 'anchor': 'BOM Anchor Robot',
}

# The labels in the column 'Subsystem' of the three rows that close each category's parts list, and the
# start of the label of the last row of the sheet, the sum over all categories.
SUM_ROW, STATED_MASS_ROW, DIFFERENCE_ROW = 'CATEGORY SUBTOTAL', 'REPORTED ANCHOR MASS', 'RECONCILIATION CHECK'
ALL_CATEGORIES_ROW = 'GRAND TOTAL'

# The headings of the sheet 'Material Composition per Cat' that the parse needs, by the start of their text, and
# the labels in its column 'Material Family' of the two rows that close each category's materials.
MATERIAL_COLUMNS = {
    'category': 'Category', 'family': 'Material Family', 'grade': 'Proposed Grade', 'min': 'Min',
    'mode': 'Mode', 'max': 'Max', 'share': 'Share', 'evidence': 'Evidence', 'sources': 'Source',
}
MATERIAL_SUM_ROW, UNALLOCATED_ROW = 'CATEGORY MATERIAL SUBTOTAL', 'UNALLOCATED MATERIAL RESIDUAL'

# The shared lists (data/researched/shared_lists.xlsx): its sheets and the headings of each, exactly as written.
# 'Lists' names the shared part groups, body regions and materials; 'Parts' places every part of the workbook;
# 'Materials' places every material name.
LISTS_SHEET, PARTS_SHEET, MATERIALS_SHEET = 'Lists', 'Parts', 'Materials'
LIST_HEADINGS = ['List', 'Name', 'What it holds']
PART_HEADINGS = ['Robot type', 'Row', 'Part', 'Part group', 'Body region', 'Split by units', 'Motors', 'Why']
MATERIAL_HEADINGS = ['Material name in the workbook', 'Shared material', 'Why']
PART_GROUP, BODY_REGION, MATERIAL = 'Part group', 'Body region', 'Material'
NOT_ALLOCATED = 'Not allocated'   # the shared material that holds the kilograms the materials leave out
OTHER = 'Other'   # the shared material of a workbook name that holds several materials in one (E19: was 'Mixed')
# A material name the workbook gives for several materials together can be split by an estimate (point 9 of
# SHARED_LISTS.md): its row in 'Materials' says 'Split', and the sheet 'Splits' gives one row per piece, each a share
# of the name's kilograms (minimum, mode, maximum), one of them the remainder.
SPLITS_SHEET, SPLIT = 'Splits', 'Split'
SPLIT_HEADINGS = ['Robot type', 'Material name in the workbook', 'Shared material', 'Share min', 'Share mode',
                  'Share max', 'Remainder', 'Label', 'Basis', 'Decided']

# The battery as cells only (documentation/claude/EVIDENCE.md, E1.7d to E1.7k; decided by Matthias on 2026-10-26). The
# sheet 'Battery cells' of the shared lists says, for the battery row of each robot type, either that the workbook's
# row is kept ('Kept', naming the recipe its cells follow), or how its packs are built from cells ('Build': one row
# per way to build them, all equally likely) and where the rest of the row goes ('Rest': shares of shared materials,
# one of them the remainder; 'Not allocated' may take a rest below zero, when the cells weigh more than the row).
BATTERY_SHEET, KEPT, BUILD, REST = 'Battery cells', 'Kept', 'Build', 'Rest'
BATTERY_HEADINGS = ['Robot type', 'Battery row in the workbook', 'Kind', 'Cell or material', 'Cells in series',
                    'Cells in parallel', 'Packs', 'Pack voltage (V)', 'Pack capacity (Ah)', 'Pack energy (kWh)',
                    'Pack mass (kg)', 'Share min', 'Share mode', 'Share max', 'Remainder', 'Label', 'Basis', 'Decided']
BATTERY = 'Battery cells'   # the shared material of the workbook's battery rows (E19: was 'Battery materials')
# A build's whole cells in parallel must reach the pack's stated capacity within this share (E1.7j: an estimate, E).
CAPACITY_TOLERANCE = 0.12
# A build's cells may weigh at most this share of the packs' mass, so that the BMS, wiring and enclosure still fit
# (E1.7k: the largest share of cells van de Ven et al. 2024 weighed in battery modules, laptops 85 %; an estimate, E).
CELL_SHARE_OF_PACK = 0.85

# The element recipes (data/researched/element_recipes.xlsx; EVIDENCE.md E1.7i, E1.8c, E1.9c, E1.1c to E1.1f and
# E1.2c to E1.2e, agreed by Matthias on 2026-10-26 and 2026-10-27). 'Cells' holds the datasheet of every cell a build
# uses; 'Compounds' the composition of every compound, as a formula ('LiFePO4') or as mass shares ('C 0.905; H
# 0.095'); 'Recipe' the parts of each recipe as a tree: each item
# sits within another ('' for the recipe itself) and is a compound, another recipe (named in the column 'Compound') or a
# group of items. The items of a group are either shares (minimum, mode, maximum of the group's mass, exactly one of
# them the remainder) or alternatives (each with its probability, adding up to 1), of which one is drawn. 'Rows' says
# which recipe each row of the workbook follows, for every shared material that has recipes (the battery's cells
# follow the sheet Battery cells instead). 'As metal' (EVIDENCE.md E17; Matthias, 2026-11-02, "Yes, agree E17"): Yes on
# an item that is a part of its element's own metal (a copper part, a foil, a nickel strip), whose element 02 counts as
# metal; every other item's elements are bound in alloys and compounds.
CELLS_SHEET, COMPOUNDS_SHEET, RECIPE_SHEET, ROWS_SHEET = 'Cells', 'Compounds', 'Recipe', 'Rows'
CELL_HEADINGS = ['Cell', 'Chemistry', 'Format', 'Voltage (V)', 'Capacity (Ah)', 'Mass (g)', 'Energy (Wh)', 'Recipe',
                 'Source', 'Kind']
COMPOUND_HEADINGS = ['Compound', 'Composition', 'Basis']
RECIPE_HEADINGS = ['Recipe', 'Within', 'Item', 'Share min', 'Share mode', 'Share max', 'Remainder',
                   'Probability', 'Compound', 'Follows the energy', 'Label', 'Basis', 'As metal']
ROW_HEADINGS = ['Robot type', 'Material name in the workbook', 'Shared material', 'Recipe', 'Basis']
RECIPE_LABELS = {'S': 'from a source read', 'E': 'an estimate'}
# The standard atomic weight of every element the recipes name, g/mol: IUPAC, Commission on Isotopic Abundances and
# Atomic Weights, "Abridged Standard Atomic Weights 2024", https://www.ciaaw.org/abridged-atomic-weights.htm.
ATOMIC_MASS = {
    'H': 1.0080, 'Li': 6.94, 'B': 10.81, 'C': 12.011, 'N': 14.007, 'O': 15.999, 'F': 18.998,
    'Na': 22.990, 'Mg': 24.305, 'Al': 26.982, 'Si': 28.085, 'P': 30.974, 'S': 32.06, 'Ca': 40.078,
    'Ti': 47.867, 'V': 50.942, 'Cr': 51.996, 'Mn': 54.938, 'Fe': 55.845, 'Co': 58.933, 'Ni': 58.693,
    'Cu': 63.546, 'Zn': 65.38, 'Ga': 69.723, 'Ge': 72.630, 'Br': 79.904, 'Sr': 87.62, 'Nb': 92.906,
    'Mo': 95.95, 'Ru': 101.07, 'Pd': 106.42, 'Ag': 107.87, 'In': 114.82, 'Sn': 118.71, 'Sb': 121.76,
    'Ba': 137.33, 'Pr': 140.91, 'Nd': 144.24, 'Tb': 158.93, 'Dy': 162.50, 'Ta': 180.95, 'Re': 186.21,
    'Pt': 195.08, 'Au': 196.97, 'Pb': 207.2,
}

# How the workbook marks the evidence of each row: the label in the column 'Evidence' and the fill colour
# of the row (its colour key, row 4 of 'Components & Materials': no fill, light yellow, light orange). The
# pages use the same colours, so a row looks the same in the workbook and on the page.
EVIDENCE_FILL = {'Direct': None, 'Derived': 'FFFFF2CC', 'Estimate': 'FFFCE4D6'}
EVIDENCE_COLOUR = {'Direct': '#FFFFFF', 'Derived': '#FFF2CC', 'Estimate': '#FCE4D6'}
EVIDENCE_MEANING = {
    'Direct': 'reported in a manufacturer or sensor datasheet',
    'Derived': 'calculated from other numbers (number × mass of one, a sum, or a derived input)',
    'Estimate': 'engineering reconstruction, teardown or scenario model',
}

# ------------------------------------------------------------------------------------------------------
# What is read from the workbook
# ------------------------------------------------------------------------------------------------------


class WorkbookError(Exception):
    """Raised when the workbook cannot be read at all: a sheet or a heading the parse needs is missing."""


@dataclass
class Fault:
    """One place where the workbook does not agree with itself, or a part or material is not placed right."""

    sheet: str        # the sheet of the workbook, or of the shared lists
    row: int          # the row in that sheet, as Excel numbers it; 0 when the fault is about the sheet as a whole
    text: str         # what is wrong, in plain words
    part_row: int = 0  # for a placement of the shared lists: the row of its part in 'Components & Materials'


@dataclass
class Category:
    """One category of humanoid robot, as the sheet 'Taxonomy' defines it."""

    number: int               # 1 to 6, the number the workbook gives the category
    name: str                 # the name without its number, e.g. 'Compact Research & Developer'
    definition: str           # what the category is for
    height_and_mass: str      # its working boundary, as the workbook writes it
    joints_and_payload: str   # its degrees of freedom and payload, as the workbook writes them
    anchor: str               # its anchor robot, as the workbook writes it
    row: int                  # its row in 'Taxonomy'


@dataclass
class Part:
    """One row of a parts list (sheet 'Components & Materials')."""

    row: int
    subsystem: str                      # the group of parts, e.g. 'Actuation & Power'
    component: str                      # the part, e.g. 'Knee actuator module (120 Nm class)'
    location: str                       # where in the robot, e.g. 'Knees (L/R pitch)'
    quantity: float | None              # how many of the part one robot has
    unit_kg: tuple                      # minimum, mode, maximum mass of one unit, kg (None where empty)
    total_kg: tuple                     # minimum, mode, maximum mass of all units, kg
    material: str                       # the main material, as the workbook writes it
    evidence: str                       # Direct, Derived or Estimate
    fill: str | None                    # the fill colour of the row in the workbook, None for no fill
    sources: str                        # the workbook's source references, e.g. '[S01, S12, S15]'


@dataclass
class PartsList:
    """The parts list of one category, with the three rows that close it."""

    number: int                         # the category's number
    name: str                           # the category's name as this sheet writes it, without the number
    anchor: str                         # the anchor robot as this sheet writes it
    first_row: int                      # the first row of the category in the sheet
    parts: list = field(default_factory=list)
    sum_row: int = 0                    # 0 until the row is found
    sum_quantity: float | None = None
    sum_kg: tuple = (None, None, None)
    stated_row: int = 0
    stated_mass_kg: float | None = None
    stated_evidence: str = ''
    stated_fill: str | None = None
    difference_row: int = 0
    difference_kg: float | None = None      # the workbook's difference, sum's mode minus stated mass
    difference_share: float | None = None   # the same as a share of the stated mass
    rows_with_evidence: list = field(default_factory=list)   # (row, evidence, fill) of the closing rows


@dataclass
class Material:
    """One row of a category's materials (sheet 'Material Composition per Cat')."""

    row: int
    family: str            # the workbook's name of the material, e.g. 'Aluminum alloys'
    grade: str             # the grade the workbook gives, e.g. 'Al 6061-T6 / 7075-T6'
    kg: tuple              # minimum, mode, maximum, kg (None where empty)
    share: float | None    # the workbook's share of the category's materials at the mode, 0 to 1
    evidence: str
    fill: str | None


@dataclass
class MaterialsList:
    """The materials of one category, with the two rows that close them."""

    number: int
    name: str
    first_row: int
    materials: list = field(default_factory=list)
    sum_row: int = 0
    sum_kg: tuple = (None, None, None)
    unallocated_row: int = 0
    unallocated_parts_kg: float | None = None    # the parts' sum at the mode minus the materials' sum at the mode
    unallocated_stated_kg: float | None = None   # the stated mass minus the materials' sum at the mode
    rows_with_evidence: list = field(default_factory=list)


@dataclass
class Workbook:
    """Everything 01 reads from the workbook."""

    categories: list            # Category, in the order of 'Taxonomy'
    parts_lists: dict           # category number -> PartsList
    all_row: int                # the row of the sum over all categories, 0 if the sheet has none
    all_quantity: float | None
    all_kg: tuple
    stated_part_count: int | None   # the number of parts the top of the sheet states ('COVERAGE: 68 ...')
    faults: list                # Fault, found while reading
    materials_lists: dict = field(default_factory=dict)   # category number -> MaterialsList


@dataclass
class Placement:
    """Where one part of the workbook goes in the shared lists (sheet 'Parts' of shared_lists.xlsx)."""

    row: int               # the row in the sheet 'Parts'
    robot: int             # the robot type the shared lists give the part
    part_row: int          # the row of the part in 'Components & Materials'
    part: str              # the name of the part, as the shared lists write it
    group: str             # its part group
    region: str            # its body region, '' when it is split
    split: dict            # body region -> units, for a part split by the units its location names
    motors: float | None   # how many electric motors the part holds
    why: str               # why it sits there, with the point of SHARED_LISTS.md that decided it


@dataclass
class SplitPiece:
    """One piece of a material name split by an estimate (sheet 'Splits' of shared_lists.xlsx)."""

    row: int               # the row in the sheet 'Splits'
    robot: int             # the robot type the row gives
    shared: str            # the shared material of the piece
    share: tuple           # its share of the name's kilograms: minimum, mode, maximum (None for the remainder)
    remainder: bool        # True for the piece that takes 1 minus the shares of the others
    label: str             # 'E': an estimate
    basis: str             # how the shares were found


@dataclass
class BatteryRow:
    """One row of the sheet 'Battery cells' of shared_lists.xlsx: a robot type's battery row kept, one way to build
    its packs from cells, or one place the rest of the row goes."""

    row: int                 # the row in the sheet 'Battery cells'
    robot: int               # the robot type
    family: str              # the battery row's material name in the workbook, e.g. 'Battery constituents'
    kind: str                # 'Kept', 'Build' or 'Rest'
    name: str                # a build's cell (sheet Cells of element_recipes.xlsx), the recipe a kept row's cells
                             # follow (sheet Recipe), or the shared material of a rest
    series: float | None     # a build: cells in series in one pack
    parallel: float | None   # a build: cells in parallel in one pack
    packs: float | None      # a build: how many packs the robot carries
    volts: float | None      # a build: the pack's voltage, as the sources state it
    amp_hours: float | None  # a build: the pack's capacity, as the sources state it
    kwh: float | None        # a build without voltage and capacity: the energy of all packs, kWh
    pack_kg: float | None    # a build: the mass of all packs, kg, where the parts list gives it
    share: tuple             # a rest: its share of the rest, minimum, mode, maximum (None for the remainder)
    remainder: bool          # a rest: True for the piece that takes 1 minus the shares of the others
    label: str               # 'E': an estimate
    basis: str               # how it was found


@dataclass
class SharedLists:
    """Everything 01 reads from shared_lists.xlsx."""

    names: dict            # 'Part group', 'Body region', 'Material' -> the names of that list, in order
    parts: dict            # row of the part in 'Components & Materials' -> Placement
    materials: dict        # material name of the workbook -> (shared material, why, row in the sheet 'Materials')
    faults: list           # Fault, found while reading
    splits: dict = field(default_factory=dict)   # material name of the workbook -> [SplitPiece], from 'Splits'
    battery: list | None = None                  # BatteryRow, from 'Battery cells'; None when the sheet is not there


@dataclass
class Cell:
    """One cell's datasheet (sheet 'Cells' of element_recipes.xlsx)."""

    row: int
    name: str
    chemistry: str
    volts: float | None       # nominal voltage
    amp_hours: float | None   # capacity, as the datasheet states it
    grams: float | None       # mass of one cell
    energy_wh: float | None   # energy of one cell: voltage × capacity, or as given where those are not
    recipe: str               # the cell recipe of the sheet 'Recipe' that its elements follow


@dataclass
class RecipeItem:
    """One item of a cell recipe (sheet 'Recipe' of element_recipes.xlsx)."""

    row: int
    recipe: str               # the recipe, e.g. 'NMC cylindrical' or 'PA66-GF'
    within: str               # the item it is part of; '' for the cell itself
    item: str                 # its name, unique within the recipe
    share: tuple              # its share of what it is within: minimum, mode, maximum (None for a remainder)
    remainder: bool           # True for the item that takes 1 minus the shares of the others
    probability: float | None # for an alternative: how likely it is drawn
    compound: str             # the compound, or the other recipe, it is made of; '' for a group of items
    follows_energy: bool      # its share rises and falls with the cell's energy per kg (E1.7i)
    label: str                # 'S' from a source read, 'E' an estimate
    basis: str
    as_metal: bool = False    # its element a part of its own metal, not bound in an alloy or compound (E17)


@dataclass
class MaterialRow:
    """Which recipe one row of the workbook follows (sheet 'Rows' of element_recipes.xlsx)."""

    row: int                  # the row in the sheet 'Rows'
    robot: int                # the robot type
    family: str               # the material name in the workbook, e.g. 'Engineering polymers'
    shared: str               # its shared material, e.g. 'Plastics'
    recipe: str               # the recipe of the sheet 'Recipe' it follows
    basis: str


@dataclass
class ElementRecipes:
    """Everything 01 reads from element_recipes.xlsx."""

    cells: dict               # cell name -> Cell
    compounds: dict           # compound name -> (composition as written, row in the sheet 'Compounds')
    items: list               # RecipeItem, in the order of the sheet
    faults: list              # Fault, found while reading
    rows: list | None = None  # MaterialRow, from 'Rows'; None when the sheet is not there


def number(value) -> float | None:
    """A cell as a number, or None for an empty cell, a dash ('—' stands for 'not applicable') or text."""
    if value is None or isinstance(value, bool):
        return None
    if isinstance(value, (int, float)):
        return float(value)
    try:
        return float(str(value).strip())
    except ValueError:
        return None


def text(value) -> str:
    """A cell as text, without the spaces at its ends; '' for an empty cell."""
    return '' if value is None else str(value).strip()


def numbered(value) -> tuple[int, str] | None:
    """'3. Industrial Logistics & Warehousing' -> (3, 'Industrial Logistics & Warehousing'); else None."""
    match = re.match(r'^(\d+)\.\s*(.+)$', text(value), re.S)
    return (int(match.group(1)), match.group(2).strip()) if match else None


def fill_of(cell) -> str | None:
    """The fill colour of a cell as ARGB text ('FFFFF2CC'), None for no fill or a white fill."""
    if cell.fill is None or cell.fill.fill_type != 'solid':
        return None
    colour = cell.fill.fgColor.rgb
    return None if not isinstance(colour, str) or colour.upper() in ('FFFFFFFF', '00000000') else colour.upper()


def find_header(sheet, first: str, needed: dict) -> tuple[int, dict]:
    """The row of a table's header (its first cell is `first`) and the column of each needed heading."""
    for row in sheet.iter_rows():
        if text(row[0].value) != first:
            continue
        columns = {}
        for key, start in needed.items():
            matches = [cell.column for cell in row if text(cell.value).startswith(start)]
            if len(matches) != 1:
                raise WorkbookError(f"sheet '{sheet.title}', row {row[0].row}: {len(matches)} headings "
                                    f"start with '{start}', where the schema needs exactly one.")
            columns[key] = matches[0]
        return row[0].row, columns
    raise WorkbookError(f"sheet '{sheet.title}': no header row whose first cell is '{first}'.")


def read_taxonomy(sheet) -> list[Category]:
    """The categories of the sheet 'Taxonomy': one per row after the header, until the first empty row."""
    header, columns = find_header(sheet, 'Category', TAXONOMY_COLUMNS)
    categories = []
    for row in sheet.iter_rows(min_row=header + 1):
        cell = {key: row[column - 1].value for key, column in columns.items()}
        named = numbered(cell['category'])
        if named is None:
            break  # the first table ends here; the sheet's second table (emphasis by category) is not read
        categories.append(Category(number=named[0], name=named[1], definition=text(cell['definition']),
                                   height_and_mass=text(cell['height_and_mass']),
                                   joints_and_payload=text(cell['joints_and_payload']),
                                   anchor=text(cell['anchor']), row=row[0].row))
    return categories


def read_parts(sheet) -> tuple:
    """The parts lists of the sheet 'Components & Materials', the sum over all categories, the stated
    number of parts and the faults met while reading."""
    header, columns = find_header(sheet, 'Category', PART_COLUMNS)
    faults, lists = [], {}
    all_row, all_quantity, all_kg = 0, None, (None, None, None)

    # The top of the sheet states how many parts it lists: 'COVERAGE: 68 leaf component assemblies ...'.
    stated_part_count = None
    for row in sheet.iter_rows(max_row=header - 1):
        found = re.search(r'COVERAGE:\s*(\d+)', text(row[0].value))
        if found:
            stated_part_count = int(found.group(1))

    for row in sheet.iter_rows(min_row=header + 1):
        cell = {key: row[column - 1].value for key, column in columns.items()}
        if all(value is None for value in cell.values()):
            continue
        r = row[0].row
        label = text(cell['subsystem'])
        unit = (number(cell['unit_min']), number(cell['unit_mode']), number(cell['unit_max']))
        total = (number(cell['total_min']), number(cell['total_mode']), number(cell['total_max']))
        evidence = text(cell['evidence'])
        fill = fill_of(row[columns['component'] - 1])

        if label.upper().startswith(ALL_CATEGORIES_ROW):
            all_row, all_quantity, all_kg = r, number(cell['quantity']), total
            continue

        named = numbered(cell['category'])
        if named is None:
            faults.append(Fault(sheet.title, r, f"the category '{text(cell['category'])}' has no number "
                                                '("1." to "6.") in front of its name.'))
            continue
        parts_list = lists.setdefault(named[0], PartsList(number=named[0], name=named[1],
                                                          anchor=text(cell['anchor']), first_row=r))

        if label == SUM_ROW:
            parts_list.sum_row, parts_list.sum_quantity, parts_list.sum_kg = r, number(cell['quantity']), total
        elif label == STATED_MASS_ROW:
            parts_list.stated_row, parts_list.stated_mass_kg = r, total[1]
            parts_list.stated_evidence, parts_list.stated_fill = evidence, fill
        elif label == DIFFERENCE_ROW:
            # The difference row writes the difference in kg in the column 'Total Mode' and the share of
            # the stated mass in the column 'Total Max' (the workbook's note on the row says so).
            parts_list.difference_row, parts_list.difference_kg, parts_list.difference_share = r, total[1], total[2]
        else:
            parts_list.parts.append(Part(row=r, subsystem=label, component=text(cell['component']),
                                         location=text(cell['location']), quantity=number(cell['quantity']),
                                         unit_kg=unit, total_kg=total, material=text(cell['material']),
                                         evidence=evidence, fill=fill, sources=text(cell['sources'])))
            continue
        parts_list.rows_with_evidence.append((r, evidence, fill))
    return lists, all_row, all_quantity, all_kg, stated_part_count, faults


def read_materials(sheet) -> tuple[dict, list]:
    """The materials of each category (sheet 'Material Composition per Cat') and the faults met reading them."""
    header, columns = find_header(sheet, 'Category', MATERIAL_COLUMNS)
    lists, faults = {}, []
    for row in sheet.iter_rows(min_row=header + 1):
        cell = {key: row[column - 1].value for key, column in columns.items()}
        if all(value is None for value in cell.values()):
            continue
        r = row[0].row
        named = numbered(cell['category'])
        if named is None:
            faults.append(Fault(sheet.title, r, f"the category '{text(cell['category'])}' has no number "
                                                '("1." to "6.") in front of its name.'))
            continue
        materials = lists.setdefault(named[0], MaterialsList(number=named[0], name=named[1], first_row=r))
        family, evidence = text(cell['family']), text(cell['evidence'])
        kg_ = (number(cell['min']), number(cell['mode']), number(cell['max']))
        fill = fill_of(row[columns['family'] - 1])
        if family == MATERIAL_SUM_ROW:
            materials.sum_row, materials.sum_kg = r, kg_
        elif family == UNALLOCATED_ROW:
            # The unallocated row writes the gap to the parts list in the column 'Mode (kg)' and the gap to the
            # stated mass in the column 'Max (kg)' (the workbook's note on the row: "Col G = Gap vs BOM; Col H =
            # Gap vs Stated Mass").
            materials.unallocated_row = r
            materials.unallocated_parts_kg, materials.unallocated_stated_kg = kg_[1], kg_[2]
        else:
            materials.materials.append(Material(row=r, family=family, grade=text(cell['grade']), kg=kg_,
                                                share=number(cell['share']), evidence=evidence, fill=fill))
            continue
        materials.rows_with_evidence.append((r, evidence, fill))
    return lists, faults


def read_workbook(path: str, params: Params) -> Workbook:
    """Read the categories, the parts lists and the materials from the workbook; never writes to it."""
    if not os.path.exists(path):
        raise WorkbookError(f'{path}: the workbook is not there. 00_parameters.py says which input files '
                            'are on disk.')
    book = load_workbook(path, data_only=True)  # data_only: the values Excel computed, not the formulas
    for name in (params.data.taxonomy_sheet, params.data.components_sheet, params.data.materials_sheet):
        if name not in book.sheetnames:
            raise WorkbookError(f"{path}: no sheet '{name}'. Its sheets are: {', '.join(book.sheetnames)}.")
    categories = read_taxonomy(book[params.data.taxonomy_sheet])
    lists, all_row, all_quantity, all_kg, stated, faults = read_parts(book[params.data.components_sheet])
    materials, material_faults = read_materials(book[params.data.materials_sheet])
    return Workbook(categories, lists, all_row, all_quantity, all_kg, stated, faults + material_faults,
                    materials)


def read_shared_lists(path: str) -> SharedLists:
    """Read the shared lists (data/researched/shared_lists.xlsx); never writes to them."""
    if not os.path.exists(path):
        raise WorkbookError(f'{path}: the shared lists are not there.')
    book = load_workbook(path, data_only=True)
    sheets = {}
    for name, headings in ((LISTS_SHEET, LIST_HEADINGS), (PARTS_SHEET, PART_HEADINGS),
                           (MATERIALS_SHEET, MATERIAL_HEADINGS)):
        if name not in book.sheetnames:
            raise WorkbookError(f"{path}: no sheet '{name}'. Its sheets are: {', '.join(book.sheetnames)}.")
        found = [text(cell.value) for cell in book[name][1]][:len(headings)]
        if found != headings:
            raise WorkbookError(f"{path}, sheet '{name}': the first row must be {headings}, not {found}.")
        sheets[name] = [(row[0].row, [cell.value for cell in row]) for row in book[name].iter_rows(min_row=2)
                        if any(cell.value is not None for cell in row)]
    where = f'{os.path.basename(path)}: '
    faults, names = [], {PART_GROUP: [], BODY_REGION: [], MATERIAL: []}
    for r, (kind, name, _) in ((r, values[:3]) for r, values in sheets[LISTS_SHEET]):
        if text(kind) not in names:
            faults.append(Fault(where + LISTS_SHEET, r, f"'{text(kind)}' is not one of {', '.join(names)}."))
        else:
            names[text(kind)].append(text(name))

    parts = {}
    for r, values in sheets[PARTS_SHEET]:
        robot, part_row, part, group, region, split, motors, why = (values + [None] * 8)[:8]
        units = {}
        for item in filter(None, (piece.strip() for piece in text(split).split(';'))):
            found = re.match(r'^(.+?)\s+(\d+(?:\.\d+)?)$', item)
            if found:
                units[found.group(1).strip()] = float(found.group(2))
            else:
                faults.append(Fault(where + PARTS_SHEET, r, f"the split '{item}' is not a region and a number "
                                                            "of units, as in 'Legs 4'."))
        placement = Placement(row=r, robot=int(number(robot) or 0), part_row=int(number(part_row) or 0),
                              part=text(part), group=text(group), region=text(region), split=units,
                              motors=number(motors), why=text(why))
        if placement.part_row in parts:
            faults.append(Fault(where + PARTS_SHEET, r, f'the part of row {placement.part_row} is placed a second '
                                                        f'time (first in row {parts[placement.part_row].row}).',
                                placement.part_row))
            continue
        parts[placement.part_row] = placement

    materials = {}
    for r, values in sheets[MATERIALS_SHEET]:
        name, shared, why = (values + [None] * 3)[:3]
        if text(name) in materials:
            faults.append(Fault(where + MATERIALS_SHEET, r, f"the material name '{text(name)}' is placed a second "
                                                            f'time (first in row {materials[text(name)][2]}).'))
            continue
        materials[text(name)] = (text(shared), text(why), r)

    # The splits by estimate, when the sheet is there.
    splits = {}
    if SPLITS_SHEET in book.sheetnames:
        found = [text(cell.value) for cell in book[SPLITS_SHEET][1]][:len(SPLIT_HEADINGS)]
        if found != SPLIT_HEADINGS:
            raise WorkbookError(f"{path}, sheet '{SPLITS_SHEET}': the first row must be {SPLIT_HEADINGS}, not {found}.")
        for row in book[SPLITS_SHEET].iter_rows(min_row=2):
            values = [cell.value for cell in row]
            if all(value is None for value in values):
                continue
            robot, name, shared, low, mode, high, remainder, label, basis = (values + [None] * 9)[:9]
            splits.setdefault(text(name), []).append(SplitPiece(
                row=row[0].row, robot=int(number(robot) or 0), shared=text(shared),
                share=(number(low), number(mode), number(high)), remainder=text(remainder).lower() == 'yes',
                label=text(label), basis=text(basis)))

    # The battery as cells only, when the sheet is there.
    battery = None
    if BATTERY_SHEET in book.sheetnames:
        found = [text(cell.value) for cell in book[BATTERY_SHEET][1]][:len(BATTERY_HEADINGS)]
        if found != BATTERY_HEADINGS:
            raise WorkbookError(f"{path}, sheet '{BATTERY_SHEET}': the first row must be {BATTERY_HEADINGS}, not "
                                f'{found}.')
        battery = []
        for row in book[BATTERY_SHEET].iter_rows(min_row=2):
            values = [cell.value for cell in row]
            if all(value is None for value in values):
                continue
            (robot, family, kind, name, series, parallel, packs, volts, amp_hours, kwh, pack_kg, low, mode, high,
             remainder, label, basis) = (values + [None] * 17)[:17]
            battery.append(BatteryRow(
                row=row[0].row, robot=int(number(robot) or 0), family=text(family), kind=text(kind), name=text(name),
                series=number(series), parallel=number(parallel), packs=number(packs), volts=number(volts),
                amp_hours=number(amp_hours), kwh=number(kwh), pack_kg=number(pack_kg),
                share=(number(low), number(mode), number(high)), remainder=text(remainder).lower() == 'yes',
                label=text(label), basis=text(basis)))
    return SharedLists(names, parts, materials, faults, splits, battery)


def composition(value: str) -> dict:
    """The mass share of each element of a compound: from its formula, each element's atoms times its atomic mass
    over the whole ('LiFePO4', 'SiO0.64'), or from mass shares written out ('C 0.905; H 0.095'). Raises ValueError
    for text that is neither, or for an element without an atomic mass in ATOMIC_MASS."""
    written = text(value)
    if re.fullmatch(r'\s*[A-Z][a-z]?\s+\d*\.?\d+\s*(;\s*[A-Z][a-z]?\s+\d*\.?\d+\s*)*;?\s*', written):
        return {element: float(share) for element, share in re.findall(r'([A-Z][a-z]?)\s+(\d*\.?\d+)', written)}
    if not re.fullmatch(r'([A-Z][a-z]?(\d+(\.\d+)?)?)+', written):
        raise ValueError(f"'{written}' cannot be read as a formula ('LiFePO4') or as mass shares ('C 0.9; H 0.1').")
    atoms: dict = {}
    for element, count in re.findall(r'([A-Z][a-z]?)(\d+(?:\.\d+)?)?', written):
        if element not in ATOMIC_MASS:
            raise ValueError(f"'{written}': the element '{element}' has no atomic mass in ATOMIC_MASS.")
        atoms[element] = atoms.get(element, 0) + float(count or 1)
    whole = sum(n * ATOMIC_MASS[e] for e, n in atoms.items())
    return {e: n * ATOMIC_MASS[e] / whole for e, n in atoms.items()}


def read_element_recipes(path: str) -> ElementRecipes:
    """Read the cells, the compounds and the cell recipes (data/researched/element_recipes.xlsx); never writes to
    them."""
    if not os.path.exists(path):
        raise WorkbookError(f'{path}: the element recipes are not there.')
    book = load_workbook(path, data_only=True)
    sheets = {}
    for name, headings in ((CELLS_SHEET, CELL_HEADINGS), (COMPOUNDS_SHEET, COMPOUND_HEADINGS),
                           (RECIPE_SHEET, RECIPE_HEADINGS)):
        if name not in book.sheetnames:
            raise WorkbookError(f"{path}: no sheet '{name}'. Its sheets are: {', '.join(book.sheetnames)}.")
        found = [text(cell.value) for cell in book[name][1]][:len(headings)]
        if found != headings:
            raise WorkbookError(f"{path}, sheet '{name}': the first row must be {headings}, not {found}.")
        sheets[name] = [(row[0].row, [cell.value for cell in row] + [None] * len(headings))
                        for row in book[name].iter_rows(min_row=2) if any(cell.value is not None for cell in row)]
    where = f'{os.path.basename(path)}: '
    faults, cells, compounds, items = [], {}, {}, []
    for r, values in sheets[CELLS_SHEET]:
        name, chemistry, _, volts, amp_hours, grams, energy, recipe = values[:8]
        volts, amp_hours, energy = number(volts), number(amp_hours), number(energy)
        if text(name) in cells:
            faults.append(Fault(where + CELLS_SHEET, r, f"the cell '{text(name)}' is listed a second time."))
            continue
        cells[text(name)] = Cell(row=r, name=text(name), chemistry=text(chemistry), volts=volts, amp_hours=amp_hours,
                                 grams=number(grams), recipe=text(recipe),
                                 energy_wh=volts * amp_hours if volts and amp_hours else energy)
    for r, values in sheets[COMPOUNDS_SHEET]:
        name, written = text(values[0]), text(values[1])
        if name in compounds:
            faults.append(Fault(where + COMPOUNDS_SHEET, r, f"the compound '{name}' is listed a second time."))
            continue
        compounds[name] = (written, r)
    for r, values in sheets[RECIPE_SHEET]:
        (recipe, within, item, low, mode, high, remainder, probability, compound, follows, label, basis,
         metal) = values[:13]
        if text(metal).lower() not in ('', 'yes'):
            faults.append(Fault(where + RECIPE_SHEET, r, f"{text(recipe)}, {text(item)}: 'As metal' must be 'Yes' or "
                                                         f"empty, not '{text(metal)}'."))
        items.append(RecipeItem(row=r, recipe=text(recipe), within=text(within), item=text(item),
                                share=(number(low), number(mode), number(high)),
                                remainder=text(remainder).lower() == 'yes', probability=number(probability),
                                compound=text(compound), follows_energy=text(follows).lower() == 'yes',
                                label=text(label), basis=text(basis), as_metal=text(metal).lower() == 'yes'))

    # Which recipe each row of the workbook follows, when the sheet is there.
    rows = None
    if ROWS_SHEET in book.sheetnames:
        found = [text(cell.value) for cell in book[ROWS_SHEET][1]][:len(ROW_HEADINGS)]
        if found != ROW_HEADINGS:
            raise WorkbookError(f"{path}, sheet '{ROWS_SHEET}': the first row must be {ROW_HEADINGS}, not {found}.")
        rows = []
        for row in book[ROWS_SHEET].iter_rows(min_row=2):
            values = [cell.value for cell in row] + [None] * 5
            if all(value is None for value in values):
                continue
            robot, family, shared, recipe, basis = values[:5]
            rows.append(MaterialRow(row=row[0].row, robot=int(number(robot) or 0), family=text(family),
                                    shared=text(shared), recipe=text(recipe), basis=text(basis)))
    return ElementRecipes(cells, compounds, items, faults, rows)


# ------------------------------------------------------------------------------------------------------
# Whether the workbook agrees with itself
# ------------------------------------------------------------------------------------------------------

WHICH = ('minimum', 'mode', 'maximum')


def kg(value: float | None) -> str:
    """A mass for a page or a fault: at most three decimals, without trailing zeros (0.409, 2.5, 35)."""
    if value is None:
        return '—'
    shown = f'{value:.3f}'.rstrip('0').rstrip('.')
    return '0' if shown in ('-0', '') else shown


def check_workbook(book: Workbook, params: Params) -> list[Fault]:
    """Every place where the workbook does not agree with itself (the checks of CHECKS_DONE)."""
    tolerance = params.checks.tolerance_kg
    sheet = params.data.components_sheet
    faults = list(book.faults)

    def close(a, b, allowed=tolerance):
        return a is not None and b is not None and abs(a - b) <= allowed

    def evidence_faults(row, evidence, fill, on=sheet):
        if evidence not in EVIDENCE_FILL:
            return [Fault(on, row, f"the evidence '{evidence}' is not one of Direct, Derived, Estimate.")]
        if fill != EVIDENCE_FILL[evidence]:
            return [Fault(on, row, f'the row is coloured {fill or "without fill"}, but its evidence, '
                                   f'{evidence}, is coloured {EVIDENCE_FILL[evidence] or "without fill"} '
                                   "in the workbook's colour key.")]
        return []

    for parts_list in book.parts_lists.values():
        n = parts_list.number
        for part in parts_list.parts:
            here = lambda what: Fault(sheet, part.row, f'{part.component}: {what}')  # noqa: E731
            if part.quantity is None or part.quantity <= 0:
                faults.append(here('the number of units is missing or not above zero.'))
            for masses, of in ((part.unit_kg, 'one unit'), (part.total_kg, 'all units')):
                if None in masses:
                    missing = ', '.join(w for w, m in zip(WHICH, masses) if m is None)
                    faults.append(here(f'the {missing} of the mass of {of} is missing.'))
                    continue
                low, mode, high = masses
                if not low <= mode <= high:
                    faults.append(here(f'the mass of {of} is not in order: minimum {kg(low)}, mode '
                                       f'{kg(mode)}, maximum {kg(high)} kg.'))
            if part.quantity is not None and None not in part.unit_kg and None not in part.total_kg:
                for which, unit, total in zip(WHICH, part.unit_kg, part.total_kg):
                    if not close(total, part.quantity * unit):
                        faults.append(here(f'the {which} mass of all units, {kg(total)} kg, is not the number '
                                           f'{kg(part.quantity)} times the mass of one, {kg(unit)} kg '
                                           f'(= {kg(part.quantity * unit)} kg).'))
            faults += evidence_faults(part.row, part.evidence, part.fill)

        for row, evidence, fill in parts_list.rows_with_evidence:
            faults += evidence_faults(row, evidence, fill)

        # The three closing rows: present, and in agreement with the parts and with each other.
        for row, label in ((parts_list.sum_row, 'sum'), (parts_list.stated_row, 'stated mass'),
                           (parts_list.difference_row, 'difference')):
            if not row:
                faults.append(Fault(sheet, parts_list.first_row, f'category {n} has no {label} row.'))
        if parts_list.sum_row:
            for i, which in enumerate(WHICH):
                parts_sum = sum(p.total_kg[i] for p in parts_list.parts if p.total_kg[i] is not None)
                if not close(parts_list.sum_kg[i], parts_sum):
                    faults.append(Fault(sheet, parts_list.sum_row,
                                        f'category {n}: the {which} of the parts adds up to {kg(parts_sum)} kg, '
                                        f'but the sum row says {kg(parts_list.sum_kg[i])} kg.'))
            units = sum(p.quantity for p in parts_list.parts if p.quantity is not None)
            if not close(parts_list.sum_quantity, units, 0):
                faults.append(Fault(sheet, parts_list.sum_row,
                                    f'category {n}: the parts add up to {kg(units)} units, but the sum row '
                                    f'says {kg(parts_list.sum_quantity)}.'))
        if parts_list.sum_row and parts_list.stated_row and parts_list.difference_row:
            stated, mode = parts_list.stated_mass_kg, parts_list.sum_kg[1]
            if stated is None or mode is None:
                faults.append(Fault(sheet, parts_list.difference_row,
                                    f'category {n}: the stated mass or the mode of the sum is missing.'))
            else:
                if not close(parts_list.difference_kg, mode - stated):
                    faults.append(Fault(sheet, parts_list.difference_row,
                                        f'category {n}: the difference row says {kg(parts_list.difference_kg)} '
                                        f'kg, but the mode of the sum minus the stated mass is '
                                        f'{kg(mode)} - {kg(stated)} = {kg(mode - stated)} kg.'))
                # The share may differ by the tolerance in kg, taken as a share of the stated mass.
                if not close(parts_list.difference_share, (mode - stated) / stated, tolerance / stated):
                    shown = ('—' if parts_list.difference_share is None
                             else f'{parts_list.difference_share:.2%}')
                    faults.append(Fault(sheet, parts_list.difference_row,
                                        f'category {n}: the difference row says {shown} of the stated mass, '
                                        f'but the difference is {(mode - stated) / stated:.2%} of it.'))

    # The last row against the six sum rows.
    if not book.all_row:
        faults.append(Fault(sheet, 0, 'the sheet has no last row with the sum over all categories.'))
    else:
        lists = book.parts_lists.values()
        for i, which in enumerate(WHICH):
            total = sum(pl.sum_kg[i] for pl in lists if pl.sum_kg[i] is not None)
            if not close(book.all_kg[i], total):
                faults.append(Fault(sheet, book.all_row,
                                    f'the {which} of the sum rows adds up to {kg(total)} kg, but the last row '
                                    f'says {kg(book.all_kg[i])} kg.'))
        units = sum(pl.sum_quantity for pl in lists if pl.sum_quantity is not None)
        if not close(book.all_quantity, units, 0):
            faults.append(Fault(sheet, book.all_row, f'the sum rows add up to {kg(units)} units, but the last '
                                                     f'row says {kg(book.all_quantity)}.'))

    # The number of parts against what the top of the sheet states.
    count = sum(len(pl.parts) for pl in book.parts_lists.values())
    if book.stated_part_count is not None and count != book.stated_part_count:
        faults.append(Fault(sheet, 0, f'the top of the sheet states {book.stated_part_count} parts, but the '
                                      f'sheet lists {count}.'))

    # The categories of the two sheets against each other.
    taxonomy = {c.number: c for c in book.categories}
    for number_, category in taxonomy.items():
        parts_list = book.parts_lists.get(number_)
        if parts_list is None:
            faults.append(Fault(params.data.taxonomy_sheet, category.row,
                                f'category {number_} is in this sheet but has no parts list in '
                                f"'{sheet}'."))
        elif parts_list.name != category.name:
            faults.append(Fault(sheet, parts_list.first_row,
                                f"category {number_} is called '{category.name}' in "
                                f"'{params.data.taxonomy_sheet}' but '{parts_list.name}' here."))
    for number_, parts_list in book.parts_lists.items():
        if number_ not in taxonomy:
            faults.append(Fault(sheet, parts_list.first_row, f"category {number_} has a parts list but is not "
                                                             f"in '{params.data.taxonomy_sheet}'."))

    # The materials of each category: in order, summed, shared out and closed as the workbook states.
    on = params.data.materials_sheet
    for materials in book.materials_lists.values():
        n = materials.number
        for m in materials.materials:
            if None in m.kg:
                faults.append(Fault(on, m.row, f'{m.family}: the minimum, mode or maximum is missing.'))
            elif not m.kg[0] <= m.kg[1] <= m.kg[2]:
                faults.append(Fault(on, m.row, f'{m.family}: not in order: minimum {kg(m.kg[0])}, mode '
                                               f'{kg(m.kg[1])}, maximum {kg(m.kg[2])} kg.'))
            faults += evidence_faults(m.row, m.evidence, m.fill, on)
        for row, evidence, fill in materials.rows_with_evidence:
            faults += evidence_faults(row, evidence, fill, on)

        if not materials.sum_row:
            faults.append(Fault(on, materials.first_row, f'category {n} has no sum row of its materials.'))
        else:
            for i, which in enumerate(WHICH):
                total = sum(m.kg[i] for m in materials.materials if m.kg[i] is not None)
                if not close(materials.sum_kg[i], total):
                    faults.append(Fault(on, materials.sum_row, f'category {n}: the {which} of the materials adds '
                                                               f'up to {kg(total)} kg, but the sum row says '
                                                               f'{kg(materials.sum_kg[i])} kg.'))
            mode = materials.sum_kg[1]
            for m in materials.materials if mode else []:
                # A share may differ by the tolerance in kg, taken as a share of the sum.
                if m.kg[1] is not None and not close(m.share, m.kg[1] / mode, tolerance / mode):
                    shown = '—' if m.share is None else f'{m.share:.2%}'
                    faults.append(Fault(on, m.row, f'{m.family}: the share says {shown}, but its mode is '
                                                   f'{m.kg[1] / mode:.2%} of the sum.'))

        parts_list = book.parts_lists.get(n)
        if not materials.unallocated_row:
            faults.append(Fault(on, materials.first_row, f'category {n} has no unallocated row.'))
        elif materials.sum_kg[1] is not None and parts_list and parts_list.sum_kg[1] is not None:
            mode = materials.sum_kg[1]
            for stated, against, against_kg in (
                    (materials.unallocated_parts_kg, "the parts' sum", parts_list.sum_kg[1]),
                    (materials.unallocated_stated_kg, 'the stated mass', parts_list.stated_mass_kg)):
                if against_kg is not None and not close(stated, against_kg - mode):
                    faults.append(Fault(on, materials.unallocated_row,
                                        f'category {n}: the unallocated row says {kg(stated)} kg against '
                                        f"{against}, but {against} minus the materials' sum is {kg(against_kg)} "
                                        f'- {kg(mode)} = {kg(against_kg - mode)} kg.'))

    for number_, category in taxonomy.items():
        materials = book.materials_lists.get(number_)
        if materials is None:
            faults.append(Fault(params.data.taxonomy_sheet, category.row,
                                f"category {number_} is in this sheet but has no materials in '{on}'."))
        elif materials.name != category.name:
            faults.append(Fault(on, materials.first_row, f"category {number_} is called '{category.name}' in "
                                                         f"'{params.data.taxonomy_sheet}' but '{materials.name}' "
                                                         'here.'))
    for number_, materials in book.materials_lists.items():
        if number_ not in taxonomy:
            faults.append(Fault(on, materials.first_row, f'category {number_} has materials but is not in '
                                                         f"'{params.data.taxonomy_sheet}'."))
    return faults


def check_shared_lists(book: Workbook, lists: SharedLists, params: Params) -> list[Fault]:
    """Every part and material name of the workbook placed exactly once, under its own name, in the shared lists
    (the last two checks of CHECKS_DONE)."""
    faults = list(lists.faults)
    where = os.path.basename(params.data.shared_lists) + ': '
    parts = {p.row: (n, p) for n, pl in book.parts_lists.items() for p in pl.parts}

    for part_row, (n, part) in parts.items():
        if part_row not in lists.parts:
            faults.append(Fault(where + PARTS_SHEET, 0, f"{part.component} (row {part_row} of "
                                                        f"'{params.data.components_sheet}'): not placed.", part_row))
    for part_row, place in lists.parts.items():
        here = lambda what: Fault(where + PARTS_SHEET, place.row, what, part_row)  # noqa: E731
        if part_row not in parts:
            faults.append(here(f'row {part_row} of the workbook is not a part.'))
            continue
        n, part = parts[part_row]
        if place.robot != n:
            faults.append(here(f'{part.component}: robot type {place.robot}, but the workbook has it in {n}.'))
        if place.part != part.component:
            faults.append(here(f"row {part_row} is '{part.component}' in the workbook, not '{place.part}'."))
        if place.group not in lists.names[PART_GROUP]:
            faults.append(here(f"{part.component}: the part group '{place.group}' is not in the sheet Lists."))
        if bool(place.region) == bool(place.split):
            faults.append(here(f'{part.component}: give either one body region or a split by units.'))
        for region in [place.region] if place.region else list(place.split):
            if region not in lists.names[BODY_REGION]:
                faults.append(here(f"{part.component}: the body region '{region}' is not in the sheet Lists."))
        if place.split and part.quantity is not None and sum(place.split.values()) != part.quantity:
            faults.append(here(f'{part.component}: the split adds up to {kg(sum(place.split.values()))} units, '
                               f'but the part has {kg(part.quantity)}.'))
        if (place.motors is None or place.motors != int(place.motors) or not
                0 <= place.motors <= (part.quantity or 0)):
            faults.append(here(f'{part.component}: the number of motors must be a whole number from 0 to its '
                               f'{kg(part.quantity)} units.'))

    names = {m.family for ml in book.materials_lists.values() for m in ml.materials}
    for name in sorted(names - set(lists.materials)):
        faults.append(Fault(where + MATERIALS_SHEET, 0, f"the material name '{name}' of "
                                                        f"'{params.data.materials_sheet}': not placed."))
    for name, (shared, _, row) in lists.materials.items():
        if name not in names:
            faults.append(Fault(where + MATERIALS_SHEET, row, f"'{name}' is not a material name of the workbook."))
        elif shared == SPLIT:
            if name not in lists.splits:
                faults.append(Fault(where + MATERIALS_SHEET, row, f"{name}: it says '{SPLIT}', but the sheet "
                                                                  f'{SPLITS_SHEET} has no rows for it.'))
        elif shared not in lists.names[MATERIAL] or shared == NOT_ALLOCATED:
            faults.append(Fault(where + MATERIALS_SHEET, row, f"{name}: the shared material '{shared}' is not a "
                                                              f'material of the sheet Lists (other than '
                                                              f"'{NOT_ALLOCATED}')."))

    # The splits by estimate: one remainder, shares in order between 0 and 1 that leave the remainder above zero,
    # each piece an estimate in a material of the sheet Lists, under the robot type of its material name.
    robot_of = {m.family: n for n, ml in book.materials_lists.items() for m in ml.materials}
    for name, pieces in lists.splits.items():
        on = where + SPLITS_SHEET
        if lists.materials.get(name, ('',))[0] != SPLIT:
            faults.append(Fault(on, pieces[0].row, f"{name}: split here, but its row in the sheet Materials does not "
                                                   f"say '{SPLIT}'."))
        remainders = [p for p in pieces if p.remainder]
        if len(remainders) != 1:
            faults.append(Fault(on, pieces[0].row, f'{name}: a split needs exactly one remainder, not '
                                                   f'{len(remainders)}.'))
        if len({p.shared for p in pieces}) != len(pieces):
            faults.append(Fault(on, pieces[0].row, f'{name}: a shared material appears twice in its split.'))
        for p in pieces:
            if p.robot != robot_of.get(name, p.robot):
                faults.append(Fault(on, p.row, f'{name}: robot type {p.robot}, but the workbook has it in '
                                               f'{robot_of[name]}.'))
            if p.shared not in lists.names[MATERIAL] or p.shared in (NOT_ALLOCATED, OTHER):
                faults.append(Fault(on, p.row, f"{name}: the piece '{p.shared}' is not a material of the sheet Lists "
                                               f"(other than '{OTHER}' and '{NOT_ALLOCATED}')."))
            if p.label != 'E':
                faults.append(Fault(on, p.row, f"{name}: a split is an estimate and is labelled 'E', not "
                                               f"'{p.label}'."))
            if not p.remainder and (None in p.share or not 0 <= p.share[0] <= p.share[1] <= p.share[2] <= 1):
                faults.append(Fault(on, p.row, f'{name}, {p.shared}: the shares must be in order between 0 and 1: '
                                               f"{', '.join(kg(s) for s in p.share)}."))
        largest = sum(p.share[2] for p in pieces if not p.remainder and p.share[2] is not None)
        if largest > 1:
            faults.append(Fault(on, pieces[0].row, f'{name}: the largest shares add up to {kg(largest)}, which leaves '
                                                   'the remainder below zero.'))
    return faults


def shares_faults(pieces: list, on: str, what: str) -> list[Fault]:
    """The faults of a group of shares (rows with .share, .remainder, .row): exactly one remainder; every other
    share in order between 0 and 1; their largest adding up to at most 1, so that the remainder never falls below 0."""
    remainders = [p for p in pieces if p.remainder]
    if len(remainders) != 1:
        return [Fault(on, pieces[0].row, f'{what}: a group of shares needs exactly one remainder, not '
                                         f'{len(remainders)}.')]
    faults = []
    for p in pieces:
        if not p.remainder and (None in p.share or not 0 <= p.share[0] <= p.share[1] <= p.share[2] <= 1):
            faults.append(Fault(on, p.row, f"{what}: the shares must be in order between 0 and 1: "
                                           f"{', '.join('—' if s is None else kg(s) for s in p.share)}."))
    largest = sum(p.share[2] for p in pieces if not p.remainder and p.share[2] is not None)
    if largest > 1 + 1e-9:
        faults.append(Fault(on, pieces[0].row, f'{what}: the largest shares add up to {kg(largest)}, which leaves the '
                                               'remainder below zero.'))
    return faults


def recipe_cycles(recipes: ElementRecipes) -> list[list[str]]:
    """The groups of recipes that contain themselves, directly or through others (each group once, sorted): a recipe
    may hold another recipe, but never one that holds it back."""
    holds: dict = {}
    names = {i.recipe for i in recipes.items}
    for i in recipes.items:
        if i.compound in names:
            holds.setdefault(i.recipe, set()).add(i.compound)

    def reach(start: str) -> set:
        seen, todo = set(), list(holds.get(start, ()))
        while todo:
            name = todo.pop()
            if name not in seen:
                seen.add(name)
                todo += list(holds.get(name, ()))
        return seen

    cycles = {frozenset(n for n in reach(name) if name in reach(n)) | {name} for name in names if name in reach(name)}
    return sorted(sorted(c) for c in cycles)


def check_element_recipes(recipes: ElementRecipes, params: Params) -> list[Fault]:
    """Every compound readable and adding up to 1; every recipe a tree of items whose shares are in order with one
    remainder, or whose alternatives add up to a probability of 1; every compound or recipe an item names listed, no
    name both a compound and a recipe, no recipe containing itself; every cell's recipe there."""
    faults = list(recipes.faults)
    where = os.path.basename(params.data.element_recipes) + ': '
    for name, (written, row) in recipes.compounds.items():
        try:
            total = sum(composition(written).values())
        except ValueError as error:
            faults.append(Fault(where + COMPOUNDS_SHEET, row, f'{name}: {error}'))
            continue
        if abs(total - 1) > 0.001:
            faults.append(Fault(where + COMPOUNDS_SHEET, row, f'{name}: its mass shares add up to {kg(total)}, not 1.'))

    on = where + RECIPE_SHEET
    names = {(i.recipe, i.item) for i in recipes.items}
    recipe_names = {i.recipe for i in recipes.items}
    for name in sorted(recipe_names & set(recipes.compounds)):
        faults.append(Fault(on, next(i.row for i in recipes.items if i.recipe == name),
                            f"'{name}' is both a compound and a recipe; give them different names."))
    for cycle in recipe_cycles(recipes):
        faults.append(Fault(on, 0, f"the recipes {', '.join(cycle)} contain themselves; a recipe may hold another "
                                   'recipe, but never one that holds it back.'))
    groups: dict = {}
    for i in recipes.items:
        groups.setdefault((i.recipe, i.within), []).append(i)
        if i.within and (i.recipe, i.within) not in names:
            faults.append(Fault(on, i.row, f"{i.recipe}, {i.item}: it sits within '{i.within}', which is not an item "
                                           'of this recipe.'))
        if i.compound and i.compound not in recipes.compounds and i.compound not in recipe_names:
            faults.append(Fault(on, i.row, f"{i.recipe}, {i.item}: the compound '{i.compound}' is not in the sheet "
                                           f'{COMPOUNDS_SHEET}, nor is it a recipe.'))
        if i.label not in RECIPE_LABELS:
            faults.append(Fault(on, i.row, f"{i.recipe}, {i.item}: the label must be one of "
                                           f"{', '.join(RECIPE_LABELS)}, not '{i.label}'."))
        if i.as_metal and len(one_element(recipes, i.compound)) != 1:
            faults.append(Fault(on, i.row, f"{i.recipe}, {i.item}: 'As metal' is for a part of one element's metal "
                                           f"(a compound of one element), not '{i.compound or 'a group of items'}'."))
    for i in recipes.items:
        has_items = (i.recipe, i.item) in groups
        if bool(i.compound) == has_items:
            faults.append(Fault(on, i.row, f'{i.recipe}, {i.item}: give either a compound or items within it.'))
    for (recipe, within), members in groups.items():
        if within and (recipe, within) not in names:
            continue  # reported above, against the item that names it
        what = f"{recipe}, within '{within or 'the recipe itself'}'"
        alternatives = [m for m in members if m.probability is not None]
        if alternatives and len(alternatives) != len(members):
            faults.append(Fault(on, members[0].row, f'{what}: give every item a probability, or none.'))
        elif alternatives:
            total = sum(m.probability for m in alternatives)
            if abs(total - 1) > 0.001:
                faults.append(Fault(on, members[0].row, f'{what}: the probabilities add up to {kg(total)}, not 1.'))
        else:
            faults += shares_faults(members, on, what)
    for cell in recipes.cells.values():
        if cell.recipe not in {i.recipe for i in recipes.items}:
            faults.append(Fault(where + CELLS_SHEET, cell.row, f"{cell.name}: the recipe '{cell.recipe}' is not in the "
                                                               f'sheet {RECIPE_SHEET}.'))
        if not cell.grams or not cell.energy_wh:
            faults.append(Fault(where + CELLS_SHEET, cell.row, f'{cell.name}: give its mass and its voltage and '
                                                               'capacity, or its energy.'))
    return faults


def one_element(recipes: ElementRecipes, compound: str) -> dict:
    """The elements of a compound of the sheet Compounds, as composition() reads them; {} for no compound (a group of
    items or another recipe) or one that cannot be read (reported elsewhere)."""
    try:
        return composition(recipes.compounds[compound][0]) if compound in recipes.compounds else {}
    except ValueError:
        return {}


def battery_row_of(materials: MaterialsList, lists: SharedLists) -> Material | None:
    """The row of a robot type's materials that the shared lists place in the battery cells (BATTERY), or None."""
    return next((m for m in materials.materials if lists.materials.get(m.family, ('',))[0] == BATTERY), None)


def cells_of(build: BatteryRow, cell: Cell) -> tuple[int, float]:
    """The number of cells of one build and their mass in kg: cells in series × in parallel × packs, or, for a build
    given by its energy, the whole cells that hold it (rounded up)."""
    if build.series:
        count = int(build.series * (build.parallel or 0) * (build.packs or 0))
    else:
        count = math.ceil(build.kwh * 1000 / cell.energy_wh - 1e-9) if build.kwh and cell.energy_wh else 0
    return count, count * (cell.grams or 0) / 1000


def battery_cells(materials: MaterialsList, lists: SharedLists, recipes: ElementRecipes) -> tuple | None:
    """The cells of one robot type in kg: the lightest build, the middle one (the median, which the pages show as the
    mode) and the heaviest. None where its battery row is kept as the workbook gives it, or has no builds."""
    builds = [b for b in (lists.battery or []) if b.robot == materials.number and b.kind == BUILD
              and b.name in recipes.cells]
    if not builds:
        return None
    masses = sorted(cells_of(b, recipes.cells[b.name])[1] for b in builds)
    return masses[0], statistics.median(masses), masses[-1]


def check_battery_cells(book: Workbook, lists: SharedLists, recipes: ElementRecipes, params: Params) -> list[Fault]:
    """Every robot type's battery row kept or built from cells (sheet 'Battery cells'): a kept row naming the recipe
    of the sheet Recipe that its cells follow (E1.7e: the NMC recipe for robot types 2 and 6); each build's cell in the
    sheet Cells, its cells in series within one cell's voltage of the pack's voltage, its cells in parallel within
    CAPACITY_TOLERANCE of the pack's capacity, its cells at most CELL_SHARE_OF_PACK of the packs' mass; the rest of the
    row split by shares with one remainder, and never below zero where it goes to a material."""
    if lists.battery is None:
        return []
    on = os.path.basename(params.data.shared_lists) + ': ' + BATTERY_SHEET
    faults = []
    rows_of: dict = {}
    for b in lists.battery:
        rows_of.setdefault(b.robot, []).append(b)
    for n, materials in book.materials_lists.items():
        battery = battery_row_of(materials, lists)
        rows = rows_of.pop(n, [])
        if battery is None:
            for b in rows:
                faults.append(Fault(on, b.row, f'robot type {n} has no material placed in {BATTERY}.'))
            continue
        if not rows:
            faults.append(Fault(on, 0, f"robot type {n}: its battery row '{battery.family}' has no row in the sheet "
                                       f"{BATTERY_SHEET}; give '{KEPT}', or its builds and where the rest goes."))
            continue
        for b in rows:
            if b.family != battery.family:
                faults.append(Fault(on, b.row, f"robot type {n}: the battery row is '{battery.family}' in the "
                                               f"workbook, not '{b.family}'."))
            if b.kind not in (KEPT, BUILD, REST):
                faults.append(Fault(on, b.row, f"robot type {n}: the kind must be {KEPT}, {BUILD} or {REST}, not "
                                               f"'{b.kind}'."))
            elif b.kind != KEPT and b.label != 'E':
                faults.append(Fault(on, b.row, f"robot type {n}, {b.name}: a build or a rest is an estimate and is "
                                               f"labelled 'E', not '{b.label}'."))
        builds = [b for b in rows if b.kind == BUILD]
        rest = [b for b in rows if b.kind == REST]
        if any(b.kind == KEPT for b in rows):
            if builds or rest:
                faults.append(Fault(on, rows[0].row, f"robot type {n}: '{battery.family}' is both kept and built."))
                continue
            for b in rows:
                if b.name not in {i.recipe for i in recipes.items}:
                    faults.append(Fault(on, b.row, f'robot type {n}: a kept battery row names the recipe its cells '
                                                   f"follow; '{b.name}' is not in the sheet {RECIPE_SHEET}."))
            continue
        if not builds or not rest:
            faults.append(Fault(on, rows[0].row, f"robot type {n}: give the builds of '{battery.family}' and where its "
                                                 'rest goes.'))
            continue
        for b in builds:
            cell = recipes.cells.get(b.name)
            if cell is None:
                faults.append(Fault(on, b.row, f"robot type {n}: the cell '{b.name}' is not in the sheet {CELLS_SHEET} "
                                               f'of {os.path.basename(params.data.element_recipes)}.'))
                continue
            if not (b.series and b.parallel and b.packs) and not (b.kwh and not b.series and not b.parallel):
                faults.append(Fault(on, b.row, f'robot type {n}, {b.name}: give the cells in series, in parallel and '
                                               'the packs, or only the pack energy.'))
                continue
            if b.series and b.volts and cell.volts and abs(b.series * cell.volts - b.volts) > cell.volts:
                faults.append(Fault(on, b.row, f'robot type {n}, {b.name}: {kg(b.series)} cells in series give '
                                               f'{kg(b.series * cell.volts)} V, more than one cell\'s voltage from the '
                                               f"pack's {kg(b.volts)} V."))
            if b.parallel and b.amp_hours and cell.amp_hours:
                off = b.parallel * cell.amp_hours / b.amp_hours - 1
                if abs(off) > CAPACITY_TOLERANCE + 1e-9:
                    faults.append(Fault(on, b.row, f'robot type {n}, {b.name}: {kg(b.parallel)} cells in parallel '
                                                   f'give {kg(b.parallel * cell.amp_hours)} Ah, which is '
                                                   f"{abs(off) * 100:.0f} % off the pack's {kg(b.amp_hours)} Ah (at "
                                                   f'most {CAPACITY_TOLERANCE * 100:.0f} %).'))
            count, mass = cells_of(b, cell)
            if b.pack_kg and mass > CELL_SHARE_OF_PACK * b.pack_kg + 1e-9:
                faults.append(Fault(on, b.row, f'robot type {n}, {b.name}: its {count} cells weigh {kg(mass)} kg, '
                                               f"more than {CELL_SHARE_OF_PACK * 100:.0f} % of the pack's "
                                               f'{kg(b.pack_kg)} kg.'))
        what = f"robot type {n}, the rest of '{battery.family}'"
        faults += shares_faults(rest, on, what)
        for b in rest:
            if b.name not in lists.names[MATERIAL] or b.name in (OTHER, BATTERY):
                faults.append(Fault(on, b.row, f"{what}: '{b.name}' is not a material of the sheet Lists (other than "
                                               f"'{OTHER}' and '{BATTERY}')."))
        cells = battery_cells(materials, lists, recipes)
        if (cells and any(b.name != NOT_ALLOCATED for b in rest) and battery.kg[0] is not None
                and battery.kg[0] < cells[2] - params.checks.tolerance_kg):
            faults.append(Fault(on, rest[0].row, f'{what} can fall below zero: its minimum is {kg(battery.kg[0])} kg, '
                                                 f'its heaviest cells {kg(cells[2])} kg. Only {NOT_ALLOCATED} can take '
                                                 'a rest below zero.'))
    for n, rows in rows_of.items():
        faults.append(Fault(on, rows[0].row, f'robot type {n} is not in the workbook.'))
    return faults


def check_material_recipes(book: Workbook, lists: SharedLists, recipes: ElementRecipes,
                           params: Params) -> list[Fault]:
    """Every piece of a shared material that has recipes (a material named in the sheet Rows; so far Aluminium,
    Magnesium, Plastics and Fibre composites) has exactly one row there, naming a recipe of the sheet Recipe; and
    every row names a piece that exists. The pieces are those the robot pages draw: with the battery as cells only, so
    the rest of a battery row needs its recipe too."""
    if recipes.rows is None:
        return []
    on = os.path.basename(params.data.element_recipes) + ': ' + ROWS_SHEET
    faults = []
    covered = {r.shared for r in recipes.rows}
    pieces = {(n, family, shared) for n, ml in book.materials_lists.items()
              for shared, _, _, family in material_pieces(ml, lists, recipes) if shared in covered}
    seen: dict = {}
    for r in recipes.rows:
        key = (r.robot, r.family, r.shared)
        if key in seen:
            faults.append(Fault(on, r.row, f"robot type {r.robot}: '{r.family}' in {r.shared} has a second row "
                                           f'(first in row {seen[key]}).'))
            continue
        seen[key] = r.row
        if key not in pieces:
            faults.append(Fault(on, r.row, f"robot type {r.robot} has no piece '{r.family}' in {r.shared}."))
        if r.recipe not in {i.recipe for i in recipes.items}:
            faults.append(Fault(on, r.row, f"robot type {r.robot}, '{r.family}': the recipe '{r.recipe}' is not in the "
                                           f'sheet {RECIPE_SHEET}.'))
    for n, family, shared in sorted(pieces - set(seen)):
        faults.append(Fault(on, 0, f"robot type {n}: '{family}' in {shared} has no row in the sheet {ROWS_SHEET}."))
    return faults


# ------------------------------------------------------------------------------------------------------
# The robot types taken apart (data/researched/<n>_<name>/parts_taken_apart.xlsx, one file per type)
# ------------------------------------------------------------------------------------------------------
# Since 2026-10-30 ("Yes, build C") one file per robot type, in the type's folder, each written by its own builder
# (tools/<n>_<name>/make_parts_taken_apart.py); the checks below are the same for every type's file.
# Matthias, 2026-10-27: "the slipt into parts is just to get a deeper look into the robot, so that there is
# information on where the interesting materials are and the recycling can be optimized"; agreed in
# documentation/claude/EVIDENCE.md, E2.8 to E2.8c, and step by step from then on ("Yes. Show me the steps and then we
# move step by step through them"). Step 3: 01 reads the file and checks that it holds together. Step 2b ("Yes, build
# points 1 to 8 as specified, tests first", EVIDENCE.md E2.8e): the file holds every robot of the type, each in its
# own rows (column Robot), so that the spread between the robots of a type can be drawn ("You have just individual
# examples. The different realisations of such a type could vary on the compositon parts etc quite a bit."). Type 1 is
# the Unitree G1, the AgiBot X1 and the Fourier N1 ("No, the T1 is out of type 1 (1.18 m). Type 1 is informed by the
# G1, X1 and N1.").

# The sheets of the file and the first row of each, as written. A file without the column Robot (the layout before
# step 2b, one robot only) stops the reading: the old layout goes entirely.
APART_SHEETS = {
    'Robots': ['Robot', 'Maker', 'Type', 'Height (m)', 'Stated mass (kg)', 'Sources'],
    # A joint's module mass in kg, or, for a robot whose sources give no joint torques, its share of the robot's joint
    # modules, which are a share of the robot's mass (EVIDENCE.md E5.17 point 1, agreed 2026-10-29).
    'Joints': ['Robot', 'Number', 'Joint', 'Joints in the robot', 'Module', 'Torque limit (N·m)',
               'Module mass, min (kg)', 'mode (kg)', 'max (kg)', 'Share of the joint modules', 'Cooling', 'Heat group',
               'Body region', 'Sources', 'Basis'],
    # The magnets' grade classes by heat group: each group a distribution over grade classes, drawn (Matthias,
    # 2026-10-28: "Heat has to matter and so the distribution will be different depending on the joint"; "Accept as
    # proposed", EVIDENCE.md E2.11). It replaces the sheet Joints' base class and scenarios, whose headings now stop
    # the reading.
    'MagnetGrades': ['Heat group', 'Grade class', 'Probability', 'Label', 'Basis'],
    # The column Grade (2026-10-29): the grade whose element recipe a part of steel, titanium or a copper alloy
    # follows, each by its use (EVIDENCE.md E5.18, E5.19); 'A or B' is either, each as often.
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
# The sheets on which every robot has rows of its own. JointParts, Shares and SensorElements are one set for all
# robots: the insides of the G1's two joint designs, scaled to each joint's mass, and the elements of each sensor
# (Matthias: "We can assume, they are similar within given ranges").
APART_ROBOT_SHEETS = ('Joints', 'Parts', 'Boards', 'Sensors')
# What a label says: W weighed (China Post Securities' teardown), S from a source, E an estimate. A label may name
# more than one ('W, E': a weighed part, spread over the joints not weighed by an estimate).
APART_LABELS = {'W': 'weighed', 'S': 'from a source', 'E': 'an estimate'}
# The NdFeB grade classes of RAWCLICVehicleTractionMotor's element workbook
# (data/raw/10_MaterialElementDefinitions.xlsx, sheet PermanentMagnetNdFeB), from 80 °C (N) to 230 °C (AH), in the
# order of the heat they stand (04 draws a heat group's class along it). Whether that file holds them is checked with
# step 4.
# A heat group's probabilities may miss 1 by this much (they are written to two decimals; their sum in floating point).
PROBABILITY_TOLERANCE = 1e-9
MAGNET_CLASSES = ('N', 'M', 'H', 'SH', 'UH', 'EH', 'AH')
# The numbers the stage that draws the file needs from the sheet Constants: each robot's own, and those shared by all
# robots, given once under the robot ALL_ROBOTS. A robot's battery: its voltage and capacity both, or neither (its
# energy then a share of its mass, ENERGY_PER_KG; EVIDENCE.md E5.17 point 2).
APART_ROBOT_CONSTANTS = ('Robot mass, with battery',)
# A robot's cables, by the conductors they hold (tools/parts_taken_apart.py writes the same two names): four, two for
# power and two for signals (type 1's, E2.8); or two for power and an Ethernet line of eight (the Fourier GR-1's and
# GR-2's "46V电源线和以太网线", EVIDENCE.md E6.8 point 9), whose conductors' cross-section is a shared number of the file.
CABLE_FOUR = 'Cable length (four conductors)'
CABLE_ETHERNET = 'Cable length (two power conductors and an Ethernet line)'
CABLE_LENGTHS = (CABLE_FOUR, CABLE_ETHERNET)
ETHERNET_CS = 'Ethernet conductor cross-section (8 conductors)'
# The area every joint's driver board is scaled from, cm2: the G1's weighed small joint's board, a row of the sheet
# Boards in type 1's file (the G1's own) and a shared number in a file without the G1 (type 2's; 2026-10-30).
DRIVER_AREA = "Driver board area, small joint (the G1's, weighed)"
BATTERY_CONSTANTS = ('Battery voltage', 'Battery capacity')
# A sensor whose number in the robot no source states (EVIDENCE.md E31 point 3; Matthias, 2026-11-05, "Yes, build 1 to
# 5", "Yes, A to H": the cameras of a robot whose sources name cameras without a count, or none, 1 / 3 / 12 image
# sensors): its row in Sensors without a number, and the robot's own constant '<NUMBER_OF><the sensor's name>', a
# minimum, mode and maximum, each a whole number from 1 up, from which 02 draws a whole number in every draw.
# tools/parts_taken_apart.py writes the same prefix.
NUMBER_OF = 'Number: '
# The shared numbers of the robots whose own sources stop (E5.14, E5.17, agreed 2026-10-29), each needed only where a
# robot uses it: the joint modules a share of the robot's mass (its joints with shares), its battery's energy per kg
# of robot (no voltage and capacity), a pack's energy per kg (a pack with a housing and no mass of its own), the shell
# a share of the robot's mass (a part computed so).
JOINT_SHARE = 'Joint modules, share of the robot mass'
# The joints a template leaves out (it counts body joints only, EVIDENCE.md E7.4): a robot of the template has them
# with their own masses beside its shares (by the first word of the joint's name). Since 2026-10-30 (the robots on
# wheels, E9.7 point 7) also the motors of the wheeled base and the lift column.
TEMPLATE_OUTSIDE = {'hand', 'gripper', 'wheel', 'steering', 'lift'}
ENERGY_PER_KG = 'Battery energy per kg of robot'
# A robot on wheels (it has a joint of the wheeled base) takes the template on wheels, type 2's own for its robots on
# wheels (EVIDENCE.md E9.6 point 3, agreed 2026-10-30): its joint share, its energy per kg of robot, their names the
# template's with ON_WHEELS added where read (template_quantity); and a lift column whose maker gives it no mass is a
# share of its mass (point 7).
ON_WHEELS = ', on wheels'
LIFT_SHARE = 'Lift column, share of the robot mass' + ON_WHEELS
SHELL_SHARE = 'Shell, share of the robot mass'
# The ceramic capacitors of a joint's driver board (Matthias, 2026-11-06, "Yes, all three"; EVIDENCE.md E38 point 4):
# their number in the G1's small joint's board, weighed 12.8 g (a whole number in every draw), and the barium titanate
# of one, mg; every other driver board the same share of its mass. tools/parts_taken_apart.py writes the same names.
CAPACITORS = "Ceramic capacitors in a driver board (the G1's small joint's, weighed)"
CAPACITOR_TITANATE = 'Ceramic capacitor, its barium titanate'
# The large capacitors at each joint motor and on the capacitor boards (Matthias, 2026-11-08: "There are also quite
# large capacitors close to each joint motor ... So have them correct!!", "Yes, enter 1 to 8"; EVIDENCE.md E51): their
# number on a joint's driver board and on a capacitor board (whole numbers 02 draws), the mass of one, and what they are
# made of by kind, liquid electrolytic or hybrid polymer, each as often, the organic rest (paper, electrolyte, rubber,
# sleeve) the remainder of the shares. tools/parts_taken_apart.py writes the same names.
LARGE_CAPACITORS = 'Large capacitors on a joint driver board'
LARGE_CAPACITOR_G = 'Large capacitor of a joint driver board, its mass'
BOARD_CAPACITORS = 'Capacitors on a capacitor board'
BOARD_CAPACITOR_G = 'Capacitor of a capacitor board, its mass'
LIQUID_CAPACITOR, HYBRID_CAPACITOR = 'Liquid electrolytic capacitor', 'Hybrid polymer capacitor'
CAPACITOR_KINDS = LIQUID_CAPACITOR + ' or ' + HYBRID_CAPACITOR       # one or the other, each as often (OR)
CAPACITOR_SHARES = {LIQUID_CAPACITOR: ('aluminium', 'iron', 'copper', 'tin', 'kaolinite'),
                    HYBRID_CAPACITOR: ('aluminium', 'iron', 'chromium', 'copper', 'tin', 'glass fibre')}
# A robot's own count of the capacitors on one of its capacitor boards, where its maker's parts list counts them:
# 'Capacitors on: <board>' (the RP1's motor-capacitor board, 5).
CAPACITORS_ON = 'Capacitors on: '


def capacitor_share(kind: str, what: str) -> str:
    """The name of the constant of one share of a kind of large capacitor ('Liquid electrolytic capacitor, aluminium
    share')."""
    return f'{kind}, {what} share'


def is_capacitor_board(name: str) -> bool:
    """Whether a row of the sheet Boards is a capacitor board, a board that carries large capacitors (the G1's
    capacitor buffer boards, the RP1's capacitor and motor-capacitor boards): its name holds 'capacitor' and then
    'board'."""
    return re.search(r'\bcapacitor\b.*\bboard\b', name.lower()) is not None


APART_SHARED_CONSTANTS = ('Board mass per cm2 (boards not weighed)', "Copper share of a board's mass",
                          'Power conductor cross-section (2 conductors)',
                          'Signal conductor cross-section (2 conductors)', 'Copper density',
                          'Insulation and jackets, per mass of copper', 'Sensor housing, aluminium share',
                          'Board rest, glass fibre share', 'Board rest, bromine share', CAPACITORS,
                          CAPACITOR_TITANATE, LARGE_CAPACITORS, LARGE_CAPACITOR_G, BOARD_CAPACITORS,
                          BOARD_CAPACITOR_G) + tuple(capacitor_share(kind, what)
                                                     for kind, whats in CAPACITOR_SHARES.items() for what in whats)
# The layers of a board by where it sits (Matthias, 2026-11-08, "PCBs have different size and layors etc.", "Yes, enter 1
# to 8", row 7; EVIDENCE.md E51): a joint's driver board 4 / 4 / 6 (moteus, Ben Katz's and ODrive's 4, TI's humanoid
# joint drive 6); the computer and power boards 6, the head's and the battery's boards 4, every other, small board 2
# (the RP1's 14 boards, its maker's files). Min, mode, max.
BOARD_LAYERS = {'driver': (4, 4, 6), 'boards': (6, 6, 6), 'head': (4, 4, 4), 'battery': (4, 4, 4), 'small': (2, 2, 2)}
# The copper of a whole layer, mg per cm2, at copper's 8.96 g/cm3 (row 8; E51): an outer layer of 1 oz, finished about
# 41 µm (JLCPCB), 36.7; an inner one of 0.5 to 1 oz, finished 15 to 30 µm, 13.4 to 26.9.
OUTER_LAYER_MG, INNER_LAYER_MG = 36.7, (13.4, 26.9)


def board_layers(kind: str) -> tuple:
    """The layers of a board (min, mode, max) by the kind of part it sits in (BOARD_LAYERS): a board in a joint (a
    driver board) as a driver's, in the computer's kind Boards and computers a computer's or power board's, in the head
    or the battery theirs, every other a small board's."""
    if KIND_GROUP.get(kind) == GROUP_JOINTS:
        return BOARD_LAYERS['driver']
    return BOARD_LAYERS.get(kind, BOARD_LAYERS['small'])


def layers_copper_mg(layers: int) -> float:
    """The most copper a board of `layers` layers can hold, mg per cm2: every layer whole, its two outer layers of 1 oz,
    its inner ones of 1 oz (row 8: the check of a board's copper, measured as a share of its mass, against its layers)."""
    return 2 * OUTER_LAYER_MG + max(layers - 2, 0) * INNER_LAYER_MG[1]
# The rest of a board beyond its metals (2026-10-29, "Yes, enter them", point 3b; EVIDENCE.md E5.21): glass fibre and
# bromine each a share of it, epoxy their remainder, the glass and the epoxy by these recipes of the element recipes.
BOARD_GLASS, BOARD_BROMINE = 'Board rest, glass fibre share', 'Board rest, bromine share'
BOARD_REST_RECIPES = ('E-glass', 'Epoxy')
ALL_ROBOTS = 'all'
# The words that mark the one part of each robot that takes its remainder (the frame), and a body region that follows
# the joints a part sits in (the encoders).
ROBOT_REMAINDER = 'the robot'
AS_THEIR_JOINTS = 'as their joints'
# The start of what a part is computed from where it is a share of the robot's mass (the shell, SHELL_SHARE), and of
# the battery housing, the pack's remainder (its pack then needs a mass).
ROBOT_SHARE = "a share of the robot's mass"
PACK_REMAINDER = 'the battery pack, less'
# The housing of a battery pack no source weighs (Matthias, 2026-11-02, "A, as recommended", EVIDENCE.md E20): a share
# of its cells, "a share of its cells: Constants' <HOUSING_SHARE>", so that it never falls below zero; the pack is then
# its cells, its management board and its housing.
CELLS_SHARE = 'a share of its cells'
HOUSING_SHARE = 'Battery housing, share of its cells (packs not weighed)'
# A part that is a share of the robot's mass names the shared number it is: "a share of the robot's mass: Constants'
# <quantity>" (the shell, SHELL_SHARE; a lift column, LIFT_SHARE), and a lift column ends "; less its motor" (its
# structure the share less its motor, a joint of the sheet Joints).
SHARE_OF = "Constants' "
LESS_ITS_MOTOR = '; less its motor'
# The hydraulic robots (EVIDENCE.md E27.7; Matthias, 2026-11-04, "Yes, agree E27.7", "Yes, build it"): the start of
# what a place's hydraulic actuators are computed from (its valves, boards, sensors and bodies, the rows of the Parts,
# Boards and Sensors whose names end with its place), of their bodies, the remainder (as a battery housing is its
# pack's), and of the oil, its volume (a robot's own constant) times its density (the file's).
ACTUATORS_WHOLE = 'its servo valves, boards and sensors'
# The names a hydraulic robot's actuators start with (Moog's ISA as weighed; Neo1's digital ones), counted as its joints
# in 01's table of robots.
HYDRAULIC_ACTUATORS = ('Hydraulic actuators, ', 'Digital hydraulic actuators, ')
ACTUATOR_REST = 'the hydraulic actuators, less'
OIL_FROM = 'its volume'
OIL_VOLUME, OIL_DENSITY = 'Hydraulic oil volume', 'Hydraulic oil density'
# A material or a grade written 'A or B' is either, each as often (a discrete state, drawn by 02).
OR = ' or '
# An estimate (E) spans at least half to 1.5 times its mode (Matthias, 2026-10-27: "Estimates should be larger than
# known numbers"). The agreed values are written to two or three figures, so a bound may miss the exact half or 1.5
# times by this share of it before it counts as a fault (the gears' factor 1.17 against 2.33 / 2 = 1.165).
WIDTH_ROUNDING = 0.01


@dataclass
class ApartRobot:
    """One robot of the sheet Robots: its maker's own height and stated mass decide its type."""

    row: int
    name: str
    maker: str
    type: int | None      # the category of the sheet Taxonomy
    height: float | None  # m, the maker's
    mass: float | None    # kg, the maker's stated mass
    sources: str


@dataclass
class Joint:
    """One joint kind of one robot (sheet Joints): the same joint on both sides of the robot, or the waist joints."""

    row: int
    robot: str
    number: int
    name: str
    count: int        # joints of this kind in the robot
    module: str       # 'small' or 'large': which of the G1's two joint designs its inside follows
    torque: float     # N·m, the torque limit of the maker's model file, or its stated peak
    module_mass: tuple    # kg of one joint, min, mode, max; (None, None, None) where JointParts give it (the G1)
    share: float | None   # its share of the robot's joint modules, where they are a share of the robot's mass
    heat_group: str       # the heat group of the sheet MagnetGrades its magnets' grade class is drawn from
    region: str


@dataclass
class JointPart:
    """One component of the joint module (sheet JointParts)."""

    row: int
    name: str
    grams: float          # in the small joint China Post Securities weighed
    spread: tuple         # the small joints not weighed: times min, mode, max
    material: str         # '' when its materials are in the sheet Shares
    grade: str            # the grade of its material whose element recipe it follows ('' where none)
    factor: tuple         # the large joint: the small one's grams times min, mode, max
    label: str
    sources: str


@dataclass
class ApartPart:
    """One part of the sheet Parts, a board of Boards or a sensor of Sensors, of one robot: what the checks need of
    each."""

    sheet: str
    row: int
    robot: str
    name: str
    count: float | None
    kind: str
    region: str
    bounds: tuple         # mass of one (kg), area of one (cm2) or mass of one (g): min, mode, max
    material: str         # one material, or '' (Parts only)
    computed: str         # what it is the remainder of, or computed from (Parts), or where its mass comes from (Boards)
    category: str         # the car board category (Boards only)
    label: str
    sources: str
    grade: str = ''       # the grade of its material whose element recipe it follows (Parts only; '' where none)
    either: tuple = ()    # a sensor's number written 'A or B' (E38 point 2): its numbers, each as often; () otherwise


@dataclass
class ShareRow:
    """One row of the sheet Shares; `share` and `remainder` as shares_faults reads them."""

    row: int
    item: str
    material: str
    grade: str
    share: tuple
    remainder: bool
    label: str


@dataclass
class MagnetGrade:
    """One row of the sheet MagnetGrades: a grade class of a heat group and its probability."""

    row: int
    group: str
    klass: str
    probability: float | None
    label: str


@dataclass
class PartsTakenApart:
    """Everything 01 reads from parts_taken_apart.xlsx."""

    robots: dict          # robot name -> ApartRobot
    joints: list          # Joint
    grades: list          # MagnetGrade
    joint_parts: list     # JointPart
    parts: list           # ApartPart, sheet Parts
    shares: list          # ShareRow
    boards: list          # ApartPart, sheet Boards
    sensors: list         # ApartPart, sheet Sensors
    elements: list        # (row, sensor, car sensor type, units), sheet SensorElements
    constants: dict       # robot name or ALL_ROBOTS -> {quantity -> (row, (min, mode, max), unit, label, source)}
    sources: dict         # code -> (row, source, link, what it is)
    faults: list          # Fault, found while reading
    source: str = 'parts_taken_apart.xlsx'   # the file read, '<n>_<name>/parts_taken_apart.xlsx', for the faults
    origin: dict = None   # in a type's view over several files (type_parts): robot name -> the file its rows are in


def shared_of(apart: PartsTakenApart, robot: str) -> dict:
    """The shared numbers (robot "all") a robot's rows go with: its own file's, also in a type's view over several
    files (EVIDENCE.md E11.7 point 4)."""
    return (apart.origin or {}).get(robot, apart).constants.get(ALL_ROBOTS, {})


def type_parts(files: dict, register: list | None, robot_type: int) -> PartsTakenApart | None:
    """The robots of one robot type part by part (EVIDENCE.md E11.7 point 4): every robot of the type with its own rows
    in one of the parts files read (`files`: robot type -> its file), each robot from its own rows, its file kept beside
    it (`origin`, for its shared numbers: shared_of). A type all of whose robots stand in its own file (types 1 and 2)
    is that file itself, unchanged; None where no file holds a robot of it."""
    own = files.get(robot_type)
    names = {v for r in register or [] if robot_type in r.types and r.taken_apart for v in versions(r.taken_apart)}
    if own is not None and (register is None or names <= set(own.robots)):
        return own
    holding = {t: a for t, a in sorted(files.items()) if names & set(a.robots)}
    if not holding:
        return own
    keep = lambda rows: [x for x in rows if x.robot in names]  # noqa: E731
    first = holding.get(robot_type) or next(iter(holding.values()))
    elements = list({(e[1], e[2]): e for a in holding.values() for e in a.elements}.values())
    constants = {name: a.constants[name] for a in holding.values() for name in a.robots if name in names}
    constants[ALL_ROBOTS] = first.constants.get(ALL_ROBOTS, {})
    seen_share_items = {s.item for s in first.shares}
    shares = list(first.shares)
    for a in holding.values():
        if a is first:
            continue
        for s in a.shares:
            if s.item not in seen_share_items:
                shares.append(s)
        seen_share_items |= {s.item for s in a.shares}
    return PartsTakenApart(
        robots={n: r for a in holding.values() for n, r in a.robots.items() if n in names},
        joints=[j for a in holding.values() for j in keep(a.joints)], grades=first.grades,
        joint_parts=first.joint_parts, parts=[p for a in holding.values() for p in keep(a.parts)],
        shares=shares, boards=[b for a in holding.values() for b in keep(a.boards)],
        sensors=[x for a in holding.values() for x in keep(a.sensors)], elements=elements, constants=constants,
        sources={c: s for a in holding.values() for c, s in a.sources.items()}, faults=[], source=first.source,
        origin={n: a for a in holding.values() for n in a.robots if n in names})


def without_robots(apart: PartsTakenApart, names) -> PartsTakenApart:
    """A robot type's robots taken apart (`apart`: its parts file or its view over several files) without the robots
    `names` and all their rows: what 02 draws of it where they are outliers (outlier_names; EVIDENCE.md E30 point 1).
    The file itself where it holds none of them; nothing is changed in it."""
    names = set(names) & set(apart.robots)
    if not names:
        return apart
    keep = lambda rows: [x for x in rows if x.robot not in names]  # noqa: E731
    return PartsTakenApart(
        robots={n: r for n, r in apart.robots.items() if n not in names}, joints=keep(apart.joints),
        grades=apart.grades, joint_parts=apart.joint_parts, parts=keep(apart.parts), shares=apart.shares,
        boards=keep(apart.boards), sensors=keep(apart.sensors), elements=apart.elements,
        constants={n: c for n, c in apart.constants.items() if n not in names}, sources=apart.sources,
        faults=apart.faults, source=apart.source,
        origin=None if apart.origin is None else {n: a for n, a in apart.origin.items() if n not in names})


def read_parts_taken_apart(path: str) -> PartsTakenApart:
    """Read the file of one robot type's robots taken apart; never writes to it. A missing file, sheet or heading
    stops the reading (WorkbookError), as with the other files 01 reads."""
    if not os.path.exists(path):
        raise WorkbookError(f'{path}: the robots taken apart are not there.')
    book = load_workbook(path, data_only=True)
    rows = {}
    for name, headings in APART_SHEETS.items():
        if name not in book.sheetnames:
            raise WorkbookError(f"{path}: no sheet '{name}'. Its sheets are: {', '.join(book.sheetnames)}.")
        found = [text(cell.value) for cell in book[name][1]][:len(headings)]
        if found != headings:
            raise WorkbookError(f"{path}, sheet '{name}': the first row must be {headings}, not {found}.")
        rows[name] = [(row[0].row, [cell.value for cell in row] + [None] * len(headings))
                      for row in book[name].iter_rows(min_row=2) if any(cell.value is not None for cell in row)]
    triple_of = lambda values: tuple(number(v) for v in values)  # noqa: E731
    robots = {text(v[0]): ApartRobot(row=r, name=text(v[0]), maker=text(v[1]),
                                     type=None if number(v[2]) is None else int(number(v[2])), height=number(v[3]),
                                     mass=number(v[4]), sources=text(v[5])) for r, v in rows['Robots']}
    joints = [Joint(row=r, robot=text(v[0]), number=int(number(v[1]) or 0), name=text(v[2]),
                    count=int(number(v[3]) or 0), module=text(v[4]), torque=number(v[5]),
                    module_mass=triple_of(v[6:9]), share=number(v[9]), heat_group=text(v[11]), region=text(v[12]))
              for r, v in rows['Joints']]
    grades = [MagnetGrade(row=r, group=text(v[0]), klass=text(v[1]), probability=number(v[2]), label=text(v[3]))
              for r, v in rows['MagnetGrades']]
    joint_parts = [JointPart(row=r, name=text(v[0]), grams=number(v[1]), spread=triple_of(v[2:5]),
                             material=text(v[5]), grade=text(v[6]), factor=triple_of(v[7:10]), label=text(v[11]),
                             sources=text(v[12]))
                   for r, v in rows['JointParts']]
    parts = [ApartPart('Parts', r, text(v[0]), text(v[1]), number(v[2]), text(v[3]), text(v[4]), triple_of(v[5:8]),
                       text(v[8]), text(v[10]), '', text(v[11]), text(v[12]), grade=text(v[9]))
             for r, v in rows['Parts']]
    boards = [ApartPart('Boards', r, text(v[0]), text(v[1]), number(v[2]), text(v[3]), text(v[4]), triple_of(v[5:8]),
                        '', text(v[8]), text(v[9]), text(v[10]), text(v[11])) for r, v in rows['Boards']]
    sensors = [ApartPart('Sensors', r, text(v[0]), text(v[1]), number(v[2]), text(v[3]), text(v[4]),
                         triple_of(v[5:8]), '', '', '', text(v[8]), text(v[9]), either=either_of(v[2]))
               for r, v in rows['Sensors']]
    shares = [ShareRow(row=r, item=text(v[0]), material=text(v[1]), grade=text(v[2]), share=triple_of(v[3:6]),
                       remainder=text(v[6]).lower() == 'yes', label=text(v[7])) for r, v in rows['Shares']]
    elements = [(r, text(v[0]), text(v[1]), number(v[2])) for r, v in rows['SensorElements']]
    constants: dict = {}
    for r, v in rows['Constants']:
        constants.setdefault(text(v[0]), {})[text(v[1])] = (r, triple_of(v[2:5]), text(v[5]), text(v[6]),
                                                             text(v[7]))
    sources = {text(v[0]): (r, text(v[1]), text(v[2]), text(v[3])) for r, v in rows['Sources']}
    return PartsTakenApart(robots, joints, grades, joint_parts, parts, shares, boards, sensors, elements, constants,
                           sources, [], os.path.join(os.path.basename(os.path.dirname(path)), os.path.basename(path)))


def alternatives(value: str) -> list:
    """The materials or grades a cell names: 'A or B' is either (OR), each as often; one name otherwise."""
    return [piece.strip() for piece in value.split(OR)] if value else []


def either_of(value) -> tuple:
    """The numbers a sensor's cell 'Number in the robot' writes as 'A or B' (EVIDENCE.md E38 point 2: an option of
    the robot, or a maker's reading that can mean either, '0 or 10'), each drawn as often by 02; () for a number or an
    empty cell. A piece that is no number stays None, for the checks to name."""
    written = text(value)
    return tuple(number(piece) for piece in alternatives(written)) if OR in written else ()


def on_wheels(apart: PartsTakenApart, robot: str) -> bool:
    """Whether a robot of the parts file stands on wheels: it has a joint of the wheeled base (a hub or steering motor,
    JOINT_KIND 'base'; EVIDENCE.md E9.7)."""
    return any(JOINT_KIND.get(j.name.split()[0].lower()) == 'base' for j in apart.joints if j.robot == robot)


# The templates of types 3 and 4 carry names of their own (EVIDENCE.md E11.7 point 2): a robot of a file of type 3 or 4
# takes "<quantity>, types 3 and 4" (and on wheels "…, on wheels"), so that no shared value has two numbers under one
# name when a type is drawn over several files. Types 5 and 6 have no template of their own: their files' robots take
# types 3 and 4's (EVIDENCE.md E16.6; Matthias, 2026-11-01, "Yes, agree both").
TEMPLATE_OF_TYPE = {3: ', types 3 and 4', 4: ', types 3 and 4', 5: ', types 3 and 4', 6: ', types 3 and 4'}


def template_quantity(apart: PartsTakenApart, robot: str, quantity: str) -> str:
    """The shared number of the template a robot takes: JOINT_SHARE or ENERGY_PER_KG, or for a robot on wheels the
    same on wheels (E9.6 point 3); for a robot of a file of types 3 to 6, types 3 and 4's (TEMPLATE_OF_TYPE)."""
    own = apart.robots.get(robot)
    return (quantity + TEMPLATE_OF_TYPE.get(own.type if own else None, '')
            + (ON_WHEELS if on_wheels(apart, robot) else ''))


def share_quantity(computed: str) -> str:
    """The shared number a part that is a share of the robot's mass names: its computed text after "Constants' ", to the
    end or to "; less its motor"."""
    named = computed.split(SHARE_OF, 1)[1] if SHARE_OF in computed else ''
    return named.split(LESS_ITS_MOTOR)[0].strip()


def template_of(j: Joint) -> str:
    """What a joint's share row averages, in the words of its last brackets ('' where it names none): the template it
    belongs to (type 2 has two, on legs and on wheels)."""
    return j.name[j.name.rfind('(') + 1:-1] if j.name.endswith(')') and '(' in j.name else ''


def label_faults(on: str, row: int, what: str, label: str) -> list[Fault]:
    """A label must start with W, S or E (APART_LABELS)."""
    if re.match(r'^(W|S|E)\b', label):
        return []
    return [Fault(on, row, f"{what}: the label must start with {', '.join(APART_LABELS)}, not '{label}'.")]


def bounds_faults(on: str, row: int, what: str, bounds: tuple, estimate: bool, floor: float | None = None,
                  ceiling: float | None = None) -> list[Fault]:
    """Min, mode and max present and in order; for an estimate, at least half to 1.5 times the mode, a bound cut
    only at a stated limit (`floor`, `ceiling`)."""
    if None in bounds:
        return [Fault(on, row, f'{what}: give its min, mode and max.')]
    low, mode, high = bounds
    if not 0 <= low <= mode <= high:
        return [Fault(on, row, f'{what}: min, mode and max must be in order from 0 up: {low}, {mode}, {high}.')]
    if not estimate:
        return []
    want_low = 0.5 * mode if floor is None else max(floor, 0.5 * mode)
    want_high = 1.5 * mode if ceiling is None else min(ceiling, 1.5 * mode)
    if low > want_low * (1 + WIDTH_ROUNDING) or high < want_high * (1 - WIDTH_ROUNDING):
        return [Fault(on, row, f'{what}: an estimate must span at least half to 1.5 times its mode ({mode}), not '
                               f'{low} to {high}.')]
    return []


def region_faults(on: str, row: int, what: str, region: str, lists: SharedLists) -> list[Fault]:
    """Every body region named ('Legs 4, Arms 10' names two) is one of the shared lists, or the part follows its
    joints."""
    if region == AS_THEIR_JOINTS:
        return []
    known = set(lists.names.get('Body region', []))
    names = [re.sub(r'\s*\d+\s*$', '', piece.strip()) for piece in region.split(',') if piece.strip()]
    return [Fault(on, row, f"{what}: the body region '{n}' is not in the shared lists.") for n in names or ['']
            if n not in known]


def check_parts_taken_apart(apart: PartsTakenApart, lists: SharedLists, params: Params) -> list[Fault]:
    """Whether the robots of one type taken apart hold together: every robot named in the sheet Robots and with rows of
    its own on every sheet that is per robot; ranges in order and estimates wide enough, labels known, shares with one
    remainder that never falls below zero, every material and body region on the shared lists, every part either of
    one material, of shares, or computed; for each robot its joints matching its joint modules, each joint number once,
    its module masses all three given or none, one part taking its remainder, and its own constants there; every joint
    in a heat group whose grade classes are known, each once, their probabilities adding up to 1, every group used;
    every sensor element of a listed sensor, every shared constant there."""
    faults = list(apart.faults)
    where = apart.source + ': '
    materials = set(lists.names.get('Material', [])) - {NOT_ALLOCATED}

    def material_fault(on, row, what, material):
        return [Fault(on, row, f"{what}: the material '{m}' is not in the shared lists.")
                for m in alternatives(material) if m not in materials]

    # The robots: every row names a robot of the sheet Robots, and every robot has rows of its own on every sheet that
    # is per robot (step 2b, point 6).
    on_sheet = {'Joints': apart.joints, 'Parts': apart.parts, 'Boards': apart.boards, 'Sensors': apart.sensors}
    for sheet, items in on_sheet.items():
        for item in items:
            if item.robot not in apart.robots:
                faults.append(Fault(where + sheet, item.row, f"'{item.robot}' is not in the sheet Robots."))
    for robot in apart.robots:
        for sheet in APART_ROBOT_SHEETS:
            # A hydraulic robot may have no electric joint (Atlas (old): EVIDENCE.md E27.7 point 4.2).
            if sheet == 'Joints' and any(p.robot == robot and p.computed.startswith(ACTUATORS_WHOLE)
                                         for p in apart.parts):
                continue
            if not any(item.robot == robot for item in on_sheet[sheet]):
                faults.append(Fault(where + sheet, 0, f'{robot} has no rows in the sheet {sheet}.'))
    for robot in apart.constants:
        if robot != ALL_ROBOTS and robot not in apart.robots:
            faults.append(Fault(where + 'Constants', 0, f"'{robot}' is not in the sheet Robots."))

    # Joints: each number once in its robot, modules and grade classes known, regions on the lists, module masses all
    # three or none and in order, each robot's counts those of its joint modules.
    on = where + 'Joints'
    seen = set()
    for j in apart.joints:
        what = f'{j.robot}, {j.number} {j.name}'
        if (j.robot, j.number) in seen:
            faults.append(Fault(on, j.row, f'{what}: the number {j.number} is given twice.'))
        seen.add((j.robot, j.number))
        if j.module not in ('small', 'large') or j.count < 1:
            faults.append(Fault(on, j.row, f"{what}: the module must be 'small' or 'large' and the joints at least 1."))
        if any(m is not None for m in j.module_mass):
            if None in j.module_mass:
                faults.append(Fault(on, j.row, f'{what}: give its module mass min, mode and max, or none (then its '
                                               'joint parts give it).'))
            elif not 0 < j.module_mass[0] <= j.module_mass[1] <= j.module_mass[2]:
                faults.append(Fault(on, j.row, f'{what}: the module mass min, mode and max must be in order from 0 up: '
                                               f'{j.module_mass}.'))
        if j.heat_group not in {g.group for g in apart.grades}:
            faults.append(Fault(on, j.row, f"{what}: its heat group '{j.heat_group}' is not in the sheet "
                                           'MagnetGrades.'))
        faults += region_faults(on, j.row, what, j.region, lists)
    # A robot whose joint modules are a share of its mass: every such joint its share, from 0 to 1, no module mass
    # beside it, and the shared share given. Its other joints may have their masses: its hands or grippers, outside
    # the template (which counts body joints only, EVIDENCE.md E7.4), and stated body joints in place of the template's
    # rows of their groups (the JingChu's knees, E7.5 point 2; Matthias, 2026-10-30, "Yes, build it", open point A).
    # The template is the share rows of the robots with no stated body joint, alike in all of them and adding up to 1
    # (they split one drawn total, nothing is rescaled); a robot with stated body joints has the template's rows less
    # those of exactly the groups it states.
    def outside(j) -> bool:
        return j.name.split()[0].lower() in TEMPLATE_OUTSIDE

    def key(j) -> tuple:
        return j.name, j.module

    shares_of = {}
    for robot in apart.robots:
        mine = [j for j in apart.joints if j.robot == robot]
        shared = [j for j in mine if j.share is not None]
        if not shared:
            continue
        for j in shared:
            if not 0 < j.share <= 1:
                faults.append(Fault(on, j.row, f'{robot}, {j.number} {j.name}: its share of the joint modules must be '
                                               f'above 0 and at most 1, not {j.share}.'))
            if any(m is not None for m in j.module_mass):
                faults.append(Fault(on, j.row, f'{robot}, {j.number} {j.name}: give its module mass or its share of '
                                               'the joint modules, not both.'))
        stated = [j for j in mine if j.share is None and not outside(j)]
        shares_of[robot] = (shared, stated)
        quantity = template_quantity(apart, robot, JOINT_SHARE)
        if quantity not in apart.constants.get(ALL_ROBOTS, {}):
            faults.append(Fault(where + 'Constants', 0, f"'{quantity}' is missing (for {ALL_ROBOTS}); {robot}'s "
                                                        'joints are shares of it.'))
    # The templates, by what their rows average (type 2's on legs and on wheels, E9.7 point 7): each alike within itself.
    templates = {robot: shared for robot, (shared, stated) in shares_of.items() if not stated}
    for robot, shared in templates.items():
        if abs(sum(j.share for j in shared) - 1) > PROBABILITY_TOLERANCE:
            faults.append(Fault(on, 0, f'{robot}: its shares of the joint modules add up to '
                                       f'{sum(j.share for j in shared):g}, not to 1.'))
    by_template: dict = {}
    for robot, shared in templates.items():
        by_template.setdefault(template_of(shared[0]), []).append(robot)
    firsts = {label: robots[0] for label, robots in by_template.items()}
    for robot, shared in templates.items():
        first = firsts[template_of(shared[0])]
        template = {key(j): j for j in templates[first]}
        rows = {key(j): j.share for j in shared}
        if robot != first and (set(rows) != set(template)
                               or any(abs(rows[k] - template[k].share) > PROBABILITY_TOLERANCE for k in rows)):
            faults.append(Fault(on, 0, f'{robot}: its shares of the joint modules are not those of {first}; the robots '
                                       'whose joints are all shares split them alike (the template).'))
    for robot, (shared, stated) in shares_of.items():
        if not stated:
            continue
        mine = [j for j in apart.joints if j.robot == robot]
        first = firsts.get(template_of(shared[0]))
        template = {key(j): j for j in templates.get(first, [])}
        if first is None:
            faults.append(Fault(on, 0, f'{robot}: {len(shared)} of its {len(mine)} joints have a share of the joint '
                                       'modules, but no robot of the file has all its joints as shares (the template '
                                       'its shares come from).'))
            continue
        rows = {key(j): j.share for j in shared}
        if any(k not in template or abs(share - template[k].share) > PROBABILITY_TOLERANCE
               for k, share in rows.items()):
            faults.append(Fault(on, 0, f"{robot}: its shares of the joint modules are not the template's ({first}) "
                                       'for the groups it keeps.'))
            continue
        left = {(j.heat_group, j.region) for k, j in template.items() if k not in rows}
        given = {(j.heat_group, j.region) for j in stated}
        if left != given:
            faults.append(Fault(on, 0, f"{robot}: it leaves out the template's joints of "
                                       f"{', '.join(' in '.join(g) for g in sorted(left)) or 'no group'}, but states "
                                       f"joints of {', '.join(' in '.join(g) for g in sorted(given))}: they must be the same groups, "
                                       'or its shares and stated joints do not make up its joints.'))
    for robot in apart.robots:
        modules = {p.name: p for p in apart.parts if p.robot == robot and p.name.startswith('Joint module, ')}
        for size in ('small', 'large'):
            module = modules.get(f'Joint module, {size}')
            joints = sum(j.count for j in apart.joints if j.robot == robot and j.module == size)
            if (module is None and joints) or (module is not None and module.count != joints):
                faults.append(Fault(on, 0, f'{robot}: {joints} {size} joints in the sheet Joints, but '
                                           f"{'no' if module is None else int(module.count)} {size} joint modules in "
                                           'the sheet Parts.'))

    # The magnets' grade classes by heat group: known classes, each once in its group, probabilities from 0 to 1 adding
    # up to 1, labels known, every group used by a joint.
    on = where + 'MagnetGrades'
    by_group: dict = {}
    for g in apart.grades:
        faults += label_faults(on, g.row, f'{g.group}, {g.klass}', g.label)
        if g.klass not in MAGNET_CLASSES:
            faults.append(Fault(on, g.row, f"{g.group}: the magnet grade class '{g.klass}' is not one of "
                                           f"{', '.join(MAGNET_CLASSES)}."))
        if g.klass in {x.klass for x in by_group.get(g.group, [])}:
            faults.append(Fault(on, g.row, f"{g.group}: the grade class '{g.klass}' is given twice."))
        if g.probability is None or not 0 <= g.probability <= 1:
            faults.append(Fault(on, g.row, f'{g.group}, {g.klass}: the probability must be from 0 to 1, not '
                                           f'{g.probability}.'))
        by_group.setdefault(g.group, []).append(g)
    used = {j.heat_group for j in apart.joints}
    for group, members in by_group.items():
        total = sum(g.probability for g in members if g.probability is not None)
        if abs(total - 1) > PROBABILITY_TOLERANCE:
            faults.append(Fault(on, members[0].row, f'{group}: its probabilities add up to {total:g}, not to 1.'))
        if group not in used:
            faults.append(Fault(on, members[0].row, f"the heat group '{group}' is the heat group of no joint."))

    # The joint module part by part.
    on = where + 'JointParts'
    items_with_shares = {s.item for s in apart.shares}
    for c in apart.joint_parts:
        faults += label_faults(on, c.row, c.name, c.label)
        if c.grams is None or c.grams <= 0:
            faults.append(Fault(on, c.row, f'{c.name}: give its weighed grams.'))
        faults += bounds_faults(on, c.row, f'{c.name}, the joints not weighed', c.spread, 'E' in c.label)
        if c.factor[0] is not None and c.factor[0] < 1:
            faults.append(Fault(on, c.row, f"{c.name}: the large joint's factor may not fall below 1, as a large "
                                           f"joint's part is not lighter than the small one's: {c.factor[0]}."))
        else:
            faults += bounds_faults(on, c.row, f"{c.name}, the large joint's factor", c.factor, 'E' in c.label,
                                    floor=1.0)
        if c.material:
            faults += material_fault(on, c.row, c.name, c.material)
        elif c.name not in items_with_shares:
            faults.append(Fault(on, c.row, f"'{c.name}': give its one material, or its shares in the sheet Shares."))

    # The other parts, the boards and the sensors.
    remainders: dict = {}
    for p in apart.parts + apart.boards + apart.sensors:
        on = where + p.sheet
        what = f'{p.robot}, {p.name}'
        faults += label_faults(on, p.row, what, p.label)
        faults += region_faults(on, p.row, what, p.region, lists)
        # A sensor's number drawn (E31 point 3): no number in its row, its constant NUMBER_OF + its name instead.
        drawn = p.sheet == 'Sensors' and NUMBER_OF + p.name in apart.constants.get(p.robot, {})
        if p.either:
            # Its number written 'A or B' (E38 point 2): two numbers or more, each whole from 0 up, one from 1 up (a
            # robot of that option holds the sensor); never with a constant to draw it from as well.
            if drawn:
                faults.append(Fault(on, p.row, f"{what}: its number written 'A or B' and its '{NUMBER_OF}{p.name}' "
                                               'among its constants: give one.'))
            if len(p.either) < 2 or any(v is None or v < 0 or v != int(v) for v in p.either) or max(
                    v or 0 for v in p.either) < 1:
                faults.append(Fault(on, p.row, f"{what}: a number in the robot written 'A or B' must name two whole "
                                               'numbers or more from 0 up, one of them from 1 up.'))
        elif p.count is None and p.sheet == 'Sensors' and not drawn:
            faults.append(Fault(on, p.row, f"{what}: no number in the robot, and no '{NUMBER_OF}{p.name}' among its "
                                           'constants to draw it from.'))
        elif p.count is not None and drawn:
            faults.append(Fault(on, p.row, f"{what}: give its number in the robot or its '{NUMBER_OF}{p.name}' among "
                                           'its constants, not both.'))
        elif p.count is None and not drawn or p.count is not None and (p.count < 1 or p.count != int(p.count)):
            faults.append(Fault(on, p.row, f'{what}: the number in the robot must be a whole number from 1 up.'))
        if p.computed.startswith(ROBOT_REMAINDER):
            remainders.setdefault(p.robot, []).append(p)
        if None in p.bounds and (p.computed or p.sheet == 'Sensors' and p.name in {e[1] for e in apart.elements}):
            pass   # computed, a remainder, or a sensor known by its elements only (the encoders)
        else:
            faults += bounds_faults(on, p.row, what, p.bounds, p.label == 'E')
        if p.sheet == 'Parts':
            if p.material:
                faults += material_fault(on, p.row, what, p.material)
            elif not p.computed and p.name not in items_with_shares:
                faults.append(Fault(on, p.row, f"'{what}': give its one material, its shares in the sheet Shares, or "
                                               'what it is computed from.'))
        if p.sheet == 'Boards' and not p.category:
            faults.append(Fault(on, p.row, f'{what}: name the car board category its metals come from.'))
    for robot in apart.robots:
        found = remainders.get(robot, [])
        if len(found) != 1:
            faults.append(Fault(where + 'Parts', 0, f'{robot}: exactly one part takes the remainder of the robot, not '
                                                    f"{len(found)}: {', '.join(p.name for p in found)}."))

    # The shares: one remainder per part, in order, never below zero, an estimate wide enough; every part named
    # exists; every material on the lists.
    on = where + 'Shares'
    names = {c.name for c in apart.joint_parts} | {p.name for p in apart.parts}
    groups: dict = {}
    for s in apart.shares:
        groups.setdefault(s.item, []).append(s)
        faults += label_faults(on, s.row, s.item, s.label)
        faults += material_fault(on, s.row, f'{s.item}, {s.material}', s.material)
    for item, members in groups.items():
        if item not in names:
            faults.append(Fault(on, members[0].row, f"'{item}' is not a component of JointParts nor a part of Parts."))
            continue
        found = shares_faults(members, on, item)
        faults += found
        if not found:
            for s in members:
                if not s.remainder:
                    faults += bounds_faults(on, s.row, f'{item}, {s.material}', s.share, s.label == 'E', ceiling=1.0)

    # The sensor elements; the constants, the shared ones once for all robots and each robot's own.
    on = where + 'SensorElements'
    sensors = {p.name for p in apart.sensors}
    for row, sensor, car_type, units in apart.elements:
        if sensor not in sensors:
            faults.append(Fault(on, row, f"'{sensor}' is not a sensor of the sheet Sensors."))
        if not car_type or units is None or units < 1 or units != int(units):
            faults.append(Fault(on, row, f'{sensor}: name the car sensor type and its units, a whole number from 1.'))
    on = where + 'Constants'
    shared = apart.constants.get(ALL_ROBOTS, {})
    for quantity in APART_SHARED_CONSTANTS:
        if quantity not in shared:
            faults.append(Fault(on, 0, f"'{quantity}' is missing (for {ALL_ROBOTS}); the stage that draws the file "
                                       'needs it.'))
    # The capacitors of a driver board are counted: whole numbers from 1 up, drawn whole by 02 (E38 point 4); the large
    # capacitors of a joint's driver board from 0 up (a driver with ceramic capacitors only), those of a capacitor board
    # from 1 up (E51).
    for quantity, least in ((CAPACITORS, 1), (LARGE_CAPACITORS, 0), (BOARD_CAPACITORS, 1)):
        if quantity in shared and any(v is None or v < least or v != int(v) for v in shared[quantity][1]):
            faults.append(Fault(on, shared[quantity][0], f"'{quantity}': its min, mode and max must be whole numbers "
                                                         f'from {least} up, not {shared[quantity][1]}.'))
    # The shares of a kind of large capacitor leave its organic rest above zero at their maxima (E51): no normalising.
    for kind, whats in CAPACITOR_SHARES.items():
        names = [capacitor_share(kind, what) for what in whats]
        if all(n in shared for n in names):
            highest = sum(shared[n][1][2] or 0 for n in names)
            if highest >= 1:
                faults.append(Fault(on, shared[names[0]][0], f"the shares of a '{kind}' reach {highest:g} at their "
                                                             'maxima: nothing is left for its organic rest.'))
    if BOARD_GLASS in shared and BOARD_BROMINE in shared:   # the epoxy, their remainder, above zero in every draw
        highest = (shared[BOARD_GLASS][1][2] or 0) + (shared[BOARD_BROMINE][1][2] or 0)
        if highest >= 1:
            faults.append(Fault(on, shared[BOARD_GLASS][0], f"'{BOARD_GLASS}' and '{BOARD_BROMINE}' reach "
                                                            f'{highest:g} at their maxima: nothing is left for the '
                                                            'epoxy, their remainder.'))
    for robot in apart.robots:
        own = apart.constants.get(robot, {})
        for quantity in APART_ROBOT_CONSTANTS:
            if quantity not in own:
                faults.append(Fault(on, 0, f"{robot}: '{quantity}' is missing; the stage that draws the file needs "
                                           'it.'))
        cables = [q for q in CABLE_LENGTHS if q in own]
        if len(cables) != 1:
            faults.append(Fault(on, 0, f"{robot}: give one cable length, '{CABLE_FOUR}' or '{CABLE_ETHERNET}', not "
                                       f"{len(cables)}."))
        elif cables[0] == CABLE_ETHERNET and ETHERNET_CS not in shared:
            faults.append(Fault(on, 0, f"{robot}: its cables hold an Ethernet line, but '{ETHERNET_CS}' (for "
                                       f'{ALL_ROBOTS}) is missing.'))
        given = [q for q in BATTERY_CONSTANTS if q in own]
        if len(given) == 1:
            faults.append(Fault(on, 0, f"{robot}: give its {' and '.join(BATTERY_CONSTANTS).lower()} both, or "
                                       f"neither (its energy then '{ENERGY_PER_KG}'), not only its "
                                       f'{given[0].lower()}.'))
        elif not given and template_quantity(apart, robot, ENERGY_PER_KG) not in shared:
            faults.append(Fault(on, 0, f"{robot}: no battery voltage and capacity, and no "
                                       f"'{template_quantity(apart, robot, ENERGY_PER_KG)}' (for {ALL_ROBOTS})."))
        parts = [p for p in apart.parts if p.robot == robot]
        pack = [p for p in parts if p.name == 'Battery pack' and None in p.bounds]
        if pack and any(p.computed.startswith(PACK_REMAINDER) for p in parts):
            faults.append(Fault(on, 0, f"{robot}: its battery pack has no mass, so its housing is {CELLS_SHARE} "
                                       "(EVIDENCE.md E20), not the pack's remainder."))
        for p in parts:
            named = share_quantity(p.computed)
            if p.computed.startswith(CELLS_SHARE) and named not in shared:
                faults.append(Fault(on, 0, f"{robot}: {p.name} is {CELLS_SHARE}, but '{named or HOUSING_SHARE}' (for "
                                           f'{ALL_ROBOTS}) is missing.'))
        for p in parts:
            named = share_quantity(p.computed) or SHELL_SHARE
            if p.computed.startswith(ROBOT_SHARE) and named not in shared:
                faults.append(Fault(on, 0, f"{robot}: {p.name} is a share of its mass, but '{named}' (for "
                                           f'{ALL_ROBOTS}) is missing.'))
        # A robot on wheels drives on at least one wheel, and its lift column and its lift motor come together: a
        # column without its motor, or a motor without its column, is a block written wrongly (EVIDENCE.md E9.7 point 7).
        words = {j.name.split()[0].lower() for j in apart.joints if j.robot == robot}
        if on_wheels(apart, robot) and 'wheel' not in words:
            faults.append(Fault(where + 'Joints', 0, f'{robot}: it has a joint of a wheeled base, but no drive wheel '
                                                     '(a joint named "Wheel …").'))
        column = any(PART_KIND.get(p.kind) == 'lift' for p in parts)
        motor = any(JOINT_KIND.get(word) == 'lift' for word in words)
        if column and not motor:
            faults.append(Fault(where + 'Parts', 0, f'{robot}: it has a lift column, but no lift motor in the sheet '
                                                    'Joints.'))
        elif motor and not column:
            faults.append(Fault(where + 'Joints', 0, f'{robot}: it has a lift motor, but no lift column in the sheet '
                                                     'Parts.'))
        faults += hydraulic_faults(apart, robot, where)
    faults += taken_apart_faults(apart, where)
    for robot, given in apart.constants.items():
        for quantity, (row, values, _, label, _) in given.items():
            faults += label_faults(on, row, f'{robot}, {quantity}', label)
            # A sensor's drawn number is cut at one, a stated limit: its row says the robot holds it (E38 point 2).
            faults += bounds_faults(on, row, f'{robot}, {quantity}', values, label == 'E',
                                    floor=1.0 if quantity.startswith(NUMBER_OF) else None)
            # The capacitors its maker counts on one of its capacitor boards (E51): of a capacitor board of the
            # robot, whole numbers from 1 up.
            if quantity.startswith(CAPACITORS_ON):
                board = quantity[len(CAPACITORS_ON):]
                if not any(b.robot == robot and b.name == board and is_capacitor_board(b.name) for b in apart.boards):
                    faults.append(Fault(on, row, f"{robot}, '{quantity}': no capacitor board '{board}' of the robot in "
                                                 'the sheet Boards.'))
                if any(v is None or v < 1 or v != int(v) for v in values):
                    faults.append(Fault(on, row, f"{robot}, '{quantity}': its min, mode and max must be whole numbers "
                                                 f'from 1 up, not {values}.'))
            # A robot's own count of large capacitors on each joint driver board when teardown proves it (E54 A1;
            # e.g., 0 on Unitree G1 / G1+ ceramic-only driver boards): whole numbers from 0 up.
            if robot != ALL_ROBOTS and quantity == LARGE_CAPACITORS:
                if any(v is None or v < 0 or v != int(v) for v in values):
                    faults.append(Fault(on, row, f"{robot}, '{quantity}': its min, mode and max must be whole numbers "
                                                 f'from 0 up, not {values}.'))
            # A sensor's drawn number (E31 point 3): of a sensor of the robot, whole numbers from 1 up, never 0 (a
            # robot with cameras holds one at least).
            if quantity.startswith(NUMBER_OF):
                sensor = quantity[len(NUMBER_OF):]
                if not any(s.robot == robot and s.name == sensor for s in apart.sensors):
                    faults.append(Fault(on, row, f"{robot}, '{quantity}': no sensor '{sensor}' of the robot in the "
                                                 'sheet Sensors.'))
                if any(v is None or v < 1 or v != int(v) for v in values):
                    faults.append(Fault(on, row, f"{robot}, '{quantity}': its min, mode and max must be whole numbers "
                                                 f'from 1 up, not {values}.'))
    return faults


def place_of(name: str) -> str:
    """The place of a hydraulic row, the last words of its name after its last comma ('Servo valves, hips': 'hips')."""
    return name.rsplit(', ', 1)[1] if ', ' in name else ''


def hydraulic_faults(apart: PartsTakenApart, robot: str, where: str) -> list[Fault]:
    """A hydraulic robot's rows (EVIDENCE.md E27.7): each place's actuators with the one row that takes their
    remainder, their bodies, and each body with its actuators; the actuators at their lightest room for the heaviest
    of what sits in them (the other rows of their place: their valves, at the most the board mass per cm2 times their
    boards' largest area), so that the body never falls below zero; the oil with its volume (the robot's) and its
    density (the file's)."""
    faults, on = [], where + 'Parts'
    parts = [p for p in apart.parts if p.robot == robot]
    wholes = {place_of(p.name): p for p in parts if p.computed.startswith(ACTUATORS_WHOLE)}
    bodies = {place_of(p.name): p for p in parts if p.computed.startswith(ACTUATOR_REST)}
    for place, body in bodies.items():
        if place not in wholes:
            faults.append(Fault(on, body.row, f"{robot}, {body.name}: no row of the actuators of its place whose "
                                              f"remainder it is (computed from '{ACTUATORS_WHOLE}…')."))
    shared = apart.constants.get(ALL_ROBOTS, {})
    g_per_cm2 = shared.get(APART_SHARED_CONSTANTS[0], (0, (None, None, None)))[1][2] or 0
    for place, whole in wholes.items():
        if place not in bodies:
            faults.append(Fault(on, whole.row, f"{robot}, {whole.name}: no row takes their remainder (computed from "
                                               f"'{ACTUATOR_REST}…')."))
        inside = sum((p.bounds[2] or 0) * p.count for p in parts
                     if place_of(p.name) == place and p is not whole and p is not bodies.get(place)
                     and None not in p.bounds)
        inside += sum((b.bounds[2] or 0) * b.count * g_per_cm2 / 1000 for b in apart.boards
                      if b.robot == robot and place_of(b.name) == place and None not in b.bounds)
        if None in whole.bounds or whole.bounds[0] * whole.count < inside:
            faults.append(Fault(on, whole.row, f'{robot}, {whole.name}: at their lightest they hold less than the '
                                               f'heaviest of their valves and boards ({inside:g} kg), so that their '
                                               'bodies would fall below zero.'))
    own = apart.constants.get(robot, {})
    for p in parts:
        if p.computed.startswith(OIL_FROM):
            if OIL_VOLUME not in own:
                faults.append(Fault(where + 'Constants', 0, f"{robot}: its {p.name} is {OIL_FROM}, but its "
                                                            f"'{OIL_VOLUME}' is missing."))
            if OIL_DENSITY not in shared:
                faults.append(Fault(where + 'Constants', 0, f"{robot}: its {p.name} needs '{OIL_DENSITY}' (for "
                                                            f'{ALL_ROBOTS}), which is missing.'))
    return faults


# Local self-contained RAWCLICMaterials reference workbook (`data.rawclic_materials`, Dec 2026) and public USGS
# reference data (`data.element_reference`, `data.usgs_commodities`), replacing former iCloud sibling dependencies
# (R2 / R4 / R8, 2026-12-11; CLAUDE.md §6).
RAWCLIC_SHEETS = ('PCBElectronics', 'PCBArchetypes', 'SensorMapping', 'PermanentMagnets', 'GBD_Parameters',
                  'CableTypes', 'SemiconductorUpstream')
BOARD_METALS = ('Cu', 'Au', 'Ag', 'Pd', 'Sn', 'Ni', 'Ta', 'Al', 'Zn', 'Fe', 'Pb', 'Ba', 'Sb', 'Br', 'Si', 'P')


def sibling_rows(path: str, sheet: str) -> list[dict]:
    """The rows of a reference workbook sheet as dicts by heading; read only."""
    book = load_workbook(path, read_only=True, data_only=True)
    rows = list(book[sheet].iter_rows(values_only=True))
    book.close()
    header = [text(h) for h in rows[0]]
    return [dict(zip(header, r)) for r in rows[1:] if any(v is not None for v in r)]


def check_local_material_data(apart: PartsTakenApart, params: Params) -> list[Fault]:
    """Validate that the local public RAWCLICMaterials workbook (`data.rawclic_materials`), `data.element_reference`,
    and `data.usgs_commodities` hold every board class, sensor element type, and NdFeB magnet temperature class used
    by `apart`, with valid min/mode/max and Low <= High bounds (zero iCloud dependencies; R2 / R4 / R8)."""
    faults = []
    mat_path = absolute(params.data.rawclic_materials)
    on_mat = 'data.rawclic_materials'
    if not os.path.exists(mat_path):
        faults.append(Fault(on_mat, 0, f'{on_mat} names {params.data.rawclic_materials}, which is not there.'))
        sheets_data = {}
    else:
        sheets_data = {}
        for sheet in RAWCLIC_SHEETS:
            try:
                sheets_data[sheet] = sibling_rows(mat_path, sheet)
            except KeyError:
                faults.append(Fault(on_mat, 0, f"{on_mat}: {os.path.basename(mat_path)} has no sheet '{sheet}'."))

    pcb_cats = {}
    if 'PCBElectronics' in sheets_data:
        for idx_r, r in enumerate(sheets_data['PCBElectronics'], start=2):
            cat = text(r.get('Category'))
            if cat:
                pcb_cats[cat] = r
            for el in BOARD_METALS:
                lo, hi = number(r.get(f'{el}_Low_wtPct')), number(r.get(f'{el}_High_wtPct'))
                if lo is not None and hi is not None and (lo < 0 or lo > hi):
                    faults.append(Fault('PCBElectronics', idx_r, f"{cat}, {el}: Low ({lo}) > High ({hi}) or < 0."))

    if 'PCBArchetypes' in sheets_data:
        archetypes = {}
        for idx_r, r in enumerate(sheets_data['PCBArchetypes'], start=2):
            bc = text(r.get('BoardClass'))
            if not bc:
                continue
            archetypes[bc] = r
            for col in ('RAWCLIC_Category_1', 'RAWCLIC_Category_2'):
                cat = text(r.get(col))
                if cat and pcb_cats and cat not in pcb_cats:
                    faults.append(Fault('PCBArchetypes', idx_r, f"{bc}: category '{cat}' is not in PCBElectronics."))
            lo, mo, hi = (number(r.get(k)) for k in ('ArealMass_Min_g_cm2', 'ArealMass_Mode_g_cm2',
                                                     'ArealMass_Max_g_cm2'))
            if None in (lo, mo, hi) or not 0 < lo <= mo <= hi:
                faults.append(Fault('PCBArchetypes', idx_r, f'{bc}: invalid areal mass ({lo}, {mo}, {hi}).'))
        for b in apart.boards:
            if b.category not in archetypes:
                faults.append(Fault('Boards', b.row, f"{b.robot}, {b.name}: the board category '{b.category}' is "
                                                     f'not in PCBArchetypes of {os.path.basename(mat_path)}.'))

    if 'SensorMapping' in sheets_data:
        smap = {}
        for idx_r, r in enumerate(sheets_data['SensorMapping'], start=2):
            st = text(r.get('SensorType'))
            if not st:
                continue
            smap[st] = r
            cat = text(r.get('RAWCLIC_Category'))
            if pcb_cats and cat not in pcb_cats:
                faults.append(Fault('SensorMapping', idx_r, f"{st}: category '{cat}' is not in PCBElectronics."))
            lo, mo, hi = (number(r.get(k)) for k in ('Mass_Min_g', 'Mass_Mode_g', 'Mass_Max_g'))
            if None in (lo, mo, hi) or not 0 < lo <= mo <= hi:
                faults.append(Fault('SensorMapping', idx_r, f'{st}: invalid mass ({lo}, {mo}, {hi}).'))
        for row, sensor, car_type, _ in apart.elements:
            if car_type not in smap:
                faults.append(Fault('SensorElements', row, f"{sensor}: the sensor type '{car_type}' is not in "
                                                           f'SensorMapping of {os.path.basename(mat_path)}.'))

    if 'PermanentMagnets' in sheets_data:
        classes = {text(r.get('TempClass')) for r in sheets_data['PermanentMagnets']}
        missing: dict = {}
        for g in apart.grades:
            if g.klass not in classes and (g.probability or 0) > 0:
                missing.setdefault(g.klass, []).append(g)
        where = os.path.basename(mat_path)
        for klass, grades in missing.items():
            used_by = ', '.join(g.group for g in grades)
            faults.append(Fault('MagnetGrades', grades[0].row, f"the magnet grade class '{klass}' is not in {where}; "
                                                               f'drawn by {used_by}.'))
        for p in apart.parts:
            if p.material == MAGNET_MATERIAL and p.grade:
                for g_alt in alternatives(p.grade):
                    if g_alt not in classes:
                        faults.append(Fault('Parts', p.row, f"{p.robot}, {p.name}: the magnet grade class '{g_alt}' "
                                                            f'is not in {where}.'))
        for s in apart.shares:
            if s.material == MAGNET_MATERIAL and s.grade:
                for g_alt in alternatives(s.grade):
                    if g_alt not in classes:
                        faults.append(Fault('Shares', s.row, f"{s.item}: the magnet grade class '{g_alt}' is not in "
                                                             f'{where}.'))

    if 'GBD_Parameters' in sheets_data:
        for idx_r, r in enumerate(sheets_data['GBD_Parameters'], start=2):
            lo, mo, hi = (number(r.get(k)) for k in ('Min', 'Mode', 'Max'))
            if None in (lo, mo, hi) or not lo <= mo <= hi:
                faults.append(Fault('GBD_Parameters', idx_r, f"{r.get('Parameter')}: invalid bounds ({lo}, {mo}, {hi})."))

    ref_path = absolute(params.data.element_reference)
    if not os.path.exists(ref_path):
        faults.append(Fault('data.element_reference', 0, f'data.element_reference names {params.data.element_reference}, '
                                                         'which is not there.'))
    else:
        try:
            ref_rows = sibling_rows(ref_path, 'ElementReference')
            if not ref_rows:
                faults.append(Fault('data.element_reference', 0, 'ElementReference sheet is empty.'))
        except KeyError:
            faults.append(Fault('data.element_reference', 0, "element_reference.xlsx has no sheet 'ElementReference'."))

    usgs_path = absolute(params.data.usgs_commodities)
    if not os.path.exists(usgs_path):
        faults.append(Fault('data.usgs_commodities', 0, f'data.usgs_commodities names {params.data.usgs_commodities}, '
                                                        'which is not there.'))
    return faults


# Backwards-compatible alias for tests/callers importing check_sibling_data.
check_sibling_data = check_local_material_data


# The steels of RAWCLICVehicleTractionMotor's element workbook (`data.traction_motor_steels`), read where they lie:
# its electrical steels M19 and M27 and its stainless steel Type 304 (EVIDENCE.md E5.18), each grade a row of minima
# and a row of maxima, mass shares, the element written BALANCE its remainder (iron).
STEEL_SHEETS = ('ElectricalSteel', 'CastFeSteel')
BALANCE = 'balance'
# The materials whose parts follow a grade's recipe and need one (EVIDENCE.md E5.18, E5.19): since E19 (Matthias,
# 2026-11-02, "Yes, agree E19") the steels, the titanium alloy, brass and the battery's nickel, each a material of its
# own; every other material has none.
GRADED = ('Steel', 'Stainless steel', 'Electrical steel', 'Titanium alloy', 'Brass', 'Nickel')
# A part of magnets on the sheet Parts (outside the joints) may name its grade class (MAGNET_CLASSES) where its source
# states its grade, as the RP1's N52 magnets in its covers (Matthias, 2026-10-29, "Yes, build them", point 4); a joint's
# magnets take the class their heat group draws (sheet MagnetGrades).
MAGNET_MATERIAL = 'NdFeB magnets'
CELL_MATERIAL = BATTERY   # the material of battery cells, which may name their cells' recipe


def stated_magnet_classes(apart: PartsTakenApart) -> set:
    """The grade classes the parts of magnets of the sheet Parts name in their column Grade, and those the shares of a
    part of Parts name (a hydraulic power unit's motor, Neo1's actuators' small motors: EVIDENCE.md E27.7), each of 'A
    or B'."""
    parts = {p.name for p in apart.parts}
    named = [p.grade for p in apart.parts if p.material == MAGNET_MATERIAL and p.grade]
    named += [s.grade for s in apart.shares if s.material == MAGNET_MATERIAL and s.grade and s.item in parts]
    return {klass for grade in named for klass in alternatives(grade)}


def sibling_steels(path: str) -> dict:
    """The steel grades of the sibling's element workbook: grade -> ({element: (min, max)}, its remainder element).
    Read only; an element missing its min or max is given as None there (check_grades reports it)."""
    steels: dict = {}
    for sheet in STEEL_SHEETS:
        for row in sibling_rows(path, sheet):
            grade, which = text(row.get('Grade')), text(row.get('Range')).lower()
            elements, remainder = steels.setdefault(grade, ({}, ''))
            for element, value in row.items():
                if element in ('Grade', 'Range') or value is None:
                    continue
                if text(value).lower() == BALANCE:
                    steels[grade] = (elements, element)
                    continue
                low, high = elements.get(element, (None, None))
                elements[element] = (number(value), high) if which == 'min' else (low, number(value))
    return steels


def check_grades(apart: PartsTakenApart, recipes: ElementRecipes, params: Params) -> list[Fault]:
    """Whether every grade the parts file names can be drawn: a part or component of steel, stainless steel, electrical
    steel, titanium, brass or nickel has a grade; a part of magnets on Parts/Shares may name its grade class; battery
    cells may name a cell recipe; every alloy grade ('A or B': each) is a recipe in local element_recipes.xlsx."""
    faults = []
    known = {i.recipe for i in recipes.items}
    rows = ([('JointParts', c.row, c.name, c.material, c.grade) for c in apart.joint_parts]
            + [('Parts', p.row, f'{p.robot}, {p.name}', p.material, p.grade) for p in apart.parts]
            + [('Shares', s.row, f'{s.item}, {s.material}', s.material, s.grade) for s in apart.shares])
    parts = {p.name for p in apart.parts}
    for sheet, row, what, material, grade in rows:
        materials = alternatives(material)
        if material == MAGNET_MATERIAL and grade:
            of_a_part = sheet == 'Parts' or (sheet == 'Shares' and what.rsplit(', ', 1)[0] in parts)
            if not of_a_part or any(g not in MAGNET_CLASSES for g in alternatives(grade)):
                classes = ', '.join(MAGNET_CLASSES)
                faults.append(Fault(sheet, row, f"{what}: a grade of magnets is a grade class ({classes}), on the "
                                                "sheet Parts or in the shares of a part of it only; in a joint its heat "
                                                f"group's, not '{grade}'."))
            continue
        if material == CELL_MATERIAL and grade:
            if sheet != 'Parts' or grade not in {c.recipe for c in recipes.cells.values()}:
                faults.append(Fault(sheet, row, f"{what}: battery cells may name the recipe of cells of the sheet "
                                                f"Cells, on the sheet Parts only, not '{grade}'."))
            continue
        if any(m in GRADED for m in materials) and not grade:
            faults.append(Fault(sheet, row, f"{what}: give its grade, whose element recipe its {material.lower()} "
                                            'follows (EVIDENCE.md E5.18).'))
        elif grade and not any(m in GRADED for m in materials):
            faults.append(Fault(sheet, row, f"{what}: the grade '{grade}' is for {', '.join(GRADED).lower()}, not "
                                            f"for '{material or 'its shares'}'."))
        for g in alternatives(grade):
            if g not in known:
                faults.append(Fault(sheet, row, f"{what}: the grade '{g}' is not a recipe of "
                                                f'{os.path.basename(params.data.element_recipes)}.'))
    for recipe in BOARD_REST_RECIPES:   # the rest of the boards (point 3b)
        if recipe not in known:
            faults.append(Fault('data.element_recipes', 0, f"the recipe '{recipe}' of the boards' rest is not in "
                                                           f'{os.path.basename(params.data.element_recipes)}.'))
    return faults


def check_encoder_joint_consistency(apart: PartsTakenApart) -> list[Fault]:
    """Cross-check every non-template robot's encoder count against its electric actuator count (B10: catches
    stale template joints_stated mismatches such as PAL REEM-C 136/30 and AgiBot X2 Ultra 60/31)."""
    faults = []
    where = apart.source + ': Sensors'
    for robot in apart.robots:
        r_joints = [j for j in apart.joints if j.robot == robot]
        if not r_joints or any(j.share is not None for j in r_joints):
            continue
        enc_rows = [s for s in apart.sensors if s.robot == robot and s.name == 'Encoder' and s.count is not None]
        if not enc_rows:
            continue
        encoders = sum(int(s.count) for s in enc_rows)
        rotary_n = sum(j.count for j in r_joints)
        r_parts = [p for p in apart.parts if p.robot == robot]
        extra_act = sum(int(p.count) for p in r_parts if p.count is not None and (
            p.name.startswith('Linear actuator') or p.name == 'Hand coreless motors and tendons'))
        total_act = rotary_n + extra_act
        if extra_act == 0:
            if encoders != 2 * rotary_n:
                faults.append(Fault(where, enc_rows[0].row,
                                    f'{robot}: {encoders} encoders for {rotary_n} electric joints (expected '
                                    f'{2 * rotary_n}, 2 per joint).'))
        else:
            ratio = encoders / max(total_act, 1)
            if not 1.0 <= ratio <= 2.5:
                faults.append(Fault(where, enc_rows[0].row,
                                    f'{robot}: {encoders} encoders for {total_act} actuators (ratio {ratio:.2f} '
                                    'outside [1.0, 2.5]).'))
    return faults


def check_register_pta_mass(register: list, aparts: dict, params: Params, tolerance_kg: float = 0.5) -> list[Fault]:
    """Cross-check every taken-apart robot's register mode mass against the mean of its versions' 'Robot mass, with
    battery' mode across all parts_taken_apart.xlsx files (R1 / B10)."""
    faults = []
    where = os.path.basename(params.data.register) + ': ' + REGISTER_SHEET
    pta_modes = {}
    for apart in aparts.values():
        for robot, own in apart.constants.items():
            if robot != ALL_ROBOTS and 'Robot mass, with battery' in own:
                pta_modes[robot] = own['Robot mass, with battery'][1][1]
    for r in register:
        if not r.taken_apart or None in r.mass:
            continue
        vers = versions(r.taken_apart)
        found = [pta_modes[v] for v in vers if v in pta_modes]
        if not found:
            continue
        mean_pta = sum(found) / len(found)
        if abs(r.mass[1] - mean_pta) > tolerance_kg:
            faults.append(Fault(where, r.row,
                                f'{r.number} {r.name}: register mass mode ({r.mass[1]:g} kg) differs from '
                                f'parts_taken_apart.xlsx mean ({mean_pta:g} kg) by more than {tolerance_kg:g} kg.'))
    return faults


# ------------------------------------------------------------------------------------------------------
# The register of every known humanoid robot (data/researched/humanoid_register.xlsx)
# ------------------------------------------------------------------------------------------------------
# Built by tools/make_humanoid_register.py from the humanoid.guide catalogue and Matthias's decisions of 2026-10-28
# (documentation/claude/EVIDENCE.md E4 to E4.11): every robot once, with at most two robot types.

REGISTER_SHEET = 'Robots'
REGISTER_HEADINGS = ['Number', 'Robot', 'Maker', 'Country', 'Status', 'Height (cm)', 'Mass (kg), stated',
                     'Mass min (kg)', 'Mass mode (kg)', 'Mass max (kg)', 'Mass basis', 'Types', 'Form', 'Entry',
                     'Taken apart as', 'Decided in', 'Source', 'Commercial tier', 'Fleet prior weight']
COMMERCIAL_TIERS = ('commercial', 'early_commercial', 'prototype', 'heavy_wheeled_gt200kg', 'excluded_fleet',
                    'not_in_run')
# How a robot moves, as read (EVIDENCE.md E4.1 to E4.10); the last six are the forms of robots not assigned, or one
# moving by its arms (HELIOS) or a ball (Mirokaï).
REGISTER_FORMS = ('legs', 'wheels', 'legs or wheels', 'no wheels named', 'not stated', 'an upper body', 'two arms',
                  'two arms and a torso', 'an arm', 'four arms, no legs', 'a ball')
# The entry of a robot without types says why: left out ("not assigned: an upper body only"), or a second entry of
# one robot ("the same robot as 3", counted once as entry 3: "No double counting use just 1").
NOT_ASSIGNED = 'not assigned: '
SAME_ROBOT = 'the same robot as '
MOST_TYPES = 2   # "Double assignment means 1 robot can be two types" (Matthias, 2026-10-28)

# The sheet of one robot type's robots (Matthias, 2026-10-29: "There has to be an excel sheet where all the robots of
# the different types are fully listed. For now it has to be just all for type 1."): 'Type 1' and so on, with every
# heading of the sheet Robots and one more, what 02's run does with each robot.
TYPE_SHEET = 'Type {}'
IN_RUN = 'In the run'
TYPE_SHEET_HEADINGS = REGISTER_HEADINGS + [IN_RUN]
# What a sheet Type n says of a robot in 02's run (tools/make_humanoid_register.py writes the same): drawn with its own
# rows, in the parts file of one of its types (since 2026-10-30 a robot of types 3 or 4 also from type 1's or 2's file,
# EVIDENCE.md E11.7 point 5), or not drawn (no mass stated: a robot without a mass is not in the evaluation, in every
# sheet, E10.1 point 4), or not drawn as its type is drawn from the workbook, none of its robots taken apart yet, or not
# drawn as it is not yet taken apart, its type drawn from the workbook until every robot of the type with a mass is
# (2026-10-30, "Yes, build C", Q2 and Q4).
IN_RUN_OWN = 'drawn: its own parts'
IN_RUN_NOT = 'not drawn: no mass stated'
IN_RUN_WORKBOOK = 'not drawn: its type drawn from the workbook, none of its robots taken apart yet'
IN_RUN_LATER = 'not drawn: not yet taken apart'
# An outlier of the setting composition.outliers, in every sheet of its types, also where it is taken apart (Matthias,
# 2026-11-04: "Ok it is neo. It should be out. Mark it as outlier."; EVIDENCE.md E30 point 2).
IN_RUN_OUTLIER = 'not drawn: an outlier'


def drawn_part_by_part(sheet: list) -> bool:
    """Whether a robot type is drawn part by part: some robot of its sheet Type n is drawn with its own parts, in the
    parts file of one of its types (EVIDENCE.md E11.7 point 4: types 3 and 4 also over their robots of types 1's and 2's
    files). 01 and 02 both decide by it."""
    return any(r.in_run == IN_RUN_OWN for r in sheet)


@dataclass
class RegisterRobot:
    """One robot of the register."""

    row: int                 # its row in its sheet (Robots, or Type 1)
    number: int              # its number: the catalogue's order of reading, 350 on for the robots added
    name: str
    maker: str
    mass: tuple              # (min, mode, max) kg, or (None, None, None) where no mass is stated
    types: tuple             # its robot types, the leading one first; () where the entry says why there are none
    types_text: str          # the cell as written, for the faults
    form: str
    entry: str
    taken_apart: str         # its name in its type's parts file, where it is taken apart ('; ' between versions)
    cells: tuple = ()        # every cell of its row under REGISTER_HEADINGS, as read (a type's sheet against Robots)
    in_run: str = ''         # in a robot type's sheet: what 02's run does with it; '' in the sheet Robots
    commercial_tier: str = ''        # commercial, early_commercial, prototype, heavy_wheeled_gt200kg, excluded_fleet, not_in_run
    fleet_prior_weight: float | None = None   # Dirichlet fleet-average prior weight in [0, 1]


def read_robots(path: str, name: str, headings: list) -> list[RegisterRobot]:
    """The robots of one sheet of the register, `name`, whose first row must be `headings`; never writes to it. A
    missing file, sheet or heading stops the reading (WorkbookError), as with the other files 01 reads."""
    if not os.path.exists(path):
        raise WorkbookError(f'{path}: the register is not there.')
    book = load_workbook(path, data_only=True)
    if name not in book.sheetnames:
        raise WorkbookError(f"{path}: no sheet '{name}'. Its sheets are: {', '.join(book.sheetnames)}.")
    sheet = book[name]
    found = [text(cell.value) for cell in sheet[1]][:len(headings)]
    if found != headings:
        raise WorkbookError(f"{path}, sheet '{name}': the first row must be {headings}, not {found}.")
    at = {heading: k for k, heading in enumerate(headings)}
    robots = []
    for cells in sheet.iter_rows(min_row=2):
        v = [cell.value for cell in cells] + [None] * len(headings)
        if all(x is None for x in v[:len(headings)]):
            continue
        written = text(v[at['Types']])
        types = tuple(int(t) if t.isdigit() else t for t in (piece.strip() for piece in written.split(',')) if t)
        mass = tuple(number(v[at[h]]) for h in ('Mass min (kg)', 'Mass mode (kg)', 'Mass max (kg)'))
        robots.append(RegisterRobot(row=cells[0].row, number=int(number(v[at['Number']]) or 0),
                                    name=text(v[at['Robot']]), maker=text(v[at['Maker']]), mass=mass, types=types,
                                    types_text=written, form=text(v[at['Form']]), entry=text(v[at['Entry']]),
                                    taken_apart=text(v[at['Taken apart as']]),
                                    cells=tuple(v[:len(REGISTER_HEADINGS)]),
                                    in_run=text(v[at[IN_RUN]]) if IN_RUN in at else '',
                                    commercial_tier=text(v[at['Commercial tier']]) if 'Commercial tier' in at else '',
                                    fleet_prior_weight=(number(v[at['Fleet prior weight']])
                                                        if 'Fleet prior weight' in at else None)))
    return robots


def read_register(path: str) -> list[RegisterRobot]:
    """Read the register's sheet Robots: every known humanoid robot."""
    return read_robots(path, REGISTER_SHEET, REGISTER_HEADINGS)


def read_type_sheet(path: str, robot_type: int) -> list[RegisterRobot]:
    """Read the register's sheet of one robot type ('Type 1'): its robots, each with what 02's run does with it."""
    return read_robots(path, TYPE_SHEET.format(robot_type), TYPE_SHEET_HEADINGS)


def versions(taken_apart: str) -> list:
    """The robots of the parts file a robot of the register is drawn as: one, or several versions separated by '; '
    (the Booster K1's two batteries), each drawn as often."""
    return [name.strip() for name in taken_apart.split(';') if name.strip()]


def outlier_robots(register: list | None, params: Params) -> list:
    """The robots of the register named in the setting composition.outliers, in the register's order: listed, kept in
    the register and in their parts file, not drawn (Matthias, 2026-11-04, of the Neo1: "So kick it out of the
    statistics and just hae it mentioned or in as the outlier", "Ok it is neo. It should be out. Mark it as outlier.";
    EVIDENCE.md E30). [] where the register is not read."""
    numbers = {number for number, _ in params.composition.outliers}
    return [r for r in register or [] if r.number in numbers]


def outlier_names(outliers: list, params: Params) -> dict:
    """The robots of the parts files the outliers (outlier_robots) are taken apart as, every version of each: robot
    name -> the reason of the setting, for the marks of the robots tables and to leave them out of what is drawn."""
    reasons = dict(params.composition.outliers)
    return {name: reasons[r.number] for r in outliers for name in versions(r.taken_apart)}


def check_register(register: list, params: Params, taken_apart: dict) -> list[Fault]:
    """Whether the register holds together (EVIDENCE.md E4 to E4.11): every number once; a robot with types has one or
    two different robot types of the six and no entry, a robot without has an entry saying why (not assigned, or the
    same robot as an entry with types); every form known; every mass all three or none, in order from 0; no robot of
    type 1 below its lowest mass; every robot taken apart in the parts file of one of its types (`taken_apart`: robot
    type -> the robot names of its parts file)."""
    where = os.path.basename(params.data.register) + ': ' + REGISTER_SHEET
    lowest = params.composition.type_one_lowest_kg
    faults = []
    numbers = [r.number for r in register]
    by_number = {r.number: r for r in register}
    for r in register:
        what = f'{r.number} {r.name}'
        if numbers.count(r.number) > 1:
            faults.append(Fault(where, r.row, f'{what}: the number {r.number} is given to more than one robot.'))
        unknown = [t for t in r.types if not isinstance(t, int) or not 1 <= t <= 6]
        for t in unknown:
            faults.append(Fault(where, r.row, f"{what}: the robot type '{t}' is not one of the six."))
        if len(r.types) > MOST_TYPES:
            faults.append(Fault(where, r.row, f"{what}: at most two robot types, not '{r.types_text}'."))
        if len(set(r.types)) < len(r.types):
            faults.append(Fault(where, r.row, f"{what}: a robot type is given twice ('{r.types_text}')."))
        if r.entry == '' and not r.types:
            faults.append(Fault(where, r.row, f'{what}: no type, and no entry saying why.'))
        elif r.entry.startswith(NOT_ASSIGNED):
            if r.types:
                faults.append(Fault(where, r.row, f'{what}: a robot not assigned has no types.'))
        elif r.entry.startswith(SAME_ROBOT):
            if r.types:
                faults.append(Fault(where, r.row, f'{what}: a second entry of a robot has no types.'))
            other = r.entry[len(SAME_ROBOT):].strip()
            target = by_number.get(int(other)) if other.isdigit() else None
            if target is None:
                faults.append(Fault(where, r.row, f"{what}: '{r.entry}': there is no robot {other}."))
            elif target.entry:
                faults.append(Fault(where, r.row, f"{what}: '{r.entry}': robot {other} is itself a second entry or "
                                                  'not assigned; name the entry with the types.'))
        elif r.entry:
            faults.append(Fault(where, r.row, f"{what}: the entry '{r.entry}' is not known; it is empty, starts with "
                                              f"'{NOT_ASSIGNED}' or '{SAME_ROBOT}'."))
        if r.form not in REGISTER_FORMS:
            faults.append(Fault(where, r.row, f"{what}: the form '{r.form}' is not one of "
                                              f"{', '.join(REGISTER_FORMS)}."))
        if any(m is not None for m in r.mass):
            if None in r.mass:
                faults.append(Fault(where, r.row, f'{what}: give its mass as min, mode and max, or none.'))
            elif not 0 <= r.mass[0] <= r.mass[1] <= r.mass[2]:
                faults.append(Fault(where, r.row, f'{what}: its mass min, mode and max must be in order from 0 up: '
                                                  f'{r.mass}.'))
            elif 1 in r.types and r.mass[1] < lowest:
                faults.append(Fault(where, r.row, f'{what}: {r.mass[1]:g} kg is below robot type 1\'s lowest mass, '
                                                  f'{lowest:g} kg ("Below 15 kg not part of the type 1").'))
        if r.taken_apart:
            # One robot of a parts file, or several versions of it separated by '; ', each drawn as often; the file is
            # that of one of its robot types.
            for name in versions(r.taken_apart):
                if not any(name in taken_apart.get(t, ()) for t in r.types):
                    faults.append(Fault(where, r.row, f"{what}: '{name}' is not a robot of the parts file of its "
                                                      f"robot types ({r.types_text or 'none'})."))
        if r.commercial_tier not in COMMERCIAL_TIERS:
            faults.append(Fault(where, r.row, f"{what}: the commercial tier '{r.commercial_tier}' is not one of "
                                              f"{', '.join(COMMERCIAL_TIERS)}."))
        if r.fleet_prior_weight is None or not 0.0 <= r.fleet_prior_weight <= 1.0:
            faults.append(Fault(where, r.row, f'{what}: fleet prior weight must be in [0, 1], not '
                                              f'{r.fleet_prior_weight!r}.'))
        elif r.commercial_tier in ('excluded_fleet', 'not_in_run') and r.fleet_prior_weight != 0.0:
            faults.append(Fault(where, r.row, f"{what}: tier '{r.commercial_tier}' must have fleet prior weight 0, "
                                              f'not {r.fleet_prior_weight:g}.'))
    return faults


def check_type_sheet(register: list, listed: list, robot_type: int, params: Params, apart: set | None = None
                     ) -> list[Fault]:
    """Whether the sheet Type n of `robot_type` (`listed`) lists every robot of that type of the sheet Robots
    (`register`), leading or second type, each once and nothing else, every cell as in the sheet Robots; and whether its
    "In the run" says what 02 does with it. `apart` holds the robots of the parts files a robot of the type may stand
    in (every file read: a robot's rows stand in the file of one of its types, check_register). A robot taken apart
    (all its versions robots of those files) is drawn with its own parts; a robot without a mass is not drawn
    (IN_RUN_NOT; since 2026-10-30 also while its type is drawn from the workbook, E10.1 point 4); where none of the type
    is taken apart, the type is drawn from the workbook and each robot says so (IN_RUN_WORKBOOK); else one with a mass
    not yet taken apart is not drawn either (IN_RUN_LATER), its type drawn from the workbook until every robot with a
    mass is (2026-10-30, "Yes, build C", Q2 and Q4). An outlier of composition.outliers is not drawn, whatever else
    holds of it (IN_RUN_OUTLIER; 2026-11-04, "Mark it as outlier", EVIDENCE.md E30 point 2)."""
    where = os.path.basename(params.data.register) + ': ' + TYPE_SHEET.format(robot_type)
    of_type = {r.number: r for r in register if robot_type in r.types}
    numbers = [r.number for r in listed]
    apart = apart or set()

    def is_apart(r) -> bool:
        return bool(r.taken_apart) and all(name in apart for name in versions(r.taken_apart))

    any_apart = any(is_apart(o) for o in listed)
    outliers = {number for number, _ in params.composition.outliers}
    faults = []
    for r in listed:
        what = f'{r.number} {r.name}'
        if numbers.count(r.number) > 1:
            faults.append(Fault(where, r.row, f'{what}: listed twice.'))
        if r.number not in of_type:
            faults.append(Fault(where, r.row, f'{what}: not a robot of type {robot_type} in the sheet '
                                              f'{REGISTER_SHEET}.'))
            continue
        differ = [h for h, a, b in zip(REGISTER_HEADINGS, r.cells, of_type[r.number].cells) if a != b]
        if differ:
            faults.append(Fault(where, r.row, f"{what}: {', '.join(differ)} not as in its row "
                                              f'{of_type[r.number].row} of the sheet {REGISTER_SHEET}.'))
        if r.number in outliers:    # E30 point 2: also where it is taken apart
            want, why = IN_RUN_OUTLIER, 'an outlier is not drawn (composition.outliers, src/params_schema.py)'
        elif is_apart(r):
            want, why = IN_RUN_OWN, 'a robot taken apart is drawn with its own parts'
        elif None in r.mass:
            want, why = IN_RUN_NOT, 'a robot without a stated mass is not drawn (not in the evaluation)'
        elif not any_apart:
            want, why = IN_RUN_WORKBOOK, "none of the type's robots is taken apart, so it is drawn from the workbook"
        else:
            want, why = IN_RUN_LATER, ('a robot with a mass and no rows of its own in its type\'s parts file is not '
                                       'yet taken apart')
        if r.in_run != want:
            faults.append(Fault(where, r.row, f"{what}: '{IN_RUN}' is '{r.in_run}', but {why} ('{want}')."))
    for number, r in of_type.items():
        if number not in numbers:
            faults.append(Fault(where, 0, f'{number} {r.name}: a robot of type {robot_type} in row {r.row} of the '
                                          f'sheet {REGISTER_SHEET}, missing here.'))
    return faults


def check_outliers(register: list, params: Params) -> list[Fault]:
    """Whether every outlier of the setting composition.outliers is a robot of the register (EVIDENCE.md E30 point 3:
    the setting names the robots by their numbers; a number no robot has would leave out nothing, unnoticed)."""
    numbers = {r.number for r in register}
    where = os.path.basename(params.data.register) + ': ' + REGISTER_SHEET
    return [Fault(where, 0, f'{number}: an outlier of composition.outliers (src/params_schema.py), but no robot of the '
                            'register has this number.') for number, _ in params.composition.outliers
            if number not in numbers]


def type_sheet_numbers(path: str) -> list:
    """The robot types whose sheet "Type n" the register at `path` holds, in order."""
    book = load_workbook(path, read_only=True)
    names = book.sheetnames
    book.close()
    return sorted(int(m.group(1)) for m in (re.fullmatch(r'Type (\d+)', n) for n in names) if m)


def check_type_sheets(path: str, register: list, params: Params, apart: dict | None = None) -> list[Fault]:
    """check_type_sheet for every sheet "Type n" of the register at `path` (types 1 and 2 since 2026-10-29), each
    against the robots of its type's parts file (`apart`: robot type -> its robot names); and every robot of the sheet
    Robots taken apart listed in the sheet of one of its types (without it, its type would be drawn from the workbook
    unnoticed: a register without its sheet Type 1 stops 02, since 2026-10-29)."""
    faults, listed = [], {}
    for robot_type in type_sheet_numbers(path):
        sheet = read_type_sheet(path, robot_type)
        listed[robot_type] = {r.number for r in sheet}
        # A robot of the type taken apart in the file of any of its types (E11.7 point 4): every file's robots.
        faults += check_type_sheet(register, sheet, robot_type, params, set().union(*(apart or {}).values()))
    where = os.path.basename(params.data.register) + ': ' + REGISTER_SHEET
    for r in register:
        if r.taken_apart and not any(r.number in listed.get(t, ()) for t in r.types):
            faults.append(Fault(where, r.row, f'{r.number} {r.name}: taken apart, but no sheet of its robot types '
                                              f"({r.types_text or 'none'}) lists it."))
    return faults


def type_folder(category: Category) -> str:
    """The folder of a robot type: '1_compact_research_developer', the name of its pages without '.png'."""
    return file_name(category)[:-len('.png')]


def parts_path(params: Params, category: Category) -> str:
    """The parts file of a robot type: `data.parts_taken_apart` with the type's folder, as an absolute path."""
    return absolute(params.data.parts_taken_apart.format(folder=type_folder(category)))


def types_taken_apart(path: str) -> list:
    """The robot types of the register at `path` some of whose robots are drawn with their own parts in their sheet
    "Type n" (drawn_part_by_part): the types whose parts files are read. A robot taken apart in another of its types
    does not count (EVIDENCE.md E10.1 point 2)."""
    return [t for t in type_sheet_numbers(path) if drawn_part_by_part(read_type_sheet(path, t))]


def battery_pieces(materials: MaterialsList, battery: Material, lists: SharedLists, recipes: ElementRecipes) -> list:
    """The battery row of one robot type as cells only: its cells, and the rest of the row (the row minus the cells)
    split by the shares of the sheet Battery cells, the remainder 1 minus the others. Each piece is (shared material,
    (minimum, mode, maximum) kg, estimated, workbook name); a piece to Not allocated carries only its mode, which the
    pages add to the kilograms not allocated."""
    cells = battery_cells(materials, lists, recipes)
    rest_kg = tuple(None if k is None else k - c for k, c in zip(battery.kg, (cells[2], cells[1], cells[0])))
    rows = [b for b in lists.battery if b.robot == materials.number and b.kind == REST]
    others = [b for b in rows if not b.remainder and None not in b.share]
    pieces = [(BATTERY, cells, True, battery.family)]
    for b in rows:
        if b.remainder:
            share = tuple(1 - sum(o.share[i] for o in others) for i in (2, 1, 0))
        elif None in b.share:
            continue
        else:
            share = b.share
        kg_ = tuple(None if k is None else k * s for k, s in zip(rest_kg, share))
        pieces.append((b.name, (None, kg_[1], None) if b.name == NOT_ALLOCATED else kg_, True, battery.family))
    return pieces


def material_pieces(materials: MaterialsList, lists: SharedLists, recipes: ElementRecipes | None = None) -> list:
    """Every material of one robot as (shared material, (minimum, mode, maximum) kg, estimated, workbook name). A
    name split by the sheet Splits gives one piece per shared material, each its share of the name's kilograms:
    the minimum at the smallest share, the maximum at the largest, and the remainder 1 minus the others, so that the
    pieces add up to the name's kilograms at the mode. With the element recipes, the battery row is cells only
    (battery_pieces). Estimated pieces are marked."""
    pieces = []
    built = recipes is not None and lists.battery is not None and battery_cells(materials, lists, recipes) is not None
    for m in materials.materials:
        shared = lists.materials.get(m.family, ('',))[0]
        if built and shared == BATTERY:
            pieces += battery_pieces(materials, m, lists, recipes)
        elif shared == SPLIT and m.family in lists.splits:
            split = lists.splits[m.family]
            others = [p for p in split if not p.remainder and None not in p.share]
            for p in split:
                if p.remainder:
                    share = tuple(1 - sum(o.share[i] for o in others) for i in (2, 1, 0))
                elif None in p.share:
                    continue
                else:
                    share = p.share
                kg_ = tuple(None if k is None else k * s for k, s in zip(m.kg, share))
                pieces.append((p.shared, kg_, True, m.family))
        elif shared and shared != SPLIT:
            pieces.append((shared, m.kg, False, m.family))
    return pieces


def by_view(parts_list: PartsList, lists: SharedLists, view: str) -> dict:
    """The kg at the mode of one robot by part group (view 'group') or body region (view 'region'). A part split by
    units counts the mass of one unit for each unit in a region."""
    totals: dict = {}
    for part in parts_list.parts:
        place = lists.parts.get(part.row)
        if place is None or part.total_kg[1] is None:
            continue
        if view == 'group':
            totals[place.group] = totals.get(place.group, 0) + part.total_kg[1]
        elif place.split:
            for region, units in place.split.items():
                totals[region] = totals.get(region, 0) + units * (part.unit_kg[1] or 0)
        else:
            totals[place.region] = totals.get(place.region, 0) + part.total_kg[1]
    return totals


def by_material(materials: MaterialsList, lists: SharedLists, recipes: ElementRecipes | None = None) -> dict:
    """The kg at the mode of one robot by shared material, with the kilograms its materials leave out of its
    parts list as 'Not allocated'. With the element recipes, the battery is cells only, and the rest of its row that
    goes to Not allocated is added there (below zero where the cells weigh more than the row)."""
    totals: dict = {}
    for shared, kg_, _, _ in material_pieces(materials, lists, recipes):
        if kg_[1] is not None:
            totals[shared] = totals.get(shared, 0) + kg_[1]
    unallocated = totals.pop(NOT_ALLOCATED, 0) + (materials.unallocated_parts_kg or 0)
    if unallocated:
        totals[NOT_ALLOCATED] = unallocated
    return totals


def motors_of(parts_list: PartsList, lists: SharedLists) -> float:
    """How many electric motors the shared lists count in one robot (outside the hands)."""
    return sum(lists.parts[p.row].motors or 0 for p in parts_list.parts if p.row in lists.parts)


def category_report(number_: int, sources_dir: str) -> str | None:
    """The file name of the category's own report in the sources (e.g. '01_category_....md'), or None."""
    if not os.path.isdir(sources_dir):
        return None
    reports = sorted(name for name in os.listdir(sources_dir)
                     if name.startswith(f'{number_:02d}_category_') and name.endswith('.md'))
    return reports[0] if reports else None


def is_notional(anchor: str) -> bool:
    """Whether the workbook calls the anchor robot notional: a configuration, not a robot that exists."""
    return 'notional' in anchor.lower()


# ------------------------------------------------------------------------------------------------------
# Drawing
# ------------------------------------------------------------------------------------------------------
# Every page is laid out in inches, from the top left: an axes covers the whole figure with x from 0 to the
# width and y from 0 (top) down to the height, so a position on the page is a position in inches.

LINE = 0.19            # height of one line of 9-point text, inches
SMALL = 9              # the size of the text of tables and boxes, points
RED = '#C00000'        # faults
SUBSYSTEM = '#DCE3EE'  # the band that opens each group of parts
EDGE = '#8A8A8A'       # the edges of boxes and rows


def wrap(value: str, width: int) -> list[str]:
    """Text broken into lines of at most `width` characters; the workbook's own line breaks are kept."""
    lines = []
    for paragraph in str(value or '').split('\n'):
        lines += textwrap.wrap(paragraph.strip(), width) or ['']
    while len(lines) > 1 and not lines[-1]:
        lines.pop()
    return lines


def wrap_name(label: str, name: str, width: int) -> list[str]:
    """A label and a long file name, broken after underscores so that no line is longer than `width`
    characters and no word is cut in two ('01_category_compact_' / 'research_developer_...')."""
    lines, line = [], label
    for piece in re.findall(r'[^_]+_?', name):
        if line.strip() and len(line) + len(piece) > width:
            lines.append(line.rstrip())
            line = ''
        line += piece
    return lines + [line]


def triple(values: tuple) -> str:
    """Minimum, mode and maximum as '1.15 / 1.25 / 1.35'."""
    return ' / '.join(kg(v) for v in values)


def signed(value: float, unit: str) -> str:
    """A difference with its sign: '+2.4 kg', '-1 kg'; a share in % with one decimal, as the workbook
    writes it: '+14.9 %'."""
    shown = f'{abs(value):.1f}' if unit == '%' else kg(abs(value))
    return f"{'+' if value >= 0 else '-'}{shown} {unit}"


def by_subsystem(parts: list[Part]) -> list[tuple[str, list[Part]]]:
    """The parts grouped by subsystem, the groups in the order in which each first appears. The workbook
    does not always keep a subsystem's rows together (category 5 has 'Structure & Protection' in rows 71
    and 75 to 76); a page shows each subsystem once, with all its parts in their order in the sheet."""
    groups: dict[str, list[Part]] = {}
    for part in parts:
        groups.setdefault(part.subsystem, []).append(part)
    return list(groups.items())


def new_page(width: float, height: float):
    """A figure of the given size in inches, with one axes in which positions are inches from the top
    left."""
    figure = plt.figure(figsize=(width, height))
    axes = figure.add_axes([0, 0, 1, 1])
    axes.set_xlim(0, width)
    axes.set_ylim(height, 0)
    axes.axis('off')
    return figure, axes


def box(axes, x, y, width, height, colour='white', edge=EDGE):
    """A rectangle with its top left corner at (x, y), in inches."""
    axes.add_patch(Rectangle((x, y), width, height, facecolor=colour, edgecolor=edge, linewidth=0.8))


def write(axes, x, y, lines, size=SMALL, colour='black', weight='normal', align='left'):
    """Lines of text from (x, y) downwards; returns the y below the last line."""
    step = LINE * size / SMALL
    for line in lines:
        axes.text(x, y, line, fontsize=size, color=colour, fontweight=weight, ha=align, va='top')
        y += step
    return y


def save(figure, path: str, dpi: int) -> None:
    """Write the page and close it."""
    os.makedirs(os.path.dirname(path), exist_ok=True)
    figure.savefig(path, dpi=dpi, facecolor='white')
    plt.close(figure)


def evidence_key(axes, x, y) -> float:
    """The colour key of the evidence, as in the workbook; returns the y below it."""
    write(axes, x, y, ['Evidence, coloured as in the workbook:'], weight='normal')
    y += LINE * 1.2
    for evidence, colour in EVIDENCE_COLOUR.items():
        box(axes, x, y, 0.3, LINE * 0.8, colour)
        write(axes, x + 0.4, y, [f'{evidence}: {EVIDENCE_MEANING[evidence]}'])
        y += LINE * 1.15
    return y


# The columns of a parts list on a category page: (heading, x of the column in inches, characters per line
# before the text wraps, alignment). 'Number' is right-aligned at its x.
PART_TABLE = [
    (['Part'], 0.3, 46, 'left'),
    (['Where in the robot'], 3.7, 42, 'left'),
    (['Number'], 7.25, 0, 'right'),
    (['Mass of one, kg', 'min / mode / max'], 7.5, 0, 'left'),
    (['Mass of all, kg', 'min / mode / max'], 9.1, 0, 'left'),
    (['Main material'], 10.8, 58, 'left'),
    (['Evidence'], 15.0, 0, 'left'),
    (['Sources in the workbook'], 16.0, 30, 'left'),
]
PAGE_WIDTH = 19.0


def part_cells(part: Part) -> list[list[str]]:
    """The text of one part in the columns of PART_TABLE, already wrapped."""
    return [wrap(part.component, 46), wrap(part.location, 42), [kg(part.quantity)],
            [triple(part.unit_kg)], [triple(part.total_kg)], wrap(part.material, 58), [part.evidence],
            wrap(part.sources, 30)]


def draw_category(category: Category, parts_list: PartsList | None, report: str | None,
                  faults: list[Fault], path: str, params: Params) -> None:
    """One page per category: its definition and anchor robot, then its parts list by subsystem."""
    faulty_rows = {f.row for f in faults if f.sheet == params.data.components_sheet}
    parts = parts_list.parts if parts_list else []

    # The four boxes under the title: what the workbook writes, as it writes it.
    if parts_list and parts_list.stated_mass_kg is not None and parts_list.sum_kg[1] is not None:
        difference = parts_list.sum_kg[1] - parts_list.stated_mass_kg
        share = difference / parts_list.stated_mass_kg * 100
        mass_lines = [f'Sum of the parts: {triple(parts_list.sum_kg)} kg (min / mode / max)',
                      f'Stated mass of the anchor robot: {kg(parts_list.stated_mass_kg)} kg '
                      f'({parts_list.stated_evidence})',
                      f'Mode of the sum minus the stated mass: {signed(difference, "kg")} '
                      f'({signed(share, "%")})']
    else:
        mass_lines = ['The workbook has no sum or no stated mass for this category.']
    mass_lines += [''] + (wrap_name('Report of its own: ', report, 56) if report
                          else ['No report of its own in documentation/sources/.'])
    anchor_lines = wrap(category.anchor, 56)
    if is_notional(category.anchor):
        anchor_lines += [''] + wrap('The anchor robot is notional: a configuration the research assumes, '
                                    'not a robot that exists.', 56)
    boxes = [('Anchor robot', anchor_lines), ('Height and mass', wrap(category.height_and_mass, 56)),
             ('Joints and payload', wrap(category.joints_and_payload, 56)),
             ('Mass of the anchor robot', mass_lines)]

    # The height of the page: title, definition, boxes, the table rows, the key at the foot.
    definition = wrap(category.definition, 175)
    box_lines = max(len(lines) for _, lines in boxes) + 1
    rows = []
    for subsystem, members in by_subsystem(parts):
        rows.append(('subsystem', subsystem, 1))
        rows += [('part', part, max(len(c) for c in part_cells(part))) for part in members]
    table_height = sum(LINE * lines + 0.12 for _, _, lines in rows)
    height = 0.55 + len(definition) * LINE * 1.2 + 0.3 + box_lines * LINE + 0.5 + 2 * LINE + 0.25 \
        + table_height + 1.9
    figure, axes = new_page(PAGE_WIDTH, height)

    axes.text(0.3, 0.3, f'Category {category.number}: {category.name}', fontsize=16,
              va='top')
    y = write(axes, 0.3, 0.75, definition, size=11)

    # The four boxes.
    y += 0.25
    box_width = (PAGE_WIDTH - 0.6 - 3 * 0.2) / 4
    box_height = box_lines * LINE + 0.2
    for i, (title, lines) in enumerate(boxes):
        x = 0.3 + i * (box_width + 0.2)
        box(axes, x, y, box_width, box_height)
        write(axes, x + 0.12, y + 0.1, [title], weight='normal')
        write(axes, x + 0.12, y + 0.1 + LINE * 1.2, lines)
    y += box_height + 0.35

    # The parts list: a heading row, then a band per subsystem and a row per part, coloured by evidence.
    headings = max(len(h) for h, _, _, _ in PART_TABLE)
    box(axes, 0.2, y, PAGE_WIDTH - 0.4, headings * LINE + 0.12, '#EEEEEE')
    for heading, x, _, align in PART_TABLE:
        write(axes, x, y + 0.06, heading, weight='normal', align=align)
    y += headings * LINE + 0.12
    for kind, item, lines in rows:
        row_height = LINE * lines + 0.12
        if kind == 'subsystem':
            box(axes, 0.2, y, PAGE_WIDTH - 0.4, row_height, SUBSYSTEM)
            write(axes, 0.3, y + 0.06, [item], weight='normal')
        else:
            box(axes, 0.2, y, PAGE_WIDTH - 0.4, row_height, EVIDENCE_COLOUR.get(item.evidence, '#DDDDDD'))
            colour = RED if item.row in faulty_rows else 'black'
            for (_, x, _, align), cell in zip(PART_TABLE, part_cells(item)):
                write(axes, x, y + 0.06, cell, colour=colour, align=align)
        y += row_height

    # The foot of the page.
    y += 0.25
    own = [f for f in faults if f.sheet == params.data.components_sheet and f.row and parts_list
           and parts_list.first_row <= f.row
           <= max([parts_list.difference_row, parts_list.stated_row, parts_list.sum_row]
                  + [p.row for p in parts])]
    if own:
        y = write(axes, 0.3, y, [f'{len(own)} fault(s) in the rows of this category, drawn in red: see '
                                 'faults.png.'], colour=RED, weight='normal')
    else:
        y = write(axes, 0.3, y, ['No fault found in the rows of this category.'])
    y = evidence_key(axes, 0.3, y + 0.1)
    first = parts_list.first_row if parts_list else 0
    last = parts_list.difference_row if parts_list else 0
    write(axes, 0.3, y + 0.1, [f'Masses rounded to three decimals. Source: {params.data.workbook}, sheet '
                               f"'{params.data.taxonomy_sheet}' row {category.row} and sheet "
                               f"'{params.data.components_sheet}' rows {first} to {last}."])
    save(figure, path, params.output.dpi)


# The two tables of a shared-lists page: (heading, x of the column in inches, characters per line before the text
# wraps, alignment). The tables end at TABLE_RIGHT; the bars sit to the right of them, their names to the left of
# CHART_X.
SHARED_PART_TABLE = [
    (['Part'], 0.3, 44, 'left'),
    (['Where in the robot (workbook)'], 3.55, 38, 'left'),
    (['Units'], 6.75, 0, 'right'),
    (['kg, min / mode / max'], 6.95, 0, 'left'),
    (['Part group'], 8.55, 20, 'left'),
    (['Body region'], 10.15, 22, 'left'),
    (['Motors'], 12.6, 0, 'right'),
]
SHARED_MATERIAL_TABLE = [
    (['Material in the workbook'], 0.3, 34, 'left'),
    (['Grade'], 2.95, 38, 'left'),
    (['kg, min / mode / max'], 5.75, 0, 'left'),
    (['Evidence'], 7.5, 0, 'left'),
    (['Shared material'], 8.35, 20, 'left'),
    (['Why'], 9.85, 40, 'left'),
]
TABLE_RIGHT = 12.75
CHART_X, CHART_WIDTH = 14.75, 3.6
BAR_STEP = 0.24        # the height of one bar's row, inches
BAR = '#5B7DB1'        # the bars
GREY = '#A6A6A6'       # the part group 'Mixed', the material 'Other' and 'Not allocated', each not one thing
PLAIN_WHY = 'The name says the material.'   # the reason of an obvious placement, not repeated on the page


def bars(figure, page, page_height: float, x: float, y: float, title: str, names: list, values: dict) -> float:
    """Horizontal bars of kg at the mode, one per name of the shared list, with the value at the end of each bar;
    a name the robot has none of shows '–'. Returns the y below the chart."""
    write(page, x - 1.6, y, [title], weight='normal')
    height = BAR_STEP * len(names)
    axes = figure.add_axes([x / PAGE_WIDTH, 1 - (y + 0.3 + height) / page_height, CHART_WIDTH / PAGE_WIDTH,
                            height / page_height])
    shown = [values.get(name, 0) for name in names]
    top = max(shown + [1])
    axes.barh(range(len(names)), shown, height=0.65,
              color=[GREY if name in ('Mixed', OTHER, NOT_ALLOCATED) else BAR for name in names])
    axes.set_ylim(len(names) - 0.5, -0.5)
    axes.set_yticks(range(len(names)), names, fontsize=8.5)
    axes.set_xlim(0, top * 1.3)
    axes.set_xticks([])
    for side in ('top', 'right', 'bottom'):
        axes.spines[side].set_visible(False)
    for i, value in enumerate(shown):
        axes.text(value + top * 0.02, i, kg(value) if value else '–', va='center', fontsize=8.5)
    return y + 0.3 + height


def shared_part_cells(part: Part, place: Placement | None) -> list[list[str]]:
    """The text of one part in the columns of SHARED_PART_TABLE, already wrapped."""
    if place is None:
        group, region, motors = ['not placed'], ['not placed'], ['—']
    else:
        group = wrap(place.group, 20)
        region = wrap(', '.join(f'{r} {kg(u)}' for r, u in place.split.items()) if place.split else place.region, 22)
        motors = [kg(place.motors)]
    return [wrap(part.component, 44), wrap(part.location, 38), [kg(part.quantity)], [triple(part.total_kg)],
            group, region, motors]


def shared_material_cells(material: Material, lists: SharedLists) -> list[list[str]]:
    """The text of one material in the columns of SHARED_MATERIAL_TABLE, already wrapped."""
    shared, why, _ = lists.materials.get(material.family, ('not placed', '', 0))
    return [wrap(material.family, 34), wrap(material.grade, 38), [triple(material.kg)], [material.evidence],
            wrap(shared, 20), wrap('' if why == PLAIN_WHY else why, 40)]


def table(page, y: float, columns: list, rows: list, colours: list) -> float:
    """A table with a grey heading row and one row per entry of `rows` (its cells, already wrapped), each drawn in
    its colour of `colours`. Returns the y below it."""
    headings = max(len(h) for h, _, _, _ in columns)
    box(page, 0.2, y, TABLE_RIGHT - 0.2, headings * LINE + 0.12, '#EEEEEE')
    for heading, x, _, align in columns:
        write(page, x, y + 0.06, heading, weight='normal', align=align)
    y += headings * LINE + 0.12
    for cells, colour in zip(rows, colours):
        height = max(len(c) for c in cells) * LINE + 0.12
        box(page, 0.2, y, TABLE_RIGHT - 0.2, height)
        for (_, x, _, align), cell in zip(columns, cells):
            write(page, x, y + 0.06, cell, colour=colour, align=align)
        y += height
    return y


def draw_shared_lists(category: Category, parts_list: PartsList, materials: MaterialsList | None,
                      lists: SharedLists, faults: list[Fault], path: str, params: Params) -> None:
    """One page per robot type in the shared lists, for Matthias to verify every placement: the parts with their
    part group and body region, the materials with their shared material, and the kg at the mode by part group,
    body region and material, with the number of motors."""
    parts = parts_list.parts
    material_rows = materials.materials if materials else []
    part_rows = {p.row for p in parts}
    first = materials.first_row if materials else 0
    last = max([m.row for m in material_rows] + [materials.unallocated_row if materials else 0, first])
    own = [f for f in faults if f.part_row in part_rows
           or (f.sheet == params.data.materials_sheet and first <= f.row <= last)
           or (f.sheet.endswith(MATERIALS_SHEET) and any(f"'{m.family}'" in f.text or f.text.startswith(m.family)
                                                         for m in material_rows))]
    red_parts = {f.part_row for f in own if f.part_row}
    red_materials = {f.row for f in own if f.sheet == params.data.materials_sheet}

    part_cells = [shared_part_cells(p, lists.parts.get(p.row)) for p in parts]
    # Each material, and below a split one its pieces, each an estimate (E) with its share and its basis.
    pieces = [piece for piece in (material_pieces(materials, lists) if materials else []) if piece[2]]
    material_cells, material_colours = [], []
    for m in material_rows:
        material_cells.append(shared_material_cells(m, lists))
        material_colours.append(RED if m.row in red_materials else 'black')
        for shared, kg_, _, family in pieces:
            if family != m.family:
                continue
            piece = next(p for p in lists.splits[family] if p.shared == shared)
            share = ('the remainder: 1 minus the shares above' if piece.remainder else
                     f'{piece.share[0]:.1%} to {piece.share[2]:.1%} of it, most likely {piece.share[1]:.1%}')
            material_cells.append([[f'   → {shared}'], wrap(share, 38), [triple(kg_)], ['E'], wrap(shared, 20),
                                   wrap(piece.basis, 40)])
            material_colours.append('black')
    unallocated = materials.unallocated_parts_kg if materials else None
    if unallocated:
        material_cells.append([[NOT_ALLOCATED], wrap("The workbook's materials leave this out of the parts list",
                                                     38),
                               [f'— / {kg(unallocated)} / —'], ['Derived'], [NOT_ALLOCATED],
                               wrap('Point 10: shown as its own bar; nothing is rescaled.', 40)])

    # The notes at the foot: hands, the placements a point decided, faults.
    groups = by_view(parts_list, lists, 'group')
    notes = []
    if not groups.get('Hands'):
        notes.append('No hands of their own in the parts list: this robot type is not comparable for hands '
                     '(point 2 of SHARED_LISTS.md).')
    for p in parts:
        place = lists.parts.get(p.row)
        if place and place.why.startswith('Point'):
            notes.append(f'{p.component}: {place.why}')
    note_lines = [line for note in notes for line in wrap('• ' + note, 170)]

    rows_height = lambda cells: sum(max(len(c) for c in row) * LINE + 0.12 for row in cells)  # noqa: E731
    charts_top = BAR_STEP * (len(lists.names[PART_GROUP]) + len(lists.names[BODY_REGION])) + 0.3 * 2 + 0.35
    parts_height = max(2 * LINE + 0.12 + rows_height(part_cells), charts_top)
    materials_height = max(2 * LINE + 0.12 + rows_height(material_cells), BAR_STEP * len(lists.names[MATERIAL]) + 0.3)
    height = 1.45 + 0.35 + parts_height + 0.5 + 0.35 + materials_height + 0.5 + (len(note_lines) + 6) * LINE + 0.5
    figure, page = new_page(PAGE_WIDTH, height)

    page.text(0.3, 0.3, f'Robot type {category.number} in the shared lists: {category.name}', fontsize=16,
              va='top')
    anchor = category.anchor.splitlines()[0] if category.anchor else '—'
    y = write(page, 0.3, 0.75, [f'Anchor robot: {anchor}. Electric motors outside the hands: '
                                f'{kg(motors_of(parts_list, lists))}.',
                                'The bars are kg at the mode: the sum of the workbook\'s modes. Ranges come with the '
                                'Monte Carlo of this robot type\'s stage.'], size=11)

    # The parts, with the bars by part group and by body region beside them.
    y += 0.3
    write(page, 0.3, y, ['Parts'], size=11, weight='normal')
    y += 0.35
    bottom = table(page, y, SHARED_PART_TABLE, part_cells, [RED if p.row in red_parts else 'black' for p in parts])
    below = bars(figure, page, height, CHART_X, y, 'By part group', lists.names[PART_GROUP], groups)
    below = bars(figure, page, height, CHART_X, below + 0.3, 'By body region', lists.names[BODY_REGION],
                 by_view(parts_list, lists, 'region'))
    y = max(bottom, below) + 0.5

    # The materials, with the bars by material beside them.
    write(page, 0.3, y, ['Materials'], size=11, weight='normal')
    y += 0.35
    colours = material_colours + ['black'] * bool(unallocated)
    bottom = below = table(page, y, SHARED_MATERIAL_TABLE, material_cells, colours)
    if materials:
        below = bars(figure, page, height, CHART_X, y, 'By material', lists.names[MATERIAL],
                     by_material(materials, lists))
    y = max(bottom, below) + 0.5

    # The foot of the page.
    if own:
        y = write(page, 0.3, y, [f'{len(own)} fault(s) in the rows or placements of this robot type, drawn in red: '
                                 'see faults.png.'], colour=RED, weight='normal')
    else:
        y = write(page, 0.3, y, ['No fault found in the rows or placements of this robot type.'])
    if note_lines:
        y = write(page, 0.3, y + 0.1, ['Notes'], weight='normal')
        y = write(page, 0.3, y, note_lines)
    write(page, 0.3, y + 0.15, wrap(f'Source: {params.data.workbook}, sheets \'{params.data.components_sheet}\' rows '
                                    f'{parts_list.first_row} to {parts_list.difference_row} and '
                                    f"'{params.data.materials_sheet}' rows {first} to {last}; the placements: "
                                    f'{params.data.shared_lists}. Masses rounded to three decimals.', 190))
    save(figure, path, params.output.dpi)


# ------------------------------------------------------------------------------------------------------
# The one-view schema of a robot type
# ------------------------------------------------------------------------------------------------------
# Matthias, 2026-10-26: "I want theat one can understand the robot and its compostion and parts in one vew", "No I
# want to see it as a robot. Be more inovbative and visual", and on seeing it: "It looks better as robot, but the
# material compsotion as bar plat". On the left the robot, drawn to the anchor robot's height at the same scale on
# every page, with its parts where they sit; on the right its materials as bars, on the same kg scale on every page.

ROBOT_SCALE = 4.2      # inches of page per metre of robot height, the same on all six pages (1.85 m = 7.8 inches)
TALLEST = 1.85         # metres: the tallest robot of the research (categories 2, 5 and 6), which sets the page
PARTS_X = 6.5                      # the middle of the parts robot, inches
CHART_LEFT, CHART_RIGHT = 12.9, 17.6   # the bars of the materials, inches; their names sit to the left

# The body of the schema, in units of the robot's height: across (u, 0 in the middle, negative to the robot's
# right, which is the left of the page) and up (v, 0 at the soles, 1 at the top of the head). A schema, not the
# robot's real shape. Every shape is drawn for the left side and mirrored.
HEAD = ((0.0, 0.925), 0.065)
BLOCKS = {'neck': (-0.025, 0.025, 0.835, 0.87), 'torso': (-0.13, 0.13, 0.55, 0.84),
          'pelvis': (-0.105, 0.105, 0.465, 0.56), 'foot': (-0.115, -0.025, 0.0, 0.045)}
LIMBS = {'upper arm': ((-0.16, 0.82), (-0.175, 0.64), 0.055), 'forearm': ((-0.175, 0.64), (-0.185, 0.475), 0.048),
         'thigh': ((-0.06, 0.48), (-0.065, 0.27), 0.075), 'shin': ((-0.065, 0.27), (-0.065, 0.045), 0.062)}
HAND, HAND_RADIUS = (-0.188, 0.44), 0.032
JOINTS = {'Head': [(0.0, 0.852)], 'Torso': [(0.0, 0.56)],
          'Arms': [(-0.16, 0.81), (-0.175, 0.64), (-0.185, 0.475)],
          'Legs': [(-0.06, 0.475), (-0.065, 0.27), (-0.065, 0.05)]}
MIRRORED = {'Arms', 'Legs'}

# Where each part group is drawn inside the body, and where its label points.
PART_SPOTS = {'Joint drives': (-0.065, 0.27), 'Hands': HAND, 'Battery': (-0.08, 0.615), 'Computer': (-0.055, 0.75),
              'Sensors': (-0.04, 0.955), 'Frame': (-0.0625, 0.38), 'Shell and armour': (-0.19, 0.73),
              'Cables': (-0.105, 0.60), 'Cooling': (-0.1, 0.79), 'Screws and bearings': (-0.06, 0.475),
              'Mixed': (0.02, 0.69)}
# Where the label of each body region points: on the robot's left side, which faces the middle of the page.
REGION_SPOTS = {'Head': (0.065, 0.925), 'Arms': (0.18, 0.70), 'Hands': (0.22, 0.44), 'Torso': (0.13, 0.62),
                'Legs': (0.095, 0.20)}

# The colours of the parts robot.
SHELL, SKELETON, MOTOR = '#E9ECEF', '#495057', '#3B5BA5'
PART_COLOUR = {'Battery': '#E8B84A', 'Computer': '#2E8B57', 'Sensors': '#212529', 'Cables': '#C8742B',
               'Cooling': '#4FA3D1', 'Mixed': '#BDBDBD', 'Hands': '#9AA5B1'}
# The colour of every shared material (E19's list), the same on all six pages, chosen to look like the material.
MATERIAL_COLOUR = {'Copper': '#C8742B', 'Brass': '#C9A44C', 'Nickel': '#A7A9AC', 'Aluminium alloys': '#B8C4CE',
                   'Magnesium alloys': '#D6E2BE', 'Titanium alloy': '#9A93B8', 'Steel': '#5F6B73',
                   'Stainless steel': '#8C969E', 'Electrical steel': '#3E464C', 'NdFeB magnets': '#8E3B46',
                   'Battery cells': '#E8B84A', 'Boards and components': '#2E8B57', 'Plastics': '#EFE3C8',
                   'Fibre composites': '#2F2F2F', 'Ceramics': '#F7F7F2', 'Other': '#BDBDBD', NOT_ALLOCATED: '#FFFFFF'}


def robot_height(category: Category) -> tuple[float, str]:
    """The height the robot is drawn at, in metres, and how it was found: the anchor robot's height where the
    workbook gives one ('1.32 m | 35.0 kg'), else the middle of the category's height range ('1.73–1.85 m')."""
    found = re.search(r'(\d\.\d+)\s*m\b', category.anchor)
    if found:
        return float(found.group(1)), ''
    found = re.search(r'(\d\.\d+)\s*[–-]\s*(\d\.\d+)\s*m', category.height_and_mass)
    if found:
        low, high = float(found.group(1)), float(found.group(2))
        middle = (low + high) / 2
        return middle, (f'The workbook gives no height for the anchor robot: drawn at the middle of the '
                        f"category's height range, {kg(low)}–{kg(high)} m, so {kg(middle)} m.")
    return TALLEST, f'The workbook gives no height for this robot type: drawn at {kg(TALLEST)} m.'


def motors_by_region(parts_list: PartsList, lists: SharedLists) -> dict:
    """How many motors sit in each body region; a part split by units shares its motors like its units."""
    totals: dict = {}
    for part in parts_list.parts:
        place = lists.parts.get(part.row)
        if not place or not place.motors:
            continue
        if place.split:
            per_unit = place.motors / sum(place.split.values())
            for region, units in place.split.items():
                totals[region] = totals.get(region, 0) + units * per_unit
        else:
            totals[place.region] = totals.get(place.region, 0) + place.motors
    return totals


def bounds(rows: list) -> tuple[float, float]:
    """The sum of the minimums and the sum of the maximums of (minimum, mode, maximum) triples: the bounds of
    their total, if every one were at its minimum or every one at its maximum. Not a likely range."""
    return (sum(r[0] for r in rows if r[0] is not None), sum(r[2] for r in rows if r[2] is not None))


def spread(wanted: list, gap: float, top: float, bottom: float) -> list:
    """Positions for labels as near as possible to the `wanted` ones, at least `gap` apart and between `top` and
    `bottom`, in the order of the wanted positions."""
    order = sorted(range(len(wanted)), key=lambda i: wanted[i])
    placed = list(wanted)
    previous = top - gap
    for i in order:                                   # downwards: push each below the one above it
        placed[i] = previous = max(wanted[i], previous + gap)
    following = bottom + gap
    for i in reversed(order):                         # upwards: pull back what ran off the bottom
        placed[i] = following = min(placed[i], following - gap)
    return placed


def body_shapes(axes, cx: float, ground: float, size: float, **style) -> list:
    """The shapes of the schematic body, with its middle at `cx` and its soles at `ground` (inches), `size` inches
    tall; added to `axes` with `style`, and returned."""
    from matplotlib.patches import Circle, Polygon
    point = lambda u, v: (cx + u * size, ground - v * size)  # noqa: E731
    shapes = [Circle(point(*HEAD[0]), HEAD[1] * size, **style)]
    for name, (u0, u1, v0, v1) in BLOCKS.items():
        sides = [(u0, u1), (-u1, -u0)] if name == 'foot' else [(u0, u1)]
        for a, b in sides:
            shapes.append(Polygon([point(a, v0), point(b, v0), point(b, v1), point(a, v1)], closed=True, **style))
    for (u0, v0), (u1, v1), width in LIMBS.values():
        for sign in (1, -1):
            half = width / 2
            shapes.append(Polygon([point(sign * u0 - half, v0), point(sign * u0 + half, v0),
                                   point(sign * u1 + half, v1), point(sign * u1 - half, v1)], closed=True, **style))
    for sign in (1, -1):
        shapes.append(Circle(point(sign * HAND[0], HAND[1]), HAND_RADIUS * size, **style))
    for shape in shapes:
        axes.add_patch(shape)
    return shapes


# ------------------------------------------------------------------------------------------------------
# Robot type 1's kinds of part and where they sit (01's robot page of type 1, and 02's figures)
# ------------------------------------------------------------------------------------------------------
# Moved here from 02 on 2026-10-29 so that 01's page of robot type 1 and 02's overview figure draw the robot the same
# way, with one copy of the code (02 loads 01; 01 cannot load 02).

# The kinds of part of the figures, in the order of their legend, each with its colour: Paul Tol's discrete rainbow
# for 10 colours, as published, with the frame's and the battery's colours swapped so that the frame stands apart from
# the hip joints in aluminium (Matthias, 2026-10-27: "not bad with expection of the aluminum"; V49). Since 2026-10-30
# (the robots on wheels, EVIDENCE.md E9.4 points 1 and 2, E9.7 open point C): "Torso boards and heat sink" renamed
# "Boards and heat sinks" (a robot's computer may sit in its base), and the two kinds of a robot on wheels last, in two
# colours of the same discrete rainbow not used before, so that no two neighbours in the legend look alike; the ten
# colours unchanged. Since 2026-11-02 "Boards and computers" (EVIDENCE.md E19 point 6, "Yes, agree E19": one parts
# vocabulary, each name what the part is; the battery is the part "Battery pack", its cells the material "Battery
# cells").
KINDS = {
    'hips': ('Hip joints', '#882E72'),
    'knees': ('Knee joints', '#1965B0'),
    'ankles': ('Ankle joints', '#7BAFDE'),
    'waist': ('Waist joints', '#4EB265'),
    'arms': ('Arm joints and hands', '#CAE0AB'),
    # The head joints a kind of their own (Matthias, 2026-11-06: "Nd is in the head joint and not just in the head",
    # "Yes do it"; EVIDENCE.md E38 point 6), until then in the kind Head: in a colour of the same discrete rainbow not
    # used before, the one that stands furthest (CIE Lab) from every colour of the pages of where the elements sit.
    'headjoints': ('Head joints', '#A5170E'),
    'battery': ('Battery pack', '#72190E'),
    'boards': ('Boards and computers', '#F4A736'),
    'head': ('Head', '#E8601C'),
    'cables': ('Cables', '#DC050C'),
    'frame': ('Frame and shell', '#F7F056'),
    'base': ('Wheeled base', '#BA8DB4'),
    'lift': ('Lift column', '#42150A'),
    # The hydraulic robots' power unit, manifold, oil and hoses (Matthias, 2026-11-04, "Yes, agree E27.7", point 9.7):
    # last, in a colour of the same discrete rainbow not used before, unlike its neighbour the lift column's.
    'hydraulics': ('Hydraulic power unit, oil and hoses', '#90C987'),
}
# The kind of a part, board or sensor of a parts file, by its column "Kind (the figure's row)" (02 draws by it; one
# copy here): the short names the builders write.
PART_KIND = {'Hips': 'hips', 'Knees': 'knees', 'Waist': 'waist', 'Arms': 'arms', 'Battery pack': 'battery',
             'Boards': 'boards', 'Head': 'head', 'Cables': 'cables', 'Frame and shell': 'frame',
             'Wheeled base': 'base', 'Lift column': 'lift',
             # A hydraulic actuator in the row of its place, the ankles' too (EVIDENCE.md E27.7 point 9.7).
             'Ankles': 'ankles', 'Hydraulics': 'hydraulics',
             # A hydraulic robot's head actuators, their valves, boards and sensors: joints that move the head
             # (Matthias, 2026-11-08: "I told you head is again a joint which moves the head etc.").
             'Head joints': 'headjoints'}
# What each kind holds, in plain words, for 01's page of robot type 1.
KIND_HOLDS = {
    'hips': 'each joint a motor (copper winding, electrical steel, magnets), gears, bearings, a housing, a driver '
            'board and its sensors (encoders, temperature sensors)',
    'knees': 'made as the hip joints',
    'ankles': 'made as the hip joints',
    'waist': 'made as the hip joints',
    'arms': 'the shoulder, elbow and wrist joints, made as the hip joints; the hands or grippers',
    'battery': 'the cells, their housing with nickel strips, busbars and wires, the battery management board',
    'boards': 'the computer and power boards, their fans and heat sinks, the motion sensors',
    'headjoints': 'the joints of the head and neck, made as the hip joints',
    'head': 'the cameras, depth cameras, LiDAR, microphones and speaker, the head board',
    'cables': 'the cables (copper and insulation), their connectors, the small boards in the legs',
    'frame': 'the frame (aluminium, steel, titanium), the shell (plastics), screws, pins and bearings',
    'base': 'the wheels with their hub motors, the steering motors (each made as a joint), the casters, the sensors '
            'of the base',
    'lift': 'its motor (made as a joint), its screw and guides (steel), its profile (aluminium)',
    'hydraulics': "a hydraulic robot's power unit (its pump, motor and gearbox, its printed parts), its manifold, the "
                  'oil, the hoses',
}
# The kind of a joint, by the first word of its name in the sheet Joints: the head and neck joints in the head, the
# X1's grippers drawn as joints with the arms (2026-10-29, "Yes, build it").
JOINT_KIND = {'hip': 'hips', 'knee': 'knees', 'ankle': 'ankles', 'waist': 'waist', 'shoulder': 'arms',
              'elbow': 'arms', 'wrist': 'arms', 'gripper': 'arms', 'hand': 'arms', 'head': 'headjoints',
              'neck': 'headjoints',
              'wheel': 'base', 'steering': 'base', 'lift': 'lift'}

# ------------------------------------------------------------------------------------------------------
# How a robot is taken apart
# ------------------------------------------------------------------------------------------------------
# Matthias, 2026-11-08: "I want a detailed list of the component, so it is easy to understand and establish a
# recycling to know how to take it apart!!!", the groups in his words ("jointes with also wheel, hydrowlic", "just
# battery", "electroncs with PCB, wires and sensors", "the body, which includes screws"; "Sensor are electronics and not
# body", "Fans are parts of the electronic", "head is again a joint which moves the head"), "Also the joints the can be
# split up in smaller parts. I waht schemas for this. So that you have documented this once for all!!", "Yes do it".
# Four groups, each with its parts, in the order every page shows them: (the part, what it holds in plain words). This
# is the one list: 02 books every element of every robot to one of these parts (taken_part), 04 splits the elements in
# use by the groups and lists them by part, and 01 draws them (taken_apart_page).
GROUP_JOINTS, GROUP_BATTERY, GROUP_ELECTRONICS, GROUP_BODY = 'Joints', 'Battery', 'Electronics', 'Body'
TAKEN_APART = {
    GROUP_JOINTS: ('every joint, with the wheels, lift column and hydraulics', [
        ('Magnets', 'NdFeB magnets of all motors and hydraulic pumps'),
        ('Motor windings and steel', 'rest of the motors: windings, steel, magnet carriers'),
        ('Gears and bearings', 'gear stages, their carriers, bearings inside the joints'),
        ('Housings and other parts', 'housings, end caps and flanges; wheels, casters, lift and hands'),
        ('Hydraulics', 'actuators, valves, power unit, manifold, oil and hoses')]),
    GROUP_BATTERY: ('the battery pack', [
        ('Cells', 'the battery cells, NMC or LFP'),
        ('Housing, busbars and wires', "the pack's housing, nickel strips, busbars, wires")]),
    GROUP_ELECTRONICS: ('every board, wire and sensor, wherever it sits', [
        ('PCB', 'the computer and power boards, all fans and heat sinks'),
        ('Small PCB', 'joint drivers and their capacitors, head, battery, leg boards'),
        ('Wires', 'cables (copper, insulation) and connectors'),
        ('Sensors', 'cameras, LiDARs, encoders, all sensors; screens, modems')]),
    GROUP_BODY: ('what holds the robot together and covers it', [
        ('Frame', 'the frame: aluminium, steel, titanium, magnesium'),
        ('Shell', 'shell and covers, rubber feet, dampers, cover magnets'),
        ('Screws, pins and bearings', 'screws, pins, bearings outside the joints, inserts')]),
}
# Every part in the order of the page, and the group of each.
TAKEN_PARTS = [part for _, parts in TAKEN_APART.values() for part, _ in parts]
TAKEN_GROUP = {part: group for group, (_, parts) in TAKEN_APART.items() for part, _ in parts}
# The colour of each group on every page of 01 to 04: the U.S. Web Design System's colours of grade 60 (its system
# tokens, designsystem.digital.gov, as listed), on which white text stands out 4.5 : 1 or more by the scheme's own rule
# (a difference of 50 grades from white); of its hues those that every reader tells apart, colour-blind too
# (FigureTests' colour_blind and colour_normal, the closest pair 1.15 times their limits): the joints cyan 60v, the
# battery violet 60v, the electronics green 60v, the body gold 60. Matthias, 2026-11-13: "There are color schemas, which
# address the topic", then to the example "This is perfect". Until then Paul Tol's "bright" scheme (#4477AA, #AA3377,
# #228833, #CCBB44), on two of which a white title stood out less than 4.5 : 1.
GROUP_COLOURS = {GROUP_JOINTS: '#00687d', GROUP_BATTERY: '#783cb9', GROUP_ELECTRONICS: '#466c04', GROUP_BODY: '#6b5947'}
# The group of each kind of part (KINDS): the joints with the wheeled base, the lift column and the hydraulics; the
# battery; the boards, the head (its cameras, LiDARs, microphones, speakers and board) and the cables in the
# electronics; the frame and shell the body. What a kind holds of another group goes there by its part (taken_part):
# a joint's driver board and encoders to the electronics, a sensor's housing to the sensors.
KIND_GROUP = {'hips': GROUP_JOINTS, 'knees': GROUP_JOINTS, 'ankles': GROUP_JOINTS, 'waist': GROUP_JOINTS, 'arms': GROUP_JOINTS, 'headjoints': GROUP_JOINTS,
              'base': GROUP_JOINTS, 'lift': GROUP_JOINTS, 'hydraulics': GROUP_JOINTS, 'battery': GROUP_BATTERY, 'boards': GROUP_ELECTRONICS,
              'head': GROUP_ELECTRONICS, 'cables': GROUP_ELECTRONICS, 'frame': GROUP_BODY}
# The components of the electronics 02 books (its ELECTRONICS_COMPONENTS, E32), each with its part: a circuit board a
# PCB in the kind Boards and computers (the computer and power boards), a small PCB anywhere else.
COMPONENT_PART = {'circuit boards': None, 'cameras': 'Sensors', 'other sensors': 'Sensors', 'cables': 'Wires',
                  'connectors': 'Wires',
                  # The large capacitors (E51): on the small PCB they sit on, a joint's driver board or a capacitor board.
                  'capacitors': 'Small PCB'}
TAKEN_MAGNETS, TAKEN_CELLS = 'NdFeB magnets', 'Battery cells'   # the materials that are a part of their own
# What the kind of part alone does not say, by the name of the row (of the sheets Parts and JointParts): its words
# before a comma, a colon or a bracket, in lower case, matched whole against each pattern of its kind's group in turn.
# A row that matches none is a fault (01's check of the parts files) and stops 02: every row is placed on purpose.
TAKEN_BY_NAME = {
    GROUP_JOINTS: [(r'(digital )?hydraulic .*|servo valves|actuator bodies', 'Hydraulics'),
             (r'.* fan', 'PCB'),
             (r'motor stator|motor rotor|magnet carrier|hand coreless motors and tendons', 'Motor windings and steel'),
             (r'gear stage \d|two small bearings|linear actuator', 'Gears and bearings'),
             (r'housing|two end caps|output flange|other|knee vapour chamber and copper strip|end pieces of the arms|'
              r'fixed plastic hands|hand structure and linkage|casters|lift column', 'Housings and other parts')],
    GROUP_BATTERY: [(r'(auxiliary )?battery cells', 'Cells'), (r'battery housing', 'Housing, busbars and wires')],
    GROUP_ELECTRONICS: [(r'.* fan|.* heat sink|thermal transfer plate', 'PCB')],
    GROUP_BODY: [(r'frame|frame and shell|lower-leg links|titanium|titanium alloy parts|stainless 17-4ph shafts and crosses',
            'Frame'),
           (r'shell|shell and torso plastic parts|rubber feet and handle|sensor shield|magnets in the covers|'
            r'silicone dampers', 'Shell'),
           (r'screws|pins|pins and screws|bearings outside the actuators|brass parts|brass threaded inserts',
            'Screws, pins and bearings')],
}


def row_words(item: str) -> str:
    """The words of a row's name that place it (TAKEN_BY_NAME): before a comma, a colon or a bracket, in lower case."""
    return re.split(r'[,(:]', item, maxsplit=1)[0].strip().lower()


def taken_part(kind: str, item: str = '', material: str = '', component: str = '', sensor: bool = False) -> str:
    """The part of TAKEN_APART that kilograms of a robot belong to: `kind` its kind of part (KINDS), `item` the name of
    its row (Parts, JointParts), `material` what it is made of, `component` the component of the electronics 02 books it
    in (COMPONENT_PART), `sensor` true for a sensor's housing. A sensor, a board, a cable or a connector goes to the
    electronics wherever it sits; NdFeB magnets in the joints to the magnets, battery cells to the cells; every other row
    by its name (TAKEN_BY_NAME). Raises ValueError where the kind or the row has no part, so that nothing is placed by
    chance."""
    if kind not in KIND_GROUP:
        raise ValueError(f"the kind of part '{kind}' is in no group of how a robot is taken apart.")
    if sensor:
        return 'Sensors'
    if component:
        if component not in COMPONENT_PART:
            raise ValueError(f"the component of the electronics '{component}' has no part of how a robot is taken "
                             'apart.')
        return COMPONENT_PART[component] or ('PCB' if kind == 'boards' else 'Small PCB')
    group = KIND_GROUP[kind]
    if group == GROUP_JOINTS and material == TAKEN_MAGNETS:
        return 'Magnets'
    if group == GROUP_BATTERY and material == TAKEN_CELLS:
        return 'Cells'
    words = row_words(item)
    for pattern, part in TAKEN_BY_NAME[group]:
        if re.fullmatch(pattern, words):
            return part
    raise ValueError(f"'{item}' ({KINDS[kind][0]}): no part of how a robot is taken apart matches its name.")


# The start of what the battery pack row is computed from: the pack as a whole, its cells and its management board,
# which 02 books part by part (its cells, its housing, its board), never as itself.
PACK_WHOLE = 'its cells, its management board'
# The starts of what a part drawn with the joints is computed from (the joint modules: drawn as their joints), and of a
# part that is its sensors' elements only (the encoders): neither booked as itself by 02's parts (one copy: 02 reads
# them here).
FROM_JOINTS = ('the sum of JointParts', "the Joints' module masses", "the Joints' shares")
FROM_SENSORS = 'Sensors and SensorElements'


def taken_apart_faults(apart, where: str) -> list:
    """Every row of a parts file that 02 books, placed in a part of TAKEN_APART (taken_part), as 02 places it: each part
    of the sheet Parts by its kind, name and material (a part of the cables a wire), each component of the sheet
    JointParts (its driver board a small PCB) by its name and material in the joints, the kind of every board and sensor
    in a group. A row placed nowhere is a fault: 02 would stop at it. The rows not booked as themselves are left out: a
    part inside the joints or computed from them (drawn as their joints, FROM_JOINTS), the encoders (their elements
    only, FROM_SENSORS), the battery pack as a whole, a hydraulic actuator as weighed (booked as its valves, boards,
    sensors and body)."""
    faults = []

    def placed(sheet, row, what, **how):
        try:
            taken_part(**how)
        except ValueError as error:
            faults.append(Fault(where + sheet, row, f'{what}: {error}'))

    for p in apart.parts:
        kind = PART_KIND.get(p.kind)
        if kind is None or p.computed.startswith(FROM_JOINTS + (FROM_SENSORS, PACK_WHOLE, ACTUATORS_WHOLE)):
            continue
        placed('Parts', p.row, f'{p.robot}, {p.name}', kind=kind, item=p.name, material=p.material,
               component='cables' if kind == 'cables' else '')
    for c in apart.joint_parts:
        if c.name != 'Driver board':
            placed('JointParts', c.row, c.name, kind='hips', item=c.name, material=c.material)
    for sheet, rows in (('Boards', apart.boards), ('Sensors', apart.sensors)):
        for b in rows:
            kind = PART_KIND.get(b.kind)
            if kind is not None and kind not in KIND_GROUP:
                faults.append(Fault(where + sheet, b.row, f"{b.robot}, {b.name}: the kind of part '{b.kind}' is in no "
                                                          'group of how a robot is taken apart.'))
    return faults


def taken_apart_page():
    """The schema of how a humanoid robot is taken apart (Matthias, 2026-11-08: "I waht schemas for this. So that you
    have documented this once for all!!"): the four groups of TAKEN_APART side by side, each in its colour with what it
    is, and below it a box for each of its parts with what the part holds. Drawn from TAKEN_APART alone, so that the
    page is the list 02 and 04 use."""
    figure, axes = screen_page()
    renderer = figure.canvas.get_renderer()
    axes.text(0.4, 0.35, 'How a humanoid robot is taken apart: four groups and their parts', fontsize=SCREEN_HEADING,
              va='top')
    left, gap, pad = 0.4, 0.3, 0.12
    width = (SCREEN_PAGE[0] - 2 * left - 3 * gap) / 4
    to_inches = axes.transData.inverted()

    def fitted(x: float, y: float, text: str, room: float, size: float, colour: str, weight: str) -> float:
        # `text` at (x, y), its top left, wrapped so that it is no wider than `room` inches as drawn (measured, a line
        # shorter each try); returns the y of its foot, measured.
        chars = max(10, int(room * SCREEN_CHARS * SCREEN_TEXT / size))
        while True:
            drawn = axes.text(x, y, '\n'.join(textwrap.wrap(text, chars)), fontsize=size, color=colour,
                              fontweight=weight, va='top', ha='left', linespacing=1.3)
            box = drawn.get_window_extent(renderer)
            right, foot = to_inches.transform((box.x1, box.y0))
            if right <= x + room or chars <= 10:
                return foot
            drawn.remove()
            chars -= 1

    # Each box's title on a band, the box below lighter (screen_box's form, 2026-11-13): a group's name white on a band
    # of its colour at full strength (ink_on), its words dark on the colour BODY_SHARE as strong; a part's name dark on
    # that lighter shade, so that the parts stand below their group ("The titles are finally good, but not the subboxes
    # under joints, batteries etcs. They look more important than the titles"), its words dark on white, the colour's
    # stripe at its left.
    bottoms = []
    for k, (group, (what, parts)) in enumerate(TAKEN_APART.items()):
        x, y = left + k * (width + gap), 0.85
        colour = GROUP_COLOURS[group]
        tint = to_rgba(colour, BODY_SHARE)
        below = fitted(x + pad, y + BAND_PAD, group, width - 2 * pad, SCREEN_TITLE, ink_on(colour), 'normal')
        band = below + BAND_PAD
        # half a title's height at least between a title and its text (FigureTests' text_gap)
        foot = fitted(x + pad, band + 0.1, what, width - 2 * pad, SCREEN_TEXT, SCREEN_INK, 'normal')
        axes.add_patch(Rectangle((x, y), width, foot + 0.1 - y, facecolor=tint, edgecolor=SCREEN_INK, linewidth=0.8,
                                 zorder=0))
        axes.add_patch(Rectangle((x, y), width, band - y, facecolor=colour, edgecolor=SCREEN_INK, linewidth=0.8,
                                 zorder=0.5))
        y = foot + 0.22
        for part, holds in parts:
            below = fitted(x + pad + 0.06, y + BAND_PAD, part, width - 2 * pad - 0.06, SCREEN_TITLE, SCREEN_INK,
                           'normal')
            band = below + BAND_PAD
            foot = fitted(x + pad + 0.06, band + 0.1, holds, width - 2 * pad - 0.06, SCREEN_TEXT, SCREEN_INK,
                          'normal')
            axes.add_patch(Rectangle((x, y), width, foot + 0.1 - y, facecolor='#FFFFFF', edgecolor=SCREEN_INK,
                                     linewidth=0.8, zorder=0))
            axes.add_patch(Rectangle((x, y), width, band - y, facecolor=tint, edgecolor=SCREEN_INK, linewidth=0.8,
                                     zorder=0.5))
            axes.add_patch(Rectangle((x, y), 0.08, foot + 0.1 - y, facecolor=colour, edgecolor='none', zorder=0.6))
            y = foot + 0.18
        bottoms.append(y)
    screen_text(axes, 0.4, max(bottoms) + 0.05, 'Every element of every robot is counted in one of these parts, '
                'wherever the part sits; the stock and flow splits the elements in use by the four groups and lists '
                'them part by part.', SCREEN_PAGE[0] - 0.8)
    return figure
# The NdFeB grade classes for 150 °C and above (RAWCLICVehicleTractionMotor's sheet PermanentMagnetNdFeB): a joint
# whose heat group draws one of them in most draws is ringed red on the robot.
HOT_CLASSES = {'SH', 'UH', 'EH', 'AH'}
BODY_FILL, BODY_EDGE = '#E9ECEF', '#8A8A8A'   # the robot's body
HOT_RING = '#CC0000'                          # the ring of a hot joint
KIND_INK = '#222222'                          # the marks' lines and letters
# Where each kind sits on the robot, in the body's units (across, up), and its mark: a number for the joints, a
# letter for the other kinds, the same in the rows of 02's overview figure. The joints on both sides of the robot.
SPOTS = {'hips': [(-0.06, 0.475), (0.06, 0.475)], 'knees': [(-0.065, 0.27), (0.065, 0.27)],
         'ankles': [(-0.065, 0.06), (0.065, 0.06)], 'waist': [(0.0, 0.565)],
         'arms': [(-0.16, 0.81), (-0.175, 0.64), (-0.185, 0.475), (0.16, 0.81), (0.175, 0.64), (0.185, 0.475)],
         'battery': [(-0.07, 0.62)], 'boards': [(0.07, 0.75)], 'head': [(0.0, 0.925)], 'headjoints': [(0.0, 0.855)],
         'cables': [(0.075, 0.62)], 'frame': [(-0.07, 0.75)],
         'base': [(0.225, 0.075)], 'lift': [(0.225, 0.24)], 'hydraulics': [(0.0, 0.685)]}
MARKS = {'hips': '1', 'knees': '2', 'ankles': '3', 'waist': '4', 'arms': '5', 'headjoints': '6', 'battery': 'A',
         'boards': 'B',
         'head': 'C', 'cables': 'D', 'frame': 'E', 'base': 'F', 'lift': 'G', 'hydraulics': 'H'}
# The base on wheels drawn beside the robot's feet for a type that has robots on wheels (E9.7 point 9, open point B), in
# the body's units: the base (across from, to; up from, to), its two wheels (across; their radius), and the lift column
# above it (across from, to; up to).
BASE_BOX, BASE_WHEELS, LIFT_BOX = (0.15, 0.30, 0.02, 0.13), ((0.18, 0.27), 0.02), (0.21, 0.24, 0.32)


def group_classes(apart: PartsTakenApart, group: str) -> list:
    """A heat group's grade classes and their probabilities, in the order of the heat they stand."""
    order = list(MAGNET_CLASSES)
    return sorted(((g.klass, g.probability) for g in apart.grades if g.group == group),
                  key=lambda c: order.index(c[0]))


def hot_kinds(apart: PartsTakenApart) -> dict:
    """Kind of joint -> whether its heat group draws a grade class for 150 °C or more in most draws."""
    hot = {}
    for j in apart.joints:
        kind = JOINT_KIND.get(j.name.split()[0].lower())
        if kind:
            share = sum(p for klass, p in group_classes(apart, j.heat_group) if klass in HOT_CLASSES)
            hot[kind] = hot.get(kind, False) or share > 0.5
    return hot


def kinds_of(apart: PartsTakenApart) -> list:
    """The kinds of part a robot type taken apart has, in the order of KINDS: those of its joints and of its parts,
    boards and sensors."""
    found = {JOINT_KIND.get(j.name.split()[0].lower()) for j in apart.joints}
    found |= {PART_KIND.get(p.kind) for p in apart.parts + apart.boards + apart.sensors}
    return [k for k in KINDS if k in found]


def draw_kinds(axes, hot: dict, size: float, kinds: set | None = None) -> None:
    """The robot with its kinds of part: the schematic body, each joint group numbered where it sits on both sides (a
    red ring where its magnets are for 150 °C or more in most draws), the other kinds lettered, a short key below; the
    marks in text of `size` points. Each mark in the colour of its kind's group (GROUP_COLOURS, KIND_GROUP; since
    2026-11-13, Matthias: "Yes, both", to colouring each kind of part by its group: up to 14 colours of their own could
    not all be told apart, FigureTests' colour rules); the number or letter tells the kind. `kinds`: those the robot type has (every kind but the wheeled base and the lift
    column where not given); a type with a wheeled base or a lift column has them drawn beside the feet, a base on two
    wheels with a column above it (E9.7 point 9)."""
    kinds = set(KINDS) - {'base', 'lift', 'hydraulics'} if kinds is None else set(kinds)
    body_shapes(axes, 0.0, 0.0, 1.0, facecolor=BODY_FILL, edgecolor=BODY_EDGE, linewidth=1.0)
    if kinds & {'base', 'lift'}:
        style = dict(facecolor=BODY_FILL, edgecolor=BODY_EDGE, linewidth=1.0)
        (u0, u1, v0, v1), (wheels, radius), (l0, l1, top) = BASE_BOX, BASE_WHEELS, LIFT_BOX
        axes.add_patch(Rectangle((l0, -top), l1 - l0, top - v1, **style))
        axes.add_patch(Rectangle((u0, -v1), u1 - u0, v1 - v0, **style))
        for u in wheels:
            axes.add_patch(Circle((u, -radius), radius, **style))
    for kind, spots in SPOTS.items():
        if kind not in kinds:
            continue
        colour = GROUP_COLOURS[KIND_GROUP[kind]]           # its group's colour; the mark tells the kind
        for u, v in spots:
            at = (u, -v)
            if MARKS[kind].isdigit():
                axes.add_patch(Circle(at, 0.031, facecolor=colour, edgecolor=HOT_RING if hot.get(kind) else KIND_INK,
                                      linewidth=3.0 if hot.get(kind) else 0.8, zorder=3))
            else:
                axes.add_patch(Rectangle((u - 0.027, -v - 0.027), 0.054, 0.054, facecolor=colour, edgecolor=KIND_INK,
                                         linewidth=0.8, zorder=3))
            axes.text(*at, MARKS[kind], ha='center', va='center', fontsize=size, fontweight='bold', zorder=4,
                      color=ink_on(colour, KIND_INK))
    axes.text(-0.31, 0.09, 'Numbers: joints; letters: the\nother parts, as in the rows.\nRed ring: magnets for '
              '150 °C\nor more in most runs.', ha='left', va='top', fontsize=size, color=KIND_INK, linespacing=1.3)
    axes.set_xlim(-0.32, 0.32)
    axes.set_ylim(0.36, -1.02)
    axes.set_aspect('equal')
    axes.axis('off')


# What of a robot of type 1 rests most on estimates (E), by its rows of the parts file: its joint modules a share of
# its mass (no joint torques in its sources, E5.17 point 1), its joints' masses from their torques (E5.12 point 4),
# its joints' masses estimated with no torque stated (since 2026-11-04: Neo1's forearms, Nadia's pelvis), its
# battery's energy a share of its mass (E5.17 point 2), its mass itself (E5.17 point 6). 02's notes page words them
# (on_estimates), 01's table of robot type 1 groups its robots by the first three (the second and third as one).
ESTIMATE_KINDS = ('joint shares', 'joint torques', 'joint estimates', 'battery per kg', 'mass')


def estimate_kinds(apart: PartsTakenApart, robot: str) -> list:
    """The ESTIMATE_KINDS that hold for one robot of the parts file. A robot that carries no battery (the Phantom MK1,
    Nadia, Neo1) rests on no estimate of its battery's energy (Matthias, 2026-11-04, "Yes, fix it"; VERIFICATION.md
    V163)."""
    joints = [j for j in apart.joints if j.robot == robot]
    labels = {p.label for p in apart.parts if p.robot == robot and p.name.startswith('Joint module')}
    found = []
    if any(j.share is not None for j in joints):
        found.append('joint shares')
    elif any(None not in j.module_mass for j in joints) and labels == {'E'}:
        # Its body joints' masses estimated (no hands, grippers or base): from a stated torque, or with none stated
        # (Neo1's forearms, Nadia's pelvis; Matthias, 2026-11-04, "Yes, do the package", V166).
        body = [j for j in joints if j.name.split()[0].lower() not in TEMPLATE_OUTSIDE]
        if any(j.torque is not None for j in body):
            found.append('joint torques')
        if any(j.torque is None for j in body):
            found.append('joint estimates')
    own = apart.constants.get(robot, {})
    if BATTERY_CONSTANTS[0] not in own and has_battery(apart, robot):
        found.append('battery per kg')
    if own.get(APART_ROBOT_CONSTANTS[0], (0, None, '', '', ''))[3] == 'E':
        found.append('mass')
    return found


def material_rows(materials: MaterialsList, lists: SharedLists, recipes: ElementRecipes | None = None) -> dict:
    """The (minimum, mode, maximum) of each material of one robot, gathered by shared material, with the pieces of
    a split name and, with the element recipes, of the battery as cells only. Not allocated has no bounds and is left
    out."""
    rows: dict = {}
    for shared, kg_, _, _ in material_pieces(materials, lists, recipes):
        if shared != NOT_ALLOCATED:
            rows.setdefault(shared, []).append(kg_)
    return rows


def battery_note(materials: MaterialsList, lists: SharedLists, recipes: ElementRecipes) -> str:
    """What a robot page says about its battery as cells only: how its cells were counted, and where the rest of the
    workbook's battery row goes."""
    battery = battery_row_of(materials, lists)
    builds = [b for b in lists.battery if b.robot == materials.number and b.kind == BUILD and b.name in recipes.cells]
    cells = battery_cells(materials, lists, recipes)
    names = sorted({b.name for b in builds})
    how = ("counted from the packs' voltage and capacity" if all(b.series for b in builds) else
           "counted from the packs' energy (no voltage or capacity found)")
    rest = battery.kg[1] - cells[1]
    places = [b.name for b in lists.battery if b.robot == materials.number and b.kind == REST]
    where = places[0] if len(places) == 1 else ', '.join(places[:-1]) + ' and ' + places[-1]
    rest_text = (f"The rest of the workbook's '{battery.family}' ({kg(battery.kg[1])} kg), {kg(rest)} kg at the mode, "
                 f'goes to {where}.' if rest >= 0 else
                 f"The workbook's '{battery.family}' ({kg(battery.kg[1])} kg) is {kg(-rest)} kg less than the cells at "
                 f"the mode; the difference comes out of {where}.")
    ways = f"{len(builds)} way{'s' * (len(builds) != 1)}"
    return (f"{BATTERY} (dotted): cells only, an estimate (E), {how}: {ways} to build the packs, from "
            f"{'; '.join(names)} (the bar is the middle one, the line the lightest to the heaviest; EVIDENCE.md E1.7j "
            f'and E1.7k). {rest_text}')


def draw_robot(category: Category, parts_list: PartsList, materials: MaterialsList | None, lists: SharedLists,
               path: str, params: Params, scale_kg: float | None = None, recipes: ElementRecipes | None = None) -> None:
    """The one-view schema of a robot type: its parts where they sit, as a robot, and what it is made of, as bars.
    `scale_kg` is the end of the kg axis, the same for all six robots; without it the robot's own largest bound. With
    the element recipes, the battery is drawn as cells only (sheet Battery cells of the shared lists)."""
    from matplotlib.patches import Circle, Rectangle as Box
    height_m, height_note = robot_height(category)
    size = height_m * ROBOT_SCALE
    groups = by_view(parts_list, lists, 'group')
    regions = by_view(parts_list, lists, 'region')
    motors = motors_by_region(parts_list, lists)
    made_of = by_material(materials, lists, recipes) if materials else {}
    total = parts_list.sum_kg[1] or 0
    built = bool(materials and recipes and lists.battery is not None and battery_cells(materials, lists, recipes))

    notes = [f'kg at the mode. Bounds: every part, or every material, at its minimum or at its maximum; the likely '
             f'range comes with the Monte Carlo of this robot type\'s stage.',
             'The bars show how much of each material the robot holds, not where it sits: the workbook does not link '
             'its parts to its materials. All six pages use the same kg scale.',
             'A schema: the shapes are not the robot\'s real shape. Its height is drawn to scale, the same on all six '
             'pages.']
    if height_note:
        notes.append(height_note)
    if not groups.get('Hands'):
        notes.append('No hands of their own in the parts list: not comparable for hands (point 2 of '
                     'SHARED_LISTS.md).')
    if is_notional(category.anchor):
        notes.append('The anchor robot is notional: a configuration the research assumes, not a robot that exists.')
    estimated = {piece[0]: piece[3] for piece in (material_pieces(materials, lists) if materials else []) if piece[2]}
    if estimated:
        notes.append(f"{', '.join(estimated)} (dotted): an estimate (E), the workbook's "
                     f"'{', '.join(sorted(set(estimated.values())))}' split by the shares of the sheet Splits (point 9 "
                     'of SHARED_LISTS.md).')
    if built:
        notes.append(battery_note(materials, lists, recipes))
    elif recipes and materials and any(b.robot == materials.number and b.kind == KEPT for b in lists.battery or []):
        notes.append(f"{BATTERY}: the workbook's row, already cells only; kept as it is (EVIDENCE.md E1.7d).")
    # Which bars hold an estimate: wholly (every piece of the bar) or in part (the rest of a battery row added to a
    # material the workbook also gives).
    pieces = material_pieces(materials, lists, recipes) if materials else []
    flags = {}
    for shared, _, guessed, _ in pieces:
        flags.setdefault(shared, set()).add(guessed)
    dotted = {name: (', estimate (E)' if marks == {True} else ', partly an estimate (E)')
              for name, marks in flags.items() if True in marks and name != NOT_ALLOCATED}
    note_lines = [line for note in notes for line in wrap('• ' + note, 190)]

    top = 1.75
    ground = top + TALLEST * ROBOT_SCALE + 0.15
    height = ground + 0.75 + (len(note_lines) + 2) * LINE + 0.5
    figure, page = new_page(PAGE_WIDTH, height)
    point = lambda cx, u, v: (cx + u * size, ground - v * size)  # noqa: E731

    # The heading: the robot, its mass and its motors.
    page.text(0.3, 0.3, f'How robot type {category.number} is built: {category.name}', fontsize=16,
              va='top')
    anchor = category.anchor.splitlines()[0] if category.anchor else '—'
    low, high = bounds([p.total_kg for p in parts_list.parts])
    stated = (f'Stated mass {kg(parts_list.stated_mass_kg)} kg ({parts_list.stated_evidence}). '
              if parts_list.stated_mass_kg is not None else '')
    write(page, 0.3, 0.75, [f'Anchor robot: {anchor}, {kg(height_m)} m tall. {stated}Its parts add up to '
                            f'{kg(total)} kg (bounds {kg(low)}–{kg(high)} kg).',
                            f'Electric motors outside the hands: {kg(sum(motors.values()))}.'], size=11)
    write(page, PARTS_X, top - 0.5, ['Its parts, where they sit'], size=12, weight='normal', align='center')
    write(page, (CHART_LEFT + CHART_RIGHT) / 2, top - 0.5, ['What it is made of'], size=12, weight='normal',
          align='center')

    # The parts robot: its outline is the shell, the dark lines its frame, and the parts drawn where they sit.
    body_shapes(page, PARTS_X, ground, size, facecolor=SHELL, edgecolor='#6C757D', linewidth=1.2)
    at = lambda u, v: point(PARTS_X, u, v)  # noqa: E731
    skeleton = [((0, 0.47), (0, 0.84)), ((-0.16, 0.82), (0.16, 0.82)), ((-0.06, 0.48), (0.06, 0.48))]
    for (u0, v0), (u1, v1), _ in LIMBS.values():
        skeleton += [((u0, v0), (u1, v1)), ((-u0, v0), (-u1, v1))]
    if groups.get('Frame'):
        for (u0, v0), (u1, v1) in skeleton:
            page.plot(*zip(at(u0, v0), at(u1, v1)), color=SKELETON, linewidth=2.2, solid_capstyle='round')
    if groups.get('Cables'):
        route = [(-0.055, 0.73), (-0.105, 0.70), (-0.105, 0.52), (-0.075, 0.47), (-0.08, 0.28)]
        page.plot(*zip(*[at(u, v) for u, v in route]), color=PART_COLOUR['Cables'], linewidth=1.6)
    for group, (u0, u1, v0, v1) in (('Battery', (-0.08, 0.08, 0.58, 0.65)), ('Computer', (-0.055, 0.055, 0.725, 0.775)),
                                    ('Mixed', (0.0, 0.05, 0.67, 0.71))):
        if groups.get(group):
            (x0, y1), (x1, y0) = at(u0, v0), at(u1, v1)
            page.add_patch(Box((x0, y0), x1 - x0, y1 - y0, facecolor=PART_COLOUR[group], edgecolor='black',
                               linewidth=0.6))
    if groups.get('Sensors'):
        (x0, y1), (x1, y0) = at(-0.045, 0.945), at(0.045, 0.965)
        page.add_patch(Box((x0, y0), x1 - x0, y1 - y0, facecolor=PART_COLOUR['Sensors']))
        for sign in (1, -1):
            page.add_patch(Circle(at(sign * 0.025, 0.915), 0.009 * size, facecolor=PART_COLOUR['Sensors']))
    if groups.get('Cooling'):
        page.add_patch(Circle(at(-0.1, 0.79), 0.017 * size, facecolor=PART_COLOUR['Cooling'], edgecolor='black',
                              linewidth=0.6))
    if groups.get('Hands'):
        for sign in (1, -1):
            page.add_patch(Circle(at(sign * HAND[0], HAND[1]), HAND_RADIUS * size, facecolor=PART_COLOUR['Hands'],
                                  edgecolor='black', linewidth=0.8))
    # Motors: a dot on each joint of a region the workbook places motors in, a ring on the other joints where the
    # workbook places motors in several regions without saying how many sit where.
    spread_motors = motors.get('Whole body', 0)
    for region, joints in JOINTS.items():
        for u, v in joints + ([(-u, v) for u, v in joints] if region in MIRRORED else []):
            if motors.get(region):
                page.add_patch(Circle(at(u, v), 0.016 * size, facecolor=MOTOR, edgecolor='white', linewidth=0.8))
            elif spread_motors:
                page.add_patch(Circle(at(u, v), 0.016 * size, facecolor='white', edgecolor=MOTOR, linewidth=1.4))

    # The labels of the part groups, to the left, each pointing at where its parts sit.
    shown = [g for g in lists.names[PART_GROUP] if groups.get(g)]
    wanted = [at(*PART_SPOTS.get(g, (0, 0.5)))[1] - 0.2 for g in shown]
    ys = spread(wanted, 0.62, top + 0.1, ground - 0.5)
    for group, y in zip(shown, ys):
        members = [p for p in parts_list.parts if lists.parts.get(p.row) and lists.parts[p.row].group == group]
        low, high = bounds([p.total_kg for p in members])
        detail = f'{len(members)} part{"s" * (len(members) > 1)}'
        if group == 'Joint drives':
            detail += f', {kg(sum(motors.values()))} motors'
        colour = PART_COLOUR.get(group, SKELETON if group == 'Frame' else MOTOR if group == 'Joint drives'
                                 else '#6C757D')
        page.add_patch(Box((0.3, y), 0.12, 0.38, facecolor=colour, edgecolor='none'))
        write(page, 0.5, y, [f'{group}: {kg(groups[group])} kg'], weight='normal')
        write(page, 0.5, y + LINE, [f'{detail}; bounds {kg(low)}–{kg(high)} kg'])
        target = at(*PART_SPOTS.get(group, (0, 0.5)))
        page.plot([3.75, target[0]], [y + 0.18, target[1]], color='#8A8A8A', linewidth=0.6, linestyle='--')

    # The labels of the body regions, in the middle, pointing at the robot's left side, above the box of what is
    # spread over the whole body.
    label_x = PARTS_X + 0.25 * TALLEST * ROBOT_SCALE
    whole_lines = []
    if regions.get('Whole body'):
        # What this robot places over the whole body, in the order of the part groups.
        spread_out = {lists.parts[p.row].group for p in parts_list.parts if p.row in lists.parts
                      and 'Whole body' in ([lists.parts[p.row].region] + list(lists.parts[p.row].split))}
        what = [g.lower() for g in lists.names[PART_GROUP] if g in spread_out and g != 'Joint drives']
        if any(lists.parts[p.row].group == 'Joint drives' and not lists.parts[p.row].motors
               and lists.parts[p.row].region == 'Whole body' for p in parts_list.parts if p.row in lists.parts):
            what.append('gearboxes')
        if spread_motors:
            what.append(f'{kg(spread_motors)} motors the workbook places in several regions without saying how many '
                        'sit where (rings)')
        listed = what[0] if len(what) == 1 else ', '.join(what[:-1]) + ', and ' + what[-1] if what else ''
        whole_lines = [f'Spread over the whole body: {kg(regions["Whole body"])} kg'] + wrap(listed, 34)
    whole_y = ground - 0.35 - len(whole_lines) * LINE
    shown = [r for r in ('Head', 'Arms', 'Hands', 'Torso', 'Legs') if regions.get(r)]
    wanted = [at(*REGION_SPOTS[r])[1] - 0.2 for r in shown]
    ys = spread(wanted, 0.55, top + 0.1, whole_y - 0.6)
    for region, y in zip(shown, ys):
        count = motors.get(region, 0)
        motor_line = (f'{kg(count)} motor{"s" * (count != 1)}' if count else
                      'its motors are inside, not counted' if region == 'Hands' else 'no motors')
        write(page, label_x, y, [f'{region}: {kg(regions[region])} kg'], weight='normal')
        write(page, label_x, y + LINE, [motor_line])
        target = at(*REGION_SPOTS[region])
        page.plot([label_x - 0.08, target[0]], [y + 0.18, target[1]], color='#8A8A8A', linewidth=0.6,
                  linestyle='--')
    if whole_lines:
        write(page, label_x, whole_y, whole_lines[:1], weight='normal')
        write(page, label_x, whole_y + LINE, whole_lines[1:])

    # What it is made of: one bar per shared material, in the order of the sheet Lists and on the same kg scale on
    # all six pages (Matthias, 2026-10-26: "the material compsotion as bar plat"); the line on a bar runs from the
    # sum of its minimums to the sum of its maximums; 'Not allocated' hatched.
    names = lists.names[MATERIAL]
    rows = material_rows(materials, lists, recipes) if materials else {}
    whole = sum(made_of.values()) or 1
    chart_top, chart_bottom = top + 0.15, ground - 0.55
    axes = figure.add_axes([CHART_LEFT / PAGE_WIDTH, 1 - chart_bottom / height,
                            (CHART_RIGHT - CHART_LEFT) / PAGE_WIDTH, (chart_bottom - chart_top) / height])
    values = [made_of.get(name, 0) for name in names]
    drawn = axes.barh(range(len(names)), values, height=0.62, linewidth=0.5, edgecolor='#6C757D',
                      color=[MATERIAL_COLOUR.get(name, '#BDBDBD') for name in names])
    scale = scale_kg or max([bounds(r)[1] for r in rows.values()] + values + [1])
    for i, name in enumerate(names):
        if name == NOT_ALLOCATED:
            drawn[i].set_hatch('///')
        elif name in dotted:
            drawn[i].set_hatch('..')
        end = values[i]
        if rows.get(name):
            low, high = bounds(rows[name])
            axes.plot([low, high], [i, i], color='black', linewidth=1)
            for at_kg in (low, high):
                axes.plot([at_kg, at_kg], [i - 0.15, i + 0.15], color='black', linewidth=1)
            end = max(end, high)
        shown = f'{kg(values[i])} kg ({values[i] / whole:.0%})' + dotted.get(name, '')
        axes.text(end + scale * 0.02, i, shown if values[i] else '–', va='center', fontsize=9)
    axes.set_ylim(len(names) - 0.5, -0.5)
    axes.set_yticks(range(len(names)), names, fontsize=9.5)
    axes.set_xlim(0, scale * 1.3)
    axes.tick_params(axis='x', labelsize=9)
    axes.set_xlabel('kg at the mode; the line: from all minimums to all maximums (bounds)', fontsize=9)
    for side in ('top', 'right'):
        axes.spines[side].set_visible(False)
    write(page, (CHART_LEFT + CHART_RIGHT) / 2, ground + 0.12,
          [f'In all: {kg(whole)} kg, its materials and what they leave out of its parts list.'], align='center')

    # The ground, the height of the tallest robot type (so that the scale shows), the notes.
    page.plot([PARTS_X - 0.3 * size, PARTS_X + 0.3 * size], [ground, ground], color='black', linewidth=1)
    tallest = ground - TALLEST * ROBOT_SCALE
    page.plot([PARTS_X - 2.2, PARTS_X + 2.2], [tallest, tallest], color='#B0B0B0', linewidth=0.8, linestyle=':')
    write(page, PARTS_X, tallest - 0.24, [f'{kg(TALLEST)} m: the tallest robot type, drawn at the same scale'],
          colour='#8A8A8A', align='center')
    write(page, PARTS_X, ground + 0.12, [f'{kg(height_m)} m'], align='center')
    y = write(page, 0.3, ground + 0.55, note_lines)
    recipes_source = f'; the cells in {params.data.element_recipes}' if built else ''
    write(page, 0.3, y + 0.1, [f'Source: {params.data.workbook} and the placements in {params.data.shared_lists}'
                               f'{recipes_source}.'])
    save(figure, path, params.output.dpi)


# ------------------------------------------------------------------------------------------------------
# 01's pages by Matthias's figure rules (2026-10-29, "Yes, build it")
# ------------------------------------------------------------------------------------------------------
# "I told you the 01 figures are shit", then the specification agreed (HANDOVER.md, 2026-10-29): every page 16 × 9
# inches, no text below 14 points (fit to a 1920 × 1080 screen at least 18 pixels: tests/test_schemas.py); the notes
# once, on a page of their own; plain words; Paul Tol's colours as published; robot type 1 as 02 draws it, its robots
# part by part; the overview two pages, a diagram of how the model works and the six robot types; the pages only of
# the robot types `output.robot_types_with_pages` names ("Type 1 only"). The pages of robot types 2 to 6 keep their
# former drawing (draw_category, draw_shared_lists, draw_robot) until their steps begin.

SCREEN_PAGE = (16, 9)              # inches: a screen's shape
SCREEN_TEXT, SCREEN_TITLE, SCREEN_HEADING = 14, 16, 20   # points: the smallest text, a box's title, a page's title
SCREEN_LINE = 0.27                 # inches: one line of 14-point text with its spacing
SCREEN_CHARS = 9.0                 # characters of 14-point text in an inch, for wrapping
# The colours of the overview's boxes: the inputs Matthias holds, the sibling projects' data, the stages, what they
# write, what is not yet worked on. The U.S. Web Design System's grade 60, as GROUP_COLOURS (white titles 4.5 : 1 or
# more; every pair told apart, colour-blind too, the closest 1.15 times FigureTests' limits): gold 60, green 60v,
# indigo 60v, cyan 60, gray 60. Until 2026-11-13 Paul Tol's "light" scheme (TOL_LIGHT), on which a white title could
# not stand out.
BOX_COLOURS = {'his': '#6b5947', 'sibling': '#466c04', 'stage': '#4a50c4', 'output': '#2a646d', 'later': '#5c5c5c'}
SCREEN_INK = '#222222'
# Words of the project no page of 01 or 02 may show (his figure rule: no code names, no project jargon): file names,
# sections of EVIDENCE.md, the label of an estimate, the sibling files' numbers. The faults pages may name a sheet of
# his files, as they say where a fault is (2026-10-29, "Yes, build them", point 7). The tests check every page. The
# sibling files' numbers as they stand in the headings, "(RAWCLICVehicleElectronics 04_)" and "07_, sheet", since
# 2026-11-06 the stage 04_stock_and_flow.py, whose name the overview shows as it shows 01's to 03's.
PROJECT_WORDS = ('.md', '.xlsx', 'EVIDENCE', 'SHARED_LISTS', 'point ', '(E)', 'E5.', 'E2.', 'E1.', 'sheet ', '04_)',
                 '07_,', 'documentation/')


def screen_page():
    """A new page of a screen's shape, drawn in inches from the top left: (figure, axes)."""
    figure = plt.figure(figsize=SCREEN_PAGE)
    axes = figure.add_axes((0, 0, 1, 1))
    axes.set_xlim(0, SCREEN_PAGE[0])
    axes.set_ylim(SCREEN_PAGE[1], 0)
    axes.axis('off')
    return figure, axes


def screen_text(axes, x: float, y: float, text: str, width_in: float, size: float = SCREEN_TEXT,
                colour: str = SCREEN_INK, weight: str = 'normal') -> float:
    """`text` wrapped to `width_in` inches at (x, y), its top left; returns the y below it."""
    lines = textwrap.wrap(text, max(10, int(width_in * SCREEN_CHARS * SCREEN_TEXT / size))) or ['']
    axes.text(x, y, '\n'.join(lines), fontsize=size, color=colour, fontweight=weight, va='top', ha='left',
              linespacing=1.3)
    return y + len(lines) * SCREEN_LINE * size / SCREEN_TEXT


# A box's title on a band, the rest of the box lighter (Matthias, 2026-11-13: "The titles in the boxes are not
# noticible. That is not good. Bold is also not good. Do you have another solution", to the examples "D, darker band";
# then "The boxes are good, but the contrast is not enough"; to bands of dark grey with white titles, "I do not want any
# normal text in white. So this has to be bright. But the title band should be darker"; and to bands made lighter so
# that a dark title would do, "The titles can and should be white, if the background is darker. ... You had rules for
# contrast, which you are not using at all"; "Try to be consistent"; "There are color schemas, which address the
# topic"; to the example in the U.S. Web Design System's colours, "This is perfect"): the band the box's own colour at
# full strength, one of the scheme's grade 60 (BOX_COLOURS, GROUP_COLOURS), the title on it white (ink_on, the rule of
# the contrast ratio, gives white on every one of them); the rest of the box the same colour BODY_SHARE as strong, by
# transparency over the white page, near the scheme's grades 5 to 10, its text dark. FigureTests counts a colour made
# lighter by transparency as that colour, and reads a text against it as it shows. BAND_PAD: inches above and below
# the title.
BODY_SHARE, BAND_PAD = 0.12, 0.06


def contrast_ratio(a, b) -> float:
    """The WCAG contrast ratio of two opaque colours, 1 to 21 (FigureTests' rule text_contrast asks 4.5 at least)."""
    def luminance(c):
        rgb = [x / 12.92 if x <= 0.04045 else ((x + 0.055) / 1.055) ** 2.4 for x in to_rgb(c)]
        return 0.2126 * rgb[0] + 0.7152 * rgb[1] + 0.0722 * rgb[2]
    light, dark = sorted((luminance(a), luminance(b)), reverse=True)
    return (light + 0.05) / (dark + 0.05)


def ink_on(colour, dark: str = SCREEN_INK) -> str:
    """The ink of a text written on `colour`: white or `dark`, whichever stands out more from it by the WCAG contrast
    ratio (contrast_ratio); a colour made lighter by transparency read as it shows over the white page. Used for every
    box's title and for the marks of the kinds of part (for the marks since 2026-11-13, before a list of the kinds
    whose mark took white, which left the head's 'C' at 3.4 : 1; for the box titles since Matthias's "You had rules for
    contrast, which you are not using at all", 2026-11-13)."""
    red, green, blue, alpha = to_rgba(colour)
    shown = tuple(alpha * c + 1 - alpha for c in (red, green, blue))
    return 'white' if contrast_ratio('white', shown) >= contrast_ratio(dark, shown) else dark


CAP_SHARE = 0.763     # Luciole capital-H height / em (FigureTests v0.10.0 aligned rule)


def _cap_base(y_mid: float, size: float) -> float:
    """Baseline y (inches, downward screen axis) that centres a single line's Luciole capitals on `y_mid`."""
    return y_mid + 0.5 * CAP_SHARE * size / 72.0


def screen_box(axes, x: float, y: float, width: float, title: str, text: str, colour: str, height: float) -> None:
    """A box of `colour`: its title on a band of the colour at full strength, in white or dark (ink_on); below it the
    box BODY_SHARE as strong, its text dark."""
    axes.add_patch(Rectangle((x, y), width, height, facecolor=to_rgba(colour, BODY_SHARE), edgecolor=SCREEN_INK,
                             linewidth=0.8))
    below = screen_text(axes, x + 0.12, y + BAND_PAD, title, width - 0.24, SCREEN_TITLE, ink_on(colour))
    axes.add_patch(Rectangle((x, y), width, below + BAND_PAD - y, facecolor=colour, edgecolor=SCREEN_INK,
                             linewidth=0.8))
    # half a title's height at least between the title and its text (FigureTests' text_gap)
    screen_text(axes, x + 0.12, below + BAND_PAD + 0.1, text, width - 0.24)


def screen_arrow(axes, start: tuple, end: tuple, colour: str = SCREEN_INK) -> None:
    """An arrow from `start` to `end` (inches)."""
    axes.add_patch(FancyArrowPatch(start, end, arrowstyle='-|>', mutation_scale=18, color=colour, linewidth=1.4))


def taken_count(n: int, register: list | None, apart) -> tuple:
    """How many of robot type `n`'s robots of the register with a mass are drawn from their own rows of its parts file
    (`apart`): (taken apart, with a mass, all of the type). A robot without a mass is not in the evaluation and not
    counted (Matthias, 2026-10-30: "If there is no mass then it should not be taken into the evaluation"; EVIDENCE.md
    E10.1 point 4)."""
    of_type = [r for r in register or [] if n in r.types]
    with_mass = [r for r in of_type if None not in r.mass]
    taken = sum(bool(r.taken_apart) and all(v in apart.robots for v in versions(r.taken_apart)) for r in with_mass)
    return taken, len(with_mass), len(of_type)


def open_words(register: list | None, aparts: dict | None) -> str:
    """overview_2's line of what is open, counted from the register (Matthias, 2026-11-02, "Yes, build it"): the robot
    types with robots with a mass not yet taken apart, each with how many (taken_count). The stock-and-flow model, 04,
    named here until it was built (2026-11-06, EVIDENCE.md E42)."""
    left = [f'{n} ({with_mass - taken})' for n in sorted(aparts or {})
            for taken, with_mass, _ in [taken_count(n, register, aparts[n])] if taken < with_mass]
    if not left:
        return 'Open: nothing.'
    listed = left[0] if len(left) == 1 else ', '.join(left[:-1]) + ' and ' + left[-1]
    return f"Open: robots with a mass not yet taken apart in robot type{'s' if len(left) > 1 else ''} {listed}."


def template_shares(apart) -> tuple:
    """How many of a type's robots and versions (`apart`: its parts file, or its view over several files) rest on
    templates, robots' parts estimated from their mass (EVIDENCE.md E13, rules 2 and 4; Matthias, 2026-11-01, "Yes,
    agree E13"): (on the joint template, a body joint of theirs a share of their joint modules; on the battery template,
    a battery but no voltage and capacity of their own, a robot without a battery on neither (E16.2); all of them)."""
    names = list(apart.robots)
    joints = sum(any(j.robot == name and j.share is not None for j in apart.joints) for name in names)
    battery = sum(has_battery(apart, name) and not any(q in apart.constants.get(name, {}) for q in BATTERY_CONSTANTS)
                  for name in names)
    return joints, battery, len(names)


def template_words(apart) -> str:
    """template_shares() in words, for 01's overview card and 02's notes page of a type (E13 rules 2 and 4): "Most of
    its robots rest on templates: ..." where either share is above half (the rule, at most half, broken), else "Its
    robots on templates: ..."."""
    joints, battery, total = template_shares(apart)
    counts = f'the joints of {joints} of its {total} robots and versions; the battery of {battery}'
    return (f'Most of its robots rest on templates: {counts}.' if max(joints, battery) > total / 2 else
            f'Its robots on templates: {counts}.')


def type_card_text(n: int, anchor: str, apart, register: list | None, listed: bool, outliers: list = ()
                   ) -> str | None:
    """The words of robot type `n`'s card on the overview's second page. A type taken apart (`apart`, its parts file):
    its robots drawn from their own parts and their masses, counted over those with a mass, those without named as not
    in the evaluation (EVIDENCE.md E10.1 point 4); while not all are, how many so far. A type listed in the register
    (`listed`: its sheet Type n) and drawn from the workbook: its robots listed and how many have a mass (point 5).
    None for any other type, whose card says its anchor robot, as before. `outliers`, the type's robots of the register
    not drawn (outlier_robots), are named as such and counted nowhere: `apart` and `register` are then without them
    (EVIDENCE.md E30 point 1)."""
    of_type = [r for r in register or [] if n in r.types]
    with_mass = [r for r in of_type if None not in r.mass]
    without = [r.name for r in of_type if None in r.mass]
    if apart is not None:
        masses = [apart.constants[r][APART_ROBOT_CONSTANTS[0]][1] for r in apart.robots]
        span = f'their masses {kg(min(m[0] for m in masses))} to {kg(max(m[2] for m in masses))} kg'
        if register:
            total = len(with_mass)
            taken = sum(bool(r.taken_apart) and all(v in apart.robots for v in versions(r.taken_apart))
                        for r in with_mass)
        else:
            total = taken = len(apart.robots)
        # Each card of a type taken apart ends with how many of its robots rest on templates (E13 rules 2 and 4),
        # after its outliers, where it has any (E30).
        on_templates = template_words(apart)
        if outliers:
            out = [r.name for r in outliers]
            out = out[0] if len(out) == 1 else ', '.join(out[:-1]) + ' and ' + out[-1]
            on_templates = (f"The {out}, {'an outlier, is' if len(outliers) == 1 else 'outliers, are'} not drawn and "
                            f'not counted. {on_templates}')
        if taken < total:
            return (f'{taken} of its {total} robots of the register with a mass taken apart so far, each drawn part by '
                    f'part; {span}. Its model runs from the workbook until all are. {on_templates}')
        if not without:
            return (f'Its {total} robots of the register, each drawn from its own parts; {span}. The workbook\'s '
                    f'anchor robot, {anchor}, is one of them. {on_templates}')
        names = (without[0] if len(without) == 1 else ', '.join(without[:-1]) + ' and ' + without[-1]
                 if len(without) <= 3 else f'{len(without)} robots')
        return (f'Its {total} robots of the register with a mass: each drawn from its own parts; {span}. The {names} '
                f"with no mass {'is' if len(without) == 1 else 'are'} not in the evaluation. {on_templates}")
    if listed:
        return (f'Its {len(of_type)} robots of the register listed, {len(with_mass)} with a mass; drawn from the '
                'workbook until they are taken apart.')
    return None


def overview_flow(register: list | None, aparts: dict | None, params: Params):
    """The overview's first page: how the model works, from its inputs through its stages (STAGES) to what each
    writes, as boxes joined by arrows; Matthias's inputs, the sibling projects' data, the stages and the outputs each
    in its colour."""
    figure, axes = screen_page()
    axes.text(0.4, 0.35, 'How the model works: from the inputs through the stages to the results',
              fontsize=SCREEN_HEADING, va='top')
    of_type = {n: sum(n in r.types for r in register) if register else 0 for n in range(1, 7)}
    inputs = [
        ('The research workbook', 'six robot types, an anchor robot each, its parts and materials', 'his'),
        ('The register of humanoid robots', f'{len(register) if register else 0} robots, each in at most two robot '
                                            f'types, {of_type[1]} of robot type 1; tools/make_humanoid_register.py',
         'his'),
        # How many of each type's robots: on overview_2's cards (Matthias, 2026-11-02: "Sorry overview_1 is bad", "Yes,
        # build it"; the counts of six types ran out of this box).
        ('The robot types part by part', "each robot type's robots with a mass, each from its own parts; from the "
                                         "makers' sources, a builder per type", 'his'),
        ('The element recipes', 'what each material is made of, element by element', 'his'),
        ('Local references', 'RAWCLICMaterials (PCBs, sensors, NdFeB/GBD, cables), USGS 2026 and data centres (08)',
         'sibling'),
    ]
    stages = [(title, words.format(draws=f'{params.composition.draws:,}')) for _, title, words in STAGES]
    # What each stage writes, by the stage that writes it (its place in STAGES): 02 the draws and its pages, 03 its,
    # 04 its draws and pages.
    outputs = [('Model runs of each robot type', 'the materials and elements of every robot type, run by run', 2),
               ('The pages of each robot type', 'its elements and materials, and where each sits', 2),
               ('The comparison pages', 'the six robot types side by side, one item a page', 3),
               ('The robots and their elements in the world', 'in use, built and out, 2025 to 2040', 4),
               # 05 (2026-11-08, E52): the AI data centres and the humanoid robots together.
               ('The data centres and the robots', 'their elements together, with their distributions', 5)]
    left, middle, right, width = 0.4, 6.3, 11.2, 5.1
    tops = [1.1 + k * 1.42 for k in range(len(inputs))]
    # The stages, six since 05 (2026-11-08), as many as fit between the title and the legend, each box two lines.
    step = min(1.42, (8.3 - 1.1) / len(stages))
    stage_tops = [1.1 + k * step for k in range(len(stages))]
    for k, ((title, text, colour), y) in enumerate(zip(inputs, tops)):
        screen_box(axes, left, y, width, title, text, BOX_COLOURS[colour], 1.3)
        # Each read by 01, then by 02: its arrow into 01's box.
        screen_arrow(axes, (left + width, y + 0.65), (middle, stage_tops[1] + 0.15 + k * 0.28))
    for k, ((title, text), y) in enumerate(zip(stages, stage_tops)):
        screen_box(axes, middle, y, 4.0, title, text, BOX_COLOURS['stage'], step - 0.1)   # its title and two lines
        if k:
            screen_arrow(axes, (middle + 2.0, y - 0.1), (middle + 2.0, y))
    output_step = (8.3 - 1.1) / len(outputs)
    for k, (title, text, stage) in enumerate(outputs):
        y = 1.1 + k * output_step
        screen_box(axes, right, y, 4.4, title, text, BOX_COLOURS['output'], output_step - 0.15)
        screen_arrow(axes, (middle + 4.0, stage_tops[stage] + 0.5), (right, y + (output_step - 0.15) / 2))
    legend = [('his', 'Matthias\'s inputs'), ('sibling', 'the sibling projects\' data'), ('stage', 'the stages, run '
              'by pressing Run'), ('output', 'what they write')]
    x = 0.4
    for key, label in legend:
        axes.add_patch(Rectangle((x, 8.45), 0.3, 0.3, facecolor=BOX_COLOURS[key], edgecolor=SCREEN_INK, linewidth=0.8))
        axes.text(x + 0.4, _cap_base(8.6, SCREEN_TEXT), label, fontsize=SCREEN_TEXT, va='baseline', color=SCREEN_INK)
        x += 0.6 + len(label) * 0.115
    return figure


def overview_types(book: Workbook, faults: list, reports: dict, aparts: dict | None, params: Params,
                   register: list | None = None, listed: tuple = (), outliers: list = ()):
    """The overview's second page: the six robot types as cards, those whose steps have begun (`output.
    robot_types_with_pages`) in colour with what the model holds of them, the others in grey (a type `listed` in the
    register's sheets, drawn from the workbook, says how many robots it lists: type_card_text); below them the faults
    found and what is open. `outliers` (outlier_robots) are named on the cards of their types, `aparts` and `register`
    then without them (EVIDENCE.md E30)."""
    figure, axes = screen_page()
    axes.text(0.4, 0.35, 'The six robot types', fontsize=SCREEN_HEADING, va='top')
    worked = params.output.robot_types_with_pages
    width, height = 4.9, 2.9
    for k, category in enumerate(book.categories[:6]):
        x, y = 0.4 + (k % 3) * (width + 0.3), 1.15 + (k // 3) * (height + 0.3)
        anchor = category.anchor.splitlines()[0] if category.anchor else 'none'
        apart = (aparts or {}).get(category.number)
        if category.number in worked and apart is not None:
            text = type_card_text(category.number, anchor, apart, register, category.number in listed,
                                  [r for r in outliers if category.number in r.types])
            colour = BOX_COLOURS['output']
        elif category.number in worked:
            text = f'The workbook\'s anchor robot: {anchor}.'
            colour = BOX_COLOURS['stage']
        else:
            notes = []
            if is_notional(category.anchor):
                notes.append('a configuration, not a robot that exists')
            if not reports.get(category.number):
                notes.append('no report of its own')
            text = type_card_text(category.number, anchor, None, register, category.number in listed) or (
                f'The workbook\'s anchor robot: {anchor}' + (f' ({"; ".join(notes)})' if notes else '') +
                '. Not yet worked on.')
            colour = BOX_COLOURS['later']
        screen_box(axes, x, y, width, f'{category.number}  {category.name}', text, colour, height)
    y = 7.55
    found = (f'{len(faults)} fault(s) found in the inputs: see the faults pages.' if faults else
             'No fault found in the inputs (what was checked: the faults pages).')
    y = screen_text(axes, 0.4, y, found, 15.2, colour='#CC3311' if faults else SCREEN_INK,
                    weight='normal')
    # What is open, counted from the register (Matthias, 2026-11-02, "Yes, build it"; the line written by hand before
    # was out of date).
    screen_text(axes, 0.4, y + 0.12, open_words(register, aparts), 15.2)   # 0.05 until 2026-11-13 (text_gap)
    return figure


def notes_page(params: Params | None = None):
    """How to read 01's pages, once (Matthias: "Do not repeat the comments on all slides have it on a separate one");
    the robot types with pages are those of `output.robot_types_with_pages` (00's, where `params` is not given)."""
    worked = (params or Params()).output.robot_types_with_pages
    figure, axes = screen_page()
    axes.text(0.4, 0.35, 'How to read these pages', fontsize=SCREEN_HEADING, va='top')
    notes = [
        'These pages show the inputs as they are written, before anything is drawn at random: every mass has a '
        'minimum, a mode (the most likely value) and a maximum. The model runs of the Monte Carlo, with their median '
        'and their 50 % and 95 % intervals, are on the pages of 02.',
        'Each value says where it comes from: weighed (a robot taken apart and weighed part by part), from a source (a '
        'maker\'s specification, model file or parts list, or a third party), or an estimate. An estimate spans at '
        'least half to one and a half times its mode.',
        'Robot type 1 is drawn from its robots, each part by part from its own sources; the table of its robots says '
        'what of each rests most on estimates. The robot page shows where its kinds of part sit, each in the colour '
        'of its group of how a robot is taken apart; the same marks and colours are on the figures of 02.',
        'Colours: Paul Tol\'s, as published. Pages are drawn only for the robot types whose steps have begun: so far '
        'robot type' + ('s ' if len(worked) > 1 else ' ') + ', '.join(str(n) for n in worked[:-1])
        + (' and ' if len(worked) > 1 else '') + str(worked[-1]) + '.',
    ]
    y = 1.2
    for note in notes:
        y = screen_text(axes, 0.4, y, note, 15.0) + 0.3
    return figure


def fault_pages(faults: list) -> list:
    """The faults found, each with where it is, or 'No fault found'; then what was checked and what the checks cannot
    tell; as many pages as they need."""
    paragraphs = []
    if faults:
        paragraphs += [('Faults found', 'heading')]
        paragraphs += [(f"Sheet '{f.sheet}'" + (f', row {f.row}' if f.row else '') + f': {f.text}', 'fault')
                       for f in faults]
    else:
        paragraphs += [('No fault found in the inputs.', 'heading')]
    paragraphs += [('What was checked', 'heading')] + [(item, 'item') for item in CHECKS_DONE]
    paragraphs += [('What the checks cannot tell', 'heading'), (NOT_CHECKED, 'item')]
    pages, figure, axes, y = [], None, None, 99.0
    for text, kind in paragraphs:
        lines = len(textwrap.wrap(text, int(15.0 * SCREEN_CHARS))) * SCREEN_LINE + 0.15
        if figure is None or y + lines > SCREEN_PAGE[1] - 0.4:
            figure, axes = screen_page()
            axes.text(0.4, 0.35, f'Faults and checks ({len(pages) + 1})', fontsize=SCREEN_HEADING,
                      va='top')
            pages.append(figure)
            y = 1.15
        if kind == 'heading':
            y = screen_text(axes, 0.4, y, text, 15.0, SCREEN_TITLE, weight='normal') + 0.1
        else:
            y = screen_text(axes, 0.4, y, ('• ' if kind == 'item' else '') + text, 15.0,
                            colour='#CC3311' if kind == 'fault' else SCREEN_INK) + 0.12   # text_gap: 0.05 before
    return pages


# The robot page and the page of what each kind holds (Matthias, 2026-11-13, on the robot page with the rows of what
# each kind holds beside it: "These two figures look ugly. The different text are much to close. It looks overloaded",
# then "Yes, all" to: the robot page keeps the robot, its marks and the four groups, each kind one line; what each kind
# holds on a page of its own after it; at least one text height between two lines). In inches: a line of the robot
# page (a 14-point text about 16 points tall, 34 points a line), where its two columns start (the joints, then the
# other groups), the gap after a group; the gap between two rows of the page of what each kind holds.
ROBOT_LINE, ROBOT_COLUMNS, ROBOT_GROUP_GAP, KINDS_GAP = 0.47, (5.6, 10.8), 0.25, 0.22


def robot_type_page(apart: PartsTakenApart, robot_type: int = 1):
    """A robot type taken apart as 02 draws it (type 1's since 2026-10-29, type 2's since 2026-10-30, "Yes, as type
    1's"): the robot with its kinds of part, numbered and lettered as on 02's figures, each in the colour of its group
    (since 2026-11-13, "Yes, both"); beside it the kinds under their group, one line each, the joints in the first
    column, the other groups in the second (since 2026-11-13, "Yes, all": what each kind holds is on kinds_page)."""
    figure, axes = screen_page()
    axes.text(0.4, 0.35, f'Robot type {robot_type}: where its kinds of part sit', fontsize=SCREEN_HEADING,
              va='top')
    kinds = kinds_of(apart)
    draw_kinds(figure.add_axes((0.01, 0.06, 0.3, 0.84)), hot_kinds(apart), SCREEN_TEXT, set(kinds))
    groups = [g for g in TAKEN_APART if any(KIND_GROUP[k] == g for k in kinds)]
    for x, column in zip(ROBOT_COLUMNS, ([GROUP_JOINTS], [g for g in TAKEN_APART if g != GROUP_JOINTS])):
        y = 1.3
        for group in [g for g in column if g in groups]:
            axes.text(x, y + 0.18, group, ha='left', va='center', fontsize=SCREEN_TITLE,
                      color=SCREEN_INK)
            y += ROBOT_LINE
            for kind in [k for k in kinds if KIND_GROUP[k] == group]:
                colour = GROUP_COLOURS[group]
                axes.add_patch(Rectangle((x, y + 0.02), 0.32, 0.32, facecolor=colour, edgecolor=SCREEN_INK,
                                         linewidth=0.8))
                axes.text(x + 0.16, y + 0.18, MARKS[kind], ha='center', va='center', fontsize=SCREEN_TEXT,
                          fontweight='bold', color=ink_on(colour))
                axes.text(x + 0.5, y + 0.18, KINDS[kind][0], ha='left', va='center', fontsize=SCREEN_TEXT,
                          color=SCREEN_INK)
                y += ROBOT_LINE
            y += ROBOT_GROUP_GAP
    return figure


def kinds_page(apart: PartsTakenApart, robot_type: int = 1):
    """What each kind of part of a robot type holds (until 2026-11-13 beside the robot on robot_type_page; "Yes, all"):
    a row per kind, its mark in its group's colour, its name and what it holds, KINDS_GAP between two rows."""
    figure, axes = screen_page()
    axes.text(0.4, 0.35, f'Robot type {robot_type}: what each kind of part holds', fontsize=SCREEN_HEADING,
              va='top')
    y = 1.15
    for kind in kinds_of(apart):
        colour = GROUP_COLOURS[KIND_GROUP[kind]]
        axes.add_patch(Rectangle((0.4, y + 0.0), 0.32, 0.32, facecolor=colour, edgecolor=SCREEN_INK, linewidth=0.8))
        axes.text(0.56, y + 0.16, MARKS[kind], ha='center', va='center', fontsize=SCREEN_TEXT, fontweight='bold',
                  color=ink_on(colour))
        y = screen_text(axes, 0.95, y, f'{KINDS[kind][0]}: {KIND_HOLDS[kind]}', 14.6) + KINDS_GAP
    return figure


# ------------------------------------------------------------------------------------------------------
# The table of a robot type's robots taken apart (type 1's; type 2's the same since 2026-10-30, "Yes, as type 1's")
# ------------------------------------------------------------------------------------------------------
# Matthias, 2026-10-29: "These table in 01 can be made better", "you are so cheap", then "Yes, build it" to the table
# proposed: a row per robot of the parts file, grouped by what its joints rest on and by mass within each group, the
# lightest first; its mass a bar from its min to its max with its mode a dot, on one kg axis for all robots, the mode
# written beside it; its joints, marked where they are a share of its mass; its battery's energy at the modes a bar on
# one Wh axis, written beside it; five cells saying where its numbers come from. A grey heading band, every other row
# shaded, a heading for each group, nothing below 14 points, the key once at the foot of each page.

# The five cells of a row, each resting on rows of the parts file (cell_rows).
TABLE_CELLS = ('Mass', 'Joints', 'Battery', 'Boards', 'Frame and shell')
# Where a number comes from, in the order of a cell's stripes, each with its words in the key and its colour: Paul
# Tol's "medium contrast" scheme as published (dark blue, light blue, light yellow, light red).
BASES = {'weighed': ('weighed, a robot taken apart', '#004488'), 'maker': ('from the maker', '#6699CC'),
         'third party': ('from a third party', '#EECC66'), 'estimated': ('estimated', '#EE99AA')}
# A row's label in the parts file says what its number is: W weighed, S stated by a source, E estimated (a second
# letter, as in 'S, E', is its spread, estimated around the mode). A stated number is the maker's where the "What it
# is" of its first source (sheet Sources) starts with one of these: the robot's maker's or its actuators' maker's.
MAKER_SOURCES = ("Manufacturer's", "The actuators' maker's")
# The table's groups, by what the robot's joints rest on, in their order, each with its heading.
JOINT_GROUPS = {'weighed': 'Joints weighed, from a robot taken apart',
                'stated': 'Joints whose masses are stated',
                'torques': 'Joints whose masses come from their torques',
                'shares': "Joints a share of the robot's mass, their torques not known",
                # The robots on wheels in sections of their own, after those on legs (E9.7 point 8).
                'wheels own': 'On wheels, every joint from its maker',
                'wheels shares': "On wheels, joints a share of the robot's mass"}
SHARES_MARK = '†'   # beside the joints of a robot whose joints are a share of its mass
LIFT_MARK = '‡'     # beside the joints of a robot on wheels with a lift column
# Beside the name of an outlier, kept in the table and not drawn (Matthias, 2026-11-04, "Mark it as outlier";
# 2026-11-05, "Yes, 3 to 5": "It keeps the Neo1, marked 'an outlier, not drawn'"; EVIDENCE.md E30 point 5), its reason
# in the key.
OUTLIER_MARK = '*'
# The table's foot in three sentences at most (FigureTests' rule foot, 0.7.0; four and five sentences until 2026-11-14):
# how to read a row; the cells of two colours; then every mark of the page in one sentence, each after a semicolon
# (table_marks).
TABLE_KEY_OUTLIER = '{mark} an outlier, not drawn: {reason}'
TABLE_KEY = ('Mass: the bar from the lowest to the highest, the dot the most likely; battery at the most likely values. '
             'Two colours in a cell: its numbers rest on both.')
TABLE_KEY_SHARES = f'{SHARES_MARK} joints a share of the mass'
TABLE_KEY_WHEELS = f'{LIFT_MARK} a lift column'   # the base in its own plain words ("2 wheels, 2 casters")
# The table's places, in inches from the page's top left: the robot's name (its left edge; every other column placed
# by table_fields since 2026-11-13); the first cell's middle and the step to the next; a cell's width and height; the
# heading band's top and bottom; the first row's top and a row's height; the rows of a page, the groups' headings
# counted.
T_NAME = 0.4
T_CELLS, T_CELL = (11.3, 0.95), (0.72, 0.22)   # 11.3 since 2026-11-04: "Frame and shell" 0.1 inch inside the band
T_BAND = (0.95, 2.05)
T_TOP, T_ROW = 2.12, 0.32
T_LINES = 17   # 18 until 2026-11-13: the footnote of the bases on wheels needs a third line of the key
# Light grey of every other row, the scales' lines down the rows, the bars (Paul Tol's grey, as published).
TABLE_SHADE, TABLE_GRID, TABLE_BAR = '#F2F2F2', '#C8C8C8', '#BBBBBB'
# The table's heading in two tiers, as every box (the GitHub folder's CLAUDE.md §5): the columns' titles, their units
# with them, white on the U.S. Web Design System's gray 60 (TABLE_HEAD); below them on its TABLE_SUB share the scales of
# the two bars and the cells' names; the groups' headings on the same light shade. T_TIER: inches of the dark tier.
# A column's field as wide as its widest entry (and its title, where the title is its own), measured as drawn; the
# width left before the cells goes to the bars of the mass and the battery, half each; TABLE_GAP inches between two
# fields and before the cells, BAR_PAD between a number and its bar, MARK_PAD between the joints and their marks; a
# scale's numbers SCALE_ROOM inches apart at least. Matthias, 2026-11-13: "The table hearder is just shit", "Text goes
# into other field. There are units and the header has units. Especially the scales are not understandable", "Yes,
# build it", then to the table without bars: "NO NO NO, why are there now no scales. You can do it better", "It is a
# waste of space".
TABLE_HEAD, TABLE_SUB, T_TIER, TIER_CAP = '#5c5c5c', 0.25, 0.42, 0.07   # TIER_CAP: half a 14-point capital
TABLE_GAP, BAR_PAD, MARK_PAD, SCALE_ROOM = 0.15, 0.12, 0.12, 0.15
# Inches added to a text field's measured width: a text as drawn is up to 0.02 inch wider than matplotlib's measure of
# it ("2 wheels, 4 casters" 0.02 inch beyond its field, 2026-11-13).
MEASURE_PAD = 0.03


@dataclass
class TableField:
    """One column of a robots' table (robots_table_pages): its title in the heading's dark tier ('' for the number
    after a bar, which stands under the bar's title), how its title and entries align, what a row writes in it
    (`entry`, RobotRow -> text; None for a bar), the inches after its entries that belong to it (the joints' marks),
    its edges (table_fields)."""

    title: str
    align: str
    entry: object
    after: float = 0.0
    left: float = 0.0
    right: float = 0.0

    @property
    def at(self) -> float:
        """The x its title and entries are aligned to: its left edge, or its right edge before `after`."""
        return self.left if self.align == 'left' else self.right - self.after


# The marks of the bases on wheels after a robot's name, ¹ for the base most robots of the table stand on, ² for the
# next; each page's footnote names the bases of its rows (Matthias, 2026-11-13: "the base column is a wast of space, as
# it is hard applicable. Have it as a footnote for the few robots"; a column of its own until then).
BASE_MARKS = '¹²³⁴⁵⁶⁷⁸⁹'


def table_marks(shares: bool, lift: bool, bases: list, reasons) -> str:
    """The last sentence of a table page's foot: what each mark of the page means, one after another after semicolons,
    only the marks its rows carry (Matthias, 2026-11-15, "Do the fixes": until then † and ‡ on every page of a type):
    the joints a share of the mass (`shares`), the lift column (`lift`), each base of a robot on wheels (`bases`: (its
    mark, the base in words)), each outlier's reason (`reasons`); '' where the page's rows carry none."""
    items = ([TABLE_KEY_SHARES] if shares else []) + ([TABLE_KEY_WHEELS] if lift else [])
    items += [f'on wheels: {"; ".join(f"{mark} {base}" for mark, base in bases)}'] if bases else []
    items += [TABLE_KEY_OUTLIER.format(mark=OUTLIER_MARK, reason=reason) for reason in reasons]
    return '; '.join(items) + '.' if items else ''


def base_marks(rows: list) -> dict:
    """{base in words: its mark} for the bases on wheels of a table's robots, the most common first (ties by name).
    Raises ValueError where a table has more bases than BASE_MARKS has marks."""
    counts = {}
    for r in rows:
        if r.base:
            counts[r.base] = counts.get(r.base, 0) + 1
    bases = sorted(counts, key=lambda b: (-counts[b], b))
    if len(bases) > len(BASE_MARKS):
        raise ValueError(f'{len(bases)} bases on wheels, but only {len(BASE_MARKS)} marks for them.')
    return dict(zip(bases, BASE_MARKS))


def table_fields(rows: list, marks: dict) -> list:
    """The columns of a robots' table from T_NAME rightwards: the robot (an outlier's mark and its base's mark, `marks`,
    after its name); its height; its mass's bar, then its most likely mass; its joints (their marks after them); its
    battery's bar, then its energy. A bar's title, its scale's first number and its bars start at its left edge, its numbers stand
    right-aligned after it ("Aligne the header damit!!!", 2026-11-13). A text field as wide as its widest entry in the
    page's font (measured), and as its title; the width left before the cells the bars', half each, each at least as
    wide as its title needs over it and its number. Raises ValueError where they would be narrower: a text would run
    into the next field."""
    measure = TextToPath()
    font = FontProperties(size=SCREEN_TEXT)
    width = lambda text: measure.get_text_width_height_descent(text, font, ismath=False)[0] / 72 if text else 0.0  # noqa: E731
    fields = ([TableField('Robot', 'left', lambda r: r.name + (f' {OUTLIER_MARK}' if r.outlier else '')
                          + marks.get(r.base, '')),
               TableField('Height (m)', 'right', lambda r: kg(r.height) if r.height else ''),
               TableField('Mass (kg)', 'left', None), TableField('', 'right', lambda r: kg(r.mass[1])),
               TableField('Joints', 'right', lambda r: str(r.joints)),
               TableField('Battery (Wh)', 'left', None),
                 TableField('', 'right', lambda r: '' if r.battery_wh is None else f'{r.battery_wh:.0f}')])
    joint_marks = [m for m in (row_marks(r) for r in rows) if m]
    joints = next(f for f in fields if f.title == 'Joints')
    joints.after = MARK_PAD + max(width(m) for m in joint_marks) if joint_marks else 0.0
    bars = [k for k, f in enumerate(fields) if f.entry is None]
    wide = [0.0 if f.entry is None else max([width(f.title)] + [width(f.entry(r)) for r in rows]) + f.after
            + MEASURE_PAD for f in fields]
    gaps = sum(BAR_PAD if k in bars else TABLE_GAP for k in range(len(fields)))   # the last: before the cells
    bar = (T_CELLS[0] - T_CELL[0] / 2 - T_NAME - sum(wide) - gaps) / len(bars)
    for k in bars:
        need = width(fields[k].title) - wide[k + 1] - BAR_PAD       # its title over the bar and its number
        if bar < max(need, 4 * SCALE_ROOM):
            raise ValueError(f'The bar under "{fields[k].title}" would be {bar:.2f} inches wide: the table\'s '
                             'columns do not fit before its cells.')
        wide[k] = bar
    x = T_NAME
    for k, (f, w) in enumerate(zip(fields, wide)):
        f.left, f.right = x, x + w
        x = f.right + (BAR_PAD if k in bars else TABLE_GAP)
    return fields


def bar_scale(field: TableField, top: float) -> tuple:
    """The scale of a bar's field from 0 to at least `top`: its ticks, round numbers, as many as fit with SCALE_ROOM
    inches between every two neighbouring numbers as drawn (the first from its tick rightwards, the last leftwards, the
    others centred, as robots_table_pages writes them), where none fit its two ends, 0 and a round number at or above
    `top`; and the x of a value on it. Raises ValueError where not even its two ends fit."""
    measure = TextToPath()
    font = FontProperties(size=SCREEN_TEXT)
    span = field.right - field.left
    # round ends: 1, 1.2, 1.5, 2, 2.5, 3, 4, 5, 6 or 8 times a power of ten, the first at or above `top`
    power = 10 ** math.floor(math.log10(top))
    end = next(m * power for m in (1, 1.2, 1.5, 2, 2.5, 3, 4, 5, 6, 8, 10) if m * power >= top)
    for ticks in [axis_ticks(top, bins) for bins in range(max(1, int(span / (2 * SCALE_ROOM))), 0, -1)] + [[0, end]]:
        wide = [measure.get_text_width_height_descent(f'{t:g}', font, ismath=False)[0] / 72 for t in ticks]
        last = len(ticks) - 1
        # how far each number reaches left and right of its tick
        reach = [(0.0 if j == 0 else w if j == last else w / 2, w if j == 0 else 0.0 if j == last else w / 2)
                 for j, w in enumerate(wide)]
        step = span / max(last, 1)
        if all(step >= reach[j][1] + reach[j + 1][0] + SCALE_ROOM for j in range(last)):
            return ticks, lambda value, t=ticks[-1]: field.left + value / t * span
    raise ValueError(f'A bar {span:.2f} inches wide cannot hold the two ends of its scale.')


def row_marks(r) -> str:
    """The marks after a robot's joints: its joints a share of its mass, a lift column."""
    return (SHARES_MARK if r.shares else '') + (LIFT_MARK if r.lift else '')


@dataclass
class RobotRow:
    """One robot of the table of a robot type's robots taken apart."""

    name: str
    group: str            # a key of JOINT_GROUPS
    height: float | None  # m, the maker's
    mass: tuple           # kg: min, mode, max
    joints: int           # its encoders halved: two to a joint
    shares: bool          # its joints a share of its mass
    battery_wh: float | None  # its battery's energy at the modes; None for a robot that carries none (E16.2)
    bases: dict           # cell of TABLE_CELLS -> the keys of BASES its rows rest on, in the order of BASES
    base: str = ''        # its wheeled base in words ('' for a robot on legs)
    lift: bool = False    # a lift column
    outlier: bool = False  # an outlier, not drawn (composition.outliers; EVIDENCE.md E30 point 5)


def has_battery(apart: PartsTakenApart, robot: str) -> bool:
    """Whether a robot carries a battery: its parts hold a battery pack (a robot that carries none has no battery rows,
    EVIDENCE.md E16.2)."""
    return any(p.robot == robot and p.name == 'Battery pack' for p in apart.parts)


def cell_rows(apart: PartsTakenApart, robot: str) -> dict:
    """Each cell of TABLE_CELLS -> the (label, sources) of the rows of the parts file it rests on: the robot's mass
    (sheet Constants), its joint modules (Parts), its battery's voltage and capacity (Constants; where it has none, the
    energy per kg of robot, for all robots; nothing for a robot that carries no battery, the Phantom MK1, E16.2), its
    boards (Boards), its frame and shell (Parts)."""
    own = apart.constants.get(robot, {})
    shared = shared_of(apart, robot)   # its own file's (E11.7 point 4)
    constant = lambda given, quantity: (given[quantity][3], given[quantity][4])  # noqa: E731
    parts = [p for p in apart.parts if p.robot == robot]
    battery = ([] if not has_battery(apart, robot) else
               [constant(own, q) for q in BATTERY_CONSTANTS if q in own]
               or [constant(shared, template_quantity(apart, robot, ENERGY_PER_KG))])
    return {'Mass': [constant(own, APART_ROBOT_CONSTANTS[0])],
            'Joints': [(p.label, p.sources) for p in parts if p.name.startswith('Joint module')],
            'Battery': battery,
            'Boards': [(b.label, b.sources) for b in apart.boards if b.robot == robot],
            'Frame and shell': [(p.label, p.sources) for p in parts if p.kind == KINDS['frame'][0]]}


def first_source(apart: PartsTakenApart, sources: str) -> str | None:
    """The code of the sheet Sources that a row's sources name first, or None. A code counts only as a whole word, so
    that 'BT1b' is not read as 'BT1', nor 'BT1' as 'T1'."""
    found = [(m.start(), code) for code in apart.sources
             for m in [re.search(rf'(?<!\w){re.escape(code)}(?!\w)', sources)] if m]
    return min(found)[1] if found else None


def row_base(apart: PartsTakenApart, label: str, sources: str) -> str:
    """Where a row's number comes from, a key of BASES, by the first letter of its label and, for a stated number, by
    its first source: weighed (W), estimated (E), from the maker or from a third party (S). A stated number whose
    sources name no code of the sheet Sources counts as a third party's, never as the maker's (the tests find none)."""
    first = label.split(',')[0].strip()
    if first == 'W':
        return 'weighed'
    if first == 'E':
        return 'estimated'
    code = first_source(apart, sources)
    return 'maker' if code and apart.sources[code][3].startswith(MAKER_SOURCES) else 'third party'


def base_words(apart: PartsTakenApart, robot: str) -> str:
    """A robot's wheeled base in plain words for the table ('' on legs): its driven wheels; steered where it has
    steering motors; omni where three or more driven wheels and no casters move it every way; its casters."""
    count = lambda word: sum(j.count for j in apart.joints  # noqa: E731
                             if j.robot == robot and j.name.split()[0].lower() == word)
    driven, steered = count('wheel'), count('steering')
    casters = sum(int(p.count) for p in apart.parts if p.robot == robot and p.name == 'Casters')
    if not driven:
        return ''
    if steered:
        return f'{driven} steered wheels'
    if casters:
        return f'{driven} wheels, {casters} casters'
    return f'{driven} omni wheels' if driven >= 3 else f'{driven} wheels'


def robots_table_rows(apart: PartsTakenApart, outliers: dict | None = None) -> list:
    """The rows of the table of a robot type's robots, one per robot of its parts file, in the order of JOINT_GROUPS and by the
    mode of its mass within each group, the lightest first. A robot's group: its joints a share of its mass, or their
    masses from their torques (estimate_kinds); else its joints weighed where any of their rows is, else stated; a robot
    on wheels in the sections on wheels (E9.7 point 8), its base and its lift column with it. A robot of `outliers`
    (outlier_names) is marked an outlier, not drawn (E30 point 5)."""
    shared = apart.constants.get(ALL_ROBOTS, {})
    rows = []
    for name, robot in apart.robots.items():
        own = apart.constants[name]
        mass = own[APART_ROBOT_CONSTANTS[0]][1]
        kinds = estimate_kinds(apart, name)
        bases = {cell: tuple(b for b in BASES if b in {row_base(apart, *row) for row in found})
                 for cell, found in cell_rows(apart, name).items()}
        if 'joint shares' in kinds:
            group = 'shares'
        elif 'joint torques' in kinds or 'joint estimates' in kinds:   # as before E27's robots: its group unchanged
            group = 'torques'
        else:
            group = 'weighed' if 'weighed' in bases['Joints'] else 'stated'
        if on_wheels(apart, name):
            group = 'wheels shares' if group == 'shares' else 'wheels own'
        encoders = next((p.count for p in apart.parts if p.robot == name and p.name.startswith('Encoders')), 0)
        # A hydraulic robot's joints: its electric ones (two encoders each) and its hydraulic actuators (Matthias,
        # 2026-11-04, "Yes, fix both": the Atlas (old) showed 0, Neo1 2).
        hydraulic = int(sum(p.count for p in apart.parts if p.robot == name and p.name.startswith(HYDRAULIC_ACTUATORS)))
        if not has_battery(apart, name):
            wh = None
        elif BATTERY_CONSTANTS[0] in own:
            wh = own[BATTERY_CONSTANTS[0]][1][1] * own[BATTERY_CONSTANTS[1]][1][1]
        else:
            wh = shared_of(apart, name)[template_quantity(apart, name, ENERGY_PER_KG)][1][1] * mass[1]
        lift = any(j.robot == name and JOINT_KIND.get(j.name.split()[0].lower()) == 'lift' for j in apart.joints)
        rows.append(RobotRow(name, group, robot.height, mass, int(encoders // 2) + hydraulic, group.endswith('shares'),
                             wh, bases, base_words(apart, name), lift, name in (outliers or {})))
    order = list(JOINT_GROUPS)
    return sorted(rows, key=lambda r: (order.index(r.group), r.mass[1], r.name))


def table_pages(rows: list) -> list:
    """The table's rows split into pages of at most T_LINES lines, each line ('group', key, continued) or ('robot',
    RobotRow). A group starts a new page where it does not fit on the page begun but fits on a page of its own, a
    group's heading is never the last line of a page, and a group broken across two pages has its heading again."""
    pages, page = [], []
    for key in JOINT_GROUPS:
        members = [r for r in rows if r.group == key]
        if not members:
            continue
        if page and ((len(page) + 1 + len(members) > T_LINES and 1 + len(members) <= T_LINES)
                     or len(page) >= T_LINES - 1):
            pages.append(page)
            page = []
        page.append(('group', key, False))
        for r in members:
            if len(page) == T_LINES:
                pages.append(page)
                page = [('group', key, True)]
            page.append(('robot', r))
    return pages + [page] if page else pages


def axis_ticks(top: float, bins: int) -> list:
    """Round ticks from 0 to the first at or above `top`, at most `bins` steps."""
    ticks = [t for t in MaxNLocator(bins).tick_values(0, top) if t >= 0]
    return ticks[:next(k for k, t in enumerate(ticks) if t >= top) + 1]


def robots_table_pages(apart: PartsTakenApart, robot_type: int = 1, taken: int | None = None,
                       listed: int | None = None, without: int = 0, outliers: dict | None = None) -> list:
    """The table of a robot type's robots, its pages as table_pages splits them: the heading in two tiers (the columns'
    titles with their units; the two bars' scales and the five cells' names), the rows, each value in its column's field
    (table_fields), the key at the foot. Its title says how many of the type's robots of the
    register (`listed`) are taken apart (`taken`) where not all are (type 2's, since 2026-10-30). A robot of `outliers`
    (outlier_names: robot -> reason) keeps its row, its name marked, the mark and its reason in the key of its page."""
    rows = robots_table_rows(apart, outliers)
    # Its columns, each its own field (table_fields); a robot on wheels its base's mark after its name. The mass's
    # scale to the largest robot drawn: an outlier (not drawn) keeps its row and its mass written, no bar (Matthias,
    # 2026-11-05, "Yes, all ten", open item 4: the Neo1's 1,200 kg ran the axis to 1,600 kg).
    marks = base_marks(rows)
    fields = table_fields(rows, marks)
    mass, battery = [k for k, f in enumerate(fields) if f.entry is None]
    mass_ticks, mass_x = bar_scale(fields[mass], max(r.mass[2] for r in rows if not r.outlier))
    wh_ticks, wh_x = bar_scale(fields[battery], max(r.battery_wh for r in rows if r.battery_wh is not None))
    cells = {cell: T_CELLS[0] + k * T_CELLS[1] for k, cell in enumerate(TABLE_CELLS)}
    words = dict(fontsize=SCREEN_TEXT, color=SCREEN_INK)
    split = table_pages(rows)
    figures = []
    for p, lines in enumerate(split, 1):
        figure, axes = screen_page()
        # Counted over the robots with a mass (`listed`); those without, `without`, are not in the evaluation
        # (2026-10-30, E10.1 point 4). A type partly taken apart says how many of them, in type 2's form (2026-10-30,
        # E11.7: "… taken apart so far" ran off type 3's page).
        if taken and listed and taken < listed:
            robots = f"{taken} of its {listed} robots{' with a mass' if without else ''}"
        elif without:
            robots = f'all its {taken} robots with a mass'
        else:
            robots = f'its {len(rows)} robots'
        axes.text(0.4, 0.35, f'Robot type {robot_type}: {robots}, each drawn from its own parts ({p} of '
                             f'{len(split)})', fontsize=SCREEN_HEADING, va='top')

        # The heading in two tiers: the columns' titles, their units with them, white on the dark tier, each aligned as
        # its entries (a number's title from its field's left over its bar too); below them on the light tier the two
        # bars' scales (a line, its ticks, their numbers above them) and the five cells' names, on one foot.
        tier = T_BAND[0] + T_TIER
        axes.add_patch(Rectangle((0.25, T_BAND[0]), 15.5, T_TIER, facecolor=TABLE_HEAD, edgecolor='none'))
        axes.add_patch(Rectangle((0.25, tier), 15.5, T_BAND[1] - tier, facecolor=to_rgba(TABLE_HEAD, TABLE_SUB),
                                 edgecolor='none'))
        # every text of a tier on one baseline (a box's centre would lift a word with a descender, "Battery"); the
        # dark tier's in its middle, a capital's half height (TIER_CAP inches) below it
        title_at, foot = (T_BAND[0] + tier) / 2 + TIER_CAP, T_BAND[1] - 0.17
        for f in fields:
            if f.title:
                axes.text(f.left if f.entry is None else f.at, title_at, f.title,
                          ha='left' if f.entry is None else f.align, va='baseline', fontsize=SCREEN_TEXT,
                          color=ink_on(TABLE_HEAD))
        axes.text(cells[TABLE_CELLS[2]], title_at, 'Where its numbers come from', ha='center', va='baseline',
                  fontsize=SCREEN_TEXT, color=ink_on(TABLE_HEAD))
        for field, ticks, at in ((fields[mass], mass_ticks, mass_x), (fields[battery], wh_ticks, wh_x)):
            axes.plot([field.left, field.right], [T_BAND[1] - 0.04] * 2, color=SCREEN_INK, linewidth=0.8)
            for j, tick in enumerate(ticks):
                axes.plot([at(tick)] * 2, [T_BAND[1] - 0.04, T_BAND[1] - 0.11], color=SCREEN_INK, linewidth=0.8)
                # the first number from its tick rightwards, the last leftwards, the others centred: all in the field
                align = 'left' if j == 0 else 'right' if j == len(ticks) - 1 else 'center'
                axes.text(at(tick), foot, f'{tick:g}', ha=align, va='baseline', **words)
        for cell, x in cells.items():
            axes.text(x, foot, textwrap.fill(cell, 9), ha='center', va='baseline', linespacing=1.1, **words)

        # The rows: a group's heading dark on the light shade, over the scales' lines; a robot's row shaded every other
        # time, each of its numbers and words in its field, its mass a bar from its lowest to its highest with a dot at
        # its most likely (none for an outlier), its battery a bar from 0 ('no battery' over both of its fields).
        bottom = T_TOP + len(lines) * T_ROW
        for x in [mass_x(t) for t in mass_ticks] + [wh_x(t) for t in wh_ticks]:
            axes.plot([x, x], [T_BAND[1], bottom], color=TABLE_GRID, linewidth=0.8, zorder=1)
        shaded = False
        for k, line in enumerate(lines):
            top = T_TOP + k * T_ROW
            middle = top + T_ROW / 2
            if line[0] == 'group':
                axes.add_patch(Rectangle((0.25, top), 15.5, T_ROW, facecolor=to_rgba(TABLE_HEAD, TABLE_SUB),
                                         edgecolor='none', zorder=1.5))
                axes.text(T_NAME, _cap_base(middle, words['fontsize']),
                          JOINT_GROUPS[line[1]] + (' (continued)' if line[2] else ''), ha='left',
                          va='baseline', zorder=4, **words)
                shaded = False
                continue
            r = line[1]
            ground = TABLE_SHADE if shaded else 'white'           # the row's own background
            if shaded:
                axes.add_patch(Rectangle((0.25, top), 15.5, T_ROW, facecolor=TABLE_SHADE, edgecolor='none', zorder=0))
            shaded = not shaded
            for f in fields:
                if f.entry is not None:
                    axes.text(f.at, _cap_base(middle, words['fontsize']), f.entry(r), ha=f.align, va='baseline',
                              **words)
            joint_marks = row_marks(r)
            if joint_marks:
                joints = next(f for f in fields if f.title == 'Joints')
                axes.text(joints.at + MARK_PAD, _cap_base(middle, words['fontsize']), joint_marks, ha='left',
                          va='baseline', **words)
            low, likely, high = r.mass
            if not r.outlier:
                axes.add_patch(Rectangle((mass_x(low), middle - 0.06), mass_x(high) - mass_x(low), 0.12,
                                         facecolor=TABLE_BAR, edgecolor=SCREEN_INK, linewidth=0.6, zorder=2))
                axes.plot(mass_x(likely), middle, 'o', color=SCREEN_INK, markersize=6, zorder=3)
            if r.battery_wh is None:   # a robot that carries no battery (E16.2): no bar; its words from the bar's start
                # over both of its fields, on the row's own background, so that no line of the scale runs through them
                axes.text(fields[battery].left, _cap_base(middle, words['fontsize']), 'no battery', ha='left',
                          va='baseline', zorder=4, bbox=dict(facecolor=ground, edgecolor='none', pad=2), **words)
            else:
                axes.add_patch(Rectangle((fields[battery].left, middle - 0.09), wh_x(r.battery_wh) - fields[battery].left,
                                         0.18, facecolor=TABLE_BAR, edgecolor='none', zorder=2))
            width, height = T_CELL
            for cell, x in cells.items():   # a cell in as many stripes as its rows have bases
                bases = r.bases[cell]
                for j, base in enumerate(bases):
                    axes.add_patch(Rectangle((x - width / 2 + j * width / len(bases), middle - height / 2),
                                             width / len(bases), height, facecolor=BASES[base][1], edgecolor='none',
                                             zorder=2))
                axes.add_patch(Rectangle((x - width / 2, middle - height / 2), width, height, facecolor='none',
                                         edgecolor=SCREEN_INK, linewidth=0.6, zorder=3))

        # The key: the four colours of the cells in a line, then what the marks mean.
        y, x = bottom + 0.14, 0.4
        for text, colour in BASES.values():
            axes.add_patch(Rectangle((x, y), 0.32, 0.22, facecolor=colour, edgecolor=SCREEN_INK, linewidth=0.6))
            axes.text(x + 0.42, _cap_base(y + 0.11, words['fontsize']), text, ha='left', va='baseline', **words)
            x += 0.42 + len(text) / SCREEN_CHARS + 0.45
        # An outlier's mark and reason on the page that holds its row (E30 point 5).
        reasons = dict.fromkeys(outliers[line[1].name] for line in lines if line[0] == 'robot' and line[1].outlier)
        # The bases of the page's robots on wheels, each with its mark, in the order of the marks.
        bases = [b for b in marks if any(line[0] == 'robot' and line[1].base == b for line in lines)]
        # The marks the page's rows carry, and only those, explained after the key.
        on_page = [line[1] for line in lines if line[0] == 'robot']
        explained = table_marks(any(r.shares for r in on_page), any(r.lift for r in on_page),
                                [(marks[b], b) for b in bases], reasons)
        screen_text(axes, 0.4, y + 0.36, TABLE_KEY + (f' {explained}' if explained else ''), 15.2)
        figures.append(figure)
    return figures


def draw_screen_pages(pages: list, folder: str, params: Params) -> list:
    """Every page of `pages`, as (file name, figure), into `folder`; returns the names."""
    for name, figure in pages:
        save(figure, os.path.join(folder, name), params.output.dpi)
    return [name for name, _ in pages]


def taken_apart_type_pages(stem: str, apart: PartsTakenApart, robot_type: int, register: list | None,
                           outliers: dict | None = None, drawn: PartsTakenApart | None = None) -> list:
    """The pages 01 draws of a robot type with a parts file, as (file name, figure), each name beginning with `stem`
    (its folder and name in `output.schemas_dir`): its robots' table, then where its kinds of part sit, as type 1's
    (Matthias, 2026-10-30, "Yes, as type 1's"). How many of its robots of the register are taken apart: those whose
    versions are all robots of its parts file, counted over those with a mass (one without is not in the evaluation,
    2026-10-30, E10.1 point 4). The outliers (E30): `register` without them, so that they are not counted; their rows
    in the table marked (`outliers`, outlier_names); where its kinds of part sit as 02 draws it (`drawn`, the parts
    without them; `apart` where not given)."""
    of_type = [r for r in register or [] if robot_type in r.types]
    with_mass = [r for r in of_type if None not in r.mass]
    taken = sum(bool(r.taken_apart) and all(v in apart.robots for v in versions(r.taken_apart)) for r in with_mass)
    pages = [(f'{stem}_robots_{k}.png', figure) for k, figure in
             enumerate(robots_table_pages(apart, robot_type, taken, len(with_mass), len(of_type) - len(with_mass),
                                          outliers), 1)]
    shown = apart if drawn is None else drawn
    return pages + [(f'{stem}_robot.png', robot_type_page(shown, robot_type)),
                    (f'{stem}_kinds_of_part.png', kinds_page(shown, robot_type))]


def former_page_types(with_pages: tuple, aparts: dict) -> list:
    """The robot types of `with_pages` 01 still draws with its former pages of the workbook's anchor robot (its category
    page, its page in the shared lists, its robot in one view): those with no parts file (`aparts`, robot type -> its
    robots taken apart)."""
    return [n for n in with_pages if n not in aparts]


def file_name(category: Category) -> str:
    """The page of a category: '1_compact_research_developer.png'."""
    return f"{category.number}_{re.sub(r'[^a-z0-9]+', '_', category.name.lower()).strip('_')}.png"


def main() -> int:
    """Read and check the workbook, then draw the overview, one page per category and the faults."""
    try:
        params = current()
        book = read_workbook(absolute(params.data.workbook), params)
    except (ParameterError, WorkbookError) as error:
        print(error, file=sys.stderr)
        return 1

    faults = check_workbook(book, params)
    try:
        lists = read_shared_lists(absolute(params.data.shared_lists))
        faults += check_shared_lists(book, lists, params)
    except WorkbookError as error:
        lists = None
        print(f'{error} The shared-lists pages are not drawn.')
    # The element recipes, and the battery as cells only that the robot pages draw from them.
    recipes = None
    if lists is not None:
        try:
            recipes = read_element_recipes(absolute(params.data.element_recipes))
            faults += (check_element_recipes(recipes, params) + check_battery_cells(book, lists, recipes, params)
                       + check_material_recipes(book, lists, recipes, params))
        except WorkbookError as error:
            print(f'{error} The robot pages show the battery rows as the workbook gives them.')
    # The register of every known humanoid robot, and the robot types some of whose robots it names as taken apart.
    register, types, listed = None, [], ()
    try:
        register = read_register(absolute(params.data.register))
        types = types_taken_apart(absolute(params.data.register))
        listed = tuple(type_sheet_numbers(absolute(params.data.register)))   # the types with a sheet Type n
    except WorkbookError as error:
        print(f'{error} The register is not checked.')
    # Each of those robot types taken apart: its parts file read and checked here; drawn by 02.
    aparts = {}
    if lists is not None:
        for category in book.categories:
            if category.number not in types:
                continue
            try:
                apart = read_parts_taken_apart(parts_path(params, category))
                faults += (check_parts_taken_apart(apart, lists, params)
                           + check_local_material_data(apart, params)
                           + check_encoder_joint_consistency(apart))
                if recipes is not None:
                    faults += check_grades(apart, recipes, params)
                aparts[category.number] = apart
            except WorkbookError as error:
                print(f'{error} Robot type {category.number} taken apart is not checked.')
    # Each robot type taken apart over its robots of every file read (E11.7 point 4); types 1 and 2 their own file,
    # unchanged. Its robots tables list them all; what is drawn is without the outliers of composition.outliers, which
    # are named, not counted (Matthias, 2026-11-04, "Ok it is neo. It should be out. Mark it as outlier."; E30).
    views = {n: v for n in aparts if (v := type_parts(aparts, register, n)) is not None}
    outliers = outlier_robots(register, params)
    out_names = outlier_names(outliers, params)
    counted = None if register is None else [r for r in register if r not in outliers]
    drawn = {n: without_robots(v, out_names) for n, v in views.items()}
    # The register against the robots taken apart and the outliers of the setting; then each of its sheets Type n.
    if register is not None:
        named = {number: list(a.robots) for number, a in aparts.items()}
        faults += (check_register(register, params, named)
                   + check_outliers(register, params)
                   + check_register_pta_mass(register, aparts, params))
        try:
            faults += check_type_sheets(absolute(params.data.register), register, params, named)
        except WorkbookError as error:
            print(f'{error} Its sheets of robot types are not checked.')
    sources = absolute(params.data.sources_dir)
    reports = {c.number: category_report(c.number, sources) for c in book.categories}
    out = absolute(params.output.schemas_dir)
    # One kg scale for the materials of all six robots: the largest bound, or the largest kilograms not allocated.
    scale_kg = None
    if lists is not None:
        scale_kg = max([bounds(rows)[1] for ml in book.materials_lists.values()
                        for rows in material_rows(ml, lists, recipes).values()]
                       + [by_material(ml, lists, recipes).get(NOT_ALLOCATED, 0)
                          for ml in book.materials_lists.values()] + [1])

    # The pages (2026-10-29: the overview, the notes and the faults by his figure rules; robot type 1 as 02 draws it;
    # pages only for the robot types `output.robot_types_with_pages` names, "Type 1 only").
    with_pages = params.output.robot_types_with_pages
    pages = [('overview_1.png', overview_flow(register, drawn, params)),
             ('overview_2.png', overview_types(book, faults, reports, drawn, params, counted, listed, outliers)),
             ('notes.png', notes_page(params)),
             # How a robot is taken apart, the four groups and their parts (Matthias, 2026-11-08, "I waht schemas for
             # this. So that you have documented this once for all!!", "Yes do it").
             ('taken_apart.png', taken_apart_page())]
    pages += [(f'faults_{k}.png', figure) for k, figure in enumerate(fault_pages(faults), 1)]
    former = former_page_types(with_pages, views)
    for category in book.categories:
        if category.number not in with_pages:
            continue
        stem = os.path.join('categories', file_name(category)[:-len('.png')])
        if category.number not in former:
            # A robot type taken apart: the pages of its robots, as type 1's (2026-10-30, "Yes, as type 1's").
            pages += taken_apart_type_pages(stem, views[category.number], category.number, counted, out_names,
                                            drawn[category.number])
            continue
        # A robot type whose steps have not begun: its former pages, of the workbook's anchor robot.
        parts_list = book.parts_lists.get(category.number)
        draw_category(category, parts_list, reports[category.number], faults, os.path.join(out, f'{stem}.png'),
                      params)
        if lists is not None and parts_list is not None:
            draw_shared_lists(category, parts_list, book.materials_lists.get(category.number), lists, faults,
                              os.path.join(out, f'{stem}_shared_lists.png'), params)
            draw_robot(category, parts_list, book.materials_lists.get(category.number), lists,
                       os.path.join(out, f'{stem}_robot.png'), params, scale_kg, recipes)
    written = draw_screen_pages(pages, out, params)

    print(f'{len(book.categories)} categories, '
          f'{sum(len(pl.parts) for pl in book.parts_lists.values())} parts and '
          f'{sum(len(ml.materials) for ml in book.materials_lists.values())} materials read from '
          f'{params.data.workbook}.')
    if lists is not None:
        print(f'{len(lists.parts)} parts and {len(lists.materials)} material names placed in '
              f'{params.data.shared_lists}.')
    print(f'{len(faults)} fault(s) found.' if faults else 'No fault found.')
    for fault in faults:
        print(f"  sheet '{fault.sheet}', row {fault.row}: {fault.text}")
    print(f"Drawn into {params.output.schemas_dir}/: {', '.join(written)}.")
    return 0


if __name__ == '__main__':
    raise SystemExit(main())
