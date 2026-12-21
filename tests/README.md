# tests

Unit tests for the sealed analysis code (`src/`): `test_analysis.py` (9 tests, part of the first seal) and `test_amendment1.py` (6 tests, part of the AMENDMENT-1 seal).

From the repository root, use the Python environment installed as described in the main README:

```sh
export TTJ_REPO=/absolute/path/to/treetracker
PYTHONPATH="$PWD/vendor" .venv/bin/python -m pytest -q tests
```

The complete upstream clone must be at `4b82d9353812fe5612d5fca9111c465fa9b0ca5a`. Some runner tests check that revision before testing overwrite protection; the vendored input subset has no Git history. `PYTHONPATH` supplies the included `prt.integrity` helper without requiring a separate toolkit checkout.

Expected result: 15 tests pass. Passing these unit tests does not establish that the public redacted texts satisfy the original historical freeze; see `PUBLICATION_NOTES.md` for that distinction.
