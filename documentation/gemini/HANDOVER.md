# Gemini Handover — `RAWCLICHumanoidRobots`

**Last Updated:** 2026-12-16 (`15:20 CET`)  
**Repository Visibility:** **PUBLIC (`main` branch) — STRICT ZERO-NDA RULE!**  
**Standing Rules:** [GEMINI.md](../../GEMINI.md) (auto-loaded on both Macs; zero-NDA clean).  
**Primary Detailed Logs:** [documentation/claude/HANDOVER.md](../claude/HANDOVER.md), [documentation/claude/EVIDENCE.md](../claude/EVIDENCE.md) (`E54`), [documentation/claude/VERIFICATION.md](../claude/VERIFICATION.md) (`V245`–`V251`), and [MUNRO_TEARDOWN_REPORT.md](MUNRO_TEARDOWN_REPORT.md) / [MUNRO_TEARDOWN_REPORT.pdf](MUNRO_TEARDOWN_REPORT.pdf).

---

## 0. Cross-Mac Startup Protocol for Tomorrow's Deep Run (Read First on Other Mac!)

1. **Git & `$HOME/gitdirs/` Check:** Git metadata lives outside iCloud in `$HOME/gitdirs/`. Run `git status` and `git fetch` first; if the other Mac's local `main` lags behind `origin/main` (commit `82ba755`+), verify clean working tree and align with `origin/main` on Matthias's word.
2. **iCloud Drive `dataless` Eviction Check (`GEMINI.md` §6):** Before reading large `200,000`-draw arrays in `data/parts_taken_apart/`, `data/consolidated/`, `data/stock_and_flow/`, `data/combined_stock_and_flow/`, or `data/raw/data_center_stock_and_flow/`, check `stat -f '%Sf %N'` to verify files are materialized locally (not `dataless` iCloud placeholders).
3. **50 % Physical RAM Guard (`GEMINI.md` §4):** Check `sysctl -n hw.memsize` on that Mac (`≤ 8 GB` budget on a 16 GB Mac; `≤ 17.2 GB` on a 34 GB Mac). Always open large `.npy` files with `np.load(..., mmap_mode='r')` and stream sibling CSVs in chunks — never load multi-GB arrays eagerly into memory, and **never touch or overwrite production `data/` or `figures/`**.
4. **Strict Zero-NDA & File-Creation Rules (`GEMINI.md` §§1–2):**
   - Put all temporary analysis/plotting scripts in Antigravity's `<appDataDir>/brain/<conversation-id>/scratch/`.
   - Confirm new report/PDF filenames with Matthias before writing into `documentation/gemini/`.
   - **Zero NDA supplier names, proprietary values, or private identifiers** from `RAWCLICDataCenters` may ever enter any file in `RAWCLICHumanoidRobots`.

---

## 1. Completed & Verified State (`200,000` Draws Fresh on Disk)

### A. 5-Video Munro Live Primary Teardown Integration (`82ba755` on `origin/main`)
- Full frame-by-frame visual + audio teardown audit of 5 primary videos (`E2026-M1` `lsDeOf2Cbho`, `E2026-M2` `hnQVVKhJICA`, `E2026-M3` `CSJydnLzBAo`, `E2026-M4` `nhOiGu9qqzY`, `E2026-M5` `OXuqGuTgXGU`), documented in [MUNRO_TEARDOWN_REPORT.md](MUNRO_TEARDOWN_REPORT.md), 6-page A4 [MUNRO_TEARDOWN_REPORT.pdf](MUNRO_TEARDOWN_REPORT.pdf), `EVIDENCE.md` (`E54`), and `VERIFICATION.md` (`V251`).
- **Integrated into builders, schemas, composition & regenerated `data/researched/[1-6]_*/parts_taken_apart.xlsx`:**
  1. `Motor rotor` NdFeB share: `0.45 / 0.90 / 1.00 → 0.25 / 0.50 / 0.75` (`E`, remainder `Steel 1010` machined rotor back-iron ring + integral flange) across all 6 robot types; `MOTOR_SHARES` updated `(0.22, 0.39, 0.25) → (0.22, 0.36, 0.14)`.
  2. `Hand coreless motors and tendons` (Type 2): `Plastics` `0.025/0.05/0.075 → 0.03/0.06/0.09` (polymer micro-planetary internal ring gear + lead-screw nut), `Stainless steel 316L` `0.04/0.08/0.12` (braided tendons only), remainder `Steel 1010` (ferromagnetic carbon-steel coreless motor flux-return sleeve, shaft, gears, lead screw).
  3. Added `Battery housing (plastic), busbars and wires` (`Ni 1/3/6 %`, `Cu 5/10/15 %`, `Steel 42CrMo4 1/2/3 %`, remainder `Plastics` 100 % ABS) on `Unitree G1` & `G1+`.
  4. `Ceramic capacitors in a driver board` (`CAPACITORS`): `8 / 16 / 24 → 8 / 20 / 36` (`E`, 34 large DC-bus SMD MLCCs counted on `711A_MDRV_V1.2`).
  5. `Unitree G1` & `G1+` boards: `Battery management board` `30/60/96 → 120/160/200 cm²` (4 internal pack PCBs); `Capacitor buffer board` split into `thigh` (`qty 2`, `15/22/30 cm²`, exact `8` Al electrolytic cans), `lower leg` (`qty 2`, `10/16/24 cm²`, exact `6` cans), and `arms` (`qty 2`, `10/20/30 cm²`, shared `2/5/8`).
  6. **Option A1 integrated** (`01_schemas.py` L2366–2371, `02_composition.py` L2754–2783 & L2824–2826): per-robot `Large capacitors on a joint driver board` override (`≥ 0` whole numbers), set to `(0, 0, 0)` (`S`) on `Unitree G1` & `G1+` while preserving fleet-wide `0 / 2 / 4` on all other robots.
  7. Unit tests verified: `test_make_parts_taken_apart.py` (`152 / 152 PASS`), `test_parts_taken_apart.py` (`37 / 37 PASS` targeted suite).

