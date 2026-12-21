# SELECTION

Checked 2026-12-16. Scope: papers from 2023 on with Daniel P. Miranker (UT Austin) as an author.

How the pool was built: OpenAlex author A5083499808 (Daniel P. Miranker, UT Austin) filtered to publication date 2023-01-01 or later returns 1 work, the TODS paper. The arXiv API query `au:Miranker` returns one record from 2023 on, 2403.01631 (four versions). His homepage lists no other 2023+ paper; its Patents page lists six patents, none with a 2023 or later priority, filing or grant date. The first author's post (zhu45.org, 3 Jan 2026) links every submission draft of the same work. So every candidate below is a version of one line of work: TreeTracker Join (TTJ). That is the whole verified pool; nothing else qualifies.

Authorship check: for each candidate I read the first page of the PDF (or the arXiv metadata) and compared it with the Crossref record of the TODS paper (DOI 10.1145/3774325): Zeyuan Hu (UT Austin, ORCID 0000-0003-3036-2777), Yisu Remy Wang (UCLA, ORCID 0000-0002-6887-9395), Daniel P Miranker (UT Austin, ORCID 0009-0003-8838-2890).

Shared artifact for all candidates: https://github.com/xxks-kkk/treetracker, commit 4b82d9353812fe5612d5fca9111c465fa9b0ca5a (2026-03-14), LICENSE file read: MIT, "Copyright (c) 2021-2025 Zeyuan Hu". Data: TPC-H and SSB at scale factor 1, generated locally (TPC-H dbgen under the TPC EULA, free, no "TPC-H result" claims allowed; SSB via the eyalroz/ssb-dbgen fork); JOB on the IMDb snapshot. The repository also ships released per-query statistics, including hash-probe counts for hash join (HJ), TTJ, TTJ without the no-good list, and Yannakakis's algorithm (YA) on 113 JOB, 13 SSB and 16 TPC-H query classes (`results/others/simple-cost-model-with-predicates/hj_ordering_hj/*/*_aggregagateStatistics.csv`), MIT like the rest of the repository.

Feasibility gate for this laptop (Apple M4 Pro, CPU only for this work, 48 GB, free tools): the engine is Java 11 with Maven, Lombok 1.18.22 and a bundled DuckDB JDBC snapshot. Probe counts are deterministic for a fixed plan and data, so they reproduce exactly on any hardware, and SF1 data fits easily. Risks: Maven is not installed (a prebuilt Apache Maven tarball is free); Lombok 1.18.22 is unlikely to compile under the installed JDK 25, so a prebuilt JDK 17 or 11 tarball may be needed; wall-clock numbers depend on hardware and are not the reproduction target.

## Candidate 1: TreeTracker Join: Simple, Optimal, Fast (TODS 2026), CHOSEN

- Venue and year: ACM Transactions on Database Systems 51(2), Article 12, pages 1 to 26; received 2025-03-08, accepted 2025-10-13, published 2026-03-06 (Crossref).
- Authors: Zeyuan Hu (UT Austin), Yisu Remy Wang (UCLA), Daniel P. Miranker (UT Austin); position 3 of 3. Verified: Crossref, OpenAlex, his homepage News block.
- Open access: version of record https://dl.acm.org/doi/pdf/10.1145/3774325 (CC-BY per OpenAlex and Semantic Scholar). The ACM site returns a bot check to scripts and to a headless browser, so the reading copy is the first author's posted revision manuscript (30 pages, 27 of paper plus a 3-page response letter), dated December 2025 (it contains the TTJ with early probing variant and the RPT and Yannakakis+ comparisons that arXiv v4 lacks). Whether it matches the 26-page version of record line for line is not verified.
- Code: MIT (above). Data: TPC-H and SSB SF1 generated locally; JOB not needed for the chosen component.
- Gate: authorship pass; access pass (author copy; the version of record needs a manual browser download, recorded as unrun); artifact pass (released code and released probe counts); data pass (TPC-H and SSB generators are free); compute fit pass for probe counting at SF1 on one core; scale: the effect under test (probe counts against the theorem) is exact at SF1, the paper's own scale.
- Substance: scientific value 26/30 (a provable zero-overhead guarantee in hash probes against binary hash join, plus linear time on acyclic queries); centrality 25/25 (his current flagship result); headroom 17/20 (the paper defers a cost model and a TTJ-aware optimizer to future work and reports that probe counts do not track run time when hash building dominates); scale invariance 14/15 (probe counts are hardware-free; only timings are not); application and fit 9/10. Total 91/100.

