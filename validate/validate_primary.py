"""Second implementation of the sealed primary analysis (PROTOCOL.md), written from the protocol and the released CSVs.

Standard library only. It does not import anything from src/ or scripts/. It recomputes every per-query label and
feature, both rule accuracies, the better constant, the primary endpoint, every secondary count, the Table 1 replay
and the zero-overhead counts from the raw files, checks identities, the cohort split, the clusters and every input
hash, then plants corruptions in copies of the record and of the raw bytes and requires each one to be rejected.

Usage: python3 validate/validate_primary.py --record results/primary/primary.json --out results/primary-validation.json
"""
import argparse
import copy
import csv
import hashlib
import io
import json
import math
import os
import random
import re
import subprocess
import sys

PKG = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
REPO = os.environ.get("TTJ_REPO", os.path.join(os.path.dirname(os.path.dirname(PKG)), "cache", "src", "xxks-kkk__treetracker"))
COMMIT = "4b82d9353812fe5612d5fca9111c465fa9b0ca5a"

PERF = {
    "job": "results/job/with_predicates/hj_ordering_hj/2025-02-23T02:27:39.886971Z_perf_report.csv",
    "tpch": "results/tpch/with_predicates/hj_ordering_hj/2025-02-24T22:31:49.878671Z_perf_report.csv",
}
STATS_DIR = "results/others/simple-cost-model-with-predicates/hj_ordering_hj"
ALGOS = ("HASH_JOIN", "TTJHP", "TTJHP_NO_NG", "Yannakakis1Pass")
KAPPA, TAU, MARGIN = 1.5, 250.0, 0.15
MATERIAL = math.log(1.05)
N_BOOT, STREAM = 10000, 7_101_2026
REL = 1e-9


def stats_path(bench, algo):
    return f"{STATS_DIR}/{bench}/{algo}_{bench.upper()}_aggregagateStatistics.csv"


def sha(b):
    return hashlib.sha256(b).hexdigest()


def read_raw():
    files = list(PERF.values()) + [stats_path(b, a) for b in ("job", "tpch") for a in ALGOS]
    return {f: open(os.path.join(REPO, f), "rb").read() for f in files}


def table(raw_bytes):
    rows = list(csv.reader(io.StringIO(raw_bytes.decode())))
    head = rows[0][1:]
    return head, {r[0]: dict(zip(head, r[1:])) for r in rows[1:]}


def qname(bench, col):
    """Perf/counter column to cohort query id. TPC-H 7a/7b and 19a/19b/19c fold into 7 and 19."""
    m = re.fullmatch(r"Query(\d+)([a-z]?)(W?)", col)
    if not m:
        raise ValueError(col)
    num, letter, _ = m.groups()
    return num + letter if bench == "job" else num


def cluster(bench, q):
    return f"{bench}:{re.match(r'\d+', q).group(0)}"


def load_bench(raw, bench):
    order, perf = table(raw[PERF[bench]])
    perf = {a: {qname(bench, c): float(v) for c, v in perf[a].items()} for a in ALGOS}
    queries = []
    for c in order:
        q = qname(bench, c)
        if q not in queries:
            queries.append(q)
    stats = {}
    for a in ALGOS:
        _, t = table(raw[stats_path(bench, a)])
        agg = {}
        for stat, row in t.items():
            for c, v in row.items():
                q = qname(bench, c)
                agg.setdefault(stat, {}).setdefault(q, 0)
                agg[stat][q] += int(v)
        stats[a] = agg
    return queries, perf, stats


