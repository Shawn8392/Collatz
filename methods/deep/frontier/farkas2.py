# farkas2.py  (agent "frontier", 23 Dec 2026)  --  is h+ of Farkas's variant really positive?
# F (YAH arXiv:2105.14697 Sec. 4.2):  A: (n-1)/3 if n = 1 mod 3;  H: n/2 if n = 0,2 mod 6;  B: (3n+1)/2 if n = 3,5 mod 6.
# Claim (proved in frontier.md): for EVERY point of Z_2 x Z_3 (not only integers) a maximal B-run of length k is
# followed by H and then exactly K = k + v3(u) A-steps (u = N1+1 at the start of the run), and that block multiplies
# by (3/2)^k (1/2) 3^-K <= 2^-(k+1).  Hence every itinerary not ending in B^infinity has mean log2-growth <= -1/2,
# and h+ = 0 exactly: the growing set is the countable set {w B^infinity}.
# Checks here:
#  [1] the block identity on generic points of Z_2 x Z_3 (random 3000-bit integers, which agree with Haar-random
#      2-adic and 3-adic points on their first ~1000 digits) and on rationals with denominators prime to 6;
#  [2] the windowed-SFT upper bounds for h+ at larger windows (sparse power iteration) to show they decay to 0
#      (slowly, like log(w)/w) instead of converging to a positive value;
#  [3] the mechanism of the artefact: the window-w SFT admits B^k H A^j with j < k once k > w.
import math, random, sys
from fractions import Fraction as Fr
import numpy as np

def br(x):
    """branch of F at a 2-adic/3-adic point given as int or Fraction with denominator prime to 6"""
    if isinstance(x, int):
        r3, r2 = x % 3, x % 2
    else:
        d = x.denominator; nmr = x.numerator
        r3 = (nmr * pow(d, -1, 3)) % 3; r2 = (nmr * pow(d, -1, 2)) % 2
    if r3 == 1: return 'A'
    return 'H' if r2 == 0 else 'B'

def step(x, c):
    if c == 'A': return (x - 1) // 3 if isinstance(x, int) else (x - 1) / 3
    if c == 'H': return x // 2 if isinstance(x, int) else x / 2
    return (3 * x + 1) // 2 if isinstance(x, int) else (3 * x + 1) / 2

def v3(x):
    if isinstance(x, Fr): x = x.numerator   # denominators are prime to 3
    if x == 0: return 10**9
    k = 0
    while x % 3 == 0: x //= 3; k += 1
    return k

def check_blocks(x, nsteps):
    w, pts = [], []
    for _ in range(nsteps):
        c = br(x); w.append(c); pts.append(x); x = step(x, c)
    s = ''.join(w); blocks = viol = 0; worst = -1e9; i = 0
    while i < len(s):
        if s[i] == 'B' and (i == 0 or s[i - 1] != 'B'):
            j = i
            while j < len(s) and s[j] == 'B': j += 1
            k = j - i; K = k + v3(pts[i] + 1)
            if j + 1 + K + 1 <= len(s):
                blocks += 1
                ok = s[j] == 'H' and s[j + 1:j + 1 + K] == 'A' * K and s[j + 1 + K] != 'A'
                if not ok: viol += 1
                g = k * math.log2(1.5) - 1 - K * math.log2(3)
                worst = max(worst, g + (k + 1))          # should be <= 0
            i = j
        else: i += 1
    return blocks, viol, worst, s

def part1():
    random.seed(1)
    tb = tv = 0; worst = -1e9; maxk = 0
    for _ in range(300):
        x = random.getrandbits(3000) | 1
        b, v, wo, s = check_blocks(x, 1500)
        tb += b; tv += v; worst = max(worst, wo)
        maxk = max(maxk, max(len(r) for r in s.replace('A', ' ').replace('H', ' ').split()) if 'B' in s else 0)
    print(f"[1a] 300 random 3000-bit points, first 1500 steps: {tb} complete blocks B^k H A^K, violations = {tv}, "
          f"max over blocks of [log2 multiplier + (k+1)] = {worst:.4f} (<= 0 required), longest B-run = {maxk}")
    tb = tv = 0; worst = -1e9
    dens = [5, 7, 11, 13, 25, 35, 49, 77, 125, 1001]
    for d in dens:
        for nmr in range(-60, 61):
            x = Fr(nmr, d)
            b, v, wo, s = check_blocks(x, 200)
            tb += b; tv += v; worst = max(worst, wo)
    print(f"[1b] rationals n/d, |n| <= 60, d in {dens}, first 200 steps: {tb} blocks, violations = {tv}, "
          f"max [log2 mult + (k+1)] = {worst:.4f}")
    # a long B-run: N1 = 2^k * a - 1 (k large)
    for k in [50, 200, 1000]:
        x = (1 << k) * 12345 - 1
        b, v, wo, s = check_blocks(x, 3 * k + 60)
        print(f"[1c] N1 = 2^{k}*12345 - 1: itinerary starts B^{s.index('H')} H A^{len(s[s.index('H')+1:]) - len(s[s.index('H')+1:].lstrip('A'))}"
              f" ; v3(12345)={v3(12345)} ; block violations = {v}")

