"""dpl.data.pack_plan_32k_par: the C++ packer == its Python twin == the sequential packer, in any chunking (the buffer is
carried over, no flush at a chunk boundary); the merge by (C / w, prefix) == the sequential fair queueing; end to end on
a tiny in-progress fake cache (committed / partial / missing units, a renumbered prefix, a prefix without committed
documents, a user skip, an exhausted prefix drawn many passes): the plan's rows == the sequential packer on the global
stream and do not depend on the segmentation; verify, determinism, resume, continue-from (phase 2 avoids phase 1's
blocks) and corruption detection."""
import heapq
import json
import os
import shutil

import numpy as np
import pytest

from dpl.data import pack_plan_32k as pp
from dpl.data import pack_plan_32k_par as par
from dpl.data import pack_plan_32k_prepack as pk

EOD = 151643
W = 64


# ----------------------------------------------------------------------------------------------------------------------
# packer + merge
# ----------------------------------------------------------------------------------------------------------------------

def _stream(rng, n, W, p_full=0.05):
    ln = rng.integers(1, W, size=n)
    ln[rng.random(n) < p_full] = W
    return ln.astype(np.uint16)


def _ref_rows(ln, W, B, key=lambda i: i):
    """Rows of the sequential packer (pp._RefPacker) on a pull-ordered stream, until it needs a block the stream lacks."""
    it = iter(range(len(ln)))

    def pull():
        i = next(it)                         # StopIteration once the stream is exhausted
        return [(i, 0, 0, int(ln[i]), 0)]
    ref = pp._RefPacker(W, B, "first_fit", pull)
    rows = []
    try:
        while True:
            rows.append([key(b[0]) for b in ref.next_row()])
    except (StopIteration, RuntimeError):
        pass
    return rows


@pytest.mark.parametrize("B", [W, 2 * W, 8 * W])
def test_cpp_packer_equals_python_twin(B):
    rng = np.random.default_rng(B)
    for n in (0, 1, 5, 300, 3000):
        ln = _stream(rng, n, W)
        order, nb = par.pack_first_fit(ln, W, B)
        ro, rn = par._ref_pack_first_fit(ln.tolist(), W, B)
        assert order.tolist() == ro and nb.tolist() == rn
        assert sorted(order.tolist()) == list(range(n))                  # every block placed once
        st = np.r_[0, np.cumsum(nb.astype(np.int64))]
        assert all(int(ln[order[st[r]:st[r + 1]]].astype(np.int64).sum()) <= W for r in range(len(nb)))


def test_packer_rows_equal_the_sequential_packer_until_the_stream_ends():
    rng = np.random.default_rng(1)
    ln = _stream(rng, 5000, W)
    order, nb = par.pack_first_fit(ln, W, 8 * W)
    rows = _ref_rows(ln, W, 8 * W)
    st = np.r_[0, np.cumsum(nb.astype(np.int64))]
    assert len(rows) > 50
    for r, row in enumerate(rows):
        assert order[st[r]:st[r + 1]].tolist() == row


@pytest.mark.parametrize("B", [W, 2 * W, 8 * W])
def test_chunked_feed_equals_one_feed_and_never_flushes(B):
    """Any chunking of the stream gives the rows of one feed (C++ == twin, state included); a packer restored from a
    saved state continues identically; without flush no row is emitted that the sequential packer would not emit."""
    rng = np.random.default_rng(100 + B)
    ln = _stream(rng, 4000, W)
    whole_o, whole_n = par.pack_first_fit(ln, W, B)
    seq = _ref_rows(ln, W, B)
    for trial in range(6):
        cuts = np.sort(rng.choice(np.arange(1, len(ln)), size=int(rng.integers(1, 40)), replace=False))
        edges = [0] + cuts.tolist() + [len(ln)]
        pkr = par._Packer(W, B)
        ref_state = ([], [])
        o_all, n_all = [], []
        for a, b in zip(edges[:-1], edges[1:]):
            if trial % 2:                                   # resume from the saved state in a fresh packer
                st = pkr.state()
                pkr = par._Packer(W, B)
                pkr.set_state(*st)
            o, n = pkr.feed(ln[a:b], a)
            ro, rn, ref_state = par._ref_feed(ref_state, ln[a:b].tolist(), a, W, B, False)
            assert o.tolist() == ro and n.tolist() == rn
            pend, bidx, blen = pkr.state()
            assert pend.tolist() == ref_state[0] and list(zip(bidx.tolist(), blen.tolist())) == ref_state[1]
            o_all += o.tolist()
            n_all += n.tolist()
        # no flush so far: exactly the sequential packer's rows, nothing more
        st = np.r_[0, np.cumsum(n_all)].astype(np.int64)
        assert [o_all[st[r]:st[r + 1]] for r in range(len(n_all))] == seq
        o, n = pkr.feed(ln[:0], len(ln), flush=True)        # end of the stream
        assert o_all + o.tolist() == whole_o.tolist() and n_all + n.tolist() == whole_n.tolist()


