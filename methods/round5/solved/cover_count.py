#!/usr/bin/env python3
"""KT3: Schwartz / McBilliards transfer ("cover the compact parameter space by finitely many
stable tiles, plus finitely many explicit infinite families near the degenerate points").
Parameter space = Z_2 (compact).  Stable tile = a depth-t cylinder of admissible parity
prefix w with q^{a_t} < 2^t (then every large n in it has T^t n < n: a 'stopping tile').
Residual R_k = admissible depth-k cylinders NOT covered by any stopping tile of depth <= k.
Schwartz-type proof (finite cover + finitely many infinite families) exists only if R_k is
covered by finitely many explicit families, i.e. |R_k| grows subexponentially.
We count |R_k| exactly by dynamic programming and report log2|R_k|/k.
Usage: python3 cover_count.py > cover_count.txt
"""
import math, sys
from collections import defaultdict

def T(n, q, c):
    return n >> 1 if n % 2 == 0 else (q * n + c) >> 1

def parity_word(r, k, q, c):
    w = []
    x = r
    for _ in range(k):
        w.append(x & 1); x = T(x, q, c)
    return tuple(w)

def residual_counts_sft(S, q, c, kmax, checkpoints):
    """states: (last 3 letters, a); count words whose 4-windows avoid Pi(S) and with
    a_t*log2(q) > t for all 1<=t<=k (no stopping prefix)."""
    lq = math.log2(q)
    forb = {parity_word(r, 4, q, c) for r in S}
    cur = defaultdict(int)
    # length-3 prefixes
    for w in range(8):
        bits = ((w >> 2) & 1, (w >> 1) & 1, w & 1)
        a = 0; ok = True
        for t, b in enumerate(bits, 1):
            a += b
            if a * lq <= t:
                ok = False; break
        if ok:
            cur[(bits, a)] += 1
    out = {}
    for t in range(4, kmax + 1):
        nxt = defaultdict(int)
        for (last3, a), cnt in cur.items():
            for b in (0, 1):
                win = last3 + (b,)
                if win in forb:
                    continue
                a2 = a + b
                if a2 * lq <= t:
                    continue
                nxt[(last3[1:] + (b,), a2)] += cnt
        cur = nxt
        if t in checkpoints:
            out[t] = sum(cur.values())
    return out

def residual_counts_blocks(blocks, q, kmax, checkpoints):
    """words that are suffixes (any offset) of concatenations of the given blocks, with no
    stopping prefix measured from the start of the suffix."""
    lq = math.log2(q)
    Lb = len(blocks[0])
    out = {k: 0 for k in checkpoints}
    for off in range(Lb):
        # state: (position in current block, which block, a), counted
        cur = defaultdict(int)
        for bi in range(len(blocks)):
            cur[(off, bi, 0)] += 1
        for t in range(1, kmax + 1):
            nxt = defaultdict(int)
            for (pos, bi, a), cnt in cur.items():
                b = blocks[bi][pos]
                a2 = a + b
                if a2 * lq <= t:
                    continue
                if pos + 1 < Lb:
                    nxt[(pos + 1, bi, a2)] += cnt
                else:
                    for bj in range(len(blocks)):
                        nxt[(0, bj, a2)] += cnt
            cur = nxt
            if t in checkpoints:
                out[t] += sum(cur.values())
    return out

if __name__ == "__main__":
    ck = (24, 48, 96, 192, 384)
    kmax = max(ck)
    beta = {0: (1, 1, 0), 1: (1, 0, 1)}
    T3 = (0, 1, 1, 0, 1, 0, 0, 1); T3b = tuple(1 - x for x in T3)
    B0 = tuple(x for s in T3 for x in beta[s]); B1 = tuple(x for s in T3b for x in beta[s])
    rows = [
        ("control P({1,7,9})  [h+=0]", ("sft", (1, 7, 9), 3, 1)),
        ("control P({1,7,11}) [h+=0]", ("sft", (1, 7, 11), 3, 1)),
        ("toy P({1,7,13})     [h+=0.157]", ("sft", (1, 7, 13), 3, 1)),
        ("test (a) P({1,4,7,13}) [h+=0.144]", ("sft", (1, 4, 7, 13), 3, 1)),
        ("test (b) {101,100}^N [h+=0.164]", ("blk", [(1, 0, 1), (1, 0, 0)], 3)),
        ("A_3 {B(T3),B(T3bar)}^N [h+=1/24=0.0417]", ("blk", [B0, B1], 3)),
        ("full 3n+1 (S empty) [h+=0.950]", ("sft", (), 3, 1)),
        ("negative side = 3m-1, S empty", ("sft", (), 3, -1)),
        ("negative side of control {1,7,9} -> 3m-1, S={15,9,7}", ("sft", (15, 9, 7), 3, -1)),
        ("5n+1 (S empty) [must be ~1]", ("sft", (), 5, 1)),
    ]
    print("KT3: residual |R_k| = admissible depth-k cylinders with no stopping prefix (q^a < 2^t)")
    print("%-52s" % "target" + "".join("%16s" % ("k=%d" % k) for k in ck) + "   log2|R_k|/k at k=%d" % kmax)
    for name, spec in rows:
        if spec[0] == "sft":
            _, S, q, c = spec
            res = residual_counts_sft(S, q, c, kmax, set(ck))
        else:
            _, blocks, q = spec
            res = residual_counts_blocks(blocks, q, kmax, set(ck))
        cells = "".join("%16d" % res[k] if res[k] < 10**15 else "%16.3e" % res[k] for k in ck)
        rate = math.log2(res[kmax]) / kmax if res[kmax] > 0 else float("-inf")
        # also the slope between the last two checkpoints (removes polynomial prefactors)
        k1, k2 = ck[-2], ck[-1]
        slope = (math.log2(res[k2]) - math.log2(res[k1])) / (k2 - k1) if res[k1] > 0 and res[k2] > 0 else float("nan")
        print("%-52s" % name + cells + "   %.4f (slope %d->%d: %.4f)" % (rate, k1, k2, slope))
        sys.stdout.flush()
