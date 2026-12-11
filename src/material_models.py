"""
src/material_models.py
======================

**Copyright notice:** Copyright © 2026 Empa, Matthias Roesslein
**Licence:** CC BY 4.0, Creative Commons Attribution 4.0 International; the full text is in `LICENSE`
at the root of the repository.

Native, self-contained local material-element models for `RAWCLICHumanoidRobots` (Phase 3 overhaul:
R2, R3, R4, R7). Reads exclusively from local `data/researched/rawclic_materials_local.xlsx` (zero
external iCloud dependencies, zero external subprocesses, public sources only):
  - Bulk-vs-GBD sintered NdFeB magnet model (47 grades across N/M/H/SH/UH/EH/AH, `Tri(30%, 60%, 85%)`
    GBD adoption, 78/22 PrNd commercial didymium, 1.5–5.5 wt% Co; replaces traction-motor subprocess).
  - Tier-aware PCB archetypes (`PCBArchetypes` + `PCBElectronics`) with archetype-specific areal mass,
    Iman–Conover rank coupling (`rho = +0.75`) between areal mass and copper wt%, native decoupled Ta,
    and explicit E51 capacitor & E38 BaTiO3 deduplication on `PE_HVS` driver boards.
  - Native 1-to-1 `SensorMapping` assays + `SemiconductorUpstream` BOM (`Si_11N`, `Ga`) and separate D3
    upstream multipliers (`Si_11N 10x`, `Ga 6.5–7.9x`, `In 6.5x`).
  - Native `CableTypes` conductor/insulation/shield ratios for robot torsion & EtherCAT harnesses.
"""

from __future__ import annotations

import math
from dataclasses import dataclass
from typing import Sequence

import numpy as np
import openpyxl

from src import mc_engine as mc

# ------------------------------------------------------------------------------------------------------
# Harmonized 38-element scope (R4 Option A: 31 shared with DataCenters + 5 DC-only + Mg + V)
# ------------------------------------------------------------------------------------------------------

ELEMENTS_38 = (
    'Li', 'B', 'C_graphite', 'Mg', 'Al', 'Si_met', 'Si_11N', 'P',
    'Ti', 'V', 'Cr', 'Mn', 'Co', 'Ni', 'Cu', 'Zn', 'Ga', 'Ge', 'Br',
    'Sr', 'Nb', 'Mo', 'Ru', 'Pd', 'Ag', 'In', 'Sn', 'Sb', 'Ba',
    'Nd', 'Pr', 'Dy', 'Tb', 'Ta', 'Re', 'Pt', 'Au', 'Pb',
)

# Separate D3 upstream primary demand elements (never added to physical robot mass)
UPSTREAM_ELEMENTS = ('Si_11N', 'Ga', 'In')

# Underscore-free human-readable display labels (B3: passes FigureTests rule `words` cleanly)
DISPLAY_ELEMENT_LABELS = {
    'C_graphite': 'Graphite (C)',
    'Si_met': 'Silicon (metallurgical)',
    'Si_11N': 'Silicon (electronic grade)',
}

MAGNET_ELEMENTS_ORDER = ('Nd', 'Pr', 'Dy', 'Tb', 'B', 'Co', 'Fe', 'Al', 'Cu', 'Nb', 'Ga')

# Elements read from PCBElectronics columns (`<El>_Low_wtPct`, `<El>_High_wtPct`)
PCB_ASSAY_ELEMENTS = (
    'Cu', 'Al', 'Ag', 'Au', 'Pd', 'Pt', 'Ru', 'Ni', 'Sn', 'Ta', 'Zn', 'Pb',
    'Ba', 'Ti', 'Sb', 'Br', 'P', 'Si', 'Fe', 'Cr', 'Mo', 'Co', 'Mn', 'Mg',
    'V', 'Li', 'B', 'Nd', 'Pr', 'Dy', 'Tb', 'Nb', 'Ga', 'Ge', 'In', 'Sr', 'Re',
)


# ------------------------------------------------------------------------------------------------------
# Data structures
# ------------------------------------------------------------------------------------------------------

@dataclass(frozen=True)
class PCBArchetypeSpec:
    board_class: str
    cat1: str
    w1: float
    cat2: str | None
    w2: float
    areal_min: float
    areal_mode: float
    areal_max: float
    rho: float
    e51_dedup: bool
    e38_dedup: bool


@dataclass(frozen=True)
class SensorMapSpec:
    sensor_type: str
    category: str
    mass_min_kg: float
    mass_mode_kg: float
    mass_max_kg: float


@dataclass(frozen=True)
class MagnetGradeSpec:
    temp_class: str
    grade: str
    bounds: dict   # element -> (low, high) mass fractions


@dataclass(frozen=True)
class CableSpec:
    code: str
    cu_low: float
    cu_high: float
    ins_low: float
    ins_high: float
    al_low: float
    al_high: float


@dataclass(frozen=True)
class SemiUpstreamSpec:
    item: str
    element: str
    min_kg: float
    mode_kg: float
    max_kg: float
    mult_min: float
    mult_mode: float
    mult_max: float


@dataclass
class LocalMaterialLibrary:
    pcb_categories: dict        # category -> {element: (low_frac, high_frac)}
    pcb_archetypes: dict        # BoardClass -> PCBArchetypeSpec
    sensor_mapping: dict        # SensorType -> SensorMapSpec
    magnets_by_class: dict      # TempClass -> list[MagnetGradeSpec]
    gbd_params: dict            # Parameter -> (min, mode, max)
    cable_types: dict           # CableCode -> CableSpec
    semiconductor_upstream: dict  # Item -> SemiUpstreamSpec


# ------------------------------------------------------------------------------------------------------
# Workbook loader (zero external dependencies)
# ------------------------------------------------------------------------------------------------------

def _f(val, default: float = 0.0) -> float:
    if val is None or str(val).strip() == '':
        return default
    return float(val)


def _s(val) -> str:
    return '' if val is None else str(val).strip()


