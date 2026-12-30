# Transfer of 2014–2026 breakthrough methods to Collatz (agent "transfer", Team 2)

*27 Dec 2026. Methods only: nothing here is a proof of Collatz or of any open statement it implies. Scripts and outputs are in /mnt/project-files/collatz/methods/round4/transfer/ (each `x.py` writes `x.txt` or `syr_*.txt`). Tags are as in BRIEF.md. In the sources, "opened" means I read the PDF or abstract page, and "listing" means I saw only the search-result title, venue and URL.*

## Verdict table
Targets: **T1** is a power saving at a fixed threshold, i.e. fewer than x^0.84 exceptions (the counting wall). **T2** is a pointwise statement with h+ > 0 (A_3, test (a)). **T3** is cycles.

| # | Method (source) | Target | Key input | Does the Collatz analogue of the input exist? | Best T1 exponent | Verdict (P/N) |
|---|---|---|---|---|---|---|
| 1 | Entropy growth and Fourier decay of self-similar measures (Hochman; Varjú; Breuillard–Varjú; Li–Sahlsten) applied to Tao's 3-adic Syracuse measure | T1 | exponential separation, plus random-walk entropy > log(contraction) | **Exists.** Separation is automatic, and the entropy is 2 bits > log₂3 = 1.585 bits. It fails for 5n+1 (2 < log₂5), as it must | **1** at a fixed threshold (bottom-scale obstruction F1). At best 1 − 0.036θ at threshold n^θ | **TOOL** (3/3) |
| 2 | Expansion and short sums over subgroups (Bourgain–Gamburd, Bourgain–Glibichuk–Konyagin, Korobov) for the 3-adic step | T1 | L²-flattening or a spectral gap of a non-abelian rotation part | **Fails.** The rotation group Z₃^× is abelian, and L² flattening is impossible because the correlation dimension is exactly 1 (F3). Sup-norm decay holds but also holds for 5n+1 (F2) | 1 | **DEAD** as a route (1/2) |
| 3 | GCD-graph compression (Koukoulopoulos–Maynard) | T1/T2 | quasi-independence of overlaps on average | **Trivially true.** 2-adic cylinders are exactly independent (CRT), so the method yields only Z₂-measure statements (B1) | none | **DEAD** (1/2) |
| 4 | Sifting and almost-periodicity density increments (Kelley–Meka) | T1 | pattern-poor set ⇒ density increment on a structured set | **Fails** for fully invariant sets: the 3n−1 basins are invariant, of positive density, and carry no residue information | none | **DEAD**; it reduces to the zero-one law, dynamics M1 (1/2) |
| 5 | Multi-scale induction (Wang–Zahl, Kakeya in R³) | lower side of T1 | Katz–Tao convex Wolff axioms + sticky/non-sticky induction ⇒ *lower* volume bounds | **Partly exists.** It would raise predecessor exponents (0.84 → 1). That moves the wall but does not cross it (F1′) | the wall moves to "any power saving", which still needs exponent < 1 | **TOOL** (2/3) |
| 6 | Dense models and transference (Green–Tao) | T2/T3 | pseudorandom majorant ⇒ *existence* of patterns | **Wrong direction.** It finds patterns; it does not exclude them | none | **DEAD** (1/1) |
| 7 | p-adic o-minimal / Pila–Wilkie point counting (Cluckers–Comte–Loeser) | T2 | definability ⇒ H^ε points on the transcendental part | **Fails.** A_K sets are 2-adic Cantor sets, which are not definable. Test 2 shows the counts follow the random model, and the negative control keeps the points −5 and −7 | n/a | **DEAD**; it reduces to fractal-window counting, wildcards §3 (1/2) |
| 8 | Mahler's method in several variables (Adamczewski–Faverjon) | T3/T2 | a Mahler system f(z^d) = R(z, f(z)) for one d | **Fails.** The Berg–Meinardus equations mix z², z³ and roots of unity. Cycle values are rational | none | **DEAD**; covered by arithmetic §7 and DEEP_DIVE (1/1) |
| 9 | Polynomial / slice-rank method (Croot–Lev–Pach, Ellenberg–Gijswijt) | T3 | the pattern is a low-degree identity in F_q^n (x+y+z=0) | **Fails.** The cycle condition S(v) ≡ 0 mod 2^k−3^m has exponentially large coefficients and no low-degree structure over a fixed field | none | **DEAD** (1/2) |

**Bottom line.** No transfer reaches any of T1–T3. One transfer, #1, has its key input genuinely present, and it is a real tool for upgrading Tao's theorem, but not for the wall. Four findings are new here, to our knowledge:

