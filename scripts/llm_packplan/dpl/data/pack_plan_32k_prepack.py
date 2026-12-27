"""dpl.data.pack_plan_32k_prepack - a preliminary pack plan over the part of a corpus an IN-PROGRESS teacher cache covers.

User 2026-11-05: what we train on is decided by data.idx (the current, post-filter one); only documents that already have
teacher rows can be used, so: take a snapshot of the cache (re-taken only on the user's word), restrict every prefix to the
documents of its idx that the cache already holds, skip prefixes without any (and the ones the user excludes), renormalise
the blend over the rest and pack.

Subcommands (python -m dpl.data.pack_plan_32k_prepack ...):
  snapshot  READ-ONLY scan of the cache: for every unit of the teacher-pass plan, its committed documents (meta.json; the
            docs.idx of a partially written unit, which must be [doc_lo, doc_lo + n)). writer.lock is never taken.
            -> <snap>/units.npz + snapshot.json
  build     per included prefix:
              available = committed documents (cache numbering) that the corpus idx still has, in corpus numbering. The cache
              numbering of a prefix is --cache-numbering-root/<key>/data.idx when that file exists (the pre-3.5 idx of the
              529 filtered prefixes; the documents the corpus idx dropped are listed in <prefix dir>/removed_docs_*.json)
              and the corpus idx otherwise;
              blocks of W tokens; a deterministic random pre-sample of blocks (sha256 seed per prefix) covering the
              prefix's share x margin, or all blocks when the share needs them;
            the dpl.data.pack_plan_32k core packs the pre-sampled blocks with each block as a pseudo document, so its
            block-level permutation per pass, token fair queueing and first-fit packing apply unchanged (a uniform random
            subset of the available blocks in random order = the head of a permutation of all of them);
            then per planned block: corpus (doc, k, flags), token address (corpus data.idx pointer / 4 + kW) and teacher
            address (unit from the snapshot, row from that unit's docs.idx).
  verify    independent checks of a built plan, touching only the planned documents.
The output is a dpl.data.pack_plan_32k plan (PackPlan reads it; manifest["mode"] == "prepack"); tc_unit indexes
teacher_units.json = every unit of the teacher-pass plan, in plan order.
"""
from __future__ import annotations

import argparse
import hashlib
import json
import os
import shutil
import sys
import time
from concurrent.futures import ThreadPoolExecutor
from multiprocessing import Pool
from pathlib import Path
from typing import Any, Optional, Sequence

import numpy as np

from dpl.data.pack_plan_32k import (BLOCK_DTYPE, CORE_DTYPE, FLAG_FULL, FLAG_LAST, FORMAT, NO_TEACHER, ROWS_PER_SHARD,
                                    W_DEFAULT, ALGOS, Corpus, PackPlan, _code_info, _now, _planner, _row_stats,
                                    _shard_name, cache_prefix_key, read_idx, sha_file)

__all__ = ["snapshot", "build", "verify"]

MODE = "prepack"
PAD_EST = 0.00045            # padding of first_fit / 8W measured on the 80e9 plans; only sizes the pre-sample target


def _log_default(*a):
    print(*a, flush=True)


# ----------------------------------------------------------------------------------------------------------------------
# snapshot
# ----------------------------------------------------------------------------------------------------------------------

def _unit_rel(u: dict) -> str:
    k = cache_prefix_key(u["prefix"])
    return f"{k}/parts/{u['part'][0]}-{u['part'][1]}" if u.get("part") else k


