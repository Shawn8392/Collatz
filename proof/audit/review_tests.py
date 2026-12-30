#!/usr/bin/env python3
"""audit: small experiments on proof/verify_cycles.py (soundness of roundings and bookkeeping).

Run:  python3 -I review_tests.py [--extra-file PATH]
Imports verify_cycles from /mnt/project-files/collatz/proof (read only; nothing there is modified).
"""
import bisect
import random
import sys
from decimal import Decimal, getcontext
from fractions import Fraction as Fr

sys.path.insert(0, "/mnt/project-files/collatz/proof")
import verify_cycles as vc  # noqa: E402

getcontext().prec = 500
LN2 = Decimal(2).ln()
LN3 = Decimal(3).ln()
DELTA = LN3 / LN2
TOL = Decimal(10) ** -480          # Decimal ln is correctly rounded; 10^-480 covers the few roundings
fails = []


def check(cond, msg):
    print(("ok   " if cond else "FAIL ") + msg, flush=True)
    if not cond:
        fails.append(msg)


def D(x):
    return Decimal(x.numerator) / Decimal(x.denominator)


# T1: enclosures of ln 2, ln(3/2), delta and the 2^-128 constant DH
check(D(vc.LN2_LO) <= LN2 - TOL and LN2 + TOL <= D(vc.LN2_HI), "T1 LN2_LO <= ln 2 <= LN2_HI")
check(D(vc.LN32_LO) <= (LN3 - LN2) - TOL and (LN3 - LN2) + TOL <= D(vc.LN32_HI), "T1 ln(3/2) enclosure")
check(D(vc.D_LO) <= DELTA - TOL and DELTA + TOL <= D(vc.D_HI), "T1 D_LO <= delta <= D_HI")
check(Decimal(vc.DH) / Decimal(2) ** 128 >= DELTA, "T1 DH / 2^128 >= delta")
check(Decimal(vc.DH - (1 << 128)) / Decimal(2) ** 128 >= DELTA - 1, "T1 (DH - 2^128) / 2^128 >= delta - 1")
check(vc.EPS == 16 and vc.ONE == 1 << 64, "T1 EPS = 2^-60 and ONE = 1 in units of 2^-64")
eps_true = (1 + Decimal(1) / (Decimal(2) ** 71 + 1)).ln() / LN2
check(eps_true < Decimal(2) ** -60, f"T1 log2(1 + 1/(2^71+1)) = {float(eps_true):.3e} < 2^-60")

# T2: log2_up and the X0 of rule_out are upper bounds for log2(H)
rng = random.Random(1)
Hs = [1, 2, 3, 4, 5, 7, 8, 9, 2**71 - 1, 2**71, 2**71 + 1] + [rng.randrange(1, 2**200) for _ in range(300)]
Hs += [2**k + d for k in range(1, 120, 7) for d in (-1, 0, 1)]
ok = True
for H in Hs:
    if H < 1:
        continue
    lg = Decimal(H).ln() / LN2
    ok &= D(vc.log2_up(H)) >= lg
    X0 = (H ** 1024).bit_length() << (vc.SC - 10)
    ok &= Decimal(X0) / Decimal(2) ** 64 >= lg
    ok &= Decimal(X0) / Decimal(2) ** 64 - lg <= Decimal(1) / 1024 + TOL
check(ok, f"T2 log2_up(H) and X0 >= log2 H (and within 1/1024) for {len(Hs)} values of H")

# T3: GEOM[n] >= 1 + delta + ... + delta^(n-1)
ok, s, t = True, Decimal(0), Decimal(1)
for n in range(1, 401):
    s += t
    t *= DELTA
    ok &= Decimal(vc.GEOM[n]) >= s
    ok &= Decimal(vc.GEOM[n]) - s < 1 + s * Decimal(10) ** -15
check(ok, "T3 GEOM[n] >= sum_{i<n} delta^i (and tight) for n <= 400")

# T4: candidates(U, c) against a brute-force scan
def brute_cands(U, c):
    """all K < U with 0 < ceil(K delta) - K delta < c, in integer arithmetic with delta to 300 bits"""
    out = []
    DD = int(DELTA * (Decimal(2) ** 300))          # floor(delta 2^300) (error < 1e-100, far below any margin)
    cc = c * (1 << 300)
    for K in range(1, U):
        x = K * DD                                  # ~ K delta 2^300
        P = (x >> 300) + 1
        eta = (P << 300) - x                        # ~ eta 2^300
        if eta < cc:
            out.append((K, P))
    return out