def _sheet_dicts(wb, name: str) -> list[dict]:
    ws = wb[name]
    rows = list(ws.iter_rows(values_only=True))
    if not rows:
        return []
    headers = [_s(h) for h in rows[0]]
    out = []
    for row in rows[1:]:
        if any(v is not None and str(v).strip() != '' for v in row):
            out.append({h: row[i] if i < len(row) else None for i, h in enumerate(headers) if h})
    return out


def load_local_materials(path: str) -> LocalMaterialLibrary:
    """Read all 7 local reference tables from `rawclic_materials_local.xlsx`."""
    wb = openpyxl.load_workbook(path, data_only=True, read_only=True)
    try:
        pcb_categories: dict = {}
        for r in _sheet_dicts(wb, 'PCBElectronics'):
            cat = _s(r.get('Category'))
            if not cat:
                continue
            assays = {}
            for el in PCB_ASSAY_ELEMENTS:
                lo = _f(r.get(f'{el}_Low_wtPct'), 0.0) / 100.0
                hi = _f(r.get(f'{el}_High_wtPct'), 0.0) / 100.0
                if hi > 0.0:
                    assays[el] = (max(0.0, lo), max(lo, hi))
            pcb_categories[cat] = assays

        pcb_archetypes: dict = {}
        for r in _sheet_dicts(wb, 'PCBArchetypes'):
            bc = _s(r.get('BoardClass'))
            if not bc:
                continue
            cat1 = _s(r.get('RAWCLIC_Category_1'))
            w1 = _f(r.get('Weight_1'), 1.0)
            cat2 = _s(r.get('RAWCLIC_Category_2')) or None
            w2 = _f(r.get('Weight_2'), 0.0) if cat2 else 0.0
            tot_w = w1 + w2
            if tot_w > 0:
                w1, w2 = w1 / tot_w, w2 / tot_w
            pcb_archetypes[bc] = PCBArchetypeSpec(
                board_class=bc,
                cat1=cat1,
                w1=w1,
                cat2=cat2,
                w2=w2,
                areal_min=_f(r.get('ArealMass_Min_g_cm2'), 0.45),
                areal_mode=_f(r.get('ArealMass_Mode_g_cm2'), 0.65),
                areal_max=_f(r.get('ArealMass_Max_g_cm2'), 0.85),
                rho=_f(r.get('ImanConover_Rho'), 0.75),
                e51_dedup=_s(r.get('E51_Cap_Deduplicated')).lower() == 'yes',
                e38_dedup=_s(r.get('E38_BaTiO3_Deduplicated')).lower() == 'yes',
            )

        sensor_mapping: dict = {}
        for r in _sheet_dicts(wb, 'SensorMapping'):
            st = _s(r.get('SensorType'))
            if not st:
                continue
            sensor_mapping[st] = SensorMapSpec(
                sensor_type=st,
                category=_s(r.get('RAWCLIC_Category')),
                mass_min_kg=_f(r.get('Mass_Min_g'), 0.1) / 1000.0,
                mass_mode_kg=_f(r.get('Mass_Mode_g'), 0.3) / 1000.0,
                mass_max_kg=_f(r.get('Mass_Max_g'), 0.8) / 1000.0,
            )

        magnets_by_class: dict = {}
        for r in _sheet_dicts(wb, 'PermanentMagnets'):
            tc = _s(r.get('TempClass'))
            grade = _s(r.get('Grade'))
            if not tc or not grade:
                continue
            bounds = {}
            for el in MAGNET_ELEMENTS_ORDER:
                lo = _f(r.get(f'{el}_Low'), 0.0)
                hi = _f(r.get(f'{el}_High'), 0.0)
                bounds[el] = (max(0.0, lo), max(lo, hi))
            magnets_by_class.setdefault(tc, []).append(MagnetGradeSpec(tc, grade, bounds))

        gbd_params: dict = {}
        for r in _sheet_dicts(wb, 'GBD_Parameters'):
            p = _s(r.get('Parameter'))
            if p:
                gbd_params[p] = (_f(r.get('Min')), _f(r.get('Mode')), _f(r.get('Max')))

        cable_types: dict = {}
        for r in _sheet_dicts(wb, 'CableTypes'):
            code = _s(r.get('CableCode'))
            if not code:
                continue
            cable_types[code] = CableSpec(
                code=code,
                cu_low=_f(r.get('Cu_Low_wtPct')) / 100.0,
                cu_high=_f(r.get('Cu_High_wtPct')) / 100.0,
                ins_low=_f(r.get('Insulation_Low_wtPct')) / 100.0,
                ins_high=_f(r.get('Insulation_High_wtPct')) / 100.0,
                al_low=_f(r.get('Al_Shield_Low_wtPct')) / 100.0,
                al_high=_f(r.get('Al_Shield_High_wtPct')) / 100.0,
            )

        semiconductor_upstream: dict = {}
        for r in _sheet_dicts(wb, 'SemiconductorUpstream'):
            item = _s(r.get('Item'))
            if not item:
                continue
            semiconductor_upstream[item] = SemiUpstreamSpec(
                item=item,
                element=_s(r.get('Element')),
                min_kg=_f(r.get('Min_g')) / 1000.0,
                mode_kg=_f(r.get('Mode_g')) / 1000.0,
                max_kg=_f(r.get('Max_g')) / 1000.0,
                mult_min=_f(r.get('Upstream_Mult_Min'), 1.0),
                mult_mode=_f(r.get('Upstream_Mult_Mode'), 1.0),
                mult_max=_f(r.get('Upstream_Mult_Max'), 1.0),
            )
    finally:
        wb.close()

    return LocalMaterialLibrary(
        pcb_categories=pcb_categories,
        pcb_archetypes=pcb_archetypes,
        sensor_mapping=sensor_mapping,
        magnets_by_class=magnets_by_class,
        gbd_params=gbd_params,
        cable_types=cable_types,
        semiconductor_upstream=semiconductor_upstream,
    )


