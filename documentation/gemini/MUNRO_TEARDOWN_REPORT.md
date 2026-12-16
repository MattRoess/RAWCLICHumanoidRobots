# Munro Live Humanoid Teardown Series (5 Videos) & `RAWCLICHumanoidRobots` Dataset Modifications

**Date:** 2026-12-16  
**Repository:** `RAWCLICHumanoidRobots` (PUBLIC — 100 % public sources, zero NDA data)  
**Companion PDF (with embedded 1080p evidence stills):** [MUNRO_TEARDOWN_REPORT.pdf](MUNRO_TEARDOWN_REPORT.pdf)  
**Evidence & Verification Logs:** [EVIDENCE.md (`E54`)](../claude/EVIDENCE.md) · [VERIFICATION.md (`V251`)](../claude/VERIFICATION.md)

---

## 1. Executive Summary

All five Munro Live YouTube teardown episodes covering the **Unitree G1 humanoid robot** (4 episodes) and the **Inspire RH56DFQ dexterous robotic hand** (1 episode) were downloaded locally, watched end-to-end, and audited frame-by-frame via 35 lossless 1080p stills. All verified primary-source facts have been integrated into the Python workbook builders, all 6 robot-type `parts_taken_apart.xlsx` workbooks have been regenerated, and Option **A1** (per-robot zero driver electrolytic override on Unitree G1 / G1+) has been implemented in `01_schemas.py` and `02_composition.py`.

**Two headline fleet-wide corrections (all 6 robot types):**
1. **Rare-Earth Elements (`Nd, Pr, Dy, Tb`) & Boron (`B`) drop −35 % to −37 % across every robot type.** First-hand inspection of the weighed `42.9 g` Unitree G1 motor rotor (`E2026-M3`, `E2026-M5`) proved that 16 surface-mounted NdFeB arc magnets are permanently bonded onto a thick solid machined low-carbon steel back-iron ring with an integral 6-hole flange (`~46 %` NdFeB / `~54 %` steel by geometry). Replacing `0.45 / 0.90 / 1.00` with `0.25 / 0.50 / 0.75` removes a systematic `~36 %` overestimation of global rare-earth demand and shifts that mass into `Steel 1010`.
2. **Barium (`Ba`) & Titanium (`Ti`) from `BaTiO3` MLCC capacitors rise +28 % to +32 % across all 6 robot types.** Both sides of the weighed `12.8 g` Unitree G1 small-joint driver board (`711A_MDRV_V1.2`) carry **34 large DC-bus SMD MLCCs** (`14` power side + `20` logic-side ring) and **zero** aluminum electrolytic cans, expanding the shared driver-board MLCC count from `8 / 16 / 24` to `8 / 20 / 36`.

**Four additional targeted corrections implemented & verified:**
- **Type 2 Dexterous Hand Metallurgy (`E2026-M4`):** Fixed non-magnetic austenitic `Stainless steel 316L` (`mode 45 %`) assigned to coreless motor housings; outer sleeves must be ferromagnetic low-carbon `Steel 1010` to close the magnetic flux path, restricting `316L` to braided tendons (`0.04 / 0.08 / 0.12`) and removing `~278 g` of phantom `316L` (`~47 g Cr`, `~31 g Ni`, `~6 g Mo`) per Tesla Optimus Gen 3.
- **Unitree G1 / G1+ Battery Pack (`E2026-M2`):** Replaced 50/50 `Aluminium alloys or Plastics` with 100 % injection-molded ABS plastic (`zero` Al housing) + 16 steel screws & 2 springs, and expanded internal BMS PCB area from `30 / 60 / 96 cm²` to `120 / 160 / 200 cm²` across the 4 internal pack PCBs.
- **Unitree G1 / G1+ DC-Bus Capacitor Buffer Boards (`E2026-M5`):** Replaced the single estimated 4-board row with exact split leg buffer boards (`2` circular thigh boards × `8` cans + `2` rectangular lower-leg boards × `6` cans = `28` cans in the legs) + `2` arm-end boards.
- **Option A1 Implemented (`01_schemas.py`, `02_composition.py`):** Per-robot override setting `Large capacitors on a joint driver board = 0` on Unitree G1 / G1+, eliminating double-counting on G1's 23 ceramic-only driver boards while keeping fleet-wide `0 / 2 / 4` on all other robots.

---

