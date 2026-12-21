"""Second implementation of AMENDMENT-1 (post hoc, released-output replay), written from AMENDMENT-1.md, PROTOCOL.md
and the released raw files only.

Standard library only; nothing from src/ or scripts/ is imported. It recomputes, from the raw perf reports, the
aggregate counter CSVs and the JMH JSON files: every rule's correct count, accuracy and both deltas for the pooled,
JOB and TPC-H strata (30 rules); the oracle time gap; the empty-list counts; the nine-report sweep (usability,
hashes, label agreement, per-report endpoints, the across-report spreads and verdict tallies); the JMH score
matching, provenance and non-overlap decided counts with their endpoints; and the reconciliations (SSB counts,
rerun difference files, rkRelationSize variation). Intervals come from a second cluster bootstrap written here
(index draws with Python's random module, its own resampling stream), compared with the record's bounds within a
stated Monte Carlo tolerance. Identities, the cohort split, the seals and every input hash are checked, then
corruptions are planted in copies of the record and of the raw bytes and each must be rejected.

Usage: python3 validate/validate_amendment1.py --record results/amendment-1/amendment-1.json \
           --out results/amendment-1-validation.json
"""
import argparse
import copy
import csv
import glob
import gzip
import hashlib
import io
import json
import math
import os
import random
import re
import sys

PKG = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
REPO = os.environ.get("TTJ_REPO", os.path.join(os.path.dirname(os.path.dirname(PKG)), "cache", "src", "xxks-kkk__treetracker"))
COMMIT = "4b82d9353812fe5612d5fca9111c465fa9b0ca5a"

JOB_DIR = "results/job/with_predicates/hj_ordering_hj"
TPCH_DIR = "results/tpch/with_predicates/hj_ordering_hj"
PERF = {"job": f"{JOB_DIR}/2025-02-23T02:27:39.886971Z_perf_report.csv",
        "tpch": f"{TPCH_DIR}/2025-02-24T22:31:49.878671Z_perf_report.csv",
        "ssb": "results/ssb/hj_ordering_hj/benchmarkssb-result-2024-07-15t23:56:26.1061benchmarkssb-result-2024-12-09t17:27:00"
               ".748485benchmarkssb-result-2024-12-23t17:19:44.362555benchmarkssb-result-2025-02-24t15:06:20.728865_perf_report.csv"}
TABLE1_JOB = f"{JOB_DIR}/2024-12-22T01:26:27.330740Z_perf_report.csv"
STATS = "results/others/simple-cost-model-with-predicates/hj_ordering_hj/{b}/{a}_{B}_aggregagateStatistics.csv"
ALGOS = ("HASH_JOIN", "TTJHP", "TTJHP_NO_NG")
IR = {"D1": "totalIntermediateResultsProducedWithoutNULL", "D3": "totalIntermediateResultsProduced",
      "D5": "totalIntermediateResultsProducedWithoutNULL"}
TAUS = (182, 250, 318)
KAPPA, MARGIN = 1.5, 0.15
N_BOOT, STREAM = 10000, 4_242_2026  # this implementation's own resampling stream, not the record's 20261220
SWEEP_RULES = ("R2", "R1_D1_250_fwd", "R1_D1_250_rev", "always_omit")
BOOT_RULES = ("always_omit", "R2", "R1_D1_250_fwd", "R1_D1_250_rev", "R1_D1_250_rev_emptykeep",
              "R1_D5_250_fwd", "R1_D5_250_rev", "R1_D3_250_rev")
EXACT = 1e-12


def rule_names():
    out = ["always_keep", "always_omit", "R2"]
    for d in IR:
        for t in TAUS:
            out += [f"R1_{d}_{t}_fwd", f"R1_{d}_{t}_rev", f"R1_{d}_{t}_rev_emptykeep"]
    return out


def sha(b):
    return hashlib.sha256(b).hexdigest()


def stats_file(b, a):
    return STATS.format(b=b, a=a, B=b.upper())


# ---------------------------------------------------------------- raw loading

def read_raw():
    names = [PERF["job"], PERF["tpch"], PERF["ssb"], TABLE1_JOB]
    names += [stats_file(b, a) for b in ("job", "tpch", "ssb") for a in ALGOS]
    names += sorted(os.path.relpath(p, REPO) for p in glob.glob(os.path.join(REPO, JOB_DIR, "*_perf_report.csv")))
    for d in (JOB_DIR, TPCH_DIR):
        names += sorted(os.path.relpath(p, REPO) for p in glob.glob(os.path.join(REPO, d, "benchmark*-result-*.json")))
    return {n: open(os.path.join(REPO, n), "rb").read() for n in dict.fromkeys(names)}


def grid(b):
    rows = list(csv.reader(io.StringIO(b.decode())))
    head = rows[0][1:]
    return head, {r[0]: dict(zip(head, r[1:])) for r in rows[1:] if r}


def qid(bench, col):
    if bench == "ssb":
        m = re.fullmatch(r"Q(?:uery)?(\d)P(\d)", col)
        if not m:
            raise ValueError(col)
        return f"{m.group(1)}.{m.group(2)}"
    m = re.fullmatch(r"Query(\d+)([a-z]?)W?", col)
    if not m:
        raise ValueError(col)
    return m.group(1) + m.group(2) if bench == "job" else m.group(1)


def template(bench, q):
    return f"{bench}:{re.match(r'[0-9]+', q).group(0)}" if bench != "ssb" else f"ssb:{q}"


