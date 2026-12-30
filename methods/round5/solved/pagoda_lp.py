#!/usr/bin/env python3
"""KT1: Conway-soldiers / pagoda transfer.  Do 'position-weighted token potentials'
V(n) = sum_i alpha_i * bit_i(n)  [+ phi(n mod 16)] [+ beta * v2(n+1)]
certify the residue statements P(S)?  (Bulgarian-solitaire energy, Zeckendorf-game and
chip-firing energies are of the same linear-in-tokens type.)  These potentials read ALL bits,
so they are outside the feature class of the splicing barrier R2 (bounded top bits).

Certificate (J-block form): for every n >= U whose J-step block n, T n, ..., T^{J-1} n is
admissible (residue mod 16 not in S), V(T^J n) <= V(n) - delta.
LP: maximise delta subject to |alpha_i| <= 1, |phi_r| <= L, |beta| <= L on a large sample of
real orbit segments (random dense/sparse numbers, -1-loop neighbourhood, and numbers that
follow random admissible parity words of the bad SFT, biased to odd letters).
delta* > 0  <=> a certificate exists ON THE SAMPLE (necessary condition only);
delta* <= 0 <=> no certificate of this class exists (a proof of non-existence for this class).
Usage: python3 -I pagoda_lp.py  > pagoda_lp.txt
"""
import random, sys, time
import numpy as np
from scipy.optimize import linprog
from scipy.sparse import lil_matrix, csr_matrix

L = 64          # number of bit weights
LMIN, LMAX = 26, 50
U = 1 << 24

def T(n, q, c):
    return n >> 1 if n % 2 == 0 else (q * n + c) >> 1

def first_parities(r, k, q, c):
    w = []
    x = r
    for _ in range(k):
        w.append(x & 1)
        x = T(x, q, c)
    return tuple(w)

def word_to_residue(word, q, c):
    """Smallest n >= 0 (mod 2^len) whose first len(word) T-parities equal word (Terras bijection)."""
    n = 0
    for j, bit in enumerate(word):
        # parity at time j of candidate n (only depends on n mod 2^{j+1})
        for cand in (n, n | (1 << j)):
            x = cand
            for _ in range(j):
                x = T(x, q, c)
            if (x & 1) == bit:
                n = cand
                break
        else:
            raise RuntimeError("no extension (q even?)")
    return n

def bad_windows(S, q, c, k=4):
    return {first_parities(r, k, q, c) for r in S}

def random_admissible_word(length, forb, p1, rng, k=4):
    """random path in the SFT avoiding the forbidden k-windows; letters biased to 1 with prob p1"""
    for _attempt in range(200):
        w = [rng.randrange(2) for _ in range(k - 1)]
        ok = True
        while len(w) < length:
            choices = [b for b in (1, 0) if tuple(w[-(k - 1):] + [b]) not in forb]
            if not choices:
                ok = False
                break
            if len(choices) == 2:
                b = 1 if rng.random() < p1 else 0
            else:
                b = choices[0]
            w.append(b)
        if ok:
            # check initial window too
            if all(tuple(w[i:i + k]) not in forb for i in range(len(w) - k + 1)):
                return w
    return None

def v2(x):
    return (x & -x).bit_length() - 1

def featmat(xs, use_phi, use_beta):
    arr = np.array(xs, dtype=np.uint64)
    bits = ((arr[:, None] >> np.arange(L, dtype=np.uint64)) & np.uint64(1)).astype(np.float64)
    phi = np.zeros((len(xs), 16))
    if use_phi:
        phi[np.arange(len(xs)), (arr % np.uint64(16)).astype(np.int64)] = 1.0
    beta = np.zeros((len(xs), 1))
    if use_beta:
        beta[:, 0] = [min(v2(x + 1), L) for x in xs]
    return np.hstack([bits, phi, beta])