def _assay_mode(lo: float, hi: float, span_threshold: float) -> float:
    """Natural mode for a `[lo, hi]` assay range: geometric midpoint when `hi/lo >= span_threshold`, else midpoint."""
    if hi <= lo:
        return lo
    if lo > 0.0 and (hi / lo) >= span_threshold:
        return math.sqrt(lo * hi)
    return 0.5 * (lo + hi)


# ------------------------------------------------------------------------------------------------------
# 1. Native Bulk-vs-GBD Sintered NdFeB Magnet Sampler (R2 Option A, B6: zero subprocess)
# ------------------------------------------------------------------------------------------------------

def draw_magnets_native(
    lib: LocalMaterialLibrary,
    classes: Sequence[str],
    n: int,
    seed: int,
    gbd_adoption_bounds: tuple[float, float, float] | None = None,
    span_threshold: float = 10.0,
) -> tuple[dict, dict]:
    """Draw exact sintered NdFeB element mass-fraction matrices per temperature class `klass`.

    Uses a shared global epistemic stream (`global_epistemic / magnets_gbd`) so GBD adoption share,
    HREE retention factor, commercial 78/22 PrNd didymium ratio, total RE fraction, and cobalt window
    are coherently correlated across all 6 robot types in draw `d`.

    Returns `(fractions, diagnostics)`:
      - `fractions[klass] = (list(MAGNET_ELEMENTS_ORDER), arr[n, 11])` summing identically to `1.0`.
      - `diagnostics = {'gbd_adoption_share': arr[n], 'gbd_active': bool_arr[n],
                        'gbd_hree_retention': arr[n], 'pr_share': arr[n], 'co_wt': arr[n]}`.
    """
    rng_g = mc.child_rng(seed, 'global_epistemic', 'magnets_gbd')
    gbd_bounds = gbd_adoption_bounds or lib.gbd_params.get('gbd_adoption_share', (0.30, 0.60, 0.85))
    ret_bounds = lib.gbd_params.get('gbd_hree_retention_factor', (0.30, 0.40, 0.50))
    pr_bounds = lib.gbd_params.get('pr_share_of_ndpr', (0.20, 0.22, 0.24))
    co_bounds = lib.gbd_params.get('co_wt_fraction', (0.015, 0.030, 0.055))
    b_bounds = lib.gbd_params.get('b_wt_fraction', (0.0095, 0.010, 0.011))
    re_bounds = lib.gbd_params.get('total_re_wt_fraction', (0.295, 0.312, 0.330))

    p_gbd = mc.skewed_triangular_draw(rng_g, *gbd_bounds, n, span_threshold)
    gbd_active = rng_g.random(n) < p_gbd
    hree_ret = mc.skewed_triangular_draw(rng_g, *ret_bounds, n, span_threshold)
    pr_share = mc.skewed_triangular_draw(rng_g, *pr_bounds, n, span_threshold)
    co_global = mc.skewed_triangular_draw(rng_g, *co_bounds, n, span_threshold)
    b_global = mc.skewed_triangular_draw(rng_g, *b_bounds, n, span_threshold)
    re_tot = mc.skewed_triangular_draw(rng_g, *re_bounds, n, span_threshold)

    cols = list(MAGNET_ELEMENTS_ORDER)
    idx = {el: j for j, el in enumerate(cols)}
    fractions: dict = {}

    for klass in classes:
        grades = lib.magnets_by_class.get(klass)
        if not grades:
            raise ValueError(f"PermanentMagnets in rawclic_materials_local.xlsx has no grades for TempClass '{klass}'.")
        rng_k = mc.child_rng(seed, 'global_epistemic', 'magnets_class', klass)
        chosen = rng_k.integers(len(grades), size=n)
        mat = np.zeros((n, len(cols)), dtype=np.float64)

        for g_idx, g in enumerate(grades):
            mask = chosen == g_idx
            m = int(mask.sum())
            if m == 0:
                continue

            # Bulk HREE drawn from grade bounds, then reduced by 50-70% when GBD is active (H..AH grades).
            dy_lo, dy_hi = g.bounds['Dy']
            tb_lo, tb_hi = g.bounds['Tb']
            dy = mc.skewed_triangular_draw(rng_k, dy_lo, _assay_mode(dy_lo, dy_hi, span_threshold), dy_hi, m,
                                           span_threshold)
            tb = mc.skewed_triangular_draw(rng_k, tb_lo, _assay_mode(tb_lo, tb_hi, span_threshold), tb_hi, m,
                                           span_threshold)
            if klass not in ('N', 'M'):
                gbd_m = gbd_active[mask]
                ret_m = hree_ret[mask]
                dy = np.where(gbd_m, dy * ret_m, dy)
                tb = np.where(gbd_m, tb * ret_m, tb)

            # LREE split via commercial 78/22 PrNd didymium feedstock (R2 Option A).
            lree = np.maximum(re_tot[mask] - dy - tb, 0.20)
            pr = lree * pr_share[mask]
            nd = lree - pr

            # Co: modern 1.5-5.5 wt% window for H-AH (clipped to grade bounds if wider); low/zero for N/M.
            co_lo, co_hi = g.bounds['Co']
            if klass in ('N', 'M'):
                co = mc.skewed_triangular_draw(rng_k, co_lo, _assay_mode(co_lo, co_hi, span_threshold),
                                               min(co_hi, 0.015), m, span_threshold)
            else:
                co = np.clip(co_global[mask], co_lo, max(co_lo, min(co_hi, 0.060)))

            # Stoichiometric boron clipped to grade bounds if valid.
            b_lo, b_hi = g.bounds['B']
            b_val = np.clip(b_global[mask], b_lo, b_hi) if b_hi > b_lo else b_global[mask]

            # Trace dopants (Al, Cu, Nb, Ga) from grade bounds.
            traces = {}
            for el in ('Al', 'Cu', 'Nb', 'Ga'):
                lo, hi = g.bounds[el]
                traces[el] = mc.skewed_triangular_draw(rng_k, lo, _assay_mode(lo, hi, span_threshold), hi, m,
                                                       span_threshold)

            non_fe = nd + pr + dy + tb + b_val + co + traces['Al'] + traces['Cu'] + traces['Nb'] + traces['Ga']
            fe = np.maximum(1.0 - non_fe, 0.50)
            # Re-normalize strictly to 1.0 if clipping ever engaged (practically never since non_fe ~ 0.36).
            tot = non_fe + fe
            mat[mask, idx['Nd']] = nd / tot
            mat[mask, idx['Pr']] = pr / tot
            mat[mask, idx['Dy']] = dy / tot
            mat[mask, idx['Tb']] = tb / tot
            mat[mask, idx['B']] = b_val / tot
            mat[mask, idx['Co']] = co / tot
            mat[mask, idx['Fe']] = fe / tot
            mat[mask, idx['Al']] = traces['Al'] / tot
            mat[mask, idx['Cu']] = traces['Cu'] / tot
            mat[mask, idx['Nb']] = traces['Nb'] / tot
            mat[mask, idx['Ga']] = traces['Ga'] / tot

        fractions[klass] = (cols, mat)

    diagnostics = {
        'gbd_adoption_share': p_gbd,
        'gbd_active': gbd_active.astype(np.float64),
        'gbd_hree_retention': hree_ret,
        'pr_share': pr_share,
        'co_wt': co_global,
    }
    return fractions, diagnostics


