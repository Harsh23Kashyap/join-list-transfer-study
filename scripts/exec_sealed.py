"""Run the sealed runner once, keeping a gzip receipt of the call (stdout, stderr, exit code, input hashes)."""
import argparse
import json
import os
import sys
import time

import _common  # noqa: F401

import ttj_data as td
from prt import integrity


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--out", required=True, help="new run directory under results/")
    ap.add_argument("--receipt", required=True, help="new receipt path under results/receipts/")
    a = ap.parse_args()
    broken = integrity.check_seal(_common.PKG)
    if broken:
        sys.exit("seal check failed: " + "; ".join(broken))
    py = os.path.join(_common.PKG, ".venv", "bin", "python")
    cmd = [py, os.path.join(_common.PKG, "scripts", "run_primary.py"), "--out", a.out]
    inputs = [os.path.join(td.REPO, f) for f in td.input_files()]
    os.makedirs(os.path.dirname(a.receipt), exist_ok=True)
    started = time.strftime("%Y-%m-%dT%H:%M:%S%z")
    rec = integrity.run_with_receipt(cmd, a.receipt, cwd=os.path.join(_common.PKG, "scripts"), inputs=inputs)
    finished = time.strftime("%Y-%m-%dT%H:%M:%S%z")
    print(json.dumps({"started": started, "finished": finished, "returncode": rec["returncode"],
                      "seconds": rec["seconds"], "stderr_tail": rec["stderr"][-2000:]}, indent=1))
    print(rec["stdout"])
    sys.exit(rec["returncode"] if rec["returncode"] is not None else 124)


if __name__ == "__main__":
    main()
