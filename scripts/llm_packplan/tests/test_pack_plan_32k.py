"""dpl.data.pack_plan_32k: the design-doc example, C++ core == Python reference, and plan -> verify end to end on a tiny
corpus with a filtered view and a fake teacher cache (incl. corruption that verify must catch)."""
import json
import os
import shutil

import numpy as np
import pytest

from dpl.data import pack_plan_32k as pp

EOD = 151643


def _write_idx(path, lens, ptr):
    n = len(lens)
    with open(path, "wb") as f:
        f.write(pp.MAGIC + (1).to_bytes(8, "little") + bytes([4]) + n.to_bytes(8, "little") + (n + 1).to_bytes(8, "little"))
        f.write(np.asarray(lens, np.int32).tobytes())
        f.write(np.asarray(ptr, np.int64).tobytes())
        f.write(np.arange(n + 1, dtype=np.int64).tobytes())


def _write_prefix(d, docs):
    d.mkdir(parents=True)
    lens = np.array([len(x) for x in docs], np.int32)
    np.concatenate([np.asarray(x, np.int32) for x in docs]).tofile(d / "data.bin")
    ptr = np.zeros(len(docs), np.int64)
    np.cumsum(lens[:-1].astype(np.int64) * 4, out=ptr[1:])
    _write_idx(d / "data.idx", lens, ptr)
    return lens, ptr


@pytest.mark.parametrize("algo,expected", [
    ("first_fit", [[("A", 0), ("B", 0), ("D", 0)], [("G", 1)], [("C", 0), ("F", 0), ("G", 2)]]),
    ("best_fit", [[("A", 0), ("C", 0)], [("G", 1)], [("B", 0), ("E", 0)]]),
])
def test_design_doc_example(algo, expected):
    """W = 10, B = 2W, block stream A4 B3 C5 D2 E7 F1 G.k1(10) H6 G.k2(3) I3 (offline_dataloading_and_packing_design.md,
    5.1): one block per draw; G (23 tokens) arrives as separate sections."""
    W = 10
    stream = iter([("A", 0, 4), ("B", 0, 3), ("C", 0, 5), ("D", 0, 2), ("E", 0, 7), ("F", 0, 1), ("G", 1, 10),
                   ("H", 0, 6), ("G", 2, 3), ("I", 0, 3)])

    def pull():
        name, k, ln = next(stream)
        return [(name, 0, k, ln, (pp.FLAG_LAST if ln < W else 0) | (pp.FLAG_FULL if ln == W else 0))]

    pk = pp._RefPacker(W, 2 * W, algo, pull)
    rows = [[(b[0], b[2]) for b in pk.next_row()] for _ in range(3)]
    assert rows == expected


def test_long_document_blocks_are_spread():
    """The blocks of a 40-block document arrive at random points of the pass, not as one run of rows."""
    W = 16
    docs = [[40 * W] + [5] * 600]
    corpus = pp.Corpus("x", "train", np.array([1.0]), ["?"], ["p0"], np.array(docs[0], np.int32),
                       np.array([0, len(docs[0])], np.int64), "")
    b, n = pp._planner(corpus, 400, 1, W, 2 * W, "first_fit").run(400)
    start = np.r_[0, np.cumsum(n.astype(np.int64))]
    rows = sorted(r for r in range(400) for j in range(start[r], start[r + 1]) if b["doc"][j] == 0 and b["k"][j] < 39)
    assert len(rows) >= 30                                  # most of the 39 full blocks drawn in the first pass
    runs = 1 + sum(1 for a, c in zip(rows, rows[1:]) if c != a + 1)
    assert runs >= 10


def _random_corpus(seed, W, P=5):
    rng = np.random.default_rng(seed)
    docs = [rng.integers(1, 3 * W, size=int(rng.integers(3, 40))).tolist() for _ in range(P)]
    docs[0][0] = 1
    docs[1][0] = 2 * W
    docs[2][0] = W + 1
    w = rng.random(P) + 0.1
    w = w / w.sum()
    offsets = np.r_[0, np.cumsum([len(d) for d in docs])].astype(np.int64)
    lengths = np.concatenate([np.array(d, np.int32) for d in docs])
    keys = [f"p{i}" for i in range(P)]
    return docs, w, keys, pp.Corpus("x", "train", w, ["?"] * P, keys, lengths, offsets, "")


