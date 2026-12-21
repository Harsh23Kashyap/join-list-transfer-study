"""Write public/data.json from validated results only. Fails if a validation did not pass or an input hash changed.

Per-query fields come from results/primary/primary.json (checked by results/primary-validation.json); the decision under the
other reading of the tipping point follows AMENDMENT-1 A2 and its count must equal claim C15. Hash-probe
counts come from the released statistics files whose sha256 that validation recorded; the projection check
recomputes the probe rule's feature from them and compares it with primary.json.
"""
import csv
import hashlib
import json
import os
import re

PKG = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", ".."))
REPO = os.environ.get("TTJ_REPO", os.path.join(PKG, "vendor", "treetracker"))
OUT = os.path.join(os.path.dirname(__file__), "..", "public", "data.json")
STATS = "results/others/simple-cost-model-with-predicates/hj_ordering_hj/{b}/{a}_{B}_aggregagateStatistics.csv"
ALGS = {"hj": "HASH_JOIN", "ttj": "TTJHP", "ttj_no_list": "TTJHP_NO_NG"}
IR = "totalIntermediateResultsProducedWithoutNULL"
TAU, KAPPA = 250.0, 1.5
LEDGER_CLAIMS = {"keep": ("C1", "96"), "probe": ("C2", "47"), "tipping": ("C3", "35"), "tipping_rev": ("C15", "93"), "n": ("C1", "126")}
RULE_KEYS = ("keep", "probe", "tipping", "tipping_rev")


def sha256(path):
    return hashlib.sha256(open(path, "rb").read()).hexdigest()


def resolve(rel):
    # The first validations mark repository files with "<repo>/"; the AMENDMENT-1 validation lists them by their
    # repository path, so a path that is not in the package is read from the repository.
    if rel.startswith("<repo>/"):
        return os.path.join(REPO, rel[len("<repo>/"):])
    local = os.path.join(PKG, rel)
    return local if os.path.exists(local) else os.path.join(REPO, rel)


def norm(bench, name):
    if bench == "tpch":
        return re.fullmatch(r"Query(\d+)[a-c]?W", name).group(1)
    return re.fullmatch(r"Query(\d+[a-f])", name).group(1)


def stats(bench, alg):
    with open(os.path.join(REPO, STATS.format(b=bench, a=alg, B=bench.upper())), newline="") as f:
        rows = list(csv.reader(f))
    header = [norm(bench, h) for h in rows[0][1:]]
    table = {}
    for row in rows[1:]:
        col = {}
        for q, v in zip(header, row[1:]):
            col[q] = col.get(q, 0) + int(float(v))
        table[row[0]] = col
    return table


def main():
    validations = sorted(f for f in os.listdir(os.path.join(PKG, "results")) if f.endswith("-validation.json"))
    assert validations, "no validation results"
    for name in validations:
        rec = json.load(open(os.path.join(PKG, "results", name)))
        assert rec["passed"] is True, f"{name} did not pass"
        for rel, digest in rec["inputs"].items():
            assert sha256(resolve(rel)) == digest, f"{rel} changed after {name}"
    primary = json.load(open(os.path.join(PKG, "results", "primary", "primary.json")))
    claims = json.load(open(os.path.join(PKG, "claims.json")))["claims"]
    by_id = {c["id"]: c for c in claims}

    tables = {b: {k: stats(b, a) for k, a in ALGS.items()} for b in ("job", "tpch")}
    queries = []
    for row in primary["per_query"]:
        b, q = row["bench"], row["query"]
        t = tables[b]
        queries.append({
            "bench": b, "query": q, "cluster": row["cluster"],
            "probes_hj": t["hj"][IR][q], "probes_ttj": t["ttj"][IR][q], "probes_ttj_no_list": t["ttj_no_list"][IR][q],
            "list_size": t["ttj"]["noGoodListSize"][q], "root_tuples": t["ttj"]["rkRelationSize"][q],
            "r": row["r"], "m": row["m"], "ms_with_list": row["t_ng"], "ms_without_list": row["t_no_ng"], "ms_hj": row["t_hj"],
            "helps": row["helps"],
            # tipping: the Section 6.2 reading (keep when r >= 250); tipping_rev: the other reading (keep when r < 250).
            # An empty list (r undefined) is omit in both, as AMENDMENT-1 A2 states.
            "keep": True, "probe": row["m"] >= KAPPA, "tipping": row["r"] is not None and row["r"] >= TAU,
            "tipping_rev": row["r"] is not None and row["r"] < TAU,
        })
    n = len(queries)
    counts = {k: sum(x[k] == x["helps"] for x in queries) for k in RULE_KEYS}
    for k, (cid, value) in LEDGER_CLAIMS.items():
        assert value in by_id[cid]["display_values"], f"{cid} lacks {value}"
        assert str(n if k == "n" else counts[k]) == value, f"ledger count {k} differs from claim {cid}"

    data = {
        "schema": 1, "package_version": "1.0.0",
        "source": {"repository": "https://github.com/xxks-kkk/treetracker", "commit": primary["commit"],
                   "primary_sha256": sha256(os.path.join(PKG, "results", "primary", "primary.json")),
                   "amendment1_sha256": sha256(os.path.join(PKG, "results", "amendment-1", "amendment-1.json"))},
        "rules": {"tipping_tau": TAU, "probe_kappa": KAPPA},
        "claims": [{k: c[k] for k in ("id", "text", "label", "display_values")} for c in claims],
        "queries": queries,
    }
    body = json.dumps(data, sort_keys=True)
    data["data_sha256"] = hashlib.sha256(body.encode()).hexdigest()
    os.makedirs(os.path.dirname(OUT), exist_ok=True)
    with open(OUT, "w") as f:
        json.dump(data, f, indent=1)
    print("wrote", os.path.relpath(OUT, PKG), n, "queries", counts)


if __name__ == "__main__":
    main()
