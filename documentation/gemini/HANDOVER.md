# Gemini Handover — `RAWCLICHumanoidRobots`

**Last Updated:** 2026-12-14 (Afternoon, CET)  
**Repository Visibility:** **PUBLIC (`main` branch) — STRICT ZERO-NDA RULE!**  
**Primary Detailed Log:** See [documentation/claude/HANDOVER.md](../claude/HANDOVER.md) and [documentation/claude/VERIFICATION.md](../claude/VERIFICATION.md) (`V245`–`V250`).

## Current State (Switching Macs Checklist)
- **GitHub (`main`, public):** All Phases 1–5 (`R1`–`R9` Option A overhaul), state-of-the-art 2020–2026 MC/UQ/GSA/MCSE upgrades (`src/mc_engine.py`, `02`, `04`, `05`), `≤ 15` violin → distribution switch (`02_composition.py`), and **2026-12-14 pre-run crash-safety fixes** (`src/params_schema.py` sibling path resolution, `tools/copy_data_center_draws.py` Option A P0-5 inflow-only D3 upstream compatibility, `05_combined_stock_and_flow.py` bounds guard, `01_schemas.py::type_parts()` cross-file `shares` union, plus regression test) are **100 % COMPLETE, zero-NDA verified, committed, and pushed**.
- **Verification Passed:** Isolated `/tmp` dry-run of `01` → `04` (`0` faults, `0` negative frames) + `05` auto-sync against exact 290-column Option A DC `08` schema (`A/B/C`, 36 inside, 15 campus, 6 inflow-only D3 upstream, `exit 0`); 200k RAM check `7.13 GB < 17.18 GB` budget on 34.4 GB Mac; `149 GiB` free disk.
- **Sibling Repo (`../RAWCLICDataCenters`, private `master`):** **100 % COMPLETE, committed & pushed (`dba3aab`)** — untouched during Robots safety hardening.

## Production Run Order (In Progress — Target Completion Before Wednesday 2026-12-16)
1. Run `RAWCLICDataCenters` `04` → `05` → `06` → `07` → `08` (`200,000` draws).
2. Run `RAWCLICHumanoidRobots` `00` → `01` → `02` → `03` → `04` → `05` (`200,000` draws; `05` auto-syncs fresh DC `08` CSV automatically).
3. Post-run PhD/PostDoc/Professor-level critical review of final `200,000`-draw datasets + ground-up rewrite of `PAPER_APPENDIX.md` & `PAPER_APPENDIX_Parts_A_B_C.pdf` in `RAWCLICDataCenters`.
