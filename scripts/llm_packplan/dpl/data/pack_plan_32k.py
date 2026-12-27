"""dpl.data.pack_plan_32k - offline packing plan: which W-token blocks fill each training row, computed once, ahead of
training (design doc: cosmos_llm_scaling_ladder/reports_xx/offline_dataloading_and_packing_design.md).

Every document of L tokens (EOD included) is cut at 0, W, 2W, ... (the teacher cache's exact blocks, W = 32768);
blocks are never split. A row holds whole blocks, the rest is padding. Row i is the i-th sample the training consumes
(Megatron consumed_samples order; prod q4: row = iter * 64 + rank with DP 64, micro-batch 1).

Algorithm (sequential, in the C++ core dpl/data/pack_plan_32k_core.cpp; _RefPlanner below is the same in Python):
  * the unit drawn is a BLOCK: each prefix walks all its blocks in a fresh random permutation per pass (Fisher-Yates
    driven by xoshiro256**, seeded by pass_seed(seed, prefix_key, pass) = sha256("dpl.pack_plan_32k|seed|prefix_key|
    pass")[:8]), so the blocks of a long document are spread over the pass instead of arriving together (blocks never
    see each other: the teacher scored each alone and the student sees each alone);
  * prefixes are interleaved by token-weighted fair queueing: the next block comes from the prefix with the smallest
    (tokens pulled so far + length of its next block) / weight (ties: smaller prefix id), so every prefix stays within
    one block (<= W tokens) of weight x total tokens;
  * a drawn block of exactly W tokens is a row of its own; a shorter block (a document's last) enters a FIFO buffer,
    refilled while it holds fewer than B tokens;
  * a row is packed from the buffer: first_fit = scan oldest first and take every block that fits; best_fit = the
    oldest block, then repeatedly the longest block that fits (ties: the oldest). The oldest block always goes into
    the next row, so a block waits at most (blocks ahead of it) rows.
Output is a pure function of the inputs and the row count: a longer plan reproduces every row of a shorter one.

Layout of a plan directory (written to <out>.building, renamed when complete; ``verify`` checks it independently):
  manifest.json                   inputs, parameters, statistics, shard list with sha256
  prefixes.json                   prefix_id -> key, path (token file = path + ".bin"), teacher-cache corpus path,
                                  weight, documents, tokens, passes, placed tokens
  teacher_units.json              tc_unit -> unit directory relative to a teacher root (+ the roots it was checked on)
  rows_<lo>-<hi>.blocks.npy       structured [n_blocks], 32 bytes each (BLOCK_DTYPE):
                                    doc u4 | cache_doc u4 | prefix u2 | k u2 | len u2 | flags u2 | tok i8 | tc_unit u4 | tc_row u4
  rows_<lo>-<hi>.nblocks.npy      uint16 [rows]: blocks of each row (row r = the next nblocks[r] blocks)

Reading row i needs no index (the addresses are in the block records):
  blocks = PackPlan(root).row(i); a row's blocks sit at offsets 0, len_0, len_0 + len_1, ...; padding fills [sum len, W)
  tokens of a block   int32 tokens [tok, tok + len) of prefixes[prefix].path + ".bin"; [tok + len] is the label of the
                      block's last position unless flags & 1 (that position is the document's EOD)
  teacher rows        rows [tc_row, tc_row + len - (flags & 1)) of every row file in <teacher root>/teacher_units[tc_unit]
                      (row tc_row + j = the teacher's prediction of token tok + j + 1, context = this block only)
  doc / cache_doc     document numbers in the blend's corpus / the teacher-cache corpus (they differ only where that
                      corpus' data.idx differs; matched by data.bin start byte); k, len: block k of the document, len
                      tokens; flags bit 0 = last block of the document (ends with EOD), bit 1 = len == W
  tc_unit = tc_row = 0xFFFFFFFF when the plan was built without a teacher cache.

CLI: python -m dpl.data.pack_plan_32k {plan, verify, dump} ... (``--help`` on each).
"""
from __future__ import annotations

import argparse
import ctypes
import hashlib
import json
import math
import os
import platform
import shutil
import subprocess
import sys
import time
from pathlib import Path
from typing import Any, Optional, Sequence

import numpy as np

__all__ = ["FORMAT", "FORMAT_2", "parse_prefixes_v2", "BLOCK_DTYPE", "CORE_DTYPE", "NO_TEACHER", "FLAG_LAST", "FLAG_FULL", "ALGOS", "pass_seed",
           "cache_prefix_key", "read_idx", "Corpus", "load_corpus", "cache_doc_map", "teacher_layout", "plan", "verify",
           "dump_rows", "PackPlan"]

FORMAT = "dpl.pack_plan_32k/1"
# /2 (2026-11-21, written by dpl.data.pack_plan_32k_par; the planners of this module and of pack_plan_32k_prepack still
# write /1): manifest.json holds only what the dataloader reads (format, created_at, blend, params W / n_rows /
# rows_per_shard, shards name / row_lo / row_hi); prefixes.json = {"root": {id: dir}, "prefix": {prefix id: {key,
# tk: {idx, path}, tc: {path, unit_lo, parts}}}} with paths written "<$id>/rest" = root[id]/rest (tk.path = the token
# file, tk.idx = the index the plan's documents come from, tc.path = the prefix's teacher-cache directory, unit u of the
# prefix = tc.path/parts/b[j]-b[j+1] with j = u - unit_lo, parts null = tc.path itself); no teacher_units.json; per-prefix statistics in prefixes_stats.json, everything else (code, inputs,
# parameters, statistics, shard sizes and sha256) in manifest_details.json. Row shards are unchanged.
FORMAT_2 = "dpl.pack_plan_32k/2"


def parse_prefixes_v2(raw: dict) -> list[dict]:
    """prefixes.json of a format /2 plan -> prefixes in id order, paths resolved:
    {key, tk_path (token file), tk_idx, tc_path, tc_idx, tc_unit_lo, tc_parts (["parts/b0-b1", ...] or [""])}."""
    if not (isinstance(raw, dict) and isinstance(raw.get("root"), dict) and isinstance(raw.get("prefix"), dict)):
        raise ValueError("prefixes.json has no root / prefix tables")
    roots, table = raw["root"], raw["prefix"]
    if set(table) != {str(i) for i in range(len(table))}:
        raise ValueError("prefixes.json: the prefix keys are not the prefix ids 0 .. n - 1")

    def path(x: str) -> str:
        if x.startswith("<$"):
            rid, sep, rest = x[2:].partition(">/")
            if not sep or rid not in roots:
                raise ValueError(f"{x}: no root {rid!r} in the root table")
            return f"{roots[rid]}/{rest}"
        return x

    out = []
    for i in range(len(table)):
        p = table[str(i)]
        tk, tc = p["tk"], p["tc"]
        q = {"key": p["key"], "tk_path": path(tk["path"]), "tk_idx": path(tk["idx"])}
        if tc is None:
            q.update(tc_path=None, tc_idx=None, tc_unit_lo=None, tc_parts=[])
        else:
            b = tc["parts"]
            q.update(tc_path=path(tc["path"]), tc_idx=path(tc["idx"]) if "idx" in tc else None, tc_unit_lo=int(tc["unit_lo"]),
                     tc_parts=[""] if b is None else [f"parts/{x}-{y}" for x, y in zip(b, b[1:])])
        out.append(q)
    return out
W_DEFAULT = 32768
ROWS_PER_SHARD = 1_000_000
FLAG_LAST, FLAG_FULL = 1, 2
ALGOS = {"first_fit": 0, "best_fit": 1}
NO_TEACHER = 0xFFFFFFFF
#: what the C++ core emits (== its OutBlock)
CORE_DTYPE = np.dtype([("doc", "<u4"), ("cache_doc", "<u4"), ("prefix", "<u2"), ("k", "<u2"), ("len", "<u2"),
                       ("flags", "<u2")])
#: what a plan stores: the core fields + the token and teacher addresses
BLOCK_DTYPE = np.dtype([("doc", "<u4"), ("cache_doc", "<u4"), ("prefix", "<u2"), ("k", "<u2"), ("len", "<u2"),
                        ("flags", "<u2"), ("tok", "<i8"), ("tc_unit", "<u4"), ("tc_row", "<u4")])
MAGIC = b"MMIDIDX\x00\x00"
_M64 = (1 << 64) - 1
_SRC = Path(__file__).with_name("pack_plan_32k_core.cpp")


# ----------------------------------------------------------------------------------------------------------------------
# small helpers
# ----------------------------------------------------------------------------------------------------------------------

