"""AMENDMENT-1 analysis: rule directions, fixed always-keep, report sweep, JMH non-overlap labels, strata.

Post hoc: every input here was already exposed by the sealed primary run or by the JOB report diagnostic.
Reuses the sealed loaders and features read-only; the bootstrap is a cluster-weight implementation
(each resample draws cluster multiplicities, a query's weight is its cluster's multiplicity).
"""
import csv
import glob
import json
import math
import os
import re

import numpy as np

import analysis as an
import ttj_data as td

N_BOOT = 10000
STREAM = 20261220
MARGIN = 0.15
TAUS = (182.0, 250.0, 318.0)
JOB_DIR = "results/job/with_predicates/hj_ordering_hj"
TPCH_DIR = "results/tpch/with_predicates/hj_ordering_hj"
IR_ALL = "totalIntermediateResultsProduced"

# Feature definitions from BASELINE_FIDELITY.md (all three give 182 and 318 on SSB).
DEFS = {
    "D1": (an.IR, "TTJHP_NO_NG"),
    "D3": (IR_ALL, "TTJHP_NO_NG"),
    "D5": (an.IR, "HASH_JOIN"),
}


def r_value(stats, q, definition):
    ir, ref = DEFS[definition]
    size = stats["TTJHP"][an.NG_SIZE][q]
    if size == 0:
        return None
    return (stats[ref][ir][q] - stats["TTJHP"][ir][q]) / size


def decisions(row, stats):
    """Keep (True) or omit (False) under every rule scored in this amendment."""
    q = row["query"]
    out = {"always_keep": True, "always_omit": False, "R2": an.rule_mech(row["m"])}
    for d in DEFS:
        r = r_value(stats, q, d)
        for tau in TAUS:
            fwd = r is not None and r >= tau
            out[f"R1_{d}_{int(tau)}_fwd"] = fwd
            out[f"R1_{d}_{int(tau)}_rev"] = r is not None and r < tau
            out[f"R1_{d}_{int(tau)}_rev_emptykeep"] = r is None or r < tau
    return out


class Boot:
    """Cluster bootstrap by cluster multiplicities; one weight matrix per cohort, shared by every endpoint."""

    def __init__(self, clusters, n_boot=N_BOOT, stream=STREAM):
        self.uniq = sorted(set(clusters))
        pos = {c: i for i, c in enumerate(self.uniq)}
        self.col = np.array([pos[c] for c in clusters])
        rng = np.random.default_rng(stream)
        k = len(self.uniq)
        counts = np.zeros((n_boot, k))
        draws = rng.integers(0, k, (n_boot, k))
        for j in range(k):
            counts[:, j] = (draws == j).sum(axis=1)
        self.w = counts[:, self.col]
        self.wsum = self.w.sum(axis=1)

    def mean(self, x):
        return self.w @ np.asarray(x, dtype=float) / self.wsum


def _ci(a):
    lo, hi = np.percentile(a, [2.5, 97.5])
    return [float(lo), float(hi)]


def score(keep, helps, boot):
    """Accuracy of a rule against the fixed always-keep rule and against the better constant, with intervals."""
    keep, helps = np.asarray(keep, bool), np.asarray(helps, bool)
    correct = (keep == helps).astype(float)
    h = helps.astype(float)
    acc, ak = correct.mean(), h.mean()
    better = max(ak, 1 - ak)
    b_acc, b_ak = boot.mean(correct), boot.mean(h)
    b_better = np.maximum(b_ak, 1 - b_ak)
    d_fixed, d_better = _ci(b_acc - b_ak), _ci(b_acc - b_better)
    return {"n": int(len(keep)), "n_clusters": len(boot.uniq), "n_correct": int(correct.sum()),
            "acc": float(acc), "always_keep_correct": int(h.sum()),
            "delta_vs_always_keep": float(acc - ak), "ci95_vs_always_keep": d_fixed,
            "verdict_vs_always_keep": an.verdict(d_fixed[0], d_fixed[1], MARGIN),
            "delta_vs_better_constant": float(acc - better), "ci95_vs_better_constant": d_better,
            "verdict_vs_better_constant": an.verdict(d_better[0], d_better[1], MARGIN)}


def oracle_gap(t_ng, t_no, boot):
    """Geometric-mean time of always keeping the list over the per-query faster variant."""
    t_ng, t_no = np.asarray(t_ng, float), np.asarray(t_no, float)
    lr = np.log(t_ng / np.minimum(t_ng, t_no))
    return {"on_over_oracle": float(math.exp(lr.mean())), "ci95": [math.exp(v) for v in _ci(boot.mean(lr))]}


