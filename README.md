# TreeTracker Join: does the no-good list tipping point transfer?

[Open the website](https://harsh-join-list-transfer-study.dhruv249983.chatgpt.site) · [Browse the source](https://github.com/Harsh23Kashyap/join-list-transfer-study)

**Project guide:** [Results and limitations](FINDINGS.md) · [Study plan](PROTOCOL.md) · [Website setup](website/README.md)

An independent study of TreeTracker Join: Simple, Optimal, Fast (Zeyuan Hu, Yisu Remy Wang, Daniel P. Miranker; ACM TODS 51(2), Article 12, 2026; DOI 10.1145/3774325), computed from the authors' released timings and counters at https://github.com/xxks-kkk/treetracker, commit 4b82d93 (MIT).

## The question

Section 6.1 of the paper derives a tipping point for TTJ's no-good list from 13 SSB queries: each list element removes 182 intermediate tuples on average where TTJ is slower and 318 where it is faster. Can a rule stated in advance, either that tipping point (scored at 250, this study's midpoint of 182 and 318, in both directions) or a probes-saved-per-root-tuple rule (keep the list at 1.5 or more), pick the faster TTJ variant better than always keeping the list, on queries the rule was not built from?

## The finding

- Held out: 126 queries (JOB 113, TPC-H 13) in 46 clusters (33 JOB templates, 13 TPC-H queries).
- Always keeping the list is within 0.42% of a per-query oracle: geometric-mean time ratio 1.0042, 95% cluster interval 1.0021 to 1.0067. It picks the faster variant on 96 of 126 (76.2%); always omitting it, on 30.
- Against that fixed control:
  - Probes-saved rule (the sealed primary, cut point tuned on SSB and fed the true probe counts, so a best-case bound): 47 of 126, difference -0.389, 95% interval -0.549 to -0.214 (10,000 resamples). The sealed target (lower bound above 0) was missed.
  - Tipping point read as the Section 6.2 sentence of arXiv 2403.01631v4 implies (the TODS revision manuscript drops that sentence) (keep the list at 250 or more): 35 of 126, -0.484 (-0.647 to -0.305).
  - Tipping point read the other way (keep it below 250): 93 of 126, -0.024 (-0.088 to 0.033), a tie within the 0.15 margin. Both readings give the same counts at 182, 250 and 318.
- Across the 9 usable released JOB runs, the probes-saved rule is worse than always keeping the list on 8 and inconclusive on 1; the Section 6.2 reading is worse on 9 of 9. On the 2024-12-22 run, the one that gives the printed Table 1 JOB row, the probes-saved rule is inconclusive (-0.119, -0.286 to 0.046).
- By benchmark, the pooled result is carried by JOB (probes-saved rule 38 of 113 against 91, -0.469, -0.629 to -0.294). On TPC-H every comparison is inconclusive on 13 queries.
- Main limit: every timing comes from the authors' released runs on one machine, and each interval covers query resampling on the labels of the run it uses. Fresh timings on this laptop were not run.

FINDINGS.md has the full results, the JMH noise check, the secondary measures, the reconciliations, the errata and every miss. Every display value with its JSON pointer: CLAIMS.md and claims.json (24 claims).

## What was reproduced, extended and built

- Reproduced (released-output replay): SSB Table 1 TTJ over hash join 1.15x, 1.7x on Q2.2, 0.8x on Q3.4, and the 182 and 318 per-element values; TPC-H Table 1 1.09x, 1.9x on Q9, 1.0x on Q7; Theorem 4.10 holds on the released counters (TTJ made more probes than hash join on 0 of 113 JOB, 0 of 13 TPC-H and 0 of 13 SSB queries). The JOB Table 1 row did not match from the file the authors' plotting constants name; FINDINGS.md explains it.
- Extended and measured: the held-out test above, under a locally hash-sealed protocol (PROTOCOL.md, results/freeze.json), and AMENDMENT-1 (AMENDMENT-1.md, results/amendment-1-freeze.json), sealed after the primary and before its own code ran: both rule directions, three feature definitions, the 9-run sweep, per-benchmark strata and the JMH noise check.
- Built the authors' Java engine at commit 4b82d93 on this laptop (two build-only changes, results/logs/engine-build-patch.diff). The fresh paired timings it would allow (AMENDMENT-2) were not run: results/amendment-2-unrun.json.
- Built: a website (website/) with a 126-query decision ledger and a query bench that shows each query's released probe counts and timings and exports a decision record that tools/check_export.py rebuilds.

