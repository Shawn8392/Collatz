# Arithmetic and Diophantine methods for the full Collatz conjecture

*Scout: arithmetic, 23 Dec 2026. Tags: [ref] refereed, [pre] preprint, [mem] from memory and not re-checked, [ours] derived or checked here (scratch: /tmp/arith/chk.py). This is a method catalogue. Nothing here is a proof.*

**Notation.** Take k steps of T from n, with m odd steps at times a_0 < … < a_{m−1}, and odd values y_i. Then
- 2^k·x_k = 3^m·n + S, where S = Σ 3^{m−1−i}·2^{a_i};
- 2^k·x_k / 3^m = n·Π(1 + 1/(3y_i)).

**A barrier for this whole family.** I call it A0, and it is worth adding to the checklist. Transcendence and Diophantine tools (Baker, Schmidt's subspace theorem, S-unit equations, Vojta's gcd bounds, abc) control sums of **a bounded number** of {2,3}-units. An orbit formula has m ≈ 0.63k terms, and the number of terms grows with k. Every method below either reduces to boundedly many terms, losing generality, or needs a genuinely new "unbounded-length" Diophantine principle.

A second quantitative fact matters for cycles [ours]. With D = 2^k − 3^m, the expected number of parity vectors with D | S is about C(k,m)/D ≈ 2^{(H(0.631)−1)k} = 2^{−0.05k}. Here H(0.631) = 0.95 is the same 0.95 as h⁺ in approaches.md. So equidistribution mod D cannot rule out a hit unless its error term beats the main term by a factor of 2^{0.95k}.

---

