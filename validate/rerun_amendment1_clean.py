"""Clean rerun of AMENDMENT-1 and the sealed primary in a fresh venv, compared exactly with the first outputs.

The venv (rerun-env-a1, outside environment/) is built beforehand from environment/uv.lock with UV_NO_CACHE=1 through
prt heavy, and deleted after this script. Bytecode caches are off (PYTHONDONTWRITEBYTECODE=1 and an empty
PYTHONPYCACHEPREFIX), the pytest cache provider is off, and the environment carries no credentials. Every method and
control (always-keep, always-omit, R2, R1 in both directions for D1, D3 and D5, the report sweep, the JMH labels and the
reconciliations) is re-run by the sealed runners into results/amendment-1-rerun-clean/, then compared with the first
outputs on every key except computed_at (PROTOCOL.md Rerun tolerance: exact). The second implementation is run on the
rerun output. Writes results/amendment-1-rerun.json once; results/rerun.json (the first rerun record) is not touched.
This script runs the sealed runners as subprocesses and imports none of their modules.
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

ENV_DIR = os.path.join(PKG, "rerun-env-a1")
PY = os.path.join(ENV_DIR, "bin", "python")
NEW = os.path.join(PKG, "results", "amendment-1-rerun-clean")
REC = os.path.join(PKG, "results", "receipts")
OUT = os.path.join(PKG, "results", "amendment-1-rerun.json")
VOLATILE = {"computed_at"}


def strip(o):
    if isinstance(o, dict):
        return {k: strip(v) for k, v in o.items() if k not in VOLATILE}
    if isinstance(o, list):
        return [strip(v) for v in o]
    return o


def diff(a, b, path=""):
    if isinstance(a, dict) and isinstance(b, dict):
        out = [f"{path}/{k}: only in one file" for k in sorted(set(a) ^ set(b))]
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
    if os.path.exists(OUT) or os.path.exists(NEW):
        sys.exit("rerun output exists; rerun records are never rewritten")
    if not os.path.exists(PY):
        sys.exit("fresh venv missing; build it first through prt heavy")
    os.makedirs(NEW)
    pyc = tempfile.mkdtemp(prefix="pyc-", dir=ENV_DIR)
    env = {"PATH": "/usr/bin:/bin:/opt/homebrew/bin", "HOME": os.environ["HOME"], "LANG": "en_US.UTF-8",
           "PYTHONDONTWRITEBYTECODE": "1", "PYTHONPYCACHEPREFIX": pyc, "PYTHONNOUSERSITE": "1"}
    scripts = os.path.join(PKG, "scripts")
    versions = subprocess.run([PY, "-c", "import sys, numpy, scipy, pandas; print(sys.version.split()[0], numpy.__version__, "
                               "scipy.__version__, pandas.__version__)"], capture_output=True, text=True, env=env).stdout.strip()
    steps = [
        ("tests", [PY, "-m", "pytest", "-q", "-p", "no:cacheprovider", os.path.join(PKG, "tests")], PKG),
        ("primary", [PY, os.path.join(scripts, "run_primary.py"), "--out", os.path.join(NEW, "primary")], scripts),
        ("amendment1", [PY, os.path.join(scripts, "run_amendment1.py"), "--out", os.path.join(NEW, "amendment-1")], scripts),
    ]
    runs = []
    for name, cmd, cwd in steps:
        t0 = time.strftime("%Y-%m-%dT%H:%M:%S%z")
        r = integrity.run_with_receipt(cmd, os.path.join(REC, f"amendment-1-rerun-clean-{name}.json.gz"), cwd=cwd, env=env,
                                       timeout=900)
        runs.append({"step": name, "started": t0, "returncode": r["returncode"], "seconds": r["seconds"],
                     "stdout_tail": r["stdout"][-400:], "stderr_tail": r["stderr"][-400:]})
        print(name, r["returncode"], r["seconds"], flush=True)

    pairs = [("results/primary/primary.json", "results/amendment-1-rerun-clean/primary/primary.json"),
             ("results/amendment-1/amendment-1.json", "results/amendment-1-rerun-clean/amendment-1/amendment-1.json")]
    differences, hashes = [], {}
    for old, new in pairs:
        po, pn = os.path.join(PKG, old), os.path.join(PKG, new)
        if not os.path.exists(pn):
            differences.append(f"{new}: not written")
            continue
        hashes[old], hashes[new] = integrity.sha256_file(po), integrity.sha256_file(pn)
        differences += [f"{new}{d}" for d in diff(strip(json.load(open(po))), strip(json.load(open(pn))))]

    vcmd = [PY, os.path.join(PKG, "validate", "validate_amendment1.py"), "--record",
            "results/amendment-1-rerun-clean/amendment-1/amendment-1.json", "--out",
            "results/amendment-1-rerun-clean-validation.json"]
    v = integrity.run_with_receipt(vcmd, os.path.join(REC, "amendment-1-rerun-clean-validation.json.gz"), cwd=PKG, env=env)
    vrec = json.load(open(os.path.join(PKG, "results/amendment-1-rerun-clean-validation.json"))) if v["returncode"] == 0 else {}
    all_ok = all(x["returncode"] == 0 for x in runs)
    rec = {
        "label": "clean rerun",
        "scope": "AMENDMENT-1 (every rule, control, stratum, report and reconciliation) and the sealed primary",
        "environment": f"fresh venv rerun-env-a1 (outside environment/) built from environment/uv.lock with UV_NO_CACHE=1 "
                       f"through prt heavy (results/logs/amendment-1-rerun-env-build.log), Python, numpy, scipy, pandas "
                       f"{versions}; PYTHONDONTWRITEBYTECODE=1, PYTHONPYCACHEPREFIX set to an empty new folder, pytest cache "
                       f"provider off, minimal environment with no credentials; new output directory "
                       f"results/amendment-1-rerun-clean; the venv is deleted after this run",
        "commands": [" ".join(c) for _, c, _ in steps] + [" ".join(vcmd)],
        "steps": runs,
        "compared": [f"{o} vs {n}: every key" for o, n in pairs],
        "excluded_fields": sorted(VOLATILE),
        "tolerances": {"all": "exact (PROTOCOL.md Rerun tolerance; AMENDMENT-1 uses the same resampling stream rule)"},
        "sha256": hashes,
        "tests_passed": runs[0]["returncode"] == 0,
        "second_implementation_on_rerun": {"record": "results/amendment-1-rerun-clean-validation.json",
                                           "returncode": v["returncode"], "passed": vrec.get("passed"),
                                           "n_checks": vrec.get("n_checks"), "n_failed": vrec.get("n_failed")},
        "matched": all_ok and not differences and v["returncode"] == 0 and vrec.get("passed") is True,
        "differences": differences[:50],
        "n_differences": len(differences),
    }
    with integrity.open_new(OUT) as f:
        json.dump(rec, f, indent=1)
    print(json.dumps({k: rec[k] for k in ("matched", "n_differences", "tests_passed", "second_implementation_on_rerun")}))


if __name__ == "__main__":
    main()