def pass_seed(seed: int, prefix_key: str, pas: int) -> int:
    """64-bit seed of the permutation of ``prefix_key``'s documents in pass ``pas``."""
    return int.from_bytes(hashlib.sha256(f"dpl.pack_plan_32k|{int(seed)}|{prefix_key}|{int(pas)}".encode()).digest()[:8],
                          "little")


def cache_prefix_key(prefix: str) -> str:
    """Teacher-cache directory of a corpus prefix; identical to ``dpl.distill.cache.prefix_key`` (kept here so this
    module stays numpy-only; tests check the two agree)."""
    p = str(prefix).rstrip("/")
    return f"{os.path.basename(p) or 'root'}-{hashlib.sha1(p.encode('utf-8')).hexdigest()[:8]}"


def read_idx(path: str | os.PathLike) -> tuple[int, np.ndarray, np.ndarray]:
    """Megatron MMIDIDX v1 ``.idx`` -> (n sequences, int32 lengths memmap, int64 byte pointers memmap)."""
    with open(path, "rb") as f:
        h = f.read(34)
    if h[:9] != MAGIC or int.from_bytes(h[9:17], "little") != 1:
        raise ValueError(f"not a Megatron v1 index: {path}")
    n = int.from_bytes(h[18:26], "little")
    if n == 0:
        return 0, np.zeros(0, np.int32), np.zeros(0, np.int64)
    return n, np.memmap(path, np.int32, "r", 34, (n,)), np.memmap(path, np.int64, "r", 34 + 4 * n, (n,))


def sha_file(path: str | os.PathLike) -> str:
    h = hashlib.sha256()
    with open(path, "rb") as f:
        for b in iter(lambda: f.read(1 << 24), b""):
            h.update(b)
    return h.hexdigest()


def _now() -> str:
    return time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime())


def _code_info() -> dict[str, Any]:
    info: dict[str, Any] = {"module": __file__, "module_sha256": sha_file(__file__), "core": str(_SRC),
                            "core_sha256": sha_file(_SRC)}
    try:
        d = os.path.dirname(os.path.abspath(__file__))
        info["git_commit"] = subprocess.run(["git", "-C", d, "rev-parse", "HEAD"], capture_output=True, text=True,
                                            timeout=20).stdout.strip()
        info["git_dirty_files"] = subprocess.run(["git", "-C", d, "status", "--porcelain", "--", "."],
                                                 capture_output=True, text=True, timeout=20).stdout.split("\n")[:20]
    except Exception:  # pragma: no cover - git missing
        pass
    return info


# ----------------------------------------------------------------------------------------------------------------------
# corpus
# ----------------------------------------------------------------------------------------------------------------------

class Corpus:
    """The prefixes of one blend split: weights (normalised), prefix paths / keys, document lengths (concatenated)."""

    def __init__(self, blend: str, split: str, weights: np.ndarray, paths: list[str], keys: list[str],
                 lengths: np.ndarray, offsets: np.ndarray, blend_sha256: str):
        self.blend, self.split, self.weights, self.paths, self.keys = blend, split, weights, paths, keys
        self.lengths, self.offsets, self.blend_sha256 = lengths, offsets, blend_sha256

    @property
    def n_prefix(self) -> int:
        return len(self.paths)

    def n_docs(self, i: int) -> int:
        return int(self.offsets[i + 1] - self.offsets[i])

    def doc_lengths(self, i: int) -> np.ndarray:
        return self.lengths[self.offsets[i]:self.offsets[i + 1]]


def load_corpus(blend: str | os.PathLike, split: str = "train") -> Corpus:
    """Read a Megatron per-split blend json (``{split: [w0, prefix0, w1, prefix1, ...]}``) and every prefix's lengths."""
    blend = str(blend)
    raw = json.load(open(blend))
    entries = raw[split] if isinstance(raw, dict) else raw
    if len(entries) % 2:
        raise ValueError(f"{blend}: {split} has an odd number of entries")
    w = np.array([float(x) for x in entries[0::2]], dtype=np.float64)
    paths = [str(p) for p in entries[1::2]]
    if (w < 0).any() or w.sum() <= 0:
        raise ValueError(f"{blend}: bad weights")
    keys = [os.path.basename(os.path.dirname(p.rstrip("/"))) for p in paths]
    if len(set(keys)) != len(keys):
        raise ValueError(f"{blend}: prefix directory names are not unique")
    if len(paths) > 65535:
        raise ValueError("more than 65535 prefixes")
    lens, offsets = [], [0]
    for p in paths:
        n, L, _ = read_idx(p + ".idx")
        lens.append(np.asarray(L, dtype=np.int32))
        offsets.append(offsets[-1] + n)
    lengths = np.concatenate(lens) if lens else np.zeros(0, np.int32)
    return Corpus(blend, split, w / math.fsum(w.tolist()), paths, keys, lengths, np.array(offsets, np.int64),
                  sha_file(blend))


def cache_doc_map(view_prefix: str, cache_prefix: str) -> Optional[np.ndarray]:
    """Document numbers of ``view_prefix`` in ``cache_prefix`` (the corpus a teacher cache was built from): None when
    both use the same data.idx file, else uint32 [n_view] found by data.bin start byte (both must share data.bin;
    every view document must exist in the cache corpus with the same length)."""
    rv, rc = os.path.realpath(view_prefix + ".idx"), os.path.realpath(cache_prefix + ".idx")
    if rv == rc:
        return None
    if os.path.realpath(view_prefix + ".bin") != os.path.realpath(cache_prefix + ".bin"):
        raise ValueError(f"{view_prefix}: data.bin is not the cache corpus' data.bin ({cache_prefix}.bin)")
    n, lv, pv = read_idx(rv)
    nc, lc, pc = read_idx(rc)
    pv, pc = np.asarray(pv), np.asarray(pc)
    pos = np.searchsorted(pc, pv)
    ok = (pos < nc)
    ok[ok] &= pc[pos[ok]] == pv[ok]
    if not ok.all():
        raise ValueError(f"{view_prefix}: {int((~ok).sum())} documents not found in {cache_prefix}")
    if not np.array_equal(np.asarray(lc)[pos], np.asarray(lv)):
        raise ValueError(f"{view_prefix}: lengths differ from {cache_prefix}")
    if pos.size and pos.max() > 0xFFFFFFFF:
        raise ValueError("cache document number exceeds uint32")
    if pos.size and pos[0] == 0 and np.array_equal(pos, np.arange(n)):
        return None
    return pos.astype(np.uint32)


def teacher_layout(root: str | os.PathLike, cache_paths: Sequence[str]) -> dict[str, Any]:
    """Index of a dpl.teacher_cache/2.x tree over the teacher-cache corpus (``cache_paths`` in prefix order).

    Returns ``units`` (unit directories relative to ``root``: ``<cache_prefix_key>`` or ``<key>/parts/<lo>-<hi>``),
    ``offsets`` (int64 [P + 1], cache documents of prefix i = [offsets[i], offsets[i+1])), per cache document
    ``unit`` (uint32, NO_TEACHER if absent), ``row_start`` / ``n_rows`` (int64), ``lengths`` (int32, the cache corpus'),
    ``layout_sha256`` (over every unit's relative path and docs.idx bytes) and ``problems``."""
    root = Path(root)
    units: list[str] = []
    offs = [0]
    U, RS, NR, LS, problems = [], [], [], [], []
    h = hashlib.sha256()
    for cp in cache_paths:
        n, L, _ = read_idx(cp + ".idx")
        uo = np.full(n, NO_TEACHER, np.uint32)
        rs = np.zeros(n, np.int64)
        nr = np.zeros(n, np.int64)
        d = root / cache_prefix_key(cp)
        cands = ([d] if (d / "meta.json").exists() else []) + (
            sorted(p for p in (d / "parts").iterdir() if (p / "meta.json").exists()) if (d / "parts").is_dir() else [])
        for ud in cands:
            rel = str(ud.relative_to(root))
            raw = (ud / "docs.idx").read_bytes()
            h.update(rel.encode() + b"\0" + hashlib.sha256(raw).digest())
            di = np.frombuffer(raw, dtype="<i8").reshape(-1, 3)
            if len(di):
                doc = di[:, 0]
                if doc.min() < 0 or doc.max() >= n:
                    problems.append(f"{ud}: docs.idx document numbers outside [0, {n})")
                    continue
                if (uo[doc] != NO_TEACHER).any():
                    problems.append(f"{ud}: documents present in two units")
                if (di[:, 1] + di[:, 2]).max() > (ud / "next_token_id_and_rank.bin").stat().st_size // 4:
                    problems.append(f"{ud}: docs.idx rows beyond next_token_id_and_rank.bin")
                if (di[:, 1] + di[:, 2]).max() > NO_TEACHER:
                    problems.append(f"{ud}: more rows than uint32 tc_row can address")
                uo[doc] = len(units)
                rs[doc] = di[:, 1]
                nr[doc] = di[:, 2]
            units.append(rel)
        U.append(uo)
        RS.append(rs)
        NR.append(nr)
        LS.append(np.asarray(L, np.int32))
        offs.append(offs[-1] + n)
    cat = (lambda xs, dt: np.concatenate(xs) if xs else np.zeros(0, dt))
    return {"root": str(root), "units": units, "offsets": np.array(offs, np.int64), "unit": cat(U, np.uint32),
            "row_start": cat(RS, np.int64), "n_rows": cat(NR, np.int64), "lengths": cat(LS, np.int32),
            "layout_sha256": h.hexdigest(), "problems": problems}


