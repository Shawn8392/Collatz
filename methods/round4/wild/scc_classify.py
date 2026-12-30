# scc_classify.py (round4/wild, 27 Dec 2026)
# For P(S) mod 16 with S a set of odd residues: bad SFT = T-parity words avoiding the 4-words Tpar(r,4), r in S.
# For every SCC of the de Bruijn graph (states = 3-blocks, edges = allowed 4-blocks) report:
#   topological entropy (log2 spectral radius), min and max cycle mean of the drift g (g(1)=log2(3/2), g(0)=-1),
#   and the class: CONTRACTING (max mean < 0), MIXED (min < 0 < max), EXPANDING (min > 0), TRIVIAL (single cycle).
# Also block shifts (A_3 blocks, test (b) blocks) via a prefix-tree graph.
import itertools, math, sys
import numpy as np
L3 = math.log2(3.0); G1 = L3 - 1.0

def Tpar(n, k):
    w = []
    for _ in range(k):
        w.append(n & 1); n = (3 * n + 1) // 2 if n & 1 else n // 2
    return tuple(w)

def debruijn_graph(S, M=4):
    F = {Tpar(r, M) for r in S}
    states = list(itertools.product((0, 1), repeat=M - 1)); idx = {s: i for i, s in enumerate(states)}
    E = []
    for w in itertools.product((0, 1), repeat=M):
        if w not in F: E.append((idx[w[:-1]], idx[w[1:]], w[-1]))
    return len(states), E, states

def blocks_graph(blocks):
    nodes = {(): 0}; E = []
    def node(p):
        if p not in nodes: nodes[p] = len(nodes)
        return nodes[p]
    for b in blocks:
        for i, bit in enumerate(b):
            u = node(tuple(b[:i])); v = 0 if i == len(b) - 1 else node(tuple(b[:i + 1]))
            if (u, v, bit) not in E: E.append((u, v, bit))
    return len(nodes), E, None

def sccs(n, E):
    adj = [[] for _ in range(n)]
    for u, v, b in E: adj[u].append(v)
    index = {}; low = {}; st = []; on = set(); out = []; c = [0]
    sys.setrecursionlimit(10000)
    def strong(v):
        index[v] = low[v] = c[0]; c[0] += 1; st.append(v); on.add(v)
        for w in adj[v]:
            if w not in index: strong(w); low[v] = min(low[v], low[w])
            elif w in on: low[v] = min(low[v], index[w])
        if low[v] == index[v]:
            comp = []
            while True:
                w = st.pop(); on.discard(w); comp.append(w)
                if w == v: break
            out.append(comp)
    for v in range(n):
        if v not in index: strong(v)
    return out

def karp_max_mean(nodes, E, sign=+1):
    # maximum cycle mean of sign*g on the subgraph induced by nodes (Karp's algorithm)
    nodes = list(nodes); pos = {v: i for i, v in enumerate(nodes)}; m = len(nodes)
    ed = [(pos[u], pos[v], sign * (G1 if b else -1.0)) for u, v, b in E if u in pos and v in pos]
    if not ed: return None
    NEG = -1e18
    D = np.full((m + 1, m), NEG); D[0, :] = 0.0
    for k in range(1, m + 1):
        for u, v, w in ed:
            if D[k - 1, u] > NEG / 2: D[k, v] = max(D[k, v], D[k - 1, u] + w)
    best = NEG
    for v in range(m):
        if D[m, v] <= NEG / 2: continue
        worst = min((D[m, v] - D[k, v]) / (m - k) for k in range(m) if D[k, v] > NEG / 2)
        best = max(best, worst)
    return sign * best

def classify(n, E, label):
    comps = sccs(n, E); rows = []
    for comp in comps:
        cs = set(comp)
        inner = [(u, v, b) for u, v, b in E if u in cs and v in cs]
        if not inner: continue          # transient single vertex
        A = np.zeros((len(comp), len(comp))); p = {v: i for i, v in enumerate(comp)}
        for u, v, b in inner: A[p[u], p[v]] += 1
        rho = max(abs(np.linalg.eigvals(A)))
        h = math.log2(rho) if rho > 1 + 1e-12 else 0.0
        mx = karp_max_mean(cs, inner, +1); mn = karp_max_mean(cs, inner, -1)
        if h == 0.0: cls = "TRIVIAL (one cycle), " + ("expanding" if mx > 0 else "contracting")
        elif mx < 0: cls = "CONTRACTING"
        elif mn > 0: cls = "ALL-EXPANDING"
        else: cls = "MIXED"
        rows.append((len(comp), h, mn, mx, cls))
    print(f"{label}:")
    for r in sorted(rows, key=lambda r: -r[1]):
        print(f"   SCC size {r[0]:3d}  h_top {r[1]:.4f}  cycle-mean range [{r[2]:+.4f}, {r[3]:+.4f}] bits/step  {r[4]}")
    return rows

if __name__ == "__main__":
    cases = [("control P({1,7,9}) mod 16", [1, 7, 9]), ("control P({1,7,11}) mod 16", [1, 7, 11]),
             ("toy target P({1,7,13}) mod 16", [1, 7, 13]), ("P({1,7,5}) mod 16", [1, 7, 5]), ("P({1,7,15}) mod 16", [1, 7, 15])]
    for lab, S in cases:
        n, E, _ = debruijn_graph(S); classify(n, E, lab)
    beta = {0: (1, 1, 0), 1: (1, 0, 1)}
    T3 = [0, 1, 1, 0, 1, 0, 0, 1]; T3b = [1 - x for x in T3]
    blk = lambda t: tuple(b for x in t for b in beta[x])
    n, E, _ = blocks_graph([blk(T3), blk(T3b)]); classify(n, E, "A_3 block shift {beta(T3), beta(T3bar)}")
    n, E, _ = blocks_graph([(1, 0, 1), (1, 0, 0)]); classify(n, E, "test (b) blocks {101,100}")
    # test (a): 3n+1 orbit hits 4,7,13 mod 16  <=> T-form avoid {1,4,7,13} (even residue via C-trajectory)
    def residue_forbidden(R, k):
        Mm = 1 << k; F = set()
        for r in R:
            F.add(Tpar(r, k))
            if r % 2 == 0:
                for x in range(1, Mm, 2):
                    if (3 * x + 1) % Mm == r: F.add(Tpar(x, k))
        return F
    F = residue_forbidden([4, 7, 13], 4)
    states = list(itertools.product((0, 1), repeat=3)); idx = {s: i for i, s in enumerate(states)}
    E = [(idx[w[:-1]], idx[w[1:]], w[-1]) for w in itertools.product((0, 1), repeat=4) if w not in F]
    classify(8, E, "test (a): C-trajectory avoids {4,7,13} mod 16")