- **F1 (proved, as a statement about the architecture).** Any mixing-based density argument gives exponent 1 at a fixed threshold, however strong the mixing.
- **F2 (checked).** Sup-norm Fourier decay of the p-adic Syracuse measure also holds for 5n+1. It is therefore not the input that separates 3n+1 from 5n+1; entropy is.
- **F3 (proved + checked).** Σ_a P(a)² = Σ 4^{−a} = 1/3 exactly. So Tao's measure has correlation dimension exactly 1 (it is critical for L²), and its collision probability is (1 + 0.467k)·3^{−k}.
- **F4 (checked).** Barrier B1 is visible inside Tao's measure: it has spikes at −1, −5, −7 and −17 and a dip at +1.

## Main findings

### F1. The bottom-scale obstruction (T1) [proved, for the architecture; sketch-level write-up]
Let E_C = {n : the orbit never drops below C}, and d(y) = |E_C ∩ [y, 2y)|/y. Any argument of Tao type proceeds stage by stage. It pushes a smooth distribution at height y down to height y^{1/α} with a total-variation error ε(y), coming from 3-adic mixing plus 2-adic large deviations. Such an argument proves at most d(y) ≤ d(y^{1/α}) + ε(y), with d ≡ 0 below 2^71 (Barina). Summing along the ladder gives d(x) ≤ Σ_s ε(y_s) ≍ ε(2^71). That is a constant, independent of x. The inequality is also satisfied by any constant d ≤ ε(2^71) above 2^71, so the method cannot exclude a positive-density fully invariant set living above the threshold.

