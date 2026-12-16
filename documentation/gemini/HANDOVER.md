# Gemini Handover — `RAWCLICHumanoidRobots`

**Last Updated:** 2026-12-16 (`14:00 CET`)  
**Repository Visibility:** **PUBLIC (`main` branch) — STRICT ZERO-NDA RULE!**  
**Standing Rules:** [GEMINI.md](../../GEMINI.md) (zero-NDA clean).  
**Primary Detailed Logs:** [documentation/claude/HANDOVER.md](../claude/HANDOVER.md), [documentation/claude/EVIDENCE.md](../claude/EVIDENCE.md) (`E54`), [documentation/claude/VERIFICATION.md](../claude/VERIFICATION.md) (`V245`–`V251`), and [MUNRO_TEARDOWN_REPORT.md](MUNRO_TEARDOWN_REPORT.md) / [MUNRO_TEARDOWN_REPORT.pdf](MUNRO_TEARDOWN_REPORT.pdf).

## 1. Current State (Committed & Pushed 2026-12-16)

- **5-Video Munro Live Primary Teardown Integration (`E2026-M1`–`E2026-M5`, `EVIDENCE.md E54`, `VERIFICATION.md V251`):**
  - Full frame-by-frame visual + audio analysis of 5 first-hand teardown videos (`Unitree G1` full architecture `lsDeOf2Cbho`, `BT2-36` battery pack `hnQVVKhJICA`, inner-rotor BLDC actuator `CSJydnLzBAo`, `Inspire RH56DFQ` 6-DOF dexterous hand `nhOiGu9qqzY`, and `Unitree G1` teardown with Schaeffler `OXuqGuTgXGU`), documented in [MUNRO_TEARDOWN_REPORT.md](MUNRO_TEARDOWN_REPORT.md) and 6-page A4 [MUNRO_TEARDOWN_REPORT.pdf](MUNRO_TEARDOWN_REPORT.pdf).
  - **Model & BOM updates applied (`tools/parts_taken_apart.py`, `tools/1_compact_research_developer/make_parts_taken_apart.py`, `01_schemas.py`, `02_composition.py`):**
    1. `Motor rotor` NdFeB share updated `0.45 / 0.90 / 1.00 → 0.25 / 0.50 / 0.75` (`E`, remainder `Steel 1010` machined rotor back-iron ring + integral flange) across all 6 robot types; `MOTOR_SHARES` aligned `(0.22, 0.39, 0.25) → (0.22, 0.36, 0.14)`.
    2. `Hand coreless motors and tendons` (Type 2): `Plastics` `0.025/0.05/0.075 → 0.03/0.06/0.09` (polymer micro-planetary ring gear + lead-screw nut), `Stainless steel 316L` `0.04/0.08/0.12` (braided tendons only), remainder `Steel 1010` (ferromagnetic carbon-steel coreless motor flux-return sleeve, shaft, gears, lead screw).
    3. Added `Battery housing (plastic), busbars and wires` (`Ni 1/3/6 %`, `Cu 5/10/15 %`, `Steel 42CrMo4 1/2/3 %`, remainder `Plastics` ABS) and assigned it to `Unitree G1` & `G1+` (`BT2-36` 100 % injection-molded ABS enclosure; **Option A2** non-G1 battery housing survey deferred to critical review).
    4. `Ceramic capacitors in a driver board` (`CAPACITORS`) updated `8 / 16 / 24 → 8 / 20 / 36` (`E`; 34 large DC-bus SMD MLCCs counted on `711A_MDRV_V1.2`).
    5. `Unitree G1` & `G1+` boards updated: `Battery management board` `30/60/96 → 120/160/200 cm²` (4 internal pack PCBs); `Capacitor buffer board` split into `thigh` (`qty 2`, `15/22/30 cm²`, exact `8` Al electrolytic cans), `lower leg` (`qty 2`, `10/16/24 cm²`, exact `6` cans), and `arms` (`qty 2`, `10/20/30 cm²`, shared `2/5/8`).
    6. **Option A1 integrated** (`01_schemas.py` L2366–2371, `02_composition.py` L2754–2783 & L2824–2826): per-robot `Large capacitors on a joint driver board` override (`≥ 0` whole numbers), set to `(0, 0, 0)` (`S`) on `Unitree G1` & `G1+` while keeping fleet-wide `0 / 2 / 4` on all other robots. (**Option A3** — CNC billet Al `60–80 %` buy-to-fly machining swarf vs cast/forged routes — logged for critical review.)
    7. All 6 `data/researched/[1-6]_*/parts_taken_apart.xlsx` workbooks regenerated cleanly (`exit 0`); targeted unit suites pass (`test_make_parts_taken_apart.py` `152/152`, `test_parts_taken_apart.py` `37/37`).
