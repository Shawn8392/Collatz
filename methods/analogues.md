# Solved analogues of Collatz: do their proofs transfer?

*Agent "analogues", 23 Dec 2026. Tags: [ref] refereed, [pre] preprint, [mem] from memory, not re-checked, [ours] computed here (scripts in /tmp/anscr/, laptop seconds). T(n) = n/2 or (3n+1)/2.*

**Verdict.** Every solved analogue is solved for one of four reasons. None of them exists over Z⁺.
- (a) **A monotone size.** Degree never increases.
- (b) **An extra contraction.** A division by 3 is available.
- (c) **Relaxed structure.** Taking the semigroup closure forgets the order of composition.
- (d) **Probabilistic independence.** This is assumed, not proved.

The function-field case is the most instructive. Its proof works exactly when the analogue sits at the trivial end of the drift scale, and it fails, or the statement is false, at the other end. 3x+1 sits strictly between the two ends, and no function field can reach that zone with t-adic division. Two of the "unconventional transfers" below give clean negative evidence [ours]: the q-analog conjugacy, and a carry-length homotopy.

---

## 1. Polynomial analogue over F₂[t] and F_q[t]

**Idea.** Hicks, Mullen, Yucas and Zavislak, *Amer. Math. Monthly* 115 (2008) 615–622 [ref, via Lagarias's bibliography II, math/0608208, entry 35]; also Snapp–Tracy, *J. Integer Seq.* 11 (2008) [ref, cited in Monks]. They study C(f) = f/t if t | f, and (t+1)f + 1 otherwise. They prove every orbit reaches 1. The proof is one line:
- an odd step raises the degree by exactly 1;
- the next step must divide by t.

So the degree never increases, the polynomials of degree ≤ d form a finite invariant set, and the remaining work is to classify the cycles. Behajaina–Paran (arXiv 2312.00390, 2024) [pre, opened] extend this to R[x] for any ring of positive characteristic: every orbit is eventually periodic. In characteristic 0 this fails: in Z[x], T^{2k}(x+1) = x+k+1.

**Exact failing ingredient.** The argument needs |t+1|_∞ = |t|_∞, i.e. a multiplier and a divisor of the same size. Over Z, |3| > |2|. Nichols (*Exp. Math.* 2016; arXiv 1610.02545) [ref, opened] makes this precise. Model log-size as a random walk whose slope parameter is b_m:
- in Nichols's normalisation, 3x+1 has b ≈ 1.87;
- over F₂[t], b_m = deg m, always an integer.

The cases line up as follows:

| deg m | b | status |
|---|---|---|
| 1 | 1 | proved (degree is monotone) |
| 2 | 2 | critical: nontrivial cycles for t²+t+1; a provably divergent orbit for t²+1 (Matthews–Leigh, *J. Number Theory* 25 (1987) 274–278 [ref, via Lagarias's bibliography I]) |
| ≥ 3 | ≥ 3 | the analogue is false; a positive proportion of polynomials have infinite stopping time (Nichols Thm 2.2) |

3x+1 sits at 1 < b < 2, "where it is difficult to prove anything at all" (Nichols). With division by t, the HMYZ theorem is an analogue of x ↦ x/2 or (x+1)/2, not of 3x+1.

**Hybrid that would restore it?** The natural move is to build function-field maps with negative drift whose degree is not monotone (fractional b). We did this with "generalised" maps mod t²: multipliers of degrees (0, 1, 3, 2) on the four classes, all divided by t², so the mean degree change is −1/2 per step [ours, ffmap.py, all f of degree < 14]:
- Several random choices of multipliers give 6 to 202 distinct cycles: Collatz-like, with no easy proof in sight.
- One choice (multipliers t³+t+1 on class 1, t²+1 on class 1+t) has a **divergent-looking orbit despite negative drift**. f = t⁹+t⁸+t⁶+t⁴+t²+1 reaches degree 242 after 400 steps. Its itinerary stays in the two odd classes, in runs whose lengths are powers of two (ffdiv.py).
- This is a characteristic-p effect. Frobenius gives (1+t)² = 1+t², and by Christol's theorem the algebraic series it shadows has an automatic expansion [mem: Christol 1979].

So the function field is **not a simplification of Z**. It is easier where size is monotone, and it is *less* rigid where Frobenius-automatic orbits exist. Removing carries is not what makes the polynomial case easy.

**Barriers.** B1: the proof passes, because degree is a genuine size. B2: the argument transfers to nothing with b > 1, so 5n+1 and 3n−1 are not affected. B3 and B4: not engaged.

**Test.** Already done: drift-negative, non-monotone F₂[t] maps are not provably convergent and can even diverge. That kills "solve the F₂[t] version with fractional drift first" as a stepping stone, unless one restricts to multipliers without Frobenius structure.

**Rating.** Plausibility 1, novelty 2.

## 2. Monks's q-analog conjugacy (arXiv 2508.10153, v5 Nov 2025) [pre, opened]

**Idea.** Write T_{A,B}(x) = x/q if q | x, and (Ax+B)/q otherwise, on F₂[[q]]. For any odd A and B, this map is conjugate to T on Z₂.
- For T_{1,1+q²}, every polynomial orbit ends at the fixed points 0 or 1+q, or on the 2-cycle {1, q}.
- Collatz is then equivalent to "H(n) is a polynomial for every positive integer n", where H is a parity-preserving conjugacy.

**What it really is [ours, monks.py].** H = PV_{A,B}^{-1} ∘ PV_T, built from parity vectors. With A = 1, the inverse branches y ↦ qy and y ↦ qy + 1 + q² preserve polynomials. So H(n) is a polynomial exactly when n reaches 1, and **deg H(n) equals the total stopping time of n**: we checked this for n ≤ 29, 97 and 871, e.g. deg H(27) = 70.

The conjecture is therefore Bernstein–Lagarias Φ dressed in carry-free arithmetic. The difficulty sits entirely in H, which is as wild as Φ. Monks's own remark that "a closed formula for H could lead to a solution" amounts to asking for a closed formula for the stopping time.

**Barriers.** Fails B1. Every 2-adic rational with an eventually-(10)^∞ parity vector also maps to a polynomial. Nothing distinguishes positivity.

**Test.** Done (above).

**Rating.** Plausibility 1, novelty 1.

## 3. Other rings: Gaussian integers, number fields, higher rank

**Known.**
- Joseph, "A chaotic extension of the Collatz function to Z₂[i]", *Fibonacci Quart.* 36 (1998) 309–317 [ref, via bibliography I].
- Kionke, "A geometric approach to divergent points of higher dimensional Collatz mappings", *Monatsh. Math.* 182 (2017) 851–863 [ref, arXiv 1511.05893, abstract opened]. He finds whole **cones of divergent points** for generalised Collatz maps on Zᵈ and on rings of algebraic integers, with positive density lower bounds.
- Siegel, arXiv 2111.07882 [pre]: Berg–Meinardus functional equations on O_K; this is a reformulation only.

**Failing ingredient.** In rank ≥ 2 the multiplier acts as a matrix. Its expanding eigendirection is not controlled by the 2-adic contraction, which is measured by the norm. Over Z there is a single archimedean place and a single direction. A proof for Z must use rank 1 together with the order, which is exactly B1.

**Use.** These are excellent **negative controls** for B2. Any candidate method must fail on Kionke's examples. No hybrid suggests itself.

**Test.** Run each candidate ranking or "proof" pipeline on Kionke's ℤ[i] example. If it "proves" convergence there, the method is unsound.

**Rating.** Plausibility 1, novelty 1. Its value is as a diagnostic.

## 4. Farkas's variant (proved), and the "/3 ladder"

**Known.** Farkas, *Contemp. Math.* 387 (AMS 2005) 121–127 [ref, venue checked on HUJI CRIS]. The map is:
- n ↦ n/3 if 3 | n;
- otherwise (n+1)/2 if n ≡ 1 (mod 4), and (3n+1)/2 if n ≡ 3 (mod 4).

Farkas proved convergence by induction on odd n. Yolcu–Aaronson–Heule (arXiv 2105.14697, §4.2) [ref, opened] re-proved it automatically with arctic matrix interpretations.

**Failing ingredient.** Two shortcuts carry the proof. The ×3 step can be undone by the /3 step, and the (n+1)/2 branch contracts. In Collatz, 3n+1 ≡ 1 (mod 3), so the image of an odd step is never divisible by 3: the 3-adic valuation is never available for contraction. A divergent Collatz orbit must stay in the units of Z₃ (Wirsching's 3-adic viewpoint).

**Hybrid ("/3 ladder", unconventional-ish).** Add the shortcut n ↦ (n−r)/3 only on a sparse set of classes mod 2^j·3^k. This gives a family running from "Farkas" (proved) to "Collatz" (empty set). For each member, compute h⁺ with hplus.py and attempt YAH-style SAT proofs. The point is to find where along the family provability stops, in the same spirit as the mod-8 ladder of baby_collatz.md.

**Barriers.** Each member is a different map, so this passes B2 trivially. Transfer to Collatz needs the ladder to end at "empty set", where the h⁺ = 0 criterion fails. So this is a map of the obstruction, not a proof route.

**Test.** About a day of work, with existing code.

**Rating.** Plausibility 1 (as a proof), 3 (as a diagnostic). Novelty 2.

## 5. The 3x+1 semigroup (proved) and the Wooley/wild semigroups (open)

**Known.** Applegate–Lagarias, *J. Number Theory* 117 (2006) 146–159 [ref, arXiv math/0411140, abstract opened]. The multiplicative semigroup generated by 2 and the numbers (2k+1)/(3k+2) contains every positive integer. In fact it equals {a/b : 3 ∤ b}. Lagarias, *Amer. Math. Monthly* 113 (2006) 97–108 [ref, arXiv math/0411141]: the "wild" variant, with generators (3n+2)/(2n+1) and 1/2, is conjectured to have the primes other than 3 as its irreducibles. That is open.

**Failing ingredient.** Commutativity. Backward Collatz is the composition of inverse branches, which form a non-commutative monoid of affine maps (Wirsching's semigroup). The rational semigroup records only the product of the linear parts, and every product is reachable because generators can be combined in any order.

**Hybrid (unconventional).** Interpolate between the two with an **order-graded semigroup**. Keep the words in the inverse-branch monoid, but quotient them by a weaker relation than commutativity. One candidate: identify words that differ by a transposition of adjacent letters whenever the swap changes the affine constant by less than some ε·(size). If each quotient has a "contains Z⁺" theorem, and the quotients converge to the free monoid, that would be a genuine transfer.

**Barriers.** Membership in the free monoid image is exactly Collatz, so the B1 to B5 burden reappears as the limit gets taken. The semigroup proof itself uses only 3-adic divisibility, and the same statement holds for 3n−1 analogues. So it fails B2 at the analogue level: it cannot distinguish the maps.

**Test.** Compute which integers ≤ 10⁴ are reachable in the partially commutative quotient, for a few ε. In this quotient, the inverse branch x ↦ 2x may be swapped with x ↦ (2x−1)/3 only when the swap moves the affine constant by less than ε times the current value. See whether "all integers reachable" survives as ε → 0.

**Rating.** Plausibility 1, novelty 4.

## 6. Stochastic models (theorems about the models)

**Known.**
- Lagarias–Weiss, *Ann. Appl. Probab.* 2 (1992) 229–261 [ref, via bibliography I]. Branching random walk models prove that the maximal total stopping time is ~ 41.677 log n, almost surely in the model.
- Kontorovich–Lagarias, in *The Ultimate Challenge* (AMS 2010) 131–188 [ref, arXiv 0910.1944]: stochastic models for 3x+1 and 5x+1, rigorously analysed.
- Kontorovich–Sinai, *Bull. Braz. Math. Soc.* 33 (2002) 213–224 [ref, via bibliography II]. This is a *deterministic* structure theorem: paths of (d,g,h)-maps behave like random walks, on residue classes.
- Lagarias–Soundararajan, *J. London Math. Soc.* 74 (2006) 289–303 [ref]: most orbits are Benford.
- Applegate–Lagarias (Exp. Math. 4 (1995)) found real 3x+1 trees to be *narrower* than the branching model predicts. This is evidence of hidden rigidity, not randomness.

**Failing ingredient.** Independence along a single orbit. The model theorems are about almost every sample path, and the integer orbit is one fixed path (B5).

**Hybrid.** "Derandomise" by showing the orbit is pseudorandom against a finite class of tests that suffices for drift. Any such class can be realised by a finite automaton, and B4 says a growing pattern of positive entropy defeats every finite test. So this is dead unless the test class is infinite. Tao's method is the best realisation of this idea.

**Rating.** Plausibility 1, novelty 1.

## 7. Collatz tree and Wirsching's 3-adic counting functions

**Known.** Wirsching, *The Dynamical System Generated by the 3n+1 Function*, LNM 1681 (Springer 1998) [ref; content via Lagarias's bibliography I, entry 186]. He proves the counting functions behind predecessor densities are 3-adically integrable, with mean ≫ 2ⁿ. His "Heuristic Principle" asks for s_n(a) > c·s̄_n, and it might hold for *all* 3-adic a, which "could make it provable". Applegate–Lagarias tree search, *Math. Comp.* 64 (1995) 411–426 [ref] gives πₐ(x) > x^0.643.

**Failing ingredient.** Even a full positive-density result does not give all n (B5). The approaches.md KL/Tao line already covers this.

**Unconventional twist.** Wirsching's principle for **all** 3-adic roots a is a uniform statement on a compact space. Proving it would be a "for all" theorem, though for the backward tree. One could try to combine it with a forward statement on Z₂, an adelic Z₂ × Z₃ argument.

**Test.** Compute s_n(a) for random 3-adic a mod 3¹⁵ (the syrac_cn.py machinery). Check whether min_a s_n(a)/s̄_n stays bounded below. The c_n·3ⁿ decay already seen in approaches.md (to 0.044 at n = 15) suggests it **does not** for the extreme a, which would kill the uniform version.

**Rating.** Plausibility 2, novelty 2.

## 8. Cellular automata and digit pictures; a carry-length homotopy [ours]

**Known.**
- Kari, "Cellular automata, the Collatz conjecture and powers of 3/2", DLT 2012, LNCS 7410 [ref; slides opened at ci2ma.udec.cl/disco/slides/discoKari.pdf]. In **base 6**, ×3 and ×3/2 are *local* CA rules, with no long carries. Collatz becomes: every finite configuration ends at "…0 1 0…". Kari conjectures that F_{×3/2} orbits of finite configurations are dense, which is tied to Mahler's 3/2 problem.
- Cloney–Goles–Vichniac, *Complex Systems* 1 (1987) [ref; pictures, no theorems].
- Stérin–Woods, arXiv 2007.06979 [pre, opened]: the binary CA embeds base-3 → base-2 conversion. Predicting about half the bits lies in NC¹ but outside AC⁰.

**Failing ingredient.** Locality is available in base 6, so carries are *not* the obstruction. What remains is a CA reachability problem, and that class is undecidable in general (B2).

**Unconventional: a carry-length homotopy.** Define T_c, where carries in 3n+1 propagate at most c places.
- c = 0 is Monks's/HMYZ T_q, proved.
- c = ∞ is Collatz.
- For n < 2¹³ [ours, carry.py]: c = 0 sends everything to 1. c = 2 has extra cycles with minima 7, 43, 135 and 4711. c = 3 sends some orbits to 0. c = 4 has a cycle at 47. c ≥ 6 agrees with Collatz on this range.

The cycle structure is not monotone in c, so no continuation or homotopy argument can carry convergence from c = 0 to c = ∞. Each finite c is already a Collatz-like CA.

**Rating.** Plausibility 1, novelty 3.

## 9. Unconventional: automaticity and transcendence transfer (Christol vs Adamczewski–Bugeaud)

**Idea.** §1 showed that function-field divergence comes with *automatic* itineraries (Christol). Over Z the analogous rigidity is the theorem that the base-b expansion of an algebraic irrational real number is not automatic (Adamczewski–Bugeaud, *Ann. of Math.* 165 (2007) [mem]); it is proved with the Schmidt subspace theorem. The transfer would be a pair of lemmas:
- (i) a divergent integer orbit forces its parity vector, or the 2-adic limit of a shadowed object, to have low complexity (automatic, or morphic);
- (ii) a p-adic subspace-theorem result excludes that complexity.

This is a "transcendence input" in the sense of B3, aimed at divergence rather than cycles.

**Key lemma.** (i). It is very likely false: B4 gives growing patterns with entropy 0.95, so the parity vector of a divergent orbit need not have low complexity.

**Barriers.** Fails B4 unless (i) is restricted to "divergent orbits of minimal complexity". That restriction is still interesting for baby problems such as YAH 4.14, whose growing set has h⁺ = 0.32.

**Test.** For the F₂[t] divergent example, verify automaticity of the itinerary (an 8-state automaton fit). For the h⁺ ≈ 0.32 H-map, check whether near-divergent orbits have subword complexity close to linear.

**Rating.** Plausibility 1, novelty 5.

## 10. Unconventional: size structure on the profinite completion (solenoid/adelic skew product)

**Idea.** Embed n ↦ (n, n) ∈ Z₂ × R. The image of Z is discrete and cocompact, with quotient the 2-adic solenoid. T lifts to a skew product: the 2-adic shift drives the real coordinate, which is updated by x ↦ x/2 or (3x+1)/2.
- B1's rational cycles live on the non-discrete diagonal image of Z_(2).
- −1 and −5 live on the negative half.

The hope is a proof from **geometry of numbers**. A divergent orbit is a sequence of lattice points whose real coordinate goes to infinity, along a 2-adic itinerary of drift ≥ 0. One would need a Minkowski-type lemma saying a lattice cannot meet the "expanding tube" of a positive-entropy itinerary set infinitely often in sequence.

**Key lemma.** A quantitative "the diagonal lattice avoids the growing Cantor set K_+ ⊂ Z₂ at scale X except O(X^θ) times" statement, with θ < 1 and with consecutive orbit points controlled. This is the Mahler/Erdős-ternary-digit shape noted in approaches.md §7, which current methods reach only for about log X digits.

**Barriers.** Passes B1 by design. B5 remains: avoiding a Cantor set "mostly" is not "always". Still, this is the one framework here where positivity and integrality enter as geometry.

**Test.** For YAH's H-map (dimension 0.406 Cantor set), count n ≤ X whose H-orbit survives k steps, against X·2^{−0.6k}. Look for any deviation from the Haar prediction at k ≈ log₂X, the regime where the lattice structure should first matter.

**Rating.** Plausibility 2, novelty 3.

---

## Ingredient table

| solved analogue | why it is solved | what it needs that Z lacks | hybrid that would restore it? |
|---|---|---|---|
| HMYZ / Behajaina–Paran, F_p[t] | degree is monotone | multiplier and divisor of equal size | no: fractional-drift F₂[t] maps are already Collatz-hard or divergent [ours] |
| Monks's T_{1,1+q²} | A = 1 is a contraction | a conjugacy that preserves finiteness | no: deg H(n) is the stopping time [ours] |
| Farkas | /3 contraction | 3 ∣ some iterate | ladder for diagnosis only |
| 3x+1 semigroup | commutativity | order-free composition | order-graded quotients (§5) |
| stochastic models | independence | randomness along one orbit | no (B4/B5) |
| base-6 CA | locality | — (Z has it too) | carries are not the obstacle |

## Sources opened
- arXiv abstracts or full text: 1610.02545, 2312.00390, 2508.10153, 2105.14697, 1511.05893, 2111.07882, math/0411140, math/0411141, 0910.1944, 2007.06979, math/0309224, math/0608208.
- Kari slides: ci2ma.udec.cl/disco/slides/discoKari.pdf.
- HUJI CRIS entry for Farkas 2005.
- Not opened (tagged [mem] where used): Christol 1979, Adamczewski–Bugeaud 2007.
- Also seen but not used: Gallardo–Rahavandrainy (arXiv 2308.01181, 2510.07530; F₂ variants, unrefereed).
