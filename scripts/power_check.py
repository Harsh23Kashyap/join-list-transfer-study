"""Discriminating-power check on the development slice and the evaluation cohort's cluster structure."""
import csv
import json
import os

import _common  # noqa: F401
import numpy as np
from scipy.stats import norm

import analysis as an
import ttj_data as td
from prt import integrity

OUT = os.path.join(_common.PKG, "results", "baseline", "power-check.json")


def cohort_clusters():
    """Cluster sizes of the evaluation cohort from query names only (perf report headers, no values read)."""
    sizes = {}
    for bench in ("job", "tpch"):
        with open(os.path.join(td.REPO, td.PERF[bench]), newline="") as f:
            header = next(csv.reader(f))[1:]
        for h in header:
            c = td.template(bench, td.norm(bench, h))
            sizes[c] = sizes.get(c, 0) + 1
    return np.array(sorted(sizes.values()))


def simulate(sizes, m, acc_rule, acc_const, icc, n_sim=400, n_boot=1000, rng=None):
    """Share of simulated cohorts whose cluster-bootstrap lower bound for the accuracy difference is above 0."""
    lows, widths = [], []
    for _ in range(n_sim):
        rule_c, const_c, cl = [], [], []
        for k, s in enumerate(sizes):
            keep = rng.random(s) < m
            if not keep.any():
                continue
            z = rng.normal(size=2) * np.sqrt(icc)
            e = rng.normal(size=(int(keep.sum()), 2)) * np.sqrt(1 - icc)

            u = norm.cdf(z + e)
            rule_c.append(u[:, 0] < acc_rule)
            const_c.append(u[:, 1] < acc_const)
            cl.append(np.full(int(keep.sum()), k))
        r, c = np.concatenate(rule_c), np.concatenate(const_c)
        ids = np.concatenate(cl)
        uniq = np.unique(ids)
        groups = [np.flatnonzero(ids == u) for u in uniq]
        d_r = np.array([r[g].sum() for g in groups], float)
        d_c = np.array([c[g].sum() for g in groups], float)
        n_g = np.array([len(g) for g in groups], float)
        pick = rng.integers(0, len(uniq), (n_boot, len(uniq)))
        boots = (d_r[pick].sum(1) - d_c[pick].sum(1)) / n_g[pick].sum(1)
        lo, hi = np.percentile(boots, [2.5, 97.5])
        lows.append(lo)
        widths.append(hi - lo)
    return {"power_lower_bound_above_0": float(np.mean(np.array(lows) > 0)), "mean_ci_width": float(np.mean(widths))}


def main():
    perf, stats = td.load_perf("ssb"), td.load_stats("ssb")
    rows = an.build_rows("ssb", perf, stats, td.template)
    dev = {
        "per_query": [{k: x[k] for k in ("query", "r", "log_gain", "helps")} | {"rule_keep": an.rule_keep(x["r"])} for x in rows],
        "primary_on_dev_all": an.primary(rows, material=0.0, n_boot=2000),
        "primary_on_dev_material": an.primary(rows, n_boot=2000),
    }
    slow, fast = ["1.2", "3.4", "4.1", "4.3"], ["2.1", "2.2", "2.3", "3.1", "3.2", "3.3"]
    by_q = {x["query"]: x for x in rows}
    dev["ordering"] = {"slow_mean_r": float(np.mean([by_q[q]["r"] for q in slow])),
                       "fast_mean_r": float(np.mean([by_q[q]["r"] for q in fast])),
                       "slow_list_hurts": sum(not by_q[q]["helps"] for q in slow),
                       "fast_list_helps": sum(by_q[q]["helps"] for q in fast)}
    sizes = cohort_clusters()
    rng = np.random.default_rng(20261218)
    sims = []
    for m in (0.25, 0.5, 1.0):
        for acc_const in (0.6, 0.75):
            for gap in (0.10, 0.15, 0.20, 0.25):
                for icc in (0.0, 0.3):
                    res = simulate(sizes, m, min(acc_const + gap, 0.99), acc_const, icc, rng=rng)
                    sims.append({"material_share": m, "acc_const": acc_const, "gap": gap, "icc": icc} | res)
    out = {"dev_slice": dev, "cohort_queries": int(sizes.sum()), "cohort_clusters": int(len(sizes)),
           "cluster_sizes": sizes.tolist(), "simulations": sims,
           "note": "simulated correctness indicators with a cluster random effect on the probit scale; "
                   "independent rule and constant errors, which overstates variance when the two are positively correlated"}
    with integrity.open_new(OUT) as f:
        json.dump(out, f, indent=1)
    print(json.dumps(dev["ordering"]), json.dumps(dev["primary_on_dev_all"]), json.dumps(dev["primary_on_dev_material"]))
    print("cohort", out["cohort_queries"], "queries", out["cohort_clusters"], "clusters")
    for s in sims:
        print(s)


if __name__ == "__main__":
    main()
