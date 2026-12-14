"""
tools/copy_data_center_draws.py
===============================
**Copyright notice:** Copyright © 2026 Empa, Matthias Roesslein
**Licence:** CC BY 4.0, Creative Commons Attribution 4.0 International; the full text is in `LICENSE`
at the root of the repository.

Copies the public numerical element draws, D2 total-with-campus draws, D3 upstream primary draws, and `h100e_stock`
from RAWCLICDataCenters' overhauled stage 08 (`stock_flow_draws.csv`) into this repository's local raw-data folder
(`data/raw/data_center_stock_and_flow/`), keeping `RAWCLICHumanoidRobots` 100 % self-contained and strictly zero-NDA.

PHASE 4 OVERHAUL (Decision R8 — Option A)
-----------------------------------------
- Option 1 years `2025 to 2040` (16 years: stocks on 1 January, flows for the 1 January they build), matching stage 04
  identically with zero shift (`SHIFT = 0`).
- Strict regex column parser separating:
    1. Headline Total-with-Campus (`element_draws.npy`: `scenario × draw × year × 4 flows × E_dc`, combining D2
       `<El>_kg_total_with_campus_*` where present with `<El>_kg_*` for non-campus elements),
    2. Strict Inside-the-Fence (`element_draws_inside.npy`: `<El>_kg_{in,stock,out,collected}` only),
    3. Separate D3 Upstream Primary (`upstream_draws.npy`: `<El>_upstream_kg_{in,stock,out}` + `upstream_elements.txt`),
    4. Plan A compute parity & macro coupling vector (`h100e_stock.npy`: `scenario × draw × year`).
- Expanded `65,536 B` reverse tail seek (`TAIL_SEEK_BYTES`) so 270-column overhauled DC 08 rows never truncate.
- Scenario-subset support (any non-empty subset of `('A', 'B', 'C')` written to `scenarios.txt`).
- Strict `NaN` rejection on copied Option 1 years (`2025..2040`) while ignoring empty `2022` flow rows.
- Zero NDA: reads ONLY strict numerical element/upstream/`h100e_stock` columns and scenario letters (`A`, `B`, `C`).
"""

from __future__ import annotations

import datetime
import os
import re
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
sys.path.insert(0, ROOT)

import numpy as np  # noqa: E402
import pandas as pd  # noqa: E402

from src.params_schema import ParameterError, absolute, current  # noqa: E402

FIRST, LAST = 2025, 2040                  # Option 1 years matching 04_stock_and_flow.py (16 years, SHIFT = 0)
ALL_SCENARIOS = ('A', 'B', 'C')
SCENARIOS = ALL_SCENARIOS
FLOWS = ('in', 'stock', 'out', 'collected')
UPSTREAM_FLOWS = ('in', 'stock', 'out')

DRAWS_FILE = 'element_draws.npy'
INSIDE_DRAWS_FILE = 'element_draws_inside.npy'
UPSTREAM_DRAWS_FILE = 'upstream_draws.npy'
H100E_FILE = 'h100e_stock.npy'
ELEMENTS_FILE = 'elements.txt'
UPSTREAM_ELEMENTS_FILE = 'upstream_elements.txt'
SCENARIOS_FILE = 'scenarios.txt'
SOURCE_FILE = 'source.txt'

CHUNK_ROWS = 250_000                      # ~0.4 GB chunk RAM even at 270 columns
TAIL_SEEK_BYTES = 65_536                  # 64 KB reverse seek (handles wide 270+ column CSV rows cleanly)

# Strict canonical element-symbol patterns preventing D2/D3 cross-contamination (fixes `Ga_upstream_kg_in` etc.)
_ELEM = r'[A-Z][a-z]?(?:_(?:11N|met|graphite))?'
INSIDE_RE = re.compile(rf'^({_ELEM})_kg_(in|stock|out|collected)$')
TOTAL_CAMPUS_RE = re.compile(rf'^({_ELEM})_kg_total_with_campus_(in|stock|out|collected)$')
UPSTREAM_RE = re.compile(rf'^({_ELEM})_upstream_kg_(in|stock|out)$')


