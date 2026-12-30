"""review_fast: the ceiling.  ceiling_q(m, 30) == verify_cycles3.ceiling(m) for m <= 122, and the e = 31 numbers
recomputed independently (Decimal logs, a separate continued fraction of log2 3, integer tests for L)."""
import math
import sys
import time
from decimal import Decimal as D, getcontext
from fractions import Fraction as Fr
sys.path.insert(0, "/mnt/project-files/collatz/proof/")
import verify_cycles3_fast as f
v = f.v
t0 = time.time()

# 1. equality with the reviewed checker for e = 30, and where Part 1 stops
for m in range(1, 123):
    assert f.ceiling_q(m, 30) == v.ceiling(m), m
    assert f.ceiling(m) == (v.ceiling(m), 30), m
try:
    v.ceiling(123)
    raise SystemExit("verify_cycles3.ceiling(123) did not fail")
except AssertionError:
    pass
assert f.ceiling_q(123, 30) is None
es = {m: f.ceiling(m)[1] for m in range(118, 134)}
assert all(es[m] == 30 for m in range(118, 123)) and all(es[m] == 31 for m in range(123, 128)) and es[128] == 32
print("1. ceiling_q(m, 30) == verify_cycles3.ceiling(m) for m = 1..122; verify_cycles3.ceiling(123) fails; "
      f"exponent e(m) for m = 118..133: {es}")

# 2. independent numbers (Decimal, 60 digits for logs; 130 digits for the continued fraction)
getcontext().prec = 130
LN2, LN3 = D(2).ln(), D(3).ln()
DEL = LN3 / LN2
getcontext().prec = 60
assert Fr(11, 10) > Fr(str(+LN3)) and Fr(str(+LN2)) > Fr(69, 100)


def least_L(e):            # least integer L with 2.718281828^L > 2.5 10^e, in integers: 2*2718281828^L > 5*10^(e+9L)
    L = 1
    while not 2 * 2718281828 ** L > 5 * 10 ** (e + 9 * L):
        L += 1
    return L


for e in (30, 31, 32):
    L = least_L(e)
    ln_bp = (D(25) / 10 * D(10) ** e).ln()
    print(f"2. e = {e}: L = {L}; ln(2.5 10^{e}) = {float(ln_bp):.6f} (< L: {ln_bp < L}); "
          f"2.718281828^(L-1) <= 2.5 10^{e}: {not 2 * 2718281828 ** (L - 1) > 5 * 10 ** (e + 9 * (L - 1))}")
assert least_L(30) == 70 and least_L(31) == 73

# GEOM[m] against the Decimal sum 1 + delta + ... + delta^(m-1)
getcontext().prec = 60
dl = +DEL
gsum = [D(0)]
t = D(1)
for j in range(140):
    gsum.append(gsum[-1] + t)
    t *= dl
worst = 0
for m in range(1, 140):
    assert gsum[m] <= v.GEOM[m] <= gsum[m] * (1 + D(10) ** -15) + 1, (m, v.GEOM[m], gsum[m])
    worst = max(worst, (v.GEOM[m] - gsum[m]) / gsum[m])
print(f"   1 + delta + ... + delta^(m-1) <= GEOM[m] <= that * (1 + {float(worst):.1e}) for m = 1..139 (an upper bound,"
      " not always the ceiling: the powers are rounded up to multiples of 2^-64)")


def part1(m, e, true_consts=False):
    """f(10^e) with the code's constants (or the true ones), and the derivative bound at 10^e."""
    L = least_L(e)
    LL = D(L) + D("0.38")
    if true_consts:
        LL = (D(25) / 10 * D(10) ** e).ln() + D("0.38")
        c = D("25.2") * LN3 / LN2
        lg = D(m).ln() / LN2
        g = gsum[m]
    else:
        c = D("25.2") * D("1.1") / D("0.69")
        lg = D((m ** 1024).bit_length()) / 1024
        g = D(v.GEOM[m])
    rhs = (1 + lg + c * LL * LL) * g
    der = g * c * 2 * LL / D(10) ** e
    return rhs, der


ok30 = [m for m in range(1, 140) if part1(m, 30)[0] < D(10) ** 30]
ok31 = [m for m in range(1, 140) if part1(m, 31)[0] < D(10) ** 31]
print(f"   Part 1 (code constants) holds at 10^30 for m <= {max(ok30)} (all of 1..{max(ok30)}: {ok30 == list(range(1, max(ok30) + 1))}); "
      f"at 10^31 for m <= {max(ok31)}")
assert max(ok30) == 122 and max(ok31) == 127
for m, e in [(115, 30), (122, 30), (123, 31), (127, 31), (128, 31)]:
    r, d = part1(m, e)
    rt, dt = part1(m, e, True)
    print(f"   m = {m}, e = {e}: f(10^e) <= {float(r):.4e} (true constants {float(rt):.4e}); f'(K) < {float(d):.4e} for K >= 10^e "
          f"(true {float(dt):.4e})")

# 3. Part 2: a separate continued fraction of delta (130-digit Decimal), last convergent q_n <= 10^e
getcontext().prec = 130
x, cf = DEL, []
for _ in range(75):
    a = int(x)
    cf.append(a)
    x = 1 / (x - a)
ps, qs = [1, cf[0]], [0, 1]
for a in cf[1:]:
    ps.append(a * ps[-1] + ps[-2])
    qs.append(a * qs[-1] + qs[-2])
ps, qs = ps[1:], qs[1:]
assert all(p == cv[0] and q == cv[1] for p, q, cv in zip(ps, qs, v.CONV)), "convergents differ"
for e in (30, 31):
    n = max(i for i, q in enumerate(qs) if q <= 10 ** e)
    eta = abs(qs[n] * DEL - ps[n])
    code_eta = min(abs(v.CONV[n][2]), abs(v.CONV[n][3]))
    rel = abs(D(code_eta.numerator) / D(code_eta.denominator) - eta) / eta
    print(f"3. e = {e}: n = {n}, q_n = {qs[n]:.6e}, q_(n+1) = {qs[n + 1]:.6e}, eta_min = {float(eta):.6e} "
          f"(code's enclosure differs by {float(rel):.1e} relative, below: {code_eta <= Fr(str(eta)) * (1 + Fr(1, 10**60))})")
    # U(m) from the Decimal eta_min and ln 2
    for m in range(1, 140):
        if (e == 30 and m > 122) or (e == 31 and not 123 <= m <= 127):
            continue
        hi = D(m) / (eta * LN2)
        H = math.ceil(hi) + 1
        x0 = Fr((H ** 1024).bit_length(), 1024)
        U = math.ceil(x0 * v.GEOM[m])
        assert U == f.ceiling_q(m, e), (m, e, U, f.ceiling_q(m, e))
        if m in (122, 123, 127):
            print(f"   m = {m}: U = {U:.4e} = ceiling_q(m, {e}); x0 = {float(x0):.4f}")
print(f"   U(m) recomputed from the Decimal eta_min equals ceiling_q for m <= 122 (e = 30) and 123..127 (e = 31)")
# 4. b' <= 2.5 K: b' = P/ln 3 + K with P <= K delta + 1
getcontext().prec = 60
print("4. b' <= 2.5K needs K >= " + str(min(K for K in range(1, 100) if (K * dl + 1) / LN3 + K <= D("2.5") * K)))
print(f"review_fast_ceiling: all checks passed ({time.time() - t0:.0f} s)")
