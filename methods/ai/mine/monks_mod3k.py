#!/usr/bin/env python3
"""Frontier test of two PUBLISHED 3-adic residue theorems (Monks, Monks, Monks, Monks, Discrete Math. 313 (2013),
arXiv 1204.3904): (i) every forward T-orbit contains an element = 2 mod 9; (ii) every nontrivial cycle and
divergent orbit contains an element = 20 mod 27.

Model: the parity sequence of T is free (2-adic), and n mod 3^k is independent of n mod 2 (CRT), so
r_t = T^t(n) mod 3^k evolves as r -> r/2 (parity 0) or (3r+1)/2 (parity 1), mod 3^k.
"Avoid class c" = infinite paths in this 3^k-state labelled graph that never enter c.
On each nontrivial SCC we test: branching (positive entropy), positive cycle mean of
g(1)=log2(3/2), g(0)=-1, and h+ = min_{t>=0} log2 rho(A_t).  We also list the periodic parity words
of the zero-entropy growing SCCs and their 2-adic periodic points r_u = c_u/(2^p - 3^a) (rational):
a negative r_u means no positive integer can follow that cycle forever."""
import math, itertools
import numpy as np
from fractions import Fraction

G1, G0 = math.log2(1.5), -1.0

def graph(K, avoid):
    M = 3 ** K
    inv2 = pow(2, -1, M)
    E = []
    for r in range(M):
        if r in avoid: continue
        for b in (0, 1):
            s = (r * inv2) % M if b == 0 else ((3 * r + 1) * inv2) % M
            if s in avoid: continue
            E.append((r, s, b))
    return M, E

def sccs(n, E):
    adj = [[] for _ in range(n)]
    for u, v, b in E: adj[u].append(v)
    idx = [0]; index = [-1]*n; low = [0]*n; on = [False]*n; st = []; comps = []
    import sys
    sys.setrecursionlimit(10000)
    def strong(v):
        index[v] = low[v] = idx[0]; idx[0] += 1; st.append(v); on[v] = True
        for w in adj[v]:
            if index[w] == -1:
                strong(w); low[v] = min(low[v], low[w])
            elif on[w]: low[v] = min(low[v], index[w])
        if low[v] == index[v]:
            c = []
            while True:
                w = st.pop(); on[w] = False; c.append(w)
                if w == v: break
            comps.append(c)
    for v in range(n):
        if index[v] == -1: strong(v)
    return comps

def analyse(K, avoid, label):
    M, E = graph(K, avoid)
    out = []
    for comp in sccs(M, E):
        cs = set(comp)
        e = [(u, v, b) for u, v, b in E if u in cs and v in cs]
        if not e: continue
        m = len(comp); loc = {x: i for i, x in enumerate(comp)}
        def rho(t):
            A = np.zeros((m, m))
            for u, v, b in e: A[loc[u], loc[v]] += 2.0 ** (t * (G1 if b else G0))
            return max(abs(np.linalg.eigvals(A)))
        h = math.log2(rho(0.0))
        # max cycle mean via t -> large
        gmax = math.log2(rho(60.0)) / 60.0
        branching = len(e) > m
        hp = None
        if branching and gmax > 0:
            lo, hi = 0.0, 40.0
            f = lambda t: math.log2(rho(t))
            for _ in range(80):
                a = lo + (hi-lo)*0.382; bb = lo + (hi-lo)*0.618
                if f(a) < f(bb): hi = bb
                else: lo = a
            hp = max(0.0, min(f(0.0), f(0.5*(lo+hi))))
        word = None
        if not branching:   # single cycle: read off its parity word starting at min state
            start = min(comp); w = []; x = start
            nxt = {u: (v, b) for u, v, b in e}
            while True:
                v, b = nxt[x]; w.append(b); x = v
                if x == start: break
            word = ''.join(map(str, w))
        out.append((m, len(e), round(h, 4), round(gmax, 4), hp, word))
    ent = [o for o in out if o[4] is not None]
    print(f'{label}: SCCs (size, edges, h, gmax, h+, cycle word) = {out}')
    print(f'   -> {"ENTANGLED, h+ = %.4f" % max(o[4] for o in ent) if ent else "no entangled SCC (h+ = 0)"}')
    for o in out:
        if o[5]:
            w = o[5]; p = len(w); a = w.count('1')
            # periodic 2-adic point of the parity word u: x = T^p(x) = (3^a x + c_u)/2^p  ->  x = c_u/(2^p - 3^a)
            c = 0; ones = 0
            for i, bit in enumerate(w):
                if bit == '1':
                    # c accumulates: after processing, T^p(x) = (3^a x + c)/2^p with c = sum 3^(a-1-j) 2^(t_j)
                    pass
            # compute c_u directly
            x_coef, const = Fraction(1), Fraction(0)
            for bit in w:
                if bit == '1': x_coef, const = x_coef*Fraction(3, 2), (3*const + 1)/2
                else: x_coef, const = x_coef/2, const/2
            # x = x_coef*x + const  ->  x = const/(1 - x_coef)
            xr = const / (1 - x_coef)
            print(f'   cycle word {w} (p={p}, a={a}, mean growth {(a*math.log2(3)-p)/p:+.4f}/step): periodic 2-adic point {xr}')

if __name__ == '__main__':
    analyse(2, {2}, 'Monks (i): every T-orbit meets 2 mod 9 [proved 2013]')
    analyse(3, {20}, 'Monks (ii): every nontrivial cycle/divergent orbit meets 20 mod 27 [proved 2013]')
    print('# calibration: other single classes mod 27 (for comparison)')
    for c in range(27):
        M, E = graph(3, {c})
        # quick entangled test only
        pass
    for c in (2, 5, 8, 11, 14, 17, 23, 26):
        analyse(3, {c}, f'   avoid {c} mod 27')
