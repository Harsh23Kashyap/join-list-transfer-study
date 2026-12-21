# Findings

Study of TreeTracker Join: Simple, Optimal, Fast (ACM TODS 51(2), Article 12, 2026, DOI 10.1145/3774325), using the authors' released timings and counters at repository commit 4b82d93 (MIT licence). Nothing here re-measures the authors' engine: every number below is computed on this laptop from their released files. Evidence labels follow each block. Fix round 1 adds AMENDMENT-1 (locally hash-sealed after the sealed primary, before its code was run; post hoc, released-output replay); its results lead because they decide how far the sealed result carries.

## Lead result: the no-good list decision is worth about 0.4%, and always keeping it is the rule to beat

- Always keeping the list is within 0.42% of an oracle that picks the faster TTJ variant for each of 126 held-out JOB and TPC-H queries: geometric-mean time ratio 1.0042, 95% cluster interval 1.0021 to 1.0067 (46 clusters: 33 JOB templates, 13 TPC-H queries; 10,000 resamples). Across the 9 usable released JOB runs the same ratio on JOB ranges from 1.0000 to 1.0060 (descriptive spread). On the 2024-12-22 run, pooled with TPC-H, it is 1.0068 (1.0043 to 1.0097).
- Fixed control: always keep the list (chosen in advance, not selected on the cohort). It picks the faster variant on 96 of 126 queries (76.2%): JOB 91 of 113, TPC-H 5 of 13. Always omitting the list picks it on 30 of 126.
- Against that fixed control, on the labels of the sealed perf reports (JOB 2025-02-23, TPC-H 2025-02-24):

| Rule | Correct of 126 | Minus always-keep (95% interval) | Verdict |
|---|---|---|---|
| R2, probes saved per root tuple at least 1.5 (sealed primary) | 47 | -0.389 (-0.550 to -0.213) | worse |
| R1, Section 6.2 reading: keep when each element removes at least 250 tuples | 35 | -0.484 (-0.648 to -0.306) | worse |
| R1, other reading: keep when each element removes fewer than 250 tuples | 93 | -0.024 (-0.088 to 0.033) | tie within 0.15 |
| R1, other reading, empty list counted as keep | 91 | -0.040 (-0.090 to 0.000) | tie within 0.15 |
| Always omit | 30 | -0.524 (-0.682 to -0.345) | worse |

- Each R1 count is the same at thresholds 182, 250 and 318. 250 is this study's midpoint of the paper's 182 and 318, not a value the paper states.
- So the Section 6.1 tipping point loses to always keeping the list under the reading the Section 6.2 sentence of arXiv 2403.01631v4 supports (the TODS revision manuscript drops it; "achieve a 75% higher reduction per element, surpassing the threshold where benefits outweigh costs"), and ties it under the other reading of the Section 6.1 sentence ("Selectivity below the tipping point indicates omitting the no-good list will result in faster query execution and vice versa"). Neither reading beats it.
- The feature definition does not change this: counting intermediate tuples with NULLs (D3) gives the same 35 and 93 of 126; measuring the reduction against hash join (D5) gives 36 and 92 of 126 (-0.476 and -0.032; worse and tie).
- Evidence label: AMENDMENT-1, post hoc, released-output replay; clean rerun; separately implemented local validation. Every interval is conditional on the labels of the report it uses and covers template resampling only; the report sweep and the JMH check below are the checks for run-to-run and measurement noise.

## Sealed primary (PROTOCOL.md)

Question, locally hash-sealed before the held-out data were scored: can a per-query rule stated in advance decide when to keep TTJ's no-good list better than a fixed choice, on queries the rule was not built from?

- R2 keeps the list when it saves at least 1.5 hash probes per root tuple. The cut point 1.5 was tuned on the 13 SSB queries, and the rule is fed each query's true probe counts from the released counters, which a real optimizer would have to estimate first. So its score is a best-case bound.
- R2 picked the faster variant on 47 of 126 queries (37.3%). Control, the better constant (always keep, 96 of 126, 76.2%). Difference -0.389 (-49 of 126), 95% cluster interval -0.549 to -0.214 (resampling stream 20261216). AMENDMENT-1 recomputes the same difference with stream 20261220 as -0.550 to -0.213.
- The sealed target (lower bound above 0) was missed, and the whole interval is below 0. That verdict is conditional on the sealed reports' labels. The report sweep below shows it holds on 8 of 9 usable JOB runs and is inconclusive on the one that matches Table 1.
- Evidence label: released-output replay; clean rerun; separately implemented local validation.

