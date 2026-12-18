# Humanoid Robots — Primary PDF Verification & 2025–2026 Hardware/Shipment Update

**Date:** 2026-12-11  
**Scope:** Strictly public primary datasheets, engineering manuals, measured teardowns, and market shipment trackers (100 % open published literature only). Companion to `research_2026-12-09_robot_parts.md` (Claude) and Phase 1 / Gate 1 of the `RAWCLICHumanoidRobots` overhaul.

---

## 1. Primary PDF Verification Gate (`research_2026-12-09_robot_parts.md §4`)

| Component / Source | Verified Primary Spec | Source & Class | Entry in `RAWCLICHumanoidRobots` |
|---|---|---|---|
| **NVIDIA Jetson AGX Orin** (`DS-10662-001 v1.5`) | Production module mass **`306 g ± 2%`** (`300–312 g`) including integrated **aluminum Thermal Transfer Plate (TTP) + copper heatpipe** (supersedes older AGX Xavier `280 g` forum estimate). | NVIDIA Jetson AGX Orin Series Modules Data Sheet `DS-10662-001` (*maker datasheet*) | AGX Orin TTP = **`223 / 257 / 289 g`** (`306 g − 49 g` board; Al alloy + ~10–15% Cu heatpipe). |
| **Harmonic Drive CSG-2A-LW / CSG-2UH** | Lightweight component sets `0.060–0.540 kg` (`30+%` lighter than standard CSG). Rated wave-generator bearing life **$L_{10} = 10,000\text{ h}$** ($L_{50} = 50,000\text{ h}$) at rated torque & 2,000 rpm; $L_h = L_{10}(T_r/T_{\text{av}})^3(N_r/N_{\text{av}})$. | Harmonic Drive LLC CSG Series Catalog (*maker datasheet*) | Strain-wave gear architecture (`0.060–0.772 kg`); `50/50` ductile iron (`EN-GJS-500-7`) vs alloy steel circular spline; flexspline `SAE 4340 / 34CrNiMo6`; wave generator `100Cr6`. |
| **Nabtesco RV Precision Reducers** | Rated service life $K = 6,000\text{ h}$ at rated output torque/speed; $L_h = K(N_0/N_m)(T_0/T_m)^{10/3}$ (cubic/roller-bearing ISO 281 fatigue). | Nabtesco Precision RV Technical Manual (*maker manual*) | Combined with Harmonic Drive CSG under humanoid partial RMS torque ($T_{\text{rms}}/T_{\text{rated}} \approx 0.55\text{–}0.85$) → **`6,000 / 12,000 / 22,000` operating hours** (replaces `1zzq`). |
| **TQ RoboDrive ILM70 / ILM85** | Official combined stator+rotor frameless kit masses: `ILM70x10 = 220 g`, `ILM70x18 = 330 g`, `ILM85x04 = 210 g`, `ILM85x13 = 400 g`, `ILM85x23 = 620 g`, `ILM85x26 = 670 g`. Separate stator/rotor mass not published. | TQ-Systems ILM Servo Kit Datasheets (*maker datasheet*) | Validates G1 motor mass (`154 g`) & CubeMars RO60 (`195–248 g`, `36–42%` rotor). Rotor yoke uses low-carbon `SAE 1010` (`10#`) steel; stator uses thin `M250` (`0.2–0.35 mm`) non-oriented electrical steel. |
| **Kunwei HRS63 6-Axis F/T Sensor** | Humanoid wrist/ankle series `Ø63 × 28 mm`, `120–160 g`, aluminum alloy body (ATI Mini45 industrial equivalent = stainless steel body). | Kunwei HRS63 specs / ATI Mini45 (*maker / distributor*) | 6-axis F/T sensor mass = **`60 / 120 / 180 g`**, `50/50` discrete aluminum alloy vs stainless steel (`17-4PH` / `316L`). |
| **EN 10088-2:2005 `1.4542` (`17-4PH` / `X5CrNiCuNb16-4`)** | Normative cast analysis: `Cr 15.0–17.0%`, `Ni 3.0–5.0%`, **`Cu 3.0–5.0%`**, **`Nb 5×C to 0.45%` (`0.15–0.45%`)**, `Mo ≤ 0.6%`, `Si ≤ 0.7%`, `Mn ≤ 1.5%`, `C ≤ 0.07%`, `Fe` balance. | EN 10088-2:2005 / AISI 630 (*normative standard*) | Corrects old ±50% guess in `element_recipes.xlsx` and adds `Cu` & `Nb` (also absent in upstream `RAWCLICMaterials` `FeAlloys`). |