# ----------------------------------------------------------------------------------------------------------------------
# C++ core
# ----------------------------------------------------------------------------------------------------------------------

_LIB = None


def _core():
    global _LIB
    if _LIB is not None:
        return _LIB
    h = hashlib.sha256(_SRC.read_bytes()).hexdigest()[:16]
    cache = Path(os.environ.get("DPL_PACK_PLAN_CACHE", str(Path.home() / ".cache" / "dpl" / "pack_plan_32k")))
    so = cache / f"core-{h}-{platform.machine()}.so"
    if not so.exists():
        cache.mkdir(parents=True, exist_ok=True)
        tmp = so.with_name(f"{so.name}.tmp{os.getpid()}")
        subprocess.run(["g++", "-O3", "-std=c++17", "-shared", "-fPIC", "-o", str(tmp), str(_SRC)], check=True)
        os.replace(tmp, so)
    lib = ctypes.CDLL(str(so))
    vp, i32, i64 = ctypes.c_void_p, ctypes.c_int32, ctypes.c_int64
    lib.pp_create.restype = vp
    lib.pp_create.argtypes = [i32, vp, vp, vp, vp, i32, i32, i64, i32]
    lib.pp_free.restype = None
    lib.pp_free.argtypes = [vp]
    lib.pp_run.restype = i64
    lib.pp_run.argtypes = [vp, i64, vp, i64, vp, ctypes.POINTER(i64)]
    lib.pp_stats.restype = None
    lib.pp_stats.argtypes = [vp, vp, vp]
    lib.pp_state.restype = i64
    lib.pp_state.argtypes = [vp, vp, i64]
    _LIB = lib
    return lib


_ERRORS = {1: "a prefix needs more passes than max_pass", 2: "empty document (length 0)",
           3: "document longer than 65535 blocks"}


class _CorePlanner:
    """ctypes wrapper of the C++ planner. Arrays passed in are kept alive by this object."""

    def __init__(self, weights, offsets, lengths, seeds: np.ndarray, W: int, buffer_tokens: int, algo: str):
        self.lib = _core()
        self.W = int(W)
        self._keep = (np.ascontiguousarray(weights, np.float64), np.ascontiguousarray(offsets, np.int64),
                      np.ascontiguousarray(lengths, np.int32), np.ascontiguousarray(seeds, np.uint64))
        self.P, self.max_pass = int(seeds.shape[0]), int(seeds.shape[1])
        w, o, L, s = self._keep
        self.h = self.lib.pp_create(self.P, w.ctypes.data, o.ctypes.data, L.ctypes.data, s.ctypes.data, self.max_pass,
                                    self.W, int(buffer_tokens), ALGOS[algo])
        if not self.h:
            raise ValueError("pp_create refused the arguments")

    def run(self, n_rows: int, cap: Optional[int] = None) -> tuple[np.ndarray, np.ndarray]:
        """The next ``n_rows`` rows: (blocks [CORE_DTYPE], nblocks uint16 [n_rows])."""
        cap = int(cap or max(4096, 48 * n_rows))
        parts_b, parts_n, left = [], [], int(n_rows)
        while left > 0:
            out = np.empty(cap, CORE_DTYPE)
            nb = np.empty(left, np.uint16)
            done = ctypes.c_int64(0)
            w = self.lib.pp_run(self.h, left, out.ctypes.data, cap, nb.ctypes.data, ctypes.byref(done))
            if w < 0:
                raise RuntimeError(f"pack plan core: {_ERRORS.get(self.stats()['error'], 'error')}")
            if done.value == 0:
                cap *= 2
                continue
            parts_b.append(out[:w])
            parts_n.append(nb[:done.value])
            left -= done.value
        if len(parts_b) == 1:
            return parts_b[0], parts_n[0]
        return np.concatenate(parts_b), np.concatenate(parts_n)

    def stats(self) -> dict[str, Any]:
        per = np.zeros((self.P, 5), np.int64)
        sc = np.zeros(12 + 64, np.int64)
        self.lib.pp_stats(self.h, per.ctypes.data, sc.ctypes.data)
        keys = ["rows", "blocks", "placed_tokens", "full_rows", "max_wait", "wait_sum", "buffer_blocks", "buffer_tokens",
                "pending_full_blocks", "error", "W", "B"]
        d = {k: int(v) for k, v in zip(keys, sc[:12])}
        d["wait_hist_log2"] = [int(x) for x in sc[12:]]
        d["per_prefix"] = per
        return d

    def state(self) -> np.ndarray:
        """Blocks pulled but not placed yet (queued full blocks, then the buffer oldest first)."""
        n = int(self.lib.pp_state(self.h, None, 0))
        out = np.zeros(n, CORE_DTYPE)
        if n:
            self.lib.pp_state(self.h, out.ctypes.data, n)
        return out

    def __del__(self):
        h = getattr(self, "h", None)
        if h:
            self.lib.pp_free(h)
            self.h = None


def _max_pass(corpus: Corpus, n_rows: int, W: int) -> int:
    tok = np.add.reduceat(corpus.lengths.astype(np.int64), corpus.offsets[:-1]) if corpus.lengths.size else np.zeros(0)
    tok = np.where(np.diff(corpus.offsets) > 0, tok, 0)
    need = corpus.weights * float(n_rows) * W
    passes = np.where(tok > 0, need / np.maximum(tok, 1), 0.0)
    return int(math.ceil(float(passes.max()) if passes.size else 0.0)) + 2


def _seed_table(seed: int, keys: Sequence[str], max_pass: int) -> np.ndarray:
    t = np.empty((len(keys), max_pass), np.uint64)
    for i, k in enumerate(keys):
        for p in range(max_pass):
            t[i, p] = pass_seed(seed, k, p)
    return t


def _blocks_per_prefix(corpus: Corpus, W: int) -> np.ndarray:
    K = (corpus.lengths.astype(np.int64) + W - 1) // W
    b = np.add.reduceat(K, corpus.offsets[:-1]) if K.size else np.zeros(corpus.n_prefix, np.int64)
    return np.where(np.diff(corpus.offsets) > 0, b, 0)


def _planner(corpus: Corpus, n_rows: int, seed: int, W: int, buffer_tokens: int, algo: str) -> _CorePlanner:
    if corpus.lengths.size and (int(corpus.lengths.min()) <= 0 or int(corpus.lengths.max()) > 65535 * W):
        raise ValueError("documents must have 1 .. 65535 x W tokens (k is uint16)")
    mp = _max_pass(corpus, n_rows, W)
    return _CorePlanner(corpus.weights, corpus.offsets, corpus.lengths, _seed_table(seed, corpus.keys, mp), W,
                        buffer_tokens, algo)


# ----------------------------------------------------------------------------------------------------------------------
# reference implementation (tests): the same algorithm in plain Python
# ----------------------------------------------------------------------------------------------------------------------

def _splitmix(st: int) -> tuple[int, int]:
    st = (st + 0x9E3779B97F4A7C15) & _M64
    z = st
    z = ((z ^ (z >> 30)) * 0xBF58476D1CE4E5B9) & _M64
    z = ((z ^ (z >> 27)) * 0x94D049BB133111EB) & _M64
    return st, z ^ (z >> 31)


def _rotl(x: int, k: int) -> int:
    return ((x << k) | (x >> (64 - k))) & _M64


class _RefRng:
    def __init__(self, seed: int):
        st, self.s = seed & _M64, []
        for _ in range(4):
            st, z = _splitmix(st)
            self.s.append(z)

    def next(self) -> int:
        s0, s1, s2, s3 = self.s
        r = (_rotl((s1 * 5) & _M64, 7) * 9) & _M64
        t = (s1 << 17) & _M64
        s2 ^= s0
        s3 ^= s1
        s1 ^= s2
        s0 ^= s3
        s2 ^= t
        s3 = _rotl(s3, 45)
        self.s = [s0, s1, s2, s3]
        return r

    def bounded(self, n: int) -> int:
        x = self.next()
        m = x * n
        lo = m & _M64
        if lo < n:
            t = ((1 << 64) - n) % n
            while lo < t:
                x = self.next()
                m = x * n
                lo = m & _M64
        return m >> 64


