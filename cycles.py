"""Idea 3 start: how long would another Collatz cycle have to be?

Run:  python3 cycles.py            (pure Python, a few seconds)

Setup (T map: n/2 or (3n+1)/2). Take a cycle of T with k steps, a of them odd.
Multiplying T(x)/x around the loop gives exactly 1:
    T(x)/x = 1/2 for even x,  (3/2)(1 + 1/(3x)) for odd x
so  2^k / 3^a = product over odd members x of (1 + 1/(3x)).
Every member of a cycle other than 1-2 exceeds the verified bound M = 2^71 (Barina 2025),
so each factor is below 1 + 1/(3M) and
    0 < k - a*log2(3) < a / (3 M ln 2).                      (*)
So k/a must be an extraordinarily good approximation of log2(3) from above.
This script finds the smallest a that (*) allows, using continued fractions.
It is the same idea as the cycle equations on Shawn's board, done for all cycles at once.
"""

from decimal import Decimal, getcontext

getcontext().prec = 120
LN2, LN3 = Decimal(2).ln(), Decimal(3).ln()
ALPHA = LN3 / LN2  # log2(3)


def upper_approximations(qmax):
    """All fractions p/q > log2(3) met on the Stern-Brocot path, in order of growing q.

    These include every best upper approximation, so for any A the minimum of
    g(a) = ceil(a*alpha) - a*alpha over a <= A is attained at one of them.
    """
    lp, lq, up, uq = 1, 1, 2, 1  # 1/1 < alpha < 2/1
    out = [(up, uq)]
    while True:
        mp, mq = lp + up, lq + uq
        if mq > qmax:
            break
        if Decimal(mp) > ALPHA * mq:
            up, uq = mp, mq
            out.append((up, uq))
        else:
            lp, lq = mp, mq
    return out


def smallest_allowed_a(M, qmax=10**16):
    """Least a for which some integer k satisfies (*).

    (*) says k/a lies in the open interval (alpha, alpha + eps) with eps = 1/(3 M ln 2).
    The fraction with the smallest denominator in that interval is the first fraction on the
    Stern-Brocot path to alpha that lands inside it, and it lies above alpha, so it is one of
    upper_approximations(). Its denominator is the least possible a.
    """
    eps = 1 / (3 * Decimal(M) * LN2)
    for p, q in upper_approximations(qmax):
        if Decimal(p) - q * ALPHA < q * eps:
            return q, (p, q)
    return None, None


def smallest_allowed_a_brute(M, amax):
    """Same question by brute force over a <= amax (for checking small cases)."""
    eps = 1 / (3 * Decimal(M) * LN2)
    for a in range(1, amax + 1):
        k = int((a * ALPHA).to_integral_value(rounding="ROUND_CEILING"))
        if Decimal(k) - a * ALPHA < a * eps:
            return a
    return None


def check_min_on_small_range(A=200000):
    """Brute force: min of g(a) over a <= x equals the running min over the approximations."""
    approx = upper_approximations(A)
    import math
    alpha = float(ALPHA)
    run, j, ok = float("inf"), 0, True
    brute = float("inf")
    for a in range(1, A + 1):
        brute = min(brute, math.ceil(a * alpha) - a * alpha)
        while j < len(approx) and approx[j][1] <= a:
            p, q = approx[j]
            run = min(run, p - q * alpha)
            j += 1
        ok &= abs(brute - run) < 1e-9
    return ok


def main():
    print(f"log2(3) = {str(ALPHA)[:40]}...")
    print("Brute-force check of the approximation step for a <= 200,000:",
          "PASS" if check_min_on_small_range() else "FAIL")

    # The trivial cycle 1 -> 2 -> 1 has k = 2, a = 1: 2^2/3^1 = 4/3 = 1 + 1/(3*1). Check the identity.
    assert Decimal(4) / 3 == 1 + Decimal(1) / 3

    # Check the Stern-Brocot shortcut against brute force on small bounds M.
    ok = all(smallest_allowed_a(M)[0] == smallest_allowed_a_brute(M, 200000) for M in (10, 100, 1000, 10**4, 10**5))
    print("Shortcut matches brute force for M = 10 .. 100,000:", "PASS" if ok else "FAIL")

    for label, M in [("2^40", 2**40), ("2^60", 2**60), ("2^68", 2**68), ("2^71 (current)", 2**71)]:
        a, (p, q) = smallest_allowed_a(M)
        k = int((a * ALPHA).to_integral_value(rounding="ROUND_CEILING"))
        print(f"verified to {label:>15}: any other cycle has at least {a:,} odd steps,"
              f" {k:,} T-steps, {a + k:,} C-steps   (near {p}/{q})")


if __name__ == "__main__":
    main()