def snapshot(tc_plan: str, cache_root: str, out: str, threads: int = 64, log=_log_default) -> dict:
    """Committed documents of every unit of ``tc_plan`` under ``cache_root`` (read-only)."""
    t0 = time.time()
    plan = json.load(open(tc_plan))
    units = plan["units"]
    prefixes: list[str] = []
    pid_of: dict[str, int] = {}
    for u in units:
        if u["prefix"] not in pid_of:
            pid_of[u["prefix"]] = len(prefixes)
            prefixes.append(u["prefix"])
    rels = [_unit_rel(u) for u in units]

    def read_unit(d: str):
        """(meta, docs.idx) read consistently: meta.json before and after docs.idx must agree (a writer commits by
        replacing docs.idx and meta.json; a read between the two is retried)."""
        for attempt in range(6):
            try:
                m1 = json.load(open(os.path.join(d, "meta.json")))
            except Exception:
                return None, None
            di = np.fromfile(os.path.join(d, "docs.idx"), dtype="<i8").reshape(-1, 3) if os.path.exists(
                os.path.join(d, "docs.idx")) else np.zeros((0, 3), np.int64)
            try:
                m2 = json.load(open(os.path.join(d, "meta.json")))
            except Exception:
                m2 = None
            if m2 is not None and m1.get("n_docs_cached") == m2.get("n_docs_cached") and m1.get("n_rows") == m2.get("n_rows"):
                return m1, di
            time.sleep(0.5 * (attempt + 1))
        return m1, di

    def one(j: int):
        u, d = units[j], os.path.join(cache_root, rels[j])
        lo, hi = int(u["doc_lo"]), int(u["doc_hi"])
        try:
            m = json.load(open(os.path.join(d, "meta.json")))
        except Exception:
            return 0, 0, 0, 0, 0, ""
        n = int(m.get("n_docs_cached") or 0)
        if n < 0 or n > hi - lo or int(m.get("doc_lo", lo)) != lo or int(m.get("doc_hi", hi)) != hi:
            return 0, 0, 0, 0, 0, f"{rels[j]}: meta range / count inconsistent with the plan"
        rows = int(m.get("n_rows") or 0)
        span, holes = (hi - lo) if n == hi - lo else 0, 0
        if 0 < n < hi - lo:
            # partial. Committed = what meta.json counts: docs.idx entries whose rows end within meta n_rows (docs.idx may
            # run ahead of meta.json when a writer died between the two renames; those rows can be rewritten on resume,
            # so they are not used). Committed documents = [lo, lo + span) except holes, and every hole must be a
            # document the corpus idx dropped (11-02 refill: 3.5-dropped documents not refilled yet; training skips them).
            m, di = read_unit(d)
            n, rows = int(m.get("n_docs_cached") or 0), int(m.get("n_rows") or 0)
            c = di[di[:, 1] + di[:, 2] <= rows]
            ids = np.sort(c[:, 0])
            if len(ids) != n or len(np.unique(ids)) != n or (n and (ids[0] < lo or ids[-1] >= hi)) or \
                    int(c[:, 2].sum()) != rows:
                return 0, 0, 0, 0, 0, f"{rels[j]}: docs.idx disagrees with meta.json (committed {len(ids)} docs / " \
                                      f"{int(c[:, 2].sum())} rows vs meta {n} / {rows})"
            if n == hi - lo:
                return n, rows, 1, hi - lo, 0, ""
            span = int(ids[-1]) + 1 - lo if n else 0
            gaps = np.setdiff1d(np.arange(lo, lo + span), ids)
            if len(gaps):
                D = _removed_ids_of_dir(os.path.dirname(u["prefix"]))
                if not np.isin(gaps, D).all():
                    return 0, 0, 0, 0, 0, f"{rels[j]}: committed documents have holes outside the dropped documents"
                holes = len(gaps)
        return n, rows, int(n == hi - lo), span, holes, ""

    with ThreadPoolExecutor(threads) as ex:
        res = list(ex.map(one, range(len(units)), chunksize=64))
    problems = [r[5] for r in res if r[5]]
    os.makedirs(out, exist_ok=True)
    np.savez(os.path.join(out, "units.npz"),
             prefix_id=np.array([pid_of[u["prefix"]] for u in units], np.int32),
             doc_lo=np.array([u["doc_lo"] for u in units], np.int64), doc_hi=np.array([u["doc_hi"] for u in units], np.int64),
             n_committed=np.array([r[0] for r in res], np.int64), n_rows=np.array([r[1] for r in res], np.int64),
             complete=np.array([r[2] for r in res], np.int8), span=np.array([r[3] for r in res], np.int64),
             holes=np.array([r[4] for r in res], np.int64))
    meta = {"format": "dpl.pack_plan_32k_prepack.snapshot/1", "created_at": _now(), "tc_plan": tc_plan,
            "tc_plan_sha256": sha_file(tc_plan), "cache_root": cache_root, "prefixes": prefixes, "unit_rel": rels,
            "units": len(units), "complete": int(sum(r[2] for r in res)),
            "partial": int(sum(1 for r in res if r[0] and not r[2])), "missing": int(sum(1 for r in res if not r[0])),
            "committed_docs": int(sum(r[0] for r in res)), "committed_rows": int(sum(r[1] for r in res)),
            "units_with_holes": int(sum(1 for r in res if r[4])), "holes_at_dropped_docs": int(sum(r[4] for r in res)),
            "problems": problems, "seconds": round(time.time() - t0, 1)}
    json.dump(meta, open(os.path.join(out, "snapshot.json"), "w"))
    log(f"[snapshot] {meta['units']:,} units: {meta['complete']:,} complete, {meta['partial']:,} partial, "
        f"{meta['missing']:,} missing; {meta['committed_docs']:,} docs / {meta['committed_rows']:,} rows; "
        f"{len(problems)} problems ({meta['seconds']}s)")
    return meta


def _load_snapshot(snap: str) -> tuple[dict, dict]:
    meta = json.load(open(os.path.join(snap, "snapshot.json")))
    z = np.load(os.path.join(snap, "units.npz"))
    return meta, {k: z[k] for k in z.files}


# ----------------------------------------------------------------------------------------------------------------------
# build
# ----------------------------------------------------------------------------------------------------------------------

def _removed_ids_of_dir(d: str) -> np.ndarray:
    """Cache-numbered documents the corpus idx no longer has (removed_docs_*.json of a prefix dir), sorted."""
    ids = []
    for f in sorted(os.listdir(d)):
        if f.startswith("removed_docs_") and f.endswith(".json"):
            r = json.load(open(os.path.join(d, f)))
            ids.append(np.asarray(r.get("corpus_doc_ids", r["doc_ids"]), np.int64))
    return np.unique(np.concatenate(ids)) if ids else np.zeros(0, np.int64)


def _removed_pre_ids(prefix: str, n_cache: int, n_corpus: int) -> np.ndarray:
    D = _removed_ids_of_dir(os.path.dirname(prefix))
    if n_cache - len(D) != n_corpus:
        raise ValueError(f"{prefix}: cache numbering has {n_cache} docs, corpus {n_corpus}, removed lists {len(D)}")
    return D


def _cache_idx_path(prefix: str, numbering_root: Optional[str]) -> str:
    if numbering_root:
        p = os.path.join(numbering_root, os.path.basename(os.path.dirname(prefix)), "data.idx")
        if os.path.exists(p):
            return p
    return prefix + ".idx"


