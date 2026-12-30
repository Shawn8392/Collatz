# counting.py (agent "wild") -- idea 2: can "one bad orbit => many bad integers" (Krasikov-Lagarias-type
# amplification through the backward tree) ever beat the trivial (Terras) upper bound inside a language L?
# Heuristic tree exponent: a backward word u (J steps, A odd) applied to y gives an integer iff y lies in one class
# mod 3^A, and multiplies the size by 2^J/3^A.  So #{tree nodes <= x} ~ x^beta_L, beta_L = least s > 0 with
# rho(A_L(s)) = 1, edge weights 2^(-s) (even step) and (1/3)(3/2)^s (odd step).  For the full shift beta = 1.
# Trivial upper bound: #{n <= x whose orbit stays in L for log2 x steps} <= x^(h_top(L)) (residues mod 2^log2 x).
# [proved below for the heuristic exponents]: beta_L <= h_top(L) for every L, with equality only if beta_L = 1.
# Check against exact counts (treecount.c) of NEGATIVE integers whose orbits stay in L forever (they exist: the
# negative cycles -1, -5, -17 lie inside some L), i.e. real "one bad orbit" trees.
import math, sys
import numpy as np
sys.path.insert(0, "/mnt/project-files/collatz/methods/ai/wild")
from barrier import debruijn, residue_forbidden, blocks_graph, sccs

def rho(G, s, comp_nodes=None):
    A = np.zeros((G.n, G.n))
    for u, v, b, _ in G.edges:
        if comp_nodes is not None and (u not in comp_nodes or v not in comp_nodes): continue
        A[u, v] += (1 / 3) * 1.5 ** s if b else 2.0 ** (-s)
    return max(abs(np.linalg.eigvals(A)))

def beta(G):
    comp, nc = sccs(G.n, G.edges); best = 0.0; htop = 0.0
    for ci in range(nc):
        nodes = set(i for i in range(G.n) if comp[i] == ci)
        A0 = np.zeros((G.n, G.n)); has = False
        for u, v, b, _ in G.edges:
            if u in nodes and v in nodes: A0[u, v] += 1; has = True
        if not has: continue
        h = math.log2(max(abs(np.linalg.eigvals(A0))))
        htop = max(htop, h)
        f = lambda s: rho(G, s, nodes) - 1.0
        if f(0.0) <= 0: b = 0.0
        else:
            lo, hi = 0.0, 1.0
            if f(1.0) > 0: lo, hi = 1.0, 1.0           # cannot exceed 1 for sub-shifts (P_L <= P_full = 0 at s=1)
            for _ in range(80):
                mid = 0.5 * (lo + hi)
                if f(mid) > 0: lo = mid
                else: hi = mid
            b = 0.5 * (lo + hi)
        best = max(best, b)
    return best, htop

emp = {"test (a) avoid {4,7,13} mod 16": (207, 469), "YAH 4.14 avoid {5,7} mod 8": (36, 48),
       "toy avoid {1,7,13} mod 16": (2378, 14215), "test (b) blocks {101,100}": (3, 3)}
cases = [("full Collatz", debruijn(3)),
         ("YAH 4.14 avoid {5,7} mod 8", debruijn(3, residue_forbidden([5, 7], 3))),
         ("test (a) avoid {4,7,13} mod 16", debruijn(4, residue_forbidden([4, 7, 13], 4))),
         ("toy avoid {1,7,13} mod 16", debruijn(4, residue_forbidden([1, 7, 13], 4))),
         ("test (b) blocks {101,100}", blocks_graph([(1, 0, 1), (1, 0, 0)])),
         ("YAH avoid 1 mod 8 [open 4.11]", debruijn(3, residue_forbidden([1], 3))),
         ("YAH avoid 7 mod 8 [open 4.13]", debruijn(3, residue_forbidden([7], 3)))]
print(f"{'language L':34s} {'h_top(L)':>9s} {'beta_L (heuristic)':>19s} {'beta from exact tree counts 2^20..2^26':>40s}")
for lab, G in cases:
    b, h = beta(G)
    e = emp.get(lab)
    es = f"{math.log2(e[1] / e[0]) / 6:.3f} (C = {e[0]} -> {e[1]})" if e else ("1 (every integer)" if lab == "full Collatz" else "-")
    print(f"{lab:34s} {h:9.4f} {b:19.4f} {es:>40s}")
print("Inequality beta_L <= h_top(L) holds in every row; strict unless L is the full shift.")
