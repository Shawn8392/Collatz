"""Idea 4: a battery of possible correlations in Collatz data, each tested against a stated prediction.

Run:  python3 correlations.py [N] [sections]
      N defaults to 100,000,000 (numpy >= 2.0 only; about 3 minutes and 5 GB of RAM at the default N).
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
    Where nothing can be shuffled the floor is the analogous pure-noise value: H5 shuffles sigma across all
    windows, H6 compares two independent model runs, H7 draws shuffled 2x2 tables, E1 uses Gaussian samples.
  * caveat: blocks cannot absorb dependence through values shared by many trajectories late in their paths
    (every path ends in the same tree). H7 therefore adds a shared-value CI for late steps; elsewhere the
    CIs may be somewhat optimistic for statistics dominated by late steps.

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
LAB_MATCH = "matches the random-walk model"
LAB_EXACT = "real, explained by an exact 2-adic fact"
LAB_DEV = "deviates from the model (unexplained)"
LAB_NONE = "no effect"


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
        f"{b:+.2f} +- {hw:.2f} C ({bT:+.2f} +- {hwT:.2f} T); r = {r:+.3f}", f"|slope| {fb:.3f}",
        f"{LAB_EXACT} (trailing ones force odd steps); size {'matches' if ok else 'differs from'} the model "
        f"(ratio {b/TRAIL_C:.3f})")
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
    B = 50
    edges = np.linspace(0, len(c.y), B + 1).astype(np.int64)
    bp = np.array([multi_ols([pl[u:v], ph[u:v], aK[u:v]], c.y[u:v])[0] for u, v in zip(edges[:-1], edges[1:])])
    hwp = 1.96 * np.maximum(se, bp.std(0, ddof=1) / np.sqrt(B))
    say(f"   same with batch CIs: pop_low {beta[0]:+.4f} +- {hwp[0]:.4f}, pop_high {beta[1]:+.4f} +- {hwp[1]:.4f}, "
        f"a_{K} {beta[2]:+.4f} +- {hwp[2]:.4f}")
    name, b, hw, pred, fb, rr = lines[0]
    okt = abs(b - pred) <= hw
    okp = abs(beta[0]) <= hwp[0] and abs(beta[1]) <= hwp[1]
    row("H2 popcount", f"{pred:+.2f} C/bit (via odd early steps); 0 given a_{K}",
        f"{b:+.2f} +- {hw:.2f} C/bit (r = {rr:+.3f}); given a_{K}: low {beta[0]:+.2f} +- {hwp[0]:.2f}, "
        f"high {beta[1]:+.2f} +- {hwp[1]:.2f}", f"|slope| {fb:.3f}",
        f"{LAB_EXACT} (Terras: bit j enters parity j); total slope {'matches' if okt else 'differs from'} "
        f"the model; partial {'0 as predicted' if okp else 'NOT 0'}")
    c.aK, c.a8, c.K = aK, a8, K
    c.h2 = dict(lines=lines, beta=beta, se=se, bA=bA, hwA=hwA, beta8=beta8)


def h3(c):
    say("\n== H3: residues mod 3 and mod 9 (odd n), size-adjusted")
    say("   prediction: no effect. The parity vector depends on n mod 2^k only, which is independent of n mod 9")
    say("   (CRT), and an odd step maps every class to 2 mod 3 anyway. Class means should all be 0 within noise.")
    B = 50
    edges = np.linspace(0, len(c.y), B + 1).astype(np.int64)
    res = {}
    for m, crit in ((3, 5.99), (9, 15.51)):
        cls = (c.n % m).astype(np.int64)
        cnt = np.bincount(cls, minlength=m)
        mean = np.bincount(cls, weights=c.y, minlength=m) / cnt
        bm = np.array([np.bincount(cls[u:v], weights=c.y[u:v], minlength=m) / np.bincount(cls[u:v], minlength=m)
                       for u, v in zip(edges[:-1], edges[1:])])
        se = np.maximum(c.y.std() / np.sqrt(cnt), bm.std(0, ddof=1) / np.sqrt(B))
        chi2 = float(np.sum((mean / se) ** 2))
        spread = mean.max() - mean.min()
        null = []
        for p in c.perms:
            mp = np.bincount(cls, weights=c.y[p], minlength=m) / cnt
            null.append(mp.max() - mp.min())
        say(f"   mod {m}: " + ", ".join(f"{i}: {mean[i]:+.3f}+-{1.96*se[i]:.3f}" for i in range(m)))
        say(f"   mod {m}: max-min spread {spread:.4f} C-steps; shuffled spread up to {max(null):.4f}; "
            f"sum (mean/SE)^2 = {chi2:.2f} on {m-1} df (5% critical value {crit})")
        res[m] = (spread, max(null), chi2, crit)
    m3, m9 = res[3], res[9]
    eff = m3[2] > m3[3] or m9[2] > m9[3]
    row("H3 n mod 3, mod 9", "all class means 0",
        f"spread {m3[0]:.3f} (mod 3), {m9[0]:.3f} (mod 9) C-steps; chi2 {m3[2]:.1f} (2 df), {m9[2]:.1f} (8 df)",
        f"spread {m3[1]:.3f}, {m9[1]:.3f}", (LAB_DEV + " (class means differ)") if eff else LAB_NONE)


def h8(c):
    say("\n== H8: max excursion log(max/n) vs size-adjusted sigma (odd n)")
    lmx = np.log(c.mx[c.n].astype(np.float64)) - c.ln
    # model prediction: same starts (a random 400k of them), first step odd
    pick = c.rng.choice(len(c.n), min(400_000, len(c.n)), replace=False)
    st, od, pk = simulate_walks(c.ln[pick], c.rng, first_odd=True, track_max=True)
    ym, _ = residualize((st + od).astype(np.float64), c.ln[pick])
    rm = np.corrcoef(pk, ym)[0, 1]
    rm_lo, rm_hi = fisher_ci(rm, len(pick))
    say(f"   prediction (random-walk model, simulated for {len(pick):,} of the same starts): r = {rm:+.4f} "
        f"[{rm_lo:+.4f}, {rm_hi:+.4f}]")
    b, se, r = slope_se(lmx, c.y)
    rse, _ = batch_se(lambda s: slope_se(lmx[s], c.y[s])[2], len(c.y))
    lo_, hi_ = fisher_ci(r, len(c.y))
    hw = max(1.96 * rse, (hi_ - lo_) / 2)
    _, fr = floor_slopes(lmx, c.y, c.perms)
    say(f"   measured r = {r:+.4f} +- {hw:.4f} (batch SE {rse:.5f}); slope {b:.3f} C-steps per unit of ln(max/n)")
    say(f"   mean ln(max/n): data {lmx.mean():.3f}, model {pk.mean():.3f}; sd data {lmx.std():.3f}, model {pk.std():.3f}")
    say(f"   noise floor (shuffled): |r| <= {fr:.5f}")
    ok = abs(r - rm) < hw + (rm_hi - rm_lo) / 2
    row("H8 max excursion", f"r = {rm:+.3f} (simulated model)", f"r = {r:+.3f} +- {hw:.3f}", f"|r| {fr:.4f}",
        LAB_MATCH if ok else f"{LAB_DEV}: {'weaker' if r < rm else 'stronger'} than the model by {abs(r - rm):.3f}")


def all_y(c):
    """Size-adjusted sigma (C-steps) of every n in the window (both parities); shared by H9 and E2."""
    if not hasattr(c, "yall"):
        n = np.arange(c.lo, c.hi, dtype=np.int64)
        c.yall, _ = residualize(c.sig[n].astype(np.float64), np.log(n.astype(np.float64)))
    return c.yall


def ev_classes(cls, y, G):
    """Between-class variance of y over classes 0..G-1, corrected for chance (one-way ANOVA estimate)."""
    cnt = np.bincount(cls, minlength=G).astype(np.float64)
    s = np.bincount(cls, weights=y, minlength=G)
    nz = cnt > 0
    ssb = np.sum(s[nz] ** 2 / cnt[nz]) - y.sum() ** 2 / len(y)
    sst = np.dot(y, y) - y.sum() ** 2 / len(y)
    g = int(nz.sum())
    return (ssb - (g - 1) * (sst - ssb) / (len(y) - g)) / len(y)


def h9(c):
    say("\n== H9: share of size-adjusted sigma explained by n mod 2^k (all n in the window)")
    n = np.arange(c.lo, c.hi, dtype=np.int64)
    y = all_y(c)
    V = y.var()
    say(f"   prediction: n mod 2^k fixes the first k T-parities and nothing else (Terras); each fair parity adds")
    say(f"   {VSTEP_C:.2f} C-steps^2 of between-class variance, so explained variance = {VSTEP_C:.2f} k, i.e.")
    say(f"   R^2(k) = {VSTEP_C:.2f} k / Var = {VSTEP_C/V:.4f} k here (Var = {V:.1f}). Noise floor: R^2 of shuffled y.")
    perm = c.rng.permutation(len(y))
    yp = y[perm]
    del perm
    sst = np.dot(y, y)
    kmax = min(20, int(np.log2(len(y))) - 3)
    say("    k   R^2 data   R^2 shuffled   R^2 adj   explained var   model 38.79k   ratio")
    rows = []
    for k in range(1, kmax + 1):
        G = 1 << k
        cls = (n & (G - 1)).astype(np.int32)
        cnt = np.bincount(cls, minlength=G).astype(np.float64)
        s1 = np.bincount(cls, weights=y, minlength=G)
        s0 = np.bincount(cls, weights=yp, minlength=G)
        nz = cnt > 0
        r2 = np.sum(s1[nz] ** 2 / cnt[nz]) / sst
        r20 = np.sum(s0[nz] ** 2 / cnt[nz]) / sst
        adj = (r2 - r20) / (1 - r20)
        ev = adj * V
        rows.append((k, r2, r20, adj, ev))
        say(f"   {k:>2}   {r2:.5f}    {r20:.5f}       {adj:.5f}   {ev:9.2f}     {VSTEP_C*k:9.2f}   {ev/(VSTEP_C*k):.3f}")
    del yp
    B = 50
    edges = np.linspace(0, len(y), B + 1).astype(np.int64)
    say(f"   explained variance per bit, ANOVA estimate, CI = max(classical, 50-block batch) (model {VSTEP_C:.2f}):")
    for k in [k for k in (1, 2, 4, 8, 12) if k <= kmax]:
        G = 1 << k
        full = ev_classes((n & (G - 1)).astype(np.int64), y, G) / k
        vals = np.array([ev_classes((n[u:v] & (G - 1)).astype(np.int64), y[u:v], G) / k
                         for u, v in zip(edges[:-1], edges[1:])])
        hw = 1.96 * vals.std(ddof=1) / np.sqrt(B)
        say(f"   k = {k:>2}: {full:7.2f} +- {hw:.2f} per bit  (ratio to model {full / VSTEP_C:.3f})")
    c.h9 = rows
    c.V_all = V
    kl = rows[-1]
    ok = abs(full - VSTEP_C) <= hw
    row("H9 R^2 on n mod 2^k", f"{VSTEP_C:.2f} per bit; R^2({kmax}) = {VSTEP_C*kmax/V:.3f}",
        f"{full:.2f} +- {hw:.2f} per bit (k={k}); R^2(1) = {rows[0][3]:.4f}, R^2({kmax}) = {kl[3]:.4f}",
        f"R^2 shuffled {kl[2]:.4f} (k={kmax})",
        f"{LAB_EXACT} (Terras bijection); size per bit {'matches' if ok else 'differs from'} the model "
        f"(ratio {full/VSTEP_C:.3f}; {kl[4]/(VSTEP_C*kmax):.3f} at k={kmax})")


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
    D = (1 << min(20, int(np.log2(c.N)) - 3)) + 1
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
    exc = k20[1] - PD
    at_chance = abs(exc) <= 1.96 * np.hypot(k20[2], se_PD)
    row("H4 sigma(n)=sigma(n+1)", f"i.i.d. model: {coin:.4f}; merges: whole classes mod 2^j*; rest at chance",
        f"P = {P:.4f}; classes mod 2^20 explain {dk[20]/P:.3f} of it; "
        f"P(equal | not provable at 2^20) = {k20[1]:.4f}",
        f"chance (n, n+{D}) {PD:.4f} +- {1.96*se_PD:.4f}",
        f"{LAB_EXACT} (merges of classes mod 2^j*); unprovable rest "
        + ("at chance" if at_chance else f"{'above' if exc > 0 else 'below'} chance by {exc:+.4f}"))

def h5(c):
    say("\n== H5: the random-walk constants: mean and variance of sigma against ln n (all n, dyadic windows)")
    pred = {"C": (1.5 / AMU, VSTEP_C / AMU), "T": (1 / AMU, VSTEP_T / AMU)}
    say(f"   prediction (first passage of the walk; Wald): mean sigma = {pred['C'][0]:.3f} ln n + const C-steps "
        f"({pred['T'][0]:.3f} ln n T-steps);")
    say(f"   variance = S2/|MU|^3 ln n = {pred['T'][1]:.1f} ln n + const T-steps^2; with the drift removed every T-step")
    say(f"   carries +-{PER_ODD_C/2:.3f} C-steps, so {pred['C'][1]:.1f} ln n + const C-steps^2. Only the slopes are")
    say("   predicted. The model is also simulated at the same sizes (60k walks per window, stop at ln x <= 0).")
    B = 50
    js = list(range(12, int(np.log2(c.N + 1))))          # windows [2^j, 2^(j+1)) inside [1, N]
    nw = len(js)
    WL, BL = np.zeros(nw), np.zeros((nw, B))
    WM, WV, WS = np.zeros((2, nw)), np.zeros((2, nw)), np.zeros(nw)
    BM, BV = np.zeros((2, nw, B)), np.zeros((2, nw, B))
    for w, j in enumerate(js):
        n = np.arange(1 << j, 1 << (j + 1), dtype=np.int64)
        L = np.log(n.astype(np.float64))
        e = np.linspace(0, len(n), B + 1).astype(np.int64)
        cnt = np.diff(e).astype(np.float64)
        WL[w], BL[w] = L.mean(), np.add.reduceat(L, e[:-1]) / cnt
        sC = c.sig[n].astype(np.float64)
        for k, s in enumerate((sC, sC - c.odd[n])):
            r, _ = residualize(s, L)
            WM[k, w], WV[k, w] = s.mean(), np.dot(r, r) / len(r)
            if k == 0:
                WS[w] = np.dot(r * r, r) / len(r) / WV[k, w] ** 1.5
            BM[k, w], BV[k, w] = np.add.reduceat(s, e[:-1]) / cnt, np.add.reduceat(r * r, e[:-1]) / cnt
        del n, L, sC, r
    # the model at the same sizes
    M = 60_000
    L0 = np.concatenate([np.log(c.rng.integers(1 << j, 1 << (j + 1), M).astype(np.float64)) for j in js])
    st, od, _ = simulate_walks(L0, c.rng)
    SM, SV, SS = np.zeros((2, nw)), np.zeros((2, nw)), np.zeros(nw)
    SL = L0.reshape(nw, M).mean(1)
    for k, s in enumerate(((st + od).astype(np.float64), st.astype(np.float64))):
        for w in range(nw):
            sl = slice(w * M, (w + 1) * M)
            r, _ = residualize(s[sl], L0[sl])
            SM[k, w], SV[k, w] = s[sl].mean(), np.dot(r, r) / M
            if k == 0:
                SS[w] = np.dot(r * r, r) / M / SV[k, w] ** 1.5
    say("     j   mean ln n   mean C: data  model   var C: data   model    var T: data  model   skew C: data model")
    for w, j in enumerate(js):
        say(f"    {j:>2}   {WL[w]:8.3f}   {WM[0, w]:10.2f} {SM[0, w]:7.2f}   {WV[0, w]:10.1f} {SV[0, w]:7.1f}   "
            f"{WV[1, w]:10.1f} {SV[1, w]:6.1f}   {WS[w]:10.3f} {SS[w]:5.3f}")
    # noise floor: sigma shuffled across all windows
    lo, hi = 1 << js[0], 1 << (js[-1] + 1)
    s = c.sig[lo:hi].copy()
    starts = np.array([(1 << j) - lo for j in js])
    cw = np.array([float(1 << j) for j in js])
    fl = [0.0, 0.0]
    for _ in range(3):
        c.rng.shuffle(s)
        m1 = np.add.reduceat(s, starts, dtype=np.int64) / cw
        s64 = s.astype(np.int64)
        m2 = np.add.reduceat(s64 * s64, starts) / cw
        del s64
        fl[0] = max(fl[0], abs(slope_se(WL, m1)[0]))
        fl[1] = max(fl[1], abs(slope_se(WL, m2 - m1 ** 2)[0]))
    del s
    res = {}
    for k, lab in enumerate("CT"):
        for q, (W, Bk, S, name) in enumerate(((WM, BM, SM, "mean"), (WV, BV, SV, "variance"))):
            b, se, _ = slope_se(WL, W[k])
            bb = np.array([slope_se(BL[:, i], Bk[k, :, i])[0] for i in range(B)])
            hw = 1.96 * max(se, bb.std(ddof=1) / np.sqrt(B))
            bs, ses, _ = slope_se(SL, S[k])
            p = pred[lab][q]
            res[lab, name] = (b, hw, bs, 1.96 * ses, p)
            say(f"   {name:>8} slope ({lab}-steps per unit ln n): predicted {p:8.3f}; measured {b:8.3f} +- {hw:.3f}; "
                f"model simulated at these sizes {bs:8.3f} +- {1.96*ses:.3f}"
                + (f"; shuffled |slope| <= {fl[q]:.3f}" if lab == "C" else ""))
    for name, q in (("mean", 0), ("variance", 1)):
        b, hw, bs, hws, p = res["C", name]
        ok = abs(b - p) <= hw or abs(b - bs) <= hw + hws
        unit = "C/ln n" if q == 0 else "C^2/ln n"
        row(f"H5{'ab'[q]} {name} slope", f"{p:.2f} {unit} (sim. at these sizes {bs:.2f})",
            f"{b:.2f} +- {hw:.2f} (T-steps: {res['T', name][0]:.2f} vs {res['T', name][4]:.2f})",
            f"|slope| {fl[q]:.3f}",
            LAB_MATCH if ok else f"{LAB_DEV}: ratio data/model {b/p:.3f}")


# ---- H6 and H7 share one pass over trajectories ------------------------------------------------
POW10 = 10 ** np.arange(19, dtype=np.int64)
LN10 = np.log(10.0)
THR = 10 ** 4                                   # only iterates >= THR count (the shared end of every path is cut)
BENFORD = np.log10(1 + 1 / np.arange(1, 10))


def lead_digit(x):
    """Leading decimal digit of positive int64 values (exact, with a float first guess)."""
    e = np.floor(np.log10(x.astype(np.float64))).astype(np.int64)
    p = POW10[e]
    p = np.where(p > x, p // 10, p)
    p = np.where(p * 10 <= x, p * 10, p)
    return x // p


def traj_pass(c, B=50):
    """T-trajectories of B blocks of consecutive odd n spread over the window, each followed until it first
    drops below THR. Per block: leading-digit counts of T^k(n), k >= 1, and counts of parity triples
    (p_{k-2}, p_{k-1}, p_k), k >= 2, split into early steps (k <= KE) and late steps (k >= K0)."""
    if hasattr(c, "tp"):
        return c.tp
    per = min(20_000, len(c.n) // B)
    starts = np.linspace(0, len(c.n) - per, B).astype(np.int64)
    sel = (starts[:, None] + np.arange(per)[None, :]).ravel()
    x = c.n[sel].copy()
    b = np.repeat(np.arange(B, dtype=np.int64), per)
    KE, K0 = 15, int(np.ceil(np.log2(c.hi))) + 3
    dig = np.zeros(B * 10, np.int64)
    par = np.zeros(B * 16, np.int64)
    p1 = np.ones(len(x), np.int64)              # parity of x_{k-1}; x_0 = n is odd
    p2 = np.zeros(len(x), np.int64)             # parity of x_{k-2}; only used from k = 2 on
    dec = np.zeros(16, np.int64)                # late steps: (decade of x above THR, parity of x)
    late = []                                   # late values, to count each distinct value once
    ii = np.arange(len(x))                      # index of each live path, to record when it falls below THR
    tau = np.zeros(len(x), np.int64)            # first k with T^k(n) < THR
    k = tot = 0
    while len(x):
        k += 1
        x = np.where(p1 == 1, (3 * x + 1) >> 1, x >> 1)
        keep = x >= THR
        if not keep.all():
            tau[ii[~keep]] = k
            x, b, p1, p2, ii = x[keep], b[keep], p1[keep], p2[keep], ii[keep]
            if not len(x):
                break
        tot += len(x)
        p = x & 1
        dig += np.bincount(b * 10 + lead_digit(x), minlength=B * 10)
        if k >= 2 and (k <= KE or k >= K0):
            reg = 0 if k <= KE else 1
            par += np.bincount(((b * 2 + reg) * 2 + p2) * 4 + p1 * 2 + p, minlength=B * 16)
        if k >= K0:
            dd = np.minimum(np.floor(np.log10(x.astype(np.float64) / THR)).astype(np.int64), 7)
            dec += np.bincount(dd * 2 + p, minlength=16)
            late.append(x.copy())
        p2, p1 = p1, p
    c.tp = dict(B=B, per=per, sel=sel, dig=dig.reshape(B, 10), par=par.reshape(B, 2, 2, 2, 2),
                KE=KE, K0=K0, tot=tot, kmax=k, dec=dec.reshape(8, 2), tau=tau,
                late=np.unique(np.concatenate(late), return_counts=True) if late else None)
    return c.tp


def model_digits(L0, rng):
    """Leading-digit counts of the model value e^L after each T-step (first step odd) while L >= ln THR."""
    L = np.asarray(L0, np.float64).copy()
    cnt = np.zeros(10, np.int64)
    lt = np.log(THR)
    first = True
    while len(L):
        up = np.ones(len(L), bool) if first else rng.random(len(L)) < 0.5
        first = False
        L = L + np.where(up, LN3 - LN2, -LN2)
        L = L[L >= lt]
        d = np.minimum((10.0 ** np.mod(L / LN10, 1.0)).astype(np.int64), 9)
        cnt += np.bincount(d, minlength=10)
    return cnt


def h6(c):
    say(f"\n== H6: Benford's law for the leading digits of trajectory values (T-iterates >= {THR:,}, odd starts)")
    m2 = abs(np.cos(2 * np.pi * np.log10(3.0)))
    say("   prediction: ln x moves by ln(3/2) or -ln 2 and log10 3 is irrational, so log10 x mod 1 equidistributes")
    say("   and leading digits tend to Benford, P(d) = log10(1 + 1/d). Because log10 3 = 0.477 is close to 1/2, the")
    say(f"   second Fourier mode of log10 x mod 1 decays only like {m2:.4f}^k (the first like "
        f"{abs(np.cos(np.pi * np.log10(3.0))):.3f}^k), so starts confined")
    say("   to [N/2, N) leave a transient: the model walk run from the same starts with the same cut gives the")
    say("   finite-length prediction. Noise floor: largest gap between two independent model runs of this size.")
    tp = traj_pass(c)
    dig = tp["dig"][:, 1:].astype(np.float64)
    tot = dig.sum()
    f = dig.sum(0) / tot
    fb = dig / dig.sum(1, keepdims=True)
    hw = 1.96 * np.maximum(fb.std(0, ddof=1) / np.sqrt(tp["B"]), np.sqrt(f * (1 - f) / tot))
    L0 = c.ln[tp["sel"]]
    sims = [model_digits(L0, c.rng)[1:] for _ in range(3)]
    fm = sims[0] / sims[0].sum()
    floor = max(np.abs(s / s.sum() - fm).max() for s in sims[1:])
    dev = f - fm
    say(f"   {int(tot):,} values >= {THR:,} from {len(L0):,} starts ({tp['B']} blocks of {tp['per']:,} consecutive odd n)")
    say("    d   Benford    model      data +- CI           data-model   data-Benford   (percent)")
    for d in range(9):
        say(f"    {d+1}   {100*BENFORD[d]:7.3f}  {100*fm[d]:7.3f}   {100*f[d]:7.3f} +- {100*hw[d]:.3f}     "
            f"{100*dev[d]:+7.3f}      {100*(f[d]-BENFORD[d]):+7.3f}")
    ok = bool(np.all(np.abs(dev) <= hw + floor))
    j = int(np.argmax(np.abs(dev)))
    say(f"   max |data - model| = {100*abs(dev[j]):.3f} points (digit {j+1}); max |model - Benford| = "
        f"{100*np.abs(fm-BENFORD).max():.3f}; max |data - Benford| = {100*np.abs(f-BENFORD).max():.3f}; "
        f"model-vs-model {100*floor:.3f}")
    row("H6 Benford", f"model freqs (max {100*np.abs(fm-BENFORD).max():.2f} pt from Benford)",
        f"max |data-model| {100*abs(dev[j]):.3f} pt (d={j+1}, CI +-{100*hw[j]:.3f})", f"{100*floor:.3f} pt",
        LAB_MATCH if ok else f"{LAB_DEV} (largest gap at d={j+1})")


def late_block_var(c, L=16):
    """Odd T-steps among steps K0..K0+L-1 for the H6/H7 starts, data and model, among paths that stay >= 2
    (with L = 16 almost no path reaches 1 inside the block, so the different endings of data and model do not
    enter through the selection).
    Returns Var(count)/(L/4) for data (with a CI that treats each distinct x_K0 as one cluster, since paths
    that share x_K0 share the whole future) and for the model run from the same starts."""
    tp = traj_pass(c)
    K0 = tp["K0"]
    x = c.n[tp["sel"]].copy()
    cnt = np.zeros(len(x), np.int64)
    alive = np.ones(len(x), bool)
    for k in range(1, K0 + L):
        x = np.where((x & 1) == 1, (3 * x + 1) >> 1, x >> 1)
        alive &= x >= 2
        if k == K0:
            xK = x.copy()
        if k >= K0:
            cnt += x & 1
    bl = np.repeat(np.arange(tp["B"]), tp["per"])[alive]
    cb = cnt[alive].astype(np.float64)
    bv = np.array([cb[bl == i].var() for i in range(tp["B"])])
    bse = bv.std(ddof=1) / np.sqrt(tp["B"])
    u, first, w = np.unique(xK[alive], return_index=True, return_counts=True)
    cu, w = cnt[alive][first].astype(np.float64), w.astype(np.float64)
    m = np.dot(w, cu) / w.sum()
    z = (cu - m) ** 2
    v = np.dot(w, z) / w.sum()
    se = max(np.sqrt(np.dot(w * w, (z - v) ** 2)) / w.sum(), bse)
    # the model from the same starts: first step odd, the same survival rule (ln x >= ln 2 up to step K0+L-1)
    Lx = c.ln[tp["sel"]] + (LN3 - LN2)
    mc = np.zeros(len(Lx), np.int64)
    ok = Lx >= LN2
    for k in range(1, K0 + L):
        up = c.rng.random(len(Lx)) < 0.5            # parity of x_k
        if k >= K0:
            mc += up
        if k < K0 + L - 1:
            Lx = Lx + np.where(up, LN3 - LN2, -LN2)
            ok &= Lx >= LN2
    mv = mc[ok].astype(np.float64)
    vs = np.array([mv[i::10].var() for i in range(10)])
    return dict(L=L, K0=K0, n=int(alive.sum()), nd=len(u), mn=int(ok.sum()), ratio=v / (L / 4), hw=1.96 * se / (L / 4),
                mratio=mv.var() / (L / 4), mhw=1.96 * vs.std(ddof=1) / np.sqrt(10) / (L / 4),
                mean=m, mmean=mv.mean())


def h7(c):
    say(f"\n== H7: parity memory along trajectories (T-iterates >= {THR:,}, odd starts)")
    tp = traj_pass(c)
    say("   prediction: every T-parity is a fresh fair coin, so P(odd) = 1/2 and P(odd | earlier parities) = 1/2.")
    say(f"   Cutting at {THR:,} depends only on earlier steps, so the pooled rates stay exactly 1/2 in the model.")
    say("   Exact part: the first k parities are a bijection of n mod 2^k (Terras), so early steps are fair by")
    say(f"   arithmetic alone; the real test is the late steps k >= {tp['K0']} (n < 2^{tp['K0'] - 3}).")
    P = tp["par"].astype(np.float64)              # (block, region, p_{k-2}, p_{k-1}, p_k)
    B = tp["B"]

    def stats(X):
        n_ = X.sum((-1, -2, -3))
        podd = X[..., 1].sum((-1, -2)) / n_
        l1, l2 = X.sum(-3), X.sum(-2)             # (p_{k-1}, p_k) and (p_{k-2}, p_k)
        r1, r2 = l1[..., 1] / l1.sum(-1), l2[..., 1] / l2.sum(-1)
        pat = X[..., 1] / X.sum(-1)
        return podd, r1[..., 1] - r1[..., 0], r2[..., 1] - r2[..., 0], pat, n_, l1

    out = {}
    for reg, name in ((0, f"early steps 2..{tp['KE']}"), (1, f"late steps >= {tp['K0']}")):
        A = P[:, reg]
        podd, d1, d2, pat, n_, l1 = stats(A.sum(0))
        bpodd, bd1, bd2, bpat, _, _ = stats(A)
        q = l1.sum(-1)
        r1 = l1[:, 1] / q
        cl = [np.sqrt(podd * (1 - podd) / n_), np.sqrt(r1[0] * (1 - r1[0]) / q[0] + r1[1] * (1 - r1[1]) / q[1])]
        hp = 1.96 * max(cl[0], bpodd.std(ddof=1) / np.sqrt(B))
        h1_ = 1.96 * max(cl[1], bd1.std(ddof=1) / np.sqrt(B))
        h2_ = 1.96 * max(cl[1], bd2.std(ddof=1) / np.sqrt(B))
        hpat = 1.96 * np.maximum(np.sqrt(pat * (1 - pat) / A.sum(0).sum(-1)), bpat.std(0, ddof=1) / np.sqrt(B))
        # noise floor: shuffling p_k across pairs makes the 2x2 table hypergeometric; draw it 3 times
        K1, N1, Nt = l1[:, 1].sum(), q[1], q.sum()
        fl = 0.0
        for _ in range(3):
            h = c.rng.hypergeometric(int(K1), int(Nt - K1), int(N1))
            fl = max(fl, abs(h / N1 - (K1 - h) / (Nt - N1)))
        say(f"   {name}: {int(n_):,} pairs; P(odd) = {podd:.5f} +- {hp:.5f}")
        say(f"      P(odd | prev odd) - P(odd | prev even) = {d1:+.5f} +- {h1_:.5f} (shuffled |.| <= {fl:.5f}); "
            f"lag 2: {d2:+.5f} +- {h2_:.5f}")
        say("      P(odd | previous two parities): " + ", ".join(
            f"{a}{b}: {pat[a, b]:.4f}+-{hpat[a, b]:.4f}" for a in (0, 1) for b in (0, 1)))
        out[reg] = (podd, hp, d1, h1_, d2, h2_, fl, pat, hpat)
    dec = tp["dec"]
    rng_txt = lambda i: f"[{THR * 10**i:.0e},{THR * 10**(i+1):.0e})" if i < 7 else f">={THR * 10**7:.0e}"
    say("      late steps by size of x (P(odd), trajectory-weighted): " + ", ".join(
        f"{rng_txt(i)}: {dec[i, 1] / dec[i].sum():.4f} (n={dec[i].sum():,})" for i in range(8) if dec[i].sum()))
    if tp["late"] is not None:
        # Late values are shared by many trajectories (merges), so blocks of starts are not independent there.
        # Under the model each distinct value's parity is a fresh coin, so a traffic-weighted mean of parities
        # has SE 0.5 * sqrt(sum w^2) / sum w (w = visits of the value): the shared-value CI below.
        u, w = tp["late"]
        w = w.astype(np.float64)
        p0 = u & 1
        u1 = np.where(p0 == 1, (3 * u + 1) >> 1, u >> 1)
        p1 = u1 & 1
        p2 = np.where(p1 == 1, (3 * u1 + 1) >> 1, u1 >> 1) & 1
        del u1
        ess = w.sum() ** 2 / np.dot(w, w)
        sel = [p0 == 0, p0 == 1]
        wsum = [w[m].sum() for m in sel]
        sed = 0.5 * np.sqrt(sum(np.dot(w[m], w[m]) / ws ** 2 for m, ws in zip(sel, wsum)))
        dw = lambda q: np.dot(w[sel[1]], q[sel[1]]) / wsum[1] - np.dot(w[sel[0]], q[sel[0]]) / wsum[0]
        du = lambda q: q[sel[1]].mean() - q[sel[0]].mean()
        sh = (1.96 * 0.5 / np.sqrt(ess), 1.96 * sed)
        say(f"      shared values: {len(u):,} distinct late values carry the {int(w.sum()):,} visits; effective number "
            f"of independent values {ess:,.0f}; shared-value CI: P(odd) +- {sh[0]:.5f}, lag-1/lag-2 +- {sh[1]:.5f}")
        say(f"      (weighted recomputation: P(odd) {np.dot(w, p0) / w.sum():.5f}, lag-1 {dw(p1):+.5f}, "
            f"lag-2 {dw(p2):+.5f})")
        say(f"      distinct values counted once: P(odd) {p0.mean():.5f} +- {1.96 * 0.5 / np.sqrt(len(u)):.5f}, "
            f"lag-1 {du(p1):+.5f}, lag-2 {du(p2):+.5f} (+- {1.96 / np.sqrt(len(u)):.5f})")
        podd, hp, d1, h1_, d2, h2_, fl, pat, hpat = out[1]
        out[1] = (podd, max(hp, sh[0]), d1, max(h1_, sh[1]), d2, max(h2_, sh[1]), fl, pat,
                  np.maximum(hpat, 2 * sh[0]))
    lb = late_block_var(c)
    say(f"   longer memory: odd steps among the {lb['L']} late steps {lb['K0']}..{lb['K0'] + lb['L'] - 1} (paths still >= 2: "
        f"{lb['n']:,} data, {lb['mn']:,} model; {lb['nd']:,} distinct x_{lb['K0']}; CI max(cluster, batch)): mean {lb['mean']:.3f} (model {lb['mmean']:.3f}); "
        f"Var/(L/4) = {lb['ratio']:.4f} +- {lb['hw']:.4f}, model {lb['mratio']:.4f} +- {lb['mhw']:.4f}")
    c.h7lb = lb
    podd, hp, d1, h1_, d2, h2_, fl, pat, hpat = out[1]
    okv = abs(lb["ratio"] - lb["mratio"]) <= lb["hw"] + lb["mhw"]
    ok = okv and abs(podd - 0.5) <= hp and abs(d1) <= h1_ and abs(d2) <= h2_ and bool(np.all(np.abs(pat - 0.5) <= hpat))
    row("H7 parity memory", "P(odd) = 1/2; lag-1, lag-2 differences 0; block Var ratio as model",
        f"late steps (CI incl. shared values): P(odd) {podd:.4f} +- {hp:.4f}; lag-1 {d1:+.4f} +- {h1_:.4f}; "
        f"lag-2 {d2:+.4f} +- {h2_:.4f}; Var ratio of {lb['L']}-step odd counts {lb['ratio']:.3f} +- {lb['hw']:.3f} "
        f"(model {lb['mratio']:.3f})",
        f"|lag-1| {fl:.4f}", LAB_MATCH if ok else LAB_DEV)


def e1(c):
    say("\n== E1 (exploratory): shape of size-adjusted sigma (odd n): skewness and excess kurtosis")
    a = c.ln.mean() + np.log(1.5)               # odd n: the first T-step is forced up, the walk starts at ln(3n/2)
    sk = 3 * np.sqrt(S2 / (AMU * a))
    ku = (15 * S2 / AMU - 2 * AMU) / a
    say("   prediction: all cumulants of a first-passage time grow like the start height a (Wald's martingale")
    say("   exp(theta S_k - k Lambda(theta))). With steps MU +- ln3/2 (third cumulant 0, fourth -2 S2^2):")
    say(f"   skewness = 3 sqrt(S2/(|MU| a)) = {sk:.3f}, excess kurtosis = (15 S2/|MU| - 2|MU|)/a = {ku:.3f} at")
    say(f"   a = mean ln(3n/2) = {a:.2f}. Given n, C-steps are a linear function of T-steps (2^H = n 3^O prod(1+1/3x)),")
    say("   so the same values hold for both. The model is also simulated from 400k of the same starts.")

    def shape(v):
        v = v - v.mean()
        m2 = np.dot(v, v) / len(v)
        v2 = v * v
        return np.dot(v2, v) / len(v) / m2 ** 1.5, np.dot(v2, v2) / len(v) / m2 ** 2 - 3

    pick = c.rng.choice(len(c.n), min(400_000, len(c.n)), replace=False)
    st, od, _ = simulate_walks(c.ln[pick], c.rng, first_odd=True)
    ymC, _ = residualize((st + od).astype(np.float64), c.ln[pick])
    ymT, _ = residualize(st.astype(np.float64), c.ln[pick])
    sim = {}
    for lab, ym in (("C", ymC), ("T", ymT)):
        sh = np.array(shape(ym))
        sub = np.array([shape(ym[i::10]) for i in range(10)])
        sim[lab] = (sh, 1.96 * sub.std(0, ddof=1) / np.sqrt(10))
    B = 50
    e = np.linspace(0, len(c.y), B + 1).astype(np.int64)
    gs = [shape(c.rng.standard_normal(len(c.y))) for _ in range(3)]
    gfl = np.abs(np.array(gs)).max(0)
    res = {}
    for lab, y in (("C", c.y), ("T", c.yT)):
        sh = np.array(shape(y))
        bl = np.array([shape(y[u:v]) for u, v in zip(e[:-1], e[1:])])
        cl = np.sqrt(np.array([6.0, 24.0]) / len(y))
        hw = 1.96 * np.maximum(cl, bl.std(0, ddof=1) / np.sqrt(B))
        ms, mh = sim[lab]
        res[lab] = (sh, hw, ms, mh)
        say(f"   {lab}-steps: skewness {sh[0]:.4f} +- {hw[0]:.4f} (model: formula {sk:.3f}, simulated {ms[0]:.3f} +- "
            f"{mh[0]:.3f}); excess kurtosis {sh[1]:.4f} +- {hw[1]:.4f} (formula {ku:.3f}, simulated {ms[1]:.3f} +- "
            f"{mh[1]:.3f})")
    qs = [0.001, 0.01, 0.1, 0.5, 0.9, 0.99, 0.999]
    qd = np.quantile(c.y, qs) / c.y.std()
    qm = np.quantile(ymC, qs) / ymC.std()
    say("   quantiles of size-adjusted C-steps in SD units (" + ", ".join(f"{q:g}" for q in qs) + "):")
    say("      data:  " + " ".join(f"{v:+.2f}" for v in qd) + f"   (SD {c.y.std():.1f})")
    say("      model: " + " ".join(f"{v:+.2f}" for v in qm) + f"   (SD {ymC.std():.1f})")
    say(f"   noise floor (Gaussian samples of the same size, 3 draws): |skew| <= {gfl[0]:.4f}, |ex. kurt| <= {gfl[1]:.4f}")
    # where does the shape differ? The same comparison for the time to first fall below THR (the final
    # stretch below THR, where every path runs through the same small numbers, is left out).
    tp = traj_pass(c)
    Ls = c.ln[tp["sel"]]
    td, _ = residualize(tp["tau"].astype(np.float64), Ls)
    st2, _, _ = simulate_walks(Ls, c.rng, first_odd=True, stop=np.log(THR))
    tm, _ = residualize(st2.astype(np.float64), Ls)
    shd, shm = np.array(shape(td)), np.array(shape(tm))
    blk = np.array([shape(v) for v in td.reshape(tp["B"], -1)])
    hwd = 1.96 * np.maximum(np.sqrt(np.array([6.0, 24.0]) / len(td)), blk.std(0, ddof=1) / np.sqrt(tp["B"]))
    hwm = 1.96 * np.sqrt(np.array([6.0, 24.0]) / len(tm)) * 2      # x2: rough allowance for non-normal moments
    say(f"   time to first fall below {THR:,} (T-steps, {len(td):,} starts of H6/H7): skewness data {shd[0]:.4f} +- "
        f"{hwd[0]:.4f}, model {shm[0]:.4f} +- {hwm[0]:.4f}; excess kurtosis data {shd[1]:.4f} +- {hwd[1]:.4f}, "
        f"model {shm[1]:.4f} +- {hwm[1]:.4f}; SD data {td.std():.2f}, model {tm.std():.2f}")
    c.e1tau = (shd, hwd, shm, hwm, td.std(), tm.std())
    sh, hw, ms, mh = res["C"]
    ok = abs(sh[0] - ms[0]) <= hw[0] + mh[0] and abs(sh[1] - ms[1]) <= hw[1] + mh[1]
    row("E1 skew / ex. kurtosis", f"{sk:.3f} / {ku:.3f} (formula); sim. {ms[0]:.3f} / {ms[1]:.3f}",
        f"{sh[0]:.3f} +- {hw[0]:.3f} / {sh[1]:.3f} +- {hw[1]:.3f}", f"{gfl[0]:.4f} / {gfl[1]:.4f}",
        (LAB_MATCH if ok else f"{LAB_DEV}: data/sim = {sh[0]/ms[0]:.3f} (skew), {sh[1]/ms[1]:.3f} (kurt)")
        + f"; time to fall below {THR:.0e}: skew {shd[0]:.3f} vs model {shm[0]:.3f}")


def e2(c):
    say("\n== E2 (exploratory): covariance of size-adjusted sigma at n and n+d (all n in the window)")
    say("   prediction (i.i.d. walk): n and n+d share their first v2(d) T-parities (Terras) and the next parity is")
    say(f"   opposite (bijection), later parities are independent: Cov(d) = (v2(d) - 1) x {VSTEP_C:.2f} C-steps^2.")
    say("   Exact merges T^j(n) = T^j(n+d) are outside the model and can only add positive covariance.")
    y = all_y(c)
    V = y.var()
    fl = 0.0
    for _ in range(3):
        p = c.rng.permutation(len(y))
        fl = max(fl, abs(np.dot(y, y[p]) / len(y)))
        del p
    B = 50
    ds = [1, 2, 3, 4, 5, 6, 7, 8, 12, 16, 32, 64, 256, 1 << 10, 1 << 12, 1 << 16, 1 << 20,
          3 << 16, (1 << 16) + 1, (1 << 20) + 1, 999_999]
    say(f"   Var = {V:.1f}; noise floor (y paired with shuffled y, 3 runs): |Cov| <= {fl:.2f}")
    say("          d   v2   model Cov     data Cov +- CI       data-model   corr")
    res = {}
    for d in ds:
        if d > len(y) // 10:
            continue
        a_, b_ = y[:-d], y[d:]
        prod = a_ * b_
        cov = prod.mean() - a_.mean() * b_.mean()
        e = np.linspace(0, len(prod), B + 1).astype(np.int64)
        bm = np.add.reduceat(prod, e[:-1]) / np.diff(e)
        hw = 1.96 * max(prod.std() / np.sqrt(len(prod)), bm.std(ddof=1) / np.sqrt(B))
        v2 = (d & -d).bit_length() - 1
        model = (v2 - 1) * VSTEP_C
        res[d] = (cov, hw, model)
        say(f"   {d:>8,}   {v2:>2}   {model:9.2f}   {cov:9.2f} +- {hw:5.2f}   {cov - model:+9.2f}   {cov / V:+.4f}")
        del prod, a_, b_
    off = lambda d: abs(res[d][0] - res[d][2]) > res[d][1]
    pw = max(d for d in res if d & (d - 1) == 0)
    p1 = max(d for d in res if d > 1 and (d - 1) & (d - 2) == 0)          # largest d = 2^k + 1
    od = max(d for d in res if d & 1 and d != p1)                          # a large odd d of no special form
    small = [d for d in res if d <= 1024]
    pk1 = [d for d in res if d > 2 and (d - 1) & (d - 2) == 0]           # all d = 2^k + 1
    big = [d for d in res if d >= 1 << 16 and d not in pk1]
    txt = lambda i: "; ".join(f"d={d:,}: {res[d][i]:.1f}" + (f" +- {res[d][1]:.1f}" if i == 0 else "")
                              for d in (1, pw, p1, od))
    above = all(res[d][0] > res[d][2] for d in small if off(d))
    say(f"   lags d <= 1,024 off the model: {sum(map(off, small))}/{len(small)} ({'all' if above else 'not all'} above it); "
        f"d >= 65,536 other than 2^k+1: {sum(map(off, big))}/{len(big)} off")
    row("E2 Cov(n, n+d)", f"(v2(d)-1) x {VSTEP_C:.1f}: " + txt(2), txt(0), f"|Cov| {fl:.2f}",
        f"small d: {LAB_EXACT} (merges), {sum(map(off, small))}/{len(small)} lags above model; "
        f"large d: {'matches' if not any(map(off, big)) else 'differs from'} the model; "
        "d=2^k+1: " + ", ".join(f"{d:,}: {res[d][0] - res[d][2]:+.0f}{'' if off(d) else ' (ok)'}" for d in pk1 if d > 64))


SECTIONS = ["h1", "h2", "h3", "h4", "h5", "h6", "h7", "h8", "h9", "e1", "e2"]


def main():
    N = int(float(sys.argv[1])) if len(sys.argv) > 1 else 10 ** 8
    secs = sys.argv[2].lower().split(",") if len(sys.argv) > 2 else SECTIONS
    assert all(s in SECTIONS for s in secs), secs
    rng = np.random.default_rng(20261221)
    say(f"Collatz correlation battery: N = {N:,}; sections {','.join(secs)}; numpy {np.__version__}")
    t0 = time.time()
    sig, odd, mx = tables(N)
    say(f"== Tables for n <= {N:,} built in {time.time() - t0:.0f} s")
    sanity(sig, odd, mx, N, rng)
    c = setup(N, sig, odd, mx, rng)
    for s in secs:
        t1 = time.time()
        globals()[s](c)
        say(f"   [{s}: {time.time() - t1:.0f} s]")
    say(f"\n== Summary (N = {N:,}; window [{c.lo:,}, {c.hi:,}); CI = 95%, max of classical and 50-block batch)")
    say("| test | prediction | measured (95% CI) | noise floor | verdict |")
    say("|---|---|---|---|---|")
    for h, pred, meas, floor, v in OUT:
        say(f"| {h} | {pred} | {meas} | {floor} | {v} |")
    import resource
    say(f"total time {time.time() - t0:.0f} s; peak memory {resource.getrusage(resource.RUSAGE_SELF).ru_maxrss / 1e6:.1f} GB")


if __name__ == "__main__":
    main()
