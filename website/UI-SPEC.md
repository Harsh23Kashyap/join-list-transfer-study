# UI design contract: TreeTracker Join reproduction study

## Audience and job

Readers: database researchers who know binary hash join and Yannakakis, and the paper's authors. The page has one job: show what the paper claims, what replaying its released runs reproduced, what the held-out test of the no-good list rule found, and let a reader check any of the 126 held-out queries themselves. Main action: "Compare the four rules" (it opens the query bench). Fix round 1 (16 Dec): the page is rebuilt from the 24 claims in claims.json; the held-out band leads with the 0.42% oracle gap and scores both readings of the tipping point against always keeping the list, and a new section, "Verdicts by run, benchmark and label", carries the AMENDMENT-1 results.

Kind: tech (site-kind tech, page type software). Plan line 2, the deal (taste.sh deal, 16 Dec): hero `triptych`; palette `stone-blueprint` dealt, its blue accent replaced (below); type `besley` (Besley / Albert Sans); moment `word-highlight`; nav `nav-cards` re-dealt to `nav-split` (no photographs for panel cards); footer `footer-columns`; close `close-type`; rhythm `brand-band`; buttons `arrow`; mark `dots`.

## Design system

| Property | Value |
|---|---|
| Tool | Vite + TypeScript site starter, own CSS, the taste kit's motion layer and `word-highlight` moment copied into `public/assets` |
| Component library | none; one kit pattern ported: `kit/navigation/segmented-control.html` (APG tablist, roving tabindex) for the benchmark switch |
| Icon library | Lucide through `resources/icon.py svg` (download, chevron-down, play, pause, rotate-ccw) |
| Fonts | Besley (display, 400 and 500) and Albert Sans (text, 400 and 500), both SIL OFL 1.1, self-hosted with `@fontsource-variable` |

## Token plan (pass 1)

Colour, six named values (light / dark), from `palette.py #03424c --neutral-hue warm`:

| Name | Light | Dark | Role |
|---|---|---|---|
| stone | #f6f3f0 | #17130f | page ground (60%) |
| slab | #e9e5e1 | #24201b | second ground, table heads, panels (30%) |
| ink | #17130f | #fcfaf8 | text, hairlines at 12 to 15% |
| silt | #605a53 | #aaa39d | muted text: labels, dates, meta (6.0:1 light, 7.0:1 dark) |
| petrol | #03424c | #5fb9ca | the accent: primary button, links, focus ring, "picked the faster variant" cells, the brand band ground |
| ochre | #7e581b | #dec199 | the second data colour only: queries where the list makes TTJ slower |

Accent reserved for: the primary button, text links, the focus ring, the filled ledger cells, the selected query row, the brand band. Never a heading colour, never a second filled button.

Type (1.25 scale, two families, weights 400 and 500 only):

| Role | Size / line height | Face, weight |
|---|---|---|
| Display (h1) | 50 / 1.06 (40 at 390) | Besley 400, tracking -2% |
| h2 | 40 / 1.1 (32 at 390) | Besley 400 |
| h3, statement | 25 / 1.2 | Besley 400 |
| Lead, card title | 20 / 1.45 | Albert Sans 400 |
| Body | 16 / 1.6 | Albert Sans 400 |
| Small, table cells | 14 / 1.5 | Albert Sans 400, tabular figures |
| Label | 13 / 1.3 | Albert Sans 500, sentence case |

Spacing: 8, 16, 24, 32, 48, 64, 96 only. Section rhythm: header 72, section top padding 72 + 48, bottom 64; heading to content 48 (32 on a phone); grid gap 24 (16 on a phone). Radius: one scale, 8 controls and 12 panels.

Layout concept: a lab notebook page where each screen answers one reader question in order (what was claimed, what replays, where the setting changes the answer, what the held-out test found, check it yourself), on a 12-column grid with equal 80px edges; text always on the left line, visuals end on the right line; the split line is column 7 (x 732) everywhere.

```
first screen (triptych, 1440x900)
| h1 span-3       | collage span-6 (three result pieces) | button span-3 |
| question line   |  [Theorem 4.10: 0 of 113 / 13 / 13]   |               |
|                 |  [SSB Table 1 replay: 1.15x 1.7x 0.8x]| [Compare the  |
|                 |  [setup: list hurts on 7 of 13 SSB]   |  three rules] |
screens 2 to 8: paper | replay | statement moment (three benchmark strips) | held-out ledger (brand band, five rows) | verdicts by run, benchmark and label (one table, four result lines) | query bench (2) | methods, limits, sources
footer.closing: close-type row, link columns, legal row with the two footer lines
```

Alignment: left everywhere, numbers right-aligned in tables, the one centred element none.

