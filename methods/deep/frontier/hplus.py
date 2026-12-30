# Growth-entropy diagnostic for "residue-avoidance" weakenings of Collatz (Yolcu-Aaronson-Heule 2021/2023,
# Sec. 4.5: "all nonconvergent C-trajectories contain some n = r (mod 2^k)").
#
# A C-trajectory avoids the classes R (mod 2^k) iff the parity sequence of the shortcut map T(n) = n/2, (3n+1)/2
# avoids a set F of k-bit words (Terras: n mod 2^k <-> first k parities; for even r also forbid the odd x with
# 3x+1 = r mod 2^k, since C visits 3x+1 between x and T(x)).  So the variant is "Collatz restricted to the
# subshift of finite type X_F".  On the de Bruijn graph of X_F, every step multiplies by 3/2 (bit 1) or 1/2 (bit 0).
# For each strongly connected component (SCC) we compute
#   h      = topological entropy (bits/step)
#   gmax   = max cycle mean of log2(growth)  (> 0 means some periodic parity pattern expands)
#   hplus  = max entropy of an invariant measure on the SCC with mean log-growth >= 0  (= min_{t>=0} pressure)
# Elementary-proof criterion (heuristic, checked against YAH's proved/open list): no SCC with h > 0 and gmax > 0.
import itertools, math, sys
import numpy as np

G1, G0 = math.log2(1.5), -1.0

def Tpar(n, k):
    w = []
    for _ in range(k):
        w.append(n & 1)
        n = (3 * n + 1) // 2 if n & 1 else n // 2
    return tuple(w)

def forbidden(R, k):
    M = 1 << k
    F = set()
    for r in R:
        F.add(Tpar(r, k))
        if r % 2 == 0:
            for x in range(1, M, 2):
                if (3 * x + 1) % M == r:
                    F.add(Tpar(x, k))
    return F

def graph(F, k):
    states = list(itertools.product((0, 1), repeat=k - 1))
    idx = {s: i for i, s in enumerate(states)}
    edges = []
    for w in itertools.product((0, 1), repeat=k):
        if w not in F:
            edges.append((idx[w[:-1]], idx[w[1:]], w[-1]))
    return len(states), edges

def sccs(n, edges):
    adj = [[] for _ in range(n)]; radj = [[] for _ in range(n)]
    for u, v, _ in edges:
        adj[u].append(v); radj[v].append(u)
    order, seen = [], [False] * n
    for s in range(n):
        if seen[s]: continue
        stack = [(s, 0)]; seen[s] = True
        while stack:
            u, i = stack.pop()
            if i < len(adj[u]):
                stack.append((u, i + 1)); v = adj[u][i]
                if not seen[v]:
                    seen[v] = True; stack.append((v, 0))
            else:
                order.append(u)
    comp = [-1] * n; c = 0
    for s in reversed(order):
        if comp[s] != -1: continue
        stack = [s]; comp[s] = c
        while stack:
            u = stack.pop()
            for v in radj[u]:
                if comp[v] == -1:
                    comp[v] = c; stack.append(v)
        c += 1
    return comp, c

def analyse(n, edges):
    comp, c = sccs(n, edges)
    out = []
    for ci in range(c):
        nodes = [i for i in range(n) if comp[i] == ci]
        loc = {v: j for j, v in enumerate(nodes)}
        E = [(loc[u], loc[v], b) for u, v, b in edges if comp[u] == ci and comp[v] == ci]
        if not E: continue                     # trivial SCC (no cycle)
        m = len(nodes)
        def rho(t):
            A = np.zeros((m, m))
            for u, v, b in E:
                A[u, v] += 2.0 ** (t * (G1 if b else G0))
            return max(abs(np.linalg.eigvals(A)))
        h = math.log2(rho(0.0)) if rho(0.0) > 0 else 0.0
        # Karp's max cycle mean on edge weights g
        INF = -1e18
        D = [[INF] * m for _ in range(m + 1)]
        for s in range(m): D[0][s] = 0.0
        for kk in range(1, m + 1):
            for u, v, b in E:
                if D[kk - 1][u] > INF / 2:
                    D[kk][v] = max(D[kk][v], D[kk - 1][u] + (G1 if b else G0))
        gmax = -1e18
        for v in range(m):
            if D[m][v] <= INF / 2: continue
            gmax = max(gmax, min((D[m][v] - D[kk][v]) / (m - kk) for kk in range(m) if D[kk][v] > INF / 2))
        if gmax <= 0:
            hplus = None
        elif h < 1e-12:
            hplus = 0.0
        else:   # min over t >= 0 of pressure log2 rho(t) (convex); golden-section search
            lo, hi = 0.0, 50.0
            f = lambda t: math.log2(rho(t))
            for _ in range(200):
                a = lo + (hi - lo) * 0.382; b = lo + (hi - lo) * 0.618
                if f(a) < f(b): hi = b
                else: lo = a
            hplus = max(0.0, min(f(0.0), f(0.5 * (lo + hi))))
        out.append((len(nodes), h, gmax, hplus))
    return out

def report(label, R, k):
    n, E = graph(forbidden(R, k), k)
    res = analyse(n, E)
    hall = max([r[1] for r in res], default=0.0)
    hp = [r[3] for r in res if r[3] is not None]
    hplus = max(hp) if hp else None
    hard = any(r[1] > 1e-9 and r[2] > 0 for r in res)
    hp_s = "none" if hplus is None else f"{hplus:.3f}"
    print(f"{label:28s} h={hall:.3f}  h+={hp_s:5s}  SCCs(size,h,gmax)={[(a, round(b,3), round(c,3)) for a,b,c,_ in res]}  -> {'COLLATZ-LIKE' if hard else 'elementary'}")
    return hard, hplus

if __name__ == "__main__":
    k = 3
    print("Full Collatz (no constraint):")
    report("  none", [], 3)
    print("YAH mod-8 variants (C-trajectory avoids the listed classes):")
    yah = [("avoid 0 (follows from 5)", [0]), ("avoid 1  [open, Conj 4.11]", [1]), ("avoid 2  [proved, Thm 4.10]", [2]),
           ("avoid 3  [proved, Thm 4.10]", [3]), ("avoid 4  [proved, Thm 4.10]", [4]), ("avoid 5  [open, Conj 4.12]", [5]),
           ("avoid 6  [proved, Thm 4.10]", [6]), ("avoid 7  [open, Conj 4.13]", [7]), ("avoid 5,7 [open, Conj 4.14]", [5, 7]),
           ("avoid 1,5 [proved]", [1, 5]), ("avoid 1,7 [proved]", [1, 7])]
    for lab, R in yah:
        report(lab, R, k)
    if len(sys.argv) > 1:
        k = int(sys.argv[1]); M = 1 << k
        print(f"Single classes mod {M}:")
        easy = []
        for r in range(M):
            hard, hp = report(f"  avoid {r} mod {M}", [r], k)
            if not hard: easy.append(r)
        print(f"elementary single classes mod {M}: {easy}")