## Historical full-run commands

The original protocol and source contain two paths redacted in this public distribution. The full original freeze gate needs those original text bytes. See PUBLICATION_NOTES.md and SEALED_TEXT_PROVENANCE.json. The website build below uses exact vendored MIT report files and does not require the original shared cache.

## Install and run

Needs uv (0.11 or later, it fetches CPython 3.12), Node (tested with 24), and a clone of the authors' repository at the pinned commit:

```
git clone https://github.com/xxks-kkk/treetracker ../../cache/src/xxks-kkk__treetracker
git -C ../../cache/src/xxks-kkk__treetracker checkout 4b82d9353812fe5612d5fca9111c465fa9b0ca5a
```

From the repository root, point `TTJ_REPO` at that complete pinned clone and expose the included receipt helpers:

```sh
export TTJ_REPO=/absolute/path/to/treetracker
export PYTHONPATH="$PWD/vendor"
```

The runner tests check the upstream Git revision, so the vendored report subset alone is insufficient for the full test suite. These settings are required for the commands below; the website build does not need the complete clone.

- Environment: `UV_PROJECT_ENVIRONMENT=$PWD/.venv uv sync --frozen --project environment --python 3.12`
- Tests: `.venv/bin/python -m pytest -q tests` (15 tests)
- Primary analysis (sealed, refuses to run if the seal is broken): `.venv/bin/python scripts/run_primary.py --out "$(mktemp -d)/primary"`
- AMENDMENT-1 (checks both seals): `.venv/bin/python scripts/run_amendment1.py --out "$(mktemp -d)/amendment-1"`
- Second implementations: `python3 validate/validate_primary.py --record results/primary/primary.json --out "$(mktemp -d)/validation.json"` and `python3 validate/validate_amendment1.py --record results/amendment-1/amendment-1.json --out "$(mktemp -d)/validation-a1.json"`
- Claims: `python3 validate/check_claims.py` re-reads every display value in CLAIMS.md from its JSON pointer.
- Clean reruns in a fresh environment: `python3 scripts/rerun_clean.py` and `python3 validate/rerun_amendment1_clean.py` (each writes its record in results/ once and exits if it exists)
- Site: `cd website && npm ci && npm run build && npm run check && npm run preview`

## Evidence labels

Each claim carries one or more of: released-output replay (computed from the authors' released files), authored diagnostic (an unsealed descriptive check), separately implemented local validation, clean rerun, locally QA checked. Nothing here is labelled fresh reproduced: the authors' engine was built on this laptop but not run, so every timing is theirs. AMENDMENT-1 results also carry "post hoc".

## Limits

- One machine's timings. Between released JOB runs the faster variant changes (21 of 113 queries differ between the sealed run and the 2024-12-22 run), so every interval is conditional on the labels of the run it uses; the 9-run sweep and the JMH check are the only noise checks.
- The probes-saved rule is given the true released counts; an optimizer would have to estimate them.
- JOB supplies 33 of the 46 clusters, so it carries the pooled result; TPC-H alone is inconclusive.
- The oracle gap uses the lower of two noisy means per query, which favours the oracle, so the true achievable gain is at most this small.
- Unrun: fresh paired timings with and without the list (AMENDMENT-2), a fresh SF1 counter rerun with the authors' engine, the Section 8 probe-failure signal.

## Licences and credits

Our code and text: MIT (LICENSE). The released TreeTracker code, timings and counters are MIT, Copyright their authors. Data and fonts: DATA_AND_LICENSES.md and THIRD_PARTY_NOTICES.md.

Study and website by Harsh Kashyap.
An independent study of TreeTracker Join: Simple, Optimal, Fast; not affiliated with or endorsed by its authors.

## Running the scripts from this repository

The scripts import one helper module, prt.integrity (file hashes and run receipts), which is included in vendor/prt/. Run them from the repository root with PYTHONPATH=vendor, for example `PYTHONPATH=vendor python3 -B scripts/<script>.py`. Where a command above sets PYTHONPATH=../../toolkit, use PYTHONPATH=vendor instead.

The normal website build uses vendor/treetracker by default. Set TTJ_REPO to select a complete pinned clone instead; all recorded input hashes are still checked. The vendored files are listed with hashes and revision in vendor/treetracker/PINNED_INPUTS.json.
