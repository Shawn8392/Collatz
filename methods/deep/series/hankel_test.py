# hankel_test.py  (agent "series", deep dive, 23 Dec 2026)
# The "cheap test" of arithmetic.md section 8: exact Hankel determinants H_N = det(2^{d_{i+j}})_{0<=i,j<N}
# for odd-step time sequences d_0<d_1<... of: the 5n+1 orbit of 7; long 3n+1 orbits (pre-cycle part);
# random iid parity sequences with the same density; a "free" 3n+1 growing segment; a periodic control.
# For H_N != 0 the product formula gives |H_N|_inf * |H_N|_2 = |odd part of H_N| >= 1, i.e.
#     s_N := log2|H_N| - v2(H_N) >= 0.
# Borel-Dwork would need an upper bound s_N < 0 for all large N (forcing H_N = 0, i.e. rationality).
# We print s_N, its normalisations, and the trivial bounds:
#     v2(H_N) >= minA := min_sigma sum_i d_{i+sigma(i)},   log2|H_N| <= maxA + log2(N!).
import math, random, sys
import flint
from scipy.optimize import linear_sum_assignment
import numpy as np

def odd_times(x0, q, need, maxsteps=10**6, stop_at_one=False):
    x = x0; d = []; k = 0
    while len(d) < need and k < maxsteps:
        if stop_at_one and x == 1: break
        if x % 2:
            d.append(k); x = (q * x + 1) // 2
        else:
            x //= 2
        k += 1
    return d

def iid_times(rho, need, rng):
    d = []; k = 0
    while len(d) < need:
        if rng.random() < rho: d.append(k)
        k += 1
    return d

def free_segment(rho, K, rng):
    # random parity word of length K, then the unique n in [1, 2^K] whose T-orbit has that parity prefix
    w = [1 if rng.random() < rho else 0 for _ in range(K)]
    # backward reconstruction: work modulo 2^K using the 2-adic inverse branches
    # T-orbit of n realises w iff n = Phi(w) mod 2^K; build by solving bit by bit
    n = 0
    for bit in range(K):
        # choose bit 'bit' of n so that the first bit+1 parities match
        for cand in (n, n + (1 << bit)):
            x = cand; ok = True
            for s in range(bit + 1):
                if (x % 2) != w[s]: ok = False; break
                x = (3 * x + 1) // 2 if x % 2 else x // 2
            if ok: n = cand; break
    if n == 0: n = 1 << K
    d = [s for s in range(K) if w[s]]
    # check the orbit of n follows w
    x = n
    for s in range(K):
        assert x % 2 == w[s]
        x = (3 * x + 1) // 2 if x % 2 else x // 2
    return n, d

def v2(n):
    n = abs(n); v = 0
    while n % 2 == 0: n //= 2; v += 1
    return v

def assignment_bounds(d, N):
    C = np.array([[d[i + j] for j in range(N)] for i in range(N)], dtype=float)
    r, c = linear_sum_assignment(C); mn = C[r, c].sum()
    r, c = linear_sum_assignment(-C); mx = C[r, c].sum()
    return int(round(mn)), int(round(mx))

def hankel_row(d, N):
    d0 = d[0]
    M = flint.fmpz_mat(N, N, [2 ** (d[i + j] - d0) for i in range(N) for j in range(N)])
    H = int(M.det())
    mn, mx = assignment_bounds([x - d0 for x in d], N)
    if H == 0:
        return (N, None, None, None, mn, mx)
    b = abs(H).bit_length()
    L = math.log2(abs(H)) if b <= 53 else (b - 53) + math.log2(abs(H) >> (b - 53))
    v = v2(H)
    return (N, L, v, L - v, mn, mx)

Ns = [5, 10, 15, 20, 30, 40, 50, 60]
rng = random.Random(2026)
cases = []
cases.append(("5n+1 orbit of 7", odd_times(7, 5, 2 * Ns[-1])))
for n in (63728127, 8400511):
    cases.append(("3n+1 orbit of %d (pre-cycle)" % n, odd_times(n, 3, 2 * Ns[-1], stop_at_one=True)))
cases.append(("3n+1 orbit of 27 (pre-cycle, 41 odd)", odd_times(27, 3, 41, stop_at_one=True)))
cases.append(("3n+1 cycle of -17 (periodic control)", odd_times(-17, 3, 2 * Ns[-1])))
for s in range(3):
    cases.append(("iid parity rho=0.50 #%d" % s, iid_times(0.5, 2 * Ns[-1], rng)))
for s in range(2):
    cases.append(("iid parity rho=0.65 #%d" % s, iid_times(0.65, 2 * Ns[-1], rng)))
n_free, d_free = free_segment(0.65, 300, rng)
cases.append(("3n+1 FREE growing segment, n~2^%d" % n_free.bit_length(), d_free))

print("columns: N | log2|H_N| | v2(H_N) | s_N=log2|odd part| | s_N/N^2 | s_N/N^1.5 | v2-minA | (maxA+log2 N!)-log2|H| | maxA+log2N!-minA")
for name, d in cases:
    dens = len(d) / (d[-1] + 1)
    print("\n== %s : %d odd times, odd density %.3f" % (name, len(d), dens))
    for N in Ns:
        if 2 * N - 1 > len(d): break
        N_, L, v, s, mn, mx = hankel_row(d, N)
        lf = math.log2(math.factorial(N))
        if L is None:
            print("  N=%3d  H_N = 0   (minA=%d maxA=%d)" % (N, mn, mx)); continue
        print("  N=%3d  %9.1f %8d %9.1f  %7.4f  %7.3f  %6d  %9.1f  %9.1f"
              % (N, L, v, s, s / N**2, s / N**1.5, v - mn, mx + lf - L, mx + lf - mn))
    sys.stdout.flush()
