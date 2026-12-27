"""dpl.data.pack_plan_32k_par - PARALLEL offline pack plan over the documents a teacher cache holds (in progress or
finished). Writes plan format dpl.pack_plan_32k/2 (2026-11-21: manifest.json = what the dataloader reads,
manifest_details.json = everything else, prefixes.json = {root: {id: dir}, prefix: {id: {key, tk: {idx, path}, tc: {path,
unit_lo, parts}}}} with paths "<$id>/rest", prefixes_stats.json, no teacher_units.json; row shards as in /1;
PackPlan reads both formats), same data rules as
dpl.data.pack_plan_32k_prepack (user 2026-11-05: what we train on is decided by the corpus data.idx; only documents the
cache already holds, from a snapshot = the "index"; prefixes without any are skipped), but every stage runs in parallel
and in bounded memory (user 2026-11-09: "写个新的packing parallel的代码，别再傻傻单线程了"; next target 25T tokens).

Why the sequential planner can be cut into independent pieces
  * Fair queueing. The sequential core pulls next the block of the prefix with the smallest
    (tokens pulled so far + length of its next block) / weight, ties to the smaller prefix id. For prefix i's j-th draw
    that key is C_i(j) / w_i (C = cumulative tokens of the prefix's own draws, this one included): it depends only on the
    prefix's own draw sequence and grows strictly within a prefix. So the pull order is exactly all draws sorted by
    (C_i(j) / w_i, i), and a range [t_a, t_b) of this "virtual time" holds a contiguous run of every prefix's draws.
  * Packing only sees the block LENGTHS in pull order and is cheap (2 bytes per block, a few hundred buffered blocks);
    what is expensive is building the pull order, resolving addresses and moving the 32-byte records. So the segments
    are merged in parallel, ONE sequential C++ pass packs the whole stream with the buffer carried from segment to
    segment (rows identical to the sequential core's on the same draws: no row is left almost empty at a segment
    boundary - user 2026-11-09 "这个当然不行"), and the records are gathered and written in parallel. The packer state is
    saved after every segment, so the pass is resumable and every segment can be re-packed independently (verify).
  * Draws per prefix: pass 0 = a random permutation of the prefix's available blocks (minus the blocks the
    --continue-from plans used: phase 2 continues phase 1 without repeats while blocks remain), then pass 1, 2, ... =
    fresh permutations of all its available blocks (a block is repeated only after every block was drawn once more).
    Permutations: numpy PCG64 seeded by sha256("dpl.pack_plan_32k_par|seed|prefix_key|pass")[:8].

Stages (work directory <out>.work by default; every stage is resumable: finished outputs are kept and a re-run continues;
``--part i/n`` splits ``draws`` / ``merge`` over n Slurm tasks or nodes; ``run`` without --stage does all of them):
  init      included prefixes, weights renormalised over them, virtual-time bounds of the segments -> config.json
  excl      (only with --continue-from) the blocks of earlier plans, per new prefix -> excl/
  draws     per prefix: available blocks (snapshot x corpus idx), draw sequence up to t_max, each draw's record with
            its token address (data.idx pointer / 4 + kW) and teacher address (unit from the snapshot, row from the
            unit's docs.idx) -> draws/p<j>.rec.npy (BLOCK_DTYPE), draws/p<j>.cum.npy (int64 C), draws/p<j>.json
  merge     per segment (parallel): every prefix's slice merged by (C / w, prefix) = the pull order
            -> stream/s<s>.rec.npy (records) + stream/s<s>.len.npy (uint16 lengths)
  pack      ONE sequential pass over the lengths (C++ dpl/data/pack_plan_32k_par_core.cpp, first fit, B-token buffer
            carried across segments) -> rows/c<s>.order.npy (stream index of every placed block, row order),
            rows/c<s>.nblocks.npy, rows/c<s>.state.npz (buffer after the segment)
  assemble  per shard (parallel): the rows' records gathered from the streams, rows_per_shard rows per shard, the first
            n_rows rows; manifest.json, manifest_details.json, prefixes.json, prefixes_stats.json, snapshot copy;
            written to <out>.building and renamed to <out>
  verify    independent parallel checks (see verify()).
"""
from __future__ import annotations

import argparse
import ctypes
import hashlib
import json
import math
import os
import platform
import re
import shutil
import subprocess
import sys
import time
from concurrent.futures import ThreadPoolExecutor
from multiprocessing import get_context
from pathlib import Path
from typing import Any, Optional, Sequence

import numpy as np

from dpl.data.pack_plan_32k import (BLOCK_DTYPE, FLAG_FULL, FLAG_LAST, FORMAT, FORMAT_2, NO_TEACHER, ROWS_PER_SHARD,
                                    W_DEFAULT, PackPlan, _code_info, _now, _row_stats, _shard_name, cache_prefix_key,
                                    parse_prefixes_v2, read_idx, sha_file)
from dpl.data.pack_plan_32k_prepack import (_cache_idx_path, _idx_arrays, _load_snapshot, _removed_pre_ids,
                                            _resolve_unit)

__all__ = ["init", "excl", "draws", "merge", "pack", "assemble", "run", "verify", "pack_first_fit"]

MODE = "prepack_par"
SEED_TAG = "dpl.pack_plan_32k_par"
MAX_PASS = 100_000
CHUNK = 1 << 22                     # draws mapped per numpy step
_SRC = Path(__file__).with_name("pack_plan_32k_par_core.cpp")


def _log_default(*a):
    print(*a, flush=True)


# ----------------------------------------------------------------------------------------------------------------------
# small helpers
# ----------------------------------------------------------------------------------------------------------------------

_LIB = None


def _lib():
    global _LIB
    if _LIB is None:
        h = hashlib.sha256(_SRC.read_bytes()).hexdigest()[:16]
        cache = Path(os.environ.get("DPL_PACK_PLAN_CACHE", str(Path.home() / ".cache" / "dpl" / "pack_plan_32k")))
        so = cache / f"par-core-{h}-{platform.machine()}.so"
        if not so.exists():
            cache.mkdir(parents=True, exist_ok=True)
            tmp = so.with_name(f"{so.name}.tmp{os.getpid()}")
            subprocess.run(["g++", "-O3", "-std=c++17", "-shared", "-fPIC", "-o", str(tmp), str(_SRC)], check=True)
            os.replace(tmp, so)
        lib = ctypes.CDLL(str(so))
        vp, i32, i64 = ctypes.c_void_p, ctypes.c_int32, ctypes.c_int64
        p64 = ctypes.POINTER(i64)
        lib.ppp_new.restype = vp
        lib.ppp_new.argtypes = [i32, i64]
        lib.ppp_free.restype = None
        lib.ppp_free.argtypes = [vp]
        lib.ppp_state_size.restype = i64
        lib.ppp_state_size.argtypes = [vp, p64]
        lib.ppp_get_state.restype = None
        lib.ppp_get_state.argtypes = [vp, vp, vp, vp]
        lib.ppp_set_state.restype = i32
        lib.ppp_set_state.argtypes = [vp, vp, i64, vp, vp, i64]
        lib.ppp_feed.restype = i64
        lib.ppp_feed.argtypes = [vp, vp, i64, i64, i32, vp, vp, p64]
        _LIB = lib
    return _LIB


class _Packer:
    """Stateful first-fit packer (C++). ``feed`` the pull-ordered block lengths chunk by chunk: the buffer carries over,
    so any chunking gives the rows of one feed. State = (queued W-token blocks, buffered block indices, their lengths)."""

    def __init__(self, W: int, B: int):
        self._l = _lib()
        self.h = self._l.ppp_new(int(W), int(B))
        if not self.h:
            raise ValueError("bad W / buffer")

    def state(self) -> tuple[np.ndarray, np.ndarray, np.ndarray]:
        n_pend = ctypes.c_int64(0)
        n_buf = self._l.ppp_state_size(self.h, ctypes.byref(n_pend))
        pend, bidx, blen = np.empty(n_pend.value + 1, np.int64), np.empty(n_buf + 1, np.int64), np.empty(n_buf + 1, np.uint16)
        self._l.ppp_get_state(self.h, pend.ctypes.data, bidx.ctypes.data, blen.ctypes.data)
        return pend[:n_pend.value].copy(), bidx[:n_buf].copy(), blen[:n_buf].copy()

    def set_state(self, pend, bidx, blen) -> None:
        pend = np.ascontiguousarray(pend, np.int64)
        bidx = np.ascontiguousarray(bidx, np.int64)
        blen = np.ascontiguousarray(blen, np.uint16)
        if len(bidx) != len(blen) or self._l.ppp_set_state(self.h, pend.ctypes.data, len(pend), bidx.ctypes.data,
                                                            blen.ctypes.data, len(bidx)) != 0:
            raise ValueError("bad packer state")

    def feed(self, lens: np.ndarray, base: int, flush: bool = False) -> tuple[np.ndarray, np.ndarray]:
        """(order: stream index of each placed block in row order, nblocks: uint16 blocks per row) of the rows this
        chunk completes. ``flush`` (end of the stream) also empties the buffer."""
        lens = np.ascontiguousarray(lens, dtype=np.uint16)
        n_pend = ctypes.c_int64(0)
        cap = len(lens) + self._l.ppp_state_size(self.h, ctypes.byref(n_pend)) + n_pend.value + 1
        order, nb = np.empty(cap, np.int64), np.empty(cap, np.uint16)
        placed = ctypes.c_int64(0)
        rows = self._l.ppp_feed(self.h, lens.ctypes.data, len(lens), int(base), int(bool(flush)), order.ctypes.data,
                                nb.ctypes.data, ctypes.byref(placed))
        if rows < 0:
            raise RuntimeError(f"packer failed (code {rows})")
        return order[:placed.value].copy(), nb[:rows].copy()

    def __del__(self):
        try:
            if self.h:
                self._l.ppp_free(self.h)
                self.h = None
        except Exception:  # pragma: no cover
            pass


def pack_first_fit(lens: np.ndarray, W: int, B: int) -> tuple[np.ndarray, np.ndarray]:
    """Pack a whole pull-ordered stream of block lengths: (order, nblocks); every block is placed (buffer emptied)."""
    return _Packer(W, B).feed(lens, 0, flush=True)


