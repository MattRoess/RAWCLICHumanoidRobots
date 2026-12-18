# Humanoid robots, part by part: new sources on what the parts are made of

Research report, 2026-12-09. Research only. Nothing in any repository or workbook was changed.

**What was read.** The database was read only, never changed:

- `RAWCLICHumanoidRobots/data/researched/<type>/parts_taken_apart.xlsx`, for six types:
  - `1_compact_research_developer`
  - `2_full_scale_general_purpose_ai_research`
  - `3_industrial_logistics_warehousing`
  - `4_service_healthcare_interaction`
  - `5_heavy_duty_high_performance_hazardous_environment`
  - `6_defense_public_safety`
- its results, `data/consolidated/<type>/summary.csv`;
- `documentation/claude/EVIDENCE.md`.

All of these sit under `/Users/rm/Library/Mobile Documents/com~apple~CloudDocs/Documents/GitHub/`.

**How rows are cited.** Rows are Excel rows (row 1 = header) in type 2's workbook, unless another type is named. These sheets are the same in all six workbooks (checked):

- JointParts;
- MagnetGrades;
- Shares rows 2–6 (the motor);
- the Shares rows of the battery housing.

**Labels.** The database's own labels are W (weighed), S (source) and E (estimate).

Each new value gets a class:

- measured;
- design (a maker's stated value, or a design paper);
- claim (stated without a basis);
- analyst estimate;
- E (my estimate, with its basis written beside it).

"First-hand" means the source is the maker or the author itself. "Second-hand" means it reports someone else.

**Every min / mode / max below is a proposal, not entered.**

## 1. Summary

1. **Batteries: two maker values contradict the database.**
   - Figure AI states 2.3 kWh for Figure 03; the database holds 0.45 / 0.89 / 1.34 kWh (E).
   - Tesla stated 2.3 kWh for Optimus in 2022; the database's mode is 0.76–0.82 kWh (E).
   - Figure's pack housing is stamped steel and die-cast aluminium; the database's housing has no steel.
2. **Atlas:** about 1.3 kWh from 70 cells of the 2170 format (second-hand). This confirms the database's 1.32 kWh, but the database names 46-series cells.
3. **Optimus lacks three kinds of part in the database** (Tesla 2022, and a broker report):
   - 14 strain-wave rotary joints;
   - 14 linear actuators with inverted planetary roller screws;
   - 2 hands of 6 coreless-motor actuators each.
4. **Joint mass fit, 0.0689 kg × torque^0.566:**
   - Confirmed at 110 N·m: NSK/Delta's humanoid joint weighs at most 1.0 kg; the fit gives 0.99 kg.
   - Harmonic joints of 19–70 N·m weigh 1.07–1.40 times the fit.
   - Harmonic joints with a brake weigh 1.8–2.6 times the fit, above its max of 1.5 times.
5. **Strain-wave gears:**
   - Harmonic Drive gives masses by size: component sets 0.06–0.54 kg, housed units 0.32–3.2 kg.
   - A paper names ductile iron, alloy steel or carbon steel for circular splines. Ductile iron is a material the database lacks.
6. **Linear actuators:** 0.34 kg at 750 N, 0.9 kg at 3,900 N (NSK/Delta, ball screw), and 2 kg for a roller-screw knee.
7. **Frameless motors:**
   - Maker data confirm the G1's weighed motor of 154 g.
   - One design paper uses N42SH magnets and a rotor yoke of low-carbon steel.
   - **No source gives the magnet mass of a joint motor.**
8. **Sensors:**
   - 3D LiDAR: 265 g (the database holds no mass);
   - depth camera: up to 133 g (the database's max is 112.5 g);
   - six-axis force sensor: 0.12 kg, with an aluminium or stainless-steel body (the database holds no mass).
9. **Compute:** an AGX module with its thermal plate weighs 280 ± 10 g (Xavier). The database counts about 49 g of board for an AGX Orin module.
10. **Checks against analysts' claims, per robot:**

    | Material | Analysts | Database medians |
    |---|---|---|
    | NdFeB | 2–4.5 kg | 1.0–1.8 kg |
    | NdPr | 0.57–1.3 kg | 0.31–0.55 kg |
    | Copper | 4–8 kg | 2.1–4.4 kg |
    | Aluminium | 17–25 kg | 29–40 kg (types 2–6) |
11. **Not found:**
    - magnet and copper mass per motor;
    - roller-screw masses and grades;
    - a teardown of a hand or a large joint;
    - cycloidal reducers;
    - the mass of the Jetson Orin;
    - sources on fasteners and the wiring harness.

## 2. The parts

### 2.0 Sources read, numbered

| ID | Organisation, title, year | Link | What it is |
|---|---|---|---|
| S1 | Tesla, AI Day 2022 (30 September 2022), machine transcript (Whisper) posted by a third party | https://gist.github.com/L0rdCha0s/de22ae0c7e7a7a70b37ac9c1262e27e1 | Tesla's own words, first-hand. The transcription was not checked against the video. |
| S2 | Huabao Securities (华宝证券), analyst 曾文婉. 拆解人形机器人结构，寻找高价值量细分领域 ("Taking the humanoid robot's structure apart, looking for high-value segments"), humanoid report 3, 2024-01-23 | https://pdf.dfcfw.com/pdf/H3_AP202401241617985089_1.pdf | Broker report, second-hand: it cites S1 and Tesla's Gen 2 video. Read through the PDF's text layer (macOS PDFKit via osascript), before the user stopped that method. The numbers are as read; check them in the PDF (§ 4). |
| S3 | Figure AI, "F.03 Battery Development", 2025-07-17 | https://figure.ai/news/f-03-battery-development | Maker, first-hand (design values) |
| S4 | Humanoids Daily (Pontus Armini), on the Atlas battery, 2026-11-07 | https://www.humanoidsdaily.com/news/samsung-sdi-atlas-battery-70-cells-1-3-kwh | Trade press citing The Elec (Korea), second-hand |
| S5 | BatteryDesign.net (Charlie Hawkins), "Humanoid robot batteries: requirements and cell choices", 2026-10-16 | https://www.batterydesign.net/humanoid-robot-batteries-requirements-and-cell-choices/ | Technical blog, second-hand |
| S6 | Foundation for American Innovation (Emerson Alden), "The robot boom has a magnet problem", 2026-09-08 | https://policygradients.thefai.org/p/the-robot-boom-has-a-magnet-problem | Think-tank blog. It gathers Metal.com, XF Magnet (a magnet vendor) and Rare Earth Exchanges/Morgan Stanley. Claims, second-hand. |
| S7 | Rare Earth Exchanges, on Morgan Stanley's humanoid thesis, 2025-05-22 | https://rareearthexchanges.com/news/morgan-stanleys-800b-humanoid-thesis-sparks-rare-earth-demand-debate/ | News site citing Morgan Stanley; analyst estimate, second-hand |
| S8 | CRU Group (Frank Nikolic), "The next commodity battleground: Humanoid robots", 2025-10-16 | https://www.crugroup.com/en/communities/thought-leadership/2025/the-next-commodity-battleground-humanoid-robots/ (read at https://www.crugroup.com/link/ba64e10066f44c1cb2326c0dfb753af7.aspx) | Commodity analyst. Analyst estimate; its only basis is "component analysis". |
| S9 | NSK Ltd., "Actuators for Robotics Applications", NSK Technical Review No. 2617, September 2026 | https://www.nsk.com/tools-resources/research-and-development/technical-review/2026/actuators-for-robots/ | Maker, first-hand, with Delta Electronics for the motor. Masses are upper limits ("or less"). |
| S10 | Guangdong Huayan Robotics, "Universal Humanoid Joint Module" (no date; read 2026-12-09) | https://huayan-robotics.net/humanoid-joint-module | Maker's catalogue page, first-hand (design values) |
| S11 | Harmonic Drive LLC, CSG-2UH gear units | https://legacy.harmonicdrive.net/products/gearheads/csg-unit/ | Maker, first-hand (design values) |
| S12 | Harmonic Drive LLC, CSG-2A-LW component sets; CSG-14-100-2A-R-BB-LW | https://www.harmonicdrive.net/products/component-sets/cup-type/csg-2a-lw and https://www.harmonicdrive.net/products/component-sets/cup-type/csg-2a-lw/csg-14-100-2a-r-bb-lw | Maker, first-hand |
| S13 | Hu G., Ge Y., Wu T., Mu X., Ren F., Shao Z., Zhang C., "Influence of Materials on Dry Friction and Wear Performance of Harmonic Reducer Circular Spline", *Metals* 13(2):378, 2023 | https://www.mdpi.com/2075-4701/13/2/378 | Peer-reviewed paper. Its statements on industry practice are the authors' own. |
| S14 | He T., Shen Y., Li W., Liang D., "Optimal Split Ratio in Double-Stator Permanent-Magnet Motors Considering Loss Limitations for Robot Joint Applications", *Energies* 18(14):3594, 2025 | https://www.mdpi.com/1996-1073/18/14/3594 | Peer-reviewed paper on one design (a double-stator motor) |
| S15 | CubeMars, RI60 KV120 frameless inrunner torque motor | https://www.cubemars.com/product/ri60-kv120-frameless-inrunner-torque-motor.html | Maker, first-hand |
| S16 | CubeMars, RO60 KV115 Lite frameless torque motor; the page also lists the RO60 KV115 Standard | https://www.cubemars.com/product/ro60-kv115-lite-without-hall-frameless-torque-motor.html | Maker, first-hand |
| S17 | TQ-Systems, TQ RoboDrive ILM70x10 servo kit | https://www.tq-group.com/en/products/tq-robodrive/servo-kits/ilm70x10/ | Maker, first-hand |
| S18 | maxon, DCX 10 L (DCX10L01EBSL601) | https://www.maxongroup.com/maxon/view/product/motor/dcmotor/DCX/DCX10/DCX10L01EBSL601 | Maker, first-hand |
| S19 | Galaxea, Product User Guide, "Dexterous Hands" (Inspire RH56DFX) | https://userguide-galaxea.github.io/Product_User_Guide/Introducing_Galaxea_Robot/product_info/Dexterous_Hands | Integrator's guide, second-hand |
| S20 | ATI Industrial Automation, Mini45 force/torque sensor | https://www.ati-ia.com/Products/ft/ft_models.aspx?id=Mini45 | Maker, first-hand |
| S21 | Robotics Center (a retailer), Kunwei HRS63 | https://www.roboticscenter.ai/store/product/kunwei-hrs63 | Retailer citing "Kunwei six-axis force sensor product catalogue (2026-03)"; second-hand |
| S22 | Hesai, JT128 | https://www.hesaitech.com/product/JT128/ | Maker, first-hand |
| S23 | Orbbec, Gemini 335; the page also lists the Gemini 335L | https://www.orbbec.com/products/stereo-vision-camera/gemini-335/ | Maker, first-hand |
| S24 | NVIDIA Developer Forums, "Weigth of Jetson AGX Xavier module only", answer by dusty_nv, 2019-03-11 | https://forums.developer.nvidia.com/t/weigth-of-jetson-agx-xavier-module-only/71381 | Forum answer. The page does not show the poster's role. |
| S25 | SMM (Maoqi Cao), "Zhiyuan Robotics Uses Magnesium Alloy for Lightweight, Strong Skeleton in New Humanoid Robot", 2026-07-30 | https://news.metal.com/newscontent/104033658-zhiyuan-robotics-uses-magnesium-alloy-for-lightweight-strong-skeleton-in-new-humanoid-robot | Trade press citing Shanghai Securities News; second-hand |

### 2.1 Rotary joint modules: the mass of a whole module

**(a) Database now**

- **Robots whose joint torques are known.** Joints sheet, columns G–I (module mass min / mode / max):
  - mass = 0.0689 kg × torque^0.566, times 0.5 / 1 / 1.5 (E; EVIDENCE E6.8 point 1, E14.6 point 3);
  - torque = column F, "Torque limit".
- **Robots without torques.** The joint modules are a share of the robot's mass, in Constants row 8 (E):
  - type 1: 0.245 / 0.49 / 0.735;
  - type 2: 0.202 / 0.404 / 0.606;
  - types 3–6: 0.2235 / 0.447 / 0.6705;
  - robots on wheels: type 2 row 12, types 3–6 row 9.
- **The three Optimus versions** are modelled this way. For Gen 3, these are 12 joint group rows, Joints rows 651–662.
- **Composition of every module.** JointParts rows 2–15 hold the Unitree G1's weighed small joint, 525.0 g (W; China Post Securities teardown T1, slide 43). Large joints are scaled by the factors in columns H–J (E):
  - motor parts: 1 / 1.78 / 2.67;
  - gears: 1.17 / 2.33 / 3.56;
  - housing: 1 / 1.39 / 2.09.

**(b) New sources**

| Source | Same kind? Representative? | Values (unit, basis, where) | Grades |
|---|---|---|---|
| S9 NSK/Delta 2026 | Yes: "designed primarily for use in joint sections of humanoid robots". Representative of a mid-size joint: 110 N·m is one of Tesla's three rotary sizes (EVIDENCE line 5710). | Rotary actuator, repetitive peak torque 110 N·m: "φ80 × L79 mm and a mass of 1.0 kg or less", about 110 N·m/kg. An upper limit; the page does not say whether it is measured or a target. Reducer type not named. | none stated |
| S10 Huayan | Yes, sold as humanoid joints. Each has a harmonic reducer, a frameless torque motor, a dual encoder (up to 19 bit), an optional torque sensor and a driver. Sizes 20, 25 and 32 add an electromagnetic brake. | Rated / peak torque, outer diameter: size 11 0.39 kg, 6 / 19 N·m, Ø55 mm; size 14 0.685 kg, 10 / 35 N·m, Ø62 mm; size 17 1.07 kg, 33 / 70 N·m, Ø72 mm; size 20 1.72 kg, 59 / 107 N·m, Ø84 mm; size 25 2.53 kg, 87 / 204 N·m, Ø100 mm; size 32 5.8 kg, 178 / 459 N·m, Ø132 mm. Ratio 100 (size 32: 120); 48 V DC. | none stated |

The database's fit at each module's peak torque:

| Module | Peak torque (N·m) | Mass (kg) | Fit (kg) | Mass ÷ fit |
|---|---|---|---|---|
| NSK/Delta, rotary | 110 | ≤ 1.0 | 0.99 | ≤ 1.01 |
| Huayan 11 | 19 | 0.39 | 0.36 | 1.07 |
| Huayan 14 | 35 | 0.685 | 0.52 | 1.33 |
| Huayan 17 | 70 | 1.07 | 0.76 | 1.40 |
| Huayan 20, with brake | 107 | 1.72 | 0.97 | 1.77 |
| Huayan 25, with brake | 204 | 2.53 | 1.40 | 1.81 |
| Huayan 32, with brake | 459 | 5.8 | 2.21 | 2.62 |

**(c) Against the database**

- **Confirms** the fit for humanoid joints without a brake up to 110 N·m: they lie within its 0.5–1.5 times.
- **Widens** it for harmonic joints with a brake: they weigh 1.8–2.6 times the fit, above its max of 1.5 times.

**(d) Proposal, not entered**

- Keep the fit and its min (0.5 times) and mode (1 times).
- For joints with a strain-wave reducer and a brake, raise the max to 2.6 times the fit. Class: design (Huayan size 32), with E for using it as the bound.
- Which robots' joints carry brakes was not researched.

### 2.2 Frameless motors: NdFeB magnets, electrical steel, copper

**(a) Database now**

- **JointParts rows 2–4** (W; the G1's small joint, a motor of 154.1 g):
  - stator 94.3 g;
  - rotor 42.9 g;
  - magnet carrier 16.9 g.
- **Shares rows 2–6** (all types):
  - stator: copper 0.23 / 0.36 / 0.45 (S), plastics 0.02 / 0.05 / 0.10 (E), electrical steel "M19 or M27" the remainder (E);
  - rotor: NdFeB 0.45 / 0.9 / 1.0 (E), electrical steel the remainder (E).
- **Shares rows 7–8:** magnet carrier plastics 0.05 / 0.15 / 0.30 (E), aluminium alloys the remainder.
- **MagnetGrades rows 2–15** (all types, E):

  | Joint group | Grades | Probabilities |
  |---|---|---|
  | Knees | SH / UH / EH | 0.3 / 0.5 / 0.2 |
  | Hips | SH / UH / EH | 0.5 / 0.4 / 0.1 |
  | Waist | SH / UH | 0.6 / 0.4 |
  | Ankles | SH / UH | 0.6 / 0.4 |
  | Shoulders | H / SH | 0.5 / 0.5 |
  | Elbows and wrists | H / SH | 0.7 / 0.3 |
- **EVIDENCE E2.10:** the copper of the G1's stator was not found.

**(b) New sources**

| Source | Same kind? Representative? | Values (unit, basis, where) | Grades |
|---|---|---|---|
| S15 CubeMars RI60 KV120 | Yes: a frameless inrunner for robot joints, of the G1's motor size | Φ60 × 23 mm; 155.9 g; 0.57 / 1.63 N·m rated / peak; 14 pole pairs. Rotor and stator masses not stated. The page shows a "Curved permanent magnet". | not stated |
| S16 CubeMars RO60 KV115 Lite and Standard | Yes: frameless outrunners for joints | Lite: Φ70.5 × 15 mm, 195 g, rotor 70 g, stator 125 g, 0.8 / 2.4 N·m, 14 pole pairs. Standard (with Hall sensors): 248 g, rotor 105 g, stator 143 g. | not stated |
| S17 TQ RoboDrive ILM70x10 | Yes: a frameless kit for robot joints | 220 g; stator Ø69 mm; 0.66 / 2.13 N·m; 10 pole pairs. "Orthocyclic single-pole winding", "exceptionally high copper fill factor", epoxy potting. | not stated |
| S14 He et al. 2025 | The same kind (a robot-joint motor). A single double-stator design, so less representative of the usual single-stator joint motor. | Outer stator Ø106 mm, 20 mm long; 4.75 N·m rated. Masses not stated. | Magnets N42SH. Stator "20JNEH1200 with 0.2 mm lamination". Rotor yoke "10# steel". (Section 2) |

**(c) Against the database**

- **Confirms** the G1's motor mass. Its 154.1 g is typical of a 60–70 mm joint motor, which weighs 155.9–248 g.
- **Rotor share:** the rotor is 36 % (RO60 Lite) and 42 % (RO60 Standard) of the motor. The G1's 28 % (39 % with its magnet carrier) lies at the low end, which is no contradiction.
- **Widens** the rotor's iron. S14's rotor yoke is a low-carbon steel ("10# steel"), not the electrical steel of Shares row 6.
- **Confirms** the SH class: N42SH in S14, and FAI's "middle H–SH range" (S6).
- **Untested:** the NdFeB share of the rotor (mode 0.9, E). No source gives the magnet mass of a joint motor. If the G1's 42.9 g rotor includes a steel yoke, 0.9 is high.

**(d) Proposal, not entered**

- **Rotor remainder:** low-carbon steel in place of electrical steel M19 or M27. This is S14's "10# steel"; its elements come from RAWCLICMaterials. Class: design (one paper).
- **Stator:** no change. For the materials list, note the thin 0.2 mm grade 20JNEH1200.
- **Magnet mass:** no proposal, since no source gives it.

### 2.3 Reducers: planetary, strain-wave, cycloidal

**(a) Database now**

- **Planetary only**, JointParts rows 5–9:
  - sun gear 8 g, stage-1 planets and carrier 25.3 g, stage-1 ring 24.1 g, stage-2 ring 23.8 g, all steel 20CrMnTi;
  - stage-2 planets, carrier and crossed roller bearing 74 g. Shares rows 9–10 split it into aluminium alloys 0.125 / 0.25 / 0.40 (E) and steel "20CrMnTi and GCr15" as the remainder.
- **The gears** weigh 155.2 g of the 525.0 g module (29.6 %).
- **No strain-wave or cycloidal reducer.**
- **EVIDENCE line 7446:** flexspline 40CrNiMoA (= AISI 4340; Yu & Gong, ASEE).
- **EVIDENCE lines 7455–7457:** the steels of the circular spline and of roller screws were not found.

**(b) New sources**

| Source | Same kind? Representative? | Values (unit, basis, where) | Grades |
|---|---|---|---|
| S1 Tesla 2022 | Yes (Optimus) | Rotary actuator: a "strain wave" gear and a "cross roller bearing" on the low-speed side; an angular contact ball bearing on the high-speed side; a mechanical clutch | none |
| S2 Huabao 2024, p. 12 | Yes (Optimus), second-hand | Rotary actuator = frameless torque motor + angular contact ball bearing + harmonic reducer + crossed roller bearing + torque sensor + 2 encoders + driver + clutch + machined parts. 14 rotary actuators (Table 3, p. 11). | none |
| S11 Harmonic Drive CSG-2UH units: gear, crossed roller bearing and output flange, no motor | The same kind (strain-wave units used in robot joints). Industrial, so heavier than humanoid designs. | Mass, standard / LW (kg): size 14 0.52 / 0.32; 17 0.68 / 0.46; 20 0.98 / 0.64; 25 1.5 / 1.1; 32 3.2 / 2.2; 40 5.0 / 3.5. Momentary peak torque (N·m): size 14 46–70; 17 91–143; 20 127–191; 25 242–408; 32 497–892. | not stated |
| S12 Harmonic Drive CSG-2A-LW component sets: flexspline, circular spline, wave generator | The same kind; LW is the lightweight version | Size 14 0.06 kg; 17 0.10; 20 0.14–0.15; 25 0.24; 32 0.54. "30+% lighter than standard CSG component". CSG-14-100-2A-R-BB-LW: 0.06 kg, rated 10 N·m, repeated peak 36 N·m, momentary peak 70 N·m. | not stated |
| S13 Hu et al. 2023 | The same kind (harmonic reducers in general). The statement of industry practice is the authors' own. | Abstract: "Ductile iron and alloy steel are mostly used as the circular spline materials of harmonic reducers." Introduction: "the circular spline is mostly constructed of carbon steel on the commercial market for a low production cost"; "40Cr alloy steel and 2Cr13 stainless steel have been utilized under special working conditions". Section 2: Harmonic Drive's SHF-20-50 and SHG-25-80 are "constructed of ductile iron". Introduction: flexspline of 40Cr. | ductile iron; 40Cr; 2Cr13; carbon steel (no grade) |

**(c) Against the database**

- **Adds a part** the database lacks: the strain-wave gear, for robots whose rotary joints use one (Optimus per S1 and S2; Huayan's joints).
- **Adds a material:** ductile cast iron, in circular splines. Carbon steel is also named.
- **Confirms** alloy steel for the flexspline.
- **Cycloidal reducers:** no source read.

**(d) Proposal, not entered: a strain-wave joint**

- **Parts:** the G1's parts, with rows 5–9 (the planetary stages) replaced by a strain-wave component set. The crossed roller bearing stays as in row 8 (E).
- **Set size:** the smallest whose momentary peak torque (S11) reaches the joint's torque limit.
- **Set mass:**
  - min: the LW set;
  - mode: 1.215 times LW, midway;
  - max: 1.43 times LW, a standard set, from S12's "30+% lighter".
  - Class: design, with E for the spread.

  | Size | Momentary peak (N·m) | Min (kg) | Mode (kg) | Max (kg) |
  |---|---|---|---|---|
  | 14 | up to 70 | 0.060 | 0.073 | 0.086 |
  | 17 | up to 143 | 0.100 | 0.122 | 0.143 |
  | 20 | up to 191 | 0.145 | 0.176 | 0.207 |
  | 25 | up to 408 | 0.240 | 0.292 | 0.343 |
  | 32 | up to 892 | 0.540 | 0.656 | 0.772 |

- **Split of the set** (E, no source): circular spline 0.40 / 0.50 / 0.60, flexspline 0.20 / 0.25 / 0.30, wave generator the remainder.
- **Materials:**
  - flexspline: alloy steel 40CrNiMoA (EVIDENCE line 7446);
  - circular spline: ductile iron or steel (alloy or carbon), drawn as a discrete choice with probabilities 0.5 / 0.5 (E);
  - wave generator: steel of the bearing-steel class (E; not found first-hand).
  - The elements come from RAWCLICMaterials (`MaterialElement_FeAlloys.xlsx`); they were not researched here.
- **Applies to:** Optimus' 14 rotary actuators (S2), and other robots that state harmonic reducers (not checked robot by robot).

### 2.4 Bearings, encoders, driver boards, housings

**(a) Database now**

- **Bearings.** JointParts row 11: two small bearings, 11 g, GCr15 (W). Row 8 holds the crossed roller bearing.
- **Driver board.** Row 10: 12.8 g (W). Its area is in Constants row 10 (11.5 / 22.9 / 28.3 cm²). The mass of other boards comes from Constants row 2 (0.28 / 0.56 / 0.84 g/cm²).
- **Housing.** Rows 12–13: housing 79.3 g and end caps 23.7 g, aluminium alloys (W). Row 14: output flange 50.8 g, 42CrMo4.
- **Encoders.** Parts row "Encoders (two per joint)", through the Sensors and SensorElements sheets.
- **Optimus counts:**
  - encoders 160 / 44 / 130 for Gen 3 / Gen 2 / V2.5 (Parts rows 736, 749, 762). These are two per degree of freedom in the register: 80 / 22 / 65 (Robots rows 56–58).
  - 12 driver boards each, 5 small and 7 large (Boards rows 309–323).

**(b) New sources**

| Source | Same kind? Representative? | Values (unit, basis, where) | Grades |
|---|---|---|---|
| S1 Tesla 2022 | Yes (Optimus) | Rotary: angular contact ball bearing (high-speed side), crossed roller bearing (low-speed side), "three integrated sensors". 28 actuators in the body. | none |
| S2 Huabao 2024 | Yes (Optimus), second-hand | Rotary: angular contact ball bearing, crossed roller bearing, torque sensor, 2 encoders, driver (p. 12). Linear: ball bearing, four-point contact bearing, force sensor, 1 encoder (p. 13). Hand actuator: 2 encoders, driver (p. 14). In all 66 encoders = 14 × 2 + 14 × 1 + 12 × 2 (Table 5, p. 16). | none |

**(c) Against the database**

- **Confirms** the kinds of bearing, and two encoders per rotary joint.
- **Contradicts** the Optimus counts:
  - S2 gives 66 encoders; the database holds 44 for Gen 2.
  - The database gives each Optimus 12 driver boards. S2 gives 26 actuators a driver (14 rotary, 12 hand) and names none for the linear actuators.
- **No masses** of bearings or encoders were found.

**(d) Proposal, not entered**

- Optimus Gen 2: 66 encoders (claim, broker, second-hand).
- Driver boards: one per actuator, 26 as in S2, plus one per linear actuator (E), so 40.

### 2.5 Linear actuators: roller screws and ball screws

**(a) Database now**

- **None.** The three Optimus versions are built from 12 planetary joint groups, by share of mass (Joints rows 651–662 for Gen 3; Constants row 8).
- **EVIDENCE line 3961:** "no linear actuator has been taken apart part by part; MagicLab's T28 (a ball screw, 340 g at 750 N)".
- **EVIDENCE line 3838:** JingChu's roller-screw knee, 2 kg.
- **EVIDENCE line 5710:** AI Day 2022 sizes 500 / 3,900 / 8,000 N (second-hand), no masses.

**(b) New sources**

| Source | Same kind? Representative? | Values (unit, basis, where) | Grades |
|---|---|---|---|
| S9 NSK/Delta 2026 | Yes: "designed for linear motion sections of robots", presented with the humanoid joint. Its 3,900 N is Tesla's middle linear size. | "high-load ball screw"; "maximum thrust of 3,900 N"; "φ55 × L200 mm with a mass of 0.9 kg or less"; about 4,300 N/kg | not stated |
| S1 Tesla 2022 | Yes (Optimus) | Linear actuator: "planetary rollers and an inverted planetary screw". Six actuator designs, "three rotary and three linear". | none |
| S2 Huabao 2024 | Yes (Optimus), second-hand | 14 linear actuators (Table 3, p. 11). Each = frameless motor + ball bearing + four-point contact bearing + inverted planetary roller screw + force sensor + 1 encoder (p. 13). | none |

**(c) Against the database**

- **Adds a part** the database lacks: 14 linear actuators in Optimus.
- **Adds a maker's mass** at Tesla's middle size: NSK's 0.9 kg at 3,900 N.

**(d) Proposal, not entered: a kind of linear actuator**

- **Mass of one:** 0.34 / 0.9 / 2.0 kg.
  - Class: design (MagicLab T28 at 750 N; NSK/Delta at 3,900 N; JingChu knee 2 kg), with E for using them as min / mode / max.
  - Check: the 8,000 N size at NSK's 4,300 N/kg would weigh 1.86 kg, which agrees with the max.
- **Composition (E):**
  - the G1's parts, with the gear stages (rows 5–9, 29.6 % of the module) replaced by the screw: shaft, rollers or balls, nut;
  - the screw is steel, 0.20 / 0.30 / 0.45 of the actuator (E), of the bearing-steel class (E; not found first-hand);
  - bearings, force sensor and encoder as in S2 p. 13.
- **For Optimus:** 14 (claim, second-hand).

### 2.6 Dexterous hands: coreless motors, screws, tendons, tactile sensors

**(a) Database now**

- **Hands** are Joints rows "Hand (…)" with a module mass. Their composition is JointParts (the G1 joint), scaled.

  | Hand | Mass min / mode / max (kg) | Where |
  |---|---|---|
  | Hand (6 joints) | 0.2215 / 0.443 / 0.6645 | type 2 row 15; 20 rows in types 2–6 |
  | Hand (22 joints) | 0.8122 / 1.6243 / 2.4365 | type 3 row 303 |
  | XHAND 1 | 1.045 / 1.1 / 1.155 | type 2 row 883 |
  | PSYONIC Ability Hand | 0.49 | type 6 row 17 |
  | DH11 | 0.5 | type 3 row 827 |
  | PX5 | 0.43 | type 3 row 840 |
  | Figure 03, "Hand (many joints)" | 2 × 0.4125 / 0.825 / 1.2375 | type 2 row 207 |
- **The three Optimus versions have no hands** (EVIDENCE line 3737).
- **"Tactile sensor array, hands":** 10 rows (types 2–5), no mass.

**(b) New sources**

| Source | Same kind? Representative? | Values (unit, basis, where) | Grades |
|---|---|---|---|
| S1 Tesla 2022 | Yes (Optimus) | Each hand has "six actuators and 11 degrees of freedom"; "metallic tendons"; a "non-back drivable finger drive" | none |
| S2 Huabao 2024 | Yes (Optimus), second-hand | 12 coreless hand actuators, 6 per hand (Table 3, p. 11). Each = coreless motor + 2–3-stage planetary gear + worm gear + 2 encoders + driver + metal tendon (p. 14). 12 tactile sensors (Table 5, p. 16). | none |
| S19 Galaxea guide | Yes (a humanoid hand sold for robots), second-hand | Inspire RH56DFX: 540 g, 6 degrees of freedom, 12 joints, 24 V DC, integrated force sensing | none |
| S18 maxon DCX 10 L | The same kind of motor (coreless, ironless), as S2 names; not stated to be in a robot hand | 11 g; Ø10 mm; 9 V; 2.05 mN·m nominal. "Globally patented ironless winding"; "Precious Metal Brushes CLL"; sleeve bearings. Magnet material not stated. | none |

**(c) Against the database**

- **Contradicts** the missing hands of the three Optimus versions.
- **Adds parts** the database's hands lack: coreless motors, worm gears, metal tendons.
- **Confirms** the 6-joint hand's mass: the RH56DFX's 540 g lies within 0.22–0.66 kg.
- **No teardown:** no source takes a hand apart, so the hands' composition stays the G1 joint's (E).

**(d) Proposal, not entered**

- **Optimus, all three versions:** 2 hands of 6 actuators. Each hand weighs 0.2215 / 0.443 / 0.6645 kg, as the database's "Hand (6 joints)" (E; the RH56DFX's 540 g agrees). Tesla's later 22-degree hand was not read first-hand.
- **Coreless motors,** inside each hand, one per actuator: 5.5 / 11 / 16.5 g each. Class: design (the maxon DCX 10 L as a stand-in), ± 50 % E. Its split into copper winding, magnet and brushes was not found (E).
- **Metal tendons:** steel, 2 / 4 / 6 g per hand. E: six cables of Ø0.6 mm, 0.2–0.4 m each, at about 2.2 g per metre.

### 2.7 Batteries

**(a) Database now**

- **Cells:** the battery's energy divided by the NMC cell's Wh/kg (`element_recipes.xlsx`). The energy is either the robot's mass times Constants "Battery energy per kg of robot" (E):

  | Types | Row | On legs (Wh/kg) | On wheels (row, Wh/kg) |
  |---|---|---|---|
  | 1 | 9 | 6 / 12 / 18 | — |
  | 2 | 9 | 7.335 / 14.67 / 22.005 | row 13: 4.62 / 10.28 / 22.86 |
  | 3–6 | 10 | 7.335 / 14.67 / 22.005 | row 11: 5.42 / 10.84 / 16.26 |

  or the stated energy:
  - Figure 02: 2.25 kWh at 48 V (E) (type 3 Constants rows 189–190);
  - 1X NEO: 842 Wh (type 4 rows 37–38);
  - Atlas HD ISA v2: 1,400 Wh (type 5 rows 38–39).
- **Housing mass:** Constants "Battery housing, share of its cells", 0.207 / 0.414 / 0.859 (S, E). Type 2 row 15, type 1 row 10, types 3–6 row 14.
- **Housing materials:** Shares rows 18–21 (types 2–6):
  - nickel 0.01 / 0.03 / 0.06;
  - copper 0.05 / 0.10 / 0.15;
  - plastics 0.05 / 0.10 / 0.20;
  - "Aluminium alloys or Plastics" as the remainder (E).
- **The robots in question** (energy from the Wh/kg above, E):

  | Robot | Energy min / mode / max (kWh) | Where |
  |---|---|---|
  | Figure 03 (61 kg) | 0.45 / 0.89 / 1.34 | type 2 Parts rows 296–298 |
  | Optimus Gen 3 | 0.38 / 0.76 / 1.14 | type 2 Parts rows 737–739 |
  | Optimus Gen 2 | 0.41 / 0.82 / 1.23 | type 2 |
  | Optimus V2.5 | 0.40 / 0.81 / 1.21 | type 2 |
  | Atlas (90 kg) | 0.66 / 1.32 / 1.98 | type 3 Parts rows 205–206 |

  Atlas's cells: "NMC cylindrical: BTN '46-series ternary cells' (industry sources, second-hand)".
- **EVIDENCE lines 7772–7773:** CM Batteries says Optimus uses Panasonic 21700 cells.

**(b) New sources**

| Source | Same kind? Representative? | Values (unit, basis, where) | Grades |
|---|---|---|---|
| S3 Figure AI 2025 | Yes (Figure 03), maker | "2.3 kWh enables 5 hours of run time at peak performance"; 2 kW fast charging; energy density up 94 % over three generations from F.01. Enclosure of "high strength stamped steel, die cast aluminum and structural adhesives", with the cooling in the die casting. Potting, wire-bonded cell connections, its own BMS, UN38.3, UL2271. Chemistry, cell format, voltage and mass not stated. | steel, aluminium (no grades) |
| S1 Tesla 2022 | Yes (Optimus, the 2022 prototype of 73 kg) | "This is sized at 2.3 kilowatt hours"; "all of the battery electronics integrated into a single pcb within the pack" | none |
| S4 Humanoids Daily 2026 | Yes (Atlas, electric), second-hand | "70 cylindrical cells in a pack of approximately 1.3 kWh"; 2170 format; 5,000 mAh each; Samsung SDI (also LG Energy Solution) | none |
| S5 BatteryDesign.net 2026 | Yes (humanoid cells), second-hand | LG's robot cells: 2170 NCMA. Repeats Optimus' 2.3 kWh. | none |

**(c) Against the database**

- **Figure 03, contradicts.** The maker's 2.3 kWh is 2.6 times the database's mode and above its max (1.34 kWh). It means 37.7 Wh/kg, outside type 2's range of 7.3–22.0 Wh/kg.
- **Optimus, contradicts** for the 2022 robot: 2.3 kWh against a max of 1.14–1.23 kWh. No figure from Tesla for the later versions was read.
- **Atlas:**
  - confirms the energy, 1.3 against 1.32 kWh;
  - contradicts the cell format, 2170 against "46-series" (both second-hand).
- **Housing, adds steel** (Figure). The database's remainder, "Aluminium alloys or Plastics", has none.
- **BMS, confirms:** Tesla's one BMS board in the pack agrees with the database's one battery management board.
- **Chemistry:** LG's NCMA is ternary like the NMC used (E), with aluminium added (second-hand).

**(d) Proposal, not entered**

- **Figure 03:** 2.185 / 2.3 / 2.415 kWh. Class: design (maker), ± 5 % as the database does for a stated energy.
  - Housing: steel 0.25 / 0.5 / 0.75 of the remainder, aluminium alloys the rest. The materials are design; the split is E.
- **Optimus Gen 2 / V2.5 / Gen 3:**
  - min: the present mode, 0.82 / 0.81 / 0.76 kWh (E);
  - mode: 2.3 kWh (design, Tesla 2022; carried to the later versions, E);
  - max: 2.415 kWh (E).
  - Alternative, for Matthias to choose: take Tesla's 31.5 Wh/kg of 2022 times each version's mass as the mode, giving 1.76 / 1.73 / 1.64 kWh (E).
- **Atlas:** 1.235 / 1.3 / 1.365 kWh. Class: claim, second-hand; ± 5 % E. Cells 2170 cylindrical, ternary (claim).

### 2.8 Compute

**(a) Database now**

- **Boards sheet:**

  | Board | Area min / mode / max (cm²) | Where |
  |---|---|---|
  | Compute module, NVIDIA Jetson AGX Orin | 82.65 / 87 / 91.35 | type 2 row 10; 28 rows in types 2–5 |
  | Compute module, NVIDIA Jetson AGX Orin (second variant) | 43.5 / 87 / 130.5 | type 2 row 112; 15 rows |
  | Compute module, NVIDIA Jetson AGX Thor | 43.5 / 87 / 130.5 | type 2 row 497; 17 rows |
  | Compute module, NVIDIA Jetson Orin NX | 29.74 / 31.3 / 32.87 | type 2 row 33 |
  | Carrier boards | 60 / 120 / 180 | — |
  | Computer board (not named) | 60 / 120 / 180 | 179 rows, all types; Optimus: Boards rows 312, 317, 322 |
- **Mass** = area × Constants row 2 (0.28 / 0.56 / 0.84 g/cm²). An AGX Orin module therefore counts 23 / 49 / 77 g.
- **Heat sinks** (Parts, E):
  - "Main board heat sink": 0.05 / 0.1 / 0.2 kg aluminium alloys (row 12; 93 rows in type 2);
  - "Main board heat sink: heat pipes and fins": copper (row 82; 22 rows).

**(b) New sources**

| Source | Same kind? Representative? | Values (unit, basis, where) | Grades |
|---|---|---|---|
| S24 NVIDIA forum 2019 | The same class: an NVIDIA AGX module of the same 100 × 87 mm footprint, used in robots. An older generation (Xavier, not Orin). | "the weight of the Jetson AGX Xavier module is 280 grams +/- 10 grams, including the weight of the Thermal Transfer Plate (TTP)" | none |
| S1 Tesla 2022 | Yes (Optimus) | The central computer, Tesla's FSD computer, sits in the torso. No board size given. | none |

**(c) Against the database**

- **Widens.** An AGX module with its thermal plate weighs about 280 g, 5.7 times the 49 g of board the database counts for an AGX Orin module.
- The plate is a part the database counts only where a heat sink is entered.
- The Orin's own mass is on its data sheet's drawing, which could not be read (§ 4).

**(d) Proposal, not entered**

- For each AGX Orin module, add its thermal transfer plate: 197 / 231 / 266 g. E: the 270–290 g of the module with its plate (S24), less the 23 / 49 / 77 g of board.
- Material: aluminium alloys (E; the plate's materials were not read first-hand).
- To be replaced by the weight on the Orin's data sheet.

### 2.9 Sensors

**(a) Database now (Sensors sheet)**

- **LiDAR:**
  - "LiDAR, 3D (not named)": no mass (48 rows, all six types; type 1 row 128);
  - "LiDAR in the base (not named)": no mass (47 rows, types 2–4);
  - "LiDAR, Livox Mid-360": 265 g (type 1 row 2).
- **Depth cameras:**
  - "Depth camera (not named)": 37.5 / 75 / 112.5 g (type 2 row 8; 104 rows in types 2–4). Type 1's 6 such rows have no mass.
  - RealSense D435i: 72 / 75 / 80 g (type 1 row 3).
- **Six-axis force sensors:** "wrists" (type 2 row 226; 5 rows, types 2–4) and "ankles" (type 4 row 419), no mass.
  - Each is modelled as 6 car force-sensor units (SensorElements; EVIDENCE line 804).
  - The housing's aluminium share for sensor modules, 0.25 / 0.5 / 0.75, is in Constants row 17.
- **Tactile sensors:** "Tactile sensor array, hands", no mass.
- **Optimus:** cameras 1 / 3 / 12 (E; Constants rows 256, 260, 264); no force sensors.

**(b) New sources**

| Source | Same kind? Representative? | Values (unit, basis, where) | Grades |
|---|---|---|---|
| S22 Hesai JT128 | Yes: marketed for "Embodied Intelligence", i.e. robots | 265 g; Φ62.5 × 73 mm | none |
| S23 Orbbec Gemini 335 / 335L | Yes: stereo depth cameras for robots | 335: 97 g, 90 × 25 × 30 mm. 335L: "133g". | none |
| S21 Kunwei HRS63A, via a retailer | Yes: Kunwei's HRS series is made for humanoid wrists and ankles. Second-hand. | 0.12 kg; Ø63 × 28 mm; "Aluminum alloy"; range 50 N / 2 N·m (a low-range variant) | aluminium alloy (no grade) |
| S20 ATI Mini45 | The same kind (a six-axis force/torque sensor), industrial | Body "EDM wire-cut from high yield-strength stainless steel"; silicon strain gauges. Weight not on the page read. | stainless steel (no grade) |
| S2 Huabao 2024, Table 5 p. 16 | Yes (Optimus), second-hand | 2 two-dimensional cameras + 1 fisheye; 28 single-axis force/torque sensors; 12 tactile sensors; 4 multi-axis force sensors (wrists and ankles); 66 encoders | none |

**(c) Against the database**

- **Adds masses** where the database holds none: 3D LiDAR, six-axis force sensors.
- **Widens** the depth camera's max: 133 g against 112.5 g.
- **Confirms** Optimus' three cameras, the database's mode.
- **Adds** Optimus' force and tactile sensors.
- **Adds the metals** of the sensor bodies: aluminium alloy or stainless steel.

**(d) Proposal, not entered**

- **"LiDAR, 3D (not named)":** 132.5 / 265 / 397.5 g. Class: design (Hesai JT128 and Livox Mid-360, both 265 g), with half to 1.5 times as for the unnamed depth camera (E).
- **"Depth camera (not named)":** 37.5 / 75 / 133 g. The max is the Gemini 335L (design).
- **Six-axis force sensor:** 60 / 120 / 180 g. Class: design via a retailer (HRS63A), spread E.
  - Body: aluminium alloys or stainless steel, drawn as a discrete choice of 0.5 each (E).
- **Optimus, add** (claim, second-hand):
  - 4 six-axis force sensors (wrists, ankles);
  - 28 single-axis force/torque sensors;
  - 12 tactile sensors.
  - The masses of the single-axis and tactile sensors were not found. E: their car sensor elements only, as now.

### 2.10 Structure: aluminium, magnesium, titanium, steel, composites

**(a) Database now**

- **Parts "Frame"** is the robot's mass less every other part (the remainder):
  - **Aluminium alloys** for most robots. Examples: type 2 row 305 (Figure 03) and row 746 (Optimus Gen 3); type 3 row 213 (Atlas). The basis: "not stated; aluminium, the remainder".
  - **Magnesium alloys** for AgiBot A3 and A3 Ultra (type 4 rows 67 and 40). This follows the maker's "magnesium alloy, titanium alloy, and TPU" and "Magnesium alloy + carbon-fiber nylon". Their titanium, TPU and carbon fibre are not drawn.
- **"Shell: plastics":** 11.5 % of the robot (Constants row 16: 0.0575 / 0.115 / 0.1725, E).
- **Results** (summary.csv medians, kg), aluminium alloys, types 1–6: 13.5 / 34.5 / 37.7 / 28.9 / 31.6 / 39.9.
- **Share of the draws that hold a metal:**

  | Metal | Type 2 | Type 3 | Type 4 | Type 5 | Type 6 |
  |---|---|---|---|---|---|
  | Titanium | 3 % | — | — | — | 20 % |
  | Magnesium | — | 0.6 % | 1.6 % | 10 % | — |

**(b) New sources**

| Source | Same kind? Representative? | Values (unit, basis, where) | Grades |
|---|---|---|---|
| S8 CRU 2025 | The same kind (humanoids in general); no basis shown | "aluminum comprises 17–25 kg (structural framework)"; "Current units typically weigh 50–90 kilograms" | none |
| S25 SMM 2026 | Yes, second-hand. AgiBot's new humanoid, written "Far征A3". I read it as the 远征 A3, i.e. the database's AgiBot A3. | Magnesium alloy as the "load-bearing skeleton", "paired with self-developed high-performance carbon fiber-nylon composite structural components". No masses. | none |
| S1 Tesla 2022 | Yes (Optimus) | "We haven't got the luxury of making from carbon fiber titanium", "We want to make them plastic" | none |

**(c) Against the database**

- **Confirms** AgiBot A3's magnesium frame and its carbon-fibre composite parts. The database does not draw the latter.
- **Check only:** CRU's 17–25 kg of aluminium lies below the database's medians for types 2–6 (29–40 kg). CRU states no basis. It hints that the frame, being a remainder, may hold more than aluminium.

**(d) Proposal, not entered**

- AgiBot A3 Ultra: frame magnesium alloys 0.5 / 0.75 / 0.9, fibre composites the remainder (E: no source gives the split).
- No change to aluminium.

### 2.11 Wiring harness

**(a) Database now.** Parts "Cable conductors and insulation":

- **Length:** 8 m per metre of height. Example: Optimus Gen 3, Constants row 255, 7.25 / 14.5 / 21.75 m (E).
- **Conductors:**
  - power: 0.52 / 0.82 / 1.31 mm² (row 4, S);
  - signal: 0.065 / 0.13 / 0.20 mm² (row 5, E);
  - Ethernet: 0.1 / 0.205 / 0.326 mm² (row 11, E).
- **Insulation:** 0.5 / 1 / 1.5 times the copper's mass (row 7, E).
- **Connectors:** XT30, two per joint (Shares rows 16–17: brass 0.175 / 0.35 / 0.525).

**(b)–(d)** No new source on the harness's length or gauges. The only figure is CRU's "copper accounts for 4–8 kg (actuators and wiring)" (§ 2.13). No proposal.

### 2.12 Fasteners

**(a) Database now.** Parts "Screws", steel: the G1's 0.2 / 0.5 / 1 kg times the robot's mass over 35 kg (E6.8 point 11; grade E5.18). Examples:

- Optimus Gen 3: 0.297 / 0.743 / 1.486 kg (row 742);
- Figure 03: 0.349 / 0.871 / 1.743 kg (row 301).

**(b)–(d)** No source found. No proposal.

### 2.13 Per-robot checks against analysts' claims

| Quantity per robot | Database: summary.csv medians, types 1 / 2 / 3 / 4 / 5 / 6 | Source's value | Outcome |
|---|---|---|---|
| NdFeB magnets | 1.00 / 1.38 / 1.54 / 1.19 / 1.81 / 1.61 kg | S6: "2–4.5 kg of NdFeB magnet per robot". S8: "rare earth elements contribute 1–2 kg (motor magnets)"; unclear whether that is magnet or element mass. | Below S6. Inside S8, if S8 means magnet mass. |
| Nd + Pr (the two medians added, approximate) | 0.31 / 0.42 / 0.47 / 0.36 / 0.55 / 0.49 kg | S6: 0.57–1.3 kg NdPr. S7 (Morgan Stanley): "up to 1.3 kg of NdPr". | Below |
| Dy | 58 / 76 / 84 / 65 / 100 / 90 g | S6: 35–79 g, grade "middle H–SH range" | At or above the top, from the UH and EH grades of knees and hips (MagnetGrades) |
| Copper in all parts (Cu inflow) | 2.1 / 3.5 / 3.8 / 2.9 / 4.4 / 3.7 kg | S8: 4–8 kg ("actuators and wiring") | Below, except type 5 |
| Aluminium alloys | 13.5 / 34.5 / 37.7 / 28.9 / 31.6 / 39.9 kg | S8: 17–25 kg ("structural framework") | Above, for types 2–6 |

**(c)** These are checks only:

- The database rests on a weighed teardown and on makers' data.
- The analysts give no basis. The one exception is S6, which says the lower end fits high-ratio gears and the higher end direct-drive joints, and that "hands account for only a modest share".

**(d)** No proposal.

## 3. Sources left out, and why

- **Not verified, or refused:**
  - Tesla's AI Day 2022 slide with actuator masses: seen only in secondary material.
  - Inspire Robots' product selection guide (RobotShop's copy): refused (403).
  - Kollmorgen's frameless kits (TBM2G): the description was seen only in search results, and the brochure was refused (403).
  - Honpine's harmonic joint modules: DirectIndustry refused, and no weights.
  - Kinegge DA60 / DA50 inverted roller-screw actuators (8,000 N, 3.9 kN; no masses) and Johnson Electric's L series: DirectIndustry refused, or not read.
  - Jetson AGX Orin data sheet: a compressed PDF that could not be read (§ 4).
- **Seen only in search results or reseller listings:**
  - the LAS10's 24 g, and the RH56DFX's "six miniature linear servo drives";
  - the ATI Mini45's weight (91.7 g, a Novanta listing);
  - Kunwei HRS30 / HRS46 / HRS70 (15 g, 60 g, 0.7 kg);
  - the Hesai JT128 brochure's 250 g (the maker page's 265 g is used instead);
  - Genisom P65 (562 g at 52 N·m, a reseller page);
  - on circular splines: Jixie chuandong 2024 (steels 2Cr13, 40Cr, 45); the hengong.net seller page (alloy steel or ductile iron); Harmonic Drive's patent ("iron alloys");
  - search summaries naming 30CrMnSiA, 40CrNiMoA, GCr15, and "GCr15 vacuum-hardened" roller screws;
  - per-robot copper: Gnee Steel (17–48 kg), Bank of America via macro-ops (10–20 kg), Thunder Said Energy (6 kg), S&P Global (16.5 Mt for 10 billion robots);
  - Wuling Industrial's magnesium skeleton, and the Lizhong / Vision Intelligence and Yongmaotai magnesium agreements (plans without masses).
- **Read, but nothing to use:**
  - Tan, Xie, Correll 2026 (arXiv 2603.08988, on the Inspire RH56DFX): no construction data;
  - RealMan WHJ03: no weight;
  - the NVIDIA forum thread on the weight of the AGX Orin Industrial module: no answer;
  - humanoid.guide's roller-screw article: came back empty.
- **Not the same thing:**
  - Advanced Thermal Solutions' Orin heat sinks (164 g, 168 g): aftermarket parts, not NVIDIA's plate;
  - McKinsey: cost shares, not masses;
  - Rehack: "about 60 kg" on average, untraceable;
  - WisdomTree (Baoqi Zhu, 2026-03-09): its per-robot values sit in a chart image (Morgan Stanley, 2025-05-21) that could not be read.
- **Not read, or not citable:**
  - Firgelli's and other actuator blogs;
  - an axial-flux joint motor (a Scribd copy), and a vendor blog recommending N52SH;
  - other Chinese broker reports (dfcfw), core.ac.uk FEA papers, and a bilibili video taking Optimus apart.

## 4. Documents to download (direct PDF links, no login)

One document per gap:

1. **Optimus actuator counts and sensors.** Huabao Securities 2024, to check my reading of Tables 3 and 5 (pp. 11–16): https://pdf.dfcfw.com/pdf/H3_AP202401241617985089_1.pdf
2. **Jetson AGX Orin module mass.** NVIDIA's Jetson AGX Orin Series Data Sheet DS-10662-001 v1.5 (DigiKey's copy); the weight is on its mechanical drawing: https://mm.digikey.com/Volume0/opasdata/d220001/medias/docus/5380/Jetson_AGX_Orin_Series_Data_Sheet_DS-10662-001_v1.5.pdf
3. **Strain-wave gears.** Harmonic Drive's CSG-LW brochure: component masses by size and ratio, and perhaps the parts' materials (my tools could not read its text): https://www.harmonicdrive.net/_hd/content/documents/CSG_LW.pdf
4. **Rotor and stator masses.** TQ RoboDrive ILM servo kits data sheet, which may give them (link not opened, so not verified): https://www.tq-group.com/filedownloads/files/products/robodrive/data-sheets/en/DRVA_DB_Servo-Kits_ILM_EN_Rev0414_Web.pdf
5. **Six-axis force sensor masses.** Kunwei's sensor brochure (World Robot Conference), with the masses of the HRS sizes. It opened as a PDF, but my tools could not read its tables: https://www.worldrobotconference.com/profile/robot/download/2026/07/22/20260722144128000094_20260722144128A574.pdf

## 5. What could not be found

- **Motors:**
  - the NdFeB magnet mass of any joint motor, and the copper mass of a joint stator. No teardown, maker page or design paper read gives them.
- **Joints and reducers:**
  - a teardown of a large joint (knee or hip) with weighed parts;
  - cycloidal reducers in humanoids: no source read;
  - the circular spline grade a maker uses (only papers on materials in general);
  - how a strain-wave set's mass splits between its three parts.
- **Linear actuators:**
  - the mass of a roller screw, or of a roller-screw actuator with its force, beyond the 2 kg knee already in EVIDENCE;
  - the steel grades of the shaft, rollers and nut;
  - Optimus' actuator masses, first-hand, and the number of each of the six sizes.
- **Hands:**
  - a hand taken apart;
  - the magnet material of coreless motors, and their split into copper, magnet and brushes;
  - the mass of tactile sensors.
- **Compute:**
  - the mass of the Jetson AGX Orin and Thor modules (only the Xavier's was found);
  - the board area of Tesla's FSD computer.
- **Batteries:** the energies of Apptronik Apollo and Agility Digit, and of Optimus after 2022.
- **Fasteners and wiring harness:** no source on screws per robot, nor on harness length or gauges.
- **Structure:** titanium, magnesium or carbon fibre in kg per robot.
- **Types 5 and 6:** nothing specific to heavy-duty or defence robots.
- **2D LiDAR:** the mass of the LiDARs for "LiDAR in the base" was not researched.
