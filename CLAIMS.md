# CLAIMS

Every sentence and number planned for the site or the email, with its evidence label and the JSON pointers it is read from. claims.json holds the same claims with display values; validate/check_claims.py re-reads every display value from its pointers.

## C1

On 126 held-out JOB and TPC-H queries, always keeping the no-good list picked the faster TTJ variant on 96 (76.2%), using the timings of the released perf report the sealed protocol names for each benchmark.

- Label: released-output replay; clean rerun; separately implemented local validation
- Evidence: results/primary/primary.json#/primary/acc_const, results/primary/primary.json#/primary/n_queries, results/primary/primary.json#/primary/share_helps, results/amendment-1/amendment-1.json#/primary_report/pooled/always_keep_correct
- Display values: 126, 96, 76.2%

## C2

A probes-saved-per-root-tuple rule (R2), with its 1.5 cut point tuned on the 13 SSB queries and given each query's true probe counts (a best-case bound for an optimizer), picked it on 47 of 126 (37.3%): -0.389 against always keeping the list, 95% cluster interval -0.549 to -0.214 (46 clusters, 10,000 resamples), on those reports' labels.

- Label: released-output replay; clean rerun; separately implemented local validation
- Evidence: results/primary/primary.json#/primary/acc_rule, results/primary/primary.json#/primary/delta, results/primary/primary.json#/primary/ci95, results/primary/primary.json#/primary/n_clusters, results/primary/primary.json#/primary/n_queries, results/amendment-1/amendment-1.json#/primary_report/pooled/rules/R2, results/amendment-1/amendment-1.json#/n_boot, results/amendment-1/amendment-1.json#/reconciliation/ssb/n
- Display values: 1.5, 13, 47, 126, 37.3%, -0.389, -0.549, -0.214, 46, 10,000

## C3

Read the way the Section 6.2 sentence of arXiv 2403.01631v4 implies (a sentence the TODS revision manuscript drops; keep the list when each element removes at least 250 intermediate tuples, 250 being this study's midpoint of the paper's 182 and 318), the Section 6.1 tipping point picked it on 35 of 126 (27.8%): -0.484, 95% interval -0.647 to -0.305, identical at 182 and 318.

- Label: released-output replay; clean rerun; separately implemented local validation
- Evidence: results/primary/primary.json#/secondary/R1_all/acc_rule, results/primary/primary.json#/secondary/R1_all/delta, results/primary/primary.json#/secondary/R1_all/ci95, results/primary/primary.json#/secondary/R1_tau_182/delta, results/primary/primary.json#/secondary/R1_tau_318/delta, results/amendment-1/amendment-1.json#/primary_report/pooled/rules/R1_D1_250_fwd, results/baseline/baseline-ssb.json#/B3_per_element_reduction/D1_D2/slow_mean_of_ratios, results/baseline/baseline-ssb.json#/B3_per_element_reduction/D1_D2/fast_mean_of_ratios
- Display values: 6.2, 250, 182, 318, 6.1, 35, 126, 27.8%, -0.484, -0.647, -0.305

## C4

Always keeping the list is within 0.42% of an oracle that picks the faster variant for each query (geometric-mean time ratio 1.0042, 95% interval 1.0021 to 1.0067), on the sealed reports' labels.

- Label: released-output replay; clean rerun; separately implemented local validation
- Evidence: results/primary/primary.json#/secondary/time_R2/on_over_oracle, results/primary/primary.json#/secondary/time_R2/on_over_oracle_ci95, results/amendment-1/amendment-1.json#/primary_report/pooled/oracle_gap
- Display values: 0.42%, 1.0042, 1.0021, 1.0067

## C5

From the released outputs, SSB Table 1 (TTJ over hash join 1.15x on average, 1.7x on Q2.2, 0.8x on Q3.4) is reproduced as printed, and the 182 and 318 per-element values match after rounding to the reported integers (181.55, 317.61).

- Label: released-output replay
- Evidence: results/baseline/baseline-ssb.json#/B1_ttj_over_hj, results/baseline/baseline-ssb.json#/B3_per_element_reduction/D1_D2/slow_mean_of_ratios, results/baseline/baseline-ssb.json#/B3_per_element_reduction/D1_D2/fast_mean_of_ratios
- Display values: 1.15x, 1.7x, 2.2, 0.8x, 3.4, 182, 318, 181.55, 317.61

## C6

Counted with totalIntermediateResultsProducedWithoutNULL, which the authors' code asserts equals the hash probe count for TTJ and hash join, TTJ made more probes than hash join on 0 of 113 JOB, 0 of 13 TPC-H and 0 of 13 SSB queries, as Theorem 4.10 predicts.