def _ref_feed(state, lens: Sequence[int], base: int, W: int, B: int, flush: bool):
    """Plain-Python twin of ppp_feed (tests only). state = (queued indices, [(index, length)] buffered); returns
    (order, nblocks, new state)."""
    pending, buf = list(state[0]), list(state[1])
    buf_tokens = sum(L for _, L in buf)
    order, nbs, nxt = [], [], 0
    while True:
        if pending:
            order.append(pending.pop(0))
            nbs.append(1)
            continue
        if buf_tokens < B:
            if nxt < len(lens):
                L = int(lens[nxt])
                if L == W:
                    pending.append(base + nxt)
                else:
                    buf.append((base + nxt, L))
                    buf_tokens += L
                nxt += 1
                continue
            if not flush or not buf:
                break
        rem, keep, nb = W, [], 0
        for i, L in buf:
            if L <= rem:
                order.append(i)
                rem -= L
                buf_tokens -= L
                nb += 1
            else:
                keep.append((i, L))
        buf = keep
        nbs.append(nb)
    return order, nbs, (pending, buf)


def _ref_pack_first_fit(lens: Sequence[int], W: int, B: int) -> tuple[list, list]:
    o, n, _ = _ref_feed(([], []), lens, 0, W, B, True)
    return o, n


def _pass_rng(seed: int, key: str, pas: int) -> np.random.Generator:
    s = int.from_bytes(hashlib.sha256(f"{SEED_TAG}|{int(seed)}|{key}|{int(pas)}".encode()).digest()[:8], "little")
    return np.random.Generator(np.random.PCG64(s))


def _save_npy(path: Path, arr: np.ndarray) -> None:
    tmp = path.with_name(f"{path.name}.tmp{os.getpid()}")
    with open(tmp, "wb") as f:
        np.save(f, arr)
    os.replace(tmp, path)


def _save_json(path: Path, obj: Any, indent: Optional[int] = None) -> None:
    tmp = path.with_name(f"{path.name}.tmp{os.getpid()}")
    with open(tmp, "w") as f:
        json.dump(obj, f, indent=indent, default=str)
    os.replace(tmp, path)


def _prefix_list(raw) -> list:
    """prefixes.json of a plan in id order (each entry has "key"): a list in format /1, {"root", "prefix"} in format /2
    (paths resolved by parse_prefixes_v2); {"<id>": entry} of the first /2 draft of 2026-11-21 is read too."""
    if isinstance(raw, list):
        return list(raw)
    if isinstance(raw, dict) and "prefix" in raw and "root" in raw:
        return parse_prefixes_v2(raw)
    return [raw[str(i)] for i in range(len(raw))]


def _dumps_prefixes(obj: Any) -> str:
    """JSON text of a format /2 prefixes.json: json.dumps(indent=4) with every list of integers on one line
    ("parts": [0, 75351, 152970])."""
    s = json.dumps(obj, indent=4)
    return re.sub(r"\[\n\s+(-?\d+(?:,\n\s+-?\d+)*)\n\s*\]",
                  lambda m: "[" + ", ".join(x.strip() for x in m.group(1).split(",")) + "]", s)


def _save_text(path: Path, text: str) -> None:
    tmp = path.with_name(f"{path.name}.tmp{os.getpid()}")
    with open(tmp, "w") as f:
        f.write(text)
    os.replace(tmp, path)


def _tc_units(unit_rel: Sequence[str], ix: np.ndarray, name: str) -> tuple[int, Optional[list]]:
    """(unit_lo, parts) of a prefix whose teacher units are unit_rel[ix] (sorted): the units must be consecutive in the
    teacher-pass plan, all in directory ``name``, and either one unit ``name`` (parts None) or the chain
    ``name/parts/b0-b1``, ``name/parts/b1-b2``, ... (parts [b0, b1, ...])."""
    ix = np.asarray(ix, np.int64)
    if not len(ix) or (np.diff(ix) != 1).any():
        raise RuntimeError(f"{name}: its teacher units are not consecutive in the teacher-pass plan")
    units = [unit_rel[int(i)] for i in ix]
    if units == [name]:
        return int(ix[0]), None
    b = []
    for u in units:
        d, sep, rest = u.partition("/parts/")
        lo, dash, hi = rest.partition("-")
        if d != name or not sep or not dash or not (lo.isdigit() and hi.isdigit()) or (b and int(lo) != b[-1]):
            raise RuntimeError(f"{name}: teacher unit {u} is not the next part of {name}")
        b = b or [int(lo)]
        b.append(int(hi))
    return int(ix[0]), b


def _plan_meta(root: str) -> dict:
    """A plan's metadata in one shape for both formats: man (manifest.json), det (the details: manifest_details.json in
    /2, the manifest itself in /1), prefixes and stats (lists in id order), shards (name, row_lo, row_hi + sizes, sha256
    and counts)."""
    man = json.load(open(os.path.join(root, "manifest.json")))
    raw = json.load(open(os.path.join(root, "prefixes.json")))
    pre = _prefix_list(raw)
    if man.get("format") == FORMAT_2:
        det = json.load(open(os.path.join(root, "manifest_details.json")))
        stats = _prefix_list(json.load(open(os.path.join(root, "prefixes_stats.json"))))
        by_name = {r["name"]: r for r in det.get("shards", [])}
        shards = [{**by_name.get(r["name"], {}), **r} for r in man["shards"]]
    elif man.get("format") == FORMAT:
        det, stats, shards = man, pre, man["shards"]
    else:
        raise ValueError(f"{root}: format {man.get('format')!r} is neither {FORMAT!r} nor {FORMAT_2!r}")
    return {"man": man, "det": det, "prefixes": pre, "stats": stats, "shards": shards, "raw_prefixes": raw}


def _parts(n_jobs: int, part: tuple[int, int]) -> list[int]:
    i, n = part
    if not (n >= 1 and 0 <= i < n):
        raise ValueError(f"bad --part {i}/{n}")
    return [j for j in range(n_jobs) if j % n == i]


_CFG: dict[str, Any] = {}


def _cfg(work: str) -> dict:
    """config.json of a work directory (+ the snapshot), loaded once per process."""
    if _CFG.get("work") != work:
        cfg = json.load(open(os.path.join(work, "config.json")))
        smeta, su = _load_snapshot(cfg["snapshot"])
        _CFG.clear()
        _CFG.update({"work": work, "cfg": cfg, "smeta": smeta, "su": su})
    return _CFG


def _unit_ix(su: dict, spid: int) -> np.ndarray:
    """Snapshot units of a prefix, ordered by doc_lo."""
    ix = np.flatnonzero(su["prefix_id"] == spid)
    return ix[np.argsort(su["doc_lo"][ix], kind="stable")]


def _pool(procs: int):
    return get_context("fork").Pool(procs)


# ----------------------------------------------------------------------------------------------------------------------
# init
# ----------------------------------------------------------------------------------------------------------------------

def init(work: str, snapshot: str, blend: str, n_rows: int, seed: int = 1, W: int = W_DEFAULT,
         buffer_tokens: int = 8 * W_DEFAULT, rows_per_shard: int = ROWS_PER_SHARD, segment_rows: int = 1_000_000,
         numbering_root: Optional[str] = None, skip: Sequence[str] = (), continue_from: Sequence[str] = (),
         time_margin: float = 0.003, training: Optional[dict] = None, log=_log_default,
         index_root: Optional[str] = None) -> dict:
    """Write <work>/config.json (refuses a different config in an existing work directory).

    index_root (user 2026-11-17: "index 要用 rare token filter 的版本", ultra_v3_phase1_full_rtf500): a tree of
    <key>/data.idx that decides the documents instead of the blend prefixes' own data.idx - another filter of the same
    data.bin. Tokens are still read from the blend prefix's data.bin and the teacher cache is still keyed by the blend
    prefix; ``doc`` of a block is then the document's number in the index tree's data.idx."""
    os.makedirs(work, exist_ok=True)
    smeta, su = _load_snapshot(snapshot)
    raw = json.load(open(blend))["train"]
    bw = [float(x) for x in raw[0::2]]
    bp = [str(p) for p in raw[1::2]]
    spid = {p: i for i, p in enumerate(smeta["prefixes"])}
    # the blend may be a subset of the teacher-pass plan's prefixes (cosmos_lightning phase 2 drops prefixes of phase 1);
    # prefixes of an earlier plan are matched by key, so ids and order may differ between the plans
    if not set(bp) <= set(spid):
        raise ValueError("blend prefixes outside the snapshot's teacher-pass plan prefixes: "
                         f"{sorted(set(bp) - set(spid))[:3]}")
    if len(set(bp)) != len(bp):
        raise ValueError("blend lists a prefix more than once")
    keys = [os.path.basename(os.path.dirname(p)) for p in bp]
    if index_root:
        miss = [k for k in keys if not os.path.exists(os.path.join(index_root, k, "data.idx"))]
        if miss:
            raise ValueError(f"--index-root has no <key>/data.idx for {len(miss)} blend prefixes: {miss[:3]}")
    unknown = set(skip) - set(keys)
    if unknown:
        raise ValueError(f"--skip keys not in the blend: {sorted(unknown)[:5]}")
    committed = np.bincount(su["prefix_id"], weights=su["n_committed"], minlength=len(smeta["prefixes"]))
    incl, skipped = [], []
    for i, p in enumerate(bp):
        if keys[i] in set(skip):
            skipped.append({"key": keys[i], "weight": bw[i], "reason": "excluded by the user"})
        elif committed[spid[p]] == 0:
            skipped.append({"key": keys[i], "weight": bw[i], "reason": "no committed teacher rows"})
        elif bw[i] <= 0:
            skipped.append({"key": keys[i], "weight": bw[i], "reason": "weight 0"})
        else:
            incl.append(i)
    if not incl:
        raise ValueError("no prefix left")
    w = np.array([bw[i] for i in incl], np.float64)
    w = w / w.sum()
    seg_tokens = float(segment_rows) * W
    t_max = float(n_rows) * W * (1.0 + time_margin)
    S = max(1, int(math.ceil(t_max / seg_tokens)))
    bounds = [s * seg_tokens for s in range(S)] + [t_max]
    cont = []
    for c in continue_from:
        c = str(c).rstrip("/")
        cont.append({"path": c, "manifest_sha256": sha_file(os.path.join(c, "manifest.json"))})
    cfg = {"format": "dpl.pack_plan_32k_par.work/2", "snapshot": os.path.abspath(snapshot), "blend": os.path.abspath(blend),
           "blend_sha256": sha_file(blend), "n_rows": int(n_rows), "seed": int(seed), "W": int(W),
           "buffer_tokens": int(buffer_tokens), "rows_per_shard": int(rows_per_shard), "segment_rows": int(segment_rows),
           "numbering_root": numbering_root, "index_root": os.path.abspath(index_root) if index_root else None,
           "skip": sorted(set(skip)), "time_margin": float(time_margin),
           "t_max": t_max, "bounds": bounds, "n_segments": S, "continue_from": cont, "training": training or {},
           "prefixes_in_blend": len(bp), "skipped": skipped,
           "prefixes": [{"id": j, "key": keys[i], "path": bp[i], "blend_index": i, "weight": float(w[j]),
                         "weight_blend": bw[i], "snapshot_prefix_id": spid[bp[i]]} for j, i in enumerate(incl)]}
    path = Path(work) / "config.json"
    if path.exists():
        old = json.load(open(path))
        if old != json.loads(json.dumps(cfg)):
            raise ValueError(f"{path} exists with a different configuration (use a new work directory)")
        log(f"[init] reusing {path}")
        return old
    _save_json(path, cfg, indent=1)
    log(f"[init] {len(incl)} prefixes included, {len(skipped)} skipped "
        f"(weight {sum(s['weight'] for s in skipped) / sum(bw):.4%}); t_max {t_max:,.0f} tokens, {S} segments")
    return cfg


