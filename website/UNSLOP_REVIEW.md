# Unslop review: TreeTracker Join reproduction study

Method: unslop by Damir Sokolovsky (CC BY 4.0), `GUIDE.md`, `references/signs.md`, `references/tokens.md`. Audit before the passes: light slop (the page was built from a token plan and passed this review once), so polish mode: fix what the audit found and keep the direction.

Fix round 1 (16 Dec): the page was rebuilt from the 24 claims in claims.json. New since the first review: the held-out band leads with the 0.42% oracle gap and scores both readings of the tipping point against always keeping the list (five ledger rows), the statement strips are one per benchmark, and a new section, "Verdicts by run, benchmark and label", carries the AMENDMENT-1 results. This review covers the rebuilt page.

## Direction

- Product: a replay of the released TreeTracker Join runs and a held-out test of when its no-good list should stay on, with a bench to check any of 126 queries.
- Character: exact, unhurried, a little stubborn about evidence.
- World: a database lab notebook: stone paper, pencil grey, one petrol ink, the query plan drawn as a tree.
- Moments: the 126-cell decision ledger on the petrol band, and the three benchmark strips under the statement.
- Signature: the unit cell, one square per query, used in the hero, the statement strips, the ledger and the bench rows.

## Audit (signs.md), fix round 1

