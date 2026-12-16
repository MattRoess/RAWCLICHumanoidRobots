"""
04_stock_and_flow.py
====================

**Copyright notice:** Copyright © 2026 Empa, Matthias Roesslein
**Licence:** CC BY 4.0, Creative Commons Attribution 4.0 International; the full text is in `LICENSE`
at the root of the repository.

The stock and flow of the humanoid robots in the world and of the 38 critical, strategic and base elements in them
(plus separate D3 upstream primary demand for electronic-grade silicon, gallium and indium), quarter by quarter from
2024 Q1 to 2039 Q4 under Option 1 dating (identical to RAWCLICDataCenters' overhauled stage 08): stocks on 1 January
2025 to 1 January 2040 (Plan A: 10 M on 1 January 2025 to 70 × 10⁹ on 1 January 2040, starting from 8.62 M on
1 January 2024), flows for the 1 January they build (2024 Q1 to 2039 Q4). Press Run. No arguments; every setting is in
`src/params_schema.py` (section `stock_and_flow`). Run `02_composition.py` first.

OVERHAUL ARCHITECTURE (Decisions R1, R4, R5, R6, R7, R8, R9 — All Option A)
---------------------------------------------------------------------------
1. Option 1 Dating (`B1`, `R8`):
   Quarters 2024 Q1–2039 Q4 (64 quarters), starting from 1 January 2024 (8.62 M robots), reporting 16 annual stocks
   on 1 January 2025–2040 and 16 annual flows ("for 2025" .. "for 2040", summing the four quarters of the preceding
   year). Identical to RAWCLICDataCenters stage 08 so stage 05 combines year y with year y with zero shift (`SHIFT = 0`).
2. Hierarchical Fleet-Average Composition (`R1`):
   Consumes stage 02's correlated global-epistemic Dirichlet fleet-average arrays (`fleet_taken_apart.npy`,
   `fleet_pack_kwh.npy`, `fleet_chemistry_share.npy`, `fleet_upstream.npy`), eliminating 1-robot-cloning bias while
   retaining a clean fallback to legacy `taken_apart.npy` for synthetic unit-test fixtures.
3. Physical Pack Sizing, Duty Cycles & 2025–2040 Technology Evolution (`R5`, `R6`):
   - Coupled baseline pack runtime `T_run = E_pack(02) / P_avg(type)` replacing unsourced press assumptions (`1zzq`).
   - Little's Law active continuous-swap pack sizing `(1 + t_charge / T_run) * buffer` (1.0 pack when daily duty fits
     within one discharge and idle time exceeds recharge time) with exact daily pack cycle rate
     `duty_hours / (T_run * packs)`.
   - Type-specific Monte Carlo daily active operating hours (`duty_hours_by_type`).
   - Physically consistent stochastic 2025–2040 battery specific energy (`250 -> Tri(320, 420, 550) Wh/kg`, lengthening
     runtime without double-counting mass) and cohort-vintage structural lightweighting (`Tri(0.25, 0.50, 0.80)` of the
     workbook's 2025–2040 mass roadmap on Body structural parts, conserving cohort mass to `< 1e-12`).
4. Smooth Weibull Lifetimes, Coupled Retirement, EoL Collection & Resource Limits (`R6`):
   - Smooth Weibull survival (`weibull_shape ~ Tri(2.5, 3.5, 5.0)`, tail `< 1e-6`) with epistemic `lifetime_factor`
     (`0.7 / 1.0 / 1.2`) and exact parent-robot coupled retirement (`S_eff = S_part * S_robot`).
   - Primary-source joint life (`6k / 12k / 22k h`, Nabtesco/CSG ISO-281 partial-load) and exact NMC/LFP chemistry
     mixture survival (`400/800/1,500` vs `1,500/3,000/5,000` cycles to 80 % SOH).
   - E46.1 end-of-life collection flows (`eol_collection_b2b` for types 3, 5, 6; `eol_collection_dispersed` for types
     1, 2, 4) -> `units_collected.npy` and `elements_collected.npy`.
   - Separate D3 upstream primary demand (`upstream_{in,stock,out}.npy` for `Si_11N`, `Ga`, `In`).
   - `resource_limits.csv`: annual primary vs 2025 world production, gross cumulative primary vs world reserves, and
     net cumulative primary (after collected EoL recycling) vs world reserves, across all 38 elements + D3 upstream.
5. Fleet Dynamics, Statistical Hygiene & Printed A4 Figures (`R7`, `R8`, `R9`):
   - AR(1) `Q_robot` growth shocks (`macro_shock.npy` saved for positive DC–Robot coupling in stage 05).
   - Symmetric logistic-normal AR(1) type-share simplex (zero asymmetry, zero `-0.25` singularity, exact sum `1.0`,
     drawn chunk-by-chunk for O(1) memory).
   - Deterministic `SeedSequence` child RNG hierarchy (`src/mc_engine.py`).
   - Local `data/raw/element_reference.xlsx` + `data/raw/MCS2026_Commodities_Data.csv` (pinned `usgs_reference_year = 2025`,
     fixing B4).
   - Global sensitivity decomposition (`sensitivity_summary.csv`, Spearman rho & PRCC).
   - Paginated printed A4 landscape KDE distribution pages (`11.69 × 8.27 in`, 12 panels/page, footnotes >= 9.0 pt,
     SI non-breaking `%`, `mg` log-axis labels, zero `FigureTests v0.8.0` faults).
"""

from __future__ import annotations

import csv
import gc
import importlib.util
import math
import os
import re
import sys
import textwrap
import warnings
from typing import NamedTuple

# Run from anywhere, and put the project root on the path, so that `src` imports. Must come before any import of src.
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)

import numpy as np  # noqa: E402
import openpyxl  # noqa: E402
from scipy.stats import gaussian_kde  # noqa: E402

import src.material_models as mm  # noqa: E402
import src.mc_engine as mc  # noqa: E402
from src.params_schema import ParameterError, Params, absolute, current  # noqa: E402


def load_comparison():
    """03_comparison.py as a module, for its reader of 02's tables, and through it 02 (`composition`) and 01 (`schemas`).
    Loaded once."""
    path = os.path.join(HERE, '03_comparison.py')
    loaded = sys.modules.get('comparison')
    if loaded is not None and os.path.samefile(getattr(loaded, '__file__', path), path):
        return loaded
    spec = importlib.util.spec_from_file_location('comparison', path)
    module = importlib.util.module_from_spec(spec)
    sys.modules['comparison'] = module
    spec.loader.exec_module(module)
    return module


comparison = load_comparison()
composition = comparison.composition
schemas = composition.schemas
plt = composition.plt
from matplotlib import ticker  # noqa: E402  (after 01, which sets matplotlib to draw into files only)
from matplotlib.patches import Patch  # noqa: E402

# ------------------------------------------------------------------------------------------------------
# Option 1 time grid, parts, scopes and file names
# ------------------------------------------------------------------------------------------------------

# Option 1 dating (R8, identical to RAWCLICDataCenters stage 08):
# Flow quarters cover 2024 Q1 to 2039 Q4 (64 quarters), starting from 1 January 2024 (8.62 M robots).
# Reported years are 2025 to 2040 (16 years):
#   - stock[y]: stock on 1 January (2025 + y) -> 10 M on 1 Jan 2025 to 70 B on 1 Jan 2040
#   - in/out/collected[y]: annual flows for 1 January (2025 + y) = sum of 4 quarters of year (2024 + y)
FLOW_FIRST, FLOW_LAST = 2024, 2039
FIRST, LAST = 2025, 2040
N_YEARS = LAST - FIRST + 1                    # 16 reported Option 1 years: 2025..2040
QUARTERS = 4 * N_YEARS                        # 64 flow quarters: 2024 Q1..2039 Q4
DATING = 'stocks on 1 January, flows for the 1 January they build'

DAYS_A_YEAR = 365.25
FADE_TO_80 = 0.2
BASE_WH_PER_KG_2025 = 250.0                   # reference 2025 cell-level energy density (Wh/kg, R5)
TYPES = (1, 2, 3, 4, 5, 6)
RESEARCH_TYPE = 1
B2B_TYPES = (3, 5, 6)                         # B2B industrial / heavy / defense fleets (E46.1)
DISPERSED_TYPES = (1, 2, 4)                   # dispersed consumer / research / service fleets (E46.1)

JOINT_KINDS = tuple(kind for kind, mark in schemas.MARKS.items() if mark.isdigit())
BATTERY_KIND = 'battery'
UNITS = ('robots', 'joint sets', 'battery packs')
PARTS = tuple(schemas.TAKEN_PARTS)
GROUPS = tuple(schemas.TAKEN_APART)
GROUP_OF = schemas.TAKEN_GROUP
BODY_PART_MASK = np.array([GROUP_OF[p] == 'Body' for p in PARTS], dtype=bool)

SHARES_SHEET, SHARES_HEADING = 'Market Units & Shares 2025-2040', '2025 Share (%)'
TRAJECTORIES_SHEET = 'Material Trajectories 2025-2040'
RUNTIME_ROW, DENSITY_ROW, MASS_ROW = 'Runtime (hours)', 'Battery Energy Density (Wh/kg)', 'System Mass (kg)'
WORKBOOK_YEARS = (2025, 2030, 2035, 2040)

FLOWS = ('in', 'stock', 'out', 'collected')
UNIT_FILES = ('units_in', 'units_stock', 'units_out', 'units_collected')
ARTICLE_FILES = ('article_in', 'article_stock', 'article_out', 'article_collected')
ELEMENT_FILES = ('elements_in', 'elements_stock', 'elements_out', 'elements_collected')
UPSTREAM_FLOWS = ('in', 'stock', 'out')
UPSTREAM_FILES = ('upstream_in', 'upstream_stock', 'upstream_out')
UPSTREAM_ELEMENTS = tuple(mm.UPSTREAM_ELEMENTS)   # ('Si_11N', 'Ga', 'In')

SUMMARY, AXES_FILE, ELEMENTS_FILE = 'summary.csv', 'draws.txt', 'elements.txt'
RESOURCE_LIMITS_FILE = 'resource_limits.csv'
SENSITIVITY_FILE = 'sensitivity_summary.csv'
MACRO_SHOCK_FILE = 'macro_shock.npy'
UPSTREAM_ELEMENTS_FILE = 'upstream_elements.txt'

SHARE_QUANTITY = 'share of the robots built, %'
OVERVIEW, ELEMENTS_DIR = 'overview.png', 'elements'
DISTRIBUTIONS_DIR = 'distributions'
DISTRIBUTION_YEARS = (2025, 2030, 2035, 2040)

CHUNK = 2000
TOLERANCE = 1e-8
FLOOR = 1e-9                                  # numerical dust floor for ratios/shares

# Fallback USGS CSV parsing for commodities if missing from local element_reference.xlsx (B4: pinned year = 2025)
USGS_ROWS = {
    'Mg': {'production': ('Magnesium Metal', 'Smelter production: rounded', 1.0, 'magnesium metal from smelters'),
           'reserves': ('Magnesium Compounds', 'Reserves: rounded', 24.305 / 84.313,
                        'magnesite (gross weight) x 28.8\u00a0% magnesium by its formula, an estimate')},
    'Ti': {'production': ('Titanium Sponge Metal', 'Titanium sponge metal production: rounded', 1.0,
                          'titanium sponge metal'),
           'reserves': ('Titanium Mineral Concentrates', 'Reserves: ilmenite and rutile, rounded', 47.867 / 79.866,
                        'ilmenite and rutile (TiO2 content) x 59.9\u00a0% titanium by its formula, an estimate')},
    'In': {'production': ('Indium', 'Refinery production: rounded', 1.0, 'refined indium; USGS gives no reserves')},
}
USGS_UNITS = {'metric tons': 1e3, 'thousand metric tons': 1e6}
USGS_PLAIN = 'USGS MCS 2026'
ELEMENT_REFERENCE_ALIASES = {'Si_ferrosilicon': 'Si_met'}

# ------------------------------------------------------------------------------------------------------
# Step 1: Triangles, smooth Weibull survival, coupled parent-robot retirement (R6)
# ------------------------------------------------------------------------------------------------------


def triangle_cdf(x, low: float, mode: float, high: float):
    """Cumulative distribution function of a triangular distribution (low, mode, high)."""
    x = np.asarray(x, dtype=float)
    if high <= low:
        return (x >= low).astype(float)
    with np.errstate(divide='ignore', invalid='ignore'):
        rising = (x - low) ** 2 / ((high - low) * (mode - low)) if mode > low else np.ones_like(x)
        falling = 1.0 - (high - x) ** 2 / ((high - low) * (high - mode)) if high > mode else np.ones_like(x)
    return np.where(x <= low, 0.0, np.where(x >= high, 1.0, np.where(x <= mode, rising, falling)))


def triangle_ppf(u, low: float, mode: float, high: float):
    """Inverse CDF (quantile function) of a triangular distribution (low, mode, high)."""
    u = np.asarray(u, dtype=float)
    if high <= low:
        return np.full(u.shape, float(mode), dtype=float)
    cut = (mode - low) / (high - low)
    return np.where(u < cut, low + np.sqrt(np.maximum(u, 0.0) * (high - low) * (mode - low)),
                    high - np.sqrt(np.maximum(1.0 - u, 0.0) * (high - low) * (high - mode)))


def triangle_median(triangle: tuple) -> float:
    """Exact median of a triangular distribution (low, mode, high)."""
    return float(triangle_ppf(0.5, *triangle))


def survival(age, triangle: tuple, shape: float = 3.5):
    """Smooth Weibull survival evaluated at `age` calibrated to the median of `triangle` (R6)."""
    med = triangle_median(triangle)
    scale = mc.weibull_scale_from_median(med, shape)
    return mc.weibull_survival(age, scale, shape, tail_cutoff=1e-6)


def robot_survival(age, factor, lifetime: tuple, shape=3.5) -> np.ndarray:
    """Smooth Weibull survival of robots at `age` (years), one row per draw (R6).

    `lifetime` sets the nominal median lifetime `L50_nom = triangle_median(lifetime)`, `factor` applies the
    draw-level epistemic multiplier (`0.7 / 1.0 / 1.2`), and `shape` is the draw-level Weibull shape beta
    (`2.5 / 3.5 / 5.0`).
    """
    age_a = np.asarray(age, dtype=np.float64)
    fac = np.atleast_1d(np.asarray(factor, dtype=np.float64))
    beta = np.broadcast_to(np.atleast_1d(np.asarray(shape, dtype=np.float64)), fac.shape)
    l50 = triangle_median(lifetime) * fac
    scale = mc.weibull_scale_from_median(l50, beta)
    return mc.weibull_survival(age_a[None, :], scale[:, None], beta[:, None], tail_cutoff=1e-6)


def joint_survival(age, duty_hours, life_hours: tuple, factor=1.0, shape=3.5,
                   parent_survival: np.ndarray | None = None) -> np.ndarray:
    """Smooth Weibull survival of joint sets at `age` (years) with optional coupled parent-robot retirement (R6)."""
    age_a = np.asarray(age, dtype=np.float64)
    fac = np.atleast_1d(np.asarray(factor, dtype=np.float64))
    hours = np.broadcast_to(np.atleast_1d(np.asarray(duty_hours, dtype=np.float64)), fac.shape)
    beta = np.broadcast_to(np.atleast_1d(np.asarray(shape, dtype=np.float64)), fac.shape)
    l50_years = (triangle_median(life_hours) * fac) / np.maximum(hours * DAYS_A_YEAR, 1e-9)
    scale = mc.weibull_scale_from_median(l50_years, beta)
    surv = mc.weibull_survival(age_a[None, :], scale[:, None], beta[:, None], tail_cutoff=1e-6)
    if parent_survival is not None:
        surv = mc.coupled_survival(surv, parent_survival)
    return surv


