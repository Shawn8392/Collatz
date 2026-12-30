# a3lat.py: certified lattice search for integers x that follow J aligned A_3 blocks with |x| < 2^ell.
# x follows word b (J blocks, letters of T_3 / T3bar under phi(x) = (9x+s)/8) iff 9^(8J) x + C(b) = 0 mod 2^(24J),
# C(b) = sum_j c_{b_j} 9^(8(J-1-j)) 2^(24j).  So 2x = B0 + sum_j s_j a_j (mod 2^(24J+1)), s_j = 2b_j - 1 in {+-1}.
# Rounding by 2^sh keeps all entries small; the rounding error is bounded, so the enumeration radius R covers every
# true solution: listing ALL lattice points within R of the target (no pruning) is an exhaustive search.
import math, time, sys
from fpylll import IntegerMatrix, GSO, LLL, BKZ, Enumeration, EvaluatorStrategy
from fpylll.algorithms.bkz2 import BKZReduction

LAM, MU = 9 ** 8, 2 ** 24
C0, C1 = 13113800, 13155705          # A_3 block constants (x-form)
T3 = [0, 1, 1, 0, 1, 0, 0, 1]

def setup(J, ell, c0=C0, c1=C1, tpad=4):
    M = MU ** J; M2 = 2 * M
    u = pow(LAM ** J, -1, M)
    D = c1 - c0
    S = sum(LAM ** (J - 1 - j) * MU ** j for j in range(J))
    A0 = (-u * c0 * S) % M
    a = [(-u * D * LAM ** (J - 1 - j) * MU ** j) % M for j in range(J)]
    B0 = (2 * A0 + sum(a)) % M2
    t = math.ceil(math.log2(J + 1)) + tpad
    sh = ell + 1 - t
    assert 0 <= sh <= 24 * J + 1
    rnd = lambda v: (v + (1 << (sh - 1))) >> sh if sh > 0 else v
    ar = [rnd(v) for v in a]; B0r = rnd(B0); M2r = M2 >> sh
    Z = 2 ** t + (J + 1) / 2.0            # |z| bound (rounded 2x), exact upper bound
    W = max(1, round(Z / math.sqrt(J)))
    n = J + 1
    rows = []
    for j in range(J):
        r = [0] * n; r[j] = W; r[J] = ar[j]; rows.append(r)
    r = [0] * n; r[J] = M2r; rows.append(r)
    target = [0] * J + [-B0r]
    R2 = J * W * W + Z * Z
    return dict(J=J, ell=ell, M=M, A0=A0, a=a, rows=rows, target=target, W=W, Z=Z, R2=R2, n=n, sh=sh, c=(c0, c1))

def plant(P, word, x):
    # same lattice as P (the real A_3 lattice); only the target moves so that x is a solution with the given word
    J, M = P['J'], P['M']; a = P['a']
    A0p = (x - sum(aj for aj, b in zip(a, word) if b)) % M
    M2 = 2 * M
    B0 = (2 * A0p + sum(a)) % M2
    sh = P['sh']
    B0r = (B0 + (1 << (sh - 1))) >> sh if sh > 0 else B0
    Q = dict(P); Q['A0'] = A0p; Q['target'] = [0] * J + [-B0r]; Q['planted'] = True
    return Q

def log2_expected_points(P):
    # Gaussian heuristic: number of lattice points in a ball of radius R ~ V_n R^n / det
    n = P['n']; R = math.sqrt(P['R2'])
    logdet = P['J'] * math.log2(P['W']) + math.log2(P['rows'][-1][-1])
    logV = (n / 2) * math.log2(math.pi) - math.lgamma(n / 2 + 1) / math.log(2)
    return logV + n * math.log2(R) - logdet

def follows(x, cap, c):
    n = 0
    while n < cap:
        ok = None
        for b in (0, 1):
            if (LAM * x + c[b]) % MU == 0:
                ok = (LAM * x + c[b]) // MU; break
        if ok is None: return n
        x = ok; n += 1
    return n

def exact_rep(word, P):
    # least nonnegative x with x = A0 + sum b_j a_j mod M
    return (P['A0'] + sum(aj for aj, b in zip(P['a'], word) if b)) % P['M']

def search(P, bkz_block=20, nmax=200000, ftype="ld", verbose=False):
    # Kannan embedding: append the target row (B0r, K); enumerate ALL vectors of norm <= sqrt(R2 + K^2)
    # (fplll's CVP mode stalls above ~24 dimensions here; SVP-mode enumeration lists every vector up to sign).
    t0 = time.time()
    J, W, n = P['J'], P['W'], P['n']
    K = W
    rows = [r + [0] for r in P['rows']] + [[0] * J + [-P['target'][J], K]]
    B = IntegerMatrix.from_matrix(rows)
    LLL.reduction(B)
    if bkz_block and bkz_block > 2:
        BKZ.reduction(B, BKZ.Param(block_size=bkz_block, max_loops=8, flags=BKZ.MAX_LOOPS | BKZ.AUTO_ABORT))
    t1 = time.time()
    Mg = GSO.Mat(B, float_type=ftype); Mg.update_gso()
    enum = Enumeration(Mg, nr_solutions=nmax, strategy=EvaluatorStrategy.BEST_N_SOLUTIONS)
    R2e = (P['R2'] + K * K) * (1 + 1e-9) + 1.0
    try:
        sols = enum.enumerate(0, n + 1, R2e, 0)
    except Exception as e:
        if 'No solution' in str(e):
            sols = []
        else:
            raise
    t2 = time.time()
    complete = len(sols) < nmax
    Bl = [[B[i, j] for j in range(n + 1)] for i in range(n + 1)]
    hits = []; pm1 = 0
    for d, coef in sols:
        cf = [int(round(c)) for c in coef]
        v = [sum(cf[i] * Bl[i][j] for i in range(n + 1)) for j in range(n + 1)]
        if abs(v[-1]) != K:
            continue
        if v[-1] < 0:
            v = [-e for e in v]
        if all(abs(v[j]) == W for j in range(J)):
            pm1 += 1
            word = [1 if v[j] > 0 else 0 for j in range(J)]
            r = exact_rep(word, P)
            for x in (r, r - P['M']):
                if abs(x) < 2 ** P['ell']:
                    if P.get('planted'):
                        f = -1
                    else:
                        f = follows(x, J + 100, P['c'])
                        assert f >= J
                    hits.append((x, word, f))
    return dict(points=len(sols), complete=complete, pm1=pm1, hits=hits, t_red=t1 - t0, t_enum=t2 - t1,
                nodes=enum.get_nodes())

if __name__ == "__main__":
    J, ell = int(sys.argv[1]), int(sys.argv[2])
    P = setup(J, ell)
    print("J", J, "ell", ell, "log2 E[points]", round(log2_expected_points(P), 2))
    res = search(P)
    print(res['points'], res['complete'], res['pm1'], [(x.bit_length(), f) for x, w, f in res['hits']], round(res['t_red'], 1), round(res['t_enum'], 1))