Hence the **T1 exponent is 1 at every fixed threshold**, even with square-root mixing ε(y) = y^{−1/2}. At a moving threshold n^θ the same bookkeeping gives at best x^{1−c·θ}, where c is the mixing exponent. That is a genuine power saving, but it tends to 1 as θ → 0. Below θ = log 3/log 4 (Korec's regime [mem], where 2-adic counting alone already gives power savings), it needs 3-adic input.

**F1′ (the wall is two-sided).** Suppose predecessor counts were linear, π_a(x) ≥ c₁x/a. This is Wirsching's question; fourier_wren, rStation 10, claims it conditionally [pre]. A bad orbit with minimum a then gives d ≥ c₁/a. Collatz would then follow from d(E_C) ≤ c₂·C^{−1−ε} with explicit constants. A mixing method cannot know that no bad orbit has its minimum near C, so it cannot beat ε(C) ≳ 1/C. Both sides of the wall therefore remain at "one bad orbit" strength. This is the quantitative form of the remarks on Tao's Remark 1.4 in DEEP_DIVE.md. *Mixing is the enemy here:* the orbit forgets its start, so the failure probability at the bottom scale cannot depend on x.

### F2–F4. Test 1: the p-adic Syracuse measure [checked, syrac.py, spikes.py]
The measure: X = 2^{−a}(1 + pX′) with a ~ Geom(2). For p = 3 this is Tao's Syrac(Z₃) (arXiv 1909.03562, Def. 1.8, opened). P_k, the law of X mod p^k, was computed exactly, with a truncated at 56. Columns:
- entropy deficit k·log₂p − H(P_k);
- the same for the collision entropy H₂;
- M_k = max over units u of |P̂_k(u)|;
- Tao's fine-scale quantity osc(k−1,k) = Σ_y |P_k(y) − P_{k−1}(y mod p^{k−1})/p| (his Osc_{m,n} with m = n − 1).

| Case | k | H deficit (bits) | H₂ deficit | M_k | M_k/M_{k−1} | osc(k−1,k) |
|---|---|---|---|---|---|---|
| 3n+1, 3-adic | 10 | 1.531 | 2.552 | 3.83e−2 | 0.80 | 0.178 |
| 3n+1, 3-adic | 15 | **1.650** (grows ~log k) | 3.038 = log₂(1 + 0.467·15) | 1.63e−2 | 0.85 | **0.120** (ratio 0.93/level) |
| 5n+1, 5-adic (must fail) | 10 | **4.433** (+0.37/level ≥ log₂5 − 2 = 0.32) | 7.66 | 9.41e−2 | 0.89 | **0.62, flat** |
| 3-adic, a uniform on {1,2} (1 bit < log₂3; must fail) | 14 | 8.19 (+0.585/level) | 8.19 | 1.06e−1 | 0.96 | **0.667, flat** |

Reading:
- **Calibration passes.** Both controls that must fail show no fine-scale mixing (osc is flat at 0.62 and 0.67), and their entropy deficits grow linearly. For 3n+1, osc decays and the deficit is sublinear (dimension 1). This is the 3-adic analogue of Hochman's min(1, h/χ) = min(1, 2/1.585).
- **F2.** M_k decays in **all three** cases (per-level ratios 0.85, 0.89, 0.96). So sup-norm Fourier decay at unit frequencies, Tao's Prop. 1.17 type, holds even where mixing is false. Exponential-sum methods (#2) that deliver only sup-norm decay attack the wrong quantity. Tao's deduction 1.17 ⇒ 1.14 (his §6, opened) adds a Rényi-2 collision bound, and that bound is exactly where 3 differs from 5.
- **F3.** Σ_a 4^{−a} = 1/3 equals the contraction. Tao's measure therefore sits exactly at L²-criticality: the collision probability is ≍ k·3^{−k} (measured: H₂ deficit = log₂(1 + 0.467k)), and the top-level L² Fourier mass stays at 0.467 for every k. For 5n+1, D₂ = log 3/log 5 = 0.68. Two consequences:
  - Bourgain–Gamburd L²-flattening can never reach uniformity here.
  - Tao's Plancherel step survives only because its loss is polynomial ("n^{O(C_A²)}·3^{−n}", §6).
- **Cap on exponential mixing [heuristic].** Paths with A_k < c₀k, where c₀ = 1.642 is the root of c ln c − (c−1)ln(c−1) = ln 3, are fewer than 3^k. On those paths the top digit is not uniform given the lower ones. Their probability is e^{−0.0394k}, so Tao's Remark 1.15 rate exp(−cm) has **c ≤ 0.039 nats per digit (modulus^{−0.036})**. The observed osc ratio of 0.93 per level is still pre-asymptotic.
- **F4 (B1 inside the measure).** At k = 13, 3^k·P_k is **284** at −1 (the global maximum), 9.3 at −7, 5.3 at −5 and 2.8 at −17, but **0.50 at +1**. Expanding periodic patterns (3^p > 2^A) are exactly the negative-side cycles, and they are spikes. The contracting positive cycle is a dip. The measure is not blind to the sign, but it treats every expanding rational pattern alike, so it gives density statements only.

### Test 2: integer points of the A_K Cantor sets [checked, akcount.py]
The depth-k approximant of X_K consists of 2^k classes mod 2^{Lk}, with L = 3·2^K. A pruned exact tree search counted the integers with |N| ≤ H on each side.

| Set | H | Positive side (classes surviving at each depth) | Negative side | Random model H·2^{−(L−1)k} |
|---|---|---|---|---|
| A₀ = {110,101}^N (h+ = 1/3; control) | 2^60 | 216 → 45 → 6 → 1 → **0** at depth 30 | 218 → 47 → 8 → 3 → **{−7, −5} forever** (depth ≥ 30, checked to 33) | 256, 64, 16, 4, 1 |
| A₁ (L = 6) | 2^90 | 1014 → 31 → **0** at depth 18 | 1014 → 31 → **0** at depth 18 | 1020, 32, 1 |
| A₂ (L = 12) | 2^180 | 16 → **0** at depth 17 | 16 → **0** at depth 17 | 16, 0.008 |
| A₃ (L = 24) | 2^360 | 16,384 → **0** at depth 16 | same | 2.7e11 at depth 14, then 0.004 |

The counts match the random model until they hit 0. The only persistent integer points are the negative cycle (−5, −7) in A₀, so the must-fail control finds its cycle. Any point-counting bound, whether H^ε or the dimension bound H^{1/L} = 2^15 here, is consistent with both sides. To get 0 it would have to use positivity (B1). Since Cantor sets are not definable, Cluckers–Comte–Loeser does not even supply H^ε.

## Per-method notes (template items 1–6, compressed)

**1. Entropy growth / Fourier decay of self-similar measures → Tao's step (T1).**
1. *Idea.* Tao's Syrac(Z₃) is the stationary measure of the 3-adic IFS x ↦ 2^{−a}(1+3x). Bernoulli-convolution technology could upgrade Prop. 1.14 to exponential fine-scale mixing, which Tao conjectures in Remark 1.15. That technology is: Hochman's inverse theorem for entropy, Varjú's absolute continuity for algebraic parameters (entropy surplus at all scales), and the renewal-theoretic decay of Li–Sahlsten. Tao's Remark 1.16 says such a strengthening is what natural density needs.
2. *Closest work.*
   - Tao, Forum Math. Pi 10 (2022), arXiv 1909.03562 [ref, opened: Props 1.14, 1.17, Remarks 1.15, 1.16, 1.18, §6].
   - Hochman, Ann. Math. 180 (2014), arXiv 1212.1873 [ref, listing].
   - Varjú, J. Amer. Math. Soc. 32 (2019), arXiv 1602.00261 [ref, listing].
   - Li–Sahlsten, "Trigonometric series and self-similar sets", JEMS (doi 10.4171/jems/1102), arXiv 1902.00426 [ref, opened]: logarithmic Fourier decay via quantitative renewal theorems when log r_i/log r_j is Diophantine. This is the real-line twin of Tao's polylogarithmic-type bound.
3. *Key lemma.* Osc_{m,n} ≤ e^{−cm}, plus the same for the joint law with the 2-adic exponent (Remark 1.16). If it worked, it would give natural density and a power saving at threshold n^θ.
4. *Barriers.*
   - B2 passes correctly: 5n+1 fails at the input (F2 table).
   - 3n−1 has the identical measure (X ↦ −X), so the method cannot see "reaches 1".
   - B1: density only (F4).
   - B3 and B5 fail.
   - Counting wall: exponent 1 (F1).
   - Mixing cap: c ≤ 0.039.
5. *Test.* Run above.
6. **TOOL**, plausibility 3 as a tool (1 as a route), novelty 3.

**2. Bourgain–Gamburd / BGK / Korobov.**
1. *Idea.* Get spectral gap or sum-product cancellation for Σ_a 2^{−a}e(2^{−a}u/3^k).
2. *Closest work.*
   - Bourgain–Gamburd, Ann. Math. 167 (2008) 625 [ref, listing].
   - Bourgain–Glibichuk–Konyagin, J. London Math. Soc. (2006) [ref, listing].
   - Korobov's prime-power sums [mem].
3. *Key input.* L²-flattening plus non-commutativity.
4. *What fails.* Z₃^× is abelian: multiplication by 2^{−a} on (Z/3^k)^× ≅ Z/(2·3^{k−1}) has spectral gap only of order 9^{−k} [proved, elementary]. The measure is L²-critical (F3), so flattening cannot terminate. The sup-norm decay these methods give also holds for the 5n+1 control (F2).
5. *Test.* Covered by Test 1.
6. **DEAD** as a route. It remains a possible lemma source for Prop. 1.17. Plausibility 1, novelty 2. This is distinct from arithmetic.md §5, which applies the same tools to cycles mod 2^k − 3^m.

**3. Koukoulopoulos–Maynard GCD graphs.** Ann. Math. 192 (2020), arXiv 1907.04593 [ref, listing].
- *Input.* Overlap control for the approximation sets A_q, via iterated compression of GCD graphs.
- *Collatz analogue.* Overlaps of 2-adic cylinder events are exact by CRT, so the analogue is trivial. It yields "almost every 2-adic x", which B1 already rules out as insufficient.
- **DEAD**, plausibility 1, novelty 2.

**4. Kelley–Meka.** arXiv 2302.05537 [pre/ref, listing].
- *Input.* A set with too few 3-APs has a density increment on a large structured set.
- *Collatz analogue.* "A fully invariant set of density δ has an increment on a residue class or Bohr set." This is false in the 3n−1 control: the basin labels have positive density and I(c; n mod q) ≤ 2·10^{−5} bits (ai/wild.md §2, checked there). The only remaining structure is the zero-one law (dynamics M1).
- **DEAD** (it is a reformulation of M1), plausibility 1, novelty 2.

**5. Wang–Zahl multi-scale induction.** arXiv 2502.17655 [pre, listing]; sticky case arXiv 2210.09581 [listing].
- *Idea.* Use Kakeya-type induction on scales to prove lower bounds for backward trees, π_a(x) ≥ x^{1−ε}. Krasikov–Lagarias is already a multi-scale linear programme; exponent records 0.84 → 0.9294 (Yang–Ni) and 0.93756 (Müller) are listed in ai/mine.md [pre].
- *Gives.* The wall moves to "any power saving", or to C^{−1−ε} with linear counts (F1′). T1 still needs an upper-side input, which F1 shows mixing cannot give.
- *Test (not run).* Fit the gap 1 − γ_k of the KL/LP exponents against k, to test whether a Kakeya-like "no loss" induction is plausible.
- **TOOL** for the lower side only. Plausibility 2, novelty 3.

**6. Green–Tao transference.** Ann. Math. 167 (2008), arXiv math/0404188 [ref, listing].
- *Input.* A pseudorandom majorant, which transfers dense pattern theorems to sparse sets.
- *Why it does not transfer.* It proves existence of patterns. T2 and T3 are exclusion statements, and the bad sets have density x^{h+−1} or are empty.
- **DEAD**, plausibility 1, novelty 1.

**7. Point counting (Pila–Wilkie; Cluckers–Comte–Loeser).** Cluckers–Comte–Loeser, Forum Math. Pi (2015), arXiv 1404.1952 [ref, listing].
- *Input.* Definability. In the subanalytic structure, a definable subset of Z_p is a finite Boolean combination of balls and points [mem], so the A_K Cantor sets are excluded.
- *Test 2.* Counts follow the random model, and the negative control keeps (−5, −7).
- **DEAD**: a reformulation of fractal-window counting. Plausibility 1, novelty 2.

**8. Mahler's method in several variables.** Adamczewski–Faverjon, arXiv 1508.07158 [ref, listing]; "Mahler's method in several variables I", arXiv 1809.04823 [listing].
- *Input.* A Mahler system for a single base.
- *Collatz analogue.* The Berg–Meinardus equations mix z ↦ z², z ↦ z³ and roots of unity. DEEP_DIVE showed natural boundaries kill the generating-function route, and cycle values are rational (T3 needs no transcendence of these values).
- The two-base Cobham-type rigidity is the Adamczewski–Bell theorem: a series that is both 2-Mahler and 3-Mahler is rational [mem]. It needs separate 2- and 3-Mahler equations, which Collatz series do not satisfy.
- **DEAD**, plausibility 1, novelty 1.

**9. Polynomial method.** Ellenberg–Gijswijt, Ann. Math. 185 (2017), arXiv 1605.09223 [ref, listing]; Croot–Lev–Pach, Ann. Math. 185 (2017) [ref, listing].
- *Input.* The forbidden configuration is a low-degree identity over F_q^n, which bounds the slice rank.
- *Collatz analogue.* A cycle is n(2^k − 3^m) = Σ 3^{m−i}2^{b_i}. Over any fixed F_q this equation has degree that grows with k in the parity bits, and it is a single equation, not a 3-variable pattern.
- **DEAD**, plausibility 1, novelty 2.

## Top picks
1. **#1 as a tool:** exponential fine-scale mixing for Syrac(Z₃) via entropy growth. There are concrete targets:
   - prove Osc ≤ e^{−cm} for some c ≤ 0.039;
   - an L¹ or entropy proof is required, because L² is exactly critical (F3).

   It would give natural density and power savings at thresholds n^θ. It would never give the wall (F1).
2. **F1 / F1′ as a standing barrier ("B6")** for any T1 proposal: a fixed-threshold method must have errors that decay with x at the bottom scale, so it must "know" there is no bad orbit near the threshold. For the lower side, #5 (multi-scale induction for predecessor exponents) is the only transfer that moves anything.

## Sources
- Tao, arXiv 1909.03562, PDF opened (stored copy): https://arxiv.org/pdf/1909.03562
- Li–Sahlsten, arXiv 1902.00426, abstract opened: https://arxiv.org/abs/1902.00426
- Search listings seen (title, venue, URL only):
  - Hochman: https://annals.math.princeton.edu/2014/180-2/p07
  - Varjú: https://www.ams.org/journals/jams/2019-32-02/S0894-0347-2019-00916-1
  - Bourgain–Gamburd: https://geodesic.mathdoc.fr/item/10_4007_annals_2008_167_625
  - Koukoulopoulos–Maynard: https://annals.math.princeton.edu/2020/192-1/p05
  - Kelley–Meka: https://arxiv.org/abs/2302.05537
  - Wang–Zahl: https://arxiv.org/pdf/2502.17655
  - Cluckers–Comte–Loeser: https://arxiv.org/pdf/1404.1952
  - Adamczewski–Faverjon: https://arxiv.org/pdf/1508.07158
  - Ellenberg–Gijswijt: https://annals.math.princeton.edu/2017/185-1/p08
  - Croot–Lev–Pach: https://annals.math.princeton.edu/2017/185-1/p07
  - Green–Tao: https://arxiv.org/abs/math/0404188
- Project files: ai/wild.md §1–2 (3n−1 labels, entropy rigidity), ai/mine.md §C (predecessor exponents), DEEP_DIVE.md (counting wall), wildcards.md §3, arithmetic.md §5 and §7.