def language_words(nmax):
    """exact itinerary language of F on Z_2 x Z_3 (as in farkas.py): state = set of 3-adic residues mod 3^b"""
    def nxt(state):
        b, S = state; out = {}
        if b == 0: b, S = 1, frozenset(range(3))
        SA = [r for r in S if r % 3 == 1]
        if SA:
            nb = b - 1
            out['A'] = (nb, frozenset(((r - 1) // 3) % (3 ** nb) for r in SA) if nb > 0 else frozenset([0]))
        SH = [r for r in S if r % 3 != 1]
        if SH:
            inv2 = pow(2, -1, 3 ** b)
            out['H'] = (b, frozenset((r * inv2) % 3 ** b for r in SH))
            nb = b + 1; inv2b = pow(2, -1, 3 ** nb)
            out['B'] = (nb, frozenset(((3 * r + 1) * inv2b) % 3 ** nb for r in SH))
        return out
    words = {'': (0, frozenset([0]))}
    for n in range(1, nmax + 1):
        nw = {}
        for w, st in words.items():
            for c, st2 in nxt(st).items(): nw[w + c] = st2
        words = nw
    return set(words)

def sft_hplus(allowed, wt):
    """h+ of the SFT with allowed window words (length w): min_{t>=0} log2 rho(A_t), A_t[u,v] = sum 2^{t g(edge)}.
    Sparse power iteration on the edge list; the SFT is checked to be one SCC carrying all edges that matter."""
    states = {}
    for x in allowed:
        for s in (x[:-1], x[1:]):
            if s not in states: states[s] = len(states)
    U = np.array([states[x[:-1]] for x in allowed]); V = np.array([states[x[1:]] for x in allowed])
    G = np.array([wt[x[-1]] for x in allowed]); n = len(states)
    def lrho(t, it=2500):
        wts = 2.0 ** (t * G); v = np.ones(n); lam = 0.0
        for i in range(it):
            nv = np.bincount(V, weights=wts * v[U], minlength=n)
            s = nv.sum()
            if s == 0: return -np.inf
            if i >= it - 199: lam += math.log2(s / v.sum())
            v = nv / s
        return lam / 199
    lo, hi = 0.0, 6.0
    for _ in range(40):                          # golden section on the convex pressure function
        a = lo + 0.382 * (hi - lo); b = lo + 0.618 * (hi - lo)
        if lrho(a, 600) < lrho(b, 600): hi = b
        else: lo = a
    tstar = 0.5 * (lo + hi)
    return max(0.0, lrho(tstar)), tstar, n


def part4():
    """Lagrangian ('dual') h+ = inf_t P(tg) = sup over ALL invariant measures (non-ergodic allowed) with int g >= 0.
    Rigorous lower bound: mix delta_{B^infinity} (growth log2(3/2)) with an ergodic measure nu on the sub-language
    {A, HA}^* (after an A-step the residue mod 3 is a fresh 3-adic digit: 1 -> 'A', 2 -> 'HA'; parities are fresh
    2-adic digits), so every block sequence is the itinerary of a point of Z_2 x Z_3."""
    gB, gA, gH = math.log2(1.5), -math.log2(3), -1.0
    best = (0, None)
    for i in range(1, 1000):
        p = i / 1000                                   # Bernoulli block measure: P(block 'A') = p, P('HA') = 1-p
        L = p * 1 + (1 - p) * 2
        h = (-(p * math.log2(p) + (1 - p) * math.log2(1 - p))) / L
        g = (p * gA + (1 - p) * (gH + gA)) / L
        val = h * gB / (gB - g)                        # entropy of lambda*delta + (1-lambda)*nu with zero mean growth
        if val > best[0]: best = (val, (p, h, g))
    p, h, g = best[1]
    print(f"[4] dual h+ lower bound from delta_(B^inf) mixed with Bernoulli({p:.3f}) on {{A,HA}}: h(nu)={h:.4f}, "
          f"int g dnu={g:.4f} -> dual h+ >= {best[0]:.4f}.  Every ERGODIC measure other than delta_(B^inf) has "
          f"int g <= -1/2 (run-cancellation), so the ergodic h+ is 0.")

if __name__ == "__main__":
    if len(sys.argv) > 2 and sys.argv[2] == "lb":
        part4(); sys.exit()
    part1()
    NMAX = int(sys.argv[1]) if len(sys.argv) > 1 else 20
    lang = language_words(NMAX)
    wt = {'A': -math.log2(3), 'H': -1.0, 'B': math.log2(1.5)}
    print(f"[2] window-w SFT upper bounds for h+ (true h+ = 0), language words up to length {NMAX}:")
    res = []
    for w in [4, 6, 8, 10, 12, 14, 16, 18, 20]:
        if w > NMAX: break
        allowed = set(x[:w] for x in lang)
        hp, ts, n = sft_hplus(allowed, wt)
        res.append((w, hp))
        print(f"    w={w:2d}: states={n:7d}  h+_SFT = {hp:.4f}  (minimising t = {ts:.2f});  h+_SFT * w / log2(w) = {hp * w / math.log2(w):.3f}")
    # [3] mechanism: words B^k H A^j with j < k that the window cannot rule out
    for w in [8, 12, 16]:
        if w > NMAX: break
        allowed = set(x[:w] for x in lang)
        # the window-w SFT contains the cycle (B^k H A^j) iff every cyclic w-window of it is allowed
        best = None
        for k in range(1, 4 * w):
            for j in range(0, k):
                cyc = 'B' * k + 'H' + 'A' * j
                L = len(cyc); ext = cyc * (w // L + 3)
                if all(ext[i:i + w] in allowed for i in range(L)):
                    g = (k * math.log2(1.5) - 1 - j * math.log2(3)) / L
                    if best is None or g > best[0]: best = (g, k, j)
                    break
        if best: print(f"[3] window {w}: SFT contains the growing cycle B^{best[1]} H A^{best[2]} (growth {best[0]:+.4f} bits/step); "
                       f"in the true language a B-run of length {best[1]} forces >= {best[1]} A-steps")
