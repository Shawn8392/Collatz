#!/usr/bin/env python3
"""Entropy-frontier test of PROVED residue-avoidance theorems (Nashida 2026, YAH 2023, fourier_wren 2026)
and calibration on OPEN ones.

Statement S(R, k, conv): "every non-convergent trajectory meets R (mod 2^k)", conv = 'T' (shortcut map
T(n) = n/2, (3n+1)/2) or 'C' (C(n) = n/2, 3n+1; for even r also forbid odd x with 3x+1 = r mod 2^k).
By Terras, n mod 2^k <-> first k T-parities, so the avoiding set is the shift of finite type X_F on
parity words with forbidden k-words F. On its de Bruijn graph (states = (k-1)-words) each step has
log2-growth g(1) = log2(3/2), g(0) = -1.

For each nontrivial SCC we report: size, branching (=> topological entropy > 0), sign of the max cycle
mean of g (Bellman-Ford positive-cycle test), and, if both hold ("entangled", Nashida's term),
h+ = min_{t>=0} log2 rho(A_t), A_t[u,v] = 2^(t g(e)) (variational principle; = max entropy of an
invariant measure with mean growth >= 0).  h+ > 0  <=>  some SCC is entangled (cycle means are never 0
since 3^a != 2^p).
Usage: python3 -I entangle_check.py   (runs the built-in list)"""
import sys, math, itertools
import numpy as np
import scipy.sparse as sp
import scipy.sparse.linalg as spla

G1, G0 = math.log2(1.5), -1.0

def tpar(n, k):
    w = 0
    for i in range(k):
        b = n & 1
        w |= b << (k - 1 - i)          # first parity = most significant bit of the k-word
        n = (3 * n + 1) // 2 if b else n // 2
    return w

def forbidden(R, k, conv):
    M = 1 << k
    F = set()
    for (r, mod) in R:                 # class r mod 'mod' (mod a power of 2 dividing 2^k)
        assert M % mod == 0
        for rr in range(r % mod, M, mod):
            F.add(tpar(rr, k))
            if conv == 'C' and rr % 2 == 0:
                for x in range(1, M, 2):
                    if (3 * x + 1) % M == rr:
                        F.add(tpar(x, k))
    return F

def build(F, k):
    n = 1 << (k - 1)
    W = np.arange(1 << k, dtype=np.int64)
    keep = np.ones(1 << k, dtype=bool)
    if F:
        keep[np.fromiter(F, dtype=np.int64)] = False
    W = W[keep]
    u = W >> 1                          # first k-1 bits
    v = W & (n - 1)                     # last k-1 bits
    b = W & 1                           # new parity bit
    return n, u, v, b

def scc_labels(n, u, v):
    A = sp.csr_matrix((np.ones(len(u)), (u, v)), shape=(n, n))
    nc, lab = sp.csgraph.connected_components(A, directed=True, connection='strong')
    return nc, lab

def positive_cycle(m, uu, vv, ww):
    """Bellman-Ford longest path from a virtual source: True iff a cycle of positive total weight exists."""
    d = np.zeros(m)
    for it in range(m + 1):
        cand = d[uu] + ww
        nd = d.copy()
        np.maximum.at(nd, vv, cand)
        if np.all(nd <= d + 1e-12):
            return False
        d = nd
    return True

def perron(m, uu, vv, vals):
    A = sp.csr_matrix((vals, (uu, vv)), shape=(m, m)) + sp.identity(m, format='csr')
    if m <= 400:
        ev = np.linalg.eigvals(A.toarray())
        return max(ev.real) - 1.0
    x = np.ones(m) / m
    lam = 0.0
    for it in range(20000):            # power iteration on A + I (aperiodic, same Perron vector)
        y = A @ x
        s = y.sum()
        y /= s
        if it > 50 and np.abs(y - x).max() < 1e-13:
            lam = s; break
        x = y; lam = s
    return lam - 1.0