def recompute_rows(raw):
    rows, extra = [], {}
    for bench in ("job", "tpch"):
        queries, perf, st = load_bench(raw, bench)
        ng, no = st["TTJHP"], st["TTJHP_NO_NG"]
        for q in queries:
            if ng["rkRelationSize"][q] != no["rkRelationSize"][q]:
                raise ValueError(f"root size differs between variants for {bench} {q}")
            red = no["totalIntermediateResultsProducedWithoutNULL"][q] - ng["totalIntermediateResultsProducedWithoutNULL"][q]
            rk, ngs = ng["rkRelationSize"][q], ng["noGoodListSize"][q]
            t_ng, t_no = perf["TTJHP"][q], perf["TTJHP_NO_NG"][q]
            rows.append({"bench": bench, "query": q, "cluster": cluster(bench, q),
                         "r": red / ngs if ngs else None, "m": red / rk if rk else 0.0,
                         "t_ng": t_ng, "t_no_ng": t_no, "t_hj": perf["HASH_JOIN"][q],
                         "t_ya": perf["Yannakakis1Pass"][q], "log_gain": math.log(t_no / t_ng), "helps": t_ng < t_no})
        extra[bench] = {
            "table1_ttj_over_hj": table1(perf, queries, "HASH_JOIN"),
            "table1_ttj_over_ya": table1(perf, queries, "Yannakakis1Pass"),
            "zero_overhead_ttj": overhead(st, queries, "TTJHP"),
            "zero_overhead_ttj_no_ng": overhead(st, queries, "TTJHP_NO_NG"),
        }
    return rows, extra


def table1(perf, queries, base):
    sp = {q: round(perf[base][q] / perf["TTJHP"][q], 1) for q in queries}
    mx = max(queries, key=lambda q: sp[q])
    mn = min(queries, key=lambda q: sp[q])
    return {"average": math.exp(sum(math.log(v) for v in sp.values()) / len(sp)), "max": sp[mx], "max_query": mx,
            "min": sp[mn], "min_query": mn, "n": len(queries)}


def overhead(st, queries, algo):
    a, h = st[algo]["numberOfHashTableProbe"], st["HASH_JOIN"]["numberOfHashTableProbe"]
    return {"n": len(queries), "above": sum(a[q] > h[q] for q in queries),
            "equal": sum(a[q] == h[q] for q in queries), "below": sum(a[q] < h[q] for q in queries)}


def keep(row, rule):
    kind, thr = rule
    if kind == "R2":
        return row["m"] >= thr
    return row["r"] is not None and row["r"] >= thr


def acc_parts(rows, rule):
    correct = sum(keep(x, rule) == x["helps"] for x in rows)
    helps = sum(x["helps"] for x in rows)
    n = len(rows)
    return correct, helps, n


def delta(rows, rule):
    c, h, n = acc_parts(rows, rule)
    return c / n - max(h, n - h) / n


def by_cluster(rows):
    out = {}
    for x in rows:
        out.setdefault(x["cluster"], []).append(x)
    return list(out.values())


def boot(rows, stat, stream):
    groups = by_cluster(rows)
    rng = random.Random(stream)
    vals = []
    for _ in range(N_BOOT):
        pick = [x for _ in groups for x in groups[rng.randrange(len(groups))]]
        vals.append(stat(pick))
    vals.sort()
    return [vals[int(0.025 * (N_BOOT - 1))], vals[int(math.ceil(0.975 * (N_BOOT - 1)))]]


def verdict(ci):
    if ci[0] > 0:
        return "rule better than the better constant"
    if ci[1] < 0:
        return "rule worse than the better constant"
    if -MARGIN <= ci[0] and ci[1] <= MARGIN:
        return "tie"
    return "inconclusive"


def geo(xs):
    return math.exp(sum(math.log(v) for v in xs) / len(xs))


def time_on_over_rule(rows, rule):
    return geo([x["t_ng"] / (x["t_ng"] if keep(x, rule) else x["t_no_ng"]) for x in rows])


def time_on_over_oracle(rows):
    return geo([x["t_ng"] / min(x["t_ng"], x["t_no_ng"]) for x in rows])


class Checks:
    def __init__(self):
        self.items = []

    def add(self, name, ok, detail=""):
        self.items.append({"name": name, "ok": bool(ok), "detail": detail})

    def close(self, name, got, want, tol=REL, detail=""):
        ok = got is not None and want is not None and math.isclose(got, want, rel_tol=tol, abs_tol=tol)
        self.add(name, ok, detail or f"record {got!r}, recomputed {want!r}")

    def passed(self):
        return all(c["ok"] for c in self.items)


