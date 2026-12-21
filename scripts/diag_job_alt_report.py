"""Authored diagnostic, not sealed: Table 1 JOB values and the no-good list labels under each released JOB perf report.

Reads the per-query features from results/primary/primary.json and every JOB perf report at the pinned commit.
Writes results/diagnostics/job-alt-report.json. Descriptive only; no interval.
"""
import csv
import glob
import hashlib
import json
import math
import os

PKG = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
REPO = os.environ.get("TTJ_REPO", os.path.join(os.path.dirname(os.path.dirname(PKG)), "cache", "src", "xxks-kkk__treetracker"))
JOB_DIR = os.path.join(REPO, "results/job/with_predicates/hj_ordering_hj")
OUT = os.path.join(PKG, "results/diagnostics/job-alt-report.json")


def table1(hdr, d, queries):
    ups = []
    for q in queries:
        i = hdr.index("Query" + q)
        ups.append((round(float(d["HASH_JOIN"][i]) / float(d["TTJHP"][i]), 1), q))
    gm = math.exp(sum(math.log(u) for u, _ in ups) / len(ups))
    return {"average": round(gm, 4), "max": max(ups), "min": min(ups)}


def main():
    primary = json.load(open(os.path.join(PKG, "results/primary/primary.json")))
    job = [x for x in primary["per_query"] if x["bench"] == "job"]
    queries = [x["query"] for x in job]
    reports = []
    for path in sorted(glob.glob(os.path.join(JOB_DIR, "*_perf_report.csv"))):
        rows = list(csv.reader(open(path)))
        hdr, d = rows[0], {r[0]: r for r in rows[1:]}
        name = os.path.basename(path)
        if not all(("Query" + q) in hdr for q in queries) or not {"TTJHP", "TTJHP_NO_NG", "HASH_JOIN"} <= set(d):
            reports.append({"file": name, "usable": False})
            continue
        try:
            helps = {q: float(d["TTJHP"][hdr.index("Query" + q)]) < float(d["TTJHP_NO_NG"][hdr.index("Query" + q)]) for q in queries}
            t1 = table1(hdr, d, queries)
        except ValueError:
            reports.append({"file": name, "usable": False})
            continue
        reports.append({
            "file": name,
            "usable": True,
            "sha256": hashlib.sha256(open(path, "rb").read()).hexdigest(),
            "n": len(job),
            "label_agrees_with_primary": sum(helps[x["query"]] == x["helps"] for x in job),
            "always_keep_correct": sum(helps.values()),
            "r2_correct": sum((x["m"] >= 1.5) == helps[x["query"]] for x in job),
            "table1_ttj_over_hj": {"average": t1["average"], "max": t1["max"][0], "max_query": t1["max"][1],
                                   "min": t1["min"][0], "min_query": t1["min"][1]},
            "ratio_16b": round(float(d["HASH_JOIN"][hdr.index("Query16b")]) / float(d["TTJHP"][hdr.index("Query16b")]), 3),
            "ratio_11b": round(float(d["HASH_JOIN"][hdr.index("Query11b")]) / float(d["TTJHP"][hdr.index("Query11b")]), 3),
        })
    os.makedirs(os.path.dirname(OUT), exist_ok=True)
    json.dump({"label": "authored diagnostic", "sealed": False, "reports": reports}, open(OUT, "w"), indent=1)
    for r in reports:
        print(r)


if __name__ == "__main__":
    main()
