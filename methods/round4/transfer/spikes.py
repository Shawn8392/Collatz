#!/usr/bin/env python3
"""Checks for transfer.md: (i) local mass of the 3-adic Syracuse law P_k at the 3-adic points of
periodic a-patterns (cycles of the Syracuse map): -1 (a=1), 1 (a=2), -5/-7 (a=1,2), -17 cycle;
expanding patterns (3^p > 2^A) should be spikes (3^k P_k >> 1), contracting ones (positive cycle 1) not.
(ii) Cramer rates for A_k = a_1+..+a_k (Geom(2)) below c*k: c = log2 3 and the isolation threshold c0."""
import numpy as np, math
k = 13; p = 3; N = p ** k
A = np.arange(1, 57); W = 0.5 ** A; W /= W.sum()
P = np.array([1.0])
for j in range(1, k + 1):
    n = p ** j; x = np.arange(p ** (j - 1), dtype=np.int64); Pk = np.zeros(n); inv2 = pow(2, -1, n)
    for a, w in zip(A, W):
        y = (pow(inv2, int(a), n) * ((1 + p * x) % n)) % n
        Pk += np.bincount(y, weights=w * P, minlength=n)
    P = Pk / Pk.sum()
for name, q, odd, halv in (("-1 (a=1)", -1, 1, 1), ("+1 (a=2)", 1, 1, 2), ("-5 (a=1,2)", -5, 2, 3), ("-7 (a=2,1)", -7, 2, 3), ("-17 cycle", -17, 7, 11)):
    val = P[q % N] * N
    print(f"{name:12s} 3^k*P_k = {val:10.4g}   pattern ratio (3^p/2^A)^(k/p) = {(3**odd/2**halv)**(k/odd):10.4g}")
print("max 3^k P_k =", P.max() * N, " at residue", int(P.argmax()), "(-1 mod 3^k =", N - 1, ")")
def I(c):  # Cramer rate (nats/step) for P(A_k <= c k), Geom(2) steps
    t = math.log(c / (2 * (c - 1))); return -t * c + math.log(2 * math.exp(t) - 1)
f = lambda c: c * math.log(c) - (c - 1) * math.log(c - 1) - math.log(3)
lo, hi = 1.2, 2.0
for _ in range(60):
    mid = (lo + hi) / 2; lo, hi = (mid, hi) if f(mid) < 0 else (lo, mid)
print(f"I(log2 3) = {I(math.log2(3)):.4f} nats/level; isolation threshold c0 = {lo:.4f}, I(c0) = {I(lo):.4f} nats/level "
      f"=> per-level factor {math.exp(-I(lo)):.4f}, i.e. modulus^-{I(lo)/math.log(3):.4f}")
print("Renyi-2: sum_a 4^-a =", sum(4.0 ** -a for a in range(1, 80)), "(=1/3 => correlation dimension exactly 1)")
