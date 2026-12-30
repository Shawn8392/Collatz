# cascade.py (agent b98proof): reconstruct the Dubickas/El Jaouhari cascade for ||zeta (9/8)^n|| <= sigma.
# Real side (re-derived): s_n = [delta_n < 0], c_n = 8a_{n+1} - 9a_n = s_{n+1} - s_n (valid for sigma < 1/9),
# f_n = s_n + 8 delta_n = sum_k s_{n+k} 8^k / 9^{k+1};  |delta_n| = f_n/8 if s_n = 0, (1 - f_n)/8 if s_n = 1.
# Claim checked here: level-k threshold sigma_k = max_n |delta_n| on the periodic word T_k^infty (T_k = Thue-Morse block
# of length 2^k), and c* = sup_n |delta_n| on the Thue-Morse word t.  Exact rationals for the periodic words.
from fractions import Fraction as Fr
import math
def tm(n): return bin(n).count("1") & 1
def T(k): return [tm(i) for i in range(2 ** k)]
def periodic_max(v):
    P = len(v); best = None
    for n in range(P):
        w = v[n:] + v[:n]
        num = sum(Fr(w[i]) * Fr(8) ** i / Fr(9) ** (i + 1) for i in range(P))
        f = num / (1 - Fr(8, 9) ** P)          # f of the periodic word w^infty
        d = f / 8 if w[0] == 0 else (1 - f) / 8
        if best is None or d > best[0]: best = (d, n)
    return best
print("level k: word T_k^inf, exact max|delta| (sigma_k), float, argmax shift")
for k in range(0, 9):
    d, n = periodic_max(T(k))
    s = str(d) if k <= 3 else "(big rational)"
    print(f"k={k}: period {2**k:4d}: sigma_k = {s}  = {float(d):.13f}  at shift {n}")
# Thue-Morse word t (aperiodic): sup over n of |delta_n|, using 4000 terms (tail (8/9)^4000 negligible)
N = 1 << 14
t = [tm(i) for i in range(N + 4000)]
z = 8.0 / 9.0
# f_n by backward recursion f_n = (s_n + 8 f_{n+1})/9 starting from f = 0.5 far in the tail
f = [0.0] * (N + 4000)
acc = 0.5
for i in range(N + 3999, -1, -1):
    acc = (t[i] + 8 * acc) / 9; f[i] = acc
best = max(((f[n] / 8 if t[n] == 0 else (1 - f[n]) / 8), n) for n in range(N))
print(f"Thue-Morse word t: sup_n |delta_n| over n < {N}: {best[0]:.13f} at n = {best[1]}  (referee c* = 0.062469253571)")
# also the complement and shifts: by symmetry the same.  Which n attain near-max?
near = sorted(((f[n] / 8 if t[n] == 0 else (1 - f[n]) / 8), n) for n in range(N))[-8:]
print("top values:", [(round(a, 13), b) for a, b in near])