- Label: released-output replay
- Evidence: results/primary/primary.json#/secondary/per_benchmark/job/zero_overhead_ttj, results/primary/primary.json#/secondary/per_benchmark/tpch/zero_overhead_ttj, results/baseline/baseline-ssb.json#/B4_zero_overhead
- Display values: 0, 113, 13, 4.10

## C7

On SSB the list makes TTJ faster on 6 of 13 queries and slower on 7; on JOB it is faster on 91 of 113 and on TPC-H on 5 of 13.

- Label: released-output replay; AMENDMENT-1 reconciliation
- Evidence: results/amendment-1/amendment-1.json#/reconciliation/ssb/list_helps, results/amendment-1/amendment-1.json#/reconciliation/ssb/list_hurts, results/amendment-1/amendment-1.json#/primary_report/job/always_keep_correct, results/amendment-1/amendment-1.json#/primary_report/tpch/always_keep_correct, results/amendment-1/amendment-1.json#/primary_report/job/n, results/amendment-1/amendment-1.json#/reconciliation/ssb/n
- Display values: 6, 13, 7, 91, 113, 5

## C8

Following R2 instead of always keeping the list makes TTJ slower: time ratio 0.963 (95% interval 0.948 to 0.977); for the Section 6.2 reading of the tipping point (arXiv 2403.01631v4), 0.932 (0.905 to 0.955).

- Label: released-output replay; clean rerun; separately implemented local validation
- Evidence: results/primary/primary.json#/secondary/time_R2/on_over_rule, results/primary/primary.json#/secondary/time_R2/on_over_rule_ci95, results/primary/primary.json#/secondary/time_R1/on_over_rule, results/primary/primary.json#/secondary/time_R1/on_over_rule_ci95
- Display values: 0.963, 0.948, 0.977, 6.2, 0.932, 0.905, 0.955

## C9

On the 50 queries whose two variants differ by at least 5% in time, always keeping the list is correct on 47 (94%), R2 on 16 (-0.620, 95% interval -0.796 to -0.419).

- Label: released-output replay; clean rerun; separately implemented local validation
- Evidence: results/primary/primary.json#/secondary/R2_material
- Display values: 50, 5%, 47, 94%, 16, -0.620, -0.796, -0.419

## C10

Paired on the same 126 queries, R2 beat the Section 6.2 reading of the tipping point (arXiv 2403.01631v4) by 0.095 (95% interval 0.019 to 0.170), with 15 queries correct under R2 only and 3 under the tipping point only.

- Label: released-output replay; clean rerun; separately implemented local validation
- Evidence: results/primary/primary.json#/secondary/R2_vs_R1
- Display values: 126, 6.2, 0.095, 0.019, 0.170, 15, 3

## C11

In sample on the 13 SSB queries it was tuned on, R2 picked the faster variant on 13 of 13; the 250 threshold in the Section 6.2 direction (arXiv 2403.01631v4) on 7 of 13, the same count as always omitting the list (always keeping it is correct on 6).

- Label: released-output replay; AMENDMENT-1 reconciliation
- Evidence: results/baseline/design-check-ssb.json#/R2_all/acc_rule, results/baseline/design-check-ssb.json#/R1_all/acc_rule, results/amendment-1/amendment-1.json#/reconciliation/ssb/R1_D1_250_fwd_correct, results/amendment-1/amendment-1.json#/reconciliation/ssb/always_omit_correct, results/amendment-1/amendment-1.json#/reconciliation/ssb/always_keep_correct, results/amendment-1/amendment-1.json#/reconciliation/ssb/n
- Display values: 13, 250, 6.2, 7, 6

## C12

The 2024-12-22 released JOB run gives the printed Table 1 JOB row (1.11x, 12.6x on 16b, 0.9x on 11b); under the 9 usable released JOB runs, always keeping the list is correct on 74 to 113 of 113 queries and R2 on 16 to 55.

- Label: authored diagnostic; AMENDMENT-1 report sweep
- Evidence: results/diagnostics/job-alt-report.json#/reports, results/amendment-1/amendment-1.json#/report_sweep/n_usable, results/amendment-1/amendment-1.json#/report_sweep/summary/job/always_keep_correct, results/amendment-1/amendment-1.json#/report_sweep/summary/job/R2.n_correct
- Display values: 2024-12-22, 1.11x, 12.6x, 16b, 0.9x, 11b, 9, 74, 113, 16, 55

## C13

A second implementation of the sealed primary passed 132 of 132 checks and rejected 20 of 20 planted corruptions; a clean rerun matched the primary output on every key except the timestamp.

- Label: separately implemented local validation; clean rerun
- Evidence: results/primary-validation.json#/n_checks, results/primary-validation.json#/n_failed, results/primary-validation.json#/corruption_tests, results/rerun-clean-validation.json#/passed, results/rerun.json#/differences
- Display values: 132, 20

## C14

