"""
05_combined_stock_and_flow.py
=============================
**Copyright notice:** Copyright © 2026 Empa, Matthias Roesslein
**Licence:** CC BY 4.0, Creative Commons Attribution 4.0 International; the full text is in `LICENSE`
at the root of the repository.

Combined global material stocks, inflows, outflows, and EoL collections of AI data centres (RAWCLICDataCenters
stage 08) and humanoid robots (stage 04), 2025 to 2040 under Option 1 dating (zero shift: `SHIFT = 0`), with
positive macro-growth coupling (`rho_macro ~ Tri(0.30, 0.60, 0.85)`) and three distinct accounting layers.

PHASE 4 OVERHAUL (Decisions R7, R8, R9 — All Option A)
------------------------------------------------------
1. Strict One-Row Auto-Sync (`R9`):
   When `data.data_center_stock_and_flow_source` exists with matching draw count and is newer than `source.txt`,
   stage 05 automatically invokes `tools/copy_data_center_draws.copy()` so `00 -> 01 -> 02 -> 03 -> 04 -> 05`
   runs in one row without stale DC snapshots.
2. Option 1 Exact Date Alignment (`SHIFT = 0`, `R8`):
   Removes the legacy `SHIFT = 1` workaround; both DC 08 and Robot 04 report Option 1 years `2025..2040` (stocks on
   1 January, flows for that 1 January). Verifies Plan A `h100e_stock` and `article_stock` date parity.
3. Positive DC–Robot Macro Coupling (`R7`):
   Couples DC and Robot draws via a marginal-preserving mixture Gaussian-copula bijection
   (`rho_i ~ Tri(0.30, 0.60, 0.85)`), pairing DC's terminal `h100e_stock` with Robot's AR(1) `macro_shock.npy`.
   Preserves 100 % of both models' marginal distributions, internal element correlations, and exact mass balances.
4. Three Combined Layers & Resource Limits (`R8`):
   - Layer 1 (Headline): **Total-with-Campus + Robots** (`elements_{in,stock,out,collected}.npy`, 38 harmonized elements)
   - Layer 2 (Building Boundary): **Inside-the-Fence + Robots** (`inside_elements_{in,stock,out,collected}.npy`)
   - Layer 3 (Upstream): **D3 Upstream Primary** (`upstream_{in,stock,out}.npy` + `upstream_elements.txt`, strictly
     separate from in-product physical mass)
   - Hoists robot aggregation & statistics once outside the scenario loop (eliminating 3× redundant work).
   - Writes combined `summary.csv` (all scopes & 4 flows) and combined `resource_limits.csv` (annual production,
     gross cumulative reserves, and net cumulative reserves after combined EoL collection).
5. Printed A4 Landscape Figures (`R9`):
   - `elements/<Element>.png`: 2 × 2 A4 landscape (`Added`, `In use`, `Removed`, `Collected` per year vs USGS 2025).
   - `distributions/elements_<year>_<page>.png`: paginated A4 landscape KDE figures (12 panels/page, >= 9.0 pt foot,
     0 `FigureTests v0.8.0` faults).
"""

from __future__ import annotations

import csv
import importlib.util
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)

import numpy as np  # noqa: E402
from scipy.special import ndtri  # noqa: E402
from scipy.stats import rankdata  # noqa: E402

import src.mc_engine as mc  # noqa: E402
from src.params_schema import ParameterError, Params, absolute, current  # noqa: E402


def _load_module(name: str, rel_path: str):
    path = os.path.join(HERE, rel_path)
    loaded = sys.modules.get(name)
    if loaded is not None and os.path.samefile(getattr(loaded, '__file__', path), path):
        return loaded
    spec = importlib.util.spec_from_file_location(name, path)
    module = importlib.util.module_from_spec(spec)
    sys.modules[name] = module
    spec.loader.exec_module(module)
    return module


flow = _load_module('stock_and_flow', '04_stock_and_flow.py')
copy_tool = _load_module('copy_data_center_draws', os.path.join('tools', 'copy_data_center_draws.py'))
composition, schemas, plt = flow.composition, flow.schemas, flow.plt

# ------------------------------------------------------------------------------------------------------
# Constants & harmonized Option 1 layout (SHIFT = 0)
# ------------------------------------------------------------------------------------------------------

ALL_SCENARIOS = ('A', 'B', 'C')
SCENARIOS = ALL_SCENARIOS
SCENARIO_NAMES = {
    'A': 'Scenario A: no new chip after Blackwell',
    'B': 'Scenario B: chips improve slowly, as lately',
    'C': 'Scenario C: chips improve as the ai-2040 article says',
}
FLOWS = flow.FLOWS                                # ('in', 'stock', 'out', 'collected')
UPSTREAM_FLOWS = flow.UPSTREAM_FLOWS              # ('in', 'stock', 'out')
YEARS = flow.N_YEARS                              # 16 Option 1 years: 2025..2040
SHIFT = 0                                         # Option 1 parity: zero shift (R8)
COPY_FIRST = flow.FIRST                           # 2025
COPY_YEARS = YEARS                                # 16
FLOOR = 1e-6                                      # 1 mg floor for summary statistics & distribution plots