## Does it hold across the authors' released runs? (AMENDMENT-1 report sweep)

The 9 usable released JOB perf reports are repeated measurements of the labels, so they are the replicates for this study. They are not fresh runs.

- Scored on JOB alone in each report: R2 worse than always keeping the list on 8 of 9, inconclusive on 1; R1 in the Section 6.2 reading worse on 9 of 9; R1 in the other reading worse on 6 and tied on 3. Pooled with the sealed TPC-H labels, the other reading ties on 9 of 9.
- Always keeping the list is correct on 74 to 113 of 113 JOB queries across reports (median 110); R2 on 16 to 55 (median 19).
- The 2024-12-22 report is the one whose values give the printed Table 1 JOB row (1.11x, 12.6x on 16b, 0.9x on 11b). On it, pooled with TPC-H: always keep 79 of 126; R2 64 of 126, -0.119 (-0.286 to 0.046), inconclusive; R1 Section 6.2 reading 50 of 126, -0.230 (-0.393 to -0.064), worse; R1 other reading 78 of 126, a tie; always omit 47 of 126.
- That report's TTJ row comes from the 2024-12-17 JMH file and its TTJ-without-list row from the 2024-11-21 file, so its two variants were timed in different runs. Both rows of the sealed JOB report come from the 2025-02-21 file.

## By benchmark (AMENDMENT-1 strata)

| Stratum | Always keep | R2 | R1 Section 6.2 reading | R1 other reading |
|---|---|---|---|---|
| JOB, 113 queries, 33 templates | 91 | 38: -0.469 (-0.629 to -0.294), worse | 27: -0.566 (-0.727 to -0.389), worse | 87: -0.035 (-0.096 to 0.009), tie |
| TPC-H, 13 queries, 13 clusters | 5 | 9: +0.308 (-0.231 to 0.769), inconclusive | 8: +0.231 (-0.231 to 0.692), inconclusive | 6: +0.077 (-0.231 to 0.385), inconclusive |

- The pooled result is carried by JOB. On TPC-H the list helps on only 5 of 13, always omitting is correct on 8 of 13, and every TPC-H comparison is inconclusive on 13 clusters. The oracle gap is 1.0030 (1.0013 to 1.0052) on JOB and 1.0143 (1.0024 to 1.0299) on TPC-H.

## JMH noise check (AMENDMENT-1)

- A query counts as decided only when the absolute difference of the two variants' JMH means exceeds the sum of their JMH error half-widths (99.9% intervals). On the sealed reports this leaves 45 of 113 JOB and 3 of 13 TPC-H queries.
- On those 48, the list is faster on 47 (45 of 45 JOB). R2 picks the faster variant on 14 of 48, -0.688 (-0.837 to -0.511), worse; R1 Section 6.2 reading on 4 of 48, worse; R1 other reading on 44 of 48, -0.062 (-0.163 to 0.000), inconclusive. On the 2024-12-22 report, 40 of 113 JOB queries are decided and always keeping is correct on 38 of 40.

## Other measures from the sealed primary

Each has its own 95% cluster interval (10,000 resamples, sealed labels).

| Measure | Queries | Rule correct | Always keep correct | Difference (95% interval) |
|---|---|---|---|---|
| R2 at 1.25 probes per root tuple | 126 | 57 | 96 | -0.310 (-0.465 to -0.143) |
| R2 at 1.75 probes per root tuple | 126 | 38 | 96 | -0.460 (-0.615 to -0.291) |
| R2, JOB only (sealed stream) | 113 | 38 | 91 | -0.469 (-0.635 to -0.294) |
| R2, variants differ by at least 5% in time | 50 | 16 | 47 | -0.620 (-0.796 to -0.419) |
| R1 Section 6.2 reading, same 50 queries | 50 | 6 | 47 | -0.820 (-0.955 to -0.647) |

- Time cost: following R2 instead of always keeping the list makes TTJ slower, always-keep time over R2-choice time 0.963 (0.948 to 0.977); following R1 in the Section 6.2 reading, 0.932 (0.905 to 0.955).
- R2 against R1 (Section 6.2 reading), paired on 126 queries: +0.095 (0.019 to 0.170); 15 queries correct under R2 only, 3 under R1 only.
- The 5% subset is a secondary measure listed in PROTOCOL.md before the seal; it is not a post hoc cut.