def check_block(ck, label, blk, rows, rule, stream=None, ci_tol=None):
    c, h, n = acc_parts(rows, rule)
    ck.add(f"{label}: n_queries", blk.get("n_queries") == n, f"{blk.get('n_queries')} vs {n}")
    ck.add(f"{label}: n_clusters", blk.get("n_clusters") == len(by_cluster(rows)), f"{blk.get('n_clusters')} vs {len(by_cluster(rows))}")
    ck.add(f"{label}: n_keep_correct equals rule-correct count", blk.get("n_keep_correct") == c, f"{blk.get('n_keep_correct')} vs {c}")
    ck.close(f"{label}: acc_rule", blk.get("acc_rule"), c / n)
    ck.close(f"{label}: acc_const", blk.get("acc_const"), max(h, n - h) / n)
    ck.close(f"{label}: share_helps", blk.get("share_helps"), h / n)
    ck.close(f"{label}: delta", blk.get("delta"), c / n - max(h, n - h) / n)
    ci = blk.get("ci95") or [None, None]
    ck.add(f"{label}: interval ordered and contains the point", ci[0] is not None and ci[0] <= blk.get("delta", float("nan")) <= ci[1], str(ci))
    ck.add(f"{label}: verdict follows the protocol bands", blk.get("verdict") == verdict(ci), f"{blk.get('verdict')!r} vs {verdict(ci)!r}")
    if stream is not None:
        mine = boot(rows, lambda s: delta(s, rule), stream)
        ok = all(abs(a - b) <= ci_tol for a, b in zip(ci, mine))
        ck.add(f"{label}: interval within {ci_tol} of a separate 10,000-resample cluster bootstrap", ok, f"record {ci}, second implementation {mine}")
    return c, h, n