DATA_CENTRES, ROBOTS, TOGETHER = 'AI data centres', 'Humanoid robots', 'together'
SOURCES = (DATA_CENTRES, ROBOTS, TOGETHER)
COLOURS = {DATA_CENTRES: '#EE6677', ROBOTS: '#4477AA', TOGETHER: '#222222'}

COPY_DRAWS = copy_tool.DRAWS_FILE
COPY_INSIDE_DRAWS = copy_tool.INSIDE_DRAWS_FILE
COPY_UPSTREAM_DRAWS = copy_tool.UPSTREAM_DRAWS_FILE
COPY_H100E = copy_tool.H100E_FILE
COPY_ELEMENTS = copy_tool.ELEMENTS_FILE
COPY_UPSTREAM_ELEMENTS = copy_tool.UPSTREAM_ELEMENTS_FILE
COPY_SCENARIOS = copy_tool.SCENARIOS_FILE
COPY_SOURCE = copy_tool.SOURCE_FILE

SUMMARY = 'summary.csv'
RESOURCE_LIMITS_FILE = 'resource_limits.csv'
COUPLING_FILE = 'dc_coupling_perm.npy'
ELEMENTS_DIR, DISTRIBUTIONS_DIR = 'elements', 'distributions'
STATISTICS = flow.STATISTICS + ('held',)

ALIGNED = ('both models follow the ai-2040 article on 1 January of each year (2025 to 2040), '
           'with flows counted for the 1 January they build')


# ------------------------------------------------------------------------------------------------------
# Step 1: Auto-sync, input validation & Option 1 parity guard
# ------------------------------------------------------------------------------------------------------


def maybe_sync_dc_copy(params: Params, robot_draws: int) -> bool:
    """Auto-refresh `data.data_center_draws_dir` from `data.data_center_stock_and_flow_source` when the source CSV
    exists, has the exact same draw count as stage 04, and is newer/missing in the local copy (one-row R9).

    Never triggers on sandbox or synthetic tests whose draw count differs from the production CSV.
    """
    source = params.data.data_center_stock_and_flow_source
    folder = absolute(params.data.data_center_draws_dir)
    if not source or not os.path.exists(source):
        return False
    if copy_tool.source_matches(source, folder):
        return False
    try:
        if copy_tool.draws_of(source) != robot_draws:
            return False
    except Exception:
        return False
    print(f'05: refreshing local DC copy from newer {os.path.basename(source)} ({robot_draws:,} draws) …', flush=True)
    copy_tool.copy(source, folder)
    return True


