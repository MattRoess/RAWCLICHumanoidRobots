# Methodology

How the project works, step by step. Written by Claude; kept up to date with every stage.

## The question

What is a humanoid robot made of, by category of humanoid robot, through 2040? Each mass has a minimum, a mode and a
maximum, so that the uncertainty is carried from the start.

## The stages

The stages are numbered files at the top of the project. They are run in order by pressing Run, with no arguments.
Every setting is in `src/params_schema.py`.

| Stage | Reads | Writes | Does |
|---|---|---|---|
| `00_parameters.py` | `src/params_schema.py` | `params.xlsx`, `documentation/claude/PARAMETER_REFERENCE.md` | Checks every setting, reports input files on disk, writes the parameter register. |
| `01_schemas.py` | `data/raw/humanoid_robots_2040_workbook.xlsx`, `data/researched/shared_lists.xlsx`, `data/researched/element_recipes.xlsx`, `data/researched/humanoid_register.xlsx`, all 6 `parts_taken_apart.xlsx`, `data/researched/rawclic_materials_local.xlsx`, `data/raw/element_reference.xlsx`, `data/raw/MCS2026_Commodities_Data.csv`, `documentation/sources/` | `figures/schemas/` | Validates every local input (zero iCloud / sibling-repo dependencies), including register-vs-parts mass reconciliation and 38-element recipe checks; draws schema pages (`53` pages, `0` `FigureTests v0.8.0` faults). |
| `02_composition.py` | All validated local inputs via `01`, `src/mc_engine.py`, `src/material_models.py` | `data/consolidated/<n>_<name>/`, `data/parts_taken_apart/<n>_<name>/`, `figures/composition/`, `figures/parts_taken_apart/<n>_<name>/` | Draws **38 chemical elements** + separate **D3 upstream** (`Si_11N, Ga, In`) across 14 parts (`200,000` draws, independent `SeedSequence` streams). Produces single-robot draws (for `02`/`03`), correlated Dirichlet fleet-average draws (`fleet_taken_apart.npy`, `fleet_pack_kwh.npy`, `fleet_chemistry_share.npy`, `fleet_upstream.npy` for `04`), and Spearman/PRCC `sensitivity_summary.csv`. |
| `03_comparison.py` | `02`'s single-robot draws in `data/consolidated/` and `data/parts_taken_apart/` | `figures/comparison/` | Draws all six robot types side by side across materials, 33 robot elements, part groups, body regions, and copper recyclability. Draws nothing at random itself. |
| `04_stock_and_flow.py` | `02`'s Dirichlet fleet mixes (`data/parts_taken_apart/`), `data/raw/humanoid_robots_2040_workbook.xlsx`, `data/raw/element_reference.xlsx`, `data/raw/MCS2026_Commodities_Data.csv` (pinned `2025`), `stock_and_flow.*` | `data/stock_and_flow/`, `figures/stock_and_flow/` | Option 1 quarterly stock-and-flow (`2024 Q1–2039 Q4` building `1 January 2025–2040` stocks, matching `RAWCLICDataCenters` Stage `08`), AR(1) `Q_robot` shocks (`macro_shock.npy`), logistic-normal AR(1) type-share simplex, Weibull + coupled retirement, ISO-281 joint life, Little's Law active-swap battery packs with NMC/LFP & `2025→2040` Wh/kg evolution, cohort-vintage structural lightweighting, `E46.1` EoL `collected` flows, separate D3 upstream, USGS 2025 `resource_limits.csv`, `sensitivity_summary.csv`, and paginated A4 landscape KDE figures. |
| `tools/copy_data_center_draws.py` | `RAWCLICDataCenters` Stage `08` (`stock_flow_draws.csv`) | `data/raw/data_center_stock_and_flow/` | Strict regex parser copying Option 1 (`2025–2040`) DC draws into `element_draws.npy` (Total-with-Campus), `element_draws_inside.npy` (Inside-the-Fence), `upstream_draws.npy` (D3), `h100e_stock.npy`, and `collected` flows (64 KB seek, zero NDA). Auto-run by `05` whenever the DC CSV is newer. |
| `05_combined_stock_and_flow.py` | Local DC copy (auto-synced from `08` if newer), `04`'s element & upstream draws, local USGS 2025 reference | `data/combined_stock_and_flow/`, `figures/combined_stock_and_flow/` | Combines AI Data Centers (Scenarios A, B, C) and Humanoid Robots at **Option 1 `SHIFT = 0`** with positive macro coupling ($\rho \sim \text{Tri}(0.30, 0.60, 0.85)$). Exports 3 combined scopes (`total_with_campus`, `inside_fence`, `upstream_primary`), 4 flows incl. `collected`, `resource_limits.csv`, and paginated A4 landscape figures. |

## The 2026-12-11 five-phase overhaul (`R1`–`R9`, all Option A)

Between 10 and 11 December 2026 the pipeline underwent a complete five-phase statistical, physical, and data overhaul
(quantitative phase-by-phase before-vs-after deltas in [`OVERHAUL_IMPACT_REPORT.md`](OVERHAUL_IMPACT_REPORT.md) and
`OVERHAUL_IMPACT_REPORT.pdf`), superseding the earlier November 2026 design wherever the two differ:

1. **Two-level hierarchical fleet model (`R1`):** Stages `02` and `03` retain full single-robot heterogeneity while
   Stage `02` exports correlated global-epistemic Dirichlet fleet-average mixes (`fleet_dirichlet_concentration = 10`,
   calibrated to Counterpoint/IDC `N_eff ≈ 6–15` oligopolistic market concentration) to Stage `04`. All 114
   register-vs-parts mass mismatches were reconciled; tethered lab rigs (`IHMC Nadia`) and retired hydraulic `Atlas HD`
   are excluded from 2025–2040 fleet averages, `≥ 15 kg` floor is enforced, and `> 200 kg` wheeled kiosks are
   downweighted. This removes the legacy 1-robot cloning artifacts (`Mg` 2040 CI compressed `14.4× → 2.2×`; `Ti`
   `342× → 7.5×`).
2. **Self-contained `RAWCLICMaterials` & deduplicated material physics (`R2`, `R3`, `R4`):** All six Dec 2026
   `RAWCLICMaterials` workbooks were distilled into `data/researched/rawclic_materials_local.xlsx` (zero external paths,
   zero NDA). PCBs use Tier-aware mixtures (`automotiveECU`, `ADASDomain`/`laptopMotherboard`, `DCDC`/`VFD`,
   `PCBWithSensors`), archetype areal mass (`0.35–1.50 g/cm²`) coupled to copper wt% via Iman–Conover ($\rho = +0.75$),
   explicit `E51` electrolytic-capacitor & `E38` `BaTiO₃` deduplication, and decoupled robot `Ta`. Magnets use native
   Bulk-vs-GBD NdFeB (`Tri(30 %, 60 %, 85 %)` GBD, `78/22 PrNd`, `1.5–5.5 % Co`), replacing the external
   traction-motor subprocess. Flagship batteries (`Figure 03 2.3 kWh`, `Optimus 2.3 kWh`, `Atlas 1.3 kWh`), modern
   `160–185 Wh/kg` LFP (`Walker S2`), three actuator architectures (Planetary QDD, Harmonic `CSG-2A-LW`, Linear
   Roller-Screw), discrete holding brakes, dexterous hands, true template driver counts (`28–40`), coherent mass-budget
   simplex (`0 %` negative frames), **38 chemical elements**, and separate **D3 upstream** (`Si_11N 10×`, `Ga 6.5–7.9×`,
   `In 6.5×`) are now modelled natively.
3. **Physical active-swap battery sizing, Weibull lifetimes, `E46.1` collection & macro coupling (`R5`–`R9`):** Stage
   `04` aligns to **Option 1 dating** (`2024 Q1–2039 Q4` building `1 January 2025–2040` stocks, `SHIFT = 0` in `05`),
   replaces `ceil(24/T_run)` with Little's Law active swap $(1 + t_{\mathrm{charge}}/T_{\mathrm{run}})\times\text{buffer}$
   at coupled $T_{\mathrm{run}} = E_{\mathrm{pack}}(02)/P_{\mathrm{avg}}(\text{type})$, adds `2025→2040` battery
   specific-energy growth (`250 → Tri(320, 420, 550) Wh/kg`) and cohort-vintage structural lightweighting, uses smooth
   Weibull survival ($\beta \sim \text{Tri}(2.5, 3.5, 5.0)$) with parent-robot coupled retirement, ISO-281 joint life
   (`6k/12k/22k h`), NMC/LFP chemistry mixture cycle life (`400/800/1500` vs `1500/3000/5000` to `80 % SOH`), `E46.1`
   EoL `collected` flows (`B2B 20/70/95 %`, `dispersed 12/39/65 %`), AR(1) `Q_robot` shocks coupled positively with DC
   compute in Stage `05` ($\rho \sim \text{Tri}(0.30, 0.60, 0.85)$), symmetric logistic-normal AR(1) type-share simplex,
   independent `SeedSequence` streams, Spearman/PRCC sensitivity exports, USGS 2025 gross/net `resource_limits.csv`, and
   paginated printed A4 landscape KDE figures (`0` `FigureTests v0.8.0` faults).

*(The historical stage-by-stage design record from October–November 2026 follows below for provenance.)*

Matthias, 2026-10-26: "The composition has the be for each of the type as there are different stock and flows for
them", and, choosing the answer offered: "One stage, 02_composition.py, with the same code for all six robot types,
writing each type's composition separately for stock-and-flow, and a comparison stage after it." 02 and 03 read the
inputs through the functions of 01, so that what they draw is what the schemas show.

The data file of each robot type's robots part by part, `data/researched/<n>_<name>/parts_taken_apart.xlsx`, is written
by its type's builder, `tools/<n>_<name>/make_parts_taken_apart.py`, both builders with the one copy of what they share,
`tools/parts_taken_apart.py` (Matthias, 2026-10-27: "Yes, put the builder in tools/make_parts_taken_apart.py as
proposed, with its test and documents"; rewritten on 2026-10-28, "Yes, rewrite"; every robot of type 1 its own rows on
2026-10-29, "Yes, build it"; a file and builder per type, each in its type's folder, on 2026-10-30, "Yes, build C").
Neither is a stage: each writes an input, not a result. Type 1's holds the values agreed in EVIDENCE.md E2.8 to E2.8e
(the G1, X1 and N1) and E5.12 to E5.19 (every other robot of type 1, one block each), type 2's those of E6.8 (the five
robots of its batch 1) and E7.4 and E7.5 (the 24 of its batch 2, and type 2's own template); a change to them is made
there, not in the `.xlsx`. Pressing Run on one replaces its file. Since 2026-10-30 ("Yes, build it", EVIDENCE.md E11.7)
types 3 and 4 have theirs, `tools/3_industrial_logistics_warehousing/make_parts_taken_apart.py` and
`tools/4_service_healthcare_interaction/make_parts_taken_apart.py`, both writing from the one copy of what types 3 and 4
share, `tools/parts_types_3_and_4.py` (their templates and every block of their batches, E11.7 open point A); each
robot of batch 1 in the file of its first type among 3 and 4 (19 robots in type 3's file, 8 in type 4's), so that its
rows stand in one file only.
Splitting the builder changed nothing of type 1's file: it equals the file before, cell for cell (VERIFICATION.md V84).
`tests/test_make_parts_taken_apart.py` checks that what it writes passes 01's checks 18 to 20, holds every robot of the
register's sheet Type 1 as agreed (the K1 in two versions, the G1+ the G1 with two head joints, the Asimov 2 the Asimov
1 times 38 / 35, the actuators of batch 1 at their modes as E5.12 gives them) and equals the file on disk, cell by
cell.

## The workbook

`data/raw/humanoid_robots_2040_workbook.xlsx`, Matthias's workbook of the 2026 research. It is read and never
changed. 01 reads two of its sheets:

- **`Taxonomy`** defines each category: what it is for, its height and mass, its joints (degrees of freedom) and
  payload, its anchor robot. One row per category, numbered "1." to "6.".
- **`Components & Materials`** holds the parts list of each anchor robot. Per part it gives the subsystem, the part,
  where it sits in the robot, how many units the robot has, the mass of one unit and of all units (minimum, mode,
  maximum, kg), the main material, the evidence and the source references. Each category's parts are closed by
  three rows:
  - the sum of the parts;
  - the stated mass of the anchor robot;
  - the difference between the two: the sum's mode minus the stated mass, in kg and as a share.

  The last row of the sheet is the sum over all six categories.
- **`Material Composition per Cat`** describes the same anchor robots by material, as a second, separate view: per
  material its grade, minimum, mode and maximum in kg, its share and its evidence. Each category's materials are
  closed by two rows: their sum, and the kilograms they leave unallocated. The unallocated row gives the gap to the
  parts list in its mode column and the gap to the stated mass in its maximum column. The workbook names which part
  is made of which material only in words, so parts and materials cannot be joined without estimates.

**Evidence.** Every row is labelled Direct, Derived or Estimate, and coloured by the workbook's own colour key:

- **Direct** (no fill): reported in a manufacturer or sensor datasheet.
- **Derived** (light yellow): calculated from other numbers.
- **Estimate** (light orange): engineering reconstruction, teardown or scenario model.

The schemas use the same colours. The workbook's numbers have not been checked against their sources independently.
None of them may be called measured unless its evidence says Direct.

## The six categories

The table is generated from the workbook by the functions of 01, not typed by hand.

| # | Category | Anchor robot | Parts | Units | Sum of the parts, kg (min / mode / max) | Stated mass, kg | Mode minus stated | Report of its own |
|---|---|---|---|---|---|---|---|---|
| 1 | Compact Research & Developer | Unitree G1 (China) | 13 | 32 | 30.53 / 35 / 39.47 | 35 (Direct) | +0 kg (+0.0 %) | `01_category_compact_research_developer_components_materials_2040.md` |
| 2 | Full-Scale General-Purpose / AI Research | Unitree H2 / H2 Plus (China) | 14 | 42 | 52.7 / 70 / 91.6 | 70 (Direct) | +0 kg (+0.0 %) | `02_category_full_scale_general_purpose_ai_research_components_materials_2040.md` |
| 3 | Industrial Logistics & Warehousing | UBTECH Walker S2 (China) | 11 | 112 | 66 / 72.4 / 80.3 | 70 (Direct) | +2.4 kg (+3.4 %) | `03_category_industrial_logistics_warehousing_components_materials_2040.md` |
| 4 | Service / Healthcare / Interaction | AgiBot A2 (China) | 10 | 38 | 62.2 / 69 / 76.8 | 69 (Direct) | +0 kg (+0.0 %) | `04_category_service_healthcare_interaction_components_materials_2040.md` |
| 5 | Heavy-Duty / High-Performance / Hazardous-Environment | Boston Dynamics Atlas [electric] (US) | 9 | 37 | 84.4 / 103.4 / 123.9 | 90 (Direct) | +13.4 kg (+14.9 %) | none |
| 6 | Defense / Public Safety | Notional 'Guardian-X' Configuration | 11 | 36 | 74.8 / 93.6 / 113.6 | 90 (Estimate) | +3.6 kg (+4.0 %) | none |
| | All six | | 68 | 297 | 370.63 / 443.4 / 525.67 | | | |

Two things to know when reading it:

- The anchor robot of category 6 is **notional**: a configuration the research assumes, not a robot that exists. Its
  stated mass of 90 kg is a target, labelled Estimate.
- In category 5 the parts add up to 13.4 kg more than the stated mass of Atlas. The workbook states this difference
  itself; the check confirms only that it is computed correctly.

## The shared lists

To compare the six robot types, every robot is written in the same words (Matthias, 2026-10-26: "I want that it is
possible to compare on a material level between the 6 types of roboy"):
- 12 part groups (what a part is; since 2026-10-30 "Wheels and wheel drives", of a robot on wheels);
- 7 body regions (where it sits; since 2026-10-30 "Base", the wheeled base of a robot on wheels);
- 17 materials, one fixed list since 2026-11-02, each name what it is (EVIDENCE.md E19 point 2: copper, brass, nickel,
  aluminium alloys, magnesium alloys, titanium alloy, steel, stainless steel, electrical steel, NdFeB magnets,
  battery cells, boards and components, plastics, fibre composites, ceramics, other, Not allocated);
- the number of motors.

Each of the 68 parts and the 35 material names of the workbook is placed on these lists in
`data/researched/shared_lists.xlsx`. Matthias decided the placements point by point; the decisions and their
reasons are in [SHARED_LISTS.md](SHARED_LISTS.md). The rules:
- A part placed in several regions is split only where the workbook gives the units of each region, and goes to
  "Whole body" otherwise.
- A workbook name that holds several materials goes to "Other" ("Mixed" until E19; the part group of such names is
  still "Mixed"). One exception is split by an estimate:
  robot 3's "Electrical & magnetics group", into NdFeB magnets, boards and components and copper as the remainder (point 9, sheet
  Splits). Each piece is its share of the name's kilograms, so the pieces add back to the workbook's minimum, mode
  and maximum, and every page marks them E.
- The kilograms the materials leave out of the parts list are shown as "Not allocated". Nothing is rescaled.

## The battery as cells only, and the element recipes

Matthias, 2026-10-26: "Battery materials should be the cells only in every robot type; the housing, BMS and busbars
belong to the other materials", and "The number of cells, which also defines the cell mass depends on the voltage,
which these batteries have and the robots use". The sources and every decision are in
[EVIDENCE.md](EVIDENCE.md), E1.7b to E1.7k.