def pack_mixture_survival(age, threshold, nmc_cycles: tuple, lfp_cycles: tuple,
                          lfp_share, cycles_per_day, factor=1.0, shape=3.5,
                          parent_survival: np.ndarray | None = None) -> np.ndarray:
    """Exact NMC/LFP chemistry-mixture smooth Weibull survival of battery packs at `age` (years), optionally
    coupled to parent-robot retirement (R6).

    Handles scalar or per-draw `cycles_per_day` (for stationary cohorts) cleanly.
    """
    age_a = np.asarray(age, dtype=np.float64)
    thr = np.atleast_1d(np.asarray(threshold, dtype=np.float64))
    n = thr.shape[0]
    fac = np.broadcast_to(np.atleast_1d(np.asarray(factor, dtype=np.float64)), (n,))
    beta = np.broadcast_to(np.atleast_1d(np.asarray(shape, dtype=np.float64)), (n,))
    w_lfp = np.clip(np.broadcast_to(np.atleast_1d(np.asarray(lfp_share, dtype=np.float64)), (n,)), 0.0, 1.0)
    cpd = np.maximum(np.broadcast_to(np.atleast_1d(np.asarray(cycles_per_day, dtype=np.float64)), (n,)), 1e-6)
    fade = np.maximum(1.0 - thr, 1e-6) / FADE_TO_80
    l50_nmc = (triangle_median(nmc_cycles) * fac * fade) / (cpd * DAYS_A_YEAR)
    l50_lfp = (triangle_median(lfp_cycles) * fac * fade) / (cpd * DAYS_A_YEAR)
    s_nmc = mc.weibull_survival(age_a[None, :], mc.weibull_scale_from_median(l50_nmc, beta)[:, None],
                                beta[:, None], tail_cutoff=1e-6)
    s_lfp = mc.weibull_survival(age_a[None, :], mc.weibull_scale_from_median(l50_lfp, beta)[:, None],
                                beta[:, None], tail_cutoff=1e-6)
    surv = (1.0 - w_lfp)[:, None] * s_nmc + w_lfp[:, None] * s_lfp
    if parent_survival is not None:
        surv = mc.coupled_survival(surv, parent_survival)
    return surv


def pack_survival(age, threshold, cycles_to_80: tuple, factor=1.0, shape=3.5,
                  cycles_per_day=1.0, parent_survival: np.ndarray | None = None) -> np.ndarray:
    """Single-chemistry smooth Weibull pack survival helper (NMC-only convenience wrapper around `pack_mixture_survival`)."""
    return pack_mixture_survival(age, threshold, cycles_to_80, cycles_to_80, 0.0,
                                 cycles_per_day, factor=factor, shape=shape,
                                 parent_survival=parent_survival)


# ------------------------------------------------------------------------------------------------------
# Step 2: Option 1 time grid & exact cohort stock-flow engine (stationary & vintage-varying)
# ------------------------------------------------------------------------------------------------------


def start_robots(robots: dict) -> float:
    """Robots in use on 1 January 2024 (start of 2024 Q1 under Option 1): `robots[2024]` if provided (8.62 M),
    else constant-rate back-extrapolation `robots[2025] / (robots[2026] / robots[2025])`."""
    if FLOW_FIRST in robots:
        return float(robots[FLOW_FIRST])
    return float(robots[FIRST]) / (float(robots[FIRST + 1]) / float(robots[FIRST]))


def targets(robots: dict) -> np.ndarray:
    """Baseline robots in use at the end of each quarter 2024 Q1 to 2039 Q4 (Option 1):
    geometric between consecutive 1 January stocks.
      - end of 2024 Q4 (`q = 3`)  = 1 January 2025 (`robots[2025] = 10 M`)
      - end of 2039 Q4 (`q = 63`) = 1 January 2040 (`robots[2040] = 70 B`)
    """
    out = np.empty(QUARTERS, dtype=np.float64)
    start_val = start_robots(robots)
    for q in range(QUARTERS):
        flow_year = FLOW_FIRST + q // 4
        k = q % 4 + 1
        before = float(robots[flow_year]) if flow_year in robots else start_val
        after = float(robots[flow_year + 1])
        out[q] = (before ** (1.0 - k / 4.0)) * (after ** (k / 4.0))
    return out


def ages(span: int) -> np.ndarray:
    """Age in years at quarter end of a cohort delivered at the midpoint k quarters earlier: (k + 0.5) / 4."""
    return (np.arange(span, dtype=np.float64) + 0.5) / 4.0


def mid_times() -> np.ndarray:
    """Midpoint of each simulated quarter, 2024 Q1 (2024.125) to 2039 Q4 (2039.875)."""
    return FLOW_FIRST + (np.arange(QUARTERS, dtype=np.float64) + 0.5) / 4.0


def end_times() -> np.ndarray:
    """End of each simulated quarter, 2024 Q1 (2024.25) to 2039 Q4 (2040.0 = 1 January 2040)."""
    return FLOW_FIRST + (np.arange(QUARTERS, dtype=np.float64) + 1.0) / 4.0


def share_times() -> np.ndarray:
    """1 January 2024 (start stock) followed by the midpoints of all 64 flow quarters (65 timestamps)."""
    return np.concatenate([[float(FLOW_FIRST)], mid_times()])


SHARE_TIMES = share_times()


def lookback_quarters(flow) -> int:
    """Pre-2024 lookback quarters needed so the smooth Weibull survival tail reaches `< 1e-6` (zero truncation)."""
    max_l50 = triangle_median(flow.robot_lifetime_years) * flow.lifetime_factor[2]
    min_beta = max(float(flow.weibull_shape[0]), 0.5)
    # S(a) = exp(-ln(2) * (a/L50)^beta) = 1e-6 => a = L50 * (ln(1e6)/ln(2))^(1/beta)
    max_age = max_l50 * ((math.log(1e6) / math.log(2.0)) ** (1.0 / min_beta))
    return min(max(int(math.ceil(4.0 * max_age)) + 2, 48), 160)


class Flows(NamedTuple):
    """One stock, quarter by quarter (2024 Q1..2039 Q4), in every draw of a chunk (n draws)."""
    past: np.ndarray     # n × before: arrivals prior to 1 Jan 2024, oldest first
    start: np.ndarray    # n: in use on 1 January 2024
    built: np.ndarray    # n × QUARTERS: quarterly inflow
    stock: np.ndarray    # n × QUARTERS: quarterly end stock
    gone: np.ndarray     # n × QUARTERS: quarterly outflow (computed cohort-by-cohort apart from stock)


def cohorts(survive: np.ndarray, start, growth: float, target=None, inflow=None, past=None) -> Flows:
    """Cohort-tracked stock and flow quarter by quarter with stationary survival curve `survive` (`1 × span` or `n × span`).

    Conserves mass identically (`before + built - gone == stock` to `< 1e-12`).
    """
    survive = np.atleast_2d(np.asarray(survive, dtype=np.float64))
    rows, span = survive.shape
    before = span - QUARTERS
    n = (target if target is not None else inflow).shape[0]
    start_a = np.broadcast_to(np.asarray(start, dtype=np.float64), (n,)).astype(np.float64)
    if past is None:
        p = np.arange(before, 0, -1)
        weights = growth ** (-(p - 0.5) / 4.0)
        per_unit = np.maximum((weights * survive[:, p - 1]).sum(axis=1), 1e-30)
        past_a = start_a[:, None] * weights[None, :] / per_unit[:, None]
    else:
        past_a = np.broadcast_to(np.asarray(past, dtype=np.float64), (n, before)).astype(np.float64)
    history = np.concatenate([past_a, np.zeros((n, QUARTERS), dtype=np.float64)], axis=1)
    built, stock, gone = (np.empty((n, QUARTERS), dtype=np.float64) for _ in range(3))
    own = np.maximum(survive[:, 0], 1e-12)
    for q in range(QUARTERS):
        now = before + q
        k = now - np.arange(now)
        if rows == 1:
            held = history[:, :now] @ survive[0, k]
            lost = history[:, :now] @ (survive[0, k - 1] - survive[0, k])
        else:
            held = (history[:, :now] * survive[:, k]).sum(axis=1)
            lost = (history[:, :now] * (survive[:, k - 1] - survive[:, k])).sum(axis=1)
        new = inflow[:, q] if target is None else np.maximum(0.0, (target[:, q] - held) / own)
        history[:, now] = new
        built[:, q] = new
        stock[:, q] = held + new * own
        gone[:, q] = lost + new * (1.0 - own)
    return Flows(np.array(past_a), start_a, built, stock, gone)


def vintage_scaled_flows(f: Flows, survive: np.ndarray, vintage_factor: np.ndarray) -> Flows:
    """Apply build-quarter cohort vintage factor `vintage_factor` (`n × QUARTERS`, with `1.0` for all pre-2024 cohorts)
    to an already-computed `Flows` object while preserving EXACT cohort mass conservation `< 1e-12` (R5 lightweighting)."""
    survive = np.atleast_2d(np.asarray(survive, dtype=np.float64))
    rows, span = survive.shape
    before = span - QUARTERS
    n = f.built.shape[0]
    vf = np.asarray(vintage_factor, dtype=np.float64)
    if vf.ndim == 1:
        vf = np.broadcast_to(vf[None, :], (n, QUARTERS))
    history = np.concatenate([f.past, f.built * vf], axis=1)
    built = f.built * vf
    stock = np.empty((n, QUARTERS), dtype=np.float64)
    gone = np.empty((n, QUARTERS), dtype=np.float64)
    own = survive[:, 0]
    for q in range(QUARTERS):
        now = before + q
        k = now - np.arange(now)
        if rows == 1:
            held = history[:, :now] @ survive[0, k]
            lost = history[:, :now] @ (survive[0, k - 1] - survive[0, k])
        else:
            held = (history[:, :now] * survive[:, k]).sum(axis=1)
            lost = (history[:, :now] * (survive[:, k - 1] - survive[:, k])).sum(axis=1)
        stock[:, q] = held + built[:, q] * own
        gone[:, q] = lost + built[:, q] * (1.0 - own)
    return Flows(f.past.copy(), f.start.copy(), built, stock, gone)


def cohorts_packs_timevarying(
    start: np.ndarray,
    growth: float,
    target: np.ndarray,
    l50_nmc_by_birth: np.ndarray,
    l50_lfp_by_birth: np.ndarray,
    lfp_share: np.ndarray,
    beta_pack: np.ndarray,
    robot_survive: np.ndarray,
    before: int,
) -> Flows:
    """Cohort-tracked battery-pack stock and flow with cohort-vintage daily cycle rates (evolving 2025->2040 energy
    density), exact NMC/LFP mixture Weibull survival, and coupled parent-robot retirement (R5 + R6).

    `l50_nmc_by_birth` and `l50_lfp_by_birth` have shape `(n, before + QUARTERS)`: each cohort keeps the cell energy
    density of its build quarter across its service life. Exact mass balance `< 1e-12` is guaranteed.
    """
    n = target.shape[0]
    span = before + QUARTERS
    start_a = np.broadcast_to(np.asarray(start, dtype=np.float64), (n,)).astype(np.float64)
    w_lfp = np.clip(np.asarray(lfp_share, dtype=np.float64), 0.0, 1.0)
    w_nmc = 1.0 - w_lfp
    beta = np.asarray(beta_pack, dtype=np.float64)
    ln2_inv_beta = math.log(2.0) ** (-1.0 / beta)
    scale_nmc = np.maximum(l50_nmc_by_birth * ln2_inv_beta[:, None], 1e-9)
    scale_lfp = np.maximum(l50_lfp_by_birth * ln2_inv_beta[:, None], 1e-9)

    def _surv(age_vec: np.ndarray, birth_slice: slice, age_idx: np.ndarray) -> np.ndarray:
        """Vectorized `(n, m)` coupled NMC/LFP survival for `birth_slice` cohorts at `age_vec` (years)."""
        a = age_vec[None, :]
        sn = mc.weibull_survival(a, scale_nmc[:, birth_slice], beta[:, None], tail_cutoff=1e-6)
        sl = mc.weibull_survival(a, scale_lfp[:, birth_slice], beta[:, None], tail_cutoff=1e-6)
        mix = w_nmc[:, None] * sn + w_lfp[:, None] * sl
        return mix * robot_survive[:, age_idx]

    # Pre-2024 cohorts calibrated to hold `start` on 1 Jan 2024
    p = np.arange(before, 0, -1)
    weights = growth ** (-(p - 0.5) / 4.0)
    age_init = (p - 0.5) / 4.0
    s_init = _surv(age_init, slice(0, before), p - 1)
    per_unit = np.maximum((s_init * weights[None, :]).sum(axis=1), 1e-30)
    past_a = start_a[:, None] * weights[None, :] / per_unit[:, None]

    history = np.concatenate([past_a, np.zeros((n, QUARTERS), dtype=np.float64)], axis=1)
    built = np.empty((n, QUARTERS), dtype=np.float64)
    stock = np.empty((n, QUARTERS), dtype=np.float64)
    gone = np.empty((n, QUARTERS), dtype=np.float64)

    age_all = ages(span)
    s_prev = s_init                                           # survival of cohorts 0..before-1 at start of q=0
    for q in range(QUARTERS):
        now = before + q
        k_idx = now - np.arange(now)                          # ages in quarters (1..now)
        s_now = _surv(age_all[k_idx], slice(0, now), k_idx)
        held = (history[:, :now] * s_now).sum(axis=1)
        lost = (history[:, :now] * np.maximum(s_prev - s_now, 0.0)).sum(axis=1)
        # Survival of cohort born in quarter q at end of quarter q (age = 0.125 yr, k = 0)
        s_own = _surv(age_all[:1], slice(now, now + 1), np.array([0]))[:, 0]
        s_own_safe = np.maximum(s_own, 1e-12)
        new = np.maximum(0.0, (target[:, q] - held) / s_own_safe)
        history[:, now] = new
        built[:, q] = new
        stock[:, q] = held + new * s_own
        gone[:, q] = lost + new * (1.0 - s_own)
        s_prev = np.concatenate([s_now, s_own[:, None]], axis=1)
    return Flows(past_a, start_a, built, stock, gone)


# ------------------------------------------------------------------------------------------------------
# Step 3: Workbook shares, trajectories, physical pack sizing & lightweighting (R5)
# ------------------------------------------------------------------------------------------------------


def workbook_rows(params: Params) -> tuple:
    """From `data.workbook`: each robot type's shares of shipments (`Market Units & Shares 2025-2040`) and runtime or
    battery energy density trajectory (`Material Trajectories 2025-2040`)."""
    book = openpyxl.load_workbook(absolute(params.data.workbook), read_only=True, data_only=True)
    rows = list(book[SHARES_SHEET].iter_rows(values_only=True))
    head = next((k for k, r in enumerate(rows) if any(schemas.text(c) == SHARES_HEADING for c in r)), None)
    shares = {}
    if head is not None:
        at = [schemas.text(c) for c in rows[head]].index(SHARES_HEADING)
        for row in rows[head + 1:]:
            found = schemas.numbered(row[0])
            if not found:
                break
            shares[found[0]] = tuple(schemas.number(row[at + k]) for k in range(len(WORKBOOK_YEARS)))
    trajectories = {}
    for row in book[TRAJECTORIES_SHEET].iter_rows(values_only=True):
        found = schemas.numbered(row[0]) if row else None
        name = schemas.text(row[2]) if found and len(row) > 2 else ''
        if name in (RUNTIME_ROW, DENSITY_ROW):
            trajectories[found[0]] = (name, tuple(schemas.number(v) for v in row[3:3 + len(WORKBOOK_YEARS)]))
    book.close()
    missing = [t for t in TYPES if t not in shares or None in shares[t] or t not in trajectories
               or trajectories[t][1][0] is None]
    if missing:
        raise ValueError(f'{params.data.workbook}: robot type(s) {missing} have no share in each year of '
                         f'{WORKBOOK_YEARS} (sheet {SHARES_SHEET!r}) or no runtime or battery energy density of '
                         f'{FIRST} (sheet {TRAJECTORIES_SHEET!r}).')
    return shares, trajectories


