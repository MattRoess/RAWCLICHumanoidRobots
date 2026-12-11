"""
Builder of data/researched/humanoid_register.xlsx: every known humanoid robot, each with its one or two robot types.

**Copyright notice:** Copyright © 2026 Empa, Matthias Roesslein
**Licence:** CC BY 4.0, Creative Commons Attribution 4.0 International; the full text is in `LICENSE`
at the root of the repository.

Matthias, 2026-10-28: "I want that all know humanoid robots at the end can be assigned to types. It should be possible
also to assign themeven they are out of limts. Nothing is left behind as the field is fluid and changes fast"; then the
rules he set while the robots were read (documentation/claude/EVIDENCE.md E4 to E4.11): the use first, the size second;
wheels accepted, an upper body only not; one entry for one robot ("No double counting use just 1"), also when two
makers sell it under two names; a robot in at most two types ("Double assignment means 1 robot can be two types");
industry listed gives type 3; security alone type 6; "Below 15 kg not part of the type 1".

Then, 2026-10-29: "I want the all the know type 1 robots are integrated and included in the run" and "There has to be
an excel sheet where all the robots of the different types are fully listed. For now it has to be just all for type 1."

WHAT IT DOES
------------
It writes the register: one row per robot of the humanoid.guide catalogue (349, as read on 2026-10-28) and the five
robots the catalogue lacks (numbered 350 to 354), each with its types, its form, its mass as a minimum, mode and
maximum, and where in EVIDENCE.md it was decided. The decisions are held here, one line per robot (DECISIONS): a
change is made in this file, not in the .xlsx, where it would be lost at the next run.

Beside the sheet Robots (all robots), the sheet Type 1: every robot whose types include 1, as its leading or its
second type, with every cell of its row in Robots and one more, "In the run": what 02_composition.py does with it
(drawn with its own rows of the parts file, which every robot of type 1 has since 2026-10-29). 02 draws robot type 1
over the robots of this sheet; 01 checks that it lists exactly the robots of type 1 of the sheet Robots, as they
are there. The sheet Type 2 the same for robot type 2 (2026-10-29), none of its robots taken apart yet: 02 draws type
2 from the workbook, and the sheet says so of each. A robot of 00's setting `composition.outliers` (the Neo1, since
2026-11-05; EVIDENCE.md E30) says "not drawn: an outlier" in the sheet of each of its types, also where it is taken
apart.

WHAT IT READS AND WRITES
------------------------
It reads the catalogue (`data.humanoid_guide`, data/raw/humanoid_guide_2026-10-28.xlsx, sheet Catalogue) and writes one
file, the path of `data.register` (data/researched/humanoid_register.xlsx, git-ignored; sheets About, Robots, Type 1
and Type 2), replacing the file there.

WHERE IT SITS
-------------
It is not a stage of the model: it writes one of the model's inputs, so it stands in tools/ and has no number.
01_schemas.py reads and checks the register; 02_composition.py draws robot type 1 over its robots. Press Run: no
arguments. Importing this file writes nothing; tests/test_make_humanoid_register.py checks that what it writes passes
01's checks and equals the file on disk.
"""
import os
import re
import sys

import openpyxl
from openpyxl.styles import Alignment, Font, PatternFill

# The project's root, so that its settings (src/params_schema.py) can be imported when this file is run from tools/.
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
if ROOT not in sys.path:
    sys.path.insert(0, ROOT)
from src.params_schema import Params, absolute, current  # noqa: E402

HEADING_FILL = PatternFill('solid', fgColor='FFEEEEEE')   # the grey of every sheet's first row
ABOUT_WIDTH = 150                                          # the width of the About sheet's column, in characters

# --- About ----------------------------------------------------------------------------------------------------------
ABOUT = [
    'The register of every known humanoid robot, each with its one or two robot types',
    None,
    'Built by tools/make_humanoid_register.py from the humanoid.guide catalogue as read on 2026-10-28 '
    '(data/raw/humanoid_guide_2026-10-28.xlsx) and the decisions held in the builder. Every decision with its reason '
    'and Matthias\'s words: documentation/claude/EVIDENCE.md, the section named in the column "Decided in".',
    None,
    'Types: the robot types of the workbook\'s sheet Taxonomy, 1 to 6, at most two, the leading one first. Entry: '
    'empty for a robot with types; "not assigned: ..." for a robot left out, with why; "the same robot as n" for a '
    'second entry of one robot (counted once, as entry n).',
    'Mass: as the catalogue (or the source of an added robot) states it, second-hand; minimum, mode and maximum the '
    'stated mass +- 1 kg (as the X1\'s and N1\'s own masses, EVIDENCE.md E2.8e) or the stated range; empty where no '
    'mass is stated.',
    'No mass stated: a robot no source gives a mass, or whose source calls its mass unknown, has none: it is listed '
    'but not in the evaluation (2026-11-01, "A stated mass", EVIDENCE.md E12.4): the PrimeBOT Q1 (its estimate of '
    'E5.17 taken out) and the Clone Alpha (its catalogue\'s text: "The weight of the robot is not specified").',
    'Taken apart as: the rows of its type\'s parts file (data/researched/<n>_<name>/parts_taken_apart.xlsx) that are '
    'this robot, for every robot of type 1 and the robots of types 2, 3 and 4 taken apart so far (a robot of types 3 '
    'and 4 in the file of its first type among them); a robot in several versions '
    'names each, separated by "; ", each drawn as often (the Booster K1\'s two batteries, the GR-1\'s one or two '
    'cameras).',
    None,
    'Sheet Type 1: every robot of the sheet Robots whose types include 1 (leading or second), with every cell of its '
    'row there, and "In the run": what 02_composition.py does with it, "drawn: its own parts". 02 draws robot type 1 '
    'over the robots of this sheet, each as often.',
    'Sheet Type 2: every robot whose types include 2, as the sheet Type 1. Since 2026-10-30 96 taken apart, each '
    '"drawn: its own parts", robot type 2 drawn over them; the Xialan S0 "not drawn: no mass stated": a robot without '
    'a mass is not in the evaluation (Matthias, 2026-10-30: "If there is no mass then it should not be taken into the '
    'evaluation").',
    'Sheets Type 3 and Type 4 (2026-10-30, "Yes, together", EVIDENCE.md E10.1; batch 1 entered on "Yes, build it", '
    'E11.7): every robot whose types include 3, or 4, as the sheet Type 1. "drawn: its own parts" where its rows stand '
    "in the parts file of one of its types (types 1 to 6); \"not drawn: not yet taken apart\" of the others with a "
    'mass, their types drawn from the workbook until all are; "not drawn: no mass stated".',
    'Sheets Type 5 and Type 6 (2026-11-01, "Yes, agree both", "Find all the data for 5 and 6 and then fill in the data '
    'in the respective sheets", EVIDENCE.md E16.6): every robot whose types include 5, or 6, as the sheet Type 3; '
    'since 2026-11-04 the hydraulic Atlas (old), Nadia and Neo1 taken apart too (EVIDENCE.md E27.7, "Yes, build it"); '
    'TITAN without a stated mass.',
    'Outliers (Matthias, 2026-11-04, of the Neo1: "Ok it is neo. It should be out. Mark it as outlier."; EVIDENCE.md '
    'E30): a robot named in the setting composition.outliers of src/params_schema.py stays in the register and in its '
    'parts file, and in the sheet of each of its types says "not drawn: an outlier", also where it is taken apart.',
]

# --- The sheets of robot types --------------------------------------------------------------------------------------
# The robot types whose robots are listed in a sheet of their own, "Type n". Matthias, 2026-10-29: "For now it has to
# be just all for type 1"; then for type 2, "Yes, as proposed" (type 2 as type 1, step 5); 2026-10-30 types 3 and 4,
# "Yes, together", "Yes, build it" (EVIDENCE.md E10.1 point 1); 2026-11-01 types 5 and 6, "Yes, agree both", "Find all
# the data for 5 and 6 and then fill in the data in the respective sheets" (E16.6).
TYPES_LISTED = (1, 2, 3, 4, 5, 6)
TYPE_SHEET = 'Type {}'
# What a sheet Type n says of a robot in 02's run, by what 02 does with it (01_schemas.py checks the same four).
IN_RUN_OWN = 'drawn: its own parts'
# A robot without a mass is not in the evaluation, in every sheet, also while its type is drawn from the workbook
# (Matthias, 2026-10-30: "If there is no mass then it should not be taken into the evaluation"; E10.1 point 4).
IN_RUN_NOT = 'not drawn: no mass stated'
IN_RUN_WORKBOOK = 'not drawn: its type drawn from the workbook, none of its robots taken apart yet'
# A robot with a mass of a type some of whose robots are taken apart, itself not yet (2026-10-30, "Yes, build C", Q4):
# its type drawn from the workbook until every robot of it with a mass is taken apart (Q2).
IN_RUN_LATER = 'not drawn: not yet taken apart'
# An outlier of the setting composition.outliers, also where it is taken apart: listed, not drawn (Matthias, 2026-11-04,
# "Ok it is neo. It should be out. Mark it as outlier."; EVIDENCE.md E30 point 2).
IN_RUN_OUTLIER = 'not drawn: an outlier'

# --- Robots ---------------------------------------------------------------------------------------------------------
HEADINGS = ['Number', 'Robot', 'Maker', 'Country', 'Status', 'Height (cm)', 'Mass (kg), stated', 'Mass min (kg)',
            'Mass mode (kg)', 'Mass max (kg)', 'Mass basis', 'Types', 'Form', 'Entry', 'Taken apart as',
            'Decided in', 'Source', 'Commercial tier', 'Fleet prior weight']