def validate(rec, raw, recorded_hashes_must_match_files=True, with_boot=True):
    ck = Checks()
    file_hash = {f: sha(b) for f, b in raw.items()}
    ih = rec.get("inputs_sha256", {})
    for f, h in file_hash.items():
        ck.add(f"input hash {f.split('/')[-1]}", ih.get(f) == h, f"record {str(ih.get(f))[:12]}, file {h[:12]}")
    ck.add("record commit is the pinned commit", rec.get("commit") == COMMIT, str(rec.get("commit")))

    try:
        rows, extra = recompute_rows(raw)
    except Exception as e:  # noqa: BLE001
        ck.add("raw files parse into the cohort", False, repr(e))
        return ck
    pq = rec.get("per_query", [])
    keys = [(x.get("bench"), x.get("query")) for x in pq]
    mine_keys = [(x["bench"], x["query"]) for x in rows]
    ck.add("cohort: 113 JOB plus 13 TPC-H queries, no SSB", sum(b == "job" for b, _ in mine_keys) == 113 and sum(b == "tpch" for b, _ in mine_keys) == 13 and len(mine_keys) == 126, f"{len(mine_keys)} recomputed")
    ck.add("per_query has the same members as the raw cohort", sorted(keys) == sorted(mine_keys) and len(set(keys)) == len(keys), f"{len(keys)} rows, {len(set(keys))} distinct")
    ck.add("per_query rows follow the perf report column order", keys == mine_keys, "")
    ck.add("cohort clusters: 33 JOB templates plus 13 TPC-H queries", len(by_cluster(rows)) == 46, str(len(by_cluster(rows))))
    ref = {(x["bench"], x["query"]): x for x in rows}
    bad = []
    for x in pq:
        y = ref.get((x.get("bench"), x.get("query")))
        if y is None:
            continue
        for k in ("cluster", "helps"):
            if x.get(k) != y[k]:
                bad.append(f"{x['bench']}:{x['query']} {k}")
        for k in ("m", "t_ng", "t_no_ng", "t_hj", "log_gain"):
            if not math.isclose(x.get(k, float("nan")), y[k], rel_tol=REL, abs_tol=REL):
                bad.append(f"{x['bench']}:{x['query']} {k}")
        if (x.get("r") is None) != (y["r"] is None) or (y["r"] is not None and not math.isclose(x["r"], y["r"], rel_tol=REL)):
            bad.append(f"{x['bench']}:{x['query']} r")
        if x.get("helps") is not None and x.get("t_ng") is not None and x["helps"] != (x["t_ng"] < x["t_no_ng"]):
            bad.append(f"{x['bench']}:{x['query']} helps disagrees with its own timings")
    ck.add("per-query labels and features equal the recomputation", not bad, "; ".join(bad[:8]))

    sec = rec.get("secondary", {})
    s = 20261301 if with_boot else None
    c2, h, n = check_block(ck, "primary R2", rec.get("primary", {}), rows, ("R2", KAPPA), s, 0.03)
    ck.add("primary rule label is R2", rec.get("primary", {}).get("rule") == "R2", "")
    c1, _, _ = check_block(ck, "R1_all", sec.get("R1_all", {}), rows, ("R1", TAU), s and s + 1, 0.03)
    mat = [x for x in rows if abs(x["log_gain"]) >= MATERIAL]
    check_block(ck, "R2_material", sec.get("R2_material", {}), mat, ("R2", KAPPA), s and s + 2, 0.05)
    check_block(ck, "R1_material", sec.get("R1_material", {}), mat, ("R1", TAU), s and s + 3, 0.05)
    ck.close("material threshold is ln 1.05", sec.get("R2_material", {}).get("material"), MATERIAL)
    job = [x for x in rows if x["bench"] == "job"]
    check_block(ck, "R2_job_only", sec.get("R2_job_only", {}), job, ("R2", KAPPA), s and s + 4, 0.03)
    for name, rule in (("R1_tau_182", ("R1", 182.0)), ("R1_tau_318", ("R1", 318.0)), ("R2_kappa_1.25", ("R2", 1.25)), ("R2_kappa_1.75", ("R2", 1.75))):
        check_block(ck, name, sec.get(name, {}), rows, rule)

    p = sec.get("R2_vs_R1", {})
    k2 = [keep(x, ("R2", KAPPA)) == x["helps"] for x in rows]
    k1 = [keep(x, ("R1", TAU)) == x["helps"] for x in rows]
    only2 = sum(a and not b for a, b in zip(k2, k1))
    only1 = sum(b and not a for a, b in zip(k2, k1))
    ck.close("R2_vs_R1: diff", p.get("diff"), (c2 - c1) / n)
    ck.add("R2_vs_R1: discordant counts", p.get("only_b_correct") == only2 and p.get("only_a_correct") == only1 and p.get("n") == n, f"record {p.get('only_b_correct')}/{p.get('only_a_correct')}, recomputed {only2}/{only1}")
    ck.add("R2_vs_R1: discordant identity only2 minus only1 equals correct-count difference", only2 - only1 == c2 - c1, f"{only2}-{only1} vs {c2}-{c1}")
    ck.add("R2_vs_R1: at or above the discordant floor of 10", only2 + only1 >= 10, str(only2 + only1))
    if with_boot:
        pair = lambda sm: (sum(keep(x, ("R2", KAPPA)) == x["helps"] for x in sm) - sum(keep(x, ("R1", TAU)) == x["helps"] for x in sm)) / len(sm)
        mine = boot(rows, pair, s + 5)
        ck.add("R2_vs_R1: interval within 0.03 of a separate bootstrap", all(abs(a - b) <= 0.03 for a, b in zip(p.get("ci95", [9, 9]), mine)), f"record {p.get('ci95')}, second implementation {mine}")

    for name, rule in (("time_R2", ("R2", KAPPA)), ("time_R1", ("R1", TAU))):
        t = sec.get(name, {})
        ck.close(f"{name}: on_over_rule", t.get("on_over_rule"), time_on_over_rule(rows, rule))
        ck.close(f"{name}: on_over_oracle", t.get("on_over_oracle"), time_on_over_oracle(rows))
        ck.add(f"{name}: oracle identity (always-on over oracle is at least 1)", t.get("on_over_oracle", 0) >= 1.0, "")
        if with_boot:
            m1 = boot(rows, lambda sm: time_on_over_rule(sm, rule), s + 6)
            m2 = boot(rows, time_on_over_oracle, s + 7)
            ok = all(abs(a - b) <= 0.005 for a, b in zip(t.get("on_over_rule_ci95", [9, 9]) + t.get("on_over_oracle_ci95", [9, 9]), m1 + m2))
            ck.add(f"{name}: intervals within 0.005 of a separate bootstrap", ok, f"record {t.get('on_over_rule_ci95')} {t.get('on_over_oracle_ci95')}, second implementation {m1} {m2}")

    pb = sec.get("per_benchmark", {})
    for bench in ("job", "tpch"):
        for k, want in extra[bench].items():
            got = pb.get(bench, {}).get(k, {})
            ok = set(got) == set(want) and all(math.isclose(got[f], want[f], rel_tol=REL) if isinstance(want[f], float) else got[f] == want[f] for f in want)
            ck.add(f"{bench} {k}", ok, f"record {got}, recomputed {want}")
        zo = extra[bench]["zero_overhead_ttj"]
        ck.add(f"{bench}: zero-overhead counts sum to n", zo["above"] + zo["equal"] + zo["below"] == zo["n"], "")
    ck.add("Theorem 4.10 bound: TTJ never above HJ in probes on the cohort", all(extra[b]["zero_overhead_ttj"]["above"] == 0 for b in extra), "")
    return ck


