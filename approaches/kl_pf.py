# Krasikov-Lagarias LP L_k^NT(lambda) (Acta Arith 109 (2003), eqs (2.8)-(2.14)) recast as a nonlinear
# Perron-Frobenius problem: feasible  <=>  exists c>0 with c <= F_lam(c), where
#   F(c)_m = lam^-2 c_{4m} + [m=2 mod 9] lam^(a-2) cbar_{(4m-2)/3} + [m=8 mod 9] lam^(a-1) cbar_{(2m-1)/3},
#   cbar_{m'} = min over the 3 lifts of m' (mod 3^(k-1)) to mod 3^k.   a = log2(3).
# We estimate the cone spectral radius r(F_lam) by damped power iteration with Collatz-Wielandt bounds,
# and bisect on lam for r = 1.  (Floating point only: a sanity check, not a certificate.)
import numpy as np, sys, math
alpha = math.log2(3)
def build(k):
    N = 3**k; Nk1 = 3**(k-1)
    m = np.arange(2, N, 3, dtype=np.int64)           # residues = 2 mod 3, in [0, N)
    pos = -np.ones(N, dtype=np.int64); pos[m] = np.arange(len(m))
    i4 = pos[(4*m) % N]
    r9 = m % 9
    A2 = np.where(r9 == 2)[0]; t2 = ((4*m[A2]-2)//3) % Nk1
    A8 = np.where(r9 == 8)[0]; t8 = ((2*m[A8]-1)//3) % Nk1
    lifts = lambda t: np.stack([pos[t], pos[t+Nk1], pos[t+2*Nk1]])
    return len(m), i4, A2, lifts(t2), A8, lifts(t8)
def F(c, lam, S):
    n, i4, A2, L2, A8, L8 = S
    out = lam**-2 * c[i4]
    out[A2] += lam**(alpha-2) * c[L2].min(axis=0)
    out[A8] += lam**(alpha-1) * c[L8].min(axis=0)
    return out
def radius_bounds(lam, S, iters=4000, c=None):
    n = S[0]
    c = np.ones(n) if c is None else c
    lo = hi = None
    for it in range(iters):
        f = F(c, lam, S)
        q = f / c
        lo, hi = q.min(), q.max()
        if hi - lo < 1e-12 or lo > 1 or hi < 1: break
        c = 0.5*(c + f/ (0.5*(lo+hi)))
        c /= c.max()
    return lo, hi, c
def lam_k(k, tol=1e-9):
    S = build(k)
    a, b = 1.0, 2.0
    c = None
    while b - a > tol:
        mid = 0.5*(a+b)
        lo, hi, c = radius_bounds(mid, S, c=c)
        if lo >= 1: a = mid      # certificate-like: F(c) >= c  (feasible)
        elif hi < 1: b = mid     # infeasible
        else:
            # undecided: use midpoint of bounds
            if 0.5*(lo+hi) >= 1: a = mid
            else: b = mid
    return a
table2 = {2:0.4365880,3:0.6112620,4:0.6891080,5:0.7335790,6:0.7608180,7:0.7825670,8:0.8031960,9:0.8168300,10:0.8295450,11:0.8417560}
kmax = int(sys.argv[1]) if len(sys.argv) > 1 else 8
for k in range(2, kmax+1):
    lam = lam_k(k)
    g = math.log2(lam)
    ref = table2.get(k)
    print(f"k={k:2d}  lambda_k~{lam:.7f}  gamma_k~{g:.7f}   KL Table 2: {ref}", flush=True)