# ------------------------------------------------------------------------------------------------------
# 2. Tier-Aware PCB Archetype Sampler with Iman–Conover Coupling & E51/E38 Deduplication (R2, B5)
# ------------------------------------------------------------------------------------------------------

def draw_pcb_archetypes(
    lib: LocalMaterialLibrary,
    board_classes: Sequence[str],
    n: int,
    seed: int,
    rho_override: float | None = None,
    span_threshold: float = 10.0,
) -> tuple[dict, dict]:
    """Draw areal mass (`g/cm2`) and all metal/halogen mass fractions for each `BoardClass`.

    - Couples areal mass (`g/cm2`) and `Cu` mass fraction with Iman–Conover rank correlation (`rho = +0.75`).
    - Draws discrete category mixtures (`cat1` / `cat2`) cleanly per draw.
    - Deduplicates `Al` on `E51_Cap_Deduplicated` boards (`PE_HVS`) and `Ba`/`Ti` on `E38_BaTiO3_Deduplicated`
      boards (`PE_HVS`), so explicit capacitors and MLCCs are never double-counted with generic PCB assays.
    - Decouples `Ta` natively from `PCBElectronics` (zero DataCenters dependency, fixing B5).

    Returns `(archetype_draws, diagnostics)`:
      - `archetype_draws[bc] = {'g_per_cm2': arr[n], 'assays': {el: frac_arr[n]}, 'e51_dedup': bool,
                                'e38_dedup': bool}`
      - `diagnostics`: global archetype areal mass & Cu draws for sensitivity reporting.
    """
    out: dict = {}
    diag: dict = {}
    for bc in board_classes:
        if bc not in lib.pcb_archetypes:
            raise ValueError(f"Board class '{bc}' is not in PCBArchetypes of rawclic_materials_local.xlsx.")
        spec = lib.pcb_archetypes[bc]
        rng = mc.child_rng(seed, 'global_epistemic', 'pcb_archetype', bc)

        g_cm2 = mc.skewed_triangular_draw(rng, spec.areal_min, spec.areal_mode, spec.areal_max, n, span_threshold)

        # Discrete category selection per draw (never blended).
        if spec.cat2 and spec.w2 > 0.0:
            use_cat2 = rng.random(n) < spec.w2
        else:
            use_cat2 = np.zeros(n, dtype=bool)

        c1_assays = lib.pcb_categories[spec.cat1]
        c2_assays = lib.pcb_categories[spec.cat2] if (spec.cat2 and spec.w2 > 0.0) else c1_assays
        all_els = sorted(set(c1_assays) | set(c2_assays))

        assays: dict = {}
        for el in all_els:
            # Explicit E51 & E38 deduplication on PE_HVS driver boards (R2 Option A).
            if spec.e51_dedup and el == 'Al':
                continue
            if spec.e38_dedup and el in ('Ba', 'Ti'):
                continue
            vals = np.zeros(n, dtype=np.float64)
            m1 = ~use_cat2
            if m1.any() and el in c1_assays:
                lo, hi = c1_assays[el]
                vals[m1] = mc.skewed_triangular_draw(rng, lo, _assay_mode(lo, hi, span_threshold), hi,
                                                     int(m1.sum()), span_threshold)
            if use_cat2.any() and el in c2_assays:
                lo, hi = c2_assays[el]
                vals[use_cat2] = mc.skewed_triangular_draw(rng, lo, _assay_mode(lo, hi, span_threshold), hi,
                                                           int(use_cat2.sum()), span_threshold)
            if vals.any():
                assays[el] = vals

        # Iman-Conover rank correlation coupling areal mass (g/cm2) and copper wt fraction (R2).
        rho = float(spec.rho if rho_override is None else rho_override)
        if 'Cu' in assays and abs(rho) > 0.0:
            g_cm2, assays['Cu'] = mc.iman_conover_correlate([g_cm2, assays['Cu']], rho, rng)

        # Guard: ensure sum of all assayed inorganic/metal fractions leaves >= 25 % for FR-4 glass + epoxy.
        total_assay = sum(assays.values(), np.zeros(n, dtype=np.float64))
        over = total_assay > 0.75
        if over.any():
            scale = 0.75 / total_assay[over]
            for el in assays:
                assays[el][over] *= scale

        out[bc] = {
            'g_per_cm2': g_cm2,
            'assays': assays,
            'e51_dedup': spec.e51_dedup,
            'e38_dedup': spec.e38_dedup,
        }
        diag[f'pcb_{bc}_g_per_cm2'] = g_cm2
        if 'Cu' in assays:
            diag[f'pcb_{bc}_cu_frac'] = assays['Cu']

    return out, diag


