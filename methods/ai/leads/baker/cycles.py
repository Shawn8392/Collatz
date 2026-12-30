# cycles.py (agent "baker", 24 Dec 2026): the cycle half of test problem (b), G-map
#   G(u) = 9u/8 (u = 0 mod 8, block A = 101), 3(u+12)/8 (u = 4 mod 8, block B = 100), u = x + 7.
# 1. exact checks on random block words: cycle formula u0 = 36 T/(8^p - 3^e), T-parity word of the rational point,
#    number of local minima (Simons-de Weger / Hercher "m") = p, v3 pattern along the rational cycle.
# 2. continued-fraction search: smallest p (resp. K) compatible with  0 < Lambda < (bound)/X0,
#    calibrated on Hercher's published general-cycle thresholds (K > 7.2e10 at X0 = 704*2^60, K > 1.375e11 at 3781*2^60).
# 3. Rhin's bound (as quoted by Simons-de Weger, Lemma 12) alone.
# 4. block-specific bound on mu = (1/K) sum_{odd} 1/x via segments A^k B (two-point LP).
import random, math
from fractions import Fraction
from mpmath import mp, mpf, log, floor, frac
mp.dps = 80
out = []
def P(*a):
    s = " ".join(str(x) for x in a); print(s); out.append(s)

# ---------------------------------------------------------------- 1. exact checks
def cycle_point(word):
    """word: string over 'AB' (block i applied at step i). returns u0 = 36T/D (Fraction), T, D, e."""
    p = len(word); a = [9 if c == 'A' else 3 for c in word]
    e = sum(2 if c == 'A' else 1 for c in word)
    T = 0
    for i, c in enumerate(word):
        if c == 'B':
            prod = 1
            for k in range(i + 1, p): prod *= a[k]
            T += 8 ** i * prod
    D = 8 ** p - 3 ** e
    return Fraction(36 * T, D), T, D, e

def Gq(u, c):  # rational G along a prescribed block
    return 9 * u / 8 if c == 'A' else 3 * (u + 12) / 8

def parity_word_rational(x, n):
    """T-parity word of the rational x (odd denominator) for n steps (2-adic parity = parity of numerator)."""
    w = []
    for _ in range(n):
        b = x.numerator % 2  # denominator odd
        w.append(b)
        x = (3 * x + 1) / 2 if b else x / 2
    return w

def v3(n):
    n = abs(n); k = 0
    if n == 0: return 99
    while n % 3 == 0: n //= 3; k += 1
    return k

rng = random.Random(7)
bad_formula = bad_word = bad_minima = bad_v3 = 0; ntest = 0
for _ in range(400):
    p = rng.randint(1, 40)
    word = "".join(rng.choice("AB") for _ in range(p))
    if 'B' not in word: continue
    u0, T, D, e = cycle_point(word)
    ntest += 1
    u = u0
    for c in word: u = Gq(u, c)
    if u != u0: bad_formula += 1
    x0 = u0 - 7
    w = parity_word_rational(x0, 3 * p)
    target = []
    for c in word: target += [1, 0, 1] if c == 'A' else [1, 0, 0]
    if w != target: bad_word += 1
    # local minima of the cyclic word = maximal runs of 1s (each preceded by a 0) = number of 0->1 transitions
    m01 = sum(1 for i in range(3 * p) if target[i - 1] == 0 and target[i] == 1)
    if m01 != p: bad_minima += 1
    # v3 pattern: along the rational cycle, v3(u_i) = 2 + 2*(number of A's since the last B)  (u_i in Z_(3))
    u = u0; since = None
    # find run lengths cyclically: start right after a B
    ib = word.index('B'); rot = word[ib + 1:] + word[:ib + 1]
    u = u0
    for c in word[:ib + 1]: u = Gq(u, c)   # now u is the point right after the first B
    cnt = 0
    for c in rot:
        val = v3(u.numerator) - v3(u.denominator)
        if val != 2 + 2 * cnt: bad_v3 += 1; break
        u = Gq(u, c); cnt = cnt + 1 if c == 'A' else 0
P(f"[1] {ntest} random block words (p <= 40): cycle-formula mismatches {bad_formula}, T-parity-word mismatches {bad_word}, "
  f"(#local minima != p) {bad_minima}, v3-pattern violations {bad_v3}")

# ---------------------------------------------------------------- 2. continued fractions
def records(alpha, Qmax):
    """one-sided best approximations: lists of (q, d) with d = {q alpha} (lower) resp. 1 - {q alpha} (upper),
    each a strict record over all smaller q. Slow Euclidean algorithm (semiconvergents)."""
    fa = frac(alpha)
    lo = [(1, fa)]; up = [(1, 1 - fa)]
    L, U = lo[0], up[0]
    while min(L[0], U[0]) <= Qmax:
        if L[1] < U[1]:
            U = (U[0] + L[0], U[1] - L[1]); up.append(U)
        else:
            L = (L[0] + U[0], L[1] - U[1]); lo.append(L)
    return lo, up