WIDTHS = [8, 26, 28, 12, 22, 12, 14, 10, 10, 10, 34, 8, 16, 34, 14, 16, 50, 22, 16]
IN_RUN_WIDTH = 80   # the width of the sheet Type 1's column "In the run", in characters

# Commercial tier and Dirichlet fleet-average prior weights (R1, 2026-12-11, Counterpoint Research / IDC 2025-2026
# empirical anchor: top-5 commercial vendors account for 85-86 % of shipments; single-robot 02/03 distributions still
# draw across active robots while 04 consumes the correlated Dirichlet fleet-average).
COMMERCIAL_TIERS = ('commercial', 'early_commercial', 'prototype', 'heavy_wheeled_gt200kg', 'excluded_fleet',
                    'not_in_run')
TIER_WEIGHTS = {
    'commercial': 1.00,
    'early_commercial': 0.50,
    'prototype': 0.15,
    'heavy_wheeled_gt200kg': 0.15,
    'excluded_fleet': 0.00,
    'not_in_run': 0.00,
}
# Retired or tethered hydraulic laboratory rigs excluded from 2025-2040 autonomous fleet averages (R1 Option A):
# #44 Atlas (old) retired hydraulic platform (2016-2024); #202 IHMC Nadia tethered battery-less hydraulic lab rig.
EXCLUDED_FLEET_RIGS = frozenset({44, 202})
# Commercial volume shippers / deployments verified in the 2025-2026 shipment sweep (Counterpoint/IDC/maker pages)
# whose Oct 2026 catalogue status still read "Prototype".
VERIFIED_COMMERCIAL_2026 = frozenset({6, 54, 105, 107, 116, 117, 120, 163, 234, 324, 325})
# Verified commercial pilot / factory-pre-production flagships whose Oct 2026 catalogue status still read "Prototype".
VERIFIED_EARLY_COMMERCIAL_2026 = frozenset({1, 32, 98, 222, 223})
MIN_FLEET_MASS_KG = 15.0
MAX_STANDARD_MASS_KG = 200.0

# The robots the catalogue lacks, read from their makers or from the workbook's sources (EVIDENCE.md E4.11):
# number -> (robot, maker, country, status, height in cm, mass in kg as stated, source).
ADDED = {
    350: ('N1', 'Fourier', 'China', 'In production', '130', '38',
          'https://support-old.fftai.com/en/docs/GR-X-Humanoid-Robot/Fouriern1/N1_Introduction/'),
    351: ('Fuxi', 'NORINCO', 'China', 'Prototype', '180', '90',
          'https://defensemirror.com/news/41857/China___s_NORINCO_Unveils____Fuxi____Humanoid_Battlefield_Robot'),
    352: ('H1', 'Unitree Robotics', 'China', 'In production', '180', '47', 'https://www.unitree.com/h1'),
    353: ('Walker S', 'UBTECH Robotics', 'China', 'In production', '170', '',
          'https://www.ubtrobot.com/en/humanoid/products/walker-s'),
    354: ('PR-OMNI', 'Perceptyne', 'India', 'Pre-order', '157', '120', 'https://www.perceptyne.com/product/omni'),
}