### B. Fresh Post-Munro `200,000`-Draw Production Outputs on Disk (`2026-12-16 12:32–13:58 CET`)
- `01_schemas.py`: `figures/schemas/` (`Dec 16 12:36`).
- `02_composition.py`: `data/parts_taken_apart/*` & `data/consolidated/*` (`Dec 16 12:39`, `200,000` draws); `figures/composition/` & `figures/parts_taken_apart/` (`Dec 16 12:53`).
- `03_comparison.py`: `figures/comparison/` (`Dec 16 13:14`).
- `04_stock_and_flow.py`: `data/stock_and_flow/*` (`Dec 16 13:15–13:24`, `200,000` draws: `robots_stock_2040` median `70.0 B` `[60.31 B, 81.23 B]`, `packs_stock_2040` median `102.45 B`, `Cu_cum_in` median `355.15 Mt`, `Cu_cum_collected` median `57.00 Mt`, `Li_cum_in` median `26.04 Mt`; includes `summary.csv`, `resource_limits.csv`, `sensitivity_summary.csv`, `mcse_convergence.csv`); `figures/stock_and_flow/` (`Dec 16 13:29`).
- `05_combined_stock_and_flow.py`: `data/combined_stock_and_flow/*` (`Dec 16 13:26–13:51`, `200,000` draws paired with `RAWCLICDataCenters` Dec 15 `03:51` `200,000`-draw `08` outputs across `A, B, C`; macro Spearman `rho = +0.566`; e.g., `A_Cu_2040_stock` median `6,840.32 Mt`, `A_Al_2040_stock` median `7,032.53 Mt`, `A_Li_2040_stock` median `48.79 Mt`; `Li` in `A total_with_campus` reaches `95.2×` world production and `1.72×` gross / `1.49×` net reserves by `2040`); `figures/combined_stock_and_flow/` (`Dec 16 13:58`).

---

## 2. Tomorrow's Full Assignment (On Carbon): PhD / PostDoc / Professor Critical Review & Sensitivity Analysis

### Matthias's Verbatim Prompts (`2026-12-16 13:57 & 15:19 CET` — MANDATORY MAXIMUM DEPTH)
> *"The runs have now been done. So do you comprehsive review, look at the data, see if there are still gaps, look at the data modelling and then at the results. And ask very critical questions. I need a comprehensive report and also a list with additiona, modifications and improvmenet. At the end I also would like to have a comprehensive sensitivity analysis with figures, showing what has how much influence. How things change if ceratin values are changed. Is this promped comprehensive, or is something still missing. then add it also to the review"*
>
> *"Do everything tomorrow in absolut depth and very very comprehensive"*

**Depth Mandate for Tomorrow's Session:** Do **not** produce a high-level summary. Audit every workbook, stage script, statistical function, accounting identity, convergence metric, physical/geological boundary, and sensitivity driver in full quantitative depth across the `200,000`-draw outputs, with rigorous `FigureTests v0.12.0`-validated figures and complete `.md` + A4 `.pdf` deliverables.

---

### Execution Blueprint for Tomorrow's Deep Session

