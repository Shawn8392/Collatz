#!/usr/bin/env python3
"""audit3: tests of the three-step term of proof/verify_cycles3.py (read only; nothing there is modified).

Run:  python3 -I review3_tests.py            (about a minute)
Checks, for a few hard candidates (q43 = 205632218873398596256 at m = 113..121 and the smallest-eta candidates
of m = 110 and 113):
  R1  (DH - 2^128)/2^128 >= delta - 1 and the step3 rounding: step3(g) >= g + 2^64((delta-1) M_3 - 3 + 3 eps)
  R2  step3 looks up the first M_3 point N >= ceil(g / 2^64) (linear scan), and returns None beyond the table
  R3  chain() >= an exact-rational recomputation of the same recurrence (r = 1, 2, 3; delta := DH/2^128), and the
      excess is tiny (only the roundings)
  R4  tail_sum(G[J], J) == sum(G[J:]) for every J (the restarted chain reproduces the chain)
  R5  tail_sum(y) is nondecreasing in y (integer y <= 200) for every J
  R6  with the M_3 table unloaded, verify_cycles3.chain/tail_sum/rule_out equal verify_cycles.chain/... exactly
  R7  with M_3 loaded, every G_j is <= the M_2-only G_j (the min only gains options)
"""
import random
import sys
from decimal import Decimal, getcontext
from fractions import Fraction as Fr

sys.path.insert(0, "/mnt/project-files/collatz/proof")
import verify_cycles as vc      # noqa: E402
import verify_cycles3 as vc3    # noqa: E402

getcontext().prec = 300
DELTA = Decimal(3).ln() / Decimal(2).ln()
fails = []


def check(cond, msg):
    print(("ok   " if cond else "FAIL ") + msg, flush=True)
    if not cond:
        fails.append(msg)


Q43 = 205632218873398596256


def first_ge(pts, n):
    c = [N for N in pts if N >= n]
    return min(c) if c else None


