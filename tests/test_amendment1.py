import os
import sys

import numpy as np

sys.path.insert(0, os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "src"))

import amendment1 as a1  # noqa: E402


def _stats(ng_size, ir_ttj, ir_no, ir_hj):
    q = "1a"
    return {"TTJHP": {"noGoodListSize": {q: ng_size}, a1.an.IR: {q: ir_ttj}, a1.IR_ALL: {q: ir_ttj}},
            "TTJHP_NO_NG": {a1.an.IR: {q: ir_no}, a1.IR_ALL: {q: ir_no}},
            "HASH_JOIN": {a1.an.IR: {q: ir_hj}}}


def test_directions_are_complements_when_r_defined():
    st = _stats(10, 1000, 4000, 4000)  # r = 300
    d = a1.decisions({"query": "1a", "m": 2.0}, st)
    assert d["R1_D1_250_fwd"] and not d["R1_D1_250_rev"]
    assert not d["R1_D1_318_fwd"] and d["R1_D1_318_rev"]
    assert d["R2"] and d["always_keep"] and not d["always_omit"]


def test_empty_list_is_omit_except_emptykeep():
    d = a1.decisions({"query": "1a", "m": 0.0}, _stats(0, 5, 5, 5))
    assert not d["R1_D1_250_fwd"] and not d["R1_D1_250_rev"] and d["R1_D1_250_rev_emptykeep"]


def test_d5_uses_hash_join_counter():
    st = _stats(10, 1000, 1000, 5000)
    assert a1.r_value(st, "1a", "D1") == 0 and a1.r_value(st, "1a", "D5") == 400


def test_weighted_bootstrap_equals_concatenation():
    clusters = ["a", "a", "b", "c", "c", "c"]
    x = np.array([1.0, 0.0, 1.0, 0.0, 0.0, 1.0])
    b = a1.Boot(clusters, n_boot=50, stream=7)
    rng = np.random.default_rng(7)
    k = len(b.uniq)
    draws = rng.integers(0, k, (50, k))
    idx = {c: [i for i, cc in enumerate(clusters) if cc == c] for c in b.uniq}
    concat = [x[sum((idx[b.uniq[j]] for j in row), [])].mean() for row in draws]
    assert np.allclose(b.mean(x), concat)


def test_score_against_fixed_always_keep():
    b = a1.Boot(["a", "b", "c", "d"], n_boot=200, stream=1)
    s = a1.score([True, True, False, False], [True, True, True, False], b)
    assert s["n_correct"] == 3 and s["always_keep_correct"] == 3
    assert s["delta_vs_always_keep"] == 0.0 and abs(s["delta_vs_better_constant"]) < 1e-12


def test_non_overlap():
    t = {"TTJHP": {"q": 10.0, "r": 10.0}, "TTJHP_NO_NG": {"q": 13.0, "r": 11.0}}
    err = {"TTJHP": {"q": 1.0, "r": 1.0}, "TTJHP_NO_NG": {"q": 1.0, "r": None}}
    assert a1.non_overlap(t, err, ["q", "r"]) == {"q": True, "r": None}
