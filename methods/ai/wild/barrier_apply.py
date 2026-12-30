# barrier_apply.py (agent "wild") -- calibrate the barrier tester on known cases, then apply it to three lemmas
# proposed in earlier rounds (dynamics.md M3 step (i); arithmetic.md "two-base budget inequality" / dynamics.md M5;
# a Lopez-Stoll-type statement).  Output: barrier_apply.txt
import math, sys, time
import numpy as np
from barrier import *

rng = np.random.default_rng(2026)
T_SAMPLE = 200000; T_TEST = 60000; P_TEST = 1200
gfeat = lambda b, key: growth(b)

def model_family(label, G, g0=0.02, extra_feats=(), extra_cons=()):
    res = maxent(G, [gfeat] + list(extra_feats), [g0] + list(extra_cons))
    b = best_scc(res)
    if b is None:
        print(f"  {label}: no ergodic measure satisfies the constraints -> lemma + growth is INCONSISTENT"); return None
    if b["h_star"] < 1e-9:
        print(f"  {label}: h* = 0 -> constraints force ZERO entropy (frontier: zero-entropy methods apply)"); return None
    w = sample_word(b, T_SAMPLE, rng)
    l0, lam, dd, gm = certificate(w)
    nv_hi, _ = liouville_test(w[:T_TEST], l0, P_TEST)
    nv_lo, first = liouville_test(w[:T_TEST], max(8, l0 // 3), P_TEST)
    cx = complexity(w, [10, 20, 30, 40])
    dub = {m: (m - l0) / math.log2(1.5) for m in cx}
    okdub = all(cx[m] > dub[m] for m in cx)
    print(f"  {label}: h* = {b['h_star']:.4f} bits/step (E[g] = {b['expect'][0]:+.4f}); sampled T = {T_SAMPLE}: "
          f"growth {gm:+.4f}, longest repeat {lam}, drawdown {dd:.1f} -> passes every Liouville test for l0 >= {l0}; "
          f"explicit check (t < {T_TEST}, p <= {P_TEST}): {nv_hi} violations at l0 = {l0}, {nv_lo} at l0 = {max(8, l0 // 3)}; "
          f"Dubickas p(m) > (m - l0)/log2(1.5): {'passes' if okdub else 'FAILS'} (p(40) = {cx[40]})")
    return b, w, l0

def sturmian(theta, rho, n):
    k = np.arange(n + 1); f = np.floor(k * theta + rho)
    return (f[1:] - f[:-1]).astype(np.int8)

def W_eps(eps, l0, T):
    """zero-entropy words c^{m1} d c^{m2} d ..., c = 101 (the -5 cycle), d = 10000; each c-run uses (1-eps) of the
    current bit budget (deep/frontier.md 4(d))."""
    c = [1, 0, 1]; d = [1, 0, 0, 0, 0]; out = []; l = float(l0)
    while len(out) < T:
        m = max(1, int((1 - eps) * l / 3))
        out.extend(c * m); out.extend(d)
        l += m * (2 * G1 - 1) + (G1 - 4)
    return np.array(out[:T], dtype=np.int8)

if __name__ == "__main__":
    t0 = time.time()
    print("=== CALIBRATION 1: known zero-entropy cases")
    for lab, R in [("avoid 2 mod 8 [proved, YAH Thm 4.10]", [2]), ("avoid 3 mod 8 [proved]", [3]),
                   ("avoid 4 mod 8 [proved]", [4]), ("avoid {1,5} mod 8 [proved]", [1, 5])]:
        model_family(lab, debruijn(3, residue_forbidden(R, 3)))
    print("  Sturmian words, slope theta in (log3 2, 0.8412) [proved excluded, frontier.md 4(c)]:")
    for theta in (math.log(2) / math.log(3) + 0.03 * (math.sqrt(5) - 1) / 2, 0.72 + 0.01 * math.sqrt(2), 0.80 + 0.01 * math.sqrt(3)):
        w = sturmian(theta, 0.123, 120000)
        g = np.where(w == 1, G1, -1.0).mean()
        cert = [certificate(w[:T])[1] for T in (15000, 30000, 60000, 120000)]
        res = []
        for l0 in (100, 300, 1000):
            nv, first = liouville_test(w[:60000], l0, 3000)
            res.append(f"l0={l0}: {nv} violations (first {first})")
        print(f"    theta={theta:.5f}: growth {g:+.4f}/step; longest repeat at T = 15k,30k,60k,120k: {cert} (linear in T: "
              f"no finite l0 certificate); explicit test (t < 6e4, p <= 3000): " + "; ".join(res))
    print("=== CALIBRATION 2: positive-entropy test problems (expected: BARRIER, frontier.md 4(b))")
    fams = {}
    for lab, G in [("full Collatz", debruijn(3)),
                   ("YAH 4.14 avoid {5,7} mod 8", debruijn(3, residue_forbidden([5, 7], 3))),
                   ("test (a) avoid {4,7,13} mod 16", debruijn(4, residue_forbidden([4, 7, 13], 4))),
                   ("test (b) blocks {101,100}", blocks_graph([(1, 0, 1), (1, 0, 0)]))]:
        fams[lab] = model_family(lab, G, g0=0.01)

    print("=== LEMMA 1 (dynamics.md M3 step (i), 'positivity step'): a divergent orbit cannot shadow zero-entropy")
    print("    growing patterns most of the time.  Claimed route: shadowing + bit budget.  Tester: search zero-entropy")
    print("    growing words W_eps (c = 101 runs using (1-eps) of the budget) that pass the method's own test.")
    for eps in (0.3, 0.45, 0.55, 0.7):
        w = W_eps(eps, 2000, 60000)
        nv, first = liouville_test(w, 2000, 2600)
        frac_c = 1 - 5 * np.sum(np.convolve(w, [1, 1, 1, 1, 1], 'valid') == 1) / len(w)
        print(f"    eps={eps}: growth {np.where(w == 1, G1, -1.0).mean():+.4f}/step, entropy 0, "
              f"Liouville violations (l0 = 2000, p <= 2600): {nv}  -> {'PASSES (lemma not provable this way)' if nv == 0 else 'excluded'}")

    print("=== LEMMA 2 (arithmetic.md 'two-base budget inequality'; dynamics.md M5 entropy-decrement inequality):")
    print("    the 3-adic past (last j odd-step gaps) should force descents in the next ceil(j log2 3) parity bits.")
    print("    Tester: genuine integer orbit segments that follow positive-entropy growing words (n = r_w < 2^K);")
    print("    plug-in mutual information past -> future, against a shuffled baseline.")
    def r_w(word):
        """the unique n in [0, 2^K) whose first K parities are `word` (forward construction)."""
        r, s, a, k = 0, 0, 0, 0     # n = r + 2^k t  ->  T^k(n) = s + 3^a t
        for b in word:
            bt = (b - s) & 1        # need parity of s + 3^a t = b  -> t = bt mod 2
            r += bt << k; s += bt * 3 ** a
            # now n = r + 2^(k+1) t', T^k n = s + 2*3^a t'
            if b: s = (3 * s + 1) // 2; a += 1
            else: s = s // 2
            k += 1
        return r
    def mi(xs, ys):
        from collections import Counter
        n = len(xs); cx = Counter(xs); cy = Counter(ys); cxy = Counter(zip(xs, ys))
        return sum(c / n * math.log2(c * n / (cx[x] * cy[y])) for (x, y), c in cxy.items())
    def gap_features(w, j, cap=4):
        """at each time t right after an odd step: past = last j gaps between odd steps (capped), future = next
        ceil(j log2 3) bits."""
        F = int(math.ceil(j * L3)); odd = np.flatnonzero(w == 1)
        xs, ys = [], []
        for i in range(j, len(odd)):
            t = odd[i] + 1
            if t + F > len(w): break
            gaps = tuple(min(cap, int(odd[i - q] - odd[i - q - 1])) for q in range(j))
            xs.append(gaps); ys.append(tuple(int(b) for b in w[t:t + F]))
        return xs, ys
    K = 30000
    sources = []
    b = fams["full Collatz"][0]; wmod = sample_word(b, K, rng)
    n = r_w(list(map(int, wmod)))
    # verify the integer really follows the word, and record its own orbit word (identical by construction)
    x = n; wint = []
    for _ in range(K):
        wint.append(x & 1); x = (3 * x + 1) // 2 if x & 1 else x // 2
    wint = np.array(wint, dtype=np.int8)
    print(f"    integer n = r_w has {n.bit_length()} bits; its orbit follows the model word for {K} steps: "
          f"{bool(np.all(wint == wmod))}; end value has {x.bit_length()} bits (growth {np.where(wint == 1, G1, -1.0).mean():+.4f}/step)")
    sources.append(("integer segment, full-Collatz h+ measure", wint))
    for lab in ("test (a) avoid {4,7,13} mod 16", "test (b) blocks {101,100}"):
        b = fams[lab][0]; wm = sample_word(b, K, rng); nn = r_w(list(map(int, wm)))
        sources.append((f"integer segment, {lab}", wm))
    # real integers: random 4000-bit n (descending phase) and record-delay starting values
    import random
    random.seed(11)
    wr = []
    for _ in range(6):
        x = random.getrandbits(4000) | (1 << 3999)
        while x > 1 << 64:
            wr.append(x & 1); x = (3 * x + 1) // 2 if x & 1 else x // 2
    sources.append(("random 4000-bit orbits, descending phase", np.array(wr, dtype=np.int8)))
    wd = []
    for x in (63728127, 670617279, 9780657630, 75128138247, 989345275647, 7887663552367, 80867137596217) + tuple(random.getrandbits(48) | 1 for _ in range(400)):
        while x != 1:
            wd.append(x & 1); x = (3 * x + 1) // 2 if x & 1 else x // 2
    sources.append(("7 record-delay orbits + 400 random 48-bit orbits", np.array(wd, dtype=np.int8)))
    nulls = {}
    for lab in ("full Collatz", "test (a) avoid {4,7,13} mod 16", "test (b) blocks {101,100}"):
        nulls[lab] = sample_word(fams[lab][0], K, rng)        # an independent 2-adic model word, same measure
    def row_for(w, js=(1, 2, 3)):
        out = []
        for j in js:
            xs, ys = gap_features(w, j, cap=3)
            out.append((j, mi(xs, ys), len(xs)))
        return out
    for lab, w in sources:
        key = next((k for k in nulls if k in lab), None)
        r = row_for(w)
        if key is not None:
            rn = row_for(nulls[key])
            txt = "; ".join(f"j={j}: MI {v:.4f} vs independent model word {vn:.4f}" for (j, v, n), (_, vn, _) in zip(r, rn))
        else:
            ys_rows = []
            for j, v, n in r:
                xs, ys = gap_features(w, j, cap=3); sh = []
                for rep in range(5):
                    ys2 = list(ys); random.shuffle(ys2); sh.append(mi(xs, ys2))
                ys_rows.append(f"j={j}: MI {v:.4f} vs shuffled {np.mean(sh):.4f}+-{np.std(sh):.4f} (n={n})")
            txt = "; ".join(ys_rows)
        print(f"    {lab:52s} {txt}")
    print("=== LEMMA 3 (statement-level B1 check; e.g. a Lopez-Stoll-type claim 'odd density > log3 2 forces an")
    print("    aperiodic 2-adic value'): run the statement on the rational periodic points of growing cycles.")
    import itertools as it
    found = []
    for p in range(1, 12):
        for u in it.product((0, 1), repeat=p):
            a = sum(u)
            if 3 ** a <= 2 ** p: continue
            if any(u == u[i:] + u[:i] for i in range(1, p)) and len(set(u[i:] + u[:i] for i in range(p))) < p: continue
            c = 0; acc = 0
            for jj, bit in enumerate(u):
                if bit: acc += 1; c += 3 ** (a - acc) * 2 ** jj
            D = 2 ** p - 3 ** a
            if c % D == 0: found.append((u, c // D, a / p))
    ints = sorted({(max(r for (uu, r, _) in found if set(uu[i:] + uu[:i] for i in range(len(uu))) == set(u[i:] + u[:i] for i in range(len(u)))),
                    round(dens, 3)) for (u, r, dens) in found})
    print(f"    growing periodic words (3^a > 2^p, p <= 11) whose periodic point is an INTEGER: {ints}")
    print(f"    -> every growing cycle word has odd density > log3 2 = {math.log(2)/math.log(3):.4f} and a periodic 2-adic")
    print(f"       value (a negative rational; integers -1, -5, -17 among them). Any proof of such a claim that does not")
    print(f"       use positivity is refuted; the tester points the reader at the step where positivity must enter.")
    print(f"time {time.time() - t0:.1f}s")
