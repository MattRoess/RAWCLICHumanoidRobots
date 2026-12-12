# Gemini Handover — `RAWCLICHumanoidRobots`

**Last Updated:** 2026-12-12 (Early Morning, CET)  
**Repository Visibility:** **PUBLIC (`main` branch) — STRICT ZERO-NDA RULE!**  
**Primary Detailed Log:** See [documentation/claude/HANDOVER.md](../claude/HANDOVER.md) and [documentation/claude/VERIFICATION.md](../claude/VERIFICATION.md) (`V245`–`V250`).

## Current State (Switching Macs Checklist)
- **GitHub (`main`, public):** All Phases 1–5 (`R1`–`R9` Option A overhaul), state-of-the-art 2020–2026 MC/UQ/GSA/MCSE upgrades (`src/mc_engine.py`, `02`, `04`, `05`), `tests/test_statistical_verification.py`, `documentation/claude/OVERHAUL_IMPACT_REPORT.{md,pdf}`, and the **`≤ 15` violin → distribution switch in `02_composition.py::sources_figure`** (`VIOLIN_FROM_ROWS = 16`, matching `RAWCLICDataCenters`) are **100 % COMPLETE, zero-NDA verified, committed, and pushed**.
- **Verification Passed:** **`90 / 90`** updated `sources/` figures across all 6 robot types PASS `FigureTests v0.8.0` with **`0` faults** (visually inspected; `TestReadable` `>= 18 px` screen readability PASS), full unit & statistical verification tests PASS (`0` failures), 200k memory scaling PASS (`02`: `7.13 GB`, `04`: `2.27 GB`, `05`: `2.70 GB` < `8.59 GB`), production `data/` & `figures/` **100 % untouched**.
- **Sibling Repo (`../RAWCLICDataCenters`, private `master`):** **100 % COMPLETE, committed & pushed (`dba3aab`)** — Option A (`P0` + `P1` + `800 V HVDC`), Stage `06` new 2007–2040 NVIDIA + Scenarios A/B/C figure, and `≤ 15` violin → distribution switch across Stages `02`/`03`/`04` (`530 / 530` pytest PASS, `218 / 218` figures PASS `FigureTests v0.8.0` with `0` faults).

## Production Run Order (After `RAWCLICDataCenters` `00`–`08` Finishes)
1. Run `00_parameters.py` → `01_schemas.py` → `02_composition.py` → `03_comparison.py` → `04_stock_and_flow.py` → `05_combined_stock_and_flow.py` (`05` auto-syncs `tools/copy_data_center_draws.py` from `RAWCLICDataCenters` Stage `08`).
2. Post-run critical review of final `200,000`-draw datasets + ground-up rewrite of `PAPER_APPENDIX.md` & `PAPER_APPENDIX_Parts_A_B_C.pdf` in `RAWCLICDataCenters`.