def parse_header(header: list[str]) -> tuple[list[str], list[str], list[str]]:
    """Parse DC 08 CSV header strictly into `(inside_elements, campus_elements, upstream_elements)` in header order."""
    inside, campus, upstream = [], [], []
    for col in header:
        m_up = UPSTREAM_RE.match(col)
        if m_up:
            if m_up.group(2) == 'in' and m_up.group(1) not in upstream:
                upstream.append(m_up.group(1))
            continue
        m_tc = TOTAL_CAMPUS_RE.match(col)
        if m_tc:
            if m_tc.group(2) == 'in' and m_tc.group(1) not in campus:
                campus.append(m_tc.group(1))
            continue
        m_in = INSIDE_RE.match(col)
        if m_in:
            if m_in.group(2) == 'in' and m_in.group(1) not in inside:
                inside.append(m_in.group(1))
    return inside, campus, upstream


def elements_of(header: list[str]) -> list[str]:
    """Inside-the-fence elements in DC 08's header order (strict regex, never matching D2 campus or D3 upstream)."""
    return parse_header(header)[0]


def draws_of(source: str) -> int:
    """Return number of draws in `source` via a 64 KB reverse seek to the last non-empty data row (`draw + 1`)."""
    with open(source, 'rb') as handle:
        handle.seek(0, os.SEEK_END)
        size = handle.tell()
        pos = max(size - TAIL_SEEK_BYTES, 0)
        handle.seek(pos)
        tail = handle.read().decode('utf-8', errors='replace').splitlines()
    non_empty = [ln for ln in tail if ln.strip()]
    if not non_empty:
        raise ValueError(f'{source}: empty CSV file.')
    last = non_empty[-1]
    parts = last.split(',')
    if len(parts) < 3:
        raise ValueError(f'{source}: malformed tail line {last!r}.')
    return int(parts[1]) + 1


def scenarios_of(source: str) -> tuple[str, ...]:
    """Detect ordered subset of `('A', 'B', 'C')` actually present in `source` (supports scenario subsets)."""
    seen = set()
    with pd.read_csv(source, usecols=['scenario'], chunksize=CHUNK_ROWS, dtype={'scenario': str}) as reader:
        for chunk in reader:
            seen.update(chunk['scenario'].dropna().unique())
    unknown = seen - set(ALL_SCENARIOS)
    if unknown:
        raise ValueError(f'{source}: scenario {", ".join(sorted(unknown))} is none of {", ".join(ALL_SCENARIOS)}.')
    present = tuple(s for s in ALL_SCENARIOS if s in seen)
    if not present:
        raise ValueError(f'{source}: no recognised scenarios ({", ".join(ALL_SCENARIOS)}) found.')
    return present


def source_matches(source: str, folder: str) -> bool:
    """Return True if `folder/source.txt` already matches `source`'s current byte size, mtime, and Option 1 layout."""
    meta_path = os.path.join(folder, SOURCE_FILE)
    if not (os.path.exists(source) and os.path.exists(meta_path) and os.path.exists(os.path.join(folder, DRAWS_FILE))):
        return False
    status = os.stat(source)
    mtime_str = f'{datetime.datetime.fromtimestamp(status.st_mtime):%Y-%m-%d %H:%M:%S}'
    with open(meta_path, encoding='utf-8') as fh:
        lines = dict(ln.split(': ', 1) for ln in fh.read().splitlines() if ': ' in ln)
    return (lines.get('size (bytes)') == str(status.st_size)
            and lines.get('modified') == mtime_str
            and lines.get('years', '').startswith(f'{FIRST} to {LAST}'))