# The robots taken apart, robot type by robot type: number -> the name of its own rows in its type's parts file
# (data/researched/<n>_<name>/parts_taken_apart.xlsx). Type 1: every robot (Matthias, 2026-10-29, "Yes, build it",
# EVIDENCE.md E5.12 to E5.19); type 2: batch 1 (2026-10-30, "Yes, agree E6.8", "Yes, build C") and batch 2
# (2026-10-30, "Yes, agree E7.5", "Yes, build it"; the Alice as the ALICE 4, the Atom Max as DOBOT's Atom, the
# "Kepler" as the K1, E7.3 question 3) and batch 2b (2026-10-30, "Yes, agree E8.3", "Yes, build it"; the Omni kept in
# type 2, E8.2) and its 43 robots on wheels (2026-10-30, "Yes, agree E9.6", "Yes, build it"). A robot in several
# versions names each, separated by '; ', each drawn as often: the Booster K1 with
# its 5 Ah and its 2 Ah battery (E5.14, point 2), the GR-1 with one or two depth cameras (E6.8 point 8), the H2-X with
# an Intel Core i7 or an Orin NX as its second computer (E7.5 point 12), the Walker Tienkung "Voice & Vision" or
# "Embodied intelligence" (E8.2 question 4). No brackets or commas in a name: 04 reads the names from between brackets,
# by commas.
TAKEN_APART = {1: {
    16: 'AgiBot X1', 19: 'ROBOTIS AI Sapiens K1', 23: 'AKINROBOTICS AKINCI-5', 37: 'Menlo Asimov 1',
    38: 'Menlo Asimov 2', 54: 'Booster T1', 55: 'Booster T2', 57: 'Noetix Bumi', 85: 'Noetix E1', 102: 'Unitree G1',
    103: 'Unitree G1+', 143: 'JAKA π', 147: 'ROBOTIS K0', 148: 'Booster K1 5 Ah; Booster K1 2 Ah',
    168: 'Light Origins LightBot-0', 175: 'DOBOT LUMO', 212: 'Nori L3', 231: 'PHYBOT C1', 234: 'EngineAI PM01',
    246: 'AgiBot QUESTER1', 260: 'Leju Roban2', 268: 'RoboParty Roboto Origin',
    269: 'RoboParty RP1', 279: 'Fauna Sprout', 281: 'StarBot Astra', 308: 'WL Robotics Totan O1', 311: 'Unitree R1',
    332: 'TOPSTAR Xiao Tuo', 343: 'YMBOT E3', 350: 'Fourier N1',
}, 2: {
    25: 'AeiROBOT ALICE 4', 47: 'DOBOT Atom', 53: 'MirrorMe Bolt', 69: 'Xiaomi CyberOne', 80: 'Deep Robotics DR01',
    98: 'Figure AI Figure 03', 116: 'Fourier GR-1 one camera; Fourier GR-1 two cameras', 117: 'Fourier GR-2',
    119: 'Unitree H1-2', 120: 'Unitree H2', 121: 'Unitree H2 Plus',
    123: 'Unitree H2-X Core i7; Unitree H2-X Orin NX', 132: 'HONOR D1', 134: 'Simplexity I-Series',
    135: 'ROBROS IGRIS-C', 144: 'JCBOT JingChu', 151: 'KAIST Humanoid', 153: 'PAL Kangaroo', 157: 'Kepler K1',
    158: 'Kepler K2', 163: 'Leju Kuavo 5', 170: 'LimX CL', 171: 'LimX Oli', 176: 'LimX Luna', 177: 'Lumos LUS2',
    180: 'MagicLab MagicBot Gen1', 199: 'VinMotion Motion 2', 203: 'Zhejiang NAVAI-I3', 210: 'Digit Nezha P01',
    216: 'X-Humanoid Omni', 221: 'Tesla Optimus Gen 3', 222: 'Tesla Optimus Gen 2', 223: 'Tesla Optimus V2.5',
    224: 'Cyan Robotics Orca', 229: 'Sanctuary Phoenix', 232: 'PHYBOT M1', 244: 'OpenLoong Qinglong', 256: 'PAL REEM-C',
    265: 'Robotera L7', 271: 'EngineAI SE01', 272: 'Zeroth Sean', 276: 'Siasun Songxing', 285: 'Unitree Superman',
    290: 'PAL TALOS', 294: 'Westwood THEMIS', 297: 'X-Humanoid TianGong Ultra', 298: 'Tlibot Tianzhen Z1',
    299: 'X-Humanoid Tien Kung 2.0', 300: 'X-Humanoid Tien Kung 3.0', 302: 'Tlibot T1', 323: 'DroidUp Walker II',
    326: 'Walker Tienkung Vision; Walker Tienkung Embodied', 352: 'Unitree H1',
    # The robots on wheels (2026-10-30, "Yes, agree E9.6", "Yes, build it"; EVIDENCE.md E9.6, E9.7): the AICO 2, the
    # RB-Y1 and the R1-D in two versions each (E9.2 point 2), the H2-D as its Flagship and the G1-D as its Ultimate.
    13: 'AgiBot A2-W', 15: 'AgiBot G1', 20: 'ROBOTIS AI Worker', 21: 'Flexiv AICO 2-4; Flexiv AICO 2-10', 34: 'PAL ARI',
    35: 'KIT ARMAR-7', 40: 'Astribot S1', 41: 'Astribot T1', 42: 'ELU.AI AstroDroid AD-01', 49: 'Honda Avatar',
    60: 'CASBOT W1', 68: 'Toyota CUE7', 82: 'RealMan Dual-Arm Lift', 86: 'Tangible Robots Eggie',
    92: 'Feather Robotics Feather', 104: 'Unitree G1-D Ultimate', 105: 'AgiBot G2', 122: 'Unitree H2-D Flagship',
    179: 'MagicLab MagicBot D1', 184: 'Blue Worm Mantis Standard', 200: 'Spirit AI Moz1', 230: 'Sanctuary Phoenix Gen 8',
    247: 'Galaxea R1 Pro', 248: 'Unitree R1-A5-D; Unitree R1-A7-D',
    251: 'Rainbow Robotics RB-Y1 A; Rainbow Robotics RB-Y1 M', 252: 'Pollen Robotics Reachy 2',
    253: 'RealMan RealBot-01', 254: 'RealMan RealBot-L2', 255: 'RealMan RealBot-S2', 295: 'PAL TIAGo Pro',
    307: 'Tokyo Robotics Torobo', 312: 'Lanxin VB1-I', 313: 'Lanxin VB2', 314: 'Dexmate Vega 1 Pro',
    315: 'Lanxin VersaBot VB-1', 318: 'Yue Quan Bionics W-Bot', 335: 'Tlibot Y1', 336: 'Tlibot Y2-B', 337: 'Tlibot Y2-P',
    340: 'Yunmu YMBot D', 341: 'Yunmu YMBot D2', 342: 'Yunmu YMBot D4', 349: 'PsiBot ψ-SynRobot',
}, 3: {
    # Types 3 and 4's batch 1 (2026-10-30, "Yes, agree E11.6", "Yes, build it": EVIDENCE.md E11.7), each robot in the
    # file of its first type among 3 and 4 (E11.7 point 1).
    3: 'NEURA 4NE1 Gen 3', 4: 'NEURA 4NE1 Gen 3.5', 5: 'NEURA 4NE1 Gen 4', 7: 'AgiBot A2 Max',
    10: 'PNDbotics Adam Lite', 11: 'PNDbotics Adam SP', 12: 'Hexagon AEON', 18: 'Agile Robots Agile One',
    22: 'AIDOL Lab AIDOL', 26: 'AeiROBOT ALICE M1', 28: 'TeknTrash ALPHA', 29: 'AI² Robotics AlphaBot 2', 31: 'Anigon',
    32: 'Apptronik Apollo', 33: 'Apptronik Apollo 2', 43: 'Boston Dynamics Atlas', 51: 'NEUBILITY Billi',
    56: 'Borg Robotics Borg 01', 58: 'Wandercraft CALVIN-40',
    # Batch 2 (2026-11-01, "Yes, agree E12.5", "Yes, build it": EVIDENCE.md E12.6): 18 robots in type 3's file.
    62: 'Elite Robots Centaur-G1', 63: 'Donut Cinnamon 1', 66: 'UBTECH Cruzr S2', 67: 'UBTECH Cruzr Y1',
    71: 'CYBORG RO1 SE; CYBORG RO1 PRO', 72: 'CYBORG WO1',
    73: 'Sharpa D01', 75: 'Richtech Robotics Dex', 76: 'BOSHIAC DexBot', 77: 'Agility Digit',
    78: 'Agility Digit 5', 81: 'DEEP Robotics DR02; DEEP Robotics DR02 Pro', 83: 'Duatic Alpha',
    84: 'Siasun DUCO', 88: 'Addverb Elixis', 89: 'Addverb Elixis-W', 90: 'Genesis AI Eno', 93: 'AVIC Fengxing-001',
    # Types 5 and 6's entry (2026-11-01, "Yes, agree both", E16.6): batch 3's robots of types 5 and 6 whose first type
    # among 3 and 4 is 3, in type 3's file as E15.3 gives them.
    152: 'Kawasaki Kaleido 9', 195: 'Noble Machines Moby', 228: 'Foundation Phantom MK1',
    # Batch 3 (2026-11-02, "E15's entry", "Move on": EVIDENCE.md E15.7): 54 robots in type 3's file, each in the file of
    # its first type among 3 and 4; a robot of no stated form on legs and on wheels, each as often (E15.6 question 2).
    97: 'Figure AI Figure 02', 100: 'Holiday Robotics Friday', 106: 'AgiBot G2 Max', 107: 'Galbot G1',
    108: 'Galbot ET1', 109: 'Galbot S1', 110: 'Persona AI Gen 1', 111: 'Generative Bionics GENE.01', 112: 'Gento Luna',
    113: 'Geek+ Gino 1', 114: 'GAC GoMate', 115: 'GAC GoMate Mini', 127: 'Humanoid HMND 01 Bipedal',
    133: 'Huashu HSR-ER-HR705', 137: 'XPENG IRON 2025', 141: 'JAKA K1', 142: 'JAKA Kargo', 146: 'Zeroth Jupiter',
    154: 'LG KAPEX', 156: 'Galaxea Kengo', 160: 'Kinisi KR1', 165: 'Moon Dynamics L1', 167: 'Glroad Laborer M1',
    181: 'MagicLab MagicBot X1', 186: 'Matrix Robotics Matrix-1', 189: 'Mentee MenteeBot 2024',
    190: 'Mentee MenteeBot V3', 197: 'O-ID Modular', 204: 'Zhejiang Navigator 2', 208: 'NeodraDynamics Neo1',
    209: 'Galaxea NEXO',
    213: 'Sharpa North', 215: 'ugo Nova', 226: 'Pink Robotics P0', 239: 'PsiBot Psi V1', 241: 'Pudu D9',
    242: 'XPENG PX5', 245: 'X Square QUANTA X2', 249: 'AgiBot RAISE A1', 250: 'NineRay RayNex G3',
    258: 'RoboScience REX G1', 262: 'Oversonic RoBee', 263: 'Roboligent Robin', 264: 'Robo Robotics ROBO-T1',
    273: 'Ati Sherpa Mecha', 275: 'EIR SkyWalker 2 on legs; EIR SkyWalker 2 on wheels', 278: 'Muks Spaceo Pro',
    280: 'Robotera Star1', 287: 'WorkFar Syntro', 305: 'PaXini Tora DoubleOne P; PaXini Tora DoubleOne X',
    319: 'DexForce W1 Pro', 320: 'Walden Robotics Walden', 325: 'UBTECH Walker S2', 348: 'PL-Universe Zeus 1',
    354: 'Perceptyne PR-OMNI',
}, 4: {
    1: '1X NEO', 6: 'AgiBot A2', 8: 'AgiBot A3 Ultra', 9: 'Andromeda Abi', 14: 'AgiBot A3',
    17: 'AgiBot X2; AgiBot X2 Ultra', 45: 'DOBOT Atom 153 cm', 46: 'Vbot ATOM',
    # Batch 2 (2026-11-01, "Yes, agree E12.5", "Yes, build it": EVIDENCE.md E12.6): 8 robots in type 4's file.
    59: 'CASBOT 02; CASBOT 02 EDU', 61: 'CasiVision CASIVIBOT', 64: 'LG CLOiD', 74: 'XYZ DEUX', 79: 'Noetix Dora',
    91: 'Realbotix F-Series', 94: 'FF Futurist',
    95: 'FF Master Classic Edu; FF Master Classic Ultra',
    # Batch 3 (2026-11-02, E15.7): 58 robots in type 4's file; the Pudu D7 of 2024 and of 2026 and the U1 Pro male and
    # female each as often (E15.2 point 7).
    99: 'Pudu FlashBot Arm', 101: 'Futuring 2 on legs; Futuring 2 on wheels', 118: 'Fourier GR-3',
    125: 'Haier HIVA Haiwa', 129: 'Noetix Hobbs W1', 130: 'HONOR', 131: 'HONOR A1', 136: 'XPENG IRON 2024',
    139: 'Weave Isaac 1', 145: 'Jingchu Elf', 150: 'KinetixAI KAI on legs; KinetixAI KAI on wheels',
    155: 'Keenon XMAN-R1', 161: 'Knowin-X1', 162: 'Leju KUAVO 5-W', 164: 'Leju Kuavo-my', 166: 'Glroad Laborer C1',
    173: 'HECbot Lumen H1', 174: 'HECbot Lumen S1 on legs; HECbot Lumen S1 on wheels', 178: 'MagicLab MagicBot',
    182: 'MagicLab MagicBot Z1', 183: 'GigaAI Maker H01', 185: 'UniX Martian', 188: 'Sunday MEMO',
    194: 'Enchanted Tools Mirokaï', 198: 'AiMOGA Mornine', 201: 'Noetix N2', 205: 'GENISOM NE01', 206: '1X NEO Beta',
    207: '1X NEO Gamma', 211: 'Lumos NIX', 217: 'SwitchBot Onero H1', 237: 'PrimeBOT T1', 238: 'PL-Universe ProWhite',
    240: 'Pudu D7 2024; Pudu D7 2026', 259: 'Robot.com RNoid', 261: 'Robbyant R1', 267: 'ROBOTERA Q5',
    270: 'EngineAI SA02 on legs; EngineAI SA02 on wheels', 277: 'Muks Spaceo M1', 283: 'StarBot Nova',
    284: 'Sulu.be Steve on legs; Sulu.be Steve on wheels', 286: 'Syntheva Synthia', 291: 'iHub TARA GEN1',
    293: 'Tau Robotics Tau Humanoid', 310: 'UBTECH U1 Pro male; UBTECH U1 Pro female', 317: 'Tuesday Labs Voxel',
    321: 'UBTECH Walker C', 322: 'UBTECH Walker C1', 324: 'UBTECH Walker S1', 328: 'Yue Quan X-Bot', 330: 'BYD Xiao Di',
    331: 'Tencent Xiao Liu on legs; Tencent Xiao Liu on wheels', 333: 'Digit XiaQi', 334: 'Leju XTRON KUAVO-MY',
    339: 'Yunmu YMBot C', 344: 'Yunmu YMBot H', 346: 'Zerith H1', 347: 'Zerith Z1',
}, 5: {
    # Types 5 and 6's entry (2026-11-01, "Yes, agree both", "Find all the data for 5 and 6 and then fill in the data in
    # the respective sheets": EVIDENCE.md E16.6): type 5's own robots in its file, the T800 in two versions.
    191: 'Mirsee MH3', 288: 'EngineAI T800 Dev; EngineAI T800 PRO',
    # The hydraulic Atlas (old) (2026-11-04, "Yes, agree E27.7", "Yes, build it": EVIDENCE.md E27.7), its actuators as
    # Moog's ISA v2, or the v5 at its knees only ("Yes, knees only", E27.8), each as often; Neo1, of types 5 and 3, in
    # type 3's file (208 above).
    44: 'Atlas HD ISA v2; Atlas HD ISA v5 knees',   # "Atlas HD, or hydraulic" (IEEE Robots Guide; "Yes, fix both")
}, 6: {
    # Type 6's own robots in its file, the Fuxi on legs and on wheels, each as often (E16.2, E15.6 question 2).
    24: 'IHMC Alex', 351: 'NORINCO Fuxi on legs; NORINCO Fuxi on wheels',
    # The hydraulic Nadia (E27.7), as the Atlas (old).
    202: 'IHMC Nadia ISA v2; IHMC Nadia ISA v5',
}}

