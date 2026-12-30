# census_fracparts.py  (agent "frontier", 23 Dec 2026)
# Entropy of the "avoidance set" for pointwise theorems on fractional parts of xi*(s*p/q)^n.
#
# Setup.  x_n = xi*(s p/q)^n = g_n + f_n with g_n in Z and f_n in Y (a union of closed intervals; for statements
# about R/Z we take any fixed lift).  Then b_n := q g_{n+1} - s p g_n = s p f_n - q f_{n+1} is an integer, so
#      f_{n+1} = (s p f_n - b_n)/q .
# Integer side: every digit sequence b defines exactly one q-adic integer g_0 = -sum_k b_k q^k/(s p)^(k+1) whose
# orbit g_{n+1} = (s p g_n + b_n)/q stays in Z_q, so the integer side imposes no local constraint.  The pointwise
# theorem "no xi != 0 has f_n in Y for all n" therefore says that the q-adic Cantor set G(X_Y) contains no rational
# integer (apart from the trivial b = 0), where X_Y = {b : the real orbit stays in Y} is the avoidance subshift.
# We count N(n) = #{digit words of length n whose cylinder has nonempty interior}, exactly (Fractions).
# (1/n) log2 N(n) is a rigorous UPPER bound for h(X_Y) for every n (submultiplicativity); growth ratios estimate h.
from fractions import Fraction as Fr
import math

def count_words(Y, s, p, q, nmax, maxstates=300000):
    states = {(a, c): 1 for (a, c) in Y}
    ymin = min(a for a, c in Y); ymax = max(c for a, c in Y)
    N = [sum(states.values())]
    for n in range(1, nmax + 1):
        new = {}
        for (lo, hi), cnt in states.items():
            A, B = s * p * lo, s * p * hi
            if A > B: A, B = B, A
            for b in range(math.floor(A - q * ymax) - 1, math.ceil(B - q * ymin) + 2):
                u, v = (A - b) / q, (B - b) / q
                for (a, c) in Y:
                    L, H = max(u, a), min(v, c)
                    if L < H:
                        new[(L, H)] = new.get((L, H), 0) + cnt
        states = new
        N.append(sum(states.values()))
        if len(states) > maxstates:
            break
    return N, len(states)

