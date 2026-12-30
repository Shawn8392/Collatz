"""review_fast: x0_fast against the exact bitlen(H^1024) << 54 on adversarial H (independent of the lead's tests)."""
import random
import sys
import time
from decimal import Decimal, getcontext
sys.path.insert(0, "/mnt/project-files/collatz/proof/")
import verify_cycles3_fast as f
v = f.v
t0 = time.time()


def exact(H):
    return (H ** 1024).bit_length() << (v.SC - 10)


def check(Hs, label):
    f.x0_fast.fallbacks = 0
    bad = [H for H in Hs if f.x0_fast(H) != exact(H)]
    print(f"{label}: {len(Hs)} values, {len(bad)} mismatches, {f.x0_fast.fallbacks} fallbacks"
          + (f"; first bad {bad[:3]}" if bad else ""), flush=True)
    assert not bad
    return f.x0_fast.fallbacks


# 1. powers of two and neighbours, up to 2^300 (the fallback must fire for 2^j - 1 with j large)
Hs = sorted({2**j + d for j in range(0, 301) for d in range(-3, 4) if 2**j + d >= 1})
check(Hs, "1. 2^j + d, j <= 300, |d| <= 3")
fb = check([2**j - 1 for j in range(150, 301)], "   2^j - 1, 150 <= j <= 300 (fallback expected for large j)")
assert fb > 0
# 2. H whose 1024th power is closest to a power of two from below / above, for 2^70 <= H < 2^141:
#    H = floor or ceil of 2^(k/1024), ranked by |H^1024 / 2^k - 1| ~ 1024 |H - 2^(k/1024)| / 2^(k/1024)
getcontext().prec = 90
two = Decimal(2)
roots = [two ** (Decimal(r) / 1024) for r in range(1024)]
best = []
for k in range(70 * 1024, 141 * 1024):
    q, r = divmod(k, 1024)
    x = roots[r] * (1 << q)                       # 2^(k/1024) to ~90 digits (2^141 has 43 digits)
    fl = int(x)
    for H in (fl, fl + 1):
        rel = abs(Decimal(H) / x - 1) * 1024
        best.append((rel, H, k))
best.sort()
top = best[:3000]
print(f"   closest: |H^1024/2^k - 1| ~ {float(top[0][0]):.2e} (H = {top[0][1]}, k = {top[0][2]}); "
      f"3000th {float(top[-1][0]):.2e}", flush=True)
nb = 0
for rel, H, k in top[:400]:                       # the side of 2^k is known: bitlen(H^1024) = k or k + 1
    b = (H ** 1024).bit_length()
    assert b == (k if H ** 1024 < 2 ** k else k + 1)
    nb += 1
Hs2 = sorted({H + d for _, H, _ in top for d in (-1, 0, 1)})
check(Hs2, "2. H near 2^(k/1024), k in [70*1024, 141*1024), the 3000 closest and neighbours")
# 3. random H in [2^70, 2^141)
rng = random.Random(8086)
Hs3 = [rng.randrange(2**70, 2**141) for _ in range(20000)]
check(Hs3, "3. random H in [2^70, 2^141)")
# 4. stress the invariant and the fallback test: much smaller working precision W
saved = f.W
for W in (2, 4, 8, 16, 24, 32, 48, 64, 96):
    f.W = W
    sample = Hs[:400] + Hs2[::10] + Hs3[:1000]
    check(sample, f"4. W = {W:3d}")
f.W = saved
print(f"review_fast_x0: all checks passed ({time.time() - t0:.0f} s)")
