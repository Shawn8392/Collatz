# entropy_decrement.py (agent "wild") -- idea 2 control: what an entropy-decrement argument could conclude about a
# T-invariant function, measured on the one case where a NON-constant T-invariant function is known: the basin
# label c(n) in {1,5,17} of the 3x-1 map on positive integers (= 3x+1 on negatives).  Labels from basins.c.
# Quantities (at dyadic scales X = 2^j, n uniform in [X, 2X)):
#  (i)   the "multiplicativity" relations c(2n) = c(n), c(2n+1) = c(3n+1) (exact) and the affine transfers
#        c(r_w + 2^k t) = c(s_w + 3^a t);
#  (ii)  I(c(n); n mod q): does the residue carry information about the label (entropy-decrement input)?
#  (iii) local patterns X_H = (c(n), ..., c(n+H-1)): block entropy H(X_H) vs H * H(X_1), and
#        I(X_H; n mod p) for primes p (the quantity Tao's entropy decrement drives to ~0 at most scales);
#  (iv)  two-point correlations P(c(n) = c(n+h)) vs sum_i d_i^2 (the Elliott/Chowla analogue).
import math, sys
import numpy as np
from collections import Counter

lab = np.fromfile("/tmp/basins_lab.bin", dtype=np.uint8)
N = len(lab) - 1
rng = np.random.default_rng(3)

def H(counts):
    c = np.asarray(list(counts), dtype=float); p = c / c.sum()
    return float(-(p[p > 0] * np.log2(p[p > 0])).sum())

def mi_labels(a, b):
    """plug-in mutual information (bits) between two integer-coded arrays."""
    ka = a.astype(np.int64); kb = b.astype(np.int64)
    joint = ka * (int(kb.max()) + 1) + kb
    return H(np.bincount(ka)[np.bincount(ka) > 0]) + H(np.bincount(kb)[np.bincount(kb) > 0]) - \
           H(np.bincount(joint)[np.bincount(joint) > 0])

print(f"labels for n <= {N}")
# (i) exact relations
n = np.arange(1, N // 3)
print(f"(i) c(2n) = c(n) for all n < N/2: {bool(np.all(lab[2 * np.arange(1, N // 2)] == lab[np.arange(1, N // 2)]))};"
      f"  c(2n+1) = c(3n+1) for all n < N/3: {bool(np.all(lab[2 * n + 1] == lab[3 * n + 1]))}")
# affine transfer for a few words: T^k(r_w + 2^k t) = s_w + 3^a t for the 3x-1 map
def T(x): return (3 * x - 1) // 2 if x & 1 else x // 2
ok = True; tested = 0
for k in (3, 5, 8):
    for r in range(1 << k):
        x = r; a = 0
        for _ in range(k):
            a += x & 1; x = T(x)
        s = x
        for t in range(1, 200):
            m = r + (t << k)
            if m > N or s + 3 ** a * t > N or m < 1: break
            tested += 1
            if lab[m] != lab[s + 3 ** a * t]: ok = False
print(f"    affine transfers c(r_w + 2^k t) = c(s_w + 3^a t) (k = 3, 5, 8; {tested} pairs): {ok}")

# (ii)-(iv) at scales
primes = [2, 3, 5, 7, 11, 13]
for j in (16, 20, 24, 27):
    X = 1 << j
    if 2 * X + 64 > N: continue
    m = min(X, 2_000_000)
    s = rng.integers(X, 2 * X, size=m)
    c = lab[s].astype(np.int64)
    d = np.bincount(c, minlength=4)[1:4] / m
    row = [f"scale 2^{j}: densities {np.round(d, 4).tolist()}"]
    mis = {q: mi_labels(c, s % q) for q in (2, 3, 4, 8, 9, 16, 27, 5, 7)}
    # shuffle baseline for plug-in bias
    base = mi_labels(c, rng.integers(0, 27, size=m))
    row.append("I(c; n mod q) bits: " + ", ".join(f"q={q}:{v:.5f}" for q, v in mis.items()) + f" [noise ~{base:.5f} at q=27]")
    Hs = []
    for Hlen in (1, 2, 3, 4, 6):
        code = np.zeros(m, dtype=np.int64)
        for i in range(Hlen): code = code * 4 + lab[s + i]
        Hs.append((Hlen, H(np.bincount(code)[np.bincount(code) > 0])))
    H1 = Hs[0][1]
    row.append("block entropy H(X_H) vs H*H(X_1): " + ", ".join(f"H={h}: {v:.4f}/{h * H1:.4f}" for h, v in Hs))
    code = np.zeros(m, dtype=np.int64)
    for i in range(4): code = code * 4 + lab[s + i]
    row.append("I(X_4; n mod p): " + ", ".join(f"p={p}:{mi_labels(code, s % p):.5f}" for p in primes) +
               f" [noise ~{mi_labels(code, rng.integers(0, 13, size=m)):.5f} at p=13]")
    cor = [float(np.mean(lab[s] == lab[s + h])) for h in (1, 2, 3, 4, 8)]
    row.append(f"P(c(n)=c(n+h)), h=1,2,3,4,8: {np.round(cor, 4).tolist()} vs sum d_i^2 = {float((d ** 2).sum()):.4f}")
    print("\n    ".join(row))

# (v) scale dependence of the local correlation (coalescence of nearby orbits) -- the opposite of the
#     decorrelation an entropy-decrement endgame needs
print("(v) P(c(n) = c(n+h)) on [2^j, 2^(j+1)) (all n in range for j <= 22, 4e6 samples above):")
for j in range(8, 28, 2):
    X = 1 << j
    if 2 * X + 1100 > N: break
    s = np.arange(X, 2 * X) if j <= 22 else rng.integers(X, 2 * X, size=4_000_000)
    row = [float(np.mean(lab[s] == lab[s + h])) for h in (1, 2, 3, 16, 1024)]
    d = np.bincount(lab[s], minlength=4)[1:4] / len(s)
    print(f"    j={j:2d}: h=1: {row[0]:.4f}  h=2: {row[1]:.4f}  h=3: {row[2]:.4f}  h=16: {row[3]:.4f}  h=1024: {row[4]:.4f}"
          f"   (independent: sum d^2 = {float((d ** 2).sum()):.4f})")
