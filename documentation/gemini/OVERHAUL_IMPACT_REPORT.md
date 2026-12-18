<!--
Copyright © 2026 Empa, Matthias Roesslein
Licence: Creative Commons Attribution 4.0 International (CC BY 4.0)
-->

# Complete Overhaul Impact Report — Step-by-Step Phase Attribution & Before-vs-After Synthesis (`RAWCLICHumanoidRobots` & Combined AI 2040)

**Prepared for:** Matthias Roesslein (Empa)  
**Date:** 2026-12-11  
**Scope:** Full quantitative Before-vs-After assessment of the 5-phase statistical, physical, and data overhaul of the public `RAWCLICHumanoidRobots` pipeline (`00`–`05`, implementing approved decisions `R1`–`R9`, all Option A) and its Stage `05` coupling to the overhauled `RAWCLICDataCenters` pipeline (`02`–`08`).  
**Comparison Basis:** Untouched pre-overhaul **`200,000`-draw production baseline (Phase 0)** on disk vs. paired **`N = 500` sandbox snapshots** captured at **Phase 2**, **Phase 3** (`02`–`03`), and **Phase 4** (`04`–`05`, coupled against an isolated `N = 500` overhauled Option-1 `RAWCLICDataCenters` `02`–`08` run). Production `data/` and `figures/` in `RAWCLICHumanoidRobots` remained **100 % untouched** throughout development and verification.

> **Option 1 Date-Parity Note (`Phase 0` vs. `Phase 4`):**  
> In Phase 0, `04_stock_and_flow.py` placed Plan A's annual robot stocks at calendar year-end (`31 Dec 2025–2040`), whereas `RAWCLICDataCenters 08` placed Plan A's compute on `1 January`, causing a 1-year dating offset (`SHIFT = 1`). Phase 4 aligns both models identically to **Option 1** (`2024 Q1–2039 Q4` flow quarters building `1 January 2025–2040` stocks, `SHIFT = 0`, verified exact Plan A parity on `1 Jan 2025` = `10.0 M` robots and `1 Jan 2040` = `70.0 B` robots & `1,024 B H100e`). Every 2040 stock delta below compares identical Plan A endpoints (`70.0 B` robots).

---

## 1. Executive Summary — What Changed Overall (Old Phase 0 vs. All-Changes New Phase 4/5)