## 2. Primary Video Corpus (`E2026-M1` to `E2026-M5`)

| Code | Episode Title | Date | Runtime | Public URL & Key Hardware Scope |
|---|---|---:|---:|---|
| `E2026-M1` | *Unitree G1 Humanoid Robot Teardown: Engineering, Cost & Manufacturing* | 2026-12-14 | `16:31` | https://youtu.be/lsDeOf2Cbho — CNC wrought billet vs cast Al, `~2,000` fasteners, Al stage-2 carrier, polymer torso shell |
| `E2026-M2` | *Unitree G1 Battery Pack Teardown: What's Inside?* | 2026-11-13 | `12:01` | https://youtu.be/hnQVVKhJICA — `BT2-36` nameplate (`46.8 V`, `9 Ah`, `421.2 Wh`), `39× Murata US18650VTC6`, 100 % ABS housing, 4 internal PCBs (`~160 cm²`), solid-state MOSFET BMS |
| `E2026-M3` | *Unitree G1 Actuator Teardown: How This Humanoid Robot Moves* | 2026-09-11 | `26:29` | https://youtu.be/CSJydnLzBAo — 16 NdFeB arcs on solid steel back-iron ring (`~46 %` NdFeB), stator + winding NTC, `7.77:1` planetary, `711A_MDRV_V1.2` (`34` SMD MLCCs, `0` electrolytics), `~200k`-cycle hollow-shaft harness fatigue |
| `E2026-M4` | *Inside the Inspire RH56DFQ Robotic Hand \| Complete Teardown* | 2026-07-28 | `20:03` | https://youtu.be/nhOiGu9qqzY — CNC Al palm/actuators, 6 coreless Cu-basket motors with ferromagnetic carbon-steel flux sleeve & inner NdFeB cylinder, 36-tooth PEEK/POM micro ring gear, steel lead screw, 6 rigid-flex strip PCBs |
| `E2026-M5` | *Unitree G1 Humanoid Robot Teardown* (with Schaeffler & Scott Walter) | 2026-07-08 | `38:46` | https://youtu.be/OXuqGuTgXGU — Primary video behind `T3`: `~15:1` planetary, CNC billet Al head/limbs, flattened Cu knee heat pipe, 2 rear-pelvis hip blowers, RSU steel ankle links & open Cardan joint, shin 6-cap & thigh 8-cap buffer boards |

---

## 3. Complete Ledger of Dataset & Code Modifications

**Files modified:**
- [`tools/parts_taken_apart.py`](../../tools/parts_taken_apart.py)
- [`tools/1_compact_research_developer/make_parts_taken_apart.py`](../../tools/1_compact_research_developer/make_parts_taken_apart.py)
- [`01_schemas.py`](../../01_schemas.py) and [`02_composition.py`](../../02_composition.py) (Option **A1**)
- All 6 regenerated `data/researched/[1-6]_*/parts_taken_apart.xlsx` workbooks (git-ignored)
- [`documentation/claude/EVIDENCE.md`](../claude/EVIDENCE.md) (`E54`), [`documentation/claude/VERIFICATION.md`](../claude/VERIFICATION.md) (`V251`), [`tests/test_make_parts_taken_apart.py`](../../tests/test_make_parts_taken_apart.py), [`tests/test_parts_taken_apart.py`](../../tests/test_parts_taken_apart.py)

