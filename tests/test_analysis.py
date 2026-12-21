import json
import os
import sys

import pytest

HERE = os.path.dirname(os.path.abspath(__file__))
PKG = os.path.dirname(HERE)
sys.path[:0] = [os.path.join(PKG, "src"), os.path.join(PKG, "scripts"),
                os.path.join(os.path.dirname(os.path.dirname(PKG)), "toolkit")]

import analysis as an  # noqa: E402
import ttj_data as td  # noqa: E402


def test_norm_labels():
    assert td.norm("ssb", "Q3P4") == "3.4"
    assert td.norm("ssb", "Query3P4") == "3.4"
    assert td.norm("tpch", "Query19bW") == "19"
    assert td.norm("tpch", "Query3W") == "3"
    assert td.norm("job", "Query16b") == "16b"
    assert td.template("job", "16b") == "job:16"
    assert td.template("tpch", "7") == "tpch:7"


def _stats(ir_ng, ir_no, size, rk):
    return {"TTJHP": {an.IR: {"q": ir_ng}, an.NG_SIZE: {"q": size}, "rkRelationSize": {"q": rk}},
            "TTJHP_NO_NG": {an.IR: {"q": ir_no}}}


def test_features():
    s = _stats(100, 1100, 4, 500)
    assert an.per_element_reduction(s, "q") == 250
    assert an.saved_per_root_tuple(s, "q") == 2.0
    assert an.per_element_reduction(_stats(5, 5, 0, 5), "q") is None
    assert an.rule_keep(None) is False
    assert an.rule_keep(250.0) and not an.rule_keep(249.9)
    assert an.rule_mech(1.5) and not an.rule_mech(1.49)


def _rows(spec):
    return [{"bench": "job", "query": f"{i}a", "cluster": f"c{i % 3}", "r": r, "m": m, "t_ng": t1, "t_no_ng": t2,
             "t_hj": t2, "log_gain": __import__("math").log(t2 / t1), "helps": t1 < t2}
            for i, (r, m, t1, t2) in enumerate(spec)]


def test_primary_perfect_rule():
    rows = _rows([(10, 2.0, 1, 2), (10, 0.5, 2, 1), (10, 2.0, 1, 2), (10, 0.5, 2, 1), (10, 0.9, 2, 1), (10, 1.9, 1, 3)])
    res = an.primary(rows, rule="R2", n_boot=500)
    assert res["acc_rule"] == 1.0
    assert res["acc_const"] == 0.5
    assert res["delta"] == 0.5
    again = an.primary(rows, rule="R2", n_boot=500)
    assert res["ci95"] == again["ci95"]
    r1 = an.primary(rows, rule="R1", n_boot=500)
    assert r1["acc_rule"] == 0.5


def test_material_filter_and_paired():
    rows = _rows([(300, 2.0, 1.0, 1.01), (10, 2.0, 1, 2), (10, 0.5, 2, 1)])
    assert an.primary(rows, material=an.MATERIAL, n_boot=200)["n_queries"] == 2
    p = an.paired(rows, n_boot=200)
    assert p["only_b_correct"] == 1 and p["only_a_correct"] == 0


def test_verdict_bands():
    assert an.verdict(0.01, 0.3) == "rule better than the better constant"
    assert an.verdict(-0.3, -0.01) == "rule worse than the better constant"
    assert an.verdict(-0.1, 0.12) == "tie within 0.15"
    assert an.verdict(-0.2, 0.2) == "inconclusive"


def test_table1_rounding():
    perf = {"TTJHP": {"a": 1.0, "b": 2.0}, "HASH_JOIN": {"a": 1.66, "b": 1.7}}
    row = an.table1_row(perf, "HASH_JOIN")
    assert row["max"] == 1.7 and row["min"] == 0.8 and row["max_query"] == "a"


def test_runner_refuses_broken_seal(tmp_path):
    import run_primary
    pkg = tmp_path / "pkg"
    (pkg / "results").mkdir(parents=True)
    (pkg / "PROTOCOL.md").write_text("x")
    (pkg / "results" / "freeze.json").write_text(json.dumps({"files": {"PROTOCOL.md": "0" * 64}}))
    with pytest.raises(SystemExit) as e:
        run_primary.run(str(pkg), str(tmp_path / "out"))
    assert "seal check failed" in str(e.value)


def test_runner_refuses_overwrite(tmp_path):
    import run_primary
    from prt import integrity
    pkg = tmp_path / "pkg"
    (pkg / "results").mkdir(parents=True)
    (pkg / "PROTOCOL.md").write_text("x")
    integrity.seal(str(pkg), ["PROTOCOL.md"])
    out = tmp_path / "out"
    out.mkdir()
    (out / "primary.json").write_text("{}")
    with pytest.raises(SystemExit) as e:
        run_primary.run(str(pkg), str(out))
    assert "never overwritten" in str(e.value)


def test_open_new_refuses_existing(tmp_path):
    from prt import integrity
    p = tmp_path / "a.json"
    p.write_text("1")
    with pytest.raises(FileExistsError):
        integrity.open_new(str(p))
