# Ansatz test: plug c^m = P_k(m)^s (Tao's Syracuse distribution mod 3^k, raised to a power s) into the
# Krasikov-Lagarias LP L_k^NT(lambda) and find the largest lambda (on a grid) for which c <= F_lambda(c) holds
# for every residue m = 2 mod 3^k.  Compare with the optimal lambda_k.  Also fit log c_opt ~ s log P.
import math, sys
import numpy as np
sys.path.insert(0, "/tmp/approaches_work")
from kl_vs_syrac import build, F, eigvec, syrac, lamk   # noqa: E402  (module prints a table when imported)

def lam_feasible(c, S, lo=1.0, hi=2.0, steps=60):
    # largest lam in [lo,hi] (bisection on min ratio, assuming one sign change) with min(F(c)/c) >= 1
    f = lambda lam: (F(c, lam, S) / c).min()
    if f(lo) < 1: return None
    for _ in range(steps):
        mid = 0.5 * (lo + hi)
        if f(mid) >= 1: lo = mid
        else: hi = mid
    return lo

print("\n=== ansatz c = P^s ===")
for k in [6, 7, 8, 9, 10]:
    m, S = build(k)
    P = syrac(k)[m]
    lk = lamk.get(k)
    if lk is None:
        lk = 1.7771263
    mm, copt, _, _ = eigvec(k, lk, iters=20000)
    s_fit = np.polyfit(np.log(P), np.log(copt), 1)[0]
    row = []
    for s in [0.5, 0.7, 0.8, 0.9, 1.0]:
        lam = lam_feasible(P**s, S)
        row.append(f"s={s}: " + ("infeasible" if lam is None else f"lam={lam:.5f} (gamma={math.log2(lam):.4f})"))
    print(f"k={k}: optimal lambda_k={lk:.5f} (gamma={math.log2(lk):.4f}); fitted slope log c_opt ~ {s_fit:.3f} log P; " + "; ".join(row), flush=True)
