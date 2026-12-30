# Deep dive: the entropy frontier, and divergence as a pointwise shrinking-target problem (dynamics M2 + M3)

*Agent "frontier", 24 Dec 2026. Scripts and outputs are in /mnt/project-files/collatz/methods/deep/frontier/; each `x.py` writes `x.txt`.*

*Status tags: **[P]** proved here (a proof or a complete sketch); **[N]** checked numerically; **[H]** heuristic. Source tags: [ref] refereed, [pre] preprint, [mem] from memory, not re-checked.*

## Verdict
**PARTIAL.**

The hypothesis survives every census item. That includes Farkas's variant: its growing set is countable, so its ergodic h+ = 0 [P]. The proved sharp constants (FLP 1/3, Dubickas 0.238, Lu–Zheng 11/27) sit exactly at the threshold where the entropy of the avoidance shift becomes positive [N].

Shadowing plus bit budget proves a weaker theorem. It settles every finite-type statement with h+ = 0, and it gives an uncountable zero-entropy exclusion: no positive integer has a Sturmian parity sequence of slope θ < 0.8412 [P]. It provably cannot settle any statement with h+ > 0, down to h+ = 0.0034. It also cannot prove M3's positivity step [P/N].

## Precise formulation
**Setup.**
- T(n) = n/2 or (3n+1)/2. Parity itineraries give the 2-adic conjugacy Z₂ ≅ {0,1}^N.
- Step weights: g(1) = log₂(3/2), g(0) = −1.
- Bit budget: ℓ_t = ℓ₀ + Σ_{s<t} g(w_s). This equals log₂T^t(m) up to the +1 corrections, which are below 2^{1−min ℓ}.

**h+ (corrected definition).** For the shift X of itineraries allowed by a statement:

> h+(X) = sup{h(μ) : μ **ergodic** on X, ∫g dμ ≥ 0}.

For a shift of finite type (SFT) this equals the maximum over strongly connected components (SCCs) of min_{t≥0} P_SCC(tg), which is what hplus.py computes. The Lagrangian value min_t P_X(tg) can be strictly larger when X lacks specification (see Farkas, §2).

**Statements.** S(X) says: no positive integer has its T-parity sequence in X. YAH's residue statements ("the trajectory avoids R mod 2^k") are S(X) for an SFT X.

**Method E.**
- E1: finite-state descent on the DAG of SCCs.
- E2: the shadowing lemma below.
- E3: the bit budget.
- *Liouville test:* apply E2 at every pair (t, p). A violation proves that no integer m ≤ 2^{ℓ₀} has itinerary w.

**Shadowing lemma [P].** Let u be a word with |u| = p and a odd steps. If a positive integer m ≠ r_u follows u^∞ for K steps, then

> 2^K ≤ max(2^p, 3^a)·m + 3^a·2^{p−a}.

Equivalently, LCP(t, t+p) ≤ 1 + max((a·log₂3 − p)⁺ + ℓ_t, 0.585a).

*Proof.* T^p(x) = (3^a x + c_u)/2^p with 0 ≤ c_u ≤ 3^a 2^{p−a}, and r_u = c_u/(2^p − 3^a) has itinerary u^∞. Following u^∞ for K steps means m ≡ r_u (mod 2^K). So 2^K divides the nonzero integer (2^p − 3^a)m − c_u. ∎

On 36 real orbits with periods p ≤ 400 there were 0 violations; the tightest slack was 0.63 bits (liouville.py [1]) [N].

## What was proved / checked

### 1. Census (census_fracparts.py, hplus.py, farkas*.py)
Entropy is that of the avoidance shift on the q-adic side, in bits/step.