def perf_times(raw_bytes, bench, cohort=None):
    """Mean times per query for TTJHP and TTJHP_NO_NG; None when the report lacks a value for a cohort query."""
    head, t = grid(raw_bytes)
    if "TTJHP" not in t or "TTJHP_NO_NG" not in t:
        return None, head
    out = {}
    for a in ("TTJHP", "TTJHP_NO_NG"):
        vals = {}
        for c in head:
            v = t[a].get(c, "").strip()
            if v:
                vals[qid(bench, c)] = float(v)
        out[a] = vals
    if cohort is not None and any(q not in out[a] for a in out for q in cohort):
        return None, head
    return out, head


def counters(raw, bench):
    st = {}
    for a in ALGOS:
        _, t = grid(raw[stats_file(bench, a)])
        st[a] = {}
        for name, row in t.items():
            for c, v in row.items():
                q = qid(bench, c)
                st[a].setdefault(name, {}).setdefault(q, 0)
                st[a][name][q] += int(float(v))
    return st


def build(raw, bench, times=None):
    t, head = perf_times(raw[PERF[bench]], bench) if times is None else (times, None)
    order = []
    for c in grid(raw[PERF[bench]])[0]:
        q = qid(bench, c)
        if q not in order:
            order.append(q)
    st = counters(raw, bench)
    ng, no, hj = st["TTJHP"], st["TTJHP_NO_NG"], st["HASH_JOIN"]
    rows = []
    for q in order:
        if ng["rkRelationSize"][q] != no["rkRelationSize"][q]:
            raise ValueError(f"root size differs for {bench} {q}")
        n_el = ng["noGoodListSize"][q]
        rk = ng["rkRelationSize"][q]
        base = {"D1": no, "D3": no, "D5": hj}
        r = {d: ((base[d][IR[d]][q] - ng[IR[d]][q]) / n_el if n_el else None) for d in IR}
        red = no[IR["D1"]][q] - ng[IR["D1"]][q]
        rows.append({"bench": bench, "query": q, "cluster": template(bench, q), "r": r, "m": red / rk if rk else 0.0,
                     "t_ng": t["TTJHP"][q], "t_no": t["TTJHP_NO_NG"][q], "rk": rk,
                     "helps": t["TTJHP"][q] < t["TTJHP_NO_NG"][q]})
    return rows, st


def keeps(x, rule):
    if rule == "always_keep":
        return True
    if rule == "always_omit":
        return False
    if rule == "R2":
        return x["m"] >= KAPPA
    _, d, tau, kind = rule.split("_", 3)
    r = x["r"][d]
    if kind == "fwd":
        return r is not None and r >= float(tau)
    if kind == "rev":
        return r is not None and r < float(tau)
    if kind == "rev_emptykeep":
        return r is None or r < float(tau)
    raise ValueError(rule)


# ---------------------------------------------------------------- endpoints

def point(rows, helps, rules):
    n = len(rows)
    k = sum(helps)
    out = {"n": n, "n_clusters": len({x["cluster"] for x in rows}), "always_keep_correct": k, "rules": {}}
    for r in rules:
        c = sum(keeps(x, r) == h for x, h in zip(rows, helps))
        out["rules"][r] = {"n_correct": c, "acc": c / n, "delta_vs_always_keep": c / n - k / n,
                           "delta_vs_better_constant": c / n - max(k, n - k) / n}
    return out


def geo(xs):
    return math.exp(sum(math.log(v) for v in xs) / len(xs))


def oracle(t_ng, t_no):
    return geo([a / min(a, b) for a, b in zip(t_ng, t_no)])


def pct(sorted_vals, q):
    """Linear-interpolation percentile (the usual default)."""
    pos = q * (len(sorted_vals) - 1)
    lo = math.floor(pos)
    hi = min(lo + 1, len(sorted_vals) - 1)
    return sorted_vals[lo] + (sorted_vals[hi] - sorted_vals[lo]) * (pos - lo)


def bootstrap(rows, helps, t_ng, t_no, rules, stream):
    """Cluster bootstrap by drawing clusters with replacement. Returns {rule: {vs_keep: [lo, hi], vs_best: [lo, hi]}, oracle: [lo, hi]}."""
    groups = {}
    for i, x in enumerate(rows):
        groups.setdefault(x["cluster"], []).append(i)
    g = list(groups.values())
    per = []
    for idx in g:
        n_c = len(idx)
        k_c = sum(helps[i] for i in idx)
        corr = tuple(sum(keeps(rows[i], r) == helps[i] for i in idx) for r in rules)
        lg = sum(math.log(t_ng[i] / min(t_ng[i], t_no[i])) for i in idx)
        per.append((n_c, k_c, corr, lg))
    rng = random.Random(stream)
    nr = len(rules)
    vk = [[] for _ in rules]
    vb = [[] for _ in rules]
    og = []
    G = len(per)
    for _ in range(N_BOOT):
        n = k = 0
        lg = 0.0
        cs = [0] * nr
        for _ in range(G):
            n_c, k_c, corr, l_c = per[rng.randrange(G)]
            n += n_c
            k += k_c
            lg += l_c
            for j in range(nr):
                cs[j] += corr[j]
        best = max(k, n - k)
        for j in range(nr):
            vk[j].append((cs[j] - k) / n)
            vb[j].append((cs[j] - best) / n)
        og.append(math.exp(lg / n))
    out = {}
    for j, r in enumerate(rules):
        a, b = sorted(vk[j]), sorted(vb[j])
        out[r] = {"vs_keep": [pct(a, 0.025), pct(a, 0.975)], "vs_best": [pct(b, 0.025), pct(b, 0.975)]}
    og.sort()
    out["oracle"] = [pct(og, 0.025), pct(og, 0.975)]
    return out


