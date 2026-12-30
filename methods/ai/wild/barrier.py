# barrier.py  (agent "wild", 24 Dec 2026) -- an automated "barrier tester" for proposed Collatz lemmas.
#
# A lemma is written as constraints on T-parity words (T(n) = n/2, (3n+1)/2; bit 1 = odd step):
#   * a language: forbidden words (SFT, de Bruijn graph) or a right-resolving labelled graph (sofic, e.g. blocks),
#   * linear constraints on block frequencies, E_mu[phi_i] >= c_i, phi_i a function of the last M symbols,
#   * growth E_mu[g] >= g0 (g(1) = log2(3/2), g(0) = -1; default g0 = 0).
# ENTROPY MODE: h* = max entropy (bits/step) of an ERGODIC invariant measure obeying everything, computed per
#   strongly connected component by convex duality:  h* = min_{lam >= 0} [ log2 rho(A_lam) - lam.c ],
#   A_lam(u,v) = sum_{edges u->v} 2^{lam.phi(e)}  (Lagrange dual of max entropy; equals hplus.py's min_t P(tg) when
#   the only constraint is growth).  Feasibility is decided first by an LP over normalised circulations.
#   The optimiser is a Markov measure (the equilibrium state of lam*.phi), which we sample.
# MODEL-ORBIT MODE: run integrality proxies on sampled words: the shadowing/"Liouville" test of frontier.md
#   (copied from deep/frontier/liouville.py), its certificate l0 = longest repeat + 1 - drawdown, and Dubickas's
#   complexity bound p(m) > (m - l0)/log2(3/2).  A positive-entropy family that passes the proxies is a barrier.
import itertools, math, sys
import numpy as np
from scipy.optimize import linprog, minimize

L3 = math.log2(3.0); G1 = math.log2(1.5)

# ---------------------------------------------------------------- graphs
class Graph:
    def __init__(self, nstates, edges, M=None, labels=None):
        self.n = nstates            # states 0..n-1
        self.edges = edges          # list of (u, v, bit, key) ; key = the M-block (tuple) or any hashable label
        self.M = M
        self.labels = labels

def debruijn(M, forbidden=()):
    """states: (M-1)-blocks; edges: M-blocks containing no forbidden word."""
    F = [tuple(f) for f in forbidden]
    states = list(itertools.product((0, 1), repeat=M - 1))
    idx = {s: i for i, s in enumerate(states)}
    edges = []
    for w in itertools.product((0, 1), repeat=M):
        bad = any(w[i:i + len(f)] == f for f in F for i in range(M - len(f) + 1))
        if not bad:
            edges.append((idx[w[:-1]], idx[w[1:]], w[-1], w))
    return Graph(len(states), edges, M=M, labels=states)

def blocks_graph(blocks):
    """right-resolving graph for the sofic shift of free concatenations of the given blocks (prefix tree)."""
    nodes = {(): 0}; edges = []
    def node(p):
        if p not in nodes: nodes[p] = len(nodes)
        return nodes[p]
    for b in blocks:
        for i, bit in enumerate(b):
            u = node(tuple(b[:i])); v = 0 if i == len(b) - 1 else node(tuple(b[:i + 1]))
            e = (u, v, bit, (tuple(b[:i + 1]), i == len(b) - 1))
            if e not in edges: edges.append(e)
    # determinism check (right-resolving): no two edges with same (u, bit) to different v
    seen = {}
    for u, v, bit, _ in edges:
        if (u, bit) in seen and seen[(u, bit)] != v:
            raise ValueError("blocks are not prefix-free: graph not right-resolving")
        seen[(u, bit)] = v
    return Graph(len(nodes), edges, M=None)