def read_inputs(params: Params, auto_sync: bool = True) -> dict:
    """Read and cross-check stage 04 outputs and local DC 08 copy under strict Option 1 parity (`SHIFT = 0`)."""
    flows_dir = absolute(params.output.stock_and_flow_dir)
    robots = {}
    for name, flow_name in zip(flow.ELEMENT_FILES, FLOWS):
        path = os.path.join(flows_dir, f'{name}.npy')
        if not os.path.exists(path):
            raise FileNotFoundError(f'{path} is not there: run 04_stock_and_flow.py first.')
        robots[flow_name] = np.load(path, mmap_mode='r')

    r_shape = robots[FLOWS[0]].shape
    robot_draws = r_shape[0]

    # Prefer 04's own elements.txt; fallback to 02's first category folder
    el_04_path = os.path.join(flows_dir, flow.ELEMENTS_FILE)
    if os.path.exists(el_04_path):
        with open(el_04_path, encoding='utf-8') as fh:
            robot_elements = [ln.strip() for ln in fh if ln.strip()]
    else:
        book = schemas.read_workbook(absolute(params.data.workbook), params)
        first = composition.folder_name(book.categories[0])
        with open(os.path.join(absolute(params.output.composition_dir), first, 'elements.txt'), encoding='utf-8') as fh:
            robot_elements = [ln.strip() for ln in fh if ln.strip()]

    if auto_sync:
        maybe_sync_dc_copy(params, robot_draws)

    folder = absolute(params.data.data_center_draws_dir)
    for name in (COPY_DRAWS, COPY_ELEMENTS, COPY_SOURCE):
        if not os.path.exists(os.path.join(folder, name)):
            raise FileNotFoundError(f'{os.path.join(folder, name)} is not there: run tools/copy_data_center_draws.py '
                                    'first.')

    centres_total = np.load(os.path.join(folder, COPY_DRAWS), mmap_mode='r')
    inside_path = os.path.join(folder, COPY_INSIDE_DRAWS)
    centres_inside = np.load(inside_path, mmap_mode='r') if os.path.exists(inside_path) else None
    with open(os.path.join(folder, COPY_ELEMENTS), encoding='utf-8') as fh:
        centre_elements = [ln.strip() for ln in fh if ln.strip()]
    with open(os.path.join(folder, COPY_SOURCE), encoding='utf-8') as fh:
        source_text = fh.read()

    scen_path = os.path.join(folder, COPY_SCENARIOS)
    if os.path.exists(scen_path):
        with open(scen_path, encoding='utf-8') as fh:
            scenarios = tuple(ln.strip() for ln in fh if ln.strip())
    else:
        scenarios = ALL_SCENARIOS[:centres_total.shape[0]]

    # Optional D3 upstream & macro coupling arrays
    dc_up_path = os.path.join(folder, COPY_UPSTREAM_DRAWS)
    dc_up_el_path = os.path.join(folder, COPY_UPSTREAM_ELEMENTS)
    centres_up = np.load(dc_up_path, mmap_mode='r') if os.path.exists(dc_up_path) and os.path.exists(dc_up_el_path) else None
    centre_up_elements = []
    if centres_up is not None:
        with open(dc_up_el_path, encoding='utf-8') as fh:
            centre_up_elements = [ln.strip() for ln in fh if ln.strip()]

    h100e_path = os.path.join(folder, COPY_H100E)
    h100e_stock = np.load(h100e_path, mmap_mode='r') if os.path.exists(h100e_path) else None

    robot_up = None
    robot_up_elements = []
    r_up_el_path = os.path.join(flows_dir, flow.UPSTREAM_ELEMENTS_FILE)
    if os.path.exists(r_up_el_path) and all(os.path.exists(os.path.join(flows_dir, f'{n}.npy')) for n in flow.UPSTREAM_FILES):
        with open(r_up_el_path, encoding='utf-8') as fh:
            robot_up_elements = [ln.strip() for ln in fh if ln.strip()]
        robot_up = {f: np.load(os.path.join(flows_dir, f'{n}.npy'), mmap_mode='r')
                    for n, f in zip(flow.UPSTREAM_FILES, UPSTREAM_FLOWS)}

    macro_path = os.path.join(flows_dir, flow.MACRO_SHOCK_FILE)
    robot_macro = np.load(macro_path) if os.path.exists(macro_path) else None
    art_stock_path = os.path.join(flows_dir, 'article_stock.npy')
    article_stock = np.load(art_stock_path, mmap_mode='r') if os.path.exists(art_stock_path) else None

    # Strict Option 1 & shape checks
    if centres_total.ndim != 5 or centres_total.shape[0] != len(scenarios) or centres_total.shape[3] != len(FLOWS):
        raise ValueError(f"08's copy is {centres_total.shape}, expected ({len(scenarios)}, draws, {COPY_YEARS}, "
                         f"{len(FLOWS)}, {len(centre_elements)}): re-run tools/copy_data_center_draws.py.")
    if centres_total.shape[4] != len(centre_elements):
        raise ValueError(f"08's copy holds {centres_total.shape[4]} elements, its list {len(centre_elements)}.")
    if centres_inside is not None and centres_inside.shape != centres_total.shape:
        raise ValueError(f"08's inside-the-fence array {centres_inside.shape} differs from {centres_total.shape}.")
    if any(robots[f].shape != r_shape for f in FLOWS) or r_shape[2] != len(flow.PARTS) or r_shape[3] != len(robot_elements):
        raise ValueError(f"04's element files are {r_shape}, expected (draws, {YEARS}, {len(flow.PARTS)}, "
                         f'{len(robot_elements)}).')
    if centres_total.shape[1] != robot_draws:
        raise ValueError(f"08's copy holds {centres_total.shape[1]:,} draws, 04 {robot_draws:,}: the two do not pair "
                         'draw by draw; run both with the same number of draws.')
    if centres_total.shape[2] != COPY_YEARS:
        raise ValueError(f"the years: 08's copy holds {centres_total.shape[2]}, not {COPY_YEARS} Option 1 years "
                         f"({COPY_FIRST} to {flow.LAST}); run tools/copy_data_center_draws.py again.")
    if r_shape[1] != YEARS:
        raise ValueError(f"the years: 04 holds {r_shape[1]}, not {YEARS} Option 1 years ({flow.FIRST} to {flow.LAST}).")
    if h100e_stock is not None and h100e_stock.shape != (len(scenarios), robot_draws, YEARS):
        raise ValueError(f"h100e_stock shape {h100e_stock.shape} does not match ({len(scenarios)}, {robot_draws}, {YEARS}).")

    # Option 1 Plan A date parity check when realistic Plan A H100e values are present
    if h100e_stock is not None and article_stock is not None:
        med_h100e_2040 = float(np.median(h100e_stock[0, :, -1]))
        med_robots_2040 = float(np.median(article_stock[:, -1]))
        if med_h100e_2040 > 1e10 and med_robots_2040 > 1e9:
            # Plan A 1 Jan 2040: ~1,000 B H100e (vs ~450 B on 1 Jan 2039); flag obvious 1-year shift!
            if not (6e11 <= med_h100e_2040 <= 2e12):
                raise ValueError(f'Option 1 date parity fault: DC 2040 H100e median is {med_h100e_2040 / 1e9:,.1f} B '
                                 f'(expected ~1,000 B on 1 Jan 2040 alongside {med_robots_2040 / 1e9:,.1f} B robots).')

    return {
        'scenarios': scenarios,
        'centres_total': centres_total,
        'centres_inside': centres_inside,
        'centre_elements': centre_elements,
        'centres_up': centres_up,
        'centre_up_elements': centre_up_elements,
        'h100e_stock': h100e_stock,
        'source': source_text,
        'robots': robots,
        'robot_elements': robot_elements,
        'robot_up': robot_up,
        'robot_up_elements': robot_up_elements,
        'robot_macro': robot_macro,
        'article_stock': article_stock,
    }


