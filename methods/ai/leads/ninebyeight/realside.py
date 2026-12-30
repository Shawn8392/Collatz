# realside.py (agent "ninebyeight", 24 Dec 2026)
# Task 2: entropy of the REAL-side admissible set for ||zeta (p/q)^n|| <= sigma, p - q = 1 (9/8; control 3/2).
# For sigma < 1/p the digits c_n = q a_{n+1} - p a_n lie in {-1,0,1} and c_n = s_{n+1} - s_n with s_n = [delta_n < 0]
# (El Jaouhari, rStation 368, proof of Thm 1(b); re-derived here).  With f_n := s_n + q delta_n one gets
#     f_n = sum_k s_{n+k} q^k / p^(k+1)  in [0,1],     f_{n+1} = (p f_n - s_n)/q,
# and |delta_n| <= sigma  <=>  (s_n = 0 and f_n <= q sigma)  or  (s_n = 1 and f_n >= 1 - q sigma).
# So the real-only system = itineraries of the two-branch map F_0(f) = p f/q on J_0 = [0, q sigma],
# F_1(f) = (p f - 1)/q on J_1 = [1 - q sigma, 1].  For q sigma < 1/2 the branches are disjoint (deterministic map with
# a hole); for q sigma >= 1/2 they overlap (choice), which is El Jaouhari's Prop. 3 regime (sigma >= 1/(2q)).
# At sigma = 1/p: F_0(J_0) = F_1(J_1) = [0,1], so EVERY s in {0,1}^N is realized (full shift, entropy 1 bit/step).
# Counting: a word w is admissible iff the forward image interval I_w = [L,R] stays nonempty (overlap regime: every
# f in [0,1] continues, so this is exact) and, in the deterministic regime, survives EXT further steps.
# DP over distinct intervals (exact rationals; merged), multiplicities = number of words.  Entropy in bits per step
# (one step = one factor p/q; for 9/8 one step = one aligned 3x+1 block = 3 T-steps).
import sys, math
from fractions import Fraction as Fr
from functools import lru_cache

def run(p, q, sigma, N, EXT=0, rnd=None):
    a0, a1 = q * sigma, 1 - q * sigma            # J_0 = [0, a0], J_1 = [a1, 1]
    F0 = lambda f: p * f / q
    F1 = lambda f: (p * f - 1) / q
    def nxt(st, s):
        L, R = st
        if s == 0:
            if L > a0: return None
            L2, R2 = F0(L), F0(min(R, a0))
        else:
            if R < a1: return None
            L2, R2 = F1(max(L, a1)), F1(R)
        if rnd is not None:
            L2, R2 = round(float(L2), rnd), round(float(R2), rnd)
        return (L2, R2)
    surv_memo = {}
    def survives(st, m):
        if m == 0: return True
        key = (st, m)
        if key in surv_memo: return surv_memo[key]
        ok = False
        for s in (0, 1):
            t = nxt(st, s)
            if t is not None and survives(t, m - 1): ok = True; break
        surv_memo[key] = ok
        return ok
    start = (Fr(0), Fr(1)) if rnd is None else (0.0, 1.0)
    layer = {start: 1}
    counts, nstates = [], []
    for n in range(1, N + 1):
        new = {}
        for st, c in layer.items():
            for s in (0, 1):
                t = nxt(st, s)
                if t is None: continue
                new[t] = new.get(t, 0) + c
        if EXT:
            new = {st: c for st, c in new.items() if survives(st, EXT)}
        layer = new
        counts.append(sum(layer.values())); nstates.append(len(layer))
    return counts, nstates

def summarize(p, q, sigma, N, EXT, rnd=None, label=""):
    counts, ns = run(p, q, sigma, N, EXT, rnd)
    c = counts
    h_last = math.log2(c[-1] / c[-1 - N // 4]) / (N // 4) if c[-1 - N // 4] > 0 else float("nan")
    h_avg = math.log2(c[-1]) / N
    print(f"{label:>10s} p/q={p}/{q} sigma={float(sigma):.10f} q*sigma={float(q*sigma):.6f}  N={N} EXT={EXT}: "
          f"#words(N)={c[-1]:.4g} (N/2: {c[N//2-1]:.4g})  log2(#)/N={h_avg:.4f}  slope over last N/4={h_last:.4f}  states={ns[-1]}")
    return c

if __name__ == "__main__":
    print("== control 3/2 (Dubickas JNT 2006 constant c* = 0.238117..: zero entropy below, positive above, per frontier census)")
    for sg in ["0.2", "0.23", "0.238", "0.2381", "0.23812", "0.2382", "0.24", "0.245", "0.25", "0.26", "0.3", "1/3"]:
        summarize(3, 2, Fr(sg), 120, 120, label="3/2")
    print()
    print("== 9/8: cascade levels quoted by El Jaouhari: 1/17, 9/145=0.0620690, 0.0624003, 0.0624562, ... -> 0.0624693")
    for sg in ["1/17", "0.0600", "9/145", "0.0622", "0.0624", "0.06245", "0.06246", "0.062468", "0.06247", "0.062475",
               "0.06248", "0.0625"]:
        summarize(9, 8, Fr(sg), 300, 300, label="9/8")