def exact_chain3(X0, m, dhi, use3):
    eps = Fr(1, 2**60)
    g = [Fr(X0, 2**64)]
    for j in range(1, m):
        b = dhi * g[j - 1] - 1 + eps
        if j >= 2:
            c = -((-g[j - 2].numerator) // g[j - 2].denominator)
            N2 = first_ge(vc3.MN, c)
            if N2 is not None:
                b = min(b, g[j - 2] + (dhi - 1) * vc3.MTAB[N2] - 2 + 2 * eps)
        if use3 and j >= 3:
            c = -((-g[j - 3].numerator) // g[j - 3].denominator)
            N3 = first_ge(vc3.M3N, c)
            if N3 is not None:
                b = min(b, g[j - 3] + (dhi - 1) * vc3.M3TAB[N3] - 3 + 3 * eps)
        g.append(b)
    return g


def x0_of(m, eta_lo, rounds_hi=None):
    lam = eta_lo * vc3.LN2_LO
    hi = Fr(m) / lam if rounds_hi is None else rounds_hi
    H = -((-hi.numerator) // hi.denominator)
    return (H ** 1024).bit_length() << (vc3.SC - 10)


def main():
    vc.load_table(extra=True)
    vc3.load_table(extra=True)
    # ---- R6 first (M_3 not loaded yet)
    cases = []
    P43 = -((-Q43 * vc3.D_LO.numerator) // vc3.D_LO.denominator)   # ceil(K delta) (delta not rational)
    for m in range(113, 122):
        cases.append((m, Q43, P43, P43 - Q43 * vc3.D_HI))
    for m in (110, 113):
        U = vc3.ceiling(m)
        c = Fr(m) / (vc3.LO * vc3.LN2_LO)
        cands = vc3.candidates(U, c)
        cands.sort(key=lambda z: z[2])
        cases += [(m, K, P, e) for K, P, e in cands[:3]]
        rng = random.Random(m)
        cases += [(m, K, P, e) for K, P, e in rng.sample(cands, 3)]
    ok6 = True
    for m, K, P, e in cases:
        X0 = x0_of(m, e)
        G2 = vc.chain(X0, m)
        G3 = vc3.chain(X0, m)
        ok6 &= G2 == G3
        ok6 &= all(vc.tail_sum(y, J, m, G2) == vc3.tail_sum(y, J, m, G3) for J in (1, 2, 3, m // 2, m - 1)
                   for y in (0, G2[J], 80 * vc3.ONE))
        ok6 &= vc.rule_out(m, K, e) == vc3.rule_out(m, K, e)
    check(ok6, f"R6 without --m3: chain, tail_sum and rule_out identical to verify_cycles ({len(cases)} cases)")
    # ---- load M_3
    vc3.load_m3()
    print(f"   M_3 table: {len(vc3.M3N)} points, N = {vc3.M3N[0]}..{vc3.M3N[-1]}")
    dm1 = Fr(vc3.DH - (1 << 128), 1 << 128)
    check(Decimal(dm1.numerator) / Decimal(dm1.denominator) >= DELTA - 1, "R1 (DH - 2^128)/2^128 >= delta - 1")
    rng = random.Random(7)
    ok1 = ok2 = True
    gs = [rng.randrange(60 << 64, 4000 << 64) for _ in range(3000)] + [N << 64 for N in vc3.M3N] + \
         [(N << 64) + 1 for N in vc3.M3N] + [(N << 64) - 1 for N in vc3.M3N]
    for g in gs:
        b = vc3.step3(g)
        need = -((-g) >> 64)
        N3 = first_ge(vc3.M3N, need)
        if N3 is None:
            ok2 &= b is None
            continue
        ok2 &= b is not None
        if b is None:
            continue
        exact = Fr(g) + Fr(2**64) * (dm1 * vc3.M3TAB[N3] - 3 + 3 * Fr(1, 2**60))
        ok1 &= Fr(b) >= exact and Fr(b) - exact < 1
        # the lookup really is the first point >= ceil(g/2^64): recompute b with N3 and compare exactly
        ok2 &= b == g + (-((-(vc3.DH - (1 << 128)) * vc3.M3TAB[N3]) >> 64)) - 3 * vc3.ONE + 3 * vc3.EPS
    check(ok1, f"R1 step3(g) >= g + 2^64((delta-1)M_3 - 3 + 3eps), rounding < 1 unit ({len(gs)} values of g)")
    check(ok2, "R2 step3 uses the first M_3 point >= ceil(g/2^64) and returns None beyond the table")
    dhi = Fr(vc3.DH, 1 << 128)
    for m, K, P, e in cases:
        X0 = x0_of(m, e)
        G = vc3.chain(X0, m)
        g = exact_chain3(X0, m, dhi, True)
        up = all(Fr(G[j], 2**64) >= g[j] for j in range(m))
        gap = max(Fr(G[j], 2**64) - g[j] for j in range(m))
        G2 = vc.chain(X0, m)
        r = vc3.rule_out(m, K, e)
        check(up and gap < Fr(1, 1000), f"R3 m={m} K={K}: chain >= exact 3-step chain, max excess {float(gap):.1e};"
              f" sum/K {float(Fr(sum(G), K * vc3.ONE)):.4f} (M_2 only {float(Fr(sum(G2), K * vc3.ONE)):.4f});"
              f" rule_out {r[0] if r else None}")
        check(all(G[j] <= G2[j] for j in range(m)), f"R7 m={m} K={K}: G_j(M_3) <= G_j(M_2 only) for all j")
        check(all(vc3.tail_sum(G[J], J, m, G) == sum(G[J:]) for J in range(1, m)),
              f"R4 m={m} K={K}: tail_sum(G[J]) == sum(G[J:]) for all J")
        if K == Q43 and m in (116, 120):
            mono = True
            for J in range(1, m):
                prev = None
                for y in range(0, 201):
                    v = vc3.tail_sum(y * vc3.ONE, J, m, G)
                    if prev is not None and v < prev:
                        mono = False
                    prev = v
            check(mono, f"R5 m={m} K=q43: tail_sum(y) nondecreasing in integer y <= 200, all J")
    print("FAILURES:", fails if fails else "none")


if __name__ == "__main__":
    main()
