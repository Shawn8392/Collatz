"""Exploration (floats): does the plain chain-sum test K > sum_{j<m} g_j(x0) rule out every candidate,
without the tree search and without Hercher's Thm 21 / Cor 17 (elementary bound n_0 < m/Lambda)?"""
import bisect, math, sys, time
sys.path.insert(0, '/mnt/project-files/collatz')
import blocker_search as bs, hercher_bootstrap as hb
from decimal import Decimal
D, LN2 = hb.DELTA, hb.LN2
d, eps = float(D), 2.0**-60
tab = bs.two_rise_table()
Ns = sorted(tab)
NMAX = Ns[-1]

def chain(x0, m):
    g, used = [x0], 0
    for j in range(1, m):
        b = d * g[j-1] - 1 + eps
        if j >= 2:
            i = bisect.bisect_left(Ns, math.ceil(g[j-2]))
            if i < len(Ns):
                b2 = g[j-2] + (d - 1) * tab[Ns[i]] - 2 + 2 * eps
                if b2 < b:
                    b, used = b2, max(used, Ns[i])
        g.append(b)
    return g, used

def eta_min(Q):
    return min(p - q * D for p, q in hb.UPPER if q < Q)

if __name__ == '__main__':
    mode = sys.argv[1] if len(sys.argv) > 1 else 'elem'
    m_lo, m_hi = int(sys.argv[2]), int(sys.argv[3])
    for m in range(m_lo, m_hi + 1):
        t0 = time.time()
        if mode == 'elem':
            c = Decimal(m) / ((2**71 + 1) * LN2)
            Q = 10**30
            em = eta_min(Q)
            U = (Decimal(m) / (em * LN2) + 1).ln() / LN2 * (D**m - 1) / (D - 1)
            assert U < Q
            cands = []
            A = 1
            stop = int(U) + 1
            while A < stop:
                B = min(stop, max(2 * A, A + 10**6))
                for q in hb.hits(A, B, c):
                    cands.append((q, hb.ceil_(q * D) - q * D))
                A = B
        else:
            cands = bs.all_survivors(m)
            U = hb.upper_bound(m)
        worst, fails, maxN = None, [], 0
        for K, eta in cands:
            if mode == 'elem':
                hi = Decimal(m) / (eta * LN2)
            else:
                hi = Decimal(bs.hi_bound(m, eta)); b21 = bs.hi_bound21(m, K, eta)
                if b21 and b21[0] < hi: hi = Decimal(b21[0])
            x0 = float((hi + 1).ln() / LN2)
            g, used = chain(x0, m)
            ratio = sum(g) / K
            if ratio >= 1: fails.append((K, x0, ratio))
            if worst is None or ratio > worst[0]: worst = (ratio, K, x0, used)
            maxN = max(maxN, used)
        print(f"m={m}: U={float(U):.3e} cands={len(cands)} worst sum/K={worst[0] if worst else None:.4f} "
              f"(K={worst[1] if worst else 0:.4e}, x0={worst[2] if worst else 0:.2f}, M used to N={worst[3] if worst else 0}) "
              f"maxN={maxN} fails={len(fails)} {fails[:3]} ({time.time()-t0:.1f}s)" if worst else
              f"m={m}: U={float(U):.3e} no candidates ({time.time()-t0:.1f}s)", flush=True)