# A robot with no stated mass: number -> why. Its mass empty, so that it is listed but not in the evaluation (Matthias,
# 2026-11-01: "A stated mass", EVIDENCE.md E12.4; "If there is no mass then it should not be taken into the evaluation",
# 2026-10-30). The PrimeBOT Q1's estimate of E5.17 (agreed on 2026-10-29) taken out; the Clone Alpha's catalogue mass is
# one its catalogue's own text calls unknown.
NO_MASS_STATED = {
    65: 'no mass stated: the catalogue\'s own text "The weight of the robot is not specified" (EVIDENCE.md E12.4)',
    236: 'no mass stated in any source (EVIDENCE.md E5.17); its estimate taken out (E12.4)',
    # Batch 3's seven (EVIDENCE.md E15.4, E15.7 point 5): no source states a mass of the robot.
    124: 'no mass stated: its maker discloses nothing (heise); the catalogue\'s "~60–80" a range of its own (E15.4)',
    214: 'no mass stated: its 40 kg is a target ("目標是…約 40 公斤", TechOrange); no robot weighed (E15.4)',
    282: 'no mass stated: its maker, "Availability and final specifications to be announced" (E15.4)',
    292: 'no mass stated: the catalogue\'s page links a rover team\'s site, its DoF "Assumed 30–40+" (E15.4)',
    304: 'no mass stated: the catalogue itself, "has not yet published hardware specifications" (E15.4)',
    316: 'no mass stated: its maker, "design visualisation. Under development." (E15.4)',
    345: 'no mass stated: humanoid.press "Not published"; the catalogue\'s 47 kg and aiwiki\'s 8 kg disagree (E15.4)'}