# ----------------------------------------------------------------------------------------------------------------------
# excl: blocks of earlier plans (phase 2 continues phase 1)
# ----------------------------------------------------------------------------------------------------------------------

def _excl_shard(a) -> str:
    """One shard of an earlier plan -> its blocks as uint64 (cache_doc << 16 | k), grouped by NEW prefix id, with
    offsets [P + 1] (blocks of prefixes not included now are dropped)."""
    work, c, root, name, newid, P = a
    out_k = Path(work) / "excl" / f"c{c}_{name}.keys.npy"
    out_o = Path(work) / "excl" / f"c{c}_{name}.off.npy"
    if out_k.exists() and out_o.exists():
        return name
    b = np.load(os.path.join(root, f"{name}.blocks.npy"), mmap_mode="r")
    nid = np.asarray(newid)[np.asarray(b["prefix"]).astype(np.int64)]
    m = nid >= 0
    key = (np.asarray(b["cache_doc"])[m].astype(np.uint64) << np.uint64(16)) | np.asarray(b["k"])[m].astype(np.uint64)
    nid = nid[m]
    o = np.argsort(nid, kind="stable")
    off = np.searchsorted(nid[o], np.arange(P + 1))
    _save_npy(out_k, key[o])
    _save_npy(out_o, off.astype(np.int64))
    return name


def excl(work: str, procs: int = 16, log=_log_default) -> None:
    C = _cfg(work)
    cfg = C["cfg"]
    if not cfg["continue_from"]:
        return
    os.makedirs(os.path.join(work, "excl"), exist_ok=True)
    kid = {p["key"]: p["id"] for p in cfg["prefixes"]}
    jobs = []
    for c, ent in enumerate(cfg["continue_from"]):
        if sha_file(os.path.join(ent["path"], "manifest.json")) != ent["manifest_sha256"]:
            raise ValueError(f"{ent['path']}: manifest changed since init")
        man = json.load(open(os.path.join(ent["path"], "manifest.json")))
        old = _prefix_list(json.load(open(os.path.join(ent["path"], "prefixes.json"))))
        newid = np.array([kid.get(p["key"], -1) for p in old], np.int64)     # old prefix id -> new id / -1
        for s in man["shards"]:
            jobs.append((work, c, ent["path"], s["name"], newid, len(cfg["prefixes"])))
    t0 = time.time()
    with _pool(procs) as pool:
        for _ in pool.imap_unordered(_excl_shard, jobs):
            pass
    log(f"[excl] {len(jobs)} shards of {len(cfg['continue_from'])} earlier plan(s) indexed ({time.time() - t0:.0f}s)")


def _excluded_keys(work: str, cfg: dict, j: int) -> np.ndarray:
    """uint64 (cache_doc << 16 | k) of the blocks earlier plans used in new prefix j."""
    ks = []
    d = Path(work) / "excl"
    for c, ent in enumerate(cfg["continue_from"]):
        man = json.load(open(os.path.join(ent["path"], "manifest.json")))
        for s in man["shards"]:
            off = np.load(d / f"c{c}_{s['name']}.off.npy")
            if j + 1 >= len(off):
                continue
            a, b = int(off[j]), int(off[j + 1])
            if b > a:
                ks.append(np.asarray(np.load(d / f"c{c}_{s['name']}.keys.npy", mmap_mode="r")[a:b]))
    return np.unique(np.concatenate(ks)) if ks else np.zeros(0, np.uint64)


# ----------------------------------------------------------------------------------------------------------------------
# draws (per prefix)
# ----------------------------------------------------------------------------------------------------------------------

def _index_idx(cfg: dict, p: dict) -> str:
    """The data.idx that decides prefix p's documents: the index tree's when cfg has an index_root, else the corpus's."""
    if cfg.get("index_root"):
        return os.path.join(cfg["index_root"], p["key"], "data.idx")
    return p["path"] + ".idx"


def _available(cfg: dict, smeta: dict, su: dict, p: dict) -> dict:
    """Available documents of a prefix: committed in the snapshot (cache numbering ``pre``) and still in the corpus idx
    (corpus numbering ``post``), with lengths, data.bin pointers and units."""
    W = cfg["W"]
    ix = _unit_ix(su, p["snapshot_prefix_id"])
    lo, span = su["doc_lo"][ix], su["span"][ix]
    pre = (np.concatenate([np.arange(a, a + n, dtype=np.int64) for a, n in zip(lo, span) if n])
           if int(span.sum()) else np.zeros(0, np.int64))
    iidx = _index_idx(cfg, p)
    Lc, Pc = _idx_arrays(iidx)
    n_corpus = len(Lc)
    cidx = _cache_idx_path(p["path"], cfg["numbering_root"])
    filtered = cidx != p["path"] + ".idx"
    if cfg.get("index_root"):
        # The documents are those of the index tree's data.idx. Both idx list documents in data.bin order, so a document's
        # cache number is the position of its data.bin pointer in the cache numbering idx (same length required).
        Lk, Pk = _idx_arrays(cidx)
        keep = np.searchsorted(Pk, Pc)
        if len(Pc) and (int(keep.max()) >= len(Pk) or (Pk[keep] != Pc).any() or (Lk[keep] != Lc).any()
                        or (len(Pc) > 1 and int(np.diff(Pc).min()) <= 0)):
            raise ValueError(f"{p['key']}: {iidx} does not list documents of the cache numbering idx {cidx}")
        filtered = len(Pc) != len(Pk)
        jj = np.searchsorted(keep, pre)
        hit = jj < len(keep)
        hit[hit] = keep[jj[hit]] == pre[hit]
        pre, post = pre[hit], jj[hit]
    elif filtered:
        D = _removed_pre_ids(p["path"], read_idx(cidx)[0], n_corpus)
        pos = np.searchsorted(D, pre)
        hit = pos < len(D)
        hit[hit] = D[pos[hit]] == pre[hit]
        pre = pre[~hit]
        post = pre - np.searchsorted(D, pre)
    else:
        post = pre
    if post.size and int(post.max()) >= n_corpus:
        raise ValueError(f"{p['key']}: committed documents beyond the corpus idx")
    L = Lc[post].astype(np.int64)
    if L.size and int(L.min()) <= 0:
        raise ValueError(f"{p['key']}: empty document")
    K = (L + W - 1) // W
    boff = np.zeros(len(K) + 1, np.int64)
    np.cumsum(K, out=boff[1:])
    return {"pre": pre, "post": post, "L": L, "K": K, "boff": boff, "ptr": Pc[post], "unit_ix": ix, "ulo": lo,
            "uspan": span, "filtered": filtered, "cidx": cidx, "iidx": iidx}


def _blocks(av: dict, b: np.ndarray, W: int) -> tuple[np.ndarray, np.ndarray, np.ndarray]:
    """block ids -> (available-doc index, k, length)."""
    d = np.searchsorted(av["boff"], b, side="right") - 1
    k = b - av["boff"][d]
    K = av["K"][d]
    ln = np.where(k < K - 1, W, av["L"][d] - (K - 1) * W)
    return d, k, ln