def band(ci):
    if ci[0] > 0:
        return "better"
    if ci[1] < 0:
        return "worse"
    if -MARGIN <= ci[0] and ci[1] <= MARGIN:
        return "tie"
    return "inconclusive"


VERDICT_WORDS = {"rule better than the better constant": "better", "rule worse than the better constant": "worse",
                 "tie within 0.15": "tie", "inconclusive": "inconclusive"}


def borderline(ci, tol):
    return any(abs(ci[i] - edge) <= tol for i in (0, 1) for edge in (0.0, MARGIN, -MARGIN))


# ---------------------------------------------------------------- JMH

def jmh_index(raw, directory):
    """(operator, query column) -> list of (file, score, half-width) over every JMH result file in the folder."""
    idx = {}
    for name in raw:
        if not (name.startswith(directory + "/") and name.endswith(".json")):
            continue
        data = json.loads(raw[name].decode())
        if not isinstance(data, list):
            continue
        for e in data:
            p = e.get("params", {})
            op = p.get("joinOperator")
            qcol = p.get("jobQueries") or p.get("tpchQueries")
            if op not in ("TTJHP", "TTJHP_NO_NG") or not qcol:
                continue
            col = re.match(r"(Query\d+[a-z]?W?)", qcol).group(1)
            pm = e["primaryMetric"]
            idx.setdefault((op, col), []).append((os.path.basename(name), pm["score"], pm["scoreError"]))
    return idx


def jmh_match(times, bench, idx, cohort):
    """Half-width per (operator, query) by matching each perf value to a JMH score in one file; sums for TPC-H Q7 and Q19."""
    err, prov, unmatched = {}, {}, []
    for op in ("TTJHP", "TTJHP_NO_NG"):
        err[op], prov[op] = {}, {}
        for q in cohort:
            v = times[op][q]
            if bench == "job":
                cands = [c for c in idx.get((op, f"Query{q}"), []) if math.isclose(c[1], v, rel_tol=1e-12)]
                if cands:
                    err[op][q] = cands[0][2]
                    prov[op][q] = cands[0][0]
                    continue
            else:
                subs = sorted({col for (o, col) in idx if o == op and re.fullmatch(rf"Query{q}[a-z]?W", col)})
                files = sorted({f for col in subs for f, _, _ in idx[(op, col)]})
                hit = None
                for f in files:
                    parts = [[c for c in idx[(op, col)] if c[0] == f] for col in subs]
                    if all(len(p) == 1 for p in parts):
                        s = sum(p[0][1] for p in parts)
                        if math.isclose(s, v, rel_tol=1e-12):
                            hit = (f, sum(p[0][2] for p in parts))
                            break
                if hit:
                    err[op][q] = hit[1]
                    prov[op][q] = hit[0]
                    continue
            unmatched.append(f"{op}:{q}")
    return err, prov, unmatched


# ---------------------------------------------------------------- checks

class Checks:
    def __init__(self):
        self.items = []

    def add(self, name, ok, detail=""):
        self.items.append({"name": name, "ok": bool(ok), "detail": detail})

    def eq(self, name, got, want):
        if isinstance(want, float) or isinstance(got, float):
            ok = got is not None and want is not None and math.isclose(got, want, rel_tol=EXACT, abs_tol=EXACT)
        else:
            ok = got == want
        self.add(name, ok, f"record {got!r}, recomputed {want!r}")

    def failed(self):
        return [c for c in self.items if not c["ok"]]


def compare_stratum(ck, tag, rec, mine):
    for key in ("n", "n_clusters", "always_keep_correct"):
        ck.eq(f"{tag} {key}", rec.get(key), mine[key])
    for r, m in mine["rules"].items():
        rr = rec["rules"].get(r)
        if rr is None:
            ck.add(f"{tag} {r} present", False, "rule missing from record")
            continue
        for key in ("n_correct", "acc", "delta_vs_always_keep", "delta_vs_better_constant"):
            ck.eq(f"{tag} {r} {key}", rr.get(key), m[key])
        ck.add(f"{tag} {r} acc identity", math.isclose(rr["acc"], rr["n_correct"] / rr["n"], abs_tol=EXACT)
               and rr["n"] == mine["n"], "acc = n_correct / n")
        for ckey, vkey in (("ci95_vs_always_keep", "verdict_vs_always_keep"),
                           ("ci95_vs_better_constant", "verdict_vs_better_constant")):
            ci = rr.get(ckey)
            ok = ci is not None and VERDICT_WORDS.get(rr.get(vkey)) == band(ci)
            ck.add(f"{tag} {r} {vkey} follows its interval", ok, f"{rr.get(vkey)!r} for {ci}")
            ck.add(f"{tag} {r} {ckey} contains the point", ci is not None and
                   ci[0] - EXACT <= rr[ckey.replace("ci95", "delta")] <= ci[1] + EXACT, f"{rr[ckey.replace('ci95', 'delta')]} in {ci}")