def workbook_mass_trajectories(params: Params) -> dict:
    """Read `System Mass (kg)` rows (2025–2040) per robot type from `Material Trajectories 2025-2040` for R5
    stochastic structural lightweighting (`{type: (m2025, m2030, m2035, m2040)}`)."""
    book = openpyxl.load_workbook(absolute(params.data.workbook), read_only=True, data_only=True)
    masses = {}
    for row in book[TRAJECTORIES_SHEET].iter_rows(values_only=True):
        found = schemas.numbered(row[0]) if row else None
        name = schemas.text(row[2]) if found and len(row) > 2 else ''
        if name == MASS_ROW:
            masses[found[0]] = tuple(schemas.number(v) for v in row[3:3 + len(WORKBOOK_YEARS)])
    book.close()
    for t in TYPES:
        if t not in masses or masses[t][0] is None:
            masses[t] = (1.0, 1.0, 1.0, 1.0)
    return masses


def along(times: np.ndarray, values: tuple) -> np.ndarray:
    """Piecewise-linear interpolation through WORKBOOK_YEARS (1 January of each), flat-extrapolated outside."""
    known = [(y, v) for y, v in zip(WORKBOOK_YEARS, values) if v is not None]
    return np.interp(times, [y for y, _ in known], [v for _, v in known])


def between(pairs: tuple, times: np.ndarray) -> np.ndarray:
    """Linear interpolation between `((y1, v1), (y2, v2))` (flat outside `[y1, y2]`)."""
    (first_year, first), (last_year, last) = pairs
    return np.interp(times, [first_year, last_year], [first, last])


def type_modes(params: Params, shares: dict, times: np.ndarray) -> np.ndarray:
    """Baseline mode market share of each robot type at `times` (`6 × len(times)`), summing identically to `1.0`."""
    out = np.empty((len(TYPES), times.size), dtype=np.float64)
    research = TYPES.index(RESEARCH_TYPE)
    out[research] = between(params.stock_and_flow.research_share, times)
    others = [k for k, t in enumerate(TYPES) if t != RESEARCH_TYPE]
    for k in others:
        out[k] = along(times, shares[TYPES[k]])
    out[others] *= (1.0 - out[research]) / out[others].sum(axis=0)
    return out


def type_spread(params: Params, times: np.ndarray) -> np.ndarray:
    """Desired 95 % relative half-width of each robot type's share at `times` (10 % in 2025 -> 30 % in 2040)."""
    return between(params.stock_and_flow.type_share_spread, times)


def draw_type_shares_chunk(params: Params, shares: dict, n: int, rng: np.random.Generator,
                           times: np.ndarray = SHARE_TIMES) -> np.ndarray:
    """Draw `(n, len(times), 6)` symmetric logistic-normal AR(1) market-share trajectories summing to `1.0` (R7).

    Eliminates legacy residual-type-3 asymmetry, `-0.25` singularity, and correlation sign-flip; runs per chunk in
    O(1) RAM.
    """
    modes = type_modes(params, shares, times)          # (6, T)
    spread = type_spread(params, times)                # (T,)
    return mc.symmetric_logistic_normal_simplex(rng, modes.T, spread, n, rho_time=0.995)


def energy_density_gain(wh_2040: np.ndarray, times: np.ndarray) -> np.ndarray:
    """Cell specific-energy gain ratio `e_cell(d, t) / 250 Wh/kg` from 2025 to 2040 (`n × len(times)`)."""
    frac = np.clip((np.asarray(times, dtype=np.float64) - 2025.0) / 15.0, 0.0, 1.0)
    e_t = BASE_WH_PER_KG_2025 + frac[None, :] * (np.asarray(wh_2040, dtype=np.float64)[:, None] - BASE_WH_PER_KG_2025)
    return np.maximum(e_t / BASE_WH_PER_KG_2025, 0.5)


def lightweighting_factors(mass_trajectories: dict, lw_realization: np.ndarray, times: np.ndarray) -> np.ndarray:
    """Cohort-vintage structural lightweighting multiplier `(6, n, len(times))` (R5).

    At `t <= 2025` equals `1.0`; by `t = 2040` achieves `lw_realization ~ Tri(0.25, 0.50, 0.80)` of the workbook's
    `System Mass (kg)` reduction (`-24 %` to `-39 %`, Type 6 flat `0 %`).
    """
    n = lw_realization.shape[0]
    out = np.empty((len(TYPES), n, times.size), dtype=np.float64)
    real = np.asarray(lw_realization, dtype=np.float64)[:, None]
    for k, t in enumerate(TYPES):
        m_curve = along(times, mass_trajectories[t])
        m_2025 = float(mass_trajectories[t][0])
        frac_cut = np.clip(1.0 - m_curve / max(m_2025, 1e-9), 0.0, 0.9)
        out[k] = 1.0 - real * frac_cut[None, :]
    return out


def active_swap_packs_and_cycles(
    pack_kwh_2025: np.ndarray,
    power_w: np.ndarray,
    duty_hours: np.ndarray,
    charge_hours: np.ndarray,
    buffer_factor: np.ndarray,
    density_gain: np.ndarray,
) -> tuple[np.ndarray, np.ndarray, np.ndarray]:
    """Little's Law active continuous-swap packs per robot, runtime (h), and exact daily cycles per pack (R5 & R6).

    Inputs (for one robot type across `n` draws and `T` timestamps):
      - `pack_kwh_2025`: `(n,)` drawn fleet-average pack energy (kWh) from stage 02
      - `power_w`: `(n,)` drawn average operating power (W)
      - `duty_hours`: `(n,)` drawn active operating hours per day
      - `charge_hours`: `(n,)` drawn pack recharge time (h)
      - `buffer_factor`: `(n,)` drawn fleet spare-pack buffer multiplier
      - `density_gain`: `(n, T)` cell specific-energy ratio `e_cell(t) / 250`

    Returns `(packs, t_run, cycles_per_day)`, each shape `(n, T)`.
    """
    t_run_2025 = np.maximum(pack_kwh_2025, 1e-3) / np.maximum(power_w / 1000.0, 1e-3)
    t_run = t_run_2025[:, None] * density_gain                                  # (n, T)
    h = duty_hours[:, None]
    tc = charge_hours[:, None]
    buf = buffer_factor[:, None]
    single_ok = (h <= t_run) & ((24.0 - h) >= tc)
    packs = np.where(single_ok, 1.0, np.maximum(1.0, (1.0 + tc / t_run) * buf))
    cycles_per_day = h / np.maximum(t_run * packs, 1e-9)
    return packs, t_run, cycles_per_day


def runtimes(params: Params, trajectories: dict, times: np.ndarray) -> np.ndarray:
    """Legacy fallback pack runtime (h) from workbook trajectories when `fleet_pack_kwh.npy` is absent."""
    given = dict(params.stock_and_flow.runtime_2025_hours)
    out = np.empty((len(TYPES), times.size), dtype=np.float64)
    for k, t in enumerate(TYPES):
        name, values = trajectories[t]
        out[k] = along(times, values) if name == RUNTIME_ROW else given[t] * along(times, values) / values[0]
    return out


# ------------------------------------------------------------------------------------------------------
# Step 4: Reading stage 02 hierarchical fleet outputs (R1) with legacy taken_apart fallback
# ------------------------------------------------------------------------------------------------------


def unit_of(kind: str) -> int:
    """Unit carrying a legacy part kind: 1 = joint sets, 2 = battery packs, 0 = robots."""
    return 1 if kind in JOINT_KINDS else 2 if kind == BATTERY_KIND else 0


class TypeComposition(NamedTuple):
    """Per-type stage 02 material inputs mapped onto canonical `(UNITS, PARTS, elements)`."""
    mode: str                         # 'fleet' (R1 Dirichlet fleet averages) or 'legacy' (taken_apart)
    draws: int
    data: np.ndarray                  # memmap: fleet (N, n_up, E_src) or legacy (N, n_cols)
    mapping: object                   # fleet: (unit_idx, part_idx, col_perm) or legacy: places matrix
    pack_kwh: np.ndarray | None       # (N,) kWh per pack (fleet mode)
    chem_share: np.ndarray | None     # (N, 2) [nmc, lfp] (fleet mode)
    upstream: np.ndarray | None       # (N, 3) ['Si_11N', 'Ga', 'In'] kg per robot (fleet mode)


def robot_parts(params: Params) -> tuple:
    """Read stage 02's per-type material draws for all six robot types.

    Prefers Phase 3 hierarchical Dirichlet fleet-average bundles (`fleet_taken_apart.npy` + `fleet_unit_parts.txt` +
    `fleet_elements.txt` + `fleet_pack_kwh.npy` + `fleet_chemistry_share.npy` + `fleet_upstream.npy`, R1 Option A);
    automatically falls back to legacy `parts_taken_apart/<folder>/taken_apart.npy` when fleet files are absent
    (e.g. compact synthetic unit-test fixtures).

    Returns `({type: TypeComposition}, elements, {type: name})`.
    """
    book = schemas.read_workbook(absolute(params.data.workbook), params)
    kinds = {name: kind for kind, (name, _) in schemas.KINDS.items()}
    unit_lookup = {u: i for i, u in enumerate(UNITS)}
    out, names, elements, draws = {}, {}, None, None

    for category in book.categories:
        t = category.number
        folder = composition.folder_name(category)
        comp_dir = os.path.join(absolute(params.output.composition_dir), folder)
        fleet_npy = os.path.join(comp_dir, 'fleet_taken_apart.npy')
        fleet_up_txt = os.path.join(comp_dir, 'fleet_unit_parts.txt')
        fleet_el_txt = os.path.join(comp_dir, 'fleet_elements.txt')

        if os.path.exists(fleet_npy) and os.path.exists(fleet_up_txt) and os.path.exists(fleet_el_txt):
            with open(fleet_el_txt, encoding='utf-8') as fh:
                src_symbols = [ln.strip() for ln in fh if ln.strip()]
            canon_symbols = composition.element_order(src_symbols)
            with open(fleet_up_txt, encoding='utf-8') as fh:
                up_lines = [ln.strip() for ln in fh if ln.strip()]
            arr = np.load(fleet_npy, mmap_mode='r')
            if arr.ndim != 3 or arr.shape[1] != len(up_lines) or arr.shape[2] != len(src_symbols):
                raise ValueError(f'robot type {t}: fleet_taken_apart.npy shape {arr.shape} does not match '
                                 f'({len(up_lines)}, {len(src_symbols)}).')
            if elements is None:
                elements, draws = canon_symbols, arr.shape[0]
            if canon_symbols != elements or arr.shape[0] != draws:
                raise ValueError(f'robot type {t}: draws ({arr.shape[0]}) or elements differ from type '
                                 f'{book.categories[0].number}; run 02 for all six types.')
            unit_idx, part_idx = [], []
            for line in up_lines:
                pieces = line.split(': ', 1)
                if len(pieces) != 2 or pieces[0] not in unit_lookup or pieces[1] not in PARTS:
                    raise ValueError(f'robot type {t}: fleet slice {line!r} is no unit and part.')
                unit_idx.append(unit_lookup[pieces[0]])
                part_idx.append(PARTS.index(pieces[1]))
            col_perm = np.array([src_symbols.index(e) for e in elements], dtype=np.int64)
            kwh_path = os.path.join(comp_dir, 'fleet_pack_kwh.npy')
            chem_path = os.path.join(comp_dir, 'fleet_chemistry_share.npy')
            up_path = os.path.join(comp_dir, 'fleet_upstream.npy')
            pack_kwh = np.load(kwh_path, mmap_mode='r') if os.path.exists(kwh_path) else None
            chem_share = np.load(chem_path, mmap_mode='r') if os.path.exists(chem_path) else None
            upstream = np.load(up_path, mmap_mode='r') if os.path.exists(up_path) else None
            out[t] = TypeComposition(
                mode='fleet', draws=arr.shape[0], data=arr,
                mapping=(np.array(unit_idx, dtype=np.int64), np.array(part_idx, dtype=np.int64), col_perm),
                pack_kwh=pack_kwh, chem_share=chem_share, upstream=upstream,
            )
            names[t] = category.name
        else:
            # Legacy fallback (`taken_apart.npy` + `elements.txt`)
            with open(os.path.join(comp_dir, 'elements.txt'), encoding='utf-8') as handle:
                symbols = [ln.strip() for ln in handle if ln.strip()]
            apart = os.path.join(absolute(params.output.parts_dir), folder)
            with open(os.path.join(apart, 'taken_apart.txt'), encoding='utf-8') as handle:
                columns = [ln.strip() for ln in handle if ln.strip()]
            values = np.load(os.path.join(apart, 'taken_apart.npy'), mmap_mode='r')
            if elements is None:
                elements, draws = symbols, values.shape[0]
            if symbols != elements or values.shape[0] != draws:
                raise ValueError(f'robot type {t}: its draws ({values.shape[0]}) or elements differ from '
                                 f"robot type {book.categories[0].number}'s; run 02 for all six types.")
            if values.shape[1] != len(columns):
                raise ValueError(f"robot type {t}: 02's table taken_apart has {values.shape[1]} columns, its "
                                 f'list {len(columns)}; run 02 again.')
            places = np.zeros((len(columns), len(UNITS) * len(PARTS) * len(elements)), dtype=np.float64)
            for c, column in enumerate(columns):
                words = column.split(': ')
                kind = kinds.get(words[0]) if len(words) == 3 else None
                if kind is None or words[1] not in PARTS or words[2] not in elements:
                    raise ValueError(f'robot type {t}: the column {column!r} of 02 is no kind, part and element.')
                places[c, (unit_of(kind) * len(PARTS) + PARTS.index(words[1])) * len(elements)
                       + elements.index(words[2])] = 1.0
            out[t] = TypeComposition(
                mode='legacy', draws=values.shape[0], data=values, mapping=places,
                pack_kwh=None, chem_share=None, upstream=None,
            )
            names[t] = category.name

    if sorted(out) != list(TYPES):
        raise ValueError(f'the workbook holds robot types {sorted(out)}, not {list(TYPES)}.')
    return out, elements, names


def chunk_unit_masses(tc: TypeComposition, rows: slice, n_elements: int) -> np.ndarray:
    """Material mass per unit of one robot type for draw slice `rows`: shape `(n_chunk, 3, len(PARTS), n_elements)`."""
    n = rows.stop - rows.start
    if tc.mode == 'fleet':
        u_idx, p_idx, col_perm = tc.mapping
        blk = np.asarray(tc.data[rows], dtype=np.float64)[:, :, col_perm]      # (n, n_up, E)
        mat = np.zeros((n, len(UNITS), len(PARTS), n_elements), dtype=np.float64)
        for s_i in range(len(u_idx)):
            mat[:, u_idx[s_i], p_idx[s_i], :] += blk[:, s_i, :]
        return mat
    raw = np.asarray(tc.data[rows], dtype=np.float64) @ tc.mapping
    return raw.reshape(n, len(UNITS), len(PARTS), n_elements)


# ------------------------------------------------------------------------------------------------------
# Step 5: Chunk simulation, mass-balance verification & annual aggregation
# ------------------------------------------------------------------------------------------------------


