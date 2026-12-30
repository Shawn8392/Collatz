"""Analysis helpers (agent m125-push): chain details and what-if placement for (m, K). Not part of the proof."""
import sys, bisect
from fractions import Fraction as Fr
ROOT = '/mnt/project-files/collatz/'
_argv = sys.argv; sys.argv = ['x']
sys.path.insert(0, ROOT + 'proof')
import verify_cycles3 as v
sys.argv = _argv
SC = v.SC; ONE = v.ONE

def ceil64(g):
    return -((-g) >> SC)

def setup():
    v.load_table(extra=True)
    v.load_m3()

def x0_rounds(m, K):
    """X0 per round of rule_out (as needs3.status) and verdict."""
    P = -((-K * v.D_LO.numerator) // v.D_LO.denominator)
    eta_lo = P - K * v.D_HI
    lam = eta_lo * v.LN2_LO
    hi = Fr(m) / lam
    out = []
    for rounds in range(20):
        H = -((-hi.numerator) // hi.denominator)
        X0 = (H ** 1024).bit_length() << (SC - 10)
        G = v.chain(X0, m)
        tot = sum(G)
        out.append((X0, tot / (K * ONE)))
        if K * ONE >= tot:
            return 'sum', out
        A, E, S = 0, Fr(0), 0
        for J in range(1, m):
            S += G[J - 1]
            num = K * ONE - S
            tf = num // (v.GEOM[m - J] * ONE) if num > 0 else 0
            tf = max(tf, v.target(K, S, J, m, G))
            if tf <= 71:
                A += 1
            else:
                E += Fr(1, 2 ** tf - 1) if tf < 4096 else Fr(1, 1 << 4095)
        if lam <= E:
            return 'none(E)', out
        hi2 = (1 + A) / (lam - E)
        if hi2 <= v.LO:
            return 'n0', out
        if hi2 >= hi:
            return 'stuck', out
        hi = hi2
    return 'rounds', out

def chain_detail(X0, m):
    """For each j: G[j], term used, lookup N (2-step, from G[j-2]) and table point used."""
    G = v.chain(X0, m)
    rows = []
    for j in range(m):
        if j == 0:
            rows.append((j, G[0], '-', None, None)); continue
        b1 = -((-v.DH * G[j - 1]) >> 128) - ONE + v.EPS
        b2 = b3 = None; L = P = None
        if j >= 2:
            L = ceil64(G[j - 2]); i = bisect.bisect_left(v.MN, L)
            if i < len(v.MN):
                P = v.MN[i]
                b2 = G[j - 2] + (-((-(v.DH - (1 << 128)) * v.MTAB[P]) >> 64)) - 2 * ONE + 2 * v.EPS
        if v.M3N and j >= 3:
            b3 = v.step3(G[j - 3])
        cands = [(b1, '1'), (b2, '2'), (b3, '3')]
        best = min((b, t) for b, t in cands if b is not None)
        rows.append((j, G[j], best[1], L, P))
    return G, rows

def snapshot():
    return dict(v.MTAB)

def restore(tab):
    v.MTAB.clear(); v.MTAB.update(tab); v.MN[:] = sorted(v.MTAB)

def add_model(points):
    """points: dict N -> M (model values)."""
    v.MTAB.update(points); v.MN[:] = sorted(v.MTAB)

def lookups_used(X0, m, lo, hi):
    """Lookups L = ceil(G[j-2]) for j in [2, m) with lo < L <= hi (the 2-step terms), in j order."""
    G = v.chain(X0, m)
    return [(j, ceil64(G[j - 2])) for j in range(2, m) if lo < ceil64(G[j - 2]) <= hi], G

def place_seq(X0, m, e_model, lo=131072, hi=7795643, skip=(), maxit=500, efun=None):
    """Sequential exact placement of model points at the 2-step lookups in (lo, hi]; returns dict of added points.
    efun(N) -> model excess (default e_model)."""
    added = {}
    for it in range(maxit):
        L, G = lookups_used(X0, m, lo, hi)
        todo = [(j, N) for j, N in L if N not in v.MTAB and j not in skip]
        if not todo:
            break
        j, N = todo[0]
        e = efun(N) if efun else e_model
        added[N] = N + e
        add_model({N: N + e})
    return added

def sum_ratio(X0, m, K):
    return sum(v.chain(X0, m)) / (K * ONE)

def place_seq_j(X0, m, e_model, lo=131072, hi=9000000, skip=(), maxit=500):
    """As place_seq, returning {j: N} (j = index whose 2-step term uses the lookup N = ceil(G[j-2]))."""
    added = {}
    for it in range(maxit):
        L, G = lookups_used(X0, m, lo, hi)
        todo = [(j, N) for j, N in L if N not in v.MTAB and j not in skip and j not in added]
        if not todo:
            break
        j, N = todo[0]
        added[j] = N
        add_model({N: N + e_model})
    return added

def icost(N):
    """indepM core-minutes (model: 80 min at 7.8M, ~N^2)."""
    return 80.0 * (N / 7.8e6) ** 2

def place_seq3(X0, m, e3, lo=3490, hi=10000, maxit=200):
    """Sequential exact placement of model M_3 points (N + e3) at the 3-step lookups ceil(G[j-3]) in (lo, hi]."""
    added = {}
    for it in range(maxit):
        G = v.chain(X0, m)
        todo = [(j, ceil64(G[j - 3])) for j in range(3, m) if lo < ceil64(G[j - 3]) <= hi and ceil64(G[j - 3]) not in v.M3TAB]
        if not todo:
            break
        j, N = todo[0]
        added[j] = N
        v.M3TAB[N] = N + e3; v.M3N[:] = sorted(v.M3TAB)
    return added
