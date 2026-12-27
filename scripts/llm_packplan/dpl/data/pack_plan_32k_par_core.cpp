// dpl/data/pack_plan_32k_par_core.cpp - stateful first-fit row packer of dpl.data.pack_plan_32k_par (built and loaded
// through ctypes: g++ -O3 -std=c++17 -shared -fPIC). The Python module holds a plain-Python twin (_ref_feed); tests require
// identical output.
//
// Input: block lengths in pull order (the fair-queueing order of dpl.data.pack_plan_32k), fed chunk by chunk. Row rules =
// the sequential core (dpl/data/pack_plan_32k_core.cpp, algo first_fit):
//   loop: emit a queued W-token block as a row of its own if any; else pull the next block while the buffer holds < B
//         tokens (a W-token block is queued, a shorter one enters the FIFO buffer); else pack one row: scan the buffer
//         oldest first and take every block that fits the remaining space; the rest of the row is padding.
// The buffer and the queue are kept between ppp_feed calls, so feeding a stream in any chunking gives the rows of feeding
// it at once (user 2026-11-09: no row may be left almost empty at a chunk boundary). A feed returns when its chunk is
// exhausted and the buffer needs more blocks; only flush != 0 (end of the whole stream) empties the buffer.
#include <cstdint>
#include <deque>
#include <vector>

namespace {

struct Packer {
    int32_t W = 0;
    int64_t B = 0;
    std::deque<int64_t> pending;  // W-token blocks waiting to be emitted (stream indices)
    std::vector<int64_t> bidx;    // buffer, oldest first: stream indices
    std::vector<uint16_t> blen;   // and their lengths
    int64_t buf_tokens = 0;
};

}  // namespace

extern "C" {

void* ppp_new(int32_t W, int64_t B) {
    if (W <= 0 || W > 65535 || B <= 0) return nullptr;
    Packer* p = new Packer();
    p->W = W;
    p->B = B;
    p->bidx.reserve(1 << 12);
    p->blen.reserve(1 << 12);
    return p;
}

void ppp_free(void* h) { delete static_cast<Packer*>(h); }

// Returns the buffered blocks; *n_pend = the queued W-token blocks.
int64_t ppp_state_size(void* h, int64_t* n_pend) {
    const Packer* p = static_cast<Packer*>(h);
    *n_pend = (int64_t)p->pending.size();
    return (int64_t)p->bidx.size();
}

void ppp_get_state(void* h, int64_t* pend, int64_t* bidx, uint16_t* blen) {
    const Packer* p = static_cast<Packer*>(h);
    for (size_t j = 0; j < p->pending.size(); ++j) pend[j] = p->pending[j];
    for (size_t j = 0; j < p->bidx.size(); ++j) {
        bidx[j] = p->bidx[j];
        blen[j] = p->blen[j];
    }
}

// Replace the state. Returns 0, or -2 when a buffered length is outside 1..W-1.
int32_t ppp_set_state(void* h, const int64_t* pend, int64_t n_pend, const int64_t* bidx, const uint16_t* blen,
                      int64_t n_buf) {
    Packer* p = static_cast<Packer*>(h);
    for (int64_t j = 0; j < n_buf; ++j)
        if (blen[j] == 0 || blen[j] >= p->W) return -2;
    p->pending.assign(pend, pend + n_pend);
    p->bidx.assign(bidx, bidx + n_buf);
    p->blen.assign(blen, blen + n_buf);
    p->buf_tokens = 0;
    for (int64_t j = 0; j < n_buf; ++j) p->buf_tokens += blen[j];
    return 0;
}

// lens: uint16 [n] block lengths (1..W) of this chunk in pull order; the stream index of lens[j] is base + j.
// order: int64 out = stream index of each placed block, in row order; nblocks: uint16 out = blocks per row; both need
// room for n + (blocks carried in). Returns the rows emitted (>= 0), or -2 a length outside 1..W, -3 internal error.
// *placed = blocks written to order.
int64_t ppp_feed(void* h, const uint16_t* lens, int64_t n, int64_t base, int32_t flush, int64_t* order,
                 uint16_t* nblocks, int64_t* placed) {
    Packer* p = static_cast<Packer*>(h);
    const int64_t W = p->W;
    int64_t next = 0, rows = 0, w = 0;
    *placed = 0;
    while (true) {
        if (!p->pending.empty()) {
            order[w++] = p->pending.front();
            p->pending.pop_front();
            nblocks[rows++] = 1;
            continue;
        }
        if (p->buf_tokens < p->B) {
            if (next < n) {
                const int64_t L = lens[next];
                if (L <= 0 || L > W) return -2;
                if (L == W) {
                    p->pending.push_back(base + next);
                } else {
                    p->bidx.push_back(base + next);
                    p->blen.push_back((uint16_t)L);
                    p->buf_tokens += L;
                }
                ++next;
                continue;
            }
            if (!flush || p->bidx.empty()) break;  // needs more blocks (or, flushing, nothing is left)
        }
        int64_t rem = W, nb = 0;
        size_t keep = 0;
        const size_t m = p->bidx.size();
        for (size_t j = 0; j < m; ++j) {
            const int64_t L = p->blen[j];
            if (L <= rem) {
                order[w++] = p->bidx[j];
                rem -= L;
                p->buf_tokens -= L;
                ++nb;
            } else {
                p->bidx[keep] = p->bidx[j];
                p->blen[keep] = p->blen[j];
                ++keep;
            }
        }
        p->bidx.resize(keep);
        p->blen.resize(keep);
        if (nb <= 0 || nb > 65535) return -3;  // the oldest block (< W tokens) always fits an empty row
        nblocks[rows++] = (uint16_t)nb;
    }
    *placed = w;
    return rows;
}

}  // extern "C"