| Statement | Kind | Avoidance entropy | Status |
|---|---|---|---|
| FLP 1995: {ξ(3/2)^n} not inside an interval of length < 1/3 | pointwise | 0 at length 1/3 (≤ 15 words); 0.197 at 1/3+0.001, 0.47 at 1/3+0.1 | proved |
| Dubickas 2006 [mem: exact form]: limsup‖ξ(3/2)^n‖ ≥ c* = 0.238118 | pointwise | polynomial counts below c*; ≈ 0.075 at c* + 10⁻⁹ | proved |
| Lu–Zheng 2026, ξ(−3/2)^n, length < 11/27 | pointwise | linear counts at 0.400 and 0.407; 0.32 at 0.42 | proved [pre] |
| Bugeaud–Dubickas: base b, length 1/b only if Sturmian | pointwise | 0 | proved |
| Senge–Straus, Stewart, Radcliffe, Dimitrov–Howe (few nonzero digits) | pointwise | 0 (L^K words) | proved |
| YAH Thms 4.9–4.10 | pointwise | h+ = 0, or no growing SCC | proved |
| Farkas 2005 | pointwise | ergodic h+ = 0 (§2) | proved |
| AFS 2008: z with {z(3/2)^n} ∈ [0,1/3)∪[2/3,1) | **existence** | 1.000 | proved (countably many z) |
| Narkiewicz, Lagarias: 2^n omitting ternary digit 2 | **counting** | dim E^(1) = log₃2 = 0.631 | bounds only |
| Mahler Z-numbers | pointwise | 0.585 = log₂(3/2) exact; 0.694 for Mahler's "avoid 11" relaxation | open |
| Erdős, ternary digits of 2^n | pointwise | > 0 | open |
| YAH 4.14 / 4.13 / 4.11 / 4.12 / full Collatz | pointwise | 0.321 / 0.359 / 0.703 / 0.694 / 0.950 | open |

**Findings.**
1. **[N] The sharp constants are entropy thresholds.** For FLP, Dubickas and Lu–Zheng, each sharp constant is exactly where the entropy turns positive. Example: at c* ± 10⁻⁹, the 16-step growth rates fall 0.12 → 0.029 just below c* and level off at 0.075 just above. Per Lu–Zheng [pre], the proofs use only a non-periodicity lemma (Dubickas–Novikas) plus Morse–Hedlund. Their extremal words are Sturmian or Thue–Morse, so these are zero-entropy theorems *by technique*.
2. **[N] Correction to the brief.** Mahler's exact Z-shift has entropy log₂(3/2), not 0.694. The golden-mean value 0.694 belongs to a relaxation: the word 10101 avoids 11 but forces f₀ ≥ 0.547 > 1/2.
3. **Where positive entropy appears.** Only in existence results (AFS, via a tree argument) and counting results (Lagarias; Tao-type). It never appears in a pointwise result.

### 2. Farkas's variant (farkas.py, farkas2.py)
The map F on N (YAH §4.2):
- A: (n−1)/3 if n ≡ 1 (mod 3);
- H: n/2 if n ≡ 0, 2 (mod 6);
- B: (3n+1)/2 if n ≡ 3, 5 (mod 6).

**Run-cancellation lemma [P].** Let n be odd with n ≢ 1 (mod 3), and write n+1 = 2^k·m with m odd. Then n's itinerary begins B^k H A^K, with K = k + v₃(m). The block ends at (3^{−v₃(m)}m − 1)/2 < (n+1)/2^{k+1}.

*Proof.* B^j(n) + 1 = (3/2)^j(n+1). After a B, the value is ≡ 2 (mod 3). And A(x) + 1/2 = (x + 1/2)/3. ∎

[N] There were 0 violations in 331,261 integer blocks and 34,712 rational blocks.

**Consequence [P].** Each block has weight ≤ −½·(its length). So every ergodic μ ≠ δ(B^∞) has ∫g ≤ −1/2, and the **ergodic h+ = 0**. The growing itineraries are exactly those that are eventually B^∞ (the point −1), which is a countable set.

**But the Lagrangian value is positive.**
- min_t P(tg) lies in [0.2026, 0.3825].
- The lower bound comes from an explicit non-ergodic mixture of δ(B^∞) with Bernoulli(0.594) on {A, HA}.
- The window-SFT approximations give 0.729, 0.585, 0.505, 0.455, 0.421, 0.398, 0.383 for w = 4, 6, …, 16 [N].
- The windows cannot see that a B-run forces at least as many A-steps; they contain the growing cycles B^{4w−1}HA^{w/2−1}.

