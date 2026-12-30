"""
relations_check.py -- evidence for the 'trivial relation' hypothesis used by the Mahler route.

For a fixed point x of a k-uniform morphism on A letters let g_a(z) = sum_{q: x_q = a} z^q.  Always
   (1 - z) * sum_a g_a(z) - 1 = 0     ('trivial relation').
The Mahler route (automatic.md) needs: the Qbar(z)-linear relations among 1, g_a (a in A) are exactly the
Qbar(z)-multiples of the trivial one.  Here we compute, mod the prime p = 2^31 - 1, the space of relations
   L_0(z) + sum_a L_a(z) g_a(z) = 0,   deg L <= D,
from the first NC coefficients.  Multiples c(z)*(trivial) with deg c <= D-1 give a space of dimension D; a
larger nullity would reveal an extra relation of degree <= D.  (Evidence only: no a-priori degree bound used.)
Run: python3 relations_check.py > relations_check.txt
"""
import sys, os
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import numpy as np
from autolib import primitive_uniform_morphism, fixed_point

P = 2147483647

def nullity_mod_p(rows, ncols):
    a = np.array(rows, dtype=np.int64) % P
    r = 0
    nrows = a.shape[0]
    for c in range(ncols):
        piv = None
        for i in range(r, nrows):
            if a[i, c]:
                piv = i
                break
        if piv is None:
            continue
        a[[r, piv]] = a[[piv, r]]
        inv = pow(int(a[r, c]), P - 2, P)
        a[r] = (a[r] * inv) % P
        col = a[:, c].copy()
        col[r] = 0
        nz = np.nonzero(col)[0]
        if len(nz):
            a[nz] = (a[nz] - (col[nz, None] * a[r][None, :]) % P) % P
        r += 1
        if r == nrows:
            break
    return ncols - r

def nullspace_mod_p(rows, ncols):
    """basis of {v : rows v = 0} mod P (list of numpy vectors)."""
    a = np.array(rows, dtype=np.int64) % P
    nrows = a.shape[0]
    pivcols = []
    r = 0
    for c in range(ncols):
        piv = None
        for i in range(r, nrows):
            if a[i, c]:
                piv = i
                break
        if piv is None:
            continue
        a[[r, piv]] = a[[piv, r]]
        inv = pow(int(a[r, c]), P - 2, P)
        a[r] = (a[r] * inv) % P
        col = a[:, c].copy()
        col[r] = 0
        nz = np.nonzero(col)[0]
        if len(nz):
            a[nz] = (a[nz] - (col[nz, None] * a[r][None, :]) % P) % P
        pivcols.append(c)
        r += 1
        if r == nrows:
            break
    free = [c for c in range(ncols) if c not in set(pivcols)]
    basis = []
    for fcol in free:
        v = np.zeros(ncols, dtype=np.int64)
        v[fcol] = 1
        for i, pc in enumerate(pivcols):
            v[pc] = (-a[i, fcol]) % P
        basis.append(v)
    return basis

def build_rows(x, A, D, NC):
    ncols = (A + 1) * (D + 1)
    rows = []
    for N in range(NC):
        row = [0] * ncols
        if N <= D:
            row[N] = P - 1
        for i in range(D + 1):
            if N - i >= 0:
                row[(1 + x[N - i]) * (D + 1) + i] += 1
        rows.append(row)
    return rows, ncols

def free_pairs(x, A, D, NC):
    """letters a < a' with L_a == L_a' (as polynomials) for EVERY relation of degree <= D found."""
    rows, ncols = build_rows(x, A, D, NC)
    B = nullspace_mod_p(rows, ncols)
    involved = set()
    blocks = [np.stack([v[(1 + a) * (D + 1):(2 + a) * (D + 1)] for v in B]) for a in range(A)]
    # letters whose coefficient polynomials coincide with those of letter 'ref' in every basis relation
    classes = {}
    for a in range(A):
        key = blocks[a].tobytes()
        classes.setdefault(key, []).append(a)
    big = max(classes.values(), key=len)
    return len(B), sorted(len(c) for c in classes.values())[::-1][:5], len(big)

def relation_dim(x, A, D, NC):
    # unknowns: L_0 coefficients (D+1), then for each letter a: D+1 coefficients
    ncols = (A + 1) * (D + 1)
    rows = []
    for N in range(NC):
        row = [0] * ncols
        if N <= D:
            row[N] = P - 1                      # -L_{0,N}
        for i in range(D + 1):
            if N - i >= 0:
                a = x[N - i]
                row[(1 + a) * (D + 1) + i] += 1
        rows.append(row)
    return nullity_mod_p(rows, ncols)

cases = [("Thue-Morse", {0: [0, 1], 1: [1, 0]}, 2, 2)]
for (A, k, seed) in [(4, 2, 11), (16, 2, 1), (64, 2, 2), (64, 4, 3)]:
    cases.append((f"primitive {k}-uniform morphism, {A} letters, seed {seed}", primitive_uniform_morphism(A, k, seed), A, k))
for name, sigma, A, k in cases:
    D = 3 if A <= 16 else 2
    NC = max(400, 4 * (A + 1) * (D + 1))
    x = fixed_point(sigma, 0, NC + 5)
    nul = relation_dim(x, A, D, NC)
    print(f"{name}: A={A}, degree bound D={D}, {NC} coefficients: nullity = {nul} "
          f"(multiples of the trivial relation alone give {D}) -> "
          f"{'only the trivial relation up to degree D' if nul == D else 'EXTRA relation(s) found'}")
    dim, sizes, big = free_pairs(x, A, D, NC)
    print(f"      letters grouped by identical coefficient polynomials in all {dim} basis relations: largest groups {sizes}"
          f" -> {'some two letters are forced to have equal phi (Mahler-route contradiction available)' if big >= 2 else 'no such pair'}")
