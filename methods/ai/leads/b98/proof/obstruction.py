# obstruction.py (agent b98proof): Theorem 1 check.  For s = tau^K(y) (tau = Thue-Morse substitution 0->01, 1->10),
# y in {0,1}^N arbitrary, the worst window value sup_y max_n |delta_n(s)| is a finite max over the in-block position i:
#   f_n = P_i(b) + z^(M-i) f(tau^K(S^{j+1} y)),  f(tau^K(y')) ranges over [f(T_K^inf), f(Tbar_K^inf)] (B_K > 0),
# so the worst future is Tbar_K^inf when s_n = 0 and T_K^inf when s_n = 1 (complement symmetry handles b = 1).
# rho'_K := that max (exact rational).  Claim: rho'_K = f(T_K Tbar_K^inf)/8 (attained at i = 0) and
#   c* < rho'_K <= c* + z^(M+1)/8   (proved bound), z = 8/9, M = 2^K.
# Also checks: B_K = (1/9) prod_{j<K} (1 - z^(2^j)) > 0.
from fractions import Fraction as Fr
import math
z = Fr(8, 9)
def tm(n): return bin(n).count("1") & 1
def f_eventually_periodic(prefix, period):
    # f(w) = sum_k w_k z^k / 9 for w = prefix + period^inf
    a = sum(Fr(c) * z ** k for k, c in enumerate(prefix)) / 9
    P = len(period)
    b = sum(Fr(c) * z ** k for k, c in enumerate(period)) / 9 / (1 - z ** P)
    return a + z ** len(prefix) * b
cstar = Fr(1, 16) - Fr(1, 144) * math.prod([1 - float(z) ** (2 ** j) for j in range(40)])
print(f"c* (product formula, float) = {float(cstar):.16f}")
for K in range(0, 9):
    M = 2 ** K
    T = [tm(i) for i in range(M)]; Tb = [1 - c for c in T]
    best = None
    for i in range(M):
        if T[i] == 0:
            f = f_eventually_periodic(T[i:], Tb); val = f / 8
        else:
            f = f_eventually_periodic(T[i:], T); val = (1 - f) / 8
        if best is None or val > best[0]: best = (val, i)
    rho_i0 = f_eventually_periodic(T, Tb) / 8
    BK = Fr(1, 9) * math.prod([1 - z ** (2 ** j) for j in range(K)]) if K > 0 else Fr(1, 9)
    bound = float(cstar) + float(z) ** (M + 1) / 8
    print(f"K={K} M={M:3d}: rho'_K = {float(best[0]):.16f} at i={best[1]:3d}; f(T_K Tbar_K^inf)/8 = {float(rho_i0):.16f}; "
          f"rho'_K - c* = {float(best[0]) - float(cstar):.3e}; proved bound c*+z^(M+1)/8 - c* = {float(z)**(M+1)/8:.3e}; "
          f"B_K = {float(BK):.6e} (>0: {BK > 0})")