# The decisions, one per robot: (number, types, form, entry, decided in). Types: "4" or "3, 4", the leading one first,
# empty where the entry says why there are none. Form: how the robot moves, as read (EVIDENCE.md E4.1 to E4.10).
DECISIONS = [
    (1, '4', 'no wheels named', '', 'E4.1'),
    (2, '', 'no wheels named', 'the same robot as 3', 'E4.1'),
    (3, '3, 4', 'legs or wheels', '', 'E4.1, E4.6'),
    (4, '3', 'no wheels named', '', 'E4.1'),
    (5, '3, 4', 'legs or wheels', '', 'E4.1, E4.6'),
    (6, '4', 'no wheels named', '', 'E4.1'),
    (7, '3, 4', 'no wheels named', '', 'E4.1, E4.6'),
    (8, '4', 'no wheels named', '', 'E4.1'),
    (9, '4', 'wheels', '', 'E4.1'),
    (10, '3, 4', 'no wheels named', '', 'E4.1, E4.6'),
    (11, '3, 4', 'legs', '', 'E4.1, E4.6'),
    (12, '3', 'legs or wheels', '', 'E4.1'),
    (13, '3, 2', 'wheels', '', 'E4.1, E4.6'),
    (14, '4', 'legs', '', 'E4.1'),
    (15, '2, 3', 'wheels', '', 'E4.1, E4.6'),
    (16, '1', 'legs', '', 'E4.1'),
    (17, '4, 3', 'legs', '', 'E4.1, E4.6'),
    (18, '3', 'legs', '', 'E4.1'),
    (19, '1', 'legs', '', 'E4.1'),
    (20, '3, 2', 'wheels', '', 'E4.1, E4.6'),
    (21, '3, 2', 'wheels', '', 'E4.1, E4.6'),
    (22, '3, 4', 'legs', '', 'E4.1, E4.6'),
    (23, '3, 1', 'legs', '', 'E4.1, E4.6'),
    (24, '6', 'legs', '', 'E4.1'),
    (25, '2', 'no wheels named', '', 'E4.1'),
    (26, '3', 'wheels', '', 'E4.1'),
    (27, '', 'an upper body', 'not assigned: an upper body only', 'E4.1'),
    (28, '3', 'not stated', '', 'E4.1'),
    (29, '3, 4', 'wheels', '', 'E4.1, E4.6'),
    (30, '', 'two arms', 'not assigned: arms only', 'E4.1, E4.10'),
    (31, '3', 'wheels', '', 'E4.1'),
    (32, '3', 'no wheels named', '', 'E4.1'),
    (33, '3, 4', 'legs or wheels', '', 'E4.1, E4.6'),
    (34, '4, 2', 'wheels', '', 'E4.1, E4.6'),
    (35, '4, 2', 'wheels', '', 'E4.1, E4.6'),
    (36, '', 'no wheels named', 'the same robot as 37', 'E4.1'),
    (37, '1', 'no wheels named', '', 'E4.1'),
    (38, '1', 'no wheels named', '', 'E4.1'),
    (39, '', 'an upper body', 'not assigned: an upper body only', 'E4.1, E4.10'),
    (40, '2, 3', 'wheels', '', 'E4.1, E4.6, E7.3'),      # its maker's pictures: a wheeled base
    (41, '2, 3', 'wheels', '', 'E4.1, E4.6'),
    (42, '3, 2', 'wheels', '', 'E4.1, E4.6'),
    (43, '5, 3', 'legs', '', 'E4.1, E4.6'),
    (44, '5', 'legs', '', 'E4.1'),
    (45, '4, 3', 'legs', '', 'E4.1, E4.6'),
    (46, '4', 'legs', '', 'E4.1'),
    (47, '2', 'legs', '', 'E4.1'),
    (48, '3', 'not stated', '', 'E4.1'),
    (49, '2', 'wheels', '', 'E4.1'),
    (50, '', 'two arms', 'not assigned: arms only', 'E4.1'),
    (51, '3', 'wheels', '', 'E4.2'),
    (52, '', 'two arms and a torso', 'not assigned: an upper body only', 'E4.2, E4.10'),
    (53, '2', 'legs', '', 'E4.2'),
    (54, '1', 'no wheels named', '', 'E4.2'),
    (55, '1', 'no wheels named', '', 'E4.2'),
    (56, '3', 'legs or wheels', '', 'E4.2'),
    (57, '4, 1', 'no wheels named', '', 'E4.2, E4.6'),
    (58, '3', 'no wheels named', '', 'E4.2'),
    (59, '4', 'legs', '', 'E4.2'),
    (60, '3, 2', 'wheels', '', 'E4.2, E4.6'),
    (61, '4, 3', 'not stated', '', 'E4.2, E4.6'),
    (62, '3, 4', 'wheels', '', 'E4.2, E4.6'),
    (63, '3, 4', 'legs', '', 'E4.2, E4.6'),
    (64, '4', 'wheels', '', 'E4.2'),
    (65, '4', 'legs', '', 'E4.2'),
    (66, '3, 4', 'wheels', '', 'E4.2, E4.6'),
    (67, '3', 'wheels', '', 'E4.2'),
    (68, '2', 'wheels', '', 'E4.2, E7.3'),               # the press: "a wheeled base instead of legs"
    (69, '2', 'no wheels named', '', 'E4.2'),
    (70, '', 'no wheels named', 'the same robot as 69', 'E4.2'),
    (71, '3, 5', 'legs', '', 'E4.2, E4.6'),
    (72, '3, 5', 'wheels', '', 'E4.2, E4.6'),
    (73, '3, 4', 'not stated', '', 'E4.2, E4.6'),
    (74, '4', 'wheels', '', 'E4.2'),
    (75, '3', 'wheels', '', 'E4.2'),
    (76, '3', 'legs or wheels', '', 'E4.2'),
    (77, '3', 'legs', '', 'E4.2'),
    (78, '3', 'no wheels named', '', 'E4.2'),
    (79, '4', 'legs', '', 'E4.2'),
    (80, '2', 'no wheels named', '', 'E4.2'),
    (81, '5, 3', 'no wheels named', '', 'E4.2, E4.6'),
    (82, '2, 3', 'wheels', '', 'E4.2, E4.6'),
    (83, '3', 'wheels', '', 'E4.2'),
    (84, '3, 4', 'wheels', '', 'E4.2, E4.6'),
    (85, '1, 4', 'legs', '', 'E4.2, E4.6'),
    (86, '4, 2', 'wheels', '', 'E4.2, E4.6'),
    (87, '', 'an upper body', 'not assigned: an upper body only', 'E4.2'),
    (88, '3, 4', 'legs', '', 'E4.2, E4.6'),
    (89, '3', 'wheels', '', 'E4.2'),
    (90, '3, 4', 'wheels', '', 'E4.2, E4.6'),
    (91, '4', 'wheels', '', 'E4.2'),
    (92, '2, 3', 'wheels', '', 'E4.2, E4.6'),
    (93, '3', 'legs', '', 'E4.2'),
    (94, '4', 'not stated', '', 'E4.2'),
    (95, '4', 'not stated', '', 'E4.2'),
    (96, '', 'legs or wheels', 'not assigned: below 15 kg', 'E4.2, E4.11'),
    (97, '3', 'no wheels named', '', 'E4.2'),
    (98, '2, 3', 'no wheels named', '', 'E4.2, E4.6'),
    (99, '4', 'wheels', '', 'E4.2'),
    (100, '3', 'wheels', '', 'E4.2'),
    (101, '4', 'not stated', '', 'E4.3'),
    (102, '1, 3', 'legs', '', 'E4.3, E4.6'),
    (103, '1, 3', 'no wheels named', '', 'E4.3, E4.6'),
    (104, '2', 'wheels', '', 'E4.3'),
    (105, '3, 2', 'wheels', '', 'E4.3, E4.6'),
    (106, '3', 'wheels', '', 'E4.3'),
    (107, '3', 'wheels', '', 'E4.3'),
    (108, '3', 'legs', '', 'E4.3'),
    (109, '3', 'not stated', '', 'E4.3'),
    (110, '3', 'not stated', '', 'E4.3, E4.6'),
    (111, '3', 'not stated', '', 'E4.3'),
    (112, '3, 4', 'wheels', '', 'E4.3, E4.6'),
    (113, '3', 'wheels', '', 'E4.3'),
    (114, '3, 4', 'wheels', '', 'E4.3, E4.6'),
    (115, '3, 4', 'wheels', '', 'E4.3, E4.6'),
    (116, '2', 'legs', '', 'E4.3'),
    (117, '2', 'no wheels named', '', 'E4.3'),
    (118, '4', 'no wheels named', '', 'E4.3'),
    (119, '2', 'no wheels named', '', 'E4.3'),
    (120, '2, 3', 'legs', '', 'E4.3, E4.6'),
    (121, '2', 'legs', '', 'E4.3'),
    (122, '2', 'wheels', '', 'E4.3'),
    (123, '2', 'no wheels named', '', 'E4.3'),
    (124, '3', 'four arms, no legs', '', 'E4.3, E4.10'),
    (125, '4', 'wheels', '', 'E4.3'),
    (126, '', 'legs', 'the same robot as 127', 'E4.3'),
    (127, '3', 'legs', '', 'E4.3'),
    (128, '', 'an upper body', 'not assigned: an upper body only', 'E4.3, E4.10'),
    (129, '4', 'wheels', '', 'E4.3'),
    (130, '4', 'not stated', '', 'E4.3'),
    (131, '4', 'legs', '', 'E4.3'),
    (132, '2', 'legs', '', 'E4.3'),
    (133, '3', 'wheels', '', 'E4.3'),
    (134, '2, 3', 'legs', '', 'E4.3, E4.6'),
    (135, '2, 3', 'not stated', '', 'E4.3, E4.6'),
    (136, '4, 3', 'not stated', '', 'E4.3, E4.6'),
    (137, '3, 4', 'not stated', '', 'E4.3, E4.6'),
    (138, '', 'an upper body', 'not assigned: an upper body only', 'E4.3'),
    (139, '4', 'wheels', '', 'E4.3'),
    (140, '', 'legs', 'the same robot as 121', 'E4.3'),
    (141, '3, 4', 'not stated', '', 'E4.3, E4.6'),
    (142, '3', 'wheels', '', 'E4.3'),
    (143, '4, 1', 'no wheels named', '', 'E4.3, E4.6'),
    (144, '2, 4', 'legs', '', 'E4.3, E4.6'),
    (145, '4', 'wheels', '', 'E4.3'),
    (146, '3, 4', 'not stated', '', 'E4.3, E4.6'),
    (147, '1', 'not stated', '', 'E4.3'),
    (148, '1', 'no wheels named', '', 'E4.3'),
    (149, '', 'not stated', 'the same robot as 158', 'E4.3'),
    (150, '4, 3', 'not stated', '', 'E4.3, E4.6'),
    (151, '2', 'legs', '', 'E4.4'),
    (152, '3, 5', 'legs', '', 'E4.4, E4.6'),
    (153, '2', 'legs', '', 'E4.4'),
    (154, '3, 4', 'legs', '', 'E4.4, E4.6'),
    (155, '4, 3', 'not stated', '', 'E4.4, E4.6'),
    (156, '3, 4', 'legs', '', 'E4.4, E4.6'),
    (157, '2, 3', 'not stated', '', 'E4.4, E4.6'),
    (158, '3, 2', 'not stated', '', 'E4.4, E4.6'),
    (159, '', 'wheels', 'the same robot as 160', 'E4.4'),
    (160, '3', 'wheels', '', 'E4.4'),
    (161, '4', 'wheels', '', 'E4.4'),
    (162, '4, 3', 'wheels', '', 'E4.4, E4.6'),
    (163, '2, 3', 'legs or wheels', '', 'E4.4, E4.6'),
    (164, '4', 'not stated', '', 'E4.4'),
    (165, '3', 'wheels', '', 'E4.4'),
    (166, '4', 'legs', '', 'E4.4'),
    (167, '3', 'legs', '', 'E4.4'),
    (168, '1', 'legs', '', 'E4.4'),
    (169, '', 'legs', 'the same robot as 170', 'E4.4'),
    (170, '2, 3', 'legs', '', 'E4.4, E4.6'),
    (171, '2', 'not stated', '', 'E4.4'),
    (172, '', 'an arm', 'not assigned: arms only', 'E4.4'),
    (173, '4', 'not stated', '', 'E4.4'),
    (174, '4', 'not stated', '', 'E4.4'),
    (175, '4, 1', 'legs', '', 'E4.4, E4.6'),
    (176, '4, 2', 'not stated', '', 'E4.4, E4.6'),
    (177, '2', 'not stated', '', 'E4.4'),
    (178, '4', 'not stated', '', 'E4.4'),
    (179, '3, 2', 'wheels', '', 'E4.4, E4.6'),
    (180, '2, 3', 'legs', '', 'E4.4, E4.6'),
    (181, '3, 4', 'not stated', '', 'E4.4, E4.6'),
    (182, '4', 'not stated', '', 'E4.4'),
    (183, '4, 3', 'wheels', '', 'E4.4, E4.6'),
    (184, '2, 3', 'wheels', '', 'E4.4, E4.6'),
    (185, '4, 3', 'legs', '', 'E4.4, E4.6'),
    (186, '3', 'legs', '', 'E4.4'),
    (187, '3, 4', 'legs', '', 'E4.4, E4.6'),
    (188, '4', 'wheels', '', 'E4.4'),
    (189, '3, 4', 'not stated', '', 'E4.4, E4.6'),
    (190, '3', 'not stated', '', 'E4.4'),
    (191, '5', 'not stated', '', 'E4.4'),
    (192, '', 'two arms', 'not assigned: arms only', 'E4.4, E4.10'),
    (193, '3', 'wheels', '', 'E4.4'),
    (194, '4', 'a ball', '', 'E4.4'),
    (195, '3, 5', 'not stated', '', 'E4.4, E4.6'),
    (196, '', 'not stated', 'the same robot as 195', 'E4.4'),
    (197, '3', 'wheels', '', 'E4.4'),
    (198, '4', 'legs', '', 'E4.4'),
    (199, '2, 3', 'legs', '', 'E4.4, E4.6'),
    (200, '2, 4', 'wheels', '', 'E4.4, E4.6, E7.3'),     # its maker: "全向轮式底盘", an omnidirectional wheeled chassis
    (201, '4', 'legs', '', 'E4.5'),
    (202, '6', 'legs', '', 'E4.5'),
    (203, '2', 'legs', '', 'E4.5'),
    (204, '3', 'legs', '', 'E4.5'),
    (205, '4', 'not stated', '', 'E4.5'),
    (206, '4, 3', 'not stated', '', 'E4.5, E4.6'),
    (207, '4', 'not stated', '', 'E4.5'),
    (208, '5, 3', 'not stated', '', 'E4.5, E4.6'),
    (209, '3, 4', 'wheels', '', 'E4.5, E4.6'),
    (210, '2', 'legs', '', 'E4.5'),
    (211, '4', 'legs', '', 'E4.5'),
    (212, '1', 'wheels', '', 'E4.5'),
    (213, '3, 4', 'wheels', '', 'E4.5, E4.6'),
    (214, '3, 4', 'not stated', '', 'E4.5, E4.6'),
    (215, '3', 'wheels', '', 'E4.5'),
    (216, '2, 3', 'legs', '', 'E4.5, E4.6'),
    (217, '4', 'not stated', '', 'E4.5'),
    (218, '', 'two arms', 'not assigned: arms only', 'E4.5'),
    (219, '', 'an upper body', 'not assigned: an upper body only', 'E4.5'),
    (220, '', 'not stated', 'the same robot as 222', 'E4.5'),
    (221, '2, 3', 'no wheels named', '', 'E4.5, E4.6'),
    (222, '2', 'no wheels named', '', 'E4.5'),
    (223, '2, 3', 'legs', '', 'E4.5, E4.6'),
    (224, '2', 'legs', '', 'E4.5'),
    (225, '', 'an upper body', 'not assigned: an upper body only', 'E4.5'),
    (226, '3', 'not stated', '', 'E4.5'),
    (227, '3', 'wheels', '', 'E4.5'),
    (228, '6, 3', 'not stated', '', 'E4.5, E4.6'),
    (229, '2, 3', 'not stated', '', 'E4.5, E4.6'),
    (230, '2, 3', 'wheels', '', 'E4.5, E4.6'),
    (231, '1', 'not stated', '', 'E4.5'),
    (232, '2, 3', 'not stated', '', 'E4.5, E4.6'),
    (233, '', 'an upper body', 'not assigned: an upper body only', 'E4.5, E4.10'),
    (234, '1', 'legs', '', 'E4.5'),
    (235, '', 'not stated', 'not assigned: not found at its maker', 'E4.5, E4.10'),
    (236, '4, 1', 'not stated', '', 'E4.5, E4.6'),
    (237, '4', 'wheels', '', 'E4.5'),
    (238, '4', 'legs', '', 'E4.5'),
    (239, '3', 'not stated', '', 'E4.5'),
    (240, '4, 3', 'wheels', '', 'E4.5, E4.6'),
    (241, '3', 'legs', '', 'E4.5'),
    (242, '3, 4', 'legs', '', 'E4.5, E4.6'),
    (243, '', 'an upper body', 'not assigned: an upper body only', 'E4.5, E4.10'),
    (244, '2', 'legs', '', 'E4.5'),
    (245, '3, 4', 'wheels', '', 'E4.5, E4.6'),
    (246, '1', 'not stated', '', 'E4.5'),
    (247, '2, 3', 'wheels', '', 'E4.5, E4.6'),
    (248, '2', 'wheels', '', 'E4.5'),
    (249, '3', 'legs', '', 'E4.5'),
    (250, '3', 'legs', '', 'E4.5'),
    (251, '3, 2', 'wheels', '', 'E4.7'),
    (252, '2', 'wheels', '', 'E4.7, E4.10'),
    (253, '2, 3', 'wheels', '', 'E4.7'),
    (254, '4, 2', 'wheels', '', 'E4.7'),
    (255, '3, 2', 'wheels', '', 'E4.7'),
    (256, '2', 'legs', '', 'E4.7'),
    (257, '3', 'wheels', '', 'E4.7'),
    (258, '3, 4', 'wheels', '', 'E4.7'),
    (259, '4', 'not stated', '', 'E4.7'),
    (260, '1', 'not stated', '', 'E4.7'),
    (261, '4', 'wheels', '', 'E4.7'),
    (262, '3', 'not stated', '', 'E4.7'),
    (263, '3', 'wheels', '', 'E4.7'),
    (264, '3', 'not stated', '', 'E4.7'),
    (265, '3, 2', 'legs', '', 'E4.7'),
    (266, '', 'an upper body', 'not assigned: an upper body only', 'E4.7'),
    (267, '4', 'wheels', '', 'E4.7'),
    (268, '1', 'legs', '', 'E4.7'),
    (269, '1', 'legs', '', 'E4.7'),
    (270, '4', 'not stated', '', 'E4.7'),
    (271, '2', 'not stated', '', 'E4.7'),
    (272, '2, 4', 'not stated', '', 'E4.7'),
    (273, '3', 'wheels', '', 'E4.7'),
    (274, '3', 'legs', '', 'E4.7'),
    (275, '3, 4', 'not stated', '', 'E4.7'),
    (276, '3, 2', 'legs', '', 'E4.7'),
    (277, '4', 'wheels', '', 'E4.7'),
    (278, '3', 'wheels', '', 'E4.7'),
    (279, '1, 4', 'legs', '', 'E4.7'),
    (280, '3, 4', 'legs', '', 'E4.7'),
    (281, '1', 'legs', '', 'E4.7'),
    (282, '4', 'wheels', '', 'E4.7'),
    (283, '4', 'wheels', '', 'E4.7'),
    (284, '4', 'not stated', '', 'E4.7'),
    (285, '2', 'legs', '', 'E4.7'),
    (286, '4', 'legs', '', 'E4.7, E4.10'),
    (287, '3', 'not stated', '', 'E4.7'),
    (288, '5, 6', 'no wheels named', '', 'E4.7'),
    (289, '4, 3', 'wheels', '', 'E4.7'),
    (290, '2', 'legs', '', 'E4.7'),
    (291, '4, 3', 'not stated', '', 'E4.7'),
    (292, '3', 'not stated', '', 'E4.7'),
    (293, '4', 'not stated', '', 'E4.7'),
    (294, '2, 3', 'legs', '', 'E4.7'),
    (295, '2, 3', 'wheels', '', 'E4.7'),
    (296, '3, 4', 'not stated', '', 'E4.7'),
    (297, '2', 'legs', '', 'E4.7'),
    (298, '4, 2', 'not stated', '', 'E4.7'),
    (299, '2', 'legs', '', 'E4.7'),
    (300, '2', 'legs', '', 'E4.7'),
    (301, '3, 5', 'wheels', '', 'E4.8'),
    (302, '2', 'legs', '', 'E4.8'),
    (303, '3', 'wheels', '', 'E4.8'),
    (304, '4', 'not stated', '', 'E4.8'),
    (305, '3, 4', 'wheels', '', 'E4.8'),
    (306, '3, 4', 'not stated', '', 'E4.8'),
    (307, '3, 2', 'wheels', '', 'E4.8, E8.2'),           # its maker: "omni-directional mobile base"
    (308, '1', 'not stated', '', 'E4.8'),
    (309, '', 'legs or wheels', 'not assigned: no form with legs and arms', 'E4.8, E5.15, E5.17'),
    (310, '4', 'not stated', '', 'E4.8'),
    (311, '1', 'legs', '', 'E4.8'),
    (312, '2, 3', 'wheels', '', 'E4.8, E8.2'),           # its maker: "Dual-wheel differential motor"
    (313, '2, 3', 'wheels', '', 'E4.8, E8.2'),           # its maker: "Four-wheel omnidirectional wheel"
    (314, '3, 2', 'wheels', '', 'E4.8'),
    (315, '2', 'wheels', '', 'E4.8, E4.10'),
    (316, '3, 4', 'not stated', '', 'E4.8'),
    (317, '4', 'legs', '', 'E4.8'),
    (318, '2', 'wheels', '', 'E4.8'),
    (319, '3, 4', 'wheels', '', 'E4.8'),
    (320, '3', 'wheels', '', 'E4.8'),
    (321, '4, 3', 'not stated', '', 'E4.8'),
    (322, '4', 'not stated', '', 'E4.8'),
    (323, '4, 2', 'legs', '', 'E4.8'),
    (324, '4', 'not stated', '', 'E4.8'),
    (325, '3', 'legs', '', 'E4.8'),
    (326, '2', 'legs', '', 'E4.8'),
    (327, '3', 'legs', '', 'E4.8'),
    (328, '4, 3', 'legs', '', 'E4.8'),
    (329, '2', 'not stated', '', 'E4.8'),
    (330, '4, 3', 'legs', '', 'E4.8'),
    (331, '4', 'wheels', '', 'E4.8'),
    (332, '1, 3', 'not stated', '', 'E4.8'),
    (333, '4', 'not stated', '', 'E4.8'),
    (334, '4, 3', 'legs', '', 'E4.8'),
    (335, '3, 2', 'wheels', '', 'E4.8'),
    (336, '2, 4', 'wheels', '', 'E4.8'),
    (337, '3, 2', 'wheels', '', 'E4.8'),
    (338, '', 'an upper body', 'not assigned: an upper body only', 'E4.8'),
    (339, '4', 'legs', '', 'E4.8'),
    (340, '3, 2', 'wheels', '', 'E4.8'),
    (341, '3, 2', 'wheels', '', 'E4.8'),
    (342, '3, 2', 'wheels', '', 'E4.8'),
    (343, '1', 'legs', '', 'E4.8'),
    (344, '4', 'wheels', '', 'E4.8'),
    (345, '4', 'legs', '', 'E4.8'),
    (346, '4, 3', 'wheels', '', 'E4.8'),
    (347, '4, 3', 'legs', '', 'E4.8'),
    (348, '3', 'not stated', '', 'E4.8'),
    (349, '3, 2', 'wheels', '', 'E4.8'),
    (350, '1', 'legs', '', 'E4.11'),
    (351, '6', 'not stated', '', 'E4.11'),
    (352, '2, 5', 'legs', '', 'E4.11'),
    (353, '3', 'legs', '', 'E4.11'),
    (354, '3', 'wheels', '', 'E4.11'),
]