- Body text in the grey role: the four result lines under the verdict table and the verdict legend were silt (#605a53 on #f6f3f0, 6.16:1); the taste check asks 7:1 for text people read.
- A box on its own ground: the verdict table sat on a card ground with a rounded frame inside a section, which reads as a band inside a section.
- A heading built as a label and colon ("Released runs replayed: ...").
- A label-colon line in the validation note ("Not matched: ...").
- None of the colour, icon, motion or landing-page signs (no gradients, glows, emoji, badges, pulsing loops or centred stacked hero).

## The nine passes

1. Spacing: unchanged scale (8, 16, 24, 32, 48, 64). The verdict table cells lost their left padding so the table starts on the wrap's left line like the text above it.
2. Color: the result lines and the verdict legend moved from silt to ink (7:1 and up); the verdict table lost its card ground and its slab head, so the section keeps one ground and the table is rows with hairlines. Chips reuse the two data colours (ochre for worse, petrol for tie) and an ink outline for inconclusive, so no new hue entered.
3. Icons: Lucide only (download, play, pause, rotate-ccw, chevron-down), one stroke, text colour; no emoji. No change.
4. Copy: the replay heading became "Table 1 and Theorem 4.10 on the released runs" (it also covers the JOB row of Table 1 now, so the heading names that setting); the validation note lost its "Not matched:" label; the statement note says the JOB and TPC-H counts come from the sealed reports. Fact check of the copy before and after: all facts preserved (humanizer `factcheck.py`).
5. Type: Besley 400 for h1 to h3 and the statement, Albert Sans 400 and 500, tabular figures in every table. No change.
6. Layout: one wrap, 12 columns, split at column 7. On a phone the verdict table keeps its five columns inside a labelled scroll region; the intervals now wrap under their chips, so the table is narrower than before. A stacked phone layout was estimated at about 1,740px at 390, past two screens, so it was not used (gate waiver, TASTE_REVIEW.md).
7. Details: one radius pair (8 controls, 12 panels), one hairline; the verdict table is the second table style on the page only in its chips, which are the legend's own marks.
8. Visuals: the drawn join tree (paper), the replay table, the three strips, the ledger on the band, the verdict table, the evidence sheet with probe bars. No stock art. A second first-screen direction (the join tree as the hero visual instead of the result window) was rendered once as a markup swap in private scratch; it showed no result on the first screen and repeated the paper section's drawing, so the result window stays.
9. Motion: the kit's hero entrance once, the hover layer, the dealt word-highlight moment, and a user-started, finite, pausable bench playback that stops on a hidden tab and is hidden under reduced motion. Nothing fades in on scroll. No change.

## Slop check (app/slop_check.md)

Scored on the final build's `.site-verify` shots (desktop-light fold and sections 01 to 09, desktop-dark section 04, mobile-light section 06, contact sheet), the taste shots (`shots/1440.png`, `shots/390.png`) and the QA shots (`phone-text-250`, `tablet-text-200`).

Concept: "a lab notebook page where each screen answers one reader question; the unit cell per query is the signature."

| ID | Score | Evidence (screen, region) | Fix applied or kept |
|---|---|---|---|
| T1 concept | 9 | ledger rows, benchmark strips and bench marks all draw the study's own 126 queries; a different study could not reuse them | kept |
| T2 AI palette | 10 | stone, ink, petrol, ochre; no purple, no cream with terracotta, no #000 | kept |
| T3 effects | 10 | flat grounds, no gradients, glows or glass | kept |
| T4 accent sprawl | 9 | petrol on the primary action, links, selection, cells and the band; the tie chip uses its soft tint | kept |
| T5 hierarchy | 9 | each screen leads with its h2; on the band the 0.42% line and the row counts lead | kept |
| T6 card kit | 9 | the verdict table lost its card frame; hero pieces and bench rows are one panel family | fixed (verdict card removed) |
| T7 template layout | 9 | asymmetric hero with a window of real results, not a centred gradient hero | kept |
| T8 spacing drift | 8 | desktop hero window has about 130px of empty panel under its last piece; phone section gaps differ (gate waivers) | kept, waived with reasons |
| T9 type noise | 9 | two families, weights 400 and 500, sizes on the 1.25 scale | kept |
| T10 icon mess | 10 | one Lucide set at one stroke | kept |
| T11 shape | 9 | radii 8 and 12, one hairline | kept |
| T12 template copy | 9 | no hype words; the label-colon heading and line were removed; the footer lines are required text | fixed |
| T13 platform misses | 9 | 44px targets, skip link first, focus ring visible (QA keyboard rows) | kept |
| T14 stock illustration | 10 | the one drawing is the join tree of the method | kept |
| T15 decorative data | 9 | every strip, ledger row and chip has its key; bound bars are empty tracks for zero counts | kept |
| T16 happy path only | 9 | loading, 503 with Retry, missing and corrupt data, empty filter, disabled paging, export status (QA) | kept |
| T17 motion | 9 | one entrance, one dealt moment, user-started playback | kept |
| T18 contrast | 9 | result lines and legend raised to ink; axe clean in all six verify combos and both QA themes | fixed |

Verdict: PASS (every tell 8 or more, no B tell under 8). Rounds: 1 (the three fixes above were made from the audit before scoring; every tell was scored on the build after them).

## Self-check judgement rows (core/self-check.md)

- Reading measure: prose capped at 62ch; the hero lead about 34ch.
- Type floor: headings have no top margin inside their section and 48 below; display text 50px (3.125rem); tracking -0.02em.
- Hover is a bonus: hover moves come from the kit layer inside `(hover: hover) and (pointer: fine)`; nothing is reachable only by hover.
- UI states: loading (aria-busy), error with Retry, empty filter line, disabled Previous and Next at the ends, export status, playback paused, playing and done.
- Edge cases (`references/edge-cases.md`): long text (tables scroll inside named regions, the phone verdict table included), empty list (filter message), errors (503, missing and corrupt data in QA), 200% and 250% text (QA shots read: text wraps, nothing overlaps; tables scroll in their regions), keyboard only (skip link first, roving tablist), reduced motion (playback hidden, moment rests).

## Final lines on the final build

Run after the last fix, in this order, on one build (16 Dec, fix round 1):

1. `slop_scan.py website/src website/index.html`: `0 signs (0 gating *)`
2. `verify.mjs --min-seo 60`: `[verify] FAIL: 1 failures, 0 warnings`; the one failure is `/sitemap.xml returns HTTP 404`, the indexing finding: the study site is noindex and the package standard forbids a sitemap (orchestrator ruling 4, deployment/DEPLOYMENT_HANDOFF.md), so it is stated, not fixed. Every other check passed: console, network, overflow, images and axe clean in all six combos; Lighthouse mobile 100/100/100/66 (LCP 1.83 s, CLS 0.005), desktop 100/100/100/66
3. `gate.mjs dist/index.html` (armed with `--new` on this build): `GATE: PASS` (4 waivers, listed in TASTE_REVIEW.md)
4. toolkit `qa.mjs`: `QA PASS: 41 passed, 0 failed`
