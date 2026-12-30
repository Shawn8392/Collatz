"""
setup_check.py -- verifies the set-up of the 'automatic' deep dive.
 (a) Bernstein-Lagarias formula Phi(s) = -sum 2^{d_i} 3^{-(i+1)} reproduces n mod 2^N.
 (b) eventually periodic s: Phi(W U^inf) = (2^r x_U - c_W)/3^a with x_U = c_U/(2^p - 3^b).
 (c) Lemma B on real orbits (integers, negative integers, rationals u/v, v odd):
     v2(u_{t1}-u_{t2}) = lambda(t1,t2)  and  lambda <= log2|u_{t1}-u_{t2}|, and the explicit bound
     lambda <= max(G(t1),G(t2)) + log2|u| + (2v/3) log2(e t2) + 1  (v=1: (1/3) log2(e t2)).
 (d) typical integer orbits: max lambda over pairs is ~ 2 log2(orbit length), far below the bound.
Run: python3 setup_check.py > setup_check.txt
"""
import random, math, sys, os
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from autolib import parity_seq_int, phi_mod, cycle_rational, LOG2_3
from fractions import Fraction

random.seed(20261223)
N = 256
M = 1 << N

print("(a) Phi formula vs n mod 2^N, N=256")
bad = 0
tests = [random.getrandbits(b) * random.choice([1, -1]) for b in (8, 64, 200, 255) for _ in range(25)]
tests += [1, 2, 3, 7, 27, -1, -5, -17, 0]
for n in tests:
    s = parity_seq_int(n, N)
    if phi_mod(s, N) != n % M:
        bad += 1
print(f"   {len(tests)} integers tested, mismatches = {bad}")

print("(b) eventually periodic words W U^inf vs cycle-rational formula")
bad = 0
cnt = 0
for _ in range(300):
    r = random.randint(0, 12)
    p = random.randint(1, 12)
    W = [random.randint(0, 1) for _ in range(r)]
    U = [random.randint(0, 1) for _ in range(p)]
    if (1 << p) == 3 ** sum(U):   # only U = 0^p ... never equal since p>=1; guard anyway
        continue
    s = (W + U * (N // p + 2))[:N]
    xU = cycle_rational(U)
    a = sum(W)
    cW = 0
    for e, w in enumerate(W):
        if w:
            cW = 3 * cW + (1 << e)
    rho = (2 ** r * xU - cW) / Fraction(3 ** a)
    val = (rho.numerator * pow(rho.denominator, -1, M)) % M
    cnt += 1
    if val != phi_mod(s, N):
        bad += 1
print(f"   {cnt} words tested, mismatches = {bad};  examples: Phi(1^inf)={cycle_rational([1])}, "
      f"Phi((10)^inf)={cycle_rational([1,0])}, Phi((110)^inf)={cycle_rational([1,1,0])}, "
      f"Phi((1101110)^inf)={cycle_rational([1,1,0,1,1,1,0])}")

def orbit_numerators(u, v, steps):
    """orbit of x = u/v (v odd > 0): numerators u_t, parities."""
    us, ps = [], []
    for _ in range(steps):
        us.append(u)
        b = u & 1
        ps.append(b)
        u = (3 * u + v) // 2 if b else u // 2
    return us, ps

def v2(z):
    return (z & -z).bit_length() - 1

print("(c) Lemma B on actual orbits (pairs before the orbit repeats)")
cases = [(random.getrandbits(64) | 1, 1) for _ in range(6)] + [(27, 1), (-random.getrandbits(40), 1)]
cases += [(1, 5), (7, 11), (-3, 7), (101, 13), (5, 23), (-1, 7), (37, 9 * 9 * 3 + 2)]
worst_tight = -1e9
worst_bound = -1e9
for (u, v) in cases:
    steps = 4000
    us, ps = orbit_numerators(u, v, steps)
    # first repeat time (orbit eventually periodic in all tested cases)
    seen = {}
    rep_t = steps
    for t, x in enumerate(us):
        if x in seen:
            rep_t = t
            break
        seen[x] = t
    T0 = min(rep_t, 1500)        # pairs among distinct orbit points
    a = [0]
    for b in ps:
        a.append(a[-1] + b)
    G = [LOG2_3 * a[t] - t for t in range(len(a))]
    nchk = 0
    mism = 0
    for t1 in range(T0):
        for t2 in range(t1 + 1, T0):
            lam = 0
            while t2 + lam < steps and ps[t1 + lam] == ps[t2 + lam]:
                lam += 1
            if t2 + lam >= steps:
                continue
            d = us[t1] - us[t2]
            nchk += 1
            if v2(d) != lam:
                mism += 1
            worst_tight = max(worst_tight, lam - math.log2(abs(d)))
            bound = max(G[t1], G[t2]) + math.log2(abs(u)) + (2 * v / 3 if v > 1 else 1 / 3) * math.log2(math.e * t2) + 1
            worst_bound = max(worst_bound, lam - bound)
    print(f"   x={u}/{v}: distinct prefix length {T0} (first repeat at t={rep_t if rep_t<steps else 'none<4000'}), "
          f"pairs={nchk}, v2(diff)!=lambda: {mism}")
print(f"   max over all pairs of lambda - log2|u_t1-u_t2| = {worst_tight:.3f} (must be <= 0)")
print(f"   max over all pairs of lambda - (explicit Lemma B bound) = {worst_bound:.3f} (must be <= 0)")

print("(d) typical integer orbits: longest repeated future vs orbit length")
for bits in (500, 2000):
    n = random.getrandbits(bits) | (1 << (bits - 1))
    us, ps = orbit_numerators(n, 1, 12 * bits)
    # stop at first visit to 1
    stop = us.index(1) if 1 in us else len(us)
    ps = ps[:stop + 400]
    L = stop
    import numpy as np
    s = np.array(ps, dtype=np.int8)
    ar = np.arange(len(s))
    best = 0
    bestpair = None
    for d in range(1, min(L, 2501)):
        m = len(s) - d
        eq = s[:m] == s[d:]
        idx = np.where(eq, m, ar[:m])
        nf = np.minimum.accumulate(idx[::-1])[::-1]
        run = (nf - ar[:m])[:L - d]          # starts t1 < L-d, so t2 = t1+d < L (before reaching 1)
        j = int(run.argmax())
        if run[j] > best:
            best = int(run[j]); bestpair = (j, j + d)
    print(f"   n of {bits} bits: steps to 1 = {stop}, max common future length over pairs t1<t2<steps, t2-t1 <= 2500: {best} at {bestpair} "
          f"(2*log2(steps) = {2*math.log2(stop):.1f}; Lemma B allows up to ~log2(max orbit) >= {bits})")