def _ref_perm(n: int, seed: int) -> list[int]:
    rng, p = _RefRng(seed), list(range(n))
    for j in range(n - 1, 0, -1):
        r = rng.bounded(j + 1)
        p[j], p[r] = p[r], p[j]
    return p


class _RefPacker:
    """Buffer + row packing of the core, fed by ``pull() -> [(doc, prefix, k, len, flags), ...]`` (one document)."""

    def __init__(self, W: int, B: int, algo: str, pull):
        self.W, self.B, self.algo, self.pull = W, B, algo, pull
        self.pending: list = []
        self.buf: list = []      # [seq, block, taken]
        self.seq = 0
        self.buf_tokens = 0
        self.rows = 0

    def _add(self, blocks) -> None:
        for b in blocks:
            if b[3] == self.W:
                self.pending.append(b)
            else:
                self.buf.append([self.seq, b, False])
                self.seq += 1
                self.buf_tokens += b[3]

    def next_row(self) -> list:
        while True:
            if self.pending:
                self.rows += 1
                return [self.pending.pop(0)]
            if self.buf_tokens < self.B:
                self._add(self.pull())
                continue
            rem, row = self.W, []
            if self.algo == "first_fit":
                for e in self.buf:
                    if e[1][3] <= rem:
                        e[2] = True
                        row.append(e[1])
                        rem -= e[1][3]
            else:
                head = self.buf[0]
                head[2] = True
                row.append(head[1])
                rem -= head[1][3]
                while True:
                    best = None
                    for e in self.buf:
                        if not e[2] and e[1][3] <= rem and (best is None or e[1][3] > best[1][3]):
                            best = e
                    if best is None:
                        break
                    best[2] = True
                    row.append(best[1])
                    rem -= best[1][3]
            self.buf_tokens -= sum(b[3] for b in row)
            self.buf = [e for e in self.buf if not e[2]]
            self.rows += 1
            return row

    def state(self) -> list:
        return list(self.pending) + [e[1] for e in self.buf if not e[2]]


