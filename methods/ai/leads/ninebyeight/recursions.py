# recursions.py (agent "ninebyeight", 24 Dec 2026)
# Checks, on random integers realizing random aligned block words:
#  (1) Q = {101,110}: with u = x+7, a run of m blocks 101 needs u = 2^(3m+1) W (W odd), then one 110; the next run start
#      u' = 2^(3m'+1) W' satisfies  2^(3m'+3) W' = 3^(2m+2) W - 1.
#  (2) (b) = {101,100}: u = 2^(3m+2) b (b odd), m blocks 101 then one 100:  2^(3m'+3) b' = 3^(2m+1) b + 9.
#      (= frontier.md sec. 5 with V = 4b, j = 2.)
#  (3) El Jaouhari's conjugacy: for odd y, x = (y+5)/2; y's word starts with k blocks in {101,110} followed by a 1
#      iff x, phi(x), ..., phi^(k-1)(x) lie in D = 8Z u (8Z-1), phi(x) = ceil(9x/8); and T^(3i)(y) = 2 phi^i(x) - 5.
#  (4) The involution y -> -12-y swaps the blocks 101 <-> 110 and commutes with the block maps (so Question A for
#      negative integers is equivalent to the positive case; El Jaouhari's Lemma 2.2 states x -> -1-x).
import random
def T(x): return (3 * x + 1) // 2 if x & 1 else x // 2
def realize(word, extra, rng):
    n = 0
    for k, b in enumerate(word):
        for cand in (n, n + (1 << k)):
            x = cand
            for _ in range(k): x = T(x)
            if (x & 1) == b: n = cand; break
    return n + (rng.getrandbits(extra) << len(word))
def v2(n):
    c = 0
    while n % 2 == 0: n //= 2; c += 1
    return c
A, B110, B100 = [1, 0, 1], [1, 1, 0], [1, 0, 0]
rng = random.Random(2026)
for name, Bk, const, aexp in (("Q {101,110}", B110, -1, 2), ("(b) {101,100}", B100, 9, 1)):
    checked = bad = 0
    for trial in range(400):
        ms = [rng.randint(0, 9) for _ in range(7)]
        word = []
        for m in ms: word += A * m + Bk
        word += A * rng.randint(0, 9) + Bk + [1]
        n = realize(word, 48, rng)
        x = n; starts = []
        for m in ms:
            starts.append((x + 7, m))
            for _ in range(3 * m + 3): x = T(x)
        starts.append((x + 7, None))
        for i in range(len(ms) - 1):
            (u, m), (u1, m1) = starts[i], starts[i + 1]
            off = 1 if name.startswith("Q") else 2
            assert v2(u) == 3 * m + off and v2(u1) == 3 * m1 + off, (name, v2(u), m)
            W, W1 = u >> (3 * m + off), u1 >> (3 * m1 + off)
            checked += 1
            if 2 ** (3 * m1 + 3) * W1 != 3 ** (2 * m + aexp) * W + const: bad += 1
    print(f"{name}: identity 2^(3m'+3) W' = 3^(2m+{aexp}) W {'+' if const > 0 else '-'} {abs(const)} checked on {checked} "
          f"consecutive run pairs (400 random integers, 48 free high bits): failures = {bad}")
# (3) conjugacy and (4) involution
def phi(x): return -((-9 * x) // 8)
def inD(x): return x % 8 in (0, 7)
bad3 = bad4 = tot = 0
for trial in range(3000):
    k = rng.randint(1, 12)
    word = []
    for _ in range(k): word += rng.choice([A, B110])
    word += [1]
    y = realize(word, 40, rng) * rng.choice([1, -1]) if False else realize(word, 40, rng)
    if rng.random() < 0.5: y -= 1 << (len(word) + 40)        # also test negative y (same 2-adic class)
    x = (y + 5) // 2; assert 2 * x - 5 == y
    xs = [x]
    for i in range(k): xs.append(phi(xs[-1]))
    ok = all(inD(xs[i]) for i in range(k))
    yy = y
    for i in range(k):
        if 2 * xs[i] - 5 != yy: ok = False
        for _ in range(3): yy = T(yy)
    tot += 1; bad3 += (not ok)
    z = -12 - y; zz = z; yy = y
    for i in range(k):
        bl_y = [0] * 3; bl_z = [0] * 3
        for t in range(3): bl_y[t] = yy & 1; bl_z[t] = zz & 1; yy = T(yy); zz = T(zz)
        if not (bl_z == ([1, 1, 0] if bl_y == [1, 0, 1] else [1, 0, 1])) or zz != -12 - yy: bad4 += 1; break
print(f"El Jaouhari conjugacy x=(y+5)/2, T^(3i)(y) = 2 phi^i(x) - 5, phi^i(x) in D: {tot} random words (both signs): failures = {bad3}")
print(f"involution y -> -12-y swaps 101<->110 and commutes with the block maps: failures = {bad4}")