# ------------------------------------------------------------------------------------------------------
# Step 2: Marginal-preserving positive DC–Robot macro coupling (R7)
# ------------------------------------------------------------------------------------------------------


def couple_dc_indices(
    robot_macro: np.ndarray | None,
    dc_macro: np.ndarray | None,
    rho_triangle: tuple[float, float, float],
    rng: np.random.Generator,
    n: int,
) -> tuple[np.ndarray, float]:
    """Build an exact permutation `perm` of `0..n-1` pairing DC draw `perm[i]` with Robot draw `i` via a
    marginal-preserving mixture Gaussian copula (`rho_i ~ Tri(*rho_triangle)`).

    Returns `(perm, achieved_spearman_rho)`. When either macro vector is absent or constant, returns identity.
    """
    if robot_macro is None or dc_macro is None or n < 3:
        return np.arange(n, dtype=np.int64), 0.0
    r_vec = np.asarray(robot_macro, dtype=np.float64)
    d_vec = np.asarray(dc_macro, dtype=np.float64)
    if float(np.ptp(r_vec)) <= 0.0 or float(np.ptp(d_vec)) <= 0.0:
        return np.arange(n, dtype=np.int64), 0.0

    # Van der Waerden normal scores for Robot macro vector
    r_ranks = rankdata(r_vec, method='ordinal')
    u_r = ndtri(r_ranks / (n + 1.0))

    # Draw per-run correlation rho_i ~ Tri(0.30, 0.60, 0.85) -> exact N(0,1) mixture Gaussian copula
    rho_i = flow.triangle_ppf(rng.random(n), *rho_triangle)
    eps = rng.standard_normal(n)
    z_dc = rho_i * u_r + np.sqrt(np.maximum(1.0 - rho_i * rho_i, 0.0)) * eps

    # Exact bijection: robot draw i gets the DC draw whose dc_macro rank matches z_dc[i]'s rank
    dc_sorted_idx = np.argsort(d_vec, kind='mergesort')
    z_ranks = rankdata(z_dc, method='ordinal').astype(np.int64) - 1
    perm = dc_sorted_idx[z_ranks]

    # Achieved Spearman rank correlation
    rr = rankdata(r_vec)
    dr = rankdata(d_vec[perm])
    achieved = float(np.corrcoef(rr, dr)[0, 1])
    return perm, achieved


def columns_of(elements: list, own: list) -> tuple[list[int], list[int]]:
    here = [k for k, e in enumerate(elements) if e in own]
    return here, [own.index(elements[k]) for k in here]


def counted(values: np.ndarray) -> np.ndarray:
    """Zero out arithmetic residues below 1 mg (`FLOOR`) for statistics and distribution figures."""
    return np.where(values >= FLOOR, values, 0.0)


def stats_columns(values: np.ndarray) -> tuple:
    return flow.column_stats(counted(values))


# ------------------------------------------------------------------------------------------------------
# Step 3: Three-layer combination with hoisted 1× robot loop (R8)
# ------------------------------------------------------------------------------------------------------


def _empty_stats(scenarios: tuple, e_count: int, flow_names: tuple) -> dict:
    st = {(s, src, f): {key: np.full((YEARS, e_count), np.nan) for key in flow.STATISTICS}
          for s in scenarios for src in SOURCES for f in flow_names}
    for val in st.values():
        val['held'] = np.zeros((YEARS, e_count))
    return st


