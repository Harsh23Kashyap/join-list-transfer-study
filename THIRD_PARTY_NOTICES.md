# Third-party notices

## Website

| Component | Where | Licence | Notes |
|---|---|---|---|
| Besley (Owen Earl) | `@fontsource-variable/besley`, bundled into `website/dist/assets` | SIL Open Font License 1.1 | Checked with `fonts.py google "Besley" --info` (google/fonts `ofl/besley` METADATA: OFL) |
| Albert Sans (Andreas Rasmussen) | `@fontsource-variable/albert-sans`, bundled into `website/dist/assets` | SIL Open Font License 1.1 | Checked with `fonts.py google "Albert Sans" --info` (google/fonts `ofl/albertsans` METADATA: OFL) |
| Lucide icons (download, play, pause, rotate-ccw, chevron-down) | inline SVG paths in `website/index.html` and `website/src/main.ts` | ISC | From `resources/icon.py svg` (lucide-static 1.68.0) |
| tasteskill 2.5.1 motion layer and the `word-highlight` moment | `website/public/assets/motion/` and `website/public/assets/moments/` | MIT, Copyright the tasteskill authors | Copied unedited from github.com/Leonxlnx/taste-skill (`skills/taste-skill/assets/`); listed in `deployment/THIRD_PARTY_FILES.txt`: `website/public/assets/motion/motion.js`, `website/public/assets/motion/motion.css`, `website/public/assets/moments/moments.js`, `website/public/assets/moments/lib.js`, `website/public/assets/moments/word-highlight/moment.js`, `website/public/assets/moments/word-highlight/moment.css` |
| Vite, TypeScript | build tools only, not shipped | MIT, Apache-2.0 | `website/package.json` |

## Design method

- unslop by Damir Sokolovsky (https://heydamir.design/unslop), CC BY 4.0. Its nine passes and its sign list were used for `website/UNSLOP_REVIEW.md`; no unslop text or code ships in the site.

## Data

- TreeTracker Join released code, timings and counters: https://github.com/xxks-kkk/treetracker at commit 4b82d9353812fe5612d5fca9111c465fa9b0ca5a, MIT licence. The site's `data.json` holds per-query values derived from these files.
- `results/logs/engine-build-patch.diff` quotes a few lines of that repository's build files (MIT, Copyright its authors) to record the two build-only changes; the patched build itself stays in the shared cache.

The48 pinned upstream data files are now included under vendor/treetracker, with their original MIT licence and revision/hash manifest. Complete font/icon/motion licence texts are served under website/public/licenses.