def _draw_prefix(a) -> dict:
    work, j = a
    C = _cfg(work)
    cfg, smeta, su = C["cfg"], C["smeta"], C["su"]
    p = cfg["prefixes"][j]
    d0 = Path(work) / "draws"
    js = d0 / f"p{j:05d}.json"
    if js.exists():
        return json.load(open(js))
    t0 = time.time()
    W, w, t_max = cfg["W"], float(p["weight"]), float(cfg["t_max"])
    av = _available(cfg, smeta, su, p)
    nb = int(av["boff"][-1])
    excl_b = np.zeros(0, np.int64)
    if cfg["continue_from"]:
        ek = _excluded_keys(work, cfg, j)
        if ek.size:
            cd = (ek >> np.uint64(16)).astype(np.int64)
            kk = (ek & np.uint64(0xFFFF)).astype(np.int64)
            pos = np.searchsorted(av["pre"], cd)
            ok = pos < len(av["pre"])
            ok[ok] = av["pre"][pos[ok]] == cd[ok]
            ok[ok] = kk[ok] < av["K"][pos[ok]]
            excl_b = np.unique(av["boff"][pos[ok]] + kk[ok])
    ids, cums, pass_starts = [], [], []
    total, Ccur, pas = 0, 0, 0
    done = nb == 0
    while not done:
        if pas >= MAX_PASS:
            raise RuntimeError(f"{p['key']}: more than {MAX_PASS} passes")
        rng = _pass_rng(cfg["seed"], p["key"], pas)
        if pas == 0 and excl_b.size:
            pool = np.setdiff1d(np.arange(nb, dtype=np.int64), excl_b, assume_unique=True)
            perm = pool[rng.permutation(len(pool))] if len(pool) else pool
        else:
            perm = rng.permutation(nb).astype(np.int64)
        pass_starts.append(total)
        for s in range(0, len(perm), CHUNK):
            b = perm[s:s + CHUNK]
            _, _, ln = _blocks(av, b, W)
            c = Ccur + np.cumsum(ln)
            stop = int(np.searchsorted(c.astype(np.float64) / w, t_max, side="left"))
            ids.append(b[:stop])
            cums.append(c[:stop])
            total += stop
            if stop < len(b):
                done = True
                break
            Ccur = int(c[-1])
        if not done:
            pas += 1
    if pass_starts and pass_starts[-1] == total and total > 0:
        pass_starts.pop()                     # the last permutation contributed nothing
    db = np.concatenate(ids) if ids else np.zeros(0, np.int64)
    cum = np.concatenate(cums) if cums else np.zeros(0, np.int64)
    d, k, ln = _blocks(av, db, W)
    rec = np.zeros(len(db), BLOCK_DTYPE)
    rec["doc"] = av["post"][d]
    rec["cache_doc"] = av["pre"][d]
    rec["prefix"] = j
    rec["k"] = k
    rec["len"] = ln
    rec["flags"] = np.where(k == av["K"][d] - 1, FLAG_LAST, 0) | np.where(ln == W, FLAG_FULL, 0)
    rec["tok"] = av["ptr"][d] // 4 + k * W
    # teacher address: unit from the snapshot (the unit whose committed range holds cache_doc), row from its docs.idx
    cd = av["pre"][d]
    loc = np.searchsorted(av["ulo"], cd, side="right") - 1
    g = av["unit_ix"][loc]
    if len(cd) and (cd >= su["doc_lo"][g] + su["span"][g]).any():
        raise RuntimeError(f"{p['key']}: drawn documents outside the committed range of their unit")
    tc_row = np.empty(len(db), np.int64)
    if len(db):
        us = np.argsort(g, kind="stable")
        ub = np.flatnonzero(np.r_[True, g[us][1:] != g[us][:-1], True])
        cache_root = smeta["cache_root"]

        def res(ab):
            a_, b_ = ab
            sel = us[a_:b_]
            u = int(g[sel[0]])
            rows, err = _resolve_unit((os.path.join(cache_root, smeta["unit_rel"][u]), cd[sel], k[sel], av["L"][d[sel]], W,
                                       int(su["n_rows"][u])))
            if err:
                raise RuntimeError(err)
            tc_row[sel] = rows
        with ThreadPoolExecutor(8) as ex:
            list(ex.map(res, zip(ub[:-1], ub[1:])))
        if int(tc_row.max()) >= NO_TEACHER:
            raise RuntimeError(f"{p['key']}: tc_row beyond uint32")
    rec["tc_unit"] = g
    rec["tc_row"] = tc_row
    seg_lo = np.searchsorted(cum.astype(np.float64) / w, np.asarray(cfg["bounds"], np.float64), side="left")
    seg_lo[-1] = len(cum)
    os.makedirs(d0, exist_ok=True)
    _save_npy(d0 / f"p{j:05d}.rec.npy", rec)
    _save_npy(d0 / f"p{j:05d}.cum.npy", cum)
    info = {"id": j, "key": p["key"], "draws": int(len(db)), "draw_tokens": int(cum[-1]) if len(cum) else 0,
            "passes": len(pass_starts), "pass_starts": [int(x) for x in pass_starts],
            "avail_docs": int(len(av["pre"])), "avail_blocks": nb, "avail_tokens": int(av["L"].sum()),
            "excluded_blocks": int(excl_b.size), "cache_renumbered": bool(av["filtered"]),
            "cache_numbering_idx": av["cidx"], "index_idx": av["iidx"], "seg_lo": [int(x) for x in seg_lo],
            "seconds": round(time.time() - t0, 1)}
    _save_json(js, info)
    return info