## 1. Baker–Yu "local lemmas" beyond cycles (archimedean plus 2-adic)
**Idea.** Baker's theorem, |k log 2 − m log 3| ≥ k^{−C}, matters only for orbit segments that are almost multiplicatively neutral. Two such segments exist:
- **Near-returns.** If x_k/x_0 ∈ [1, 1+k^{−C'}], then the segment must visit a value ≤ m·k^{C'}. This follows from Σ log(1 + 1/(3y_i)) = log(x_k/x_0) − Λ.
- **Run transitions (Yu's p-adic bounds).** An odd run from y + 1 = 2^ℓ·a ends at 3^ℓ·a − 1. The even run that follows has length ν₂(3^ℓ·a − 1), and the p-adic logarithmic-form bound gives ν₂ ≪ log a · log ℓ.

Both are true lemmas. Neither forces anything on a divergent orbit, which never needs to return.
- **Closest work.** Simons–de Weger, Acta Arith. 117 (2005) [ref, via approaches.md]; Belaga–Mignotte, "Embedding the 3x+1 conjecture in a 3x+d context", Exp. Math. 7 (1998) [ref, listing seen at projecteuclid]; Yu, p-adic logarithmic forms III, Forum Math. 2007 [mem].
- **Key lemma needed.** "A divergent orbit has infinitely many k^{−C}-near-returns above poly(k)." There is no reason to believe this.
- **Barriers.** Passes B3 (it uses transcendence). Fails B2, because the lemma holds verbatim for 5n+1. Divergence is untouched.
- **Cheap test.** On the 5n+1 orbit of 7 (believed divergent), measure how often k^{−C}-near-returns occur. Expected: essentially never, which kills the divergence use.
- **Rating.** Plausibility 1/5, novelty 2/5.

## 2. Subspace theorem, S-unit counts and Vojta-type gcd bounds
**Idea.** If a cycle has R odd runs, its equation is an S-unit-type equation with O(R) terms. Evertse–Schlickewei–Schmidt bound the number of nondegenerate solutions of a₁x₁ + … + a_nx_n = 1 by a function of n and the group rank only. Corvaja–Zannier and Bugeaud–Corvaja–Zannier bound gcd(u − 1, v − 1) for S-units, and a cycle is exactly D = 2^k − 3^m dividing S. A realistic target is cycle counts for 3x+d that are **uniform in d**: for fixed R, the number of primitive R-run cycles is at most f(R) for every d. This is new as far as I know, although Belaga–Mignotte bound the number for each d.
- **Closest work.** Evertse–Schlickewei–Schmidt, Ann. of Math. 155 (2002), arXiv math/0409604 [ref, opened]; Corvaja–Zannier, arXiv math/0311030 [pre, opened; Monatsh. Math. venue is mem]; Bugeaud–Corvaja–Zannier, Math. Z. 243 (2003) [ref, DOI seen].
- **Key lemma needed.** A subspace-type bound for {2,3}-unit sums whose length grows, with ordered exponents and positive coefficients, where the count is ≤ C^n rather than exp(n^{3n}).
- **Barriers.** Hits A0 head-on. B2: 3x+d and 5n+1 have cycles, so this can only ever give counts, never non-existence. Subspace results are ineffective, so even their finiteness output cannot exclude a specific cycle. Says nothing about divergence.
- **Cheap test.** Enumerate cycles of 3x+d for d < 10⁴ and R ≤ 3, and check whether the number of primitive R-run cycles stays bounded in d.
- **Rating.** Plausibility 1/5 for the full conjecture, novelty 3/5 for the uniform-in-d spin-off.

## 3. abc, effective abc, and the n-conjecture
**Idea.** Apply abc to 2^k = 3^m + D. This gives D ≥ 2^{k(1−ε)}/C_ε, which is **weaker** than Baker's D ≥ 3^m·k^{−C} and weaker than Ellison's explicit bound [mem]. So abc adds nothing on the two-term separation that cycles need (B3 is already met by Baker, and the obstruction is elsewhere).

The full cycle relation has m + 2 terms. The Browkin–Brzeziński n-conjecture has an exponent that grows with n, so it is useless here (A0). Divergence is not a three-term relation at all. Rozier gets real but narrow mileage: abc improves lower bounds for parity sequences in which all terms but one are odd. Those bounds feed his Lower Bound Hypothesis (LBH), which, if proved in general, implies Collatz.
- **Closest work.** O. Rozier, "Are the Collatz and abc conjectures related?", Exp. Math. (2025), arXiv 2306.15284 [ref, opened]. Kaneda's earlier n-conjecture attempt is mentioned there.
- **Key lemma needed.** An "abc for sums with a fixed radical and a growing number of terms" whose exponent does not degrade. No such conjecture is even believed.
- **Barriers.** B2: abc holds in the 5n+1 world, which has cycles 13 and 17 (2^7 − 5^3 = 3), so abc can only ever yield finiteness. Fails A0.
- **Cheap test.** Recompute Rozier's q = j − 1 bounds against data, and check whether the q = j − 2 case still reduces to three-term equations. I expect it does not.
- **Rating.** Plausibility 1/5, novelty 1/5. Verdict: dead for the full conjecture.

## 4. Two-base digit rigidity: ternary past, binary future
**Fact [ours].** For k > log₂n + 1 we have x_k < 3^m, and x_k ≡ 2^{−k}S (mod 3^m). So x_k **equals** the least residue r_k. Moreover:
- x_k mod 3^j is fixed by the word back to the j-th last odd step (the past);
- x_k mod 2^j is fixed by the next j parity bits (the future).

An orbit is therefore a chain of CRT gluings of a ternary-encoded past and a binary-encoded future. Positivity, which is what B1 demands, shows up as an archimedean condition on a 3-adic object: r_k/3^m ≤ n·2^{−k} + 2^{−m}. The top ternary digits of positive orbit values are 0, while negative orbits have top digits 2, and the −1 cycle gives r_k = 3^m − 1.

The digit tools that could act on this are:
- Senge–Straus and Stewart: s₂(N) + s₃(N) > log log N / (log log log N + C) − 1;
- Kari's observation that multiplication by 3/2 is a cellular automaton in base 6;
- the Erdős ternary-digits-of-2ⁿ circle of results.
- **Closest work.** Stewart, J. reine angew. Math. 319 (1980) 63–72 [ref, eudml listing; the bound is mem]; Kari, "Cellular automata, the Collatz conjecture and powers of 3/2", DLT 2012, LNCS 7410 [ref, listing; content mem]; Lagarias, "Ternary expansions of powers of 2", J. London Math. Soc. 2009, arXiv math/0512006 [ref, opened].
- **Key lemma needed.** A two-base "budget" inequality. If the past word forces a ternary tail of length j with a long run of leading zeros, then the binary future of length about j log₂3 must contain many 0s, that is, descents. This would be a quantitative ×2×3 disjointness for single integers.
- **Barriers.**
  - B1 passed in principle, since positivity is the leading-zeros condition.
  - B2 fails as stated: base 5 gives the same dictionary for 5n+1. The drift must enter through the length bookkeeping, 3^m against 2^k.
  - Lagarias notes that existing two-base digit methods see only O(log X) digits. This is the Furstenberg wall.
- **Cheap test.** For record-delay orbits and random integers, measure the mutual information between the last j odd-step gaps and the next ⌈j log₂3⌉ bits. If it is ≈ 0, the budget lemma would have to come from pure size bookkeeping, and the method collapses.
- **Rating.** Plausibility 2/5, novelty 3/5.

## 5. Additive combinatorics and sum-product modulo D = 2^k − 3^m (cycles)
**Idea.** Modulo D we have 2^k ≡ 3^m, so S(v) is a sum of m elements of the subgroup ⟨2,3⟩ ⊂ (Z/D)^×. Exponential sums over such subgroups have power savings for composite moduli (Bourgain, J. Anal. Math. 2005 [mem]; Bourgain–Glibichuk–Konyagin). So one can hope for equidistribution of S(v) mod D. The 2^{−0.05k} count above shows that equidistribution alone needs savings at exponent ≈ 0.95. A more creative version: run a **positivity-weighted** count, the number of v with S(v) = n·D for n in [2⁷¹, m·3^m/D]. That is a lattice-point count on a thin set, not a residue count.
- **Closest work.** Tao, blog, 25 Aug 2011, "The Collatz conjecture, Littlewood–Offord theory, and powers of 2 and 3" [ref-quality exposition, URL via approaches.md]. It shows that Littlewood–Offord concentration needs exponential 2/3 separation.
- **Key lemma needed.** sup_ξ |E_v e(ξS(v)/D)| ≤ D^{−0.95−δ}. That is beyond square-root cancellation in this regime and essentially false-looking.
- **Barriers.** Fails B1 unless positivity is used. D < 0 has the same heuristics but has the −1, −5 and −17 cycles. Needs B3-strength input. Divergence untouched.
- **Cheap test.** By meet-in-the-middle for k ≤ 34, compute min_v |S(v) mod D|/D for D > 0, for D < 0, and for 5n+1, and compare with the random prediction. Any systematic "repulsion from 0" for D > 0 would be a real signal. I expect none.
- **Rating.** Plausibility 1/5, novelty 2/5.

## 6. Sieves on the inverse tree
**Idea.** Use a Selberg or large-sieve upper bound for the exceptional set E(x) = #{n ≤ x : n does not reach 1}. Combine it with Krasikov–Lagarias lower bounds for trees: trees of different grand orbits are disjoint, and each has ≫ x^{0.84} elements.
- **Closest work.** Krasikov–Lagarias, Acta Arith. 109 (2003), arXiv math/0205002 [ref].
- **Key lemma needed.** E(x) = O(x^{1−δ}). Even this is open; natural density is open (approaches.md §2).
- **Barriers.** A nonempty backward-invariant set meets every class mod 3^j that is prime to 3 [mem, Wirsching]. So local sieve information cannot see E (B1). B5 also applies. Disjoint-tree counting never contradicts anything while the exponents stay below 1.
- **Cheap test.** None worth running. This is listed only to close it off.
- **Rating.** Plausibility 1/5, novelty 1/5.

## 7. Analytic: Szegő and Pólya–Carlson dichotomies for the exceptional generating function (unconventional)
**Idea.** Let g(z) = Σ_{n∉tree(1)} zⁿ, with 0/1 coefficients. By Szegő's theorem, a power series with finitely many distinct coefficients is either rational or has |z| = 1 as a natural boundary [mem, classical]. A rational g has eventually periodic coefficients. A backward-invariant set cannot be periodic with positive density unless it is everything mod 3 [ours, sketch]. So, granting that sketch:

**Collatz ⇔ g continues analytically across some arc of |z| = 1.**

The reduction is exact, with no "almost all" step (B5-friendly). Bell–Lagarias prove natural boundaries for f_{1,m} for all m except 1, 2, 4 and 8. For those four, Collatz ⇔ f_{1,m} is rational. Their proofs use the Berg–Meinardus functional equations relating z, z², z³ and roots of unity. The hope: use the functional equation to propagate continuation from a neighbourhood of one root of unity to an arc.
- **Closest work.** Bell–Lagarias, "3x+1 inverse orbit generating functions almost always have natural boundaries", Acta Arith. 170 (2015) 101–120, arXiv 1408.6884 [ref, opened]; Berg–Meinardus (1994/95) [mem, via Lagarias's bibliography]; Opfer's withdrawn proof on the Berg–Meinardus route (approaches.md §8). Be warned.
- **Key lemma needed.** Some radial or angular growth bound for g(z) near one boundary point, of the form |g(re^{iθ})| = o((1−r)^{−1}) uniformly on an arc. That is stronger than density zero.
- **Barriers.** B5 passed in form only: proving the growth bound is itself an "all" statement. B2: the 5n+1 analogue g has a natural boundary, so the argument must break there. That is a good, checkable sanity condition. B1 passed, because g is built from positive integers.
- **Cheap test.** Using the Berg–Meinardus equation, compute the (finite) system of equations on the truncations g_N mod (z^{3^j} − 1), and check whether it pins g down uniquely given the trivial cycle. If 5n+1 gets an equally rigid system, the method is dead.
- **Rating.** Plausibility 1/5, novelty 3/5.

## 8. Two-place series: the adelic Borel–Dwork borderline (unconventional, ours)
**Observation [ours; identity checked numerically for n = 27, −5, −17].** Put F_v(t) = Σ_i 2^{a_i}·t^{i+1}, a power series with **integer** coefficients. Then:
- In Q₂: F_v(1/3) = −n always (Bernstein–Lagarias).
- In R, the series at t = 1/3 has three possible behaviours:
  - it **diverges** if the orbit ends in a cycle with 2^k > 3^m (the trivial cycle and any hypothetical positive cycle);
  - it **converges to −n**, the same value as in Q₂, if the orbit ends in a cycle with 2^k < 3^m (checked: sums → 5.0000 and 16.99999995 for n = −5 and −17);
  - it **converges to n(Π(1 + 1/(3y_i)) − 1) ≠ −n** for a divergent orbit with Σ 1/y_i < ∞.

So "a divergent orbit with summable reciprocals" is exactly "a 0/1-structured integer series that converges at 1/3 at two places to two **different** values". Positivity is encoded as the mismatch (B1 passed).

The radii are R_∞ = 2^{−limsup a_i/i} and R₂ = 2^{liminf a_i/i}, and every other R_p = 1. So Π_v R_v ≤ 1, with **equality** for regular orbits. That is precisely the borderline of the Borel–Dwork–Pólya–Bertrandias rationality criterion, which needs a product above 1 (equivalently a capacity below 1). Rationality would mean a periodic parity sequence, which is a cycle.
- **Closest work.** The criterion: Chambert-Loir–Bost generalization, Toronto 2008 slides (webusers.imj-prg.fr/~antoine.chambert-loir/publications/pdf/toronto2008.pdf) [pre, opened]. The 2-adic sum: Bernstein–Lagarias, Canad. J. Math. 1996 [ref]. Lagarias's periodicity conjecture (Monthly 1985) [mem]. I found no prior statement of the two-place mismatch; that is not a proof it is new.
- **Key lemma needed.** A **boundary-case** Borel–Dwork statement. Gain e^{δN²} in the Hankel determinant estimates H_N = det(2^{a_{i+j}}) from the extra information that the archimedean sum converges at the interior point 1/3 and differs from the 2-adic value. Then "the product of the two bounds is below 1" forces H_N = 0, hence periodicity.
- **Barriers.**
  - B1 passed.
  - B2 is the danger. For 5n+1 everything holds with 3 → 5, and the borderline is again exactly 1. The gain must come from the size of the drift: convergence at 1/3 requires limsup a_i/i < log₂3, an atypical large deviation for 3n+1 but typical for 5n+1.
  - A0 is partly evaded, because Hankel and Pólya arguments handle infinitely many terms.
  - Slowly divergent orbits with Σ 1/y_i = ∞ escape the criterion.
- **Cheap test.** For long growing segments (3n+1 record paths; the 5n+1 orbit of 7; random sequences with the same density), compute (log|H_N|_∞ + log|H_N|₂)/N² for N ≤ 60 with exact integers. The product formula forces this to be 0 when H_N ≠ 0. Then compare it with the Hadamard and ultrametric upper bounds: what is the slack, and does it differ between 3n+1 and 5n+1?
- **Rating.** Plausibility 2/5, novelty 4/5.

## 9. S-adic lattice and product-formula Lyapunov bookkeeping (unconventional)
**Idea.** Z[1/3] is a lattice in R × Q₃, is dense in Z₂, and is T-invariant (odd steps kill 3-adic denominators). The local Lyapunov exponents along an orbit are:

| place | exponent |
|---|---|
| ∞ | m log 3 − k log 2 |
| 2 | +k log 2 |
| 3 | −m log 3 |

They sum to 0 (product formula). Divergence means the real expansion is paid for by 3-adic contraction outrunning 2-adic expansion. This suggests entropy-rigidity tools: Rudolph, Host, Einsiedler–Lindenstrauss, and Berend's multi-invariant sets on solenoids. A warning [ours]: modulo Z[1/6], T becomes the bare ×3/2, ×1/2 action, because the translation 1/2 lies in the lattice. So every argument that is invariant under the lattice is blind (B1 in disguise), and the method must work on the lift, for example with a heights-style potential h(x) = Σ_v λ_v log⁺|x|_v.
- **Closest work.** Berend, Trans. AMS 1983 [mem]; Furstenberg ×2×3 and Rudolph 1990 [mem, via approaches.md §7].
- **Key lemma needed.** A "positive-entropy-at-one-place forces equidistribution at another" statement for a single lattice orbit. No mechanism is known even for ×2×3.
- **Barriers.** B1 (lattice blindness), B2 (5n+1 has the same structure) and B4 all bite.
- **Cheap test.** Compute empirical 3-adic and 2-adic "local entropies" of x_k digits along long orbits, and check whether they obey an inequality that random 2-adic points violate.
- **Rating.** Plausibility 1/5, novelty 3/5.

**Mahler measure and sparse polynomials (dead end, briefly).** A cycle means Q(x) = n·x^k − Σ 3^{m−1−i}·x^{a_i} − n·3^m has the root 2. Descartes' rule of signs makes 2 its unique positive root, and synthetic division by (x − 2) just reproduces the orbit values. No new information.

---

## Ranking
| # | method | plausibility | novelty |
|---|---|---|---|
| 8 | two-place series, Borel–Dwork borderline | 2 | 4 |
| 4 | two-base digit rigidity | 2 | 3 |
| 7 | Szegő and Pólya–Carlson natural boundary | 1 | 3 |
| 2 | subspace theorem, uniform in d | 1 | 3 |
| 9 | S-adic Lyapunov bookkeeping | 1 | 3 |
| 5 | sum-product modulo D | 1 | 2 |
| 1 | Baker–Yu local lemmas | 1 | 2 |
| 3 | abc | 1 | 1 |
| 6 | sieve | 1 | 1 |

**Honest summary.** Within this family, Baker is the only tool that has produced theorems. abc is strictly weaker than Baker where it applies. The subspace theorem and Vojta-type bounds fail on A0. The two reformulations here (8 and 7) are exact, B1-respecting and cheap to probe. Both still need a new "boundary-case" principle that must fail for 5n+1.
