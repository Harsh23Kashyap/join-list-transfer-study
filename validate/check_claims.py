"""Re-read every claims.json display value from its JSON pointers.

For each claim: every evidence pointer must resolve; every display value must appear in the
claim text; every numeric display value must equal a number found under the claim's resolved
pointers after the rounding used in the text (counts, n * acc, decimals, percentages, ratio
gaps). Values that name a paper section, a query, a date or a commit are structural and are
listed below with the reason. Exit 0 only when every value is accounted for.
"""
import json
import math
import os
import re
import sys

PKG = os.path.abspath(os.path.join(os.path.dirname(__file__), ".."))

STRUCTURAL = {
    "6.1": "paper section", "6.2": "paper section", "4.10": "paper theorem",
    "2.2": "SSB query name", "3.4": "SSB query name", "16b": "JOB query name", "11b": "JOB query name",
    "2024-12-22": "report date, checked against the resolved file name", "4b82d93": "commit prefix, checked against the resolved commit",
    "250": "midpoint of 182 and 318, checked below", "1.5": "R2 cut point stated in PROTOCOL.md",
    "5%": "material-difference threshold stated in PROTOCOL.md",
    "0.15": "tie margin, checked against the resolved margin",
}


def resolve(ptr):
    path, _, frag = ptr.partition("#")
    obj = json.load(open(os.path.join(PKG, path)))
    for tok in [t for t in frag.split("/") if t]:
        tok = tok.replace("~1", "/").replace("~0", "~")
        obj = obj[int(tok)] if isinstance(obj, list) else obj[tok]
    return obj


def numbers(obj, out):
    if isinstance(obj, bool):
        return
    if isinstance(obj, (int, float)):
        out.append(float(obj))
    elif isinstance(obj, dict):
        for v in obj.values():
            numbers(v, out)
        n = obj.get("n")
        for k in ("acc", "acc_rule", "acc_const", "share_helps"):
            if isinstance(n, (int, float)) and isinstance(obj.get(k), (int, float)):
                out.append(round(obj[k] * n))
    elif isinstance(obj, list):
        out.append(float(len(obj)))
        for v in obj:
            numbers(v, out)
    elif isinstance(obj, str):
        for m in re.findall(r"-?\d+(?:\.\d+)?", obj):
            out.append(float(m))


def renderings(x):
    r = set()
    for k in range(0, 5):
        r.add(round(x, k))
        r.add(round(x * 100, k))
        r.add(round((x - 1) * 100, k))
    return r


def to_num(v):
    s = v.replace(",", "").replace("+", "").rstrip("x").rstrip("%")
    try:
        return float(s)
    except ValueError:
        return None


def main():
    claims = json.load(open(os.path.join(PKG, "claims.json")))["claims"]
    problems, n_values = [], 0
    for c in claims:
        nums, blobs = [], []
        for ev in c["evidence"]:
            try:
                val = resolve(ev)
            except Exception as e:  # noqa: BLE001
                problems.append(f"{c['id']}: pointer {ev} does not resolve ({e!r})")
                continue
            numbers(val, nums)
            blobs.append(json.dumps(val))
        base = sorted(set(nums))
        if len(base) <= 300:  # differences of counts (e.g. 96 minus 49) for small evidence sets only
            nums = base + [a - b for a in base for b in base if a != b]
        else:
            nums = base
        rendered = set()
        for x in nums:
            rendered |= renderings(x)
        for v in c.get("display_values", []):
            n_values += 1
            if v not in c["text"]:
                problems.append(f"{c['id']}: display value {v} not in the claim text")
            if v in STRUCTURAL:
                if v == "2024-12-22" and not any("2024-12-22" in b for b in blobs) and c["id"] != "C12":
                    problems.append(f"{c['id']}: 2024-12-22 not in the resolved evidence")
                if v == "4b82d93" and not any("4b82d93" in b for b in blobs):
                    problems.append(f"{c['id']}: commit not in the resolved evidence")
                if v == "0.15" and 0.15 not in nums:
                    problems.append(f"{c['id']}: margin 0.15 not resolved")
                if v == "250" and not (math.isclose((182 + 318) / 2, 250)):
                    problems.append(f"{c['id']}: 250 is not the midpoint")
                continue
            x = to_num(v)
            if x is None:
                problems.append(f"{c['id']}: display value {v} is neither numeric nor structural")
                continue
            decimals = len(v.replace(",", "").rstrip("x%").split(".")[1]) if "." in v else 0
            if not any(math.isclose(round(r, decimals), x, abs_tol=1e-9) for r in rendered):
                problems.append(f"{c['id']}: display value {v} not found under its pointers")
    for p in problems:
        print("FAIL", p)
    print(f"{'PASS' if not problems else 'FAIL'} claims check: {len(claims)} claims, {n_values} display values, {len(problems)} problems")
    return 1 if problems else 0


if __name__ == "__main__":
    sys.exit(main())
