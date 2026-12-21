# IDEAS

## Candidates

1. Held-out test of the no-good list tipping point. The paper derives it from 13 SSB queries; score it, and a mechanism-based alternative, on the 126 JOB and TPC-H queries it never saw. Uses released counters and timings only. Consequence: decides whether the paper's Section 6.1 optimizer guidance holds outside SSB. Chosen.
2. Probe counts as a cost model for the TTJ over HJ speed-up. Across JOB, summed probes fall from 2.05e9 (HJ) to 1.70e8 (TTJ), yet the mean speed-up is 1.11x. Test how much of the per-query speed-up the probe ratio explains, and whether probe failures (the Section 8 proposal) explain more than intermediate result sizes. Released data; weaker decision link because every such model is fitted after the fact. Kept as a secondary descriptive measure.
3. Fresh probe-count rerun at SF1. Build the Java engine, regenerate SSB and TPC-H at SF1 and recount probes for HJ, TTJ and TTJ without the no-good list; probe counts are hardware independent, so an exact match is the target. Strongest reproduction, but needs Java 11 or 17, Maven, DuckDB 0.7.0 and two C data generators, more than this stage's time box. Recorded as unrun with commands; candidate for an amendment.
4. Fresh timing rerun of the no-good list decision on this laptop. Rerun TTJ with and without the list on SSB at SF1 to see whether the per-query winner is stable across hardware (label noise for idea 1). Depends on idea 3's build; one machine against another is not a causal comparison, so it would be descriptive.
5. Plan sensitivity of the zero-overhead gap. Theorem 4.10 fixes the plan; released results include TTJ on its own orderings and on SQLite orderings for JOB. Measure how often the plan choice moves TTJ's probe advantage by more than the algorithm choice. Released data exist only for JOB orderings; mapping the files needs more reading.
6. TTJ with early probing (TTJ epsilon) against RPT across query size. The paper notes "a slight trend of greater speedup for smaller (short-running) queries"; a rank correlation with an interval would test that sentence. Released sheet rpt-sheet7.csv makes it cheap, but the claim is a side remark.

## Novelty check

Searched 2026-12-16 for about 10 minutes (web search; OpenAlex returned HTTP 429). Closest work:

- Hu, Wang, Miranker, TreeTracker Join: Simple, Optimal, Fast, ACM TODS 2026, https://doi.org/10.1145/3774325 (the paper: tipping point stated, not tested out of sample).
- Hu, Miranker, Ding, TreeTracker Join: Killing Two Birds With One Stone (VLDB 2024 submission draft), https://zhu45.org/posts/2026/Jan/03/from-theory-to-implementation-the-algorithm-design-journey-behind-treetracker-join/vldb2024.pdf (sum-of-intermediate-results TTJ cost model, Theorem 12; no physical coefficients; no no-good rule).
- TreeTracker Join: Turning the Tide When a Tuple Fails to Join (SIGMOD 2024 extended report), same folder, sigmod2024-extended.pdf (Appendix B cost model, same form).
- Treetracker Join: A Composable Physical Operator (ICDT 2025 submission), same folder, icdt2025.pdf (Appendix G.3, same form).
- Zhao et al., Robust Predicate Transfer, the paper's reference [40], read through the paper's Section 6.3 description only (Bloom-filter semijoin passes, plan robustness; no no-good list).
- Chen, Wang, Dai, Yi, Li, Lin, Yannakakis+: Practical Acyclic Query Evaluation with Theoretical Guarantees, https://doi.org/10.1145/3864373 (semijoin reduction count, rewriting).
- Wang et al., Instance-Optimal Acyclic Joins: From Theory to Systems, PVLDB 19 tutorial, https://www.vldb.org/pvldb/vol19/p4884-wang.pdf (survey; no no-good decision).
- Bloom filter-aware bottom-up cost-based optimization (BF-CBO), Ontario DB Day 2025 talk, https://ondbd.ca/talk_2025/talk_12.pdf (cost-based filter placement, Bloom filters only).
- PostgreSQL hackers, hashjoins vs. Bloom filters (yet again), 2026-05-30, https://www.postgresql.org/message-id/5cd8c20c-14b5-4b0d-bedc-69bf714e87eb%40vondra.me (threshold for when a filter pays "not quite clear").
- Lookahead Information Passing (LIP), compared against TTJ in the SIGMOD 2024 extended report and present in the released timings (filter ordering for star joins; no per-query enable rule tested there).

None of these tests the TTJ no-good list tipping point, or any per-query rule for enabling the list, on queries outside the ones it was derived from. Not checked: works citing the TODS paper in the ACM Digital Library (blocked by its bot check) and any later work by the authors not posted publicly.

## Chosen hypothesis

Mechanism. A no-good list check costs one membership test per root tuple and saves the hash probes that root tuple would have made before failing. If a failing root tuple would have failed at its first probe, the list trades one probe for one list test and adds the list's insert cost, so it cannot pay; it pays when the avoided failure sits several probe levels deep (Appendix A: "checking the no-good list requires one single probe as opposed to probing into each level that was backjumped over"). The per-element reduction used by the paper's tipping point measures intermediate tuples saved per distinct failing key, which mixes key multiplicity with depth, so it should not separate the two cases.

Hypothesis. On held-out JOB and TPC-H queries, the rule R2 "keep the no-good list when it avoids at least 1.5 hash probes per root tuple" picks the faster of TTJ with and without the list more often than the better constant choice (always keep or always omit), while the paper's rule R1 "keep it when each element removes at least 250 intermediate tuples" does not.

Outcomes that can be told apart:

- R2 above the better constant (cluster bootstrap 95% lower bound above 0) and R1 not: mechanism supported out of sample; the paper's tipping point does not transfer.
- Both above the constant: the paper's rule transfers too; R2 against R1 on the same queries says which is better.
- R2 tied with the constant within 0.15: on JOB and TPC-H the decision barely matters or the counters do not carry it; the time-ratio secondary measure says how much is at stake.
- R2 below the constant: the SSB mechanism does not generalize; reported as a failure of the chosen hypothesis.