def residue_forbidden(R, k):
    """forbidden k-words for 'the C-trajectory avoids R mod 2^k' (same convention as deep/frontier/hplus.py)."""
    def Tpar(n, kk):
        w = []
        for _ in range(kk):
            w.append(n & 1); n = (3 * n + 1) // 2 if n & 1 else n // 2
        return tuple(w)
    Mm = 1 << k; F = set()
    for r in R:
        F.add(Tpar(r, k))
        if r % 2 == 0:
            for x in range(1, Mm, 2):
                if (3 * x + 1) % Mm == r: F.add(Tpar(x, k))
    return sorted(F)

def sccs(n, edges):
    adj = [[] for _ in range(n)]; radj = [[] for _ in range(n)]
    for u, v, *_ in edges:
        adj[u].append(v); radj[v].append(u)
    order, seen = [], [False] * n
    for s in range(n):
        if seen[s]: continue
        stack = [(s, 0)]; seen[s] = True
        while stack:
            u, i = stack.pop()
            if i < len(adj[u]):
                stack.append((u, i + 1)); v = adj[u][i]
                if not seen[v]: seen[v] = True; stack.append((v, 0))
            else: order.append(u)
    comp = [-1] * n; c = 0
    for s in reversed(order):
        if comp[s] != -1: continue
        stack = [s]; comp[s] = c
        while stack:
            u = stack.pop()
            for v in radj[u]:
                if comp[v] == -1: comp[v] = c; stack.append(v)
        c += 1
    return comp, c

# ---------------------------------------------------------------- max entropy under linear constraints
def growth(bit, g1=G1, g0=-1.0):
    return g1 if bit else g0

def _matrix(m, E, Phi, lam):
    A = np.zeros((m, m))
    w = np.exp2(Phi @ lam) if len(lam) else np.ones(len(E))
    for (u, v), x in zip(E, w): A[u, v] += x
    return A

def _perron(A):
    vals, vecs = np.linalg.eig(A)
    i = int(np.argmax(vals.real)); rho = vals[i].real
    r = np.abs(vecs[:, i].real)
    valsT, vecsT = np.linalg.eig(A.T)
    j = int(np.argmax(valsT.real)); l = np.abs(vecsT[:, j].real)
    return rho, r, l