def analyse(label, R, k, conv, compute_hplus=True):
    F = forbidden(R, k, conv)
    n, u, v, b = build(F, k)
    nc, lab = scc_labels(n, u, v)
    w = np.where(b == 1, G1, G0)
    res = []
    same = lab[u] == lab[v]
    for c in np.unique(lab[u[same]]):
        sel = same & (lab[u] == c)
        nodes = np.unique(np.concatenate([u[sel], v[sel]]))
        m = len(nodes)
        loc = -np.ones(n, dtype=np.int64); loc[nodes] = np.arange(m)
        uu, vv, ww = loc[u[sel]], loc[v[sel]], w[sel]
        ne = len(uu)
        branching = ne > m              # strongly connected and more edges than nodes  <=>  not a single cycle
        pos = positive_cycle(m, uu, vv, ww)
        hp = None
        if branching and pos and compute_hplus:
            f = lambda t: math.log2(perron(m, uu, vv, 2.0 ** (t * ww)))
            lo, hi = 0.0, 40.0
            for _ in range(60):
                a = lo + (hi - lo) * 0.382; bb = lo + (hi - lo) * 0.618
                if f(a) < f(bb): hi = bb
                else: lo = a
            hp = max(0.0, min(f(0.0), f(0.5 * (lo + hi))))
        res.append((m, ne, branching, pos, hp))
    ent = [r for r in res if r[2] and r[3]]
    hplus = max([r[4] for r in ent if r[4] is not None], default=None) if ent else 0.0
    growing_scc = any(r[3] for r in res)
    verdict = 'ENTANGLED (h+>0)' if ent else ('h+=0: growing SCCs are single cycles' if growing_scc else 'no growing SCC')
    hs = '-' if hplus is None else f'{hplus:.4f}'
    print(f'{label:62s} k={k:2d} conv={conv} |F|={len(F):5d} SCCs={len(res):4d}  {verdict:40s} h+={hs}')
    sys.stdout.flush()
    return ent, hplus

if __name__ == '__main__':
    print('# Calibration: OPEN statements (expected entangled; frontier.md values per T-step: 0.703, 0.694, 0.359, 0.321, 0.1436)')
    analyse('YAH 4.11 avoid 1 mod 8 [open]', [(1, 8)], 3, 'C')
    analyse('YAH 4.12 avoid 5 mod 8 [open]', [(5, 8)], 3, 'C')
    analyse('YAH 4.13 avoid 7 mod 8 [open]', [(7, 8)], 3, 'C')
    analyse('YAH 4.14 avoid 5,7 mod 8 [open]', [(5, 8), (7, 8)], 3, 'C')
    analyse('test (a) as labelled in BRIEF: T avoids 4,7,13 mod 16', [(4, 16), (7, 16), (13, 16)], 4, 'T')
    analyse('test (a) C-convention: C avoids 4,7,13 mod 16', [(4, 16), (7, 16), (13, 16)], 4, 'C')
    analyse('test (a) same, T-form: T avoids 1,4,7,13 mod 16', [(1, 16), (4, 16), (7, 16), (13, 16)], 4, 'T')
    analyse('SAT toy: avoid 1,7,13 mod 16 (all odd, T=C)', [(1, 16), (7, 16), (13, 16)], 4, 'T')
    print('# Calibration: PROVED by YAH (expected not entangled)')
    for r in range(4):
        analyse(f'YAH 4.9 avoid {r} mod 4 [proved]', [(r, 4)], 2, 'C')
    for r in (2, 3, 4, 6):
        analyse(f'YAH 4.10 avoid {r} mod 8 [proved]', [(r, 8)], 3, 'C')
    analyse('YAH avoid 1,5 mod 8 [proved]', [(1, 8), (5, 8)], 3, 'C')
    analyse('YAH avoid 1,7 mod 8 [proved]', [(1, 8), (7, 8)], 3, 'C')
    print('# Nashida Part II Thm 8.2 (Lean-checked, T-orbits): expected not entangled if the frontier holds')
    analyse('411a: 1 mod 8 or 15 mod 64', [(1, 8), (15, 64)], 6, 'T')
    analyse('411b: 1 mod 8 or 60 mod 64', [(1, 8), (60, 64)], 6, 'T')
    analyse('412a: 5 mod 8 or 9 mod 16', [(5, 8), (9, 16)], 4, 'T')
    analyse('412b: 5 mod 8 or 11 mod 16', [(5, 8), (11, 16)], 4, 'T')
    analyse('413: 7 mod 8 or 4089 mod 4096', [(7, 8), (4089, 4096)], 12, 'T')
    analyse('414a: 5,7 mod 8 or 4089 mod 2^14', [(5, 8), (7, 8), (4089, 1 << 14)], 14, 'T')
    analyse('414b: 5,7 mod 8 or 10913 mod 2^14', [(5, 8), (7, 8), (10913, 1 << 14)], 14, 'T')
    print('# fourier_wren (rStation paper 32) "closure-new" certified sets, C-trajectories')
    analyse('avoid 9,15 mod 16', [(9, 16), (15, 16)], 4, 'C')
    analyse('avoid 11,15 mod 16', [(11, 16), (15, 16)], 4, 'C')
    analyse('avoid 27,28 mod 32', [(27, 32), (28, 32)], 5, 'C')