#### Pillar 1 — Critical Data & Remaining Gaps Audit (`Robots` + `Data Centers`)
1. **Evidence & Provenance Distribution Audit:**
   - Tabulate exact mass share and element share across all 6 robot types (`parts_taken_apart.xlsx`, `humanoid_robots.xlsx`, `rawclic_materials_local.xlsx`) and sibling DC workbooks (`01`–`05`) by evidence tier: **Primary Measured / Teardown (`S`)** vs **Derived / Engineering Scaling (`D`)** vs **Expert Estimate (`E`)**.
   - Identify every high-leverage parameter still resting on `E` triangles or single-archetype extrapolation (e.g., Type 1 `Unitree G1` extrapolated across larger bipedal/industrial types; heavy-REE `Dy`/`Tb` grade share inside `NdFeB` across joint operating temperatures `80–150 °C`).
2. **Known Physical & BOM Gaps to Quantify:**
   - **Option A2 (Non-G1 Battery Pack Housings):** `Unitree G1`/`G1+` uses a `100 %` ABS housing (`BT2-36`), whereas Types 2–6 and other Type 1 robots still use `Battery housing (aluminium), busbars and wires` (`76–88 %` `Al 6061`). Audit primary evidence on `Tesla Optimus`, `Figure 02`, `Agility Digit`, `Unitree H1`, `Apptronik Apollo`, and `Sanctuary/ industrial` packs (sheet/extruded Al structural enclosures vs molded polymer) and quantify fleet `Al` vs `Plastics` sensitivity.
   - **Option A3 (Wrought CNC Billet Al `60–80 %` Machining Swarf vs Cast/Forged Routes):** Munro (`E2026-M1`, `E2026-M5`) showed CNC-hogged wrought Al clamshells/carriers generate `2.5–5×` primary billet gross input (`60–80 %` swarf), whereas high-volume `2030–2040` production transitions to die-casting/forging (`10–25 %` scrap). Audit whether D3 `upstream_primary` multipliers capture manufacturing scrap Loops (closed-loop prompt scrap remelting energy/loss vs net primary mine demand).
   - **Actuator Harness & Unsealed Joint Wear vs Weibull Lifetime:** Munro (`E2026-M3`, `E2026-M5`) flagged hollow-shaft PTFE wire flexing (`~200,000`-cycle fatigue limit — weeks/months under continuous industrial duty) and open unsealed ankle Cardan joints / steel bearings. Compare `joint_set_lifetime` Weibull draws (`04_stock_and_flow.py`) against sub-component maintenance/harness replacement reality.
   - **Stand-in Steel & Alloy Grades vs `RAWCLICMaterials`:** List all stand-in Fe/steel/Al/Cu grades in `rawclic_materials_local.xlsx` and their alloying-element leverage (`Cr`, `Ni`, `Mo`, `Mn`, `V`, `Si`).
   - **Sibling DC Gaps (keep NDA details in private `RAWCLICDataCenters` report only!):** Stage `08` `Rhenium` (`0 kg` inside-fence log vs non-zero `campus_power` gas turbines), black-start diesel & D3 group-level vs part-level provenance, and `Si_11N` / `In` / `Ga` semiconductor scaling through `2040`.

#### Pillar 2 — Mathematical, Statistical & Data Modelling Audit (Code-Level Checks)
1. **Specific Code & Statistical Leads to Inspect First:**
   - **`src/mc_engine.py::chatterjee_xi` (Both Repos):** Verify tie handling — `rankdata(..., method='average')` under discrete/tied `x` or `y` (such as discrete part counts or Bernoulli regimes) biases Chatterjee's $\xi_n$; Chatterjee (2021) specifies uniform random tie-breaking for $X$ and maximum/adjusted variance normalization for $Y$ ties. Quantify exact impact on `sensitivity_summary.csv`.
   - **`RAWCLICHumanoidRobots` `02_composition.py` → `04_stock_and_flow.py` Variance Propagation:** Check how `02` fleet-average draws (`R1` hierarchical Dirichlet across 6 types, and within-type robot draws) enter `04_stock_and_flow.py` — verify that epistemic uncertainty in per-robot composition does **not** artificially average out across billions of units, while aleatoric unit-to-unit variation is properly separated.
   - **`RAWCLICDataCenters` `05_data_center_elements.py`:** Audit `MagnetUse` `"Parameter"` vs `"Item"` lookup key behavior.
   - **`RAWCLICDataCenters` `08_data_center_stock_and_flow.py`:** Audit static vs dynamic PUE usage inside `count_sites`, and check why `Rhenium` skips figure generation when inside-fence `Re == 0` despite positive `campus_power` `Re`.