def combine(params: Params, inp: dict, folder: str, figures: str) -> dict:
    """Combine DC 08 and Robot 04 draw-by-draw across all three layers (Total-with-Campus headline, Inside-the-Fence,
    and D3 Upstream), write memmapped `.npy` outputs, compute hoisted statistics & resource limits, and render
    paginated A4 landscape KDE distribution pages."""
    scenarios = inp['scenarios']
    centres_total = inp['centres_total']
    centres_inside = inp['centres_inside']
    centre_elements = inp['centre_elements']
    robots = inp['robots']
    robot_elements = inp['robot_elements']
    centres_up = inp['centres_up']
    centre_up_elements = inp['centre_up_elements']
    robot_up = inp['robot_up']
    robot_up_elements = inp['robot_up_elements']
    h100e_stock = inp['h100e_stock']
    source_text = inp['source']

    elements = composition.element_order(set(centre_elements) | set(robot_elements))
    n, e_all = centres_total.shape[1], len(elements)
    at_c, from_c = columns_of(elements, centre_elements)
    at_r, from_r = columns_of(elements, robot_elements)

    # Positive DC-Robot macro coupling permutation per scenario (R7)
    robot_macro = inp['robot_macro']
    if robot_macro is None and inp['article_stock'] is not None:
        robot_macro = np.asarray(inp['article_stock'][:, -1], dtype=np.float64)
    perms = {}
    achieved_rhos = {}
    for s_idx, s in enumerate(scenarios):
        if h100e_stock is not None:
            dc_macro = np.asarray(h100e_stock[s_idx, :, -1], dtype=np.float64)
        elif 'Cu' in centre_elements:
            dc_macro = np.asarray(centres_total[s_idx, :, -1, FLOWS.index('stock'),
                                                centre_elements.index('Cu')], dtype=np.float64)
        else:
            dc_macro = None
        rng_c = mc.child_rng(params.composition.seed, 'stage05', 'macro_coupling', s)
        perm, rho_obs = couple_dc_indices(robot_macro, dc_macro, params.stock_and_flow.macro_dc_robot_rho, rng_c, n)
        perms[s] = perm
        achieved_rhos[s] = rho_obs

    np.save(os.path.join(folder, COUPLING_FILE), np.stack([perms[s] for s in scenarios], axis=0))

    stats_total = _empty_stats(scenarios, e_all, FLOWS)
    stats_inside = _empty_stats(scenarios, e_all, FLOWS) if centres_inside is not None else None

    files_total = {}
    files_inside = {}
    for s in scenarios:
        s_dir = os.path.join(folder, s)
        os.makedirs(s_dir, exist_ok=True)
        with open(os.path.join(s_dir, 'elements.txt'), 'w', encoding='utf-8') as fh:
            fh.write('\n'.join(elements) + '\n')
        for name, f in zip(flow.ELEMENT_FILES, FLOWS):
            files_total[(s, f)] = np.lib.format.open_memmap(
                os.path.join(s_dir, f'{name}.npy'), mode='w+', dtype=np.float32, shape=(n, YEARS, e_all))
            if centres_inside is not None:
                files_inside[(s, f)] = np.lib.format.open_memmap(
                    os.path.join(s_dir, f'inside_{name}.npy'), mode='w+', dtype=np.float32, shape=(n, YEARS, e_all))

    dist_pages_written = 0
    # Hoist robot aggregation & stats ONCE outside the scenario loop (R8: eliminates 3× redundant work)
    for k_f, f in enumerate(FLOWS):
        for y in range(YEARS):
            robot = np.zeros((n, e_all), dtype=np.float64)
            robot[:, at_r] = np.asarray(robots[f][:, y], dtype=np.float64).sum(axis=1)[:, from_r]
            robot_st = stats_columns(robot)
            robot_counted = counted(robot)

            for s_idx, s in enumerate(scenarios):
                perm = perms[s]
                for key, col in zip(STATISTICS, robot_st):
                    stats_total[(s, ROBOTS, f)][key][y] = col
                    if stats_inside is not None:
                        stats_inside[(s, ROBOTS, f)][key][y] = col

                # Layer 1 (Headline): Total-with-Campus + Robots
                centre_t = np.zeros((n, e_all), dtype=np.float64)
                centre_t[:, at_c] = np.asarray(centres_total[s_idx, :, y, k_f, :], dtype=np.float64)[perm][:, from_c]
                together_t = centre_t + robot
                files_total[(s, f)][:, y] = together_t
                for src, vals in ((DATA_CENTRES, centre_t), (TOGETHER, together_t)):
                    for key, col in zip(STATISTICS, stats_columns(vals)):
                        stats_total[(s, src, f)][key][y] = col

                # Layer 2: Inside-the-Fence + Robots
                if centres_inside is not None:
                    centre_i = np.zeros((n, e_all), dtype=np.float64)
                    centre_i[:, at_c] = np.asarray(centres_inside[s_idx, :, y, k_f, :], dtype=np.float64)[perm][:, from_c]
                    together_i = centre_i + robot
                    files_inside[(s, f)][:, y] = together_i
                    for src, vals in ((DATA_CENTRES, centre_i), (TOGETHER, together_i)):
                        for key, col in zip(STATISTICS, stats_columns(vals)):
                            stats_inside[(s, src, f)][key][y] = col

                year = flow.FIRST + y
                if f == 'stock' and year in flow.DISTRIBUTION_YEARS:
                    written = distribution_pages(
                        s, year, counted(centre_t), robot_counted, elements, n,
                        os.path.join(figures, s, DISTRIBUTIONS_DIR), params.output.dpi, source_text,
                    )
                    dist_pages_written += len(written)

    # Layer 3: Separate D3 Upstream Primary Demand (DC + Robot Si_11N, Ga, In, Pt, Ru, Ge)
    up_elements = composition.element_order(set(centre_up_elements) | set(robot_up_elements))
    stats_up = None
    files_up = {}
    if up_elements:
        e_up = len(up_elements)
        at_cu, from_cu = columns_of(up_elements, centre_up_elements)
        at_ru, from_ru = columns_of(up_elements, robot_up_elements)
        stats_up = _empty_stats(scenarios, e_up, UPSTREAM_FLOWS)
        for s in scenarios:
            s_dir = os.path.join(folder, s)
            with open(os.path.join(s_dir, flow.UPSTREAM_ELEMENTS_FILE), 'w', encoding='utf-8') as fh:
                fh.write('\n'.join(up_elements) + '\n')
            for name, f in zip(flow.UPSTREAM_FILES, UPSTREAM_FLOWS):
                files_up[(s, f)] = np.lib.format.open_memmap(
                    os.path.join(s_dir, f'{name}.npy'), mode='w+', dtype=np.float32, shape=(n, YEARS, e_up))

        for k_f, f in enumerate(UPSTREAM_FLOWS):
            for y in range(YEARS):
                r_up = np.zeros((n, e_up), dtype=np.float64)
                if robot_up is not None and at_ru:
                    r_up[:, at_ru] = np.asarray(robot_up[f][:, y], dtype=np.float64)[:, from_ru]
                r_up_st = stats_columns(r_up)
                for s_idx, s in enumerate(scenarios):
                    perm = perms[s]
                    for key, col in zip(STATISTICS, r_up_st):
                        stats_up[(s, ROBOTS, f)][key][y] = col
                    c_up = np.zeros((n, e_up), dtype=np.float64)
                    if centres_up is not None and at_cu and k_f < centres_up.shape[3]:
                        c_up[:, at_cu] = np.asarray(centres_up[s_idx, :, y, k_f, :], dtype=np.float64)[perm][:, from_cu]
                    t_up = c_up + r_up
                    files_up[(s, f)][:, y] = t_up
                    for src, vals in ((DATA_CENTRES, c_up), (TOGETHER, t_up)):
                        for key, col in zip(STATISTICS, stats_columns(vals)):
                            stats_up[(s, src, f)][key][y] = col

    for arr in (*files_total.values(), *files_inside.values(), *files_up.values()):
        arr.flush()

    return {
        'elements': elements,
        'up_elements': up_elements,
        'stats_total': stats_total,
        'stats_inside': stats_inside,
        'stats_up': stats_up,
        'files_total': files_total,
        'files_inside': files_inside,
        'files_up': files_up,
        'achieved_rhos': achieved_rhos,
        'dist_pages': dist_pages_written,
    }