---

## 2. Primary Battery `80% SOH` Cycle Life & Humanoid Operating Power (`1zzq` Replacements)

### 2.1 Cell Cycle Life to `80% SOH`
- **High-Ni 21700 NMC / NCMA:**
  - **Molicel INR-21700-P45B** (`242 Wh/kg`, 4.5 Ah): `500` cycles to `≥ 80% SOH` at 1C (4.5 A) standard cycling; `70–75%` at high 10–20 A loads.
  - **LG Energy Solution INR21700-M50LT** (`263 Wh/kg`, 4.8 Ah): `600–1,000` cycles to `≥ 80% SOH` (up to `~1,500` under moderated DoD).
  - **Samsung SDI INR21700-50S** (`~250 Wh/kg`, 5.0 Ah): `~250` cycles at heavy 25 A discharge; `400–800` cycles under typical 1–2C robotics duty.
  - **MC Range (`NMC / NCMA`):** **`400 / 800 / 1,500`** full-equivalent cycles to `80% SOH`.
- **Modern Prismatic / Cylindrical LFP (`160–185 Wh/kg`):**
  - **EVE LF100LA / LF280K / MB56** (`155–185 Wh/kg`): `3,500–5,000` cycles to `≥ 80% SOH` (0.5C–1C, 25 °C).
  - **CATL EV / commercial LFP** (`160–200 Wh/kg`): `4,000–6,000` cycles under controlled thermal/DoD operation.
  - **MC Range (`LFP`):** **`1,500 / 3,000 / 5,000`** full-equivalent cycles to `80% SOH` (conservative lower bound for elevated 1–2C robotics discharge).

### 2.2 Type-Specific Humanoid Average Operating Power $P_{\text{avg}}(\text{type})$
Used to couple pack runtime directly to Stage `02` drawn pack energy: $T_{\text{run}} = E_{\text{pack}}(02) / P_{\text{avg}}(\text{type})$.

| Robot Type | Anchor Primary Benchmarks | $P_{\text{avg}}$ `min / mode / max` (W) |
|---|---|---|
| **Type 1 — Compact Research** | Unitree G1 (`475 Wh / 2 h ≈ 238 W`); 1X NEO (`842 Wh / 2–4 h = 210–420 W`) | **`150 / 240 / 380 W`** |
| **Type 2 — Full-Scale AI / GP** | Tesla Optimus (`100 W` idle / `500 W` brisk walk); Figure 03 (`2,300 Wh / 5 h = 460 W`); Unitree H2 (`972 Wh / 3 h ≈ 324 W`); Noble Moby (`200 W`) | **`250 / 460 / 750 W`** |
| **Type 3 — Industrial / Logistics** | Figure 03 (`460 W`); Agility Digit (`~1.2–3.0 kWh`, `1.5–4 h` → `400–1,200 W` tote handling); UBTECH Walker S2 | **`400 / 650 / 1,100 W`** |
| **Type 4 — Service / Healthcare** | 1X NEO (`210–420 W`); wheeled service bases (`200–450 W`) | **`180 / 320 / 550 W`** |
| **Type 5 — Heavy-Duty / Hazardous** | Boston Dynamics Atlas Electric (`1.3 kWh` dynamic) + heavy industrial manipulators | **`500 / 850 / 1,400 W`** |
| **Type 6 — Defense / Public Safety** | Field bipedal + ruggedized compute/payload | **`450 / 750 / 1,250 W`** |

---

## 3. 2025–2026 Fast-Moving Hardware & Commercial Shipment Sweep

### 3.1 Large Joints & Inverted Planetary Roller Screws (IPRS)
- **Unitree G1 Large Hip/Knee QDD Joint (Munro & Associates / Nikkei xTECH / EEWorld teardown, *measured*):** **`1,100 g` (`Ø80 mm`)**, 15:1–20:1 2-stage planetary QDD with **integrated copper heat pipes** in high-duty knees (confirms `2.10×` scaling from small `525 g Ø60 mm` joint).
- **IPRS Metallurgy (*engineering specs*):** Rollers & screw shaft = **`GCr15 / 100Cr6` (`AISI 52100`, HRC 58–62)**; hollow threaded nut & housing shafts = **`42CrMo4` (`AISI 4140`)** (or case-carburized `20CrMnTi`). Screw sub-assembly = `150–400 g` inside `400–1,200 g` complete linear actuators (`3,500–5,000+ N/kg`, consistent with NSK/Delta `0.9 kg @ 3,900 N` and JingChu `2.0 kg` knee).

