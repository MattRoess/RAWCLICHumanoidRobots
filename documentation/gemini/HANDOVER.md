# Gemini Handover — `RAWCLICHumanoidRobots`

**Last Updated:** 2026-12-16 (Morning, CET)  
**Repository Visibility:** **PUBLIC (`main` branch) — STRICT ZERO-NDA RULE!**  
**Standing Rules:** [GEMINI.md](../../GEMINI.md) (consolidated from standing RAWCLIC rules on 2026-12-16; zero-NDA clean).  
**Primary Detailed Logs:** [documentation/claude/HANDOVER.md](../claude/HANDOVER.md) and [documentation/claude/VERIFICATION.md](../claude/VERIFICATION.md) (`V245`–`V250`).

## 1. Current State (Committed & Pushed 2026-12-16)

- **Production `200,000`-Draw Runs (`00`–`05`):** **100 % COMPLETED CLEANLY (EXIT `0` ON EVERY STAGE)** on 2026-12-15 (`03:56` → `04:49 CET`):
  - `00_parameters.py`: exit `0` (< 3 s), validated 69 settings.
  - `01_schemas.py`: exit `0` (`21 s`), `No fault found.` (6 categories, 68 parts, 59 materials), `53` fresh PNGs.
  - `02_composition.py`: exit `0` (`10m 46s`), 6 robot types × `200,000` draws, peak process RAM `3.25 GB`, **`0` negative frames** across all 6 types (`332` composition + `169` parts fresh PNGs).
  - `03_comparison.py`: exit `0` (`2m 13s`), `321` pages drawn into `figures/comparison/`.
  - `04_stock_and_flow.py`: exit `0` (`22m 24s`), Option 1 (`2024 Q1–2039 Q4`; stocks 1 Jan `2025–2040`), `200,000` runs, 38 elements; median robots `10,009,920` (1 Jan 2025) → `70,000,000,000` (1 Jan 2040); `76` fresh PNGs + `summary.csv`, `resource_limits.csv`, `sensitivity_summary.csv`.
  - `05_combined_stock_and_flow.py`: exit `0` (`16m 06s`), automatically synced the fresh `2026-12-15 03:51:15` Option A DC `08` CSV (`200,000` draws, Scenarios `A, B, C`, 15 campus + 6 D3 upstream elements, `upstream_flows: in`, `h100e_stock: yes` verified in `data/raw/data_center_stock_and_flow/source.txt`); achieved DC–Robot macro Spearman `rho = +0.566` for A, B, C; wrote 3-layer `.npy` draws + `summary.csv`, `resource_limits.csv`, `mcse_convergence.csv`, `160` fresh PNGs.
- **Shared Package `../FigureTests` (`v0.12.0`, `108cb22`):** **COMMITTED, TAGGED, AND PUSHED** with strict `no_grid`, `text_wall`, `legend_outside`, and parenthetical `style_words` (`65 / 65` tests pass).
- **Code & Rule Updates Committed & Pushed to `origin/main` (2026-12-16, Zero-NDA Verified):**
  - New repo-level [GEMINI.md](../../GEMINI.md) created (zero-NDA clean; auto-loaded by Antigravity on both Macs).
  - Pre-run safety hardening already on `main` (`4196f5c`: dynamic sibling DC path, Option A inflow-only upstream copy, Layer 3 bounds guard, `type_parts()` shares union) — **100 % intact**.
  - **Gridless + crisp-axis figure overhaul across `01`–`05`:**
    - `01_schemas.py`: updated `overview_flow` legend keys and `robots_table_pages` row/key labels to Luciole cap-centered `va='baseline'` (`CAP_SHARE = 0.763`; `0` faults under pinned `v0.8.0`).
    - `02_composition.py`: removed all 4 `.grid(...)` calls (`axes.grid(False)`), clean bottom spine + outward ticks on `interval_bars`, thousands commas in `panel_number`, `handleheight=0.76` on all legends (fixes `1,133` legacy `v0.10.0` `aligned` faults), fixed 2-line `suptitle` spacing in `_sources_distributions`.
    - `03_comparison.py`: added `handleheight=0.76` on `compare_page` legend (fixes `219` legacy `v0.10.0` `aligned` faults).
    - `04_stock_and_flow.py`: removed `.grid(...)` calls (`axes.grid(False)`), crisp `#333333` left/bottom spines & outward major + annual/log minor ticks, fixed median-label collision in `element_panel` (`y_top * 1.28`, `ymax=0.84/0.80`), adaptive figure height/columns in `split_elements_pages` (`panel_aspect > 1.0`), shortened distribution footnote (`text_ratio ≤ 0.40`).
    - `05_combined_stock_and_flow.py`: shortened `distribution_pages` footnote (`text_ratio ≤ 0.40`).
- **Verification Passed:**
  - **`502 / 502`** unit tests across Stages `01`–`05` PASS (`test_schemas.py` `269/269`, `test_composition.py` `44/44`, `test_parts_taken_apart.py` `145/145`, `test_comparison.py` `20/20`, `test_stock_and_flow.py` `15/15`, `test_combined_stock_and_flow.py` `9/9`).
  - Full 5-stage `FigureTests v0.12.0` sweep (`1,109` figures): **`0` faults on every new `v0.12.0` rule (`no_grid`, `text_wall`, `legend_outside`, `panel_aspect`)**; **`0` faults total** on Stage `04` (`76 / 76`) and Stage `05` (`162 / 162`).

## 2. Open Notes Queued for Critical Review (Carbon)

1. **Legacy PNGs in `figures/`:** Earlier filename-layout PNGs from pre-overhaul runs remain alongside fresh Dec 15 PNGs in `figures/composition/`, `figures/parts_taken_apart/`, `figures/comparison/`, `figures/stock_and_flow/`, and `figures/combined_stock_and_flow/` (including `B/elements/Magnesium.png` and `C/elements/Praseodymium.png` showing `Nov 25` timestamps during sync). Nothing deleted per no-delete rule; list for cleanup / redraw once Matthias approves.
2. **Remaining legacy `v0.9.0` / `v0.10.0` figure faults before raising `requirements.txt` pin (`v0.8.0 → v0.12.0`):**
   - `01_schemas.py`: `screen_box` padding (`overview_1.png`, `overview_2.png`), `taken_apart.png` band centering, `*_robot.png` badge centering, `*_robots_*.png` horizontal mass table bars (`Rectangle` vs `Line2D`).
   - `02_composition.py` (`~84` `text_ratio`) & `03_comparison.py` (`13` sparse `text_ratio` pages where 4–5 of 6 slots are `"not drawn"`).

## 3. Exact Next Steps (In Order, On Matthias's Word)

1. **Switch to Carbon & run the PhD / PostDoc / Professor critical review** of the completed `200,000`-draw datasets across both repos.
2. **Finish remaining legacy `v0.9.0`/`v0.10.0` faults in `01`–`03` and raise `requirements.txt` pin (`v0.8.0 → v0.12.0`)** + install `--no-deps` in `.venv`.
3. **Regenerate gridless `v0.12.0` PNGs** from the saved `200,000`-draw datasets without recomputing Monte Carlo `data/`.
4. **Analyse humanoid robot teardown videos** (links / local files from Matthias): extract visual + spoken BOM measurements with video URL, `MM:SS` timestamp, evidence grade (`Direct`/`Derived`/`Estimate`), and realistic uncertainty distributions (metals/alloys first).
5. **Ground-up rewrite of joint `PAPER_APPENDIX.md` & PDF** in `RAWCLICDataCenters` once critical review and any adjustments are complete.