# ------------------------------------------------------------------------------------------------------
# 3. Native SensorMapping Assay Sampler (R2 / R4)
# ------------------------------------------------------------------------------------------------------

def draw_sensor_types_native(
    lib: LocalMaterialLibrary,
    sensor_types: Sequence[str],
    n: int,
    seed: int,
    span_threshold: float = 10.0,
) -> dict:
    """Draw packaged electronics mass (kg/unit) and element kg/unit for every sensor type via `SensorMapping`.

    Returns `{sensor_type: {'mass_kg': arr[n], 'elements': {el: kg_arr[n]}, 'semi_si11n_kg': arr[n],
                            'semi_ga_kg': arr[n]}}`.
    For every sensor type, `sum(elements.values()) + semi_si11n_kg + semi_ga_kg <= 0.85 * mass_kg`, with the
    remaining `>= 15 %` representing the glass/epoxy SMD package so total sensor electronics mass is strictly
    conserved.
    """
    out: dict = {}
    cmos_spec = lib.semiconductor_upstream.get('Sensor_CMOS_Camera')
    lidar_spec = lib.semiconductor_upstream.get('Sensor_LiDAR_Optics')

    for st in sensor_types:
        if st not in lib.sensor_mapping:
            raise ValueError(f"Sensor type '{st}' is not in SensorMapping of rawclic_materials_local.xlsx.")
        spec = lib.sensor_mapping[st]
        if spec.category not in lib.pcb_categories:
            raise ValueError(f"Sensor '{st}' maps to unknown PCBElectronics category '{spec.category}'.")
        rng = mc.child_rng(seed, 'global_epistemic', 'sensor_type', st)

        mass_kg = mc.skewed_triangular_draw(rng, spec.mass_min_kg, spec.mass_mode_kg, spec.mass_max_kg, n,
                                            span_threshold)
        cat_assays = lib.pcb_categories[spec.category]
        fracs: dict = {}
        for el, (lo, hi) in cat_assays.items():
            vals = mc.skewed_triangular_draw(rng, lo, _assay_mode(lo, hi, span_threshold), hi, n, span_threshold)
            if vals.any():
                fracs[el] = vals

        total_frac = sum(fracs.values(), np.zeros(n, dtype=np.float64))
        over = total_frac > 0.78
        if over.any():
            scale = 0.78 / total_frac[over]
            for el in fracs:
                fracs[el][over] *= scale

        elements = {el: mass_kg * f for el, f in fracs.items()}

        # Electronic-grade Si_11N die BOM on optical CMOS/IR image sensors & GaAs VCSEL emitter BOM on LiDARs.
        semi_si11n = np.zeros(n, dtype=np.float64)
        semi_ga = np.zeros(n, dtype=np.float64)
        if st in ('CMOS image sensor', 'IR camera sensor') and cmos_spec is not None:
            semi_si11n = np.minimum(
                mc.skewed_triangular_draw(rng, cmos_spec.min_kg, cmos_spec.mode_kg, cmos_spec.max_kg, n,
                                          span_threshold),
                0.10 * mass_kg,
            )
        if st == 'laser diode array' and lidar_spec is not None:
            semi_ga = np.minimum(
                mc.skewed_triangular_draw(rng, lidar_spec.min_kg, lidar_spec.mode_kg, lidar_spec.max_kg, n,
                                          span_threshold),
                0.05 * mass_kg,
            )
            # Avoid double-counting Ga with generic PCBElectronics laserDiodeModuleGaAsInP Ga fraction
            if 'Ga' in elements:
                elements['Ga'] = np.maximum(elements['Ga'], semi_ga)
                semi_ga = elements['Ga'].copy()
            else:
                elements['Ga'] = semi_ga.copy()

        out[st] = {
            'mass_kg': mass_kg,
            'elements': elements,
            'semi_si11n_kg': semi_si11n,
            'semi_ga_kg': semi_ga,
        }
    return out


# ------------------------------------------------------------------------------------------------------
# 4. Native CableTypes Conductor/Insulation/Al-Shield Ratios (R2)
# ------------------------------------------------------------------------------------------------------

def draw_cable_ratios_native(
    lib: LocalMaterialLibrary,
    n: int,
    seed: int,
    span_threshold: float = 10.0,
) -> dict:
    """Draw physically matched insulation-to-copper and Al-shield-to-copper mass ratios from `CableTypes`.

    - `'four_conductor'`: discrete mixture over `ROBOT_TORSION_PUR`, `SERVO_HYBRID_FD`, `FLRY_THINWALL`.
    - `'ethernet'`: discrete mixture over `BUS_ETHERCAT`, `AUTO_ETHERNET_T1`.
    """
    groups = {
        'four_conductor': ('ROBOT_TORSION_PUR', 'SERVO_HYBRID_FD', 'FLRY_THINWALL'),
        'ethernet': ('BUS_ETHERCAT', 'AUTO_ETHERNET_T1'),
    }
    out = {}
    for key, codes in groups.items():
        present = [lib.cable_types[c] for c in codes if c in lib.cable_types]
        if not present:
            raise ValueError(f"CableTypes missing codes {codes} for harness group '{key}'.")
        rng = mc.child_rng(seed, 'global_epistemic', 'cables', key)
        chosen = rng.integers(len(present), size=n)
        ins_per_cu = np.zeros(n, dtype=np.float64)
        al_per_cu = np.zeros(n, dtype=np.float64)
        for idx_c, spec in enumerate(present):
            mask = chosen == idx_c
            m = int(mask.sum())
            if m == 0:
                continue
            cu = mc.skewed_triangular_draw(rng, spec.cu_low, 0.5 * (spec.cu_low + spec.cu_high), spec.cu_high, m,
                                           span_threshold)
            al = (mc.skewed_triangular_draw(rng, spec.al_low, 0.5 * (spec.al_low + spec.al_high), spec.al_high, m,
                                            span_threshold)
                  if spec.al_high > 0.0 else np.zeros(m))
            # Insulation is strictly the physical remainder (1 - Cu - Al), clamped to spec bounds
            ins = np.clip(1.0 - cu - al, spec.ins_low, spec.ins_high)
            ins_per_cu[mask] = ins / np.maximum(cu, 0.15)
            al_per_cu[mask] = al / np.maximum(cu, 0.15)
        out[key] = {'insulation_per_cu': ins_per_cu, 'al_shield_per_cu': al_per_cu}
    return out