## Reproduction of the paper (released-output replay)

- SSB, Table 1: TTJ over hash join (HJ) average 1.15x, maximum 1.7x on Q2.2, minimum 0.8x on Q3.4, all as printed. The 182 and 318 per-element values match after rounding to the reported integers (181.55, 317.61; mean of per-query ratios).
- TPC-H, Table 1: TTJ over HJ 1.09x, maximum 1.9x on Q9, minimum 1.0x on Q7, as printed. TTJ over Yannakakis (YA): 1.38x average (paper 1.40x), maximum 3.7x, minimum 0.7x.
- Theorem 4.10 (TTJ never makes more hash probes than HJ on the same plan), counted with totalIntermediateResultsProducedWithoutNULL, which the authors' code asserts equals the hash probe count for TTJ and HJ: TTJ made more probes than HJ on 0 of 113 JOB, 0 of 13 TPC-H and 0 of 13 SSB queries. TTJ without the list also made more probes than HJ on none of the 126 JOB and TPC-H queries. This is the theorem's own prediction checked on released counters, not new evidence for it.
- JOB, Table 1: the 2024-12-22 report gives the printed row exactly (1.11x, 12.6x on 16b, 0.9x on 11b). The 2025-02-23 report that the authors' plotting constants name, used by the sealed primary, gives 1.12x, 13.0x on 16b and 1.0x; these three did not match.

## What failed

- The sealed primary target (R2 better than the better constant) failed in the negative direction on the sealed labels; on the Table 1 report it is inconclusive.
- R2 separated all 13 SSB queries in sample (13 of 13, with its cut point chosen on those queries); out of sample it fell to 47 of 126.
- The JOB Table 1 replay from the plotting-constant report missed on three values (above).
- SSB TTJ over YA missed: average 3.12x against 3.16x and maximum 7.8x against 7.9x. TTJ within 10% of the fastest of the three algorithms on 9 of 13 SSB queries against the paper's 10.
- The first clean rerun did not match in 2 development-slice files, 33 differences in all: power-check.json (its development block was first computed with pre-seal code, which scored R1 at 7 of 13 on SSB, and the rerun under the sealed code scores R2 at 13 of 13) and baseline-ssb.json (its 13 per-query rows gain a field m; every value present in the first run matched). The primary output matched exactly. Disposition: results/rerun-disposition.json.
- AMENDMENT-2 (fresh paired timings on this laptop) was not sealed or run (Unrun below).

## Reconciliations

- SSB counts: the list helps on 6 of 13 queries and hurts on 7. R1 at 250 in the Section 6.2 reading is correct on 7 of 13, the same count as always omitting the list; always keeping is correct on 6.
- Clean rerun: the differences sit in 2 files, not 3.
- rkRelationSize, the root size R2 divides by, is SELECT COUNT(*) of the table the root scan reads. Predicated JOB relations are per-query tables (for example imdb.q1a_movie_companies), so it is the size after predicates; it varies across queries in 19 of 33 JOB templates.
- Two JOB-only intervals for R2 appear above: -0.635 to -0.294 (sealed stream 20261216) and -0.629 to -0.294 (AMENDMENT-1 stream 20261220). Same point estimate, different resampling streams.
- The pooled table above uses the AMENDMENT-1 stream 20261220, so R2 reads -0.550 to -0.213 and the Section 6.2 reading -0.648 to -0.306; the sealed stream 20261216 gives -0.549 to -0.214 (C2) and -0.647 to -0.305 (C3). Same point estimates, different resampling streams.

## Errata

