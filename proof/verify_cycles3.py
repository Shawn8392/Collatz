#!/usr/bin/env python3
"""Exact check of the computer part of the proof that every nontrivial Collatz cycle has at least 106 local minima.

Inputs (not checked here):
  (B) Barina, J. Supercomputing 81 (2025), art. 810: every positive integer up to 2^71 reaches 1.
  (L) Laurent, Acta Arith. 133 (2008) 325-348, Cor. 2 with (m, C2) = (10, 25.2): for positive integers b1, b2,
      log|b2 log 3 - b1 log 2| > -25.2 log(3) (max{log b' + 0.38, 10})^2,  b' = b1/log 3 + b2.
  The table M(N) in two_rise_table.json (largest k0 + k1 over odd n < 2^N; see the proof, Lemma 6).

Everything else is checked here: standard library only; integers and fractions throughout. log2(3), ln 2 and
log2 of integers are replaced by rational enclosures, and every rounding goes in the safe direction.

Usage:  python3 verify_cycles.py [m_max [m_min]] [--extra]   (default m = 1..105; about 20 s)
        --extra also loads two_rise_extra.json (M at a few N beyond the grid, used for m = 106)
        --m3 also loads two_rise3_table.json (M_3(N) = largest k0 + k1 + k2 over odd n < 2^N) for the
        three-step bound x(n_j) < x(n_(j-3)) + (delta - 1) M_3(N) - 3 + 3 eps (Lemma 3 summed over three blocks)
The statements and the proof are in the ledger tab "Proof: at least 106 local minima" (notes/proof_106.md).
"""
import bisect
import json
import os
import sys
import time
from fractions import Fraction as Fr

HERE = os.path.dirname(os.path.abspath(__file__))
TABLE = os.path.join(HERE, "..", "two_rise_table.json")
LO = 2**71 + 1                    # by (B), the smallest member n_0 of a nontrivial cycle is odd and >= 2^71 + 1


# ---------------------------------------------------------------- 1. ln 2, ln(3/2), delta = log2 3
def atanh_recip(k, bits):
    """Integers lo <= 2^bits atanh(1/k) <= hi, from atanh(x) = sum x^(2i+1)/(2i+1)."""
    S, lo, hi, i = 1 << bits, 0, 0, 0
    while True:
        q, r = divmod(S, (2 * i + 1) * k ** (2 * i + 1))
        lo, hi = lo + q, hi + q + (1 if r else 0)
        if q == 0:                # this term is < 1 unit and the rest is < 1/(k^2 - 1) unit
            return lo, hi + 1
        i += 1


BITS = 1400
_l3, _h3 = atanh_recip(3, BITS)   # ln 2 = 2 atanh(1/3)
_l5, _h5 = atanh_recip(5, BITS)   # ln(3/2) = 2 atanh(1/5)
LN2_LO, LN2_HI = Fr(2 * _l3, 1 << BITS), Fr(2 * _h3, 1 << BITS)
LN32_LO, LN32_HI = Fr(2 * _l5, 1 << BITS), Fr(2 * _h5, 1 << BITS)
DB = 400                           # delta is used with 400-bit enclosures (enough for K < 10^30)
D_LO = Fr(((LN2_HI + LN32_LO) / LN2_HI * (1 << DB)).__floor__(), 1 << DB)
D_HI = Fr(-((-(LN2_LO + LN32_HI) / LN2_LO * (1 << DB)).__floor__()), 1 << DB)
assert D_LO < D_HI and D_HI - D_LO < Fr(1, 1 << (DB - 2))
assert all((2**p < 3**q) == (Fr(p, q) < D_LO) for p, q in [(8, 5), (19, 12), (84, 53), (485, 306)])


def cf_prefix(lo, hi):
    """Partial quotients shared by every number in [lo, hi] (hence by delta)."""
    out = []
    while True:
        fl, fh = lo.numerator // lo.denominator, hi.numerator // hi.denominator
        if fl != fh:
            return out
        out.append(fl)
        lo, hi = lo - fl, hi - fl
        if lo == 0:
            return out
        lo, hi = 1 / hi, 1 / lo