**Moral.** Compute h+ with ergodic measures. A finite-window estimate of a non-SFT variant can fake a "positive-entropy proved theorem".

**Not a template.** Farkas's A-branch *reads* the 3-adic digits that the B-run *wrote*. T never reads 3-adic information.

### 3. Ladder (ladder.py, ladder_mod16.py) [N]
**Residue statements are quantised.**
- All 65,535 statements "avoid R mod 16": 47,616 have no growing SCC, 16,789 have h+ = 0, and 1,130 have h+ > 0.
- The smallest positive values are **0.1436**, 0.1566 and 0.2074. The value 0.1436 occurs for 12 sets, e.g. {4,7,13}, which grow only via the −5 cycle.
- No residue statement has 0 < h+ < 0.1. For mod 32 with |R| ≤ 3 the minimum is 0.1566.

**Block families go continuously to 0.**

| Family | h+ range |
|---|---|
| YAH-4.14 sub-shifts (101)^{m≥M}(10) | 0.256 (M = 1) → 0.036 (M = 34) |
| −5 figure-eights X_j = {101, 10^j}^N | 0.164 (j = 2) → 0.0195 (j = 24) |
| −17 figure-eights | 0.032 → **0.0034** |

So there is no smallest unsettleable statement: the infimum of h+ is 0.

### 4. What shadowing plus bit budget can and cannot do
**(a) [P] It settles every finite-type statement with h+ = 0.**
- Every positive-entropy SCC has a negative maximal cycle mean. So E1 gives descent for n ≥ N₀, and the rest is a finite check.
- A growing itinerary must eventually be u^∞ with 3^a > 2^p. Its 2-adic point r_u is negative, so no positive integer reaches it.
- YAH's proved cases are of this kind (hplus.txt).

**(b) Reach theorem [P, sketch].** If an SFT X has h+(X) > 0, there is a Markov measure μ with h(μ) > 0 and ∫g > 0. For μ-almost every w, all Liouville tests pass once ℓ₀ ≥ ℓ₀(w) < ∞.

*Sketch.* μ has no probability-1 cycle, so P(w[t, t+p+K) is p-periodic) ≤ Cλ^K with λ < 1. Borel–Cantelli then gives max_{t,p≤T} LCP = O(log T). Birkhoff gives ℓ_t ≥ ℓ₀ + ct − D(w). So there are only finitely many violations, and a larger ℓ₀ removes them all.

Certificates [N]:

| itinerary | growth | longest repeat at T = 2·10⁵ | passes for ℓ₀ ≥ | violations at ℓ₀ ≈ ⅓ of that |
|---|---|---|---|---|
| 4.14, Bernoulli | 0.0189 | 160 | 163 | 3 |
| (101)^m 10⁴, m ∈ [21,40] | 0.0183 | 609 | 611 | 389 |
| −17 figure-eight | 0.0032 | 1833 | 1834 | 4333 |

The explicit test (t < 6·10⁴, p ≤ 1200) found 0 violations at the certificate values.

**This is why a tiny-entropy Cantor set around one expanding cycle cannot be handled.** The budget replenishes itself: every odd step injects log₂3 fresh bits. A typical point shadows the cycle for O(1) periods at a time, but the test only bites on repetitions longer than ℓ_t ~ ct.

**(c) Sturmian proposition [P].** No positive integer has a Sturmian T-parity sequence of slope θ ∈ (log₃2, 0.8412). These are the slopes with growth g = θ·log₂3 − 1 < 1/3. The same holds for any slope with infinitely many partial quotients ≥ 3. Slopes θ ≤ log₃2 are trivial: they give a bounded orbit, hence a periodic sequence.

*Proof.*
1. The disagreements w_k ≠ w_{k+q_n} occur exactly at k and k+1, for x_k in one interval of length ‖q_nθ‖.
2. By best approximation and the three-gap theorem, some t ≤ q_n + q_{n+1} + 1 has LCP(t, t+q_n) ≥ q_{n+1} − 2. This held in 600 of 600 cases (sturmian_check.py).
3. Balance gives ℓ_t = ℓ₀ + gt + O(1).
4. The lemma then forces (1−g)·q_{n+1} ≤ 2g·q_n + ℓ₀ + C, which fails for large n. ∎