def _presample(args) -> dict:
    """Available blocks of one prefix and a deterministic random pre-sample of them (see the module docstring)."""
    prefix, key, numbering_root, lo, n, target, seed, W = args
    pre = np.concatenate([np.arange(a, a + b, dtype=np.int64) for a, b in zip(lo, n) if b]) if len(lo) else np.zeros(0, np.int64)
    n_corpus, Lc, _ = read_idx(prefix + ".idx")
    cidx = _cache_idx_path(prefix, numbering_root)
    filtered = cidx != prefix + ".idx"
    if filtered:
        D = _removed_pre_ids(prefix, read_idx(cidx)[0], n_corpus)
        pos = np.searchsorted(D, pre)
        hit = (pos < len(D))
        hit[hit] = D[pos[hit]] == pre[hit]
        pre = pre[~hit]
        post = pre - np.searchsorted(D, pre)
    else:
        post = pre
    if post.size and post.max() >= n_corpus:
        raise ValueError(f"{prefix}: committed documents beyond the corpus idx")
    L = np.asarray(Lc)[post].astype(np.int64) if post.size else np.zeros(0, np.int64)
    K = (L + W - 1) // W
    boff = np.zeros(len(K) + 1, np.int64)
    np.cumsum(K, out=boff[1:])
    nb, total = int(boff[-1]), int(L.sum())
    all_taken = total <= target
    if all_taken:
        sel = np.arange(nb, dtype=np.int64)
    else:
        s = int.from_bytes(hashlib.sha256(f"dpl.pack_plan_32k_prepack|{seed}|{key}".encode()).digest()[:8], "little")
        perm = np.random.Generator(np.random.PCG64(s)).permutation(nb)
        d = np.searchsorted(boff, perm, side="right") - 1
        k = perm - boff[d]
        ln = np.where(k < K[d] - 1, W, L[d] - (K[d] - 1) * W)
        m = int(np.searchsorted(np.cumsum(ln), target)) + 1
        sel = np.sort(perm[:m])
        del perm, d, k, ln
    d = np.searchsorted(boff, sel, side="right") - 1
    k = sel - boff[d]
    ln = np.where(k < K[d] - 1, W, L[d] - (K[d] - 1) * W)
    fl = np.where(k == K[d] - 1, FLAG_LAST, 0) | np.where(ln == W, FLAG_FULL, 0)
    return {"pre": pre[d].astype(np.uint32), "post": post[d].astype(np.uint32), "k": k.astype(np.uint16),
            "len": ln.astype(np.uint16), "flags": fl.astype(np.uint16), "filtered": filtered, "all_taken": all_taken,
            "avail_docs": int(len(post)), "avail_blocks": nb, "avail_tokens": total}


def _idx_arrays(path: str) -> tuple[np.ndarray, np.ndarray]:
    """(int32 lengths, int64 pointers) of a Megatron .idx, read sequentially into memory."""
    n = read_idx(path)[0]
    return (np.fromfile(path, np.int32, count=n, offset=34), np.fromfile(path, np.int64, count=n, offset=34 + 4 * n))


def _tok_job(args):
    """Token address and length of the planned blocks of one prefix."""
    path, d, k, W = args
    L, P = _idx_arrays(path + ".idx")
    return P[d] // 4 + k * W, L[d].astype(np.int64)


def _resolve_unit(args):
    """tc_row of the planned (cache doc, k) of one unit, from its docs.idx; checks n_rows == L - 1."""
    path, cdoc, k, L, W, max_rows = args
    di = np.fromfile(os.path.join(path, "docs.idx"), dtype="<i8").reshape(-1, 3)
    o = np.argsort(di[:, 0], kind="stable")
    ids = di[o, 0]
    pos = np.searchsorted(ids, cdoc)
    ok = pos < len(ids)
    ok[ok] = ids[pos[ok]] == cdoc[ok]
    if not ok.all():
        return None, f"{path}: {int((~ok).sum())} planned documents missing from docs.idx"
    r = di[o[pos]]
    if (r[:, 2] != L - 1).any():
        return None, f"{path}: row count != document length - 1"
    if (r[:, 1] + r[:, 2] > max_rows).any():
        return None, f"{path}: planned rows beyond the unit's committed rows (meta.json n_rows {max_rows})"
    return r[:, 1] + k * W, ""