CF = cf_prefix(D_LO, D_HI)
CONV = []                          # (p_k, q_k, e_lo, e_hi) with e = p_k - q_k delta in [e_lo, e_hi]
_p0, _q0, _p1, _q1 = 1, 0, CF[0], 1
CONV.append((_p1, _q1, _p1 - _q1 * D_HI, _p1 - _q1 * D_LO))
for _a in CF[1:]:
    _p0, _q0, _p1, _q1 = _p1, _q1, _a * _p1 + _p0, _a * _q1 + _q0
    CONV.append((_p1, _q1, _p1 - _q1 * D_HI, _p1 - _q1 * D_LO))
assert CONV[-1][1] > 10**40
for (p, q, el, eh), (p2, q2, el2, eh2) in zip(CONV, CONV[1:]):
    assert abs(p * q2 - p2 * q) == 1 and el * eh > 0 and el * el2 < 0     # unimodular, alternating sides

# Best approximation (Lagrange): for 1 <= K < q_{n+1}, |K delta - P| >= |q_n delta - p_n| for every integer P.
QCUT = 10**30
_n = max(i for i, c in enumerate(CONV) if c[1] <= QCUT)
assert CONV[_n + 1][1] > QCUT
ETA_MIN = min(abs(CONV[_n][2]), abs(CONV[_n][3]))      # eta(K) >= ETA_MIN for 1 <= K < 10^30


def log2_up(H, k=10):
    """A rational >= log2(H) for an integer H >= 1:  2^(bitlen(H^(2^k)) / 2^k) > H."""
    return Fr((H ** (1 << k)).bit_length(), 1 << k)


