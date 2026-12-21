# Exposure ledger

What of the evaluation data was seen before the protocol seal. Evaluation cohort: JOB (113 queries) and TPC-H (13 paper queries). Development slice: SSB (13 queries).

| Date | Stage | What was seen | Cohort part |
|---|---|---|---|
| 2026-12-16 | Reading | Summed probe counts HJ vs TTJ per benchmark; TTJ above HJ on 0 of 142 query classes; TTJ equal to HJ on 4 of 16 TPC-H, 0 of 113 JOB classes | JOB, TPC-H counters (zero-overhead check only, which is a theorem, not the endpoint) |
| 2026-12-16 | Reading | Query3W counts: HJ 3,393,107, TTJ 925,019, TTJ without no-good list 3,317,938 | TPC-H Q3 counters |
| 2026-12-16 | Analyst | TPC-H TTJHP and HJ statistic rows for Query3W, Query7aW, Query7bW printed while reading the CSV layout, including no-good list sizes 818,338, 0 and 0; from these, Q3's per-element reduction (about 2.9) is computable | TPC-H Q3 and Q7 features; no TPC-H or JOB timings |
| 2026-12-16 | Analyst | Column headers of the JOB and TPC-H perf reports (query names only) | none (names only) |
| 2026-12-16 | Analyst | Raw SSB perf report rows (all algorithms) | development slice |

No JOB or TPC-H timing value and no JOB counter value for the no-good list variants was opened before the seal.

After the seal:

| Date | Stage | What was seen | Cohort part |
|---|---|---|---|
| 2026-12-16 02:51 +0530 | Experimenter | Sealed run of scripts/run_primary.py read all JOB and TPC-H timings and no-good list counters | full cohort, after the seal |
| 2026-12-16 05:05 to 05:12 +0530 | Experimenter (fix round 1) | Before the AMENDMENT-1 seal: JMH JSON scores in the JOB and TPC-H hj_ordering_hj folders, matched to the 2025-02-23, 2024-12-22 and TPC-H perf reports only to find each value's source file (error half-widths not compared with labels); the authors' Java source for rkRelationSize; the arXiv v4 Section 6.1 and 6.2 sentences | full cohort, already exposed |
| 2026-12-16 05:13 +0530 | Experimenter (fix round 1) | Sealed AMENDMENT-1 run (results/amendment-1/amendment-1.json): all nine usable JOB perf reports, JMH error half-widths, SSB counts | full cohort, post hoc |