Signature: the decision ledger. Four rows of 126 cells, one cell per held-out query, sorted by benchmark then by probes saved per root tuple: row 1 the measured answer (petrol: the list made TTJ faster; ochre: slower), rows 2 to 4 the three rules (always keep, the probe rule, the paper's tipping point), a filled cell where the rule picked the faster variant and an outlined cell where it did not. The row totals (96, 47, 35 of 126) are the headline, read straight off the object the study measured. It sits on the petrol brand band and is reused small in the bench header and in the share card.

## Fix round 1 additions

- Ledger: five rows (measured answer, always keep, R2, the tipping point in the Section 6.2 reading, in the other reading), totals 96, 47, 35 and 93 of 126, read from data.json and checked against claims C1, C2, C3 and C15 and against amendment-1.json by build/check_projection.py.
- Statement strips: one per benchmark (SSB 13, JOB 113, TPC-H 13) instead of one pooled 126 strip, so the heading's three counts are drawn where they are stated.
- Verdict table: rows name their setting (sealed reports, the 2024-12-22 run, each of the 9 runs, TPC-H alone), columns the rules; each cell a verdict chip (worse in ochre, tie in petrol, inconclusive outlined) and its count and interval in silt. Only claims with every cell backed by claims.json are rows; JOB alone, the JMH-decided queries, the 9-run oracle gap and the two other feature definitions are result lines under the table, each with its setting as its label.

- First screen, two directions (fix round 1): A, the result window (built); B, the join tree as the hero visual, rendered once as a markup swap in private scratch. B shows no result on the first screen and repeats the paper section's drawing, so A stays.
- Phone verdict table: five columns kept inside a labelled scroll region, intervals wrapping under their chips; a stacked layout was estimated at about 1,740px at 390, past two phone screens.

## Critique against the defaults (pass 2)

- Fix round 1: the first draft of the verdict section was a 2-screen block of four identical cards; revised to one table plus a row of four result lines, one screen at 1440, because cards would repeat the setting names a table already aligns. The chip colours reuse the two data colours, so no new hue enters the system.

- Palette: the dealt blueprint blue (#2456d6) sits within CIEDE2000 8 of an accent already in the design registry, and blue is the most crowded hue there. Revised to petrol #03424c, the only mid-saturation hue family I found 15 or more away from every entry in the registry window; the warm stone ground stays as dealt. Not look 1 (no cream, no terracotta) and not look 2 (light ground).
- Type: Besley plus a grotesk is a book-face pairing that could be any editorial page. Kept because it was dealt, but restrained: Besley only for h1 to h3 and the statement, never for numbers; every figure is Albert Sans tabular, so the data reads as data.
- Layout: the first draft was a centred hero with a big number (the default hero). Revised to the dealt triptych, whose middle collage holds three real result pieces, and the first screen leads with the question and what the paper showed, not the differing result (sensitive finding: the setup difference sits in the study section).
- Cards: the draft had three identical result cards on the paper screen (look 4). Revised: the paper screen is a split with one drawn join tree; the replay screen is a printed-against-replayed table; no row of identical cards anywhere.
- Template chrome (look 5): no eyebrows, no tracked capitals, no middle-dot meta, no arrow glyph on every link (the drawn arrow only on the primary button, as the `arrow` deal asks), no monospace labels.
- Signature: a generic bar chart of three accuracies would say the same in less space but could belong to any study. The ledger shows every query, so a reader sees where the rules fail (JOB templates with small savings), not only how often.
- One accessory removed before build: a background grid texture behind the hero.

## Copy contract

Voice: technical-dry; exact, not cold; "we" for the replay and the held-out test, the algorithm and the rules as subjects in result lines; house words: no-good list, hash probes, held-out, tipping point, root tuple, faster variant; never virtue words, never a pun.

| Element | Copy |
|---|---|
| Primary action | Compare the three rules |
| Export | Download the decision record |
| Loading | Loading the saved results |
| Error | The saved results did not load. Check the connection and press Retry. |
| Empty filter | No held-out query matches this filter. Choose All benchmarks. |
| Disabled | Previous and Next disable at the first and last page |
| Destructive | none (nothing is deleted) |

## States per surface

| Surface | Loading | Empty | Error | Success | Disabled |
|---|---|---|---|---|---|
| Whole page | status line with aria-busy | n/a | message and Retry | data-ready on #app | n/a |
| Benchmark switch | n/a | n/a | n/a | selected tab | n/a |
| Query list | inherits page | empty line with a fix | inherits page | selected row in petrol | paging buttons at the ends |
| Query evidence | inherits page | "Choose a query" until one is chosen | n/a | three rule rows marked right or wrong | n/a |
| Playback | n/a | n/a | n/a | Play, Pause, Reset; status text | Play hidden under reduced motion |
| Export | n/a | n/a | n/a | status line names the file | n/a |

## Motion

Hero entrance once on load (kit `data-enter`); the kit hover layer (buttons step and press, underlines draw, the linked row lifts 2px); one dealt moment, `word-highlight`, in the statement section; the ledger playback is user-started, finite (126 steps), pausable, stops on a hidden tab and jumps to the end under reduced motion. Nothing fades in on scroll.

## References used

1. figma.com and x.ai, as described in the taste kit's `layout-v4.md` section 1 (I did not browse them in this session): one section per screen and the hero alone on the first screen.
2. The paper's Table 1 (TTJ over hash join, average, maximum and minimum per benchmark): the replay table copies its rows and columns, so a reader compares printed and replayed values cell for cell.
3. The dataviz skill's form heuristic: a unit chart for counts out of a known total, which led to the 126-cell ledger rather than bars of percentages.
4. The /ui kit segmented control: the benchmark switch's keyboard model (one tab stop, arrow keys).
5. The taste kit's `word-highlight` demo: the statement section's markup and its reduced-motion rest state.
