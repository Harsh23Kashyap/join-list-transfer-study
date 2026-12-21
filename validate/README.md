# validate

`validate_primary.py` is a second implementation of the primary analysis, standard library only, with no import from `src/` or `scripts/`. It recomputes every count, interval check and input hash from the released CSVs and requires 20 planted corruptions to be rejected.

`python3 validate/validate_primary.py --record results/primary/primary.json --out "$(mktemp -d)/validation.json"`

Exit 0 and `"passed": true` when every check passes. Needs the authors' repository at `TTJ_REPO` (default `../../cache/src/xxks-kkk__treetracker`) at commit 4b82d93.

`validate_amendment1.py` is a second implementation of AMENDMENT-1, standard library only, with no import from `src/` or `scripts/`. From the raw perf reports, counter CSVs and JMH JSON files it recomputes all 30 rules in the pooled, JOB and TPC-H strata, the oracle gap, the nine-report sweep, the JMH non-overlap labels and the reconciliations. It runs its own cluster bootstrap (10,000 resamples, resampling stream 42422026) against the record's intervals within a stated Monte Carlo tolerance, checks both seals and the run receipt, and requires 20 planted corruptions to be rejected.

`python3 validate/validate_amendment1.py --record results/amendment-1/amendment-1.json --out "$(mktemp -d)/validation.json"`

`check_claims.py` re-reads every display value in CLAIMS.md from its JSON pointer in claims.json and the results files: `python3 validate/check_claims.py`. It matches values against renderings of the resolved numbers, so a value that matches by coincidence can slip through.

`rerun_amendment1_clean.py` reruns the tests, the sealed primary and AMENDMENT-1 in a fresh venv (`rerun-env-a1`, built through prt heavy and kept out of `environment/`) into `results/amendment-1-rerun-clean/` and compares every key except `computed_at` exactly. It writes `results/amendment-1-rerun.json` once.
