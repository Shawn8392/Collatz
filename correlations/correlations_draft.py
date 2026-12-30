"""Idea 4: a battery of possible correlations in Collatz data, each tested against a stated prediction.

Run:  python3 correlations.py [N] [sections]
      N defaults to 100,000,000 (needs numpy only; about 5 minutes and 3 GB of RAM at the default N).
      sections is an optional comma list such as "h1,h4"; default runs everything.

Maps and counts
  C(n) = n/2 (n even) or 3n+1 (n odd).   sigma(n) = number of C-steps from n to 1 ("C-steps").
  T(n) = n/2 (n even) or (3n+1)/2 (odd).  sigma_T(n) = number of T-steps from n to 1 = sigma(n) - O(n),
  where O(n) is the number of 3n+1 steps. Every odd T-step is 2 C-steps, every even T-step is 1.

The random-walk model used for every prediction (Terras; Lagarias; Kontorovich-Lagarias):
  each T-step multiplies by about 3/2 or 1/2 with probability 1/2 each, independently, so ln x does a
  walk with drift MU = (1/2) ln(3/4) = -0.143841 per T-step and step variance S2 = (ln 3 / 2)^2 = 0.301737.
  First passage from ln n to 0 then has mean ln n/|MU| and variance S2 ln n/|MU|^3 (in T-steps);
  in C-steps the mean is 1.5 times larger (Wald: half of the T-steps are odd and count twice).
  Consequences derived once here and used below:
    * Making one of a FIXED set of early T-steps odd instead of even multiplies the value by 3, which
      costs ln3/|MU| = 7.638 more T-steps or 1 + 1.5 ln3/|MU| = 12.457 more C-steps (PER_ODD_*).
    * One more step that is odd instead of random (a trailing one, H1) adds
      1 + ln(3/2)/|MU| = 3.819 T-steps or 2 + 1.5 ln(3/2)/|MU| = 6.228 C-steps (TRAIL_*).
    * A fair early parity bit carries PER_ODD^2/4 of variance: 14.58 T-steps^2 or 38.79 C-steps^2 (VSTEP_*).
  Terras bijection (checked in lab.py): the first k T-parities of n are a bijection of n mod 2^k.

Size control: as in prime_factors.py, n is taken from the top window [N/2, N) (odd n only where noted)
and sigma is residualized on ln n inside that window ("size-adjusted sigma" = y).

Every test prints its prediction first, then the measurement with a 95% CI and a noise floor:
  * CI: the larger of the classical OLS/Fisher interval and a batch interval from 50 contiguous blocks of n
    (blocks absorb the dependence created by trajectories that merge).
  * noise floor: the same statistic after shuffling one variable (3 shuffles), as in prime_factors.py.

Sections: H1 trailing ones, H2 binary weight, H3 residues mod 3 and 9, H4 equal neighbours, H5 the
random-walk constants, H6 Benford, H7 parity memory, H8 max excursion, H9 variance explained by n mod 2^k,
E1 (exploratory) skewness/kurtosis of sigma, E2 (exploratory) covariance of sigma(n), sigma(n+d) vs d.
"""

import sys
import time

import numpy as np

LN2, LN3 = np.log(2.0), np.log(3.0)
MU = 0.5 * np.log(0.75)                      # drift of ln x per T-step (negative)
AMU = -MU                                    # |MU| = 0.143841
S2 = (0.5 * LN3) ** 2                        # variance of the ln-step = 0.301737
PER_ODD_T = LN3 / AMU                        # 7.638 T-steps
PER_ODD_C = 1 + 1.5 * LN3 / AMU              # 12.457 C-steps
TRAIL_T = 1 + np.log(1.5) / AMU              # 3.819 T-steps
TRAIL_C = 2 + 1.5 * np.log(1.5) / AMU        # 6.228 C-steps
VSTEP_T = PER_ODD_T ** 2 / 4                 # 14.58 T-steps^2
VSTEP_C = PER_ODD_C ** 2 / 4                 # 38.79 C-steps^2
LIM = (2**62 - 1) // 3                       # x <= LIM guarantees 3x+1 < 2^62
OUT = []                                     # summary rows for the final table


def say(*a):
    print(*a, flush=True)


