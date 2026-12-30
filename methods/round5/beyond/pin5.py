# pin5.py (round5/beyond, 28 Dec 2026)
# Class C2 (valuations at primes q >= 5 of affine images) dies by an adapted splicing step.  Key point: along a chain
# that follows an expanding word w, T^j(y) - T^j(r) = (3^{b_j}/2^j)(y - r), and 3^{b_j}/2^j is a q-adic UNIT for q >= 5.
# So q-adic closeness to the periodic point r is neither gained nor lost: impose y = r (mod q^s) once (CRT, s*log2 q bits)
# and every v_q(a T^j y + b) < s is pinned to its value at r's orbit for the whole chain; restarts mod mu = 3^t q^s ...
# preserve it.  This script checks (1) pinning along a chain with the condition, (2) non-pinning without it,
# (3) one restart y' with Psi(y') = Psi(e) for the enlarged feature map (v2, v3, v5, v7 of four forms, lookahead 3,
# bit length, top 12 bits, residues mod 2^20 and mod 3^4 5^2 7^2 11).  Target: toy P({1,7,13}) mod 16.
import math
from fractions import Fraction
S = {1, 7, 13}
def T(x): return (3 * x + 1) // 2 if x & 1 else x // 2
def Tpar(n, k):
    w = []
    for _ in range(k):
        w.append(n & 1); n = (3 * n + 1) // 2 if n & 1 else n // 2
    return tuple(w)
def vq(x, q):
    if x == 0: return 99
    c = 0
    while x % q == 0: x //= q; c += 1
    return c
def vq_frac(fr, q): return vq(fr.numerator, q) - vq(fr.denominator, q)
FORMS = [(1, 1), (1, 12), (5, -36), (7, 3)]
def Tfrac(x):  # T on Z_(2) rationals with odd denominator: parity = numerator parity
    return (3 * x + 1) / 2 if x.numerator % 2 else x / 2
def psi_val(x, J=3, primes=(2, 3, 5, 7)):
    out = []
    y = x
    for j in range(J + 1):
        out.append(tuple(tuple(min(vq(a * y + b, q), 40) for q in primes) for a, b in FORMS)); y = T(y)
    return tuple(out)
def psi_val_r(r, J=3, primes=(2, 3, 5, 7)):
    out = []; y = r
    for j in range(J + 1):
        out.append(tuple(tuple(vq_frac(a * y + b, q) for q in primes) for a, b in FORMS)); y = Tfrac(y)
    return tuple(out)
def psi_full(x, K=12, J=3):
    out = []; y = x
    for j in range(J + 1):
        l = y.bit_length(); out.append((l if j == 0 else None, y >> (l - K) if j == 0 else None, y % (1 << 20), y % (81 * 25 * 49 * 11)))
        y = T(y)
    return tuple(out), psi_val(x)

# expanding word in the toy's MIXED SCC: (011)^20 0001011  (67 steps, 43 odd: 3^43 > 2^67)
w = [0, 1, 1] * 20 + [0, 0, 0, 1, 0, 1, 1]
p, b = len(w), sum(w)
assert 3**b > 2**p
cw = 0
for t, bit in enumerate(w):
    if bit: cw = 3 * cw + (1 << t)
# T^p(x) = (3^b x + c)/2^p along w, where c is built MSB-first: recompute properly
def affine(word):
    A, C = 1, 0   # T^t(x) = (A x + C) / 2^t
    for t, bit in enumerate(word):
        if bit: A, C = 3 * A, 3 * C + (1 << t)
    return A, C
A, C = affine(w)
r = Fraction(C, (1 << p) - A)          # periodic point, negative rational
assert r < 0
# r's orbit avoids S mod 16 and follows w
x = r; ok = True
for t in range(3 * p):
    num = (x.numerator * pow(x.denominator, -1, 1 << 30)) % (1 << 30)
    if num % 16 in S: ok = False
    if (num & 1) != w[t % p]: ok = False
    x = Tfrac(x)
print(f"word w = (011)^20 0001011: p = {p}, b = {b}, drift per period {b*math.log2(3)-p:+.4f} bits; r = c/(2^p-3^b) < 0; "
      f"orbit of r follows w and avoids S mod 16: {ok}")
pin_r = psi_val_r(r)
print("valuations (v2,v3,v5,v7) of x+1, x+12, 5x-36, 7x+3 at T^j r, j=0..3:", pin_r)

def chain_start(N, s5, s7, extra_bits=40):
    mod2 = 1 << (N * p)
    r2 = (r.numerator * pow(r.denominator, -1, mod2)) % mod2
    if s5 + s7 == 0:
        return r2 + mod2 * ((1 << extra_bits) + 12345)
    mq = 5**s5 * 7**s7
    rq = (r.numerator * pow(r.denominator, -1, mq)) % mq
    # CRT
    z = (r2 + mod2 * (((rq - r2) * pow(mod2, -1, mq)) % mq)) % (mod2 * mq)
    return z + mod2 * mq * ((1 << extra_bits) + 12345)

for label, (s5, s7) in [("WITH y = r mod 5^6 7^5", (6, 5)), ("WITHOUT the 5-,7-adic condition", (0, 0))]:
    N = 30
    y = chain_start(N, s5, s7)
    vals = []; adm = True
    z = y
    for i in range(N - 2):
        vals.append(psi_val(z))
        for j in range(p):
            if z % 16 in S: adm = False
            z = T(z)
    distinct = len(set(vals)); match = sum(v == pin_r for v in vals)
    v57 = sorted(set(tuple(tuple(f[2:]) for f in v[0]) for v in vals))[:4]
    print(f"{label}: chain of {N-2} periods from a {y.bit_length()}-bit y, all steps admissible: {adm}; "
          f"distinct valuation vectors at period starts: {distinct}; equal to r's: {match}/{N-2}; sample (v5,v7) at j=0: {v57}")

# restart: junction e with R = 2 periods left on the pinned chain; y' = e (mod mu), y' = r (mod 2^{N'p}), y' <= e
N = 30; y = chain_start(N, 6, 5); e = y
for i in range(N - 2):
    for j in range(p): e = T(e)
mu = 3**10 * 5**6 * 7**5 * 11
l = e.bit_length(); K = 12
Np = max(n for n in range(1, 200) if (1 << (n * p)) * mu <= (1 << (l - K - 3)))
mod2 = 1 << (Np * p); r2 = (r.numerator * pow(r.denominator, -1, mod2)) % mod2
z = (r2 + mod2 * (((e % mu - r2) * pow(mod2, -1, mu)) % mu)) % (mod2 * mu)
yp = e - ((e - z) % (mod2 * mu))
assert yp % mu == e % mu and yp % mod2 == r2 and yp <= e
Fe, Ve = psi_full(e); Fy, Vy = psi_full(yp)
print(f"restart: e has {l} bits; y' follows w for N' = {Np} periods (e had 2 left); Psi(y') == Psi(e): residues/bitlength/top bits "
      f"{Fe == Fy}, valuations v2,v3,v5,v7 {Ve == Vy}; y' != e: {yp != e}")

# which period starts differ from r's pinned vector (expected: only i = 0, which has no w-past, so v3 is not yet pinned)
y = chain_start(30, 6, 5); z = y; bad = []
for i in range(28):
    v = psi_val(z)
    if v != pin_r: bad.append((i, [tuple(f[1] for f in v[j]) for j in range(4)] == [tuple(f[1] for f in pin_r[j]) for j in range(4)]))
    for j in range(p): z = T(z)
print("period starts whose valuation vector differs from r's (index, v3-part equal?):", bad)
