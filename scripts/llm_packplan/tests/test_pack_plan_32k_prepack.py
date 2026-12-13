"""dpl.data.pack_plan_32k_prepack on a tiny in-progress fake cache: committed / partial / missing units, a prefix whose
corpus idx dropped documents (cache numbered before the drop), a prefix without committed documents, a user skip, a prefix
whose pre-sample is exhausted (drawn more than once)."""
import json
import os
import shutil

import numpy as np
import pytest

from dpl.data import pack_plan_32k as pp
from dpl.data import pack_plan_32k_prepack as pk

EOD = 151643
W = 64


def _idx(path, lens, ptr):
    n = len(lens)
    with open(path, "wb") as f:
        f.write(pp.MAGIC + (1).to_bytes(8, "little") + bytes([4]) + n.to_bytes(8, "little") + (n + 1).to_bytes(8, "little"))
        f.write(np.asarray(lens, np.int32).tobytes())
        f.write(np.asarray(ptr, np.int64).tobytes())
        f.write(np.arange(n + 1, dtype=np.int64).tobytes())


@pytest.fixture
def env(tmp_path):
    rng = np.random.default_rng(0)
    full, orig, tc = tmp_path / "full", tmp_path / "orig", tmp_path / "tc"
    spec = [("A.jsonl-00000001", 40, 0.4, None), ("B.jsonl-00000002", 30, 0.2, [2, 5, 16]),
            ("C.jsonl-00000003", 20, 0.2, None), ("D.jsonl-00000004", 10, 0.1, None), ("E.jsonl-00000005", 12, 0.1, None)]
    docs, entries, units = {}, [], []
    for key, nd, wt, drop in spec:
        dd = []
        for j in range(nd):
            L = int(rng.integers(1, 3 * W)) if j else 2 * W
            dd.append(rng.integers(0, 1000, size=L - 1).tolist() + [EOD])
        docs[key] = dd
        (full / key).mkdir(parents=True)
        lens = np.array([len(x) for x in dd], np.int32)
        np.concatenate([np.asarray(x, np.int32) for x in dd]).tofile(full / key / "data.bin")
        ptr = np.zeros(nd, np.int64)
        np.cumsum(lens[:-1].astype(np.int64) * 4, out=ptr[1:])
        if drop:                                         # corpus idx without the dropped docs; cache numbering = before
            (orig / key).mkdir(parents=True)
            _idx(orig / key / "data.idx", lens, ptr)
            keep = np.setdiff1d(np.arange(nd), drop)
            _idx(full / key / "data.idx", lens[keep], ptr[keep])
            (full / key / "removed_docs_quality_t500.json").write_text(json.dumps({"doc_ids": drop, "corpus_doc_ids": drop}))
        else:
            _idx(full / key / "data.idx", lens, ptr)
        prefix = str(full / key / "data")
        entries += [str(wt), prefix]
        cut = nd // 2
        for lo, hi in ((0, cut), (cut, nd)):
            units.append({"prefix": prefix, "weight": wt, "doc_lo": lo, "doc_hi": hi, "n_docs_total": nd, "part": [lo, hi]})
    (full / "blend.json").write_text(json.dumps({"train": entries}))
    (tmp_path / "plan.json").write_text(json.dumps({"units": units}))
    # cache state: A both units done; B first done, second partial = docs 15, 17, 18 (hole at 16 = a dropped doc not
    # refilled yet, like the 11-02 refill); C nothing; D first partial (2 docs); E first done (6 docs, exhausted)
    state = {("A", 0): "all", ("A", 1): "all", ("B", 0): "all", ("B", 1): [15, 17, 18], ("D", 0): 2, ("E", 0): "all"}
    for u in units:
        key = os.path.basename(os.path.dirname(u["prefix"]))
        s = state.get((key[0], 0 if u["doc_lo"] == 0 else 1))
        if s is None:
            continue
        js = list(range(u["doc_lo"], u["doc_hi"])) if s == "all" else (s if isinstance(s, list) else list(range(u["doc_lo"], u["doc_lo"] + s)))
        n = len(js)
        d = tc / pp.cache_prefix_key(u["prefix"]) / "parts" / f"{u['doc_lo']}-{u['doc_hi']}"
        d.mkdir(parents=True)
        rows, idx, r = [], [], 0
        for j in js:
            nxt = np.asarray(docs[key][j][1:], np.uint32)
            rows.append((nxt << 8) | 255)
            idx.append((j, r, len(nxt)))
            r += len(nxt)
        np.concatenate(rows).astype("<u4").tofile(d / "next_token_id_and_rank.bin")
        np.array(idx, "<i8").tofile(d / "docs.idx")
        (d / "meta.json").write_text(json.dumps({"doc_lo": u["doc_lo"], "doc_hi": u["doc_hi"], "n_docs_cached": n, "n_rows": r}))
        if key[0] == "D":       # docs.idx ahead of meta.json (writer died between the two renames): doc 2 is not committed
            nxt = np.asarray(docs[key][2][1:], np.uint32)
            with open(d / "next_token_id_and_rank.bin", "ab") as fh:
                fh.write(((nxt << 8) | 255).astype("<u4").tobytes())
            np.array(idx + [(2, r, len(nxt))], "<i8").tofile(d / "docs.idx")
    return {"tmp": tmp_path, "full": full, "orig": orig, "tc": tc, "docs": docs}