# ------------------------------------------------------------------------------------------------------
# Step 4: Combined resource limits, summary CSV & printed A4 figures (R8 + R9)
# ------------------------------------------------------------------------------------------------------


def compute_combined_resource_limits(scenarios: tuple, res: dict, world: dict) -> list[dict]:
    """Compute combined annual production, gross cumulative reserves, and net cumulative reserves (after combined
    EoL collection) across all scenarios and all three scopes."""
    years = np.arange(flow.FIRST, flow.LAST + 1)
    rows = []
    layers = [('total_with_campus', res['files_total'], res['elements'])]
    if res['files_inside']:
        layers.append(('inside_fence', res['files_inside'], res['elements']))

    for scope_name, flist, els in layers:
        for s in scenarios:
            in_arr = flist[(s, 'in')]
            coll_arr = flist[(s, 'collected')]
            for e_idx, sym in enumerate(els):
                ref = world.get(sym)
                if not ref:
                    continue
                inflow = np.asarray(in_arr[:, :, e_idx], dtype=np.float64)
                coll = np.asarray(coll_arr[:, :, e_idx], dtype=np.float64)
                cum_gross = np.cumsum(inflow, axis=1)
                cum_net = np.cumsum(np.maximum(inflow - coll, 0.0), axis=1)
                if 'production' in ref:
                    pk = ref['production'][1]
                    rows.append({'scenario': s, 'scope': scope_name, 'element': sym,
                                 'element_name': composition.ELEMENT_NAMES.get(sym, sym),
                                 'limit': 'production', 'world_kg': pk, 'dating': flow.DATING,
                                 **flow.limit_crossing_stats(inflow, years, pk)})
                if 'reserves' in ref:
                    rk = ref['reserves'][1]
                    rows.append({'scenario': s, 'scope': scope_name, 'element': sym,
                                 'element_name': composition.ELEMENT_NAMES.get(sym, sym),
                                 'limit': 'reserves_gross', 'world_kg': rk, 'dating': flow.DATING,
                                 **flow.limit_crossing_stats(cum_gross, years, rk)})
                    rows.append({'scenario': s, 'scope': scope_name, 'element': sym,
                                 'element_name': composition.ELEMENT_NAMES.get(sym, sym),
                                 'limit': 'reserves_net', 'world_kg': rk, 'dating': flow.DATING,
                                 **flow.limit_crossing_stats(cum_net, years, rk)})

    if res['files_up']:
        for s in scenarios:
            up_in = res['files_up'][(s, 'in')]
            for u_idx, sym in enumerate(res['up_elements']):
                ref = world.get(sym)
                if not ref:
                    continue
                u_arr = np.asarray(up_in[:, :, u_idx], dtype=np.float64)
                u_cum = np.cumsum(u_arr, axis=1)
                if 'production' in ref:
                    pk = ref['production'][1]
                    rows.append({'scenario': s, 'scope': 'upstream_primary', 'element': sym,
                                 'element_name': composition.ELEMENT_NAMES.get(sym, sym),
                                 'limit': 'production', 'world_kg': pk, 'dating': flow.DATING,
                                 **flow.limit_crossing_stats(u_arr, years, pk)})
                if 'reserves' in ref:
                    rk = ref['reserves'][1]
                    rows.append({'scenario': s, 'scope': 'upstream_primary', 'element': sym,
                                 'element_name': composition.ELEMENT_NAMES.get(sym, sym),
                                 'limit': 'reserves_gross', 'world_kg': rk, 'dating': flow.DATING,
                                 **flow.limit_crossing_stats(u_cum, years, rk)})
    return rows


def write_combined_resource_limits(path: str, rows: list[dict]) -> None:
    fieldnames = ['scenario', 'scope', 'element', 'element_name', 'limit', 'world_kg',
                  'share_of_draws_by_last_year', 'median_year', 'p2_5_year', 'p97_5_year',
                  'median_after_last_year', 'ratio_2040_median_to_limit', 'ratio_2040_p975_to_limit',
                  'last_year', 'dating']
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


