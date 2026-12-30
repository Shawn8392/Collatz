# Uniform-share lemma check (constraint A of ranking.md):
#   S_AP(k,L)  = sum_{m odd, 2^{L-1} <= m < 2^L} f(3^k m - 1)     (outputs of k-step runs along the -1 cycle)
#   S_uni(k,L) = 3^{-k} * sum_{n even, 3^k 2^{L-1}-1 <= n < 3^k 2^L - 1} f(n)
# for f(n) = u^T M_{bin(n), MSB first} v.  Lemma (non-resonant f): S_AP/S_uni -> 1 as L -> inf, k fixed.
import numpy as np, sys
rng = np.random.default_rng(1)

def f_vec(ns, M0, M1, u, v):
    # evaluate f on an int64 array, reading bits from LSB to MSB: x <- M_b x
    ns = np.asarray(ns, dtype=np.int64)
    x = np.tile(v.astype(float), (len(ns), 1))
    cur = ns.copy()
    while True:
        act = cur > 0
        if not act.any(): break
        b = (cur & 1).astype(bool)
        y0 = x @ M0.T; y1 = x @ M1.T
        y = np.where(b[:, None], y1, y0)
        x = np.where(act[:, None], y, x)
        cur = cur >> 1
    return x @ u

def interval_sum(X, M0, M1, u, v):
    # sum_{1 <= n < X} f(n), exact digit DP (float)
    bits = bin(X)[2:]; Lx = len(bits); S = M0 + M1
    tot = 0.0
    P = np.eye(len(v))
    for l in range(1, Lx):          # all n with fewer digits
        tot += u @ M1 @ np.linalg.matrix_power(S, l - 1) @ v
    # n with Lx digits, n < X: leading 1 fixed
    pref = u @ M1
    for i in range(1, Lx):
        if bits[i] == '1':
            tot += pref @ M0 @ np.linalg.matrix_power(S, Lx - 1 - i) @ v
            pref = pref @ M1
        else:
            pref = pref @ M0
    return tot

def even_interval_sum(lo, hi, M0, M1, u, v):
    # sum over even n in [lo, hi) of f(n) = sum over n' in [ceil(lo/2), ceil(hi/2)) of f(2n') ; f(2n') = u^T M_{n'} M0 v
    v2 = M0 @ v
    a = (lo + 1) // 2; b = (hi + 1) // 2
    return interval_sum(b, M0, M1, u, v2) - interval_sum(a, M0, M1, u, v2)

def run(name, M0, M1, u, v, ks=(1, 2, 3, 4, 5), Ls=(8, 12, 16, 19)):
    print('==', name, ' rho(M0+M1)=%.4f' % max(abs(np.linalg.eigvals(M0 + M1))))
    for k in ks:
        row = []
        for L in Ls:
            ms = np.arange(2 ** (L - 1) + 1, 2 ** L, 2, dtype=np.int64)
            sap = f_vec(3 ** k * ms - 1, M0, M1, u, v).sum()
            lo, hi = 3 ** k * 2 ** (L - 1) - 1, 3 ** k * 2 ** L - 1
            suni = even_interval_sum(lo, hi, M0, M1, u, v) / 3 ** k
            row.append('L=%d: %.5f' % (L, sap / suni))
        print('  k=%d  S_AP/S_uni: %s' % (k, '  '.join(row)))

if __name__ == '__main__':
    d = 3
    M0 = rng.integers(1, 4, (d, d)).astype(float); M1 = rng.integers(1, 4, (d, d)).astype(float)
    u = np.ones(d); v = np.ones(d)
    print('random strictly positive integer matrices, entries 1..3:\nM0=%s\nM1=%s' % (M0.tolist(), M1.tolist()))
    run('positive random', M0, M1, u, v)
    # sparse 0/1 example with a mod-3 counter (resonant at depth 1): f(n) = (#ones) * [n = 0 mod 3]-type
    # states: residue r of the prefix value mod 3 (MSB first: r -> 2r + b), plus a counter coordinate
    Z = np.zeros((7, 7))
    def mk(b):
        M = np.zeros((7, 7))
        # coordinates 0..2: indicator of residue r ; 3..5: (#ones so far) * indicator ; 6: unused constant
        for r in range(3):
            r2 = (2 * r + b) % 3
            M[r, r2] = 1                 # row-vector convention: u^T M_b, so M[r, r2] maps r -> r2
            M[3 + r, 3 + r2] = 1
            if b: M[r, 3 + r2] = 1
        M[6, 6] = 1
        return M
    M0s, M1s = mk(0), mk(1)
    u0 = np.zeros(7); u0[0] = 1
    v0 = np.zeros(7); v0[3] = 1; v0[4] = 1     # count ones, only for n = 0 or 1 mod 3
    run('resonant: (#ones)*[n mod 3 in {0,1}]', M0s, M1s, u0, v0, ks=(1, 2, 3), Ls=(8, 12, 16, 19))