def endpoints(rows, helps, t_ng, t_no, dec, rules):
    boot = Boot([x["cluster"] for x in rows])
    out = {"n": len(rows), "n_clusters": len(boot.uniq), "always_keep_correct": int(np.sum(helps)),
           "rules": {r: score([d[r] for d in dec], helps, boot) for r in rules}}
    if t_ng is not None:
        out["oracle_gap"] = oracle_gap(t_ng, t_no, boot)
    return out


def strata(rows, helps, t_ng, t_no, dec, rules):
    """Pooled, JOB and TPC-H, each with its own intervals."""
    out = {}
    for name, keep in (("pooled", lambda x: True), ("job", lambda x: x["bench"] == "job"),
                       ("tpch", lambda x: x["bench"] == "tpch")):
        ii = [i for i, x in enumerate(rows) if keep(x)]
        if not ii:
            continue
        sub = lambda a: None if a is None else [a[i] for i in ii]
        out[name] = endpoints(sub(rows), np.array(sub(list(helps))), sub(t_ng), sub(t_no), sub(dec), rules)
    return out


def read_report(path):
    rows = list(csv.reader(open(os.path.join(td.REPO, path), newline="")))
    hdr = rows[0][1:]
    return hdr, {r[0]: r[1:] for r in rows[1:]}


def report_times(path, bench, queries):
    """{alg: {query: ms}} for TTJHP and TTJHP_NO_NG, or None when the report lacks a query or a row."""
    hdr, d = read_report(path)
    if not {"TTJHP", "TTJHP_NO_NG"} <= set(d):
        return None
    out = {}
    for alg in ("TTJHP", "TTJHP_NO_NG"):
        col = {}
        for h, v in zip(hdr, d[alg]):
            try:
                col[td.norm(bench, h)] = float(v)
            except (ValueError, AttributeError):
                pass
        if not all(q in col for q in queries):
            return None
        out[alg] = {q: col[q] for q in queries}
    return out


def jmh_index(directory):
    """Every JMH entry of every JSON result file in a directory: (alg, query name, score, error, file)."""
    entries = []
    for p in sorted(glob.glob(os.path.join(td.REPO, directory, "*.json"))):
        if "planStatistics" in p:
            continue
        for b in json.load(open(p)):
            pr = b.get("params", {})
            qname = next((v for k, v in pr.items() if k != "joinOperator"), "")
            entries.append((pr.get("joinOperator"), qname, b["primaryMetric"]["score"],
                            b["primaryMetric"]["scoreError"], os.path.basename(p), b["primaryMetric"]["scoreUnit"]))
    return entries


def jmh_errors(path, bench, directory, queries):
    """Match each perf-report value to the JMH entry it came from (equal score); TPC-H Q7 and Q19 are built
    from their sub-variants, so a sum or a mean of matching sub-variant entries from one file is accepted,
    with the error combined the same way (a conservative bound for the sum or mean of half-widths)."""
    hdr, d = read_report(path)
    idx = jmh_index(directory)
    out, provenance = {}, {}
    for alg in ("TTJHP", "TTJHP_NO_NG"):
        col = {}
        for h, v in zip(hdr, d[alg]):
            col[td.norm(bench, h)] = (h, float(v))
        out[alg], provenance[alg] = {}, {}
        for q in queries:
            h, v = col[q]
            hit = [e for e in idx if e[0] == alg and math.isclose(e[2], v, rel_tol=1e-9)]
            if hit:
                out[alg][q] = hit[0][3]
                provenance[alg][q] = {"how": "direct", "file": hit[0][4]}
                continue
            base = re.fullmatch(r"Query(\d+)W", h)
            done = False
            if base:
                for f in sorted({e[4] for e in idx}):
                    subs = [e for e in idx if e[0] == alg and e[4] == f
                            and re.match(rf"Query{base.group(1)}[a-c]W", e[1])]
                    if len(subs) < 2:
                        continue
                    s, err = sum(e[2] for e in subs), sum(e[3] for e in subs)
                    for how, val, er in (("sum", s, err), ("mean", s / len(subs), err / len(subs))):
                        if math.isclose(val, v, rel_tol=1e-9):
                            out[alg][q], provenance[alg][q] = er, {"how": how, "file": f, "parts": len(subs)}
                            done = True
                            break
                    if done:
                        break
            if not done:
                out[alg][q] = None
                provenance[alg][q] = {"how": "unmatched"}
    return out, provenance


def non_overlap(t, err, queries):
    """A query is decided when |mean difference| exceeds the sum of the two JMH error half-widths."""
    dec = {}
    for q in queries:
        a, b = err["TTJHP"][q], err["TTJHP_NO_NG"][q]
        if a is None or b is None:
            dec[q] = None
        else:
            dec[q] = abs(t["TTJHP"][q] - t["TTJHP_NO_NG"][q]) > a + b
    return dec