[N] Violations recur up to the window limit for g = 0.003…0.508 and ℓ₀ ≤ 8192 (liouville.py [3]). This is the only uncountable exclusion the method gives. It is the Collatz analogue of the Bugeaud–Dubickas Sturmian threshold.

**(d) The M3 positivity step is out of reach [N + sketch].**
- *Construction.* W_ε = c^{m₁}dc^{m₂}d…, with c = 101 and d = 10⁴. Each c-run uses a fraction 1−ε of the current budget.
- *Why it is a test case.* The word has zero entropy, it grows, and it spends more than 99% of its time on the −5 cycle, so its empirical measures converge to δ_c.
- *Prediction.* The binding test is the "two-run" alignment, r_i + r_{i+1} ≲ ℓ_i. It predicts that W_ε passes if and only if ε > 1/2.
- *Check (m3_positivity.py).* With ℓ₀ = 2000, T = 6·10⁴ and all p ≤ ℓ_T + 40: ε = 0.40 and 0.45 fail (29,161 and 13,299 violations), while ε = 0.55, 0.6, 0.7 and 0.8 give 0 violations.
- *Conclusion.* "Weak-* limits of a divergent orbit have positive entropy" does not follow from shadowing plus bit budget.

**(e) Baker [H].** Linear forms in logarithms (Matveev [mem]), applied to the recursion of §5, exclude only two *consecutive* c-runs that each use at least 1 − O(1/log ℓ) of the budget. That is vacuous for both (b) and (d).

### 5. The smallest test case in exact form [P, N]
Take X_j = {101, 10^j}^N with j ≥ 2; here c = 101 is the −5 cycle, with periodic point r = −7. At the start t_i of the i-th c-run, put V_i = (T^{t_i}(n) + 7)/2^{3m_i}. Then

> **2^{j+1+3m_{i+1}}·V_{i+1} = 3^{2m_i+1}·V_i + E_j,  with E_j = 7·2^{j+1} − 20.**

Integrality encodes the parities exactly. So S(X_j) holds if and only if this recursion has no infinite solution in positive integers V_i, m_i ≥ 0 with 2^{3m₀}V₀ > 7. The identity checked out on 8,400 block pairs with 0 failures (fig8_recursion.py). Over Z₂ the recursion always has solutions, which form a positive-entropy Cantor set. So S(X_j) is the two-base problem in its barest form.

### 6. M2 block-cost test (blockcost.py) [N]
**Setup.** 10⁵ random 4000-bit n, with blocks of (current bit-length) steps; every orbit has at least 14 blocks.

**Results.** The normalised costs behave like i.i.d. N(0,1):
- The pooled lag-1 correlation is −0.0001 (lag-2 +0.0009, lag-3 −0.0008; standard error 0.0032). The per-block lag-1 values lie in [−0.0053, 0.0048].
- E[z_{i+1} | z_i > 2] is within ±0.04, with n ≈ 2300 per block.
- P(z > 3) = 0.00142, against 0.00135 for a normal distribution.

**Reading.** So there is no "growth begets growth" kill. But this is still an almost-all statement, with no pointwise content.

## Frontier assessment
- **The hypothesis holds, and it sharpens.** Every proved pointwise theorem found is zero-entropy by technique: either non-periodicity plus complexity counting, or finite-state descent plus negative rational cycles. Their thresholds coincide with entropy thresholds, and Farkas is not a counterexample.
- **Can this method prove a positive-entropy statement? No.**
  - By (b), no statement with h+ > 0 is reachable, however small h+ is.
  - Smallest test cases: the −17 figure-eight (h+ = 0.0034) and the −5 figure-eight X₂₄ (h+ = 0.0195, with the exact recursion of §5).
  - Natural residue case: "trajectories avoiding {4,7,13} mod 16 terminate", with h+ = 0.1436, about half of YAH 4.14's 0.321.