def check_records_bruteforce(alpha, Q):
    lo, up = records(alpha, Q)
    best_l = best_u = mpf(2); bl = []; bu = []
    for q in range(1, Q + 1):
        f_ = frac(q * alpha)
        if f_ < best_l: best_l = f_; bl.append(q)
        if 1 - f_ < best_u: best_u = 1 - f_; bu.append(q)
    return [q for q, _ in lo if q <= Q] == bl and [q for q, _ in up if q <= Q] == bu

def min_q(alpha, fthr, Qmax=10 ** 16, side='lower'):
    """smallest q >= 1 with d(q) < fthr(q), d(q) = {q alpha} (side lower) or 1 - {q alpha} (upper);
    fthr increasing. Uses records + three-gap returns. Returns (q, d(q), fthr(q))."""
    if side == 'upper': alpha = -alpha
    lo, up = records(alpha, Qmax)
    d = lambda q: frac(q * alpha)
    for r in range(len(lo) - 1):
        qr, dr = lo[r]; qn = lo[r + 1][0]
        eta = fthr(qn - 1)
        if dr >= eta: continue
        g1 = next(q for q, dd in lo if dd < eta); g2 = next(q for q, dd in up if dd < eta)
        q = qr
        while q < qn:
            if d(q) < fthr(q): return q, d(q), fthr(q)
            nxt = None
            for t in sorted({g1, g2, g1 + g2}):
                if d(q + t) < eta: nxt = q + t; break
            assert nxt is not None
            q = nxt
    return None

# brute-force validation of the CF routine on small parameters
a_test = log(8) / log(3)
ok_rec = check_records_bruteforce(a_test, 20000) and check_records_bruteforce(log(3) / log(2), 20000)
vals = []
for c in [mpf('1e-3'), mpf('3e-5'), mpf('1e-6'), mpf('2e-8')]:
    f = lambda q, c=c: c * q
    r = min_q(a_test, f)
    bf = next(q for q in range(1, 10 ** 6) if frac(q * a_test) < c * q)
    vals.append((float(c), r[0], bf))
P(f"[2] CF routine: records == brute force (q <= 20000, two alphas): {ok_rec}; min_q vs brute force: {vals}")

delta = log(3) / log(2)     # (K+L)/K -> delta, Hercher notation
alphaG = log(8) / log(3)    # G-cycles: Lambda = log3 * {p alphaG}, e = floor(p alphaG)

def general_minK(X0, R):
    """general T-cycle: Lambda = N log2 - K log3 > 0 minimal at N = floor(K delta)+1, Lambda = log2*(1-{K delta});
    necessary: Lambda < (R/3) K / X0   (Hercher Thm 16 with mu <= R/X0)."""
    f = lambda K: (R / 3) * K / (X0 * log(2))
    return min_q(delta, f, side='upper')

def G_minp(X0, R):
    """G-cycle with p blocks: Lambda = log3*{p alphaG}, K = e = floor(p alphaG); necessary Lambda < (R/3) K / X0."""
    f = lambda p: (R / 3) * floor(p * alphaG) / (X0 * log(3))
    return min_q(alphaG, f)

P("\n[3] calibration on Hercher's published general-cycle thresholds (trivial bound mu <= 1/X0, i.e. R = 1):")
for lab, X0, R, expect in [("704*2^60, R=1", 704 * mpf(2) ** 60, 1, "K > 7.2e10 (Hercher Table 1, last line)"),
                           ("3780*2^60, R=1", 3780 * mpf(2) ** 60, 1, "below Remark 28's 3781*2^60: should stay ~7.2e10"),
                           ("3781*2^60, R=1", 3781 * mpf(2) ** 60, 1, "K > 1.375e11 (Remark 28)"),
                           ("2836*2^60, R=3/4", 2836 * mpf(2) ** 60, mpf(3) / 4, "K > 1.375e11 (Remark 28 via Thm 27)"),
                           ("2835*2^60, R=3/4", 2835 * mpf(2) ** 60, mpf(3) / 4, "just below: should stay ~7.2e10")]:
    r = general_minK(X0, R)
    P(f"   X0 = {lab:18s}: smallest admissible K = {r[0]:>16,d}   [{expect}]")

X71 = mpf(2) ** 71
P("\n[4] X0 = 2^71 (Barina 2025):")
for R, lab in [(1, "trivial mu <= 1/X0"), (mpf(3) / 4, "Hercher Thm 27, mu <= (3/4)/X0")]:
    r = general_minK(X71, R)
    P(f"   general T-cycle, {lab:32s}: smallest admissible K = {r[0]:,d}")
for R, lab in [(1, "trivial"), (mpf(3) / 4, "Hercher Thm 27")]:
    r = G_minp(X71, R)
    P(f"   G-cycle, {lab:22s}: smallest admissible p = {r[0]:,d}  (K = e = {int(floor(r[0] * alphaG)):,d}, "
      f"m = {2 * r[0] - int(floor(r[0] * alphaG)):,d} B-blocks, j = {int(floor(r[0] * alphaG)) - r[0]:,d} A-blocks)")