def draws(work: str, procs: int = 16, part: tuple[int, int] = (0, 1), log=_log_default) -> None:
    cfg = _cfg(work)["cfg"]
    os.makedirs(os.path.join(work, "draws"), exist_ok=True)
    P = len(cfg["prefixes"])
    # biggest expected draws first (load balance)
    order = sorted(range(P), key=lambda j: -cfg["prefixes"][j]["weight"])
    mine = [order[i] for i in _parts(P, part)]
    t0, n, tok = time.time(), 0, 0
    with _pool(procs) as pool:
        for info in pool.imap_unordered(_draw_prefix, [(work, j) for j in mine], chunksize=1):
            n += 1
            tok += info["draw_tokens"]
            if n % max(1, len(mine) // 20) == 0 or n == len(mine):
                log(f"[draws] {n}/{len(mine)} prefixes, {tok:,} tokens ({time.time() - t0:.0f}s)")


def _seg_table(work: str, cfg: dict) -> np.ndarray:
    """int64 [P, S + 1]: draw offsets of every prefix at the segment bounds (cached as draws/seg_lo.npy)."""
    path = Path(work) / "draws" / "seg_lo.npy"
    P = len(cfg["prefixes"])
    if path.exists():
        t = np.load(path)
        if t.shape == (P, cfg["n_segments"] + 1):
            return t
    t = np.zeros((P, cfg["n_segments"] + 1), np.int64)
    for j in range(P):
        js = Path(work) / "draws" / f"p{j:05d}.json"
        if not js.exists():
            raise RuntimeError(f"draws of prefix {j} missing: run the draws stage first")
        t[j] = json.load(open(js))["seg_lo"]
    _save_npy(path, t)
    return t


# ----------------------------------------------------------------------------------------------------------------------
# pack (per segment)
# ----------------------------------------------------------------------------------------------------------------------

def _segment_stream(work: str, cfg: dict, seg: np.ndarray, s: int) -> np.ndarray:
    """The draws of segment s in pull order (merge by (C / w, prefix))."""
    keys, pids, recs = [], [], []
    d0 = Path(work) / "draws"
    for j, p in enumerate(cfg["prefixes"]):
        a, b = int(seg[j, s]), int(seg[j, s + 1])
        if b <= a:
            continue
        cum = np.asarray(np.load(d0 / f"p{j:05d}.cum.npy", mmap_mode="r")[a:b])
        keys.append(cum.astype(np.float64) / float(p["weight"]))
        pids.append(np.full(b - a, j, np.int32))
        recs.append(np.asarray(np.load(d0 / f"p{j:05d}.rec.npy", mmap_mode="r")[a:b]))
    if not recs:
        return np.zeros(0, BLOCK_DTYPE)
    o = np.lexsort((np.concatenate(pids), np.concatenate(keys)))
    return np.concatenate(recs)[o]


def _merge_segment(a) -> dict:
    work, s, out_dir = a
    cfg = _cfg(work)["cfg"]
    od = Path(out_dir)
    fj = od / f"s{s:05d}.json"
    if fj.exists():
        return json.load(open(fj))
    t0 = time.time()
    stream = _segment_stream(work, cfg, _seg_table(work, cfg), s)
    _save_npy(od / f"s{s:05d}.rec.npy", stream)
    _save_npy(od / f"s{s:05d}.len.npy", np.ascontiguousarray(stream["len"]))
    info = {"segment": s, "blocks": int(len(stream)), "tokens": int(stream["len"].astype(np.int64).sum()),
            "seconds": round(time.time() - t0, 1)}
    _save_json(fj, info)
    return info


def merge(work: str, procs: int = 16, part: tuple[int, int] = (0, 1), log=_log_default) -> None:
    """Parallel: the pull-ordered stream of every segment."""
    cfg = _cfg(work)["cfg"]
    _seg_table(work, cfg)
    od = os.path.join(work, "stream")
    os.makedirs(od, exist_ok=True)
    mine = _parts(cfg["n_segments"], part)
    t0, n, blocks = time.time(), 0, 0
    with _pool(procs) as pool:
        for info in pool.imap_unordered(_merge_segment, [(work, s, od) for s in mine], chunksize=1):
            n += 1
            blocks += info["blocks"]
            if n % max(1, len(mine) // 10) == 0 or n == len(mine):
                log(f"[merge] {n}/{len(mine)} segments, {blocks:,} blocks ({time.time() - t0:.0f}s)")


def _stream_base(work: str, S: int) -> np.ndarray:
    """int64 [S + 1]: stream index of the first block of every segment (cached as stream/base.npy)."""
    path = Path(work) / "stream" / "base.npy"
    if path.exists():
        b = np.load(path)
        if b.shape == (S + 1,):
            return b
    n = np.zeros(S + 1, np.int64)
    for s in range(S):
        fj = Path(work) / "stream" / f"s{s:05d}.json"
        if not fj.exists():
            raise RuntimeError(f"stream of segment {s} missing: run the merge stage first")
        n[s + 1] = json.load(open(fj))["blocks"]
    b = np.cumsum(n)
    _save_npy(path, b)
    return b


def _load_state(path) -> tuple[np.ndarray, np.ndarray, np.ndarray]:
    z = np.load(path)
    return z["pend"], z["bidx"], z["blen"]


def _save_state(path: Path, pend, bidx, blen) -> None:
    tmp = path.with_name(f"{path.name}.tmp{os.getpid()}")
    with open(tmp, "wb") as f:
        np.savez(f, pend=pend, bidx=bidx, blen=blen)
    os.replace(tmp, path)


_EMPTY_STATE = (np.zeros(0, np.int64), np.zeros(0, np.int64), np.zeros(0, np.uint16))


def pack(work: str, log=_log_default) -> None:
    """ONE sequential pass over the block lengths of all segments (the buffer is carried from segment to segment, never
    emptied): rows == the sequential planner's. Chunk s = the rows completed while feeding segment s. The packer state
    is saved after every chunk (resume + independent re-packing in verify)."""
    cfg = _cfg(work)["cfg"]
    S, W = cfg["n_segments"], cfg["W"]
    base = _stream_base(work, S)
    rd = Path(work) / "rows"
    os.makedirs(rd, exist_ok=True)
    pk = _Packer(W, cfg["buffer_tokens"])
    s0, rows = 0, 0
    while s0 < S and (rd / f"c{s0:05d}.json").exists():
        rows += json.load(open(rd / f"c{s0:05d}.json"))["rows"]
        s0 += 1
    if s0:
        pk.set_state(*_load_state(rd / f"c{s0 - 1:05d}.state.npz"))
    t0 = time.time()
    for s in range(s0, S):
        t1 = time.time()
        lens = np.load(Path(work) / "stream" / f"s{s:05d}.len.npy")
        order, nb = pk.feed(lens, int(base[s]))
        pend, bidx, blen = pk.state()
        _save_npy(rd / f"c{s:05d}.order.npy", order)
        _save_npy(rd / f"c{s:05d}.nblocks.npy", nb)
        _save_state(rd / f"c{s:05d}.state.npz", pend, bidx, blen)
        _save_json(rd / f"c{s:05d}.json", {"chunk": s, "rows": int(len(nb)), "blocks": int(len(order)),
                                           "carried_out": int(len(pend) + len(bidx)), "seconds": round(time.time() - t1, 1)})
        rows += len(nb)
        if (s + 1) % max(1, S // 10) == 0 or s == S - 1:
            log(f"[pack] {s + 1}/{S} segments, {rows:,} rows ({time.time() - t0:.0f}s)")


# ----------------------------------------------------------------------------------------------------------------------
# assemble
# ----------------------------------------------------------------------------------------------------------------------

def _chunk_rows(work: str, S: int) -> np.ndarray:
    r = np.zeros(S, np.int64)
    for s in range(S):
        fj = Path(work) / "rows" / f"c{s:05d}.json"
        if not fj.exists():
            raise RuntimeError(f"rows of chunk {s} missing: run the pack stage first")
        r[s] = json.load(open(fj))["rows"]
    return r


def _gather(work: str, base: np.ndarray, g: np.ndarray) -> np.ndarray:
    """Records of the stream indices g (nearly increasing: one contiguous read per segment touched)."""
    out = np.empty(len(g), BLOCK_DTYPE)
    sidx = np.searchsorted(base, g, side="right") - 1
    for s in np.unique(sidx):
        m = sidx == s
        loc = g[m] - base[s]
        a, b = int(loc.min()), int(loc.max()) + 1
        rec = np.load(Path(work) / "stream" / f"s{int(s):05d}.rec.npy", mmap_mode="r")
        out[m] = np.asarray(rec[a:b])[loc - a]
    return out


def _shard_blocks(work: str, row_off: np.ndarray, chunk_rows: np.ndarray, base: np.ndarray, lo: int, hi: int):
    """Blocks + nblocks of global rows [lo, hi): the packer's order, records gathered from the streams."""
    bl, nbl = [], []
    for c in range(len(chunk_rows)):
        a, b = max(lo, int(row_off[c])), min(hi, int(row_off[c] + chunk_rows[c]))
        if b <= a:
            continue
        nb = np.load(Path(work) / "rows" / f"c{c:05d}.nblocks.npy")
        st = np.zeros(len(nb) + 1, np.int64)
        np.cumsum(nb, out=st[1:])
        la, lb = a - int(row_off[c]), b - int(row_off[c])
        g = np.asarray(np.load(Path(work) / "rows" / f"c{c:05d}.order.npy", mmap_mode="r")[st[la]:st[lb]])
        bl.append(_gather(work, base, g))
        nbl.append(nb[la:lb])
    return (np.concatenate(bl) if bl else np.zeros(0, BLOCK_DTYPE)), (np.concatenate(nbl) if nbl else np.zeros(0, np.uint16))


def _pad_stats(blocks: np.ndarray, nb: np.ndarray, W: int) -> dict:
    if not len(nb):
        return {"pad_max": 0, "rows_pad_gt_1024": 0, "rows_pad_gt_half": 0}
    pad = W - np.add.reduceat(blocks["len"].astype(np.int64), np.r_[0, np.cumsum(nb.astype(np.int64))[:-1]])
    return {"pad_max": int(pad.max()), "rows_pad_gt_1024": int((pad > 1024).sum()),
            "rows_pad_gt_half": int((pad > W // 2).sum())}


def _write_shard(a) -> dict:
    work, build, lo, hi, width, P, W, row_off, chunk_rows, base = a
    blocks, nb = _shard_blocks(work, row_off, chunk_rows, base, lo, hi)
    rec = {"name": _shard_name(lo, hi, width), "row_lo": lo, "row_hi": hi, **_row_stats(blocks, nb, W),
           **_pad_stats(blocks, nb, W)}
    for suffix, arr in (("blocks", blocks), ("nblocks", nb)):
        p = Path(build) / f"{rec['name']}.{suffix}.npy"
        _save_npy(p, arr)
        rec[f"{suffix}_sha256"] = sha_file(p)
        rec[f"{suffix}_bytes"] = os.path.getsize(p)
    pid = blocks["prefix"].astype(np.int64)
    ln = blocks["len"].astype(np.int64)
    rec["_placed_blocks"] = np.bincount(pid, minlength=P).tolist()
    rec["_placed_tokens"] = np.bincount(pid, weights=ln, minlength=P).astype(np.int64).tolist()
    return rec


def assemble(work: str, out: str, procs: int = 16, log=_log_default) -> dict:
    t0 = time.time()
    C = _cfg(work)
    cfg, smeta, su = C["cfg"], C["smeta"], C["su"]
    out = str(out).rstrip("/")
    if os.path.exists(out):
        raise FileExistsError(out)
    S, W, n_rows, rps, P = cfg["n_segments"], cfg["W"], cfg["n_rows"], cfg["rows_per_shard"], len(cfg["prefixes"])
    chunk_rows = _chunk_rows(work, S)
    base = _stream_base(work, S)
    row_off = np.zeros(S + 1, np.int64)
    np.cumsum(chunk_rows, out=row_off[1:])
    if int(row_off[-1]) < n_rows:
        raise RuntimeError(f"the stream packs into {int(row_off[-1]):,} rows < {n_rows:,}: raise --time-margin")
    cut = int(np.searchsorted(row_off, n_rows, side="left"))       # chunks [0, cut) cover the plan
    build = out + ".building"
    if os.path.exists(build):
        shutil.rmtree(build)
    os.makedirs(build)
    width = max(7, len(str(max(n_rows - 1, 0))))
    jobs = [(work, build, lo, min(n_rows, lo + rps), width, P, W, row_off, chunk_rows, base)
            for lo in range(0, n_rows, rps)]
    shards = [None] * len(jobs)
    with _pool(procs) as pool:
        for i, rec in enumerate(pool.imap(_write_shard, jobs, chunksize=1)):
            shards[i] = rec
    placed_b = np.sum([r.pop("_placed_blocks") for r in shards], axis=0)
    placed_t = np.sum([r.pop("_placed_tokens") for r in shards], axis=0)
    agg = {"rows": 0, "blocks": 0, "tokens": 0, "pad_tokens": 0, "full_block_rows": 0, "blocks_per_row_max": 0,
           "pad_max": 0, "rows_pad_gt_1024": 0, "rows_pad_gt_half": 0}
    for r in shards:
        for kx in agg:
            agg[kx] = max(agg[kx], r[kx]) if kx in ("blocks_per_row_max", "pad_max") else agg[kx] + r[kx]
    infos = [json.load(open(Path(work) / "draws" / f"p{j:05d}.json")) for j in range(P)]
    share = placed_t / max(placed_t.sum(), 1)
    # prefixes.json: where every prefix's data is, paths written "<$id>/rest" with the root table in order of first use
    # (tk.idx, tk.path, tc.path of prefix 0, then prefix 1, ...); the teacher units of a prefix are the
    # consecutive range [unit_lo, unit_lo + len(parts) - 1) of the teacher-pass plan (a block's tc_unit)
    roots: dict[str, str] = {}

    def rel(path: str, depth: int) -> str:
        r, rest = path, []
        for _ in range(depth):
            r, tail = os.path.split(r)
            rest.insert(0, tail)
        if r not in roots:
            roots[r] = str(len(roots))
        return f"<${roots[r]}>/" + "/".join(rest)

    table, pstats = {}, {}
    for j, p in enumerate(cfg["prefixes"]):
        x = infos[j]
        tk_idx = x.get("index_idx", p["path"] + ".idx")
        name = cache_prefix_key(p["path"])
        tc_path = os.path.join(smeta["cache_root"], name)
        unit_lo, parts = _tc_units(smeta["unit_rel"], _unit_ix(su, p["snapshot_prefix_id"]), name)
        # tk.path = the blend prefix's token file (tok addresses), tk.idx = the index the plan's documents come from
        # (doc numbers), tc.path = the prefix's teacher-cache directory (keyed by the blend path); cache_doc numbers are
        # the cache's own (its parts/*/docs.idx), so the cache numbering idx is not written
        table[str(j)] = {"key": p["key"],
                         "tk": {"idx": rel(tk_idx, 2), "path": rel(p["path"] + ".bin", 2)},
                         "tc": {"path": rel(tc_path, 1), "unit_lo": unit_lo, "parts": parts}}
        pstats[str(j)] = {"key": p["key"], "weight": p["weight"], "weight_blend": p["weight_blend"],
                          "avail_docs": x["avail_docs"], "avail_blocks": x["avail_blocks"],
                          "avail_tokens": x["avail_tokens"], "excluded_blocks": x["excluded_blocks"],
                          "draws_to_t_max": x["draws"], "passes_to_t_max": x["passes"],
                          "blocks_placed": int(placed_b[j]), "tokens_placed": int(placed_t[j]),
                          "epochs_over_available": placed_t[j] / x["avail_tokens"] if x["avail_tokens"] else 0.0,
                          "share_placed": float(share[j])}
    prefixes = {"root": {i: r for r, i in roots.items()}, "prefix": table}
    flat = parse_prefixes_v2(prefixes)
    for j, (q, p) in enumerate(zip(flat, cfg["prefixes"])):
        if not (q["tk_path"] == p["path"] + ".bin" and q["tk_idx"] == infos[j].get("index_idx", p["path"] + ".idx")):
            raise RuntimeError(f"{p['key']}: prefixes.json paths do not resolve back")
    _save_text(Path(build) / "prefixes.json", _dumps_prefixes(prefixes))
    _save_json(Path(build) / "prefixes_stats.json", pstats, indent=4)
    os.makedirs(Path(build) / "snapshot")
    for f in ("units.npz", "snapshot.json"):
        shutil.copy2(os.path.join(cfg["snapshot"], f), Path(build) / "snapshot" / f)
    ep = np.array([pstats[str(j)]["epochs_over_available"] for j in range(P)])
    w = np.array([p["weight"] for p in cfg["prefixes"]])
    stats = {**agg, "pad_fraction": agg["pad_tokens"] / (agg["rows"] * W),
             "blocks_per_row_mean": agg["blocks"] / agg["rows"],
             "chunks_used": cut, "chunk_rows": [int(x) for x in chunk_rows[:cut]],
             "epochs_over_available": {"p50": float(np.median(ep)), "p99": float(np.quantile(ep, 0.99)),
                                       "max": float(ep.max())},
             "blend_share_max_abs_dev": float(np.abs(share - w).max()), "seconds": round(time.time() - t0, 1)}
    created = _now()
    # manifest.json: only what the dataloader reads
    manifest = {"format": FORMAT_2, "created_at": created, "blend": cfg["blend"],
                "params": {"W": W, "n_rows": n_rows, "rows_per_shard": rps},
                "shards": [{"name": r["name"], "row_lo": r["row_lo"], "row_hi": r["row_hi"]} for r in shards]}
    rows_of_block = ("[tc_row, tc_row + len - (flags & 1)) of every row file in "
                     "prefixes[prefix].tc_path / tc_parts[tc_unit - tc_unit_lo]")
    shard_keys = ("name", "rows", "blocks", "tokens", "pad_tokens", "pad_fraction", "full_block_rows", "blocks_per_row_max",
                  "pad_max", "rows_pad_gt_1024", "rows_pad_gt_half", "blocks_bytes", "nblocks_bytes", "blocks_sha256",
                  "nblocks_sha256")
    details = {
        "note": "everything about the plan the dataloader does not read; manifest.json holds what it reads",
        "history": [f"{created[:10]} written as {FORMAT_2} by the code below"],
        "files": {
            "prefixes.json": "{root: {id: directory}, prefix: {prefix id: {key, tk: {idx, path}, tc: {path, unit_lo, "
                             "parts}}}}: a path '<$id>/rest' is root[id]/rest; tk.path = the token file (.bin), tk.idx = "
                             "the index the plan's documents come from, tc.path = the prefix's teacher-cache directory, "
                             "tc.unit_lo / tc.parts = its teacher units: unit u (a block's tc_unit) is "
                             "tc.path/parts/b[j]-b[j+1], j = u - unit_lo (parts null: tc.path itself)",
            "prefixes_stats.json": "{prefix id: {key, weight, weight_blend, avail_*, draws/passes, *_placed, ...}}",
            "rows_<lo>-<hi>.nblocks.npy": "uint16[rows]: blocks of each row",
            "rows_<lo>-<hi>.blocks.npy": "block_dtype[blocks]: the blocks of the shard's rows, in row order",
            "manifest_details.json": "everything else about the plan: history, file descriptions, the generator's code, "
                                     "inputs, parameters, format notes, statistics, shard sizes and sha256",
            "snapshot/": "the teacher-cache snapshot the plan was packed against",
            "manifest.json": "what the dataloader reads: format, created_at, blend, params (W, n_rows, rows_per_shard), "
                             "shards (name, row_lo, row_hi)"},
        "mode": MODE,
        "code": {**_code_info(), "par_module": __file__, "par_module_sha256": sha_file(__file__),
                 "par_core": str(_SRC), "par_core_sha256": sha_file(_SRC)},
        "inputs": {"blend": cfg["blend"], "blend_sha256": cfg["blend_sha256"], "split": "train",
                   "prefixes_in_blend": cfg["prefixes_in_blend"], "prefixes": P, "skipped": cfg["skipped"],
                   "cache_root": smeta["cache_root"], "numbering_root": cfg["numbering_root"],
                   "index_root": cfg.get("index_root"),
                   "continue_from": cfg["continue_from"],
                   "snapshot": {k: smeta[k] for k in ("created_at", "tc_plan", "tc_plan_sha256", "units", "complete",
                                                       "partial", "missing", "committed_docs", "committed_rows")},
                   "work": os.path.abspath(work)},
        "params": {"seed": cfg["seed"], "algo": "first_fit",
                   "buffer_tokens": cfg["buffer_tokens"], "segment_rows": cfg["segment_rows"],
                   "n_segments": S, "t_max": cfg["t_max"], "time_margin": cfg["time_margin"],
                   "draw_unit": "block; per prefix pass 0 = permutation of the available blocks minus those of the "
                                "continue_from plans, later passes = permutations of all available blocks; PCG64 seeded "
                                "by sha256('dpl.pack_plan_32k_par|seed|key|pass')",
                   "interleave": "token-weighted fair queueing over the renormalised blend = draws sorted by "
                                 "(cumulative prefix tokens / weight, prefix id)",
                   "segments": "virtual-time segments of segment_rows x W tokens are merged in parallel; one sequential "
                               "first-fit pass packs the whole stream with the buffer carried across segments "
                               "(rows == the sequential planner's on the same draws)"},
        "training": cfg["training"],
        "teacher": {"units": len(smeta["unit_rel"]), "rows_of_block": rows_of_block},
        "row_rule": "row i = the i-th training sample consumed (Megatron consumed_samples order)",
        "block_dtype": {n: str(BLOCK_DTYPE.fields[n][0]) for n in BLOCK_DTYPE.names},
        "read": {"tokens": "int32 tokens [tok, tok + len) of prefix[prefix].tk.path",
                 "teacher": "rows [tc_row, tc_row + len - (flags & 1)) of every row file in teacher unit tc_unit: "
                            "prefix[prefix].tc.path/parts/b[j]-b[j+1], j = tc_unit - tc.unit_lo",
                 "doc": "number in prefix[prefix].tk.idx; cache_doc: the teacher cache's own document number (doc_idx "
                        "in its parts/*/docs.idx; " + (f"the unfiltered numbering of {os.path.basename(cfg['numbering_root'])})"
                                                       if cfg.get("numbering_root") else
                                                       "the numbering of the blend prefix's data.idx)")},
        "flags": {"1": "last block of the document (ends with EOD)", "2": "len == W"},
        "stats": stats,
        "shards": [{k: r[k] for k in shard_keys} for r in shards]}
    _save_json(Path(build) / "manifest_details.json", details, indent=4)
    _save_json(Path(build) / "manifest.json", manifest, indent=4)
    os.rename(build, out)
    log(f"[assemble] wrote {out}: {agg['rows']:,} rows, {agg['tokens']:,} tokens, pad {stats['pad_fraction']:.4%}, "
        f"epochs over available p50 {stats['epochs_over_available']['p50']:.4f} max "
        f"{stats['epochs_over_available']['max']:.3f} ({time.time() - t0:.0f}s)")
    return manifest


STAGES = ("excl", "draws", "merge", "pack", "assemble")


def run(work: str, out: str, stages: Sequence[str] = STAGES, procs: int = 16, part: tuple[int, int] = (0, 1),
        log=_log_default) -> None:
    """Stages after init (call init() first)."""
    t0 = time.time()
    for st in stages:
        t1 = time.time()
        if st == "excl":
            excl(work, procs, log)
        elif st == "draws":
            draws(work, procs, part, log)
        elif st == "merge":
            merge(work, procs, part, log)
        elif st == "pack":
            pack(work, log)
        elif st == "assemble":
            assemble(work, out, procs, log)
        else:
            raise ValueError(st)
        log(f"[run] stage {st} done ({time.time() - t1:.0f}s)")
    log(f"[run] stages {list(stages)} done ({time.time() - t0:.0f}s)")


# ----------------------------------------------------------------------------------------------------------------------
# verify
# ----------------------------------------------------------------------------------------------------------------------

def _v_shard(a):
    """Shard s: sha256, structure, rows <= W, == the packer's order gathered from the streams. Returns (problems,
    largest padding of a row, rows with padding > max_pad)."""
    root, rec, W, P, work, row_off, chunk_rows, base, max_pad = a
    msgs = []
    pad_max = n_sparse = 0
    for suffix in ("blocks", "nblocks"):
        if sha_file(os.path.join(root, f"{rec['name']}.{suffix}.npy")) != rec[f"{suffix}_sha256"]:
            msgs.append(f"{rec['name']}.{suffix}.npy: sha256 differs")
    b = np.load(os.path.join(root, f"{rec['name']}.blocks.npy"))
    nb = np.load(os.path.join(root, f"{rec['name']}.nblocks.npy"))
    if b.dtype != BLOCK_DTYPE or len(nb) != rec["row_hi"] - rec["row_lo"]:
        msgs.append(f"{rec['name']}: dtype or row count")
    if int(nb.astype(np.int64).sum()) != len(b) or (nb == 0).any():
        msgs.append(f"{rec['name']}: nblocks inconsistent")
    else:
        st = np.r_[0, np.cumsum(nb.astype(np.int64))[:-1]]
        rt = np.add.reduceat(b["len"].astype(np.int64), st) if len(nb) else np.zeros(0, np.int64)
        if (rt > W).any() or int(rt.sum()) != rec["tokens"]:
            msgs.append(f"{rec['name']}: a row longer than W or token count != manifest")
        if len(rt):
            pad_max, n_sparse = int((W - rt).max()), int((W - rt > max_pad).sum())
    if len(b) and int(b["prefix"].max()) >= P:
        msgs.append(f"{rec['name']}: prefix id out of range")
    eb, enb = _shard_blocks(work, row_off, chunk_rows, base, rec["row_lo"], rec["row_hi"])
    if not (np.array_equal(eb.view(np.uint8), b.view(np.uint8)) and np.array_equal(enb, nb)):
        msgs.append(f"{rec['name']}: differs from the packer's rows gathered from the streams")
    return msgs, pad_max, n_sparse


def _v_prefix(a):
    """Independent checks of prefix j's draw table against the corpus idx, the cache numbering idx, the snapshot and
    the units' docs.idx; no block twice within a pass; pass 0 avoids the continue_from blocks; segment offsets."""
    work, j = a
    C = _cfg(work)
    cfg, smeta, su = C["cfg"], C["smeta"], C["su"]
    p = cfg["prefixes"][j]
    W, w = cfg["W"], float(p["weight"])
    info = json.load(open(Path(work) / "draws" / f"p{j:05d}.json"))
    rec = np.load(Path(work) / "draws" / f"p{j:05d}.rec.npy")
    cum = np.load(Path(work) / "draws" / f"p{j:05d}.cum.npy")
    msgs = []
    key = p["key"]
    if len(rec) != info["draws"] or len(cum) != len(rec):
        return [f"{key}: draw table sizes"]
    if not len(rec):
        return msgs
    if (rec["prefix"] != j).any():
        msgs.append(f"{key}: prefix id")
    ln = rec["len"].astype(np.int64)
    if not np.array_equal(np.cumsum(ln), cum):
        msgs.append(f"{key}: cum != cumsum(len)")
    keyv = cum.astype(np.float64) / w
    if not (keyv[-1] < cfg["t_max"]):
        msgs.append(f"{key}: draws beyond t_max")
    seg = np.searchsorted(keyv, np.asarray(cfg["bounds"], np.float64), side="left")
    seg[-1] = len(cum)
    if seg.tolist() != info["seg_lo"]:
        msgs.append(f"{key}: segment offsets")
    iidx = _index_idx(cfg, p)
    Lc, Pc = _idx_arrays(iidx)
    d = rec["doc"].astype(np.int64)
    k = rec["k"].astype(np.int64)
    if int(d.max()) >= len(Lc):
        return msgs + [f"{key}: doc beyond the corpus idx"]
    L = Lc[d].astype(np.int64)
    K = (L + W - 1) // W
    fl = rec["flags"].astype(np.int64)
    if (k >= K).any() or (ln != np.where(k < K - 1, W, L - (K - 1) * W)).any() or \
            (fl != (np.where(k == K - 1, FLAG_LAST, 0) | np.where(ln == W, FLAG_FULL, 0))).any():
        msgs.append(f"{key}: blocks disagree with the corpus document lengths")
    ptr = Pc[d]
    if (rec["tok"].astype(np.int64) != ptr // 4 + k * W).any():
        msgs.append(f"{key}: wrong token address")
    cd = rec["cache_doc"].astype(np.int64)
    cidx = _cache_idx_path(p["path"], cfg["numbering_root"])
    if cidx == iidx:
        if (cd != d).any():
            msgs.append(f"{key}: cache_doc != doc although the cache numbering is the corpus idx")
    else:
        _, Pk = _idx_arrays(cidx)
        if int(cd.max()) >= len(Pk) or (Pk[cd] != ptr).any():
            msgs.append(f"{key}: cache_doc does not point at the same data.bin bytes")
    ix = _unit_ix(su, p["snapshot_prefix_id"])
    ulo = su["doc_lo"][ix]
    loc = np.searchsorted(ulo, cd, side="right") - 1
    g = ix[np.maximum(loc, 0)]
    if (loc < 0).any() or (cd >= su["doc_lo"][g] + su["span"][g]).any() or (rec["tc_unit"].astype(np.int64) != g).any():
        msgs.append(f"{key}: tc_unit wrong or cache_doc outside the committed range")
    else:
        us = np.argsort(g, kind="stable")
        ub = np.flatnonzero(np.r_[True, g[us][1:] != g[us][:-1], True])
        bad_rows = 0
        for a_, b_ in zip(ub[:-1], ub[1:]):
            sel = us[a_:b_]
            u = int(g[sel[0]])
            rows, err = _resolve_unit((os.path.join(smeta["cache_root"], smeta["unit_rel"][u]), cd[sel], k[sel], L[sel],
                                       W, int(su["n_rows"][u])))
            if err:
                msgs.append(err)
            else:
                bad_rows += int((rows != rec["tc_row"][sel].astype(np.int64)).sum())
        if bad_rows:
            msgs.append(f"{key}: {bad_rows} blocks with a wrong tc_row")
    bk = cd * 65536 + k
    starts = list(info["pass_starts"]) + [len(rec)]
    for q in range(len(starts) - 1):
        x = np.sort(bk[starts[q]:starts[q + 1]])           # not np.unique: numpy 2.5 hashes there, ~30x slower
        if len(x) > 1 and (x[1:] == x[:-1]).any():
            msgs.append(f"{key}: a block drawn twice within pass {q}")
    if cfg["continue_from"] and starts[0] < starts[1]:
        ek = _excluded_keys(work, cfg, j)
        if ek.size:
            x = (cd[starts[0]:starts[1]].astype(np.uint64) << np.uint64(16)) | k[starts[0]:starts[1]].astype(np.uint64)
            if np.isin(x, ek).any():
                msgs.append(f"{key}: pass 0 repeats a block of a continue_from plan")
    return msgs


def _v_stream(a):
    """Segment s: the stored stream == the merge of its draw slices by (C / w, prefix), recomputed."""
    work, s = a
    cfg = _cfg(work)["cfg"]
    stream = _segment_stream(work, cfg, _seg_table(work, cfg), s)
    rec = np.load(Path(work) / "stream" / f"s{s:05d}.rec.npy")
    ln = np.load(Path(work) / "stream" / f"s{s:05d}.len.npy")
    if len(rec) != len(stream) or not np.array_equal(rec.view(np.uint8), stream.view(np.uint8)) or \
            not np.array_equal(ln, stream["len"]):
        return [f"segment {s}: stored stream != the merge of its draw slices"]
    return []


def _v_chunk(a):
    """Chunk s of the packing pass, independently of the other chunks: re-packing segment s from the saved state of
    chunk s - 1 reproduces its rows and its state (so the whole pass == one uninterrupted pass); block conservation
    (placed + carried out == carried in + the segment's blocks, each once); rows <= W."""
    work, s = a
    cfg = _cfg(work)["cfg"]
    W, S = cfg["W"], cfg["n_segments"]
    rd = Path(work) / "rows"
    base = _stream_base(work, S)
    lens = np.load(Path(work) / "stream" / f"s{s:05d}.len.npy")
    st_in = _load_state(rd / f"c{s - 1:05d}.state.npz") if s else _EMPTY_STATE
    st_out = _load_state(rd / f"c{s:05d}.state.npz")
    order = np.load(rd / f"c{s:05d}.order.npy")
    nb = np.load(rd / f"c{s:05d}.nblocks.npy")
    msgs = []
    pk = _Packer(W, cfg["buffer_tokens"])
    pk.set_state(*st_in)
    o2, n2 = pk.feed(lens, int(base[s]))
    if not (np.array_equal(o2, order) and np.array_equal(n2, nb) and all(
            np.array_equal(x, y) for x, y in zip(pk.state(), st_out))):
        msgs.append(f"chunk {s}: re-packing from the saved state does not reproduce it")
    own = int(base[s]) + np.arange(len(lens), dtype=np.int64)
    have = np.sort(np.concatenate([st_in[0], st_in[1], own]))
    got = np.sort(np.concatenate([order, st_out[0], st_out[1]]))
    if not np.array_equal(have, got) or (len(have) > 1 and (have[1:] == have[:-1]).any()):
        msgs.append(f"chunk {s}: placed + carried-out blocks != carried-in + the segment's blocks")
        return msgs
    ci = np.concatenate([st_in[0], st_in[1]])
    cl = np.concatenate([np.full(len(st_in[0]), W, np.int64), st_in[2].astype(np.int64)])
    o = np.argsort(ci)
    ln = np.empty(len(order), np.int64)
    m = order >= base[s]
    ln[m] = lens[order[m] - base[s]]
    ln[~m] = cl[o][np.searchsorted(ci[o], order[~m])]
    if int(nb.astype(np.int64).sum()) != len(order):
        msgs.append(f"chunk {s}: nblocks")
    elif len(nb) and (np.add.reduceat(ln, np.r_[0, np.cumsum(nb.astype(np.int64))[:-1]]) > W).any():
        msgs.append(f"chunk {s}: a row longer than W")
    return msgs


def verify(root: str, work: Optional[str] = None, procs: int = 16, e2e_rows: int = 64, max_pad: Optional[int] = None,
           log=_log_default) -> dict:
    """Parallel checks of a plan built by this module:
    shards: sha256, structure, rows <= W, == the packer's rows gathered from the streams; no row with more than max_pad
    padding tokens (default W / 2: an almost empty row is a defect - the sequential planner's largest was 94 tokens);
    streams (every segment): == the merge of the draw slices by (C / w, prefix);
    packing (every chunk): re-packing from the previous chunk's saved state reproduces rows and state, block conservation;
    draws (every prefix): blocks / flags / lengths against the corpus idx, token address == pointer / 4 + kW,
    cache_doc = the same data.bin bytes in the cache numbering, tc_unit holds cache_doc in its committed range, tc_row
    from the unit's docs.idx (with n_rows == L - 1), no block twice within a pass, pass 0 avoids the continue_from blocks,
    cumulative tokens and segment offsets; plan: rows == n_rows, per prefix placed counts == the shards; end to end on
    sampled rows (teacher next token == corpus next token)."""
    t0 = time.time()
    root = str(root).rstrip("/")
    meta = _plan_meta(root)
    man, det, shard_recs = meta["man"], meta["det"], meta["shards"]
    work = work or det["inputs"]["work"]
    C = _cfg(work)
    cfg, smeta, su = C["cfg"], C["smeta"], C["su"]
    problems: list[str] = []

    def bad(m):
        problems.append(m)
        log(f"[verify] PROBLEM {m}")

    if det.get("mode") != MODE:
        bad("not a plan of dpl.data.pack_plan_32k_par")
    if sha_file(cfg["blend"]) != cfg["blend_sha256"]:
        bad("blend changed since planning")
    pre, pstats = meta["prefixes"], meta["stats"]
    P, W, n_rows = len(pre), int(man["params"]["W"]), int(man["params"]["n_rows"])
    if [p["key"] for p in pre] != [p["key"] for p in cfg["prefixes"]] or len(pstats) != P or \
            [p.get("key") for p in pstats] != [p["key"] for p in pre]:
        bad("prefixes.json / prefixes_stats.json != the work directory's prefixes")
    elif man.get("format") == FORMAT_2:
        # manifest.json holds exactly what the dataloader reads; every prefix's paths are the ones the plan was built on
        if list(man) != ["format", "created_at", "blend", "params", "shards"] or man["blend"] != cfg["blend"] or \
                list(man["params"]) != ["W", "n_rows", "rows_per_shard"] or \
                any(list(r) != ["name", "row_lo", "row_hi"] for r in man["shards"]):
            bad("manifest.json is not the format /2 manifest of this plan (fields or blend)")
        if [r["name"] for r in det.get("shards", [])] != [r["name"] for r in man["shards"]]:
            bad("manifest_details.json shards != manifest.json shards")
        if os.path.exists(os.path.join(root, "teacher_units.json")):
            bad("teacher_units.json in a format /2 plan (the units are in prefixes.json)")
        raw = meta["raw_prefixes"]
        if list(raw) != ["root", "prefix"] or not raw["root"] or list(raw["root"]) != [str(i) for i in range(len(raw["root"]))]:
            bad("prefixes.json: not {root: {0, 1, ...}, prefix: {...}}")
        if open(os.path.join(root, "prefixes.json")).read() != _dumps_prefixes(raw):
            bad("prefixes.json: not in the written JSON form (indent 4, integer lists on one line)")
        used = {v[part][f].split(">/")[0][2:] for v in raw["prefix"].values() for part, f in
                (("tk", "idx"), ("tk", "path"), ("tc", "path")) if v[part][f].startswith("<$")}
        if used != set(raw["root"]):
            bad(f"prefixes.json: roots used {sorted(used)} != roots listed {sorted(raw['root'])}")
        covered = []
        n_bad = 0
        for j, (p, c) in enumerate(zip(pre, cfg["prefixes"])):
            info = json.load(open(Path(work) / "draws" / f"p{j:05d}.json"))
            v = raw["prefix"][str(j)]
            tc_path = os.path.join(smeta["cache_root"], cache_prefix_key(c["path"]))
            ix = _unit_ix(su, c["snapshot_prefix_id"])
            units = [p["tc_path"] + ("/" + q if q else "") for q in p["tc_parts"]]
            want = [os.path.join(smeta["cache_root"], smeta["unit_rel"][int(u)]) for u in ix]
            ok = (list(v) == ["key", "tk", "tc"] and list(v["tk"]) == ["idx", "path"]
                  and list(v["tc"]) == ["path", "unit_lo", "parts"]
                  and p["tk_path"] == c["path"] + ".bin" and os.path.exists(p["tk_path"])
                  and p["tk_idx"] == info.get("index_idx", c["path"] + ".idx")
                  and p["tc_path"] == tc_path and os.path.isdir(tc_path)
                  and p["tc_unit_lo"] == int(ix[0]) and units == want
                  # a unit with committed rows exists (an in-progress cache may lack the others; no block names them)
                  and all(os.path.isdir(u) for u, g in zip(units, ix) if int(su["n_committed"][g]) > 0))
            covered += list(range(p["tc_unit_lo"], p["tc_unit_lo"] + len(p["tc_parts"])))
            if not ok:
                n_bad += 1
                if n_bad <= 5:
                    bad(f"prefixes.json entry {j} ({p.get('key')}): fields, paths or teacher units differ from what the "
                        f"plan was built on")
        if len(covered) != len(set(covered)):
            bad("prefixes.json: two prefixes own the same teacher unit")
        if n_bad > 5:
            bad(f"prefixes.json: {n_bad} entries with wrong fields or paths")
    S = cfg["n_segments"]
    max_pad = W // 2 if max_pad is None else int(max_pad)
    chunk_rows = _chunk_rows(work, S)
    base = _stream_base(work, S)
    row_off = np.zeros(S + 1, np.int64)
    np.cumsum(chunk_rows, out=row_off[1:])
    if sum(r["row_hi"] - r["row_lo"] for r in shard_recs) != n_rows or shard_recs[0]["row_lo"] != 0 or any(
            a["row_hi"] != b["row_lo"] for a, b in zip(shard_recs, shard_recs[1:])):
        bad("shards do not cover [0, n_rows)")
    _lib()
    pad_max = n_sparse = 0
    with _pool(procs) as pool:
        for msgs, pm, ns in pool.imap(_v_shard, [(root, r, W, P, work, row_off, chunk_rows, base, max_pad)
                                                 for r in shard_recs]):
            for m in msgs:
                bad(m)
            pad_max, n_sparse = max(pad_max, pm), n_sparse + ns
        if n_sparse:
            bad(f"{n_sparse} rows with more than {max_pad} padding tokens (largest {pad_max})")
        log(f"[verify] {len(shard_recs)} shards checked, largest padding of a row {pad_max} ({time.time() - t0:.0f}s)")
        for msgs in pool.imap_unordered(_v_stream, [(work, s) for s in range(S)]):
            for m in msgs:
                bad(m)
        log(f"[verify] {S} segment streams checked ({time.time() - t0:.0f}s)")
        for msgs in pool.imap_unordered(_v_chunk, [(work, s) for s in range(S)]):
            for m in msgs:
                bad(m)
        log(f"[verify] {S} packing chunks re-packed from their saved states ({time.time() - t0:.0f}s)")
        order = sorted(range(P), key=lambda j: -cfg["prefixes"][j]["weight"])
        for msgs in pool.imap_unordered(_v_prefix, [(work, j) for j in order], chunksize=1):
            for m in msgs:
                bad(m)
        log(f"[verify] {P} prefixes' draws checked ({time.time() - t0:.0f}s)")
    placed = np.array([int(p["tokens_placed"]) for p in pstats], np.int64)
    if int(placed.sum()) != int(det["stats"]["tokens"]) or \
            int(placed.sum()) != sum(int(r["tokens"]) for r in shard_recs):
        bad("per-prefix placed tokens != the plan's tokens")
    summary = {"format": man.get("format"), "rows": n_rows, "blocks": det["stats"]["blocks"], "tokens": det["stats"]["tokens"],
               "pad_fraction": det["stats"]["pad_fraction"], "pad_max_row": pad_max,
               "rows_pad_gt_max_pad": n_sparse, "max_pad": max_pad, "segments_checked": S, "prefixes_checked": P}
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
                    # /2: the directory the dataloader reads (prefixes[prefix].tc_path + the unit's part)
                    ud = rd.teacher_dir(b) if rd.format == FORMAT_2 else os.path.join(smeta["cache_root"], unit)
                    nt[u] = np.memmap(os.path.join(ud, "next_token_id_and_rank.bin"), np.uint32, "r")
                got = (np.asarray(nt[u][r0:r1]) >> 8).astype(np.int64)
                checked += len(got)
                mism += int((got != toks[1:1 + len(got)]).sum())
        if mism or not checked:
            bad(f"e2e: {mism} of {checked} positions predict a token other than the corpus' next token")
        summary["e2e"] = {"positions_checked": checked, "mismatch": mism}
        log(f"[verify] e2e {mism}/{checked} ({time.time() - t0:.0f}s)")
    summary["seconds"] = round(time.time() - t0, 1)
    summary["problems"] = problems
    log(json.dumps(summary, indent=1, default=str))
    return summary


# ----------------------------------------------------------------------------------------------------------------------
# CLI
# ----------------------------------------------------------------------------------------------------------------------

def _part(s: str) -> tuple[int, int]:
    i, n = s.split("/")
    return int(i), int(n)


def _main(argv=None) -> int:
    ap = argparse.ArgumentParser(prog="python -m dpl.data.pack_plan_32k_par", description=__doc__.split("\n\n")[0])
    sub = ap.add_subparsers(dest="cmd", required=True)
    b = sub.add_parser("run", help="init (first call) + the stages")
    b.add_argument("--out", required=True)
    b.add_argument("--work", help="work directory (default <out>.work)")
    b.add_argument("--snapshot", required=True)
    b.add_argument("--blend", required=True)
    b.add_argument("--train-iters", type=int, required=True)
    b.add_argument("--global-batch-size", type=int, required=True)
    b.add_argument("--recipe", default="")
    b.add_argument("--seed", type=int, default=1)
    b.add_argument("--buffer-windows", type=float, default=8.0)
    b.add_argument("--W", type=int, default=W_DEFAULT)
    b.add_argument("--rows-per-shard", type=int, default=ROWS_PER_SHARD)
    b.add_argument("--segment-rows", type=int, default=1_000_000)
    b.add_argument("--time-margin", type=float, default=0.003)
    b.add_argument("--numbering-root")
    b.add_argument("--index-root", help="tree of <key>/data.idx that decides the documents (default: the blend prefixes' idx)")
    b.add_argument("--skip", action="append", default=[])
    b.add_argument("--continue-from", action="append", default=[], help="earlier plan whose blocks pass 0 avoids")
    b.add_argument("--stage", action="append", choices=list(STAGES), help="run only these stages (default: all)")
    b.add_argument("--part", type=_part, default=(0, 1), help="i/n: this task's share of draws / merge")
    b.add_argument("--procs", type=int, default=16)
    v = sub.add_parser("verify")
    v.add_argument("root")
    v.add_argument("--work")
    v.add_argument("--procs", type=int, default=16)
    v.add_argument("--e2e-rows", type=int, default=64)
    v.add_argument("--max-pad", type=int, help="a row with more padding tokens is a problem (default W / 2)")
    v.add_argument("--report")
    a = ap.parse_args(argv)
    if a.cmd == "run":
        work = a.work or a.out.rstrip("/") + ".work"
        n_rows = a.train_iters * a.global_batch_size
        tr = {"recipe": a.recipe, "train_iters": a.train_iters, "global_batch_size": a.global_batch_size}
        init(work, a.snapshot, a.blend, n_rows, a.seed, a.W, int(round(a.buffer_windows * a.W)), a.rows_per_shard,
             a.segment_rows, a.numbering_root, a.skip, a.continue_from, a.time_margin, tr, index_root=a.index_root)
        run(work, a.out, a.stage or STAGES, a.procs, a.part)
        return 0
    r = verify(a.root, a.work, a.procs, a.e2e_rows, a.max_pad)
    if a.report:
        json.dump(r, open(a.report, "w"), indent=1, default=str)
    return 1 if r["problems"] else 0


if __name__ == "__main__":
    sys.exit(_main())