def compare_boot(ck, tag, rec, boot, tol, rules):
    for r in rules:
        rr = rec["rules"][r]
        for side, key, vkey in (("vs_keep", "ci95_vs_always_keep", "verdict_vs_always_keep"),
                                ("vs_best", "ci95_vs_better_constant", "verdict_vs_better_constant")):
            mine, theirs = boot[r][side], rr[key]
            ok = all(abs(a - b) <= tol for a, b in zip(mine, theirs))
            ck.add(f"{tag} {r} {key} (second bootstrap)", ok,
                   f"record {theirs}, second implementation {mine}, tolerance {tol:.4f}")
            v_rec = VERDICT_WORDS.get(rr[vkey])
            agree = band(mine) == v_rec or borderline(theirs, tol)
            ck.add(f"{tag} {r} {vkey} (second bootstrap band)", agree,
                   f"record {v_rec}, second implementation {band(mine)}" + (" (bound near a band edge)" if band(mine) != v_rec else ""))
    o_rec, o_mine = rec["oracle_gap"]["ci95"], boot["oracle"]
    ok = all(abs(a - b) <= max(0.0015, 0.1 * (o_rec[1] - o_rec[0])) for a, b in zip(o_rec, o_mine))
    ck.add(f"{tag} oracle_gap ci95 (second bootstrap)", ok, f"record {o_rec}, second implementation {o_mine}")


def strata_of(rows, helps, t_ng, t_no, rules):
    out = {}
    for name, keep in (("pooled", lambda x: True), ("job", lambda x: x["bench"] == "job"), ("tpch", lambda x: x["bench"] == "tpch")):
        ii = [i for i, x in enumerate(rows) if keep(x)]
        if not ii:
            continue
        sub = [rows[i] for i in ii]
        h = [helps[i] for i in ii]
        a = [t_ng[i] for i in ii]
        b = [t_no[i] for i in ii]
        p = point(sub, h, rules)
        p["oracle"] = oracle(a, b)
        p["_data"] = (sub, h, a, b)
        out[name] = p
    return out


def tol_for(n_clusters, n):
    # Monte Carlo tolerance between two independent 10,000-draw bootstraps: one accuracy step of the smallest
    # resample, or 0.03, whichever is larger.
    return max(0.03, 1.0 / n + 1e-9) if n_clusters >= 20 else 1.0 / max(n_clusters, 1) + 1e-9