### 3.2 2025–2026 Flagship Batteries & Dexterous Hands
- **Unitree H2 (*maker spec*):** **`0.972 kWh`** (`15 Ah @ 64.8 V`, charge limit `75.6 V`, quick-release side-loading smart pack, `~3 h` runtime).
- **Figure 03 (*maker spec*):** **`2.3 kWh`** structural torso pack (`5 h` peak runtime, `2 kW` active-cooled fast charge + foot inductive charging), enclosure of stamped steel (`DC01`) + die-cast aluminum (`EN AC-46000`).
- **Tesla Optimus Gen 2 vs. Gen 3 (*maker / broker*):**
  - Body: **`14` rotary strain-wave** + **`14` linear IPRS** actuators (`28` body actuators), **`4`× 6-axis F/T**, **`28`× 1-axis F/T**, **`12` tactile sensors**; battery `0.8–2.3 kWh` (`2.3 kWh` mode).
  - **Gen 2 hands:** `11 DoF/hand`, **`12` coreless actuators (`2 × 6`)**, `66` encoders total.
  - **Gen 3 hands (2025–2026 redesign):** **`22 DoF/hand`**, forearm-mounted tendon drive with **`50` miniature actuators (`25/hand`)**.
- **Boston Dynamics Atlas Electric (*trade press / Samsung SDI*):** **`1.3 kWh`**, `70 × 21700` 5,000 mAh ternary cylindrical cells.
- **Agility Digit 5 (late 2026, Nyobolt):** `90 min` runtime + **`9 min` ultra-fast charge** (`20+ h/day` shift; anchors lower bound of Little's Law swap/fast-charge pack ratio at `~1.1–1.2` packs/robot).
- **UBTECH Walker S2:** Dual back-mounted hot-swappable packs (`2.3 kWh` total per BatteryDesign.net) with `<3 min` autonomous self-swap; modern `160–185 Wh/kg` LFP chemistry option.

### 3.3 Structural Lightweighting (`Mg` / `PEEK-CF` / `CFRP`)
- **Mg–Al die casting** (`30–40%` lighter than aluminum) deployed in `AgiBot A3` load-bearing skeleton (paired with carbon-fiber-nylon composites) and `Optimus` knee/structural assemblies (`~10 kg` total mass reduction, `>40%` knee mass drop).
- **PEEK / PEEK-CF** (`1.4–1.6 g/cm³`, `200–300 MPa`) and **CFRP** expanding into spines, limb links, and gear/motor housings alongside **Al 7075** baseline structures.

### 3.4 2025–2026 Commercial Shipment Leaders & Oligopoly Calibration (`R1`)
- **Global physical humanoid shipments (Counterpoint Research, IDC, Smart Analytics Global):**
  - **FY 2025:** **`~14,500` units** (`~90%` Chinese OEMs).
  - **H1 2026:** **`22,000–25,000` units** (`+300–432%` YoY).
  - **Cumulative through Q3 2026:** **`>38,000` units**; **FY 2026 projection:** **`50,000–85,000` units**.
- **Market concentration:** **Top 5 vendors control `85–86%` of global shipments**:
  - **AgiBot:** `5,168` units (2025) → `8,600–9,700` units H1 2026 (**`29–43%`** share).
  - **Unitree:** `5,500` units (2025) → `5,000–7,000+` units H1 2026 (**`26–33%`** share).
  - **UBTECH:** `~1,000` units (2025) → **`~19.8%`** Q3 2026 share.
  - **Galbot, Booster Robotics, Leju Robotics:** round out top 5–6 (`85–86%` combined).
  - **Western industrial pilots (`Figure AI`, `Tesla Optimus`):** `~150` early internal/pilot units each across 2025–2026.
- **Calibration for `R1` Dirichlet fleet model:** Commercial (`In production`) models receive strong prior weight (`~5×–10×` over single-unit academic prototypes) with oligopolistic Dirichlet effective platform count $N_{\text{eff}} \approx 6\text{–}15$ matching observed top-5 concentration (`85–86%`).
