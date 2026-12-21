# GAP

## Demonstrated

- Theorem 4.10: for any query and any plan, TreeTracker Join (TTJ) makes at most as many hash lookups as binary hash join (HJ) on the same plan. The proof needs no acyclicity; set semantics, with bag semantics through labeled nulls.
- Linear time for full acyclic queries on plans that reverse a GYO reduction order (Theorem 4.7, Corollary 4.8), and a bound for cyclic queries through tree convolution (Theorem 7.6).
- Empirically, on 139 acyclic queries (JOB 113, TPC-H SF1 13, SSB SF1 13), one Java engine, single-threaded, left-deep plans from SQLite: TTJ is faster than HJ by a geometric mean of 1.11x on JOB, 1.09x on TPC-H and 1.15x on SSB (Table 1); Figure 7a shows no query where TTJ makes more probes than HJ.
- The no-good list (Appendix A) is the TTJ optimization that skips root tuples whose join keys already failed. Section 6.1 says SSB "enables a quantitative assessment that may be used in the future by a query optimizer", reports that each no-good element reduces the intermediate result by 182 on average in the four SSB queries where TTJ runs relatively slower and by 318 in the six where it runs faster, and concludes that a tipping point "falls between 1/182 and 1/318". It also attributes TTJ's worst JOB result (11b, 0.9x) to the no-good list, which "often predictably" adds overhead.

## Reproducible here

- Released per-query timings (JMH means) for HJ, YA, TTJ and four TTJ variants, including TTJ with and without the no-good list, and released per-query counters (intermediate results, hash probes, no-good list size, root relation size) for all 142 query classes, MIT licensed, at repository commit 4b82d93. The authors' plotting scripts name which files feed Table 1 and Figure 7.
- On the SSB development slice this package reproduced Table 1's TTJ-over-HJ row exactly and the 182 and 318 values exactly (BASELINE_FIDELITY.md).
- Not reproducible here within this stage: fresh timings (the paper used one AMD Ryzen 9 5900X core; this laptop is an Apple M4 Pro, and the Java 11 build with Lombok 1.18.22, DuckDB 0.7.0 data files and SF1 generators are not yet set up). Fresh probe counts are hardware independent and could be regenerated later (FEASIBILITY.md).

## Weakness

- The tipping point is derived from two group averages on 13 SSB queries and never tested on any query outside them. On those same 13 queries, the per-query values overlap: Q2.1 to Q2.3, where the list helps most, have the smallest per-element reduction (58 to 61), and Q3.4 and Q4.3, where it hurts, sit at 250 to 271. A single threshold between 182 and 318 picks the faster variant on at most 9 of 13.
- The direction of the stated rule is ambiguous: "Selectivity below the tipping point indicates omitting the no-good list will result in faster query execution" reads, with selectivity as the reciprocal of the per-element reduction, as omitting the list for the faster group.
- The paper names the cost model as future work (Section 6.1, Section 8) and proposes probe failures as its signal, but reports no out-of-sample test of any cost signal.

## Prior work

- Earlier drafts of the same work (VLDB 2024 draft Section 7.1 and Theorem 12; SIGMOD 2024 extended report Appendix B; ICDT 2025 submission Appendix G.3) give a TTJ cost model as a sum of intermediate result sizes split into dangling tuples and result tuples, and state that "a limitation ... is the lack of physical cost coefficients". None of them models the no-good list decision or tests a rule on held-out queries.
- Filter cost decisions in other systems: bitvector-aware optimization and Bloom filter costing in cost-based optimizers (for example the BF-CBO talk at the Ontario DB Day 2025, and PostgreSQL hash join Bloom filter threads, 2018 and 2026) decide when a filter pays off from estimated filter selectivity. These target Bloom filters on hash joins, not TTJ's on-the-fly no-good cache, and the 2026 PostgreSQL thread says "where exactly are the thresholds is not quite clear".
- Robust Predicate Transfer (Zhao et al., the paper's reference [40]) and Yannakakis+ (Chen, Wang et al., https://doi.org/10.1145/3864373) are the semijoin-based comparators; they do not use a no-good list.
- Novelty check details and links are in IDEAS.md.

## Outcomes

- Useful: on the held-out JOB and TPC-H queries, a pre-stated rule picks the faster of TTJ with and without the no-good list more often than the better constant choice, with the 95% cluster bootstrap lower bound above 0. That gives the authors a validated optimizer rule and a mechanism (probes saved per root tuple checked) behind Appendix A's remark that the list pays when a failure would otherwise cost several probes.
- Tie: the interval sits inside plus or minus 0.15; the rule is no better than always keeping the list on these benchmarks, which says the decision matters only on star-schema queries.
- Failure: the interval lies below 0, or the paper's own tipping point does worse than a constant out of sample; either is still a result about the Section 6.1 claim.
- Inconclusive: the interval crosses 0 and the 0.15 margin; the protocol names one sealed amendment that can resolve it.