def test_merge_by_virtual_time_is_fair_queueing():
    rng = np.random.default_rng(2)
    P = 7
    w = rng.random(P) + 0.05
    w /= w.sum()
    seqs = [rng.integers(1, W + 1, size=int(rng.integers(50, 400))) for _ in range(P)]
    # sequential fair queueing: next = argmin over prefixes of (pulled + next length) / w, ties -> smaller id
    pos, pulled, heap, seq_order = [0] * P, [0] * P, [], []
    for i in range(P):
        heapq.heappush(heap, (float(seqs[i][0]) / w[i], i))
    while heap:
        _, i = heapq.heappop(heap)
        seq_order.append((i, pos[i]))
        pulled[i] += int(seqs[i][pos[i]])
        pos[i] += 1
        if pos[i] < len(seqs[i]):
            heapq.heappush(heap, (float(pulled[i] + seqs[i][pos[i]]) / w[i], i))
    keys = np.concatenate([np.cumsum(s).astype(np.float64) / w[i] for i, s in enumerate(seqs)])
    pid = np.concatenate([np.full(len(s), i) for i, s in enumerate(seqs)])
    idx = np.concatenate([np.arange(len(s)) for s in seqs])
    o = np.lexsort((pid, keys))
    assert list(zip(pid[o].tolist(), idx[o].tolist())) == seq_order


