"""Exploration only (no files written): simulate adding M(N) points (hypothetical value N + c) greedily at the
chain values beyond the table, and report sum/K and the Lemma 9 bound for one (m, K).
Usage: python3 explore_needs.py m K c [maxpts] [--extra]"""
import sys
args = [a for a in sys.argv[1:] if not a.startswith('--')]
extra = '--extra' in sys.argv
sys.argv = ['x']
sys.path.insert(0, '/mnt/project-files/collatz/proof')
import verify_cycles as v
from fractions import Fraction as Fr
m, K, c = int(args[0]), int(args[1]), int(args[2])
maxpts = int(args[3]) if len(args) > 3 else 12
v.load_table(extra=extra)
U = v.ceiling(m); cc = Fr(m) / (v.LO * v.LN2_LO)
eta_lo = next(e for k, p, e in v.candidates(U, cc) if k == K)
lam = eta_lo * v.LN2_LO

def run():
    hi = Fr(m) / lam
    out = []
    for it in range(30):
        H = -((-hi.numerator) // hi.denominator)
        X0 = (H ** 1024).bit_length() << (v.SC - 10)
        G = v.chain(X0, m)
        need = sorted({-((-g) >> 64) for g in G[:-2] if v.MN[-1] < -((-g) >> 64)})
        r = sum(G) / (K * 2**64)
        if sum(G) <= K * v.ONE:
            return ('sum', r, need, it)
        A, E, S = 0, Fr(0), 0
        for J in range(1, m):
            S += G[J - 1]
            num = K * v.ONE - S
            tf = num // (v.GEOM[m - J] * v.ONE) if num > 0 else 0
            tf = max(tf, v.target(K, S, J, m, G))
            if tf <= 71: A += 1
            else: E += Fr(1, 2**tf - 1) if tf < 4096 else Fr(1, 1 << 4095)
        if lam <= E:
            return ('E>=Lam', r, need, it)
        hi2 = (1 + A) / (lam - E)
        if hi2 <= v.LO:
            return ('n0', r, need, it)
        if hi2 >= hi:
            return ('stuck %.4g' % float(hi2 / 2**71), r, need, it)
        hi = hi2

added = []
for step in range(maxpts + 1):
    how, r, need, it = run()
    print(f"points added {added}: {how}, sum/K = {float(r):.4f} (iters {it}); next needs {need[:4]}", flush=True)
    if how in ('sum', 'n0') or not need:
        break
    N = need[0]
    v.MTAB[N] = N + c; v.MN[:] = sorted(v.MTAB); added.append(N)
