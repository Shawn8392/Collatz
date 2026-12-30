"""For one (m, K): run rule_out's refinement with the sharper Lemma 9 and print the chain values beyond
the loaded table (the M(N) points a two-step bound would want there).

Usage: python3 proof/need_points_sharp.py m K [lim] [--extra]"""
import sys
args = [a for a in sys.argv[1:] if not a.startswith('--')]
extra = '--extra' in sys.argv
sys.argv = ['x']
sys.path.insert(0, '/mnt/project-files/collatz/proof')
import verify_cycles as v
from fractions import Fraction as Fr
m, K = int(args[0]), int(args[1])
lim = int(args[2]) if len(args) > 2 else 10**7
v.load_table(extra=extra)
U = v.ceiling(m); c = Fr(m) / (v.LO * v.LN2_LO)
eta_lo = next(e for k, p, e in v.candidates(U, c) if k == K)
lam = eta_lo * v.LN2_LO
print(f"m = {m}, K = {K}: eta >= {float(eta_lo):.4e}, Lambda >= {float(lam):.4e}, table max N = {v.MN[-1]}")
hi = Fr(m) / lam
for it in range(30):
    H = -((-hi.numerator) // hi.denominator)
    X0 = (H ** 1024).bit_length() << (v.SC - 10)
    G = v.chain(X0, m)
    need = sorted({-((-g) >> 64) for g in G[:-2] if v.MN[-1] < -((-g) >> 64) <= lim})
    print(f"iter {it}: x0 = {X0/2**64:.3f}, sum/K = {sum(G)/(K*2**64):.4f}, two-step lookups beyond the table: {need}")
    if sum(G) <= K * v.ONE:
        print("ruled out by the chain sum"); break
    A, E, S = 0, Fr(0), 0
    for J in range(1, m):
        S += G[J - 1]
        num = K * v.ONE - S
        tf = num // (v.GEOM[m - J] * v.ONE) if num > 0 else 0
        tf = max(tf, v.target(K, S, J, m, G))
        if tf <= 71: A += 1
        else: E += Fr(1, 2**tf - 1) if tf < 4096 else Fr(1, 1 << 4095)
    if lam <= E:
        print("E >= Lambda: Lemma 9 gives nothing"); break
    hi2 = (1 + A) / (lam - E)
    print(f"   Lemma 9: |A| = {A}, n_0 < {float(hi2/2**71):.4g} * 2^71")
    if hi2 <= v.LO:
        print("ruled out by the smallest member"); break
    if hi2 >= hi: break
    hi = hi2