def summary(N):
    n = len(N) - 1
    up = math.log2(N[n]) / n if N[n] > 0 else float('-inf')
    k = min(6, n // 2)
    rate = math.log2(N[n] / N[n - k]) / k if N[n - k] > 0 and N[n] > 0 else float('nan')
    return f"N(n) for n=0..{n} step 4: {N[::4]} | upper bound log2N(n)/n = {up:.4f} | growth rate last {k} steps = {rate:.4f} bits/step"

def golden_mean_words(n):
    a, b = 1, 2            # words of length 0,1 avoiding 11
    for _ in range(n - 1): a, b = b, a + b
    return b

if __name__ == "__main__":
    third = Fr(1, 3)
    print("=== A. FLP regime, xi(3/2)^n, Y=[s,s+l], l <= 1/p: max over a grid of 120 values of s ===")
    for ell in [Fr(3, 10), third - Fr(1, 1000), third]:
        worst = None
        for i in range(120):
            s0 = Fr(i, 120) + Fr(1, 977)          # generic-ish offsets
            N, ns = count_words([(s0, s0 + ell)], 1, 3, 2, 40)
            if worst is None or N[-1] > worst[1][-1]: worst = (s0, N)
        print(f"l={float(ell):.6f}: worst s={float(worst[0]):.5f}: {summary(worst[1])}")
    # l = 1/3 with an s giving an irrational rotation: Sturmian words, N(n) = n+1 expected for large n
    s_irr = Fr(int((5 ** 0.5 - 1) / 2 * 10**12), 10**12) / 3
    N, _ = count_words([(s_irr, s_irr + third)], 1, 3, 2, 40)
    print(f"l=1/3, s={float(s_irr):.6f}: {summary(N)}")
    print("=== B. Just above FLP: s=0, Y=[0,l], l=1/3+d (positive entropy for every d>0) ===")
    for d in [Fr(1, 10), Fr(1, 30), Fr(1, 100), Fr(1, 1000)]:
        ell = third + d
        N, ns = count_words([(Fr(0), ell)], 1, 3, 2, 60 if d >= Fr(1, 100) else 90)
        eps = (3 * ell - 1) / 2
        k0 = 0
        while Fr(1, 3) * Fr(2, 3) ** k0 > eps or ell * Fr(2, 3) ** k0 > eps: k0 += 1   # first FULL branch
        lo, hi = 1.0, 2.0                           # root of lam^k0 (lam-1) = 1 : full branches k >= k0 only
        for _ in range(100):
            mid = (lo + hi) / 2
            if mid ** k0 * (mid - 1) > 1: hi = mid
            else: lo = mid
        print(f"d={float(d):.4f}: {summary(N)} | lower bound from full branches k>={k0}: {math.log2(lo):.4f}")
    print("=== C. Mahler Z-numbers: Y=[0,1/2] (exact) vs Mahler's necessary condition (parity word avoids 11) ===")
    N, ns = count_words([(Fr(0), Fr(1, 2))], 1, 3, 2, 60)
    print(f"exact Z-shift: {summary(N)} ; log2(3/2) = {math.log2(1.5):.4f} (Flatto's theta)")
    G = [golden_mean_words(n) for n in range(1, 61)]
    print(f"golden mean: words(60) = {G[-1]}, rate = {math.log2(G[-1]/G[-7])/6:.4f} ; log2(phi) = {math.log2((1+5**0.5)/2):.4f} (Mahler's x^0.7)")
    w = (1,0,1,0,1); val = sum(Fr(b) * Fr(2, 3) ** k for k, b in enumerate(w)) / 3
    print(f"word 10101 avoids 11 but its cylinder has f_0 >= {float(val):.4f} > 1/2: golden mean is strictly larger")
    print("=== D. Akiyama-Frougny-Sakarovitch: Y=[0,1/3] u [2/3,1] (existence theorem, countably infinite set) ===")
    N, ns = count_words([(Fr(0), third), (Fr(2, 3), Fr(1))], 1, 3, 2, 22)
    print(f"AFS union: {summary(N)}  (full shift on 2 letters after recoding => h = 1)")
    print("=== E. Dubickas JNT 2006: limsup ||xi(3/2)^n|| >= E1(2/3)/3; Y=[-c,c] ===")
    psi = 1.0
    for i in range(12): psi *= 1 - (2 / 3) ** (2 ** i)
    E1 = (1 - (1 / 3) * psi) / (2 * (2 / 3))
    print(f"computed (1/3)E1(2/3) = {E1/3:.6f}  (Psi = Thue-Morse product prod(1-X^(2^i)))")
    for c in [Fr(2380, 10000), Fr(2382, 10000), Fr(25, 100), Fr(28, 100), Fr(30, 100), Fr(1, 3)]:
        N, ns = count_words([(-c, c)], 1, 3, 2, 48)
        print(f"c={float(c):.4f} (length {float(2*c):.4f}): {summary(N)}")
    print("=== F. Lu-Zheng 2026, negative base xi(-3/2)^n: no interval of length < 11/27 = 0.4074 ===")
    for ell in [Fr(40, 100), Fr(407, 1000), Fr(42, 100), Fr(45, 100)]:
        worst = None
        for i in range(60):
            s0 = Fr(i, 60) + Fr(1, 977)
            N, ns = count_words([(s0, s0 + ell)], -1, 3, 2, 36)
            if worst is None or N[-1] > worst[1][-1]: worst = (s0, N)
        print(f"l={float(ell):.4f}: worst s={float(worst[0]):.4f}: {summary(worst[1])}")
    print("=== G. Sharpness: Dubickas's constant c* = (1/3)E1(2/3) is the zero-entropy threshold of Y=[-c,c] ===")
    X = Fr(2, 3); psi = Fr(1)
    for i in range(9): psi *= 1 - X ** (2 ** i)
    cstar = (1 - (1 - X) * psi) / (2 * X) / 3
    print(f"c* = {float(cstar):.15f}")
    for e in [Fr(-1, 10**9), Fr(1, 10**9), Fr(1, 10**7)]:
        c = Fr(round((cstar + e) * 10**15), 10**15)
        N, ns = count_words([(-c, c)], 1, 3, 2, 256)
        rates = [round(math.log2(N[k] / N[k - 16]) / 16, 4) for k in range(64, 257, 64)]
        print(f"c = c* {'+' if e > 0 else '-'} {float(abs(e)):.0e}: N(256) = {N[-1]}, 16-step growth rates at n=64,128,192,256: {rates}")
    print("=== H. Mahler-type tests for g0 = 1..30: exact interval test vs the 11-avoidance (necessary) test ===")
    out = []
    for g0 in range(1, 31):
        lo, hi = Fr(g0), Fr(g0) + Fr(1, 2)     # Z-number must lie in the first half (Mahler eq. 11)
        n, dead_exact = 0, None
        while dead_exact is None and n < 400:
            n += 1
            lo, hi = lo * Fr(3, 2), hi * Fr(3, 2)
            g = lo.numerator // lo.denominator
            nlo, nhi = max(lo, Fr(g)), min(hi, Fr(g) + Fr(1, 2))
            if nlo >= nhi:
                g += 1; nlo, nhi = max(lo, Fr(g)), min(hi, Fr(g) + Fr(1, 2))
            if nlo >= nhi: dead_exact = n
            lo, hi = nlo, nhi
        g, k, prev, dead11 = g0, 0, g0 % 2, None
        while dead11 is None and k < 400:
            g = -((-3 * g) // 2); k += 1
            if prev and g % 2: dead11 = k
            prev = g % 2
        out.append((g0, dead_exact, dead11))
    print("(g0, first n where no Z-number survives, first n where M-orbit shows '11'):", out)
