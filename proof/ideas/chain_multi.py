"""Chain bound (Lemma 8) and the sharper smallest-member bound (Lemma 9) with multi-climb tables.

For r >= 2 let M_r(N) >= max over odd n < 2^N of k_0 + ... + k_{r-1}.  Summing Lemma 3 over r blocks:
    x(n_{j+r}) < x(n_j) + (delta - 1) M_r(N) - r + r eps      for every N >= x(n_j).
The chain takes the min over every available r (r = 1 is Lemma 3 with k <= x).  Same integer
fixed-point conventions as verify_cycles.py (units 2^-64, every rounding upward).
Tables: dict r -> (sorted list of N, dict N -> M_r(N)) ; M_r must be nondecreasing in N.

Optional joint form (J_r): for each N a list of pairs (Ksum, S) meaning: every odd n < 2^N has, for some
pair, k_0+..+k_{r-1} <= Ksum and l_0+..+l_{r-2} >= S; then x(n_{j+r}) < x(n_j) + max_pairs((delta-1)Ksum - S) - 1 + r eps.
"""
import bisect
import json
import math
import os
import sys
from fractions import Fraction as Fr

_argv = sys.argv
sys.argv = ['x']
sys.path.insert(0, '/mnt/project-files/collatz/proof')
import verify_cycles as v          # noqa: E402
sys.argv = _argv

ROOT = '/mnt/project-files/collatz/'
DH, ONE, EPS, SC = v.DH, v.ONE, v.EPS, v.SC
DM1 = DH - (1 << 128)              # (delta - 1) <= DM1 / 2^128
Q43 = 205632218873398596256


def load_m2(extra_path=ROOT + 'two_rise_extra_m110.json', extra=True):
    tab = {}
    with open(ROOT + 'two_rise_table.json') as f:
        tab.update({int(k): v_ for k, v_ in json.load(f).items()})
    if extra:
        with open(extra_path) as f:
            tab.update({int(k): v_ for k, v_ in json.load(f).items()})
    Ns = sorted(tab)
    assert all(tab[a] <= tab[b] for a, b in zip(Ns, Ns[1:]))
    return Ns, tab