def count(
    params: Params,
    shares_chunk: np.ndarray,
    growth_mult_chunk: np.ndarray,
    mass_trajectories: dict,
    trajectories: dict,
    threshold: np.ndarray,
    robot_factor: np.ndarray,
    pack_factor: np.ndarray,
    joint_factor: np.ndarray,
    beta_robot: np.ndarray,
    beta_joint: np.ndarray,
    beta_pack: np.ndarray,
    duty_hours: np.ndarray,
    power_w: np.ndarray,
    charge_hours: np.ndarray,
    buffer_factor: np.ndarray,
    wh_2040: np.ndarray,
    lw_real: np.ndarray,
    pack_kwh_chunk: dict,
    lfp_share_chunk: dict,
    eol_b2b: np.ndarray,
    eol_disp: np.ndarray,
) -> tuple[dict, dict, dict, dict, np.ndarray]:
    """Compute Option 1 quarterly cohorts for one chunk (`n` draws) across all 6 robot types.

    Returns `(counted, body_light, needs, eol_rates, target_chunk)` where:
      - `counted[(unit, type)]` holds `Flows` (`('article', 0)`, `('robots', t)`, `('joint sets', t)`, `('battery packs', t)`)
      - `body_light[t]` holds vintage-lightweighted `Flows` for unit 0 Body structural parts (exact mass balance)
      - `needs[t]` holds quarterly battery pack requirement (`n × QUARTERS`)
      - `eol_rates[t]` holds per-draw collection rate (`n,`)
      - `target_chunk` holds AR(1)-perturbed total robot target (`n × QUARTERS`)
    """
    flow = params.stock_and_flow
    robots_map = {int(year): float(v) for year, v in flow.robots}
    first = start_robots(robots_map)
    growth = float(robots_map[FIRST]) / first
    n = shares_chunk.shape[0]
    before = lookback_quarters(flow)
    span = before + QUARTERS
    age = ages(span)

    r_surv = robot_survival(age, robot_factor, flow.robot_lifetime_years, shape=beta_robot)
    base_t = targets(robots_map)
    target_chunk = base_t[None, :] * np.asarray(growth_mult_chunk, dtype=np.float64)

    counted, body_light, needs, eol_rates = {}, {}, {}, {}
    total = cohorts(r_surv, first, growth, target=target_chunk)
    counted[('article', 0)] = total

    start_shares = shares_chunk[:, 0, :]                     # (n, 6) on 1 Jan 2024
    built_shares = shares_chunk[:, 1:, :]                    # (n, 64, 6) for 2024 Q1..2039 Q4

    # Time arrays for battery energy density & lightweighting
    q_mids = mid_times()
    q_ends = end_times()
    all_birth_times = np.concatenate([np.full(before, float(FLOW_FIRST)), q_mids])
    gain_ends = energy_density_gain(wh_2040, q_ends)          # (n, 64)
    gain_start = energy_density_gain(wh_2040, np.array([float(FLOW_FIRST)]))   # (n, 1) = 1.0
    gain_births = energy_density_gain(wh_2040, all_birth_times)                # (n, span)
    lw_mid = lightweighting_factors(mass_trajectories, lw_real, q_mids)        # (6, n, 64)
    fallback_rt = runtimes(params, trajectories, np.array([float(FIRST)]))[:, 0]

    for k, t in enumerate(TYPES):
        start_t = first * start_shares[:, k]
        robots_t = cohorts(r_surv, start_t, growth, inflow=total.built * built_shares[:, :, k],
                           past=total.past * start_shares[:, k:k + 1])
        counted[('robots', t)] = robots_t
        body_light[t] = vintage_scaled_flows(robots_t, r_surv, lw_mid[k])

        j_surv = joint_survival(age, duty_hours[:, k], flow.joint_life_hours,
                                factor=joint_factor, shape=beta_joint, parent_survival=r_surv)
        counted[('joint sets', t)] = cohorts(j_surv, start_t, growth, target=robots_t.stock)

        # Coupled pack runtime, Little's Law active swap packs, and exact daily cycle rate
        if pack_kwh_chunk.get(t) is not None:
            kwh_2025 = np.asarray(pack_kwh_chunk[t], dtype=np.float64)
            p_w = power_w[:, k]
        else:
            # Synthetic fallback: choose pack_kwh so T_run_2025 == fallback_rt[k]
            p_w = power_w[:, k]
            kwh_2025 = fallback_rt[k] * (p_w / 1000.0)

        packs_end, _, _ = active_swap_packs_and_cycles(
            kwh_2025, p_w, duty_hours[:, k], charge_hours, buffer_factor, gain_ends)
        packs_init, _, _ = active_swap_packs_and_cycles(
            kwh_2025, p_w, duty_hours[:, k], charge_hours, buffer_factor, gain_start)
        _, _, cpd_births = active_swap_packs_and_cycles(
            kwh_2025, p_w, duty_hours[:, k], charge_hours, buffer_factor, gain_births)

        needs[t] = robots_t.stock * packs_end
        lfp_sh = (np.asarray(lfp_share_chunk[t], dtype=np.float64)
                  if lfp_share_chunk.get(t) is not None else np.zeros(n, dtype=np.float64))
        fade = np.maximum(1.0 - threshold, 1e-6) / FADE_TO_80
        l50_nmc = (triangle_median(flow.battery_cycles_to_80) * pack_factor * fade)[:, None] / (
            np.maximum(cpd_births, 1e-6) * DAYS_A_YEAR)
        l50_lfp = (triangle_median(flow.lfp_cycles_to_80) * pack_factor * fade)[:, None] / (
            np.maximum(cpd_births, 1e-6) * DAYS_A_YEAR)
        counted[('battery packs', t)] = cohorts_packs_timevarying(
            start_t * packs_init[:, 0], growth, needs[t], l50_nmc, l50_lfp, lfp_sh,
            beta_pack, r_surv, before)
        eol_rates[t] = eol_b2b if t in B2B_TYPES else eol_disp

    return counted, body_light, needs, eol_rates, target_chunk


def check(params: Params, counted: dict, body_light: dict, needs: dict, target_chunk: np.ndarray) -> list:
    """Verify exact cohort mass balance, non-negativity, Option 1 target parity, and cross-unit consistency."""
    faults = []
    robots_map = {int(year): float(v) for year, v in params.stock_and_flow.robots}
    for (unit, t), f in counted.items():
        what = f'{unit} of robot type {t}' if t else 'all robots'
        scale = max(float(np.abs(f.stock).max()), 1.0)
        before = np.concatenate([f.start[:, None], f.stock[:, :-1]], axis=1)
        gap = float(np.abs(before + f.built - f.gone - f.stock).max())
        if gap > TOLERANCE * scale:
            faults.append(f'{what}: stock before + built - retired is not stock (gap {gap:.3g} of {scale:.3g}).')
        if (f.built < -TOLERANCE * scale).any() or (f.gone < -TOLERANCE * scale).any():
            faults.append(f'{what}: a flow below 0.')
    for t, bl in body_light.items():
        scale = max(float(np.abs(bl.stock).max()), 1.0)
        before = np.concatenate([bl.start[:, None], bl.stock[:, :-1]], axis=1)
        gap = float(np.abs(before + bl.built - bl.gone - bl.stock).max())
        if gap > TOLERANCE * scale:
            faults.append(f'lightweighted body of robot type {t}: mass balance gap {gap:.3g} of {scale:.3g}.')

    article = counted[('article', 0)]
    first = start_robots(robots_map)
    if float(np.abs(article.start - first).max()) > TOLERANCE * first:
        faults.append(f'robots on 1 January {FLOW_FIRST} are not {first:,.0f}.')
    # Stock always >= target (exact equality whenever built > 0)
    if (article.stock < target_chunk - TOLERANCE * np.maximum(target_chunk, 1.0)).any():
        faults.append('robots in use fell below the quarterly target trajectory.')
    active_build = article.built > 0.0
    if active_build.any():
        gap_t = float(np.abs(article.stock[active_build] - target_chunk[active_build]).max())
        if gap_t > TOLERANCE * float(target_chunk.max()):
            faults.append(f'robots in use missed target while building (gap {gap_t:.3g}).')

    scale = max(float(article.stock.max()), 1.0)
    if float(np.abs(sum(counted[('robots', t)].stock for t in TYPES) - article.stock).max()) > TOLERANCE * scale:
        faults.append("the six robot types' stocks do not add up to the total fleet.")
    for t in TYPES:
        if float(np.abs(counted[('joint sets', t)].stock - counted[('robots', t)].stock).max()) > TOLERANCE * scale:
            faults.append(f'robot type {t}: joint sets in use do not equal robots in use.')
        if (counted[('battery packs', t)].stock < needs[t] - TOLERANCE * max(float(needs[t].max()), 1.0)).any():
            faults.append(f'robot type {t}: fewer battery packs in use than active swap requires.')
    return faults


def years_of(f: Flows, eol_rate: np.ndarray | None = None) -> tuple:
    """Aggregate Option 1 quarterly flows (2024 Q1..2039 Q4) into the 16 reported years (2025..2040):
      - `in`: annual sum for 1 Jan y (four quarters of year y - 1)
      - `stock`: stock on 1 Jan y (end of Q4 of year y - 1)
      - `out`: annual sum for 1 Jan y
      - `collected`: `out * eol_rate` (when `eol_rate` given, else `0.0`)
    """
    n = f.built.shape[0]
    built_y = f.built.reshape(n, N_YEARS, 4).sum(axis=2)
    stock_y = f.stock[:, 3::4]
    gone_y = f.gone.reshape(n, N_YEARS, 4).sum(axis=2)
    coll_y = gone_y * np.asarray(eol_rate, dtype=np.float64)[:, None] if eol_rate is not None else np.zeros_like(gone_y)
    return built_y, stock_y, gone_y, coll_y


# ------------------------------------------------------------------------------------------------------
# Step 6: Local world production and reserves references (B4 / R8) & resource_limits.csv (R6)
# ------------------------------------------------------------------------------------------------------


def references(params: Params) -> tuple[dict, dict]:
    """Read local `data/raw/element_reference.xlsx` (all 38 elements, 100% public USGS/SEMI) and fill any remaining
    gaps from `data/raw/MCS2026_Commodities_Data.csv` pinned to `params.stock_and_flow.usgs_reference_year` (2025,
    fixing B4 and preventing duplicate notes)."""
    values, notes = {}, {}
    ref_path = absolute(params.data.element_reference)
    if os.path.exists(ref_path):
        book = openpyxl.load_workbook(ref_path, read_only=True, data_only=True)
        rows = list(book['ElementReference'].iter_rows(values_only=True))
        book.close()
        head = [schemas.text(c) for c in rows[0]]
        for row in rows[1:]:
            cell = dict(zip(head, row))
            raw_el = schemas.text(cell.get('Element'))
            quantity = schemas.text(cell.get('Quantity'))
            if not raw_el or schemas.text(cell.get('Unit')) != 't' or quantity not in ('production', 'reserves'):
                continue
            # Preserve dedicated Si_11N (45 kt electronic-grade polysilicon) and map Si_ferrosilicon -> Si_met
            if raw_el == 'Si_metal':
                continue
            element = ELEMENT_REFERENCE_ALIASES.get(raw_el, raw_el)
            low, mode, high = (schemas.number(cell.get(k)) * 1e3 for k in ('Min', 'Mode', 'Max'))
            values.setdefault(element, {})[quantity] = (
                low, mode, high, schemas.text(cell.get('AtLeast')).lower() == 'yes',
            )
            note = schemas.text(cell.get('Note'))
            if note and note != USGS_PLAIN:
                entry = f'{quantity}: {note}'
                if entry not in notes.get(element, []):
                    notes.setdefault(element, []).append(entry)

    usgs_path = absolute(params.data.usgs_commodities)
    ref_year = str(params.stock_and_flow.usgs_reference_year)
    if os.path.exists(usgs_path):
        with open(usgs_path, encoding='latin-1', errors='replace') as handle:
            rows = list(csv.reader(handle))
        for element, wanted in USGS_ROWS.items():
            for quantity, (commodity, detail, share, words) in wanted.items():
                if quantity in values.get(element, {}):
                    continue
                for row in rows[1:]:
                    if (len(row) > 8 and row[2] == commodity and row[3] == 'World total' and row[5] == detail
                            and row[7] == ref_year and row[6] in USGS_UNITS):
                        written = row[8].replace(',', '').strip()
                        kg = float(written.lstrip('>')) * USGS_UNITS[row[6]] * share
                        values.setdefault(element, {})[quantity] = (kg, kg, kg, written.startswith('>'))
                        entry = f'{quantity}: {words}'
                        if entry not in notes.get(element, []):
                            notes.setdefault(element, []).append(entry)
                        break
    return values, notes


def limit_crossing_stats(series_2d: np.ndarray, years: np.ndarray, limit_kg: float) -> dict:
    """Crossing-year distribution across draws (`series_2d`: `N × Y`) against scalar `limit_kg`."""
    above = series_2d > limit_kg
    first = np.argmax(above, axis=1)
    y_cross = np.where(above.any(axis=1), years[first].astype(np.float64), np.inf)
    q = {k: float(np.quantile(y_cross, v, method='inverted_cdf'))
         for k, v in (('median', 0.5), ('p2_5', 0.025), ('p97_5', 0.975))}
    final_med = float(np.median(series_2d[:, -1]))
    final_p975 = float(np.percentile(series_2d[:, -1], 97.5))
    return {
        'share_of_draws_by_last_year': float(np.isfinite(y_cross).mean()),
        'median_year': q['median'] if np.isfinite(q['median']) else np.nan,
        'p2_5_year': q['p2_5'] if np.isfinite(q['p2_5']) else np.nan,
        'p97_5_year': q['p97_5'] if np.isfinite(q['p97_5']) else np.nan,
        'median_after_last_year': not np.isfinite(q['median']),
        'ratio_2040_median_to_limit': final_med / limit_kg if limit_kg > 0 else np.nan,
        'ratio_2040_p975_to_limit': final_p975 / limit_kg if limit_kg > 0 else np.nan,
        'last_year': int(years[-1]),
    }


def compute_resource_limits(
    files: dict,
    elements: list,
    world: dict,
    upstream_in: np.ndarray | None = None,
    scope_prefix: str = 'humanoid_robots',
) -> list[dict]:
    """Compute annual production, gross cumulative reserves, and net cumulative reserves (after EoL collection)
    crossing statistics for every referenced element plus D3 upstream primary demand (R6)."""
    years = np.arange(FIRST, LAST + 1)
    rows = []
    for e_idx, symbol in enumerate(elements):
        ref = world.get(symbol)
        if not ref:
            continue
        # Sum across 14 parts per draw and year: (N, 16)
        inflow = np.asarray(files['elements_in'][:, :, :, e_idx], dtype=np.float64).sum(axis=2)
        coll = np.asarray(files['elements_collected'][:, :, :, e_idx], dtype=np.float64).sum(axis=2)
        cum_gross = np.cumsum(inflow, axis=1)
        cum_net = np.cumsum(np.maximum(inflow - coll, 0.0), axis=1)
        if 'production' in ref:
            prod_kg = ref['production'][1]
            rows.append({'scope': scope_prefix, 'element': symbol,
                         'element_name': composition.ELEMENT_NAMES.get(symbol, symbol),
                         'limit': 'production', 'world_kg': prod_kg,
                         'dating': DATING, **limit_crossing_stats(inflow, years, prod_kg)})
        if 'reserves' in ref:
            res_kg = ref['reserves'][1]
            rows.append({'scope': scope_prefix, 'element': symbol,
                         'element_name': composition.ELEMENT_NAMES.get(symbol, symbol),
                         'limit': 'reserves_gross', 'world_kg': res_kg,
                         'dating': DATING, **limit_crossing_stats(cum_gross, years, res_kg)})
            rows.append({'scope': scope_prefix, 'element': symbol,
                         'element_name': composition.ELEMENT_NAMES.get(symbol, symbol),
                         'limit': 'reserves_net', 'world_kg': res_kg,
                         'dating': DATING, **limit_crossing_stats(cum_net, years, res_kg)})

    if upstream_in is not None:
        for u_idx, symbol in enumerate(UPSTREAM_ELEMENTS):
            ref = world.get(symbol)
            if not ref:
                continue
            u_in = np.asarray(upstream_in[:, :, u_idx], dtype=np.float64)
            u_cum = np.cumsum(u_in, axis=1)
            if 'production' in ref:
                prod_kg = ref['production'][1]
                rows.append({'scope': 'upstream_primary', 'element': symbol,
                             'element_name': composition.ELEMENT_NAMES.get(symbol, symbol),
                             'limit': 'production', 'world_kg': prod_kg,
                             'dating': DATING, **limit_crossing_stats(u_in, years, prod_kg)})
            if 'reserves' in ref:
                res_kg = ref['reserves'][1]
                rows.append({'scope': 'upstream_primary', 'element': symbol,
                             'element_name': composition.ELEMENT_NAMES.get(symbol, symbol),
                             'limit': 'reserves_gross', 'world_kg': res_kg,
                             'dating': DATING, **limit_crossing_stats(u_cum, years, res_kg)})
    return rows


