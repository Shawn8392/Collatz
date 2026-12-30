# liouville.py  (agent "frontier", 23 Dec 2026)  --  what can "Liouville" (shadowing + bit budget) arguments see?
# T(n) = n/2 or (3n+1)/2.  SHADOWING LEMMA (proved in frontier.md): if a positive integer m (not on a cycle) has a
# T-parity sequence that agrees with u^infinity for K >= |u| = p steps, where u has a odd steps and
# r = c_u/(2^p - 3^a) is the periodic point of u, then (2^p - 3^a) m - c_u is a NONZERO integer divisible by 2^K, so
#        K <= log2( max(2^p, 3^a) * m + 3^a * 2^(p-a) )        (using 0 <= c_u <= 3^a 2^(p-a)).
# "Liouville test" of an itinerary w from bit-size l0: with l_t = l0 + sum_{s<t} g(w_s) (g = log2(3/2) or -1), check
# this inequality at every time t for every period p <= P, with K = p + R_p(t), R_p(t) = length of the run of
# w[s] == w[s+p] starting at s = t.  A violation proves that NO integer of l0 bits has itinerary w.
# Experiments:
#  [1] sanity: real integer orbits never violate the test (it is a theorem);
#  [2] positive-entropy growing itineraries inside sub-shifts of YAH 4.14 / figure-eights, built from square-free
#      block sequences, pass the test for all t (so Liouville arguments cannot exclude them);
#  [3] Sturmian (zero-entropy, uncountable) growing itineraries: slow growth is excluded, fast growth is not.
import math, random, sys
import numpy as np

L3 = math.log2(3.0); G1 = math.log2(1.5)
SLACK = [(1e18, None, None, None)]     # (min of bound - K, t, p, K) over all tested repetitions

