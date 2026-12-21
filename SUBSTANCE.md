# SUBSTANCE

## What an expert learns

On 126 held-out JOB and TPC-H queries, always keeping the no-good list is within 0.42% of the per-query best time (1.0042, 95% cluster interval 1.0021 to 1.0067), and neither the Section 6.1 tipping point (35 of 126 under the Section 6.2 reading, a tie at 93 of 126 under the other) nor a probes-saved rule given true counts (47 of 126) beats that fixed choice (96 of 126).

## Strongest objection

"You scored the reverse of my rule, on the wrong run." The tipping point was offered for a future optimizer, its direction can be read two ways, and the sealed labels come from the 2025-02-23 JOB report while the 2024-12-22 report is the one that gives the printed Table 1 row. Answer in the package (AMENDMENT-1, post hoc): both directions are scored for three feature definitions (forward 35 or 36 of 126, worse; reversed 92 or 93 of 126, a tie with always-keep, never better); the scored direction rests on the Section 6.2 sentence of arXiv 2403.01631v4, which the TODS revision manuscript drops; on the 2024-12-22 report R2 is inconclusive (-0.119, -0.286 to 0.046) and the forward reading is still worse (-0.230, -0.393 to -0.064); across the 9 usable released JOB runs R2 is worse on 8 and the forward reading on 9. What the package cannot answer: whether the labels hold on other hardware, since the engine built but no fresh timings were run, and whether TPC-H behaves differently, since every TPC-H comparison is inconclusive on 13 clusters.

## Auditor verdict

Accept (fix round 1, third final audit, 16 Dec 2026). All 24 claims trace to their evidence and to the rebuilt site with 0 problems (100 of 100 pointers; validate/check_claims.py PASS on 159 display values), and the expert sentence above holds on the sealed reports. The Section 6.2 sentence is now attributed to arXiv 2403.01631v4 in claims.json, CLAIMS.md, FINDINGS.md, README.md, BRIEFING.md and the site. Not parked as thin: the study reproduces the SSB row of Table 1 and adds a held-out test with 10,000 cluster resamples, both rule directions and a 9-run sweep. Details in AUDIT.md.
