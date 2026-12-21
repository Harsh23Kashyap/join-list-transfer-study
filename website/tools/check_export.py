"""Check a decision record downloaded from the query bench against the site's data file.

Usage: python3 website/tools/check_export.py <record.json> [<data.json>]
The data file defaults to website/dist/data.json (else website/public/data.json). Exit 0 when every field of the
record is rebuilt exactly from the data file, 1 otherwise.
"""
import hashlib
import json
import math
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
RULES = ("keep", "probe", "tipping", "tipping_rev")
EVIDENCE = ("probes_hj", "probes_ttj", "probes_ttj_no_list", "list_size", "root_tuples", "r", "m",
            "ms_with_list", "ms_without_list", "ms_hj")


def default_data():
    for rel in ("../dist/data.json", "../public/data.json"):
        path = os.path.join(HERE, rel)
        if os.path.exists(path):
            return path
    raise SystemExit("no data.json found; build the site first")


def check(record, data):
    problems = []
    if not isinstance(record, dict):
        return ["decision record must be a JSON object"]
    if type(record.get("schema")) is not int or record["schema"] != 1:
        return ["schema must be integer 1"]
    for key in ("query", "evidence", "decisions"):
        if not isinstance(record.get(key), dict):
            return [f"{key} must be an object"]
    ids = record.get("claim_ids")
    if not isinstance(ids, list) or not all(isinstance(v, str) for v in ids):
        return ["claim_ids must be a list of strings"]
    for key in RULES:
        decision = record["decisions"].get(key)
        if not isinstance(decision, dict):
            return [f"decision {key} must be an object"]
        if any(type(decision.get(field)) is not bool for field in ("keep", "picked_faster")):
            return [f"decision {key} must contain boolean keep and picked_faster values"]
    for key in ("probes_hj", "probes_ttj", "probes_ttj_no_list", "list_size", "root_tuples"):
        if type(record["evidence"].get(key)) is not int or record["evidence"][key] < 0:
            return [f"evidence {key} must be a non-negative integer"]
    for key in ("r", "m", "ms_with_list", "ms_without_list", "ms_hj"):
        value = record["evidence"].get(key)
        if key == "r" and value is None and key in record["evidence"]:
            continue
        try:
            valid = type(value) in (int, float) and math.isfinite(value)
        except OverflowError:
            valid = False
        if not valid:
            return [f"evidence {key} must be a finite number (r may explicitly be null)"]
    body = {k: v for k, v in data.items() if k != "data_sha256"}
    if hashlib.sha256(json.dumps(body, sort_keys=True).encode()).hexdigest() != data["data_sha256"]:
        problems.append("the data file does not match its own data_sha256")
    for key, want in (("schema", 1), ("kind", "treetracker-decision-record"),
                      ("package_version", data["package_version"]), ("data_sha256", data["data_sha256"]),
                      ("source", data["source"]), ("rules", data["rules"])):
        if record.get(key) != want:
            problems.append(f"{key} differs from the data file")
    claim_ids = {c["id"] for c in data["claims"]}
    required_claims = {"C1", "C2", "C3", "C15", "C6"}
    ids = record.get("claim_ids", [])
    if not isinstance(ids, list) or set(ids) != required_claims or len(ids) != len(required_claims) or not required_claims <= claim_ids:
        problems.append("claim_ids must contain the five decision-record evidence claims exactly once")
    q = record.get("query", {})
    rows = [x for x in data["queries"] if x["bench"] == q.get("bench") and x["query"] == q.get("query")]
    if len(rows) != 1:
        return problems + [f"query {q.get('bench')} {q.get('query')} is not one held-out query"]
    row = rows[0]
    if q.get("cluster") != row["cluster"]:
        problems.append("cluster differs")
    if not isinstance(record.get("evidence"), dict) or set(record["evidence"]) != set(EVIDENCE):
        problems.append("evidence must contain all ten measured fields, including explicit null r")
    for k in EVIDENCE:
        if record.get("evidence", {}).get(k) != row[k]:
            problems.append(f"evidence {k} differs")
    if record.get("faster_variant") != ("with_list" if row["helps"] else "without_list"):
        problems.append("faster_variant differs")
    kappa, tau = data["rules"]["probe_kappa"], data["rules"]["tipping_tau"]
    rebuilt = {"keep": True, "probe": row["m"] >= kappa, "tipping": row["r"] is not None and row["r"] >= tau,
               "tipping_rev": row["r"] is not None and row["r"] < tau}
    for k in RULES:
        got = record.get("decisions", {}).get(k, {})
        if got.get("keep") != rebuilt[k] or rebuilt[k] != row[k]:
            problems.append(f"decision {k} differs from the rule")
        if got.get("picked_faster") != (rebuilt[k] == row["helps"]):
            problems.append(f"decision {k} picked_faster differs")
    counts = {k: sum(x[k] == x["helps"] for x in data["queries"]) for k in RULES}
    if record.get("ledger") != {"n": len(data["queries"]), "correct": counts}:
        problems.append("ledger counts differ")
    return problems


def main(argv):
    if len(argv) < 2:
        raise SystemExit(__doc__)
    def reject_constant(value):
        raise ValueError(f"non-finite JSON number: {value}")
    try:
        with open(argv[1]) as source:
            record = json.load(source, parse_constant=reject_constant)
        with open(argv[2] if len(argv) > 2 else default_data()) as source:
            data = json.load(source, parse_constant=reject_constant)
    except (OSError, ValueError) as error:
        print(f"FAIL cannot read decision record or data: {error}")
        return 1
    problems = check(record, data)
    for p in problems:
        print("FAIL", p)
    if problems:
        return 1
    q = record.get("query", {})
    print("export check", "FAIL" if problems else "PASS", f"({q.get('bench')} {q.get('query')})")
    return 1 if problems else 0


if __name__ == "__main__":
    sys.exit(main(sys.argv))
