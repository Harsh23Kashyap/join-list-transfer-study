"""Compare every field in dist/data.json back to claims.json, results/primary/primary.json and results/amendment-1/amendment-1.json.
Exit 1 on any difference."""
import hashlib
import json
import math
import os
import sys

PKG = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", ".."))
DIST = os.path.join(os.path.dirname(__file__), "..", "dist", "data.json")
FIELDS = {"r": "r", "m": "m", "ms_with_list": "t_ng", "ms_without_list": "t_no_ng", "ms_hj": "t_hj", "helps": "helps", "cluster": "cluster"}


def main():
    data = json.load(open(DIST))
    claims = {c["id"]: c for c in json.load(open(os.path.join(PKG, "claims.json")))["claims"]}
    primary = json.load(open(os.path.join(PKG, "results", "primary", "primary.json")))
    problems = []
    for c in data["claims"]:
        src = claims.get(c["id"])
        if not src:
            problems.append(f"claim {c['id']} not in claims.json")
        elif any(src[k] != c[k] for k in ("text", "label", "display_values")):
            problems.append(f"claim {c['id']} differs from claims.json")
    if len(data["claims"]) != len(claims):
        problems.append("claim count differs")
    if data["source"]["commit"] != primary["commit"]:
        problems.append("commit differs")
    rows = {(r["bench"], r["query"]): r for r in primary["per_query"]}
    if len(data["queries"]) != len(rows):
        problems.append("query count differs")
    for q in data["queries"]:
        src = rows.get((q["bench"], q["query"]))
        if src is None:
            problems.append(f"{q['bench']} {q['query']} not in primary.json")
            continue
        for mine, theirs in FIELDS.items():
            if q[mine] != src[theirs]:
                problems.append(f"{q['bench']} {q['query']} {mine} differs")
        saved = (q["probes_ttj_no_list"] - q["probes_ttj"]) / q["root_tuples"] if q["root_tuples"] else 0.0
        if not math.isclose(saved, src["m"], rel_tol=1e-12, abs_tol=1e-12):
            problems.append(f"{q['bench']} {q['query']} probes do not give primary.json's m")
        if q["probes_ttj"] > q["probes_hj"]:
            problems.append(f"{q['bench']} {q['query']} TTJ above hash join, against claim C6")
        expect = {"keep": True, "probe": src["m"] >= data["rules"]["probe_kappa"],
                  "tipping": src["r"] is not None and src["r"] >= data["rules"]["tipping_tau"],
                  "tipping_rev": src["r"] is not None and src["r"] < data["rules"]["tipping_tau"]}
        for k, v in expect.items():
            if q[k] != v:
                problems.append(f"{q['bench']} {q['query']} decision {k} differs")
    correct = {k: sum(q[k] == q["helps"] for q in data["queries"]) for k in ("keep", "probe", "tipping", "tipping_rev")}
    for k, cid in (("keep", "C1"), ("probe", "C2"), ("tipping", "C3"), ("tipping_rev", "C15")):
        if str(correct[k]) not in claims[cid]["display_values"]:
            problems.append(f"ledger {k} count {correct[k]} is not a display value of {cid}")
    # The same four counts, read from the AMENDMENT-1 record the claims point at.
    a1 = json.load(open(os.path.join(PKG, "results", "amendment-1", "amendment-1.json")))
    pooled = a1["primary_report"]["pooled"]["rules"]
    for k, rule in (("keep", "always_keep"), ("probe", "R2"), ("tipping", "R1_D1_250_fwd"), ("tipping_rev", "R1_D1_250_rev")):
        if correct[k] != pooled[rule]["n_correct"]:
            problems.append(f"ledger {k} count {correct[k]} differs from amendment-1.json {rule} {pooled[rule]['n_correct']}")
    if data["source"].get("amendment1_sha256") != hashlib.sha256(open(os.path.join(PKG, "results", "amendment-1", "amendment-1.json"), "rb").read()).hexdigest():
        problems.append("amendment1_sha256 differs from results/amendment-1/amendment-1.json")
    body = {k: v for k, v in data.items() if k != "data_sha256"}
    if hashlib.sha256(json.dumps(body, sort_keys=True).encode()).hexdigest() != data["data_sha256"]:
        problems.append("data_sha256 does not match the body")
    for p in problems:
        print("FAIL", p)
    print("projection check", "FAIL" if problems else "PASS", f"({len(data['queries'])} queries, {len(data['claims'])} claims)")
    sys.exit(1 if problems else 0)


if __name__ == "__main__":
    main()