2. **6 Missing Review Dimensions Added to Matthias's Prompt (Must Be Included in Report):**
   - **(M1) End-to-End Mass-Balance & Stock-Flow Conservation Audit:** Verify `sum(parts) == robot_mass` (and `0` negative remainders or silent clipping), `stock(t+1) == stock(t) + inflows(t) - outflows(t)` across every quarter/year and draw `i`, and `collected(t) <= outflows(t)` across all 38 Robot + 36 DC elements.
   - **(M2) Dynamic `2025 → 2040` Technology Evolution vs Static BOM Assumptions:** Critically interrogate holding `2024–2026` humanoid robot part compositions constant across a `7,000×` fleet expansion (`10 M → 70 B` robots): battery shift (`NMC → LFP / Na-ion / solid-state`), magnet substitution (`NdFeB + Dy → heavy-REE-free grain-boundary-diffused NdFeB / ferrite / axial-flux / wound-rotor`), lightweighting (polymer/Mg/CF composites replacing CNC Al), and Al-for-Cu conductor substitution.
   - **(M3) Physical, Geological & Industrial Scaling Feasibility (`resource_limits.csv`):** Where `2025–2040` demand exceeds `100 %` of USGS reserves or requires mine expansion exceeding historical maximum CAGR (`~8–15 %/yr` for base metals, `~15–25 %/yr` for specialty/by-product metals like `In`, `Ga`, `Ge`, `Te`, `Re`, `Dy`), critically evaluate the model's zero-price-elasticity / unconstrained-demand framing (interpreting Scenarios `A/B` as physical bottleneck stress tests rather than equilibrium forecasts).
   - **(M4) Cross-Model Boundary, Element-Set & Dating Audit (`05_combined_stock_and_flow.py`):** Audit the join of `38` Robot elements (`100 %` inside-fence, `0` campus power) with `36` DC inside-fence + `15` DC campus + `6` inflow-only D3 upstream elements under Option 1 (`SHIFT = 0`, 1 Jan `2025–2040` stocks). Explicitly assess **missing robot charging & fleet power generation infrastructure** (charging `70 B` robots drawing `~0.1–0.5 kW` average = `7,000–35,000 GW` of grid/campus power & chargers — currently excluded from `05`!).
   - **(M5) Monte Carlo Tail Convergence Audit (`mcse_convergence.csv`):** Check Maritz–Jarrett `p2.5_rel_mcse_pct`, `p50_rel_mcse_pct`, `p97_5_rel_mcse_pct`, and `split_half_w1_over_iqr` across all outputs at `N = 200,000` (flagging any low-held-share or heavy-tailed outputs).
   - **(M6) EoL Metallurgical Recyclability & Tramp-Element Losses:** Contrast gross `collected` EoL metal flows in `04` against real thermodynamic metallurgical recovery (Cu tramp contamination in secondary steel/Al, dispersed MLCC `Ba`/`Ti`/`Ni` and trace `Ga`/`Ge`/`Ta`/`In`/`REE` losses to pyrometallurgical slag).

#### Pillar 3 — Prioritized List of Additions, Modifications & Improvements
- Provide a structured decision table grouping every recommended change by **Priority (`P0` bug/accounting, `P1` high-impact scientific/model realism, `P2` completeness/manuscript clarity)**, **Repository & Exact File/Stage**, **Quantitative Magnitude (`Mt` or `%` effect)**, **Runtime/Rerun Cost**, and **Recommendation (Do Now vs Document as Limitation in Manuscript)**.

#### Pillar 4 — Comprehensive Sensitivity & Counterfactual ("What-If") Analysis with `FigureTests v0.12.0` Figures
1. **Multi-Method Global Sensitivity Analysis (`sensitivity_summary.csv` + Raw `200,000` Draws):**
   - Synthesize and cross-compare `rank_shapley`, `gamboa_rank_sobol`, `borgonovo_ot_w1`, `hsic_r2`, `chatterjee_xi`, `spearman_rho`, and `prcc` across:
     - `Robots 02` (single-robot & `R1` fleet composition drivers for `Cu`, `Al`, `Fe`, `Li`, `Ni`, `Co`, `Nd`, `Dy`, `Ba`, `Ti`, `Ag`, `Au`),
     - `Robots 04` (dynamic stock-and-flow drivers: `macro_ar1_shock`, `robot_lifetime_factor`, `pack_lifetime_factor`, `joint_set_lifetime_factor`, `eol_collection_*`, fleet mix `R1`),
     - `Data Centers 05` & `08` (compute AR(1), GPU efficiency exponent, rack kW elasticity, dynamic PUE, `800 V HVDC`, `ORv3 BBU`, `Campus_Backup` GT vs BESS, hardware lifetime).