# ----------------------------------------------------------------------------------------------------------------------
# end to end on a fake cache
# ----------------------------------------------------------------------------------------------------------------------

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
    spec = [("A.jsonl-00000001", 60, 0.4, None), ("B.jsonl-00000002", 30, 0.2, [2, 5, 16]),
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
        if drop:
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
    state = {("A", 0): "all", ("A", 1): "all", ("B", 0): "all", ("B", 1): [15, 17, 18], ("D", 0): 2, ("E", 0): "all"}
    for u in units:
        key = os.path.basename(os.path.dirname(u["prefix"]))
        s = state.get((key[0], 0 if u["doc_lo"] == 0 else 1))
        if s is None:
            continue
        js = list(range(u["doc_lo"], u["doc_hi"])) if s == "all" else (s if isinstance(s, list) else list(range(u["doc_lo"], u["doc_lo"] + s)))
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
        (d / "meta.json").write_text(json.dumps({"doc_lo": u["doc_lo"], "doc_hi": u["doc_hi"], "n_docs_cached": len(js), "n_rows": r}))
        if key[0] == "D":       # docs.idx ahead of meta.json: doc 2 is not committed
            nxt = np.asarray(docs[key][2][1:], np.uint32)
            with open(d / "next_token_id_and_rank.bin", "ab") as fh:
                fh.write(((nxt << 8) | 255).astype("<u4").tobytes())
            np.array(idx + [(2, r, len(nxt))], "<i8").tofile(d / "docs.idx")
    snap = tmp_path / "snap"
    m = pk.snapshot(str(tmp_path / "plan.json"), str(tc), str(snap), threads=4, log=lambda *a: None)
    assert m["problems"] == []
    return {"tmp": tmp_path, "full": full, "orig": orig, "tc": tc, "docs": docs, "snap": snap}


def _build(env, name, rows=120, skip=(), cont=(), seg_rows=8, procs=2, blend=None, index=None):
    out = str(env["tmp"] / name)
    work = out + ".work"
    par.init(work, str(env["snap"]), str(blend or env["full"] / "blend.json"), rows, 1, W, 2 * W, 32, seg_rows,
             str(env["orig"]), skip, cont, 0.5, {"recipe": "test"}, log=lambda *a: None,
             index_root=str(index) if index else None)
    par.run(work, out, procs=procs, log=lambda *a: None)
    return out, work


def _details(out):
    return json.load(open(os.path.join(out, "manifest_details.json")))


def _shas(out):
    return [(s["blocks_sha256"], s["nblocks_sha256"]) for s in _details(out)["shards"]]


def _check_addresses(env, out):
    plan = pp.PackPlan(out)
    for i in range(len(plan)):
        for b in plan.row(i):
            key = plan.prefixes[int(b["prefix"])]["key"]
            c = int(b["cache_doc"])
            if key[0] == "B":
                assert c not in (2, 5, 16) and c <= 18
            if key[0] == "D":
                assert c < 2
            d = env["docs"][key][c]
            k, ln = int(b["k"]), int(b["len"])
            assert plan.tokens(b).tolist() == d[k * W:k * W + ln]
            unit, r0, r1 = plan.teacher_rows(b)
            assert plan.teacher_dir(b) == str(env["tc"] / unit)      # format /2: tc_path of the prefix + the unit's part
            nt = (np.fromfile(env["tc"] / unit / "next_token_id_and_rank.bin", "<u4") >> 8).tolist()
            assert nt[r0:r1] == d[k * W + 1:k * W + 1 + (r1 - r0)]
    return plan


def test_build_verify_addresses(env):
    out, work = _build(env, "plan")
    man = _details(out)
    assert {s["key"][0]: s["reason"] for s in man["inputs"]["skipped"]} == {"C": "no committed teacher rows"}
    assert man["stats"]["rows"] == 120 and man["stats"]["chunks_used"] > 3
    s = par.verify(out, procs=2, e2e_rows=40, max_pad=W, log=lambda *a: None)
    assert s["problems"] == [] and s["e2e"]["positions_checked"] > 1000
    plan = _check_addresses(env, out)
    pre = {p["key"][0]: p for p in plan.prefix_stats}
    assert pre["E"]["epochs_over_available"] > 1 and pre["E"]["passes_to_t_max"] > 1
    # no block twice before the prefix's pass is complete (draw table, pass by pass)
    for j, p in enumerate(plan.prefixes):
        info = json.load(open(os.path.join(work, "draws", f"p{j:05d}.json")))
        rec = np.load(os.path.join(work, "draws", f"p{j:05d}.rec.npy"))
        k = rec["cache_doc"].astype(np.int64) * 65536 + rec["k"]
        st = info["pass_starts"] + [len(rec)]
        for q in range(len(st) - 1):
            x = k[st[q]:st[q + 1]]
            assert len(np.unique(x)) == len(x)
            if q < len(st) - 2:                         # a finished pass holds every available block exactly once
                assert len(x) == info["avail_blocks"]


def _global_stream(work):
    cfg = json.load(open(os.path.join(work, "config.json")))
    seg = par._seg_table(work, cfg)
    return cfg, np.concatenate([par._segment_stream(work, cfg, seg, s) for s in range(cfg["n_segments"])])


def test_segments_concatenate_to_the_global_fair_queue(env):
    out, work = _build(env, "plan")
    cfg, cat = _global_stream(work)
    keys, pids, recs = [], [], []
    for j, p in enumerate(cfg["prefixes"]):
        cum = np.load(os.path.join(work, "draws", f"p{j:05d}.cum.npy"))
        keys.append(cum.astype(np.float64) / p["weight"])
        pids.append(np.full(len(cum), j))
        recs.append(np.load(os.path.join(work, "draws", f"p{j:05d}.rec.npy")))
    o = np.lexsort((np.concatenate(pids), np.concatenate(keys)))
    assert np.array_equal(cat.view(np.uint8), np.concatenate(recs)[o].view(np.uint8))


def test_plan_rows_equal_the_sequential_packer_across_segments(env):
    """Many segments: every row of the plan == the sequential packer's row on the global pull-ordered stream."""
    out, work = _build(env, "plan_seq", rows=120, seg_rows=8)
    cfg, stream = _global_stream(work)
    assert cfg["n_segments"] > 10
    rows = _ref_rows(stream["len"], W, 2 * W)
    plan = pp.PackPlan(out)
    assert len(rows) >= len(plan) == 120
    for r in range(len(plan)):
        assert np.array_equal(plan.row(r).view(np.uint8), stream[rows[r]].view(np.uint8))


def test_plan_does_not_depend_on_the_segmentation(env):
    """1 segment, 3-row segments, 8-row segments, 50-row segments: byte-identical shards (no flush at a boundary, no
    sparse row there)."""
    ref, w1 = _build(env, "seg_one", seg_rows=10_000)
    assert json.load(open(os.path.join(w1, "config.json")))["n_segments"] == 1
    for sr in (3, 8, 50):
        out, _ = _build(env, f"seg_{sr}", seg_rows=sr)
        assert _shas(out) == _shas(ref)
        a, b = (_details(o)["stats"] for o in (out, ref))
        assert a["pad_max"] == b["pad_max"] and a["pad_tokens"] == b["pad_tokens"]


def test_deterministic_and_resumable(env):
    out1, w1 = _build(env, "p1")
    out2, w2 = _build(env, "p2", procs=1)
    assert _shas(out1) == _shas(out2)
    # resume: drop one prefix's draws, two segment streams and the packing from chunk 3 on -> identical
    shutil.rmtree(out2)
    for f in ("p00000.json", "p00000.rec.npy", "p00000.cum.npy", "seg_lo.npy"):
        os.remove(os.path.join(w2, "draws", f))
    for s in (0, 5):
        os.remove(os.path.join(w2, "stream", f"s{s:05d}.json"))
    os.remove(os.path.join(w2, "rows", "c00003.json"))
    par.run(w2, out2, procs=2, log=lambda *a: None)
    assert _shas(out1) == _shas(out2)
    assert par.verify(out2, procs=2, e2e_rows=10, max_pad=W, log=lambda *a: None)["problems"] == []


def test_continue_from_avoids_phase1_blocks(env):
    out1, _ = _build(env, "phase1", rows=20, skip=["E.jsonl-00000005", "D.jsonl-00000004"])
    out2, w2 = _build(env, "phase2", rows=20, skip=["E.jsonl-00000005", "D.jsonl-00000004"], cont=[out1])
    assert par.verify(out2, procs=2, e2e_rows=10, max_pad=W, log=lambda *a: None)["problems"] == []
    p1, p2 = pp.PackPlan(out1), pp.PackPlan(out2)

    def used(plan):
        u = {}
        for i in range(len(plan)):
            for b in plan.row(i):
                u.setdefault(plan.prefixes[int(b["prefix"])]["key"], set()).add((int(b["cache_doc"]), int(b["k"])))
        return u
    u1, u2 = used(p1), used(p2)
    for key in u2:
        j = [p["key"] for p in p2.prefixes].index(key)
        info = json.load(open(os.path.join(w2, "draws", f"p{j:05d}.json")))
        assert info["excluded_blocks"] == len(u1.get(key, ()))
        if len(info["pass_starts"]) == 1:              # phase 2 stayed in its pass 0 -> nothing of phase 1 repeated
            assert not (u1.get(key, set()) & u2[key])
    # an earlier plan in format /1 (prefixes.json a list, one manifest) is continued the same way
    old = str(env["tmp"] / "phase1_as_v1")
    shutil.copytree(out1, old)
    m1 = json.load(open(os.path.join(old, "manifest.json")))
    json.dump({"format": "dpl.pack_plan_32k/1", "params": m1["params"], "shards": m1["shards"]},
              open(os.path.join(old, "manifest.json"), "w"))
    json.dump([{"id": j, "key": p["key"]} for j, p in enumerate(p1.prefixes)], open(os.path.join(old, "prefixes.json"), "w"))
    out3, _ = _build(env, "phase2_from_v1", rows=20, skip=["E.jsonl-00000005", "D.jsonl-00000004"], cont=[old])
    assert _shas(out3) == _shas(out2)


def test_subset_blend_continues_phase1(env):
    """Phase 2's blend is a strict subset of phase 1's, in another order with other weights (cosmos_lightning): the
    prefixes of phase 1 are matched by key, pass 0 avoids phase 1's blocks, addresses stay right."""
    out1, _ = _build(env, "p1_full", rows=20, skip=["E.jsonl-00000005", "D.jsonl-00000004"])
    full = json.load(open(env["full"] / "blend.json"))["train"]
    paths = {os.path.basename(os.path.dirname(p))[0]: p for p in full[1::2]}
    sub = env["tmp"] / "blend_sub.json"
    sub.write_text(json.dumps({"train": ["3", paths["B"], "1", paths["A"]]}))          # phase 1 order: A, B
    out2, w2 = _build(env, "p2_sub", rows=20, cont=[out1], blend=sub)
    assert par.verify(out2, procs=2, e2e_rows=10, max_pad=W, log=lambda *a: None)["problems"] == []
    p1, p2 = pp.PackPlan(out1), _check_addresses(env, out2)
    assert [p["key"][0] for p in p2.prefixes] == ["B", "A"] and [p["key"][0] for p in p1.prefixes][:2] == ["A", "B"]
    man = _details(out2)
    assert man["inputs"]["prefixes_in_blend"] == 2 and man["inputs"]["blend"] == str(sub)
    assert json.load(open(os.path.join(out2, "manifest.json")))["blend"] == str(sub)

    def used(plan):
        u = {}
        for i in range(len(plan)):
            for b in plan.row(i):
                u.setdefault(plan.prefixes[int(b["prefix"])]["key"], set()).add((int(b["cache_doc"]), int(b["k"])))
        return u
    u1, u2 = used(p1), used(p2)
    assert set(k[0] for k in u2) <= {"A", "B"}
    excl = 0
    for j, p in enumerate(p2.prefixes):
        info = json.load(open(os.path.join(w2, "draws", f"p{j:05d}.json")))
        assert info["excluded_blocks"] == len(u1.get(p["key"], ()))
        excl += info["excluded_blocks"]
        if len(info["pass_starts"]) == 1:
            assert not (u1.get(p["key"], set()) & u2.get(p["key"], set()))
    assert excl > 0
    with pytest.raises(ValueError, match="outside the snapshot"):
        bad = env["tmp"] / "blend_bad.json"
        bad.write_text(json.dumps({"train": ["1", paths["A"], "1", str(env["full"] / "nope" / "data")]}))
        _build(env, "p2_bad", rows=20, blend=bad)
    with pytest.raises(ValueError, match="more than once"):
        dup = env["tmp"] / "blend_dup.json"
        dup.write_text(json.dumps({"train": ["1", paths["A"], "1", paths["A"]]}))
        _build(env, "p2_dup", rows=20, blend=dup)


def _index_tree(env, name, drop, shift=None, bin_link=True):
    """An idx-only tree over the corpus data.bin (the layout of ultra_v3_phase1_full_rtf500): per prefix a data.idx
    without the documents ``drop[first letter of the key]`` (numbers of the cache numbering = data.bin order)."""
    root = env["tmp"] / name
    kept = {}
    for p in json.load(open(env["full"] / "blend.json"))["train"][1::2]:
        key = os.path.basename(os.path.dirname(p))
        dd = env["docs"][key]
        lens = np.array([len(x) for x in dd], np.int32)
        ptr = np.zeros(len(dd), np.int64)
        np.cumsum(lens[:-1].astype(np.int64) * 4, out=ptr[1:])
        keep = np.setdiff1d(np.arange(len(dd)), drop.get(key[0], []))
        kept[key] = keep.tolist()
        (root / key).mkdir(parents=True)
        pk_ = ptr[keep].copy()
        if shift == key[0]:
            pk_[1] += 4                                    # not the start of a document
        _idx(root / key / "data.idx", lens[keep], pk_)
        if bin_link:                                       # the tree's data.bin is the corpus data.bin (a link)
            os.symlink(str(env["full"] / key / "data.bin"), str(root / key / "data.bin"))
    return root, kept


def test_index_root_decides_the_documents(env):
    """--index-root (ultra_v3_phase1_full_rtf500 over the corpus): the documents are those of another idx tree over the
    same data.bin. A document it drops is never drawn, a document it keeps is drawn even where the corpus idx dropped it
    (B 2), ``doc`` is the number in the index tree's idx, token and teacher addresses stay right."""
    drop = {"A": [3, 40], "B": [5, 7, 16]}                 # the corpus idx of B dropped 2, 5, 16
    root, kept = _index_tree(env, "rtf", drop)
    out, work = _build(env, "plan_index", rows=400, index=root)
    assert par.verify(out, procs=2, e2e_rows=20, max_pad=W, log=lambda *a: None)["problems"] == []
    plan = pp.PackPlan(out)
    assert _details(out)["inputs"]["index_root"] == str(root)
    seen = {}
    for i in range(len(plan)):
        for b in plan.row(i):
            pr = plan.prefixes[int(b["prefix"])]
            key, c, k, ln = pr["key"], int(b["cache_doc"]), int(b["k"]), int(b["len"])
            # tk.idx = the index tree's idx (doc numbers), tk.path = the blend prefix's token file, tc keyed by the blend path
            assert pr["tk_idx"] == str(root / key / "data.idx") and pr["tk_path"] == str(env["full"] / key / "data.bin")
            assert pr["tc_path"] == str(env["tc"] / pp.cache_prefix_key(str(env["full"] / key / "data")))
            assert kept[key][int(b["doc"])] == c           # doc = the number in the index tree's idx
            d = env["docs"][key][c]
            assert plan.tokens(b).tolist() == d[k * W:k * W + ln]
            unit, r0, r1 = plan.teacher_rows(b)
            nt = (np.fromfile(env["tc"] / unit / "next_token_id_and_rank.bin", "<u4") >> 8).tolist()
            assert nt[r0:r1] == d[k * W + 1:k * W + 1 + (r1 - r0)]
            seen.setdefault(key[0], set()).add(c)
    # every prefix is drawn for more than one pass at 400 rows: exactly the cached documents the index tree keeps
    assert seen == {"A": set(range(60)) - {3, 40}, "B": (set(range(15)) - {5, 7}) | {15, 17, 18}, "D": {0, 1},
                    "E": set(range(6))}
    assert {p["key"][0]: p["avail_docs"] for p in plan.prefix_stats} == {"A": 58, "B": 16, "D": 2, "E": 6}
    # without the index tree the corpus idx decides: B 2 is not drawn, A 3 and 40 are
    out0, _ = _build(env, "plan_noindex", rows=400)
    p0 = pp.PackPlan(out0)
    s0 = {}
    for i in range(len(p0)):
        for b in p0.row(i):
            s0.setdefault(p0.prefixes[int(b["prefix"])]["key"][0], set()).add(int(b["cache_doc"]))
    assert 2 not in s0["B"] and {3, 40} <= s0["A"] and {5, 7} <= s0["B"] | {5, 7} and 5 not in s0["B"] and 7 in s0["B"]
    # an index tree that keeps a document without teacher rows (B 16: a hole of the partial unit) fails loudly
    root2, _ = _index_tree(env, "rtf_hole", {"B": [5, 7]})
    with pytest.raises(Exception):
        _build(env, "plan_index_hole", rows=400, index=root2)
    # an index tree whose pointers are not document starts of the data.bin is refused
    root3, _ = _index_tree(env, "rtf_shift", {}, shift="A")
    with pytest.raises(Exception, match="does not list documents"):
        _build(env, "plan_index_shift", rows=400, index=root3)
    with pytest.raises(ValueError, match="no <key>/data.idx"):
        _build(env, "plan_index_missing", rows=400, index=env["tmp"] / "nowhere")
    # tokens are read from the blend prefix's data.bin (tk.path), so an index tree needs no data.bin of its own
    root4, _ = _index_tree(env, "rtf_nobin", drop, bin_link=False)
    out4, _ = _build(env, "plan_index_nobin", rows=400, index=root4)
    assert par.verify(out4, procs=2, e2e_rows=10, max_pad=W, log=lambda *a: None)["problems"] == []


def test_format_2_layout(env):
    """The plan is written as dpl.pack_plan_32k/2 (layout of 2026-11-21 13:30): manifest.json holds only what the
    dataloader reads, everything else is in manifest_details.json; prefixes.json = {root: {id: dir}, prefix: {id: {key,
    tk: {idx, path}, tc: {idx, path, unit_lo, parts}}}} with paths "<$id>/rest"; no teacher_units.json; the statistics
    are in prefixes_stats.json; JSON = json.dumps(indent=4) without a trailing newline (prefixes.json: integer lists on one
    line)."""
    out, work = _build(env, "plan_f2")
    names = ("manifest.json", "manifest_details.json", "prefixes.json", "prefixes_stats.json")
    raw = {f: open(os.path.join(out, f)).read() for f in names}
    man, det, pre, st = (json.loads(raw[f]) for f in names)
    assert all(raw[f] == json.dumps(json.loads(raw[f]), indent=4) for f in names if f != "prefixes.json")
    assert raw["prefixes.json"] == par._dumps_prefixes(pre) and '"parts": [' in raw["prefixes.json"]
    assert sorted(os.listdir(out)) == sorted(list(names) + ["snapshot"] + [f"{s['name']}.{x}.npy" for s in man["shards"]
                                                                          for x in ("blocks", "nblocks")])
    assert list(man) == ["format", "created_at", "blend", "params", "shards"] and man["format"] == "dpl.pack_plan_32k/2"
    assert man["blend"] == str(env["full"] / "blend.json") and man["params"] == {"W": W, "n_rows": 120, "rows_per_shard": 32}
    assert all(list(s) == ["name", "row_lo", "row_hi"] for s in man["shards"])
    assert [(s["row_lo"], s["row_hi"]) for s in man["shards"]] == [(0, 32), (32, 64), (64, 96), (96, 120)]
    assert list(det) == ["note", "history", "files", "mode", "code", "inputs", "params", "training", "teacher", "row_rule",
                         "block_dtype", "read", "flags", "stats", "shards"]
    assert det["mode"] == "prepack_par" and det["history"] == [f"{man['created_at'][:10]} written as dpl.pack_plan_32k/2 "
                                                               f"by the code below"]
    assert list(det["files"]) == ["prefixes.json", "prefixes_stats.json", "rows_<lo>-<hi>.nblocks.npy",
                                  "rows_<lo>-<hi>.blocks.npy", "manifest_details.json", "snapshot/", "manifest.json"]
    assert list(det["inputs"]) == ["blend", "blend_sha256", "split", "prefixes_in_blend", "prefixes", "skipped", "cache_root",
                                   "numbering_root", "index_root", "continue_from", "snapshot", "work"]
    assert det["inputs"]["blend"] == man["blend"]
    assert list(det["params"]) == ["seed", "algo", "buffer_tokens", "segment_rows", "n_segments", "t_max", "time_margin",
                                   "draw_unit", "interleave", "segments"]
    assert list(det["teacher"]) == ["units", "rows_of_block"] and list(det["read"]) == ["tokens", "teacher", "doc"]
    assert [s["name"] for s in det["shards"]] == [s["name"] for s in man["shards"]]
    assert all(list(s) == ["name", "rows", "blocks", "tokens", "pad_tokens", "pad_fraction", "full_block_rows",
                           "blocks_per_row_max", "pad_max", "rows_pad_gt_1024", "rows_pad_gt_half", "blocks_bytes",
                           "nblocks_bytes", "blocks_sha256", "nblocks_sha256"] for s in det["shards"])
    assert sum(s["rows"] for s in det["shards"]) == det["stats"]["rows"] == 120
    # prefixes.json: the root table in order of first use (the corpus tree for tk.idx / tk.path, then the cache)
    assert list(pre) == ["root", "prefix"]
    assert pre["root"] == {"0": str(env["full"]), "1": str(env["tc"])}
    snap = json.load(open(env["snap"] / "snapshot.json"))
    assert list(pre["prefix"]) == [str(i) for i in range(4)] == list(st)
    units = []
    for i, v in pre["prefix"].items():
        key = v["key"]
        assert list(v) == ["key", "tk", "tc"] and list(v["tk"]) == ["idx", "path"]
        assert list(v["tc"]) == ["path", "unit_lo", "parts"]
        assert v["tk"] == {"idx": f"<$0>/{key}/data.idx", "path": f"<$0>/{key}/data.bin"}
        name = pp.cache_prefix_key(str(env["full"] / key / "data"))
        assert v["tc"]["path"] == f"<$1>/{name}"
        b = v["tc"]["parts"]
        mine = [f"{name}/parts/{x}-{y}" for x, y in zip(b, b[1:])]
        assert snap["unit_rel"][v["tc"]["unit_lo"]:v["tc"]["unit_lo"] + len(mine)] == mine
        units += mine
        assert list(st[i]) == ["key", "weight", "weight_blend", "avail_docs", "avail_blocks", "avail_tokens",
                               "excluded_blocks", "draws_to_t_max", "passes_to_t_max", "blocks_placed", "tokens_placed",
                               "epochs_over_available", "share_placed"] and st[i]["key"] == key
    assert sorted(units) == sorted(u for u in snap["unit_rel"] if not u.startswith(pp.cache_prefix_key(
        str(env["full"] / "C.jsonl-00000003" / "data"))))          # C (no committed rows) is not in the plan
    assert sum(x["tokens_placed"] for x in st.values()) == det["stats"]["tokens"]
    plan = pp.PackPlan(out)
    assert plan.format == pp.FORMAT_2 and plan.details["mode"] == "prepack_par" and len(plan.prefix_stats) == 4
    assert [p["tk_path"] for p in plan.prefixes] == [str(env["full"] / v["key"] / "data.bin") for v in pre["prefix"].values()]
    # a unit that is the cache directory itself has parts null
    assert par._tc_units(["x/parts/0-5", "y", "z/parts/0-2", "z/parts/2-9"], np.array([1]), "y") == (1, None)
    assert par._tc_units(["x/parts/0-5", "y", "z/parts/0-2", "z/parts/2-9"], np.array([2, 3]), "z") == (2, [0, 2, 9])
    with pytest.raises(RuntimeError, match="not consecutive"):
        par._tc_units(["z/parts/0-2", "y", "z/parts/2-9"], np.array([0, 2]), "z")
    with pytest.raises(RuntimeError, match="not the next part"):
        par._tc_units(["z/parts/0-2", "z/parts/3-9"], np.array([0, 1]), "z")
    # verify reads the /2 files: a wrong path in prefixes.json, a manifest with a field too many and a teacher_units.json
    # are problems
    quiet = dict(procs=2, e2e_rows=0, max_pad=W, log=lambda *a: None)
    assert par.verify(out, **quiet)["problems"] == []
    bad = json.loads(raw["prefixes.json"])
    bad["prefix"]["1"]["tc"]["unit_lo"] += 1
    open(os.path.join(out, "prefixes.json"), "w").write(par._dumps_prefixes(bad))
    assert any("prefixes.json entry 1" in x for x in par.verify(out, **quiet)["problems"])
    open(os.path.join(out, "prefixes.json"), "w").write(raw["prefixes.json"])
    open(os.path.join(out, "manifest.json"), "w").write(json.dumps({**man, "mode": "prepack_par"}, indent=4))
    assert any("format /2 manifest" in x for x in par.verify(out, **quiet)["problems"])
    open(os.path.join(out, "manifest.json"), "w").write(raw["manifest.json"])
    open(os.path.join(out, "teacher_units.json"), "w").write("{}")
    assert any("teacher_units.json" in x for x in par.verify(out, **quiet)["problems"])


def test_verify_detects_corruption_and_sparse_rows(env):
    out, work = _build(env, "plan_bad")
    quiet = dict(procs=2, e2e_rows=0, log=lambda *a: None)
    assert par.verify(out, max_pad=W, **quiet)["problems"] == []
    # a row with more padding than allowed is a problem (the tiny corpus has padded rows; max_pad 0 flags them)
    s = par.verify(out, max_pad=0, **quiet)
    assert any("padding tokens" in x for x in s["problems"]) and s["pad_max_row"] > 0
    # a shard changed after planning
    m = json.load(open(os.path.join(out, "manifest.json")))
    p = os.path.join(out, f"{m['shards'][0]['name']}.blocks.npy")
    a = np.load(p)
    a["tc_row"][0] += 1
    np.save(p, a)
    s = par.verify(out, max_pad=W, **quiet)
    assert any("sha256" in x for x in s["problems"]) and any("gathered from the streams" in x for x in s["problems"])
    # the packing of a chunk changed: caught by re-packing from the saved state
    q = os.path.join(work, "rows", "c00002.order.npy")
    o = np.load(q)
    o[[0, 1]] = o[[1, 0]]
    np.save(q, o)
    s = par.verify(out, max_pad=W, **quiet)
    assert any("re-packing" in x for x in s["problems"])
    # a wrong teacher row in a draw table: caught by the per-prefix check (and the stream no longer matches the draws)
    q = os.path.join(work, "draws", "p00000.rec.npy")
    r = np.load(q)
    r["tc_row"][0] += 1
    np.save(q, r)
    s = par.verify(out, max_pad=W, **quiet)
    assert any("tc_row" in x for x in s["problems"]) and any("merge of its draw slices" in x for x in s["problems"])
