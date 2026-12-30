# kneading.py (agent b98search, 24 Dec 2026)
# Real side of Q(sigma): ||zeta (9/8)^n|| <= sigma for all n >= 0, sigma < 1/16 (deterministic regime).
# Coordinates (re-derived from ninebyeight/realside.py): s_n = [delta_n < 0], f_n = s_n + 8 delta_n in [0,1],
# u_n := 8 f_n in [0,8].  Then u_{n+1} = beta u_n - s_n with beta = 9/8, and
#     s_n = 0  needs  u_n <= a := 64 sigma,      s_n = 1  needs  u_n >= 8 - a.
# So the real-only system is the symmetric linear Lorenz map T(u) = beta u (u <= 4), beta u - 1 (u > 4) on [0,8]
# with the hole (a, 8-a).  Itineraries are order preserving, so (claim, checked numerically in check_lang.py)
#     L_sigma = language of X_alpha := { s : sigma^n s not in (alpha, alpha-bar) lexicographically, all n },
# alpha = alpha(sigma) = Lorenz itinerary of a.  This is exactly the symbolic system of the doubling map with the
# symmetric hole (x, 1-x), x = binary value of alpha; equivalently (drop the leading 0 of alpha) the univoque-type set
# with quasi-greedy sequence alpha' = sigma(alpha).
# This script: alpha(sigma) for given sigma (exact rationals), pi(s) = sum s_j beta^-(j+1), the Thue-Morse word t,
# the TM substitution theta (0->01, 1->10), c* = pi(t)/64, and sigma_n := pi(theta^n(0 1^inf))/64.
from fractions import Fraction as Fr
import sys
from mpmath import mp, mpf
mp.dps = 60
BETA = Fr(9, 8)

def alpha_of(sigma, M):
    """Lorenz itinerary of a = 64 sigma (convention u <= 4 -> 0), M digits, exact."""
    u = 64 * Fr(sigma); out = []
    for _ in range(M):
        if u <= 4: out.append(0); u = BETA * u
        else: out.append(1); u = BETA * u - 1
    return out

def pi_val(s, tail_periodic=None):
    """u = sum_j s_j beta^-(j+1) (mp float); s finite list, optional periodic tail (list) repeated forever."""
    r = mpf(8) / 9; u = mpf(0); w = mpf(1)
    for c in s:
        w *= r
        if c: u += w
    if tail_periodic:
        p = len(tail_periodic); up = mpf(0); wp = mpf(1)
        for c in tail_periodic:
            wp *= r
            if c: up += wp
        u += w * up / (1 - r ** p)
    return u

def theta(s): return [b for c in s for b in ((0, 1) if c == 0 else (1, 0))]

def tm(n):
    t = [0]
    while len(t) < n: t = t + [1 - c for c in t]
    return t[:n]

def lex_cmp(x, y):
    for a, b in zip(x, y):
        if a != b: return -1 if a < b else 1
    return 0

if __name__ == "__main__":
    out = []
    P = lambda *a: (print(*a), out.append(" ".join(str(x) for x in a)))
    t = tm(4096)
    cstar = pi_val(t) / 64
    P("c* = pi(Thue-Morse 0110100110010110...)/64 =", mp.nstr(cstar, 15), " (referee: 0.062469253571, ninebyeight: threshold in (0.06246925, 0.0624693))")
    # check: alpha(c* rounded) agrees with TM for many digits
    for sg in ["0.062469253", "0.0624692536", "0.06246925357", "0.062469253572"]:
        a = alpha_of(Fr(sg), 300)
        k = next((i for i in range(300) if a[i] != t[i]), 300)
        P(f"sigma = {sg}: alpha agrees with Thue-Morse for the first {k} digits; next digit alpha={a[k] if k<300 else '-'} vs t={t[k] if k<300 else '-'}"
          f"  ({'alpha > t' if k < 300 and a[k] > t[k] else 'alpha < t' if k < 300 else ''})")
    P()
    P("cascade levels: sigma where the period-2^m TM orbit appears = max over 0-positions of pi(rotation)/64")
    for m in range(0, 7):
        w = tm(2 ** m) if m > 0 else [0, 1]
        per = tm(2 ** (m + 1))[:2 ** m] if False else None
        # period-2^m word in the cascade: (t_0 .. t_{2^m - 1} with last digit flipped)?? test both candidates
        L = 2 ** m
        cands = {}
        base = tm(L)
        for name, word in (("TM prefix", base), ("TM prefix, last flipped", base[:-1] + [1 - base[-1]])):
            best = max(pi_val([], word[i:] + word[:i]) for i in range(L) if (word[i:] + word[:i])[0] == 0) if 0 in word else None
            cands[name] = best
        P(f"  period {L:3d}: " + "; ".join(f"{k}: {mp.nstr(v/64, 12) if v is not None else '-'}" for k, v in cands.items()))
    P()
    P("renormalized full shifts: alpha_n = theta^n(0 1^inf); sigma_n = pi(alpha_n)/64 (valid iff a_n <= 4, i.e. sigma_n <= 1/16)")
    for n in range(0, 9):
        s = [0] + [1] * 3000
        for _ in range(n): s = theta(s)
        s = s[:3000]
        a = pi_val(s)
        sg = a / 64
        # self-consistency: Lorenz itinerary of a must reproduce s
        if a <= 4:
            back = alpha_of(Fr(str(mp.nstr(sg, 40))), 200)
            k = next((i for i in range(200) if back[i] != s[i]), 200)
        else: k = None
        P(f"  n={n}: sigma_n = {mp.nstr(sg, 16)}  (a_n = {mp.nstr(a, 12)}; sigma_n - c* = {mp.nstr(sg - cstar, 6)}); "
          f"itinerary of a_n matches theta^n(01^inf) for {k} digits" + ("" if a <= 4 else "  [a_n > 4: outside deterministic regime]"))
    open("/mnt/project-files/collatz/methods/ai/leads/b98/search/kneading.txt", "w").write("\n".join(out) + "\n")