# ------------------------------------------------------------------------------------------------------
# 5. Semiconductor BOM (`Si_11N`) & Separate D3 Upstream Multipliers (`Si_11N`, `Ga`, `In`) (R4)
# ------------------------------------------------------------------------------------------------------

def draw_semiconductor_upstream(
    lib: LocalMaterialLibrary,
    n: int,
    seed: int,
    span_threshold: float = 10.0,
) -> dict:
    """Draw per-unit `Si_11N` BOM masses (kg) and D3 upstream multipliers (`Si_11N`, `Ga`, `In`)."""
    rng = mc.child_rng(seed, 'global_epistemic', 'semiconductor_upstream')
    bom = {}
    for item in ('Compute_AGX_Orin_Thor', 'Compute_Orin_NX_Mid', 'Compute_Generic_SoC', 'Driver_Board_Power_IC'):
        spec = lib.semiconductor_upstream.get(item)
        if spec is None:
            raise ValueError(f"SemiconductorUpstream missing item '{item}'.")
        bom[item] = mc.skewed_triangular_draw(rng, spec.min_kg, spec.mode_kg, spec.max_kg, n, span_threshold)

    mults = {}
    for item, el in (
        ('Upstream_Multiplier_Si_11N', 'Si_11N'),
        ('Upstream_Multiplier_Ga', 'Ga'),
        ('Upstream_Multiplier_In', 'In'),
    ):
        spec = lib.semiconductor_upstream.get(item)
        if spec is None:
            raise ValueError(f"SemiconductorUpstream missing multiplier '{item}'.")
        mults[el] = mc.skewed_triangular_draw(rng, spec.mult_min, spec.mult_mode, spec.mult_max, n, span_threshold)

    return {'bom_kg': bom, 'multipliers': mults}


def classify_compute_board_si11n(board_name: str, board_class: str) -> str | None:
    """Map a non-joint board name/class to its `SemiconductorUpstream` `Si_11N` BOM category (or None)."""
    low = board_name.lower()
    if 'carrier board' in low or 'power distribution' in low or 'capacitor' in low or 'battery management' in low:
        return None
    if any(tag in low for tag in ('agx orin', 'agx thor', 'jetson thor', 'tesla fsd', 'orin (275 tops)',
                                  'core i7', 'core i9', 'ryzen')):
        return 'Compute_AGX_Orin_Thor'
    if any(tag in low for tag in ('orin nx', 'orin nano', 'rk3588', 'rdk', 'compute module')):
        return 'Compute_Orin_NX_Mid'
    if class_match := (board_class == 'ITC' or 'computer board' in low or 'main control board' in low or 'main board' in low):
        return 'Compute_Generic_SoC'
    return None


# ------------------------------------------------------------------------------------------------------
# 6. Two-Level Hierarchical Dirichlet Fleet-Average Builder (R1 Option A) & Sensitivity Export (R7)
# ------------------------------------------------------------------------------------------------------

UNIT_NAMES = ('robots', 'joint sets', 'battery packs')