def eta_lo_of(K):
    P = -((-K * v.D_LO.numerator) // v.D_LO.denominator)      # ceil(K delta) (checked below)
    e_lo, e_hi = P - K * v.D_HI, P - K * v.D_LO
    assert e_lo > 0 and e_hi < 1
    return e_lo


def step_bound(r, Gprev, tabs, joint=None):
    """Upper bound (units 2^-64) for x(n_{j}) from x(n_{j-r}) <= Gprev using table r; None if out of range."""
    if r == 1:
        return -((-DH * Gprev) >> 128) - ONE + EPS
    Ns, T = tabs[r]
    i = bisect.bisect_left(Ns, -((-Gprev) >> SC))
    if i >= len(Ns):
        return None
    if joint is not None and r in joint and Ns[i] in joint[r]:
        best = None
        for Ks, S in joint[r][Ns[i]]:
            val = -((-DM1 * Ks) >> 64) - S * ONE
            best = val if best is None or val > best else best
        return Gprev + best - ONE + r * EPS
    return Gprev + (-((-DM1 * T[Ns[i]]) >> 64)) - r * ONE + r * EPS


def chain(X0, m, tabs, joint=None):
    G = [X0]
    rs = sorted(tabs)
    for j in range(1, m):
        b = step_bound(1, G[j - 1], tabs)
        for r in rs:
            if j >= r:
                br = step_bound(r, G[j - r], tabs, joint)
                if br is not None and br < b:
                    b = br
        G.append(b)
    return G


def tail_sum(y, J, m, G, tabs, joint=None):
    """Upper bound for sum_{j >= J} x(n_j) if x(n_J) <= y (units 2^-64); x(n_i) < G[i] for i < J."""
    H = list(G[:J]) + [y]
    rs = sorted(tabs)
    tot = y
    for j in range(J + 1, m):
        b = step_bound(1, H[j - 1], tabs)
        for r in rs:
            if j >= r:
                br = step_bound(r, H[j - r], tabs, joint)
                if br is not None and br < b:
                    b = br
        H.append(b)
        tot += b
    return tot


def target(K, S, J, m, G, tabs, joint=None, cap=200):
    need = K * ONE - S
    if need <= 0 or tail_sum(0, J, m, G, tabs, joint) >= need:
        return 0
    if tail_sum(cap * ONE, J, m, G, tabs, joint) < need:
        return cap
    lo, hi = 0, cap
    while hi - lo > 1:
        mid = (lo + hi) // 2
        if tail_sum(mid * ONE, J, m, G, tabs, joint) < need:
            lo = mid
        else:
            hi = mid
    return lo


def rule_out(m, K, tabs, joint=None, rounds_max=20, verbose=False):
    """As verify_cycles.rule_out, with multi-climb tables. Returns (verdict, info, history)."""
    eta_lo = eta_lo_of(K)
    lam = eta_lo * v.LN2_LO
    hi = Fr(m) / lam
    hist = []
    for rounds in range(rounds_max):
        H = -((-hi.numerator) // hi.denominator)
        X0 = (H ** 1024).bit_length() << (SC - 10)
        G = chain(X0, m, tabs, joint)
        tot = sum(G)
        hist.append(dict(round=rounds, x0=X0 / 2**64, sumK=tot / (K * ONE), gmax=G[-1] / 2**64))
        if verbose:
            print(f"  round {rounds}: x0 = {X0/2**64:.3f}, sum/K = {tot/(K*ONE):.4f}", flush=True)
        if K * ONE >= tot:
            return "sum", tot / (K * ONE), hist
        A, E, S = 0, Fr(0), 0
        for J in range(1, m):
            S += G[J - 1]
            num = K * ONE - S
            tf = num // (v.GEOM[m - J] * ONE) if num > 0 else 0
            tf = max(tf, target(K, S, J, m, G, tabs, joint))
            if tf <= 71:
                A += 1
            else:
                E += Fr(1, 2**tf - 1) if tf < 4096 else Fr(1, 1 << 4095)
        hist[-1].update(A=A, E_over_lam=float(E / lam))
        if lam <= E:
            return "none(E>=Lambda)", float(E / lam), hist
        hi2 = (1 + A) / (lam - E)
        hist[-1].update(n0_over_2_71=float(hi2 / 2**71))
        if verbose:
            print(f"    Lemma 9: |A| = {A}, E/Lambda = {float(E/lam):.3g}, n_0 < {float(hi2/2**71):.4g} 2^71", flush=True)
        if hi2 <= v.LO:
            return "n0", float(hi2 / 2**71), hist
        if hi2 >= hi:
            return "none(stuck)", float(hi2 / 2**71), hist
        hi = hi2
    return "none(rounds)", None, hist


# ------------------------------------------------------------------ hypothetical tables
def model_table(Ns, r, excess_fn, Nmax=None):
    """Hypothetical M_r on the grid Ns (up to Nmax): N + excess_fn(N, r)."""
    T = {}
    for N in Ns:
        if Nmax is not None and N > Nmax:
            break
        T[N] = N + excess_fn(N, r)
    Ns2 = sorted(T)
    for a, b in zip(Ns2, Ns2[1:]):          # make nondecreasing
        if T[b] < T[a]:
            T[b] = T[a]
    return Ns2, T


def ex_opt(N, r):          # heuristic max: (r-1) log2(e N / (2 (r-1))) (+1 rounding)
    return max(r - 1, math.ceil((r - 1) * math.log2(math.e * N / (2 * (r - 1)))) + 1)


def ex_cons(N, r):         # conservative: (r-1)(log2 N + 3)
    return math.ceil((r - 1) * (math.log2(N) + 3))


if __name__ == "__main__":
    m = int(sys.argv[1]) if len(sys.argv) > 1 else 111
    Ns, T = load_m2()
    tabs = {2: (Ns, T)}
    print(f"m = {m}, K = q43, current table (grid + frozen extra, N <= {Ns[-1]})")
    print(rule_out(m, Q43, tabs, verbose=True)[:2])