| Headline Indicator (1 Jan 2040 or 2025–2040 Cumul.) | Phase 0 Baseline (`200k`) | New Final (`R1`–`R9`, `N=500`) | Change (New vs. Old) | Primary Root Cause |
|---|---:|---:|---:|---|
| **Tracked chemical elements (Robots / Combined)** | 22 / 23 | **38 / 38** (+16 new) | **+73 % / +65 %** | **R4** harmonization (`C_graphite, Zn, Cr, P, Mo, Si_met, Si_11N, Ba, Sb, Br, V` + DC `Re, Ru, Pt, Ge, Sr`) |
| **Separate D3 upstream primary layer** | *(not modeled = 0)* | **`Si_11N`, `Ga`, `In`** (+ DC `Ge, Ru, Pt`) | **Newly exposed** | **R4/R8** wafer/EPI primary multipliers (`10× Si_11N`, `6.5–7.9× Ga`, `6.5× In`) kept off in-product mass |
| **2040 Battery pack stock (Robots)** | `213.49 B` packs | **`101.72 B`** `[85.6–124.2 B]` | **−52.4 % (`0.48×`)** | **R5** Little's Law active continuous-swap replaces discontinuous `ceil(24/T_run)` 24 h stockpile |
| **2040 EoL collected units (Robots / Joints / Packs)** | `0 / 0 / 0` (none) | **`0.24 B / 4.15 B / 30.28 B / yr`** | **NEW (`E46.1`)** | **R6** B2B (`20/70/95 %`) & dispersed (`12/39/65 %`) EoL collection + net-vs-gross USGS reserve checks |
| **2040 Robot Magnesium (`Mg`) stock & 95 % CI** | `108.3 Mt` (held `12 %`; `14.4×` CI) | **`44.6 Mt`** (held **`100 %`**; **`2.2×` CI**) | **−58.8 %** (CI `6.6×` sharper) | **R1** correlated Dirichlet fleet mix eliminates 1-robot cloning + **R4** unlocks Mg in Al 6061/7075 |
| **2040 Robot Titanium (`Ti`) 95 % CI span** | `876 kt` (`412–141,000 kt`: **`342×` CI!**) | **`1,276 kt`** (`691–5,179 kt`: **`7.5×` CI**) | **CI `46×` sharper** | **R1** hierarchical Dirichlet fleet mix eliminates single-Ti-robot fleet cloning blowup |
| **2040 Robot Dysprosium (`Dy`) / Terbium (`Tb`)** | `5,755 kt` / `245 kt` | **`2,500 kt` / `881 kt`** | **−56.6 % / +259 %** | **R2** native Bulk-vs-GBD NdFeB (`30–85 %` GBD) cuts HREE `Dy` and models modern `Tb` doping |
| **2040 Robot `Li` / `Co` / `Ni` stock** | `21.5 / 17.6 / 174.7 Mt` | **`12.4 / 11.8 / 97.5 Mt`** | **−42 % / −33 % / −44 %** | **R5** active-swap pack cut + **R2** fixed NdFeB Co (`1.5–5.5 %`) + **R3** modern NMC/LFP chemistry mix |
| **2040 Robot `Al` / `Cu` stock** | `2,549 / 278.6 Mt` | **`2,409 / 248.9 Mt`** | **−5.5 % / −10.7 %** | **R1** fleet weighting + **R5** cohort vintage lightweighting (`25–80 %` roadmap) + active swap |
| **2040 Robot `Sn` / `Au` / `Ag` / `Pd` stock** | `406 / 5.2 / 46.8 / 2.1 kt` | **`2,889 / 31.4 / 124.6 / 5.7 kt`** | **`+612 / +505 / +166 / +177 %`** | **R2** `RAWCLICMaterials` realistic robot/power PCBs (`0.5–1.5 g/cm²`) + **R3** true `28–40` actuator drivers |
| **2040 New Robot CRMs (`C_graphite`, `Zn`, `Cr`, `P`, `Si_11N`)** | `0` (dropped) | **`97.8 / 73.3 / 10.1 / 2.28 / 0.30 Mt`** | **Newly exposed** | **R4** battery anodes (`C_graphite`), LFP cathodes (`P`), alloys (`Zn, Cr, Mo, V`), compute dies (`Si_11N`) |
| **Combined Scen. C 2040 `Cu` (Headline Total w/ D2)** | `554.0 Mt` (`641 Mt` unaligned) | **`448.7 Mt`** (`182` DC + `16.8` D2 + `249` Rob) | **−19.0 %** | Option 1 (`SHIFT = 0`) + DC `−32 %` Cu + D2 Campus Power (`+16.8 Mt`) + Robot R1–R5 |
| **Combined Scen. C 2040 `Pb` stock** | `211.3 Mt` (`279 Mt` unaligned) | **`4.00 Mt`** (`3.81` DC + `0.15` Rob) | **−98.1 %** | DC `TechTransitions` VRLA→ORv3 BBU phase-out eliminates legacy lead stockpile |
| **Combined Scen. C 2040 `Re` (D2 Campus Power)** | *(not modeled = 0)* | **`4.02 kt`** (`779 t/yr` = **`963 %`** world prod.) | **Newly exposed** | **R8** strict `copy_data_center_draws.py` preserves all 88 D2 Campus Power columns (`100 %` gas turbines) |
| **DC–Robot macro growth coupling (`05`, `R7`)** | `ρ = 0.00` (independent) | **`ρ = +0.56` (`A +0.56, B +0.57, C +0.55`)** | **Positive coupling** | Marginal-preserving mixture Gaussian copula (`ρ ~ Tri(0.30, 0.60, 0.85)`) |
| **Combined Scen. C Reserve Relief (`E46.1` EoL)** | *(gross = stock only)* | **`Ni 1.47× → 1.08×`**, **`Li 0.73× → 0.53×`** | **−34 pp Ni / −6 pp Li crossings** | **R6** EoL collection reduces net cumulative primary reserve depletion across battery & alloy metals |
| **Automated verification & FigureTests (`v0.8.0`)** | 708 legacy tests; `S25` `4.6 pt` | **100 % unit/schema + `0` FigureTests faults** | **A4 printed `≥ 9.0 pt`** | Paginated A4 landscape KDE pages + strict zero-NDA audit (`0` hits) + `200k` RAM `≤ 2.70 GB` |

---

## 2. Step-by-Step Phase Walkthrough (`Phase 0 → Phase 2 → Phase 3 → Phase 4 → Phase 5`)

### 2.1 Phase 1 & Phase 2 — Primary Evidence Gate, Local `RAWCLICMaterials` & Workbook Overhaul (`00`–`01`)

