# Gemini Handover — `RAWCLICHumanoidRobots`

**Last Updated:** 2026-12-11 (Evening, CET)  
**Repository Visibility:** **PUBLIC (`main` branch) — STRICT ZERO-NDA RULE!**  
**Primary Detailed Log:** See [documentation/claude/HANDOVER.md](../claude/HANDOVER.md) and [documentation/claude/VERIFICATION.md](../claude/VERIFICATION.md) (`V245`–`V250`).

## Current State (Switching Macs Checklist)
- **GitHub (`main`, public):** All Phases 1–5 (`R1`–`R9` Option A overhaul), state-of-the-art 2020–2026 MC/UQ/GSA/MCSE upgrades (`src/mc_engine.py`, `02`, `04`, `05`), `tests/test_statistical_verification.py`, and `documentation/claude/OVERHAUL_IMPACT_REPORT.{md,pdf}` are **100 % COMPLETE, zero-NDA verified, committed, and pushed**.
- **Verification Passed:** **`705 / 705`** unit & statistical verification tests PASS (`0` failures), **`1,091 / 1,091`** `FigureTests v0.8.0` figures with **`0` faults**, 200k memory scaling PASS (`02`: `7.13 GB`, `04`: `2.27 GB`, `05`: `2.70 GB` < `8.59 GB`), production `data/` & `figures/` **100 % untouched**.
- **Sibling Repo (`../RAWCLICDataCenters`, private `master`):** Option A (`P0` + `P1` + `800 V HVDC`) complete & verified (`529 / 529` pytest + `200,000`-draw AR(1) stress test PASS); next session completes Matthias's violin-to-distribution switch (`<= 15` panels) and `FigureTests v0.8.0` before the final 200k `00`–`08` run.

## Production Run Order (After `RAWCLICDataCenters` `00`–`08` Finishes)
1. Run `00_parameters.py` → `01_schemas.py` → `02_composition.py` → `03_comparison.py` → `04_stock_and_flow.py` → `05_combined_stock_and_flow.py` (`05` auto-syncs `tools/copy_data_center_draws.py` from `RAWCLICDataCenters` Stage `08`).
2. Ground-up rewrite of `PAPER_APPENDIX.md` & `PAPER_APPENDIX_Parts_A_B_C.pdf` in `RAWCLICDataCenters` once both 200k runs are complete.