| Scope | Sheet / Item | Before | After | Primary Source |
|---|---|---|---|---|
| **All 6 types** | `Shares`: `Motor rotor` (`NdFeB magnets`; rem. `Steel 1010`) | `0.45 / 0.90 / 1.00` (`E`) | **`0.25 / 0.50 / 0.75`** (`E`) | `E2026-M3`, `E2026-M5` (`~46 %` NdFeB / `~54 %` steel back-iron) |
| **All 6 types** | `MOTOR_SHARES` (hydraulic motor sub-shares) | Cu `0.22`, El. steel `0.39`, NdFeB `0.25` | Cu `0.22`, El. steel **`0.36`**, NdFeB **`0.14`** | Arithmetic alignment with `50 %` NdFeB / `50 %` `Steel 1010` rotor |
| **Type 2** | `Shares`: `Hand coreless motors and tendons` | Plastics `0.025/0.05/0.075`; rem. `Stainless steel 316L` (`45 %`) | Plastics **`0.03/0.06/0.09`**, `316L` **`0.04/0.08/0.12`** (tendons), rem. **`Steel 1010`** | `E2026-M4` (ferromagnetic flux-return sleeve + polymer micro ring gear) |
| **Type 1 (`G1`, `G1+`)** | `Parts` & `Shares`: Battery housing | `Al or Plastics` (`50/50`) | **`Battery housing (plastic), busbars and wires`** (`Ni 1/3/6 %`, `Cu 5/10/15 %`, `42CrMo4 1/2/3 %`, rem. 100 % ABS) | `E2026-M2` (zero Al; 100 % ABS + 16 screws & 2 springs) |
| **Type 1 (`G1`, `G1+`)** | `Boards`: `Battery management board` | `30 / 60 / 96 cm²` (`E`) | **`120 / 160 / 200 cm²`** (`S, E`) | `E2026-M2` (4 internal pack PCBs) |
| **Type 1 (`G1`, `G1+`)** | `Boards` & `Constants`: Capacitor buffer boards | 1 row: qty `4` (`Legs 2, Arms 2`), shared `2/5/8` | 3 rows: **`thigh`** qty `2` (`8` caps), **`lower leg`** qty `2` (`6` caps), **`arms`** qty `2` (`2/5/8`) | `E2026-M5` (`28` cans in legs) + `T1` slide 38 |
| **Type 1 (`G1`, `G1+`) + `01`/`02`** | `Constants`: `Large capacitors on a joint driver board` (**A1**) | Inherited fleet-wide `0 / 2 / 4` on 23/25 G1 drivers | **`0 / 0 / 0`** (`S`) via per-robot override | `E2026-M3` (MLCC-only driver boards; stops double-counting) |
| **All 6 types** | `Constants`: `Ceramic capacitors in a driver board` | `8 / 16 / 24` (`E`) | **`8 / 20 / 36`** (`E`) | `E2026-M3` (`34` SMD MLCCs on G1, with Katz `8`, moteus `16`, TI `17`) |
| **All 6 types** | `Sources` & provenance rows | `Screws`: `"no source"`; `T3`/`T3k` 2nd-hand | First-hand `E2026-M1`–`E2026-M5` auto-written across confirmed rows | `EVIDENCE.md E54` |

---

## 4. Verified Quantitative Impact Across All 6 Robot Types

Apples-to-apples check via production `02_composition.py` (`5,000` draws/type) vs Dec 15 `200,000`-draw `data/parts_taken_apart/*/summary.csv` baselines (**`0.0 %` negative remainders** across all 6 types):

| Robot Type (Register / Versions) | `Nd` (g) | `Pr` (g) | `Dy` (g) | `Tb` (g) | `B` (g) | `Ba` (g) | `Ti` (g) | `Al` (kg) |
|---|---:|---:|---:|---:|---:|---:|---:|---:|
| **Type 1** Compact (`30 / 31`) | `211.8 → 133.1` (**−37.2 %**) | `59.7 → 37.6` (**−37.0 %**) | `24.3 → 15.5` (**−36.4 %**) | `8.0 → 5.1` (**−35.5 %**) | `10.2 → 6.4` (**−36.9 %**) | `19.5 → 25.0` (**+28.4 %**) | `6.8 → 8.7` (**+28.4 %**) | `12.57 → 12.63` (+0.4 %) |
| **Type 2** AI Research (`96 / 102`) | `298.9 → 189.8` (**−36.5 %**) | `84.2 → 53.4` (**−36.5 %**) | `31.4 → 20.3` (**−35.4 %**) | `11.4 → 7.4` (**−35.0 %**) | `14.2 → 9.0` (**−36.6 %**) | `27.7 → 35.9` (**+29.7 %**) | `9.7 → 12.7` (**+30.3 %**) | `29.84 → 29.66` (−0.6 %) |
| **Type 3** Industrial (`163 / 172`) | `328.7 → 210.3` (**−36.0 %**) | `92.7 → 59.3` (**−36.1 %**) | `34.5 → 21.9` (**−36.4 %**) | `12.6 → 8.2` (**−34.5 %**) | `15.7 → 10.0` (**−36.1 %**) | `30.3 → 39.1` (**+28.8 %**) | `10.6 → 13.6` (**+28.5 %**) | `33.50 → 33.10` (−1.2 %) |
| **Type 4** Service (`124 / 137`) | `251.2 → 159.6` (**−36.5 %**) | `70.8 → 45.3` (**−36.1 %**) | `26.6 → 16.9` (**−36.3 %**) | `9.6 → 6.2` (**−35.3 %**) | `12.0 → 7.6` (**−36.6 %**) | `23.3 → 30.0` (**+28.6 %**) | `8.1 → 10.4` (**+28.7 %**) | `25.27 → 25.47` (+0.8 %) |
| **Type 5** Heavy-Duty (`10 / 14`) | `381.5 → 241.4` (**−36.7 %**) | `107.5 → 68.0` (**−36.7 %**) | `40.0 → 25.3` (**−36.8 %**) | `13.9 → 9.1` (**−34.8 %**) | `18.2 → 11.5` (**−37.0 %**) | `37.7 → 48.3` (**+28.2 %**) | `15.0 → 19.5` (**+30.0 %**) | `28.55 → 28.45` (−0.3 %) |
| **Type 6** Defense (`5 / 8`) | `340.4 → 218.0` (**−36.0 %**) | `96.0 → 61.4` (**−36.1 %**) | `37.3 → 23.9` (**−36.0 %**) | `13.4 → 8.6` (**−35.3 %**) | `16.2 → 10.4` (**−36.1 %**) | `33.3 → 43.8` (**+31.5 %**) | `15.5 → 20.1` (**+29.7 %**) | `35.25 → 35.39` (+0.4 %) |

