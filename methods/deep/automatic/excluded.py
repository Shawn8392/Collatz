"""
excluded.py -- which low-complexity sequences does the elementary Lemma B exclude?
(rewritten on resumption, 23 Dec 2026: the first version hung forever in random_uniform_morphism for
 64/256 letters -- a random 2-out digraph on that many vertices is essentially never strongly connected --
 and would then have crashed for lack of distinct blocks.)

For a parity sequence s, Lemma B (automatic.md) says: if Phi(s) is a rational with odd denominator and s
is not eventually periodic, then for all t1 < t2:  lambda(t1,t2) <= max(G(t1),G(t2)) + C_x log(t2) + C'_x.
Quantities printed for each test word s (prefix length LEN = 2N, all pairs t1 < t2 < N):
  f      = frequency of 1s,  gamma = f*log2(3) - 1  (growth rate; gamma <= 0 => excluded by frequency alone,
           since liminf a_t/t >= log_3 2 for any non-periodic rational orbit)
  cstar  = max_{N/16 <= t2 < N} max_{t1<t2} lambda(t1,t2)/t2     (estimate of the repetition rate c*(s))
  gplus  = max_{t >= N/16} G(t)/t                                  (estimate of gamma+ = limsup G(t)/t)
  M(N')  = max_{t1<t2<N'} [lambda - max(G(t1),G(t2))] - (1/3) log2(e N')   for N' = 512 ... 8192
Lemma B excludes s iff M(N') -> infinity faster than C log N' (for self-similar words: iff c* > gamma+).
Run: python3 excluded.py > excluded.txt     (about 2-4 minutes)
"""
import sys, os, time, math
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import numpy as np
from autolib import (sturmian, alpha_bits, irr, thue_morse, period_doubling, rudin_shapiro, fixed_point,
                     code, primitive_uniform_morphism, constant_weight_blocks, pairwise_analysis,
                     r_from_LPF, p_from_LPF, bernoulli, LOG2_3)

N = 8192
LEN = 2 * N

seqs = []
for nm in ('golden', '(sqrt5+1)/5', '1/sqrt2', 'pi/4', 'sqrt3/2', 'sqrt2-1/2'):
    num, bits = alpha_bits(irr(nm))
    seqs.append((f"Sturmian slope {nm} = {float(irr(nm)):.4f}, intercept 0", sturmian(num, bits, LEN)))
num, bits = alpha_bits(irr('pi/4'))
rho = int(0.3141592653589793 * (1 << bits))
seqs.append(("Sturmian slope pi/4, intercept 0.3142", sturmian(num, bits, LEN, rho_num=rho)))