class _RefPlanner:
    """Plain-Python twin of the C++ planner (tests only: slow)."""

    def __init__(self, weights, doc_lengths: Sequence[Sequence[int]], keys: Sequence[str], seed: int, W: int, B: int,
                 algo: str):
        self.w = [float(x) for x in weights]
        self.L = [list(map(int, x)) for x in doc_lengths]
        self.keys, self.seed, self.W = list(keys), int(seed), int(W)
        P = len(self.L)
        self.boff = []
        for Ls in self.L:
            off = [0]
            for L in Ls:
                off.append(off[-1] + (L + self.W - 1) // self.W)
            self.boff.append(off)
        self.perm: list = [None] * P
        self.pos, self.pas, self.pulled = [0] * P, [-1] * P, [0] * P
        import bisect
        import heapq
        self._hq, self._bisect = heapq, bisect
        self.heap: list = []
        for i in range(P):
            if self.w[i] > 0 and self.L[i]:
                self._ensure(i)
                heapq.heappush(self.heap, (float(self._block(i, self.perm[i][0])[3]) / self.w[i], i))
        self.packer = _RefPacker(self.W, int(B), algo, self._pull)

    def _block(self, i: int, b: int) -> tuple:
        d = self._bisect.bisect_right(self.boff[i], b) - 1
        k = b - self.boff[i][d]
        K = self.boff[i][d + 1] - self.boff[i][d]
        ln = self.W if k < K - 1 else self.L[i][d] - (K - 1) * self.W
        return (d, i, k, ln, (FLAG_LAST if k == K - 1 else 0) | (FLAG_FULL if ln == self.W else 0))

    def _ensure(self, i: int) -> None:
        if self.pas[i] >= 0 and self.pos[i] < self.boff[i][-1]:
            return
        self.pas[i] += 1
        self.perm[i] = _ref_perm(self.boff[i][-1], pass_seed(self.seed, self.keys[i], self.pas[i]))
        self.pos[i] = 0

    def _pull(self) -> list:
        _, i = self._hq.heappop(self.heap)
        self._ensure(i)
        blk = self._block(i, self.perm[i][self.pos[i]])
        self.pos[i] += 1
        self.pulled[i] += blk[3]
        self._ensure(i)
        nxt = self._block(i, self.perm[i][self.pos[i]])[3]
        self._hq.heappush(self.heap, (float(self.pulled[i] + nxt) / self.w[i], i))
        return [blk]

    @staticmethod
    def _arr(flat: list) -> np.ndarray:
        out = np.zeros(len(flat), CORE_DTYPE)
        if flat:
            a = np.array(flat, dtype=np.int64)
            out["doc"], out["cache_doc"], out["prefix"], out["k"], out["len"], out["flags"] = a[:, 0], a[:, 0], a[:, 1], a[:, 2], a[:, 3], a[:, 4]
        return out

    def run(self, n_rows: int) -> tuple[np.ndarray, np.ndarray]:
        rows = [self.packer.next_row() for _ in range(n_rows)]
        return self._arr([b for r in rows for b in r]), np.array([len(r) for r in rows], np.uint16)

    def state(self) -> np.ndarray:
        return self._arr(self.packer.state())


# ----------------------------------------------------------------------------------------------------------------------
# plan
# ----------------------------------------------------------------------------------------------------------------------

def _shard_name(lo: int, hi: int, width: int) -> str:
    return f"rows_{lo:0{width}d}-{hi - 1:0{width}d}"


def _row_stats(blocks: np.ndarray, nblocks: np.ndarray, W: int) -> dict[str, Any]:
    tok = int(blocks["len"].astype(np.int64).sum())
    n = int(len(nblocks))
    return {"rows": n, "blocks": int(len(blocks)), "tokens": tok, "pad_tokens": n * W - tok,
            "pad_fraction": (n * W - tok) / (n * W) if n else 0.0,
            "full_block_rows": int(((nblocks == 1) & (np.add.reduceat(blocks["len"].astype(np.int64), np.r_[0, np.cumsum(nblocks[:-1], dtype=np.int64)]) == W)).sum()) if n else 0,
            "blocks_per_row_max": int(nblocks.max()) if n else 0}


def _pointers(corpus: Corpus) -> np.ndarray:
    """data.bin byte pointers of every document (concatenated like corpus.lengths)."""
    ps = [np.asarray(read_idx(p + ".idx")[2], np.int64) for p in corpus.paths]
    return np.concatenate(ps) if ps else np.zeros(0, np.int64)


def _with_addresses(core: np.ndarray, maps: dict, corpus: Corpus, ptr_all: np.ndarray, lay: Optional[dict],
                    W: int) -> np.ndarray:
    """CORE_DTYPE blocks -> BLOCK_DTYPE: cache_doc renumbering, token address, teacher address (refuses blocks whose
    document the teacher cache lacks or holds with a row count other than L - 1)."""
    b = np.empty(len(core), BLOCK_DTYPE)
    for f in CORE_DTYPE.names:
        b[f] = core[f]
    pid = core["prefix"].astype(np.int64)
    doc = core["doc"].astype(np.int64)
    k = core["k"].astype(np.int64)
    for i, m in maps.items():
        sel = pid == i
        if sel.any():
            b["cache_doc"][sel] = m[doc[sel]]
    g = corpus.offsets[pid] + doc
    b["tok"] = ptr_all[g] // 4 + k * W
    if lay is None:
        b["tc_unit"] = NO_TEACHER
        b["tc_row"] = NO_TEACHER
        return b
    gc = lay["offsets"][pid] + b["cache_doc"].astype(np.int64)
    u = lay["unit"][gc]
    if (u == NO_TEACHER).any():
        raise ValueError(f"{int((u == NO_TEACHER).sum())} blocks: document missing from the teacher cache {lay['root']}")
    if (lay["n_rows"][gc] != corpus.lengths[g].astype(np.int64) - 1).any():
        raise ValueError(f"teacher cache {lay['root']}: row count != document length - 1")
    b["tc_unit"] = u
    b["tc_row"] = lay["row_start"][gc] + k * W
    return b


def plan(blend: str, out: Optional[str], n_rows: int, seed: int, algo: str, buffer_tokens: int, W: int = W_DEFAULT,
         rows_per_shard: int = ROWS_PER_SHARD, cache_corpus: Optional[str] = None, split: str = "train",
         training: Optional[dict] = None, dry_run: bool = False, teacher_roots: Sequence[str] = (),
         log=print) -> dict[str, Any]:
    """Compute the plan and write it to ``out`` (``dry_run``: statistics only, nothing written). ``teacher_roots``:
    teacher caches over ``cache_corpus``; the first one's units / rows become the blocks' tc_unit / tc_row, every
    further root must have the identical layout (same units, byte-identical docs.idx)."""
    t0 = time.time()
    if algo not in ALGOS:
        raise ValueError(f"algo must be one of {sorted(ALGOS)}")
    if buffer_tokens < W:
        raise ValueError("buffer_tokens must be >= W")
    corpus = load_corpus(blend, split)
    log(f"[pack_plan] {corpus.n_prefix} prefixes, {len(corpus.lengths):,} documents, "
        f"{int(corpus.lengths.astype(np.int64).sum()):,} tokens ({time.time() - t0:.0f}s)")
    maps: dict[int, np.ndarray] = {}
    cache_paths = list(corpus.paths)
    if cache_corpus:
        for i, (p, k) in enumerate(zip(corpus.paths, corpus.keys)):
            cache_paths[i] = os.path.join(cache_corpus.rstrip("/"), k, os.path.basename(p))
            m = cache_doc_map(p, cache_paths[i])
            if m is not None:
                maps[i] = m
        log(f"[pack_plan] cache corpus {cache_corpus}: {len(maps)} prefixes renumbered")
    lay = None
    if teacher_roots and not dry_run:
        lay = teacher_layout(teacher_roots[0], cache_paths)
        if lay["problems"]:
            raise ValueError(f"teacher cache {teacher_roots[0]}: {lay['problems'][:3]}")
        for r in teacher_roots[1:]:
            other = teacher_layout(r, cache_paths)
            if other["problems"] or other["units"] != lay["units"] or other["layout_sha256"] != lay["layout_sha256"]:
                raise ValueError(f"teacher cache {r}: layout differs from {teacher_roots[0]}")
        log(f"[pack_plan] teacher layout: {len(lay['units'])} units, sha256 {lay['layout_sha256'][:16]}, "
            f"identical in {len(teacher_roots)} roots ({time.time() - t0:.0f}s)")
    ptr_all = None if dry_run else _pointers(corpus)
    build = None
    if not dry_run:
        if not out:
            raise ValueError("out is required unless dry_run")
        out = str(out).rstrip("/")
        if os.path.exists(out):
            raise FileExistsError(f"{out} exists")
        build = out + ".building"
        if os.path.exists(build):
            shutil.rmtree(build)
        os.makedirs(build)
    pl = _planner(corpus, n_rows, seed, W, buffer_tokens, algo)
    width = max(7, len(str(max(n_rows - 1, 0))))
    shards, agg = [], {"rows": 0, "blocks": 0, "tokens": 0, "pad_tokens": 0, "full_block_rows": 0, "blocks_per_row_max": 0}
    nb_hist = np.zeros(65536, np.int64)
    for lo in range(0, n_rows, rows_per_shard):
        hi = min(n_rows, lo + rows_per_shard)
        core, nb = pl.run(hi - lo)
        blocks = core if dry_run else _with_addresses(core, maps, corpus, ptr_all, lay, W)
        del core
        st = _row_stats(blocks, nb, W)
        nb_hist += np.bincount(nb, minlength=65536)[:65536]
        for k in agg:
            agg[k] = max(agg[k], st[k]) if k == "blocks_per_row_max" else agg[k] + st[k]
        rec = {"name": _shard_name(lo, hi, width), "row_lo": lo, "row_hi": hi, **st}
        if build:
            for suffix, arr in (("blocks", blocks), ("nblocks", nb)):
                p = os.path.join(build, f"{rec['name']}.{suffix}.npy")
                np.save(p, arr)
                rec[f"{suffix}_sha256"] = sha_file(p)
                rec[f"{suffix}_bytes"] = os.path.getsize(p)
        shards.append(rec)
        log(f"[pack_plan] rows {lo:,}-{hi - 1:,}: {st['blocks']:,} blocks, pad {st['pad_fraction']:.4%} "
            f"({time.time() - t0:.0f}s)")
    s = pl.stats()
    per = s.pop("per_prefix")
    est = pl.state()
    end_state = {k: s[k] for k in ("buffer_blocks", "buffer_tokens", "pending_full_blocks")}
    end_state["blocks_prefix_doc_k_len_flags"] = np.stack(
        [est[f].astype(np.int64) for f in ("prefix", "doc", "k", "len", "flags")], axis=1).tolist() if len(est) else []
    tot = corpus.lengths.astype(np.int64)
    tok_prefix = np.add.reduceat(tot, corpus.offsets[:-1]) if tot.size else np.zeros(corpus.n_prefix, np.int64)
    tok_prefix = np.where(np.diff(corpus.offsets) > 0, tok_prefix, 0)
    nblk = _blocks_per_prefix(corpus, W)
    act = (corpus.weights > 0) & (nblk > 0)
    placed = per[:, 2].astype(np.float64)
    share = placed / max(placed.sum(), 1.0)
    big = corpus.weights >= 1e-4
    rel = np.abs(share - corpus.weights)[big] / corpus.weights[big] if big.any() else np.zeros(0)
    stats = {**agg, "pad_fraction": agg["pad_tokens"] / (agg["rows"] * W) if agg["rows"] else 0.0,
             "blocks_per_row_mean": agg["blocks"] / agg["rows"] if agg["rows"] else 0.0,
             "blocks_per_row_p50_p99": [int(np.searchsorted(np.cumsum(nb_hist), q * agg["rows"])) for q in (0.5, 0.99)],
             "max_wait_rows": s["max_wait"], "mean_wait_rows": s["wait_sum"] / max(s["blocks"], 1),
             "wait_hist_log2": s["wait_hist_log2"], "end_state": end_state,
             "blend_share_max_abs_dev": float(np.abs(share - corpus.weights).max()),
             "blend_share_max_rel_dev_w_ge_1e-4": float(rel.max()) if rel.size else 0.0,
             "passes": {"min": float((per[:, 0] / np.maximum(nblk, 1))[act].min()) if act.any() else 0.0,
                        "max": float((per[:, 0] / np.maximum(nblk, 1))[act].max()) if act.any() else 0.0},
             "draw_unit": "block",
             "seconds": round(time.time() - t0, 1)}
    if dry_run:
        log(json.dumps({k: (v if k != "end_state" else {a: b for a, b in v.items() if not a.startswith("blocks")})
                        for k, v in stats.items() if k != "wait_hist_log2"}, indent=1))
        return {"stats": stats, "shards": shards}
    prefixes = []
    for i in range(corpus.n_prefix):
        n = corpus.n_docs(i)
        prefixes.append({"id": i, "key": corpus.keys[i], "path": corpus.paths[i], "weight": float(corpus.weights[i]),
                         "n_docs": n, "n_blocks": int(nblk[i]), "tokens": int(tok_prefix[i]),
                         "cache_path": cache_paths[i], "cache_dir_key": cache_prefix_key(cache_paths[i]),
                         "cache_renumbered": i in maps, "blocks_pulled": int(per[i, 0]),
                         "passes": per[i, 0] / nblk[i] if nblk[i] else 0.0,
                         "tokens_placed": int(per[i, 2]), "share_placed": float(share[i])})
    json.dump(prefixes, open(os.path.join(build, "prefixes.json"), "w"), indent=1)
    teacher = None
    if lay is not None:
        json.dump({"roots": list(teacher_roots), "layout_sha256": lay["layout_sha256"], "units": lay["units"]},
                  open(os.path.join(build, "teacher_units.json"), "w"), indent=1)
        teacher = {"roots": list(teacher_roots), "layout_sha256": lay["layout_sha256"], "units": len(lay["units"]),
                   "units_file": "teacher_units.json",
                   "rows_of_block": "[tc_row, tc_row + len - (flags & 1)) of every row file in <root>/units[tc_unit]"}
    manifest = {
        "format": FORMAT, "created_at": _now(), "code": _code_info(),
        "inputs": {"blend": corpus.blend, "blend_sha256": corpus.blend_sha256, "split": split,
                   "prefixes": corpus.n_prefix, "n_docs": int(len(corpus.lengths)), "tokens": int(tot.sum()),
                   "cache_corpus": cache_corpus, "cache_prefixes_renumbered": [corpus.keys[i] for i in sorted(maps)]},
        "params": {"W": W, "n_rows": n_rows, "rows_per_shard": rows_per_shard, "seed": seed, "algo": algo,
                   "buffer_tokens": buffer_tokens,
                   "seed_rule": "pass permutation seed = sha256('dpl.pack_plan_32k|seed|prefix_key|pass')[:8] little-endian",
                   "draw_unit": "block: each pass is a random permutation of all blocks of the prefix",
                   "interleave": "token-weighted fair queueing: min (tokens pulled + next block length) / weight",
                   "full_blocks": "blocks of W tokens are rows of their own, in arrival order (not buffered)"},
        "training": training or {},
        "teacher": teacher,
        "row_rule": "row i = the i-th training sample consumed (Megatron consumed_samples order)",
        "block_dtype": {n: str(BLOCK_DTYPE.fields[n][0]) for n in BLOCK_DTYPE.names},
        "read": {"tokens": "int32 tokens [tok, tok + len) of prefixes[prefix].path + '.bin'",
                 "teacher": "rows [tc_row, tc_row + len - (flags & 1)) of <teacher root>/units[tc_unit]/<row file>",
                 "row_layout": "blocks at offsets 0, len_0, len_0 + len_1, ...; padding fills [sum len, W)"},
        "flags": {"1": "last block of the document (ends with EOD)", "2": "len == W"},
        "shards": shards, "stats": stats}
    json.dump(manifest, open(os.path.join(build, "manifest.json"), "w"), indent=1)
    os.rename(build, out)
    log(f"[pack_plan] wrote {out} ({time.time() - t0:.0f}s)")
    return manifest


# ----------------------------------------------------------------------------------------------------------------------
# reader
# ----------------------------------------------------------------------------------------------------------------------

class PackPlan:
    """Read a plan. ``row(i)`` = the blocks of row i (BLOCK_DTYPE, in row order); ``segments(i)`` adds each block's
    offset in the row and the padding; ``tokens(b)`` / ``teacher_rows(b)`` resolve a block's addresses (no index
    lookups: the addresses are in the records). Shards are memory-mapped on first use."""

    def __init__(self, root: str | os.PathLike):
        self.root = Path(root)
        self.manifest = json.load(open(self.root / "manifest.json"))
        self.format = self.manifest.get("format")
        if self.format not in (FORMAT, FORMAT_2):
            raise ValueError(f"{root}: format {self.format!r} is neither {FORMAT!r} nor {FORMAT_2!r}")
        raw = json.load(open(self.root / "prefixes.json"))
        if self.format == FORMAT_2:
            # prefixes[i] = prefix i with its paths resolved (parse_prefixes_v2); the statistics and the plan's details
            # are files of their own; the teacher units come from every prefix's tc.unit_lo / tc.parts
            self.prefixes = parse_prefixes_v2(raw)
            ps, md = self.root / "prefixes_stats.json", self.root / "manifest_details.json"
            st = json.load(open(ps)) if ps.exists() else {}
            self.prefix_stats = [st.get(str(i), {}) for i in range(len(self.prefixes))]
            self.details = json.load(open(md)) if md.exists() else {}
            n_units = max([p["tc_unit_lo"] + len(p["tc_parts"]) for p in self.prefixes if p["tc_path"]], default=0)
            self.teacher_units: list = [None] * n_units
            for p in self.prefixes:
                if p["tc_path"]:
                    name = os.path.basename(p["tc_path"].rstrip("/"))
                    for j, part in enumerate(p["tc_parts"]):
                        self.teacher_units[p["tc_unit_lo"] + j] = f"{name}/{part}" if part else name
        else:
            self.prefixes = raw
            self.prefix_stats = raw
            self.details = self.manifest
            tu = self.root / "teacher_units.json"
            self.teacher_units = json.load(open(tu))["units"] if tu.exists() else []
        self.W = int(self.manifest["params"]["W"])
        self.n_rows = int(self.manifest["params"]["n_rows"])
        self.rows_per_shard = int(self.manifest["params"]["rows_per_shard"])
        self._shards: dict[int, tuple[np.ndarray, np.ndarray]] = {}
        self._bins: dict[int, np.ndarray] = {}

    def __len__(self) -> int:
        return self.n_rows

    def _shard(self, s: int) -> tuple[np.ndarray, np.ndarray]:
        if s not in self._shards:
            rec = self.manifest["shards"][s]
            blocks = np.load(self.root / f"{rec['name']}.blocks.npy", mmap_mode="r")
            nb = np.load(self.root / f"{rec['name']}.nblocks.npy")
            start = np.zeros(len(nb) + 1, np.int64)
            np.cumsum(nb, out=start[1:])
            self._shards[s] = (blocks, start)
        return self._shards[s]

    def row(self, i: int) -> np.ndarray:
        if not 0 <= i < self.n_rows:
            raise IndexError(i)
        blocks, start = self._shard(i // self.rows_per_shard)
        r = i % self.rows_per_shard
        return np.asarray(blocks[start[r]:start[r + 1]])

    def segments(self, i: int) -> dict[str, Any]:
        b = self.row(i)
        off = np.zeros(len(b) + 1, np.int64)
        np.cumsum(b["len"], out=off[1:])
        return {"blocks": b, "start": off[:-1], "end": off[1:], "pad": self.W - int(off[-1])}

    def token_file(self, prefix: int) -> np.ndarray:
        if prefix not in self._bins:
            p = self.prefixes[prefix]
            self._bins[prefix] = np.memmap(p["tk_path"] if self.format == FORMAT_2 else p["path"] + ".bin", np.int32, "r")
        return self._bins[prefix]

    def tokens(self, b, label: bool = False) -> np.ndarray:
        """int32 tokens of block ``b``; ``label=True`` appends the token after the block when the document goes on
        (the label of the block's last position), i.e. len + 1 tokens unless flags & FLAG_LAST."""
        n = int(b["len"]) + (1 if label and not int(b["flags"]) & FLAG_LAST else 0)
        t = int(b["tok"])
        return np.asarray(self.token_file(int(b["prefix"]))[t:t + n])

    def teacher_rows(self, b) -> tuple[str, int, int]:
        """(unit directory relative to a teacher root, first row, end row) of block ``b``: row tc_row + j predicts
        token tok + j + 1; the document's EOD (last block's last position) has no row."""
        if int(b["tc_unit"]) == NO_TEACHER:
            raise ValueError("plan built without a teacher cache")
        r = int(b["tc_row"])
        return self.teacher_units[int(b["tc_unit"])], r, r + int(b["len"]) - (int(b["flags"]) & FLAG_LAST)

    def teacher_dir(self, b) -> str:
        """Format /2: the directory of block ``b``'s teacher rows = its prefix's tc.path / parts[tc_unit - unit_lo] (the
        way the dataloader finds it); a tc_unit outside the prefix's units is an error."""
        if self.format != FORMAT_2:
            raise ValueError("teacher_dir needs a format /2 plan (a /1 plan names units relative to a teacher root)")
        if int(b["tc_unit"]) == NO_TEACHER:
            raise ValueError("plan built without a teacher cache")
        p = self.prefixes[int(b["prefix"])]
        j = int(b["tc_unit"]) - p["tc_unit_lo"]
        if not (p["tc_path"] and 0 <= j < len(p["tc_parts"])):
            raise ValueError(f"tc_unit {int(b['tc_unit'])} is not a unit of prefix {int(b['prefix'])}")
        return f"{p['tc_path']}/{p['tc_parts'][j]}" if p["tc_parts"][j] else p["tc_path"]

    def describe(self, i: int) -> str:
        sg = self.segments(i)
        parts = [f"row {i}"]
        for b, a, e in zip(sg["blocks"], sg["start"], sg["end"]):
            c = "" if b["cache_doc"] == b["doc"] else f" (cache {int(b['cache_doc'])})"
            tc = "" if int(b["tc_unit"]) == NO_TEACHER else f" tc {self.teacher_units[int(b['tc_unit'])]}@{int(b['tc_row'])}"
            parts.append(f"[{int(a)}:{int(e)}) p{int(b['prefix']):04d} {self.prefixes[int(b['prefix'])]['key']} "
                         f"doc {int(b['doc'])}{c} k{int(b['k'])}{' EOD' if b['flags'] & FLAG_LAST else ''} "
                         f"tok@{int(b['tok'])}{tc}")
        if sg["pad"]:
            parts.append(f"[{self.W - sg['pad']}:{self.W}) pad")
        return " | ".join(parts) + " |"


def dump_rows(root: str, lo: int, hi: int) -> list[str]:
    p = PackPlan(root)
    return [p.describe(i) for i in range(lo, min(hi, len(p)))]


# ----------------------------------------------------------------------------------------------------------------------
# verify
# ----------------------------------------------------------------------------------------------------------------------

def verify(root: str, teacher_roots: Sequence[str] = (), e2e_rows: int = 64, regen_rows: int = 0,
           log=print) -> dict[str, Any]:
    """Independent checks of a plan directory (design doc, section 8); returns {"problems": [...], ...}.
    ``teacher_roots``: extra teacher caches to check besides the ones in manifest.teacher."""
    t0 = time.time()
    root = str(root).rstrip("/")
    man = json.load(open(os.path.join(root, "manifest.json")))
    pre = json.load(open(os.path.join(root, "prefixes.json")))
    W, n_rows = int(man["params"]["W"]), int(man["params"]["n_rows"])
    problems: list[str] = []

    def bad(msg: str) -> None:
        problems.append(msg)
        log(f"[verify] PROBLEM {msg}")

    corpus = load_corpus(man["inputs"]["blend"], man["inputs"]["split"])
    if corpus.blend_sha256 != man["inputs"]["blend_sha256"]:
        bad("blend.json changed since planning")
    P = corpus.n_prefix
    if [p["path"] for p in pre] != corpus.paths or [p["n_docs"] for p in pre] != [corpus.n_docs(i) for i in range(P)]:
        bad("prefixes.json does not match the corpus (paths or document counts)")
    nd = np.diff(corpus.offsets)
    maps = {}
    for i, p in enumerate(pre):
        if p["cache_path"] != p["path"]:
            m = cache_doc_map(p["path"], p["cache_path"])
            if (m is not None) != bool(p["cache_renumbered"]):
                bad(f"{p['key']}: cache renumbering differs from prefixes.json")
            if m is not None:
                maps[i] = m
    ptr_all = _pointers(corpus)
    # teacher layout, rebuilt from the cache's docs.idx files
    tman = man.get("teacher") or {}
    roots = list(dict.fromkeys(list(tman.get("roots", [])) + list(teacher_roots)))
    lay = None
    if tman:
        tu = json.load(open(os.path.join(root, "teacher_units.json")))
        lay = teacher_layout(tman["roots"][0], [p["cache_path"] for p in pre])
        for q in lay["problems"]:
            bad(f"teacher layout: {q}")
        if lay["units"] != tu["units"] or lay["layout_sha256"] != tman["layout_sha256"]:
            bad(f"teacher cache {tman['roots'][0]}: layout differs from teacher_units.json / the manifest")
        log(f"[verify] teacher layout rebuilt: {len(lay['units'])} units ({time.time() - t0:.0f}s)")
    for r in roots:
        if not tman or r == tman["roots"][0]:
            continue
        other = teacher_layout(r, [p["cache_path"] for p in pre])
        if other["layout_sha256"] != tman["layout_sha256"]:
            bad(f"teacher cache {r}: layout differs from the plan's (its tc_unit / tc_row do not apply)")
    # draws per block: block b of the corpus = bstart[global doc] + k
    Kall = (corpus.lengths.astype(np.int64) + W - 1) // W
    bstart = np.zeros(len(Kall) + 1, np.int64)
    np.cumsum(Kall, out=bstart[1:])
    total_blocks = int(bstart[-1])
    c_blk = np.zeros(total_blocks, np.int32)
    tok_prefix = np.zeros(P, np.float64)
    rows_seen = 0
    sample_rows = sorted(set(np.linspace(0, n_rows - 1, max(e2e_rows, 2)).astype(np.int64).tolist())) if e2e_rows else []
    e2e_blocks: list = []
    for rec in man["shards"]:
        for suffix in ("blocks", "nblocks"):
            p = os.path.join(root, f"{rec['name']}.{suffix}.npy")
            if sha_file(p) != rec[f"{suffix}_sha256"]:
                bad(f"{rec['name']}.{suffix}.npy: sha256 differs from the manifest")
        blocks = np.load(os.path.join(root, f"{rec['name']}.blocks.npy"), mmap_mode="r")
        nb = np.load(os.path.join(root, f"{rec['name']}.nblocks.npy"))
        if blocks.dtype != BLOCK_DTYPE:
            bad(f"{rec['name']}: block dtype {blocks.dtype}")
            continue
        if len(nb) != rec["row_hi"] - rec["row_lo"] or rec["row_lo"] != rows_seen:
            bad(f"{rec['name']}: row range does not continue the previous shard")
        rows_seen = rec["row_hi"]
        if int(nb.astype(np.int64).sum()) != len(blocks) or (nb == 0).any():
            bad(f"{rec['name']}: nblocks inconsistent with the block count (or empty rows)")
            continue
        start = np.zeros(len(nb) + 1, np.int64)
        np.cumsum(nb, out=start[1:])
        pid = np.asarray(blocks["prefix"]).astype(np.int64)
        doc = np.asarray(blocks["doc"]).astype(np.int64)
        k = np.asarray(blocks["k"]).astype(np.int64)
        ln = np.asarray(blocks["len"]).astype(np.int64)
        fl = np.asarray(blocks["flags"]).astype(np.int64)
        cd = np.asarray(blocks["cache_doc"]).astype(np.int64)
        if (pid >= P).any() or (doc >= nd[np.minimum(pid, P - 1)]).any():
            bad(f"{rec['name']}: prefix or document number out of range")
            continue
        row_tok = np.add.reduceat(ln, start[:-1])
        if (row_tok > W).any():
            bad(f"{rec['name']}: {int((row_tok > W).sum())} rows longer than W")
        if int(row_tok.sum()) != rec["tokens"]:
            bad(f"{rec['name']}: token count differs from the manifest")
        g = corpus.offsets[pid] + doc
        L = corpus.lengths[g].astype(np.int64)
        K = (L + W - 1) // W
        exp_len = np.where(k < K - 1, W, L - (K - 1) * W)
        exp_fl = np.where(k == K - 1, FLAG_LAST, 0) | np.where(exp_len == W, FLAG_FULL, 0)
        if (k >= K).any() or (ln != exp_len).any() or (fl != exp_fl).any():
            bad(f"{rec['name']}: {int(((k >= K) | (ln != exp_len) | (fl != exp_fl)).sum())} blocks disagree with the "
                "document lengths (k, len or flags)")
        ident = np.ones(len(blocks), bool)
        for i, m in maps.items():
            sel = pid == i
            ident[sel] = False
            if sel.any() and (cd[sel] != m[doc[sel]]).any():
                bad(f"{rec['name']}: cache_doc wrong in {pre[i]['key']}")
        if (cd[ident] != doc[ident]).any():
            bad(f"{rec['name']}: cache_doc != doc in prefixes whose cache corpus uses the same idx")
        tok = np.asarray(blocks["tok"]).astype(np.int64)
        if (tok != ptr_all[g] // 4 + k * W).any():
            bad(f"{rec['name']}: {int((tok != ptr_all[g] // 4 + k * W).sum())} blocks with a wrong token address")
        tcu = np.asarray(blocks["tc_unit"]).astype(np.int64)
        tcr = np.asarray(blocks["tc_row"]).astype(np.int64)
        if lay is None:
            if (tcu != NO_TEACHER).any() or (tcr != NO_TEACHER).any():
                bad(f"{rec['name']}: teacher addresses in a plan without a teacher cache")
        else:
            gc = lay["offsets"][pid] + cd
            u = lay["unit"][gc].astype(np.int64)
            if (u == NO_TEACHER).any():
                bad(f"{rec['name']}: {int((u == NO_TEACHER).sum())} blocks whose document the teacher cache lacks")
            if (lay["n_rows"][gc] != L - 1).any():
                bad(f"{rec['name']}: teacher row count != document length - 1")
            if (tcu != u).any() or (tcr != lay["row_start"][gc] + k * W).any():
                bad(f"{rec['name']}: {int(((tcu != u) | (tcr != lay['row_start'][gc] + k * W)).sum())} blocks with a "
                    "wrong teacher address")
        c_blk += np.bincount(bstart[g] + np.minimum(k, K - 1), minlength=total_blocks).astype(np.int32)
        tok_prefix += np.bincount(pid, weights=ln, minlength=P)
        for r in sample_rows:
            if rec["row_lo"] <= r < rec["row_hi"]:
                a, b = start[r - rec["row_lo"]], start[r - rec["row_lo"] + 1]
                e2e_blocks += [np.asarray(blocks[j]) for j in range(a, b)]
        log(f"[verify] {rec['name']} checked ({time.time() - t0:.0f}s)")
    if rows_seen != n_rows:
        bad(f"shards cover {rows_seen} rows, manifest says {n_rows}")
    # blocks pulled but not placed when the plan stopped (recorded in the manifest) complete the draws
    end = man["stats"]["end_state"]
    eb = np.array(end["blocks_prefix_doc_k_len_flags"], dtype=np.int64).reshape(-1, 5)
    if len(eb) != end["buffer_blocks"] + end["pending_full_blocks"]:
        bad("end_state block list does not match its counts")
    pulled_prefix = tok_prefix.copy()
    if len(eb):
        ge = corpus.offsets[eb[:, 0]] + eb[:, 1]
        Le = corpus.lengths[ge].astype(np.int64)
        Ke = (Le + W - 1) // W
        if (eb[:, 2] >= Ke).any() or (eb[:, 3] != np.where(eb[:, 2] < Ke - 1, W, Le - (Ke - 1) * W)).any():
            bad("end_state blocks disagree with the document lengths")
        np.add.at(c_blk, bstart[ge] + np.minimum(eb[:, 2], Ke - 1), 1)
        pulled_prefix += np.bincount(eb[:, 0], weights=eb[:, 3], minlength=P)
    # every pass is a permutation of the prefix's blocks: per prefix the draw counts of its blocks differ by <= 1
    spread_bad = []
    for i in range(P):
        a, b = bstart[corpus.offsets[i]], bstart[corpus.offsets[i + 1]]
        if b > a and int(c_blk[a:b].max()) - int(c_blk[a:b].min()) > 1:
            spread_bad.append(pre[i]["key"])
    if spread_bad:
        bad(f"{len(spread_bad)} prefixes draw some blocks twice more than others (first: {spread_bad[0]})")
    # fair-queueing invariant on pulled tokens u_i: with v the last key served,
    # u_i / w_i <= v <= (u_i + next block length) / w_i for every prefix, next block length <= min(W, longest document)
    w = corpus.weights
    act = w > 0
    maxblk = np.array([min(W, int(corpus.doc_lengths(i).max())) if corpus.n_docs(i) else 0 for i in range(P)], np.float64)
    lo_v = float((pulled_prefix[act] / w[act]).max())
    hi_v = float(((pulled_prefix[act] + maxblk[act]) / w[act]).min())
    if lo_v > hi_v * (1 + 1e-9):
        bad(f"blend: fair-queueing invariant violated (max u/w {lo_v:.6g} > min (u + block)/w {hi_v:.6g})")
    total = tok_prefix.sum()
    summary = {"rows": rows_seen, "blocks": int(c_blk.sum()) - len(eb), "tokens": int(total),
               "pad_fraction": 1 - total / (rows_seen * W) if rows_seen else 0.0,
               "blend_max_abs_dev_tokens": float(np.abs(tok_prefix - w * total).max()) if P else 0.0,
               "blend_fq_bounds": [lo_v, hi_v], "max_draws_per_block": int(c_blk.max()) if c_blk.size else 0}
    # end to end, through the plan's own addresses: the teacher's recorded next token == the corpus' next token
    if e2e_blocks:
        reader = PackPlan(root)
        for troot in (roots if tman else []):
            checked = mismatch = 0
            files: dict[int, np.ndarray] = {}
            for b in e2e_blocks:
                toks = reader.tokens(b, label=True).astype(np.int64)
                unit, r0, r1 = reader.teacher_rows(b)
                u = int(b["tc_unit"])
                if u not in files:
                    files[u] = np.memmap(Path(troot) / unit / "next_token_id_and_rank.bin", np.uint32, "r")
                got = (np.asarray(files[u][r0:r1]) >> 8).astype(np.int64)
                checked += len(got)
                mismatch += int((got != toks[1:1 + len(got)]).sum())
            if mismatch or not checked:
                bad(f"teacher {troot}: {mismatch} of {checked} sampled positions predict a token other than the corpus' next token")
            summary[f"e2e:{troot}"] = {"positions_checked": checked, "mismatch": mismatch}
            log(f"[verify] e2e {troot}: {mismatch}/{checked} ({time.time() - t0:.0f}s)")
    if regen_rows:
        n = min(int(regen_rows), n_rows)
        pl = _planner(corpus, n_rows, int(man["params"]["seed"]), W, int(man["params"]["buffer_tokens"]),
                      man["params"]["algo"])
        got_b, got_n = pl.run(n)
        ref = PackPlan(root)
        rps = ref.rows_per_shard
        ns = (n + rps - 1) // rps
        stored_n = np.concatenate([np.diff(ref._shard(s)[1]) for s in range(ns)])[:n]
        stored_b = np.concatenate([np.asarray(ref._shard(s)[0]) for s in range(ns)])[:int(got_n.astype(np.int64).sum())]
        if not np.array_equal(stored_n.astype(np.uint16), got_n) or any(
                not np.array_equal(stored_b[f], got_b[f]) for f in ("doc", "prefix", "k", "len", "flags")):
            bad(f"re-running the planner for {n} rows does not reproduce the stored rows")
        summary["regenerated_rows_identical"] = n
    summary["seconds"] = round(time.time() - t0, 1)
    summary["problems"] = problems
    log(json.dumps(summary, indent=1, default=str))
    return summary


# ----------------------------------------------------------------------------------------------------------------------
# CLI
# ----------------------------------------------------------------------------------------------------------------------

def _main(argv: Optional[Sequence[str]] = None) -> int:
    ap = argparse.ArgumentParser(prog="python -m dpl.data.pack_plan_32k", description=__doc__.split("\n\n")[0])
    sub = ap.add_subparsers(dest="cmd", required=True)
    a = sub.add_parser("plan", help="compute and write a plan")
    a.add_argument("--blend", required=True, help="Megatron per-split blend json of the corpus")
    a.add_argument("--split", default="train")
    a.add_argument("--out", help="plan directory (must not exist)")
    a.add_argument("--rows", type=int, help="rows to plan (or give --train-iters and --global-batch-size)")
    a.add_argument("--train-iters", type=int)
    a.add_argument("--global-batch-size", type=int)
    a.add_argument("--recipe", default="", help="free text recorded in manifest.training")
    a.add_argument("--seed", type=int, default=1)
    a.add_argument("--algo", choices=sorted(ALGOS), default="first_fit")
    a.add_argument("--buffer-windows", type=float, default=8.0, help="buffer B = this x W tokens")
    a.add_argument("--W", type=int, default=W_DEFAULT)
    a.add_argument("--rows-per-shard", type=int, default=ROWS_PER_SHARD)
    a.add_argument("--cache-corpus", help="corpus root the teacher cache was built from (cache_doc numbering)")
    a.add_argument("--teacher-root", action="append", default=[],
                   help="teacher cache root over --cache-corpus (repeatable; the first gives tc_unit / tc_row, the "
                        "others must have the identical layout)")
    a.add_argument("--dry-run", action="store_true", help="statistics only, write nothing")
    v = sub.add_parser("verify", help="check a plan directory")
    v.add_argument("root")
    v.add_argument("--teacher-root", action="append", default=[],
                   help="extra teacher cache root to check (repeatable; the manifest's roots are always checked)")
    v.add_argument("--e2e-rows", type=int, default=64)
    v.add_argument("--regen-rows", type=int, default=0)
    v.add_argument("--report", help="write the summary json here")
    d = sub.add_parser("dump", help="print rows")
    d.add_argument("root")
    d.add_argument("--rows", default="0:10", help="lo:hi")
    args = ap.parse_args(argv)
    if args.cmd == "plan":
        rows = args.rows
        training = {"recipe": args.recipe} if args.recipe else {}
        if args.train_iters or args.global_batch_size:
            if not (args.train_iters and args.global_batch_size):
                ap.error("give both --train-iters and --global-batch-size")
            training.update(train_iters=args.train_iters, global_batch_size=args.global_batch_size)
            if rows is None:
                rows = args.train_iters * args.global_batch_size
            elif rows != args.train_iters * args.global_batch_size:
                ap.error("--rows != --train-iters x --global-batch-size")
        if not rows:
            ap.error("--rows (or --train-iters and --global-batch-size) is required")
        plan(args.blend, args.out, rows, args.seed, args.algo, int(round(args.buffer_windows * args.W)), args.W,
             args.rows_per_shard, args.cache_corpus, args.split, training, args.dry_run, args.teacher_root)
        return 0
    if args.cmd == "verify":
        s = verify(args.root, args.teacher_root, args.e2e_rows, args.regen_rows)
        if args.report:
            json.dump(s, open(args.report, "w"), indent=1, default=str)
        return 1 if s["problems"] else 0
    lo, hi = (int(x) for x in args.rows.split(":"))
    for line in dump_rows(args.root, lo, hi):
        print(line)
    return 0


if __name__ == "__main__":
    sys.exit(_main())