---

## 5. Verification (`V251`), Deferred Items & Next-Step Pipeline Run Table

- **Verification:** `0` schema faults & `0` encoder faults across all 6 regenerated workbooks; `152 / 152` PASS in `tests/test_make_parts_taken_apart.py`; **`37 / 37` PASS** on targeted builder + composition + A1 rerun (`0.0 g` driver electrolytic `Al` in G1/G1+ joints, 6 external buffer boards active in `cables`, `0.0 %` negative remainders).
- **Deferred (representativeness):** **A2** (`BATTERY_BOARD = 30/60/96 cm²` kept on non-G1 packs — `n = 1` pack evidence and tight headroom on `AgiBot X1` `117 cm²` & `Fourier N1` `136 cm²`); **A3** (`~200k`-cycle hollow-shaft harness fatigue, open Cardan ankle, and future CNC wrought → die-cast `Al-Si` shift logged as critical-review / manuscript sensitivities).
- **Recommended Run Timing:** Conduct the PhD/PostDoc/Professor critical review **first**, fold in any review refinements + `FigureTests v0.12.0` polish, then run **one** final `200,000`-draw production pass of `RAWCLICHumanoidRobots` Stages `01`–`05` (`~52 min`; `RAWCLICDataCenters` `00`–`08` do **not** need to re-run).

| Repository & Stage | Run? | Why | Outputs Written | Est. Time |
|---|---|---|---|---:|
| `RAWCLICHumanoidRobots/00_parameters.py` | **Do not run** | `src/params_schema.py` unchanged. | — | 0 s |
| `RAWCLICHumanoidRobots/01_schemas.py` | **Run** | All 6 `parts_taken_apart.xlsx` + A1 check updated. | `figures/schemas/*.png` (`53`) | ~25 s |
| `RAWCLICHumanoidRobots/02_composition.py` | **Run** | Recomputes 6 types × `200,000` draws (REE `−36 %`, Ba/Ti `+30 %`, A1). | `data/parts_taken_apart/*`, `figures/*` | ~11 min |
| `RAWCLICHumanoidRobots/03_comparison.py` | **Run** | Redraws cross-type comparison from fresh `02` draws. | `figures/comparison/*.png` (`321`) | ~2 min |
| `RAWCLICHumanoidRobots/04_stock_and_flow.py` | **Run** | Propagates updated draws into 2024–2040 stock & flow (`200,000`). | `data/stock_and_flow/*`, `figures/*` | ~22 min |
| `RAWCLICHumanoidRobots/05_combined_stock_and_flow.py` | **Run** | Combines fresh Robot `04` with saved Dec 15 DC `08` draws. | `data/combined_stock_and_flow/*` | ~16 min |
| `RAWCLICDataCenters/00`–`08` (all 9 stages) | **Do not run** | Zero DC inputs or code changed; Dec 15 `200,000`-draw DC outputs are current. | — | 0 s (~12 h saved) |
