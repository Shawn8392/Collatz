"""For one (m, K): run the refinement of rule_out and print the chain values just beyond the loaded table."""
import sys
args = sys.argv[1:]; sys.argv = ['x']
sys.path.insert(0, '/mnt/project-files/collatz/proof')
import verify_cycles as v
from fractions import Fraction as Fr
m, K, lim = int(args[0]), int(args[1]), int(args[2]) if len(args) > 2 else 10**6
v.load_table(extra=True)
U = v.ceiling(m); c = Fr(m) / (v.LO * v.LN2_LO)
eta_lo = next(e for k, p, e in v.candidates(U, c) if k == K)
lam = eta_lo * v.LN2_LO
hi = Fr(m) / lam
for it in range(8):
    H = -((-hi.numerator) // hi.denominator)
    X0 = (H ** 1024).bit_length() << 54
    G = v.chain(X0, m)
    need = sorted({-((-g) >> 64) for g in G if v.MN[-1] < -((-g) >> 64) <= lim})
    print(f"iter {it}: x0 = {X0/2**64:.3f}, sum/K = {sum(G)/(K*2**64):.4f}, beyond the table (<= {lim}): {need}")
    A, E, S = 0, Fr(0), 0
    for J in range(1, m):
        S += G[J-1]; num = K * v.ONE - S
        tf = num // (v.GEOM[m-J] * v.ONE) if num > 0 else 0
        if tf <= 71: A += 1
        else: E += Fr(1, 2**tf - 1) if tf < 4096 else Fr(1, 1 << 4095)
    hi2 = (1 + A) / (lam - E)
    if hi2 >= hi: break
    hi = hi2