def write_resource_limits(path: str, rows: list[dict]) -> None:
    """Write `resource_limits.csv`."""
    fieldnames = ['scope', 'element', 'element_name', 'limit', 'world_kg', 'share_of_draws_by_last_year',
                  'median_year', 'p2_5_year', 'p97_5_year', 'median_after_last_year',
                  'ratio_2040_median_to_limit', 'ratio_2040_p975_to_limit', 'last_year', 'dating']
    with open(path, 'w', newline='', encoding='utf-8') as fh:
        writer = csv.DictWriter(fh, fieldnames=fieldnames)
        writer.writeheader()
        for r in rows:
            out = dict(r)
            for k in ('median_year', 'p2_5_year', 'p97_5_year'):
                v = out[k]
                out[k] = '' if (v is None or (isinstance(v, float) and not np.isfinite(v))) else f'{v:.0f}'
            for k in ('world_kg', 'share_of_draws_by_last_year', 'ratio_2040_median_to_limit',
                      'ratio_2040_p975_to_limit'):
                v = out[k]
                out[k] = '' if (v is None or (isinstance(v, float) and not np.isfinite(v))) else f'{v:.6g}'
            writer.writerow(out)


def write_sensitivity_summary(path: str, drivers: dict[str, np.ndarray], targets_map: dict[str, np.ndarray]) -> None:
    """Export Stage 04 modern given-data GSA decomposition (`sensitivity_summary.csv`: Spearman, PRCC,
    Gamboa Rank-Sobol S1, Chatterjee xi, Borgonovo-OT W1, Laplacian R2-HSIC, and Rank-Shapley)."""
    rows = []
    for target_name, y in targets_map.items():
        y_arr = np.asarray(y, dtype=np.float64)
        if y_arr.size < 10 or float(np.nanstd(y_arr)) <= 0.0:
            continue
        sens = mc.modern_gsa_summary(drivers, y_arr)
        for item in sens:
            rows.append({
                'target': target_name,
                'parameter': item['parameter'],
                'spearman_rho': f"{item['spearman_rho']:.4f}",
                'prcc': f"{item['prcc']:.4f}",
                'abs_prcc': f"{item['abs_prcc']:.4f}",
                'n_valid': item['n_valid'],
                'gamboa_rank_sobol': f"{item['gamboa_rank_sobol']:.4f}",
                'chatterjee_xi': f"{item['chatterjee_xi']:.4f}",
                'chatterjee_p': f"{item['chatterjee_p']:.4g}",
                'borgonovo_ot_w1': f"{item['borgonovo_ot_w1']:.4f}",
                'hsic_r2': f"{item['hsic_r2']:.4f}",
                'rank_shapley': f"{item['rank_shapley']:.4f}",
            })
    fieldnames = [
        'target', 'parameter', 'spearman_rho', 'prcc', 'abs_prcc', 'n_valid',
        'gamboa_rank_sobol', 'chatterjee_xi', 'chatterjee_p',
        'borgonovo_ot_w1', 'hsic_r2', 'rank_shapley',
    ]
    with open(path, 'w', newline='', encoding='utf-8') as fh:
        writer = csv.DictWriter(fh, fieldnames=fieldnames)
        writer.writeheader()
        writer.writerows(rows)


# ------------------------------------------------------------------------------------------------------
# Step 7: Statistics over runs above 0 ("A 0 is not part of a distribution")
# ------------------------------------------------------------------------------------------------------

STATISTICS = ('median', 'p25', 'p75', 'low', 'high')
SUMMARY_ELEMENTS = 2


def stats_of(values: np.ndarray) -> dict:
    """Column-wise median, IQR, 95 % interval, and share held across runs strictly above 0."""
    median, p25, p75, low, high, held = column_stats(values)
    return {'median': median, 'p25': p25, 'p75': p75, 'low': low, 'high': high, 'held': held}


def column_stats(values: np.ndarray) -> tuple:
    """Vectorized quantiles over strictly positive runs per column."""
    above = values > 0
    masked = np.where(above, values, np.nan)
    with warnings.catch_warnings():
        warnings.simplefilter('ignore', RuntimeWarning)
        median, p25, p75, low, high = np.nanpercentile(masked, (50, 25, 75, 2.5, 97.5), axis=0)
    return median, p25, p75, low, high, above.mean(axis=0)


def element_summary(files: dict, elements: list) -> dict:
    """Element totals, group subtotals, and 14-part subtotals across all four flows (`in`, `stock`, `out`, `collected`),
    streamed `SUMMARY_ELEMENTS` elements per year to cap RAM under ~0.3 GB at 200,000 draws."""
    members = [[PARTS.index(p) for p in PARTS if GROUP_OF[p] == g] for g in GROUPS]
    out = {}
    for element_name, flow_name in zip(ELEMENT_FILES, FLOWS):
        keys = ([('element', e, flow_name) for e in elements]
                + [('element group', (e, g), flow_name) for g in GROUPS for e in elements]
                + [('element part', (e, p), flow_name) for p in PARTS for e in elements])
        for key in keys:
            out[key] = {name: np.full(N_YEARS, np.nan) for name in STATISTICS}
            out[key]['held'] = np.zeros(N_YEARS)
        for y in range(N_YEARS):
            starts = list(range(0, len(elements), SUMMARY_ELEMENTS))
            if len(starts) > 1 and len(elements) - starts[-1] < 2:
                starts.pop()
            for first_e, stop_e in zip(starts, starts[1:] + [len(elements)]):
                these = elements[first_e:stop_e]
                block = np.array(files[element_name][:, y, :, first_e:stop_e], dtype=np.float64)
                columns = np.concatenate([block.sum(axis=1)] + [block[:, idx].sum(axis=1) for idx in members]
                                         + [block[:, j] for j in range(len(PARTS))], axis=1)
                its_keys = ([('element', e, flow_name) for e in these]
                            + [('element group', (e, g), flow_name) for g in GROUPS for e in these]
                            + [('element part', (e, p), flow_name) for p in PARTS for e in these])
                for key, *numbers in zip(its_keys, *column_stats(columns)):
                    for name, value in zip(STATISTICS + ('held',), numbers):
                        out[key][name][y] = value
                del block, columns
    return out


# ------------------------------------------------------------------------------------------------------
# Step 8: Printed A4 landscape figures (R9 — FigureTests v0.8.0 zero-fault compliant)
# ------------------------------------------------------------------------------------------------------

A4_LANDSCAPE = (297 / 25.4, 210 / 25.4)           # 11.693 × 8.268 in
PRINT_STYLE = {
    'font.size': 9, 'axes.titlesize': 11, 'axes.labelsize': 9, 'xtick.labelsize': 9, 'ytick.labelsize': 9,
    'legend.fontsize': 9, 'legend.title_fontsize': 9, 'figure.titlesize': 13, 'lines.linewidth': 1.4,
    'xtick.major.pad': 7.0,
}

# Verified against FigureTests v0.8.0 CAM02-UCS rules (all pairwise normal >= 27.9, CVD >= 12.8, contrast >= 2.7)
IN_USE, BUILT, GONE, COLLECTED = '#332288', '#228833', '#CC79A7', '#0072B2'
TYPE_COLOURS = ('#0072B2', '#33BBEE', '#44AA99', '#E69F00', '#CC3311', '#882255')
UNCERTAINTY = '0.35'
PRODUCTION_STYLE, RESERVES_STYLE = '--', ':'
WORLD_SOURCE = 'U.S. Geological Survey, Mineral Commodity Summaries 2026'
FOOT_WIDTH = 155
TOGETHER = 0.10
UNDER_WORDS = 'Where a line is not visible, it lies under the line drawn after it: the two do not differ there.'

AMOUNTS = ('Stocks are on 1 January; amounts added, removed or collected are for that 1 January (the year before); '
           'each step of a scale is ten times the one below.')
ROBOT_AMOUNTS = ('Units in use are on 1 January; amounts built, retired or worn out are for that 1 January (the year '
                 'before); each step of a scale is ten times the one below.')
ROBOTS_FROM = ('The fleet follows the ai-2040 article path on 1 January with growth uncertainty; each type uses its '
               'fleet-weighted composition across active commercial robots.')


def decade_label(value: float, _position=None) -> str:
    """Log-axis decade tick ('$10^{6}$')."""
    return f'$10^{{{int(round(np.log10(value)))}}}$'


def mass_label(value_kg: float, _position=None) -> str:
    """Log-axis mass tick with full `mg` to `Mt` support (R9: avoids `0.001 g` ticks)."""
    power = int(round(np.log10(value_kg)))
    for base, unit in ((9, 'Mt'), (6, 'kt'), (3, 't'), (0, 'kg'), (-3, 'g'), (-6, 'mg')):
        if power >= base:
            return f'{10 ** (power - base):,}\u00a0{unit}'
    return f'{10.0 ** (power + 6):g}\u00a0mg'


def mass_text(value_kg: float) -> str:
    """Human-readable mass to 3 significant digits from `mg` to `Mt`."""
    for factor, unit in ((1e9, 'Mt'), (1e6, 'kt'), (1e3, 't'), (1.0, 'kg'), (1e-3, 'g'), (1e-6, 'mg')):
        if value_kg >= factor or unit == 'mg':
            v = float(f'{value_kg / factor:.3g}')
            return f'{v:,.0f}\u00a0{unit}' if v >= 100 else f'{v:g}\u00a0{unit}'
    return ''


def element_file(symbol: str) -> str:
    """Safe filename for an element page (strips spaces, slashes, parentheses)."""
    name = composition.ELEMENT_NAMES.get(symbol, symbol)
    slug = re.sub(r'[^A-Za-z0-9]+', '_', name).strip('_')
    return f'{slug}.png'


def log_panel(axes, series: list, word: str, tick_label=decade_label) -> bool:
    """Log-scale trajectory panel with median line, 50 % and 95 % uncertainty bands, and open-circle partial-share markers."""
    values = np.concatenate([np.concatenate([s[1]['median'], s[1]['low']]) for s in series])
    positive = values[np.isfinite(values) & (values > 0)]
    if not positive.size:
        axes.set_visible(False)
        return False
    foot = float(positive.min()) / 2.0
    for years, stats, colour, style in series:
        shown = np.isfinite(stats['median']) & (stats['median'] > 0)
        axes.plot(years, np.where(shown, stats['median'], np.nan), style, color=colour)
        band = lambda a: np.where(np.isfinite(a) & (a > 0), a, foot)  # noqa: E731
        axes.fill_between(years, band(stats['low']), band(stats['high']), where=shown, alpha=0.12, color=colour,
                          linewidth=0)
        axes.fill_between(years, band(stats['p25']), band(stats['p75']), where=shown, alpha=0.3, color=colour,
                          linewidth=0)
        part = shown & (stats['held'] < 0.995)
        if part.any():
            xs, ys, shares_h = np.asarray(years)[part], stats['median'][part], stats['held'][part]
            axes.plot(xs, ys, 'o', mfc='white', mec=colour, ms=4, mew=1, linestyle='None')
            written = set()
            for x, y, h in zip(xs, ys, shares_h):
                text = composition.share_text(h).replace(' %', '\u00a0%')
                if text not in written:
                    axes.annotate(text, (x, y), xytext=(3, 3), textcoords='offset points', fontsize=8,
                                  color=composition.readable(colour), gid='beside')
                    written.add(text)
    axes.set_xlim(FIRST, LAST)
    axes.xaxis.set_major_locator(ticker.MultipleLocator(5))
    axes.xaxis.set_minor_locator(ticker.MultipleLocator(1))
    axes.set_yscale('log')
    axes.set_ylim(bottom=foot)
    axes.yaxis.set_major_locator(ticker.LogLocator(base=10))
    axes.yaxis.set_major_formatter(ticker.FuncFormatter(tick_label))
    axes.yaxis.set_minor_formatter(ticker.NullFormatter())
    axes.set_ylabel(word)
    axes.grid(False)
    axes.spines['top'].set_visible(False)
    axes.spines['right'].set_visible(False)
    for side in ('left', 'bottom'):
        axes.spines[side].set_color('#333333')
        axes.spines[side].set_linewidth(0.85)
    axes.tick_params(axis='both', which='major', direction='out', length=4.2, width=0.85, color='#333333')
    axes.tick_params(axis='both', which='minor', direction='out', length=2.2, width=0.55, color='#555555')
    return True


def share_panel(axes, series: list, word: str) -> None:
    """Linear panel from 0 % for market-share trajectories."""
    for years, stats, colour, style in series:
        axes.plot(years, stats['median'], style, color=colour)
        axes.fill_between(years, stats['low'], stats['high'], alpha=0.12, color=colour, linewidth=0)
        axes.fill_between(years, stats['p25'], stats['p75'], alpha=0.3, color=colour, linewidth=0)
    axes.set_xlim(FIRST, LAST)
    axes.xaxis.set_major_locator(ticker.MultipleLocator(5))
    axes.xaxis.set_minor_locator(ticker.MultipleLocator(1))
    axes.set_ylim(bottom=0)
    axes.set_ylabel(word)
    axes.grid(False)
    axes.spines['top'].set_visible(False)
    axes.spines['right'].set_visible(False)
    for side in ('left', 'bottom'):
        axes.spines[side].set_color('#333333')
        axes.spines[side].set_linewidth(0.85)
    axes.tick_params(axis='both', which='major', direction='out', length=4.2, width=0.85, color='#333333')
    axes.tick_params(axis='both', which='minor', direction='out', length=2.2, width=0.55, color='#555555')


def world_reference(axes, value: tuple | None, name: str, per_year: bool) -> None:
    """Horizontal world production (dashed) or reserves (dotted) reference line inside a log panel."""
    if value is None or not axes.get_visible():
        return
    low, mode, high, at_least = value
    bottom, top = axes.get_ylim()
    text = mass_text(mode) if low == high else f'{mass_text(low)} to {mass_text(high)}'
    text = f"{name}: {'at least ' if at_least else ''}{text}{' per year' if per_year else ''}"
    if bottom <= mode <= top:
        left, right = axes.get_xlim()
        axes.plot([left, right], [mode, mode], PRODUCTION_STYLE if per_year else RESERVES_STYLE, color='black')
        if high > low:
            axes.fill_between([left, right], max(low, bottom), min(high, top), color='0.5', alpha=0.15, linewidth=0)
        axes.set_xlim(left, right)
        axes.set_ylim(bottom, top)
        return
    above = mode > top
    axes.text(0.98, 0.97 if above else 0.03, f"{text}, {'above' if above else 'below'} the scale",
              transform=axes.transAxes, ha='right', va='top' if above else 'bottom', fontsize=8, color='0.2')


def line_handle(label: str, colour, style: str = '-'):
    return plt.Line2D([], [], color=colour, linestyle=style, label=label)


def uncertainty_handles(draws: int, figure=None) -> list:
    handles = [plt.Line2D([], [], color=UNCERTAINTY, label=f'Median of {draws:,} model runs'),
               Patch(color=UNCERTAINTY, alpha=0.3, label='50\u00a0% interval'),
               Patch(color=UNCERTAINTY, alpha=0.12, label='95\u00a0% interval')]
    circles = [line for axes in (figure.axes if figure is not None else []) for line in axes.lines
               if line.get_marker() == 'o' and str(line.get_markerfacecolor()).lower() in ('white', '#ffffff', 'w')]
    if circles:
        handles.append(plt.Line2D([], [], marker='o', markerfacecolor='white', color=circles[-1].get_markeredgecolor(),
                                  linestyle='None', label='Not every run has it that year (number: share of runs)'))
    return handles


def world_handles(figure) -> list:
    drawn = {line.get_linestyle() for axes in figure.axes for line in axes.lines
             if plt.matplotlib.colors.to_hex(line.get_color()) == '#000000'}
    out = []
    if PRODUCTION_STYLE in drawn:
        out.append(line_handle('World mine production of 2025', 'black', PRODUCTION_STYLE))
    if RESERVES_STYLE in drawn:
        out.append(line_handle('World reserves', 'black', RESERVES_STYLE))
    return out


