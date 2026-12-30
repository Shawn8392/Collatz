# two_place_identity.py  (agent "series", deep dive, 23 Dec 2026)
# Checks for part (a) of the lead's analysis of arithmetic.md section 8.
#   T_q(x) = x/2 (x even), (q x + 1)/2 (x odd), q odd.  Odd steps at times d_0 < d_1 < ...
#   F_x(t) = sum_i 2^{d_i} t^{i+1};  S_m = F truncated after m terms, evaluated at t = 1/q.
# (1) exact identity S_{a_k} = 2^k x_k / q^{a_k} - x   (a_k = #odd steps before time k)
# (2) real behaviour at t = 1/q: limit n*(prod(1+1/(q x_j)) - 1) when sum 1/|x_j| < oo;
#     2-adic behaviour: |S_{a_k} + x|_2 = 2^{-k}|x_k|_2 -> 0, so the 2-adic value is -x.
# (3) the mismatch "real value != 2-adic value" holds iff prod != 0; it does not use x > 0.
# (4) for an orbit that reaches the cycle {1,2}, F_x is rational: F_x = P_k + 2^k t^{a_k} t/(1-4t),
#     and the RATIONAL FUNCTION takes the value -x at t = 1/3 (same in every completion).
from fractions import Fraction as Fr
import math

def step(x, q):
    return ((q * x + 1) // 2, 1) if x % 2 else (x // 2, 0)

def v2(n):
    n = abs(n); v = 0
    if n == 0: return 10**9
    while n % 2 == 0: n //= 2; v += 1
    return v

def identity_check(x0, q, steps):
    x = x0; k = 0; a = 0; S = Fr(0); ok = True
    for _ in range(steps):
        if x % 2:
            S += Fr(2**k, q**(a + 1)); a += 1
        x, _ = step(x, q); k += 1
        if S != Fr(2**k * x, q**a) - x0: ok = False
    return ok, k, a, x

print("(1) exact identity S_{a_k} = 2^k x_k / q^{a_k} - x0 at every step")
for (x0, q, st) in [(27, 3, 111), (97, 3, 118), (871, 3, 178), (-5, 3, 300), (-17, 3, 300),
                    (-1, 3, 50), (7, 5, 400), (3, 5, 400), (13, 5, 300), (-3, 3, 300)]:
    ok, k, a, x = identity_check(x0, q, st)
    print("   q=%d x0=%5d steps=%4d odd=%4d  identity holds: %s" % (q, x0, k, a, ok))

print("\n(2) real partial sums at t=1/q versus x0*(prod-1); 2-adic distance of S to -x0")
def real_and_2adic(x0, q, steps):
    x = x0; k = 0; a = 0; S = Fr(0); logprod = 0.0; out = []
    for s in range(steps):
        if x % 2:
            S += Fr(2**k, q**(a + 1)); a += 1
            logprod += math.log1p(1.0 / (q * x))
        x, _ = step(x, q); k += 1
        if s + 1 in (50, 100, 200, 400, 800, 1600):
            out.append((s + 1, float(S), x0 * (math.exp(logprod) - 1), v2(2**k * x)))
    return out
for (x0, q, st) in [(7, 5, 1600), (-5, 3, 1600), (-17, 3, 1600), (27, 3, 200)]:
    print("   q=%d x0=%d" % (q, x0))
    for (s, Sf, pv, val) in real_and_2adic(x0, q, st):
        print("      after %4d steps: real S = %.10g   x0*(prod-1) = %.10g   v2(S + x0) = %d" % (s, Sf, pv, val))
print("   (for q=5, x0=7 the real sum converges to a POSITIVE number while the 2-adic sum -> -7;")
print("    for the negative 3x+1 cycles the real sum converges to -x0 = 5, 17 because prod -> 0;")
print("    for 27 the real sum diverges: the orbit sits on the cycle {1,2}.)")

print("\n(3) the mismatch does not use positivity: for ANY nonzero integers x_j with sum 1/|x_j| < oo,")
print("    prod (1 + 1/(q x_j)) is an absolutely convergent product of NONZERO factors (x_j != -1/q), so prod != 0")
print("    and the real value x0*(prod-1) differs from the 2-adic value -x0.  Example: factors for a")
print("    hypothetical negative divergent orbit x_j = -(2^j+1):",
      "prod = %.6f (nonzero)" % math.exp(sum(math.log1p(-1.0 / (3 * (2**j + 1))) for j in range(1, 200))))

print("\n(4) rational continuation of F_x to t = 1/3 for orbits reaching 1 (value must be -x0)")
for x0 in (27, 97, 871, 6171):
    x = x0; k = 0; a = 0; P = Fr(0)
    while x != 1:
        if x % 2: P += Fr(2**k, 3**(a + 1)); a += 1
        x, _ = step(x, 3); k += 1
    t = Fr(1, 3)
    val = P + Fr(2**k) * t**a * (t / (1 - 4 * t))
    print("   x0=%5d: k=%d, a=%d, rational F_x(1/3) = %s" % (x0, k, a, val))