Before editing any model file, **Phase 1** visually inspected Tier-1 primary PDFs (`Huabao Securities` Tables 3 & 5, `NVIDIA AGX Orin DS-10662-001 v1.5`, `Harmonic Drive CSG-2A-LW`, `TQ RoboDrive ILM`, `Kunwei HRS`), conducted a targeted 2025–2026 humanoid market sweep (Counterpoint/IDC top-5 `85–86 %` share, Unitree/Agibot/Figure/Tesla/Boston Dynamics updates), verified primary replacements for all three unsound `1zzq` stock-flow inputs, audited all **114 register-vs-parts mass discrepancies**, and captured the untouched **`200,000`-draw Phase 0 baseline**.

**Phase 2** backed up every untouched workbook to `data/researched/backups_2026-12-10_pre_phase2/` and implemented the public data foundation (`0` iCloud paths, `0` NDA rows):

- **Self-contained local reference tables (`R2`, `R4`, `R8`):** Created `data/researched/rawclic_materials_local.xlsx` (7 public sheets distilled from all six Dec 2026 `RAWCLICMaterials` workbooks: `PCBArchetypes`, `PCBElectronics`, `SensorMappings`, `PermanentMagnets`, `AlloyGrades`, `CableTypes`, `UpstreamMultipliers`), `data/raw/element_reference.xlsx` (all 38 elements with 2025 USGS/JRC/DOE production & reserves, fixing `V` reserves = `21 Mt`), and local `data/raw/MCS2026_Commodities_Data.csv`.
- **Register & Parts Reconciliation (`R1`, `R3`):** Reconciled all **114 mass discrepancies** in `humanoid_register.xlsx` and the six `parts_taken_apart.xlsx` workbooks; tagged `commercial` / `production-intent` / `prototype` / `excluded` tiers (excluding tethered lab rigs like `IHMC Nadia` and retired hydraulic `Atlas HD` from 2025–2040 fleet averages, enforcing `≥ 15 kg` floor and downweighting `> 200 kg` wheeled kiosks); entered flagship batteries (**Figure 03 `2.3 kWh`** + steel/Al housing, **Tesla Optimus `2.3 kWh`**, **Boston Dynamics Atlas `1.3 kWh` `70×21700`**) and lifted the outdated `14.67 Wh/kg` default; corrected **UBTECH Walker S2** to modern `160–185 Wh/kg` LFP; added **3 actuator architectures** (Planetary QDD, Harmonic `CSG-2A-LW` with `EN-GJS-500` ductile iron & `4340` flexspline, Linear Roller-Screw `Optimus 14`), discrete electromagnetic holding brakes (`1.8–2.6×`), dexterous hands (`2×6` coreless/slotless + tendons), true template actuator counts (`28–40` replacing `j.count = 12`), and verified sensor/compute weights (`231 g` AGX TTP, `265 g` Hesai JT128 LiDAR, `133 g` Orbbec depth cam, `120 g` 6-axis F/T, `Mg/CF` frames).
- **Recipes & Schema Validation (`R4`):** Fixed `17-4PH` stainless (`Cr 15–17 %, Ni 3–5 %, Cu 3–5 %, Nb 0.15–0.45 %`), corrected NMC electrolyte (`11–14 %`) & foil bounds, added `Mid-Ni NMC 622`, `NCMA`, and modern `LFP`, separated cell-can steel (`B9`, LFP active `Ni = Mn = 0`), added compute/sensor `Si_11N` BOM, and expanded `01_schemas.py` with register-vs-parts mass and 38-element checks (**53 / 53** `01_schemas.py` pages passing `FigureTests v0.8.0` with `0` faults).

![Phase 2 Workbook, Register & Fleet-Design Foundation](./impact_figures/fig01_phase2_workbooks_and_register.png)

---

### 2.2 Phase 3 — Unified MC Engine, `RAWCLICMaterials` Composition & Hierarchical Fleet Model (`src/`, `02`–`03`)

