// dpl/data/pack_plan_32k_core.cpp - sequential core of dpl.data.pack_plan_32k (offline packing of W-token blocks).
//
// Built and loaded by dpl/data/pack_plan_32k.py through ctypes (g++ -O3 -std=c++17 -shared -fPIC). The Python module
// holds a line-by-line reference implementation (_RefPlanner) of everything here; tests require identical output.
//
// Algorithm (design doc: cosmos_llm_scaling_ladder/reports_xx/offline_dataloading_and_packing_design.md):
//   blocks           a document of L tokens is cut at 0, W, 2W, ...: ceil(L / W) blocks, all of W tokens but the last.
//   block stream     the unit drawn is a BLOCK, not a document: each prefix walks ALL its blocks in a fresh random
//                    permutation per pass (Fisher-Yates driven by xoshiro256** seeded through splitmix64 with
//                    seeds[prefix * max_pass + pass], bounded draws by Lemire's method), so the blocks of a long
//                    document are spread over the pass instead of arriving together; prefixes are interleaved by
//                    token-weighted fair queueing: the next block comes from the prefix with the smallest
//                    (tokens_pulled + length of its next block) / weight, ties to the smaller prefix id.
//                    A drawn block of exactly W tokens becomes a row of its own (queued in arrival order); a shorter
//                    block (a document's last) enters the FIFO buffer.
//   rows             loop: emit a queued full block if any; else pull a document while the buffer holds < B tokens;
//                    else pack one row from the buffer:
//                      first_fit (algo 0): scan the buffer oldest first, take every block that fits the remaining space;
//                      best_fit  (algo 1): take the oldest block, then repeatedly the longest block that fits (ties: the
//                                          oldest of that length).
//                    The rest of the row is padding. Output is a pure function of the inputs and the row count, so a
//                    longer run reproduces every earlier row.
#include <algorithm>
#include <cstdint>
#include <cstring>
#include <deque>
#include <queue>
#include <utility>
#include <vector>

namespace {

constexpr uint16_t F_LAST = 1;  // block ends its document (holds the EOD)
constexpr uint16_t F_FULL = 2;  // block has exactly W tokens

struct OutBlock {  // == numpy dtype [doc u4, cache_doc u4, prefix u2, k u2, len u2, flags u2]
    uint32_t doc;
    uint32_t cache_doc;
    uint16_t prefix;
    uint16_t k;
    uint16_t len;
    uint16_t flags;
};
static_assert(sizeof(OutBlock) == 16, "OutBlock must be 16 bytes");

struct Entry {
    uint32_t doc;
    uint16_t prefix;
    uint16_t k;
    uint16_t len;
    uint16_t flags;
    int64_t arrival;  // rows emitted when the block entered the stream
};

inline uint64_t rotl(uint64_t x, int k) { return (x << k) | (x >> (64 - k)); }

struct Rng {
    uint64_t s[4];
    explicit Rng(uint64_t seed) {
        uint64_t st = seed;
        for (int i = 0; i < 4; ++i) s[i] = splitmix(st);
    }
    static uint64_t splitmix(uint64_t& st) {
        st += 0x9E3779B97F4A7C15ULL;
        uint64_t z = st;
        z = (z ^ (z >> 30)) * 0xBF58476D1CE4E5B9ULL;
        z = (z ^ (z >> 27)) * 0x94D049BB133111EBULL;
        return z ^ (z >> 31);
    }
    uint64_t next() {
        const uint64_t r = rotl(s[1] * 5, 7) * 9;
        const uint64_t t = s[1] << 17;
        s[2] ^= s[0];
        s[3] ^= s[1];
        s[1] ^= s[2];
        s[0] ^= s[3];
        s[2] ^= t;
        s[3] = rotl(s[3], 45);
        return r;
    }
    uint64_t bounded(uint64_t n) {  // uniform in [0, n), Lemire
        uint64_t x = next();
        __uint128_t m = (__uint128_t)x * n;
        uint64_t l = (uint64_t)m;
        if (l < n) {
            const uint64_t t = (0 - n) % n;
            while (l < t) {
                x = next();
                m = (__uint128_t)x * n;
                l = (uint64_t)m;
            }
        }
        return (uint64_t)(m >> 64);
    }
};

struct Prefix {
    double w = 0;
    int64_t n = 0;                 // documents
    const int32_t* len = nullptr;  // document lengths
    std::vector<int64_t> boff;     // block offsets: document j owns blocks [boff[j], boff[j+1])
    int64_t nb = 0;                // blocks
    std::vector<uint32_t> perm;    // permutation of the blocks, this pass
    int64_t pos = 0;
    int32_t pass = -1;
    int64_t blocks_pulled = 0, tokens_pulled = 0, tokens_placed = 0;
};

struct Planner {
    int32_t P = 0, W = 0, algo = 0, max_pass = 0;
    int64_t B = 0;
    std::vector<uint64_t> seeds;
    std::vector<Prefix> pf;
    std::priority_queue<std::pair<double, int32_t>, std::vector<std::pair<double, int32_t>>,
                        std::greater<std::pair<double, int32_t>>> heap;
    std::deque<Entry> pending;  // full blocks waiting to be emitted as rows
    int64_t buf_tokens = 0, buf_blocks = 0;
    // first_fit buffer
    std::vector<Entry> buf;
    // best_fit buffer: FIFO with lazy deletion + per-length queues + two-level bitset of non-empty lengths
    std::deque<Entry> fifo;
    std::deque<uint8_t> taken;
    int64_t base_seq = 0;
    std::vector<std::deque<int64_t>> bucket;
    std::vector<uint64_t> lvl0, lvl1;
    // stats
    int64_t rows = 0, blocks = 0, placed = 0, full_rows = 0, max_wait = 0, wait_sum = 0;
    int64_t wait_hist[64] = {0};
    int32_t error = 0;  // 1 pass overflow, 2 empty document, 3 document too long for uint16 k

