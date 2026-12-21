# PROTOCOL

## Status at registration

UNRUN; locally frozen. Locally hash-sealed with `prt seal` on 2026-12-16 before any JOB or TPC-H timing or no-good list counter was opened (results/exposure-ledger.md lists what was seen). The sealed files are this protocol, src/ttj_data.py, src/analysis.py, scripts/_common.py, scripts/run_primary.py, tests/test_analysis.py, environment/pyproject.toml and environment/uv.lock. Evidence label of the run: released-output replay of the authors' measurements, scored by an authored analysis.

## Question

The paper (Section 6.1) derives a no-good list tipping point from 13 SSB queries and offers it to a future optimizer. Does a per-query rule for enabling the no-good list, stated before looking, pick the faster of TTJ with and without the list on queries it was not derived from?

## Hypothesis

H1 (primary): on the held-out cohort, rule R2 (keep the list when it avoids at least 1.5 hash probes per root tuple) is correct more often than the better constant rule (always keep or always omit). Mechanism: each root tuple pays one list check; the list pays only when the failure it prevents would have cost more than one probe (GAP.md, IDEAS.md).

H2 (secondary): the paper's rule R1 (keep the list when each no-good element removes at least 250 intermediate tuples, the midpoint of the reported 182 and 318) is not better than the better constant.

## Data

- Released timings: perf reports results/job/with_predicates/hj_ordering_hj/2025-02-23T02:27:39.886971Z_perf_report.csv and results/tpch/with_predicates/hj_ordering_hj/2025-02-24T22:31:49.878671Z_perf_report.csv (rows TTJHP, TTJHP_NO_NG, HASH_JOIN, Yannakakis1Pass; JMH mean milliseconds per query), the files the authors' scripts/plot/constants.py names as the Table 1 sources.
- Released counters: results/others/simple-cost-model-with-predicates/hj_ordering_hj/{job,tpch}/{HASH_JOIN,TTJHP,TTJHP_NO_NG,Yannakakis1Pass}_*_aggregagateStatistics.csv. TPC-H Q7 (a, b) and Q19 (a, b, c) counters are summed, as the authors' plotting code does, to match the 13 timed TPC-H queries.
- Repository commit 4b82d9353812fe5612d5fca9111c465fa9b0ca5a; every input's sha256 is written into the output.

## Evaluation cohort

- Rule fixed now: every query with a timing column in the two perf reports, JOB 113 and TPC-H 13, 126 queries. No exclusions on outcome.
- Development slice used before the seal: the 13 SSB queries (baseline, power check and design check, results/baseline/). SSB is not part of the cohort.
- Independent unit: JOB template (1a to 1d share template 1; 33 templates); each TPC-H query is its own unit (13). 46 clusters.

## Methods

- Label per query: the list helps when TTJHP mean time is below TTJHP_NO_NG mean time.
- Features from the TTJHP and TTJHP_NO_NG counters, IR = totalIntermediateResultsProducedWithoutNULL: m = (IR without list minus IR with list) divided by rkRelationSize (root relation size); r = the same reduction divided by noGoodListSize (r undefined when the list is empty).
- R2 keeps the list when m is at least 1.5; 1.5 is the midpoint of the SSB gap (1.208 to 1.909) and was chosen on the development slice. R1 keeps the list when r is at least 250, and omits it when r is undefined.
- Code: scripts/run_primary.py (checks the seal and the repository commit, refuses to overwrite results/primary/primary.json, logs progress to results/primary/progress.jsonl).

## Control