for U, c in [(10**5, Fr(1, 10**3)), (2 * 10**5, Fr(1, 3 * 10**4)), (3 * 10**5, Fr(7, 10**5)), (10**6, Fr(1, 10**6)),
             (987654, Fr(1, 77777)), (10**6, Fr(1, 10**4)), (3 * 10**6, Fr(3, 10**5)), (2 * 10**6, Fr(1, 2 * 10**6))]:
    got = [(K, P) for K, P, _ in vc.candidates(U, c)]
    want = brute_cands(U, c)
    check(got == want, f"T4 candidates(U={U}, c={float(c):.2e}): {len(got)} found, brute force {len(want)}")

# T4b: eta_lo <= eta for the real candidates of m = 100 and m = 110 (eta from 500-digit delta)
for m in (100, 110):
    U = vc.ceiling(m)
    c = Fr(m) / (vc.LO * vc.LN2_LO)
    cands = vc.candidates(U, c)
    ok = all(0 < D(e) <= P - K * DELTA + TOL and P - K * DELTA < D(c) for K, P, e in cands)
    check(ok, f"T4b m={m}: {len(cands)} candidates, 0 < eta_lo <= eta < c for all")

# T5/T6/T7 on chain, tail_sum, target
def exact_chain(X0, m, dhi):
    """Lemma 8 in exact rationals (delta := dhi, eps = 2^-60), table lookup by linear scan."""
    eps = Fr(1, 2**60)
    g = [Fr(X0, 2**64)]
    for j in range(1, m):
        b = dhi * g[j - 1] - 1 + eps
        if j >= 2:
            need = -((-g[j - 2].numerator) // g[j - 2].denominator)
            pts = [N for N in vc.MN if N >= need]
            if pts:
                b = min(b, g[j - 2] + (dhi - 1) * vc.MTAB[min(pts)] - 2 + 2 * eps)
        g.append(b)
    return g


def hard_cases(extra):
    vc.load_table(extra=extra)
    out = []
    for m in (104, 107, 109, 110):
        U = vc.ceiling(m)
        c = Fr(m) / (vc.LO * vc.LN2_LO)
        cands = vc.candidates(U, c)
        scored = []
        for K, P, e in cands:
            lam = e * vc.LN2_LO
            hi = Fr(m) / lam
            H = -((-hi.numerator) // hi.denominator)
            X0 = (H ** 1024).bit_length() << (vc.SC - 10)
            G = vc.chain(X0, m)
            scored.append((Fr(sum(G), K * vc.ONE), K, P, e, X0, G))
        scored.sort(key=lambda z: -z[0])
        out += [(m,) + z for z in scored[:6]]
    return out


if __name__ == "__main__":
    extra_file = None
    if "--extra-file" in sys.argv:
        extra_file = sys.argv[sys.argv.index("--extra-file") + 1]
        vc.EXTRA = extra_file
    cases = hard_cases(extra=extra_file is not None)
    dhi = Fr(vc.DH, 1 << 128)
    for m, ratio, K, P, e, X0, G in cases:
        g = exact_chain(X0, m, dhi)
        up = all(Fr(G[j], 2**64) >= g[j] for j in range(m))
        gap = max(Fr(G[j], 2**64) - g[j] for j in range(m))
        tsum_ok = all(vc.tail_sum(G[J], J, m, G) == sum(G[J:]) for J in range(1, m))
        print(f"   m={m} K={K} sum/K={float(ratio):.4f} rule_out={vc.rule_out(m, K, e)[:2]}", flush=True)
        check(up and gap < Fr(1, 1000), f"T5 chain >= exact-rational chain, max excess {float(gap):.2e} (m={m} K={K})")
        check(tsum_ok, f"T6 tail_sum(G[J]) == sum(G[J:]) for all J, m={m} K={K}")
        if ratio > 1:
            mono = True
            for J in range(1, m):
                prev = None
                for y in range(0, 201, 1):
                    v = vc.tail_sum(y * vc.ONE, J, m, G)
                    if prev is not None and v < prev:
                        mono = False
                    prev = v
            check(mono, f"T7 tail_sum(y) nondecreasing in integer y <= 200, all J, m={m} K={K}")
    print("FAILURES:", fails if fails else "none")
