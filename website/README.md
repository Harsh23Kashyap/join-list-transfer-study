# website

Static site (Vite and TypeScript) for the study: the question, the reproduction, the 126-query decision ledger and the query bench.

- `npm ci`, then `npm run build` (runs `build/project_data.py`, which writes `public/data.json` from validated results only, then builds `dist/`).
- `npm run check`: `build/check_projection.py` compares every field in `dist/data.json` with `claims.json` (24 claims), `results/primary/primary.json` and `results/amendment-1/amendment-1.json`.
- `npm run preview`: serves `dist/` on 127.0.0.1.
- `SITE_BASE`: the path the host serves the site under (default `./`).
- `tools/check_export.py <record.json>`: rebuilds an exported decision record from the data file; exit 0 on an exact match.

Design notes: UI-SPEC.md, TASTE_REVIEW.md, UNSLOP_REVIEW.md. Third-party files under `public/assets/` are listed in `../deployment/THIRD_PARTY_FILES.txt`.