- **The sheet Battery cells** of `data/researched/shared_lists.xlsx` says, for each robot type's battery row:
  - **Kept** (robot types 2 and 6): the workbook's row is cells already and stays. The row names the recipe its cells
    follow: the NMC cylindrical cell, as Matthias decided ("Robot types 2 and 6 both get NMC cells with a liquid
    electrolyte, using the car file's NMC recipe", E1.7e).
  - **Build** (robot types 1, 3, 4, 5): one way to build the packs from a cell: cells in series (from the pack's
    voltage) × cells in parallel (from its capacity) × packs, or, where no voltage or capacity was found (robot type
    5), the whole cells that hold the pack's energy. The cell mass is the number of cells × the mass of one cell from
    its datasheet. Every build of a robot type is equally likely; the pages show the middle one (the median) and the
    lightest to the heaviest.
  - **Rest**: where the workbook's row minus the cells goes. Robot type 1: its pack's enclosure, BMS and busbars,
    split into plastics (the remainder), electronics and copper by shares weighed in small battery packs. Robot types
    3, 4 and 5: Not allocated, which in robot type 5 gives up the 3.4 kg its cells weigh more than its row.

  The kilograms of each robot are unchanged; only where they sit moves.
- **The element recipes**, `data/researched/element_recipes.xlsx`:
  - **Cells:** the datasheet of every cell a build uses.
  - **Compounds:** each compound as a formula (atoms × the atomic masses of IUPAC 2024) or as mass shares.
  - **Recipe:** the parts of each recipe as a tree, down to their compounds: the NMC and the LFP cylindrical cell;
    the polymers (ABS, PC/ABS, flame-retardant PC/ABS, PA66-GF with its E-glass, CF-PEEK with its carbon fibre, TPU,
    silicone rubber); the fibre composites (two amine epoxies drawn half and half, carbon fibre with its sizing,
    CFRP, GFRP); the aluminium alloys 6061, 7075, A380 and ADC12 and the magnesium alloys AZ91D, AM60B and AM50A
    by their elements; and each robot type's plastics, aluminium and magnesium rows and robot type 3's composites
    row, split among what they name (each aluminium row: a die-cast part drawn as A380 or ADC12, the rest wrought,
    7075 and 6061; each magnesium row: an AM part drawn as AM60B or AM50A, the rest AZ91D, robot type 3 AZ91D
    alone). An item is a compound,
    a group, or another recipe (PA66-GF holds E-glass). A group's items are shares with exactly one remainder, so
    nothing is normalised, or alternatives drawn by their probability (the can: nickel-plated or stainless steel; the
    TPU's soft segment: polyester or polyether, half and half; the die-cast aluminium: A380 or ADC12, half and half;
    the AM magnesium: AM60B or AM50A, half and half).
  - **Rows:** which recipe each row of the workbook follows, for every shared material that has recipes; so far
    aluminium, magnesium, plastics, including robot type 1's battery pack enclosure (plain PC/ABS), and fibre
    composites.

  **The modes of an alloy's elements** follow Matthias's rules of 2026-10-27, best first:
  1. a standard's nominal composition (SAE AMS);
  2. certified reference materials and producers' certificates (the median over independent materials);
  3. a producer's nominal composition;
  4. where only university or research-institute analyses exist, their mean, leaving out any obviously wrong (E);
  5. otherwise the middle of the standard's range (E).

  The minimum and maximum are always the standard's limits.

  The sources:
  - aluminium: [EVIDENCE.md](EVIDENCE.md), E1.1 to E1.1f;
  - magnesium: E1.2 to E1.2e;
  - plastics: E1.8b to E1.8d;
  - fibre composites: E1.9b and E1.9c.

  The recipes of the other materials will be added to the same workbook; 02 takes them up without a change to its
  code.

## The checks

Before drawing, 01 checks that the workbook agrees with itself and that the shared lists place everything. The
list is `CHECKS_DONE` in `01_schemas.py`:

1. Every part has a number above zero, and a minimum, mode and maximum for the mass of one unit and of all units.
2. Every minimum is at most its mode, and every mode at most its maximum.
3. For every part, the mass of all units is the number times the mass of one unit, for the minimum, the mode and
   the maximum.
4. Every row's evidence is Direct, Derived or Estimate, and its colour is the one the colour key gives that
   evidence.
5. For every category, the sum row equals the sum of the parts' masses and of their numbers.
6. For every category, the difference row equals the sum's mode minus the stated mass, in kg and as a share.
7. The last row equals the sum of the categories' sum rows.
8. The number of parts equals the number stated at the top of the sheet (68).
9. The same categories, with the same numbers and names, are in all three sheets, and every category has its
   parts, its materials and their closing rows.
10. Materials:
    - every minimum is at most its mode, and every mode at most its maximum;
    - the sum row equals the sum of the materials;
    - every share equals the material's mode over the sum's mode.
11. Materials: the unallocated row equals the parts' sum minus the materials' sum at the mode, and the stated mass
    minus the materials' sum.
12. Shared lists: every part is placed exactly once, under its own name and robot type, in a part group and body
    region of the sheet Lists. A split adds up to the part's units, and the number of motors is a whole number from
    0 to the units.
13. Shared lists: every material name is placed exactly once, in a material of the sheet Lists.
14. Shared lists: every material name marked "Split" has its pieces in the sheet Splits:
    - exactly one remainder;
    - the shares of the others in order between 0 and 1, with their largest adding up to at most 1;
    - each piece labelled E and in a material of the sheet Lists.
15. Element recipes: every compound can be read and its mass shares add up to 1; every item of a recipe sits within
    an item of the same recipe and is a compound, another recipe or a group; no name is both a compound and a recipe,
    and no recipe contains itself; the items of a group are shares with exactly one remainder, in order and leaving it
    above zero even at the bounds, or alternatives whose probabilities add up to 1; every cell has its recipe, its mass
    and its energy.
16. Battery cells: every robot type's battery row is kept or built from cells, not both; a kept row names the recipe
    its cells follow; each build's cell is in the sheet Cells, its cells in series within one cell's voltage of the pack's voltage, its cells in parallel within
    12 % of the pack's capacity, its cells at most 85 % of the packs' mass; the rest has exactly one remainder, shares
    in order, materials of the sheet Lists, and never falls below zero where it goes to a material.
17. Material recipes: every piece of a shared material that has recipes (so far aluminium, magnesium, plastics and
    fibre composites, the rest of a battery row included) has exactly one row in the sheet Rows, naming a recipe of the
    sheet Recipe, and every row names a piece that exists.
18. Each robot type part by part (`data/researched/<n>_<name>/parts_taken_apart.xlsx`; type 1's EVIDENCE.md E2.8 to
    E2.8e and E5, type 2's E6.8, E7.5, E8.3 and E9.6; since 2026-10-30 the same checks for every type's file): the robots
    of the file, type 1's 32 since 2026-10-29 (the register's 31, the Booster K1 in two versions), type 2's 102 (96 of
    its 97; the GR-1, the H2-X, the Walker Tienkung, the AICO 2, the RB-Y1 and the R1-D in two versions each), each named
    in the sheet Robots
    and with rows of its own on the sheets Joints, Parts, Boards, Sensors and Constants; JointParts, Shares and SensorElements are one set for all ("We can assume, they are similar within
    given ranges"), a joint with a module mass following the joint parts of its size scaled to that mass. Checked:
    every min, mode and max in order, and every estimate (E) at least half to 1.5 times its mode, cut only at 100 % for
    a share and at 1 for a large joint's factor (Matthias, 2026-10-27: "Estimates should be larger than known
    numbers"); every label W (weighed), S (source) or E; every group of shares with exactly one remainder that never
    falls below zero; every material and body region on the shared lists; every part or component of one material, of
    shares, or computed; for each robot its joints adding up to its joint modules, each number once, its module masses
    all three or none and in order, exactly one part taking its remainder (the frame), and its own constants (mass,
    battery, cable length) there; every joint in a heat group of the sheet MagnetGrades, each group a distribution
    over known grade classes, each class once, its probabilities adding up to 1, every group the heat group of a joint;
    every sensor element of a listed sensor; every shared constant there. A file of one robot only, without the column
    Robot, and the sheet Joints with its former base grade class and scenarios, stop the reading: the old layout goes
    entirely. Since 2026-10-29: a robot whose sources give no joint torques has its joints as shares of its joint
    modules (sheet Joints, "Share of the joint modules"; E5.17 point 1): every joint its share, above 0 and at most 1,
    no module mass beside it, the shares adding up to 1, and the shared 'Joint modules, share of the robot mass' there;
    since 2026-10-30 (open point A of batch 2's entry) such a robot may also have joints with their masses: its hands
    or grippers, outside the template, and joints in place of the template's rows of their groups; the template is
    the share rows of the robots with no such stated body joint, alike in all of them, and a robot with stated body
    joints has the template's rows less those of exactly the groups it states; since 2026-10-30 (the robots on wheels,
    E9.7 point 7) a file may hold two templates, each robot alike the others of its own (named by what its rows
    average, in the last brackets of their names), the drive wheels', steering and lift motors outside it as hands are;
    a robot on wheels (a joint of its wheeled base) takes the shared numbers on wheels ('Joint modules, share of the
    robot mass, on wheels', 'Battery energy per kg of robot, on wheels'), has at least one drive wheel, and its lift
    column and its lift motor come together; since 2026-10-30 (E11.7 point 2) a robot of type 3's or type 4's file
    takes types 3 and 4's shared numbers, under names of their own ('Joint modules, share of the robot mass, types 3 and
    4', '…, types 3 and 4, on wheels', 'Battery energy per kg of robot, types 3 and 4', '…, on wheels'), so that no
    shared number has two values under one name in a type drawn over several files;
    every robot its battery voltage and capacity both, or neither and the shared 'Battery energy per kg of robot'; a
    pack with no mass, its housing a share of its cells, never the pack's remainder, and the shared 'Battery housing,
    share of its cells (packs not weighed)' (since 2026-11-02, EVIDENCE.md E20); a part that is a share of
    the robot's mass (the shell), the shared 'Shell, share of the robot mass'; a material written 'A or B' (the battery
    housing, "Aluminium or Plastics") each on the shared lists.
19. Robot type 1 part by part, against the sibling projects' files it reads where they lie (absolute paths in
    `data.vehicle_pcb_composition`, `data.vehicle_sensor_composition`, `data.data_center_element_composition`,
    `data.traction_motor_magnets`, `data.traction_motor_steels`; never copied, never written): every car board category with its gold, silver,
    palladium, tin and nickel (RAWCLICVehicleElectronics, `04_VehiclePCBComposition.xlsx`); every car sensor type
    (`07_VehicleSensorComposition.xlsx`); a tantalum row (RAWCLICDataCenters, `04_DataCenterElementComposition.xlsx`,
    sheet BoardsAndComponents); every magnet grade class a heat group can draw (RAWCLICVehicleTractionMotor,
    `10_MaterialElementDefinitions.xlsx`, sheet PermanentMagnetNdFeB); its sheets of steels, ElectricalSteel and
    CastFeSteel. A file or a sheet that is not there is a fault.
20. Robot type 1's grades (`check_grades`; EVIDENCE.md E5.18, E5.19; Matthias, 2026-10-29: "Yes, build it", point 4):
    every part or component of steel or titanium has a grade (the column Grade of the sheets JointParts, Parts and
    Shares), a copper part may (the nickel strip, brass), no other has one; every grade ('A or B': each, the electrical
    steel "M19 or M27") is a recipe of the element recipes or a steel of RAWCLICVehicleTractionMotor's element
    workbook (sheets ElectricalSteel and CastFeSteel, read where they lie), and such a steel has every minimum at most
    its maximum and a remainder. Until 2026-10-29 check 20 tested every robot's height and mass against its type's
    limits in the sheet Taxonomy; Matthias, 2026-10-29: "You set the limits, which are not based on any published
    recommendation, therefore why this flaging, only if it is exclude due to a limit given in the code": removed, the
    code's own limit (15 kg, check 21) kept.
21. The register of every known humanoid robot (`data/researched/humanoid_register.xlsx`, sheet Robots; EVIDENCE.md E4
    to E4.11): every number once; a robot with types has one or two different robot types of the six, a robot without
    has an entry saying why (not assigned, or the same robot as an entry with types); every form known; every mass
    min, mode and max or none, in order from 0; no robot of type 1 below its lowest mass (15 kg,
    `composition.type_one_lowest_kg`); every robot its column "Taken apart as" names (each version, '; ' between
    them) in the parts file and of type 1.
