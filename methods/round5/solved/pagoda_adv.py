#!/usr/bin/env python3
"""KT1c: adversarial version of KT1b for the toy.  Long (60-100 letter) admissible words of
non-negative growth built from the toy SFT's expanding cycle 110 (the -5 word) and contracting
blocks 1100, 11000, 0, with the -1 loop excluded; L = 128 bit weights.  Same LP (hybrid
alpha + phi(n mod 16) + beta*v2(n+1), all coefficients in [-1,1])."""
import random, sys, time, math
import numpy as np
from scipy.optimize import linprog
from scipy.sparse import csr_matrix
src = open(__file__.replace('pagoda_adv.py', 'pagoda_lp.py')).read().split('if __name__')[0]
src = src.replace('L = 64 ', 'L = 128 ').replace('LMIN, LMAX = 26, 50', 'LMIN, LMAX = 40, 112')
exec(src)
LQ = math.log2(3)

def block_words(S, q, c, rng, count, lo=60, hi=100):
    forb = bad_windows(S, q, c)
    blocks = [(1, 1, 0), (1, 1, 0, 0), (1, 1, 0, 0, 0), (0,)]
    out = []
    tries = 0
    while len(out) < count and tries < 200000:
        tries += 1
        wts = [rng.uniform(1, 6), rng.uniform(0.2, 2), rng.uniform(0, 1), rng.uniform(0, 1)]
        w = []
        target = rng.randrange(lo, hi)
        while len(w) < target:
            w += rng.choices(blocks, weights=wts)[0]
        if any(tuple(w[i:i + 4]) in forb for i in range(len(w) - 3)):
            continue
        G = sum(w) * LQ - len(w)
        if G < 0:
            continue
        out.append(w)
    return out

def pairs_from_words(S, q, c, J, words, rng, walk=110):
    Sset = set(S)
    xs, ys, seen = [], [], set()
    for w in words:
        n0 = word_to_residue(w, q, c) + (rng.randrange(1, 64) << len(w))
        x = n0
        for _ in range(walk):
            if x < U or x.bit_length() > LMAX:
                break
            y = x; adm = True
            for _ in range(J):
                if (y % 16) in Sset:
                    adm = False; break
                y = T(y, q, c)
            if adm and y.bit_length() <= L and x not in seen:
                seen.add(x); xs.append(x); ys.append(y)
            if (x % 16) in Sset:
                break
            x = T(x, q, c)
    return xs, ys

def featmat_big(xs, use_phi=True, use_beta=True):
    F = np.zeros((len(xs), L + 17))
    for r, x in enumerate(xs):
        i = 0; z = x
        while z:
            if z & 1: F[r, i] = 1.0
            z >>= 1; i += 1
        F[r, L + (x % 16)] = 1.0
        F[r, L + 16] = min(v2(x + 1), L)
    return F

def lp(xs, ys):
    D = np.unique(featmat_big(ys) - featmat_big(xs), axis=0)
    A = np.hstack([D, np.ones((D.shape[0], 1))])
    nv = A.shape[1]
    cobj = np.zeros(nv); cobj[-1] = -1.0
    res = linprog(cobj, A_ub=csr_matrix(A), b_ub=np.zeros(A.shape[0]),
                  bounds=[(-1, 1)] * (nv - 1) + [(None, 10.0)], method="highs")
    return (res.x[-1] if res.status == 0 else None), D.shape[0]

if __name__ == "__main__":
    t0 = time.time()
    rows = [("control P({1,7,9})", (1, 7, 9), 3, 1), ("control P({1,7,11})", (1, 7, 11), 3, 1),
            ("toy P({1,7,13})", (1, 7, 13), 3, 1)]
    print("KT1c adversarial: L=128, n in [2^40,2^112]; generic sample + 1500 long words of growth >= 0")
    for name, S, q, c in rows:
        rng = random.Random(4242)
        words = block_words(S, q, c, rng, 1500)
        cells = []
        for J in (12, 16, 24):
            rng2 = random.Random(99 + J)
            xs, ys = build_pairs(S, q, c, J, rng2)
            xa, ya = pairs_from_words(S, q, c, J, words, rng2)
            d, m = lp(xs + xa, ys + ya)
            cells.append("J=%d: delta*=%+.2e rows=%d (adv %d)" % (J, d if d is not None else float('nan'), m, len(xa)))
        print("%-22s words=%4d | " % (name, len(words)) + " | ".join(cells)); sys.stdout.flush()
    print("elapsed %.1f s" % (time.time() - t0))