def lies_under(line, later: list) -> bool:
    x, y = (np.asarray(v, dtype=float) for v in (line.get_xdata(), line.get_ydata()))
    hidden = np.zeros(len(x), dtype=bool)
    for other in later:
        if (other.get_color(), other.get_linestyle()) == (line.get_color(), line.get_linestyle()):
            continue
        ox, oy = (np.asarray(v, dtype=float) for v in (other.get_xdata(), other.get_ydata()))
        _, i, j = np.intersect1d(x, ox, return_indices=True)
        a, b = y[i], oy[j]
        close = np.isfinite(a) & np.isfinite(b) & (np.abs(a - b) <= TOGETHER * np.maximum(np.abs(a), np.abs(b)))
        hidden[i[close]] = True
    finite = np.isfinite(y)
    run = longest = 0
    for h in hidden:
        run = run + 1 if h else 0
        longest = max(longest, run)
    return bool(finite.any() and hidden[finite].all()) or longest >= 3


def under_words(figure) -> str:
    for axes in figure.axes:
        lines = [line for line in axes.lines if line.get_linestyle() not in ('None', '', ' ')
                 and len(np.unique(np.asarray(line.get_xdata(), dtype=float))) > 1]
        if any(lies_under(line, lines[k + 1:]) for k, line in enumerate(lines)):
            return UNDER_WORDS
    return ''


def save_figure(figure, path: str, note: str, dpi: int, handles: list | None = None, ncol: int = 3) -> str:
    """Write an A4 landscape figure with measured bottom footnote (>= 9.0 pt, <= 3 sentences) and bottom legend."""
    lines = textwrap.wrap(' '.join(x for x in (under_words(figure), note.strip()) if x), FOOT_WIDTH)
    foot = figure.text(0.5, 0.008, '\n'.join(lines), ha='center', va='bottom', fontsize=9.0)
    renderer = figure.canvas.get_renderer()
    to_figure = figure.transFigure.inverted()
    bottom = foot.get_window_extent(renderer).transformed(to_figure).y1 + 0.008
    if handles:
        for columns in range(ncol, 0, -1):
            legend = figure.legend(handles=handles, loc='lower center', bbox_to_anchor=(0.5, bottom), ncol=columns,
                                   frameon=False, fontsize=9.0)
            box = legend.get_window_extent(renderer).transformed(to_figure)
            if (box.x0 >= 0.005 and box.x1 <= 0.995) or columns == 1:
                break
            legend.remove()
        bottom = box.y1 + 0.012
    figure.tight_layout(rect=(0, bottom, 1, 0.965 if figure._suptitle is not None else 1))
    place_labels(figure)
    os.makedirs(os.path.dirname(path), exist_ok=True)
    figure.savefig(path, dpi=dpi, facecolor='white')
    plt.close(figure)
    gc.collect()
    return path


SHARE_PLACES = ((3, 3), (3, -9), (-3, 3), (-3, -9), (3, 11), (3, -17), (-3, 11), (-3, -17), (9, -3), (-9, -3),
                (3, 19), (3, -25), (12, 11), (12, -17))


def place_labels(figure) -> None:
    """Position open-circle partial-share annotations clear of lines, axes ticks, and other labels."""
    figure.canvas.draw()
    renderer = figure.canvas.get_renderer()
    for axes in figure.axes:
        labels = [t for t in axes.texts if t.get_gid() == 'beside']
        if not labels:
            continue
        points = []
        for line in axes.lines:
            xy = np.asarray(line.get_xydata(), dtype=float)
            xy = xy[np.all(np.isfinite(xy), axis=1)]
            if line.get_linestyle() in ('None', '', ' ') or len(xy) < 2:
                continue
            pts = axes.transData.transform(xy)
            steps = np.maximum(1, (np.hypot(*np.diff(pts, axis=0).T) / 3).astype(int))
            points.append(np.vstack([np.linspace(pts[i], pts[i + 1], steps[i], endpoint=False)
                                     for i in range(len(pts) - 1)] + [pts[-1:]]))
        points = np.vstack(points) if points else np.zeros((0, 2))
        frame = axes.get_window_extent(renderer)
        taken = [t.get_window_extent(renderer) for t in axes.texts if t.get_gid() != 'beside' and t.get_text().strip()]
        taken += [t.get_window_extent(renderer) for other in figure.axes for axis in (other.xaxis, other.yaxis)
                  for t in axis.get_ticklabels() if t.get_visible() and t.get_text().strip()]
        written = set()
        for label in labels[::-1]:
            key = (label.xy, label.get_text())
            if key in written:
                label.set_visible(False)
                continue
            written.add(key)
            grow = label.get_fontsize() / 6.0
            fallback = None
            for dx, dy in SHARE_PLACES:
                label.set_position((dx * grow, dy * grow))
                label.set_ha('left' if dx >= 0 else 'right')
                box = label.get_window_extent(renderer)
                inside = frame.x0 <= box.x0 and box.x1 <= frame.x1 and frame.y0 <= box.y0 and box.y1 <= frame.y1
                on_line = ((points[:, 0] > box.x0) & (points[:, 0] < box.x1)
                           & (points[:, 1] > box.y0) & (points[:, 1] < box.y1)).any()
                on_text = any(box.overlaps(b) for b in taken)
                if inside and not on_text and fallback is None:
                    fallback = (dx, dy)
                if inside and not on_line and not on_text:
                    break
            else:
                if fallback is not None:
                    label.set_position((fallback[0] * grow, fallback[1] * grow))
                    label.set_ha('left' if fallback[0] >= 0 else 'right')
            taken.append(label.get_window_extent(renderer))


def overview_page(summary: dict, names: dict, draws: int, path: str, dpi: int) -> str:
    """Overview page (2 × 4 A4 landscape): robots, types, shares, joint sets, and active-swap battery packs."""
    years = np.arange(FIRST, LAST + 1)

    def line(unit, t, flow_name, colour):
        return years, summary[(unit, t, flow_name)], colour, '-'

    figure, grid = plt.subplots(2, 4, figsize=A4_LANDSCAPE)
    panels = (
        (grid[0, 0], 'Robots in use', [line('robots', 0, 'stock', IN_USE)], 'robots'),
        (grid[0, 1], 'Robots built and retired', [line('robots', 0, 'in', BUILT), line('robots', 0, 'out', GONE)],
         'robots per year'),
        (grid[0, 2], 'Robots in use by robot type', [line('robots', t, 'stock', TYPE_COLOURS[k])
                                                     for k, t in enumerate(TYPES)], 'robots'),
        (grid[1, 0], 'Joint sets', [line('joint sets', 0, 'stock', IN_USE), line('joint sets', 0, 'in', BUILT),
                                    line('joint sets', 0, 'out', GONE)], 'joint sets, or per year'),
        (grid[1, 1], 'Battery packs in use', [line('battery packs', 0, 'stock', IN_USE)], 'battery packs'),
        (grid[1, 2], 'Battery packs built and worn out', [line('battery packs', 0, 'in', BUILT),
                                                          line('battery packs', 0, 'out', GONE)],
         'battery packs per year'),
    )
    for axes, title, series, word in panels:
        if log_panel(axes, series, word):
            axes.set_title(title, pad=8.0)
    share_panel(grid[0, 3], [line(SHARE_QUANTITY, t, 'in', TYPE_COLOURS[k]) for k, t in enumerate(TYPES)],
                '%\u00a0of robots built')
    grid[0, 3].set_title('Share by robot type', pad=8.0)
    grid[1, 3].axis('off')
    handles = [line_handle('In use (on 1 January)', IN_USE), line_handle('Built per year', BUILT),
               line_handle('Retired or worn out per year', GONE)]
    handles += [line_handle(f'Robot type {t}: {names[t]}', TYPE_COLOURS[k]) for k, t in enumerate(TYPES)]
    figure.suptitle('Humanoid robots in the world')
    note = (ROBOT_AMOUNTS + ' ' + ROBOTS_FROM[:-1] + '; a joint set is the hip, knee, ankle, waist, arm and head joints '
            'of one robot.')
    return save_figure(figure, path, note, dpi, handles + uncertainty_handles(draws, figure), ncol=3)


def element_page(symbol: str, summary: dict, world: dict, notes: list, draws: int, path: str, dpi: int) -> str:
    """Element trajectory page (1 × 2 A4 landscape): stock vs world reserves; added, removed, and collected vs world
    production of 2025 (matching RAWCLICDataCenters 08)."""
    years = np.arange(FIRST, LAST + 1)
    figure, (left, right) = plt.subplots(1, 2, figsize=A4_LANDSCAPE)
    if log_panel(left, [(years, summary[('element', symbol, 'stock')], IN_USE, '-')], '', mass_label):
        left.set_title('In use')
        world_reference(left, world.get('reserves'), 'World reserves', per_year=False)
    flow_series = [(years, summary[('element', symbol, 'in')], BUILT, '-'),
                   (years, summary[('element', symbol, 'out')], GONE, '-')]
    if summary[('element', symbol, 'collected')]['held'].max() > 0:
        flow_series.append((years, summary[('element', symbol, 'collected')], COLLECTED, '-'))
    if log_panel(right, flow_series, 'per year', mass_label):
        right.set_title('Added, removed and collected per year')
        world_reference(right, world.get('production'), 'World production 2025', per_year=True)
    name = composition.ELEMENT_NAMES.get(symbol, symbol)
    figure.suptitle(f"{name} in the world's humanoid robots")
    handles = [line_handle('In use (on 1 January)', IN_USE), line_handle('Added per year', BUILT),
               line_handle('Removed per year', GONE)]
    if len(flow_series) == 3:
        handles.append(line_handle('Collected per year', COLLECTED))
    handles += world_handles(figure)
    note = AMOUNTS + ' ' + world_note(world, notes)
    return save_figure(figure, path, note, dpi, handles + uncertainty_handles(draws, figure), ncol=4)


def world_note(world: dict, notes: list) -> str:
    if not world:
        return 'No world production or reserves for it in the sources read.'
    clean = [
        n.replace('excl. U.S.', 'excluding the United States')
         .replace('U.S.', 'US')
         .replace('excl.', 'excluding')
         .replace('. ', '; ')
         .rstrip('.')
        for n in notes
    ]
    return ("The world's mine production of 2025 and its reserves: " + WORLD_SOURCE
            + ('; ' + '; '.join(clean) if clean else '') + '; a value outside the scale is written in the panel.')


# ------------------------------------------------------------------------------------------------------
# Printed A4 landscape paginated KDE distribution pages (R9: 11.69 × 8.27 in, 12 panels/page, >= 9 pt foot)
# ------------------------------------------------------------------------------------------------------

PARTS_ROWS = 24
PARTS_COLUMNS = (0.02, 0.21, 0.30, 0.50, 0.57, 0.65, 0.80)
PARTS_HEAD = composition.PART_LIST_HEAD
NUMBER_COLUMNS = (0.02, 0.21, 0.31, 0.45, 0.62, 0.80)
RIDGE_BINS = 40
KDE_BINS = 40
PANELS_PER_PAGE = 12                              # 4 × 3 grid per printed A4 landscape page (R9)


def count_unit(values: np.ndarray) -> tuple:
    positive = values[values > 0]
    typical = float(np.median(positive)) if positive.size else 0.0
    for per, words in ((1e9, 'billion robots'), (1e6, 'million robots'), (1e3, 'thousand robots')):
        if typical >= per:
            return per, words
    return 1.0, 'robots'


def mass_unit(values_kg: np.ndarray) -> tuple:
    positive = values_kg[values_kg > 0]
    typical = float(np.median(positive)) if positive.size else 0.0
    for per, unit in ((1e9, 'Mt'), (1e6, 'kt'), (1e3, 't'), (1.0, 'kg'), (1e-3, 'g')):
        if typical >= per:
            return per, unit
    return 1e-6, 'mg'


def numbers_page(heading: str, rows: list, path: str, dpi: int) -> str:
    page = plt.figure(figsize=A4_LANDSCAPE)
    page.suptitle(heading)
    for x, words in zip(NUMBER_COLUMNS, composition.NUMBERS_HEAD):
        page.text(x, 0.91, words, fontsize=9, va='top')
    step, y = min(0.034, 0.82 / max(len(rows), 1)), 0.87
    for row in rows:
        page.add_artist(plt.Line2D([0.02, 0.98], [y + 0.007, y + 0.007], color=composition.GRID, linewidth=0.8))
        for x, cell in zip(NUMBER_COLUMNS, row):
            page.text(x, y, cell, fontsize=9, va='top')
        y -= step
    os.makedirs(os.path.dirname(path), exist_ok=True)
    page.savefig(path, dpi=dpi, facecolor='white')
    plt.close(page)
    gc.collect()
    return path


def robots_text(value: float) -> str:
    return f'{float(f"{value:.4g}"):,.0f}'


def robots_in_use_page(files: dict, draws: int, folder: str, dpi: int) -> list:
    """Distribution of robots in use on 1 January 2025, 2030, 2035 and 2040 by robot type (A4 landscape + numbers)."""
    figure, grid = plt.subplots(2, 2, figsize=A4_LANDSCAPE)
    numbers = []
    for axes, year in zip(grid.flat, DISTRIBUTION_YEARS):
        robots = np.asarray(files['units_stock'][:, year - FIRST, UNITS.index('robots'), :], dtype=np.float64)
        totals = np.asarray(files['article_stock'][:, year - FIRST], dtype=np.float64)
        per, words = count_unit(robots.max(axis=1))
        axes.type_numbers = []
        for k, t in enumerate(TYPES):
            values = robots[:, k] / per
            base = len(TYPES) - 1 - k
            counts, edges = np.histogram(values, bins=RIDGE_BINS)
            max_c = max(int(counts.max()), 1)
            axes.bar(edges[:-1], 0.85 * counts / max_c, width=np.diff(edges), align='edge', bottom=base,
                     color=TYPE_COLOURS[k], edgecolor='none')
            median = float(np.median(values))
            p25, p75, low, high = (float(b) for b in np.percentile(values, (25, 75, 2.5, 97.5)))
            axes.plot([median, median], [base, base + 0.9], **composition.MEDIAN_MARK)
            for x in (low, high):
                axes.plot([x, x], [base, base + 0.9], **composition.BOUND_MARK)
            axes.type_numbers.append((f'Robot type {t}, {year}', median, low, high, words))
            numbers.append([f'Robot type {t}, {year}', 'all runs', f'{composition.panel_number(median)}\u00a0{words}',
                            f'{composition.panel_number(p25)} to {composition.panel_number(p75)}\u00a0{words}',
                            f'{composition.panel_number(low)} to {composition.panel_number(high)}\u00a0{words}', '–'])
        smallest, largest = float(robots.min() / per), float(robots.max() / per)
        margin = max(0.02 * (largest - smallest), 1e-6)
        axes.set_xlim(smallest - margin, largest + margin)
        axes.set_ylim(0, len(TYPES))
        axes.set_yticks(np.arange(len(TYPES)) + 0.4)
        axes.set_yticklabels([f'robot type {t}' for t in reversed(TYPES)])
        axes.xaxis.set_major_locator(plt.MaxNLocator(5))
        axes.xaxis.set_major_formatter(plt.FuncFormatter(composition.panel_number))
        axes.set_xlabel(f'robots in use ({words})')
        axes.grid(False)
        axes.tick_params(direction='out', length=4.0, width=0.8)
        for side in ('top', 'right'):
            axes.spines[side].set_visible(False)
        if totals.max() - totals.min() <= 1e-6 * max(totals.max(), 1.0):
            words_in_all = robots_text(totals[0])
        else:
            words_in_all = f'{robots_text(float(np.median(totals)))} median'
        axes.set_title(f'{year}: {words_in_all} robots', loc='left', fontsize=11)
    figure.suptitle('Humanoid robots in use by robot type (1 January)')
    note = (f'Each row one robot type: how often each count came out in {draws:,} model runs, scaled to the row. '
            'The six types sum to the fleet in use on 1 January (median in the panel title). '
            'The numbers of every row are on the next page.')
    path = os.path.join(folder, 'robots_in_use.png')
    heading = figure._suptitle.get_text() + ': its numbers'
    saved = save_figure(figure, path, note, dpi, composition.distribution_handles(draws), ncol=2)
    return [saved, numbers_page(heading, numbers, path[:-len('.png')] + '_numbers.png', dpi)]


def part_words(name: str, kg: np.ndarray) -> str | None:
    held = kg[kg > 0]
    if not held.size:
        return None
    short = composition.held_words(held.size / kg.size, short=True).replace(' %', '\u00a0%')
    return f'{name}: {mass_text(float(np.median(held)))}{short}'