# ---------------------------------------------------------------- 4. block-specific bound on mu
# Segment A^k B starting at a post-B block start x0 (every segment of a G-cycle starts right after a B).
# Odd elements: x_i (i <= k) and z_i = (3x_i+1)/4 (i < k).  u_i = (9/8)^i u0 exactly, x_i = u_i - 7.
# All cycle elements >= X0 (Barina).  Constraints: z_0 >= X0 (k >= 1) and next start (3x_k+1)/8 >= X0.
# Sum over the segment of 1/x <= (1/x0) * [ (7/3) sum_{i<k} (8/9)^i + (8/9)^k ] (asymptotically; exact version below).
kappa = log(mpf(8) / 3) / log(mpf(9) / 8)     # mean A-run length forced by closure (Lambda ~ 0)
def seg_bound(k, X0):
    """rigorous upper bound on X0 * sum_{odd elements of segment A^k B} 1/x, and number of odd elements."""
    # lower bound on u0: from z0 >= X0 (k >= 1): x0 >= (4X0-1)/3 ; from x_k >= (8X0-1)/3: u0 >= (8/9)^k ((8X0-1)/3 + 7)
    lb = []
    if k >= 1: lb.append((4 * X0 - 1) / 3 + 7)
    lb.append((mpf(8) / 9) ** k * ((8 * X0 - 1) / 3 + 7))
    u0 = max(lb)
    s = mpf(0)
    for i in range(k + 1):
        xi = (mpf(9) / 8) ** i * u0 - 7
        s += 1 / xi
        if i < k: s += 4 / (3 * xi + 1)   # 1/z_i, z_i = (3x_i+1)/4
    return s * X0, 2 * k + 1

def R_star(X0, kmax=200):
    S = [seg_bound(k, X0) for k in range(kmax + 1)]
    best = (mpf(0), None)
    for k1 in range(0, int(kappa) + 1):
        for k2 in range(int(kappa) + 1, kmax + 1):
            w1 = k2 - kappa; w2 = kappa - k1      # frequencies with mean run length kappa
            val = (w1 * S[k1][0] + w2 * S[k2][0]) / (w1 * S[k1][1] + w2 * S[k2][1])
            if val > best[0]: best = (val, (k1, k2))
    worst_single = max((S[k][0] / S[k][1], k) for k in range(kmax + 1))
    return best, worst_single, S

(best, pair), worst_single, S = R_star(X71)
P(f"\n[5] block-specific bound: per-segment X0*sum(1/x)/#odd for k = 0..12: "
  + ", ".join(f"{k}:{float(S[k][0] / S[k][1]):.3f}" for k in range(13)))
P(f"    worst single segment type: k = {worst_single[1]}, R = {float(worst_single[0]):.4f};  "
  f"closure-constrained (two-point LP, mean run = kappa = {float(kappa):.4f}): R* = {float(best):.4f} at k in {pair}")
for R, lab in [(worst_single[0], "R = max_k (no closure)"), (best, "R* (closure LP)")]:
    r = G_minp(X71, R)
    P(f"   G-cycle, {lab:24s}: smallest admissible p = {r[0]:,d}  (K = {int(floor(r[0] * alphaG)):,d}); "
      f"margin d/thr = {float(r[1] / r[2]):.3f}")
# what verification bound would be needed to reach the next admissible p (with R*)
r0 = G_minp(X71, best)
P("\n[6] next thresholds for G-cycles (R*):")
for X0 in [mpf(2) ** 68, mpf(2) ** 71, mpf(2) ** 72, mpf(2) ** 74, mpf(2) ** 76, mpf(2) ** 80]:
    R_ = R_star(X0)[0][0]
    r = G_minp(X0, R_)
    P(f"   X0 = 2^{float(log(X0, 2)):.0f}: smallest admissible p = {r[0]:,d}")

# ---------------------------------------------------------------- 3. Rhin's bound alone
# Simons-de Weger Lemma 12 (from Rhin 1987): Lambda > exp(-13.3 (0.46057 + log K)).  With Lambda < K/(3 X0):
#   K^{14.3} > 3 X0 exp(-13.3*0.46057)
Kr = math.exp((math.log(3 * 2.0 ** 71) - 13.3 * 0.46057) / 14.3)
P(f"\n[7] Rhin/Baker alone + verification: K > {Kr:.1f}, i.e. p > {Kr / float(alphaG):.1f}  (vs CF: p >= {r0[0]:,d})")
P("    Hercher Thm 23 (no m-cycles with m <= 91; here m = p): p >= 92.")
P(f"    Hercher Cor 29 + Barina 2^71 (K > 1.375e11, any cycle): p > {1.375e11 / float(alphaG):.4e}")

open("/mnt/project-files/collatz/methods/ai/leads/baker/cycles.txt", "w").write("\n".join(out) + "\n")