def _plan_core(snap: str, blend: str, n_emit: int, n_budget: int, seed: int, algo: str, buffer_tokens: int, W: int,
               rows_per_shard: int, numbering_root: Optional[str], skip: Sequence[str], margin: float, procs: int,
               log=_log_default) -> dict:
    """Pre-sample (target sized by ``n_budget`` rows) and pack the first ``n_emit`` rows; blocks in corpus terms (no
    addresses yet). A smaller n_emit with the same n_budget reproduces the first rows exactly."""
    t0 = time.time()
    if algo not in ALGOS or buffer_tokens < W:
        raise ValueError("bad algo / buffer")
    smeta, su = _load_snapshot(snap)
    cache_root = smeta["cache_root"]
    raw = json.load(open(blend))["train"]
    bw = [float(x) for x in raw[0::2]]
    bp = [str(p) for p in raw[1::2]]
    spid = {p: i for i, p in enumerate(smeta["prefixes"])}
    if set(bp) != set(spid):
        raise ValueError("blend prefixes != teacher-pass plan prefixes")
    keys = [os.path.basename(os.path.dirname(p)) for p in bp]
    skip = set(skip)
    unit_ix: dict[int, np.ndarray] = {}
    order = np.argsort(su["prefix_id"], kind="stable")
    bounds = np.searchsorted(su["prefix_id"][order], np.arange(len(smeta["prefixes"]) + 1))
    for i in range(len(smeta["prefixes"])):
        ix = order[bounds[i]:bounds[i + 1]]
        unit_ix[i] = ix[np.argsort(su["doc_lo"][ix], kind="stable")]
    incl, skipped = [], []
    for i, p in enumerate(bp):
        ix = unit_ix[spid[p]]
        if keys[i] in skip:
            skipped.append({"key": keys[i], "weight": bw[i], "reason": "excluded by the user"})
        elif int(su["n_committed"][ix].sum()) == 0:
            skipped.append({"key": keys[i], "weight": bw[i], "reason": "no committed teacher rows"})
        else:
            incl.append(i)
    w = np.array([bw[i] for i in incl], np.float64)
    w = w / w.sum()
    tok_budget = n_budget * W * (1 - PAD_EST)
    log(f"[prepack] {len(incl)} prefixes included, {len(skipped)} skipped "
        f"(weight {sum(s['weight'] for s in skipped) / sum(bw):.4%}); budget {tok_budget:,.0f} tokens")
    jobs = []
    for j, i in enumerate(incl):
        ix = unit_ix[spid[bp[i]]]
        jobs.append((bp[i], keys[i], numbering_root, su["doc_lo"][ix], su["span"][ix],
                     int(w[j] * tok_budget * margin) + 4 * W, seed, W))
    with Pool(procs) as pool:
        ps = pool.map(_presample, jobs, chunksize=1)
    log(f"[prepack] pre-sampled {sum(len(x['len']) for x in ps):,} blocks from {sum(x['avail_blocks'] for x in ps):,} "
        f"available ({time.time() - t0:.0f}s)")
    offsets = np.zeros(len(ps) + 1, np.int64)
    np.cumsum([len(x["len"]) for x in ps], out=offsets[1:])
    cat = {f: np.concatenate([x[f] for x in ps]) for f in ("pre", "post", "k", "len", "flags")}
    corpus = Corpus(blend, "train", w, [bp[i] for i in incl], [keys[i] for i in incl], cat["len"].astype(np.int32),
                    offsets, sha_file(blend))
    pl = _planner(corpus, n_budget, seed, W, buffer_tokens, algo)
    cores, nbs = [], []
    for lo in range(0, n_emit, rows_per_shard):
        c, nb = pl.run(min(n_emit, lo + rows_per_shard) - lo)
        cores.append(np.array(c))
        nbs.append(np.array(nb))
    core = np.concatenate(cores)
    del cores
    st = pl.stats()
    est = pl.state()
    log(f"[prepack] packed {n_emit:,} rows / {len(core):,} blocks ({time.time() - t0:.0f}s)")
    # pseudo document -> corpus block
    e = offsets[core["prefix"].astype(np.int64)] + core["doc"].astype(np.int64)
    if not np.array_equal(core["len"], cat["len"][e]):
        raise RuntimeError("pseudo document length mismatch")
    blocks = np.zeros(len(core), BLOCK_DTYPE)
    blocks["prefix"] = core["prefix"]
    blocks["doc"] = cat["post"][e]
    blocks["cache_doc"] = cat["pre"][e]
    blocks["k"] = cat["k"][e]
    blocks["len"] = cat["len"][e]
    blocks["flags"] = cat["flags"][e]
    del core
    return {"smeta": smeta, "su": su, "bw": bw, "bp": bp, "keys": keys, "spid": spid, "unit_ix": unit_ix, "incl": incl,
            "skipped": skipped, "w": w, "ps": ps, "offsets": offsets, "cat": cat, "blocks": blocks,
            "nb": np.concatenate(nbs), "stats": st, "end": est, "blend_sha256": corpus.blend_sha256}