def element_panel(axes, groups: dict, title: str, share_label: bool, colours: dict | None = None) -> list:
    """Compact printed-A4 stacked distribution + smooth KDE overlay panel for one element (R9).

    Designed for a 4 × 3 grid on 11.69 × 8.27 in A4 landscape with zero overlapping ticks or labels.
    """
    colours = colours or schemas.GROUP_COLOURS
    total = sum(groups.values())
    inside = total > 0
    per, unit = mass_unit(total)
    values = total[inside] / per
    kept = {group: kg[inside] / per for group, kg in groups.items()}
    median = float(np.median(values))
    low, high = (float(b) for b in np.percentile(values, [2.5, 97.5]))
    # Guard against degenerate zero-spread synthetic values
    if float(np.ptp(values)) <= 1e-12 * max(abs(median), 1.0):
        edges = np.linspace(max(0.0, median * 0.9), max(median * 1.1, 1e-6), 11)
    else:
        edges = np.histogram_bin_edges(values, bins=KDE_BINS)
    bin_w = float(edges[1] - edges[0])
    index = np.clip(np.digitize(values, edges[1:-1]), 0, len(edges) - 2)
    share_of_runs = np.bincount(index, minlength=len(edges) - 1) / values.size
    kg_all = np.bincount(index, weights=values, minlength=len(edges) - 1)
    drawn = [group for group in groups if composition.held(groups[group])]
    bottom = np.zeros(len(edges) - 1)
    for group in sorted(drawn, key=lambda g: float(np.median(kept[g]))):
        kg = np.bincount(index, weights=kept[group], minlength=len(edges) - 1)
        height = share_of_runs * np.divide(kg, kg_all, out=np.zeros_like(kg), where=kg_all > 0)
        axes.bar(edges[:-1], height, width=np.diff(edges), align='edge', bottom=bottom,
                 color=colours[group], edgecolor='none', alpha=0.88)
        bottom += height

    # Smooth Gaussian KDE envelope (R9) in matching #222222 ink so zero extra legend colour is introduced
    if values.size >= 8 and float(np.std(values)) > 1e-12 * max(abs(median), 1.0):
        try:
            sample = values if values.size <= 15000 else values[np.linspace(0, values.size - 1, 15000, dtype=int)]
            kde = gaussian_kde(sample)
            x_grid = np.linspace(float(edges[0]), float(edges[-1]), 140)
            y_kde = kde(x_grid) * bin_w
            axes.plot(x_grid, y_kde, color='#222222', linewidth=1.0, alpha=0.85)
        except Exception:
            pass

    axes.axvline(median, ymax=0.84, **composition.MEDIAN_MARK)
    for bound in (low, high):
        axes.axvline(bound, ymax=0.80, **composition.BOUND_MARK)
    y_top = max(float(bottom.max()) * 1.28, 1e-4)
    axes.set_ylim(0.0, y_top)

    # Place median readout in the clean headroom above the bars and vertical marks (>= 7 pt below title, never hits 95 % dashed line)
    x0, x1 = axes.get_xlim()
    on_right = (median - x0) <= 0.60 * max(x1 - x0, 1e-12)
    axes.text(median, 0.94, (f' {composition.panel_number(median)}\u00a0{unit}' if on_right
                             else f'{composition.panel_number(median)}\u00a0{unit} '),
              transform=axes.get_xaxis_transform(), ha='left' if on_right else 'right', va='top',
              fontsize=8.5, color='#222222', zorder=6,
              bbox=dict(facecolor='white', edgecolor='none', alpha=0.92, pad=0.6))

    axes.xaxis.set_major_locator(plt.MaxNLocator(3))
    axes.xaxis.set_major_formatter(plt.FuncFormatter(composition.panel_number))
    axes.yaxis.set_major_locator(plt.MaxNLocator(3))
    axes.yaxis.set_major_formatter(plt.FuncFormatter(composition.panel_number))
    axes.tick_params(labelsize=9.0, direction='out', length=4.0, width=0.8)
    axes.tick_params(axis='x', pad=7.0)
    axes.set_xlabel(f'mass ({unit})', fontsize=9.0)
    if share_label:
        axes.set_ylabel('share of the runs', fontsize=9.0)
    axes.grid(False)
    for side in ('top', 'right'):
        axes.spines[side].set_visible(False)

    held_suffix = composition.held_words(float(inside.mean()), short=True).replace(' %', '\u00a0%')
    full_title = title + held_suffix
    if len(full_title) > 22:
        full_title = textwrap.fill(full_title, 22)
    axes.set_title(full_title, fontsize=11.0, loc='left', pad=8.0)
    axes.element_numbers = (title, median, low, high, unit)
    return drawn