@pytest.mark.parametrize("algo", ["first_fit", "best_fit"])
@pytest.mark.parametrize("W,bw", [(16, 1), (16, 3), (64, 2)])
def test_core_matches_reference(algo, W, bw):
    docs, w, keys, corpus = _random_corpus(W * 10 + bw, W)
    n = 400
    ref = pp._RefPlanner(w, docs, keys, seed=7, W=W, B=bw * W, algo=algo)
    rb, rn = ref.run(n)
    core = pp._planner(corpus, n, 7, W, bw * W, algo)
    cb, cn = core.run(n, cap=64)                 # a small cap exercises the chunked calls
    assert np.array_equal(rn, cn)
    assert np.array_equal(rb, cb)
    assert np.array_equal(ref.state(), core.state())
    st = core.stats()
    assert st["rows"] == n and st["blocks"] == len(cb) and st["placed_tokens"] == int(cb["len"].astype(np.int64).sum())


def test_prefix_stable_and_valid_rows():
    docs, w, keys, corpus = _random_corpus(3, 32)
    a = pp._planner(corpus, 500, 1, 32, 64, "first_fit")
    b1, n1 = a.run(150)
    b2, n2 = a.run(350)
    c = pp._planner(corpus, 500, 1, 32, 64, "first_fit")
    cb, cn = c.run(500)
    assert np.array_equal(np.concatenate([n1, n2]), cn) and np.array_equal(np.concatenate([b1, b2]), cb)
    start = np.r_[0, np.cumsum(cn.astype(np.int64))]
    assert (np.add.reduceat(cb["len"].astype(np.int64), start[:-1]) <= 32).all()
    assert (cn >= 1).all()


def test_permutation_and_prefix_key():
    p = pp._ref_perm(1000, pp.pass_seed(1, "KO.jsonl-797c267b", 0))
    assert sorted(p) == list(range(1000)) and p != list(range(1000))
    assert p == pp._ref_perm(1000, pp.pass_seed(1, "KO.jsonl-797c267b", 0))
    assert p != pp._ref_perm(1000, pp.pass_seed(1, "KO.jsonl-797c267b", 1))
    from dpl.distill.cache import prefix_key
    for s in ("/a/b/x/data", "/a/b/x/data/", "rel/y/data"):
        assert pp.cache_prefix_key(s) == prefix_key(s)


def _fake_teacher(root, cache_prefix, docs, parts=None):
    """docs.idx + next_token_id_and_rank.bin (id << 8 | 255) + meta.json; parts = list of [lo, hi) or None."""
    d = root / pp.cache_prefix_key(cache_prefix)
    units = [(d, 0, len(docs))] if parts is None else [(d / "parts" / f"{lo}-{hi}", lo, hi) for lo, hi in parts]
    for ud, lo, hi in units:
        ud.mkdir(parents=True)
        rows, idx, r = [], [], 0
        for j in range(lo, hi):
            nxt = np.asarray(docs[j][1:], np.uint32)
            rows.append((nxt << 8) | 255)
            idx.append((j, r, len(nxt)))
            r += len(nxt)
        np.concatenate(rows).astype("<u4").tofile(ud / "next_token_id_and_rank.bin")
        np.array(idx, "<i8").tofile(ud / "docs.idx")
        (ud / "meta.json").write_text(json.dumps({"doc_lo": lo, "doc_hi": hi}))


@pytest.fixture
def tiny(tmp_path):
    W = 64
    rng = np.random.default_rng(0)
    e9, view, tc = tmp_path / "e9", tmp_path / "view", tmp_path / "tc"
    allocs = {}
    entries = []
    for i, (key, nd) in enumerate([("A.jsonl-00000001", 30), ("B.jsonl-00000002", 25), ("C.jsonl-00000003", 40)]):
        docs = []
        for j in range(nd):
            L = int(rng.integers(1, 3 * W))
            if j == 0:
                L = 2 * W
            docs.append(rng.integers(0, 1000, size=L - 1).tolist() + [EOD])
        lens, ptr = _write_prefix(e9 / key, docs)
        (view / key).mkdir(parents=True)
        os.symlink(e9 / key / "data.bin", view / key / "data.bin")
        if i == 1:                                          # the filtered prefix: drop documents 2 and 5
            keep = np.setdiff1d(np.arange(nd), [2, 5])
            _write_idx(view / key / "data.idx", lens[keep], ptr[keep])
        else:
            os.symlink(e9 / key / "data.idx", view / key / "data.idx")
        _fake_teacher(tc, str(e9 / key / "data"), docs, parts=[(0, 17), (17, nd)] if i == 2 else None)
        allocs[key] = docs
        entries += [str([0.5, 0.2, 0.3][i]), str(view / key / "data")]
    (view / "blend.json").write_text(json.dumps({"train": entries, "valid": [], "test": []}))
    return {"W": W, "e9": e9, "view": view, "tc": tc, "docs": allocs, "tmp": tmp_path}


