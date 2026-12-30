# b98_search: the first positive-entropy members of Q(σ), real side and integer side

*Agent "b98search", 24–25 Dec 2026. Methods only. Nothing here proves Collatz, Question A, or any Q(σ) with σ > c*.
Scripts and outputs are in leads/b98/search/ (each `x.py` writes `x.txt`). **VERSION 2 (final; resumed after a cut-off).***

Tags: [proved] short proof given or cited from b98proof; [checked] exact computation or calibrated numerics;
[pre] heuristic or interpretation; [mem] from memory, not re-checked.

Q(σ): 0 is the only real ζ with ‖ζ(9/8)^n‖ ≤ σ for all n. Known up to c* = 0.0624692535712157.

## Verdict: REFORMULATION

- **Real side.** Just past c*, the real side is completely explicit. It is a Thue–Morse renormalization cascade.
  - h(σ_n) = 2^−n for every n ≥ 0.
  - On each window (σ_{n+1}, σ_n], h(σ) = 2^−n·H, where H ∈ [1/2, 1] is the entropy of a de-substituted
    doubling-map-with-hole system. The same values of H recur from one window to the next.
- **Integer side.** 15 exact searches were run: 3 values below c*, 4 just above, 1/16, 1/9, and A_1–A_6.
  - In every run, the integer chains die exactly as the 2-adic random model predicts. Record lengths match the model
    median to within ±1 step. Total observed/expected beyond B/3 is 0.998–1.0003.
  - The statistics are the same below c* (where Q(σ) is a theorem) and above c* (where it is open). So they carry no
    evidence either way.
- **b98proof's reduction survives every test.** Q(σ) for σ > c* is a pure 2-adic statement A_K: a Cantor set of dimension
  1/(3·2^K) in Z_2 that must contain no integer. This is Question-A type.
- **New side finding.** Counts resolved into shells and by depth are over-dispersed relative to independent binomials,
  with single cells up to 8σ. The cause is that relatives in the 2-adic tree share the residue that decides their fate
  (§2.5, structure proved). The mean predictions are unaffected, so this is not a hidden integrality constraint.

## 1. Real side

### 1.1 Exact symbolic description (from v1)
- **Map and hole** [checked: check_lang.txt]. With u_n = 8f_n ∈ [0,8], u_{n+1} = (9/8)u_n − s_n.
  - s_n = 0 needs u_n ≤ a := 64σ; s_n = 1 needs u_n ≥ 8 − a.
  - For σ < 1/16 this is the symmetric linear Lorenz map with the hole (a, 8−a).
  - L_σ is then the language of X_α, where α = α(σ) is the kneading sequence.
- **Check.** Automaton word counts equal the exact rational DP for n ≤ 36 at 10 values of σ.
- **c\*** [checked: kneading.txt]. c* = π(t)/64, where t is the Thue–Morse word.
  - b98proof's closed form [proved there]: c* = 1/16 − (1/144)·∏_j (1 − (8/9)^(2^j)).
  - The cascade levels 1/17, 9/145, … are the periodic orbits T_m^∞ of the Thue–Morse prefixes.

### 1.2 Renormalized full shifts: h(σ_n) = 2^−n (entropy check finished)
σ_n = π(θ^n(01^∞))/64 is the same number as b98proof's ρ_n. The lower bound h(σ_n) ≥ 2^−n is [proved]: by b98proof's
obstruction theorem, τ^n({0,1}^N) ⊂ X_σ for σ ≥ ρ_n (checked in §3.1).

| n | σ_n | regime | h(σ_n), bits/step | method |
|---|---|---|---|---|
| 0 | 1/9 | overlap (full shift) | 1 | trivial; Ulam gives 1.00000 |
| 1 | 0.0646332607 | overlap | 0.50000 | Ulam, G = 2^17 and 2^18 agree |
| 2 | 0.0626071509 | overlap | 0.25000 | Ulam |
| 3 | 0.0624780151 | Lorenz | 0.1250000000 | automaton, both brackets |
| 4 | 0.0624695208 = c*+2.7e−7 | Lorenz | 0.0625000000 | automaton |
| 5 | 0.0624692543 = c*+7.7e−10 | Lorenz | 0.0312500000 | automaton |
| 6 | c* + 9.3e−15 | Lorenz | [0.0156249, 0.0156251] | automaton bracket |
| 7 | c* + 1.4e−24 | Lorenz | [0.00779, 0.00784] | automaton bracket; M = 1200 is too small |

Sources: entropy_grid.txt, entropy_ovl.txt. Status [checked]. The upper bound h ≤ 2^−n is not proved.