22. The register's sheet Type 1 (Matthias, 2026-10-29: "There has to be an excel sheet where all the robots of the
    different types are fully listed. For now it has to be just all for type 1."): every robot of type 1 of the sheet
    Robots, its leading or its second type, listed once and nothing else, every cell as in its row of the sheet Robots;
    its column "In the run" what 02 does with it: "drawn: its own parts" for a robot with rows in the parts file, "not
    drawn: no mass stated" for a robot without a mass; a robot with a mass and no rows of its own is a fault wherever
    a robot of type 1 has rows (since 2026-10-29 every robot of type 1 has its own). A register without the sheet stops
    02. Since 2026-10-29, evening (on "Yes, as proposed", point A), the register has one sheet per type listed, Type 1
    and Type 2, and the check is the same for each sheet "Type n"; a type none of whose robots is taken apart yet says
    "not drawn: its type drawn from the workbook, none of its robots taken apart yet". Since 2026-10-30 ("Yes, build
    C", Q2 and Q4): a robot is taken apart where all its versions are robots of its type's parts file; in a type some of
    whose robots are, one with a mass and no rows of its own says "not drawn: not yet taken apart" (no longer a fault:
    its type's draws then come from the workbook, point 4 of "Robot type 2 part by part"); and a robot
    taken apart that no sheet of its types lists is a fault (so a register without its sheet Type 1 still stops 02).
    Since 2026-10-30 ("Yes, together", "Yes, build it", EVIDENCE.md E10.1): the sheets Type 3 and Type 4 too; a robot
    without a mass says "not drawn: no mass stated" in every sheet, also while its type is drawn from the workbook: it
    is not in the evaluation (Matthias, 2026-10-30: "If there is no mass then it should not be taken into the
    evaluation"), and the pages count only the robots with a mass. Since 2026-11-05 ("Yes, 3 to 5", EVIDENCE.md E30): an
    outlier of the setting `composition.outliers` says "not drawn: an outlier" in the sheet of each of its types, also
    where it is taken apart (`check_type_sheet`), and every number of the setting is a robot of the register
    (`check_outliers`); see "The outliers, not drawn". Since 2026-10-30 ("Yes, build it", E11.7 point 5 and
    open point C): a robot taken apart in the parts file of any of its types is "drawn: its own parts" in the sheet of
    each of its types, and a type is drawn part by part when a robot of its sheet is (E10.1's wording for a robot with
    its own parts in another of its types removed: no sheet says it any more). Type 2: 96 robots drawn, the Xialan S0
    without a mass. Type 3: 181 listed, 72 drawn (51 with their rows in type 1's or type 2's file, 21 of its batch 1),
    97 not yet taken apart, 12 without a mass; type 4: 135, 33 drawn (17 and 16), 98 not yet taken apart, 4 without a
    mass; both with their draws from the workbook until all are in.

02 runs every one of these checks, and one of its own (`check_composition`): an item that follows the energy of a cell
(the NMC cell's coatings and foils) sits only in the recipe of NMC cells, used as the recipe of cells; never in a row
of the sheet Rows, nor within another recipe, where there is no cell to take the energy from. Unlike 01, 02 stops on
any fault, before anything is written.

Two numbers count as equal when they differ by at most `checks.tolerance_kg` (0.001 kg). A fault does not stop the
drawing: the faulty row is drawn in red, the fault is listed on `faults.png` and counted on the overview.

The checks test whether the workbook agrees with itself, not whether its numbers are right. That needs the sources,
report by report.

## What the schemas show

Since 2026-10-29 (Matthias: "I told you the 01 figures are shit", "Also the overview acn be done nicer!!", then "Yes,
build it" on the specification in HANDOVER.md): every page of 01 is 16 × 9 inches with no text below 14 points (at
least 18 pixels fit to a 1920 × 1080 screen, tested), the notes once on a page of their own, plain words (tested: no
file names of documents, section numbers or codes), published colours. Since 2026-11-13 the boxes and the four groups
of how a robot is taken apart in the U.S. Web Design System's colours of grade 60 (designsystem.digital.gov: white text
on them stands out 4.5 : 1 or more), of its hues those every reader tells apart, colour-blind too: every box's title
white on a band of its colour, the rest of the box that colour at 12 % with its text dark, a part's name dark on its
group's light shade, below the group's title (Matthias: "There are color schemas, which address the topic", "This is
perfect"; the rule in the GitHub folder's CLAUDE.md, the tests `TestBoxTitles`). Until then Paul Tol's "light" scheme for
the boxes and his "bright" scheme for the groups. Pages only for the robot types `output.robot_types_with_pages` names
("Type 1 only"; types 1 to 4 since 2026-10-30, E11.7 open point B):

- **`overview_1.png`**: how the model works, as boxes joined by arrows: the inputs (the research workbook, the
  register, the robot types part by part with the builders that write them, the element recipes; the sibling projects'
  data in another colour), the stages (00 to 03, each with its file, drawn from `STAGES`, the one list a test compares
  with the numbered files; since 2026-11-05, "Yes, all ten", E35), what each writes (02 the draws of each robot type and
  its pages, 03 the comparison pages). How many robots of each type are taken apart: on
  overview_2's cards (since 2026-11-02: six types' counts ran out of their box; "Sorry overview_1 is bad", "Yes, build
  it"). A test draws both overview pages with every type taken apart and checks that every text stays in its box.
- **`overview_2.png`**: the six robot types as cards: the types taken apart in colour with their robots and their
  masses, the others grey, "not yet worked on"; the faults found; and what is open, counted from the register (since
  2026-11-02): the robot types with robots with a mass not yet taken apart, each with how many, then the stock-and-flow
  model (04); with every robot taken apart, "Open: the stock-and-flow model (04)." (since 2026-11-05).
- **`notes.png`**: how to read the pages, once.
- **`faults_<k>.png`**: the faults with where each is, or "No fault found"; what was checked (CHECKS_DONE) and what the
  checks cannot tell; as many pages as needed.
- **`categories/1_<name>_robots_<k>.png`**: robot type 1's robots of the parts file, grouped by what their joints rest
  on (weighed, from a robot taken apart; masses stated; from their torques; a share of the robot's mass), the lightest
  first within each group. Each row: the robot and its height; its mass as a bar from its min to its max with its mode
  a dot, on one kg axis for all, the mode written; its joints (two encoders a joint), marked where they are a share of
  its mass; its battery's energy at the modes as a bar on one Wh axis, written; five cells (mass, joints, battery,
  boards, frame and shell) coloured by where the numbers of their rows come from: weighed (label W), from the maker
  (label S, its first source in the sheet Sources the manufacturer's or the actuators' maker's), from a third party
  (S, any other source), estimated (E); a cell whose rows differ is striped, one stripe each. Each parts file's sheet
  Sources holds every source its rows cite, those of the sheets one set for all (MagnetGrades, JointParts, Shares)
  too (since 2026-11-05, "Yes, all ten", E35 item 7: M30, T1, T3, T3k, Bizzo 2014 and Drexler 2025 had been missing
  from some files).
  Since 2026-11-13 (Matthias: "These tables are very very bad. The table hearder is just shit", "Text goes into other
  field. There are units and the header has units. Especially the scales are not understandable", "NO NO NO, why are
  there now no scales. You can do it better", "It is a waste of space", "Aligne the header damit!!!", "Define rules and
  test damit!!"; the rule "Tables on a page" in the GitHub folder's CLAUDE.md §5): every column its own field, as wide
  as its title and its widest entry measured as drawn (`table_fields`), 0.15 inch between two; the width left before
  the cells goes to the two bars, half each. The units once, in the titles: Height (m), Mass (kg), Battery (Wh); the
  entries plain numbers. The mass's bar and the battery's bar each first in its column, its most likely number
  right-aligned after it; each bar with its scale (`bar_scale`): a line, its ticks and their numbers just above the
  bars, from 0 to a round number at or above the largest robot drawn, as many numbers as fit, thin lines from the ticks
  down through the rows. The heading in two tiers: the titles white on the U.S. Web Design System's gray 60, each
  where its column starts (a bar's) or as its entries align (names left, numbers right), on one baseline; below, on its
  light shade, the scales and the five cells' names on one baseline. A group's heading dark on that light shade. A
  robot without a battery: "no battery" from the bar's start, on its row's background. No column of the base on wheels
  ("the base column is a wast of space, as it is hard applicable. Have it as a footnote for the few robots"): a robot
  on wheels has its base's mark after its name (`base_marks`: ¹ the base most of the type's robots stand on, ² the
  next), each page's key names the bases of its rows ("On wheels: ¹ 2 wheels, 2 casters; …"); 17 rows a page (18
  before) to leave the key its third line. Tested on every page of every robot type (`TestRobotsTables`, each of his
  faults put back into a copy of 01 and caught).
- **`categories/1_<name>_robot.png`**: robot type 1's kinds of part, where they sit on the robot (the marks and
  colours of 02's figures, one copy of the drawing in 01), the joints whose magnets are for 150 °C or more in most
  draws ringed red. Since 2026-11-13 each kind in the colour of its group of how a robot is taken apart (joints,
  battery, electronics, body; Matthias: "Yes, both": 14 colours of their own could not all be told apart, FigureTests'
  colour rules), its number or letter telling the kind; beside the robot the kinds under their group, one line each,
  the joints in the first column, the other groups in the second, 34 points a line (Matthias, on the page with what
  each kind holds beside the robot: "These two figures look ugly. The different text are much to close. It looks
  overloaded", "Yes, all").
- **`categories/1_<name>_kinds_of_part.png`** (since 2026-11-13, "Yes, all"): what each kind of part holds, a row per
  kind with its mark in its group's colour, on a page of its own after the robot page.
- **`categories/2_<name>_robots_<k>.png`, `categories/2_<name>_robot.png`** (since 2026-10-30): the same for robot type
  2; its robots on wheels in sections of their own ("On wheels, every joint from its maker", "On wheels, joints a share
  of the robot's mass"), each row with its base in plain words (its drive wheels, steered or omni, its casters) and ‡
  where it has a lift column; its robot drawn with, beside its feet, a base on wheels (F) and a lift column (G), the
  twelve kinds listed.

The pages described below are those of a robot type whose steps have not begun, drawn by its former code when the
setting names it; they are redone by his rules when its steps begin. `01_schemas.py` draws them into
`figures/schemas/`:

- **`overview.png`**: the stages, how every mass is given, the six categories (anchor robot, number of parts and
  units, sum of the parts, stated mass, report), the faults found, what is open.
- **`categories/<n>_<name>.png`**, one page per category:
  - its definition;
  - four boxes: the anchor robot, height and mass, joints and payload, and the sum of the parts against the stated
    mass, with whether the category has a report of its own;
  - the parts list, grouped by subsystem, each part with where it sits, its number, the mass of one and of all units
    (min / mode / max), the main material, the evidence and the sources, coloured by evidence.

  The workbook does not always keep a subsystem's rows together. Category 5 has "Structure & Protection" in rows 71
  and 75 to 76, so a page groups them, in the order in which each subsystem first appears.
- **`categories/<n>_<name>_shared_lists.png`**, one page per robot type in the shared lists, so that Matthias can
  verify every placement:
  - every part with its part group, body region and motors;
  - every material with its shared material and the reason for its place;
  - bars of the kg at the mode by part group, body region and material.
- **`categories/<n>_<name>_robot.png`**, the robot type in one view:
  - **On the left, the robot.** It is drawn to its height, at the same scale on all six pages (a dotted line marks
    1.85 m, the tallest). Its outline is the shell and its dark lines are the frame. Battery, computer, sensors,
    cables and cooling sit where they are; a dot marks each joint with motors, and a ring marks joints whose motors
    the workbook places in several regions without numbers.
  - **Labels.** The part groups are labelled on the left, the body regions and what is spread over the whole body
    in the middle.
  - **On the right, its materials as bars**, all 13 in the same order and on the same kg scale on all six pages,
    each with a line from the sum of its minimums to the sum of its maximums (bounds, not a likely range).
  - **The battery as cells only** (dotted, E), from the sheet Battery cells: the bar is the middle build, its line
    the lightest to the heaviest build; a note says how the cells were counted and where the rest of the workbook's
    row went. A bar that takes part of that rest says "partly an estimate (E)". Robot types 2 and 6 say that their
    row is cells already and kept.
  - The page says when the workbook gives no height for the anchor robot (categories 3, 5, 6), so that the middle of
    the category's height range is drawn.
- **`faults.png`**: every fault in red, or "No fault found", then what was checked and what was not.

Masses are rounded to three decimals on the pages; the checks use the workbook's full values.

## What 02 draws

`02_composition.py` draws each robot type `composition.draws` times (200,000; the tests and Claude's checks use a few
thousand). The same code serves all six robot types. Matthias agreed the specification and its recommendations a to
g on 2026-10-26 (HANDOVER.md).

**One run at a time (since 2026-11-15).** A run of 02 marks itself first (`claim_run`: the file
`data/consolidated.running`, beside its staging folders, with its process number); a second run started while that
process is going stops before it touches anything and says so, and the mark goes when the run ends, however it ends.
Two runs at once had written into the same staging folders (VERIFICATION V239).

**Its memory (since 2026-11-13).** Matthias's run of 02 held 43 GB on his 16 GB computer and wrote nothing ("This is
very very bad designe!!!", "Fix it damit and this never ever happens again. We always do Monte Carlo", "It must
adopte, so if data are added, it still works!!!"; the rule in the GitHub folder's CLAUDE.md §4). 02 now holds one
robot type at a time, each in a process of its own since 2026-11-14 (`one_type_in_its_process`, `draw_one_type`): drawn,
checked, its tables and pages written, its draws of the materials and elements kept in a file, and when the process
ends all its memory goes back to the system (in one process the memory each type had let go stayed with the process
and added up over the six types, measured: VERIFICATION V237); the kept draws are read back one type at a time, given
the same element columns and written; each robot's parts and
joints' structures only over its own draws (`PartBlocks`), so that the memory grows with the draws and the materials
and elements, never with the number of robots; for a type over several parts files each file's shared draws only over
its own robots' draws (`Shared.keep`, the random numbers as before); each table built only when it is written, each page
written and freed before the next; its large draw tables kept on the disk, memory-mapped (`DiskArrays`), so that the
system holds in memory only what is in use and writes the rest to the disk, never to its swap. Before any type is
drawn, a trial of 2,000 draws of each gives the memory the run will need (`memory_needed`, on the safe side: the draws on
the disk counted as if in memory, its peak twice the measured, the pages added; this process and one type's process
counted together: `run_memory`); a run whose estimate passes half the computer's memory stops there, nothing drawn.
Everything goes into staging folders ('<output folder>.writing') and reaches the output folders only when every type
adds up. Since 2026-11-14 also: each robot's draws written to one file of its type as soon as it is drawn
(`RobotSpill`), each table put together straight into its file (`DiskArrays.gathered`) and written block after block of
draws (`save_float32`). The outputs are byte for byte those of before (VERIFICATION V236, V237). Measured by
tests/test_memory.py at 2,000, 5,000 and 20,000 draws (never more), extrapolated along the line through the two largest
to the 200,000 draws of the real run and raised by half (the rule of 2026-11-14; measured 2026-11-15): 02 4.1 GB, 03 (which reads 02's tables memory-mapped and
frees each page as it is written) 1.2 GB, 04 4.8 GB, each below half the computer's memory (8.6 GB); the test fails
where one would not fit.

In each draw:

1. **Each part:** the mass of all its units, one triangle on the workbook's minimum, mode and maximum (recommendation
   a: the units of a part are drawn together, as the workbook gives one range per part). Its part group takes it,
   and its body region; a part split by units gives each region its units' part.
2. **Each material row:** a triangle on its minimum, mode and maximum. A row split by the sheet Splits: each share a
   triangle, the remainder 1 minus the others.
3. **The battery as cells:** one build drawn, all builds of the robot type equally likely; the cells are their number
   times the mass of one cell. The rest, the row minus the cells, is split by the shares of the sheet Battery cells.
   A kept row is cells as it is.
4. **The elements:** each piece of a material that has a recipe, times the recipe's element shares, drawn:
   - every share a triangle, every remainder 1 minus the others;
   - every group of alternatives one state, drawn by its probabilities, never blended (the can, the TPU's soft
     segment, the epoxy);
   - a recipe drawn once in each draw and used wherever it sits in the robot type: the hard-segment share of TPU is
     one uncertain quantity, not one per row (drawing it per row would narrow the band);
   - the NMC cell's coatings and foils are their mode times f, the cell's energy per kg over the mode of the NMC
     cells, 241.5 Wh/kg (E1.7i): of the drawn build's cell, or, for a kept row, drawn from the NMC triangle 232.5 /
     241.5 / 256 Wh/kg (recommendation f; the settings `composition.nmc_wh_per_kg_min`, `_mode`, `_max`).
   Of them, only the **elements of interest** are written (EVIDENCE.md E19 point 3; Matthias, 2026-11-02, "Yes, agree
   E19"), from what is recovered as elements, as RAWCLICDataCenters counts them: Li, B, Mg, Al, Ti, Mn, Co, Ni, Cu, Ga,
   Sr, Nb, Pd, Ag, In, Sn, Ta, Au, Pb, Nd, Pr, Dy, Tb. Copper and nickel are each their metal whole (Cu, Ni), with a
   recipe or without. The aluminium, magnesium and titanium alloys keep their whole mass as materials, for the total
   weight, and give as their element (Al, Mg, Ti) the metal their recipe holds, for the inflow needs (Matthias,
   2026-11-02: "I need both alloy mass and then also the Al mass. The first for the total weight and the last for the
   inflow needs", "Yes do it as writen in A"; EVIDENCE.md E24; a light alloy with no recipe its metal whole); their
   other elements stay in the alloy, in no element, and are shown in the alloys table. The NdFeB magnets give their Nd, Pr, Dy, Tb, Co, B, Nb and Ga; the battery
   cells their Li, Ni, Co and Mn, and the Cu and Al of their foils and tabs (the recipe's items marked "As metal"; "The
   foils are recycled to the elements"); the boards and the sensors their metals of interest, not the glass, epoxy and
   bromine of the board. Steel, stainless steel, electrical steel, brass, plastics, fibre composites, ceramics and other
   stay materials: no Fe, Cr, Mo, V, Zn, C, H or O. Every element of the recipes is still drawn and checked to add up,
   but not written. This replaced, on Matthias's word ("Yes, remove them", 2026-11-02), E17's two columns per element
   (as metal and bound) and the setting that left hydrogen, nitrogen, oxygen and the like off the pages.
   **What each element of interest counts, and what of it stays in another material** (audited on 2026-11-02, his
   words "I want this verified and documented. I need to have the accurate Cu element Nd etc."; the numbers in
   VERIFICATION.md V149): Li, Co, Nd, Pr, Dy, Tb, Nb, Ga, Pd, Ag, In, Ta and Au are counted wherever 02 draws them.
   Cu is the copper of the material Copper, of the boards and components (since 2026-11-05 the cables' too, "The
   electronics by their components") and of the battery cells' foils and tabs;
   the copper inside the aluminium alloys, brass, the steels, the magnets and the magnesium alloys is not counted
   (80 to 91 % of all the copper is counted). Ni: the battery cells, Nickel and the boards, not the nickel in the
   aluminium alloys and the steels. Mn: the battery cells, not the manganese in the steels and the aluminium alloys.
   B: the magnets and the boards' metals, not the boron of glass fibre and plastics. Sn and Pb: the boards, not the
   aluminium alloys' (copper: also the copper fixed in alloys and the inflow, written apart, E25: `copper.npy`, the Cu
   panel of the element pages). Al, Mg and Ti are the metal the light alloys hold (since E24; until then their whole mass, 8 to
   12 % more), with the battery cells' and the boards' aluminium; not the aluminium of plastics, magnesium alloys, electrical steel and
   magnets. An element inside another material goes where that material goes when it is recycled.
5. **Not allocated:** the parts minus the materials. The two are drawn independently, so it is below zero where the
   drawn materials weigh more than the drawn parts (recommendation b: allowed, and the summary gives the share of
   draws).
6. **Materials without a recipe yet** (in the workbook's rows: the NdFeB magnets, the boards and components, the
   steels, ceramics and other): their kilograms are drawn; their elements are not, and the summary and the pages say so
   (recommendation c). Copper and nickel are their metal whole all the same, and a light alloy with no recipe its
   metal whole.

Each robot type has its own random numbers, from `composition.seed` and its number, so that it gives the same draws
however many robot types are drawn. Nothing is normalised.

After drawing, 02 checks every draw (`draw_faults`), and writes nothing if one fails:
- the materials and Not allocated add up to the parts, and so do the part groups and the body regions;
- the elements of the recipes add up to the materials that have recipes, within 0.1 %: the compounds written as mass
  shares are rounded to five decimals, and 01 lets a compound's shares add up to 1 within 0.001;
- the elements of interest add up to the materials they come from; copper and nickel are each their element whole;
  no other material, the light alloys included, gives more than it weighs (E19, E24);
- the cells and the rest add up to the battery row;
- nothing is below zero except Not allocated; and, in a draw where a remainder of the robot drawn (its frame, a weighed
  pack's housing, a joint's structure) is below zero, what falls below zero with it (a part group, a body region, a
  material, an element): that is reported in the run and on the type's notes page, each quantity with its number and
  share of draws, the draws kept as they are, not a fault (Matthias, 2026-11-02, "A, as recommended", EVIDENCE.md E21:
  the 1X NEO's stated 842 Wh in its stated 29.9 kg leaves its frame below zero in some draws, and nothing 1X states
  sets its joints; CLAUDE.md §7: a remainder below zero keeps its negative draws, which show a fault).

## What 02 writes

**While it runs** (since 2026-10-30, "Yes, build them"), 02 says each step as it begins and its time when it ends:
reading the inputs ("read in 12 s"); checking every input ("no fault, in 8 s", or the faults); each robot type as it
is drawn, part by part over its robots (every tenth robot of its parts file said: "robot 10 of 102 drawn: Astribot
T1") or from the workbook ("done in 3 min 40 s"); checking that the draws add up; each type's draws written and its
pages drawn; and last "02 done in 6 min 57 s", or "02 stopped after …: nothing is written" where a fault stops it.

**No text over a chart** (Matthias, 2026-11-02: "Cupper is bad. Text over the figures. Build a rule, which prevents this. The figure is first and not the text Tex can go to other places"; EVIDENCE.md E26): no text inside a chart lies over its bars or lines; 02's `texts_over_data` finds any, and a test applies it to every page 02 draws of a robot type taken apart. A number that does not fit goes above the panel or onto a page of its own.

**Pages of an earlier run** (Matthias, 2026-11-02, "02 removes them itself"): a robot type's numbered pages are a
series each, `<n>_<name>_<notes|elements|means|materials|alloys>_<k>.png` in `figures/composition/` and
`robot_type_<n>_<notes|elements|overview>_<k>.png` in its folder of `figures/parts_taken_apart/`. After drawing a type's
pages, 02 removes, each by its exact name, the pages of each series numbered beyond the last it has just drawn (all of
a series of which it drew none), and says each ("… removed: a page of an earlier run no longer drawn"); nothing else
in the folders is touched (`remove_pages_not_drawn`). The pages of where each material sits, named by material or
grade, are not numbered and not part of this.
What it prints changes no draw.

For each robot type, a folder `data/consolidated/<n>_<name>/` (the folder another repository reads; not in git):

| File | What it holds |
|---|---|
| `materials.npy` | kg per robot by shared material (17 columns, Not allocated included), one row per draw, float32 |
| `elements.npy` | kg per robot by element of interest (E19 point 3), every robot type the same columns: those any of them holds, in the order of 01's table of atomic masses |
| `part_groups.npy`, `body_regions.npy` | kg per robot by part group and by body region |
| `total.npy` | the robot's mass, the sum of its parts |
| `copper.npy` | since 2026-11-02 (EVIDENCE.md E25: "we have to destiguish, what is fixed in alloys like Al aalloysa nd brass", "and what can be recycled as elemental Cu"): kg per robot of copper recycled as copper (the element Cu: the material Copper, the boards and components, the battery cells' foils and tabs), fixed in alloys (the copper the aluminium alloys, brass, steel, stainless steel, electrical steel, the NdFeB magnets and the magnesium alloys hold by their recipes or fractions, which goes where the alloy goes), and the inflow, both; three columns, draw by draw, adding up in every draw (02 checks it); in the summary as rows of the kind Copper |
| `<name>.txt` | the columns of each `.npy`, one name per line |
| `summary.xlsx`, `summary.csv` | per material and per element: the mean, the median, the 95 % interval (2.5 % and 97.5 %), all over the draws that hold it, and "Held in", the share of the draws that hold it; the share of all the draws below zero; whether the material is in the elements of interest (Yes: its metal whole; Partly: its elements of interest; No: it stays a material, or has no recipe yet) with its kilograms that are, at the mean of the same draws; empty statistics where it is 0 in every draw |

Row i is the same draw in every array of a robot type, so that a later stage can pair them (the format of
RAWCLICVehicleTractionMotor, recommendation e). With 200,000 draws that is at most 60 columns × 200,000 × 4 bytes,
at most 48 MB per robot type.

And a page per robot type, `figures/composition/<n>_<name>.png`: its kg by material (all of the robot, Not allocated
included) and its kg by element of interest. Each bar is the mean of the draws that
hold it; its line spans 95 % of them; "Held in" gives their share where it is not all. The numbers stand beside the
bars, with three significant figures, so that a few grams of an element are not printed as 0.

**A 0 is not part of a distribution** (Matthias, 2026-11-01: "It can not be that median is 0. If a value is 0 then it
is NOT part of the distribution", then "Check for all with 0 values. There needs to be a rule"; the rule in the GitHub
folder's `CLAUDE.md` §7; VERIFICATION V125 and V126). A robot without a part holds 0 kg in it in its draws, and a
robot type drawn over many robots holds a material in some draws only. Every statistic of 02 and 03 is made by one
function, `statistics_of`: the mean, the median and the 95 % interval over the draws that are not 0, and the share of
the draws they are. A remainder below zero (Not allocated, a frame) keeps its negative draws, which show a fault; a
quantity 0 in every draw has no statistics (an empty cell in a table, "–" on a page). The draws themselves keep their
zeros, since sums are made on raw draws: a robot's copper is the sum of its parts, and a part it does not have adds
nothing. The register likewise: a catalogue's "0.0" is "not stated", never a mass of 0 (the Reflex, 257, listed with no
mass since 2026-11-01).

**The alloys and grades** (E19 point 4; Matthias, 2026-11-02: "So if elements are in alloys, then one has to know
it"): each alloy, grade and magnet class a robot type taken apart holds, what it holds by its recipe (each element from
its least to its most share of its mass, its base metal the rest; a magnet class by the least and most of its drawn
fractions, RAWCLICVehicleTractionMotor's own), and its kg in one robot, on the alloys pages after the material pages.

## How a robot is taken apart: four groups and their parts (since 2026-11-08)

Matthias, 2026-11-08: "I want a detailed list of the component, so it is easy to understand and establish a recycling to
know how to take it apart!!!", the groups in his words ("jointes with also wheel, hydrowlic", "just battery",
"electroncs with PCB, wires and sensors", "the body, which includes screws"), "Also the joints the can be split up in
smaller parts. I waht schemas for this", "Yes do it", "Yes, add 1 to 3" (EVIDENCE.md E50).

**The list, once.** `01_schemas.py`'s `TAKEN_APART` holds the four groups and their 14 parts, in the order every page
shows them; its page `figures/schemas/taken_apart.png` draws them, with what each part holds, from that list alone.

| Group | Its parts |
|---|---|
| Joints (every joint, with the wheels, the lift column and the hydraulics) | Magnets · Motor windings and steel · Gears and bearings · Housings and other parts · Hydraulics |
| Battery | Cells · Housing, busbars and wires |
| Electronics (every board, wire and sensor, wherever it sits) | PCB · Small PCB · Wires · Sensors |
| Body (what holds the robot together and covers it) | Frame · Shell · Screws, pins and bearings |

**Step 1, the rule (01).** Every kilogram 02 books has a part (`taken_part`): a sensor and its housing the sensors,
wherever it sits; a circuit board a PCB in the kind Boards and computers, a small PCB anywhere else (a joint's driver
board, the battery management board, the head board, the small boards in the legs); a cable or connector a wire; NdFeB
magnets in the joints group the magnets; battery cells the cells; every other row by its name (`TAKEN_BY_NAME`: a fan
and a heat sink a PCB, a gear stage a gear, a housing or flange a housing, a hydraulic actuator, valve or actuator body
the hydraulics, a screw or pin the screws, a shell or cover the shell, the frame the frame). The kind of part decides
only the group the names are matched in (`KIND_GROUP`). A row no rule places is a fault of 01 (`taken_apart_faults`, its
sheet and row) and stops 02. The hydraulic robots' head actuators, their valves, boards and sensors are head joints
("head is again a joint which moves the head"), in the builders' places (`PLACES`).

**Step 2, the booking (02).** Every element of interest of every robot is booked to its kind and its part
(`Robot.declare`), and every kilogram of material too (`Robot.material`); 02 checks in every draw that the parts of each
kind add up to the kind's elements and its mass (`check_taken`, to a billionth: the same kilograms added in another
order) and stops otherwise. It writes `taken_apart` ('<kind>: <part>: <element>') and `taken_apart_mass` ('<kind>:
<part>') into `data/parts_taken_apart/<n>_<name>/`. A robot type's part groups (`part_groups.npy`) are the four groups,
each the mass of its parts, in place of the shared lists' seven (Joint drives … Wheels and wheel drives); they add up to
the robot's mass. Its pages: each element in one robot by the four groups (`<type>_groups_<k>.png`, each followed by its
numbers) and the list part by part (`<type>_parts_<k>.png`: each element in each part that holds it, its group, the share
of the draws that hold it, its median, mean and 95 % over those draws).

**Step 3, the comparison (03).** It reads `taken_apart` and checks, in every draw, that each type's parts add up to its
elements. The mass by the four groups (`comparison_part_groups_1.png`, in the groups' colours), each element by the four
groups (`comparison_groups_<k>.png`, with their numbers) and, after all pages, each element part by part, one robot of
each type (`comparison_parts_<k>.png`).

**Step 4, the robots in use (04).** One robot's kg of each element in each part comes from `taken_apart`; a part goes with
the unit of its kind and so with its lifetime (`unit_of`): a joint's parts, its driver board and encoders too, with the
joint sets; the battery's, its management board too, with the packs; every other with the robots. The elements built, in
use and retired are counted in the 14 parts; a group is the sum of its parts, draw by draw. The distribution pages split
each element by the four groups; after each year's page the list part by part (`parts_<year>_<k>.png`). The summary holds
each element by group ('Copper, Electronics') and by part ('Copper, Electronics: Small PCB').

**The rows of every list** come from one function, 02's `part_rows`; 03 and 04 use it.

## 05: the AI data centres and the humanoid robots together (since 2026-11-08)

Matthias, 2026-11-08: "write 05 combination of results of 04 and 07 with the distributions", "Yes, build it"
(EVIDENCE.md E52).

1. **The copy of 07's draws.** `tools/copy_data_center_draws.py` reads RAWCLICDataCenters' 07 draws
   (stock_flow_draws.csv) and writes their element columns of 2024 to 2040 (2025 to 2040 until 2026-11-24), in, stock
   and out, scenario by scenario and draw by draw, into `data/raw/data_center_stock_and_flow/`, with its source and
   date; it stops where a scenario, draw or year is missing or comes twice. Nothing else in this project reads 07's
   folder (GitHub/CLAUDE.md §6).
2. **The check.** 05 stops, writing nothing, where the copy and 04's draws do not belong together: another number of
   draws, other years (the copy 2024 to 2040, 04 2025 to 2040), not 07's three flows, not 04's 14 parts.
3. **The sum.** For each scenario A, B, C, flow and year y, in every draw: the data centres' kilograms of each element
   of the year before (07's draw i of year y - 1) + the humanoid robots' of year y (04's draw i, its parts of how a
   robot is taken apart added up). An element only one model holds is its alone. The two models are independent, so
   draw i + draw i is a draw of the sum.
   **The two series aligned by one year (since 2026-11-24; Matthias, "Align the two series by one year in stage 05";
   EVIDENCE.md E53).** The data-centre model takes the ai-2040 article's compute as the stock at 1 January of each year,
   so its stock at the end of a year is the article's value of the next year; 04 puts each of the article's values at
   the end of its year. Adding the data centres' year y - 1 to the robots' year y, both hold the article's value of
   year y at the end of year y. The data centres' line on 05's pages and in its summary is the one added; each page's
   foot says so.
4. **What it writes.** The sums, draw by draw, and a summary of the data centres, the robots and both together over
   the draws above 0 (since 2026-11-24 an amount below 1 mg counts as none there and on the pages, the stored sums raw:
   Matthias, "Below 1 mg counts as none", for the rounding residues of the data centres' outflow of 2024; EVIDENCE.md
   E53, row 4); for each scenario the page of each element (stock, inflow, outflow; three lines each; world
   reserves and production dashed, as 04) and the distributions of the year ends 2025, 2030, 2035 and 2040 as
   RAWCLICDataCenters' 05 draws them, each bar split into the data centres and the humanoid robots.
5. **Left out:** 07's "collected" (04 has none yet).

## The large capacitors and the boards' layers (since 2026-11-08)

Matthias, 2026-11-08: "PCBs have different size and layors etc. There are also quite large capacitors close to each
joint motor, as this is required to move the fast and in time. So have them correct!!", "Yes, enter 1 to 8" (EVIDENCE.md
E51, its source table).

1. **A joint's large capacitors.** Every joint's driver board carries 0 / 2 / 4 large capacitors, a whole number drawn
   once a draw and the same on every joint of the robot (one design of driver a robot), each 0.68 / 1.5 / 2.6 g. They
   sit inside the joint module: a module whose mass its maker states keeps that mass, its structure takes them in; a
   joint built from the G1's weighed parts gains them, and the robot's frame, its remainder, gives them up.
2. **A capacitor board's capacitors.** The boards that carry large capacitors (`is_capacitor_board`: the G1's four
   capacitor buffer boards, the RP1's capacitor and motor-capacitor boards, two each) hold 2 / 5 / 8 of them, or their
   maker's number where its parts list counts them (the RP1's motor-capacitor board 5), each 2.6 / 5.3 / 8.0 g; the
   boards themselves 10 / 20 / 30 cm², at the board mass per cm² as every board not weighed.
3. **What a large capacitor is made of.** It is a liquid electrolytic or a hybrid polymer capacitor, one or the other in
   each draw, each as often (never blended). Its shares are drawn (aluminium of foil, can and terminals, iron, copper and
   tin of the leads; the liquid's seal kaolinite, the hybrid's chromium and glass fibre); the organic rest (paper,
   electrolyte, rubber, sleeve) is their remainder, its carbon, hydrogen and oxygen by formula. Their aluminium, copper
   and tin are elements of interest; the aluminium bound in the kaolinite and the glass is not. They are booked in the
   electronics as their component, the capacitors, in the part **Small PCB** of how a robot is taken apart (the board
   they sit on), in the kind of part their board sits in.
4. **The layers.** Each board has its layers by where it sits (`board_layers`): a joint's driver board 4 / 4 / 6, the
   computer and power boards 6, the head's and the battery's boards 4, every other, small board 2.
5. **The copper against the layers.** A board's copper stays its measured share of the board's mass (Bizzo). 02 checks,
   in every draw, whether its copper per cm² is above the most all the layers of its group could hold (two outer layers
   of 1 oz, 36.7 mg/cm² each finished, every inner layer 26.9 mg/cm²), and reports the share of the draws above for each
   kind of part (02's report, each type's `summary.csv`). It cuts nothing.

**Every material's elements against its kilograms (since 2026-11-08, "Yes, fix it").** 02 counts each material's
kilograms whose elements are drawn where its mass is booked (a recipe, a grade, the magnets', the cells'; a board less
what sits on it; a sensor's elements; the capacitors; the titanate), and the elements booked under it where each element
is booked; in every draw they must agree within 0.1 % (`check_recipes`), or 02 stops and names the material. Until then
the two were one count, compared with itself.

## The electronics by their components (since 2026-11-05)

Matthias, 2026-11-05, after titanium and gallium looked as if they sat on the circuit boards (VERIFICATION.md V175): "senors
are par of the elctronics!!", "3 yes", the cables, connectors and antennas "Yes, include them", "yes do it" (EVIDENCE.md E32).

1. **One material, five components.** The material Boards and components (the electronics; its name as E19 and
   RAWCLICDataCenters give it) holds: the **circuit boards** (the joints' driver boards and every other board: the board's
   copper by its mass, the car board metals by its area, tantalum by its mass, the laminate the rest); the **cameras** (a
   sensor whose car sensor elements hold an image sensor, `IMAGE_SENSORS`; a depth camera's infrared chips and laser
   diode with it); the **other sensors** (joint encoders, motion sensors, LiDARs and time-of-flight sensors,
   microphones, ultrasonic sensors, the hydraulic actuators' position and pressure sensors; satellite receivers and
   modems, named here until 2026-11-06, are held by no robot); the **cables** (their conductors and insulation, from the cable
   length); the **connectors** (XT30, XT60, from the sheet Shares).
2. **The cables and connectors moved in.** Until then copper, plastics and brass; now booked in the electronics, each
   with the elements of what it is made of: a cable's copper whole (recycled as copper, as before), its insulation the
   plastics' recipe, a connector's brass its recipe, its copper fixed in the alloy (E25, as before). So the materials
   Copper, Brass and Plastics no longer hold the kind of part "Cables", which holds the electronics only.
3. **Where an element comes from.** An element of interest of the electronics is recovered from its component: the
   table `by_material` writes '<element>: Boards and components: <component>', 02's and 03's element pages split by it
   (circuit boards in the electronics' olive, cameras purple, other sensors dark yellow, cables pale yellow, connectors
   dark grey: Paul Tol's muted scheme and its published companions). Titanium so reads "cameras" and "other sensors",
   never "circuit boards"; gallium "cameras" (laser diodes) and "other sensors" (LiDARs) beside the magnets.
4. **Unchanged:** the materials pages and tables (the electronics one material), the sensors' housings (aluminium and
   plastics, 2026-10-29 point 3c), the kinds of part and body regions, the copper three ways, every sum: the draws are the
   same, only split.

## The cameras of the robots whose parts named none (since 2026-11-05)

Matthias, 2026-11-05: "Yes, build 1 to 5", "Yes, those first", "Yes, A to H" (EVIDENCE.md E31). 144 robots of the six
parts files listed no camera and no microphone, so their electronics held the cameras' elements (titanium, gallium,
indium) in about half the draws only. Their makers' pages and, where those say nothing, third parties were searched
twice; each source a count rests on was read first-hand (VERIFICATION.md V181).

1. **Stated (23 robots):** their cameras and microphones as their sources state, each robot its own rows, added to its
   block's sensors by the builders' shared `robot_rows()` (`CAMERAS_STATED` in `tools/parts_taken_apart.py`): a camera
   one colour image sensor, a stereo camera two, a depth camera as Intel's D435 (one colour and two infrared image
   sensors, a laser diode array); a microphone array of the number stated, or four as the G1's. A camera outside the
   head where its source places it (the arms; the torso, as the motion sensors). No LiDAR the same sources name: the
   research was of cameras and microphones. The Phantom MK1 among them (eight cameras; no battery, the BBC's reporter).
2. **Estimated (114 robots, 122 with their versions):** the robots whose sources name cameras without a count, or none.
   Each a row "Cameras (number not stated)" without a number, colour image sensors, and its own constant
   "Number: Cameras (number not stated)", 1 / 3 / 12 (E: the 172 robots and versions that list cameras hold 1 to 20
   image sensors, most often 3, median 4). 02 draws the number in every draw as a whole number (`whole_numbers`): each
   whole number k takes the share of the triangle widened by half a unit on each side (0.5, 3, 12.5) between k - 0.5 and
   k + 0.5, the way RAWCLICDataCenters draws its counts; the mean stays 16/3. Its elements are that number times one
   camera's. A microphone array of four where a source names a microphone or speech (31 robots). 02's notes pages say
   it in their sentence on the electronics (`ESTIMATED_CAMERAS_WORDS`; E35 item 6).
3. **None (7 robots):** where the maker sells the camera only as an option (the RB-Y1, the Torobo, the N1, the Roboto
   Origin, the Roban2, the RP1) or the robot has no head (the Adam Lite).
4. **01's checks:** a sensor's row without a number only with its constant, never both, and the constant's minimum,
   mode and maximum whole numbers from 1 up (never 0: a robot with cameras holds one at least).

## The numbers of the panels on pages of their own (since 2026-11-05)

Matthias, 2026-11-05: "Do we really need all this text in the figure. It might be better to have it separate. I can read
such figure", "Yes" (EVIDENCE.md E34). On 02's element and material pages, on 02's figures of where the critical
elements sit and on 03's pages, a panel shows its bars and its lines (median solid, mean dotted, 2.5th and 97.5th
percentile dashed), its title and its axes, and nothing written over it. Each such page is followed by the page of its
numbers (`numbers_page`; `<name>_numbers_<k>.png`, its title the page's with ": its numbers"): one row per panel, in what
share of the draws it is held ("all draws" where in all), its median, mean and 95 % (over the draws that hold it), and
the draws beyond its axis. The numbers are kept by `centre_lines` as it draws the lines (`panel_rows` reads them), so the
table is the panel's own. The overview pages of where the elements sit keep their labels at the right of each row.

## The light alloys' metals on the element pages (since 2026-11-05)

Matthias, 2026-11-05: "Ok three separate collections and then just one total, but there I do not need an additional
figure, as the alloys is so dominate. Work out a pragmatic solution", "Yes" (EVIDENCE.md E33). Aluminium, magnesium and
titanium come from their alloys (E24), the battery cells' foils and tabs (aluminium) and the electronics. The draws keep
the three collections and their total. On 02's and 03's element pages the panel of each draws the alloy's metal alone,
its median, mean and 95 % over the draws that hold the alloy, titled as the metal the alloys hold ("Aluminium (Al) held
in the aluminium alloys", "Aluminium (Al) in the alloys"; no legend entry, one colour), with the numbers every panel has
and no other text ("A figure is a figure and not text"); the battery cells' and the electronics' amounts are in the draws
and on 02's means pages, named once on the notes pages. A type
holding the alloy in fewer than 2.5 % of its draws, or not at all, has no panel; its place names the alloy and what is
beside it (type 4's titanium: its sensors' 2 mg). Every other element is drawn by all its materials, as before; the
means pages list every source.

## Copper and nickel by what they are; every page checked by a test (since 2026-11-06)

Matthias, 2026-11-05: "Compariosn. We had this befor copper in copper does not make any sense", "Yes, relabel";
2026-11-06: "Relabel and page check" (EVIDENCE.md E37). A metal recovered whole as its own element (`WHOLE`: copper,
nickel) is named on the element pages of 02 and 03 and on 02's means pages by what it is (`ELEMENT_PAGE_NAMES`,
`element_page_name`): "Copper metal: windings, busbars, heat pipes" (the material Copper: the windings of the joints
and wheel drives, 84 to 93 % of it, the battery's busbars and wires, 6 to 11 %, the heat pipes, vapour chambers and
copper strips) and
"Nickel metal: the battery's nickel strips". The materials pages and 03's page of the mass by material keep the
material's name; the colours and the draws are as they were.

Every page 02 draws for the six robot types and every page 03 draws is checked by a test as it is saved
(`tests/test_comparison.py`, `TestEveryPageOfTheSixTypes`, `page_problems`): 02 runs with 1,000 draws a type from the
project's own inputs into a temporary folder, then 03 on those draws; nothing is written into `data/` or `figures/`. The
test fails on a legend beyond its page, a colour drawn that the page's legend does not name, a panel or a text beyond the
page, and a panel whose median lies in the first 5 % of its bars (`LOG_BELOW`). In V188's run: 263 pages of 02 and 86 of
03, none failing; each of the five failures made on purpose was caught.

## The sensors by kind on the pages of where the critical elements sit (since 2026-11-06)

Matthias, 2026-11-06: "What I miss at the moment are the sensors. Temperature LIDAR, Cameras etc.", "Theses sensors are
the location for cirticial raw materials such as indium galium etc.", "combine all the cameras and time of flight and
lidar are the same", "Have LIDAR etc. first and then just in brackets boards and components" (EVIDENCE.md E38). On each
robot type's pages of where its critical elements sit, and in `places.npy` and `places_estimated.npy`, the sensors stand
by their kind in place of "cameras" and "other sensors": LiDARs (the time-of-flight sensors with them), cameras (colour,
stereo and depth), joint encoders, the hydraulic actuators' sensors, microphones, ultrasonic sensors and motion sensors.
A sensor's kind comes from the car sensor elements it is made of (`sensor_kind`), never from its name; a combination of
elements that is no kind stops 02 before it draws (`check_parts`). Each kind has its own colour (`SENSOR_KINDS`). The
places still add up to the elements in every draw, and the kinds of camera and the other kinds to the element pages'
cameras and other sensors. A component of the electronics is written its component first, the electronics in brackets,
"LiDARs (boards and components)" (`shown_name`), on every page; the draws' columns keep "Boards and components: …". The
overview pages hold two elements a page while their rows fit (`OVERVIEW_ROWS`), else one (`overview_pages`), and set
their columns of numbers apart by the widest number of each column (`text_width`).

## The magnets' and the sensors' part of an element apart (since 2026-11-06)

Matthias, 2026-11-06: "Gallium apart", "Yes do it like this. Nd etc. are then similar as Ga in elements in Magnets" (EVIDENCE.md E38 point 5). An element that the NdFeB magnets and the sensors hold, each in at least 2.5 % of the draws, and nothing else (`magnets_split`) is drawn in two panels: "… in the magnets", the magnets alone, and "… in the sensors", the cameras and the other sensors, so that the magnets' grams are never stacked on the sensors' milligrams. On 02's element pages by material; on the pages of where the critical elements sit, where its magnets sit (the kinds of part) and its sensors by kind (`element_pages`, `place_view`); on 03 two pages, the magnets' in one colour without a legend. In his data: neodymium, dysprosium (the sensors' from the encoders' magnets), boron and gallium (the sensors' from the LiDARs' and cameras' laser diodes and photodetectors). The draws are as they were; the two panels add up to the element in every draw.

## The head joints, and the sensors by where they sit (since 2026-11-06)

Matthias, 2026-11-06: "Nd is in the head joint and not just in the head"; to the table of the open items, "Yes do it"
(EVIDENCE.md E38 points 6 and 7). **The head joints** are a kind of part of their own, "Head joints", mark 6 on the
robot (01's `KINDS`, `SPOTS`, `MARKS`): every joint named head or neck (`JOINT_KIND`), drawn as every joint is, in the
part group Joint drives and the body region Head. The kind Head keeps the head's sensors, speakers, boards and housings.
**The sensors by where they sit:** on the pages of where the critical elements sit, and in `places.npy` and
`places_estimated.npy`, each sensor kind with the body region of its row: "Cameras, head", "Cameras, arms", "LiDARs,
wheeled base" (`sensor_place`, `REGION_WORDS`: head, torso, arms, legs, wheeled base). The joint encoders and the
hydraulic actuators' sensors sit in every joint and have no region (`IN_EVERY_JOINT`). A sensor outside the joints
whose row names no region stops 02 (`check_parts`). The element pages by material and 03 show the kinds without their
regions (`merge_regions`). The builders of types 2 and of 3 and 4 put the wrist and hand cameras of seven robots in the
arms (they had stood in the head) and the SwitchBot Onero H1's four depth cameras one in the head, two in the arms and
one in the abdomen; the parts files change when the builders are run.

## The sensors the makers state, the joints' temperature sensors and capacitors (since 2026-11-06)

Matthias, 2026-11-06: "What I miss at the moment are the sensors. Temperature LIDAR, Cameras etc.", "There are also
capacitors at the joins, so that high energy needs can be fast achieved"; to the tables of EVIDENCE.md E38 points 2 and
4, "Yes, all three". **The temperature sensors:** every robot with electric joints has them in its joints, like its
encoders (their car sensor elements, an NTC thermistor each, their mass inside the driver board): two a joint motor
where the maker's SDK gives two readings (Unitree's G1 family, H2 and R1), one where it gives one (Unitree's H1,
Booster's); every other robot one a motor most often, half to twice as many, a whole number drawn from the robot's
constant "Number: Temperature sensor" (E). **The other sensors** as their makers state them (`SENSORS_STATED` of
`tools/parts_taken_apart.py`): six-axis force sensors at the wrists (and the Walker S1's ankles) and the AgiBot G2's
joint torque sensors, of the car's strain-gauge force sensor; the tactile arrays of the hands and the tactile sensors
of head and torso, of the car's thin-film and capacitive sensors; touch screens (a capacitive touch layer with its
indium tin oxide, and its controller); 4G/5G modems; a satellite receiver. A number stated is entered; an option of
the robot, or a reading that can mean either, is written "0 or 10" in the parts file and drawn one or the other, each
as often (`sensor_count`; 01 checks the numbers: whole, from 0 up, one from 1 up); a sensor stated without its number
has its number drawn from the robot's constant. Each is a sensor kind of its own on the pages of where the critical
elements sit (`sensor_kind`: temperature sensors, force and torque sensors, tactile sensors, touch screens, 4G/5G
modems, satellite receivers), with its region; the temperature sensors sit in every joint. **The capacitors:** every
joint's driver board holds ceramic chip capacitors (MLCC): their number in a board of the G1's small joint (weighed
12.8 g) 8 / 16 / 24, a whole number in every draw (E: Ben Katz's Cheetah driver 8, mjbots' moteus 16, TI's humanoid
joint drive 17), each holding the barium titanate of the case sizes 0805 / 1206 / 1210 (KEMET/YAGEO's material
declaration); every driver board, of any joint and robot, the same share of its mass in that draw
(`titanate_share`). Their barium, titanium and oxygen by the formula BaTiO3 (`TITANATE`), booked in the circuit
boards, are taken out of the board's glass and epoxy, its mass unchanged; their nickel, copper and tin are not added
again, the car's populated boards' metals per cm2 holding them. Barium is no element of interest (E19): it is in the
draws, not on the pages.

## The outliers, not drawn (since 2026-11-05)

Matthias, 2026-11-04, of the NeodraDynamics Neo1 (208; about 4 m, 1,200 kg, hydraulic, a prototype, of types 5 and 3):
"We might need to qualify Neo the huge robot as an outlyer, as it was just built as a few of them and never will be
build in large numbers", "So kick it out of the statistics and just hae it mentioned or in as the outlier", "Ok it is neo.
It should be out. Mark it as outlier."; 2026-11-05, "Yes, 3 to 5" (EVIDENCE.md E30).

1. **The setting:** `composition.outliers` in `src/params_schema.py`, pairs of a register number and the reason in his
   words: `((208, 'built as a few, never in large numbers'),)`. The Neo1 only.
2. **Kept:** in the register and in type 3's parts file, its rows unchanged; in the sheets Type 3 and Type 5 its "In the
   run" is "not drawn: an outlier" (the register builder; 01 checks it, and that each number of the setting is a robot
   of the register).
3. **Not drawn and not counted:** 02 draws its types without its rows (01's `without_robots`): type 3 over 163 robots
   (172 with their versions), type 5 over 10 (14). It is not among a type's robots with a mass, not yet taken apart or
   without a mass; 01 counts the same on its overview cards, its robots tables' titles and its pages of where the kinds
   of part sit.
4. **Named:** on 02's notes pages of types 3 and 5 and on 03's notes page (with its robot types), not a page of its
   own: "Not drawn, an outlier: 208 NeodraDynamics Neo1, 1,200 kg, built as a few, never in large numbers."; on 01's
   cards of types 3 and 5, "The Neo1, an outlier, is not drawn and not counted."
5. **Marked:** 01's robots tables of types 3 and 5 keep its row, its name marked '*', and the key of its page says "* an
   outlier, not drawn: built as a few, never in large numbers." The mass axis runs to the largest robot drawn, the
   outlier's row its mass written without bar or dot (since 2026-11-05, "Yes, all ten", E35 item 4; until then 1,600 kg
   for its row).
6. **Checked by 03:** draws on disk older than the setting could hold an outlier, which 03's notes would then name "not
   drawn"; 03 reads 02's register.txt of every type and stops, nothing drawn, where one is among them (E35 item 5).

## The hydraulic robots part by part (since 2026-11-04)

Matthias, 2026-11-04: "Yes, prepare it", "all as recommended", "Yes, agree E27.7", "Yes, build it" (EVIDENCE.md E27).
The hydraulic Atlas (old), Nadia and Neo1 are taken apart, the last robots with a mass of types 3, 5 and 6: since then
those types are drawn part by part over their robots, as types 1, 2 and 4, no longer from the workbook.

1. **Where they stand:** the Atlas (old) in type 5's file and Nadia in type 6's, each in two versions, each as often
   (no source names the version): Nadia's actuators all Moog's ISA v2 or all v5; the Atlas (old)'s all v2, or the v5 at
   its knees only and the v2 elsewhere (Matthias, "Yes, knees only": with the v5 at all 28 its frame fell below zero in
   2.1 % of its draws; HyQReal has its v5 at its knees); Neo1, of types 5 and 3, in type 3's file, drawn in
   both types as the DR02 until 2026-11-05, since then an outlier, not drawn ("The outliers, not drawn", above).
2. **A hydraulic actuator as Moog's ISA** (Atlas (old), Nadia): in the row of its place (hips, knees, ankles, waist,
   arms, head), its mass as weighed (920 g or 1,600 g dry, ± 5 %), its servo valve (95 g, ± 5 %; the materials of the
   Type 30 valve it descends from, their shares E), its board (as the small joint's driver board), its position sensor
   and two pressure sensors (their elements only), and its body, rod and seals the remainder: the actuators less their
   valves, boards and sensors, in every draw, as a weighed battery pack's housing is (steel 6 / 12 / 18 %, plastics 0.5 /
   1 / 1.5 %, titanium alloy the rest). 01 checks that the actuators at their lightest hold their heaviest valves and
   boards, so that the body never falls below zero; 02 counts it among the remainders (E21).
3. **Neo1's digital hydraulic actuator:** 1.0 / 1.1 / 1.65 kg, its small motor 20 % of it (its copper, electrical steel
   and magnets as the G1's weighed motor), its steel 15 / 30 / 45 %, its seals, its titanium-alloy housing the rest; no
   board. Its two forearm joints electric (1.3 / 2.6 / 3.9 kg each, E).
4. **The power unit, manifold, oil and hoses:** a kind of their own, "Hydraulic power unit, oil and hoses" (its colour
   of the same discrete rainbow; in the part group Joint drives, in the torso). The Atlas (old)'s power unit 2.5 / 5 /
   12 kg, split as MiniHyQ's weighed pack (pump and gearbox steel 20 %, its motor 11 %), the rest titanium or aluminium,
   each as often; its manifold 1.05 / 2.1 / 3.15 kg. The oil its volume (each robot's, E) times its density (0.86 / 0.87
   / 0.88 kg per litre, two makers' datasheets of MIL-PRF-5606 oils), the material Other. Hoses on Nadia and Neo1 only
   (the Atlas (old)'s lines are printed into its frame).
5. **Tethered:** Nadia and Neo1 carry no battery and no power unit; Nadia no computer either, and no plastics shell (its
   carbon-fibre exoskeleton its frame and shell). The Atlas (old) has no electric joint: 01 lets a robot with hydraulic
   actuators have no row in the sheet Joints, and gives it no encoders or connectors.
6. **Grades:** a part of magnets outside the joints names its grade class, now also in the shares of a part (the power
   unit's motor SH, Neo1's small motors H or SH, each as often; E); the grade of a material written 'A or B' goes to the
   alternative it is a grade of only (a manifold of titanium alloy, Ti-6Al-4V, or of aluminium alloys, the type's).

## Robot types 5 and 6 part by part, in 02 (since 2026-11-01)

Matthias, 2026-11-01: "do now all the rest for type 5 and 6 research all data use the internet as much as possible and
read also .pdf", "Yes, agree both" (EVIDENCE.md E15 and E16), "Find all the data for 5 and 6 and then fill in the data
in the respective sheets. So I can then have all dat for the run of 01 and 02" (E16.6). Types 5 (Heavy-Duty /
High-Performance / Hazardous-Environment) and 6 (Defense / Public Safety) are drawn by the same code as types 3 and 4,
over their robots of every parts file.

1. **Their robots:** type 5's 12 of the register, type 6's 5. Drawn: type 5 over 9 (the MH3 and the T800 Dev and PRO in
   its own file; the Atlas, the CYBORG RO1 SE and PRO, the WO1, the DR02 and Pro, the Kaleido 9 and the Moby in type
   3's; the H1 in type 2's), type 6 over 4 (the Alex and the Fuxi on legs and on wheels in its own file; the T800 in type
   5's; the Phantom MK1 in type 3's). Not drawn: TITAN (no mass stated). Since 2026-11-04 the hydraulic Atlas (old),
   Nadia and Neo1 too ("The hydraulic robots part by part", above), so that both types' draws are their robots'; since
   2026-11-05 the Neo1 not, an outlier ("The outliers, not drawn"): type 5 over 10.
2. **Their templates:** none of their own; their files' robots take types 3 and 4's (01's `TEMPLATE_OF_TYPE`).
3. **Their recipes:** the workbook's aluminium and plastics of each type (type 5's "Composites & polymers", type 6's
   "Reinforced polymers"); type 5 has no magnesium recipe, so the Kaleido 9's magnesium-alloy frame, drawn in type 5,
   takes type 3's AZ91D, its own file's (E; 02's `RECIPE_FAMILY`, a (type, family) pair).
4. **A robot without a battery:** the Phantom MK1 "lacks a battery" (the BBC via UNB): its block has no pack, cells,
   housing or management board (`battery=False`), and 02 draws no battery for it.
5. **The T800:** each joint its Q-series motor's stated mass ± 5 % (EngineAI's developer documents), matched by its model
   files' efforts; its pack stated (7.2 kg). **The Alex:** its arms as Nadia's cycloidal arm actuators (E), the rest on
   the template. **The DR02 and Pro** (type 3's file): every joint from DEEP Robotics' model files.

## Robot types 3 and 4 part by part, in 02 (since 2026-10-30)

Matthias, 2026-10-30: "Yes, together", "Yes, start sources", "Yes, agree E11.6", then "Yes, build it" on the
specification of the entry (EVIDENCE.md E11.7, open points A to C as recommended). Types 3 and 4 are drawn by the same
code as types 1 and 2, with one thing more: a type drawn over robots of several parts files.

1. **Their robots:** every robot of type 3 or 4 taken apart so far, wherever its rows stand: those of types 1 and 2's
   files that are also of type 3 or 4 (type 3: 51, type 4: 17), and batch 1 of types 3 and 4 (E11.6), each in the file
   of its first type among 3 and 4 (type 3: 21 of them, type 4: 16). Type 3 over 72 robots (75 with their versions: the
   AgiBot X2, the Flexiv AICO 2 and the Rainbow RB-Y1 in two each), type 4 over 33 (34: the X2). Their draws
   stay those of the workbook until all their robots with a mass are taken apart (151 still to do).
2. **A type over several files** (E11.7 point 4): 02 reads every type's parts file; 01's `type_parts()` gives a type
   its robots of every file, each with its own rows and its file beside it; a type all of whose robots stand in its own
   file (types 1 and 2) is that file unchanged. The shared numbers (the constants for all robots, the joint's parts, the
   shares, the magnets' heat groups, the driver board's area) are drawn once per file, and each robot is drawn with its
   own file's; the recipes of aluminium and plastics are the drawing type's (types 3 and 4's, the workbook's; type 4's
   magnesium for the AgiBot A3's and A3 Ultra's frames). Types 1 and 2 are drawn exactly as before: their draws are
   identical to those before the entry, file for file (VERIFICATION.md V114).
3. **Their templates:** on legs, the joint modules 22.4 / 44.7 / 67.1 % of the robot's mass, the median of the seven
   robots of types 3 or 4 with every joint, and on wheels 6.95 / 13.9 / 20.85 %; the battery 7.3 / 14.67 / 22.0 Wh per
   kg of robot on legs, 5.4 / 10.84 / 16.3 on wheels (E11.6 point 1), under names of their own (check 18).
4. **Their checks:** each parts file is checked as its own type's (01's checks 18 to 20, 02's `check_parts`, with that
   type's recipes); the register's sheets by check 22.
5. **Batch 2** (2026-11-01: "Yes, agree E12.2", "A stated mass", "Yes, agree E13", "Yes, agree E12.5", "Yes, build it"
   on E12.6): 26 robots, 30 blocks (the CASBOT 02, the CYBORG RO1, the DR02 and the FF Master in two versions); type 3
   then drawn over 91 robots, type 4 over 47. A robot is in the evaluation when a source states its mass, the maker's
   first, else the internet's (news, a database, the catalogue), never one its source calls unknown: the Clone Alpha
   and the PrimeBOT Q1 are listed only (the register's `NO_MASS_STATED`). Where sources disagree on a mass, their
   spread is its min and max, the best-sourced its mode (the Digit, the DexBot, the Centaur-G1).
6. **Joints from a stated joint** (Matthias, 2026-11-01: "Also the joints can be well estimated, based on the other
   joints"; E12.5 point 2): a robot whose maker states one joint's torque, or its largest, has every body joint from
   it. The stated torque is its largest joint's (on legs the knee, the largest in six of the seven robots with every
   joint; on wheels the waist); every other joint's torque its kind's ratio to it in the robots with every joint (the
   seven on legs, the Vega 1 Pro and the RB-Y1 on wheels; computed by `from_stated_joint` from their blocks, the
   median; on legs hip pitch and roll 1.00, hip yaw 0.25, ankle pitch 0.33, ankle roll 0.24, waist 0.36, shoulder
   0.27, elbow 0.17, wrist and head 0.08; on wheels a second waist joint 0.77, shoulder 0.24, elbow 0.13, wrist 0.04,
   head 0.06); each module half E6.8's fit at the least ratio, the fit at the median and 1.5 times the fit at the
   most (E). A kind's ratio is its largest joint's, so its smaller joints come out heavier: the joints overstated, the
   frame understated. Used for the CASBOT 02 (150 N·m), the CYBORG RO1 (400) and WO1 (562 at its waist), the FF
   Futurist (270 at its knee) and the FF Master (120); a second-hand torque not (the Dora's). Since E14 also the AgiBot
   A2 (270 at its knee) and, in type 1's file, the Noetix Bumi (70) and E1 (150 at its knee), whose modules take type
   1's rule (the torque over 87.3 N·m/kg; `from_stated_joint`'s `fit`).
7. **A stated battery's energy by its chemistry** ("Batteries, where the energy is given, can be estimated compositon and
   weight due to chemistry"): its cells' mass and elements by their chemistry's energy per kg (NMC unless stated), its
   pack by the NMC packs' ratio, as before.
8. **The robots on templates** (EVIDENCE.md E13, "Yes, agree E13"): a template, a robot's joints as a share of its mass
   or its battery as an energy per kg of it, spans at least half to 1.5 times its mode (a test checks every parts
   file), so that it is never narrower than a robot's own data; in each type at most half of its robots should rest on
   each template. 01's `template_shares` counts them over a type's robots and versions, and `template_words` says it on
   01's overview card and 02's notes page of each type taken apart, "Most of its robots rest on templates" where the
   rule is broken: after batch 2 the joint template 16 of 31 in type 1, 80 of 102 in type 2, 80 of 96 in type 3, 40 of
   50 in type 4; the battery template 13, 64, 69 and 31. Nothing is weighted or left out; a research pass over the
   robots on the joint template comes before batch 3 (rule 3).
9. **The research pass** (EVIDENCE.md E14, agreed and built on 2026-11-01): 21 robots and versions of the templates
   take their joints from their makers' own model files or pages (and four more their arms: the G2, the RealBots),
   each joint at its file's torque limit, each module
   by its type's rule (E6.8's fit; type 1's own for the Noetix Bumi and E1, the fit for the Booster T2, whose high
   limits type 1's straight line overstated), by the shared `model_joints` and `with_own_joints`
   (`tools/parts_taken_apart.py`); the RealMan robots' arms by RealMan's own WHJ modules (their stated masses, ± 5 %);
   THEMIS's mass and battery from its brochure. After it the joint template 13 of 31 in type 1, 67 of 102 in type 2,
   75 of 96 in type 3, 32 of 50 in type 4; the battery template 12, 63, 68 and 30. Type 1 comes below half; types 2
   to 4 stay above it (rule 4).
10. **Batch 3** (2026-11-02: "E15's entry", "Move on"; EVIDENCE.md E15.7, built E15.8): the other 112 robots of
   E15.3's table, 122 blocks, as E15.2's method (each block's numbers typed in from the record read first-hand,
   `research_2026-11-01/`): 54 robots (56 blocks) in type 3's file, 58 (66 blocks) in type 4's. Versions: the Pudu D7
   2024 and 2026, the Tora DoubleOne P and X, the U1 Pro male and female, and the seven robots whose sources state no
   form each on legs and on wheels, as often (E15.6 question 2). Joints: the templates; from a stated joint for 17
   (point 6); every joint from its maker's model for the GR-3 and the Star1 (point 9's way); the Tau Humanoid the
   Unitree G1's joints and battery from type 1's file, E. Seven robots with no stated mass are listed only (HELIOS,
   Northstar, StarBot Flex, TARS, Tobi, Vesoma 1, Yogi). Type 3 is then drawn over 163 of its 164 robots with a mass
   (the Neo1, hydraulic, then waited for its own research step; since 2026-11-04 it too, and type 3's draws are its
   robots'; since 2026-11-05 an outlier, not drawn: type 3 over 163 again, "The outliers, not drawn"), type 4 over all
   124:
   **type 4's draws are its robots' since batch 3** (E15.7 open point B). The templates after it: the joint template
   137 of 172 in type 3, 103 of 137 in type 4; the battery template 124 and 98 (rule 4 still broken in both).

## Robot type 2 part by part, in 02 (since 2026-10-30)

Matthias, 2026-10-29: "commit and push and then to typ 2", then "Yes, as proposed" (A: every robot of type 2 its own
rows, in batches; C: a parts file and builder per type, 02 drawing each type the same way); 2026-10-30: "Yes, all
three", "Yes, agree E6.8", "Yes, build C" (HANDOVER.md, the specification of C, points 1 to 8, with Q1 to Q4), and, of
the other 92 robots, "All 97 first" and "but also look at the parts where you can find information". Type 2 is drawn
by the same code as type 1 (what follows, and "How a robot of type 1 is drawn"), its type a parameter:

1. **Its robots:** batch 1, the five robots whose makers publish a model file (the Unitree H2, H2 Plus and H1-2, the
   Fourier GR-2 and GR-1, the GR-1 in two versions, one or two depth cameras, each as often), and since 2026-10-30
   ("Yes, agree E7.5", "Yes, build it") batch 2, 24 robots not on wheels (the H2-X in two versions, its second computer
   an Intel Core i7 or an Orin NX), and batch 2b ("Yes, agree E8.3", "Yes, build it"), 24 more (the Walker Tienkung in
   two versions; the Omni kept in type 2), and since 2026-10-30 ("Yes, agree E9.4", "Yes, agree E9.6", "Yes, build
   it" on E9.7) its 43 robots on wheels (the AICO 2, the RB-Y1 and the R1-D in two versions each), each from its own
   rows of `data/researched/2_full_scale_general_purpose_ai_research/parts_taken_apart.xlsx`, written by its builder
   from E6.8, E7.5, E8.3 and E9.6: 96 of its 97 robots. The Xialan S0 has no mass in any source and is not drawn.
2. **What E6.8 changed against type 1:** each joint's mass from its peak torque by type 1's fit of mass on torque,
   refit on the 12 makers' actuators with a stated mass, 0.0689 kg × torque^0.566, half to 1.5 times (the M107's
   stated 1.9 kg at the H1-2's knees); the hands of the H2 Plus, GR-2 and GR-1 as small joints; the cables scaled by
   the robot's height, the Fourier robots' two power conductors and an Ethernet line of eight; the screws scaled by the
   robot's mass; the H2's titanium a share of its mass. The rest as type 1: the inside of every joint the G1's weighed
   small or large joint scaled to its mass, the battery from its voltage and capacity, the boards and sensors by the
   template, the shell a share of the mass, the frame the remainder.
2b. **Type 2's own template (E7.4, "Yes, agree E7.4"), where a maker gives no joint torques:** the joint modules
   20.2 / 40.4 / 60.6 % of the robot's mass (type 2's median over its seven robots with every joint's torque, against
   type 1's 49 %: different by a Mann–Whitney test, p = 0.008), split by joint group and class as those seven robots
   are on average, their hands left out (the template's rows say so in their names); the battery 7.3 / 14.7 / 22.0 Wh
   per kg of robot where a maker gives no energy (type 2's median over twelve robots). A robot of the template may have
   its hands or grippers with their own masses beside its shares (the template counts body joints only), and joints
   its maker states in place of a group of the template: the JingChu's knees, 2 kg each by its maker, its other joints
   the template's shares, nothing rescaled (01's check 18 sees to it: such a robot's shares are the template's less
   exactly the groups it states). The four robots of batch 2 with every joint's torque in their makers' models (the
   Atom Max as DOBOT's Atom, the Kuavo-5, Luna, MagicBot Gen1) take E6.8's fit at each joint, their joints named by
   the model's axes.
2c. **Its robots on wheels (E9.4, E9.6):** two kinds of part of their own, "Wheeled base" (each drive wheel's hub motor,
   each steering motor, the casters, the base's sensors) and "Lift column" (its motor, its screw and guides of steel,
   its profile of aluminium the remainder), in the body regions "Base" and "Torso" and the part groups "Wheels and wheel
   drives" and "Joint drives". The hub, steering and lift motors are joints, their insides the G1's joint scaled to
   their masses (a hub motor has no gears: its steel overstated, its other materials understated), their magnets as
   the hips (the hub motors) and the waist (the steering and lift motors; E9.7 open point A). A hub motor where no source
   weighs it: by the robot's mass per driven wheel, 1.4, 3.75, 4.85 or 8.5 kg (its makers' ratings, E9.5), half to 1.5
   times; a steering motor 0.79 kg and a lift motor 0.89 kg (ROBOTIS's); a caster 0.27 kg (Tente's); a lift column
   whose maker gives no mass 9.95 / 19.9 / 29.85 % of the robot's mass (the AI Worker's lift link), less its motor. The
   Vega 1 Pro, RB-Y1, AI Worker and Reachy 2 by their makers' models; the others by the template on wheels: the joint
   modules 7.8 / 15.6 / 23.4 % of the robot's mass, split as those four are on average (their hands, wheels, steering
   and lift left out), the battery 4.62 / 10.28 / 22.86 Wh per kg of robot where the maker gives no energy, in the base.
3. **Its recipes:** type 2's own aluminium and plastics ("Aluminium, robot type 2, Aluminum alloys", "Plastics, robot
   type 2, Engineering plastics"; Q3); the steels, titanium, copper, magnets and cells by the shared recipes, the cells
   by their own chemistry: NMC cylindrical, and the CASBOT W1's LFP cylindrical (its maker's "磷酸铁锂"; E9.4 C), its
   Wh per kg one LFP cell of the sheet Cells drawn in each draw. Its pack, with no mass from its maker, is its cells
   times the NMC packs' pack-to-cell ratio in the same draw (the NMC cell's Wh/kg over the packs' Wh/kg; "Ratio, as
   recommended", E9.8): the packs' Wh/kg is a figure of NMC packs, against which its heavier cells would leave its
   housing below zero. Since 2026-11-02 its housing is a share of its cells, as every pack no source weighs (E20).
4. **Its draws:** from the workbook until every robot of type 2 with a mass was taken apart (Q2: a
   part of its robots does not represent 97); since its robots on wheels, from its 96 robots part by part, into
   `data/consolidated/2_full_scale_general_purpose_ai_research/`, and each into
   `data/parts_taken_apart/2_full_scale_general_purpose_ai_research/`, with their pages ("Robot type 2, 96 of its 97
   robots"). The register's sheet Type 2 says "drawn: its own parts" of the 96 and "not drawn: no mass stated" of the
   Xialan S0 (Q4).
5. **Its random numbers:** its own, from the seed and its number (type 1's as before: its draws did not change, V84).

## Robot type 1 over its robots, in 02 (since 2026-10-28; each from its own rows since 2026-10-29)

Matthias, 2026-10-28: "Do it for all the robots which are in type 1. Do the code and the figure!!", "Why is it in 04",
"Yes in 02 it is all type 1 in.!", and on the preview "Yes, code it in 02"; 2026-10-29: "I want to complete all work
with type 1 and see the results!" and "Yes, build it" (the entry of type 1's research, HANDOVER.md, points 1 to 10 with
decisions A to D). The drawing of robot type 1 moved from 04 into 02; what follows ("How a robot of type 1 is drawn") describes how a
robot is drawn part by part, with these changes:

1. **Each draw is one of the robots of the register's sheet Type 1** (`data/researched/humanoid_register.xlsx`), all
   equally often. Matthias, 2026-10-29: "I want the all the know type 1 robots are integrated and included in the run"
   and "There has to be an excel sheet where all the robots of the different types are fully listed. For now it has to
   be just all for type 1." The sheet lists every robot of type 1 of the sheet Robots (its leading or its second type),
   with every cell of its row there and what the run does with it ("In the run"; check 22): 31 robots on 2026-10-29,
   all drawn, each with its own parts. A robot in several versions (the Booster K1: 5 Ah, 2 Ah) is one of them in each
   of its draws, each as often (decision B; a discrete state, never blended). The TRON 2 is not assigned (no form with
   legs and arms, E5.17); the PrimeBOT Q1, whose mass no source states, is listed only since 2026-11-01 (its estimate of
   E5.17 point 6 taken out: "A stated mass", EVIDENCE.md E12.4, E12.6), so 30 robots are drawn. Robots lighter than
   15 kg are not of
   type 1 (`composition.type_one_lowest_kg`, Matthias: "Below 15 kg not part of the type 1"; 01 checks the register).
2. **Its mass:** a triangle on its own mass in the parts file (sheet Constants; E5.14 point 1, E5.17).
3. **Its parts:** its own rows of the parts file, part by part (decision C: the drawing with the parts of the G1, X1 or
   N1 scaled to a robot's mass is removed, nothing is scaled from another robot). What its own sources do not give is
   filled by the agreed method, for each robot in its block of the builder: its actuators from their stated masses or
   their torques (E5.12); for a robot whose sources give no joint torques, its joint modules one share of its mass
   (24.5 / 49 / 73.5 %), drawn once and split among its joint groups by the shares batch 1's robots have on average
   (fixed, adding up to 1; E5.17 point 1); its battery's energy its voltage times its capacity, or 6 / 12 / 18 Wh per kg
   of robot times its mass (E5.17 point 2); its pack its stated mass, or its energy over 109.3 / 164 / 232.5 Wh per kg
   of pack (E5.14 point 3; the Asimov 1's and 2's packs, lighter than their cells, have no housing; since 2026-11-02 a
   pack no source weighs is its cells, its management board and its housing, a share of its cells, E20); its shell 5.75 /
   11.5 / 17.25 % of its mass (E5.14 point 6); its boards, cables, connectors, screws and sensors as E5.14 points 4 to
   8; its frame the remainder. The steels and the titanium by their grades (E5.18), the battery's rest by its shares
   (E5.19). Its XT30 (2+2) connectors two per joint, each a mated pair of 1.9 / 2.12 / 2.3 g (Amass's cable
   female and board male, through LCSC), their contacts brass (2026-10-29, "Yes, enter all"; EVIDENCE.md E5.22); the X1's
   parts by its newer parts lists (E5.22: its screws split 677 : 150 into 42CrMo4 and 304, its 90 pins 440C, its brass
   inserts, sensor shield, silicone dampers and an XT60), the N1's network switch a board.
4. **As 02 writes every robot type:** its materials (Not allocated 0, as the frame takes the rest), its elements of
   interest (every robot type the same element columns, 0 where none is drawn), its part groups and body
   regions (its kinds placed whole: the joints in Joint drives, the battery in Battery, the boards in
   Computer, the head in Sensors, the cables in Cables, the frame and shell in Frame; hips, knees, ankles in Legs,
   waist, battery and boards in Torso, arms in Arms, head in Head, cables, frame and shell in Whole body; since
   2026-10-30 a robot on wheels' wheeled base in Wheels and wheel drives and Base, its lift column in Joint drives and
   Torso). Kept so
   (Matthias, 2026-10-29, "Yes, build them", point 5): no repository reads these two tables yet, and a later stage
   will read the materials and the elements, which are exact; rough where a kind holds parts of another group (the
   head's joints counted as Sensors, the battery management board as Battery), as the notes page says.
   **A robot of two types** (10 of type 1's 31, the G1 among them, types 1 and 3) is drawn in full in each of its
   types (point 6): 02 says what one robot of a type is made of; how many robots there are is for a later stage, not
   the register's, so nothing is counted twice.
5. **Its pages:** its notes (`<n>_<name>_notes_<k>.png`, on as many pages as they need, a paragraph split only where it is longer than a page, going on over the next), then
   its elements of interest six a page (since 2026-11-02, EVIDENCE.md E19 point 7; the preview of type 5, "Yes, build
   them"), each the histogram of one robot's total over the draws, each bar split into the kg its draws hold from each
   material it comes from, the smaller lower (RAWCLICDataCenters 05's form; Paul Tol's muted scheme, as published),
   one legend of the page's materials, no text inside the panel (copper since E25 as its inflow, "Copper (Cu),
   inflow": its copper recycled as copper by material, and the copper fixed in alloys as one part in the scheme's pale
   grey, "Copper fixed in alloys"; the scheme has no colour left for brass and the three steels); each element's mean
   by the material it comes from on pages of their own after them (`<n>_<name>_means_<k>.png`, a table: the element,
   then each material with its mean over the draws that hold the element, a material whose copper is fixed in it
   marked "(fixed)"; since 2026-11-02, the means were in the panel before, over its bars); median solid and mean dotted with
   their numbers above the panel, right, over its title's line (since 2026-10-30, "Yes, fix it": a long title ran into
   them; since 2026-11-05 on a page of their own after each page of panels, E34), 95 % dashed, own scale (Matthias: "Do not repeat the comments on all slides have it on a separate one"; "can
   you better adust the hight"). An element held in fewer than 2.5 % of the draws has no panel; one that is 0 in some
   draws (titanium, indium: a robot or a version without it) shows the draws that hold it and says in what share of
   all the draws it is held, as the material pages (Matthias, 2026-10-29: "I told you I want to see the distribution
   not just the 0 value for vanadium and lead"). Then its materials nine a page, each material of the one list, then
   its grades, alloys or magnet classes (the magnesium by its alloys, the magnets by their grade classes, the cells by
   their chemistry); the three steels and the aluminium alloys as their material only (since 2026-11-02, "the material is much too detailed", "Yes, build it": the steels and the aluminium alloys as their material only, their grades on the pages of where each sits and in the alloys table); then its alloys and grades in a table (`<n>_<name>_alloys_<k>.png`, above, "The alloys and
   grades").

## How a robot of type 1 is drawn, and its two figures (built as the stage 04 on 2026-10-28; in 02 since 2026-10-29)

`04_parts_taken_apart.py` drew robot type 1 taken apart (Matthias, 2026-10-28: "Yes, build steps 5 and 6: stage 04
and its two approved figures, tests first, tried in a sandbox with few draws"; his answers A to E in HANDOVER.md,
2026-10-28). Before drawing it makes every check 02 makes, 01's checks 18 to 20 of the data file, and its own: every
joint, part, board and sensor goes to one of the ten kinds of part of the figures, and every part is of one material,
of shares, or computed in a way the stage knows. A fault stops it before anything is written.

**Each draw** (N = `composition.draws`, 200,000 for the real run; every triangle on the data file's min, mode and max;
the counts of joints, boards and screws fixed). Points 1 to 3 as built in 04 (one of the G1, X1 or N1, its varied mass
and the factor over its own) were replaced on 2026-10-29 by the section above; the rest holds for every robot:

4. The joints, kind by kind (sheet Joints). Each component of the G1's joint (sheet JointParts) is drawn once in each
   draw for each joint size and shared by all the joints of that size, as they are one design: the small one's grams
   times its spread, the large one's the small one's grams times its factor. All small joints take the spread, the
   weighed one too (an approximation that widens the band slightly). The X1's and N1's joints follow the G1's of their
   size, times their module mass, drawn for each joint kind, over the G1 joint's mass at its modes (525 g small,
   1,011.717 g large). This divides by a fixed number, not by the draw's own sum, so nothing is normalised. The
   joint's structure (housing, two end caps, output flange, two small bearings) is the explicit remainder, so that the
   joint weighs its drawn module mass; the structure is split among its components in the G1's weighed proportions at
   their modes (Matthias, 2026-10-28, "Yes, build it"; VERIFICATION.md V57, V58). Without it, the X1's joints came
   out at 0.92 to 1.11 times AgiBot's stated masses and its frame fell below zero in 0.8 % of its draws.
5. A component or part of shares (sheet Shares): each share a triangle, the remainder 1 minus the others (02's
   `shares_drawn`), drawn once in each draw.
6. The battery: its energy (above, point 3); its cells the energy over the NMC cells' energy per kg
   (`composition.nmc_wh_per_kg_*`); its housing the pack's stated mass less its cells and its management board, a
   remainder; where no source weighs the pack, its housing a share of its cells, 0.207 / 0.414 / 0.859 (the median of
   the packs weighed with their energy, the G1's 0.414, the PM01's 0.505 and the T800's 0.414; half of it; the Reachy
   2's 0.859, its 2021 base's pack, E), so that it never falls below zero, and the pack its cells, its housing and its
   board (Matthias, 2026-11-02, "A, as recommended", EVIDENCE.md E20: before, its energy over 109.3 / 164 / 232.5 Wh
   per kg put the housing below zero in some draws of 208 robots, VERIFICATION.md V145). The
   cables: their length times two power and two signal conductors' cross-sections times copper's density, and their
   insulation as a share of that copper. The frame: the robot's mass less every other part, a remainder.
7. A remainder below zero (a frame, a battery housing, a joint's structure) is reported (share of its robot's draws),
   never cut; what falls below zero with it in the robot type's draws is reported, not a fault (E21, above).

**The elements:**
- Aluminium and plastics by the recipes type 1's workbook rows follow ('Aluminium, robot type 1, Aluminum alloys';
  'Plastics, robot type 1, Engineering polymers'), the battery cells by 'NMC cylindrical' with its energy per kg drawn
  (02's `RecipeDraws`, each recipe drawn once in each draw); copper is copper.
- The magnets by heat (Matthias, 2026-10-28: "Heat has to matter and so the distribution will be different depending
  on the joint", "Accept as proposed"; EVIDENCE.md E2.11): every joint in a heat group (sheet Joints), each group a
  distribution over grade classes (sheet MagnetGrades: knees SH 0.3 / UH 0.5 / EH 0.2, hips SH 0.5 / UH 0.4 / EH 0.1,
  waist and ankles SH 0.6 / UH 0.4, shoulders H 0.5 / SH 0.5, elbows and wrists H 0.7 / SH 0.3; estimates on the
  order of heat the sources give, every joint judged as passively cooled). In each draw one draw of heat, from 0 to
  1, decides how hot the robot is built for, and every group takes the class at that point of its cumulative
  probabilities (classes in the order of the heat they stand): the classes are tied within a draw, so that the hot
  cases do not average out. The class is a discrete state, never blended. Its element fractions from
  RAWCLICVehicleTractionMotor's own `magnet_element_draws`, run in that project's own environment where it lies
  (answer C). It does not normalise: Nd, Pr, Dy, Tb and the trace elements are drawn uniform between the class's
  bounds, iron is their remainder. Its seed is its own.
- Boards: copper their mass times the copper share of a board (Bizzo et al. 2014, sheet Constants); gold, silver,
  palladium, tin, nickel, and since 2026-10-29 aluminium, zinc, iron and lead ("Yes, build them", point 3a; 01's
  `BOARD_METALS`: every metal of the car file but its copper, which did not fit the weighed board, EVIDENCE.md E2.8b),
  their area times the car board category's mg per cm2 (RAWCLICVehicleElectronics `04_`); tantalum their mass times
  the data centres' share (RAWCLICDataCenters `04_`). A board's mass is its area times the board mass per cm2, except
  the joints' driver boards, whose mass is their JointParts component. The rest of a board beyond these metals
  (laminate and components; point 3b, "Yes, enter them", EVIDENCE.md E5.21): glass fibre 40 / 55 / 70 % of it by the
  recipe E-glass, bromine 4.4 / 8.8 / 13.2 %, epoxy their remainder by the recipe Epoxy (01 checks that their maxima
  leave the epoxy above zero and that both recipes are there); a joint's driver board less its encoders' elements,
  which sit on it. The electronics are so wholly in the elements.
- Sensors: their car sensor elements (RAWCLICVehicleElectronics `07_`) times their units; the encoders, two per joint,
  by their elements only (their mass is inside the joint's components). A sensor with a mass of its own is its elements
  (electronics) and its housing, the rest of its mass: aluminium 25 / 50 / 75 % of it (E, the shared constant "Sensor
  housing, aluminium share"), plastics the remainder, by type 1's recipes (point 3c: the car file holds the elements,
  "not the complete module housing"). A sensor whose mass no source states is its elements at least, its housing in
  the frame's remainder.
- A part of battery cells outside the main pack (the RP1's auxiliary battery) follows the cells' recipe as the main
  pack; a part of magnets outside the joints names its grade class in its column Grade where its source states it (the
  RP1's N52 cover magnets, class N; 01 checks the class and that the traction motors' file holds it), a joint's magnets
  the class their heat group draws (point 4).
- The computer's cooler of every robot whose sources do not weigh it (point 4; EVIDENCE.md E5.20, "Since entered"): a
  fan as the G1's and, by its computer, the G1's aluminium heat sink (an ARM board, or one not named) or the X1's and
  N1's copper heat pipes and fins (an Intel or AMD laptop-class processor); each out of the frame's remainder.
- Steel and titanium by their grades (since 2026-10-29; EVIDENCE.md E5.18): each part of its use's grade (the gears
  20CrMnTi; the bearings GCr15; the flanges, links, shafts and class 12.9 screws 42CrMo4; the X1's 17-4PH and pins
  C45; the RP1's steel 45, P20 and 304; the X1's TC4 links Ti-6Al-4V; the motors' laminations M19 or M27, each as
  often), each a recipe of the element recipes (each element a triangle on its standard's range, its mode the middle,
  the base metal the remainder) or, for M19, M27 and Type 304, the sibling's steels read where they lie
  (RAWCLICVehicleTractionMotor `10_MaterialElementDefinitions.xlsx`, sheets ElectricalSteel and CastFeSteel; the
  middle of each range its mode, 304's chromium, nickel and carbon Outokumpu's typical values, iron the remainder).
  The gear stage 2's steel and the RP1 frame's steel are mixtures of two grades, recipes of recipes. The battery's
  rest (E5.19): nickel strip (with the copper, its own recipe), copper wires and busbars, plastics, the housing the
  remainder, aluminium or plastics each as often (the PM01's aluminium); brass Cu 58 / 62 / 65 %, zinc the
  remainder. The X1's grippers are two small joints (E5.19 point 2).

**What it writes**, into `data/parts_taken_apart/<n>_<name>/` (answer D; not in git; a folder per type since 2026-10-30): `robots.npy` (the robot of the parts file
each draw is, its mass, the robot of the register), `parts.npy` (every joint kind, part, board and sensor of every robot, kg; 0 in the draws of the
other robots), `materials.npy` (every material in every kind of part), `elements.npy` (every element in every kind of
part), `by_material.npy` (every element of interest by the material it comes from, as the element pages split it, and
the copper fixed in each alloy, '<element>: <material> (fixed in alloys)'; since 2026-11-04 for 03, EVIDENCE.md E29),
each float32 with its columns in a `.txt`, row i the same draw in every file; and `summary.csv` (each element
in all and in each kind of part: its mean, median and 95 % interval over the draws that hold it, and "Held in", the
share of the draws that hold it).

**Its figures**, into `figures/parts_taken_apart/<n>_<name>/`, on pages of a screen's shape (Matthias, 2026-10-28: "Have the
overview on several pages. I can not read it. too smal, you should notice this before you sjhow me. Elements is an
edge case. Also quite small"): 16 × 9 inches, no text below 14 points, so that fit to a 1920 × 1080 screen the
smallest text is about 23 pixels tall; `tests/test_parts_taken_apart.py` draws every page and fails below 18. On every
page the centre of a distribution is its median, a solid line, and its mean, a dotted one, each with its number
(Matthias, 2026-10-28: "Showing the mean is wrong. It is not a good measure. Use the median or show boths"; his answer
"Both, median first"); the 2.5th and 97.5th percentile dashed. Every distribution panel's axis ends at the 99.5th
percentile of its draws (`AXIS_END`; the overview's at the largest of its rows'), its bars up to there, their heights
still the share of all the panel's draws; the draws beyond are not drawn, and the panel says how many and the largest
("0.5 % beyond the axis, up to 13 kg": on the page of numbers after the element and material pages since 2026-11-05,
E34; on the axis's label on the overview). Matthias, 2026-11-01: "The distribution figures show the distribution pressed to the left side. You give
away have of the x axis. This can be done much better", then "Yes, build it": up to the largest draw, type 2's 97.5th
percentile sat at a third of the axis (V124). Where the median of a panel's draws would lie in the first 5 % of its
linear axis, from its smallest draw to its end (`LOG_BELOW`, `logarithmic`), its draws spread over orders of
magnitude, its mass axis is logarithmic, its 70 bars evenly spaced on it, the ticks 0.1, 0.3, 1, 3 … in plain numbers
(`mass_ticks`); the notes pages say so (`LOG_WORDS`). Matthias, 2026-11-05: "Titanium in sensors the x axis is not good,
You know this", then "Yes, build it" (E36): the sensors' titanium of types 2 and 3, the cameras' few mg and the
ultrasonic sensors' PZT (40 mg each, most often) in a few wheeled robots; in the run of V186 these four panels of 507.
- **Where the critical elements sit, by place** (E36, "Yes, fix all three", 2026-11-05): the element and overview pages
  of the parts figures split each element by place, `by_place`: each kind of part as before, the electronics by their
  components (circuit boards, cameras, other sensors, cables, connectors) wherever they sit, so that indium is the
  cameras' and the other sensors', not the head's. Each part is booked to its place as it is declared (`Robot.places`,
  `places_estimated`), written as `places.npy` and `places_estimated.npy`; the places add up to the kinds of part.
- **The sensors' titanium** (E36, "Yes, add it"): titanium is held in the titanium alloy (kg) and in the sensors (mg);
  beside the panel "Titanium (Ti) in the alloy" each robot type's element pages draw a panel "Titanium (Ti) in the
  sensors", the cameras and the other sensors (`SENSORS_OF`, `sensors_split`), and 03 a page of its own. The legend of an
  element page names every material it draws, the alloys too, in as many rows as it needs (`legend_columns`).
- **Removed on 2026-11-13** (Matthias: "Yes, all", to the finding that split by the four groups they would repeat 02's
  pages of each element by group, the group medians the same to within 1 %, and split kind by kind their up to 20
  colours could not all be told apart): the element figure and the page of its numbers after each of its pages
  (`robot_type_<n>_elements_<k>.png`, `robot_type_<n>_numbers_<k>.png`). Each element place by place is on the
  overview, by group on 02's `<n>_<name>_groups_<k>.png`. What follows is the figure as it was.
  `robot_type_1_elements_1.png` and `_2.png`, the element figure Matthias approved ("Yes, the element figure is right
  now", V49), for the three robots: one panel per element, three across (page 1 copper, aluminium, silver, gold,
  palladium, tantalum; page 2 neodymium and praseodymium, dysprosium, gallium, indium); in each the histogram of the
  robot's total over the draws (70 bars, the height the share of the draws), each bar split into the kg its draws hold
  in each kind of part, the kind with the smaller mean lower; each panel its own scale and unit; one legend at the top
  in Paul Tol's discrete rainbow (frame and battery swapped).
- `robot_type_1_overview_1.png` to `_5.png`, the overview Matthias approved ("Looks good to me", 2026-10-27), for three
  robots (answer E, "Groups, histograms"), two elements a page in the same order: left the robot (01's body shapes)
  with its joint groups numbered on both sides (a red ring where their magnets are for 150 °C) and its other kinds
  lettered, a short key below; right the two elements one above the other, one row per kind of part holding it,
  labelled with its mark on the robot ("1  Hip joints", "A  Battery pack"), each row a histogram of its kg over the
  draws in which that kind of part holds the element, scaled to the row, at the right three columns: the median and
  the mean of those draws and "held in", in what share of all the draws it holds it (the waist 96 %, the head 76 to
  83 %, the torso boards' aluminium 41 %, the cables' silver, gold, palladium and tantalum 10 %, the head's indium
  33 %; Matthias, 2026-10-29, "Yes, do it"); hatched where more than half the mean rests on parts whose mass is an
  estimate (label E). Since 2026-11-13: the median and the 95 % interval marked, two columns (the median and "held
  in"); each row in the colour of its group (a component or a sensor the electronics', wherever it sits; "Yes, both");
  every row 0.42 inches, one text height between two row labels (they stood 5 to 9 points apart: "much to close",
  "Yes, all"), the panels from the top of the page, two a page where both fit, an element whose rows a page cannot hold
  in as few panels as hold them, its rows split evenly, on the scale of all of them ("part 1 of 2"); the legend (the
  groups drawn, the median, the 95 % interval) below the last panel, as on the data centres' pages.

In both, a kind of part holding an element in fewer than 2.5 % of the draws is not drawn. On the element figure, an
element that is 0 in some draws (indium: in the head of some robots only) shows the draws that hold it and, right of
its title, in what share of all the draws it is held. No footnote under a page: the notes of both figures are once, on
`robot_type_1_notes_<k>.png`, the first pages of the folder (Matthias, 2026-10-29: "parts taken apart show each a long
legend, you know, what I think about this").

**Robot type 1's material pages** (Matthias, 2026-10-29: "There are only figures on the element level I want to see,
how much Copper and especially permanent magnets. The different steels and aluminum alyoys. We had this differently in
datacenters", then "Yes, 1 to 5"), as RAWCLICDataCenters draws its materials:
- `figures/composition/1_<name>_materials_<k>.png`, "each material in one robot, then its grades", nine panels a page
  (since 2026-11-02 the steels and the aluminium alloys whole, their grades below only on the pages of where each sits
  and in the alloys table: "the material is much too detailed", "Yes, build it"; what follows is the layout before)
  (median solid, mean dotted, 95 % dashed, each its own unit), since E19 (2026-11-02) each material of the one list in
  its order, then its grades, alloys or magnet classes under it: copper, brass, nickel (the strips of the battery);
  the aluminium alloys and each (6061, 7075, the die-cast A380 and ADC12, by type 1's aluminium recipe); titanium alloy
  (Ti-6Al-4V); steel and each grade (gear steel 20CrMnTi, alloy steel 42CrMo4, carbon steel C45, bearing steel GCr15,
  tool steel P20); stainless steel (17-4PH, 304, 440C); electrical steel (M19, M27); the NdFeB magnets and each grade
  class each joint's heat draws (H, SH, UH, EH); the battery cells by their chemistry ("Battery cells: NMC
  (cylindrical)"); boards and components; plastics. A material of one grade carries it in its title. A material held in fewer than 2.5 % of the draws has no panel; one that is 0 in some draws (a robot or a
  version without it) shows the draws that hold it and says in what share of the draws it is held (Matthias,
  2026-10-29: "If it is just a bit and a large 0 then show me the distribution").
- `figures/parts_taken_apart/<n>_<name>/sources/<material>.png`, "where its copper sits" (as the data centres' "where the copper
  comes from"): for copper, the NdFeB magnets, each steel (also each stainless and electrical steel, materials of
  their own since E19) and each aluminium alloy, one row per kind
  of part holding it, the largest median on top; each over the draws in which the kind of part holds it (those above
  0: a logarithmic axis has no place for a draw below zero, such as type 1's frame aluminium in 72 of 200,000 draws):
  a violin on a logarithmic axis, the median a filled dot and the mean an open one, the 95 % interval a line, and at
  the right three columns, the median, the mean and "held in", in what share of the draws it holds it, as the
  overview's rows. Until 2026-11-01 the dots, the lines, the numbers and the order were of all the draws, zeros
  included: type 2's wheeled base and lift column showed a median of "0 mg" (V125).
- The draws behind them: `data/parts_taken_apart/<n>_<name>/grades.npy` (with `grades.txt`), the kg of each material by grade,
  alloy or magnet class in every kind of part, in every draw. A grade or alloy is split by the shares its recipe's
  elements are drawn with (02's `RecipeDraws.leaves`: the gear stage 2's steel into its 20CrMnTi and GCr15, type 1's
  aluminium into its alloys), so that the grades of a material add up to it in every draw (tested).

## The font of the pages, and titles in regular weight (since 2026-11-13)

Matthias, 2026-11-13, on the comparison pages: "These titles look ugly. Font terrible why the hell such a bold"; then
"Do research which fonds are designe for best readability", and after examples of his own page in the fonts designed
for readability (Verdana, Atkinson Hyperlegible Next, Luciole, B612, Source Sans 3, Noto Sans; the research and its
sources in VERIFICATION V229): "C and F", then "All Luciole". Every text of every page is set in Luciole, made for
readers with low vision (Galiano et al. 2023, Acta Psychologica 236: 103926, compared it with Arial, Verdana, Frutiger,
Eido and OpenDyslexic in 145 readers: about half of those with low vision preferred it, a slight advantage over some
fonts), its files in `fonts/Luciole/` (CC BY 4.0), registered by 01 when any stage loads it (`font_style`,
`FONT_STYLE`; the settings `output.font`, `output.font_folder`), the powers of ten written as math in it too, a letter
Luciole lacks in matplotlib's own DejaVu Sans (`FALLBACK_FONT`: the ψ of "PsiBot ψ-SynRobot" and the non-breaking
hyphen of "Keenon XMAN‑R1" showed empty boxes until then; "Yes, fix ψ first", tested on every robot's name); 04's
element pages, drawn in matplotlib's default style, keep it. No title and no heading is bold (until then panel and page
titles, 01's headings and the tables' column headings were): "I do not like the bold titles. It looks gross and very
dominant"; only the marks of the kinds of part on the robot, one number or letter each, stay bold. FigureTests 0.6.0
checks both on every page (its rules font and bold_title).

## What 03 draws

`03_comparison.py` reads what 02 wrote, as it is, and draws nothing at random itself (point 15 of the specification).
Since 2026-11-04 in the form of 02's pages (Matthias: "The figures should look similar or the same as in 02", "I want how
the different contributions to the overall is", "Yes, agree E29", "Yes, build 03"; EVIDENCE.md E29); its earlier form, a
bar of the mean and a line over 95 % per type, four pages, is gone, and its four pages are removed by their exact names
where a run left them.

**What it reads:** for each robot type 02's tables in `data/consolidated/<n>_<name>/` (total, materials, elements of
interest, part groups, body regions, copper) and two of its tables in `data/parts_taken_apart/<n>_<name>/`: each material
in each kind of part (`materials`) and each element of interest by the material it comes from (`by_material`, written by
02 for 03 since 2026-11-04: the split its element pages draw, with the copper fixed in each alloy beside it).

**What it checks,** before anything is drawn: every table there, with the same number of draws, as many columns as its
list names, 02's tables with the same columns for every type; in every draw a type's materials, part groups and body
regions adding up to its total, its materials by kind of part to its materials, its elements by material to its elements,
its copper fixed in each alloy to its copper fixed in alloys, and its copper recycled and fixed to its inflow, each to the
rounding of float32 (a miss above 1e-4 of the whole stops it). A fault of each kind was made on purpose in the tests and
seen to stop it.

**What it draws,** into `figures/comparison/`, pages of 16 × 9 inches, text 14 points and up: the notes once, on pages of
their own (`comparison_notes_<k>.png`), then one item a page, the six robot types in six panels, three across and two
down:

| Pages | Each type's histogram split by | Colours (Paul Tol's, as published) |
|---|---|---|
| `comparison_total_1.png`, the mass of one robot | since 2026-11-13 the six materials holding most of it (aluminium alloys, steel, plastics, battery cells, electrical steel, copper: the medians of his run of 2026-11-08 added over the six types; 03 says when a run's six differ), every other material together as "Other materials" (Matthias, "Yes, all": "six fixed colours for the main materials and the rest in grey") | copper, the aluminium alloys and the cells in 02's colours; steel, plastics and electrical steel in Tol's blue, ochre and light cyan; the others grey (the discrete rainbow of 16 until then) |
| `comparison_materials_<k>.png`, each material any type holds (15 in V170's run: no type holds ceramics) | since 2026-11-13 the group of the kind of part it sits in, the kinds placed whole (01's `KIND_GROUP`, as 01's robot page and 02's overview colour them; "Yes, all"); the kind of part until then | 01's `GROUP_COLOURS` |
| `comparison_elements_<k>.png`, each element of interest any type holds (22 in V170's run), in alphabetical order of their names, 1 Aluminium … 22 Titanium (Matthias, 2026-11-04: "Alphabtetic is easier to find", "Elements only") | the material it comes from, the copper fixed in alloys pale grey | 02's of the element pages (muted) |
| `comparison_groups_<k>.png`, each element of interest any type holds, in the same order (since 2026-11-08) | the four groups of how a robot is taken apart | 01's `GROUP_COLOURS` |
| `comparison_part_groups_1.png`, `comparison_body_regions_1.png` | the four groups (since 2026-11-08; the shared lists' part groups before), the body region | 01's `GROUP_COLOURS`, the discrete rainbow of 7, its head in the rainbow's orange since 2026-11-13 (its pale green stood 18.2 from the base's yellow, under FigureTests' 21) |
| `comparison_parts_<k>.png`, after all the pages above, each element one robot of each type part by part (since 2026-11-08) | a row for each type and each part that holds it | — |
| `comparison_copper_1.png`, copper's inflow | recycled as copper, fixed in alloys | 02's copper, pale grey |

Each panel is 02's (`stacked_bars`, `centre_lines`, `panel_axes`; on the element pages `by_material_panel`): the bars the
draws of one robot of the type, the height the share of the draws, each bar split into the kg its draws hold in each
contribution, the smaller lower; the median a solid line, the mean a dotted one, the 2.5th and 97.5th percentile dashed;
the median, the mean, the 95 %, the share of the draws that hold it and what lies beyond the axis on the page of
numbers after each page of panels (since 2026-11-05, E34; before, above the panel). Each panel on its own scale and unit
(E29 question 3: one scale shared by the six would be stretched by the type with the heaviest robots; when it was
decided, by the Neo1's 1,200 kg in types 3 and 5, not drawn since 2026-11-05, E30). A type that holds
the item in fewer than 2.5 % of its draws has no panel, 02's rule, and its place says so ("none in this robot type", or
"held in 0.45 % of its draws: fewer than 2.5 %, no panel"); a 0 is not part of a distribution. The first panel drawn in a
row has the scale of the share of the draws. One legend at the top of a page, of the contributions drawn, in as many rows
as it needs to stay within the page (tested). A numbered page of an earlier run beyond those drawn is removed by its
exact name, as 02 does.

## The stock and flow of the humanoid robots and their elements, as RAWCLICDataCenters' 07 (04, since 2026-11-06)

Matthias, 2026-11-06: "Get the article, which was already the bases for the work on the stock and flow modeling of the
datacenters. Read it and use the stock numbers for the humanoid robots", "Use the numbers in the article", "Do exactly
what has been done for the datacenter", "I want the same figures as for the datacenters, but expand them all the
essential critcial and statigic elements. Also have real lifetimes not something fixed like this. I want to see
uncerttainites", "Add also the limit in stock and production like for the data centers", to the table of 04 "Yes, build
it"; then "No look at the robots as a unit with exception of the batteries", "Have at least so many battery packs ready
for use as it is needed to have them for 1 day to switch. So they can recharge slowly", "Yes, replace joints"
(EVIDENCE.md E39 to E43, VERIFICATION.md V208). The first 04 of the same day, the article's robots with its own formula
of the robots built and nothing else (V206), is replaced.

`04_stock_and_flow.py` follows RAWCLICDataCenters' 07 step by step, quarter by quarter from 2025 Q1 to 2040 Q4, its years
exactly as 07's (since 2026-11-08, EVIDENCE.md E48: the flows of each calendar year, the stocks at its end), in
chunks of 2,000 draws (`CHUNK`; 10,000 until 2026-11-14, 5,000 until 2026-11-15: the memory of a chunk does not grow with the draws, and its
summary reads one unit and two elements of its draws at a time, VERIFICATION V237; the results the same), every draw
paired with 02's draw i of each robot type:

1. **The robots.** In use at the end of each quarter: the article's (AI Futures Project, *AI 2040: Plan A*, its economics
   explorer's row Robots, `stock_and_flow.robots`), each value at the end of its year (Matthias, 2026-11-08: "Follow the
   artcile!! 70 x 10E9"), 10 M at the end of 2025 to 70 × 10⁹ at the end of 2040; at 1 January 2025, before the
   article's first value, its 10 M less one year of its own growth, 10 M / 1.16 = 8.62 M (E, the growth of E42); the
   quarters
   between geometric, as 07's compute path. Each quarter's robots arrive in its middle and leave as the share of them
   whose lifetime is shorter than their age: the triangle 5 / 7 / 10 years spread among them
   (`stock_and_flow.robot_lifetime_years`; CRU, Agility and the article, E39.3), as 07 spreads its GPUs' lifetimes,
   times the draw's factor from the triangle 0.7 / 1 / 1.2 (since 2026-11-07, `lifetime_factor`, EVIDENCE.md E45;
   Matthias: "30% short and 20% longer"): 3.5 / 4.9 / 7 years at its foot, 6 / 8.4 / 12 years at its top. A
   quarter's inflow is the target less what the earlier quarters still hold, never below 0. The robots of 1 January
   2025 were built in the quarters before at the article's own growth (11.6 M over 10 M a year), as many as hold its 10 M
   with their survivals (E): the article states no ages.
2. **The robot types** (since 2026-11-07, EVIDENCE.md E44; Matthias: "All have a triangular distribution", "the last
   type is not just the rest to 100%", "All types have to have the same uncertainty!!!", "The summ of the total has to
   be correct", "I said +-10% and then +- 30% this is never the case", "I want that you developt an algorthym that has
   for all 6 types around 10% +- in 2025 and 30%+- in 2040. All have to have close to this value!!", "NO type 3 is not
   triangular!!", to the rearrangement "Yes, build it"). Every type's share of the robots built has its own triangle.
   Its mode: type 1 Matthias's 10 % in 2025, half of it in 2040 (E; `research_share`); types 2 to 6 his workbook's
   shares of the robots shipped (sheet Market Units & Shares 2025-2040), scaled together to what type 1 leaves so that
   the six modes add up to 1 (in 2025: 24, 42, 12, 6 and 6 %); a straight line between the years. Its triangle: mode ×
   (1 ∓ end), the end the spread over 0.7764 (95 % of a symmetric triangle lies within 1 − √0.05 = 0.7764 of its
   half-width), so that 95 % of its draws lie within ±10 % of its mode in 2025 widening to ±30 % in 2040, the same for
   every type (`type_share_spread`; the ends 12.88 % and 38.64 %). How the six are drawn so that they add up to the
   article's robots in every draw:
   - every type has its own draws of its own triangle, one random number a type and draw, the same draws in every
     year;
   - at 1 January 2025 and in the middle of every quarter, a start: the five other types linked by one correlation,
     (m3² − Σm²) / ((Σm)² − Σm²) over their modes (0.353 in 2025, −0.212 in the last quarter of 2040), and type 3 1
     minus them; each type's own draws put in the order of the start;
   - then the rearrangement algorithm (Puccetti & Rüschendorf 2012; Embrechts, Puccetti & Rüschendorf 2013): each
     type's draws in turn put in the opposite order of the sum of the other five, weighted by the modes, until a sweep
     no longer lowers the largest sum by 0.1 %. No draw changes, only which draws of the six share a row.
   Nothing is divided ("I do NOT want this [normalisation]"). Type 3, the largest, is 1 minus the other five, so that
   the sum is exact; it lies off its own draws by what the rearrangement leaves, which the run prints: 0.11 % of its
   half-width at 200,000 draws with 04's own random numbers, more with few draws (1.6 % at 2,000, 23 % at 40).
   Measured at 200,000 draws with 04's own random numbers (95 % of the draws, as a share of the mode):

   | Time | Wanted | Type 1 | Type 2 | Type 3 | Type 4 | Type 5 | Type 6 |
   |---|---|---|---|---|---|---|---|
   | 1 January 2025 | ±10.0 % | ±10.0 % | ±10.0 % | ±10.0 % | ±10.0 % | ±10.0 % | ±10.0 % |
   | 2030, first quarter | ±16.8 % | ±16.8 % | ±16.8 % | ±16.9 % | ±16.8 % | ±16.9 % | ±16.8 % |
   | 2035, first quarter | ±23.5 % | ±23.5 % | ±23.5 % | ±23.5 % | ±23.5 % | ±23.5 % | ±23.5 % |
   | 2040, last quarter | ±30.0 % | ±30.0 % | ±29.9 % | ±30.1 % | ±30.0 % | ±30.1 % | ±29.9 % |

   Each type's draws as close to its triangle as random draws of a triangle are (largest gap of their distribution
   0.0022, against 0.0030 for random draws at 95 %); every mean on its mode (to 5 × 10⁻⁴ of it); the six adding up to
   1 to 2 × 10⁻¹⁶; the lowest share 2.85 %. A draw is one world over the years: each type's point from one quarter to
   the next correlated at least 0.998, from 2025 to the last quarter of 2040 0.56 to 0.83. The correlations between
   the types: in 2025 type 3 against each other type (−0.58 to −0.86), the other five together (+0.35 to +0.37), as
   they must be when type 3, 42 % of the robots built, is to move ±10 %; in the last quarter of 2040 type 3 against types 2
   and 4 (−0.51, −0.71) and a little with types 1, 5 and 6 (+0.23 to +0.29). About 31 seconds at 200,000 draws; the points of the
   five, 260 MB. Each type's robots built are the article's robots built times its share. The robots of 1 January 2025
   by the shares of 2025.
3. **The joint sets.** A robot's joints, the kinds 01 numbers 1 to 6 (hip, knee, ankle, waist, arm and head joints), are
   a stock of their own, as many as the robots in use of each type, each set worn out after 7,000 / 10,000 / 30,000
   hours (`joint_life_hours`, the rated lives of strain-wave and planetary gears, E43) at 24 hours a day (the article:
   robots "can work 24/7", `hours_a_day`), 0.8 / 1.1 / 3.4 years, spread among the sets, times the draw's own factor
   from the same triangle 0.7 / 1 / 1.2 (since 2026-11-07, E45), and replaced.
4. **The battery packs.** A robot holds as many packs as a day's work needs, its hours a day over a pack's runtime,
   rounded up (Matthias: "at least so many battery packs ready for use as it is needed to have them for 1 day to
   switch"): types 2, 4 and 6 their runtimes in his workbook (sheet Material Trajectories 2025-2040, a straight line
   between its years, type 6's 4 h of 2030 held after it), types 1, 3 and 5 2 / 2 / 4 h in 2025 (their anchor robots,
   E39.1, `runtime_2025_hours`) times their energy density over that of 2025. In 2025: 12, 7, 12, 12, 6 and 24 packs a
   robot of types 1 to 6; in 2040 5, 1, 4, 3, 3 and 6. Each pack is charged once a day and replaced when its capacity
   falls below 80 % ± 5 % (`battery_replaced_below`, one value a draw): its charges to that capacity are its charges to
   80 % (500 / 800 / 1,000, E39.2, `battery_cycles_to_80`, spread among the packs, times the draw's own factor from
   the triangle 0.7 / 1 / 1.2 since 2026-11-07, E45: "Also with the batteries") times (1 − the capacity) / 0.2, a
   straight-line fade (an approximation: cells fade faster at first and near their end). The packs in use follow the
   robots in use times the packs a robot needs; where that need falls, the packs in use stay until they wear out, above
   the need for a while.
5. **The elements.** Every stock and flow of a type times one robot's kg of each of 02's 22 elements of interest in draw
   i: a robot its body (every kind of part but the joints and the battery pack), a joint set the six joint kinds, a pack
   the kind Battery pack (02 builds one pack a robot; its mass is kept as the runtime rises with the energy density).
   Sums on the raw draws.

07's approximation in steps 3 and 4: the joint sets and packs of a retired robot go on in a new robot until they wear
out, which makes their inflow and outflow slightly low. Each chunk is checked before it is written (`check`): the stock
before + inflow − outflow is the stock in every quarter, the outflow counted cohort by cohort apart from the stock; no
flow below 0; the robots at the end of each year the article's, at 1 January 2025 8.62 M; the types adding up to all robots; the joint sets as many as
the robots; the packs never fewer than the need. The bands come from 02's draws, the types' shares, the three
lifetime factors and the packs' capacity. The robots in use have none: the article gives one number a year. The packs
in use have almost none: the packs a robot holds come from runtimes that are single numbers (the workbook's and
`runtime_2025_hours`).

**What it writes.** `data/stock_and_flow/`: the draws, float32, by year, as 07 (flows of the calendar years 2025 to
2040; stocks at the end of each year, 2025 to 2040): `units_in`, `units_stock`, `units_out` (draw × year × robots, joint sets, battery packs × type) and
`elements_in`, `elements_stock`, `elements_out` (draw × year × the 14 parts of how a robot is taken apart × element,
kg; since 2026-11-08, until then robots' bodies, joint sets, battery packs), their axes in `draws.txt`; `summary.csv`,
each quantity's mean and 2.5 % and 97.5 % percentiles over the draws above 0, and their share. About 15 GB at 200,000
draws (the three element files 4.2 GB each). `figures/stock_and_flow/`, as 07's, A4 landscape with its print fonts:
`overview.png` (robots in use; built and retired; in use by type; each type's share of the robots built, a plain axis;
the joint sets; the battery packs in use; built and worn out) and `elements/<Element>.png` (its stock beside the world's reserves; its inflow and outflow beside the world's
mine production in 2025, dashed, a range as a grey band, a value beyond the scale written in the panel). The world's
numbers are RAWCLICDataCenters' sheet ElementReference, the ones 07 draws, and for magnesium, titanium and indium,
which it does not hold, USGS's data file (Mineral Commodity Summaries 2026): magnesium metal from smelters and
magnesite's magnesium by its formula (E), titanium sponge and ilmenite and rutile's titanium by its formula (E, at
least), refined indium, no reserves; none for dysprosium and terbium, whose pages say so. Every line is the mean over
the draws above 0, its band 95 % of them, with the share of the draws that hold it where it is not all of them ("A 0 is
not part of a distribution"); a legend at the upper left unless a line or a written value lies under it there. An
element 0 in every draw has no page. Since 2026-11-07 (Matthias: "I also want the distributions. Check with the data centers,
what else has to be done", to the comparison with RAWCLICDataCenters' 07 "Yes, as recommended"; EVIDENCE.md E46): the
distribution pages in `figures/stock_and_flow/distributions/`: the robots in use of 2025, 2030, 2035 and 2040, a panel a
year, the six types one above the other on one axis, each row its draws (bars scaled to the row) with its median, mean
and 95 %, every draw on the axis, the robots in all, the article's, in the panel's title, followed by the page of its
numbers (`robots_in_use.png`; since 2026-11-08: "can you not combine the 6 types to 1", "I want to see at the end how many
robots there are", "it is 2025, 2030, 2035 and 2040!!", "Sorry end of goes away", E47, E48; it replaces the pages of the
robots in use by type and of the types' shares, the second of which drew the types' input draws with their input
triangle over them until that morning: "I want to see the triangulas from the MC and not some faque trianguals",
GitHub/CLAUDE.md §5); and the elements in all robots in use, a page a year (`elements_2025.png` to `elements_2040.png`),
exactly as RAWCLICDataCenters' 05 draws the elements of one data centre (Matthias, 2026-11-08: "I also want finally see
the distribution. Exactkly the figures we have worked out for the data centers!!!"; E49): a panel per element held in at
least 2.5 % of the draws, four across, the distribution of its kg (70 bars over every draw, the height the share of the
draws), each bar split into the kg of the four groups of how a robot is taken apart (joints, battery, electronics, body;
since 2026-11-08, until then the robots' bodies, the joint sets and the battery packs), the smaller lower, the mean a
solid line with its number, 2.5 % and 97.5 % dashed, the groups' means written in the panel, one legend; over the draws
that hold the element, their share written where it is not all of them; each followed by the list of its elements part
by part (`parts_<year>_<k>.png`). They replace the pages of one element at four years of 2026-11-07. `summary.csv` also
holds each element by group ("Copper, Electronics") and by part ("Copper, Electronics: Small PCB").