def sample_starts(S, q, c, rng, nrand=500, nword=700):
    starts = []
    for l in range(LMIN, LMAX + 1, 2):
        for m in (1, 3, 5, 7, 9, 11, 13, 15):
            starts.append(m * (1 << (l - 4)) - 1)
        for r in range(1, 40):
            starts.append((1 << l) + r)
        for j in range(1, l, 3):
            starts.append((1 << l) + (1 << j) + rng.randrange(0, 1 << min(j, 6)))
    for _ in range(nrand):
        l = rng.randrange(LMIN, LMAX + 1)
        starts.append(rng.randrange(1 << (l - 1), 1 << l))
        pc = rng.randrange(2, 8)
        x = 1 << (l - 1)
        for _ in range(pc):
            x |= 1 << rng.randrange(0, l - 1)
        starts.append(x)
    forb = bad_windows(S, q, c)
    for _ in range(nword):
        l = rng.randrange(LMIN, LMAX - 4)
        p1 = rng.choice((0.5, 0.6, 0.7, 0.8, 0.9))
        w = random_admissible_word(l, forb, p1, rng)
        if w is None:
            continue
        r = word_to_residue(w, q, c)
        starts.append(r + (rng.randrange(1, 16) << l))
    return starts

def build_pairs(S, q, c, J, rng, walk=40):
    Sset = set(S)
    xs, ys = [], []
    seen = set()
    for n0 in sample_starts(S, q, c, rng):
        x = n0
        for _step in range(walk):
            if x < U or x.bit_length() > LMAX:
                break
            y = x
            adm = True
            for _ in range(J):
                if (y % 16) in Sset:
                    adm = False
                    break
                y = T(y, q, c)
            if adm and 0 < y and y.bit_length() <= L and x not in seen:
                seen.add(x)
                xs.append(x); ys.append(y)
            if (x % 16) in Sset:
                break
            x = T(x, q, c)
    return xs, ys

def max_margin(xs, ys, use_phi, use_beta):
    D = featmat(ys, use_phi, use_beta) - featmat(xs, use_phi, use_beta)
    D = np.unique(D, axis=0)
    A = np.hstack([D, np.ones((D.shape[0], 1))])
    nv = A.shape[1]
    cobj = np.zeros(nv); cobj[-1] = -1.0
    bounds = [(-1, 1)] * L
    bounds += [(-L, L) if use_phi else (0, 0)] * 16
    bounds += [(-L, L) if use_beta else (0, 0)]
    bounds += [(None, 10.0)]
    res = linprog(cobj, A_ub=csr_matrix(A), b_ub=np.zeros(A.shape[0]), bounds=bounds, method="highs")
    if res.status != 0:
        return None, D.shape[0]
    return res.x[-1], D.shape[0]

TARGETS = [
    ("sanity: S = all odd residues (must succeed)", tuple(range(1, 16, 2)), 3, 1),
    ("control P({1,7,9}) (zero entropy, true)", (1, 7, 9), 3, 1),
    ("control P({1,7,11}) (zero entropy, true)", (1, 7, 11), 3, 1),
    ("toy P({1,7,13}) (h+ 0.157, open)", (1, 7, 13), 3, 1),
    ("full 3n+1, S empty (open; must fail)", (), 3, 1),
    ("5n+1, S empty (false-looking; must fail)", (), 5, 1),
    ("negative side = 3n-1, mirrored toy S={-1,-7,-13}={15,9,3}", (15, 9, 3), 3, -1),
]

if __name__ == "__main__":
    t0 = time.time()
    print("KT1 pagoda / linear token potentials; L=%d bit weights, n in [2^%d, 2^%d], U=2^24" % (L, LMIN, LMAX))
    print("delta* = max margin with |alpha_i|<=1 (|phi|,|beta|<=L);  >0: certificate exists on sample;  <=0: none")
    Js = (1, 2, 4, 8, 12)
    variants = (("alpha only", (False, False)), ("alpha+phi(n mod 16)", (True, False)),
                ("alpha+phi+beta*v2(n+1)", (True, True)))
    results = {}
    for name, S, q, c in TARGETS:
        for J in Js:
            rng = random.Random(12345 + J)
            xs, ys = build_pairs(S, q, c, J, rng)
            for vname, (up, ub) in variants:
                d, m = max_margin(xs, ys, up, ub)
                results[(name, J, vname)] = (d, m)
        print("done %s  (%.0f s)" % (name, time.time() - t0), file=sys.stderr)
    for vname, _ in variants:
        print("\n=== variant: %s ===" % vname)
        print("%-62s" % "target" + "".join("  J=%-7d" % J for J in Js))
        for name, S, q, c in TARGETS:
            cells = []
            for J in Js:
                d, m = results[(name, J, vname)]
                cells.append(("%+.4f" % d if d is not None else "err") + "/%d" % m)
            print("%-62s" % name + "".join("  %-9s" % x for x in cells))
    print("\n(cell = delta*/number of distinct constraint rows)")
    print("elapsed %.1f s" % (time.time() - t0))