- **Fresh Post-Munro `200,000`-Draw Production Rerun (`00`–`05`):** **100 % COMPLETED CLEANLY BY MATTHIAS ON 2026-12-16 (`12:32` → `13:58 CET`):**
  - `01_schemas.py`: `figures/schemas/` refreshed `Dec 16 12:36`.
  - `02_composition.py`: `data/parts_taken_apart/*` & `data/consolidated/*` refreshed `Dec 16 12:39` (`200,000` draws); `figures/composition/` & `figures/parts_taken_apart/` refreshed `Dec 16 12:53`.
  - `03_comparison.py`: `figures/comparison/` refreshed `Dec 16 13:14`.
  - `04_stock_and_flow.py`: `data/stock_and_flow/*` refreshed `Dec 16 13:15–13:24` (`200,000` draws; e.g. `robots_stock_2040` median `70.0 B`, `Cu_cum_in` median `355.15 Mt`, `Li_cum_in` median `26.04 Mt`); `figures/stock_and_flow/` refreshed `Dec 16 13:29`.
  - `05_combined_stock_and_flow.py`: `data/combined_stock_and_flow/*` refreshed `Dec 16 13:26–13:51` (`200,000` draws, paired with `RAWCLICDataCenters` Dec 15 `03:51` `200,000`-draw `08` outputs; e.g. `A_Cu_2040_stock` median `6,840.32 Mt`, `A_Al_2040_stock` median `7,032.53 Mt`, `A_Li_2040_stock` median `48.79 Mt`); `figures/combined_stock_and_flow/` refreshed `Dec 16 13:58`.
- **Previous Gridless `FigureTests v0.12.0` Overhaul (`01`–`05`):** Intact on `main` (`0` gridlines across all stages; `0` faults total on Stages `04` and `05`).

## 2. Queued Immediate Next Task (On Carbon) — Comprehensive Critical Review & Sensitivity Analysis

Matthias's exact queued prompt (sent `2026-12-16 13:57 CET`, deferred when he requested handover, commit, and push before switching to **Carbon**):

> *"The runs have now been done. So do you comprehsive review, look at the data, see if there are still gaps, look at the data modelling and then at the results. And ask very critical questions. I need a comprehensive report and also a list with additiona, modifications and improvmenet. At the end I also would like to have a comprehensive sensitivity analysis with figures, showing what has how much influence. How things change if ceratin values are changed. Is this promped comprehensive, or is something still missing. then add it also to the review"*

### Checklist & Meta-Additions for the Carbon Critical Review (Across Both `RAWCLICHumanoidRobots` & `RAWCLICDataCenters`)
1. **Data & Remaining Gaps Audit:**
   - Primary vs derived vs estimated (`E`) share across all workbooks (`parts_taken_apart.xlsx` 6 types, `rawclic_materials_local.xlsx`, `MCS2026_Commodities_Data.csv`, and sibling DC `02`–`08` workbooks).
   - Remaining gaps: **Option A2** (polymer vs sheet/extruded Al battery housings on non-G1 humanoid packs), **Option A3** (wrought CNC `60–80 %` buy-to-fly Al swarf vs cast/forged manufacturing routes in D3 upstream), PTFE joint-harness `~200,000`-cycle fatigue replacement rate vs actuator Weibull lifetime, unsealed Cardan/bearing wear regimes, stand-in Fe/steel grades vs `RAWCLICMaterials`, and DC `08` `Rhenium` (`0 kg` inside-fence vs non-zero `campus_power` gas turbines).