2. **Vectorized Counterfactual / "What-If" Perturbation Suite (Computed Read-Only from Saved `200,000` Draws in `scratch/`):**
   - Show exact shifts in `2040` in-use stock, `2025–2040` cumulative primary inflows, net inflows after EoL collection, and `ratio_to_USGS_reserves` when perturbing:
     - **Fleet & Compute Scale:** `2040` robot stock (`1 B`, `10 B`, `35 B`, `70 B`) × DC Scenarios (`A`, `B`, `C`) & GPU doubling time (`2.0 yr` vs `3.15 yr` native-precision trend).
     - **Battery Trajectory:** `100 % NMC-811` vs `Baseline mix` vs `80 % LFP` vs `50 % Na-ion` (`Li`, `Ni`, `Co`, `Mn`, `P`, `Cu`/`Al` foil shift).
     - **Actuator Magnet Trajectory:** `Pre-Munro 0.90 NdFeB` vs `Post-Munro 0.50 NdFeB` vs `Dy-free GBD NdFeB` vs `50 % Ferrite / Wound-Rotor / Axial-Flux` (`Nd`, `Pr`, `Dy`, `Tb`, `B`, `Cu`).
     - **Structural & Enclosure Trajectory:** Option **A2** (`100 %` polymer vs `Al` battery housings) + Option **A3** (`60–80 %` CNC wrought swarf vs `15 %` die-cast scrap) + `30 %` polymer/composite structural lightweighting.
     - **Durability & Circularity:** Harsh-duty `0.5×` component/pack lifetime (frequent actuator/harness/pack replacements) vs `1.0×` baseline vs `1.5×` long-life modular design × EoL metallurgical recovery rates.
     - **Missing Boundary What-If:** Adding dedicated robot charging & power-supply infrastructure (`0.1–0.5 kW/robot` × `70 B` robots) alongside DC campus power.
3. **Publication-Grade `FigureTests v0.12.0` Visuals (`0` gridlines, crisp `#333333` left/bottom spines, outward ticks, legends outside, `≥ 9 pt` labels, `≥ 11 pt` titles, `panel_aspect > 1.0`, zero prose walls, validated with `figure_tests`):**
   - **Fig 1:** Evidence provenance & uncertainty breakdown across part/infrastructure categories and top 20 elements.
   - **Fig 2:** Multi-method Global Sensitivity (`rank_shapley` vs `borgonovo_ot_w1` vs `abs_prcc`) across critical metals (`Cu`, `Al`, `Li`, `Ni`, `Co`, `Nd`, `Dy`, `Si_11N`, `In`, `Ga`, `Ag`, `Re`).
   - **Fig 3:** Counterfactual "What-If" Tornado / Perturbation response chart (`Δ Mt` and `Δ % USGS Reserves` for key design, lifetime, and technology-substitution levers).
   - **Fig 4:** Parametric response curves & 2D regime maps (Fleet size × Technology substitution vs USGS Reserves & Annual Production limits).
   - **Fig 5:** `200,000`-draw MCSE tail convergence & mass-balance verification summary.

---

## 3. Additional Open Disk / Pin Hygiene Notes (Keep Tracked for Cleanup Approval)

1. **Git-ignored iCloud duplicate files on disk (`* 2.npy`, `* 2.csv`):** Observed in `data/parts_taken_apart/1_compact_research_developer/` (e.g., `elements 2.npy`, `summary 2.csv`) alongside fresh `Dec 16 12:39` files, plus legacy pre-overhaul PNGs in `figures/`. Do **not** delete unasked (`GEMINI.md` §2); include exact file list + proof nothing reads them in the review's cleanup table.
2. **Remaining `FigureTests v0.12.0` pin upgrade (`v0.8.0 → v0.12.0`) in `RAWCLICHumanoidRobots`:** Stages `04` and `05` already have `0` faults under `v0.12.0`; remaining legacy `v0.9.0`/`v0.10.0` text-padding / sparse `text_ratio` items in `01`–`03` remain queued after the critical review.
3. **Joint `PAPER_APPENDIX.md` & `PAPER_APPENDIX_Parts_A_B_C.pdf` ground-up rewrite:** Scheduled in `RAWCLICDataCenters` once Matthias reviews and approves decisions from tomorrow's critical review.