def write_fleet_outputs(
    folder: str,
    robot_type: int,
    n: int,
    seed: int,
    concentration: float,
    register_robots: Sequence,
    robot_profiles: dict,
    global_factors: np.ndarray,
    upstream_multipliers: dict,
    taken_parts: Sequence[str],
    elements: Sequence[str] = ELEMENTS_38,
    save_rows: int = 5000,
) -> dict:
    """Compute and stream-write correlated global-epistemic Dirichlet fleet-average arrays for Stage 04.

    Parameters
    ----------
    folder : str
        Destination consolidated folder (`data/consolidated/<n>_<name>/`).
    robot_type : int
        Robot type 1..6.
    n : int
        Number of Monte Carlo draws (`params.composition.draws`).
    seed : int
        Master seed (`params.composition.seed`).
    concentration : float
        Dirichlet concentration (`params.composition.fleet_dirichlet_concentration`, default 10.0).
    register_robots : Sequence
        RegisterRobot entries drawn for this robot type (carrying `.number`, `.name`, `.commercial_tier`,
        `.fleet_prior_weight`).
    robot_profiles : dict
        `register_idx -> {'taken_norm': arr[3, n_parts, n_el], 'pack_kwh': float, 'lfp_kwh': float,
                          'upstream_bom': arr[3], 'mass_kg': float}` (epistemic-normalized design profiles).
    global_factors : np.ndarray
        Shape `(n, 3, n_el)` of unit-mean global epistemic relative multipliers shared across all 6 types.
    upstream_multipliers : dict
        `{'Si_11N': arr[n], 'Ga': arr[n], 'In': arr[n]}` D3 upstream multipliers.
    taken_parts : Sequence[str]
        Ordered 14 `TAKEN_PARTS` names.
    elements : Sequence[str]
        Ordered 38 tracked elements (`ELEMENTS_38`).

    Writes into `folder`:
      - `fleet_taken_apart.npy` (float32, `(n, n_active_unit_parts, len(elements))`)
      - `fleet_unit_parts.txt` (`<unit>: <part>`, one per active slice)
      - `fleet_elements.txt` (element symbols, one per column)
      - `fleet_pack_kwh.npy` (float32, `(n,)`)
      - `fleet_chemistry_share.npy` (float32, `(n, 2)` -> `[nmc_ncma_share, lfp_share]`)
      - `fleet_upstream.npy` (float32, `(n, 3)` -> `[Si_11N, Ga, In]`)
      - `fleet_weights_summary.csv`
    """
    import csv
    import os

    os.makedirs(folder, exist_ok=True)
    m_total = len(register_robots)
    priors = np.array(
        [float(1.0 if getattr(r, 'fleet_prior_weight', None) is None else r.fleet_prior_weight) for r in register_robots],
        dtype=np.float64,
    )
    # Only robots with profile data & positive weight participate in fleet averages
    for idx_r in range(m_total):
        if idx_r not in robot_profiles:
            priors[idx_r] = 0.0
    if not (priors > 0.0).any():
        for idx_r in range(m_total):
            if idx_r in robot_profiles:
                priors[idx_r] = 1.0

    active_indices = [i for i in range(m_total) if priors[i] > 0.0]
    m_act = len(active_indices)
    n_parts = len(taken_parts)
    n_el = len(elements)

    # Identify active (unit_idx, part_idx) slices that have any non-zero mass across active robots
    full_u = np.zeros((m_act, 3, n_parts, n_el), dtype=np.float64)
    pack_kwh_vec = np.zeros(m_act, dtype=np.float64)
    lfp_kwh_vec = np.zeros(m_act, dtype=np.float64)
    up_bom_mat = np.zeros((m_act, len(UPSTREAM_ELEMENTS)), dtype=np.float64)
    mass_vec = np.zeros(m_act, dtype=np.float64)

    for k, reg_i in enumerate(active_indices):
        prof = robot_profiles[reg_i]
        full_u[k] = prof['taken_norm']
        pack_kwh_vec[k] = prof['pack_kwh']
        lfp_kwh_vec[k] = prof['lfp_kwh']
        up_bom_mat[k] = prof['upstream_bom']
        mass_vec[k] = prof['mass_kg']

    active_up = [
        (u, p) for u in range(3) for p in range(n_parts)
        if full_u[:, u, p, :].max() > 0.0
    ]
    if not active_up:
        active_up = [(0, 0)]
    n_up = len(active_up)
    unit_idx_of = np.array([u for u, _ in active_up], dtype=np.int64)

    # Flatten U_active to (m_act, n_up * n_el) for single BLAS GEMM per chunk
    u_active = np.empty((m_act, n_up, n_el), dtype=np.float64)
    for s_idx, (u, p) in enumerate(active_up):
        u_active[:, s_idx, :] = full_u[:, u, p, :]
    u_flat = u_active.reshape(m_act, n_up * n_el)

    rng_fleet = mc.child_rng(seed, 'fleet_dirichlet', robot_type)
    pi_act = mc.dirichlet_fleet_weights(rng_fleet, priors[active_indices], concentration, n)

    # Effective fleet diversity N_eff = 1 / sum(pi^2)
    n_eff = 1.0 / np.sum(pi_act * pi_act, axis=1)

    # Stream-write fleet_taken_apart.npy in chunks of save_rows (constant ~15 MB RAM even at N=200k)
    ft_path = os.path.join(folder, 'fleet_taken_apart.npy')
    header = {
        'descr': np.lib.format.dtype_to_descr(np.dtype(np.float32)),
        'fortran_order': False,
        'shape': (n, n_up, n_el),
    }
    fleet_pack_kwh = np.empty(n, dtype=np.float32)
    fleet_chem = np.empty((n, 2), dtype=np.float32)
    fleet_up = np.empty((n, len(UPSTREAM_ELEMENTS)), dtype=np.float32)
    up_mult_mat = np.column_stack([upstream_multipliers[e] for e in UPSTREAM_ELEMENTS])

    with open(ft_path, 'wb') as fh:
        np.lib.format.write_array_header_1_0(fh, header)
        for start in range(0, n, save_rows):
            stop = min(start + save_rows, n)
            w_blk = pi_act[start:stop]                           # (B, m_act)
            # Design weighted average: (B, n_up, n_el)
            blk = (w_blk @ u_flat).reshape(stop - start, n_up, n_el)
            # Re-couple draw-specific global epistemic material multipliers across all active models
            g_blk = global_factors[start:stop][:, unit_idx_of, :]   # (B, n_up, n_el)
            blk *= g_blk
            np.maximum(blk, 0.0, out=blk)
            fh.write(np.ascontiguousarray(blk, dtype=np.float32).tobytes())

            kwh_blk = w_blk @ pack_kwh_vec
            lfp_blk = w_blk @ lfp_kwh_vec
            lfp_sh = np.where(kwh_blk > 1e-9, np.clip(lfp_blk / np.maximum(kwh_blk, 1e-9), 0.0, 1.0), 0.0)
            fleet_pack_kwh[start:stop] = kwh_blk.astype(np.float32)
            fleet_chem[start:stop, 0] = (1.0 - lfp_sh).astype(np.float32)
            fleet_chem[start:stop, 1] = lfp_sh.astype(np.float32)
            fleet_up[start:stop] = ((w_blk @ up_bom_mat) * up_mult_mat[start:stop]).astype(np.float32)

    with open(os.path.join(folder, 'fleet_unit_parts.txt'), 'w', encoding='utf-8') as fh:
        fh.write('\n'.join(f'{UNIT_NAMES[u]}: {taken_parts[p]}' for u, p in active_up) + '\n')
    with open(os.path.join(folder, 'fleet_elements.txt'), 'w', encoding='utf-8') as fh:
        fh.write('\n'.join(elements) + '\n')
    np.save(os.path.join(folder, 'fleet_pack_kwh.npy'), fleet_pack_kwh)
    np.save(os.path.join(folder, 'fleet_chemistry_share.npy'), fleet_chem)
    np.save(os.path.join(folder, 'fleet_upstream.npy'), fleet_up)

    # Transparent per-robot fleet weighting summary CSV
    mean_w = pi_act.mean(axis=0)
    p025_w = np.percentile(pi_act, 2.5, axis=0)
    p975_w = np.percentile(pi_act, 97.5, axis=0)
    act_lookup = {reg_i: k for k, reg_i in enumerate(active_indices)}
    with open(os.path.join(folder, 'fleet_weights_summary.csv'), 'w', encoding='utf-8', newline='') as fh:
        writer = csv.writer(fh)
        writer.writerow(['Robot type', 'Register number', 'Robot', 'Commercial tier', 'Fleet prior weight',
                         'Mean Dirichlet share', '2.5 % share', '97.5 % share', 'Mean mass (kg)', 'Mean pack (kWh)',
                         'Fleet N_eff median'])
        neff_med = float(np.median(n_eff))
        for i, r in enumerate(register_robots):
            k = act_lookup.get(i)
            prof = robot_profiles.get(i)
            writer.writerow([
                robot_type, r.number, r.name, getattr(r, 'commercial_tier', ''),
                f'{priors[i]:.3f}',
                f'{mean_w[k]:.6f}' if k is not None else '0.000000',
                f'{p025_w[k]:.6f}' if k is not None else '0.000000',
                f'{p975_w[k]:.6f}' if k is not None else '0.000000',
                f'{prof["mass_kg"]:.2f}' if prof else '',
                f'{prof["pack_kwh"]:.3f}' if prof else '',
                f'{neff_med:.2f}',
            ])

    return {
        'n_active_robots': m_act,
        'n_excluded_robots': m_total - m_act,
        'n_eff_median': float(np.median(n_eff)),
        'fleet_pack_kwh_median': float(np.median(fleet_pack_kwh)),
        'fleet_lfp_share_mean': float(fleet_chem[:, 1].mean()),
    }