def build(snap: str, blend: str, n_rows: int, seed: int, algo: str, buffer_tokens: int, out: str, W: int = W_DEFAULT,
          rows_per_shard: int = ROWS_PER_SHARD, numbering_root: Optional[str] = None, skip: Sequence[str] = (),
          margin: float = 1.15, training: Optional[dict] = None, procs: int = 16, threads: int = 64,
          log=_log_default) -> dict:
    t0 = time.time()
    out = str(out).rstrip("/")
    if os.path.exists(out):
        raise FileExistsError(out)
    R = _plan_core(snap, blend, n_rows, n_rows, seed, algo, buffer_tokens, W, rows_per_shard, numbering_root, skip,
                   margin, procs, log)
    smeta, su, bw, bp, keys, spid, unit_ix = R["smeta"], R["su"], R["bw"], R["bp"], R["keys"], R["spid"], R["unit_ix"]
    incl, skipped, w, ps, offsets, cat, blocks = R["incl"], R["skipped"], R["w"], R["ps"], R["offsets"], R["cat"], R["blocks"]
    st, est, nbs = R["stats"], R["end"], [R["nb"]]
    cache_root = smeta["cache_root"]
    pid = blocks["prefix"].astype(np.int64)
    # token addresses
    kk = blocks["k"].astype(np.int64)
    srt = np.argsort(pid, kind="stable")
    pb = np.searchsorted(pid[srt], np.arange(len(incl) + 1))
    tok = np.empty(len(blocks), np.int64)
    Lb = np.empty(len(blocks), np.int64)
    js = [j for j in range(len(incl)) if pb[j + 1] > pb[j]]
    tjobs = [(bp[incl[j]], blocks["doc"][srt[pb[j]:pb[j + 1]]].astype(np.int64), kk[srt[pb[j]:pb[j + 1]]], W) for j in js]
    with Pool(procs) as pool:
        for j, (t, L) in zip(js, pool.imap(_tok_job, tjobs, chunksize=1)):
            ix = srt[pb[j]:pb[j + 1]]
            tok[ix] = t
            Lb[ix] = L
    del tjobs
    blocks["tok"] = tok
    log(f"[prepack] token addresses ({time.time() - t0:.0f}s)")
    # teacher addresses: unit from the snapshot, row from the unit's docs.idx
    gunit = np.empty(len(blocks), np.int64)
    for j in range(len(incl)):
        ix = srt[pb[j]:pb[j + 1]]
        if not len(ix):
            continue
        uix = unit_ix[spid[bp[incl[j]]]]
        cdj = blocks["cache_doc"][ix].astype(np.int64)
        loc = np.searchsorted(su["doc_lo"][uix], cdj, side="right") - 1
        g = uix[loc]
        if (cdj >= su["doc_lo"][g] + su["span"][g]).any():
            raise RuntimeError(f"{keys[incl[j]]}: planned documents outside the committed range of their unit")
        gunit[ix] = g
    us = np.argsort(gunit, kind="stable")
    ub = np.flatnonzero(np.r_[True, gunit[us][1:] != gunit[us][:-1], True])
    jobs = [(os.path.join(cache_root, smeta["unit_rel"][int(gunit[us[a]])]), blocks["cache_doc"][us[a:b]].astype(np.int64),
             kk[us[a:b]], Lb[us[a:b]], W, int(su["n_rows"][int(gunit[us[a]])])) for a, b in zip(ub[:-1], ub[1:])]
    tc_row = np.empty(len(blocks), np.int64)
    with Pool(procs) as pool:
        for (a, b), (rows, err) in zip(zip(ub[:-1], ub[1:]), pool.imap(_resolve_unit, jobs, chunksize=16)):
            if err:
                raise RuntimeError(err)
            tc_row[us[a:b]] = rows
    if tc_row.max() > NO_TEACHER - 1:
        raise RuntimeError("tc_row beyond uint32")
    blocks["tc_unit"] = gunit
    blocks["tc_row"] = tc_row
    log(f"[prepack] addresses resolved over {len(jobs):,} units ({time.time() - t0:.0f}s)")
    # write
    build_dir = out + ".building"
    if os.path.exists(build_dir):
        shutil.rmtree(build_dir)
    os.makedirs(build_dir)
    nb_all = np.concatenate(nbs)
    start = np.zeros(len(nb_all) + 1, np.int64)
    np.cumsum(nb_all, out=start[1:])
    width = max(7, len(str(max(n_rows - 1, 0))))
    shards, agg = [], {"rows": 0, "blocks": 0, "tokens": 0, "pad_tokens": 0, "full_block_rows": 0, "blocks_per_row_max": 0}
    for lo in range(0, n_rows, rows_per_shard):
        hi = min(n_rows, lo + rows_per_shard)
        b = blocks[start[lo]:start[hi]]
        nb = nb_all[lo:hi]
        s = _row_stats(b, nb, W)
        for kx in agg:
            agg[kx] = max(agg[kx], s[kx]) if kx == "blocks_per_row_max" else agg[kx] + s[kx]
        rec = {"name": _shard_name(lo, hi, width), "row_lo": lo, "row_hi": hi, **s}
        for suffix, arr in (("blocks", b), ("nblocks", nb)):
            p = os.path.join(build_dir, f"{rec['name']}.{suffix}.npy")
            np.save(p, arr)
            rec[f"{suffix}_sha256"] = sha_file(p)
            rec[f"{suffix}_bytes"] = os.path.getsize(p)
        shards.append(rec)
    per = st.pop("per_prefix")
    ee = offsets[est["prefix"].astype(np.int64)] + est["doc"].astype(np.int64) if len(est) else np.zeros(0, np.int64)
    end_blocks = np.stack([est["prefix"].astype(np.int64), cat["post"][ee].astype(np.int64), cat["k"][ee].astype(np.int64),
                           cat["len"][ee].astype(np.int64), cat["flags"][ee].astype(np.int64)], axis=1).tolist() if len(est) else []
    placed = per[:, 2].astype(np.float64)
    share = placed / max(placed.sum(), 1.0)
    prefixes = []
    for j, i in enumerate(incl):
        x = ps[j]
        nps = int(offsets[j + 1] - offsets[j])
        prefixes.append({"id": j, "key": keys[i], "path": bp[i], "weight": float(w[j]), "weight_blend": bw[i],
                         "cache_path": bp[i], "cache_dir_key": cache_prefix_key(bp[i]),
                         "cache_numbering_idx": _cache_idx_path(bp[i], numbering_root), "cache_renumbered": x["filtered"],
                         "avail_docs": x["avail_docs"], "avail_blocks": x["avail_blocks"], "avail_tokens": x["avail_tokens"],
                         "presample_blocks": nps, "presample_all": x["all_taken"],
                         "blocks_pulled": int(per[j, 0]), "passes_over_presample": per[j, 0] / nps if nps else 0.0,
                         "tokens_placed": int(per[j, 2]), "epochs_over_available": per[j, 1] / x["avail_tokens"],
                         "share_placed": float(share[j])})
    json.dump(prefixes, open(os.path.join(build_dir, "prefixes.json"), "w"), indent=1)
    json.dump({"roots": [cache_root], "units": smeta["unit_rel"], "note": "tc_unit = unit index of the teacher-pass plan"},
              open(os.path.join(build_dir, "teacher_units.json"), "w"))
    os.makedirs(os.path.join(build_dir, "snapshot"))
    for f in ("units.npz", "snapshot.json"):
        shutil.copy2(os.path.join(snap, f), os.path.join(build_dir, "snapshot", f))
    ep = np.array([p["epochs_over_available"] for p in prefixes])
    stats = {**agg, "pad_fraction": agg["pad_tokens"] / (agg["rows"] * W), "blocks_per_row_mean": agg["blocks"] / agg["rows"],
             "max_wait_rows": st["max_wait"], "mean_wait_rows": st["wait_sum"] / max(st["blocks"], 1),
             "end_state": {"buffer_blocks": st["buffer_blocks"], "buffer_tokens": st["buffer_tokens"],
                           "pending_full_blocks": st["pending_full_blocks"], "blocks_prefix_doc_k_len_flags": end_blocks},
             "epochs_over_available": {"p50": float(np.median(ep)), "p99": float(np.quantile(ep, 0.99)), "max": float(ep.max())},
             "blend_share_max_abs_dev": float(np.abs(share - w).max()), "seconds": round(time.time() - t0, 1)}
    manifest = {
        "format": FORMAT, "mode": MODE, "created_at": _now(), "code": {**_code_info(), "prepack_module": __file__,
                                                                         "prepack_module_sha256": sha_file(__file__)},
        "inputs": {"blend": blend, "blend_sha256": R["blend_sha256"], "split": "train", "prefixes_in_blend": len(bp),
                   "prefixes": len(incl), "skipped": skipped, "cache_root": cache_root, "numbering_root": numbering_root,
                   "snapshot": {k: smeta[k] for k in ("created_at", "tc_plan", "tc_plan_sha256", "units", "complete",
                                                       "partial", "missing", "committed_docs", "committed_rows")}},
        "params": {"W": W, "n_rows": n_rows, "rows_per_shard": rows_per_shard, "seed": seed, "algo": algo,
                   "buffer_tokens": buffer_tokens, "margin": margin, "pad_estimate": PAD_EST,
                   "draw_unit": "block (pre-sampled blocks as pseudo documents of the dpl.data.pack_plan_32k core)",
                   "presample_rule": "per prefix: blocks of the available documents; target = share x budget x margin + 4W "
                                     "tokens (all blocks when they hold fewer); permutation seeded by sha256('dpl.pack_plan_32k_prepack|seed|key')",
                   "interleave": "token-weighted fair queueing over the renormalised blend of the included prefixes"},
        "training": training or {},
        "teacher": {"roots": [cache_root], "units": len(smeta["unit_rel"]), "units_file": "teacher_units.json",
                    "rows_of_block": "[tc_row, tc_row + len - (flags & 1)) of every row file in <root>/units[tc_unit]"},
        "row_rule": "row i = the i-th training sample consumed (Megatron consumed_samples order)",
        "block_dtype": {n: str(BLOCK_DTYPE.fields[n][0]) for n in BLOCK_DTYPE.names},
        "read": {"tokens": "int32 tokens [tok, tok + len) of prefixes[prefix].path + '.bin'",
                 "teacher": "rows [tc_row, tc_row + len - (flags & 1)) of <teacher root>/units[tc_unit]/<row file>",
                 "doc": "number in the corpus (post-filter) data.idx; cache_doc: number in the teacher cache's numbering"},
        "flags": {"1": "last block of the document (ends with EOD)", "2": "len == W"},
        "shards": shards, "stats": stats}
    json.dump(manifest, open(os.path.join(build_dir, "manifest.json"), "w"), indent=1)
    os.rename(build_dir, out)
    log(f"[prepack] wrote {out}: pad {stats['pad_fraction']:.4%}, epochs over available p50 "
        f"{stats['epochs_over_available']['p50']:.4f} max {stats['epochs_over_available']['max']:.3f} ({time.time() - t0:.0f}s)")
    return manifest


