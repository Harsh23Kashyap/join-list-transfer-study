"""Load the released TreeTracker Join timings and counters (repository commit 4b82d93)."""
import csv
import os
import re

REPO = os.environ.get(
    "TTJ_REPO",
    "../../cache/src/xxks-kkk__treetracker",
)
COMMIT = "4b82d9353812fe5612d5fca9111c465fa9b0ca5a"

# The perf reports named in scripts/plot/constants.py as the Table 1 sources.
PERF = {
    "ssb": "results/ssb/hj_ordering_hj/benchmarkssb-result-2024-07-15t23:56:26.1061benchmarkssb-result-2024-12-09t17:27:00.748485benchmarkssb-result-2024-12-23t17:19:44.362555benchmarkssb-result-2025-02-24t15:06:20.728865_perf_report.csv",
    "tpch": "results/tpch/with_predicates/hj_ordering_hj/2025-02-24T22:31:49.878671Z_perf_report.csv",
    "job": "results/job/with_predicates/hj_ordering_hj/2025-02-23T02:27:39.886971Z_perf_report.csv",
}
STATS_DIR = "results/others/simple-cost-model-with-predicates/hj_ordering_hj"
STATS_ALGS = ("HASH_JOIN", "TTJHP", "TTJHP_NO_NG", "Yannakakis1Pass")


def stats_path(bench, alg):
    return f"{STATS_DIR}/{bench}/{alg}_{bench.upper()}_aggregagateStatistics.csv"


def input_files():
    files = [PERF[b] for b in ("ssb", "tpch", "job")]
    files += [stats_path(b, a) for b in ("ssb", "tpch", "job") for a in STATS_ALGS]
    return files


def norm(bench, name):
    """Map a column header to the query label used in the paper."""
    if bench == "ssb":
        m = re.fullmatch(r"(?:Query|Q)(\d)P(\d)", name)
        return f"{m.group(1)}.{m.group(2)}"
    if bench == "tpch":
        # 7a and 7b, and 19a to 19c, are one paper query each (scripts/tods cleanup_csv sums them).
        m = re.fullmatch(r"Query(\d+)[a-c]?W", name)
        return m.group(1)
    if bench == "job":
        m = re.fullmatch(r"Query(\d+[a-f])", name)
        return m.group(1)
    raise ValueError(bench)


def template(bench, query):
    """Independent unit for clustering: a JOB template (1a..1d share template 1); every other query alone."""
    if bench == "job":
        return "job:" + re.match(r"\d+", query).group(0)
    return f"{bench}:{query}"


def _read(path):
    with open(os.path.join(REPO, path), newline="") as f:
        return list(csv.reader(f))


def load_perf(bench):
    """{algorithm: {query: mean ms}} from the released perf report; derived 'perf improv' rows are skipped."""
    rows = _read(PERF[bench])
    header = [norm(bench, h) for h in rows[0][1:]]
    out = {}
    for row in rows[1:]:
        if "perf improv" in row[0]:
            continue
        out[row[0]] = {q: float(v) for q, v in zip(header, row[1:])}
    return out


def load_stats(bench):
    """{algorithm: {statistic: {query: value}}}; TPC-H sub-variants are summed as the authors' plotting code does."""
    out = {}
    for alg in STATS_ALGS:
        rows = _read(stats_path(bench, alg))
        header = [norm(bench, h) for h in rows[0][1:]]
        table = {}
        for row in rows[1:]:
            col = {}
            for q, v in zip(header, row[1:]):
                col[q] = col.get(q, 0) + int(float(v))
            table[row[0]] = col
        out[alg] = table
    return out
