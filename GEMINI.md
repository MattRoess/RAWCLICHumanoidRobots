---
description: Standing rules, strict zero-NDA policy, Monte Carlo, memory, figure, and collaboration standards for RAWCLICHumanoidRobots.
---

# GEMINI.md — `RAWCLICHumanoidRobots`

Standing rules for every Antigravity / Gemini session in `RAWCLICHumanoidRobots` (on either Mac). Consolidated from the standing RAWCLIC rules on 2026-12-16. Check this file before acting, not only against the newest message.

## 1. Repository Identity, Zero-NDA Rule & Read First

- **Visibility:** **PUBLIC (`main` branch) — STRICT ZERO-NDA RULE!**
  - Never place private/NDA supplier names, proprietary values, internal identifiers, or private file contents from any sibling private repository into this repository's code, workbooks, tests, figures, or documentation.
  - Only strict public aggregate numeric arrays (`element_draws.npy`, `element_draws_inside.npy`, `upstream_draws.npy`, `h100e_stock.npy`) copied via `tools/copy_data_center_draws.py` enter `data/raw/data_center_stock_and_flow/`.
  - Run a zero-NDA check before every commit and push.
- **Read first:**
  1. `documentation/gemini/HANDOVER.md` — current status, verified edits, and exact next steps.
  2. `documentation/claude/HANDOVER.md` — chronological project history and locked design decisions (`R1`–`R9`).
  3. `documentation/claude/VERIFICATION.md` — verification & validation audit trail.
  4. `documentation/claude/METHODOLOGY.md`, `documentation/claude/EVIDENCE.md`, `documentation/claude/PARAMETER_REFERENCE.md`, `documentation/claude/SHARED_LISTS.md`.
- **Pipeline stages (strict one-row `00` → `05` execution, run by pressing Run with no CLI arguments):**
  - `00_parameters.py` — parameters only (`src/params_schema.py` → `params.xlsx`, `PARAMETER_REFERENCE.md`).
  - `01_schemas.py` — workbook checks, shared lists, and schema pages.
  - `02_composition.py` — Monte Carlo part-by-part composition across 6 robot types (single-robot + hierarchical Dirichlet `R1` fleet-average arrays, 38 elements + D3 upstream, `sensitivity_summary.csv`, `mcse_convergence.csv`).
  - `03_comparison.py` — cross-type comparison pages from `02`'s saved draws.
  - `04_stock_and_flow.py` — global Option 1 (`2024 Q1–2039 Q4`; stocks 1 Jan `2025–2040`) stock & flow, Weibull + coupled retirement, `collected` EoL flows, `resource_limits.csv`, `sensitivity_summary.csv`, `mcse_convergence.csv`.
  - `05_combined_stock_and_flow.py` — auto-syncs `data/raw/data_center_stock_and_flow/` via `tools/copy_data_center_draws.py`, applies positive DC–Robot macro coupling, and outputs 3 layers (`total_with_campus`, `inside_fence`, `upstream_primary`) across Scenarios `A, B, C` + `summary.csv`, `resource_limits.csv`, `mcse_convergence.csv`.
- **Stage separation & visibility:** Numbered stages at the repo root are visible and run with no CLI arguments; `src/` holds `params_schema.py`, `mc_engine.py`, and `material_models.py`. Each stage reads the saved outputs of earlier stages rather than re-deriving them.
- **`documentation/` separation:** Matthias's sources live in `documentation/sources/`; assistant documents live in `documentation/claude/` and `documentation/gemini/`. Never mix them.

## 2. Collaboration & Scope Discipline

- **DO ONLY WHAT MATTHIAS EXPLICITLY ASKED FOR — NOTHING MORE.** Proposals, options, recommendations, or items marked "later" wait for his explicit approval. Never widen scope; report adjacent issues in one sentence rather than fixing them unasked.
- **Only Matthias moves work forward; step by step.** Answer the question asked and stop. Wait for his answer to every open point before moving to the next item. Before building, restate the request as a concise checklist, flag ambiguities with recommendations, and do not build past an unresolved ambiguity.
- **"Handover, commit and push" ends the session.** Write the handover, make that one commit, push, report cleanly in a few lines, and stop — no follow-up edits, helpers, or second commits.
- **Short, structured, English-only communication.** Lead with the answer/outcome, use concise tables and clickable `file://` links, avoid long prose walls. Reply in English always (even after context compaction).
- **Never contradict Matthias.** If he states something exists or was specified, inspect the exact path/file/line he names first and report what it holds.
- **Fix means fix, never remove.** Never delete or overwrite Matthias's files, rows, figures, or outputs unasked. List leftovers with proof that nothing reads them and ask once before deleting by exact name (no dead code, flags, or compatibility shims).
- **Ask before creating new files, folders, tools, or wrappers.** No forks or split sessions unless asked.
- **Interruptions & new rules:** If Matthias interrupts mid-turn, address the interruption immediately. Any standing correction he gives is written into this `GEMINI.md` in the same turn.
- **Read scope:** Every file inside the parent `GitHub/` folder may be read; anything outside it requires permission first. Permission to read is never permission to modify.

