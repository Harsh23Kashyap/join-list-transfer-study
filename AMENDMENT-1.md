# AMENDMENT-1

## Status at registration

UNRUN; locally frozen. Locally hash-sealed with `prt.integrity.seal` into results/amendment-1-freeze.json on 2026-12-16, after the sealed primary run, before this code was run on the cohort. PROTOCOL.md and its seal (results/freeze.json) are unchanged; the runner checks both seals. Evidence label of the run: released-output replay, post hoc. Every input below was already exposed: the primary run opened the two sealed perf reports and the counters, the JOB report diagnostic opened all nine usable JOB perf reports, and the JMH JSON files were opened only to match their scores to the perf reports (which file each value came from), not to read their error half-widths against the labels.

## Why

The sealed primary is conclusive in the negative direction, so this amendment does not rescue an inconclusive result. It answers the panel review of the first delivery (orchestrator ruling 1 of fix round 1): only one direction of the Section 6.1 rule was scored; the labels came from one JOB perf report while the 2024-12-22 report is the one that matches the printed Table 1; the intervals cover template resampling only; the pooled result hides a difference between JOB and TPC-H; and the control is selected on the cohort. The scored direction rests on the paper's Section 6.2 (Impact of Optimizations) sentence in arXiv 2403.01631v4: the fast SSB queries "achieve a 75% higher reduction per element, surpassing the threshold where benefits outweigh costs". The Section 6.1 sentence ("Selectivity below the tipping point indicates omitting the no-good list will result in faster query execution and vice versa") is read both ways here.

## Data

Repository commit 4b82d9353812fe5612d5fca9111c465fa9b0ca5a, as in PROTOCOL.md. Added inputs: every `*_perf_report.csv` in results/job/with_predicates/hj_ordering_hj (a report is usable when it has TTJHP and TTJHP_NO_NG rows with a value for all 113 cohort queries), and the JMH JSON result files in the JOB and TPC-H hj_ordering_hj folders. The cohort, the clusters (46: 33 JOB templates and 13 TPC-H queries) and the counter features are those of PROTOCOL.md.

## Methods

- A1, fixed always-keep (leads the write-up): every rule's accuracy minus the accuracy of always keeping the list (fixed, not selected on the cohort), beside the sealed comparison against the better constant; the oracle time gap (always-keep over the per-query faster variant, geometric mean).
- A2, both rule directions: R1 forward keeps the list when r is at least tau; R1 reversed keeps it when r is below tau; an empty list (r undefined) is omit in both, and a third variant keeps on an empty list in the reversed reading. Three feature definitions from BASELINE_FIDELITY.md, all of which give 182 and 318 on SSB: D1 (reduction against TTJ without the list, IR = totalIntermediateResultsProducedWithoutNULL), D3 (the same with totalIntermediateResultsProduced), D5 (reduction against HJ). tau in 182, 250 (the study's midpoint of 182 and 318, not a value the paper states) and 318.
- A3, report sweep: R2, R1 D1 at 250 in both directions, always-omit and always-keep scored with the labels of each usable JOB perf report, JOB alone and pooled with the sealed TPC-H labels; per report the accuracies, both deltas with intervals, and the oracle gap with its interval; across reports the minimum, median and maximum of each, and the count of each verdict. The 2024-12-22 report is named in the output. The released runs are repeated measurements of the labels, so this is the replicate check; it is not a fresh run.
- A4, JMH non-overlap labels: each perf-report value is matched to the JMH entry with the same score; TPC-H Q7 and Q19 are matched to the sum or the mean of their sub-variant entries in one file, with the half-widths combined the same way. A query is decided when the absolute difference of the two variants' means exceeds the sum of their JMH error half-widths (JMH scoreError, the 99.9% interval by default); undecided queries are dropped. Endpoints are recomputed on decided queries for the sealed reports and for the 2024-12-22 JOB report.
- A5, strata: every endpoint pooled, JOB alone (33 clusters) and TPC-H alone (13 clusters), each with its own interval; TPC-H intervals rest on 13 clusters and are read as coarse.
- A6, reconciliations: SSB counts of list-helps, list-hurts, the 250 rule in both directions and both constants (the 7 against 6 of 13 question); the files behind the clean rerun's differences (the 2 against 3 dev-slice outputs question); whether rkRelationSize is the root size after predicates (source trace and the count of JOB templates whose root size varies across queries).
- Intervals: 95% cluster bootstrap percentile, 10,000 resamples, resampling stream 20261220, drawn as cluster multiplicities so every endpoint in a cohort shares the same resamples. Verdict bands and the 0.15 tie margin as in PROTOCOL.md. Every interval is conditional on the labels of the report it uses and covers template resampling only, not JMH or run-to-run noise; A3 and A4 are the checks for that noise.

## Code

src/amendment1.py, scripts/run_amendment1.py (checks both seals and the commit, refuses to overwrite results/amendment-1/amendment-1.json, progress in results/amendment-1/progress.jsonl), tests/test_amendment1.py; the run goes through scripts/exec_amendment.py, which keeps one gzip receipt.

## What would change the reading

- If R1 reversed ties or beats always-keep, the write-up says the tipping point loses under the Section 6.2 reading and ties (or wins) under the other.
- If R2 or R1 forward is not worse than always-keep on a majority of the nine usable reports, the sealed negative verdict is reported as specific to the sealed report.
- If the decided subset reverses a verdict, that is reported beside the sealed result.

## Failure handling

A crash keeps its log and receipt; a correction goes in a new AMENDMENT file with a new run directory. Nothing in PROTOCOL.md, results/freeze.json or results/primary/ is edited.

## Unrun

Fresh timings on this laptop (AMENDMENT-2, only if the engine builds); the SF1 counter rerun; the Section 8 probe-failure cost signal.