def spread(vals):
    v = sorted(vals)
    mid = v[len(v) // 2] if len(v) % 2 else (v[len(v) // 2 - 1] + v[len(v) // 2]) / 2
    return {"min": v[0], "median": mid, "max": v[-1], "n_reports": len(v)}


def validate(rec, raw, do_boot=True, boot_cache=None):
    ck = Checks()
    recomputed = {}
    rules = rule_names()
    ck.eq("commit", rec.get("commit"), COMMIT)
    ck.eq("n_boot", rec.get("n_boot"), 10000)
    ck.eq("margin", rec.get("margin"), MARGIN)

    job, st_job = build(raw, "job")
    tp, st_tp = build(raw, "tpch")
    rows = job + tp
    ck.add("cohort split 113 JOB + 13 TPC-H, no SSB", len(job) == 113 and len(tp) == 13 and
           not any(x["bench"] == "ssb" for x in rows), f"{len(job)} + {len(tp)}")
    ck.add("clusters 33 JOB templates + 13 TPC-H", len({x["cluster"] for x in job}) == 33 and
           len({x["cluster"] for x in tp}) == 13, "")
    ck.add("queries unique", len({(x["bench"], x["query"]) for x in rows}) == len(rows), "")
    helps = [x["helps"] for x in rows]
    t_ng = [x["t_ng"] for x in rows]
    t_no = [x["t_no"] for x in rows]

    # sealed primary cross-check: the amendment's R2 point equals the sealed primary record
    prim = json.load(open(os.path.join(PKG, "results/primary/primary.json")))
    mine = strata_of(rows, helps, t_ng, t_no, rules)
    pr = rec["primary_report"]
    for s in ("pooled", "job", "tpch"):
        compare_stratum(ck, f"primary_report/{s}", pr[s], mine[s])
        ck.eq(f"primary_report/{s} oracle_gap", pr[s]["oracle_gap"]["on_over_oracle"], mine[s]["oracle"])
    ck.eq("sealed primary R2 accuracy equals amendment R2 accuracy", prim["primary"].get("acc_rule"), mine["pooled"]["rules"]["R2"]["acc"])
    recomputed["R2_delta_vs_always_keep_pooled"] = mine["pooled"]["rules"]["R2"]["delta_vs_always_keep"]
    recomputed["R1_D1_250_fwd_delta_vs_always_keep_pooled"] = mine["pooled"]["rules"]["R1_D1_250_fwd"]["delta_vs_always_keep"]
    recomputed["R1_D1_250_rev_delta_vs_always_keep_pooled"] = mine["pooled"]["rules"]["R1_D1_250_rev"]["delta_vs_always_keep"]
    recomputed["oracle_gap_pooled"] = mine["pooled"]["oracle"]
    recomputed["primary_endpoint"] = recomputed["R2_delta_vs_always_keep_pooled"]

    # identities
    for r in rules:
        ck.add(f"pooled = JOB + TPC-H for {r}", pr["pooled"]["rules"][r]["n_correct"] ==
               pr["job"]["rules"][r]["n_correct"] + pr["tpch"]["rules"][r]["n_correct"], "")
    for d in IR:
        undef = [i for i, x in enumerate(rows) if x["r"][d] is None]
        omit_ok_undef = sum(not helps[i] for i in undef)
        for t in TAUS:
            f = pr["pooled"]["rules"][f"R1_{d}_{t}_fwd"]["n_correct"]
            v = pr["pooled"]["rules"][f"R1_{d}_{t}_rev"]["n_correct"]
            e = pr["pooled"]["rules"][f"R1_{d}_{t}_rev_emptykeep"]["n_correct"]
            ck.add(f"fwd + rev identity {d} {t}", f + v == (len(rows) - len(undef)) + 2 * omit_ok_undef,
                   f"{f} + {v} vs {len(rows) - len(undef)} defined + 2 x {omit_ok_undef}")
            ck.add(f"rev_emptykeep identity {d} {t}", e - v == len(undef) - 2 * omit_ok_undef, "")
    ck.add("always_keep delta is 0", pr["pooled"]["rules"]["always_keep"]["delta_vs_always_keep"] == 0, "")
    ck.add("always_keep + always_omit = n", pr["pooled"]["rules"]["always_keep"]["n_correct"] +
           pr["pooled"]["rules"]["always_omit"]["n_correct"] == len(rows), "")
    ck.add("oracle gap at least 1", all(pr[s]["oracle_gap"]["on_over_oracle"] >= 1 for s in ("pooled", "job", "tpch")), "")
    ck.eq("r_undefined job", rec["r_undefined"]["job"], sum(x["r"]["D1"] is None for x in job))
    ck.eq("r_undefined tpch", rec["r_undefined"]["tpch"], sum(x["r"]["D1"] is None for x in tp))

    key = sha(b"".join(raw[k] for k in sorted(raw)))
    boots = boot_cache.setdefault(key, {}) if boot_cache is not None else {}

    def boot_for(tag, data, rl):
        if tag not in boots:
            boots[tag] = bootstrap(*data, rl, STREAM)
        return boots[tag]

    if do_boot:
        for s in ("pooled", "job", "tpch"):
            b = boot_for(f"primary/{s}", mine[s]["_data"], BOOT_RULES)
            compare_boot(ck, f"primary_report/{s}", pr[s], b, tol_for(mine[s]["n_clusters"], mine[s]["n"]), BOOT_RULES)

    # A3 report sweep
    job_q = [x["query"] for x in job]
    sweep = rec["report_sweep"]
    files = sorted(n for n in raw if n.startswith(JOB_DIR + "/") and n.endswith("_perf_report.csv"))
    ck.eq("sweep report count", len(sweep["reports"]), len(files))
    ck.eq("sweep report order and names", [e["file"] for e in sweep["reports"]], [os.path.basename(f) for f in files])
    usable_mine = []
    for f, e in zip(files, sweep["reports"]):
        t, _ = perf_times(raw[f], "job", job_q)
        ck.eq(f"sweep {e['file']} usable", e["usable"], t is not None)
        if t is None:
            continue
        ck.eq(f"sweep {e['file']} sha256", e.get("sha256"), sha(raw[f]))
        ck.eq(f"sweep {e['file']} is_primary", e.get("is_primary"), f == PERF["job"])
        ck.eq(f"sweep {e['file']} is_table1_match", e.get("is_table1_match"), f == TABLE1_JOB)
        h_job = [t["TTJHP"][q] < t["TTJHP_NO_NG"][q] for q in job_q]
        ck.eq(f"sweep {e['file']} labels_agree_with_primary", e.get("labels_agree_with_primary"),
              sum(a == x["helps"] for a, x in zip(h_job, job)))
        a_job = [t["TTJHP"][q] for q in job_q]
        b_job = [t["TTJHP_NO_NG"][q] for q in job_q]
        per = {}
        for scope, rr, hh, aa, bb in (("job", job, h_job, a_job, b_job),
                                      ("pooled_with_tpch", rows, h_job + [x["helps"] for x in tp],
                                       a_job + [x["t_ng"] for x in tp], b_job + [x["t_no"] for x in tp])):
            p = point(rr, hh, ["always_keep"] + list(SWEEP_RULES))
            p["rules"] = {k: v for k, v in p["rules"].items() if k in SWEEP_RULES}
            compare_stratum(ck, f"sweep {e['file']} {scope}", e[scope], p)
            og = oracle(aa, bb)
            ck.eq(f"sweep {e['file']} {scope} oracle_gap", e[scope]["oracle_gap"]["on_over_oracle"], og)
            if do_boot:
                bt = boot_for(f"sweep/{e['file']}/{scope}", (rr, hh, aa, bb), SWEEP_RULES)
                compare_boot(ck, f"sweep {e['file']} {scope}", e[scope], bt, tol_for(p["n_clusters"], p["n"]), SWEEP_RULES)
            per[scope] = (p, og)
        usable_mine.append((e, per))
        if f == TABLE1_JOB:
            recomputed["table1_report_pooled_R2_delta_vs_always_keep"] = per["pooled_with_tpch"][0]["rules"]["R2"]["delta_vs_always_keep"]
    ck.eq("sweep n_usable", sweep["n_usable"], len(usable_mine))
    recomputed["n_usable_reports"] = len(usable_mine)
    for scope in ("job", "pooled_with_tpch"):
        summ = sweep["summary"][scope]
        ck.eq(f"sweep summary {scope} always_keep_correct", summ["always_keep_correct"],
              spread([p[scope][0]["always_keep_correct"] for _, p in usable_mine]))
        s_og = spread([p[scope][1] for _, p in usable_mine])
        for k in s_og:
            ck.eq(f"sweep summary {scope} on_over_oracle {k}", summ["on_over_oracle"][k], s_og[k])
        for r in SWEEP_RULES:
            for k in ("delta_vs_always_keep", "delta_vs_better_constant", "n_correct"):
                sp = spread([p[scope][0]["rules"][r][k] for _, p in usable_mine])
                for kk in sp:
                    ck.eq(f"sweep summary {scope} {r}.{k} {kk}", summ[f"{r}.{k}"][kk], sp[kk])
            for k in ("verdict_vs_always_keep", "verdict_vs_better_constant"):
                vs = [e[scope]["rules"][r][k] for e, _ in usable_mine]
                ck.eq(f"sweep summary {scope} {r}.{k} tally", summ[f"{r}.{k}"], {v: vs.count(v) for v in sorted(set(vs))})

    # A4 JMH non-overlap
    tp_q = [x["query"] for x in tp]
    idx_job, idx_tp = jmh_index(raw, JOB_DIR), jmh_index(raw, TPCH_DIR)
    jm = {}
    for name, path, bench, idx, qs in (("job_primary", PERF["job"], "job", idx_job, job_q),
                                       ("job_table1", TABLE1_JOB, "job", idx_job, job_q),
                                       ("tpch_primary", PERF["tpch"], "tpch", idx_tp, tp_q)):
        t, _ = perf_times(raw[path], bench, qs)
        err, prov, unmatched = jmh_match(t, bench, idx, qs)
        ck.eq(f"jmh {name} unmatched", rec["jmh_unmatched"][name], unmatched)
        for op in ("TTJHP", "TTJHP_NO_NG"):
            ck.eq(f"jmh {name} {op} provenance", rec["jmh_provenance"][name][op], sorted(set(prov[op].values())))
        dec = {q: abs(t["TTJHP"][q] - t["TTJHP_NO_NG"][q]) > err["TTJHP"][q] + err["TTJHP_NO_NG"][q] for q in qs
               if q in err["TTJHP"] and q in err["TTJHP_NO_NG"]}
        jm[name] = (t, dec)
    for label, jname in (("primary_reports", "job_primary"), ("table1_job_report", "job_table1")):
        sel, h, a, b = [], [], [], []
        for x in rows:
            t, dec = jm[jname] if x["bench"] == "job" else jm["tpch_primary"]
            if dec.get(x["query"]):
                sel.append(x)
                h.append(t["TTJHP"][x["query"]] < t["TTJHP_NO_NG"][x["query"]])
                a.append(t["TTJHP"][x["query"]])
                b.append(t["TTJHP_NO_NG"][x["query"]])
        rj = rec["jmh_non_overlap"][label]
        for bn in ("job", "tpch"):
            ck.eq(f"jmh {label} {bn} decided", rj["counts"][bn]["decided"], sum(1 for x in sel if x["bench"] == bn))
            ck.eq(f"jmh {label} {bn} of", rj["counts"][bn]["of"], sum(1 for x in rows if x["bench"] == bn))
        ms = strata_of(sel, h, a, b, ["always_keep"] + list(SWEEP_RULES))
        for s, p in ms.items():
            p2 = dict(p)
            p2["rules"] = {k: v for k, v in p["rules"].items() if k in SWEEP_RULES}
            compare_stratum(ck, f"jmh {label} {s}", rj["strata"][s], p2)
            ck.eq(f"jmh {label} {s} oracle_gap", rj["strata"][s]["oracle_gap"]["on_over_oracle"], p["oracle"])
            if do_boot and s in ("pooled", "job"):
                bt = boot_for(f"jmh/{label}/{s}", p["_data"], SWEEP_RULES)
                compare_boot(ck, f"jmh {label} {s}", rj["strata"][s], bt, tol_for(p["n_clusters"], p["n"]), SWEEP_RULES)
        if label == "primary_reports":
            recomputed["jmh_decided_job"] = sum(1 for x in sel if x["bench"] == "job")
            recomputed["jmh_decided_tpch"] = sum(1 for x in sel if x["bench"] == "tpch")
            recomputed["jmh_decided_list_helps"] = sum(h)

    # A6 reconciliations
    ssb, _ = build(raw, "ssb")
    rs = rec["reconciliation"]["ssb"]
    ck.eq("ssb n", rs["n"], len(ssb))
    ck.eq("ssb list_helps", rs["list_helps"], sum(x["helps"] for x in ssb))
    ck.eq("ssb list_hurts", rs["list_hurts"], sum(not x["helps"] for x in ssb))
    ck.eq("ssb R1 250 fwd correct", rs["R1_D1_250_fwd_correct"], sum(keeps(x, "R1_D1_250_fwd") == x["helps"] for x in ssb))
    ck.eq("ssb R1 250 rev correct", rs["R1_D1_250_rev_correct"], sum(keeps(x, "R1_D1_250_rev") == x["helps"] for x in ssb))
    ck.eq("ssb always_keep correct", rs["always_keep_correct"], sum(x["helps"] for x in ssb))
    ck.eq("ssb always_omit correct", rs["always_omit_correct"], sum(not x["helps"] for x in ssb))
    first_rerun = json.load(open(os.path.join(PKG, "results/rerun.json")))
    diffs = first_rerun.get("differences", [])
    ck.eq("rerun differences n", rec["reconciliation"]["rerun_differences"]["n"], len(diffs))
    ck.eq("rerun differences files", rec["reconciliation"]["rerun_differences"]["files"],
          sorted({d.split(".json")[0] + ".json" for d in diffs}))
    ck.add("rerun differences n equals n_differences", len(diffs) == first_rerun.get("n_differences"), "")
    sizes = {}
    for x in job:
        sizes.setdefault(x["cluster"], []).append(x["rk"])
    multi = {c: v for c, v in sizes.items() if len(v) > 1}
    rk = rec["reconciliation"]["rkRelationSize"]
    ck.eq("rkRelationSize templates with several queries", rk["job_templates_with_several_queries"], len(multi))
    ck.eq("rkRelationSize templates where root size varies", rk["templates_where_root_size_varies"],
          sum(len(set(v)) > 1 for v in multi.values()))
    recomputed["ssb_list_helps"] = sum(x["helps"] for x in ssb)
    recomputed["templates_root_size_varies"] = sum(len(set(v)) > 1 for v in multi.values())
    return ck, recomputed


def seal_checks(ck):
    for seal in ("results/freeze.json", "results/amendment-1-freeze.json"):
        s = json.load(open(os.path.join(PKG, seal)))
        bad = [f for f, h in s["files"].items() if sha(open(os.path.join(PKG, f), "rb").read()) != h]
        ck.add(f"seal {seal} intact", not bad, "changed: " + ", ".join(bad) if bad else f"{len(s['files'])} files match")


def receipt_checks(ck, raw):
    r = json.load(gzip.open(os.path.join(PKG, "results/receipts/amendment-1-run.json.gz")))
    ins = r.get("input_sha256", {})
    mism = [p for p, h in ins.items() if os.path.relpath(p, REPO) in raw and h != sha(raw[os.path.relpath(p, REPO)])]
    ck.add("run receipt input hashes match the raw files", not mism and len(ins) > 0,
           f"{len(ins)} hashed inputs, {len(mism)} mismatched")
    ck.eq("run receipt returncode", r.get("returncode"), 0)


# ---------------------------------------------------------------- corruptions

def swap_columns(b, row_name, i, j):
    rows = list(csv.reader(io.StringIO(b.decode())))
    for r in rows:
        if r and r[0] == row_name:
            r[i], r[j] = r[j], r[i]
    s = io.StringIO()
    csv.writer(s, lineterminator="\n").writerows(rows)
    return s.getvalue().encode()


def flip_label(b, col_index):
    rows = list(csv.reader(io.StringIO(b.decode())))
    a = next(r for r in rows if r and r[0] == "TTJHP")
    c = next(r for r in rows if r and r[0] == "TTJHP_NO_NG")
    a[col_index], c[col_index] = c[col_index], a[col_index]
    s = io.StringIO()
    csv.writer(s, lineterminator="\n").writerows(rows)
    return s.getvalue().encode()


def drop_column(b, col_index):
    rows = list(csv.reader(io.StringIO(b.decode())))
    s = io.StringIO()
    csv.writer(s, lineterminator="\n").writerows([r[:col_index] + r[col_index + 1:] for r in rows])
    return s.getvalue().encode()


def corruptions(rec, raw):
    """Each yields (name, record copy, raw copy, needs_bootstrap)."""
    def R(f):
        r = copy.deepcopy(rec)
        f(r)
        return r

    def W(f):
        w = dict(raw)
        f(w)
        return w

    head = grid(raw[PERF["job"]])[0]
    # a JOB query where the two variants are in a known order: pick the first that the list helps and one it hurts
    times, _ = perf_times(raw[PERF["job"]], "job")
    qs = [qid("job", c) for c in head]
    helps_i = next(i for i, q in enumerate(qs) if times["TTJHP"][q] < times["TTJHP_NO_NG"][q])
    hurts_i = next(i for i, q in enumerate(qs) if times["TTJHP"][q] > times["TTJHP_NO_NG"][q])
    pooled = "primary_report"
    yield ("reorder: swap two reports in the sweep list", R(lambda r: r["report_sweep"]["reports"].__setitem__(
        slice(0, 2), r["report_sweep"]["reports"][1::-1][:2])), raw, False)
    yield ("reorder: swap TTJHP times of a helped and a hurt JOB query in the raw primary report",
           rec, W(lambda w: w.__setitem__(PERF["job"], swap_columns(raw[PERF["job"]], "TTJHP", helps_i + 1, hurts_i + 1))), False)
    yield ("score change: R2 pooled n_correct + 1", R(lambda r: r[pooled]["pooled"]["rules"]["R2"].__setitem__(
        "n_correct", r[pooled]["pooled"]["rules"]["R2"]["n_correct"] + 1)), raw, False)
    yield ("score change: R1 reversed pooled delta vs always-keep + 0.02", R(lambda r: r[pooled]["pooled"]["rules"]["R1_D1_250_rev"].__setitem__(
        "delta_vs_always_keep", r[pooled]["pooled"]["rules"]["R1_D1_250_rev"]["delta_vs_always_keep"] + 0.02)), raw, False)
    yield ("score change: oracle gap 1.0042 to 1.0142", R(lambda r: r[pooled]["pooled"]["oracle_gap"].__setitem__(
        "on_over_oracle", r[pooled]["pooled"]["oracle_gap"]["on_over_oracle"] + 0.01)), raw, False)
    yield ("score change: R2 pooled interval shifted by 0.1", R(lambda r: r[pooled]["pooled"]["rules"]["R2"].__setitem__(
        "ci95_vs_always_keep", [v + 0.1 for v in r[pooled]["pooled"]["rules"]["R2"]["ci95_vs_always_keep"]])), raw, True)
    yield ("score change: one raw TTJHP_NO_NG time scaled by 0.5", rec, W(lambda w: w.__setitem__(
        PERF["job"], swap_scale(raw[PERF["job"]], "TTJHP_NO_NG", helps_i + 1, 0.5))), False)
    yield ("score change: sweep median always-keep correct + 1", R(lambda r: r["report_sweep"]["summary"]["job"]["always_keep_correct"].__setitem__(
        "median", r["report_sweep"]["summary"]["job"]["always_keep_correct"]["median"] + 1)), raw, False)
    yield ("membership change: drop one JOB query column from the raw primary report", rec,
           W(lambda w: w.__setitem__(PERF["job"], drop_column(raw[PERF["job"]], 1))), False)
    yield ("membership change: JMH decided JOB count + 1", R(lambda r: r["jmh_non_overlap"]["primary_reports"]["counts"]["job"].__setitem__(
        "decided", r["jmh_non_overlap"]["primary_reports"]["counts"]["job"]["decided"] + 1)), raw, False)
    yield ("membership change: n_usable 9 to 10", R(lambda r: r["report_sweep"].__setitem__("n_usable", 10)), raw, False)
    yield ("membership change: JOB n_clusters 33 to 32", R(lambda r: r[pooled]["job"].__setitem__("n_clusters", 32)), raw, False)
    yield ("membership change: an unusable report marked usable", R(lambda r: next(
        e for e in r["report_sweep"]["reports"] if not e["usable"]).__setitem__("usable", True)), raw, False)
    yield ("label flip: swap TTJHP and TTJHP_NO_NG for one JOB query in the raw primary report", rec,
           W(lambda w: w.__setitem__(PERF["job"], flip_label(raw[PERF["job"]], helps_i + 1))), False)
    yield ("label flip: swap the two variants for one TPC-H query", rec,
           W(lambda w: w.__setitem__(PERF["tpch"], flip_label(raw[PERF["tpch"]], 1))), False)
    yield ("label flip: R1 reversed verdict tie to worse", R(lambda r: r[pooled]["pooled"]["rules"]["R1_D1_250_rev"].__setitem__(
        "verdict_vs_always_keep", "rule worse than the better constant")), raw, False)
    yield ("label flip: Table 1 report flag moved", R(lambda r: [e.__setitem__("is_table1_match", not e["is_table1_match"])
                                                                 for e in r["report_sweep"]["reports"] if e["usable"]][:0]), raw, False)
    yield ("hash change: one byte of the 2024-12-22 report", rec, W(lambda w: w.__setitem__(
        TABLE1_JOB, raw[TABLE1_JOB].replace(b"TTJHP_NO_NG,", b"TTJHP_NO_NG,9", 1))), False)
    yield ("reconciliation change: SSB always-keep correct 6 to 7", R(lambda r: r["reconciliation"]["ssb"].__setitem__(
        "always_keep_correct", 7)), raw, False)
    yield ("reconciliation change: rkRelationSize varying templates 19 to 18", R(lambda r: r["reconciliation"]["rkRelationSize"].__setitem__(
        "templates_where_root_size_varies", 18)), raw, False)


def swap_scale(b, row_name, i, k):
    rows = list(csv.reader(io.StringIO(b.decode())))
    for r in rows:
        if r and r[0] == row_name:
            r[i] = repr(float(r[i]) * k)
    s = io.StringIO()
    csv.writer(s, lineterminator="\n").writerows(rows)
    return s.getvalue().encode()


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--record", default="results/amendment-1/amendment-1.json")
    ap.add_argument("--out", required=True)
    ap.add_argument("--skip-corruptions", action="store_true")
    a = ap.parse_args()
    rec_path = os.path.join(PKG, a.record)
    out_path = os.path.join(PKG, a.out)
    if os.path.exists(out_path):
        sys.exit(f"{a.out} exists; validation records are never rewritten")
    rec_bytes = open(rec_path, "rb").read()
    rec = json.loads(rec_bytes)
    raw = read_raw()
    cache = {}
    ck, recomputed = validate(rec, raw, True, cache)
    seal_checks(ck)
    receipt_checks(ck, raw)
    import subprocess
    head = subprocess.run(["git", "-C", REPO, "rev-parse", "HEAD"], capture_output=True, text=True).stdout.strip()
    ck.eq("repository at the pinned commit", head, COMMIT)
    failed = ck.failed()

    tests = []
    if not a.skip_corruptions:
        for name, r, w, need_boot in corruptions(rec, raw):
            try:
                c2, _ = validate(r, w, need_boot, cache)
                bad = c2.failed()
                tests.append({"name": name, "rejected": bool(bad), "first_failed_check": bad[0]["name"] if bad else None})
            except Exception as exc:  # a corruption that breaks parsing or a lookup is rejected
                tests.append({"name": name, "rejected": True, "first_failed_check": f"raised {type(exc).__name__}: {exc}"[:200]})

    out = {
        "validator": "validate/validate_amendment1.py",
        "record": a.record,
        "label": "second implementation of AMENDMENT-1 (post hoc, released-output replay)",
        "inputs": {a.record: sha(rec_bytes), **{k: sha(v) for k, v in sorted(raw.items())
                                                if not k.endswith(".json") or "result-20" in k}},
        "n_raw_inputs": len(raw),
        "bootstrap": {"resamples": N_BOOT, "resampling_stream": STREAM, "method": "cluster index draws with "
                      "random.Random, linear-interpolation 2.5 and 97.5 percentiles; compared with the record within "
                      "max(0.03, 1/n) for strata of at least 20 clusters and one 1/n_clusters step below that"},
        "passed": not failed and (a.skip_corruptions or all(t["rejected"] for t in tests)),
        "n_checks": len(ck.items),
        "n_failed": len(failed),
        "failed": failed[:50],
        "checks": ck.items,
        "corruption_tests": tests,
        "recomputed": recomputed,
    }
    os.makedirs(os.path.dirname(out_path), exist_ok=True)
    with open(out_path, "x") as f:
        json.dump(out, f, indent=1)
    print(json.dumps({"passed": out["passed"], "n_checks": out["n_checks"], "n_failed": out["n_failed"],
                      "corruptions_rejected": f"{sum(t['rejected'] for t in tests)} of {len(tests)}",
                      "failed": [c["name"] + ": " + c["detail"] for c in failed[:15]],
                      "not_rejected": [t["name"] for t in tests if not t["rejected"]]}, indent=1))


if __name__ == "__main__":
    main()