    void set_bit(int64_t L) {
        lvl0[L >> 6] |= 1ULL << (L & 63);
        lvl1[L >> 12] |= 1ULL << ((L >> 6) & 63);
    }
    void clear_bit(int64_t L) {
        lvl0[L >> 6] &= ~(1ULL << (L & 63));
        if (!lvl0[L >> 6]) lvl1[L >> 12] &= ~(1ULL << ((L >> 6) & 63));
    }
    int64_t find_le(int64_t r) const {  // largest non-empty length <= r, or -1
        if (r <= 0) return -1;
        if (r >= W) r = W - 1;
        int64_t w = r >> 6;
        const int b = (int)(r & 63);
        uint64_t m = lvl0[w] & (b == 63 ? ~0ULL : ((1ULL << (b + 1)) - 1));
        if (m) return (w << 6) + 63 - __builtin_clzll(m);
        int64_t w1 = w >> 6;
        const int b1 = (int)(w & 63);
        uint64_t m1 = lvl1[w1] & (b1 == 0 ? 0ULL : ((1ULL << b1) - 1));
        while (true) {
            if (m1) {
                const int64_t ww = (w1 << 6) + 63 - __builtin_clzll(m1);
                return (ww << 6) + 63 - __builtin_clzll(lvl0[ww]);
            }
            if (w1 == 0) return -1;
            --w1;
            m1 = lvl1[w1];
        }
    }

    bool ensure_perm(int32_t i) {
        Prefix& p = pf[i];
        if (p.pass >= 0 && p.pos < p.nb) return true;
        p.pass += 1;
        if (p.pass >= max_pass) {
            error = 1;
            return false;
        }
        Rng rng(seeds[(size_t)i * max_pass + p.pass]);
        p.perm.resize(p.nb);
        for (int64_t j = 0; j < p.nb; ++j) p.perm[j] = (uint32_t)j;
        for (int64_t j = p.nb - 1; j > 0; --j) {
            const int64_t r = (int64_t)rng.bounded((uint64_t)(j + 1));
            std::swap(p.perm[j], p.perm[r]);
        }
        p.pos = 0;
        return true;
    }

    // block b of prefix i -> (document, k, length)
    void block_of(const Prefix& p, int64_t b, uint32_t& doc, int64_t& k, int64_t& len) const {
        const int64_t d = (int64_t)(std::upper_bound(p.boff.begin(), p.boff.end(), b) - p.boff.begin()) - 1;
        doc = (uint32_t)d;
        k = b - p.boff[d];
        const int64_t K = p.boff[d + 1] - p.boff[d];
        len = (k < K - 1) ? (int64_t)W : (int64_t)p.len[d] - (K - 1) * W;
    }
    int64_t next_len(const Prefix& p) const {
        uint32_t d;
        int64_t k, len;
        block_of(p, p.perm[p.pos], d, k, len);
        return len;
    }

    void place(const Entry& e, OutBlock* out) {
        out->doc = e.doc;
        out->cache_doc = e.doc;
        out->prefix = e.prefix;
        out->k = e.k;
        out->len = e.len;
        out->flags = e.flags;
        const int64_t wait = rows - e.arrival;
        if (wait > max_wait) max_wait = wait;
        wait_sum += wait;
        wait_hist[wait <= 0 ? 0 : 64 - __builtin_clzll((uint64_t)wait)] += 1;
        pf[e.prefix].tokens_placed += e.len;
        placed += e.len;
        blocks += 1;
    }