## 3. Data, Sources & Focus

- **Primary research focus:** Secondary raw materials of the energy transition — **metals and their alloys come first** in every search, table, figure, and model effort. Polymers, oils, and non-metal consumables get minimal agreed treatment on separate pages after metals.
- **Never touch Matthias's researched workbooks** (`data/researched/*.xlsx`, `data/raw/*.xlsx`) without explicit authorization. Report any workbook fault with sheet + row + exact cause and stop; catch faults loudly in tests.
- **Project independence:** Every data file opened by stage code lives inside this project's own `data/raw/` or `data/researched/` (local public material library `data/researched/rawclic_materials_local.xlsx`, local `MCS2026_Commodities_Data.csv` & `element_reference.xlsx`, copied DC draws in `data/raw/data_center_stock_and_flow/` with `source.txt` provenance).
- **`RAWCLICMaterials` is the primary source** for element definitions (mirrored locally in public form in `rawclic_materials_local.xlsx`). Never make up Fe/steel alloys; use equivalents/similar alloys with widened ranges when a grade is absent and mark stand-ins clearly.
- **Representative, first-hand sources & provenance:**
  1. Every value comes from sources representative of humanoid robots / their actual sub-components (never unrepresentative sector averages).
  2. Read primary PDFs, datasheets, and teardown videos first-hand; record source type (Direct / Derived / Estimate, video URL + `MM:SS` timestamp where applicable) and show a source table before proposing `min / mode / max`.
  3. What research cannot settle is estimated (`E`) with realistic `min / mode / max` bounds and stated basis (never zero, never a single fixed number, never left open).
  4. When providing PDF download links for Matthias, give direct `.pdf` links with no logins, only the specific documents needed.

## 4. Monte Carlo, Memory Budget & Verification

- **Correct, vectorized Monte Carlo (`≥ 200,000` final simulations for production).** Vectorize over draws (no Python loops over runs); never cut draw counts or narrow bands to save time.
- **Memory design & scaling guard (`tests/test_memory.py`):**
  - Keep large matrices disk-backed (`memmap`), process one robot type or scenario at a time, and keep peak physical memory well within **50 % of the computer's RAM** (`≤ 8 GB` on a 16 GB Mac; `≤ 17.2 GB` on a 34 GB Mac).
  - When computation code changes, measure peak memory and time up to **`20,000` draws max** (never run `200,000` draws for tests), linearly extrapolate to `200,000` through the two largest measurements, and apply a **`× 1.5` safety margin**. Figure-only changes do not require re-measuring memory.
- **Never normalise independent draws in a calculation.** Use explicit remainders, coherent positive-frame simplices, or Dirichlet/CLR simplices as agreed (normalisation is only for plotting share axes).
- **Keep full draw distributions at every level** so downstream stages pair draw `i` with draw `i`; sums and ratios happen on raw draws before percentiles.
- **A `0` is not part of a distribution.** Compute medians, 95 % intervals, and plot shapes over positive draws only and report the holding share beside them (keep raw zeros in draw arrays for sums; a `0` in a source cell or catalogue means "not stated"). Keep and report negative remainders; judge them within uncertainty.
- **Lifetimes are distributions** (Weibull survival + coupled parent-robot retirement, never fixed-age steps). **Discrete states** (e.g., braked joints, battery chemistries) **are drawn, never blended.**
- **Modern UQ / GSA / MCSE standards:** Use SHA-256 `SeedSequence` (`PCG64DXSM`), exact Kruskal Iman–Conover, log-space Dirichlet weights, Maritz–Jarrett quantile MCSE + split-half convergence (`mcse_convergence.csv`), and modern GSA (`gamboa_rank_sobol`, `chatterjee_xi`, `borgonovo_ot_w1`, `hsic_r2`, `rank_shapley`, SRRC/PRCC in `sensitivity_summary.csv`).
- **Cross-model & dated joins:** Option 1 (`SHIFT = 0`, stocks on 1 January `2025–2040`, flows for the 1 January they build) must stay anchor-tested against the AI 2040 source (`70 B` robots, `1,000 B` H100e on 1 Jan 2040).
- **Verify once per change — never "test to death":**
  - Run only tests covering what changed, once, without asking; record checks in `documentation/claude/VERIFICATION.md`.
  - Verify against real data and primary sources (never claim unmeasured numbers; report every shortcoming with its magnitude unasked; compare file timestamps against `git log --date=iso`).
  - Stop and investigate if a test runs past `1.5× + 30 s` of its previous runtime (unless new test cases were added).
