"""Development-slice check of the paper rule (R1) and the mechanism rule (R2) after the power check."""
import json
import os

import _common  # noqa: F401

import analysis as an
import ttj_data as td
from prt import integrity

OUT = os.path.join(_common.PKG, "results", "baseline", "design-check-ssb.json")


def main():
    rows = an.build_rows("ssb", td.load_perf("ssb"), td.load_stats("ssb"), td.template)
    out = {"slice": "ssb", "kappa": an.KAPPA, "tau": an.TAU,
           "R1_all": an.primary(rows, rule="R1", n_boot=10000),
           "R2_all": an.primary(rows, rule="R2", n_boot=10000),
           "R2_vs_R1": an.paired(rows),
           "per_query": [{k: x[k] for k in ("query", "r", "m", "log_gain", "helps")} for x in rows]}
    best_r1 = 0
    rs = sorted(x["r"] for x in rows)
    for t in [rs[0] - 1] + [(a + b) / 2 for a, b in zip(rs, rs[1:])] + [rs[-1] + 1]:
        for sign in (1, -1):
            best_r1 = max(best_r1, sum(((sign * x["r"]) >= sign * t) == x["helps"] for x in rows))
    out["R1_best_any_threshold_either_direction"] = best_r1
    out["R1_any_threshold_in_182_318"] = max(sum((x["r"] >= t) == x["helps"] for x in rows) for t in range(182, 319))
    with integrity.open_new(OUT) as f:
        json.dump(out, f, indent=1)
    print(json.dumps({k: v for k, v in out.items() if k != "per_query"}, indent=1))


if __name__ == "__main__":
    main()
