"""Tests for verify_cycles3_fast.py against verify_cycles3.py (run from proof/: python3 test_verify3_fast.py)."""
import os
import random
import sys
import time
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import verify_cycles3_fast as f

v = f.v
t0 = time.time()
# 1. x0_fast is rule_out's X0 = bitlen(H^1024) << 54
rng = random.Random(20261224)
Hs = list(range(1, 3001)) + [2**k + d for k in range(1, 130) for d in (-1, 0, 1)]
Hs += [rng.getrandbits(rng.randint(60, 125)) | 1 for _ in range(20000)]
for H in Hs:
    if H >= 1:
        assert f.x0_fast(H) == (H ** 1024).bit_length() << (v.SC - 10), H
print(f"1. x0_fast == exact for {len(Hs)} values of H ({f.x0_fast.fallbacks} fallbacks)")
# 2. the ceiling: equal to verify_cycles3.ceiling for m <= 122, QCUT = 10^31 for 123..127
for m in range(1, 123):
    assert f.ceiling(m) == (v.ceiling(m), 30), m
assert f.ceiling_q(123, 30) is None
es = {m: f.ceiling(m)[1] for m in range(123, 135)}
print(f"2. ceiling == verify_cycles3.ceiling for m = 1..122; QCUT exponents for m = 123..134: {es}")
print(f"   U(119..127) = {[f'{float(f.ceiling(m)[0]):.3e}' for m in range(119, 128)]}")
# 3. the candidate generator gives exactly verify_cycles3.candidates; round-0 H equals rule_out's H
n3 = 0
for m in range(60, 108):
    U, e = f.ceiling(m)
    c = v.Fr(m) / (v.LO * v.LN2_LO)
    a = v.candidates(U, c)
    b = list(f.candidates_iter(U, c))
    assert len(b) == len(set(b)) and sorted(b) == a, m
    n3 += len(a)
    ln_n, ln_d = v.LN2_LO.numerator, v.LN2_LO.denominator
    for K, P, eta_lo in a[:: max(1, len(a) // 50)]:
        hi = v.Fr(m) / (eta_lo * v.LN2_LO)
        assert f.ceil_div(m * eta_lo.denominator * ln_d, eta_lo.numerator * ln_n) == -((-hi.numerator) // hi.denominator)
print(f"3. candidates_iter == candidates for m = 60..107 ({n3} candidates); H formula agrees")
print(f"all tests passed ({time.time() - t0:.0f} s)")
