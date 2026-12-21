# Environment

Analysis code for this package runs in a Python 3.12 virtual environment built with uv from the lockfile in this folder.

Fresh machine:

1. Install uv (0.11 or later) and let it fetch CPython 3.12.
2. Clone the authors' repository at the pinned commit:
   `git clone https://github.com/xxks-kkk/treetracker <cache>/src/xxks-kkk__treetracker && git -C <cache>/src/xxks-kkk__treetracker checkout 4b82d9353812fe5612d5fca9111c465fa9b0ca5a`
   (a shallow clone of the default branch works while that commit is its head). Set `TTJ_REPO` if the clone is elsewhere.
3. From the package root, set `TTJ_REPO` to the complete pinned clone and `PYTHONPATH="$PWD/vendor"` for the included helper. Install the environment with `UV_PROJECT_ENVIRONMENT=$PWD/.venv uv sync --frozen --project environment --python 3.12`.
4. Tests: `.venv/bin/python -m pytest -q tests`
5. Development-slice scripts (already run, outputs are write-once): `cd scripts && ../.venv/bin/python run_baseline.py`, `power_check.py`, `design_check.py`.
6. Sealed run: `cd scripts && ../.venv/bin/python run_primary.py`. It checks results/freeze.json first and refuses to write over results/primary/primary.json.

The public repository includes `prt.integrity` in `vendor/prt`; no separate toolkit checkout is required when `PYTHONPATH` is set above. After dependencies and the upstream clone are acquired, the analysis needs no credentials, network access or GPU. The original full-run freeze still requires the original sealed text bytes described in `PUBLICATION_NOTES.md`.
