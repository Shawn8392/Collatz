#!/usr/bin/env python3
"""Cross-check of Perdume/proofworks PR #188 (Dec 2026, 43 Lean-checked C-map residue theorems) against the
entropy frontier: every listed proved statement should have h+ = 0 (no entangled SCC).
Also counts 'minimal' provable pairs mod 16 and mod 32 (pairs {a,b} with no entangled SCC such that neither
singleton is provable and the pair is not implied by a provable statement at a lower modulus)."""
import sys, os, itertools
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from entangle_check import forbidden, build, scc_labels, positive_cycle
import numpy as np

def entangled(R, k, conv='C'):
    F = forbidden(R, k, conv)
    n, u, v, b = build(F, k)
    nc, lab = scc_labels(n, u, v)
    w = np.where(b == 1, np.log2(1.5), -1.0)
    same = lab[u] == lab[v]
    for c in np.unique(lab[u[same]]):
        sel = same & (lab[u] == c)
        nodes = np.unique(np.concatenate([u[sel], v[sel]]))
        m = len(nodes)
        if sel.sum() <= m:      # single cycle: zero entropy
            continue
        loc = -np.ones(n, dtype=np.int64); loc[nodes] = np.arange(m)
        if positive_cycle(m, loc[u[sel]], loc[v[sel]], w[sel]):
            return True
    return False

def provable(classes_mod, k):
    return not entangled([(r, 1 << k) for r in classes_mod], k, 'C')

for lab, R, k in [('avoid 6 mod 16', [6], 4), ('avoid 12 mod 16', [12], 4), ('avoid {0,1} mod 8', [0, 1], 3)]:
    print(f'{lab:22s} provable-by-descent (h+=0): {provable(R, k)}')

for k in (4, 5):
    M = 1 << k
    single = {r for r in range(M) if provable([r], k)}
    # lower-modulus provable sets lifted: a class r mod 2^(k-1) corresponds to {r, r+2^(k-1)} mod 2^k
    lower = set()
    for j in range(1, k):
        Mj = 1 << j
        for r in range(Mj):
            if provable([r], j):
                lower.add(frozenset(range(r, M, Mj)))
    minimal = []
    for a, b2 in itertools.combinations(range(M), 2):
        if a in single or b2 in single:
            continue
        pair = frozenset((a, b2))
        if any(s <= pair for s in lower):
            continue
        if provable([a, b2], k):
            minimal.append((a, b2))
    print(f'mod {M}: provable singletons {sorted(single)}; minimal provable pairs ({len(minimal)}): {minimal}')