def geom_table(nmax):
    """GEOM[n] = an integer >= 1 + delta + ... + delta^(n-1) (powers rounded up to multiples of 2^-64)."""
    out, s, t = [0], Fr(0), Fr(1)
    for _ in range(nmax):
        s += t
        out.append(-((-s.numerator) // s.denominator))
        t = Fr(-((-(t * D_HI).numerator << 64) // (t * D_HI).denominator), 1 << 64)
    return out


GEOM = geom_table(400)


# ---------------------------------------------------------------- 2. the ceiling for K (Laurent + continued fractions)
def ceiling(m):
    """An integer U with K < U for every m-cycle (m <= 300).  Part 1: by (L) no m-cycle has K >= 10^30.
    For K >= 1, P = ceil(K delta) <= 1.585 K + 1, so b' <= 2.5 K, and with ln 3 < 1.1, ln 2 > 0.69 and
    ln(2.5 10^30) < 70: log2(1/Lambda) < 25.2 * 1.1 * 70.38^2 / 0.69.  Then K < x(n_0) GEOM(m) with
    x(n_0) < log2(m/Lambda + 1) <= 1 + log2(m) + log2(1/Lambda).  The bound grows like (log K)^2, so it
    fails for every K >= 10^30 once it fails at 10^30 (its derivative there is below 1)."""
    assert Fr(11, 10) > LN2_HI + LN32_HI and LN2_LO > Fr(69, 100)
    assert Fr(2718281828, 10**9) ** 70 > Fr(25, 10) * QCUT        # e > 2.718281828, so ln(2.5 10^30) < 70
    l2inv = Fr(252, 10) * Fr(11, 10) * Fr(7038, 100) ** 2 / Fr(69, 100)
    rhs = (1 + log2_up(m) + l2inv) * GEOM[m]
    assert rhs < QCUT, m
    deriv = GEOM[m] * Fr(252, 10) * Fr(11, 10) * 2 * Fr(7038, 100) / (Fr(QCUT) * Fr(69, 100))
    assert deriv < 1
    # Part 2: for K < 10^30, eta(K) >= ETA_MIN, so x(n_0) < log2(m/(ETA_MIN ln 2) + 1).
    hi = Fr(m) / (ETA_MIN * LN2_LO)
    x0 = log2_up(-((-hi.numerator) // hi.denominator) + 1)
    U = x0 * GEOM[m]
    return -((-U.numerator) // U.denominator)


# ---------------------------------------------------------------- 3. every K < U with 0 < ceil(K delta) - K delta < c
def candidates(U, c):
    """All (K, P, eta_lo) with 1 <= K < U, P - K delta in (0, c), P integer; exact lattice enumeration in the basis
    of two consecutive convergents (determinant +-1): K = a q_k + b q_k1, P = a p_k + b p_k1."""
    best = None
    for k in range(len(CONV) - 1):
        qk1, e1 = CONV[k + 1][1], max(abs(CONV[k + 1][2]), abs(CONV[k + 1][3]))
        work = (e1 * U + qk1 * c + 3) * (min(Fr(U, qk1), c / e1) + 3)
        if best is None or work < best[0]:
            best = (work, k)
    assert best[0] < 10**8
    k = best[1]
    pk, qk, ekl, ekh = CONV[k]
    pk1, qk1, e1l, e1h = CONV[k + 1]
    det = pk * qk1 - pk1 * qk
    # a = (eta q_k1 - K e_k1)/det is multilinear in (eta, K, e_k1): its range over the box is spanned by the corners
    vals = [(eta * qk1 - K * e) / det for eta in (Fr(0), c) for K in (1, U) for e in (e1l, e1h)]
    out = []
    for a in range(min(vals).__floor__() - 1, max(vals).__ceil__() + 2):
        # K in [1, U)
        blo = -((a * qk - 1) // qk1)                         # ceil((1 - a qk)/qk1)
        bhi = (U - 1 - a * qk) // qk1
        # eta = a e_k + b e_k1 in (0, c): b between (-a e_k)/e_k1 and (c - a e_k)/e_k1 (monotone in each e)
        bs = [(t - a * ek) / e1 for t in (Fr(0), c) for ek in (ekl, ekh) for e1 in (e1l, e1h)]
        blo, bhi = max(blo, min(bs).__floor__() - 1), min(bhi, max(bs).__ceil__() + 1)
        for b in range(blo, bhi + 1):
            K, P = a * qk + b * qk1, a * pk + b * pk1
            if 1 <= K < U:
                eta_lo, eta_hi = P - K * D_HI, P - K * D_LO
                if eta_hi > 0 and eta_lo < c:
                    assert eta_lo > 0, (K, P)                # P = ceil(K delta) and eta > 0 certified
                    out.append((K, P, eta_lo))
    return sorted(set(out))


# ---------------------------------------------------------------- 4. ruling out one candidate
SC = 64                                   # chain values are integers in units of 2^-64
ONE, EPS = 1 << SC, 1 << (SC - 60)        # eps = 2^-60 >= log2(1 + 1/n) for n >= 2^71 + 1
DH = -((-D_HI.numerator << 128) // D_HI.denominator)     # delta <= DH / 2^128
EXTRA = os.path.join(HERE, "..", "two_rise_extra.json")   # a few values beyond the grid, used only with --extra
MTAB, MN = {}, []


def load_table(extra=False):
    global MN
    MTAB.clear()
    for path in [TABLE] + ([EXTRA] if extra else []):
        with open(path) as f:
            MTAB.update({int(k): v for k, v in json.load(f).items()})
    MN[:] = sorted(MTAB)
    assert all(MTAB[a] <= MTAB[b] for a, b in zip(MN, MN[1:]))      # M is nondecreasing (a sanity check)


load_table()
M3TABLE = os.path.join(HERE, "..", "two_rise3_table.json")    # M_3(N), used only with --m3
M3TAB, M3N = {}, []


def load_m3():
    M3TAB.clear()
    with open(M3TABLE) as f:
        M3TAB.update({int(k): v for k, v in json.load(f).items()})
    M3N[:] = sorted(M3TAB)
    assert all(M3TAB[a] <= M3TAB[b] for a, b in zip(M3N, M3N[1:]))  # M_3 is nondecreasing (a sanity check)


def step3(g):
    """Three-step bound from 2^64 x(n_(j-3)) <= g: x + (delta - 1) M_3 - 3 + 3 eps, or None beyond the table."""
    i = bisect.bisect_left(M3N, -((-g) >> SC))                        # smallest M_3 point N >= ceil x(n_(j-3))
    if i < len(M3N):
        return g + (-((-(DH - (1 << 128)) * M3TAB[M3N[i]]) >> 64)) - 3 * ONE + 3 * EPS
    return None


def chain(X0, m):
    """Upper bounds G_j >= 2^64 x(n_j), j < m, from 2^64 x(n_0) <= X0 (Lemma 7)."""
    G = [X0]
    for j in range(1, m):
        b = -((-DH * G[j - 1]) >> 128) - ONE + EPS                    # one step: delta x - 1 + eps
        if j >= 2:
            i = bisect.bisect_left(MN, -((-G[j - 2]) >> SC))           # smallest grid N >= ceil x(n_{j-2})
            if i < len(MN):
                b2 = G[j - 2] + (-((-(DH - (1 << 128)) * MTAB[MN[i]]) >> 64)) - 2 * ONE + 2 * EPS
                b = min(b, b2)                                         # two steps: x + (delta - 1) M - 2 + 2 eps
        if M3N and j >= 3:
            b3 = step3(G[j - 3])                                       # three steps (only with --m3)
            if b3 is not None:
                b = min(b, b3)
        G.append(b)
    return G


def tail_sum(y, J, m, G):
    """Upper bound for 2^64 (x(n_J) + ... + x(n_(m-1))) when 2^64 x(n_J) <= y: the chain of Lemma 8
    restarted at n_J, with x(n_(J-1)) <= G[J-1] for the first two-step bound (Lemma 9, sharper form)."""
    prev2, prev1, tot = G[J - 1], y, y
    prev3 = G[J - 2] if J >= 2 else None                               # x(n_(J-2)) <= G[J-2] (three-step bound)
    for j in range(J + 1, m):
        b = -((-DH * prev1) >> 128) - ONE + EPS
        i = bisect.bisect_left(MN, -((-prev2) >> SC))
        if i < len(MN):
            b2 = prev2 + (-((-(DH - (1 << 128)) * MTAB[MN[i]]) >> 64)) - 2 * ONE + 2 * EPS
            b = min(b, b2)
        if M3N and prev3 is not None:
            b3 = step3(prev3)
            if b3 is not None:
                b = min(b, b3)
        tot += b
        prev3, prev2, prev1 = prev2, prev1, b
    return tot


def target(K, S, J, m, G, cap=200):
    """Largest integer T <= cap with tail_sum(T) < K - S_J. Since K <= S_J + (tail from x(n_J)) and the
    tail is nondecreasing in x(n_J), this gives x(n_J) > T. Returns 0 if no T >= 0 works."""
    need = K * ONE - S
    if need <= 0 or tail_sum(0, J, m, G) >= need:
        return 0
    if tail_sum(cap * ONE, J, m, G) < need:
        return cap
    lo, hi = 0, cap
    while hi - lo > 1:
        mid = (lo + hi) // 2
        if tail_sum(mid * ONE, J, m, G) < need:
            lo = mid
        else:
            hi = mid
    return lo


def rule_out(m, K, eta_lo):
    """('sum', ratio, rounds) if K >= sum_j G_j (Lemma 8), ('n0', hi, rounds) if the sharper bound gives
    n_0 < hi <= 2^71 + 1 (Lemma 9), None if neither works; rounds = how often Lemma 9 lowered the bound first."""
    lam = eta_lo * LN2_LO                                   # Lambda = eta ln 2 > lam
    hi = Fr(m) / lam                                        # n_0 < m / Lambda (Lemma 4)
    for rounds in range(20):
        H = -((-hi.numerator) // hi.denominator)            # n_0 + 1 <= H
        X0 = (H ** 1024).bit_length() << (SC - 10)          # 2^64 log2(H) <= X0, as in log2_up
        G = chain(X0, m)
        tot = sum(G)
        if K * ONE >= tot:
            return "sum", Fr(tot, K * ONE), rounds
        # targets: x(n_J) > (K - S_J)/(1 + ... + delta^(m-J-1)), S_J = sum_{j<J} G_j / 2^64
        A, E, S = 0, Fr(0), 0
        for J in range(1, m):
            S += G[J - 1]
            num = K * ONE - S
            tf = num // (GEOM[m - J] * ONE) if num > 0 else 0   # floor of a lower bound for x(n_J)
            tf = max(tf, target(K, S, J, m, G))                  # sharper: restart the chain at n_J
            if tf <= 71:
                A += 1                                       # n_J may be small: 1/n_J <= 1/n_0
            else:                                            # n_J + 1 > 2^tf, so 1/n_J < 1/(2^tf - 1)
                E += Fr(1, 2**tf - 1) if tf < 4096 else Fr(1, 1 << 4095)
        if lam <= E:
            return None
        hi2 = (1 + A) / (lam - E)                           # Lambda < (1 + A)/n_0 + E
        if hi2 <= LO:
            return "n0", hi2, rounds
        if hi2 >= hi:
            return None
        hi = hi2
    return None


def main():
    args = [a for a in sys.argv[1:] if not a.startswith("--")]
    m_max = int(args[0]) if args else 105
    m_min = int(args[1]) if len(args) > 1 else 1
    if "--extra" in sys.argv:
        load_table(extra=True)
    if "--m3" in sys.argv:
        load_m3()
    t0 = time.time()
    print(f"delta in [{float(D_LO):.17f}, {float(D_HI):.17f}] (width {float(D_HI - D_LO):.1e}); "
          f"{len(CONV)} convergents, q up to {float(CONV[-1][1]):.2e}; eta(K) >= {float(ETA_MIN):.4e} for K < 10^30")
    print(f"M(N) table: {len(MN)} grid points, N <= {MN[-1]}")
    if M3N:
        print(f"M_3(N) table: {len(M3N)} points, N = {M3N[0]}..{M3N[-1]}")
    ok_all, total, summary = True, 0, []
    for m in range(m_min, m_max + 1):
        U = ceiling(m)
        c = Fr(m) / (LO * LN2_LO)                            # eta < m/(n_0 ln 2) <= c
        cands = candidates(U, c)
        total += len(cands)
        how, worst_sum, worst_n0, bad, again = {"sum": 0, "n0": 0}, Fr(0), Fr(0), [], 0
        for K, P, eta_lo in cands:
            r = rule_out(m, K, eta_lo)
            if r is None:
                bad.append(K)
                continue
            how[r[0]] += 1
            again += r[2] > 0
            if r[0] == "sum":
                worst_sum = max(worst_sum, r[1])
            else:
                worst_n0 = max(worst_n0, r[1] / LO)
        ok_all &= not bad
        if cands:
            print(f"m = {m:3d}: K < {float(U):.3e}, {len(cands):6d} candidates: {how['sum']} by the chain sum "
                  f"(largest sum/K {float(worst_sum):.3f}), {how['n0']} by the sharper least-member bound "
                  f"(largest bound/2^71 {float(worst_n0):.3f}); {again} after lowering the bound for n_0"
                  + (f"; NOT ruled out: {bad[:5]}" if bad else ""), flush=True)
        elif m in (1, m_max) or m % 20 == 0:
            print(f"m = {m:3d}: K < {float(U):.3e}, no candidates", flush=True)
        summary.append({"m": m, "U": U, "candidates": len(cands), "chain_sum": how["sum"], "smallest_member": how["n0"],
                        "after_lowering": again, "max_sum_over_K": float(worst_sum),
                        "max_bound_over_2^71": float(worst_n0), "not_ruled_out": bad})
    print(f"{'PASS' if ok_all else 'FAIL'}: every m in [{m_min}, {m_max}] ruled out ({total} candidates; {time.time() - t0:.0f} s)")
    if "--summary" in sys.argv:
        with open(os.path.join(HERE, "..", "runs", f"verify_cycles_summary_m{m_min}-{m_max}.json"), "w") as f:
            json.dump(summary, f, indent=1)
    return ok_all


if __name__ == "__main__":
    sys.exit(0 if main() else 1)
