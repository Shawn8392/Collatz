# joint_stats.py (agent "wild") -- idea 1 numerics: joint statistics of the 2-adic FUTURE and the 3-adic PAST of
# orbit values, on (A) real orbits, (B) genuine integer segments that follow model "bad" (growing) words, and
# (C) an ensemble showing at which block length integrality couples the two.
# Facts checked: x_{k+1} mod 3^s = (3^e x_k + e)/2 mod 3^s, so after the first odd step x_k mod 3 is never 0 and
#   x_k = 2 mod 3 iff the number of even steps since the last odd step is even; for a Bernoulli(p) past this gives
#   P(x = 2 mod 3) = 1/(2-p)  [proved: geometric run length].  Haar would give (1/3,1/3,1/3); the measure of maximal
#   entropy (p = 1/2) gives (0, 1/3, 2/3).
import math, random, sys
import numpy as np
from collections import Counter
sys.path.insert(0, "/mnt/project-files/collatz/methods/ai/wild")
from barrier import debruijn, residue_forbidden, blocks_graph, maxent, best_scc, sample_word, growth, G1

def H(c):
    c = np.asarray(list(c), float); p = c / c.sum(); return float(-(p[p > 0] * np.log2(p[p > 0])).sum())
def mi(pairs):
    n = len(pairs); a = Counter(x for x, _ in pairs); b = Counter(y for _, y in pairs); ab = Counter(pairs)
    return H(a.values()) + H(b.values()) - H(ab.values())

def r_w(word):
    r, s, a, k = 0, 0, 0, 0
    for b in word:
        bt = (b - s) & 1; r += bt << k; s += bt * 3 ** a
        if b: s = (3 * s + 1) // 2; a += 1
        else: s //= 2
        k += 1
    return r

def stats(values, label, p_odd=None):
    """values: list of (x mod 2^3, x mod 27, parity) along an orbit."""
    m3 = Counter(v % 3 for _, v, _ in values); tot = sum(m3.values())
    d3 = [m3[i] / tot for i in range(3)]
    I = mi([(f, v % 9) for f, v, _ in values])
    sh = [f for f, _, _ in values]; random.shuffle(sh)
    I0 = mi([(f, v % 9) for f, (_, v, _) in zip(sh, values)])
    po = sum(par for _, _, par in values) / len(values)
    pred = f"; Bernoulli({po:.3f}) prediction P(=2 mod 3) = 1/(2-p) = {1 / (2 - po):.4f}"
    print(f"  {label:58s} n={len(values):7d} odd density {po:.4f}; x mod 3 = (0,1,2): {np.round(d3, 4).tolist()}{pred}; "
          f"I(x mod 8 [future]; x mod 9 [past]) = {I:.5f} (shuffled {I0:.5f})")

random.seed(1); rng = np.random.default_rng(1)
print("(A) real orbits: 60 random 3000-bit n, values while x > 2^300 (descending phase, typical = MME statistics)")
vals = []
for _ in range(60):
    x = random.getrandbits(3000) | (1 << 2999)
    first_odd = False
    while x > (1 << 300):
        if x & 1: first_odd = True
        if first_odd: vals.append((x % 8, x % 27, x & 1))
        x = (3 * x + 1) // 2 if x & 1 else x // 2
stats(vals, "real orbits (descending phase)")

print("(B) genuine integer segments n = r_w following model growing words (K = 12000 steps each)")
fams = [("Bernoulli(0.65) words", None, 0.65),
        ("full Collatz h+ measure (E[g] >= 0.01)", debruijn(3), None),
        ("YAH 4.14 h+ measure", debruijn(3, residue_forbidden([5, 7], 3)), None),
        ("test (a) {4,7,13} mod 16 h+ measure", debruijn(4, residue_forbidden([4, 7, 13], 4)), None),
        ("test (b) {101,100} h+ measure", blocks_graph([(1, 0, 1), (1, 0, 0)]), None)]
K = 12000
for lab, G, p in fams:
    if G is None: w = (rng.random(K) < p).astype(np.int8)
    else: w = sample_word(best_scc(maxent(G, [lambda b, key: growth(b)], [0.01])), K, rng)
    n = r_w(list(map(int, w))); x = n; vals = []; ok = True; first_odd = False
    for k in range(K):
        if (x & 1) != w[k]: ok = False
        if x & 1: first_odd = True
        if first_odd and k > 200: vals.append((x % 8, x % 27, x & 1))
        x = (3 * x + 1) // 2 if x & 1 else x // 2
    stats(vals, lab + (" [follows word: OK]" if ok else " [MISMATCH]"))
    # same statistics from the 2-adic model with the 3-adic coordinate evolved by the IFS y -> (3^e y + e)/2 mod 27
    y = 1; mv = []
    for k in range(K):
        e = int(w[k])
        if k > 200: mv.append((0, y, e))
        y = ((3 * y + 1) * 14) % 27 if e else (y * 14) % 27     # 14 = 2^{-1} mod 27
    m3 = Counter(v % 3 for _, v, _ in mv); tot = sum(m3.values())
    print(f"  {'   2-adic model + IFS 3-adic coordinate':58s} x mod 3 = {np.round([m3[i] / tot for i in range(3)], 4).tolist()} (identical by the exact identity)")

print("(C) ensemble of all x in [2^(L-1), 2^L), L = 20: I(future word of length Hf ; x mod 3^s) -- integrality couples")
print("    2-adic future and 3-adic past only once Hf + s*log2(3) approaches the bit length L")
L = 20; xs = np.arange(1 << (L - 1), 1 << L, dtype=np.int64)
codes = np.zeros(len(xs), dtype=np.int64); cur = xs.copy()
for Hf in range(1, 31):
    codes = codes * 2 + (cur & 1)
    cur = np.where(cur & 1, (3 * cur + 1) // 2, cur // 2)
    if Hf in (4, 8, 12, 14, 16, 17, 18, 19, 20, 21, 22, 24, 26, 30):
        row = []
        for s in (1, 2, 3):
            q = 3 ** s; r = xs % q
            joint = codes * q + r
            Hr = H(np.bincount(r)); Hc = H(np.unique(codes, return_counts=True)[1]); Hj = H(np.unique(joint, return_counts=True)[1])
            row.append(f"s={s}: {Hc + Hr - Hj:.4f}/{Hr:.3f}")
        print(f"   Hf={Hf:2d}: " + "  ".join(row))