- BASELINE_FIDELITY.md says a threshold at 250 "picks the faster variant on 7 of 13 queries, the same as always keeping the list". The count is right; the comparison is wrong. Always keeping is correct on 6 of 13; 7 of 13 is always omitting.
- The first FINDINGS.md said the 182 and 318 values "reproduce exactly" and that 250 was "the paper's own tipping point". They match after rounding (181.55, 317.61), and 250 is this study's midpoint.
- The first FINDINGS.md called the R2 verdict conclusive without condition. It is conclusive on the sealed reports' labels and on 8 of 9 usable JOB runs, and inconclusive on the 2024-12-22 run.
- The first FINDINGS.md said a threshold fitted on SSB "does not carry over to benchmarks where it usually helps" and that "the gap comes from the setting". The per-benchmark counts above replace the first sentence (the list helps on 91 of 113 JOB and 5 of 13 TPC-H queries). The second is withdrawn: a matching SSB replay does not show where the gap comes from.
- The first FINDINGS.md said a "more seeds than the paper" bar did not apply. The 9 usable released JOB runs are the relevant replicates, and the report sweep scores them. No fresh model or timing run was made, so that bar item is not met by fresh runs.
- Resampling streams 20261216, 20261217, 20261220 and 42422026 are bootstrap streams, not model seeds.

## Validation

- Sealed primary: a second implementation (validate/validate_primary.py, standard library only, no import from the analysis code) passed 132 of 132 checks and rejected 20 of 20 planted corruptions; a clean rerun matched the primary output on every key except the timestamp.
- AMENDMENT-1: a second implementation (validate/validate_amendment1.py, standard library only, written from AMENDMENT-1.md, PROTOCOL.md and the raw files) recomputed every rule, stratum, report, JMH match and reconciliation, and ran its own cluster bootstrap (10,000 index draws, resampling stream 42422026). It passed 2,522 of 2,522 checks, every interval within its stated tolerance and every verdict band in agreement, and rejected 20 of 20 planted corruptions (results/amendment-1-validation.json, corruption_tests). A clean rerun in a fresh environment built from environment/uv.lock with no package cache, outside environment/, matched every key of the sealed primary and AMENDMENT-1 except computed_at (results/amendment-1-rerun.json), and the second implementation passed on the rerun output.
- validate/check_claims.py re-reads every display value in claims.json from its JSON pointers (24 claims, 159 values, 0 problems).

## Limits

- All timings are the authors', from one AMD Ryzen 9 5900X core. Whether the faster variant per query would be the same on other hardware is not tested. Between the sealed JOB report and the 2024-12-22 report the faster variant differs on 21 of 113 queries, so labels move between runs on the same machine.
- R2 is given its true feature value and a cut point tuned on SSB. A real optimizer would estimate both, so R2's scores are an upper bound for that rule.
- The intervals cover template resampling only; they do not include JMH or run-to-run noise. The report sweep and the JMH check address those, descriptively and on smaller decided sets.
- TPC-H contributes 13 clusters and JOB 33; the pooled result is carried by JOB, and every TPC-H comparison is inconclusive.
- The 2024-12-22 report pairs variants timed in different runs.
- The study scores the rule on the hash-join plans the authors released; other plans or optimizers were not tested.
- The version of record PDF could not be downloaded (ACM bot check); the reading used the arXiv version 2403.01631v4 and the first author's posted TODS revision manuscript.

## Unrun

- AMENDMENT-2, fresh paired TTJ timings with and without the list on this laptop. The engine built at 4b82d93 through prt heavy (results/engine-build.json: Corretto 17, Maven 3.9.9; attempt 4 BUILD SUCCESS in 57 s with two build-only changes, redisson 3.17.7 added and checkstyle skipped; diff in results/logs/engine-build-patch.diff). Not run because the TPC-H SF1 and IMDB DuckDB 0.7.0 databases are not on the laptop, the variants need source edits (@Param joinOperator and db.url), each JMH fork asks for -Xmx30G, and 126 queries x 2 variants x 5 forks needs at least 5.6 machine hours alone. The exact commands, in order, are in results/amendment-2-unrun.json, starting with reading setup-tpch.sh, tpch/duckdb-setup.sh and setup-imdb.sh, then, after AMENDMENT-2.md and its runner are written, dry-run and sealed: `cd <workspace>/toolkit && PRT_HEAVY_GB=32 python3 -m prt heavy -- sh -c 'cd ./scripts && ../.venv/bin/python run_amendment2.py --out ./results/amendment-2'` (runner not yet written).
- Fresh SF1 counter rerun with the built engine (needs the same databases).
- Version of record PDF: https://dl.acm.org/doi/pdf/10.1145/3774325, needs a manual browser download to cache/papers/acm-10.1145-3774325/tods-vor.pdf.
- The Section 8 probe-failure cost signal (idea 2 in IDEAS.md).