The better constant rule on the same queries: always keep the list (the paper's TTJ^OPT configuration in Table 1) or always omit it, whichever is correct more often in the cohort (recomputed in each bootstrap resample). This is the strongest rule that uses no per-query information. R1, the paper's own tipping point, is the equally informed comparator for R2.

## Primary endpoint

Accuracy of R2 minus accuracy of the better constant rule over all 126 cohort queries, with a 95% cluster bootstrap percentile interval (10,000 resamples of the 46 clusters, resampling stream 20261216). Numerical target: lower bound above 0.

## Analysis plan

- Unit and clustering: query, clustered by template; cluster bootstrap with replacement.
- Minimum detectable effect: the power simulation on the cohort's cluster sizes (results/baseline/power-check.json; 400 simulated cohorts per cell) gives 80% power for the lower bound to clear 0 at an accuracy gap of about 0.20 when all queries count (0.92 at gap 0.20 with constant accuracy 0.60 and no clustering effect; 0.85 with intraclass correlation 0.3), and much less when only a quarter to a half of queries count. The 95% interval width is about 0.15 to 0.27 at full cohort size.
- Design change made before the seal, and why: the first design scored R1 against the constant on queries whose two variants differ by at least 5% in time. The development slice showed (a) R1 is no better than a constant even in sample on SSB (7 of 13 correct at 250; at most 9 of 13 for any threshold in 182 to 318), and (b) the power simulation showed that keeping only materially different queries could halve the cohort or worse and widen the interval to 0.22 to 0.48. So the primary is now R2, on all 126 queries, and the material-difference subset is a secondary measure; the tie margin is 0.15, set from the simulated interval width (a 0.10 margin could not be met at this cohort size).
- Verdict bands for the primary: lower bound above 0 means R2 is better than the constant; upper bound below 0 means worse; interval inside plus or minus 0.15 means a tie; anything else is inconclusive.
- Discordant-pair floor for R2 against R1: the paired difference is read only if at least 10 queries are correct under exactly one of the two rules; with fewer it is descriptive.
- Resampling streams are not model seeds; this study runs no model and no fresh measurement, so "more seeds than the paper" does not apply to it.
- Inconclusive result: one sealed amendment is allowed, named now: AMENDMENT-1 would add the fresh SSB and TPC-H SF1 counter rerun (FEASIBILITY.md) or restrict to queries whose JMH error intervals do not overlap, read from the released JMH JSON files; the choice and its code are sealed before running.

## Secondary measures

- R1 on all queries (H2); R1 and R2 on queries whose variants differ by at least 5% in time; R2 against R1 paired with discordant counts; R2 on JOB alone.
- Sensitivity: R1 at 182 and at 318; R2 at 1.25 and at 1.75.
- Time at stake: geometric-mean ratio of TTJ time with the list always kept over TTJ time under R2's choice, and over the per-query faster variant (oracle), with cluster bootstrap intervals (stream 20261217); same for R1.
- Table 1 replay on JOB and TPC-H (TTJ over HJ and over YA: geometric mean of one-decimal speed-ups, maximum, minimum) against the paper's values (JOB 1.11x, 12.6x on 16b, 0.9x on 11b; TPC-H 1.09x, 1.9x on Q9, 1x on Q7; YA JOB 1.60x, 9.2x, 0.2x; YA TPC-H 1.40x, 3.7x, 0.7x).
- Zero-overhead counts on JOB and TPC-H for TTJ and for TTJ without the list (Theorem 4.10 predicts 0 above HJ).
- Every stratum (JOB alone, the material subset) is descriptive unless its own interval is reported, and it is.

## Costs

Under 2 minutes of one CPU core, under 1 GB memory, no network. No model, no fresh benchmark run.

## Rerun tolerance

The analysis is deterministic given the inputs and the resampling streams. A clean rerun in a new output directory must reproduce every number in primary.json exactly (all keys except computed_at); any difference is a defect to explain before findings.

## Failure handling

- Seal broken or repository not at the pinned commit: the runner exits without writing; fix and record why in an AMENDMENT file before rerunning.
- A query missing from a counter file: the runner raises (KeyError) and writes nothing; the protocol is amended to state the exclusion before a rerun.
- rkRelationSize of 0 gives m = 0 (omit the list); an empty no-good list gives r undefined (omit).
- Failed attempts keep their logs under results/logs; corrections go in AMENDMENT-n.md with a new run directory.

## Validation scope

A second implementation (a later stage, written without importing src/analysis.py) recomputes labels, features, both rule accuracies and the primary point estimate from the raw CSVs and must agree exactly; bootstrap intervals are checked by rerun, not by a second implementation. The validation covers the analysis of the released measurements only; it cannot check the authors' timings, which were taken on other hardware.

## Unrun

- Fresh engine rerun of the counters at SF1 (FEASIBILITY.md lists the toolchain). Commands once installed, from the repository's treeTracker folder: `cd <workspace>/toolkit && PRT_HEAVY_GB=8 python3 -m prt heavy -- sh -c "cd <cache>/src/xxks-kkk__treetracker/treeTracker && JAVA_HOME=<cache>/toolchains/jdk-17 <cache>/toolchains/apache-maven-3.9/bin/mvn clean install -DskipTests -P stats"`, then the SSB and TPC-H ingestion scripts after reading them.
- Fresh timings of TTJ with and without the no-good list on this laptop (label stability across hardware).
- Version of record PDF: https://dl.acm.org/doi/pdf/10.1145/3774325, blocked by the ACM bot check; needs a manual browser download to cache/papers/acm-10.1145-3774325/tods-vor.pdf.
- The probe-failure cost signal of Section 8 (idea 2 in IDEAS.md) is not in this protocol.