def corruptions(rec, raw):
    """Each entry: name, corrupted record, corrupted raw bytes. Every one must fail validation."""
    out = []

    def mut(name, fn, raw_fn=None):
        r = copy.deepcopy(rec)
        fn(r)
        rb = dict(raw)
        if raw_fn:
            raw_fn(rb)
        out.append((name, r, rb))

    def swap_rows(r):
        r["per_query"][0], r["per_query"][1] = r["per_query"][1], r["per_query"][0]

    def swap_scores(r):
        a, b = r["per_query"][5], r["per_query"][90]
        a["t_ng"], b["t_ng"] = b["t_ng"], a["t_ng"]

    def flip(r):
        r["per_query"][3]["helps"] = not r["per_query"][3]["helps"]

    def flip_and_time(r):
        x = r["per_query"][3]
        x["helps"] = not x["helps"]
        x["t_ng"], x["t_no_ng"] = x["t_no_ng"], x["t_ng"]

    def drop(r):
        r["per_query"].pop(40)

    def add_ssb(r):
        x = copy.deepcopy(r["per_query"][0])
        x.update(bench="ssb", query="2.1", cluster="ssb:2")
        r["per_query"].append(x)

    def move_cluster(r):
        r["per_query"][0]["cluster"] = "job:2"

    def raw_score(rb):
        f = PERF["job"]
        lines = rb[f].decode().split("\n")
        i = next(k for k, ln in enumerate(lines) if ln.startswith("TTJHP,"))
        cells = lines[i].split(",")
        cells[1] = str(float(cells[1]) * 1.2)
        lines[i] = ",".join(cells)
        rb[f] = "\n".join(lines).encode()

    def raw_reorder(rb):
        f = PERF["tpch"]
        lines = rb[f].decode().split("\n")
        i = next(k for k, ln in enumerate(lines) if ln.startswith("TTJHP,"))
        cells = lines[i].split(",")
        cells[1], cells[2] = cells[2], cells[1]
        lines[i] = ",".join(cells)
        rb[f] = "\n".join(lines).encode()

    def bump(path, eps):
        def f(r):
            o = r
            for k in path[:-1]:
                o = o[k]
            o[path[-1]] += eps
        return f

    mut("reorder: swap two per-query rows", swap_rows)
    mut("reorder: swap TTJ times between two queries", swap_scores)
    mut("reorder: swap two TTJ timing cells in the raw TPC-H perf report", lambda r: None, raw_reorder)
    mut("score change: primary delta +0.01", bump(["primary", "delta"], 0.01))
    mut("score change: R2 accuracy +1/126", bump(["primary", "acc_rule"], 1 / 126))
    mut("score change: one per-query TTJ time x1.01", lambda r: r["per_query"][7].__setitem__("t_ng", r["per_query"][7]["t_ng"] * 1.01))
    mut("score change: one raw TTJ timing x1.2 with record unchanged", lambda r: None, raw_score)
    mut("score change: time_R2 on_over_rule +0.001", bump(["secondary", "time_R2", "on_over_rule"], 0.001))
    mut("count change: n_keep_correct +1", bump(["primary", "n_keep_correct"], 1))
    mut("count change: discordant only_b_correct +1", bump(["secondary", "R2_vs_R1", "only_b_correct"], 1))
    mut("count change: zero-overhead above +1 on JOB", bump(["secondary", "per_benchmark", "job", "zero_overhead_ttj", "above"], 1))
    mut("membership change: drop one query", drop)
    mut("membership change: add an SSB query", add_ssb)
    mut("membership change: move a query to another cluster", move_cluster)
    mut("membership change: n_clusters 45", bump(["primary", "n_clusters"], -1))
    mut("label flip: one query's helps", flip)
    mut("label flip: helps and both times swapped together", flip_and_time)
    mut("hash change: one input sha256", lambda r: r["inputs_sha256"].__setitem__(PERF["job"], "0" * 64))
    mut("interval change: lower bound above the point", lambda r: r["primary"].__setitem__("ci95", [r["primary"]["delta"] + 0.01, r["primary"]["ci95"][1]]))
    mut("verdict change: primary called a tie", lambda r: r["primary"].__setitem__("verdict", "tie"))
    return out


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--record", default="results/primary/primary.json")
    ap.add_argument("--out", default="results/primary-validation.json")
    a = ap.parse_args()
    rec_path = os.path.join(PKG, a.record)
    out_path = os.path.join(PKG, a.out)
    rec_bytes = open(rec_path, "rb").read()
    rec = json.loads(rec_bytes)
    raw = read_raw()
    head = subprocess.run(["git", "-C", REPO, "rev-parse", "HEAD"], capture_output=True, text=True).stdout.strip()
    dirty = subprocess.run(["git", "-C", REPO, "status", "--porcelain", "--", "results"], capture_output=True, text=True).stdout.strip()

    ck = validate(rec, raw)
    off = [f for f, h in rec.get("inputs_sha256", {}).items() if not os.path.exists(os.path.join(REPO, f)) or sha(open(os.path.join(REPO, f), "rb").read()) != h]
    ck.add(f"every recorded input hash ({len(rec.get('inputs_sha256', {}))} files, SSB included) matches the file on disk", not off, ", ".join(off))
    ck.add("repository HEAD is the pinned commit", head == COMMIT, head)
    ck.add("repository results/ tree is clean", dirty == "", dirty[:200])
    seal = json.load(open(os.path.join(PKG, "results", "freeze.json")))
    changed = [f for f, h in seal["files"].items() if not os.path.exists(os.path.join(PKG, f)) or sha(open(os.path.join(PKG, f), "rb").read()) != h]
    ck.add("seal: every sealed file matches its sha256", not changed, ", ".join(changed))

    tests = []
    for name, r, rb in corruptions(rec, raw):
        res = validate(r, rb, with_boot=False)
        failed = [c["name"] for c in res.items if not c["ok"]]
        tests.append({"name": name, "rejected": bool(failed), "failed_checks": failed[:4]})

    rows, _ = recompute_rows(raw)
    c, h, n = acc_parts(rows, ("R2", KAPPA))
    out = {
        "validator": "validate/validate_primary.py",
        "label": "separately implemented local validation",
        "scope": "analysis of the released measurements only (PROTOCOL.md Validation scope); the authors' timings are not re-measured",
        "inputs": {os.path.relpath(rec_path, PKG): sha(rec_bytes), **{f"<repo>/{f}": sha(b) for f, b in raw.items()}},
        "passed": ck.passed() and all(t["rejected"] for t in tests),
        "n_checks": len(ck.items),
        "n_failed": sum(not x["ok"] for x in ck.items),
        "checks": ck.items,
        "corruption_tests": tests,
        "recomputed": {
            "primary_endpoint": c / n - max(h, n - h) / n,
            "primary_endpoint_fraction": f"{c}/{n} - {max(h, n - h)}/{n} = {c - max(h, n - h)}/{n}",
            "acc_R2": c / n, "acc_better_constant": max(h, n - h) / n, "n_queries": n,
            "n_clusters": len(by_cluster(rows)), "n_helps": h,
        },
    }
    with open(out_path, "x") as f:
        json.dump(out, f, indent=1)
    print(json.dumps({k: out[k] for k in ("passed", "n_checks", "n_failed", "recomputed")}, indent=1))
    print("corruptions rejected:", sum(t["rejected"] for t in tests), "of", len(tests))
    for x in ck.items:
        if not x["ok"]:
            print("FAILED:", x["name"], x["detail"])
    sys.exit(0 if out["passed"] else 1)


if __name__ == "__main__":
    main()