def maxent(G, feats, cons, lam_max=60.0):
    """feats: list of functions phi(bit, key) -> float ; cons: list of c_i (constraint E[phi_i] >= c_i).
    Returns per-SCC dicts with size, h_top, feasible, h_star, lam, measure."""
    comp, nc = sccs(G.n, G.edges)
    results = []
    for ci in range(nc):
        nodes = [i for i in range(G.n) if comp[i] == ci]
        loc = {v: j for j, v in enumerate(nodes)}
        Ed = [(loc[u], loc[v], b, key) for u, v, b, key in G.edges if comp[u] == ci and comp[v] == ci]
        if not Ed: continue
        m = len(nodes); E = [(u, v) for u, v, _, _ in Ed]
        Phi = np.array([[f(b, key) for f in feats] for _, _, b, key in Ed]) if feats else np.zeros((len(Ed), 0))
        c = np.array(cons, dtype=float)
        rho0 = max(abs(np.linalg.eigvals(_matrix(m, E, Phi, np.zeros(len(c))))))
        htop = math.log2(rho0) if rho0 > 1e-12 else 0.0
        # feasibility LP over normalised circulations f >= 0: conservation, sum f = 1, Phi^T f >= c
        ne = len(Ed)
        Aeq = np.zeros((m + 1, ne)); beq = np.zeros(m + 1)
        for k, (u, v) in enumerate(E):
            Aeq[u, k] += 1.0; Aeq[v, k] -= 1.0
        Aeq[m, :] = 1.0; beq[m] = 1.0
        if len(c):
            lp = linprog(np.zeros(ne), A_ub=-Phi.T, b_ub=-c, A_eq=Aeq, b_eq=beq, bounds=(0, None), method="highs")
            feasible = lp.status == 0
        else:
            feasible = True
        if not feasible:
            results.append(dict(size=m, htop=htop, feasible=False, h_star=None)); continue
        def D(lam):
            A = _matrix(m, E, Phi, lam)
            rho = max(abs(np.linalg.eigvals(A)))
            return math.log2(max(rho, 1e-300)) - float(lam @ c)
        q = len(c)
        if q == 0:
            lam = np.zeros(0); hs = htop
        elif q == 1:
            lo, hi = 0.0, lam_max
            for _ in range(200):
                a = lo + (hi - lo) * 0.381966; b = lo + (hi - lo) * 0.618034
                if D(np.array([a])) < D(np.array([b])): hi = b
                else: lo = a
            cand = [np.array([0.0]), np.array([0.5 * (lo + hi)])]
            lam = min(cand, key=D); hs = D(lam)
        else:
            best = None
            for start in (np.zeros(q), np.ones(q), 3 * np.ones(q)):
                res = minimize(D, start, method="L-BFGS-B", bounds=[(0, lam_max)] * q)
                if best is None or res.fun < best.fun: best = res
            lam = best.x; hs = best.fun
        hs = max(0.0, hs)
        # equilibrium Markov measure of lam.phi on this SCC
        A = _matrix(m, E, Phi, lam); rho, r, l = _perron(A)
        w = np.exp2(Phi @ lam) if q else np.ones(ne)
        P = np.array([w[k] * r[v] / (rho * r[u]) if r[u] > 0 else 0.0 for k, (u, v) in enumerate(E)])
        pi = l * r; pi = pi / pi.sum()
        flow = np.array([pi[u] * P[k] for k, (u, v) in enumerate(E)])
        hmu = float(-sum(fl * math.log2(P[k]) for k, fl in enumerate(flow) if fl > 0))
        expect = (Phi.T @ flow) if q else np.zeros(0)
        results.append(dict(size=m, htop=htop, feasible=True, h_star=hs, lam=lam, h_mu=hmu, expect=expect,
                            E=E, bits=[b for _, _, b, _ in Ed], P=P, pi=pi, nodes=nodes))
    return results

def best_scc(res):
    ok = [r for r in res if r.get("feasible") and r.get("h_star") is not None]
    return max(ok, key=lambda r: r["h_star"]) if ok else None

def sample_word(meas, T, rng):
    """sample T symbols from the Markov measure of one SCC (edge chain)."""
    E, P, bits, pi = meas["E"], meas["P"], meas["bits"], meas["pi"]
    m = len(pi)
    out_e = [[] for _ in range(m)]
    for k, (u, v) in enumerate(E): out_e[u].append(k)
    cum = [np.cumsum([P[k] for k in out_e[u]]) for u in range(m)]
    u = int(rng.choice(m, p=pi)); w = np.empty(T, dtype=np.int8)
    U = rng.random(T)
    for t in range(T):
        j = int(np.searchsorted(cum[u], U[t] * cum[u][-1]))
        k = out_e[u][min(j, len(out_e[u]) - 1)]
        w[t] = bits[k]; u = E[k][1]
    return w

