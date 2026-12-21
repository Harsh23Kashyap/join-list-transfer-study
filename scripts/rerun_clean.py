"""Clean rerun: fresh venv (rerun-env, built with UV_NO_CACHE=1), bytecode caches off, every method, control and
development-slice script re-run into results/rerun-clean/, then compared with the first outputs by PROTOCOL.md
Rerun tolerance (exact on every key except computed_at). Writes results/rerun.json once.
"""
import json
import os
import subprocess
import sys
import tempfile
import time

PKG = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(os.path.dirname(os.path.dirname(PKG)), "toolkit"))
from prt import integrity  # noqa: E402

PY = os.path.join(PKG, "rerun-env", "bin", "python")
NEW = os.path.join(PKG, "results", "rerun-clean")
REC = os.path.join(PKG, "results", "receipts")
VOLATILE = {"computed_at"}

DEV = [("run_baseline", "baseline-ssb.json"), ("design_check", "design-check-ssb.json"), ("power_check", "power-check.json")]


def strip(o):
    if isinstance(o, dict):
        return {k: strip(v) for k, v in o.items() if k not in VOLATILE}
    if isinstance(o, list):
        return [strip(v) for v in o]
    return o


def diff(a, b, path=""):
    if isinstance(a, dict) and isinstance(b, dict):
        out = [f"{path}/{k}: only in one file" for k in set(a) ^ set(b)]
        for k in sorted(set(a) & set(b)):
            out += diff(a[k], b[k], f"{path}/{k}")
        return out
    if isinstance(a, list) and isinstance(b, list):
        if len(a) != len(b):
            return [f"{path}: length {len(a)} vs {len(b)}"]
        out = []
        for i, (x, y) in enumerate(zip(a, b)):
            out += diff(x, y, f"{path}/{i}")
        return out
    return [] if a == b and type(a) is type(b) else [f"{path}: {a!r} vs {b!r}"]


def main():
    if os.path.exists(os.path.join(PKG, "results", "rerun.json")):
        sys.exit("results/rerun.json exists; the first rerun record is never rewritten")
    os.makedirs(NEW)
    pyc = tempfile.mkdtemp(prefix="pyc-", dir=os.path.join(PKG, "rerun-env"))
    env = {"PATH": "/usr/bin:/bin:/opt/homebrew/bin", "HOME": os.environ["HOME"], "LANG": "en_US.UTF-8",
           "PYTHONDONTWRITEBYTECODE": "1", "PYTHONPYCACHEPREFIX": pyc, "PYTHONNOUSERSITE": "1"}
    scripts = os.path.join(PKG, "scripts")
    steps = [
        ("tests", [PY, "-m", "pytest", "-q", "-p", "no:cacheprovider", os.path.join(PKG, "tests")], PKG),
        ("primary", [PY, os.path.join(scripts, "run_primary.py"), "--out", os.path.join(NEW, "primary")], scripts),
    ]
    for mod, name in DEV:
        code = f"import {mod} as m; m.OUT = {os.path.join(NEW, 'baseline', name)!r}; m.main()"
        steps.append((mod, [PY, "-c", code], scripts))
    os.makedirs(os.path.join(NEW, "baseline"))
    runs = []
    for name, cmd, cwd in steps:
        t0 = time.strftime("%Y-%m-%dT%H:%M:%S%z")
        r = integrity.run_with_receipt(cmd, os.path.join(REC, f"rerun-clean-{name}.json.gz"), cwd=cwd, env=env, timeout=900)
        runs.append({"step": name, "started": t0, "returncode": r["returncode"], "seconds": r["seconds"],
                     "stdout_tail": r["stdout"][-300:], "stderr_tail": r["stderr"][-300:]})
        print(name, r["returncode"], r["seconds"], flush=True)

    pairs = [("results/primary/primary.json", "results/rerun-clean/primary/primary.json")]
    pairs += [(f"results/baseline/{n}", f"results/rerun-clean/baseline/{n}") for _, n in DEV]
    differences, hashes = [], {}
    for old, new in pairs:
        po, pn = os.path.join(PKG, old), os.path.join(PKG, new)
        if not os.path.exists(pn):
            differences.append(f"{new}: not written")
            continue
        hashes[old], hashes[new] = integrity.sha256_file(po), integrity.sha256_file(pn)
        differences += [f"{new}{d}" for d in diff(strip(json.load(open(po))), strip(json.load(open(pn))))]

    v = integrity.run_with_receipt([PY, os.path.join(PKG, "validate", "validate_primary.py"), "--record",
                                    "results/rerun-clean/primary/primary.json", "--out", "results/rerun-clean-validation.json"],
                                   os.path.join(REC, "rerun-clean-validation.json.gz"), cwd=PKG, env=env)
    tests_ok = runs[0]["returncode"] == 0
    all_ok = all(x["returncode"] == 0 for x in runs)
    rec = {
        "label": "clean rerun",
        "environment": "fresh venv rerun-env built from environment/uv.lock with UV_NO_CACHE=1 (results/logs/rerun-env-build.log); "
                       "PYTHONDONTWRITEBYTECODE=1, PYTHONPYCACHEPREFIX set to an empty new folder so no earlier bytecode is read, "
                       "pytest cache provider off, minimal environment with no credentials; new output directory results/rerun-clean",
        "commands": [" ".join(c) for _, c, _ in steps] + ["validate/validate_primary.py --record results/rerun-clean/primary/primary.json"],
        "steps": runs,
        "compared": [f"{o} vs {n}: every key" for o, n in pairs],
        "excluded_fields": sorted(VOLATILE),
        "tolerances": {"all": "exact (PROTOCOL.md Rerun tolerance)"},
        "sha256": hashes,
        "tests_passed": tests_ok,
        "second_implementation_on_rerun": {"record": "results/rerun-clean-validation.json", "returncode": v["returncode"]},
        "matched": all_ok and not differences and v["returncode"] == 0,
        "differences": differences[:50],
        "n_differences": len(differences),
    }
    with integrity.open_new(os.path.join(PKG, "results", "rerun.json")) as f:
        json.dump(rec, f, indent=1)
    print(json.dumps({k: rec[k] for k in ("matched", "n_differences", "tests_passed")}))


if __name__ == "__main__":
    main()