## Candidate 2: arXiv 2403.01631v4, TreeTracker Join: Simple, Optimal, Fast (May 2025)

- Authors: Zeyuan Hu, Remy Wang, Daniel P. Miranker (3/3), affiliations UT Austin, UCLA, UT Austin on page 1. 20 pages, CC-BY (OpenAlex location license).
- URL: https://arxiv.org/abs/2403.01631v4
- Gate: passes like candidate 1. It is the pre-revision text: it matches the 20-page TODS submission and lacks the early-probing variant and the RPT and Yannakakis+ comparisons. His homepage says "The version on arxiv is very different."
- Substance: 84/100 (same core results, superseded by the journal version).

## Candidate 3: arXiv 2403.01631v3, TreeTracker Join: Simple, Optimal, Fast (Oct 2024)

- Authors: Hu, Wang, Miranker (3/3) per arXiv metadata. URL: https://arxiv.org/abs/2403.01631v3
- Gate: passes; superseded by v4 and the journal version. The 7-page CIDR 2025 submission (anonymous, Aug 2024, same title) is the short form of this version; its authorship cannot be verified from the PDF.
- Substance: 80/100.

## Candidate 4: TreeTracker Join: Turning the Tide When a Tuple Fails to Join (arXiv 2403.01631v1 and v2, 2024; SIGMOD 2024 submission)

- Authors: v1 Hu and Miranker (2/2); v2 Hu, Wang, Miranker (3/3) per arXiv metadata; the 21-page extended technical report (Mar 2024) names Hu and Miranker, both UT Austin. The 14-page SIGMOD 2024 submission is anonymous.
- URLs: https://arxiv.org/abs/2403.01631v1, https://arxiv.org/abs/2403.01631v2
- Gate: passes on access and artifact; superseded.
- Substance: 74/100 (no TTJ with early probing, older evaluation).

## Candidate 5: TreeTracker Join: Killing Two Birds With One Stone (VLDB 2024 submission draft, 2 Sept 2023)

- Authors on page 1: Zeyuan Hu (UT Austin), Daniel P. Miranker (UT Austin), Bailu Ding (Microsoft Research); position 2 of 3. Unpublished draft posted by the first author with its reviews.
- URL: https://zhu45.org/posts/2026/Jan/03/from-theory-to-implementation-the-algorithm-design-journey-behind-treetracker-join/vldb2024.pdf
- Gate: authorship pass; not a published paper; superseded.
- Substance: 62/100.

## Candidate 6: Treetracker Join: A Composable Physical Operator that Simultaneously Computes Join and Semijoin (ICDT 2025 submission, Mar 2024)

- Authors: "Anonymous author" on the PDF (32 pages); posted by the first author as one of the TTJ drafts. Authorship cannot be verified from the document itself, so it fails the authorship gate.
- URL: https://zhu45.org/posts/2026/Jan/03/from-theory-to-implementation-the-algorithm-design-journey-behind-treetracker-join/icdt2025.pdf
- Substance: not scored (gate fail).

## Why the winner won

Every candidate is a version of the same work, so the choice is which version to read and reproduce. The study is fixed in advance to the TODS paper, and it passes every gate, so no backup is needed. It is the peer-reviewed version of record, it is the version his homepage points to, and the released repository carries per-query hash-probe counts for every algorithm the paper compares, which allows an exact re-scoring of the probe-count result (the paper's Figure 7 and its zero-overhead theorem) and a fresh local rerun at the paper's own SF1 scale. The primary component (probe counting on TPC-H and SSB at SF1) runs single-threaded on a CPU with free tools and public generators, and it is not a wall-clock timing study.

Chosen paper: TreeTracker Join: Simple, Optimal, Fast (Hu, Wang, Miranker), ACM TODS 51(2), Article 12, 2026, DOI 10.1145/3774325.
