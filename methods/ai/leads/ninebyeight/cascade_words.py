# cascade_words.py: which sign words survive in the real-only system for 9/8 below the threshold c* = 0.06246925...?
# Lists the distinct length-24 windows (positions 80..103) of admissible words of length 104 (+100 extension steps).
# If every window is periodic with period 2^m (m <= level), the real-only set below c* is a countable set of eventually
# periodic words, already excluded on the integer side by El Jaouhari's eventual-periodicity lemma.
import sys
from fractions import Fraction as Fr
def words(p, q, sigma, n, ext):
    a0, a1 = q * sigma, 1 - q * sigma
    def nxt(st, s):
        L, R = st
        if s == 0:
            if L > a0: return None
            return (p * L / q, p * min(R, a0) / q)
        if R < a1: return None
        return ((p * max(L, a1) - 1) / q, (p * R - 1) / q)
    memo = {}
    def surv(st, m):
        if m == 0: return True
        k = (st, m)
        if k not in memo:
            memo[k] = any(t is not None and surv(t, m - 1) for t in (nxt(st, 0), nxt(st, 1)))
        return memo[k]
    out = set()
    def rec(st, w):
        if len(w) == n:
            if surv(st, ext): out.add(w[80:104])
            return
        for s in (0, 1):
            t = nxt(st, s)
            if t is not None and surv(t, n - len(w) - 1): rec(t, w + str(s))
    rec((Fr(0), Fr(1)), "")
    return out
def period(w):
    for P in range(1, len(w) + 1):
        if all(w[i] == w[i + P] for i in range(len(w) - P)): return P
for sg in ["0.0600", "0.0622", "0.06245", "0.06246"]:
    W = words(9, 8, Fr(sg), 104, 100)
    per = sorted({period(w) for w in W})
    print(f"sigma={sg}: {len(W)} distinct windows w[80:104]; periods occurring: {per}; examples: {sorted(W)[:4]}")