@pytest.mark.parametrize("algo", ["first_fit", "best_fit"])
def test_plan_verify_end_to_end(tiny, algo):
    W, out = tiny["W"], str(tiny["tmp"] / f"plan_{algo}")
    tc2 = tiny["tmp"] / "tc_copy"
    shutil.copytree(tiny["tc"], tc2)
    man = pp.plan(str(tiny["view"] / "blend.json"), out, 300, 1, algo, 2 * W, W, rows_per_shard=128,
                  cache_corpus=str(tiny["e9"]), training={"train_iters": 100, "global_batch_size": 3},
                  teacher_roots=[str(tiny["tc"]), str(tc2)], log=lambda *a: None)
    assert [s["rows"] for s in man["shards"]] == [128, 128, 44]
    assert man["inputs"]["cache_prefixes_renumbered"] == ["B.jsonl-00000002"]
    assert man["teacher"]["units"] == 4                     # A, B canonical + C in two parts
    s = pp.verify(out, e2e_rows=40, regen_rows=300, log=lambda *a: None)
    assert s["problems"] == []
    assert s[f"e2e:{tiny['tc']}"]["positions_checked"] > 1000 and s[f"e2e:{tc2}"]["mismatch"] == 0
    plan = pp.PackPlan(out)
    assert len(plan) == 300
    seen_renumbered = False
    for i in range(300):
        sg = plan.segments(i)
        assert sg["pad"] >= 0 and len(sg["blocks"]) >= 1
        b = sg["blocks"]
        if ((b["prefix"] == 1) & (b["doc"] != b["cache_doc"])).any():
            seen_renumbered = True
        if i % 7:
            continue
        for blk in b:                                       # the addresses alone give tokens and teacher rows
            d = tiny["docs"][plan.prefixes[int(blk["prefix"])]["key"]][int(blk["cache_doc"])]
            k, ln = int(blk["k"]), int(blk["len"])
            assert plan.tokens(blk).tolist() == d[k * W:k * W + ln]
            assert plan.tokens(blk, label=True).tolist() == d[k * W:k * W + ln + (0 if blk["flags"] & 1 else 1)]
            unit, r0, r1 = plan.teacher_rows(blk)
            nt = (np.fromfile(tiny["tc"] / unit / "next_token_id_and_rank.bin", "<u4") >> 8).tolist()
            assert r1 - r0 == ln - (blk["flags"] & 1) and nt[r0:r1] == d[k * W + 1:k * W + 1 + (r1 - r0)]
    assert seen_renumbered
    assert plan.describe(0).startswith("row 0 | [0:")


def test_plan_refuses_incomplete_teacher(tiny):
    W = tiny["W"]
    shutil.rmtree(tiny["tc"] / pp.cache_prefix_key(str(tiny["e9"] / "C.jsonl-00000003" / "data")) / "parts" / "0-17")
    with pytest.raises(ValueError, match="missing from the teacher cache"):
        pp.plan(str(tiny["view"] / "blend.json"), str(tiny["tmp"] / "p"), 200, 1, "first_fit", 2 * W, W,
                cache_corpus=str(tiny["e9"]), teacher_roots=[str(tiny["tc"])], log=lambda *a: None)


def test_verify_catches_corruption(tiny):
    W, out = tiny["W"], str(tiny["tmp"] / "plan")
    pp.plan(str(tiny["view"] / "blend.json"), out, 200, 1, "first_fit", 2 * W, W, rows_per_shard=100,
            cache_corpus=str(tiny["e9"]), teacher_roots=[str(tiny["tc"])], log=lambda *a: None)
    # 1) a wrong teacher row is caught by the end-to-end check
    bad_tc = tiny["tmp"] / "tc_bad"
    shutil.copytree(tiny["tc"], bad_tc)
    for f in bad_tc.rglob("next_token_id_and_rank.bin"):
        a = np.fromfile(f, "<u4")
        a[:] = (a ^ (1 << 8))
        a.tofile(f)
    s = pp.verify(out, [str(bad_tc)], e2e_rows=40, log=lambda *a: None)
    assert any("predict a token" in p for p in s["problems"])
    # 2) an edited block is caught (sha256 and the per-document counts)
    p = os.path.join(out, "rows_0000000-0000099.blocks.npy")
    a = np.load(p)
    a["doc"][3] = (int(a["doc"][3]) + 1) % 20
    np.save(p, a)
    s = pp.verify(out, [], e2e_rows=0, log=lambda *a: None)
    assert any("sha256" in p for p in s["problems"]) and len(s["problems"]) >= 2