# Masses: a stated mass +- this many kg (as the X1's and N1's own masses, EVIDENCE.md E2.8e).
MASS_SPREAD_KG = 1.0

# Primary-source mass reconciliation (R1 / B10, 2026-12-11): 80 robots taken apart whose primary maker or URDF mass in
# parts_taken_apart.xlsx differs from the second-hand humanoid.guide catalogue entry. Multi-version robots carry the
# span (min of lows, mean of modes, max of highs) across their versions so 01's register-vs-PTA mass cross-check passes.
VERIFIED_MASS_KG = {
    1: (28.9, 29.9, 30.9, 'primary-source parts_taken_apart.xlsx (catalogue 30 kg)'),   # 1X NEO
    5: (63, 64, 65, 'primary-source parts_taken_apart.xlsx (catalogue 65 kg)'),   # 4NE1 Gen 4
    6: (68, 69, 70, 'primary-source parts_taken_apart.xlsx (catalogue 60 kg)'),   # A2
    17: (34, 37, 40, 'primary-source parts_taken_apart.xlsx (2 versions; catalogue 36 kg)'),   # AgiBot X2
    21: (280, 338, 396, 'primary-source parts_taken_apart.xlsx (2 versions; catalogue 281 kg)'),   # AICO 2
    25: (44, 45, 46, 'primary-source parts_taken_apart.xlsx (catalogue 50 kg)'),   # Alice
    44: (80, 81.6, 86.2, 'primary-source parts_taken_apart.xlsx (2 versions; catalogue 89 kg)'),   # Atlas (old)
    45: (57.91, 58.91, 61.81, 'primary-source parts_taken_apart.xlsx (catalogue 62 kg)'),   # Atom
    47: (57.91, 58.91, 61.81, 'primary-source parts_taken_apart.xlsx (catalogue 55 kg)'),   # Atom Max
    49: (109, 110, 111, 'primary-source parts_taken_apart.xlsx (catalogue 101 kg)'),   # Avatar
    55: (41, 42, 44, 'primary-source parts_taken_apart.xlsx (catalogue 43 kg)'),   # Booster T2
    59: (49, 51, 53, 'primary-source parts_taken_apart.xlsx (2 versions; catalogue 50 kg)'),   # CASBOT 02
    63: (69, 70, 71, 'primary-source parts_taken_apart.xlsx (catalogue 75 kg)'),   # Cinnamon 1
    71: (74, 77.5, 81, 'primary-source parts_taken_apart.xlsx (2 versions; catalogue 75 kg)'),   # CYBORG RO1
    73: (57.5, 75, 92.5, 'primary-source parts_taken_apart.xlsx (catalogue 40 kg)'),   # D01
    76: (57, 58, 80, 'primary-source parts_taken_apart.xlsx (catalogue 80 kg)'),   # DexBot
    77: (62.5, 63.5, 76, 'primary-source parts_taken_apart.xlsx (catalogue 76 kg)'),   # Digit
    81: (67, 73, 79, 'primary-source parts_taken_apart.xlsx (2 versions; catalogue 65 kg)'),   # DR02
    89: (209, 210, 211, 'primary-source parts_taken_apart.xlsx (catalogue 75 kg)'),   # Elixis-W
    95: (34, 37, 40, 'primary-source parts_taken_apart.xlsx (2 versions; catalogue 39 kg)'),   # FF Master
    98: (60, 61, 62, 'primary-source parts_taken_apart.xlsx (catalogue 60 kg)'),   # Figure 03
    105: (184, 185, 186, 'primary-source parts_taken_apart.xlsx (catalogue 55 kg)'),   # G2 Genie
    107: (91.5, 92.5, 93.5, 'primary-source parts_taken_apart.xlsx (catalogue 88 kg)'),   # Galbot
    108: (31, 32, 33, 'primary-source parts_taken_apart.xlsx (catalogue 65 kg)'),   # Galbot ET1
    111: (60, 79.7, 80.7, 'primary-source parts_taken_apart.xlsx (catalogue 70 kg)'),   # GENE.01
    116: (51, 52, 55.47, 'primary-source parts_taken_apart.xlsx (2 versions; catalogue 55 kg)'),   # GR-1
    117: (62, 63, 64, 'primary-source parts_taken_apart.xlsx (catalogue 65 kg)'),   # GR-2
    121: (70.65, 71.65, 77.24, 'primary-source parts_taken_apart.xlsx (catalogue 68 kg)'),   # H2 Plus
    123: (65, 66, 70, 'primary-source parts_taken_apart.xlsx (2 versions; catalogue 70 kg)'),   # H2-X
    137: (69, 70, 90, 'primary-source parts_taken_apart.xlsx (catalogue 90 kg)'),   # IRON
    146: (57, 58, 60, 'primary-source parts_taken_apart.xlsx (catalogue 60 kg)'),   # Jupiter
    153: (50, 57.5, 65, 'primary-source parts_taken_apart.xlsx (catalogue 40 kg)'),   # Kangaroo
    156: (39, 40, 65, 'primary-source parts_taken_apart.xlsx (catalogue 65 kg)'),   # Kengo
    157: (84, 85, 86, 'primary-source parts_taken_apart.xlsx (catalogue 88 kg)'),   # Kepler
    158: (74, 75, 76, 'primary-source parts_taken_apart.xlsx (catalogue 85 kg)'),   # Kepler K2
    163: (62.5, 63.5, 69.44, 'primary-source parts_taken_apart.xlsx (catalogue 55 kg)'),   # Kuavo-5
    176: (55, 56, 57, 'primary-source parts_taken_apart.xlsx (catalogue 55 kg)'),   # Luna
    177: (56, 57, 58, 'primary-source parts_taken_apart.xlsx (catalogue 65 kg)'),   # LUS2
    178: (54, 70, 71, 'primary-source parts_taken_apart.xlsx (catalogue 54 kg)'),   # MagicBot
    181: (69, 70, 71, 'primary-source parts_taken_apart.xlsx (catalogue 65 kg)'),   # MagicBot X1
    185: (39, 40, 41, 'primary-source parts_taken_apart.xlsx (catalogue 50 kg)'),   # Martian
    188: (76.1, 77.1, 78.1, 'primary-source parts_taken_apart.xlsx (catalogue 77 kg)'),   # MEMO
    190: (65, 70, 71, 'primary-source parts_taken_apart.xlsx (catalogue 65 kg)'),   # MenteeBot V3
    195: (71, 72, 73, 'primary-source parts_taken_apart.xlsx (catalogue 45 kg)'),   # Moby
    211: (18, 25.41, 26.41, 'primary-source parts_taken_apart.xlsx (catalogue 20 kg)'),   # NIX
    213: (59, 60, 90, 'primary-source parts_taken_apart.xlsx (catalogue 90 kg)'),   # North
    215: (99, 100, 101, 'primary-source parts_taken_apart.xlsx (catalogue 90 kg)'),   # Nova
    216: (38.5, 39.5, 40.5, 'primary-source parts_taken_apart.xlsx (catalogue 65 kg)'),   # Omni
    217: (35, 68, 69, 'primary-source parts_taken_apart.xlsx (catalogue 35 kg)'),   # Onero H1
    234: (40, 43, 44.5, 'primary-source parts_taken_apart.xlsx (catalogue 40 kg)'),   # PM01
    238: (399, 400, 401, 'primary-source parts_taken_apart.xlsx (catalogue 50 kg)'),   # ProWhite
    240: (44, 92.5, 141, 'primary-source parts_taken_apart.xlsx (2 versions; catalogue 45 kg)'),   # Pudu D7
    241: (64, 65, 66, 'primary-source parts_taken_apart.xlsx (catalogue 55 kg)'),   # Pudu D9
    244: (85.14, 86.14, 87.14, 'primary-source parts_taken_apart.xlsx (catalogue 75 kg)'),   # Qinglong V3.0
    247: (125, 126, 127, 'primary-source parts_taken_apart.xlsx (catalogue 96 kg)'),   # R1 PRO
    248: (29, 31, 33, 'primary-source parts_taken_apart.xlsx (2 versions; catalogue 52 kg)'),   # R1-D
    251: (130, 150.5, 171, 'primary-source parts_taken_apart.xlsx (2 versions; catalogue 131 kg)'),   # RB-Y1
    259: (89, 90, 91, 'primary-source parts_taken_apart.xlsx (catalogue 50 kg)'),   # RNoid
    263: (104, 105, 106, 'primary-source parts_taken_apart.xlsx (catalogue 80 kg)'),   # Robin
    265: (66.2, 67.2, 68.2, 'primary-source parts_taken_apart.xlsx (catalogue 65 kg)'),   # Robotera L7
    268: (32.8, 33.8, 34.8, 'primary-source parts_taken_apart.xlsx (catalogue 34 kg)'),   # Roboto Origin
    269: (38.1, 39.1, 40.1, 'primary-source parts_taken_apart.xlsx (catalogue 34 kg)'),   # RP1
    277: (44, 45, 46, 'primary-source parts_taken_apart.xlsx (catalogue 65 kg)'),   # Spaceo M1
    278: (59, 60, 61, 'primary-source parts_taken_apart.xlsx (catalogue 65 kg)'),   # Spaceo Pro
    283: (30.8, 31.8, 32.8, 'primary-source parts_taken_apart.xlsx (catalogue 32 kg)'),   # StarBot Nova
    284: (99, 100, 140, 'primary-source parts_taken_apart.xlsx (2 versions; catalogue 140 kg)'),   # Steve
    286: (9.8, 10.9, 12, 'primary-source parts_taken_apart.xlsx (catalogue 30 kg)'),   # Synthia
    288: (83.5, 84.9, 86.3, 'primary-source parts_taken_apart.xlsx (2 versions; catalogue 60 kg)'),   # T800
    294: (35.5, 36.5, 37.92, 'primary-source parts_taken_apart.xlsx (catalogue 32 kg)'),   # THEMIS V2
    299: (66.96, 67.96, 68.96, 'primary-source parts_taken_apart.xlsx (catalogue 80 kg)'),   # Tien Kung 2.0
    300: (63.5, 64.5, 65.5, 'primary-source parts_taken_apart.xlsx (catalogue 62 kg)'),   # Tien Kung 3.0
    305: (69, 71.5, 74, 'primary-source parts_taken_apart.xlsx (2 versions; catalogue 70 kg)'),   # Tora DoubleOne
    307: (119, 120, 121, 'primary-source parts_taken_apart.xlsx (catalogue 160 kg)'),   # Torobo
    310: (34.2, 38.6, 43, 'primary-source parts_taken_apart.xlsx (2 versions; catalogue 42 kg)'),   # U1 Pro
    311: (28, 29, 30, 'primary-source parts_taken_apart.xlsx (catalogue 25 kg)'),   # Unitree R1
    322: (54, 55, 56, 'primary-source parts_taken_apart.xlsx (catalogue 50 kg)'),   # Walker C1
    325: (69, 70, 71, 'primary-source parts_taken_apart.xlsx (catalogue 73 kg)'),   # Walker S2
    326: (60, 67, 74, 'primary-source parts_taken_apart.xlsx (2 versions; catalogue 55 kg)'),   # Walker Tienkung
    350: (38, 39, 40, 'primary-source parts_taken_apart.xlsx (catalogue 38 kg)'),   # N1
    351: (84, 85, 86, 'primary-source parts_taken_apart.xlsx (2 versions; catalogue 90 kg)'),   # Fuxi
}


