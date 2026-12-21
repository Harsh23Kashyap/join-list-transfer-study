# SOURCES

All accessed 2026-12-16. Downloads are stored in the shared cache, not in this package.

## Paper

| Source | Version or hash | License | Used for |
|---|---|---|---|
| Hu, Wang, Miranker. TreeTracker Join: Simple, Optimal, Fast. ACM TODS 51(2), Article 12, 2026. https://doi.org/10.1145/3774325 | Version of record, 26 pages (Crossref) | CC-BY (OpenAlex, Semantic Scholar) | Citation; not fetched (ACM bot check blocks scripts and a headless browser) |
| TODS revision manuscript posted by the first author: https://zhu45.org/posts/2026/Jan/03/from-theory-to-implementation-the-algorithm-design-journey-behind-treetracker-join/TODS-revision.pdf | December 2025, 30 pages, sha256 5030ed860450c6d2c6ae3b4033a2ee4162a46c3e6fdc79d8933cf67e0fa3ec03 | Author posting of a CC-BY work | Full reading copy (every page and figure) |
| TODS initial submission posted by the first author: same folder, TODS.pdf | 20 pages, sha256 6501b34c0e6aec9b068ecc99b20ab8b73696f4f3d54929e6ae1d333b02e6e8ab | Author posting | Comparison with the revision |
| arXiv 2403.01631v4: https://arxiv.org/abs/2403.01631v4 | 15 May 2025, 20 pages, PDF sha256 90511a2385ef067fc8b687c4b64125eebf3c33b4051aacdadfecec8e1a4a7520; source bundle sha256 1376ba728270446eff4dafe7439587916ff27552cb490c5fe322cfd33a3d5347 | CC-BY | Version history (v1 to v4 titles and authors) and comparison |
| Crossref record for 10.1145/3774325: https://api.crossref.org/works/10.1145/3774325 | fetched 2026-12-16 | metadata | Authors, affiliations, ORCIDs, received, accepted and published dates, pages |
| OpenAlex author A5083499808 and work records: https://api.openalex.org/works?filter=author.id:A5083499808,from_publication_date:2023-01-01 | fetched 2026-12-16 | CC0 metadata | Candidate pool from 2023 on, open-access locations |
| arXiv API, query au:Miranker: https://export.arxiv.org/api/query?search_query=au:Miranker | fetched 2026-12-16 | metadata | Candidate pool |
| Earlier drafts posted by the first author (vldb2024.pdf, sigmod2024.pdf, sigmod2024-extended.pdf, icdt2025.pdf, cidr2025.pdf) in the same zhu45.org folder | first pages read; sha256 values in the shared cache | Author postings | Candidate list and authorship check |

## Code and data

| Source | Version | License | Used for |
|---|---|---|---|
| https://github.com/xxks-kkk/treetracker | commit 4b82d9353812fe5612d5fca9111c465fa9b0ca5a (2026-03-14), shallow clone | MIT (LICENSE read: Copyright (c) 2021-2025 Zeyuan Hu) | Engine source (TTJ, hash join, probe counters) and released per-query probe statistics |
| Released statistics in that repository: results/others/simple-cost-model-with-predicates/hj_ordering_hj/{job,ssb,tpch}/*_aggregagateStatistics.csv | same commit | MIT | Hash-probe counts per query for HJ, TTJ, TTJ without the no-good list, and YA |
| TPC-H benchmark specification and dbgen: https://www.tpc.org/tpch/ | not yet downloaded | TPC EULA (free use; no "TPC-H result" claims) | Planned SF1 data generation |
| SSB generator fork: https://github.com/eyalroz/ssb-dbgen | not yet downloaded | LICENSE file not yet read | Planned SF1 data generation |

## Person

| Source | Used for |
|---|---|
| UT CS faculty profile: https://www.cs.utexas.edu/people/faculty-researchers/daniel-p-miranker | Title, department, status |
| Homepage: https://sites.google.com/view/danmiranker (with Patents and Selected Papers subpages) | Current research, the note on the arXiv version, patent dates |
