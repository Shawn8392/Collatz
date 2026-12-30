#!/usr/bin/env python3
"""Test 1 (transfer.md): 3-adic Syracuse measure vs controls.
X = 2^{-a}(s + p X'), a ~ weights w_a (Geom(2) unless stated), X' an independent copy.
Law P_k of X mod p^k computed exactly (a truncated at AMAX) by forward push.
Outputs per level k: Shannon entropy deficit k*log2(p) - H(P_k); collision entropy deficit;
M_k = max_{u unit} |F_k(u)| (F_k = Fourier transform of P_k); RMS_k over units;
osc_{k-1,k} = sum_y |P_k(y) - P_{k-1}(y mod p^{k-1})/p| (Tao's fine-scale mixing quantity).
Usage: syrac.py p s kmax wtype   (wtype: geom | two)"""
import sys, numpy as np
p, s, kmax, wtype = int(sys.argv[1]), int(sys.argv[2]), int(sys.argv[3]), sys.argv[4]
AMAX = 56
if wtype == 'geom':
    A = np.arange(1, AMAX + 1); W = 0.5 ** A; W /= W.sum()
elif wtype == 'two':      # a uniform on {1,2}: entropy 1 bit < log2 3 (must fail)
    A = np.array([1, 2]); W = np.array([0.5, 0.5])
print(f"# p={p} s={s:+d} weights={wtype} H(a)={-(W*np.log2(W)).sum():.4f} bits, log2 p={np.log2(p):.4f}")
print("# k  Hdef  H2def  M_k  RMS_k  osc(k-1,k)  M_k^(1/k)")
P = np.array([1.0])            # law mod p^0
for k in range(1, kmax + 1):
    N = p ** k; Nm = p ** (k - 1)
    x = np.arange(Nm, dtype=np.int64)
    Pk = np.zeros(N)
    inv2 = pow(2, -1, N)
    for a, w in zip(A, W):
        ia = pow(inv2, int(a), N)
        y = (ia * ((s + p * x) % N)) % N
        Pk += np.bincount(y, weights=w * P, minlength=N)
    Pk /= Pk.sum()
    nz = Pk[Pk > 0]
    H = -(nz * np.log2(nz)).sum(); H2 = -np.log2((Pk ** 2).sum())
    lift = np.repeat(P[None, :], p, axis=0).ravel() / p   # index y = q*Nm + r -> P[r]/p
    osc = np.abs(Pk - lift).sum()
    F = np.abs(np.fft.fft(Pk))
    units = (np.arange(N) % p) != 0
    Mk = F[units].max(); rms = np.sqrt((F[units] ** 2).mean())
    print(f"{k:3d} {k*np.log2(p)-H:7.4f} {k*np.log2(p)-H2:7.4f} {Mk:.3e} {rms:.3e} {osc:.3e} {Mk**(1/k):.4f}", flush=True)
    P = Pk