# ----------------------------------------------------------------------------------------------------------------------
# verify
# ----------------------------------------------------------------------------------------------------------------------

def _verify_prefix(args):
    """Per-prefix checks of verify() (a worker): returns (problems, L, unit, pulled tokens, too-many-draws)."""
    p, b, uix, ulo, uspan, e, W = args
    msgs = []
    L_all, P_all = _idx_arrays(p["path"] + ".idx")
    d = b["doc"].astype(np.int64)
    k = b["k"].astype(np.int64)
    if len(d) and d.max() >= len(L_all):
        return [f"{p['key']}: doc beyond the corpus idx"], None, None, 0.0, False
    L = L_all[d].astype(np.int64)
    K = (L + W - 1) // W
    ln = b["len"].astype(np.int64)
    fl = b["flags"].astype(np.int64)
    if (k >= K).any() or (ln != np.where(k < K - 1, W, L - (K - 1) * W)).any() or \
            (fl != (np.where(k == K - 1, FLAG_LAST, 0) | np.where(ln == W, FLAG_FULL, 0))).any():
        msgs.append(f"{p['key']}: blocks disagree with the corpus document lengths")
    ptr = P_all[d]
    del L_all, P_all
    if (b["tok"].astype(np.int64) != ptr // 4 + k * W).any():
        msgs.append(f"{p['key']}: wrong token address")
    cd = b["cache_doc"].astype(np.int64)
    if p["cache_numbering_idx"] == p["path"] + ".idx":
        if (cd != d).any():
            msgs.append(f"{p['key']}: cache_doc != doc although the cache numbering is the corpus idx")
    else:
        _, Pk = _idx_arrays(p["cache_numbering_idx"])
        if len(cd) and (cd.max() >= len(Pk) or (Pk[cd] != ptr).any()):
            msgs.append(f"{p['key']}: cache_doc does not point at the same data.bin bytes")
        del Pk
    loc = np.searchsorted(ulo, cd, side="right") - 1 if len(cd) else np.zeros(0, np.int64)
    g = uix[loc] if len(cd) else np.zeros(0, np.int64)
    if len(cd) and ((cd >= ulo[loc] + uspan[loc]).any() or (b["tc_unit"].astype(np.int64) != g).any()):
        msgs.append(f"{p['key']}: tc_unit wrong or cache_doc outside the committed range")
    key2 = np.concatenate([d * 65536 + k, e[:, 1] * 65536 + e[:, 2]])
    _, cnt = np.unique(key2, return_counts=True)
    if p["presample_all"]:
        dup = bool(len(cnt) and cnt.max() - (cnt.min() if len(cnt) == p["avail_blocks"] else 0) > 1)
    else:
        dup = bool(len(cnt) and cnt.max() > 1)
    return msgs, L, g, float(ln.sum() + e[:, 3].sum()), dup


def verify(root: str, e2e_rows: int = 64, regen_rows: int = 0, procs: int = 16, threads: int = 64,
           log=_log_default) -> dict:
    """Checks of a prepack plan, touching only the planned documents:
    files (sha256, row ranges); rows <= W; per block len / flags / k against the corpus idx; token address == corpus pointer
    / 4 + kW; cache_doc == the document with the same data.bin pointer in the cache numbering (identity when the numbering is
    the corpus idx); the block's unit holds cache_doc in its committed range (snapshot) and docs.idx gives tc_row - kW with
    L - 1 rows; no block drawn twice in a prefix whose pre-sample was not exhausted, draw counts within 1 otherwise;
    fair-queueing invariant; end to end on sampled rows (teacher next token == corpus next token); re-run of the first rows."""
    t0 = time.time()
    root = str(root).rstrip("/")
    man = json.load(open(os.path.join(root, "manifest.json")))
    pre = json.load(open(os.path.join(root, "prefixes.json")))
    tu = json.load(open(os.path.join(root, "teacher_units.json")))
    smeta, su = _load_snapshot(os.path.join(root, "snapshot"))
    W, n_rows = int(man["params"]["W"]), int(man["params"]["n_rows"])
    problems: list[str] = []

    def bad(m):
        problems.append(m)
        log(f"[verify] PROBLEM {m}")

    if man.get("mode") != MODE:
        bad("not a prepack plan")
    if sha_file(man["inputs"]["blend"]) != man["inputs"]["blend_sha256"]:
        bad("blend.json changed since planning")
    if tu["units"] != smeta["unit_rel"]:
        bad("teacher_units.json != snapshot units")
    P = len(pre)
    allb, nbs, rows_seen = [], [], 0
    for rec in man["shards"]:
        for suffix in ("blocks", "nblocks"):
            if sha_file(os.path.join(root, f"{rec['name']}.{suffix}.npy")) != rec[f"{suffix}_sha256"]:
                bad(f"{rec['name']}.{suffix}.npy: sha256 differs")
        b = np.load(os.path.join(root, f"{rec['name']}.blocks.npy"))
        nb = np.load(os.path.join(root, f"{rec['name']}.nblocks.npy"))
        if b.dtype != BLOCK_DTYPE or rec["row_lo"] != rows_seen or len(nb) != rec["row_hi"] - rec["row_lo"]:
            bad(f"{rec['name']}: dtype or row range")
        rows_seen = rec["row_hi"]
        if int(nb.astype(np.int64).sum()) != len(b) or (nb == 0).any():
            bad(f"{rec['name']}: nblocks inconsistent")
        st = np.zeros(len(nb) + 1, np.int64)
        np.cumsum(nb, out=st[1:])
        rt = np.add.reduceat(b["len"].astype(np.int64), st[:-1])
        if (rt > W).any() or int(rt.sum()) != rec["tokens"]:
            bad(f"{rec['name']}: rows longer than W or token count != manifest")
        allb.append(b)
        nbs.append(nb)
    if rows_seen != n_rows:
        bad(f"shards cover {rows_seen} rows, manifest {n_rows}")
    B = np.concatenate(allb)
    del allb
    pid = B["prefix"].astype(np.int64)
    if (pid >= P).any():
        bad("prefix id out of range")
    srt = np.argsort(pid, kind="stable")
    pb = np.searchsorted(pid[srt], np.arange(P + 1))
    spid = {p: i for i, p in enumerate(smeta["prefixes"])}
    order = np.argsort(su["prefix_id"], kind="stable")
    bounds = np.searchsorted(su["prefix_id"][order], np.arange(len(smeta["prefixes"]) + 1))
    eb = np.array(man["stats"]["end_state"]["blocks_prefix_doc_k_len_flags"], np.int64).reshape(-1, 5)
    gunit = np.empty(len(B), np.int64)
    Lb = np.empty(len(B), np.int64)
    pulled = np.zeros(P, np.float64)
    dup_bad = []
    vjobs = []
    for j in range(P):
        ix = srt[pb[j]:pb[j + 1]]
        p = pre[j]
        uix = order[bounds[spid[p["path"]]]:bounds[spid[p["path"]] + 1]]
        uix = uix[np.argsort(su["doc_lo"][uix], kind="stable")]
        vjobs.append((p, {f: B[f][ix] for f in ("doc", "k", "len", "flags", "tok", "cache_doc", "tc_unit")}, uix,
                      su["doc_lo"][uix], su["span"][uix], eb[eb[:, 0] == j], W))
    with Pool(procs) as pool:
        for j, (msgs, L, g, pul, dup) in enumerate(pool.imap(_verify_prefix, vjobs, chunksize=1)):
            ix = srt[pb[j]:pb[j + 1]]
            for m_ in msgs:
                bad(m_)
            if L is not None:
                Lb[ix] = L
                gunit[ix] = g
            pulled[j] = pul
            if dup:
                dup_bad.append(pre[j]["key"])
    del vjobs
    log(f"[verify] per-prefix checks done ({time.time() - t0:.0f}s)")
    if dup_bad:
        bad(f"{len(dup_bad)} prefixes draw a block more often than their pre-sample allows (first {dup_bad[0]})")
    w = np.array([p["weight"] for p in pre])
    lo_v, hi_v = float((pulled / w).max()), float(((pulled + W) / w).min())
    if lo_v > hi_v * (1 + 1e-9):
        bad("fair-queueing invariant violated")
    # teacher rows of every planned block, from docs.idx
    us = np.argsort(gunit, kind="stable")
    ub = np.flatnonzero(np.r_[True, gunit[us][1:] != gunit[us][:-1], True])
    jobs = [(os.path.join(smeta["cache_root"], smeta["unit_rel"][int(gunit[us[a]])]), B["cache_doc"][us[a:b]].astype(np.int64),
             B["k"][us[a:b]].astype(np.int64), Lb[us[a:b]], W, int(su["n_rows"][int(gunit[us[a]])])) for a, b in zip(ub[:-1], ub[1:])]
    n_tc_bad = 0
    with Pool(procs) as pool:
        for (a, b), (rows, err) in zip(zip(ub[:-1], ub[1:]), pool.imap(_resolve_unit, jobs, chunksize=16)):
            if err:
                bad(err)
            elif (rows != B["tc_row"][us[a:b]].astype(np.int64)).any():
                n_tc_bad += int((rows != B["tc_row"][us[a:b]].astype(np.int64)).sum())
    if n_tc_bad:
        bad(f"{n_tc_bad} blocks with a wrong tc_row")
    log(f"[verify] addresses checked over {len(jobs):,} units ({time.time() - t0:.0f}s)")
    summary = {"rows": rows_seen, "blocks": len(B), "tokens": int(B["len"].astype(np.int64).sum()),
               "pad_fraction": 1 - B["len"].astype(np.int64).sum() / (rows_seen * W), "units_touched": len(jobs),
               "fq_bounds": [lo_v, hi_v]}
    del B
    # end to end through the plan's addresses
    if e2e_rows:
        rd = PackPlan(root)
        nt: dict[int, np.ndarray] = {}
        checked = mism = 0
        for r in sorted(set(np.linspace(0, n_rows - 1, e2e_rows).astype(np.int64).tolist())):
            for b in rd.row(r):
                toks = rd.tokens(b, label=True).astype(np.int64)
                unit, r0, r1 = rd.teacher_rows(b)
                u = int(b["tc_unit"])
                if u not in nt:
                    nt[u] = np.memmap(os.path.join(smeta["cache_root"], unit, "next_token_id_and_rank.bin"), np.uint32, "r")
                got = (np.asarray(nt[u][r0:r1]) >> 8).astype(np.int64)
                checked += len(got)
                mism += int((got != toks[1:1 + len(got)]).sum())
        if mism or not checked:
            bad(f"e2e: {mism} of {checked} positions predict a token other than the corpus' next token")
        summary["e2e"] = {"positions_checked": checked, "mismatch": mism}
        log(f"[verify] e2e {mism}/{checked} ({time.time() - t0:.0f}s)")
    if regen_rows:
        n = min(int(regen_rows), n_rows)
        R = _plan_core(os.path.join(root, "snapshot"), man["inputs"]["blend"], n, n_rows, int(man["params"]["seed"]),
                       man["params"]["algo"], int(man["params"]["buffer_tokens"]), W, int(man["params"]["rows_per_shard"]),
                       man["inputs"]["numbering_root"],
                       [s["key"] for s in man["inputs"]["skipped"] if s["reason"].startswith("excluded")],
                       float(man["params"]["margin"]), procs, log=lambda *a: None)
        rd = PackPlan(root)
        rps = rd.rows_per_shard
        stored_nb = np.concatenate([np.diff(rd._shard(s)[1]) for s in range((n + rps - 1) // rps)])[:n]
        nblk = int(R["nb"].astype(np.int64).sum())
        stored = np.concatenate([np.asarray(rd._shard(s)[0]) for s in range((n + rps - 1) // rps)])[:nblk]
        if not np.array_equal(stored_nb.astype(np.uint16), R["nb"]) or any(
                not np.array_equal(stored[f], R["blocks"][f]) for f in ("prefix", "doc", "cache_doc", "k", "len", "flags")):
            bad(f"re-running the pre-sample and packing for {n} rows does not reproduce the stored rows")
        summary["regenerated_rows_identical"] = n
    summary["seconds"] = round(time.time() - t0, 1)
    summary["problems"] = problems
    log(json.dumps(summary, indent=1, default=str))
    return summary


# ----------------------------------------------------------------------------------------------------------------------
# CLI
# ----------------------------------------------------------------------------------------------------------------------

def _main(argv=None) -> int:
    ap = argparse.ArgumentParser(prog="python -m dpl.data.pack_plan_32k_prepack", description=__doc__.split("\n\n")[0])
    sub = ap.add_subparsers(dest="cmd", required=True)
    s = sub.add_parser("snapshot")
    s.add_argument("--tc-plan", required=True)
    s.add_argument("--cache-root", required=True)
    s.add_argument("--out", required=True)
    s.add_argument("--threads", type=int, default=64)
    b = sub.add_parser("build")
    b.add_argument("--snapshot", required=True)
    b.add_argument("--blend", required=True)
    b.add_argument("--out", required=True)
    b.add_argument("--train-iters", type=int, required=True)
    b.add_argument("--global-batch-size", type=int, required=True)
    b.add_argument("--recipe", default="")
    b.add_argument("--seed", type=int, default=1)
    b.add_argument("--algo", choices=sorted(ALGOS), default="first_fit")
    b.add_argument("--buffer-windows", type=float, default=8.0)
    b.add_argument("--W", type=int, default=W_DEFAULT)
    b.add_argument("--rows-per-shard", type=int, default=ROWS_PER_SHARD)
    b.add_argument("--numbering-root", help="dir of <key>/data.idx giving the teacher cache's numbering where it differs")
    b.add_argument("--skip", action="append", default=[], help="prefix key to exclude (repeatable)")
    b.add_argument("--margin", type=float, default=1.15)
    b.add_argument("--procs", type=int, default=16)
    b.add_argument("--threads", type=int, default=64)
    v = sub.add_parser("verify")
    v.add_argument("root")
    v.add_argument("--e2e-rows", type=int, default=64)
    v.add_argument("--regen-rows", type=int, default=0)
    v.add_argument("--report")
    a = ap.parse_args(argv)
    if a.cmd == "snapshot":
        m = snapshot(a.tc_plan, a.cache_root, a.out, a.threads)
        return 1 if m["problems"] else 0
    if a.cmd == "build":
        rows = a.train_iters * a.global_batch_size
        tr = {"recipe": a.recipe, "train_iters": a.train_iters, "global_batch_size": a.global_batch_size}
        build(a.snapshot, a.blend, rows, a.seed, a.algo, int(round(a.buffer_windows * a.W)), a.out, a.W, a.rows_per_shard,
              a.numbering_root, a.skip, a.margin, tr, a.procs, a.threads)
        return 0
    r = verify(a.root, a.e2e_rows, a.regen_rows)
    if a.report:
        json.dump(r, open(a.report, "w"), indent=1, default=str)
    return 1 if r["problems"] else 0


if __name__ == "__main__":
    sys.exit(_main())