2. **Data Modelling & Statistical Audit:**
   - Epistemic vs aleatoric variance propagation (`02` single-robot / `R1` Dirichlet fleet average → `04` dynamic stock-and-flow; DC `02`–`05` → `08`), correlation structures (Kruskal Iman–Conover, `rho = +0.566` DC–Robot macro coupling), Weibull + coupled parent-robot retirement, discrete regime draws vs blending, and `chatterjee_xi` tie handling / GSA metrics.
   - **Meta-dimensions to add to Matthias's review prompt:**
     - **(a) End-to-end mass-balance & accounting identity audit** (part → sub-assembly → robot total mass; stock(t+1) = stock(t) + inflows − outflows; EoL collected ≤ outflows; zero silent clipping/normalisation).
     - **(b) Dynamic 2025 → 2040 technology evolution vs time-invariant BOM assumptions** (solid-state / Na-ion / LFP shifts, axial-flux / ferrite / Dy-free magnet substitution, Al-for-Cu cabling, silicon/packaging scaling in DC vs static part masses in Robots).
     - **(c) Physical / geological / industrial scaling feasibility & price-elasticity feedback** (comparing `2040` cumulative demand against USGS reserves, resources, and max historical mine CAGR — where demand exceeds `100 %` of reserves, unconstrained demand curves become physical impossibility proofs rather than forecasts).
     - **(d) Cross-model boundary & dating consistency (`05_combined_stock_and_flow.py`)** (38 robot elements vs 36 DC elements + 15 campus + 6 D3 upstream; double-counting check between robot charging infrastructure and DC/grid power; `SHIFT = 0` 1 Jan stock vs calendar/quarterly flow alignment).
     - **(e) Monte Carlo tail convergence (`mcse_convergence.csv`)** at `p2.5` / `p97.5` across `200,000` draws.
     - **(f) EoL metallurgical recyclability & tramp-element losses** (`collected` vs recoverable secondary metal yield, e.g., Cu contamination in secondary steel/Al, dispersed MLCC `Ba`/`Ti`/`Ni` and trace `Ga`/`Ge`/`Ta`/`REE` losses in slag).
3. **Comprehensive Sensitivity & Counterfactual ("What-If") Analysis with `FigureTests v0.12.0` Figures:**
   - Global Sensitivity Analysis rankings (`gamboa_rank_sobol`, `rank_shapley`, `borgonovo_ot_w1`, `hsic_r2`, `chatterjee_xi`, SRRC/PRCC from `sensitivity_summary.csv` across `HR 02`, `HR 04`, `DC 05`, `DC 08`).
   - Counterfactual "what-if" perturbation figures (tornado / elasticity / scenario response curves compliant with `FigureTests v0.12.0` — zero gridlines, legends outside, crisp spines) showing exact Mt / `% reserve` shifts when key levers move (e.g., 2040 fleet target `1 B / 10 B / 70 B`, robot mass / type mix `R1`, battery chemistry & Wh capacity, NdFeB rotor share & Dy/Tb heavy-REE loading, Weibull lifetime & harness replacement, DC GPU efficiency exponent & Scenario `A/B/C` parity, campus gas-turbine vs solar/storage share).
4. **Disk Hygiene & Remaining `FigureTests v0.12.0` Pin Items (Report & Ask Before Deleting):**
   - Git-ignored iCloud conflict duplicates observed in `data/parts_taken_apart/1_compact_research_developer/` (`elements 2.npy`, `summary 2.csv`, etc.) and legacy pre-overhaul PNGs in `figures/` — list exact paths with proof nothing reads them before asking Matthias to delete.
   - Finish remaining legacy `v0.9.0`/`v0.10.0` layout checks in `01`–`03` and raise `requirements.txt` pin (`v0.8.0 → v0.12.0`).
   - Ground-up rewrite of joint `PAPER_APPENDIX.md` & PDF in `RAWCLICDataCenters` once review decisions are approved.
