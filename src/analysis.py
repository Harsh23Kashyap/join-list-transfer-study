"""No-good list rule, Table 1 statistics and the cluster bootstrap."""
import math

import numpy as np
from scipy.stats import gmean

IR = "totalIntermediateResultsProducedWithoutNULL"
NG_SIZE = "noGoodListSize"
TAU = 250.0
KAPPA = 1.5
MATERIAL = math.log(1.05)


def table1_row(perf, baseline, alg="TTJHP"):
    """Speed-up of alg over baseline as in scripts/tods: round to 1 decimal, then geometric mean, max, min."""
    queries = list(perf[alg])
    sp = [round(perf[baseline][q] / perf[alg][q], 1) for q in queries]
    i_max, i_min = int(np.argmax(sp)), int(np.argmin(sp))
    return {"average": float(gmean(sp)), "max": sp[i_max], "max_query": queries[i_max],
            "min": sp[i_min], "min_query": queries[i_min], "n": len(sp)}


def zero_overhead(stats, ttj="TTJHP"):
    hj, tt = stats["HASH_JOIN"][IR], stats[ttj][IR]
    qs = list(hj)
    return {"n": len(qs), "above": sum(tt[q] > hj[q] for q in qs), "equal": sum(tt[q] == hj[q] for q in qs),
            "below": sum(tt[q] < hj[q] for q in qs)}


def per_element_reduction(stats, query):
    """Intermediate-result reduction from the no-good list per no-good element; None when the list is empty."""
    size = stats["TTJHP"][NG_SIZE][query]
    if size == 0:
        return None
    return (stats["TTJHP_NO_NG"][IR][query] - stats["TTJHP"][IR][query]) / size


def saved_per_root_tuple(stats, query):
    """Hash probes the no-good list avoids per root tuple; each root tuple pays one list check."""
    rk = stats["TTJHP"]["rkRelationSize"][query]
    if rk == 0:
        return 0.0
    return (stats["TTJHP_NO_NG"][IR][query] - stats["TTJHP"][IR][query]) / rk


def rule_keep(r, tau=TAU):
    """Paper rule (R1): keep the no-good list when each element removes at least tau intermediate tuples."""
    return r is not None and r >= tau


def rule_mech(m, kappa=KAPPA):
    """Mechanism rule (R2): keep the list when it avoids at least kappa probes per root tuple checked."""
    return m >= kappa


RULES = {"R1": lambda x: rule_keep(x["r"]), "R2": lambda x: rule_mech(x["m"])}


def build_rows(bench, perf, stats, template_fn):
    rows = []
    for q in perf["TTJHP"]:
        t_ng, t_no = perf["TTJHP"][q], perf["TTJHP_NO_NG"][q]
        r = per_element_reduction(stats, q)
        rows.append({"bench": bench, "query": q, "cluster": template_fn(bench, q), "r": r,
                     "m": saved_per_root_tuple(stats, q),
                     "t_ng": t_ng, "t_no_ng": t_no, "t_hj": perf["HASH_JOIN"][q],
                     "log_gain": math.log(t_no / t_ng), "helps": t_ng < t_no})
    return rows


def _delta(keep, helps):
    """Rule accuracy minus the better constant rule (always keep or always omit) on the same rows."""
    n = len(helps)
    acc_rule = float(np.mean(keep == helps))
    acc_const = max(float(np.mean(helps)), 1.0 - float(np.mean(helps)))
    return acc_rule - acc_const, acc_rule, acc_const, n


def primary(rows, rule="R2", material=0.0, n_boot=10000, stream=20261216, margin=0.15):
    sel = [x for x in rows if abs(x["log_gain"]) >= material]
    keep = np.array([bool(RULES[rule](x)) for x in sel], dtype=bool)
    helps = np.array([x["helps"] for x in sel])
    clusters = np.array([x["cluster"] for x in sel])
    est, acc_rule, acc_const, n = _delta(keep, helps)
    uniq = sorted(set(clusters))
    idx = {c: np.flatnonzero(clusters == c) for c in uniq}
    rng = np.random.default_rng(stream)
    boots = np.empty(n_boot)
    for b in range(n_boot):
        pick = rng.integers(0, len(uniq), len(uniq))
        ii = np.concatenate([idx[uniq[k]] for k in pick])
        boots[b] = _delta(keep[ii], helps[ii])[0]
    lo, hi = np.percentile(boots, [2.5, 97.5])
    return {"delta": est, "ci95": [float(lo), float(hi)], "acc_rule": acc_rule, "acc_const": acc_const,
            "n_queries": n, "n_clusters": len(uniq), "n_keep_correct": int(np.sum(keep == helps)),
            "share_helps": float(np.mean(helps)) if n else None, "rule": rule, "material": material,
            "verdict": verdict(lo, hi, margin)}


def paired(rows, a="R1", b="R2", n_boot=10000, stream=20261219):
    """Accuracy of rule b minus rule a on the same rows, with discordant-pair counts."""
    helps = np.array([x["helps"] for x in rows])
    ca = np.array([bool(RULES[a](x)) for x in rows]) == helps
    cb = np.array([bool(RULES[b](x)) for x in rows]) == helps
    clusters = np.array([x["cluster"] for x in rows])
    uniq = sorted(set(clusters))
    idx = {c: np.flatnonzero(clusters == c) for c in uniq}
    rng = np.random.default_rng(stream)
    d = (cb.astype(float) - ca.astype(float))
    boots = np.array([d[np.concatenate([idx[uniq[k]] for k in rng.integers(0, len(uniq), len(uniq))])].mean()
                      for _ in range(n_boot)])
    lo, hi = np.percentile(boots, [2.5, 97.5])
    return {"diff": float(d.mean()), "ci95": [float(lo), float(hi)], "only_b_correct": int(np.sum(cb & ~ca)),
            "only_a_correct": int(np.sum(ca & ~cb)), "n": len(rows), "a": a, "b": b}


def verdict(lo, hi, margin=0.15):
    if lo > 0:
        return "rule better than the better constant"
    if hi < 0:
        return "rule worse than the better constant"
    if lo >= -margin and hi <= margin:
        return f"tie within {margin:.2f}"
    return "inconclusive"


def time_ratios(rows, rule="R2", n_boot=10000, stream=20261217):
    """Geometric-mean time of always-on over the rule's choice, and over the per-query oracle."""
    on = np.array([x["t_ng"] for x in rows])
    chosen = np.array([x["t_ng"] if RULES[rule](x) else x["t_no_ng"] for x in rows])
    oracle = np.minimum(on, np.array([x["t_no_ng"] for x in rows]))
    clusters = np.array([x["cluster"] for x in rows])
    uniq = sorted(set(clusters))
    idx = {c: np.flatnonzero(clusters == c) for c in uniq}
    lr_rule, lr_orc = np.log(on / chosen), np.log(on / oracle)
    rng = np.random.default_rng(stream)
    b_rule, b_orc = np.empty(n_boot), np.empty(n_boot)
    for b in range(n_boot):
        ii = np.concatenate([idx[uniq[k]] for k in rng.integers(0, len(uniq), len(uniq))])
        b_rule[b], b_orc[b] = lr_rule[ii].mean(), lr_orc[ii].mean()
    ci = lambda a: [float(np.exp(v)) for v in np.percentile(a, [2.5, 97.5])]
    return {"on_over_rule": float(np.exp(lr_rule.mean())), "on_over_rule_ci95": ci(b_rule),
            "on_over_oracle": float(np.exp(lr_orc.mean())), "on_over_oracle_ci95": ci(b_orc), "n": len(rows), "rule": rule}
