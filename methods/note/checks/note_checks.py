"""Checks written for note.md (agent "writeup", 24 Dec 2026). Output: note_checks.txt.
(1) Thue-Morse: lambda(0, 3*2^k) = 2^(k+1) (E1 corollary).
(2) E3 identity: Q_t = x_t 2^t / 3^(a_t) is unchanged at even steps and multiplied by 2x/(2x-1) (x = x_{t+1}) at odd steps.
(3) YAH 4.14 window bound: words where every 1 is followed by 01 or 10 have at most (2L+4)/3 ones in any length-L window.
(4) Sturmian repetitions per scale q_n (E4 input): best of lambda(0,q)/q and lambda(t1,t1+q)/(t1+q) after the first
    disagreement pair, compared with x*(beta) = (sqrt(1+4 beta)-1)/2 >= 0.618 and with log2(3/2) = 0.585.
(5) Prop. 3.1: y = 2x-5 conjugates phi(x) = ceil(9x/8) on D = {0,7} mod 8 to aligned T-blocks {101,110}; reflection.
(6) Prop. 3.2: at sigma = 1/9 every sign word is realized (|delta_n| <= 1/9); 0 1^inf fails for sigma < 1/9.
"""
import math, random
from fractions import Fraction as Fr
L32 = math.log2(1.5)
def T(x): return x // 2 if x % 2 == 0 else (3 * x + 1) // 2
out = []
# (1)
tm = [bin(i).count("1") % 2 for i in range(1 << 17)]
ok = True
for k in range(0, 15):
    t2 = 3 * 2 ** k; lam = 0
    while tm[lam] == tm[t2 + lam]: lam += 1
    ok &= (lam == 2 ** (k + 1))
out.append("(1) Thue-Morse lambda(0,3*2^k) == 2^(k+1) for k = 0..14: %s" % ok)
# (2)
random.seed(11); bad = 0; steps = 0
for trial in range(20):
    n = random.getrandbits(200) | 1; x = n; a = 0; Q = Fr(n)
    for t in range(1500):
        odd = x % 2; x1 = T(x); a1 = a + odd
        Q1 = Fr(x1 * 2 ** (t + 1), 3 ** a1)
        pred = Q if not odd else Q * Fr(2 * x1, 2 * x1 - 1)
        bad += (Q1 != pred); steps += 1
        x, a, Q = x1, a1, Q1
        if x == 1: break
out.append("(2) E3 identity Q_{t+1} = Q_t or Q_t*2x/(2x-1): %d steps, %d mismatches" % (steps, bad))
# (3) DP over words with constraint: s_t = 1 => (s_{t+1}, s_{t+2}) in {01, 10}, for t <= L-3
worst = -1e9
for L in range(3, 61):
    best = {}  # state: last two letters -> max ones; constraint pending encoded by checking triples
    # brute DP on last two letters
    dp = {(a, b): a + b for a in (0, 1) for b in (0, 1)}
    for pos in range(2, L):
        nd = {}
        for (a, b), v in dp.items():
            for c in (0, 1):
                if a == 1 and (b, c) not in ((0, 1), (1, 0)): continue
                key = (b, c); nd[key] = max(nd.get(key, -1), v + c)
        dp = nd
    m = max(dp.values()); worst = max(worst, m - (2 * L + 4) / 3)
out.append("(3) 4.14 language: max over L=3..60 of (max ones in a length-L window) - (2L+4)/3 = %.3f (must be <= 0)" % worst)
# (4) Sturmian
def convergents(th, qmax):
    qs = [1]; a = []; x = th; p0, q0, p1, q1 = 0, 1, 1, 0
    for _ in range(60):
        ai = int(x); a.append(ai)
        p0, q0, p1, q1 = p1, q1, ai * p1 + p0, ai * q1 + q0
        if q1 > qmax: break
        if q1 >= 1: qs.append(q1)
        fr = x - ai
        if fr < 1e-12: break
        x = 1 / fr
    return sorted(set(qs))
random.seed(5); N = 1 << 16; rows = []; global_min = 9; pair_ok = True
slopes = [random.random() for _ in range(40)] + [(math.sqrt(5) - 1) / 2, (3 - math.sqrt(5)) / 2, math.sqrt(3) / 2,
          1 / math.sqrt(2), math.log(2, 3) + 1e-3, 0.97, 0.99]
for th in slopes:
    rho = random.random()
    s = [math.floor((k + 1) * th + rho) - math.floor(k * th + rho) for k in range(N)]
    qs = [q for q in convergents(th, N // 16) if q >= 8]
    for i, q in enumerate(qs[:-1]):
        qn1 = qs[i + 1]
        E = [k for k in range(N - q) if s[k] != s[k + q]]
        if len(E) < 3: continue
        # pairs structure: E splits into runs of length <= 2, gaps between runs >= qn1 - 2
        runs = []; start = E[0]; prev = E[0]
        for k in E[1:]:
            if k == prev + 1: prev = k; continue
            runs.append((start, prev)); start = k; prev = k
        runs.append((start, prev))
        if any(r[1] - r[0] > 1 for r in runs) or any(runs[j + 1][0] - runs[j][1] - 1 < qn1 - 2 for j in range(len(runs) - 1)):
            pair_ok = False
        k0 = E[0]; r1 = k0 / q
        t1 = runs[0][1] + 1; lam2 = runs[1][0] - t1; r2 = lam2 / (t1 + q)
        best = max(r1, r2); beta = qn1 / q; xs = (math.sqrt(1 + 4 * beta) - 1) / 2
        global_min = min(global_min, best)
        rows.append((best, xs, th, q))
rows.sort()
out.append("(4) Sturmian: %d (slope, scale) cases, pairs/gap structure holds: %s; min best ratio = %.4f (needs > log2(3/2) = %.4f);"
           " min (best - x*(beta)) = %.4f" % (len(rows), pair_ok, global_min, L32, min(r[0] - r[1] for r in rows)))
out.append("    5 smallest: " + "; ".join("ratio %.3f x* %.3f slope %.4f q %d" % r for r in rows[:5]))
# (5)
def phi(x): return -((-9 * x) // 8)  # ceil(9x/8)
bad5 = 0; cnt = 0
for x in range(-200000, 200000):
    inD = x % 8 in (0, 7); y = 2 * x - 5
    pre = []; z = y
    for _ in range(4): pre.append(z % 2); z = T(z)
    if inD != (pre in ([1, 1, 0, 1], [1, 0, 1, 1])): bad5 += 1
    if inD:
        cnt += 1
        if T(T(T(y))) != 2 * phi(x) - 5: bad5 += 1
        if phi(-1 - x) != -1 - phi(x) or (-1 - x) % 8 not in (0, 7): bad5 += 1
out.append("(5) conjugacy/reflection on |x| <= 2e5 (%d points of D): %d failures" % (cnt, bad5))
# (6)
random.seed(2); worst6 = 0; K = 400
for trial in range(200):
    s = [random.getrandbits(1) for _ in range(K + 200)]
    for n in range(K):
        f = sum(Fr(s[n + k] * 8 ** k, 9 ** (k + 1)) for k in range(60)) if n % 50 == 0 else None
        if f is None: continue
        d = (f - s[n]) / 8
        worst6 = max(worst6, float(abs(d) - Fr(1, 9)))
f1 = 1.0  # f_1 for 0 1^inf
out.append("(6) sigma=1/9: max(|delta_n| - 1/9) over sampled random words = %.2e (<= 0 up to series truncation);"
           " word 0 1^inf needs f_1 = %.1f <= 9 sigma, false for sigma < 1/9" % (worst6, f1))
print("\n".join(out))