### 1.3 Fine grid on (c*, 0.0626] and its structure
**Deterministic part, σ ≤ 1/16** [checked: entropy_grid.txt, exact automata]. For σ ∈ (σ_{n+1}, σ_n],
α(σ) = θ^n(γ) and h(σ) = 2^−n·H with H = h(X_γ) ∈ [1/2, 1].

| σ − c* | n | h | H = 2^n·h |
|---|---|---|---|
| 1e−14 … 3e−13 | 5 | 0.0186654 | 0.59729 |
| 1e−12 … 3e−10 | 5 | 0.0216951 | 0.69424 = log2(golden mean) |
| 1e−9, 3e−9 | 4 | 0.0373309 | 0.59729 |
| 1e−8 … 1e−7 | 4 | 0.0433901 | 0.69424 |
| 3e−7 | 3 | 0.0689329 | 0.55146 (x³ = x² + 1) |
| 1e−6 | 3 | 0.0797338 | 0.63787 |

- **Self-similarity.** The same values of H (0.59729, then the golden-mean value 0.69424) recur in successive windows.
  The windows shrink super-exponentially: σ_n − c* ≈ (8/9)^(3·2^n).
- **Correction.** v1's structure.txt mis-assigned n for the first rows. The table above uses n defined by the σ_n
  intervals.
- **Upper end of the deterministic regime.** From c*+3e−6 up to 1/16 (n = 2 window): h = 0.0868 at c*+3e−6, 0.1334 at
  0.06248, 0.1533 at 0.06249, and exactly log2(9/8) = 0.169925 at 1/16 (no hole).

**Overlap part, σ ∈ (1/16, 0.0626]** [checked numerically: entropy_ovl.py, entropy_ovl.txt].
- **Method.** Ulam's method for the multivalued constant-slope system, with h = log2(9/8) + log2 λ (escape-rate formula
  [pre]).
- **Calibration** against the exact automata (entropy_ovl_calib.txt): exact at 1/16; error ≤ 4e−4 bits elsewhere.
  It reproduces the proved values 1/4, 1/2 and 1 at σ_2, σ_1 and 1/9.

| σ | 0.062505 | 0.06251 | 0.06252 | 0.06253 | 0.06254 | 0.06255 | 0.06256 | 0.06257 | 0.06258 | 0.06259 | 0.0626 | σ_2 = 0.06260715 |
|---|---|---|---|---|---|---|---|---|---|---|---|---|
| h | 0.1797 | 0.1866 | 0.2002 | 0.2082 | 0.2175 | 0.2276 | 0.2326 | 0.2388 | 0.2431 | 0.2467 | 0.2491 | 0.2500 |

Further up: h(0.0627) = 0.2827, h(0.063) = 0.4000, h(σ_1) = 0.5000, h(0.07) = 0.8121, h(0.08) = 0.9643, h(1/9) = 1.

**Structure.** h is a monotone staircase. It is 0 up to c*, then 2^−n·H(σ) on the windows (σ_{n+1}, σ_n].
- At the window ends it takes the exact values 2^−n. This was checked for n = 0…7; for n = 6, 7 only within the
  automaton brackets.
- In the n = 2 window, the deterministic/overlap boundary at 1/16 is not a break: h is continuous there, passing through
  0.1699 on its way from 1/8 to 1/4.

## 2. Integer side

### 2.1 Formulation [proved]
- **Chain.** x_n = 8a_n − s_n and φ(x) = ⌈9x/8⌉ on D = 8Z ∪ (8Z−1). The letter is s = [x ≡ 7 mod 8].
- **Equivalence.** Q(σ) holds iff no integer x ∉ {0, −1} has a φ-chain that stays in D forever with word in X_σ.
- **Negative x.** The reflection x ↦ −1−x maps D to D, commutes with φ, and complements the word. Since L_σ is closed
  under complement, the negative side reduces to the positive side. [checked: brute_check.txt; L(−1−x) = L(x) for
  x < 2^14 at three values of σ]

### 2.2 Exact search
b98dfs.c enumerates every x ∈ [0, 2^B) and every chain, in exact multiprecision.
- Checks [checked]: brute force at B = 20 (brute_check.txt), and q139.json at σ = 1/9 (analyze.txt, k = 1..45).
- Beyond depth k0 = ⌈B/3⌉, each class mod 8^k holds at most one x < 2^B. Every count below is exact.

### 2.3 Random model (derived)
- **Classes** [proved]. Each admissible word w of length k is exactly one class r(w) mod 8^k: each letter fixes the next
  octal digit, because φ^k(r + 8^k t) = φ^k(r) + 9^k t.