def _build(env, out, rows=200, skip=()):
    snap = str(env["tmp"] / "snap")
    if not os.path.exists(snap):
        m = pk.snapshot(str(env["tmp"] / "plan.json"), str(env["tc"]), snap, threads=4, log=lambda *a: None)
        assert m["problems"] == [] and m["complete"] == 4 and m["partial"] == 2 and m["missing"] == 4
        assert m["units_with_holes"] == 1 and m["holes_at_dropped_docs"] == 1
    return pk.build(snap, str(env["full"] / "blend.json"), rows, 1, "first_fit", 2 * W, str(env["tmp"] / out), W,
                    rows_per_shard=64, numbering_root=str(env["orig"]), skip=skip, margin=1.15, procs=2, threads=4,
                    log=lambda *a: None)


def test_prepack_build_and_verify(env):
    man = _build(env, "plan")
    skipped = {s["key"][0]: s["reason"] for s in man["inputs"]["skipped"]}
    assert skipped == {"C": "no committed teacher rows"}
    s = pk.verify(str(env["tmp"] / "plan"), e2e_rows=40, regen_rows=150, procs=2, threads=4, log=lambda *a: None)
    assert s["problems"] == [] and s["e2e"]["positions_checked"] > 1000 and s["regenerated_rows_identical"] == 150
    plan = pp.PackPlan(env["tmp"] / "plan")
    pre = {p["key"][0]: p for p in plan.prefixes}
    assert pre["E"]["presample_all"] and pre["E"]["epochs_over_available"] > 1
    seen_b_renumbered = False
    for i in range(len(plan)):
        for b in plan.row(i):
            key = plan.prefixes[int(b["prefix"])]["key"]
            c = int(b["cache_doc"])
            if key[0] == "B":
                assert c not in (2, 5, 16) and c <= 18                # never a dropped doc; only committed docs
                seen_b_renumbered |= int(b["doc"]) != c
            if key[0] == "D":
                assert c < 2
            d = env["docs"][key][c]
            k, ln = int(b["k"]), int(b["len"])
            assert plan.tokens(b).tolist() == d[k * W:k * W + ln]
            unit, r0, r1 = plan.teacher_rows(b)
            nt = (np.fromfile(env["tc"] / unit / "next_token_id_and_rank.bin", "<u4") >> 8).tolist()
            assert nt[r0:r1] == d[k * W + 1:k * W + 1 + (r1 - r0)]
    assert seen_b_renumbered


def test_prepack_skip_and_corruption(env):
    man = _build(env, "plan2", skip=["D.jsonl-00000004"])
    assert {s["key"][0] for s in man["inputs"]["skipped"]} == {"C", "D"}
    root = env["tmp"] / "plan2"
    assert pk.verify(str(root), e2e_rows=10, log=lambda *a: None)["problems"] == []
    bad_tc = env["tmp"] / "tc_bad"
    shutil.copytree(env["tc"], bad_tc)
    m = json.load(open(root / "manifest.json"))
    p = root / f"{m['shards'][0]['name']}.blocks.npy"
    a = np.load(p)
    a["tc_row"][0] += 1
    np.save(p, a)
    s = pk.verify(str(root), e2e_rows=10, log=lambda *a: None)
    assert any("sha256" in x for x in s["problems"]) and any("tc_row" in x for x in s["problems"])


def test_snapshot_refuses_holes_at_kept_documents(env):
    """A partial unit whose committed documents skip a document the corpus still has is a problem (not silently used)."""
    u = [x for x in json.load(open(env["tmp"] / "plan.json"))["units"] if "A.jsonl" in x["prefix"] and x["doc_lo"] == 0][0]
    d = env["tc"] / pp.cache_prefix_key(u["prefix"]) / "parts" / f"{u['doc_lo']}-{u['doc_hi']}"
    di = np.fromfile(d / "docs.idx", "<i8").reshape(-1, 3)
    keep = di[[0, 1, 3]].copy()                              # docs 0, 1, 3: hole at doc 2, which A did not drop
    keep[:, 1] = np.r_[0, np.cumsum(keep[:-1, 2])]           # rows contiguous, consistent with meta.json
    keep.astype("<i8").tofile(d / "docs.idx")
    m = json.load(open(d / "meta.json"))
    m["n_docs_cached"], m["n_rows"] = 3, int(keep[:, 2].sum())
    (d / "meta.json").write_text(json.dumps(m))
    snap = pk.snapshot(str(env["tmp"] / "plan.json"), str(env["tc"]), str(env["tmp"] / "snap_bad"), threads=4, log=lambda *a: None)
    assert any("holes outside the dropped documents" in p for p in snap["problems"])
