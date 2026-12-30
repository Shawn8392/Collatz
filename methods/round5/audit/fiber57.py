#!/usr/bin/env python3
"""Round 5 audit, kill test A: Chang (arXiv 2603.11066 v7) Theorem 12.1 / Conjecture 12.2.

Chang's reduction: Collatz holds if, for every orbit, the normalised rate R_r at which inter-chain
fiber-57 visits (odd n = 57 mod 64) have quotient q = floor(n/64) mod 8^r in the 5-element core
I_2 = {7,27,31,59,63} stays below baseline.  An orbit that never visits fiber 57 has zero
"memory supply", so the hypothesis holds for it trivially and the theorem asserts it converges.

Tests:
 (1) negative-side control: do the 2-adic/negative cycles -1, -5, -17 visit fiber 57?
 (2) h+ (bits per T-step) of the non-contracting part of the SFT "T-orbit never visits 57 mod 64",
     calibrated on the brief's targets: full map 0.950, P({1,7,9}) mod 16 -> 0, P({1,7,13}) -> 0.157.
 (3) Chang's Hausdorff-dimension claim 0.6942 versus the full never-below-start set (0.950).
 (4) raw fiber-57 / I_2 statistics on random positive orbits (for comparison with Chang's R_2 <= 0.70).
"""
import math, random
import numpy as np

L3 = math.log2(3.0)
D = {1: L3 - 1.0, 0: -1.0}          # log2 growth of a T-step: odd (3x+1)/2, even x/2

def T(x):
    return (3 * x + 1) // 2 if x & 1 else x // 2

def word(r, k):
    """T-parity word of length k of the residue r mod 2^k (Terras bijection)."""
    w, x = [], r
    for _ in range(k):
        w.append(x & 1); x = T(x)
    return tuple(w)

def sccs(adj):
    n = len(adj)
    R = adj.copy().astype(bool) | np.eye(n, dtype=bool)
    for k in range(n):
        R = R | (R[:, [k]] & R[[k], :])
    seen, comps = set(), []
    for i in range(n):
        if i in seen: continue
        comp = [j for j in range(n) if R[i, j] and R[j, i]]
        seen.update(comp)
        if len(comp) > 1 or adj[i, i]:
            comps.append(comp)
    return comps

def hplus(forbidden, k):
    """max over irreducible components of min_{s>=0} log2 rho(M_s): entropy of drift>=0 measures."""
    m = k - 1
    n = 1 << m
    A = np.zeros((n, n)); B = np.zeros((n, n), dtype=int)
    for st in range(n):                          # state = last m bits, oldest first (bit m-1 .. 0)
        bits = tuple((st >> (m - 1 - i)) & 1 for i in range(m))
        for b in (0, 1):
            if bits + (b,) in forbidden: continue
            nxt = ((st << 1) & (n - 1)) | b
            A[st, nxt] = 1; B[st, nxt] = b
    best = -math.inf
    for comp in sccs(A):
        idx = np.ix_(comp, comp)
        A_c, B_c = A[idx], B[idx]
        def P(s):
            M = A_c * np.where(B_c == 1, 2.0 ** (s * D[1]), 2.0 ** (s * D[0]))
            r = max(abs(np.linalg.eigvals(M)))
            return math.log2(r) if r > 0 else -math.inf
        lo, hi = 0.0, 60.0                       # P convex in s: golden-section search
        g = (math.sqrt(5) - 1) / 2
        a, b = hi - g * (hi - lo), lo + g * (hi - lo)
        for _ in range(200):
            if P(a) < P(b): hi = b
            else: lo = a
            a, b = hi - g * (hi - lo), lo + g * (hi - lo)
        val = min(P(0.0), P((lo + hi) / 2))
        if P(60.0) < val: val = P(60.0)
        best = max(best, val)
    return best

def forb(residues, k):
    return {word(r, k) for r in residues}

print("== (2) h+ calibration (bits per T-step)")
print("full map, no constraint          h+ = %.4f   (brief: 0.95)" % hplus(set(), 2))
print("P({1,7,9})  mod 16, zero-entropy  h+ = %.4f   (brief: 0)" % max(0.0, hplus(forb([1, 7, 9], 4), 4)))
print("P({1,7,11}) mod 16, zero-entropy  h+ = %.4f   (brief: 0)" % max(0.0, hplus(forb([1, 7, 11], 4), 4)))
print("P({1,7,13}) mod 16, toy           h+ = %.4f   (brief: 0.157)" % hplus(forb([1, 7, 13], 4), 4))
print("(a) 3n+1 hits 4,7,13 mod 16 (T-states 2,7,13 or C-states; see note) skipped")
w57 = word(57, 6)
print("T-parity word of 57 mod 64:", "".join(map(str, w57)))
h57 = hplus({w57}, 6)
print("avoid fiber 57 (odd state = 57 mod 64)  h+ = %.4f" % h57)
h57b = hplus(forb([57, 25], 6), 6)
print("avoid {57, 25} mod 64                    h+ = %.4f" % h57b)

print("\n== (1) negative-side control: Syracuse orbits of the negative cycles")
I2 = {7, 27, 31, 59, 63}
def syr(n):
    x = 3 * n + 1
    v = (x & -x).bit_length() - 1
    return x >> v, v
for n0 in (-1, -5, -17):
    n, vis, states, vs = n0, 0, [], []
    for _ in range(14):
        states.append(n); n, v = syr(n); vs.append(v)
    fib = [s for s in states if s % 64 == 57]
    print("cycle %4d: states %s  v=%s  mod64=%s  fiber-57 visits=%d  q mod 64 in I2: %s" % (
        n0, states[:7], vs[:7], [s % 64 for s in states[:7]], len(fib), [(s // 64) % 64 in I2 for s in fib[:3]]))
for n0 in (-1, -5, -17):
    n, a, L = n0, 0, 0
    while True:
        a += 1; n, v = syr(n); L += v
        if n == n0: break
    print("cycle %4d: odd steps %d, halvings %d, multiplier 3^a/2^L = %.4f (>1 means non-contracting)" % (n0, a, L, 3 ** a / 2 ** L))

print("\n== (3) Hausdorff dimension")
def rho_chang(s):
    M = np.array([[2 ** (-2 * s), 2 ** (-s), 0], [2 ** (-2 * s), 0, 2 ** (-s)], [2 ** (-2 * s), 0, 2 ** (-s)]])
    return max(abs(np.linalg.eigvals(M)))
lo, hi = 0.1, 2.0
for _ in range(100):
    mid = (lo + hi) / 2
    if rho_chang(mid) > 1: lo = mid
    else: hi = mid
p = 1 / L3
H = -(p * math.log2(p) + (1 - p) * math.log2(1 - p))
print("Chang's 3x3 safe-class matrix: rho(T(s)) = 1 at s = %.4f (paper: 0.6942)" % lo)
print("{x in Z2: 3^a_k > 2^k for all k} (never below start): dim = H2(log_3 2) = %.4f" % H)

print("\n== (4) raw fiber-57 statistics on positive orbits (n ~ 2^64, 20000 orbits)")
random.seed(1)
tot_vis = tot_I2 = 0
for _ in range(20000):
    n = random.getrandbits(64) | 1
    while n != 1:
        if n % 64 == 57:
            tot_vis += 1; tot_I2 += ((n // 64) % 64) in I2
        n, _v = syr(n)
print("fiber-57 visits %d, with q mod 64 in I2: %d, raw ratio / baseline(5/64) = %.3f" % (
    tot_vis, tot_I2, (tot_I2 / tot_vis) / (5 / 64)))