- **Heuristic** [pre]. The r(w) behave like independent uniform points in [0, 8^k).
- **Predictions:**
  - E cnt[k] = N(k)·2^(B−3k).
  - Maximal chain: E ≈ ln 2, i.e. k_max ≈ (B + log2 C)/(3 − h) when N(k) ≈ C·2^(hk).
  - Least x with chain ≥ k: Z_k = N(k)·least_k/8^k ~ Exp(1).
- **Consequence.** The expected number of integers with an infinite chain is 0 for every σ, because h ≤ 1 < 3. So the
  model cannot separate σ < c* from σ > c*. It only shifts k_max by h·B/9.

### 2.4 Results (analyze.txt; search_*.json)

| σ | h | B | k0 | max chain | model median | obs/exp at k0+1..3 | Σ obs/exp, k > k0 |
|---|---|---|---|---|---|---|---|
| 0.0622 (below c*) | 0 (poly) | 3792 | 1264 | k0+7 | k0+7 | 0.999, 0.990, 0.970 | 0.9977 |
| 0.06246 (below) | 0 | 786 | 262 | k0+8 | k0+8 | 1.000, 1.002, 1.002 | 1.0003 |
| 0.0624692 (c*−5e−8) | 0 | 603 | 201 | k0+8 | k0+9 | 1.000, 0.999, 0.996 | 1.0000 |
| c*+1e−12 | 0.0217 | 573 | 191 | k0+9 | k0+9 | 1.000, 1.001, 1.000 | 1.0002 |
| σ_5 = c*+7.7e−10 | 1/32 | 540 | 180 | k0+8 | k0+9 | 1.000, 1.000, 1.000 | 1.0001 |
| σ_4 = c*+2.7e−7 | 1/16 | 510 | 170 | k0+9 | k0+9 | 1.000, 1.000, 1.003 | 1.0001 |
| σ_3 = 0.0624780 | 1/8 | 402 | 134 | k0+10 | k0+9 | 1.000, 1.000, 1.000 | 1.0000 |
| 1/16 | 0.1699 | 342 | 114 | k0+10 | k0+10 | 1.000, 1.000, 1.000 | 0.9999 |
| 1/9 (Question A) | 1 | 90 | 30 | k0+15 | k0+15 | 1.000, 1.000, 1.000 | 1.0000 |

Each run visits 0.5–4.6·10⁹ nodes. Calibration: below c*, where Q(σ) is a theorem, chains end at k0 + 7 or 8, exactly as
the model says. Just above c*, they end at k0 + 8 to 10, also as the model says. **A negative search result here is not
evidence for Q(σ).**

### 2.5 Hidden integrality constraints?
- **None in the means.** All observed/expected ratios at depths with ≥ 10⁵ survivors are 1 ± 0.004.
- **Over-dispersion in the fluctuations** [checked: shells.py, shells.txt]. Split [0, 2^B) into disjoint shells
  [2^(B−1), 2^B), which are independent under the model, and test each branching step k → k+1 against
  Bin(cnt[k], c_k/8):

  | system | shells | cells | Σz² | χ²/dof | largest cell |
  |---|---|---|---|---|---|
  | full shift | B = 41..84 | 335 | 982 | 2.9 | z = +8.3 (B = 80, k = 28; 2107498 obs vs 2097051 exp) |
  | A_3 | B = 241..440 | 652 | 796 | 1.22 | |
  | A_2 | B = 151..300 | 748 | 743 | 0.99 | |

  - There is no systematic sign by offset k − B/3: all Stouffer |z| ≤ 2.5.
  - The A_2 "anomaly" belongs to this effect. At letter index 115, z = +4.9 on [0, 2^336) and −7.8 on [2^337, 2^338),
    but +0.16 on [0, 2^342) (search_A2b*.json).
- **Source of the correlation** [proved structure].
  - **Shared residue.** Take a node at depth j with Y = φ^j(r(node)). For the next m steps, the letters and admissibility
    of all its descendants depend only on Y mod 8^(m+1). This follows from φ^j(r + t·8^j) = φ^j(r) + 9^j·t. So relatives
    share the residue that decides their fate, and are not independent.
  - **Simplest case (siblings).** The two children of a node at depth k−1 have next residues that differ by exactly
    −k or 1−k (mod 8), the second case when the top digit wraps. This uses 9^k ≡ 1 + 8k (mod 64).
  - **Scope.** Siblings can both survive only at the first step past B/3. Deeper cells involve cousins with an ancestor
    near depth B/3. Why the full shift is the most over-dispersed is [pre].
- **Effect on conclusions.** None on the means or the record lengths. Do not read binomial z-scores here as evidence
  for or against a constraint.