def split_elements_pages(
    title: str,
    splits: dict,
    colours: dict,
    elements: list,
    note: str,
    path_template: str,
    dpi: int,
    per_page: int = PANELS_PER_PAGE,
) -> list[str]:
    """Paginated printed A4 landscape (11.69 × 8.27 in, 4 × 3 = 12 panels/page, footnotes >= 9.0 pt) KDE element
    distribution pages (R9). Shared by stages 04 and 05.

    When `len(pages) == 1` and `path_template` contains `{page}`, writes `path_template.format(page=1)`; when
    `path_template` ends with `.png` without `{page}`, appends `_{page}` for multi-page output.
    """
    total = sum(np.asarray(v, dtype=np.float64) for v in splits.values())
    held = [e for e in range(len(elements)) if composition.held(total[:, e])]
    if not held:
        return []
    chunks = [held[k:k + per_page] for k in range(0, len(held), per_page)]
    runs = total.shape[0]
    written = []
    for p_idx, page_els in enumerate(chunks, 1):
        n_el = len(page_els)
        ncols = 4 if n_el > 4 else max(2, n_el)
        nrows = min(3, max(1, math.ceil(n_el / ncols)))
        page_h = A4_LANDSCAPE[1] if nrows == 3 else (6.1 if nrows == 2 else 4.2)
        drawn = set()
        with plt.rc_context(PRINT_STYLE):
            figure, grid = plt.subplots(nrows, ncols, figsize=(A4_LANDSCAPE[0], page_h), squeeze=False)
            for k, e in enumerate(page_els):
                parts = {name: np.asarray(v[:, e], dtype=np.float64) for name, v in splits.items()}
                label = composition.element_label(elements[e])
                drawn |= set(element_panel(grid[k // ncols, k % ncols], parts, label, k % ncols == 0, colours))
            for axes in grid.flat[n_el:]:
                axes.axis('off')
            suffix = f' ({p_idx} of {len(chunks)})' if len(chunks) > 1 else ''
            figure.suptitle(title + suffix, fontsize=12.0, y=0.985 if nrows == 3 else 0.97)
            handles = [Patch(color=colours[name], label=name) for name in splits if name in drawn]
            handles += [plt.Line2D([], [], color='#222222', linewidth=1.8, label=f'Median of {runs:,} model runs'),
                        plt.Line2D([], [], color='#222222', linewidth=1.2, linestyle='--', label='95\u00a0% interval')]
            if '{page}' in path_template:
                out_path = path_template.format(page=p_idx)
            elif len(chunks) > 1 and path_template.endswith('.png'):
                out_path = f'{path_template[:-4]}_{p_idx}.png'
            else:
                out_path = path_template
            # Use measured A4 layout with >= 9.0 pt footnote and bottom legend
            lines = textwrap.wrap(' '.join(line.strip() for line in note.split('\n') if line.strip()), FOOT_WIDTH)
            foot = figure.text(0.5, 0.008 if nrows == 3 else 0.015, '\n'.join(lines), ha='center', va='bottom',
                               fontsize=9.0, color='#333333')
            renderer = figure.canvas.get_renderer()
            to_fig = figure.transFigure.inverted()
            bottom = foot.get_window_extent(renderer).transformed(to_fig).y1 + (0.008 if nrows == 3 else 0.016)
            for cols_l in range(min(len(handles), 6), 0, -1):
                leg = figure.legend(handles=handles, loc='lower center', bbox_to_anchor=(0.5, bottom),
                                    ncol=cols_l, frameon=False, fontsize=9.0)
                box = leg.get_window_extent(renderer).transformed(to_fig)
                if (box.x0 >= 0.005 and box.x1 <= 0.995) or cols_l == 1:
                    break
                leg.remove()
            bottom = box.y1 + (0.012 if nrows == 3 else 0.022)
            top = 0.95 if nrows == 3 else (0.93 if nrows == 2 else 0.89)
            figure.tight_layout(rect=(0.0, bottom, 1.0, top), h_pad=1.0, w_pad=0.9)
            os.makedirs(os.path.dirname(out_path), exist_ok=True)
            figure.savefig(out_path, dpi=dpi, facecolor='white')
            plt.close(figure)
            gc.collect()
            written.append(out_path)
    return written


def split_elements_page(title: str, splits: dict, colours: dict, elements: list, note: str, path: str,
                        dpi: int) -> str | list[str]:
    """Backwards-compatible wrapper around `split_elements_pages`: returns single path when 1 page, else list."""
    pages = split_elements_pages(title, splits, colours, elements, note, path, dpi)
    return pages[0] if len(pages) == 1 else pages


def elements_pages(year: int, kg, elements: list, draws: int, folder: str, dpi: int) -> list[str]:
    """Paginated A4 landscape KDE pages of elements in all robots in use on 1 January `year`."""
    splits = {g: np.asarray(kg[:, [PARTS.index(p) for p in PARTS if GROUP_OF[p] == g]], dtype=np.float64).sum(axis=1)
              for g in GROUPS}
    note = (f'Mass on 1 January {year} across {draws:,} model runs (split by part group; elements held in under '
            '2.5\u00a0% of runs omitted; brackets: share of runs holding the element).')
    template = os.path.join(folder, f'elements_{year}_{{page}}.png')
    total = sum(splits.values())
    n_held = sum(1 for e in range(len(elements)) if composition.held(total[:, e]))
    if n_held <= PANELS_PER_PAGE:
        template = os.path.join(folder, f'elements_{year}.png')
    return split_elements_pages(f'{year}: elements in all humanoid robots in use (1 January)', splits,
                                schemas.GROUP_COLOURS, elements, note, template, dpi)


def elements_page(year: int, kg, elements: list, draws: int, path: str, dpi: int) -> str | list[str]:
    """Single-path wrapper around `split_elements_pages` for tests and direct callers."""
    splits = {g: np.asarray(kg[:, [PARTS.index(p) for p in PARTS if GROUP_OF[p] == g]], dtype=np.float64).sum(axis=1)
              for g in GROUPS}
    note = (f'Mass on 1 January {year} across {draws:,} model runs (split by part group; elements held in under '
            '2.5\u00a0% of runs omitted; brackets: share of runs holding the element).')
    return split_elements_page(f'{year}: elements in all humanoid robots in use (1 January)', splits,
                               schemas.GROUP_COLOURS, elements, note, path, dpi)


def _compact_interval(low_v: float, high_v: float, unit: str) -> str:
    """Format an interval cleanly for printed A4 recycling tables (avoids 20-digit sub-0.01 tail strings)."""
    n = composition.panel_number
    lo_s = '<0.01' if (0.0 < low_v < 0.01) else n(low_v)
    hi_s = '<0.01' if (0.0 < high_v < 0.01) else n(high_v)
    return f'{lo_s} to {hi_s}\u00a0{unit}'


def parts_rows(kg, elements: list) -> list:
    """Part-by-part recycling breakdown table rows for all parts holding >= 1 mg across the fleet."""
    cleaned = np.where(np.asarray(kg, dtype=np.float64) >= 1e-6, kg, 0.0)
    rows = []
    n_fn = composition.panel_number
    for e_idx, symbol in enumerate(elements):
        el_name = composition.ELEMENT_NAMES.get(symbol, symbol)
        for j, part in enumerate(PARTS):
            vals = cleaned[:, j, e_idx]
            held = vals[vals > 0.0]
            if not held.size:
                continue
            per, unit = mass_unit(held)
            scaled = held / per
            low, p25, med, p75, high = (float(v) for v in np.percentile(scaled, (2.5, 25, 50, 75, 97.5)))
            share = held.size / vals.size
            held_txt = 'all runs' if share >= 0.995 else composition.share_text(share).replace(' %', '\u00a0%')
            rows.append([
                el_name, GROUP_OF[part], part, held_txt,
                f'{n_fn(med)}\u00a0{unit}',
                _compact_interval(p25, p75, unit),
                _compact_interval(low, high, unit),
            ])
    return rows


def parts_pages(year: int, kg, elements: list, folder: str, dpi: int) -> list:
    """Paginated A4 landscape part-by-part mass table for 1 January `year`."""
    rows = parts_rows(kg, elements)
    pages = [rows[k:k + PARTS_ROWS] for k in range(0, len(rows), PARTS_ROWS)] or [[]]
    written = []
    for k, page_rows in enumerate(pages, 1):
        page = plt.figure(figsize=A4_LANDSCAPE)
        page.suptitle(f'{year}: elements in all humanoid robots in use, part by part'
                      + (f' ({k} of {len(pages)})' if len(pages) > 1 else ''))
        for x, words in zip(PARTS_COLUMNS, PARTS_HEAD):
            page.text(x, 0.91, words, fontsize=9, va='top')
        y = 0.87
        for row in page_rows:
            page.add_artist(plt.Line2D([0.02, 0.98], [y + 0.007, y + 0.007], color=composition.GRID, linewidth=0.8))
            for x, cell in zip(PARTS_COLUMNS, row):
                page.text(x, y, str(cell).replace(' %', '\u00a0%'), fontsize=9, va='top')
            y -= 0.034
        page.text(0.5, 0.015, 'Each row gives one element in one part of all humanoid robots in use on 1 January, '
                  'over the runs holding it; each row uses its own unit.',
                  ha='center', va='bottom', fontsize=9.0, color='#333333')
        path = os.path.join(folder, f'parts_{year}_{k}.png')
        os.makedirs(folder, exist_ok=True)
        page.savefig(path, dpi=dpi, facecolor='white')
        plt.close(page)
        gc.collect()
        written.append(path)
    return written


# ------------------------------------------------------------------------------------------------------
# Step 9: Complete stage run
# ------------------------------------------------------------------------------------------------------


def run(params: Params) -> int:
    """Run Option 1 stock-and-flow Monte Carlo across all draws in chunks, verify exact mass balance, write draws,
    `summary.csv`, `resource_limits.csv`, `sensitivity_summary.csv`, `macro_shock.npy`, and A4 landscape figures."""
    flow = params.stock_and_flow
    seed = params.composition.seed
    try:
        parts, elements, names = robot_parts(params)
        shares, trajectories = workbook_rows(params)
        mass_traj = workbook_mass_trajectories(params)
    except (FileNotFoundError, ValueError, KeyError) as error:
        print(f'04 stopped: {error}')
        return 1

    draws = parts[TYPES[0]].draws
    is_fleet = all(parts[t].mode == 'fleet' for t in TYPES)
    print(f'04: Option 1 ({FLOW_FIRST} Q1–{FLOW_LAST} Q4; stocks 1 Jan {FIRST}–{LAST}), {draws:,} runs, '
          f'{"hierarchical fleet averages (R1)" if is_fleet else "legacy taken_apart fallback"}, '
          f'{len(elements)} elements …', flush=True)

    # Independent SeedSequence child streams (R7: eliminates [seed, 4] stream collision)
    rng_growth = mc.child_rng(seed, 'stage04', 'growth_ar1')
    rng_life = mc.child_rng(seed, 'stage04', 'lifetimes')
    rng_packs = mc.child_rng(seed, 'stage04', 'packs_duty')
    rng_tech = mc.child_rng(seed, 'stage04', 'tech_evolution')
    rng_eol = mc.child_rng(seed, 'stage04', 'eol_collection')

    # AR(1) fleet growth shocks around Plan A Q_robot (R7)
    growth_mult, macro_shock = mc.ar1_growth_shocks(
        rng_growth, draws, QUARTERS, flow.growth_ar1_rho, flow.growth_ar1_sigma, anchor_first=True)
    growth_mult = growth_mult.astype(np.float32)

    # Draw epistemic scalar parameters across all N runs (compact 1-D arrays: ~1.6 MB each at N=200k)
    threshold = triangle_ppf(rng_life.random(draws), *flow.battery_replaced_below)
    robot_factor = triangle_ppf(rng_life.random(draws), *flow.lifetime_factor)
    pack_factor = triangle_ppf(rng_life.random(draws), *flow.lifetime_factor)
    joint_factor = triangle_ppf(rng_life.random(draws), *flow.lifetime_factor)
    beta_robot = triangle_ppf(rng_life.random(draws), *flow.weibull_shape)
    beta_joint = triangle_ppf(rng_life.random(draws), *flow.weibull_shape)
    beta_pack = triangle_ppf(rng_life.random(draws), *flow.weibull_shape)

    duty_map = dict(flow.duty_hours_by_type)
    power_map = dict(flow.operating_power_w)
    duty_hours = np.column_stack([triangle_ppf(rng_packs.random(draws), *duty_map[t]) for t in TYPES])
    power_w = np.column_stack([triangle_ppf(rng_packs.random(draws), *power_map[t]) for t in TYPES])
    charge_hours = triangle_ppf(rng_packs.random(draws), *flow.charge_time_hours)
    buffer_factor = triangle_ppf(rng_packs.random(draws), *flow.pack_buffer_factor)

    wh_2040 = triangle_ppf(rng_tech.random(draws), *flow.battery_wh_per_kg_2040)
    lw_real = triangle_ppf(rng_tech.random(draws), *flow.lightweighting_realization)
    eol_b2b = triangle_ppf(rng_eol.random(draws), *flow.eol_collection_b2b)
    eol_disp = triangle_ppf(rng_eol.random(draws), *flow.eol_collection_dispersed)

    folder = absolute(params.output.stock_and_flow_dir)
    os.makedirs(folder, exist_ok=True)
    np.save(os.path.join(folder, MACRO_SHOCK_FILE), macro_shock.astype(np.float64))
    with open(os.path.join(folder, ELEMENTS_FILE), 'w', encoding='utf-8') as fh:
        fh.write('\n'.join(elements) + '\n')
    with open(os.path.join(folder, UPSTREAM_ELEMENTS_FILE), 'w', encoding='utf-8') as fh:
        fh.write('\n'.join(UPSTREAM_ELEMENTS) + '\n')

    files = {}
    for unit_name, element_name in zip(UNIT_FILES, ELEMENT_FILES):
        files[unit_name] = np.lib.format.open_memmap(
            os.path.join(folder, f'{unit_name}.npy'), mode='w+', dtype=np.float32,
            shape=(draws, N_YEARS, len(UNITS), len(TYPES)))
        files[element_name] = np.lib.format.open_memmap(
            os.path.join(folder, f'{element_name}.npy'), mode='w+', dtype=np.float32,
            shape=(draws, N_YEARS, len(PARTS), len(elements)))
    for article_name in ARTICLE_FILES:
        files[article_name] = np.lib.format.open_memmap(
            os.path.join(folder, f'{article_name}.npy'), mode='w+', dtype=np.float32,
            shape=(draws, N_YEARS))
    for up_name in UPSTREAM_FILES:
        files[up_name] = np.lib.format.open_memmap(
            os.path.join(folder, f'{up_name}.npy'), mode='w+', dtype=np.float32,
            shape=(draws, N_YEARS, len(UPSTREAM_ELEMENTS)))

    has_upstream = any(parts[t].upstream is not None for t in TYPES)
    non_body_mask = ~BODY_PART_MASK

    for chunk_idx, first_i in enumerate(range(0, draws, CHUNK)):
        rows = slice(first_i, min(first_i + CHUNK, draws))
        n = rows.stop - rows.start
        rng_sh_chunk = mc.child_rng(seed, 'stage04', 'type_shares', chunk_idx)
        shares_chunk = draw_type_shares_chunk(params, shares, n, rng_sh_chunk, SHARE_TIMES)

        kwh_chunk = {t: parts[t].pack_kwh[rows] if parts[t].pack_kwh is not None else None for t in TYPES}
        lfp_chunk = {t: parts[t].chem_share[rows, 1] if parts[t].chem_share is not None else None for t in TYPES}

        counted, body_light, needs, eol_rates, target_chunk = count(
            params, shares_chunk, growth_mult[rows], mass_traj, trajectories,
            threshold[rows], robot_factor[rows], pack_factor[rows], joint_factor[rows],
            beta_robot[rows], beta_joint[rows], beta_pack[rows],
            duty_hours[rows], power_w[rows], charge_hours[rows], buffer_factor[rows],
            wh_2040[rows], lw_real[rows], kwh_chunk, lfp_chunk, eol_b2b[rows], eol_disp[rows],
        )
        faults = check(params, counted, body_light, needs, target_chunk)
        if faults:
            print(f'04 stopped: stock and flow of runs {first_i + 1:,} to {rows.stop:,} failed verification:')
            for fault in faults:
                print(f'  {fault}')
            return 1

        by_year = {(unit, t): years_of(counted[(unit, t)], eol_rates[t]) for unit in UNITS for t in TYPES}
        body_year = {t: years_of(body_light[t], eol_rates[t]) for t in TYPES}

        # Article totals: stock/in/out from article frame; collected summed across all 6 robot types
        art_in, art_stock, art_out, _ = years_of(counted[('article', 0)])
        art_coll = sum(by_year[('robots', t)][3] for t in TYPES)
        for art_name, vals in zip(ARTICLE_FILES, (art_in, art_stock, art_out, art_coll)):
            files[art_name][rows] = vals

        # Per-type unit elemental compositions for this chunk: (n, 3, 14, E)
        one = {t: chunk_unit_masses(parts[t], rows, len(elements)) for t in TYPES}

        for f_idx, (unit_name, element_name) in enumerate(zip(UNIT_FILES, ELEMENT_FILES)):
            kg = np.zeros((n, N_YEARS, len(PARTS), len(elements)), dtype=np.float64)
            for j, unit in enumerate(UNITS):
                for k, t in enumerate(TYPES):
                    vals = by_year[(unit, t)][f_idx]                    # (n, 16)
                    files[unit_name][rows, :, j, k] = vals
                    if j == 0:
                        # Unit 0 ('robots'): vintage lightweighting on Body parts; full unit count on Electronics/non-Body
                        vals_body = body_year[t][f_idx]
                        kg[:, :, BODY_PART_MASK, :] += (
                            vals_body[:, :, None, None] * one[t][:, None, 0, BODY_PART_MASK, :])
                        kg[:, :, non_body_mask, :] += (
                            vals[:, :, None, None] * one[t][:, None, 0, non_body_mask, :])
                    else:
                        kg += vals[:, :, None, None] * one[t][:, None, j, :, :]
            files[element_name][rows] = kg

        # Separate D3 upstream primary demand (kg Si_11N, Ga, In per robot × robot unit flows)
        if has_upstream:
            for f_idx, up_name in enumerate(UPSTREAM_FILES):
                up_kg = np.zeros((n, N_YEARS, len(UPSTREAM_ELEMENTS)), dtype=np.float64)
                for t in TYPES:
                    if parts[t].upstream is not None:
                        u_per = np.asarray(parts[t].upstream[rows], dtype=np.float64)    # (n, 3)
                        up_kg += by_year[('robots', t)][f_idx][:, :, None] * u_per[:, None, :]
                files[up_name][rows] = up_kg

        print(f'04: runs {first_i + 1:,} to {rows.stop:,} of {draws:,} counted and verified', flush=True)

    for arr in files.values():
        arr.flush()

    with open(os.path.join(folder, AXES_FILE), 'w', encoding='utf-8') as handle:
        handle.write(f'dating: {DATING}\n')
        handle.write(f"{', '.join(UNIT_FILES)}: run; year {FIRST} to {LAST} (Option 1: stock 1 Jan, flows for 1 Jan); "
                     f"unit ({', '.join(UNITS)}); robot type ({', '.join(map(str, TYPES))})\n")
        handle.write(f"{', '.join(ARTICLE_FILES)}: run; year (Option 1); total fleet built, in use, retired, collected\n")
        handle.write(f"{', '.join(ELEMENT_FILES)}: run; year (Option 1); part ({', '.join(PARTS)}); "
                     f"element ({', '.join(elements)}); kg\n")
        handle.write(f"{', '.join(UPSTREAM_FILES)}: run; year (Option 1); D3 upstream element "
                     f"({', '.join(UPSTREAM_ELEMENTS)}); kg primary input (separate from physical robot mass)\n")

    # Summary statistics over runs above 0 (streamed to keep RAM small)
    summary = {}
    for unit_name, flow_name in zip(UNIT_FILES, FLOWS):
        for j, unit in enumerate(UNITS):
            values = np.array(files[unit_name][:, :, j, :], dtype=np.float64)
            total = (np.array(files[ARTICLE_FILES[FLOWS.index(flow_name)]], dtype=np.float64)
                     if unit == 'robots' else values.sum(axis=2))
            summary[(unit, 0, flow_name)] = stats_of(total)
            for k, t in enumerate(TYPES):
                summary[(unit, t, flow_name)] = stats_of(values[:, :, k])
            del values, total

    built = np.array(files['units_in'][:, :, UNITS.index('robots'), :], dtype=np.float64)
    article_built = np.maximum(np.array(files['article_in'], dtype=np.float64), 1e-30)
    for k, t in enumerate(TYPES):
        summary[(SHARE_QUANTITY, t, 'in')] = stats_of(100.0 * built[:, :, k] / article_built)
    del built, article_built

    summary.update(element_summary(files, elements))

    if has_upstream:
        for up_name, flow_name in zip(UPSTREAM_FILES, UPSTREAM_FLOWS):
            u_vals = np.array(files[up_name], dtype=np.float64)
            for u_idx, sym in enumerate(UPSTREAM_ELEMENTS):
                summary[('upstream', sym, flow_name)] = stats_of(u_vals[:, :, u_idx])
            del u_vals

    with open(os.path.join(folder, SUMMARY), 'w', newline='', encoding='utf-8') as handle:
        writer = csv.writer(handle)
        writer.writerow(('quantity', 'robot type', 'flow', 'year', 'median', '25 %', '75 %', '2.5 %', '97.5 %',
                         'held in % of the runs', 'dating'))
        for (what, which, flow_name), stats in summary.items():
            if what == 'element':
                quantity, robot_type = composition.ELEMENT_NAMES.get(which, which), 'all'
            elif what == 'element group':
                quantity, robot_type = f'{composition.ELEMENT_NAMES.get(which[0], which[0])}, {which[1]}', 'all'
            elif what == 'element part':
                quantity = f'{composition.ELEMENT_NAMES.get(which[0], which[0])}, {GROUP_OF[which[1]]}: {which[1]}'
                robot_type = 'all'
            elif what == 'upstream':
                quantity, robot_type = f'{composition.ELEMENT_NAMES.get(which, which)}, upstream primary', 'all'
            else:
                quantity, robot_type = what, which if which else 'all'
            for i in range(len(stats['median'])):
                cells = [f'{stats[key][i]:.6g}' if np.isfinite(stats[key][i]) else '–' for key in STATISTICS]
                writer.writerow((quantity, robot_type, flow_name, FIRST + i, *cells,
                                 f"{100 * stats['held'][i]:.1f}", DATING))

    # Resource limits vs USGS 2025 production & reserves (gross + net after EoL collection + D3 upstream)
    world, notes = references(params)
    limit_rows = compute_resource_limits(
        files, elements, world,
        upstream_in=files['upstream_in'] if has_upstream else None,
        scope_prefix='humanoid_robots',
    )
    write_resource_limits(os.path.join(folder, RESOURCE_LIMITS_FILE), limit_rows)

    # Global sensitivity decomposition (Spearman rho & PRCC, R7)
    sens_drivers = {
        'macro_ar1_shock': macro_shock,
        'robot_lifetime_factor': robot_factor,
        'joint_lifetime_factor': joint_factor,
        'pack_lifetime_factor': pack_factor,
        'weibull_shape_robot': beta_robot,
        'battery_replaced_below': threshold,
        'charge_time_hours': charge_hours,
        'pack_buffer_factor': buffer_factor,
        'battery_wh_per_kg_2040': wh_2040,
        'lightweighting_realization': lw_real,
        'eol_collection_b2b': eol_b2b,
        'eol_collection_dispersed': eol_disp,
        'duty_hours_type3': duty_hours[:, TYPES.index(3)],
        'operating_power_type3': power_w[:, TYPES.index(3)],
    }
    sens_targets = {
        'robots_stock_2040': np.array(files['article_stock'][:, -1], dtype=np.float64),
        'packs_stock_2040': np.array(files['units_stock'][:, -1, UNITS.index('battery packs'), :],
                                     dtype=np.float64).sum(axis=1),
    }
    for el_sym in ('Cu', 'Li', 'Nd', 'Dy', 'Al', 'Co', 'Mg', 'Ti'):
        if el_sym in elements:
            e_idx = elements.index(el_sym)
            sens_targets[f'{el_sym}_cum_in'] = np.array(
                files['elements_in'][:, :, :, e_idx], dtype=np.float64).sum(axis=(1, 2))
            sens_targets[f'{el_sym}_cum_collected'] = np.array(
                files['elements_collected'][:, :, :, e_idx], dtype=np.float64).sum(axis=(1, 2))
    if has_upstream:
        for u_idx, sym in enumerate(UPSTREAM_ELEMENTS):
            sens_targets[f'{sym}_upstream_cum_in'] = np.array(
                files['upstream_in'][:, :, u_idx], dtype=np.float64).sum(axis=1)
    write_sensitivity_summary(os.path.join(folder, SENSITIVITY_FILE), sens_drivers, sens_targets)
    mm.write_mcse_convergence(os.path.join(folder, 'mcse_convergence.csv'), sens_targets, positive_only=True)

    # Figures (all A4 landscape, FigureTests v0.8.0 compliant)
    figures = absolute(params.output.stock_and_flow_figures_dir)
    held = []
    with plt.rc_context(PRINT_STYLE):
        overview_page(summary, names, draws, os.path.join(figures, OVERVIEW), params.output.dpi)
        for symbol in elements:
            if not any(summary[('element', symbol, f)]['held'].max() > 0 for f in FLOWS):
                print(f'04: {composition.ELEMENT_NAMES.get(symbol, symbol)}: no numbers, 0 kg in every run; no page.')
                continue
            held.append(symbol)
            element_page(symbol, summary, world.get(symbol, {}), notes.get(symbol, []), draws,
                         os.path.join(figures, ELEMENTS_DIR, element_file(symbol)), params.output.dpi)
        distributions = os.path.join(figures, DISTRIBUTIONS_DIR)
        written = robots_in_use_page(files, draws, distributions, params.output.dpi)
        for year in DISTRIBUTION_YEARS:
            stock = np.asarray(files['elements_stock'][:, year - FIRST], dtype=np.float64)
            written += elements_pages(year, stock, elements, draws, distributions, params.output.dpi)
            written += parts_pages(year, stock, elements, distributions, params.output.dpi)
            del stock
    print(f'04: {len(written)} distribution and part-list pages in {distributions}.')
    without = [composition.ELEMENT_NAMES.get(s, s) for s in held if s not in world]
    if without:
        print(f"04: no world production or reserves for {', '.join(without)}; their pages say so.")
    med_robots = [float(f'{v:.7g}') for v in summary[('robots', 0, 'stock')]['median']]
    print(f'04 done: {draws:,} runs; robots on 1 January {FIRST} {med_robots[0]:,.0f}, on 1 January {LAST} '
          f'{med_robots[-1]:,.0f} (median); {len(held)} element pages, {RESOURCE_LIMITS_FILE} and '
          f'{SENSITIVITY_FILE} written.', flush=True)
    return 0


def main() -> int:
    try:
        params = current()
    except ParameterError as error:
        print(error, file=sys.stderr)
        return 1
    return run(params)


if __name__ == '__main__':
    raise SystemExit(main())