def copy(source: str, folder: str) -> str:
    """Copy DC 08 Option 1 (`2025..2040`) draws into `folder`; returns path to headline `element_draws.npy`.

    Writes `element_draws.npy` (headline total-with-campus), `element_draws_inside.npy` (strict inside-the-fence),
    optional `upstream_draws.npy` & `upstream_elements.txt` (D3), optional `h100e_stock.npy`, `elements.txt`,
    `scenarios.txt`, and `source.txt`. Raises `ValueError` on missing/duplicate rows or `NaN` values in `2025..2040`.
    """
    header = pd.read_csv(source, nrows=0).columns.tolist()
    elements, campus_elements, upstream_elements = parse_header(header)
    if not elements:
        raise ValueError(f'{source}: no element columns `<El>_kg_in` found.')

    inside_cols = [f'{e}_kg_{f}' for f in FLOWS for e in elements]
    total_cols = [f'{e}_kg_total_with_campus_{f}' if e in campus_elements else f'{e}_kg_{f}'
                  for f in FLOWS for e in elements]
    # Support both Option A P0-5 DC 08 (`UPSTREAM_FLOWS = ('in',)`) and legacy 3-flow (`in, stock, out`) CSVs:
    # require only the upstream flows actually emitted in the CSV header, zero-filling any omitted flow slices.
    present_up_flows = tuple(
        f for f in UPSTREAM_FLOWS
        if any(f'{e}_upstream_kg_{f}' in header for e in upstream_elements)
    ) if upstream_elements else ()
    upstream_cols = [f'{e}_upstream_kg_{f}' for f in present_up_flows for e in upstream_elements]
    has_h100e = 'h100e_stock' in header

    needed = list(dict.fromkeys(['scenario', 'draw', 'year']
                                + (['h100e_stock'] if has_h100e else [])
                                + inside_cols + total_cols + upstream_cols))
    missing = [c for c in needed if c not in header]
    if missing:
        raise ValueError(f'{source}: missing column(s) {", ".join(missing)}.')

    scenarios = scenarios_of(source)
    s_map = {name: idx for idx, name in enumerate(scenarios)}
    n = draws_of(source)
    n_years = LAST - FIRST + 1
    os.makedirs(folder, exist_ok=True)

    # Remove stale source.txt until the full copy validates cleanly
    source_meta = os.path.join(folder, SOURCE_FILE)
    if os.path.exists(source_meta):
        os.remove(source_meta)

    path_total = os.path.join(folder, DRAWS_FILE)
    path_inside = os.path.join(folder, INSIDE_DRAWS_FILE)
    out_total = np.lib.format.open_memmap(
        path_total, mode='w+', dtype=np.float32,
        shape=(len(scenarios), n, n_years, len(FLOWS), len(elements)))
    out_inside = np.lib.format.open_memmap(
        path_inside, mode='w+', dtype=np.float32,
        shape=(len(scenarios), n, n_years, len(FLOWS), len(elements)))
    out_up = None
    if upstream_elements:
        out_up = np.lib.format.open_memmap(
            os.path.join(folder, UPSTREAM_DRAWS_FILE), mode='w+', dtype=np.float32,
            shape=(len(scenarios), n, n_years, len(UPSTREAM_FLOWS), len(upstream_elements)))
    out_h100e = None
    if has_h100e:
        out_h100e = np.lib.format.open_memmap(
            os.path.join(folder, H100E_FILE), mode='w+', dtype=np.float32,
            shape=(len(scenarios), n, n_years))

    seen = np.zeros((len(scenarios), n, n_years), dtype=np.uint8)
    with pd.read_csv(source, usecols=needed, chunksize=CHUNK_ROWS) as reader:
        for chunk in reader:
            chunk = chunk[(chunk['year'] >= FIRST) & (chunk['year'] <= LAST)]
            if chunk.empty:
                continue
            unknown = set(chunk['scenario'].astype(str)) - set(scenarios)
            if unknown:
                raise ValueError(f'{source}: unexpected scenario(s) {", ".join(sorted(unknown))}.')
            s_idx = chunk['scenario'].astype(str).map(s_map).to_numpy(dtype=np.int64)
            d_idx = chunk['draw'].to_numpy(dtype=np.int64)
            y_idx = chunk['year'].to_numpy(dtype=np.int64) - FIRST
            if (d_idx < 0).any() or (d_idx >= n).any():
                raise ValueError(f'{source}: draw index outside 0 to {n - 1}.')

            val_inside = chunk[inside_cols].to_numpy(dtype=np.float32).reshape(len(chunk), len(FLOWS), len(elements))
            val_total = chunk[total_cols].to_numpy(dtype=np.float32).reshape(len(chunk), len(FLOWS), len(elements))
            if np.isnan(val_inside).any() or np.isnan(val_total).any():
                raise ValueError(f'{source}: NaN found in element flows for Option 1 years {FIRST} to {LAST}.')
            out_inside[s_idx, d_idx, y_idx] = val_inside
            out_total[s_idx, d_idx, y_idx] = val_total

            if out_up is not None and present_up_flows:
                val_up_present = chunk[upstream_cols].to_numpy(dtype=np.float32).reshape(
                    len(chunk), len(present_up_flows), len(upstream_elements))
                if np.isnan(val_up_present).any():
                    raise ValueError(f'{source}: NaN found in D3 upstream flows for Option 1 years {FIRST} to {LAST}.')
                if present_up_flows == UPSTREAM_FLOWS:
                    val_up = val_up_present
                else:
                    val_up = np.zeros((len(chunk), len(UPSTREAM_FLOWS), len(upstream_elements)), dtype=np.float32)
                    for src_i, f_name in enumerate(present_up_flows):
                        val_up[:, UPSTREAM_FLOWS.index(f_name), :] = val_up_present[:, src_i, :]
                out_up[s_idx, d_idx, y_idx] = val_up

            if out_h100e is not None:
                val_h = chunk['h100e_stock'].to_numpy(dtype=np.float32)
                if np.isnan(val_h).any():
                    raise ValueError(f'{source}: NaN found in h100e_stock for Option 1 years {FIRST} to {LAST}.')
                out_h100e[s_idx, d_idx, y_idx] = val_h

            np.add.at(seen, (s_idx, d_idx, y_idx), 1)

    out_total.flush()
    out_inside.flush()
    if out_up is not None:
        out_up.flush()
    if out_h100e is not None:
        out_h100e.flush()

    if (seen != 1).any():
        count_miss = int((seen == 0).sum())
        count_dup = int((seen > 1).sum())
        raise ValueError(f'{source}: {count_miss} scenario-draw-years of {FIRST} to {LAST} missing, '
                         f'{count_dup} written more than once; the copy is incomplete.')

    with open(os.path.join(folder, ELEMENTS_FILE), 'w', encoding='utf-8') as fh:
        fh.write('\n'.join(elements) + '\n')
    with open(os.path.join(folder, SCENARIOS_FILE), 'w', encoding='utf-8') as fh:
        fh.write('\n'.join(scenarios) + '\n')
    if upstream_elements:
        with open(os.path.join(folder, UPSTREAM_ELEMENTS_FILE), 'w', encoding='utf-8') as fh:
            fh.write('\n'.join(upstream_elements) + '\n')
    else:
        for stale in (UPSTREAM_DRAWS_FILE, UPSTREAM_ELEMENTS_FILE):
            stale_path = os.path.join(folder, stale)
            if os.path.exists(stale_path):
                os.remove(stale_path)
    if not has_h100e:
        stale_h100 = os.path.join(folder, H100E_FILE)
        if os.path.exists(stale_h100):
            os.remove(stale_h100)

    status = os.stat(source)
    with open(source_meta, 'w', encoding='utf-8') as fh:
        fh.write(f'source: {source}\n')
        fh.write(f'size (bytes): {status.st_size}\n')
        fh.write(f'modified: {datetime.datetime.fromtimestamp(status.st_mtime):%Y-%m-%d %H:%M:%S}\n')
        fh.write(f'copied: {datetime.datetime.now():%Y-%m-%d %H:%M:%S}\n')
        fh.write('dating: stocks on 1 January, flows for the 1 January they build\n')
        fh.write(f'scenarios: {", ".join(scenarios)}\n')
        fh.write(f'draws: {n}\n')
        fh.write(f'years: {FIRST} to {LAST} (Option 1: stocks on 1 January, flows for that 1 January)\n')
        fh.write(f'flows: {", ".join(FLOWS)}\n')
        fh.write(f'campus_power_elements: {", ".join(campus_elements) if campus_elements else "none"}\n')
        fh.write(f'upstream_elements: {", ".join(upstream_elements) if upstream_elements else "none"}\n')
        fh.write(f'upstream_flows: {", ".join(present_up_flows) if present_up_flows else "none"}\n')
        fh.write(f'h100e_stock: {"yes" if has_h100e else "no"}\n')
        fh.write(f'axes of {DRAWS_FILE}: scenario × draw × year × flow × element (headline total-with-campus), kg\n')
        fh.write(f'axes of {INSIDE_DRAWS_FILE}: scenario × draw × year × flow × element (inside-the-fence), kg\n')
        fh.write('nda_filter: strict public aggregate numeric arrays only\n')
    return path_total


def main() -> int:
    try:
        params = current()
    except ParameterError as error:
        print(error, file=sys.stderr)
        return 1
    source = params.data.data_center_stock_and_flow_source
    folder = absolute(params.data.data_center_draws_dir)
    if not os.path.exists(source):
        print(f'{source}: not there; run 08 in RAWCLICDataCenters first.', file=sys.stderr)
        return 1
    print(f'Copying Option 1 draws of {source} into {folder} …', flush=True)
    try:
        path = copy(source, folder)
    except ValueError as error:
        print(f'Stopped: {error}', file=sys.stderr)
        return 1
    print(f'Written: {path}, {INSIDE_DRAWS_FILE}, {ELEMENTS_FILE}, {SCENARIOS_FILE}, {SOURCE_FILE}.')
    return 0


if __name__ == '__main__':
    raise SystemExit(main())
