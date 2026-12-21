# src

Sealed analysis code (hashes in results/freeze.json, and for `amendment1.py` in results/amendment-1-freeze.json; do not edit).

- `ttj_data.py`: reads the authors' released perf reports and aggregate statistics from the clone at `TTJ_REPO` (the sealed default is this laptop's cache path, so set `TTJ_REPO=$PWD/../../cache/src/xxks-kkk__treetracker` elsewhere), builds the per-query labels and features and the cohort split.
- `analysis.py`: the two rules, the constant controls, the cluster bootstrap and the time ratios.
- `amendment1.py`: AMENDMENT-1 endpoints: both rule directions for three feature definitions, the fixed always-keep comparison, the oracle gap, JOB and TPC-H strata, the 9-report sweep, JMH non-overlap labels and the reconciliations.

Run through `scripts/run_primary.py` and `scripts/run_amendment1.py`; tests in `tests/`.