# ---------------------------------------------------------------- integrality proxies (from deep/frontier/liouville.py)
def liouville_test(w, l0, P, lt=None):
    """number of violations of the shadowing lemma 2^K <= max(2^p,3^a) m + 3^a 2^(p-a) (frontier.md), t < len-p."""
    T = len(w)
    if lt is None:
        g = np.where(w == 1, G1, -1.0)
        lt = l0 + np.concatenate(([0.0], np.cumsum(g)[:-1]))
    ones = np.concatenate(([0], np.cumsum(w)))
    nviol = 0; first = None
    for p in range(1, min(P, T // 2) + 1):
        Eq = (w[:-p] == w[p:]); n = len(Eq); tt = np.arange(n)
        nxt = np.minimum.accumulate(np.where(Eq, n, tt)[::-1])[::-1]
        R = nxt - tt; censored = (nxt == n)
        t = tt[: n - p] if n - p > 0 else tt[:0]
        if len(t) == 0: break
        a = ones[t + p] - ones[t]; K = p + R[t]
        A1 = np.maximum(p, a * L3) + lt[t]; A2 = a * L3 + (p - a)
        bound = np.maximum(A1, A2) + np.log2(1.0 + 2.0 ** (-np.abs(A1 - A2)))
        bad = (K > bound + 1e-9) & ~censored[t]
        if bad.any():
            nviol += int(bad.sum())
            if first is None:
                i = int(np.flatnonzero(bad)[0]); first = (int(t[i]), p, int(K[i]), round(float(bound[i]), 1))
    return nviol, first

def longest_repeat(w):
    T = len(w); x = w.astype(np.int64) + 1
    def hashes(Mod, B):
        H = np.zeros(T + 1, dtype=np.int64); h = 0
        for i in range(T):
            h = (h * B + int(x[i])) % Mod; H[i + 1] = h
        return H
    M1, M2, B1, B2 = 2147483647, 2147483629, 911382323, 972663749
    H1, H2 = hashes(M1, B1), hashes(M2, B2)
    def has_repeat(L):
        if L == 0: return True
        b1 = pow(B1, L, M1); b2 = pow(B2, L, M2)
        h1 = (H1[L:] - (H1[:-L] * b1) % M1) % M1; h2 = (H2[L:] - (H2[:-L] * b2) % M2) % M2
        key = h1 * 2147483648 + h2
        return len(np.unique(key)) < len(key)
    lo, hi = 0, T - 1
    while lo < hi:
        mid = (lo + hi + 1) // 2
        if has_repeat(mid): lo = mid
        else: hi = mid - 1
    return lo

def certificate(w):
    """l0 above which w passes every Liouville test (frontier.md 4(b)): longest repeat + 1 - min drawdown."""
    g = np.where(w == 1, G1, -1.0); walk = np.cumsum(g)
    lam = longest_repeat(w); dd = min(0.0, float(walk.min()))
    return int(math.ceil(lam + 1 - dd)), lam, dd, float(g.mean())

def complexity(w, ms):
    out = {}
    for m in ms:
        if m > 60: continue
        x = np.zeros(len(w) - m + 1, dtype=np.uint64)
        for i in range(m): x = (x << np.uint64(1)) | w[i:len(w) - m + 1 + i].astype(np.uint64)
        out[m] = len(np.unique(x))
    return out

if __name__ == "__main__":
    # calibration against deep/frontier/hplus.txt: growth-only h+ must be reproduced
    gfeat = [lambda b, key: growth(b)]
    print("Calibration of the dual solver against hplus.py (growth constraint only):")
    for lab, G in [("full Collatz", debruijn(3)),
                   ("YAH 4.14 avoid {5,7} mod 8", debruijn(3, residue_forbidden([5, 7], 3))),
                   ("avoid 2 mod 8 (proved)", debruijn(3, residue_forbidden([2], 3))),
                   ("avoid 3 mod 8 (proved)", debruijn(3, residue_forbidden([3], 3))),
                   ("test (a): avoid {4,7,13} mod 16", debruijn(4, residue_forbidden([4, 7, 13], 4))),
                   ("toy: avoid {1,7,13} mod 16", debruijn(4, residue_forbidden([1, 7, 13], 4))),
                   ("test (b): blocks {101,100}", blocks_graph([(1, 0, 1), (1, 0, 0)]))]:
        res = maxent(G, gfeat, [0.0])
        b = best_scc(res)
        s = "infeasible (no growing measure)" if b is None else f"h* = {b['h_star']:.4f} (measure entropy {b['h_mu']:.4f}, E[g] = {b['expect'][0]:+.4f})"
        print(f"  {lab:34s} SCC sizes {[r['size'] for r in res]}  {s}")
