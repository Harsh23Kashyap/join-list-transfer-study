"""AMENDMENT-1 run (post hoc, released data). Refuses to run if either seal is broken or the output exists."""
import argparse
import glob
import json
import os
import subprocess
import sys
import time

import _common  # noqa: F401

import amendment1 as a1
import analysis as an
import ttj_data as td
from prt import integrity

PRIMARY_JOB = td.PERF["job"]
TABLE1_JOB = "results/job/with_predicates/hj_ordering_hj/2024-12-22T01:26:27.330740Z_perf_report.csv"
SEALS = ("results/freeze.json", "results/amendment-1-freeze.json")


def rules_all():
    rules = ["always_keep", "always_omit", "R2"]
    for d in a1.DEFS:
        for tau in a1.TAUS:
            rules += [f"R1_{d}_{int(tau)}_fwd", f"R1_{d}_{int(tau)}_rev", f"R1_{d}_{int(tau)}_rev_emptykeep"]
    return rules


SWEEP_RULES = ["R2", "R1_D1_250_fwd", "R1_D1_250_rev", "always_omit"]


def spread(values):
    v = sorted(values)
    return {"min": v[0], "median": v[len(v) // 2] if len(v) % 2 else (v[len(v) // 2 - 1] + v[len(v) // 2]) / 2,
            "max": v[-1], "n_reports": len(v)}


def run(pkg, out_dir):
    for s in SEALS:
        broken = integrity.check_seal(pkg, s)
        if broken:
            sys.exit(f"seal check failed ({s}): " + "; ".join(broken))
    head = subprocess.run(["git", "-C", td.REPO, "rev-parse", "HEAD"], capture_output=True, text=True).stdout.strip()
    if head != td.COMMIT:
        sys.exit(f"repository at {head}, expected {td.COMMIT}")
    out_path = os.path.join(out_dir, "amendment-1.json")
    if os.path.exists(out_path):
        sys.exit(f"{out_path} exists; results are never overwritten")
    os.makedirs(out_dir, exist_ok=True)
    progress = os.path.join(out_dir, "progress.jsonl")
    integrity.append_progress(progress, {"t": time.time(), "event": "start", "commit": head})

    rows, stats = [], {}
    for bench in ("job", "tpch"):
        perf, stats[bench] = td.load_perf(bench), td.load_stats(bench)
        rows += an.build_rows(bench, perf, stats[bench], td.template)
    dec = [a1.decisions(x, stats[x["bench"]]) for x in rows]
    helps = [x["helps"] for x in rows]
    t_ng, t_no = [x["t_ng"] for x in rows], [x["t_no_ng"] for x in rows]
    res = {"label": "AMENDMENT-1, post hoc, released-output replay", "commit": head,
           "computed_at": time.strftime("%Y-%m-%dT%H:%M:%S%z"), "n_boot": a1.N_BOOT, "stream": a1.STREAM,
           "margin": a1.MARGIN}

    # A1 and A2 and A5: every rule against fixed always-keep and the better constant, pooled and per benchmark.
    res["primary_report"] = a1.strata(rows, helps, t_ng, t_no, dec, rules_all())
    res["r_undefined"] = {b: sum(1 for x, d in zip(rows, dec) if x["bench"] == b
                                 and a1.r_value(stats[b], x["query"], "D1") is None) for b in ("job", "tpch")}
    integrity.append_progress(progress, {"t": time.time(), "event": "primary_report"})

    # A3: every usable JOB perf report as a replicate of the labels; TPC-H labels from the sealed report.
    job_rows = [x for x in rows if x["bench"] == "job"]
    job_q = [x["query"] for x in job_rows]
    tp_rows = [x for x in rows if x["bench"] == "tpch"]
    sweep = []
    for path in sorted(glob.glob(os.path.join(td.REPO, a1.JOB_DIR, "*_perf_report.csv"))):
        rel = os.path.relpath(path, td.REPO)
        t = a1.report_times(rel, "job", job_q)
        if t is None:
            sweep.append({"file": os.path.basename(rel), "usable": False})
            continue
        h_job = [t["TTJHP"][q] < t["TTJHP_NO_NG"][q] for q in job_q]
        d_job = [a1.decisions(x, stats["job"]) for x in job_rows]
        job_t = ([t["TTJHP"][q] for q in job_q], [t["TTJHP_NO_NG"][q] for q in job_q])
        entry = {"file": os.path.basename(rel), "usable": True, "sha256": integrity.sha256_file(path),
                 "is_primary": rel == PRIMARY_JOB, "is_table1_match": rel == TABLE1_JOB,
                 "labels_agree_with_primary": int(sum(h == x["helps"] for h, x in zip(h_job, job_rows))),
                 "job": a1.endpoints(job_rows, h_job, job_t[0], job_t[1], d_job, SWEEP_RULES),
                 "pooled_with_tpch": a1.endpoints(job_rows + tp_rows, h_job + [x["helps"] for x in tp_rows],
                                                  job_t[0] + [x["t_ng"] for x in tp_rows],
                                                  job_t[1] + [x["t_no_ng"] for x in tp_rows],
                                                  d_job + [a1.decisions(x, stats["tpch"]) for x in tp_rows],
                                                  SWEEP_RULES)}
        sweep.append(entry)
        integrity.append_progress(progress, {"t": time.time(), "event": "report", "file": entry["file"]})
    usable = [e for e in sweep if e["usable"]]
    summary = {}
    for scope in ("job", "pooled_with_tpch"):
        summary[scope] = {"always_keep_correct": spread([e[scope]["always_keep_correct"] for e in usable]),
                          "on_over_oracle": spread([e[scope]["oracle_gap"]["on_over_oracle"] for e in usable])}
        for r in SWEEP_RULES:
            for k in ("delta_vs_always_keep", "delta_vs_better_constant", "n_correct"):
                summary[scope][f"{r}.{k}"] = spread([e[scope]["rules"][r][k] for e in usable])
            for k in ("verdict_vs_always_keep", "verdict_vs_better_constant"):
                vs = [e[scope]["rules"][r][k] for e in usable]
                summary[scope][f"{r}.{k}"] = {v: vs.count(v) for v in sorted(set(vs))}
    res["report_sweep"] = {"reports": sweep, "n_usable": len(usable), "summary": summary}

    # A4: JMH non-overlap labels on the sealed reports and on the Table 1 report.
    tp_q = [x["query"] for x in tp_rows]
    jm = {}
    for name, path, bench, directory, qs in (
            ("job_primary", PRIMARY_JOB, "job", a1.JOB_DIR, job_q),
            ("job_table1", TABLE1_JOB, "job", a1.JOB_DIR, job_q),
            ("tpch_primary", td.PERF["tpch"], "tpch", a1.TPCH_DIR, tp_q)):
        t = a1.report_times(path, bench, qs)
        err, prov = a1.jmh_errors(path, bench, directory, qs)
        jm[name] = {"t": t, "err": err, "provenance": prov, "decided": a1.non_overlap(t, err, qs)}
    res["jmh_provenance"] = {k: {alg: sorted({p.get("file", "unmatched") for p in v["provenance"][alg].values()})
                                 for alg in ("TTJHP", "TTJHP_NO_NG")} for k, v in jm.items()}
    res["jmh_unmatched"] = {k: [q for alg in ("TTJHP", "TTJHP_NO_NG") for q, p in v["provenance"][alg].items()
                                if p["how"] == "unmatched"] for k, v in jm.items()}
    res["jmh_combined"] = {k: {alg: {q: p for q, p in v["provenance"][alg].items() if p["how"] in ("sum", "mean")}
                               for alg in ("TTJHP", "TTJHP_NO_NG")} for k, v in jm.items()}
    nov = {}
    for label, jname in (("primary_reports", "job_primary"), ("table1_job_report", "job_table1")):
        sel, h, a, b, dd = [], [], [], [], []
        for x, d in zip(rows, dec):
            src = jm[jname] if x["bench"] == "job" else jm["tpch_primary"]
            if src["decided"][x["query"]]:
                sel.append(x)
                h.append(src["t"]["TTJHP"][x["query"]] < src["t"]["TTJHP_NO_NG"][x["query"]])
                a.append(src["t"]["TTJHP"][x["query"]])
                b.append(src["t"]["TTJHP_NO_NG"][x["query"]])
                dd.append(d)
        counts = {bn: {"decided": sum(1 for x in sel if x["bench"] == bn),
                       "of": sum(1 for x in rows if x["bench"] == bn),
                       "undetermined": sum(1 for x in rows if x["bench"] == bn and
                                           (jm[jname] if bn == "job" else jm["tpch_primary"])["decided"][x["query"]] is None)}
                  for bn in ("job", "tpch")}
        nov[label] = {"counts": counts, "strata": a1.strata(sel, h, a, b, dd, ["R2", "R1_D1_250_fwd", "R1_D1_250_rev",
                                                                               "always_omit"])}
    res["jmh_non_overlap"] = nov
    integrity.append_progress(progress, {"t": time.time(), "event": "jmh"})

    # A6: reconciliations.
    rec = {}
    ssb_perf, ssb_stats = td.load_perf("ssb"), td.load_stats("ssb")
    ssb_rows = an.build_rows("ssb", ssb_perf, ssb_stats, td.template)
    rec["ssb"] = {"n": len(ssb_rows), "list_helps": sum(x["helps"] for x in ssb_rows),
                  "list_hurts": sum(not x["helps"] for x in ssb_rows),
                  "R1_D1_250_fwd_correct": sum(an.rule_keep(x["r"]) == x["helps"] for x in ssb_rows),
                  "R1_D1_250_rev_correct": sum((x["r"] is not None and x["r"] < 250) == x["helps"] for x in ssb_rows),
                  "always_keep_correct": sum(x["helps"] for x in ssb_rows),
                  "always_omit_correct": sum(not x["helps"] for x in ssb_rows)}
    rerun = json.load(open(os.path.join(pkg, "results/rerun.json")))
    files = sorted({d.split(".json")[0] + ".json" for d in rerun.get("differences", [])})
    rec["rerun_differences"] = {"n": len(rerun.get("differences", [])), "files": files}
    rk = {}
    for x in job_rows:
        rk.setdefault(x["cluster"], set()).add(stats["job"]["TTJHP"]["rkRelationSize"][x["query"]])
    sizes = {c: sum(1 for x in job_rows if x["cluster"] == c) for c in rk}
    multi = {c: v for c, v in rk.items() if sizes[c] > 1}
    rec["rkRelationSize"] = {
        "job_templates_with_several_queries": len(multi),
        "templates_where_root_size_varies": sum(1 for v in multi.values() if len(v) > 1),
        "source": "TupleBasedTableScanOperator.close sets the root count to operatorAssociatedRelationSize, which "
                  "RandomPhysicalPlanBuilder.setOperatorAssociatedRelationSize reads as SELECT COUNT(*) of the table "
                  "the scan reads; predicated JOB relations are per-query tables (for example imdb.q1a_movie_companies)"}
    res["reconciliation"] = rec
    with integrity.open_new(out_path) as f:
        json.dump(res, f, indent=1)
    integrity.append_progress(progress, {"t": time.time(), "event": "done", "out": os.path.relpath(out_path, pkg)})
    return res


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--out", default=os.path.join(_common.PKG, "results", "amendment-1"))
    a = ap.parse_args()
    res = run(_common.PKG, a.out)
    p = res["primary_report"]["pooled"]["rules"]
    print(json.dumps({k: {f: p[k][f] for f in ("n_correct", "delta_vs_always_keep", "ci95_vs_always_keep")}
                      for k in ("R2", "R1_D1_250_fwd", "R1_D1_250_rev")}, indent=1))


if __name__ == "__main__":
    main()