- **The method's real domain is not "zero entropy" but "repetition-rich at the scale of the budget".** It covers the SFT statements with h+ = 0 and slowly growing Sturmian words. It misses typical points of positive entropy. It even misses zero-entropy words that spend less than half the budget per run, as in (d).
- **For M2/M3 (dynamics.md's top pick):** the shrinking-target framing is sound as an almost-all statement (§6). The pointwise step needs arithmetic beyond shadowing, and Baker gives only o(ℓ) per run. The missing input is a Mahler-type digit statement: control of the binary digits of 3^B·V for V < 2^{(1−δ)B}.

## Best next step
1. **Benchmark every full-conjecture method on S(X₂) first** (h+ = 0.164, recursion of §5), or on "avoid {4,7,13} mod 16". Both are implied by Collatz and strictly weaker, yet keep the two-base difficulty. A proof of either would be the first positive-entropy pointwise theorem in the family.
2. **Cheap method lemmas.**
   - Extend (c) to all slopes, using the long three-gap runs of length q_{n+1} + q_n.
   - Characterise exactly which c-run sequences pass. Conjecture: with distinct consecutive gaps, a sequence passes if and only if min(r_i, r_{i+1}) + min(r_{i+1}, r_{i+2}) ≲ ℓ at the start of the aligned window.
3. **Test S-unit and Pillai techniques on the §5 recursion with bounded m_i.** This is the typical-point regime and the precise gap.

## Sources opened
- Yolcu, Aaronson, Heule, arXiv:2105.14697v3; J. Autom. Reasoning 67 (2023) [ref]. Used: §4.2 (the Farkas map), Thms 4.2, 4.9, 4.10, Conj. 4.11–4.14.
- Lu, Zheng, arXiv:2603.16794v4 (2026) [pre]: bound (1+r−r²)/p, proof via Morse–Hedlund and Dubickas–Novikas. Also arXiv:2603.22045 [pre].
- Chen, Ye, Zheng, arXiv:2604.14036v3 (2026) [pre].
- Allouche, Glen, arXiv:0907.2430; Enseign. Math. 56 (2010) 365–401 [ref]: Thm 42 (Bugeaud–Dubickas) and Thm 43 (Allouche–Cosnard).
- Lagarias, arXiv:math/0512006; J. London Math. Soc. 79 (2009) 562–588 [ref].
- Dimitrov, Howe, arXiv:2105.06440v4 [pre].
- Radcliffe, arXiv:1605.02839 [pre].
- Bugeaud, Cipu, Mignotte, survey PDF at irma.math.unistra.fr/~bugeaud/travaux/Ribfinal1.pdf. Used for its restatements of Senge–Straus and Stewart; venue not recorded.
- Akiyama, Frougny, Sakarovitch, Israel J. Math. (2008), doi:10.1007/s11856-008-1056-4 [ref]. Only the zbMATH 1214.11089 review was read, via portal.mardi4nfdi.de/wiki/Item:Q1001417.
- Farhi, arXiv:math/0611622 [pre].
- **Citations verified in the reference lists above, papers not opened:**
  - Farkas, Contemp. Math. 387 (2005) 121–127
  - Flatto–Lagarias–Pollington, Acta Arith. 70 (1995) 125–147
  - Dubickas, J. Number Theory 117 (2006) 222–239
  - Bugeaud–Dubickas, C. R. Math. 341 (2005) 69–74
  - Dubickas–Novikas, Math. Z. 251 (2005)
  - Mahler, J. Austral. Math. Soc. 8 (1968) 313–321
  - Senge–Straus, Period. Math. Hungar. 3 (1973) 93–100
  - Stewart, J. reine angew. Math. 319 (1980) 63–72
- **[mem]:** Dubickas's exact statement; Morse–Hedlund; the three-gap theorem; the Erdős–Rényi / Arratia–Waterman longest-repeat law; Matveev's bound; the log-of-slope entropy of constant-slope interval maps.
- **Internal:** dynamics.md (M2, M3), notes/baby_collatz.md, hplus.py.
