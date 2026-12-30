# structure.py: structure of L_sigma just above c*.
# (1) renormalization: largest n with alpha(sigma) = theta^n(gamma) (on the computed digits), gamma, h(X_gamma) = 2^n h;
# (2) minimal forbidden words (length <= 14) of L_sigma, from the automaton (exact for these lengths, check_lang.txt);
# (3) the recurrent part at sigma_n: is it exactly the factor set of theta^n({0,1}^Z)?  (compare factor counts).
import sys, itertools, math
sys.path.insert(0, "/mnt/project-files/collatz/methods/ai/leads/b98/search/")
from fractions import Fraction as Fr
from mpmath import mp, mpf
from kneading import alpha_of, tm, theta, pi_val
from lang import AC, patterns
M = 900
out = []
def P(s): print(s, flush=True); out.append(s)
t = tm(4096); cstar = pi_val(t) / 64
def detheta(a):
    """if a (finite list, even length prefix) = theta(g), return g (on complete pairs) else None."""
    g = []
    for i in range(0, len(a) - 1, 2):
        if (a[i], a[i + 1]) == (0, 1): g.append(0)
        elif (a[i], a[i + 1]) == (1, 0): g.append(1)
        else: return g, i
    return g, None
def renorm(a, maxn=10):
    n = 0; cur = a
    while n < maxn:
        g, bad = detheta(cur)
        if bad is not None and bad < 40: break   # theta-decodable on at least 20 symbols required
        cur = g; n += 1
        if bad is not None: break
    return n, cur
def entropy_of(al):
    lo = AC(patterns(al, len(al) - 5, lower=True)).entropy(iters=60000, tol=1e-14)[0]
    up = AC(patterns(al, len(al) - 5)).entropy(iters=60000, tol=1e-14)[0]
    return lo, up
cases = [("c*+1e-14", cstar + mpf("1e-14")), ("c*+1e-12", cstar + mpf("1e-12")), ("c*+1e-9", cstar + mpf("1e-9")),
         ("c*+1e-8", cstar + mpf("1e-8")), ("c*+3e-7", cstar + mpf("3e-7")), ("c*+1e-6", cstar + mpf("1e-6")),
         ("0.06247", mpf("0.06247")), ("0.062474", mpf("0.062474")), ("0.062476", mpf("0.062476")),
         ("0.06248", mpf("0.06248")), ("0.06249", mpf("0.06249")), ("1/16", mpf(1) / 16)]
P("## (1) renormalization: alpha(sigma) = theta^n(gamma)")
P("| sigma | h(sigma) bracket | n | gamma (first 40 digits) | h(X_gamma) bracket | 2^n h(sigma) |")
P("|---|---|---|---|---|---|")
for name, sg in cases:
    al = alpha_of(Fr(mp.nstr(sg, 50)), M + 5)
    h = entropy_of(al)
    n, g = renorm(al)
    hg = entropy_of(g[: max(60, len(g))]) if len(g) > 60 else (float("nan"), float("nan"))
    P(f"| {name} | [{h[0]:.6f}, {h[1]:.6f}] | {n} | {''.join(map(str, g[:40]))} | [{hg[0]:.5f}, {hg[1]:.5f}] | {2**n*h[0]:.5f} |")
P("")
P("base entropies: log2(golden) = %.5f, log2(tribonacci 1.83929) = %.5f, log2(1.46557: x^3=x^2+1) = %.5f" %
  (math.log2((1 + 5 ** 0.5) / 2), math.log2(1.839286755), math.log2(1.465571232)))
P("")
P("## (2) minimal forbidden words of L_sigma (length <= 13), via the automaton")
def lang_set(ac, n):
    """all words of length n accepted from the root (prefix-extendable)."""
    res = []
    def rec(v, w):
        if len(w) == n: res.append(tuple(w)); return
        for c in (0, 1):
            u = ac.go[v][c]
            if ac.alive[u]: rec(u, w + [c])
    rec(0, []); return set(res)
for name, al in [("0.0624 (below c*)", alpha_of(Fr("0.0624"), 400)),
                 ("sigma_3 = theta^3(01^inf)", (lambda s: (theta(theta(theta(s)))))([0] + [1] * 60)[:400]),
                 ("c*+1e-12 (golden plateau, n=5)", alpha_of(Fr(mp.nstr(cstar + mpf('1e-12'), 50)), 400)),
                 ("1/16", alpha_of(Fr(1, 16), 400))]:
    ac = AC(patterns(al, 380))
    Ls = {0: {()}}
    for n in range(1, 14): Ls[n] = lang_set(ac, n)
    mfw = []
    for n in range(1, 14):
        for w in itertools.product((0, 1), repeat=n):
            if w not in Ls[n] and w[1:] in Ls[n - 1] and w[:-1] in Ls[n - 1]: mfw.append("".join(map(str, w)))
    P(f"{name}: |L_n| for n=1..13: {[len(Ls[n]) for n in range(1, 14)]}")
    P(f"   minimal forbidden words (len <= 13): {mfw}")
P("")
P("## (3) sigma_n: L_sigma_n versus factors of theta^n(binary words) (recurrent part)")
import random
for n in (3, 4):
    s = [0] + [1] * 80
    for _ in range(n): s = theta(s)
    ac = AC(patterns(s[:600], 590))
    L = 2 ** n; B0 = tm(L); B1 = [1 - c for c in B0]
    for m in (2 * L, 3 * L):
        # factors of length m of free block concatenations: all block words of length ceil(m/L)+1, all offsets
        fac = set()
        for bits in itertools.product((0, 1), repeat=m // L + 2):
            wd = [c for b in bits for c in (B0 if b == 0 else B1)]
            for p in range(L): fac.add(tuple(wd[p:p + m]))
        Lm = lang_set(ac, m)
        P(f"n={n}, word length {m}: |L_sigma_n| = {len(Lm)}, |factors of theta^n(free)| = {len(fac)}, "
          f"factors subset of L: {fac <= Lm}, |L minus factors| = {len(Lm - fac)} (transient words)")
open("/mnt/project-files/collatz/methods/ai/leads/b98/search/structure.txt", "w").write("\n".join(out) + "\n")