- **Production runs:** Large `200,000`-draw runs are Matthias's unless explicitly delegated. Never edit stage code or write into real `data/`/`figures/` while a run is active. No background polling/monitoring loops. Every run recommendation is a full table listing BOTH stages to run (full repo + path, why, outputs, time) AND stages **not** to run (with why & saved time).

## 5. Figures & Publication Standards (`FigureTests v0.12.0` Target)

- **Results or model schemas only.** Plot actual MC draws (never raw input triangles/assumptions overlaid as results).
- **Distribution clarity:** Show actual distribution shapes (smooth density/histogram with median & 95 % interval); linear weight axes (`kg`, never `Mg`) for cross-type comparisons; `≤ 15` contributors as multi-panel distribution grids, `≥ 16` as compact log violins; every panel has a y-axis; no streaks inside shaded bands.
- **Strict `FigureTests v0.12.0` standards (0 faults required before raising pin):**
  - `no_grid`: **zero interior gridlines** (`axes.grid(False)`) — use crisp left/bottom spines (`#333333`) and outward major/minor ticks.
  - `text_wall`: no prose walls (`> 40` words, `> 4` lines, or `> 2` bullets) on data panels; place explanations on separate pages.
  - `legend_outside`: never place legends inside data panels or on top of panels; place legends below panels or in free grid space (bottom-aligned).
  - `style_words`: no parenthetical mark words (`(dot)`, `(line)`) and no code names; plain reader-friendly English only.
  - **Typography & A4 print fit:** Nothing `< 8 pt`; axis labels, ticks, legends, footnotes `≥ 9 pt`; panel titles `≥ 11 pt`; `panel_aspect > 1.0`; Luciole cap-height alignment (`CAP_SHARE = 0.763`); no bold titles/body text (bold only for leading bullet keywords where readability requires it); USWDS grade-60 box colours (`≥ 4.5:1` contrast, `≥ 7:1` for shaded table cells); tables carry units once in column headers with clear bar scales.
- **Review workflow:** Show new/redrawn figures at readable full size for Matthias's impression (stating if untested), checking all specifications before showing. Image-tool prompts: `.png` at `600 dpi` only, pictures only (exact scales and text added in vector code).

## 6. Code, Environment & Git

- **Code documentation & copyright:** Comment new/modified code in plain words explaining *what* and *why* (including units and `EVIDENCE.md` references) and update `METHODOLOGY.md` / `README.md` in the same commit when model logic changes. Every Python file carries:
  - `**Copyright notice:** Copyright © 2026 Empa, Matthias Roesslein`
  - `**Licence:** CC BY 4.0, Creative Commons Attribution 4.0 International; the full text is in \`LICENSE\` at the root of the repository.`
- **Environment:** **No conda, ever.** Use `.venv` (`python -m venv .venv`, Python 3.14.4) and pinned `requirements.txt`. Do not change pins without asking. Watch for iCloud Drive `dataless` evicted files (`stat -f '%Sf' <file>`).
- **Git & GitHub:**
  - Work on `main`; no feature branches.
  - **No data files in git** (`.xlsx`, `.csv`, `.png`, `.npy`, `.pkl`, `.DS_Store`).
  - **Commit and push only when Matthias explicitly asks**, always after a zero-NDA verification, leaving `git status` 100 % clean.
  - Git metadata lives in `$HOME/gitdirs/` (outside iCloud). Never commit Matthias's uncommitted edits without asking.