    void buffer_add(const Entry& e) {
        buf_tokens += e.len;
        buf_blocks += 1;
        if (algo == 0) {
            buf.push_back(e);
        } else {
            const int64_t seq = base_seq + (int64_t)fifo.size();
            fifo.push_back(e);
            taken.push_back(0);
            if (bucket[e.len].empty()) set_bit(e.len);
            bucket[e.len].push_back(seq);
        }
    }

    bool pull_block() {
        const int32_t i = heap.top().second;
        heap.pop();
        Prefix& p = pf[i];
        if (!ensure_perm(i)) return false;
        uint32_t d;
        int64_t k, len;
        block_of(p, p.perm[p.pos++], d, k, len);
        const int64_t K = p.boff[d + 1] - p.boff[d];
        p.blocks_pulled += 1;
        p.tokens_pulled += len;
        if (!ensure_perm(i)) return false;
        heap.push({(double)(p.tokens_pulled + next_len(p)) / p.w, i});
        Entry e{d, (uint16_t)i, (uint16_t)k, (uint16_t)len,
                (uint16_t)((k == K - 1 ? F_LAST : 0) | (len == W ? F_FULL : 0)), rows};
        if (len == W)
            pending.push_back(e);
        else
            buffer_add(e);
        return true;
    }

    int64_t pack_row(OutBlock* out) {
        int64_t rem = W, nb = 0;
        if (algo == 0) {
            size_t keep = 0;
            for (size_t j = 0; j < buf.size(); ++j) {
                const Entry& e = buf[j];
                if (e.len <= rem) {
                    place(e, out + nb++);
                    rem -= e.len;
                    buf_tokens -= e.len;
                    buf_blocks -= 1;
                } else {
                    buf[keep++] = e;
                }
            }
            buf.resize(keep);
        } else {
            while (!fifo.empty() && taken.front()) {
                fifo.pop_front();
                taken.pop_front();
                base_seq += 1;
            }
            {  // the oldest block first
                const Entry e = fifo.front();
                std::deque<int64_t>& q = bucket[e.len];
                q.pop_front();  // == base_seq: the oldest block is the oldest of its length
                if (q.empty()) clear_bit(e.len);
                taken.front() = 1;
                place(e, out + nb++);
                rem -= e.len;
                buf_tokens -= e.len;
                buf_blocks -= 1;
            }
            while (rem > 0) {
                const int64_t L = find_le(rem);
                if (L < 0) break;
                std::deque<int64_t>& q = bucket[L];
                const int64_t seq = q.front();
                q.pop_front();
                if (q.empty()) clear_bit(L);
                taken[seq - base_seq] = 1;
                place(fifo[seq - base_seq], out + nb++);
                rem -= L;
                buf_tokens -= L;
                buf_blocks -= 1;
            }
            while (!fifo.empty() && taken.front()) {
                fifo.pop_front();
                taken.pop_front();
                base_seq += 1;
            }
        }
        return nb;
    }
};

}  // namespace