### 2.6 Record holders are structured, and generic
The deepest chains (analyze.txt) climb the cascade.
- **Shape.** They shadow a trivial orbit (1^m: x ≡ −1 mod 8^m, or 0^m), then the period-2 orbit (10)^m, then the
  period-4 orbit (0110)^m or (1100)^m, …, and end in Thue–Morse blocks.
  - Example at 0.0622: 1^≈400 (10)^≈430 (1100)^….
  - Example at r5: 24 transient letters, then 5 aligned T_5 blocks.
- **Why this is generic.** It is the typical shape of a word of L_σ: the transient climbs carry the large polynomial
  prefactor of N(k). It is not an integer phenomenon.
- **Fit with b98proof.** This matches their description of X_ρK: every word is eventually periodic or eventually
  τ^K(anything).

## 3. Cross-check of b98proof's A_K reduction (akcheck.py/.txt, analyze.txt, search_A*.json)

### 3.1 Real side: aligned τ^K words lie in L_σ iff σ ≥ ρ_K [checked]
- **At σ = ρ_K (K = 3..6).** Every aligned τ^K word is accepted by the lower automaton F'_1600, which is sufficient for
  membership:
  - exhaustively up to 96 letters;
  - for 300 random words of about 1400 letters;
  - for the extremal word T_K·T̄_K^m.
- **At σ = ρ_K − 1e−20.** T_K·T̄_K^m is rejected by the upper automaton (a necessary condition fails). So the threshold
  is sharp.
  - Most random words still pass (K = 6: 86/300), because rejection needs a long run of equal blocks.
- **At the grid points c*+1e−14 … c*+3e−6.** With K(σ) = min{K : ρ_K ≤ σ}, the τ^K(σ) words pass: 100/100 random and
  all exhaustive. The τ^(K(σ)−1) words fail: 0/100 random.

### 3.2 Integer chains in the TM-block language keep the window [checked]
- **Scope.** All A_K record holders, plus the least x with chain ≥ k for every k: 230, 425, 796 and 1408 chains for
  K = 3, 4, 5, 6, of lengths up to 226, 422, 787 and 1407.
- **Result.** Every one is accepted by the lower automaton of L_ρK over its whole A_K length.

### 3.3 Survival in A_K versus the model [checked]

| K | B | k0 | max chain | model median | Σ obs/exp | Z median (model 0.693) |
|---|---|---|---|---|---|---|
| 1 | 171 | 57 | k0+10 | k0+11 | 1.0000 | 0.667 |
| 2 | 336 | 112 | k0+10 | k0+10 | 1.0000 | 0.676 |
| 3 | 651 | 217 | k0+9 | k0+9 | 1.0000 | 0.772 |
| 4 | 1239 | 413 | k0+9 | k0+9 | 1.0000 | 0.707 |
| 5 | 2340 | 780 | k0+7 | k0+8 | 1.0000 | 0.664 |
| 6 | 4200 | 1400 | k0+7 | k0+7 | 0.9998 | 0.645 |

- **Model.** E cnt[k] = 2^⌈k/2^K⌉·2^(B−3k) and k_max ≈ B/(3 − 2^−K).
- **Agreement.** Integers survive in A_K exactly as long as random 2-adic points of a set of dimension 1/(3·2^K) would.
  This agrees with b98proof's blockmin.txt: Z_J is Exp(1)-like for J ≤ 20.
- **Exact symmetry.** At depth k with 3k = B + 1, the count is exactly N(k)/2, as seen at B = 335 and k = 112. This
  follows from the reflection pairing r(w) + r(w̄) = 8^k − 1 [proved].

## 4. Verdict and what is open
- **REFORMULATION.** On the real side, the first positive-entropy members are explicit Thue–Morse renormalizations
  (h = 2^−n at σ_n). On the integer side, they are Question-A-type 2-adic statements A_K, in line with b98proof's
  Theorem Q(ρ_K) ⟺ A_K.
- **No foothold in the data.** The integer data follow the random model in the mean, with the same statistics on both
  sides of c*. There is no sign of a counterexample and no sign of an extra obstruction.
- **Open:**
  1. Prove h ≤ 2^−n at σ_n.
  2. Explain the over-dispersion quantitatively.
  3. Find any method that separates A_K (K ≥ 3) from Question A. I found none.

## For b98proof
- **Your obstruction theorem holds numerically everywhere I tested (§3.1).**
  - Sharp at ρ_K − 1e−20.
  - K(σ) is correct at the grid points above c*.
  - Integer A_K chains keep the window (§3.2).
- **h(ρ_K) = 2^−K** is exact for K = 3, 4, 5 and numerically right for K = 0, 1, 2, 6, 7 (§1.2).
- **A_K survival matches the random model** for K = 1..6, with x < 2^4200 at K = 6.
- **Caveat.** The variance is over-dispersed (§2.5), so do not use binomial z-scores to argue for hidden constraints.