def commercial_tier_and_weight(number: int, status: str, mode_kg: float | None, types: str, taken: str,
                               outliers=frozenset()) -> tuple[str, float]:
    """Assign each robot its Commercial tier and Dirichlet fleet-average prior weight (R1 Option A)."""
    if not types or not taken:
        return 'not_in_run', TIER_WEIGHTS['not_in_run']
    if number in outliers or number in EXCLUDED_FLEET_RIGS or (mode_kg is not None and mode_kg < MIN_FLEET_MASS_KG):
        return 'excluded_fleet', TIER_WEIGHTS['excluded_fleet']
    if mode_kg is not None and mode_kg > MAX_STANDARD_MASS_KG:
        return 'heavy_wheeled_gt200kg', TIER_WEIGHTS['heavy_wheeled_gt200kg']
    low_status = status.lower()
    if number in VERIFIED_COMMERCIAL_2026:
        return 'commercial', TIER_WEIGHTS['commercial']
    early_markers = ('early', 'limited', 'pilot', 'pre-order', 'production-ready', 'production expected')
    if any(m in low_status for m in early_markers) and 'in production' not in low_status:
        return 'early_commercial', TIER_WEIGHTS['early_commercial']
    if 'production' in low_status and 'prototype' not in low_status:
        return 'commercial', TIER_WEIGHTS['commercial']
    if number in VERIFIED_EARLY_COMMERCIAL_2026:
        return 'early_commercial', TIER_WEIGHTS['early_commercial']
    return 'prototype', TIER_WEIGHTS['prototype']


