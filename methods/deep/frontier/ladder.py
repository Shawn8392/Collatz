# ladder.py  (agent "frontier", 23 Dec 2026)  --  the h+ ladder of baby Collatz statements near h+ = 0.
# h+ = sup{ h(mu) : mu ERGODIC, mean log2-growth >= 0 }  (bits per T-step).  For an SFT this is computed per strongly
# connected component (hplus.py); for a renewal system (free concatenations of blocks) it is inf_{t>=0} s(t), where
# sum_b 2^{-s*len(b) + t*g(b)} = 1  (renewal systems are irreducible, so the Lagrangian value equals the ergodic one).
# Part A: YAH-type statements "every nonconvergent C-trajectory meets R (mod 2^k)" for k = 3..6, small R.
# Part B: block (figure-eight) families: one expanding cycle c plus one contracting excursion d, or 4.14 sub-shifts
#         E^{m1} C^j E^{m2} C^j ... with all m_i >= M  (E = T-word 101 = (9m+1)/8 step, C = 10 = 3m/4 step).
import sys, os, math, itertools
import numpy as np
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from hplus import forbidden, graph, analyse

L23 = math.log2(1.5)

def hplus_R(R, k):
    n, E = graph(forbidden(R, k), k)
    res = analyse(n, E)
    hp = [r[3] for r in res if r[3] is not None]
    return (max(hp) if hp else None), res

def partA():
    print("=== Part A: YAH-type residue statements (C-trajectory avoids every class in R mod 2^k) ===")
    for k, maxsize in [(3, 8), (4, 4), (5, 2), (6, 1)]:
        M = 1 << k; stats = {'none': 0, 'zero': 0, 'pos': 0}; small = []; allpos = []
        for size in range(1, maxsize + 1):
            for R in itertools.combinations(range(M), size):
                hp, res = hplus_R(list(R), k)
                if hp is None: stats['none'] += 1
                elif hp < 1e-9: stats['zero'] += 1
                else:
                    stats['pos'] += 1; allpos.append((hp, R))
                    if hp < 0.1: small.append((round(hp, 4), R))
        allpos.sort()
        print(f"mod {M}, |R| <= {maxsize}: {sum(stats.values())} statements; no growing SCC: {stats['none']}, h+ = 0: "
              f"{stats['zero']}, h+ > 0: {stats['pos']}; smallest positive h+: {[(round(a, 4), b) for a, b in allpos[:6]]}")
        print(f"    statements with 0 < h+ < 0.1: {len(small)}; first ones: {sorted(small)[:12]}")

def renewal_hplus(blocks, tmax=60.0):
    """blocks: list of (length, log2-growth) with unbounded families given as generators truncated far out.
    returns (h_top, h+) for the free concatenation system."""
    Ls = np.array([l for l, g in blocks], dtype=float); Gs = np.array([g for l, g in blocks], dtype=float)
    def s_of_t(t):
        lo, hi = 0.0, 4.0
        for _ in range(100):
            mid = 0.5 * (lo + hi)
            e = (-mid * Ls + t * Gs) * math.log(2.0); m = e.max()
            if m + math.log(np.exp(e - m).sum()) > 0: lo = mid      # sum 2^(...) > 1
            else: hi = mid
        return 0.5 * (lo + hi)
    if max(g / l for l, g in blocks) <= 0: return s_of_t(0.0), None
    lo, hi = 0.0, tmax
    for _ in range(100):
        a = lo + 0.382 * (hi - lo); b = lo + 0.618 * (hi - lo)
        if s_of_t(a) < s_of_t(b): hi = b
        else: lo = a
    return s_of_t(0.0), min(s_of_t(0.0), s_of_t(0.5 * (lo + hi)))

def word_growth(w):
    return sum(L23 if ch == '1' else -1.0 for ch in w)

def partB():
    print("=== Part B: block families (renewal systems) ===")
    GE, GC = math.log2(9 / 8), math.log2(3 / 4)
    print("B1. Sub-statements of YAH 4.14: H-itineraries E^{m1} C^j E^{m2} C^j ... with every m_i >= M (E=101, C=10).")
    print("    block = E^m C^j, length 3m+2j T-steps, growth m*log2(9/8) + j*log2(3/4); 4.14 itself (all words) has h+ = 0.3209")
    for j in [1, 2, 3]:
        row = []
        for M in [1, 2, 3, 5, 8, 13, 21, 34]:
            blocks = [(3 * m + 2 * j, m * GE + j * GC) for m in range(M, M + 4000)]
            h, hp = renewal_hplus(blocks)
            row.append(f"M={M}:{hp:.4f}")
        print(f"    C-runs of length exactly j={j}: h+ = " + ", ".join(row))
    print("B2. Figure-eights X(c,d): parity sequence = free concatenation of an expanding cycle word c and an excursion d.")
    cycles = {'-1 cycle  c=1': '1', '-5 cycle  c=101': '101', '-17 cycle c=11110111000': '11110111000'}
    for name, c in cycles.items():
        row = []
        for j in [2, 3, 4, 6, 8, 12, 16, 24]:
            d = '1' + '0' * j
            if c == '1': d = '0' * j          # for c = 1 the excursion is a 0-run of length exactly j
            blocks = [(len(c), word_growth(c)), (len(d), word_growth(d))]
            h, hp = renewal_hplus(blocks)
            row.append(f"j={j}:{hp:.4f}" if hp is not None else f"j={j}:none")
        exc = "d=0^j" if c == '1' else "d=10^j"
        print(f"    {name:26s} (growth {word_growth(c)/len(c):+.4f} bits/step), {exc}: h+ = " + ", ".join(row))
    print("B3. Same, but c-runs must have length >= M (blocks c^m d, m >= M), c = 101, d = 100:")
    c, d = '101', '100'
    row = []
    for M in [1, 2, 4, 8, 16, 32, 64]:
        blocks = [(len(c) * m + len(d), m * word_growth(c) + word_growth(d)) for m in range(M, M + 6000)]
        h, hp = renewal_hplus(blocks)
        row.append(f"M={M}:{hp:.4f}")
    print("    h+ = " + ", ".join(row))

if __name__ == "__main__":
    partB()
    partA()