def in_sentence(name: str) -> str:
    return name[:1].lower() + name[1:]


def copied_words(source: str) -> str:
    lines = dict(line.split(': ', 1) for line in source.splitlines() if ': ' in line)
    day = lambda key: lines.get(key, '?').split(' ')[0]  # noqa: E731
    return f"data-centre run of {day('modified')}, copied {day('copied')}"


def copied_file(source: str) -> str:
    lines = dict(line.split(': ', 1) for line in source.splitlines() if ': ' in line)
    return (f"{os.path.basename(lines.get('source', '?'))} of {lines.get('modified', '?')}, copied "
            f"{lines.get('copied', '?')}")


def distribution_pages(scenario: str, year: int, centre: np.ndarray, robot: np.ndarray, elements: list, draws: int,
                       folder: str, dpi: int, source: str = '') -> list[str]:
    """Paginated printed A4 landscape (12 panels/page, KDE + stacked bars, >= 9.0 pt foot) combined distribution
    pages for 1 January `year`."""
    note = (f'Distribution of combined mass on 1 January {year} across {draws:,} coupled model runs (histogram split '
            'between AI data centres with campus power and humanoid robots, plus smooth density curve); elements held '
            'in under 2.5\u00a0% of runs are omitted. A number in brackets gives the share of runs holding the '
            f'element. Data centres in {in_sentence(SCENARIO_NAMES[scenario])} ({copied_words(source)}); {ALIGNED}.')
    total = centre + robot
    n_held = sum(1 for e in range(len(elements)) if composition.held(total[:, e]))
    template = (os.path.join(folder, f'elements_{year}.png') if n_held <= flow.PANELS_PER_PAGE
                else os.path.join(folder, f'elements_{year}_{{page}}.png'))
    return flow.split_elements_pages(
        f'{year}: elements in AI data centres and humanoid robots (1 January), '
        f'{in_sentence(SCENARIO_NAMES[scenario])}',
        {DATA_CENTRES: centre, ROBOTS: robot},
        {name: COLOURS[name] for name in (DATA_CENTRES, ROBOTS)},
        elements, note, template, dpi,
    )


def per_element(stats: dict, k: int) -> dict:
    return {key: stats[key][:, k] for key in STATISTICS}


def holders(stats: dict, scenario: str, k: int) -> list:
    held = [source for source in (DATA_CENTRES, ROBOTS)
            if any(stats[(scenario, source, f)]['held'][:, k].max() > 0 for f in FLOWS)]
    return held + [TOGETHER] if len(held) == 2 else held


def source_label(scenario: str, source: str) -> str:
    return {
        DATA_CENTRES: f"AI data centres ({in_sentence(SCENARIO_NAMES[scenario])})",
        ROBOTS: 'Humanoid robots',
        TOGETHER: 'Both together (macro-coupled runs)',
    }[source]


def element_page(scenario: str, symbol: str, k: int, stats: dict, world: dict, notes: list, draws: int, source: str,
                 path: str, dpi: int) -> str:
    """2 × 2 A4 landscape combined element figure: Added, In use, Removed, and Collected per year (headline
    Total-with-Campus + Robots)."""
    years = np.arange(flow.FIRST, flow.LAST + 1)
    drawn = holders(stats, scenario, k)
    figure, grid = plt.subplots(2, 2, figsize=flow.A4_LANDSCAPE)
    specs = (
        (grid[0, 0], 'in', 'Added per year', 'per year'),
        (grid[0, 1], 'stock', 'In use (1 January)', ''),
        (grid[1, 0], 'out', 'Removed per year', 'per year'),
        (grid[1, 1], 'collected', 'Collected per year', 'per year'),
    )
    for axes, f, title, word in specs:
        series = [(years, per_element(stats[(scenario, s, f)], k), COLOURS[s], '-') for s in drawn]
        if flow.log_panel(axes, series, word, flow.mass_label):
            axes.set_title(title)
            if f == 'stock':
                flow.world_reference(axes, world.get('reserves'), 'World reserves', per_year=False)
            if f == 'in':
                flow.world_reference(axes, world.get('production'), 'World production 2025', per_year=True)
    name = composition.ELEMENT_NAMES.get(symbol, symbol)
    figure.suptitle(f"{name} in the world's AI data centres and humanoid robots, "
                    f'{in_sentence(SCENARIO_NAMES[scenario])}')
    handles = [flow.line_handle(source_label(scenario, s), COLOURS[s]) for s in drawn] + flow.world_handles(figure)
    none = [w for s, w in ((DATA_CENTRES, 'AI data centres'), (ROBOTS, 'humanoid robots')) if s not in drawn]
    amounts = (flow.AMOUNTS[:-1] + f'; {ALIGNED}; {copied_words(source)}'
               + (f'; {none[0]} hold none' if none else '') + '.')
    note = amounts + ' ' + flow.world_note(world, notes)
    return flow.save_figure(figure, path, note, dpi, handles + flow.uncertainty_handles(draws, figure), ncol=3)


