# Data and licences

| Item | Source | Version | Licence | Used for |
|---|---|---|---|---|
| TreeTracker Join code, released perf reports and aggregate statistics | https://github.com/xxks-kkk/treetracker | commit 4b82d9353812fe5612d5fca9111c465fa9b0ca5a | MIT | Every timing and probe count in this study (JOB 113, TPC-H 13, SSB 13 queries); 48 exact released report/counter/JMH files are included under vendor/treetracker with the original MIT licence; no benchmark rows, IMDb data or generators are included |
| Paper: TreeTracker Join: Simple, Optimal, Fast, ACM TODS 51(2), Article 12, 2026 | https://doi.org/10.1145/3774325 | version of record not downloaded; read from the first author's posted TODS revision manuscript | CC BY (version of record) | Quotes and section, theorem and table numbers; no PDF ships |
| JOB queries over IMDb, TPC-H, SSB | as run by the authors | the authors' runs | not redistributed | Only the authors' measured outputs are used; no benchmark data, generator or IMDb file is in this package |
| Amazon Corretto 17 JDK, Apache Maven 3.9.9, org.redisson 3.17.7 | Corretto (installed), archive.apache.org (sha512 checked), Maven Central | as named | GPLv2 with Classpath Exception (Corretto); Apache-2.0 (Maven, Redisson) | Build tools and one build-only dependency for the authors' engine (results/engine-build.json); kept in the shared cache, not in this package |
| TPC-H dbgen | https://www.tpc.org/tpch/ | not downloaded | TPC EULA (free use; no "TPC-H result" claims) | Planned fresh rerun, unrun |
| SSB generator fork | https://github.com/eyalroz/ssb-dbgen | not downloaded | LICENSE not read | Planned fresh rerun, unrun |

Our code and text: MIT (LICENSE). Nothing here is a TPC-H benchmark result.