def stated(text: str) -> str:
    """A cell of the catalogue as the register writes it: '' where it reads 0, else as it is. The catalogue writes "0.0"
    where a robot's height or mass is not stated (the Reflex, 257), and a 0 in a source cell means "not stated", never a
    value of 0 (Matthias, 2026-11-01: "If a value is 0 then it is NOT part of the distribution", "There needs to be a
    rule"; CLAUDE.md §7)."""
    try:
        return '' if float(text) == 0 else text
    except ValueError:
        return text


def mass_bounds(stated_mass: str) -> tuple:
    """The minimum, mode and maximum of a stated mass, kg, and how they were made: a range as it is (its middle the
    mode), one mass +- MASS_SPREAD_KG; where two masses are given ("43, 73"), the larger (the smaller is another
    robot's, EVIDENCE.md E4.11); (None, None, None, '') where none is stated, and where the catalogue reads 0 (stated):
    no mass, so the robot is listed but not in the evaluation (E10.1 point 4)."""
    if stated_mass.strip() and not stated(stated_mass.strip()):
        return None, None, None, 'the catalogue reads 0.0: not stated, so no mass (CLAUDE.md §7)'
    text = stated_mass.replace('kg', '').replace('~', '').strip()
    if ',' in text:
        text = max(text.split(','), key=lambda v: float(re.match(r'\s*([\d.]+)', v).group(1))).strip()
        basis = 'the larger of the two masses stated, +- 1 kg'
    else:
        basis = 'the stated mass +- 1 kg'
    span = re.match(r'([\d.]+)\s*[\u2013-]\s*([\d.]+)', text)
    if span:
        low, high = float(span.group(1)), float(span.group(2))
        return low, (low + high) / 2, high, 'the stated range, its middle the mode'
    one = re.match(r'([\d.]+)', text)
    if one:
        mode = float(one.group(1))
        return round(max(mode - MASS_SPREAD_KG, 0.0), 3), mode, round(mode + MASS_SPREAD_KG, 3), basis
    return None, None, None, ''


def read_catalogue(path: str) -> dict:
    """The catalogue's robots: number -> (robot, maker, country, status, height, mass as stated, source)."""
    sheet = openpyxl.load_workbook(path, read_only=True, data_only=True)['Catalogue']
    rows = list(sheet.iter_rows(values_only=True))
    at = {name: k for k, name in enumerate(rows[0])}
    text = lambda v: '' if v is None else str(v).strip()   # noqa: E731
    return {int(r[at['Number']]): (text(r[at['Robot']]), text(r[at['Maker']]), text(r[at['Country']]),
                                   text(r[at['Status']]), text(r[at['Height (cm)']]), text(r[at['Mass (kg)']]),
                                   text(r[at['Page']]))
            for r in rows[1:] if r[at['Number']] is not None}


def taken_apart_as(number: int) -> str:
    """The name (or names) of a robot's own rows in its type's parts file, '' where it is not taken apart. One robot
    taken apart in two types' files is not foreseen: it stops the building."""
    names = [by_number[number] for by_number in TAKEN_APART.values() if number in by_number]
    if len(names) > 1:
        raise ValueError(f'robot {number} is taken apart in more than one robot type: {names}.')
    return names[0] if names else ''


def register_rows(catalogue: dict, outliers=None) -> list:
    """One row per robot, in the order of HEADINGS."""
    if outliers is None:
        outliers = {number for number, _ in Params().composition.outliers}
    robots = {**catalogue, **ADDED}
    out = []
    for number, types, form, entry, decided in DECISIONS:
        robot, maker, country, status, height, mass, source = robots[number]
        low, mode, high, basis = mass_bounds(mass)
        height, mass = stated(height), stated(mass)   # a 0 of the catalogue is not stated: written empty
        if number in NO_MASS_STATED:      # no mass stated (E12.4): listed, not in the evaluation
            low, mode, high, basis = None, None, None, NO_MASS_STATED[number]
        elif number in VERIFIED_MASS_KG:  # primary-source PTA reconciliation (R1 / B10)
            low, mode, high, basis = VERIFIED_MASS_KG[number]
        taken = taken_apart_as(number)
        tier, weight = commercial_tier_and_weight(number, status, mode, types, taken, outliers)
        out.append([number, robot, maker, country, status, height, mass, low, mode, high, basis, types, form, entry,
                    taken, decided, source, tier, weight])
    return out


def types_of(row: list) -> list:
    """The robot types of one row of the register, as numbers ('3, 1' -> [3, 1]; empty for a robot without)."""
    return [int(t) for t in (piece.strip() for piece in row[HEADINGS.index('Types')].split(',')) if t]


def taken_apart(row: list) -> bool:
    """Whether a robot has its own rows in the parts file of one of its types (types 1 to 6): 02 draws it with them in
    each of its types (E11.7 point 4)."""
    return any(row[0] in TAKEN_APART.get(t, {}) for t in types_of(row))


def in_the_run(row: list, robot_type: int, any_apart: bool, outliers=frozenset()) -> str:
    """What 02_composition.py does with a robot of `robot_type` (its row of the register), `any_apart` whether any
    robot of the type is taken apart: not drawn where it is an outlier (its number in `outliers`, the setting
    composition.outliers; E30 point 2), whatever else holds of it; drawn with its own rows, where it has them in the
    parts file of one of its types (every robot of type 1 since 2026-10-29; since 2026-10-30 a robot of types 3 or 4
    also from type 1's or 2's file, E11.7 point 5); not drawn where no mass is stated (in every sheet, E10.1 point 4);
    while none of its type is taken apart, its type drawn from the workbook; else not drawn where it is not yet taken
    apart (Q4)."""
    if row[0] in outliers:
        return IN_RUN_OUTLIER
    if taken_apart(row):
        return IN_RUN_OWN
    if row[HEADINGS.index('Mass mode (kg)')] in (None, ''):
        return IN_RUN_NOT
    return IN_RUN_WORKBOOK if not any_apart else IN_RUN_LATER


def type_rows(rows: list, robot_type: int, outliers=frozenset()) -> list:
    """The rows of the sheet of `robot_type`: every robot of the register whose types include it, in the register's
    order, each its row of the sheet Robots and what the run does with it (`outliers`: the register numbers of the
    setting composition.outliers)."""
    of_type = [row for row in rows if robot_type in types_of(row)]
    any_apart = any(taken_apart(row) for row in of_type)
    return [row + [in_the_run(row, robot_type, any_apart, outliers)] for row in of_type]


def write_sheet(sheet, headings: list, rows: list, widths: list) -> None:
    """One sheet of robots: its headings in bold on grey, its rows, its column widths, the first two columns frozen."""
    sheet.append(headings)
    for cell in sheet[1]:
        cell.font = Font(bold=True)
        cell.fill = HEADING_FILL
    for row in rows:
        sheet.append(row)
    for k, width in enumerate(widths, 1):
        sheet.column_dimensions[openpyxl.utils.get_column_letter(k)].width = width
    sheet.freeze_panes = 'C2'


def build(path: str, params: Params) -> dict:
    """Write the register to `path`: the sheets About, Robots (every robot) and a sheet Type n for each type of
    TYPES_LISTED (every robot of that type). Returns the number of robots of each listed type."""
    book = openpyxl.Workbook()
    about = book.active
    about.title = 'About'
    for line in ABOUT:
        about.append([line])
        about.cell(about.max_row, 1).alignment = Alignment(wrap_text=True, vertical='top')
    about['A1'].font = Font(bold=True, size=13)
    about.column_dimensions['A'].width = ABOUT_WIDTH
    outliers = {number for number, _ in params.composition.outliers}   # 00's setting (E30 point 3)
    rows = register_rows(read_catalogue(absolute(params.data.humanoid_guide)), outliers=outliers)
    write_sheet(book.create_sheet('Robots'), HEADINGS, rows, WIDTHS)
    # The same robots' rows again, those of each listed type, with what the run does with each: one list of decisions.
    counts = {}
    for robot_type in TYPES_LISTED:
        listed = type_rows(rows, robot_type, outliers)
        write_sheet(book.create_sheet(TYPE_SHEET.format(robot_type)), HEADINGS + ['In the run'], listed,
                    WIDTHS + [IN_RUN_WIDTH])
        counts[robot_type] = len(listed)
    os.makedirs(os.path.dirname(path), exist_ok=True)
    book.save(path)
    return counts


def output_path(params: Params) -> str:
    """Where the register goes: 00's setting `data.register`."""
    return absolute(params.data.register)


def main() -> int:
    """Press Run: build the register from 00's settings."""
    params = current()
    path = output_path(params)
    counts = build(path, params)
    listed = '; '.join(f'{n} of robot type {t} also in the sheet {TYPE_SHEET.format(t)}' for t, n in counts.items())
    print(f'{len(DECISIONS)} robots written to {params.data.register}, sheet Robots; {listed}.')
    return 0


if __name__ == '__main__':
    raise SystemExit(main())
