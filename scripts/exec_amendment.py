"""Run one amendment runner once, keeping a gzip receipt of the call (stdout, stderr, exit code, input hashes)."""
import argparse
import glob
import json
import os
import sys
import time

import _common  # noqa: F401

import ttj_data as td
from prt import integrity


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--runner", required=True, help="script under scripts/")
    ap.add_argument("--out", required=True, help="new run directory under results/")
    ap.add_argument("--receipt", required=True, help="new receipt path under results/receipts/")
    a = ap.parse_args()
    py = os.path.join(_common.PKG, ".venv", "bin", "python")
    cmd = [py, os.path.join(_common.PKG, "scripts", a.runner), "--out", a.out]
    inputs = [os.path.join(td.REPO, f) for f in td.input_files()]
    for d in ("results/job/with_predicates/hj_ordering_hj", "results/tpch/with_predicates/hj_ordering_hj"):
        inputs += sorted(p for p in glob.glob(os.path.join(td.REPO, d, "*")) if p.endswith(("_perf_report.csv", ".json"))
                         and "planStatistics" not in p)
    started = time.strftime("%Y-%m-%dT%H:%M:%S%z")
    rec = integrity.run_with_receipt(cmd, a.receipt, cwd=os.path.join(_common.PKG, "scripts"),
                                     inputs=sorted(set(inputs)))
    finished = time.strftime("%Y-%m-%dT%H:%M:%S%z")
    print(json.dumps({"started": started, "finished": finished, "returncode": rec["returncode"],
                      "seconds": rec["seconds"], "stderr_tail": rec["stderr"][-3000:]}, indent=1))
    print(rec["stdout"])
    sys.exit(rec["returncode"] if rec["returncode"] is not None else 124)


if __name__ == "__main__":
    main()