def liouville_test(w, l0, P, lt=None, skip=None):
    """w: np.int8 array of parities; returns list of violations (t, p, K, bound) (first few) and count."""
    T = len(w)
    if lt is None:
        g = np.where(w == 1, G1, -1.0)
        lt = l0 + np.concatenate(([0.0], np.cumsum(g)[:-1]))
    ones = np.concatenate(([0], np.cumsum(w)))
    viol = []; nviol = 0
    for p in range(1, min(P, T // 2) + 1):
        E = (w[:-p] == w[p:])                     # E[s] = (w[s] == w[s+p]), s < T-p
        n = len(E)
        tt = np.arange(n)
        nxt = np.minimum.accumulate(np.where(E, n, tt)[::-1])[::-1]   # next index >= t with E false (n if none)
        R = nxt - tt                              # run of matches starting at t (censored at the end of the data)
        censored = (nxt == n)
        t = tt[: n - p] if n - p > 0 else tt[:0]
        if len(t) == 0: break
        a = ones[t + p] - ones[t]
        K = p + R[t]
        A1 = np.maximum(p, a * L3) + lt[t]
        A2 = a * L3 + (p - a)
        bound = np.maximum(A1, A2) + np.log2(1.0 + 2.0 ** (-np.abs(A1 - A2)))
        bad = (K > bound + 1e-9) & ~censored[t]
        okm = ~censored[t] & (R[t] > 0)
        if okm.any():
            sl = (bound - K)[okm]; j = int(np.argmin(sl))
            if sl[j] < SLACK[0][0]: SLACK[0] = (float(sl[j]), int(t[okm][j]), p, int(K[okm][j]))
        if skip is not None: bad &= ~skip[t]
        if bad.any():
            idx = np.flatnonzero(bad)
            nviol += len(idx)
            for i in idx[:3]:
                if len(viol) < 6: viol.append((int(t[i]), p, int(K[i]), round(float(bound[i]), 1)))
    return nviol, viol

def T_orbit(n, steps):
    w, lt = [], []
    for _ in range(steps):
        if n <= 4: break
        lt.append(math.log2(n)); w.append(n & 1)
        n = (3 * n + 1) // 2 if n & 1 else n // 2
    return np.array(w, dtype=np.int8), np.array(lt)

def part1():
    random.seed(7)
    tot = 0; cases = 0
    tests = [random.getrandbits(400) | 1 for _ in range(30)] + [2 ** L - 1 for L in (100, 200, 300)] + \
            [2 ** (3 * m) * 7 - 5 for m in (40, 80)] + [2 ** (3 * m) * 3 - 7 for m in (50,)]
    for n in tests:
        w, lt = T_orbit(n, 3000)
        nv, v = liouville_test(w, None, 400, lt=lt)
        tot += nv; cases += 1
    print(f"[1] tightest case (bound - K, t, p, K) = {tuple(round(x, 2) if isinstance(x, float) else x for x in SLACK[0])}")
    print(f"[1] sanity on {cases} real orbits (random 400-bit, 2^L-1, 2^(3m)*7-5, 2^150*3-7), periods p <= 400: "
          f"violations = {tot}  (must be 0: the shadowing lemma is a theorem)")

def longest_repeat(w):
    """length of the longest factor occurring at two different positions of w (binary search + double hashing)."""
    T = len(w); x = w.astype(np.int64) + 1
    def hashes(Mod, B):
        H = np.zeros(T + 1, dtype=np.int64); h = 0
        for i in range(T):
            h = (h * B + int(x[i])) % Mod; H[i + 1] = h
        return H
    M1, M2, B1, B2 = 2147483647, 2147483629, 911382323, 972663749
    H1, H2 = hashes(M1, B1), hashes(M2, B2)
    def has_repeat(L):
        if L == 0: return True
        b1 = pow(B1, L, M1); b2 = pow(B2, L, M2)
        h1 = (H1[L:] - (H1[:-L] * b1) % M1) % M1; h2 = (H2[L:] - (H2[:-L] * b2) % M2) % M2
        key = h1 * 2147483648 + h2
        return len(np.unique(key)) < len(key)
    lo, hi = 0, T - 1
    while lo < hi:
        mid = (lo + hi + 1) // 2
        if has_repeat(mid): lo = mid
        else: hi = mid - 1
    return lo

def block_itinerary(rng, cword, dword, mvals, nblocks, probs=None):
    out = []
    ms = rng.choice(mvals, size=nblocks, p=probs)
    for m in ms:
        out.extend(cword * int(m)); out.extend(dword)
    return np.array(out, dtype=np.int8)

def part2():
    rng = np.random.default_rng(5)
    E, C = [1, 0, 1], [1, 0]
    c17 = [1, 1, 1, 1, 0, 1, 1, 1, 0, 0, 0]
    configs = [("YAH 4.14 H-shift, Bernoulli P(E)=0.8", None),
               ("4.14 sub-shift E^m C, m uniform 8..23", (E, C, np.arange(8, 24))),
               ("-5 figure-eight (101)^m 10000, m unif 21..40", (E, [1, 0, 0, 0, 0], np.arange(21, 41))),
               ("-17 figure-eight c17^m 100, m unif 16..31", (c17, [1, 0, 0], np.arange(16, 32)))]
    T = 200000
    for label, cfg in configs:
        if cfg is None:
            sym = rng.random(T // 2) < 0.8
            w = np.array([b for e in sym for b in (E if e else C)], dtype=np.int8)[:T]
        else:
            cw, dw, mv = cfg
            avg = (len(cw) * mv.mean() + len(dw))
            w = block_itinerary(rng, cw, dw, mv, int(T / avg) + 10)[:T]
        g = np.where(w == 1, G1, -1.0); walk = np.cumsum(g)
        lam = [longest_repeat(w[:n]) for n in (T // 8, T // 4, T // 2, T)]
        dd = min(0.0, float(walk.min()))
        l0 = int(math.ceil(lam[-1] + 1 - dd))
        nv_hi, _ = liouville_test(w[:60000], l0, 1200)
        nv_lo, v_lo = liouville_test(w[:60000], max(8, lam[-1] // 3), 1200)
        print(f"[2] {label:46s} growth={g.mean():+.4f} bits/step; longest repeat in first T/8,T/4,T/2,T={T}: {lam}; "
              f"min drawdown {dd:.1f}  =>  CERTIFICATE: passes every Liouville test for l0 >= {l0}. "
              f"Explicit test (t<6e4, p<=1200): l0={l0}: {nv_hi} violations; l0={max(8, lam[-1] // 3)}: {nv_lo} {v_lo[:1]}")

def sturmian(theta, rho, n):
    """lower mechanical word w_k = floor((k+1)theta + rho) - floor(k theta + rho)"""
    k = np.arange(n + 1)
    f = np.floor(k * theta + rho)
    return (f[1:] - f[:-1]).astype(np.int8)

def cf_value(pq):
    x = pq[-1]
    for a in reversed(pq[:-1]): x = a + 1.0 / x
    return x

def convergents(cf_tail, nterms):
    a = cf_tail + [1] * (nterms - len(cf_tail))
    q = [1, a[0]]                                  # theta = [0; a0, a1, ...]: q_0 = 1, q_1 = a0, q_{k+1} = a_k q_k + q_{k-1}
    for k in range(1, nterms):
        q.append(a[k] * q[-1] + q[-2])
    return q

def part3():
    rng = np.random.default_rng(11)
    phi = (1 + math.sqrt(5)) / 2
    T = 1000000
    for cf in ([1, 1, 1, 2], [1, 1, 1, 4], [1, 2], [1, 3], [1, 7], [1, 19]):
        th = 1.0 / cf_value(cf + [phi]); g = th * L3 - 1
        qs = sorted(set(q for q in convergents(cf, 40) if 2 <= q < T // 4))
        periods = sorted(set(qs + [qs[i] + qs[i - 1] for i in range(1, len(qs)) if qs[i] + qs[i - 1] < T // 4]))
        out = []
        for l0 in (64, 1024, 8192):
            tot = 0; tmax = -1; late = 0
            for trial in range(2):
                rho = rng.random()
                w = sturmian(th, rho, T)
                gg = np.where(w == 1, G1, -1.0)
                lt = l0 + np.concatenate(([0.0], np.cumsum(gg)[:-1]))
                ones = np.concatenate(([0], np.cumsum(w)))
                for p in periods:
                    E = (w[:-p] == w[p:]); n = len(E); tt = np.arange(n)
                    nxt = np.minimum.accumulate(np.where(E, n, tt)[::-1])[::-1]
                    t = tt[: n - p]; R = (nxt - tt)[t]; cens = (nxt[t] == n)
                    a = ones[t + p] - ones[t]; K = p + R
                    A1 = np.maximum(p, a * L3) + lt[t]; A2 = a * L3 + (p - a)
                    bound = np.maximum(A1, A2) + np.log2(1.0 + 2.0 ** (-np.abs(A1 - A2)))
                    bad = (K > bound + 1e-9) & ~cens
                    if bad.any():
                        idx = np.flatnonzero(bad); tot += len(idx)
                        tmax = max(tmax, int(t[idx[-1]])); late += int((t[idx] > T // 2).sum())
            out.append(f"l0={l0}: {tot} violations, last at t={tmax}, {late} with t>T/2")
        print(f"[3] Sturmian theta=[0;{','.join(map(str, cf))},1,1,..]={th:.5f}  g={g:+.4f}  (periods = convergent denominators q_n and q_n+q_(n-1); "
              f"2 random intercepts; T={T}): " + " | ".join(out))

if __name__ == "__main__":
    which = sys.argv[1] if len(sys.argv) > 1 else "123"
    if "1" in which: part1()
    if "2" in which: part2()
    if "3" in which: part3()
