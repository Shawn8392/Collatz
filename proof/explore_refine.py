"""Exploration (floats): Hercher-free candidates + elementary refinement of the least-member bound
(the chain targets show most minima are huge, so Lambda < (1 + |A|)/n_0 + tiny), then the chain-sum test."""
import math, sys, time
sys.path.insert(0, '/mnt/project-files/collatz/proof'); sys.path.insert(0, '/mnt/project-files/collatz')
from explore_chain_sum import chain, eta_min, hb, D, LN2, Decimal
d = float(D)
L71 = math.log2(2**71 + 2)

def refine(K, m, eta):
    lam = float(eta * LN2)
    x0 = float((Decimal(m) / (eta * LN2) + 1).ln() / LN2)
    for it in range(50):
        g, used = chain(x0, m)
        if K > sum(g):
            return True, x0, it, sum(g) / K, used
        S, A, epsB = 0.0, 0, 0.0
        for J in range(1, m):
            S += g[J - 1]
            t = (K - S) * (d - 1) / (d ** (m - J) - 1)
            if t <= L71:
                A += 1
            else:
                epsB += 0.0 if t > 1000 else 1 / (2 ** t - 1)
        if lam <= epsB:
            return False, x0, it, None, used
        hi = (1 + A) / (lam - epsB)
        if hi < 2**71 + 1:
            return True, x0, it, 'n0<2^71', used
        x1 = math.log2(hi + 1)
        if x1 > x0 - 1e-9:
            return False, x0, it, sum(g) / K, used
        x0 = x1

for m in range(int(sys.argv[1]), int(sys.argv[2]) + 1):
    t0 = time.time()
    c = Decimal(m) / ((2**71 + 1) * LN2)
    em = eta_min(10**30)
    U = (Decimal(m) / (em * LN2) + 1).ln() / LN2 * (D**m - 1) / (D - 1)
    cands, A = [], 1
    while A < int(U) + 1:
        B = min(int(U) + 1, max(2 * A, A + 10**6))
        cands += [(q, hb.ceil_(q * D) - q * D) for q in hb.hits(A, B, c)]
        A = B
    fails, how, maxused = [], {}, 0
    for K, eta in cands:
        ok, x0, it, r, used = refine(K, m, eta)
        maxused = max(maxused, used)
        if not ok:
            fails.append((K, round(x0, 2), r))
        else:
            key = 'n0' if r == 'n0<2^71' else ('chain' if it == 0 else 'refined+chain')
            how[key] = how.get(key, 0) + 1
    print(f"m={m}: cands={len(cands)} {how} fails={fails[:4]} maxN={maxused} ({time.time()-t0:.1f}s)", flush=True)
