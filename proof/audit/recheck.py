#!/usr/bin/env python3
"""audit: an independent re-implementation of the rule-out step (Lemmas 4, 8, 9) of verify_cycles.py.

Different arithmetic on purpose: values in units of 2^-96 (not 2^-64), delta and ln 2 from Python's
Decimal (correctly rounded ln at 130 digits, widened by 10^-120), log2 via Decimal (not bit lengths),
GEOM from Decimal, t_J by a linear scan over y (not bisection), table lookup by a hand-written search.
The candidate list (K, P) still comes from verify_cycles.candidates (tested separately).

Usage: python3 -I recheck.py M_MIN M_MAX [--extra-file PATH] [--grid-only]
Prints, per m, how many candidates are ruled out by the chain sum / by the smallest member, the largest
sum/K and the largest n_0 bound / 2^71, and lists any candidate that is not ruled out.
"""
import json
import sys
import time
from decimal import Decimal, getcontext, ROUND_CEILING, ROUND_FLOOR
from fractions import Fraction as Fr

sys.path.insert(0, "/mnt/project-files/collatz/proof")
import verify_cycles as vc  # noqa: E402  (only for candidates() and ceiling())

getcontext().prec = 130
W = Decimal(10) ** -120
LN2_D = Decimal(2).ln()
DELTA_D = Decimal(3).ln() / LN2_D
DEL_HI = Fr(DELTA_D + W)                 # exact rational >= delta
DEL_LO = Fr(DELTA_D - W)
LN2_LOW = Fr(LN2_D - W)                  # <= ln 2
SCALE = 96
ONE = 1 << SCALE
EPS = 1 << (SCALE - 60)                  # 2^-60
DU = -((-DEL_HI.numerator << SCALE) // DEL_HI.denominator)   # ceil(delta_hi 2^96)
LO = 2**71 + 1


def ceil_div(a, b):
    return -((-a) // b)


def log2_units_up(H):
    """an integer >= 2^96 log2(H) for an integer H >= 1"""
    if H == 1:
        return 0
    v = (Decimal(H).ln() / LN2_D + W) * (Decimal(2) ** SCALE)
    return int(v.to_integral_value(rounding=ROUND_CEILING)) + 1


def load(extra_file, grid_only):
    tab = {}
    paths = ["/mnt/project-files/collatz/two_rise_table.json"] + ([] if grid_only else [extra_file])
    for p in paths:
        with open(p) as f:
            for k, v in json.load(f).items():
                tab[int(k)] = int(v)
    keys = sorted(tab)
    return keys, [tab[k] for k in keys]


def first_at_least(keys, x):
    """index of the smallest key >= x, or len(keys)"""
    lo, hi = 0, len(keys)
    while lo < hi:
        mid = (lo + hi) // 2
        if keys[mid] >= x:
            hi = mid
        else:
            lo = mid + 1
    return lo


def step(prev2, prev1, keys, vals, two):
    b = ceil_div(DU * prev1, ONE) - ONE + EPS
    if two:
        i = first_at_least(keys, ceil_div(prev2, ONE))
        if i < len(keys):
            b = min(b, prev2 + (DU - ONE) * vals[i] - 2 * ONE + 2 * EPS)
    return b


def chain(X0, m, keys, vals):
    G = [X0]
    for j in range(1, m):
        G.append(step(G[j - 2] if j >= 2 else None, G[j - 1], keys, vals, j >= 2))
    return G


def tail(y, J, m, G, keys, vals):
    p2, p1, tot = G[J - 1], y, y
    for j in range(J + 1, m):
        b = step(p2, p1, keys, vals, True)
        tot += b
        p2, p1 = p1, b
    return tot


GEOMD = [Decimal(0)]
_t = Decimal(1)
for _ in range(400):
    GEOMD.append(GEOMD[-1] + _t)
    _t *= DELTA_D
GEOMU = [int(((g * (1 + W)) * ONE).to_integral_value(rounding=ROUND_CEILING)) + 1 for g in GEOMD]  # >= 2^96 sum


def rule_out(m, K, P, keys, vals):
    eta_lo = P - K * DEL_HI
    assert eta_lo > 0
    lam = eta_lo * LN2_LOW
    hi = Fr(m) / lam
    for rounds in range(20):
        H = ceil_div(hi.numerator, hi.denominator)
        X0 = log2_units_up(H)
        G = chain(X0, m, keys, vals)
        tot = sum(G)
        if K * ONE >= tot:
            return "sum", Fr(tot, K * ONE), rounds
        A, E, S = 0, Fr(0), 0
        for J in range(1, m):
            S += G[J - 1]
            need = K * ONE - S
            t_old = need // GEOMU[m - J] if need > 0 else 0          # x(n_J) > (K - S_J)/GEOM
            t_new = 0
            if need > 0:
                y = 0
                while y <= 200 and tail(y * ONE, J, m, G, keys, vals) < need:
                    t_new = y
                    y += 1
            t = max(t_old, t_new)
            if t <= 71:
                A += 1
            else:
                E += Fr(1, 2**t - 1) if t < 4096 else Fr(1, 1 << 4095)
        if lam <= E:
            return None
        hi2 = (1 + A) / (lam - E)
        if hi2 <= LO:
            return "n0", hi2, rounds
        if hi2 >= hi:
            return None
        hi = hi2
    return None


def main():
    m_min, m_max = int(sys.argv[1]), int(sys.argv[2])
    extra = "/mnt/project-files/collatz/two_rise_extra_m110.json"
    if "--extra-file" in sys.argv:
        extra = sys.argv[sys.argv.index("--extra-file") + 1]
    keys, vals = load(extra, "--grid-only" in sys.argv)
    assert all(a <= b for a, b in zip(vals, vals[1:]))
    print(f"table: {len(keys)} points, N <= {keys[-1]} (extra: {'none' if '--grid-only' in sys.argv else extra})")
    allok = True
    t0 = time.time()
    for m in range(m_min, m_max + 1):
        U = vc.ceiling(m)
        c = Fr(m) / (vc.LO * vc.LN2_LO)
        cands = vc.candidates(U, c)
        nsum = nn0 = 0
        wsum, wn0, bad = Fr(0), Fr(0), []
        for K, P, _ in cands:
            r = rule_out(m, K, P, keys, vals)
            if r is None:
                bad.append(K)
            elif r[0] == "sum":
                nsum += 1
                wsum = max(wsum, r[1])
            else:
                nn0 += 1
                wn0 = max(wn0, r[1] / LO)
        allok &= not bad
        if cands:
            print(f"m={m}: {len(cands)} candidates, {nsum} by sum (max sum/K {float(wsum):.4f}), {nn0} by n0 "
                  f"(max bound/2^71 {float(wn0):.4f})" + (f"  NOT RULED OUT: {bad[:6]}" if bad else ""), flush=True)
    print(("PASS" if allok else "FAIL") + f" m={m_min}..{m_max} ({time.time() - t0:.0f} s)")


if __name__ == "__main__":
    main()