Phase 3 introduced two clean, independently tested core modules — [`src/mc_engine.py`](file:///Users/rm/Documents/GitHub/RAWCLICHumanoidRobots/src/mc_engine.py) (`SeedSequence` streams, `skewed_triangular_draw` with exact `log_triangular` for `hi/lo ≥ 10`, `iman_conover_correlate`, `rearrange_simplex`, smooth Weibull survival, coupled retirement, AR(1) growth, symmetric logistic-normal AR(1) simplex, Spearman/PRCC) and [`src/material_models.py`](file:///Users/rm/Documents/GitHub/RAWCLICHumanoidRobots/src/material_models.py) — and completely overhauled `02_composition.py` and `03_comparison.py`:

- **Two-Level Hierarchical Fleet Model (`R1`):** Stages `02` and `03` retain full single-robot heterogeneity (one robot drawn per run for teardown comparisons), while Stage `02` simultaneously computes **global-epistemic correlated Dirichlet fleet-average arrays** (`fleet_taken_apart.npy`, `fleet_pack_kwh.npy`, `fleet_chemistry_share.npy`, `fleet_upstream.npy`; concentration `α = 10` calibrated to Counterpoint/IDC `N_eff ≈ 6–15` oligopolistic market leaders). This eliminates the Phase 0 cloning pathology where drawing one magnesium- or titanium-frame robot cloned it across 70 billion units (`Mg` 2040 CI compressed from `14.4×` to **`2.2×`**; `Ti` CI compressed from **`341.8×`** to **`7.5×`**!).
- **Native `RAWCLICMaterials` & Deduplication (`R2`):** Replaced legacy vehicle-electronics PCBs (`~6 wt%` metals) with Tier-aware `PCBElectronics` mixtures (`automotiveECU`, `ADASDomain`/`laptopMotherboard`, `DCDC`/`VFD`, `PCBWithSensors`), archetype areal mass (`0.35–1.50 g/cm²`) coupled to copper wt% via Iman–Conover ($\rho = +0.75$), and explicit `E51` electrolytic-capacitor & `E38` `BaTiO₃` deduplication; decoupled robot `Ta` from `RAWCLICDataCenters` (`B5`). Replaced the external traction-motor subprocess (`B6` + `seed + 7919` bug) with native `H/SH/UH/EH` Bulk-vs-GBD NdFeB (`Tri(30 %, 60 %, 85 %)` GBD, `78/22 PrNd`, `1.5–5.5 % Co`).
- **Critical Bug Fixes (`B7`, `B8`, `B9`, `B10`):** Fixed actuator-driver & capacitor scaling (`28–40` joints instead of `12`), small-joint `board_area['small']` scaling (`0 %` negative `Unitree R1` head structures), coherent mass-budget simplex (**`0.0 %` negative frames** across all 6 types), per-recipe `mode_wh_per_kg`, and exported `sensitivity_summary.csv` (Spearman $\rho$ & PRCC).

![Phase 3 Per-Robot Validation & R1 Cloning CI Compression](./impact_figures/fig02_phase3_single_robot_vs_fleet.png)

![Phase 3 RAWCLICMaterials Magnet/PCB Shifts & Newly Unlocked Elements](./impact_figures/fig03_phase3_materials_gb_pcb_alloys.png)

#### Phase 0 vs. Phase 3 Per-Robot Composition Summary (Type 3 Industrial — Dominant `~42 %` Fleet Segment)

| Element / Metric (Type 3 Robot) | Phase 0 Single (`200k`) | Phase 3 Single (`02–03`) | Phase 3 Fleet Mix (`→ 04`) | Fleet vs. Phase 0 | Primary Physical Driver |
|---|---:|---:|---:|---:|---|
| **Robot Total Mass (`kg`)** | `75.0` | **`75.0`** | **`75.4`** | `+0.5 %` | Register-reconciled mass preserved (`0 %` negative frames) |
| **Battery Pack Energy (`kWh`)** | `0.96` | **`1.35`** | **`1.38`** | **`+44 %`** | R3 flagship `2.3 kWh` packs & lifted modern default Wh/kg |
| **`Al` (`kg`)** | `34.90` | **`33.24`** | **`46.23`** | `+32.5 %` | R1 commercial weighting (`>200 kg` downweighted, active B2B) |
| **`Cu` (`kg`)** | `3.14` | **`3.51`** | **`3.53`** | **`+12.3 %`** | R3 28–40 drivers/harnesses + flagship pack tabs (approaching CRU `4–8 kg`) |
| **`Li` (`g`)** | `114.1` | **`138.8`** | **`140.0`** | **`+22.8 %`** | R3 flagship battery lift (`1.38 kWh` vs `0.96 kWh`) |
| **`Co` (`g`)** | `157.8` | **`158.3`** | **`154.7`** | `−2.0 %` | R2 NdFeB Co cut (`−55 %`) offsets larger NMC/NCMA battery packs |
| **`Nd` / `Pr` (`g`)** | `395.8 / 74.0` | **`328.5 / 91.3`** | **`342.4 / 95.9`** | **`−13.5 % / +29.5 %`** | R2 commercial `78/22` PrNd didymium ratio |
| **`Dy` / `Tb` (`g`)** | `83.8 / 2.98` | **`35.1 / 12.3`** | **`39.9 / 14.2`** | **`−52.3 % / +378 %`** | R2 Bulk-vs-GBD (`30–85 %` GBD cuts Dy, unlocks Tb doping) |
| **`Mg` (`g`)** | `28,850` *(in 12 %)* | **`486`** *(in 100 %)* | **`688`** *(in 100 %)* | **Cloning fixed** | R4 unlocks `1–2.5 %` Mg in Al 6061/7075 (`100 %` of draws) + Mg frames |
| **`Sn` / `Au` / `Ag` / `Pd` (`g`)** | `5.4 / 0.07 / 0.64 / 0.028` | **`41.4 / 0.45 / 1.76 / 0.079`** | **`42.6 / 0.46 / 1.89 / 0.083`** | **`+684 / +545 / +193 / +192 %`** | R2 `RAWCLICMaterials` Tier PCBs + R3 fixed actuator driver counts |
| **`C_graphite` / `Zn` / `Cr` / `P` (`g`)** | `0` *(dropped)* | **`1,134 / 828 / 158 / 20.6`** | **`1,108 / 1,117 / 162 / 25.8`** | **NEW (R4)** | Anodes, galvanized/die-cast alloys, stainless & LFP cathodes |
| **`Si_11N` in-prod / D3 upstr. (`g`)** | `0` *(missing)* | **`4.28 / 42.7`** | **`4.29 / 42.9`** | **NEW (R4)** | Jetson AGX/FSD SoCs & CMOS dies + `10×` wafer-to-die upstream |

---

### 2.3 Phase 4 — Stage `04` Dynamics, Active Swap, Lifetimes, Circularity & Stage `05` Macro-Coupled Scopes

Phase 4 completely overhauled [`04_stock_and_flow.py`](file:///Users/rm/Documents/GitHub/RAWCLICHumanoidRobots/04_stock_and_flow.py), [`tools/copy_data_center_draws.py`](file:///Users/rm/Documents/GitHub/RAWCLICHumanoidRobots/tools/copy_data_center_draws.py), and [`05_combined_stock_and_flow.py`](file:///Users/rm/Documents/GitHub/RAWCLICHumanoidRobots/05_combined_stock_and_flow.py):

- **Physical Active Continuous-Swap Battery Sizing & `2025→2040` Evolution (`R5`):** Replaced the discontinuous `ceil(24/T_run)` 24-hour stockpile (and unsourced `1zzq` `2 h` press assumption) with coupled runtime $T_{\mathrm{run}} = E_{\mathrm{pack}}(\text{Stage 02}) / P_{\mathrm{avg}}(\text{type})$, type-specific MC duty hours (`T1..T6`), Little's Law active swap $(1 + t_{\mathrm{charge}}/T_{\mathrm{run}})\times\text{buffer}$ (reverting to `1.0` pack when a single charge covers the shift with sufficient idle recharge time), and exact daily pack cycle rate $H_{\mathrm{duty}} / (T_{\mathrm{run}}\cdot n_{\mathrm{packs}})$. Added physically consistent stochastic `2025→2040` cell specific energy (`250 → Tri(320, 420, 550) Wh/kg`, extending runtime without mass double-counting) and exact cohort-vintage Body lightweighting (`Tri(0.25, 0.50, 0.80)` of workbook cuts, mass conservation `< 1e-11`). **Result:** 2040 active battery pack stock falls **`−52.4 %`** (`213.49 B → 101.72 B` packs), pulling global robot `Li` (`−42.2 %`), `Co` (`−32.9 %`), and `Ni` (`−44.2 %`) down sharply despite larger per-robot flagship packs!
- **Smooth Weibull Lifetimes, Coupled Retirement & `E46.1` Collection (`R6`):** Replaced triangular lifetimes and independent salvage with smooth Weibull survival ($\beta \sim \text{Tri}(2.5, 3.5, 5.0)$), parent-robot coupled retirement ($S_{\mathrm{eff}} = S_{\mathrm{part}}\cdot S_{\mathrm{robot}}$), primary Nabtesco/CSG ISO-281 joint life (`6k/12k/22k h`, replacing unsourced `30k h`), exact NMC/LFP chemistry mixture survival (`400/800/1500` vs `1500/3000/5000` cycles to `80 % SOH`), and `E46.1` EoL `collected` flows (`B2B 20/70/95 %`, `dispersed 12/39/65 %`), yielding **`30.28 B/yr` collected battery packs**, **`4.15 B/yr` joint sets**, and **`0.24 B/yr` robots** in 2040.
- **Dynamics, Positive Coupling & 3-Layer Stage `05` (`R7`, `R8`):** Added AR(1) `Q_robot` growth uncertainty (saving `macro_shock.npy`), chunk-streamed symmetric logistic-normal AR(1) type-share simplex ($O(1)$ RAM, zero `-0.25` singularity), `SeedSequence` independent streams (eliminating the `[seed, 4]` collision!), pinned `usgs_reference_year = 2025` (fixing `B4`), strict regex DC parser preserving all 88 D2 Campus Power columns & 6 separate D3 Upstream columns, automatic freshness sync inside `05` (strict one-row `00 → 05`), `SHIFT = 0` Option 1 parity, and marginal-preserving Gaussian-copula DC–Robot macro coupling (achieved Spearman $\rho$: **A `+0.563`, B `+0.574`, C `+0.547`**).

![Phase 4 Stage 04 Active-Swap Battery Stock & E46.1 EoL Collection](./impact_figures/fig04_phase4_packs_and_trajectories.png)

![Phase 4 Stage 04 Global Humanoid Robot 2040 Element Stocks Before vs After](./impact_figures/fig05_phase4_stage04_elements_before_after.png)

![Phase 4 Stage 05 Combined 3-Layer Scopes & Separate D3 Upstream Bottlenecks](./impact_figures/fig06_phase4_stage05_combined_scopes_and_coupling.png)

---

## 3. Complete Final Synthesis — Old Baseline (Phase 0) vs. All-Changes New Across Scenarios A, B & C

### 3.1 Combined AI 2040 Headline Matrix (1 Jan 2040 In-Use Stock, `kt`, Medians; New Includes D2 Campus Power)

| Element | Scen. A Old | Scen. A New | Δ A | Scen. B Old | Scen. B New | Δ B | Scen. C Old | Scen. C New (`DC_in / D2 / Rob`) | Δ C |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| **`Al`** | `5,625,160` | **`7,750,920`** | `+38 %` | `3,307,190` | **`3,569,420`** | `+8 %` | `2,636,440` | **`2,534,680`** (`114k / 11k / 2,409k`) | `−4 %` |
| **`Cu`** | `10,184,100` | **`8,624,830`** | **`−15 %`** | `2,589,640` | **`2,079,830`** | **`−20 %`** | `554,041` | **`448,708`** (`182k / 16.8k / 249k`) | **`−19 %`** |
| **`C_graphite`** | `0` | **`484,880`** | **NEW** | `0` | **`192,760`** | **NEW** | `0` | **`107,970`** (`2.1k / 8.1k / 97.8k`) | **NEW** |
| **`Ni`** | `275,263` | **`271,415`** | `−1 %` | `199,438` | **`133,091`** | **`−33 %`** | `177,579` | **`101,526`** (`3.1k / 0.7k / 97.5k`) | **`−43 %`** |
| **`Mg`** | `108,315` | **`44,606`** | **`−59 %`** | `108,315` | **`44,606`** | **`−59 %`** | `108,315` | **`44,606`** (`0 / 0 / 44.6k`) | **`−59 %`** |
| **`Nd`** | `29,829` | **`25,417`** | **`−15 %`** | `26,629` | **`22,540`** | **`−15 %`** | `26,447` | **`22,277`** (`38 / 0 / 22.2k`) | **`−16 %`** |
| **`Cr`** | `0` | **`201,216`** | **NEW** | `0` | **`49,334`** | **NEW** | `0` | **`14,356`** (`3.9k / 0.4k / 10.1k`) | **NEW** |
| **`Li`** | `59,500` | **`50,562`** | **`−15 %`** | `31,361` | **`21,841`** | **`−30 %`** | `22,597` | **`13,401`** (`240 / 754 / 12.4k`) | **`−41 %`** |
| **`Co`** | `45,019` | **`27,470`** | **`−39 %`** | `24,857` | **`15,594`** | **`−37 %`** | `18,484` | **`12,254`** (`237 / 165 / 11.8k`) | **`−34 %`** |
| **`Pr`** | `5,023` | **`7,156`** | `+42 %` | `4,970` | **`6,353`** | `+28 %` | `4,967` | **`6,258`** (`10.4 / 0 / 6,248`) | `+26 %` |
| **`P`** | `0` | **`132,586`** | **NEW** | `0` | **`33,540`** | **NEW** | `0` | **`5,929`** (`359 / 2,980 / 2,285`) | **NEW** |
| **`Pb`** | `7,184,040` | **`151,022`** | **`−98 %`** | `1,806,220` | **`36,430`** | **`−98 %`** | `211,268` | **`4,004`** (`3,808 / 0 / 149`) | **`−98 %`** |
| **`Sn`** | `115,352` | **`35,079`** | **`−70 %`** | `27,713` | **`6,201`** | **`−78 %`** | `3,614` | **`3,251`** (`345 / 0 / 2,889`) | `−10 %` |
| **`Dy`** | `5,754` | **`2,703`** | **`−53 %`** | `5,754` | **`2,534`** | **`−56 %`** | `5,754` | **`2,503`** (`3.1 / 0 / 2,500`) | **`−57 %`** |
| **`Ti`** | `876` | **`3,344`** | `+282 %` | `876` | **`1,447`** | `+65 %` | `876` | **`1,296`** (`17.9 / 0 / 1,276`) | `+48 %` |
| **`Tb`** | `245` | **`917`** | **`+274 %`** | `245` | **`887`** | **`+262 %`** | `245` | **`881`** (`0.6 / 0 / 881`) | **`+260 %`** |
| **`Si_11N`** *(in-prod)* | `0` | **`2,656`** | **NEW** | `0` | **`461`** | **NEW** | `0` | **`321`** (`16.6 / 0 / 303`) | **NEW** |
| **`Ga`** *(in-prod)* | `60.6` | **`267.0`** | `+340 %` | `55.4` | **`266.5`** | `+381 %` | `55.1` | **`266.4`** (`0.01 / 0 / 266`) | `+383 %` |
| **`Ag`** | `2,061` | **`2,049`** | `−1 %` | `274.6` | **`335.1`** | `+22 %` | `74.9` | **`146.3`** (`22.5 / 0 / 124.6`) | `+95 %` |
| **`Au`** | `592.8` | **`420.1`** | **`−29 %`** | `55.0` | **`61.5`** | `+12 %` | `11.3` | **`34.5`** (`3.2 / 0 / 31.4`) | `+206 %` |
| **`Ta`** | `666.4` | **`932.2`** | `+40 %` | `88.5` | **`87.9`** | `−1 %` | `23.9` | **`30.7`** (`6.4 / 0 / 23.9`) | `+28 %` |
| **`Pd`** | `52.5` | **`39.3`** | **`−25 %`** | `10.5` | **`8.4`** | **`−20 %`** | `3.1` | **`6.0`** (`0.28 / 0 / 5.71`) | `+95 %` |
| **`Re`** *(D2 turbines)* | `0` | **`152.4`** | **NEW** | `0` | **`35.8`** | **NEW** | `0` | **`4.02`** (`0 / 4.02 / 0`) | **NEW** |
| **`In`** *(in-prod)* | `0.87` | **`1.38`** | `+58 %` | `0.87` | **`0.80`** | `−8 %` | `0.87` | **`0.77`** (`0.004 / 0 / 0.76`) | `−12 %` |

### 3.2 USGS 2025 Reserve Circularity Relief & Stage `04` PRCC Uncertainty Attribution

![Final Synthesis: Combined Reserve Circularity Relief & Global PRCC Sensitivity Attribution](./impact_figures/fig07_final_old_vs_new_reserves_and_prcc.png)

- **EoL Circularity Relief (`E46.1`, Combined Scenario C, 2025–2040):** Modeling realistic B2B (`20/70/95 %`) and dispersed (`12/39/65 %`) collection cuts cumulative net primary demand substantially below gross inflows — lowering **`Ni`** reserve crossings from `98.8 %` to **`65.2 %`** of runs (`1.47× → 1.08×`), eliminating **`Li`** (`6.0 % → 0.0 %`, `0.73× → 0.53×`) and **`C_graphite`** (`3.6 % → 0.0 %`, `0.70× → 0.50×`) reserve crossings, and trimming **`Co`** (`1.70× → 1.34×`) and **`Nd`** (`2.33× → 2.14×`). Meanwhile, annual supply pressure remains extreme for **`Tb` (`1,617×` 2025 prod., crossing 2032)**, **`Dy` (`828×`, 2033)**, **`Nd` (`273×`, 2034)**, **`Si_11N` D3 upstream (`1,810 kt/yr` ≈ `40×` current 45 kt EG-Si)**, **`Ga` D3 upstream (`11.0 kt/yr` ≈ `12×`)**, and **`Re` D2 Campus Power (`9.6×`, 2033)**.
- **Global Sensitivity Attribution (`sensitivity_summary.csv`):** In Stage `04`, 2040 battery pack stock is governed by `charge_time_hours` (**PRCC `+0.93`**), `macro_ar1_shock` (**`+0.91`**), `pack_buffer_factor` (**`+0.79`**), and `battery_wh_per_kg_2040` (**`−0.59`**); cumulative `Li` inflow by `operating_power_type3` (**`+0.66`**), `battery_replaced_below` (**`+0.62`**), `pack_lifetime_factor` (**`−0.61`**), and `battery_wh_per_kg_2040` (**`−0.60`**); cumulative `Nd` by `macro_ar1_shock` (**`+0.56`**) and `joint_lifetime_factor` (**`−0.34`**); and cumulative `Al` by `macro_ar1_shock` (**`+0.62`**) and `lightweighting_realization` (**`−0.27`**).

---

## 4. Phase 5 Verification, SI Artwork & Figure Index

- **SI Artwork Fixes (`R9`):** Fixed `SI_B-1_one_humanoid_robot.png` (Figure S15: LCD `"1.234 kg"` → `"0.525 kg"` first-hand G1 teardown; `"kg of 22 elements"` → `"kg of 38 elements"`), fixed `SI_B-2_stock_and_flow_of_humanoid_robots.png` (Figure S16: both `"Ai"` badges → `"Al"`, Option 1 dating, `6,000–22,000 h` ISO-281, `EoL collected`), and regenerated crisp 300-dpi vector flowcharts `SI_F-3` (Figure S17) and `SI_F-4` (Figure S22: `"Table S15"`, direct arrow to Box 6, `≥ 11.1 pt` titles, `≥ 9.0 pt` body at 190 mm printed width).
- **200,000-Draw Memory Scaling:** Measured via `/usr/bin/time -l` at `2k / 5k / 20k` draws with `×1.5` safety margin against the `8.59 GB` budget: Stage `04` = **`2.27 GB`** ($O(1)$ RAM) and Stage `05` = **`2.70 GB`** (**3.2–3.8× headroom**).
- **Zero-NDA & Production Integrity:** `0` NDA or iCloud hits across all Python and Excel files in `RAWCLICHumanoidRobots`; production `data/` and `figures/` untouched.

| Figure File (`documentation/claude/impact_figures/`) | What It Shows |
|---|---|
| [`fig01_phase2_workbooks_and_register.png`](./impact_figures/fig01_phase2_workbooks_and_register.png) | Phase 2–3 R1 fleet pool vs. oligopolistic $N_{\text{eff}}$ & R3 flagship battery energy lift (`2.6–2.7×`) |
| [`fig02_phase3_single_robot_vs_fleet.png`](./impact_figures/fig02_phase3_single_robot_vs_fleet.png) | Phase 3 per-robot Copper vs. CRU `4–8 kg` band & R1 cloning fix (`Ti` `342× → 7.5×`, `Mg` `14.4× → 2.2×` CI) |
| [`fig03_phase3_materials_gb_pcb_alloys.png`](./impact_figures/fig03_phase3_materials_gb_pcb_alloys.png) | Phase 3 Type 3 magnet (GBD/PrNd) & `RAWCLICMaterials` PCB shifts + 11 newly unlocked R4 elements & D3 `Si_11N` |
| [`fig04_phase4_packs_and_trajectories.png`](./impact_figures/fig04_phase4_packs_and_trajectories.png) | Phase 4 R5 Little's Law active-swap battery pack trajectory (`0.48×`) & 2040 unit turnover with `E46.1` EoL collection |
| [`fig05_phase4_stage04_elements_before_after.png`](./impact_figures/fig05_phase4_stage04_elements_before_after.png) | Phase 4 Stage `04` global 2040 humanoid robot stocks: Phase 0 vs. Phase 4 (`95 %` CIs) + 11 newly unlocked elements |
| [`fig06_phase4_stage05_combined_scopes_and_coupling.png`](./impact_figures/fig06_phase4_stage05_combined_scopes_and_coupling.png) | Phase 4 Stage `05` Scenario C 3-layer scope split (`DC Inside` + `D2 Campus` + `Robots`) & separate D3 upstream bottlenecks |
| [`fig07_final_old_vs_new_reserves_and_prcc.png`](./impact_figures/fig07_final_old_vs_new_reserves_and_prcc.png) | Final synthesis: Combined Scenario C gross vs. net-after-EoL USGS reserve pressure & Stage `04` PRCC attribution |
