"""Sealed run: score the no-good list rules on the held-out cohort (JOB and TPC-H). Refuses to run if the seal is broken."""
import argparse
import json
import os
import subprocess
import sys
import time

import _common  # noqa: F401

import analysis as an
import ttj_data as td
from prt import integrity

COHORT = ("job", "tpch")


def run(pkg, out_dir):
    broken = integrity.check_seal(pkg)
    if broken:
        sys.exit("seal check failed: " + "; ".join(broken))
    head = subprocess.run(["git", "-C", td.REPO, "rev-parse", "HEAD"], capture_output=True, text=True).stdout.strip()
    if head != td.COMMIT:
        sys.exit(f"repository at {head}, expected {td.COMMIT}")
    out_path = os.path.join(out_dir, "primary.json")
    if os.path.exists(out_path):
        sys.exit(f"{out_path} exists; results are never overwritten (new run directory needed)")
    progress = os.path.join(out_dir, "progress.jsonl")
    os.makedirs(out_dir, exist_ok=True)
    integrity.append_progress(progress, {"t": time.time(), "event": "start", "commit": head})
    rows, extra = [], {}
    for bench in COHORT:
        perf, stats = td.load_perf(bench), td.load_stats(bench)
        rows += an.build_rows(bench, perf, stats, td.template)
        extra[bench] = {"table1_ttj_over_hj": an.table1_row(perf, "HASH_JOIN"),
                        "table1_ttj_over_ya": an.table1_row(perf, "Yannakakis1Pass"),
                        "zero_overhead_ttj": an.zero_overhead(stats),
                        "zero_overhead_ttj_no_ng": an.zero_overhead(stats, "TTJHP_NO_NG")}
        integrity.append_progress(progress, {"t": time.time(), "event": "loaded", "bench": bench})
    job = [x for x in rows if x["bench"] == "job"]
    res = {
        "commit": head, "computed_at": time.strftime("%Y-%m-%dT%H:%M:%S%z"),
        "inputs_sha256": {f: integrity.sha256_file(os.path.join(td.REPO, f)) for f in td.input_files()},
        "primary": an.primary(rows, rule="R2"),
        "secondary": {
            "R1_all": an.primary(rows, rule="R1"),
            "R2_material": an.primary(rows, rule="R2", material=an.MATERIAL),
            "R1_material": an.primary(rows, rule="R1", material=an.MATERIAL),
            "R2_vs_R1": an.paired(rows),
            "R2_job_only": an.primary(job, rule="R2"),
            "time_R2": an.time_ratios(rows, rule="R2"),
            "time_R1": an.time_ratios(rows, rule="R1"),
            "per_benchmark": extra,
        },
        "per_query": rows,
    }
    for tau in (182.0, 318.0):
        an.RULES[f"R1_{int(tau)}"] = lambda x, t=tau: an.rule_keep(x["r"], t)
        res["secondary"][f"R1_tau_{int(tau)}"] = an.primary(rows, rule=f"R1_{int(tau)}")
    for kappa in (1.25, 1.75):
        an.RULES[f"R2_{kappa}"] = lambda x, k=kappa: an.rule_mech(x["m"], k)
        res["secondary"][f"R2_kappa_{kappa}"] = an.primary(rows, rule=f"R2_{kappa}")
    with integrity.open_new(out_path) as f:
        json.dump(res, f, indent=1)
    integrity.append_progress(progress, {"t": time.time(), "event": "done", "out": os.path.relpath(out_path, pkg)})
    return res


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--out", default=os.path.join(_common.PKG, "results", "primary"))
    a = ap.parse_args()
    res = run(_common.PKG, a.out)
    print(json.dumps(res["primary"], indent=1))


if __name__ == "__main__":
    main()