tm = thue_morse(LEN)
seqs.append(("Thue-Morse itself (f=1/2)", tm))
B8 = {0: [1, 1, 1, 0, 1, 1, 1, 1], 1: [1, 1, 1, 1, 1, 0, 1, 1]}
seqs.append(("TM coded 0->11101111, 1->11111011 (const weight 7/8)", code(list(tm[:LEN // 8 + 1]), B8)[:LEN]))
B4 = {0: [1, 1, 1, 1], 1: [1, 1, 0, 1]}
seqs.append(("TM coded 0->1111, 1->1101 (weights 4,3)", code(list(tm[:LEN // 4 + 1]), B4)[:LEN]))
B2 = {0: [1, 1], 1: [1, 0]}
seqs.append(("TM coded 0->11, 1->10 (f=3/4)", code(list(tm[:LEN // 2 + 1]), B2)[:LEN]))
pd = period_doubling(LEN)
seqs.append(("period-doubling coded by the same 8-blocks", code(list(pd[:LEN // 8 + 1]), B8)[:LEN]))
rs = rudin_shapiro(LEN)
seqs.append(("Rudin-Shapiro coded by the same 8-blocks", code(list(rs[:LEN // 8 + 1]), B8)[:LEN]))

# primitive k-uniform morphisms on A letters, coded by distinct constant-weight blocks (length L, weight c)
for (A, k, L, c, seed) in [(4, 2, 8, 7, 11), (16, 2, 8, 6, 1), (64, 2, 12, 10, 2), (64, 4, 12, 10, 3),
                           (256, 2, 16, 13, 4)]:
    assert math.comb(L, L - c) >= A
    sigma = primitive_uniform_morphism(A, k, seed)
    x = fixed_point(sigma, 0, LEN // L + 2)
    blocks = constant_weight_blocks(L, c, A, seed + 7)
    beta = {a: blocks[a] for a in range(A)}
    s = code(x, beta)[:LEN]
    seqs.append((f"primitive {k}-uniform morphism, {A} letters, distinct {L}-blocks of weight {c}", s))

# Arnoux-Rauzy (episturmian) example: Tribonacci word 0->01, 1->02, 2->0 (complexity 2n+1 > 1.71n, so the
# complexity criterion is silent; the repetition criterion decides), coded by distinct 4-blocks of weight 3
trib = fixed_point({0: [0, 1], 1: [0, 2], 2: [0]}, 0, LEN // 4 + 2)
B43 = {0: [1, 1, 1, 0], 1: [1, 1, 0, 1], 2: [1, 0, 1, 1]}
seqs.append(("Tribonacci (Arnoux-Rauzy) coded by distinct 4-blocks of weight 3", code(trib, B43)[:LEN]))
seqs.append(("control: Bernoulli(0.75) random word (positive entropy)", bernoulli(LEN, 0.75, 5)))

print(f"Lemma B test, N={N} (all pairs t1<t2<N, lambda computed in a prefix of length {LEN})")
summary = []
for name, s in seqs:
    t0 = time.time()
    s = np.asarray(s, dtype=np.int8)
    f = float(s.mean())
    gam = f * LOG2_3 - 1
    LPF, MARG, WIT, G = pairwise_analysis(s, N)
    lo = N // 16
    tt = np.arange(lo, N)
    cstar = float((LPF[lo:N] / tt).max())
    gplus = float((G[lo:N] / tt).max())
    cols = []
    for Np in (512, 1024, 2048, 4096, 8192):
        cols.append(MARG[:Np].max() - math.log2(math.e * Np) / 3)
    j = int(MARG.argmax())
    rr = r_from_LPF(LPF, N // 4)
    tail = [rr[n] / n for n in range(N // 64, N // 4) if rr[n] is not None]
    rep_est = min(tail) if tail else float('nan')
    pn = {n: p_from_LPF(LPF, n) / n for n in (25, 50, 100, 200)}
    grow = cols[-1] - cols[1]
    # primary criterion: repetition rate vs growth rate (Theorem A: excluded iff c* > gamma+ for
    # self-similar words); secondary evidence: linear growth of the margin (can be hidden when the
    # largest repetition is truncated by the finite prefix, e.g. slope pi/4 with partial quotient 72).
    if gam <= 0:
        verdict = "EXCLUDED (frequency of 1s < log_3 2: no growth possible)"
    elif cstar > gplus + 0.02 and (grow > 50 or cols[-1] > 200):
        verdict = "EXCLUDED by Lemma B (c* > gamma+, margin large/growing)"
    elif cstar < gplus - 0.02 and grow < 5:
        verdict = "NOT excluded by Lemma B (c* < gamma+, margin bounded)"
    else:
        verdict = "unclear at this N"
    print(f"\n* {name}")
    print(f"   f = {f:.4f}, gamma = {gam:+.4f}, gamma+ est = {gplus:+.4f}, c* est = {cstar:.4f}, "
          f"rep est = {rep_est:.3f} (Lemma B needs rep < 1+1/gamma+ = {(1 + 1/gplus) if gplus > 0 else float('inf'):.3f})")
    print("   margins M(N')-(1/3)log2(eN'):" + "  ".join(f"{v:8.1f}" for v in cols) +
          f"   witness (t1,t2)=({int(WIT[j])},{j})")
    print("   p(n)/n (factors starting before 8192): " + ", ".join(f"n={n}: {v:.2f}" for n, v in pn.items()))
    print(f"   -> {verdict}   [{time.time()-t0:.1f}s]")
    summary.append((name, gam, gplus, cstar, rep_est, grow, verdict))
    sys.stdout.flush()

print("\nSUMMARY  (gamma, gamma+ est, c* est, rep est, margin growth 1024->8192, verdict)")
for (name, gam, gplus, cstar, rep_est, grow, verdict) in summary:
    print(f"  {name[:66]:66s} g={gam:+.3f} g+={gplus:+.3f} c*={cstar:.3f} rep={rep_est:6.2f} dM={grow:8.1f}  "
          f"{verdict.split('(')[0].strip()}")
