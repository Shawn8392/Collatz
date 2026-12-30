# base3_history.py (agent "wild") -- idea 5: change of representation (the AlphaTensor/FunSearch lesson: search for
# the representation in which the structure is visible).  In base 3 the Collatz parity is a digit-sum parity:
# [proved] 3^i = 1 (mod 2), so x mod 2 = s_3(x) mod 2; splitting x = 3^s q + r (0 <= r < 3^s) gives
#   e_k = Phi_k XOR pi_k,   Phi_k = r_k mod 2 ("history bit"),   pi_k = q_k mod 2 ("high-part bit"),
# and r_k = x_k mod 3^s is a function of the parity word since the s-th most recent odd step (3-adic IFS identity
# x_{k+1} = (3^e x_k + e)/2 mod 3^s).  Equivalently: halving in base 3 top-down, the remainder that falls out at the
# bottom is the next parity.
# Far-fetched hope (Gelfond / Mauduit-Rivat style): the high-part bit is pseudorandom and independent of the history
# bit along every orbit; if Phi is (close to) fair and independent of pi, e = Phi XOR pi is fair, so odd density
# 1/2 < log_3 2 and no orbit diverges.
# Test: I(pi; Phi) and P(e = 1) for s = 1..8 on (A) random 3000-bit descending orbits, (B) integer segments that
# follow a Bernoulli(0.65) growing word (n = r_w < 2^L), (C) the same orbits after the forced segment, (D) the
# positive 3x-1 cycles {5,7,10} and {17,...,34} (same identity, known biased cycles).
import math, random, sys
from collections import Counter
random.seed(11)
def H(c):
    t = sum(c); return -sum(v / t * math.log2(v / t) for v in c if v)
def mi(pairs):
    a = Counter(x for x, _ in pairs); b = Counter(y for _, y in pairs); ab = Counter(pairs)
    return H(a.values()) + H(b.values()) - H(ab.values())
def r_w(word):
    r, s, a, k = 0, 0, 0, 0
    for b in word:
        bt = (b - s) & 1; r += bt << k; s += bt * 3 ** a
        if b: s = (3 * s + 1) // 2; a += 1
        else: s //= 2
        k += 1
    return r
def s3(x):
    t = 0
    while x: x, d = divmod(x, 3); t += d
    return t
S = range(1, 9)
def record(x, steps, eps=1, burn=0):
    rows = []
    for k in range(steps + burn):
        e = x & 1
        if k >= burn:
            m = x % 6561
            rows.append((e, tuple((m % 3 ** s) & 1 for s in S), tuple((x // 3 ** s) & 1 for s in S)))
        x = (3 * x + eps) // 2 if e else x // 2
    return rows, x
def report(label, rows):
    pe = sum(r[0] for r in rows) / len(rows)
    ok = all(r[0] == (r[1][i] ^ r[2][i]) for r in rows for i in range(len(S)))
    out = [f"{label}: {len(rows)} steps, P(e=1) = {pe:.4f}, identity e = Phi xor pi holds: {ok}"]
    for i, s in enumerate(S):
        ph = [r[1][i] for r in rows]; pi = [r[2][i] for r in rows]
        out.append(f"    s={s}: P(Phi=1) {sum(ph)/len(ph):.3f}  P(pi=1) {sum(pi)/len(pi):.3f}  "
                   f"I(pi;Phi) {mi(list(zip(pi, ph))):.4f}  I(e;Phi) {mi(list(zip([r[0] for r in rows], ph))):.4f}")
    print("\n".join(out)); sys.stdout.flush()
# identity check on small numbers: x mod 2 == s_3(x) mod 2
print("identity x mod 2 = s_3(x) mod 2 for x < 10^5:", all((x & 1) == (s3(x) & 1) for x in range(1, 100000)))
# (A) random descending orbits
rows = []
for _ in range(20):
    n = random.getrandbits(3000) | (1 << 2999)
    rows += record(n, 3000, burn=20)[0]
report("(A) random 3000-bit orbits, steps 20..3019 (descending phase)", rows)
# (B), (C) forced growing segments, then the free continuation
L = 4000; rowsB = []; rowsC = []
for _ in range(5):
    w = [1 if random.random() < 0.65 else 0 for _ in range(L)]
    n = r_w(w)
    rb, x = record(n, L - 20, burn=20)
    assert [r[0] for r in rb] == w[20:L], "word not followed"
    rowsB += rb
    rowsC += record(x, 3000, burn=0)[0]
report(f"(B) integer segments n = r_w following Bernoulli(0.65) words, steps 20..{L-1}", rowsB)
print(f"    model prediction for I(pi;Phi) when Phi is fair and independent of e: 1 - H(0.65) = {1 - H([65, 35]):.4f}")
report(f"(C) the same orbits after the forced segment, steps {L}..{L+2999}", rowsC)
# (D) 3x-1 cycles (positive integers)
for start in (5, 17):
    x = start; cyc = []
    while True:
        cyc.append(x); x = (3 * x - 1) // 2 if x & 1 else x // 2
        if x == start: break
    rows = record(start, 50 * len(cyc), eps=-1)[0]
    pe = sum(r[0] for r in rows) / len(rows)
    print(f"(D) 3x-1 cycle {cyc}: odd density {pe:.4f} (> log_3 2 = {math.log(2,3):.4f}); max {max(cyc)} < 3^s for "
          f"s >= {math.ceil(math.log(max(cyc) + 1, 3))}, so pi = 0 and e = Phi (the history alone decides the parity)")
    for i, s in enumerate(S[:5]):
        ph = [r[1][i] for r in rows]; pi = [r[2][i] for r in rows]
        print(f"    s={s}: P(pi=1) {sum(pi)/len(pi):.3f}  I(pi;Phi) {mi(list(zip(pi, ph))):.4f}  I(e;Phi) "
              f"{mi(list(zip([r[0] for r in rows], ph))):.4f}")
