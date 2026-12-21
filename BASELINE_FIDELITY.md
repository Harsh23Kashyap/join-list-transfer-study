# BASELINE_FIDELITY

Baseline: released-output replay of the paper's SSB results from the authors' released timings and counters (repository commit 4b82d93). SSB is the development slice: the paper derived its no-good list tipping point on SSB, so the held-out evaluation cohort (JOB and TPC-H) stays unscored until the protocol is sealed. Sections Reported, Ours and Tolerance were written on 2026-12-16 before the baseline script ran.

## Reported

From the TODS revision manuscript (December 2025, sha256 5030ed86...), Section 6.1 and Table 1:

- B1. Table 1, TTJ over hash join (HJ), SSB: average 1.15x, maximum 1.7x (Q2.2), minimum 0.8x (Q3.4).
- B2. Table 1, TTJ over Yannakakis's algorithm (YA), SSB: average 3.16x, maximum 7.9x (Q2.2), minimum 1x (Q3.4).
- B3. Text after Figure 7: "for the slower queries [Q1.2, Q3.4, Q4.1, Q4.3], each element in the no-good list, on average, reduces the intermediate result size by 182. For the faster queries [Q2.1, Q2.2, Q2.3, Q3.1, Q3.2, Q3.3] the average is 318."
- B4. Figure 7a: every point on or below the diagonal (TTJ makes at most as many hash probes as HJ); "a small number" on the diagonal.
- B5. Text: "Of 13 SSB queries evaluated TTJ is the fastest algorithm on 6, and, plus or minus, within 10% margin of the best algorithm on 10 queries."

## Ours

- Data: the released perf report that scripts/plot/constants.py names as the SSB Table 1 source (SSB_SQLITE_ORDERING_RESULTS_INTROW_ON) and the released aggregate statistics under results/others/simple-cost-model-with-predicates/hj_ordering_hj/ssb/. Nothing is re-executed; timings were measured by the authors on their machine (one core of an AMD Ryzen 9 5900X).
- TTJ is the released variant TTJHP, the one the authors' Figure 7 script plots as TTJ^OPT; HJ is HASH_JOIN; YA is Yannakakis1Pass.
- Table 1 statistics follow scripts/tods/ssb_perf.py: per-query speed-up rounded to one decimal, then geometric mean, maximum and minimum.
- B3 has no released script. The definitions tried, fixed now: D1 mean over the group of per-query (IR_NO_NG minus IR_TTJ) divided by no-good list size, with IR = totalIntermediateResultsProducedWithoutNULL; D2 the same quantity as a ratio of group sums; D3 and D4 as D1 and D2 with totalIntermediateResultsProduced; D5 and D6 as D1 and D2 with HJ in place of TTJ without the no-good list (IR_HJ minus IR_TTJ).
- B5 compares TTJHP, HJ and YA, the three algorithms in Table 1; "within 10%" is read as TTJ time at most 1.10 times the fastest of the three.
- The development slice values were partly displayed before this file was written: the raw SSB perf report rows were printed while locating the files (no speed-ups computed), and the earlier reading stage summed SSB probe counts (TTJ above HJ on 0 of 13). Recorded in results/exposure-ledger.md.

## Tolerance

- B1, B2: every reported value matches to the printed precision (two decimals for the average, one for maximum and minimum) and the same maximum and minimum queries.
- B3: at least one of D1 to D6 gives 182 and 318 after rounding to the nearest integer. If one does, that definition becomes the rule feature in PROTOCOL.md; if none does, the closest definition is reported with its gap and the protocol uses D1 with the discrepancy stated.
- B4: exact counts; 0 of 13 above the diagonal.
- B5: 6 of 13 and 10 of 13 exactly.
- Any miss is reported as a discrepancy with the computed value, never adjusted.

## Verdict

Run 2026-12-16 with scripts/run_baseline.py (output results/baseline/baseline-ssb.json, log results/logs/baseline-ssb.log). Evidence label: released-output replay.

- B1, TTJ over HJ on SSB: average 1.152 (reported 1.15), maximum 1.7 on Q2.2, minimum 0.8 on Q3.4. Within tolerance, exact.
- B2, TTJ over YA on SSB: average 3.122 (reported 3.16), maximum 7.8 on Q2.2 (reported 7.9), minimum 1.0 on Q3.4. Outside tolerance on the average (gap 0.04) and the maximum (YA over TTJ on Q2.2 is 7.829, which rounds to 7.8). The released perf report may not be the YA run Table 1 used; the README lists several merged SSB runs, one of them a YA rerun. Recorded as a discrepancy; YA does not enter the primary endpoint.
- B3, intermediate-result reduction per no-good element: definition D1 (mean of per-query ratios, reduction measured against TTJ without the no-good list) gives 181.55 for the slower group and 317.61 for the faster group, which round to the reported 182 and 318. Within tolerance, exact. On SSB, D3 and D5 give the same values (the two intermediate-result counters and the HJ and no-list counts agree there). Ratio-of-sums definitions give 131.0 and 106.5 and are rejected.
- B4, zero overhead on SSB: TTJ below HJ on 13 of 13 queries, equal on 0, above on 0. Within tolerance.
- B5: TTJ fastest of the three algorithms on 6 of 13 (matches); within 10% of the fastest on 9 of 13 under the reading fixed above (reported 10). Q1.2 is 10.8% slower than the fastest, which the paper's "plus or minus" wording may include. Recorded as a discrepancy of one query in a descriptive sentence.

Overall: the numbers the primary endpoint depends on (B1 and B3, the TTJ and no-good list counters and timings) reproduce exactly. Two descriptive numbers (B2 average and maximum, B5) miss by small amounts and are reported as they are.

### Development-slice finding that changed the design

The group means in B3 reproduce, but the per-query values do not support a single tipping point. On SSB the per-element reduction is about 58 to 61 for Q2.1, Q2.2 and Q2.3, where the no-good list cuts TTJ's time by 39.8% to 42.1%, and 250 to 271 for Q4.3 and Q3.4, where the list adds 15.8% to 18.3%. A threshold at 250 (the midpoint of 182 and 318) picks the faster variant on 7 of 13 queries, the same as always keeping the list; the best threshold anywhere in 182 to 318 gets 9 of 13, and the best threshold at any value in either direction gets 10 of 13 (results/baseline/design-check-ssb.json). Probes saved per root tuple (the no-good list's avoided hash probes divided by the root relation size) separates all 13: at least 1.909 on the 6 queries where the list helps, at most 1.208 on the 7 where it hurts. This is in sample, with the cut point 1.5 chosen on these 13 queries, so it is a hypothesis for the held-out cohort, not a result.