# ----------------------------------------------------------------------------------------------
# 1. Exact tables for every n <= N
# ----------------------------------------------------------------------------------------------

def tables(N, chunk_max=1 << 20):
    """sig[n] = C-steps from n to 1, odd[n] = number of 3x+1 steps, mx[n] = max C-value on the way (incl. n).

    Same memo idea as prime_factors.py, made faster: n is processed in chunks [a, b) with b <= 4a/3.
    Even n: n/2 < a is already known. Odd n: run T-steps until the value drops below a, then add the
    stored values of the landing point. Raises if a value could pass 2^62 (it never does for N <= 10^8).
    """
    sig = np.zeros(N + 1, np.int16)
    odd = np.zeros(N + 1, np.int16)
    mx = np.zeros(N + 1, np.int64)
    mx[1] = 1
    a = 2
    while a <= N:
        b = min(a + max(1, min(chunk_max, a // 3)), N + 1)
        ev = np.arange(a + (a & 1), b, 2, dtype=np.int64)
        h = ev >> 1
        sig[ev] = sig[h] + 1
        odd[ev] = odd[h]
        mx[ev] = np.maximum(ev, mx[h])
        st = np.arange(a | 1, b, 2, dtype=np.int64)
        x, m = st.copy(), st.copy()
        c = np.zeros(len(st), np.int32)
        o = np.zeros(len(st), np.int32)
        while len(st):
            if x.max() > LIM:
                raise OverflowError("trajectory value would reach 2^62")
            isodd = (x & 1).astype(bool)
            y = np.where(isodd, 3 * x + 1, x)
            np.maximum(m, y, out=m)
            x = y >> 1
            c += 1
            c += isodd
            o += isodd
            done = x < a
            if done.any():
                s, xd = st[done], x[done]
                sig[s] = c[done] + sig[xd]
                odd[s] = o[done] + odd[xd]
                mx[s] = np.maximum(m[done], mx[xd])
                keep = ~done
                st, x, c, o, m = st[keep], x[keep], c[keep], o[keep], m[keep]
        a = b
    assert int(mx.max()) < 2**62
    return sig, odd, mx


def brute(n):
    """Plain-Python reference: (sigma, number of odd steps, max C-value)."""
    s = o = 0
    m = n
    while n != 1:
        if n & 1:
            n = 3 * n + 1
            o += 1
        else:
            n >>= 1
        s += 1
        m = max(m, n)
    return s, o, m


def sanity(sig, odd, mx, N, rng):
    say("== Sanity checks")
    assert sig[27] == 111 and sig[97] == 118 and sig[871] == 178
    assert odd[27] == 41 and mx[27] == 9232            # Wikipedia: 27 takes 111 steps, 41 odd, peak 9232
    # Delay records (Wikipedia) and path records (Barina's table lists T-peaks; the C-peak is twice that).
    recs = [(10**6, 837799, 524), (10**7, 8400511, 685), (10**8, 63728127, 949)]
    for lim, arg, val in recs:
        if N >= lim:
            assert int(np.argmax(sig[:lim])) == arg and sig[arg] == val
    for n0, tpeak in [(704511, 28495741760), (6631675, 30171305459816), (80049391, 1092571914585050)]:
        if N >= n0:
            assert mx[n0] == 2 * tpeak
    sample = rng.integers(1, N + 1, 3000)
    for n0 in sample:
        assert brute(int(n0)) == (int(sig[n0]), int(odd[n0]), int(mx[n0])), n0
    # Every halving count H = sigma - O satisfies 2^H = n * prod(3 + 1/x) > n 3^O, i.e. eps > 0.
    emin, emax = np.inf, -np.inf
    for a in range(1, N + 1, 10**7):
        b = min(a + 10**7, N + 1)
        nn = np.arange(a, b, dtype=np.float64)
        H = sig[a:b].astype(np.float64) - odd[a:b]          # number of halvings
        eps = H - odd[a:b] * np.log2(3.0) - np.log2(nn)
        emin, emax = min(emin, eps.min()), max(emax, eps.max())
    assert emin > -1e-9, emin
    say(f"   sigma(27,97,871) = 111,118,178; delay and path records below 10^6/10^7/10^8 match;")
    say(f"   3000 random n match a plain-Python loop; largest value {int(mx.max()):,} < 2^62;")
    say(f"   halving identity 2^H = n*prod(3+1/x): H - O*log2(3) - log2(n) in [0, {emax:.3f}] for all n")


# ----------------------------------------------------------------------------------------------
# 2. Statistics helpers (all float64, memory-light)
# ----------------------------------------------------------------------------------------------

def residualize(y, x):
    """Residual of y on a + b x (OLS) and the slope b."""
    xm, ym = x.mean(), y.mean()
    xc = x - xm
    b = np.dot(xc, y - ym) / np.dot(xc, xc)
    return (y - ym) - b * xc, b


def slope_se(x, y):
    """OLS slope of y on x, classical SE, Pearson r."""
    x = np.asarray(x, np.float64)
    xc = x - x.mean()
    yc = y - y.mean()
    sxx, sxy, syy = np.dot(xc, xc), np.dot(xc, yc), np.dot(yc, yc)
    b = sxy / sxx
    n = len(x)
    rss = max(syy - b * sxy, 0.0)
    se = np.sqrt(rss / (n - 2) / sxx)
    return b, se, sxy / np.sqrt(sxx * syy)


def batch_se(fn, n, B=50):
    """Std error of a statistic from B contiguous blocks: sd(block values)/sqrt(B)."""
    edges = np.linspace(0, n, B + 1).astype(np.int64)
    vals = np.array([fn(slice(edges[i], edges[i + 1])) for i in range(B)])
    return vals.std(ddof=1) / np.sqrt(B), vals


def fisher_ci(r, n):
    z, h = np.arctanh(r), 1.96 / np.sqrt(n - 3)
    return np.tanh(z - h), np.tanh(z + h)


def multi_ols(cols, y):
    """OLS of y on several columns (plus intercept) using only dot products. Returns (coefs, SEs)."""
    k = len(cols)
    cc = [np.asarray(c, np.float64) for c in cols]
    cc = [c - c.mean() for c in cc]
    yc = y - y.mean()
    G = np.empty((k, k))
    g = np.empty(k)
    for i in range(k):
        g[i] = np.dot(cc[i], yc)
        for j in range(i, k):
            G[i, j] = G[j, i] = np.dot(cc[i], cc[j])
    beta = np.linalg.solve(G, g)
    rss = np.dot(yc, yc) - beta @ g
    se = np.sqrt(np.diag(np.linalg.inv(G)) * rss / (len(y) - k - 1))
    return beta, se


def verdict(ok_pred, detail=""):
    return ("consistent with prediction" if ok_pred else "differs from prediction") + (f" ({detail})" if detail else "")


def row(h, pred, meas, floor, verdict_):
    OUT.append((h, pred, meas, floor, verdict_))
    say(f"   -> {h}: predicted {pred} | measured {meas} | noise floor {floor} | {verdict_}")


def simulate_walks(L0, rng, first_odd=False, stop=0.0, track_max=False):
    """The random-walk model itself. ln x starts at L0 (array); each T-step adds ln(3/2) (odd, prob 1/2)
    or -ln 2 (even) until ln x <= stop. Returns T-steps, odd steps and, if asked, the highest C-value
    reached (ln, the 3x of an odd step) minus L0. With first_odd the first step is forced odd (odd n)."""
    m = len(L0)
    x = np.asarray(L0, np.float64).copy()
    steps = np.zeros(m, np.int32)
    odds = np.zeros(m, np.int32)
    peak = x.copy()
    idx = np.arange(m)
    first = True
    while len(idx):
        xi = x[idx]
        o = np.ones(len(idx), bool) if (first and first_odd) else rng.random(len(idx)) < 0.5
        first = False
        if track_max:
            peak[idx] = np.maximum(peak[idx], np.where(o, xi + LN3, -np.inf))
        xi = xi + np.where(o, LN3 - LN2, -LN2)
        x[idx] = xi
        steps[idx] += 1
        odds[idx] += o
        idx = idx[xi > stop]
    return steps, odds, peak - np.asarray(L0, np.float64)


# ----------------------------------------------------------------------------------------------
# 3. The hypotheses
# ----------------------------------------------------------------------------------------------

class Ctx:
    pass


def setup(N, sig, odd, mx, rng):
    c = Ctx()
    c.N, c.sig, c.odd, c.mx, c.rng = N, sig, odd, mx, rng
    c.lo, c.hi = N // 2, N
    c.n = np.arange(c.lo | 1, c.hi, 2, dtype=np.int64)          # odd n in the window
    c.ln = np.log(c.n.astype(np.float64))
    c.y, c.b = residualize(sig[c.n].astype(np.float64), c.ln)     # size-adjusted sigma (C-steps)
    c.yT, c.bT = residualize((sig[c.n] - odd[c.n]).astype(np.float64), c.ln)
    c.perms = [rng.permutation(len(c.n)).astype(np.int32) for _ in range(3)]
    say(f"== Window: odd n in [{c.lo:,}, {c.hi:,}): {len(c.n):,} numbers; mean sigma "
        f"{sig[c.n].mean():.2f} C-steps = {c.b:.3f} ln n + const (model slope 1.5/|MU| = {1.5/AMU:.3f}); "
        f"sd of size-adjusted sigma {c.y.std():.2f}")
    return c


def floor_slopes(x, y, perms):
    """Max |slope| and max |r| of y on shuffled x."""
    res = [slope_se(x[p], y) for p in perms]
    return max(abs(b) for b, _, _ in res), max(abs(r) for _, _, r in res)


def ci_slope(x, y, B=50):
    """Slope, 95% half-width (max of classical and batch), r, and the two SEs."""
    b, se, r = slope_se(x, y)
    bse, _ = batch_se(lambda s: slope_se(x[s], y[s])[0], len(y), B)
    return b, 1.96 * max(se, bse), r, se, bse


def h1(c):
    say("\n== H1 (positive control): trailing ones t(n) = v2(n+1) of odd n")
    say(f"   prediction: the first t T-steps are odd and step t+1 is even; each extra trailing one replaces a "
        f"random step by an odd one: +{TRAIL_T:.3f} T-steps = +{TRAIL_C:.3f} C-steps")
    n = c.n
    t = (np.bitwise_count(n ^ (n + 1)) - 1).astype(np.int8)
    # direct check of the claim on a sample: first t T-steps odd, step t+1 even
    for n0 in c.rng.choice(n, 2000):
        x, tt = int(n0), int(t[(n0 - n[0]) // 2])
        for _ in range(tt):
            assert x & 1
            x = (3 * x + 1) // 2
        assert x % 2 == 0
    b, hw, r, se, bse = ci_slope(t, c.y)
    bT, hwT, _, _, _ = ci_slope(t, c.yT)
    fb, fr = floor_slopes(t, c.y, c.perms)
    say(f"   measured slope {b:.3f} +- {hw:.3f} C-steps per trailing one (classical SE {se:.4f}, batch SE {bse:.4f}); "
        f"r = {r:+.4f}")
    say(f"   measured slope {bT:.3f} +- {hwT:.3f} T-steps per trailing one (model {TRAIL_T:.3f})")
    say(f"   noise floor (t shuffled, 3 runs): |slope| <= {fb:.4f}, |r| <= {fr:.5f}")
    say("    t   count       mean size-adj sigma   model 6.228*(t - mean t)")
    tm = t.mean()
    for k in range(1, 13):
        s = t == k if k < 12 else t >= 12
        se_k = c.y[s].std() / np.sqrt(s.sum())
        say(f"   {k:>2}{'+' if k == 12 else ' '} {s.sum():>10,}   {c.y[s].mean():+8.2f} +- {1.96*se_k:5.2f}     {TRAIL_C*(k - tm):+8.2f}")
    ok = abs(b - TRAIL_C) <= hw
    row("H1 trailing ones", f"+{TRAIL_C:.2f} C-steps (+{TRAIL_T:.2f} T) per one",
        f"{b:+.2f} +- {hw:.2f} C ({bT:+.2f} T); r = {r:+.3f}", f"|slope| {fb:.3f}",
        "REAL; " + verdict(ok, f"measured/model = {b/TRAIL_C:.3f}"))
    c.t = t


def first_k_odd(n, k):
    """Number of odd T-steps among the first k T-steps of each n (and among the first 8)."""
    x = n.copy()
    a = np.zeros(len(n), np.int8)
    a8 = None
    for j in range(k):
        o = (x & 1).astype(np.int8)
        a += o
        x = np.where(o.astype(bool), (3 * x + 1) >> 1, x >> 1)
        if j == 7:
            a8 = a.copy()
    return a, a8


def h2(c):
    say("\n== H2: binary weight (popcount) of odd n, size-adjusted")
    n = c.n
    pop = np.bitwise_count(n).astype(np.int8)
    pl = np.bitwise_count(n & 255).astype(np.int8)
    ph = np.bitwise_count(n >> 8).astype(np.int8)
    K = int(np.ceil(np.log2(c.hi)))
    aK, a8 = first_k_odd(n, K)
    # exact: odd count of the first 8 T-steps over the 128 odd residues mod 256
    r = np.arange(1, 256, 2, dtype=np.int64)
    _, a8r = first_k_odd(r + 256 * 10**6, 8)
    beta8 = slope_se(np.bitwise_count(r), a8r.astype(np.float64))[0]
    beta_pop = slope_se(pop, aK.astype(np.float64))[0]
    beta_pl = slope_se(pl, aK.astype(np.float64))[0]
    beta_ph = slope_se(ph, aK.astype(np.float64))[0]
    say(f"   prediction: bits matter only through the parity vector. Bit j of n enters T-parity j by XOR with a")
    say(f"   function of the lower bits (v_j = n_j xor g_j), so popcount predicts the number a of odd steps among the")
    say(f"   first {K} T-steps, and each extra odd early step costs {PER_ODD_C:.3f} C-steps. Predicted slope =")
    say(f"   {PER_ODD_C:.3f} x slope(a on popcount); after controlling for a, popcount should add nothing.")
    say(f"   slope of a_8 on popcount(n mod 256), exact over the 128 odd residues: {beta8:.4f}")
    say(f"   slope of a_{K} on popcount: all bits {beta_pop:.4f}, low 8 bits {beta_pl:.4f}, high bits {beta_ph:.4f}")
    lines = []
    for name, x, beta in [("popcount(n)", pop, beta_pop), ("popcount(low 8 bits)", pl, beta_pl),
                          ("popcount(bits 8 and up)", ph, beta_ph)]:
        b, hw, rr, se, bse = ci_slope(x, c.y)
        fb, fr = floor_slopes(x, c.y, c.perms)
        pred = PER_ODD_C * beta
        say(f"   {name:<24} slope {b:+.4f} +- {hw:.4f} C-steps per bit (r = {rr:+.4f}); predicted {pred:+.4f}; "
            f"shuffled |slope| <= {fb:.4f}, |r| <= {fr:.5f}")
        lines.append((name, b, hw, pred, fb, rr))
    beta, se = multi_ols([pl, ph, aK], c.y)
    say(f"   joint OLS  y ~ pop_low + pop_high + a_{K}:  pop_low {beta[0]:+.4f} +- {1.96*se[0]:.4f},  "
        f"pop_high {beta[1]:+.4f} +- {1.96*se[1]:.4f},  a_{K} {beta[2]:+.4f} +- {1.96*se[2]:.4f} (model {PER_ODD_C:.3f})")
    bA, hwA, rA, _, _ = ci_slope(aK, c.y)
    say(f"   simple slope of y on a_{K}: {bA:.3f} +- {hwA:.3f} (r = {rA:+.3f}); slope on a_8: "
        f"{ci_slope(a8, c.y)[0]:.3f}")
    name, b, hw, pred, fb, rr = lines[0]
    row("H2 popcount", f"{pred:+.2f} C/bit (via odd early steps); 0 after controlling a",
        f"{b:+.2f} +- {hw:.2f} C/bit (r = {rr:+.3f}); low {lines[1][1]:+.2f}, high {lines[2][1]:+.2f}; "
        f"partial given a: low {beta[0]:+.2f}, high {beta[1]:+.2f}",
        f"|slope| {fb:.3f}", "see note")
    c.aK, c.a8, c.K = aK, a8, K
    c.h2 = dict(lines=lines, beta=beta, se=se, bA=bA, hwA=hwA, beta8=beta8)


def h3(c):
    say("\n== H3: residues mod 3 and mod 9 (odd n), size-adjusted")
    say("   prediction: no effect. The parity vector depends on n mod 2^k only, which is independent of n mod 9")
    say("   (CRT), and an odd step maps every class to 2 mod 3 anyway. Class means should all be 0 within noise.")
    res = {}
    for m in (3, 9):
        cls = (c.n % m).astype(np.int8)
        cnt = np.bincount(cls, minlength=m)
        mean = np.bincount(cls, weights=c.y, minlength=m) / cnt
        sd = c.y.std()
        hw = 1.96 * sd / np.sqrt(cnt)
        # batch interval of the spread between classes
        spread = mean.max() - mean.min()
        null = []
        for p in c.perms:
            mp = np.bincount(cls, weights=c.y[p], minlength=m) / cnt
            null.append(mp.max() - mp.min())
        F = (np.sum(cnt * mean**2) / (m - 1)) / (c.y.var() * len(c.y) / (len(c.y) - m))
        say(f"   mod {m}: " + ", ".join(f"{i}: {mean[i]:+.3f}+-{hw[i]:.3f}" for i in range(m)))
        say(f"   mod {m}: max-min spread {spread:.4f}; shuffled spread up to {max(null):.4f}; F = {F:.2f} "
            f"on ({m-1}, {len(c.y)-m}) df (5% critical value about {[0, 0, 3.00, 0, 0, 0, 0, 0, 1.94][m-1] if m in (3, 9) else 0})")
        res[m] = (mean, hw, spread, max(null), F)
    m3, m9 = res[3], res[9]
    row("H3 n mod 3, mod 9", "all class means 0",
        f"spread {m3[2]:.3f} (mod 3), {m9[2]:.3f} (mod 9) C-steps; F = {m3[4]:.2f}, {m9[4]:.2f}",
        f"spread {m3[3]:.3f}, {m9[3]:.3f}",
        "no effect" if (m3[4] < 3.0 and m9[4] < 1.94) else "EFFECT")


def h8(c):
    say("\n== H8: max excursion log(max/n) vs size-adjusted sigma (odd n)")
    lmx = np.log(c.mx[c.n].astype(np.float64)) - c.ln
    # model prediction: same starts (a random 400k of them), first step odd
    pick = c.rng.choice(len(c.n), 400_000, replace=False)
    st, od, pk = simulate_walks(c.ln[pick], c.rng, first_odd=True, track_max=True)
    ym, _ = residualize((st + od).astype(np.float64), c.ln[pick])
    rm = np.corrcoef(pk, ym)[0, 1]
    rm_lo, rm_hi = fisher_ci(rm, len(pick))
    say(f"   prediction (random-walk model, simulated for 400k of the same starts): r = {rm:+.4f} "
        f"[{rm_lo:+.4f}, {rm_hi:+.4f}]")
    b, se, r = slope_se(lmx, c.y)
    rse, _ = batch_se(lambda s: slope_se(lmx[s], c.y[s])[2], len(c.y))
    lo_, hi_ = fisher_ci(r, len(c.y))
    hw = max(1.96 * rse, (hi_ - lo_) / 2)
    _, fr = floor_slopes(lmx, c.y, c.perms)
    say(f"   measured r = {r:+.4f} +- {hw:.4f} (batch SE {rse:.5f}); slope {b:.3f} C-steps per unit of ln(max/n)")
    say(f"   mean ln(max/n): data {lmx.mean():.3f}, model {pk.mean():.3f}; sd data {lmx.std():.3f}, model {pk.std():.3f}")
    say(f"   noise floor (shuffled): |r| <= {fr:.5f}")
    row("H8 max excursion", f"r = {rm:+.3f} (simulated model)", f"r = {r:+.3f} +- {hw:.3f}", f"|r| {fr:.4f}",
        "REAL; " + ("matches model" if abs(r - rm) < hw + (rm_hi - rm_lo) / 2 else
                    f"weaker than model by {rm - r:+.3f}" if r < rm else f"stronger than model by {r - rm:+.3f}"))


def h9(c):
    say("\n== H9: share of size-adjusted sigma explained by n mod 2^k (all n in the window)")
    n = np.arange(c.lo, c.hi, dtype=np.int64)
    y, _ = residualize(c.sig[n].astype(np.float64), np.log(n.astype(np.float64)))
    V = y.var()
    say(f"   prediction: n mod 2^k fixes the first k T-parities and nothing else (Terras); each fair parity adds")
    say(f"   {VSTEP_C:.2f} C-steps^2 of between-class variance, so explained variance = {VSTEP_C:.2f} k, i.e.")
    say(f"   R^2(k) = {VSTEP_C:.2f} k / Var = {VSTEP_C/V:.4f} k here (Var = {V:.1f}). Noise floor: R^2 of shuffled y.")
    perm = c.rng.permutation(len(y))
    yp = y[perm]
    del perm
    sst = np.dot(y, y)
    say("    k   R^2 data   R^2 shuffled   R^2 adj   explained var   model 38.79k   ratio")
    rows = []
    for k in range(1, 21):
        cls = (n & ((1 << k) - 1)).astype(np.int32)
        cnt = np.bincount(cls, minlength=1 << k).astype(np.float64)
        s1 = np.bincount(cls, weights=y, minlength=1 << k)
        s0 = np.bincount(cls, weights=yp, minlength=1 << k)
        r2 = np.sum(s1**2 / cnt) / sst
        r20 = np.sum(s0**2 / cnt) / sst
        adj = (r2 - r20) / (1 - r20)
        ev = adj * V
        rows.append((k, r2, r20, adj, ev))
        say(f"   {k:>2}   {r2:.5f}    {r20:.5f}       {adj:.5f}   {ev:9.2f}     {VSTEP_C*k:9.2f}   {ev/(VSTEP_C*k):.3f}")
    c.h9 = rows
    c.V_all = V
    k20 = rows[-1]
    row("H9 R^2 on n mod 2^k", f"linear: {VSTEP_C:.1f}k steps^2 -> R^2(20) = {VSTEP_C*20/V:.3f}",
        f"R^2(1) = {rows[0][3]:.4f}, R^2(10) = {rows[9][3]:.4f}, R^2(20) = {k20[3]:.4f} (adj.)",
        f"R^2 shuffled = {k20[2]:.4f} at k=20", "see note")


def t_lockstep(a, b, maxsteps=5000):
    """First T-step j >= 1 with T^j(a) == T^j(b), and the odd-step counts of both up to then (-1: never)."""
    m = len(a)
    J = np.full(m, -1, np.int32)
    OA = np.zeros(m, np.int32)
    OB = np.zeros(m, np.int32)
    x, y = a.copy(), b.copy()
    oa = np.zeros(m, np.int32)
    ob = np.zeros(m, np.int32)
    idx = np.arange(m)
    for j in range(1, maxsteps + 1):
        if not len(idx):
            break
        xo, yo = x & 1, y & 1
        x = np.where(xo.astype(bool), (3 * x + 1) >> 1, x >> 1)
        y = np.where(yo.astype(bool), (3 * y + 1) >> 1, y >> 1)
        oa += xo.astype(np.int32)
        ob += yo.astype(np.int32)
        hit = x == y
        if hit.any():
            J[idx[hit]], OA[idx[hit]], OB[idx[hit]] = j, oa[hit], ob[hit]
            keep = ~hit
            idx, x, y, oa, ob = idx[keep], x[keep], y[keep], oa[keep], ob[keep]
    return J, OA, OB


def h4(c):
    say("\n== H4: equal neighbours sigma(n) = sigma(n+1) (all n in the window)")
    say("   prediction: equalities come from merges. If T^j(n) = T^j(n+1) with the same number a of odd steps,")
    say("   then 3^a n + c_v = 3^a (n+1) + c_w depends only on n mod 2^j, so the whole class mod 2^j merges")
    say("   (example: 8k+4 and 8k+5 both reach 6k+4 after 3 C-steps). Conversely sigma(n) = sigma(n+1) forces such")
    say("   a merge. So the share of equal pairs = share of n whose merge step j* is finite, and [j* <= k] must be")
    say("   a function of n mod 2^k. Unrelated numbers (n, n + 2^20 + 1) set the chance level.")
    sig = c.sig
    n = np.arange(c.lo, c.hi, dtype=np.int64)
    eq = sig[n] == sig[n + 1]
    P = eq.mean()
    J, OA, OB = t_lockstep(n[eq], n[eq] + 1)
    assert (J > 0).all(), "an equal pair failed to merge"
    assert (OA == OB).all(), "a merge with unequal odd counts"
    jstar = np.zeros(len(n), np.int32)
    jstar[eq] = J
    say(f"   P(sigma(n) = sigma(n+1)) = {P:.5f} ({eq.sum():,} of {len(n):,}); every equal pair merges with equal "
        f"odd counts (checked); merge step j*: median {np.median(J):.0f}, 90% {np.percentile(J, 90):.0f}, "
        f"max {J.max()}")
    # class consistency: [j* <= k] constant on classes mod 2^k
    say("    k   provable classes mod 2^k   density d_k   cum. share of equalities   class-consistent")
    dk = {}
    for k in range(1, 27):
        cls = (n & ((1 << k) - 1))
        prov = (jstar > 0) & (jstar <= k)
        if k <= 20:
            tot = np.bincount(cls.astype(np.int32), minlength=1 << k)
            hit = np.bincount(cls[prov].astype(np.int32), minlength=1 << k)
            consistent = bool(np.all((hit == 0) | (hit == tot)))
            ncls = int((hit == tot).sum())
            assert consistent, k
        else:
            consistent, ncls = None, None
        dk[k] = prov.mean()
        if k <= 12 or k in (14, 16, 18, 20, 22, 24, 26):
            say(f"   {k:>2}   {'' if ncls is None else f'{ncls:,}':>12}               {dk[k]:.5f}      {dk[k]/P:.4f}"
                f"                  {'-' if consistent is None else 'yes'}")
    for k in range(1, 8):
        new = np.unique(n[(jstar == k)] & ((1 << k) - 1))
        if len(new):
            say(f"   classes first provable at k = {k} (n mod {2**k}): {', '.join(str(int(v)) for v in new[:12])}"
                f"{' ...' if len(new) > 12 else ''}")
    # chance level: unrelated pairs
    D = (1 << 20) + 1
    m = n[n + D <= c.N]
    eqD = sig[m] == sig[m + D]
    PD = eqD.mean()
    JD, OAD, OBD = t_lockstep(m[eqD], m[eqD] + D)
    assert (JD > 0).all() and (OAD == OBD).all()
    # chance level from the local distribution of sigma: sum p_s^2 in sub-windows of 10^6
    coin = []
    for a in range(c.lo, c.hi, 10**6):
        h = np.bincount(sig[a:min(a + 10**6, c.hi)])
        p = h / h.sum()
        coin.append(np.sum(p * p))
    coin = float(np.mean(coin))
    se_PD = np.sqrt(PD * (1 - PD) / len(m))
    say(f"   chance level: P(sigma(n) = sigma(n+{D})) = {PD:.5f} +- {1.96*se_PD:.5f} (their merges: median j* "
        f"{np.median(JD):.0f}, min {JD.min()}); independent draws from the local distribution: {coin:.5f}")
    rows = []
    for K in (10, 16, 20, 26):
        rest = 1 - dk[K]
        late = (eq & ((jstar > K))).mean() / rest
        late_se = np.sqrt(late * (1 - late) / (rest * len(n)))
        rows.append((K, late, late_se))
        say(f"   n not provable at level K = {K:>2} (share {rest:.4f}): P(equal) = {late:.5f} +- {1.96*late_se:.5f}"
            f"  (excess over chance {late - PD:+.5f})")
    c.h4 = dict(P=P, dk=dk, PD=PD, coin=coin, rows=rows, J=J)
    k20 = [r for r in rows if r[0] == 20][0]
    row("H4 sigma(n)=sigma(n+1)", f"all equalities = provable class merges; rest at chance {PD:.4f}",
        f"P = {P:.4f}; classes mod 2^20 explain {dk[20]/P:.3f} of it; "
        f"P(equal | not provable at 2^20) = {k20[1]:.4f}",
        f"chance {PD:.4f} +- {1.96*se_PD:.4f}", "see note")
