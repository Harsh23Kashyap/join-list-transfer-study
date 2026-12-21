"""Development-slice baseline: replay the paper's SSB numbers from the released outputs."""
import json
import os
import subprocess
import sys
import time

import _common  # noqa: F401
import numpy as np

import analysis as an
import ttj_data as td
from prt import integrity

OUT = os.path.join(_common.PKG, "results", "baseline", "baseline-ssb.json")
SLOW = ["1.2", "3.4", "4.1", "4.3"]
FAST = ["2.1", "2.2", "2.3", "3.1", "3.2", "3.3"]


def group_reduction(stats, group, ir, ref):
    per = [(stats[ref][ir][q] - stats["TTJHP"][ir][q]) / stats["TTJHP"][an.NG_SIZE][q] for q in group]
    tot = sum(stats[ref][ir][q] - stats["TTJHP"][ir][q] for q in group) / sum(stats["TTJHP"][an.NG_SIZE][q] for q in group)
    return float(np.mean(per)), float(tot)


def main():
    head = subprocess.run(["git", "-C", td.REPO, "rev-parse", "HEAD"], capture_output=True, text=True).stdout.strip()
    if head != td.COMMIT:
        sys.exit(f"repository at {head}, expected {td.COMMIT}")
    perf, stats = td.load_perf("ssb"), td.load_stats("ssb")
    out = {"slice": "ssb", "commit": head, "computed_at": time.strftime("%Y-%m-%dT%H:%M:%S%z"),
           "inputs_sha256": {f: integrity.sha256_file(os.path.join(td.REPO, f)) for f in td.input_files() if "/ssb/" in f}}
    out["B1_ttj_over_hj"] = an.table1_row(perf, "HASH_JOIN")
    out["B2_ttj_over_ya"] = an.table1_row(perf, "Yannakakis1Pass")
    defs = {}
    for name, ir, ref in [("D1_D2", an.IR, "TTJHP_NO_NG"), ("D3_D4", "totalIntermediateResultsProduced", "TTJHP_NO_NG"),
                          ("D5_D6", an.IR, "HASH_JOIN")]:
        s_mean, s_tot = group_reduction(stats, SLOW, ir, ref)
        f_mean, f_tot = group_reduction(stats, FAST, ir, ref)
        defs[name] = {"slow_mean_of_ratios": s_mean, "fast_mean_of_ratios": f_mean,
                      "slow_ratio_of_sums": s_tot, "fast_ratio_of_sums": f_tot}
    out["B3_per_element_reduction"] = defs
    out["B4_zero_overhead"] = an.zero_overhead(stats)
    algs = ["TTJHP", "HASH_JOIN", "Yannakakis1Pass"]
    best = {q: min(perf[a][q] for a in algs) for q in perf["TTJHP"]}
    out["B5"] = {"ttj_fastest": sum(perf["TTJHP"][q] == best[q] for q in best),
                 "ttj_within_10pct": sum(perf["TTJHP"][q] <= 1.10 * best[q] for q in best), "n": len(best)}
    rows = an.build_rows("ssb", perf, stats, td.template)
    out["per_query"] = rows
    with integrity.open_new(OUT) as f:
        json.dump(out, f, indent=1)
    print(json.dumps({k: v for k, v in out.items() if k not in ("per_query", "inputs_sha256")}, indent=1))


if __name__ == "__main__":
    main()