The first clean rerun did not match in 2 development-slice files, 33 differences in all: the power-check development block (computed first with pre-seal code) and 13 SSB baseline rows that gain one field.

- Label: clean rerun; AMENDMENT-1 reconciliation
- Evidence: results/rerun.json#/differences, results/rerun-disposition.json#/cause, results/amendment-1/amendment-1.json#/reconciliation/rerun_differences/n, results/amendment-1/amendment-1.json#/reconciliation/rerun_differences/files
- Display values: 2, 33, 13

## C15

Under the other reading of the Section 6.1 sentence (keep the list when each element removes fewer tuples than the threshold), the tipping point picked the faster variant on 93 of 126, a tie with always keeping the list: -0.024, 95% interval -0.088 to 0.033 (tie margin 0.15), identical at 182, 250 and 318.

- Label: AMENDMENT-1, post hoc, released-output replay; clean rerun; separately implemented local validation
- Evidence: results/amendment-1/amendment-1.json#/primary_report/pooled/rules/R1_D1_250_rev, results/amendment-1/amendment-1.json#/primary_report/pooled/rules/R1_D1_182_rev/n_correct, results/amendment-1/amendment-1.json#/primary_report/pooled/rules/R1_D1_318_rev/n_correct, results/amendment-1/amendment-1.json#/margin, results/baseline/baseline-ssb.json#/B3_per_element_reduction/D1_D2/slow_mean_of_ratios, results/baseline/baseline-ssb.json#/B3_per_element_reduction/D1_D2/fast_mean_of_ratios
- Display values: 6.1, 93, 126, -0.024, -0.088, 0.033, 0.15, 182, 250, 318

## C16

The verdicts do not depend on the feature definition: counting intermediate tuples with NULLs (D3) gives the same 35 and 93 of 126, and measuring the reduction against hash join (D5) gives 36 and 92 of 126.

- Label: AMENDMENT-1, post hoc, released-output replay; clean rerun; separately implemented local validation
- Evidence: results/amendment-1/amendment-1.json#/primary_report/pooled/rules/R1_D3_250_fwd/n_correct, results/amendment-1/amendment-1.json#/primary_report/pooled/rules/R1_D3_250_rev/n_correct, results/amendment-1/amendment-1.json#/primary_report/pooled/rules/R1_D5_250_fwd, results/amendment-1/amendment-1.json#/primary_report/pooled/rules/R1_D5_250_rev
- Display values: 35, 93, 126, 36, 92

## C17

Scored on each of the 9 usable released JOB runs, R2 was worse than always keeping the list on 8 and inconclusive on 1; the Section 6.2 reading of the tipping point (arXiv 2403.01631v4) was worse on 9 of 9; the other reading was worse on 6 and tied on 3.

- Label: AMENDMENT-1, post hoc, released-output replay; clean rerun; separately implemented local validation
- Evidence: results/amendment-1/amendment-1.json#/report_sweep/n_usable, results/amendment-1/amendment-1.json#/report_sweep/summary/job/R2.verdict_vs_always_keep, results/amendment-1/amendment-1.json#/report_sweep/summary/job/R1_D1_250_fwd.verdict_vs_always_keep, results/amendment-1/amendment-1.json#/report_sweep/summary/job/R1_D1_250_rev.verdict_vs_always_keep
- Display values: 9, 8, 1, 6.2, 6, 3

## C18

On the 2024-12-22 run that matches Table 1, pooled with TPC-H, always keeping the list was correct on 79 of 126; R2 on 64 (-0.119, 95% interval -0.286 to 0.046, inconclusive); the Section 6.2 reading (arXiv 2403.01631v4) on 50 (-0.230, -0.393 to -0.064); the other reading on 78 (a tie).

- Label: AMENDMENT-1, post hoc, released-output replay; clean rerun; separately implemented local validation
- Evidence: results/amendment-1/amendment-1.json#/report_sweep/reports/7/file, results/amendment-1/amendment-1.json#/report_sweep/reports/7/is_table1_match, results/amendment-1/amendment-1.json#/report_sweep/reports/7/pooled_with_tpch/always_keep_correct, results/amendment-1/amendment-1.json#/report_sweep/reports/7/pooled_with_tpch/rules/R2, results/amendment-1/amendment-1.json#/report_sweep/reports/7/pooled_with_tpch/rules/R1_D1_250_fwd, results/amendment-1/amendment-1.json#/report_sweep/reports/7/pooled_with_tpch/rules/R1_D1_250_rev/n_correct
- Display values: 2024-12-22, 79, 126, 64, -0.119, -0.286, 0.046, 6.2, 50, -0.230, -0.393, -0.064, 78

## C19

Across the 9 usable released JOB runs, always keeping the list stayed within 0.60% of the per-query oracle on JOB (geometric-mean time ratio 1.0000 to 1.0060; the spread is descriptive).