def write_summary(path: str, res: dict) -> None:
    """Write combined `summary.csv` across all scopes (`total_with_campus`, `inside_fence`, `upstream_primary`)."""
    with open(path, 'w', newline='', encoding='utf-8') as handle:
        writer = csv.writer(handle)
        writer.writerow(('scope', 'scenario', 'element', 'source', 'flow', 'year',
                         'median', '25 %', '75 %', '2.5 %', '97.5 %', 'held in % of the runs', 'dating'))
        blocks = [('total_with_campus', res['stats_total'], res['elements'])]
        if res['stats_inside'] is not None:
            blocks.append(('inside_fence', res['stats_inside'], res['elements']))
        if res['stats_up'] is not None:
            blocks.append(('upstream_primary', res['stats_up'], res['up_elements']))
        for scope_name, st_map, els in blocks:
            for (s, src, f), value in st_map.items():
                for k, symbol in enumerate(els):
                    for y in range(YEARS):
                        cells = [f'{value[key][y, k]:.6g}' if np.isfinite(value[key][y, k]) else '–'
                                 for key in flow.STATISTICS]
                        writer.writerow((scope_name, s, composition.ELEMENT_NAMES.get(symbol, symbol), src, f,
                                         flow.FIRST + y, *cells, f"{100 * value['held'][y, k]:.1f}", flow.DATING))


def run(params: Params, auto_sync: bool = True) -> int:
    """Run Option 1 macro-coupled 3-layer combination, write draws, `summary.csv`, `resource_limits.csv`, and A4 pages."""
    try:
        inp = read_inputs(params, auto_sync=auto_sync)
    except (FileNotFoundError, ValueError, schemas.WorkbookError) as error:
        print(f'05 stopped: {error}')
        return 1

    scenarios = inp['scenarios']
    n = inp['centres_total'].shape[1]
    print(f"05: Option 1 ({flow.FIRST}–{flow.LAST}, zero shift), DC ({copied_file(inp['source'])}) + Robots (04), "
          f'{n:,} macro-coupled runs, scenarios {", ".join(scenarios)} …', flush=True)
    folder, figures = absolute(params.output.combined_dir), absolute(params.output.combined_figures_dir)
    os.makedirs(folder, exist_ok=True)
    with plt.rc_context(flow.PRINT_STYLE):
        res = combine(params, inp, folder, figures)

    for s, rho in res['achieved_rhos'].items():
        print(f'05: scenario {s} achieved DC–Robot macro Spearman rho = {rho:+.3f}', flush=True)

    write_summary(os.path.join(folder, SUMMARY), res)
    world, notes = flow.references(params)
    limit_rows = compute_combined_resource_limits(scenarios, res, world)
    write_combined_resource_limits(os.path.join(folder, RESOURCE_LIMITS_FILE), limit_rows)
    # Nonparametric quantile MCSE & split-half Wasserstein convergence for headline 2040 combined stocks
    mcse_targets = {}
    headline_els = ('Cu', 'Al', 'Li', 'Nd', 'Dy', 'Co', 'Ni', 'C_graphite', 'Ti', 'Mg')
    for s in scenarios:
        for sym in headline_els:
            if sym in res['elements']:
                e_idx = res['elements'].index(sym)
                mcse_targets[f'{s}_{sym}_2040_stock'] = np.asarray(
                    res['files_total'][(s, 'stock')][:, -1, e_idx], dtype=np.float64)
                mcse_targets[f'{s}_{sym}_cum_in'] = np.asarray(
                    res['files_total'][(s, 'in')][:, :, e_idx], dtype=np.float64).sum(axis=1)
        if res['files_up']:
            for sym in ('Si_11N', 'Ga', 'Ge', 'In'):
                if sym in res['up_elements']:
                    u_idx = res['up_elements'].index(sym)
                    mcse_targets[f'{s}_{sym}_upstream_cum_in'] = np.asarray(
                        res['files_up'][(s, 'in')][:, :, u_idx], dtype=np.float64).sum(axis=1)
    if mcse_targets:
        composition.mm.write_mcse_convergence(os.path.join(folder, 'mcse_convergence.csv'),
                                              mcse_targets, positive_only=True)

    pages = 0
    elements = res['elements']
    stats = res['stats_total']
    with plt.rc_context(flow.PRINT_STYLE):
        for s in scenarios:
            for k, symbol in enumerate(elements):
                if not any(stats[(s, TOGETHER, f)]['held'][:, k].max() > 0 for f in FLOWS):
                    print(f'05: {composition.ELEMENT_NAMES.get(symbol, symbol)}: no numbers, 0 kg in every run; no page.')
                    continue
                element_page(s, symbol, k, stats, world.get(symbol, {}), notes.get(symbol, []), n, inp['source'],
                             os.path.join(figures, s, ELEMENTS_DIR, flow.element_file(symbol)), params.output.dpi)
                pages += 1

    print(f'05 done: {n:,} runs, {len(elements)} elements (+ {len(res["up_elements"])} D3 upstream), '
          f'scenarios {", ".join(scenarios)}; {pages} element pages and {res["dist_pages"]} A4 distribution pages '
          f'in {figures}; 3-layer draws, {SUMMARY}, and {RESOURCE_LIMITS_FILE} in {folder}.', flush=True)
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