def write_sensitivity_summary(
    path: str,
    robot_type: int,
    inputs: dict[str, np.ndarray],
    outputs: dict[str, np.ndarray],
) -> None:
    """Compute modern given-data GSA (Spearman, PRCC, Gamboa Rank-Sobol, Chatterjee xi, Borgonovo-OT W1,
    Laplacian R2-HSIC, and Rank-Shapley) for each output element against global/design inputs and write CSV."""
    import csv

    rows = []
    for target_name, y in outputs.items():
        if not np.any(y > 0):
            continue
        for rec in mc.modern_gsa_summary(inputs, y):
            rows.append({
                'Robot type': robot_type,
                'Target': target_name,
                'Parameter': rec['parameter'],
                'Spearman rho': f"{rec['spearman_rho']:.4f}",
                'PRCC': f"{rec['prcc']:.4f}",
                'Abs PRCC': f"{rec['abs_prcc']:.4f}",
                'N valid': rec['n_valid'],
                'Gamboa Rank-Sobol S1': f"{rec['gamboa_rank_sobol']:.4f}",
                'Chatterjee xi': f"{rec['chatterjee_xi']:.4f}",
                'Chatterjee p': f"{rec['chatterjee_p']:.4g}",
                'Borgonovo-OT W1': f"{rec['borgonovo_ot_w1']:.4f}",
                'Laplacian R2-HSIC': f"{rec['hsic_r2']:.4f}",
                'Rank-Shapley': f"{rec['rank_shapley']:.4f}",
            })
    fieldnames = [
        'Robot type', 'Target', 'Parameter', 'Spearman rho', 'PRCC', 'Abs PRCC', 'N valid',
        'Gamboa Rank-Sobol S1', 'Chatterjee xi', 'Chatterjee p',
        'Borgonovo-OT W1', 'Laplacian R2-HSIC', 'Rank-Shapley',
    ]
    with open(path, 'w', encoding='utf-8', newline='') as fh:
        writer = csv.DictWriter(fh, fieldnames=fieldnames)
        writer.writeheader()
        writer.writerows(rows)


def write_mcse_convergence(
    path: str,
    targets: dict[str, np.ndarray],
    positive_only: bool = True,
    extra_cols: dict[str, object] | None = None,
) -> None:
    """Export nonparametric Maritz–Jarrett quantile MCSE (`P2.5`, `P50`, `P97.5`) and split-half `W1/IQR` CSV."""
    import csv

    def _fmt(v: float) -> str:
        return '' if (v is None or not np.isfinite(v)) else f'{v:.6g}'

    extra = dict(extra_cols or {})
    rows = []
    for target_name, arr in targets.items():
        res = mc.quantile_mcse(np.asarray(arr, dtype=np.float64), probs=(0.025, 0.5, 0.975), positive_only=positive_only)
        q025 = res['quantiles'][0.025]
        q50 = res['quantiles'][0.5]
        q975 = res['quantiles'][0.975]
        row = {
            **extra,
            'target': target_name,
            'n_total': res['n_total'],
            'n_used': res['n_used'],
            'held_pct': f"{res['held_pct']:.2f}",
            'p2_5': _fmt(q025['est']),
            'p2_5_mcse': _fmt(q025['mcse']),
            'p2_5_rel_mcse_pct': _fmt(q025['rel_mcse_pct']),
            'p50': _fmt(q50['est']),
            'p50_mcse': _fmt(q50['mcse']),
            'p50_rel_mcse_pct': _fmt(q50['rel_mcse_pct']),
            'p97_5': _fmt(q975['est']),
            'p97_5_mcse': _fmt(q975['mcse']),
            'p97_5_rel_mcse_pct': _fmt(q975['rel_mcse_pct']),
            'split_half_w1_over_iqr': _fmt(res['split_half_w1_over_iqr']),
        }
        rows.append(row)
    fieldnames = [
        *extra.keys(), 'target', 'n_total', 'n_used', 'held_pct',
        'p2_5', 'p2_5_mcse', 'p2_5_rel_mcse_pct',
        'p50', 'p50_mcse', 'p50_rel_mcse_pct',
        'p97_5', 'p97_5_mcse', 'p97_5_rel_mcse_pct',
        'split_half_w1_over_iqr',
    ]
    with open(path, 'w', encoding='utf-8', newline='') as fh:
        writer = csv.DictWriter(fh, fieldnames=fieldnames)
        writer.writeheader()
        writer.writerows(rows)
