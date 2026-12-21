# Taste review: TreeTracker Join reproduction study

## GATE line

Final build (fix round 1, 16 Dec, armed with `--new` on it): `GATE: PASS`, 0 open FAIL, 4 waivers, 25 WARN.

## Setup

- Armed before the fix-round markup (16 Dec): `gate.mjs --start dist/index.html --root dist --kind tech --category "TreeTracker Join reproduction study" --primary "Compare the four rules"`. The main action changed from "Compare the three rules" to "Compare the four rules" because the tipping point is now scored in both readings.
- Plan line 1, kind: tech (page type software, site-kind tech).
- Plan line 2, the deal (unchanged from the first build): hero `triptych` dealt and built as the collage composition (text on columns 1 to 5, a result window from the split line), because an h1 that names the category needs more than the triptych's 34 characters on three columns; palette `stone-blueprint` with petrol #03424c in place of its blue (registry distance); type `besley` (Besley headings, Albert Sans text), self-hosted; nav `nav-split`; footer `footer-columns`; close `close-type`; rhythm `brand-band` (the held-out ledger on petrol); buttons `arrow`; mark `dots`; moment `word-highlight` (the statement section).
- Voice card: technical-dry; exact, not cold; "we" for the replay and the test, the algorithm and the rules as subjects; house words no-good list, hash probes, held-out, tipping point, root tuple, faster variant; no virtue words, no pun.
- Screens at 1440x900: hero 1, paper 1, replay 1, statement 1, held-out band 1, verdicts 1, query bench 2, methods 1, footer.closing 1 (`check.mjs` tiles: 1 1 1 1 1 1 2 1 1).
- Chrome profiles: every check ran with its profile in the OS temp folder, not in `website/`; the profile an earlier run left at `website/.taste-skill/chrome-check` was deleted. Every browser job went through `prt heavy` with `PRT_LANE=browser`.

## Taste checks before the gate (fix round 1)

- copy-lint: 0 FAIL, 1 WARN (`copy-footer-signoff`, kept: the required footer line).
- consistency (five widths, full): 67 FAIL, 65 WARN. The gate does not judge most of them (tablet rhythm, opened disclosures); what it does judge was fixed or waived below. Fixed from it: text contrast of the four result lines and the verdict legend (silt at 6.16:1 to ink), and the verdict table's card ground (`one-section`: a box on its own ground inside a section).
- layout check (`check.mjs`, five sizes): no findings.
- perf: 0 FAIL, 2 WARN; layout shift 0.000.
- Shots read: `shots/1440.png`, `shots/390.png`, and the verify section shots of desktop-light, mobile-light and desktop-dark, against GUIDE.md section 5. First screen: the question, Theorem 4.10's counts and Table 1, the main button inside the hero. Every visual draws. No caption under a picture (the legends are kept conflicts, below).

## Rounds

- Round 1: `GATE: FAIL 3`, all at 390: `ui-fit` on the verdict table, `section-gaps` paper / replay, `section-gaps` runs / bench.
- Fix between rounds: the phone verdict table wraps its intervals under the chips (narrower table, same scroll region). A stacked phone layout was estimated from its row heights at about 1,740px at 390, past the two-screen limit, so it was not built.
- Round 2: `GATE: PASS` with the 4 waivers below.
- Final: armed again with `--new` on the final build after the reviews, run once: `GATE: PASS`.

## Waivers (4 of 5)

1. `section-gaps`, section#bench / section#methods at 390: the query bench is the working application (filter, paged list, evidence sheet, rule table, playback, export), about 3.3 phone screens; it cannot be cut to whole screens without removing a part the study requires.
2. `section-gaps`, section#paper / section#replay at 390: the paper section holds Theorem 4.10, the no-good list definition and the join tree, about 1.1 phone screens, so it is two whole screens; cutting it to one would drop the theorem or the list definition the later sections score.
3. `section-gaps`, section#runs / section#bench at 390: the verdict section holds a five-column verdict table and four result lines, about 1.5 phone screens; a stacked table would pass two screens (estimate, not measured), and every row is a sealed result.
4. `ui-fit`, the verdict table's scroll region at 390: five columns (setting and four rules, each with a verdict and its 95% interval) scroll sideways inside a labelled, keyboard-focusable region on purpose; dropping a column would drop sealed results.

The first build's waiver for section#top / section#paper no longer matched a finding and was removed.

## House-rule conflicts kept on purpose (not gate FAILs)

1. Numbers from claims.json in tables, strips and result lines: every static number is a claims.json value or a listed structural number (`claims-allow.txt`, 6.2 and 0.15 appear in the claim texts); `build/check_projection.py` checks the ledger counts against C1, C2, C3, C15 and amendment-1.json.
3. Legends under the strips, the ledger and the verdict table (house rule 1, no caption under a visual): each says what a colour, a filled cell or a chip means; a unit chart without its key cannot be read.
4. Provenance lines ("Evidence: released-output replay", the commit) and the sources, licences and redaction disclosure.
5. The methods section's closed disclosures: the consistency check (not the gate) reports that opening one changes the section's height. The package standard asks for disclosures for the extension, reproduction, validation, limits and sources; open, they need about two screens.
6. Tablet widths (820 and 768): the full consistency run reports section heights, gaps and container edges there that the gate does not judge; recorded, not fixed in this round.

## Two first-screen directions

Direction A (built): a result window beside the h1, holding Theorem 4.10's counts, SSB Table 1 printed and replayed, and the tipping-point question with the 13 SSB cells. Direction B: the join tree drawing as the hero visual. B was rendered as a markup swap of the built page in private scratch (`shots` of it at 1440 kept there); its frame had no grid slot, so the drawing overlapped the text, and even placed it would show no result on the first screen and repeat the paper section's drawing. A is kept.

## What I could not check

- The OG card is a still of the hero at 1200x630; the canonical and og URLs use the proposed host https://treetracker-join-study.pages.dev/, which does not exist until Harsh deploys.
- verify.mjs's one FAIL is `/sitemap.xml returns HTTP 404`: the study site is noindex and the package standard forbids a sitemap, so the indexing finding is stated, not fixed (Lighthouse SEO 66, above the 60 floor).