- Label: AMENDMENT-1, post hoc, released-output replay; clean rerun; separately implemented local validation
- Evidence: results/amendment-1/amendment-1.json#/report_sweep/summary/job/on_over_oracle, results/amendment-1/amendment-1.json#/report_sweep/n_usable
- Display values: 9, 0.60%, 1.0000, 1.0060

## C20

By benchmark, on JOB (113 queries, 33 templates) R2 was worse than always keeping the list, 38 of 113 against 91 (-0.469, 95% interval -0.629 to -0.294); on TPC-H (13 queries) every comparison was inconclusive, for example R2 9 of 13 against 5 (+0.308, -0.231 to 0.769).

- Label: AMENDMENT-1, post hoc, released-output replay; clean rerun; separately implemented local validation
- Evidence: results/amendment-1/amendment-1.json#/primary_report/job/n, results/amendment-1/amendment-1.json#/primary_report/job/n_clusters, results/amendment-1/amendment-1.json#/primary_report/job/rules/R2, results/amendment-1/amendment-1.json#/primary_report/tpch/rules/R2, results/amendment-1/amendment-1.json#/primary_report/tpch/n
- Display values: 113, 33, 38, 91, -0.469, -0.629, -0.294, 13, 9, 5, +0.308, -0.231, 0.769

## C21

Counting a query only when the two variants' JMH error bars do not overlap leaves 45 of 113 JOB and 3 of 13 TPC-H queries; the list is faster on 47 of these 48, R2 picks the faster variant on 14 of 48 (-0.688, 95% interval -0.837 to -0.511) and the other reading of the tipping point on 44 of 48 (inconclusive).

- Label: AMENDMENT-1, post hoc, released-output replay; clean rerun; separately implemented local validation
- Evidence: results/amendment-1/amendment-1.json#/jmh_non_overlap/primary_reports/counts, results/amendment-1/amendment-1.json#/jmh_non_overlap/primary_reports/strata/pooled/always_keep_correct, results/amendment-1/amendment-1.json#/jmh_non_overlap/primary_reports/strata/pooled/rules/R2, results/amendment-1/amendment-1.json#/jmh_non_overlap/primary_reports/strata/pooled/rules/R1_D1_250_rev
- Display values: 45, 113, 3, 13, 47, 48, 14, -0.688, -0.837, -0.511, 44

## C22

The root size that R2 divides by is the row count of each query's own predicate-filtered table, so it is measured after predicates; it varies across queries in 19 of 33 JOB templates.

- Label: AMENDMENT-1 reconciliation (source trace)
- Evidence: results/amendment-1/amendment-1.json#/reconciliation/rkRelationSize
- Display values: 19, 33

## C23

A second implementation of AMENDMENT-1, with its own cluster bootstrap, passed 2,522 of 2,522 checks and rejected 20 of 20 planted corruptions; a clean rerun in a fresh environment matched every key except the timestamp.

- Label: separately implemented local validation; clean rerun
- Evidence: results/amendment-1-validation.json#/n_checks, results/amendment-1-validation.json#/n_failed, results/amendment-1-validation.json#/corruption_tests, results/amendment-1-rerun.json#/matched, results/amendment-1-rerun.json#/n_differences
- Display values: 2,522, 20

## C24

The authors' Java engine at commit 4b82d93 built on this laptop with two build-only changes; fresh paired timings (AMENDMENT-2) were not run, because the TPC-H and IMDB databases are not on the laptop and the run needs at least 5.6 machine hours alone.

- Label: environment build, not a result; unrun
- Evidence: results/engine-build.json#/engine_commit, results/engine-build.json#/deviations_from_release, results/amendment-2-unrun.json#/why_unrun
- Display values: 4b82d93, 2, 5.6

## Notes

- C1 to C4 and C8 to C10 use the labels of the sealed perf reports (JOB 2025-02-23, TPC-H 2025-02-24); their intervals are conditional on those labels and cover template resampling only. C17 to C21 are the checks against other released runs and JMH noise.
- C2's interval (-0.549 to -0.214) is the sealed primary; AMENDMENT-1 recomputes the same difference with resampling stream 20261220 as -0.550 to -0.213. C20's JOB interval (-0.629 to -0.294) is from AMENDMENT-1; the sealed JOB-only secondary gives -0.635 to -0.294 with its own stream. Both are reported where they are used.
- C12's Table 1 match is an authored diagnostic run after the sealed primary, unsealed and descriptive. Its 9-report counts are recomputed inside AMENDMENT-1.
- C14 records the first clean rerun's non-match; no claim depending on the power-check development block or on baseline-ssb.json per-query rows is labelled fresh reproduced. C5 and C6 read baseline-ssb.json fields whose values matched in the rerun.
- 250 is this study's midpoint of 182 and 318, never a value the paper states.
