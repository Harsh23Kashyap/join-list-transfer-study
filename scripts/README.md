# scripts

Run from the package folder with the package venv (`.venv/bin/python`).

- `run_primary.py` (sealed): the held-out primary and secondaries; checks the seal first and refuses to write over an existing output.
- `exec_sealed.py`: runs `run_primary.py` once and keeps a gzip receipt in `results/receipts/`.
- `run_baseline.py`, `design_check.py`, `power_check.py`: development-slice scripts on SSB (released-output replay, design check, power simulation).
- `rerun_clean.py`: builds a fresh venv, reruns tests and every script into `results/rerun-clean/`, writes `results/rerun.json` once.
- `diag_job_alt_report.py`: authored diagnostic, unsealed; Table 1 JOB values and labels under each released JOB perf report.
- `run_amendment1.py` (sealed with AMENDMENT-1): checks both seals and the commit, refuses to write over an existing output.
- `exec_amendment.py`: runs an amendment runner once and keeps a gzip receipt in `results/receipts/`.
- `build_engine.sh`, `patch_engine_build.py`: build the authors' Java engine at 4b82d93 with the two build-only changes in `results/logs/engine-build-patch.diff` (record: `results/engine-build.json`). Needs JDK 17 and Maven 3.9; run through the office job queue.
- `_common.py`: package and toolkit paths.
