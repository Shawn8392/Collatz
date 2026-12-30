#!/usr/bin/env python3
"""Entropy-frontier test on every residue theorem in Tables 1-2 of Monks-Monks-Monks-Monks (arXiv 1204.3904):
'every divergent T-orbit meets S' with S = {a_1..a_k mod d}, any d.
Itinerary graph for d = 2^n * m (m odd): state = (x mod m, next n parities); x mod 2^n is the Terras inverse
of the parity window.  Edge label = current parity p; g(1)=log2(3/2), g(0)=-1.  States with x mod d in S removed.
h+ > 0 iff some SCC branches (edges > nodes) and has a cycle of positive mean (Karp).  h+ value by pressure duality
h+ = min_{t>=0} log2 rho(A_t), A_t = sum_e 2^{t g(e)}.
Usage: python3 monks_tables.py SETS.json   (SETS.json written by parse_monks_tables.py: integers only)"""
import sys, json, math
import numpy as np

G1, G0 = math.log2(1.5), -1.0

def T(x):
    return x // 2 if x % 2 == 0 else (3 * x + 1) // 2

def terras_word(r, n):
    w, x = [], r
    for _ in range(n):
        w.append(x & 1); x = T(x)
    return tuple(w)

def build(S, d):
    n = 0
    while d % (2 ** (n + 1)) == 0: n += 1
    m = d // 2 ** n
    inv2 = pow(2, -1, m) if m > 1 else 0
    word2res = {terras_word(r, n): r for r in range(2 ** n)}
    assert len(word2res) == 2 ** n
    words = list(word2res)
    def crt(r2, rm):
        for x in range(rm, d, m) if m > 1 else range(r2, d, 2 ** n):
            if x % (2 ** n) == r2 and (m == 1 or x % m == rm): return x
    nodes = [(rm, w) for rm in range(m) for w in (words if n else [()])]
    idx = {s: i for i, s in enumerate(nodes)}
    bad = set()
    for (rm, w) in nodes:
        x = crt(word2res[w] if n else 0, rm) if (n or m > 1) else 0
        if x % d in S: bad.add(idx[(rm, w)])
    edges = []  # (u, v, parity)
    for (rm, w) in nodes:
        u = idx[(rm, w)]
        if u in bad: continue
        for p in ((w[0],) if n else (0, 1)):
            rm2 = (rm * inv2) % m if p == 0 else ((3 * rm + 1) * inv2) % m if m > 1 else 0
            for b in ((0, 1) if n else (None,)):
                w2 = (w[1:] + (b,)) if n else ()
                v = idx[(rm2, w2)]
                if v not in bad: edges.append((u, v, p))
    return len(nodes), edges

def sccs(N, edges):
    adj = [[] for _ in range(N)]; radj = [[] for _ in range(N)]
    for u, v, _ in edges: adj[u].append(v); radj[v].append(u)
    order, seen = [], [False] * N
    for s in range(N):
        if seen[s]: continue
        stack = [(s, 0)]; seen[s] = True
        while stack:
            u, i = stack.pop()
            if i < len(adj[u]):
                stack.append((u, i + 1)); v = adj[u][i]
                if not seen[v]: seen[v] = True; stack.append((v, 0))
            else: order.append(u)
    comp, c = [-1] * N, 0
    for s in reversed(order):
        if comp[s] >= 0: continue
        stack = [s]; comp[s] = c
        while stack:
            u = stack.pop()
            for v in radj[u]:
                if comp[v] < 0: comp[v] = c; stack.append(v)
        c += 1
    return comp, c

def karp_max_mean(nodes, es):
    # max cycle mean of a strongly connected component (Karp), weights g
    loc = {u: i for i, u in enumerate(nodes)}; k = len(nodes)
    NEG = -1e18
    D = np.full((k + 1, k), NEG); D[0, :] = 0.0
    for j in range(1, k + 1):
        for u, v, p in es:
            w = G1 if p else G0
            if D[j - 1, loc[u]] > NEG / 2:
                D[j, loc[v]] = max(D[j, loc[v]], D[j - 1, loc[u]] + w)
    best = NEG
    for v in range(k):
        if D[k, v] <= NEG / 2: continue
        best = max(best, min((D[k, v] - D[j, v]) / (k - j) for j in range(k) if D[j, v] > NEG / 2))
    return best

def hplus(nodes, es):
    loc = {u: i for i, u in enumerate(nodes)}; k = len(nodes)
    def P(t):
        A = np.zeros((k, k))
        for u, v, p in es: A[loc[u], loc[v]] += 2.0 ** (t * (G1 if p else G0))
        return math.log2(max(abs(np.linalg.eigvals(A))))
    a, b = 0.0, 30.0; gr = (math.sqrt(5) - 1) / 2
    c, e = b - gr * (b - a), a + gr * (b - a)
    for _ in range(80):
        if P(c) < P(e): b = e
        else: a = c
        c, e = b - gr * (b - a), a + gr * (b - a)
    return min(P(0.0), P((a + b) / 2))

def analyse(S, d):
    N, edges = build(set(S), d)
    comp, C = sccs(N, edges)
    out = {'entangled': False, 'hplus': 0.0, 'max_branching_scc_h': 0.0, 'growing_single_cycles': 0}
    for c in range(C):
        nodes = [u for u in range(N) if comp[u] == c]
        es = [(u, v, p) for (u, v, p) in edges if comp[u] == c and comp[v] == c]
        if not es: continue
        mm = karp_max_mean(nodes, es)
        if len(es) == len(nodes):
            if mm > 1e-12: out['growing_single_cycles'] += 1
            continue
        h0 = hplus(nodes, []) if False else None
        if mm > 1e-12:
            out['entangled'] = True
            out['hplus'] = max(out['hplus'], hplus(nodes, es))
    return out

def main():
    sets = json.load(open(sys.argv[1]))
    controls = [('YAH 4.11 avoid 1 mod 8 [open]', [1], 8), ('YAH 4.12 avoid 5 mod 8 [open]', [5], 8),
                ('YAH 4.13 avoid 7 mod 8 [open]', [7], 8), ('YAH 4.14 avoid 5,7 mod 8 [open]', [5, 7], 8),
                ('SAT toy avoid 1,7,13 mod 16 [open]', [1, 7, 13], 16),
                ('Monks Cor 5.8: 2 mod 9 [proved]', [2], 9), ('Monks Thm 6.4: 20 mod 27 [proved]', [20], 27),
                ('control avoid 2 mod 27 [not in tables]', [2], 27), ('control avoid 0 mod 7 [not in tables]', [0], 7),
                ('control avoid 3 mod 7', [3], 7), ('control avoid 6 mod 7 (=-1)', [6], 7)]
    print('# Controls (expected: YAH open values 0.7029 0.6942 0.3592 0.3209; SAT toy 0.1566; Monks proved -> 0)')
    for name, S, d in controls:
        r = analyse(S, d)
        print(f"{name:45s} entangled={r['entangled']!s:5s} h+={r['hplus']:.4f} growing single cycles={r['growing_single_cycles']}")
    for key in ('table1_strongly_sufficient', 'table2_forward_sufficient'):
        bad, total = [], 0
        for S, d in sets[key]:
            total += 1
            r = analyse(S, d)
            if r['entangled']: bad.append((S, d, round(r['hplus'], 4)))
        print(f'# {key}: {total} sets, h+ = 0 for {total - len(bad)}; entangled: {bad}')

if __name__ == '__main__':
    main()