extern "C" {

// lengths: concatenated int32 document lengths, prefix i owns [doc_offsets[i], doc_offsets[i+1]); the caller keeps
// it alive for the planner's lifetime. seeds: uint64 [n_prefix * max_pass]. Returns nullptr on bad arguments.
void* pp_create(int32_t n_prefix, const double* weights, const int64_t* doc_offsets, const int32_t* lengths,
                const uint64_t* seeds, int32_t max_pass, int32_t W, int64_t buffer_tokens, int32_t algo) {
    if (n_prefix <= 0 || n_prefix > 65535 || W <= 0 || W > 65535 || buffer_tokens <= 0 || (algo != 0 && algo != 1) ||
        max_pass <= 0)
        return nullptr;
    Planner* p = new Planner();
    p->P = n_prefix;
    p->W = W;
    p->B = buffer_tokens;
    p->algo = algo;
    p->max_pass = max_pass;
    p->seeds.assign(seeds, seeds + (size_t)n_prefix * max_pass);
    p->pf.resize(n_prefix);
    if (algo == 1) {
        p->bucket.resize(W);
        p->lvl0.assign((W + 63) / 64, 0);
        p->lvl1.assign((p->lvl0.size() + 63) / 64, 0);
    }
    for (int32_t i = 0; i < n_prefix; ++i) {
        Prefix& q = p->pf[i];
        q.w = weights[i];
        q.n = doc_offsets[i + 1] - doc_offsets[i];
        q.len = lengths + doc_offsets[i];
        if (q.n > 0xFFFFFFFFLL) {
            delete p;
            return nullptr;
        }
        if (!(q.w > 0) || q.n == 0) continue;  // never drawn: no block table needed
        q.boff.resize(q.n + 1);
        q.boff[0] = 0;
        for (int64_t j = 0; j < q.n; ++j) {
            const int64_t L = q.len[j];
            const int64_t K = (L + W - 1) / W;
            if (L <= 0 || K > 65535) {  // empty document, or k would not fit uint16
                delete p;
                return nullptr;
            }
            q.boff[j + 1] = q.boff[j] + K;
        }
        q.nb = q.boff[q.n];
        if (q.nb > 0xFFFFFFFFLL || !p->ensure_perm(i)) {
            delete p;
            return nullptr;
        }
        p->heap.push({(double)p->next_len(q) / q.w, i});
    }
    if (p->heap.empty()) {
        delete p;
        return nullptr;
    }
    return p;
}

void pp_free(void* h) { delete static_cast<Planner*>(h); }

// Emit up to max_rows rows. out: OutBlock [cap]; nblocks: uint16 [max_rows]. Stops early (at a row boundary) when
// the next row might not fit into cap. Returns the blocks written (-1 on error, see pp_stats), *rows_done the rows.
int64_t pp_run(void* h, int64_t max_rows, void* out_v, int64_t cap, uint16_t* nblocks, int64_t* rows_done) {
    Planner* p = static_cast<Planner*>(h);
    OutBlock* out = static_cast<OutBlock*>(out_v);
    int64_t written = 0, r = 0;
    while (r < max_rows) {
        if (!p->pending.empty()) {
            if (cap - written < 1) break;
            const Entry e = p->pending.front();
            p->pending.pop_front();
            p->place(e, out + written);
            written += 1;
            nblocks[r++] = 1;
            p->rows += 1;
            p->full_rows += 1;
            continue;
        }
        if (p->buf_tokens < p->B) {
            if (!p->pull_block()) {
                *rows_done = r;
                return -1;
            }
            continue;
        }
        if (cap - written < p->buf_blocks) break;
        const int64_t nb = p->pack_row(out + written);
        written += nb;
        nblocks[r++] = (uint16_t)nb;
        p->rows += 1;
    }
    *rows_done = r;
    return written;
}

// Blocks pulled but not yet in a row: the queued full blocks, then the buffer oldest first. Returns their number;
// writes them only when cap is large enough.
int64_t pp_state(void* h, void* out_v, int64_t cap) {
    const Planner* p = static_cast<Planner*>(h);
    OutBlock* out = static_cast<OutBlock*>(out_v);
    std::vector<Entry> v(p->pending.begin(), p->pending.end());
    if (p->algo == 0) {
        v.insert(v.end(), p->buf.begin(), p->buf.end());
    } else {
        for (size_t j = 0; j < p->fifo.size(); ++j)
            if (!p->taken[j]) v.push_back(p->fifo[j]);
    }
    if ((int64_t)v.size() <= cap) {
        for (size_t j = 0; j < v.size(); ++j)
            out[j] = OutBlock{v[j].doc, v[j].doc, v[j].prefix, v[j].k, v[j].len, v[j].flags};
    }
    return (int64_t)v.size();
}

// per_prefix: int64 [n_prefix, 5] = blocks_pulled, tokens_pulled, tokens_placed, pass, pos.
// scalars: int64 [12 + 64] = rows, blocks, placed tokens, full_rows, max_wait, wait_sum, buffer blocks, buffer tokens,
//          pending full blocks, error, W, B, then the wait histogram (bucket b: waits in [2^(b-1), 2^b), bucket 0: 0).
void pp_stats(void* h, int64_t* per_prefix, int64_t* scalars) {
    const Planner* p = static_cast<Planner*>(h);
    for (int32_t i = 0; i < p->P; ++i) {
        const Prefix& q = p->pf[i];
        int64_t* o = per_prefix + (size_t)i * 5;
        o[0] = q.blocks_pulled;
        o[1] = q.tokens_pulled;
        o[2] = q.tokens_placed;
        o[3] = q.pass;
        o[4] = q.pos;
    }
    const int64_t v[12] = {p->rows, p->blocks, p->placed, p->full_rows, p->max_wait, p->wait_sum,
                           p->buf_blocks, p->buf_tokens, (int64_t)p->pending.size(), p->error, p->W, p->B};
    std::memcpy(scalars, v, sizeof(v));
    std::memcpy(scalars + 12, p->wait_hist, sizeof(p->wait_hist));
}

}  // extern "C"
