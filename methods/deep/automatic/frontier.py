"""
frontier.py -- can Lemma B / Theorem A say anything about a positive-entropy avoidance set?  Test case YAH 4.14.

4.14 <=> no positive integer m has an infinite H-orbit; via n = 8m+1 the T-parity word is a concatenation of
C = '10' and E = '101' (baby_collatz.md).  Growth per T-step: C: log2(3)-2 per 2 steps, E: 2log2(3)-3 per 3 steps,
so gamma+ <= (2 log2 3 - 3)/3 = log2(9/8)/3 = 0.0566 and Theorem A gives, for any counterexample,
   c*(s) <= 0.0566,   rep(s) >= 18.65,   p(n) >= 17.65 n - O(log n)   (T-parity complexity).
Below: (1) i.i.d. C/E words with P(E) = p > p* = 0.709511 (growing, positive entropy H(p)/(2+p) bits/T-step):
the longest repetition in a prefix of length N grows like log N, so c* = 0 and Lemma B excludes NONE of them;
(2) Sturmian (balanced) C/E words with the same E-frequencies: excluded (c* >> gamma+).
(3) the same for full Collatz words (Bernoulli(f), f > log_3 2).
Run: python3 frontier.py > frontier.txt   (about 1 minute)
"""
import sys, os, math
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import numpy as np
from autolib import pairwise_analysis, sturmian, alpha_bits, bernoulli, LOG2_3

C, E = [1, 0], [1, 0, 1]
gC, gE = LOG2_3 - 2, 2 * LOG2_3 - 3
pstar = -gC / (gE - gC) * 1.0
pstar = math.log(4 / 3) / math.log(9 / 8) / (1 + math.log(4 / 3) / math.log(9 / 8))
print(f"YAH 4.14: p* = {pstar:.6f}; max growth gamma+ <= {gE/3:.6f} bits/T-step -> Theorem A: c* <= {gE/3:.4f}, "
      f"rep >= {1 + 3/gE:.2f}, p(n) >= {3/gE:.2f} n - O(log n)")

def H2(p):
    return 0.0 if p in (0, 1) else -(p * math.log2(p) + (1 - p) * math.log2(1 - p))

def expand(hword):
    out = []
    for h in hword:
        out.extend(E if h else C)
    return np.array(out, dtype=np.int8)

def report(name, s, N):
    """lambda*(N') = max_{t1<t2<N'} lambda(t1,t2).  Lemma B allows lambda <= max G + log2|n| + O(log t2); we call a
    word excluded at this N if lambda*(N) > gamma+ N + 10 log2 N (generous slack), i.e. if repetitions are linear."""
    s = np.asarray(s, dtype=np.int8)[:2 * N]
    LPF, MARG, WIT, G = pairwise_analysis(s, N)
    lo = N // 16
    tt = np.arange(lo, N)
    gplus = max(0.0, float((G[lo:N] / tt).max()))
    Ns = [Np for Np in (1024, 2048, 4096, 8192, 16384) if Np <= N]
    lam = {Np: int(LPF[:Np].max()) for Np in Ns}
    ex = lam[N] > gplus * N + 10 * math.log2(N)
    print(f"  {name:58s} gamma+={gplus:.4f}  lambda*(N): " + " ".join(f"{k}:{v}" for k, v in lam.items()) +
          f"  lambda*/log2N at N={N}: {lam[N]/math.log2(N):.1f}  -> {'EXCLUDED (linear repetitions)' if ex else 'not excluded (lambda* ~ log N)'}")

N = 16384
print(f"\n(1)-(2) YAH 4.14 words (T-parity), all pairs t1<t2<N, N up to {N}")
rng = np.random.default_rng(20261223)
for p in (0.72, 0.8, 0.9):
    hw = (rng.random(2 * N) < p).astype(np.int8)
    h = H2(p) / (2 + p)
    report(f"i.i.d. C/E, P(E)={p} (entropy {h:.3f} bits/T-step)", expand(hw), N)
for p in (0.72, 0.8, 0.9):
    # balanced (Sturmian) H-word, E-frequency p + 0.01*(golden ratio - 1): a generic irrational slope
    num, bits = alpha_bits(repr(p + 0.01 * (math.sqrt(5) - 1) / 2))
    hw = sturmian(num, bits, 2 * N)
    report(f"Sturmian C/E word, E-frequency {p}+ (entropy 0)", expand(hw), N)

print("\n(3) full Collatz words")
for f in (0.66, 0.75, 0.9):
    report(f"Bernoulli({f}) (entropy {H2(f):.3f} bits/step)", bernoulli(2 * N, f, int(1000 * f)), N)
for f in (0.66, 0.75, 0.9):
    num, bits = alpha_bits(repr(f + 0.01 * (math.sqrt(5) - 1) / 2))
    report(f"Sturmian slope {f}+ (entropy 0)", sturmian(num, bits, 2 * N), N)

print("\nSupremum of entropies of growing i.i.d. C/E measures (all untouched by Lemma B): "
      f"H(p*)/(2+p*) = {H2(pstar)/(2+pstar):.6f} = h+ of YAH 4.14; full Collatz: H(log_3 2) = {H2(math.log(2)/math.log(3)):.6f}")

# (4) sanity test on a map believed to have divergent orbits: 5x+1 (T5(x) = x/2 or (5x+1)/2), orbit of 7.
# Fact 1 holds for T5 (5 odd), so Lemma B reads v2(x_t1 - x_t2) = lambda(t1,t2) exactly; Theorem A only says
# c* <= gamma+ (<= log2(5/2)), which a random-looking divergent itinerary satisfies: no false 'proof' of convergence.
print("\n(4) sanity test: 5x+1, orbit of 7 (believed divergent)")
NS = 2 * 16384
u = 7
us, ps = [], []
for _ in range(NS):
    us.append(u)
    b = u & 1
    ps.append(b)
    u = (5 * u + 1) // 2 if b else u // 2
assert len(set(us)) == NS, "orbit repeated"
s5 = np.array(ps, dtype=np.int8)
f5 = s5[:16384].mean()
G5 = math.log2(5) * f5 - 1
LPF, MARG, WIT, G = pairwise_analysis(s5, 16384)
lam = {Np: int(LPF[:Np].max()) for Np in (1024, 4096, 16384)}
# exact check of v2(x_t1 - x_t2) = lambda on 2000 random pairs
rng2 = np.random.default_rng(1)
bad = 0
for _ in range(2000):
    t1, t2 = sorted(rng2.choice(16384, size=2, replace=False))
    l = 0
    while ps[t1 + l] == ps[t2 + l]:
        l += 1
    d = us[t1] - us[t2]
    if (d & -d).bit_length() - 1 != l:
        bad += 1
print(f"   frequency of odd steps {f5:.4f}, growth {G5:+.4f} bits/step (log2 of x_16384 = {us[16383].bit_length()}); "
      f"lambda*(N): " + " ".join(f"{k}:{v}" for k, v in lam.items()) +
      f";  v2(x_t1 - x_t2) != lambda on 2000 random pairs: {bad}  -> itinerary has c* = 0 <= gamma+, Theorem A is silent (as it must be)")
