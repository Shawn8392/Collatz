# Deep dive: two-place series at the Borel–Dwork borderline (arithmetic.md §8) and its multi-orbit sibling (§7)

*Agent "series", 23 Dec 2026. Scripts and outputs: `/mnt/project-files/collatz/methods/deep/series/`. Labels: **[P]** proved here, **[N]** checked numerically (script named), **[H]** heuristic. Sources: [ref] refereed, [pre] preprint, [mem] from memory, not re-checked.*

## Verdict: DEAD
The "borderline" is exactly the Pólya–Carlson regime: an integer power series whose archimedean and 2-adic radii multiply to 1 is either rational or has its circle of convergence as a natural boundary (Lemma D). So the series of a divergent orbit can never be continued far enough, and the Hankel gain the method needs is equivalent to its own conclusion (periodicity). The multi-orbit sibling is an exact reformulation of Collatz: coefficient by coefficient its functional equations say only "constant on components", and they provably cannot create a regular boundary point.

## 1. Precise formulation
- **Notation.** T(x) = x/2 or (qx+1)/2 (q = 3; q = 5 as control); odd steps at times d₀ < d₁ < …; F_x(t) = Σᵢ 2^{dᵢ} t^{i+1} ∈ Z[[t]]; R_∞ = 2^{−limsup dᵢ/i}, R₂ = 2^{liminf dᵢ/i}, R_p = 1 for odd p.
- **The hope (§8).** F converges at t = 1/3 in R to a value different from its 2-adic value −x; use this to gain e^{δN²} in H_N = det(2^{d_{i+j}}), forcing H_N = 0, hence F rational, hence a periodic orbit.
- **The sibling (§7).** Bell–Lagarias' f_{1,1}(z) = Σ_{n→1} zⁿ and the Berg–Meinardus (BM) equation h(z³) = h(z⁶) + (1/3z) Σⱼ ωʲ h(ωʲz²).

## 2. The lead's analysis
**(a) Verified, and sharper** [P; N: `two_place_identity.py`].
- S_{a_k} = 2^k x_k/q^{a_k} − x holds exactly at every step (q = 3: x = 27, 97, 871, −1, −3, −5, −17; q = 5: x = 3, 7, 13). The real limit is x(Π(1+1/(qx_j)) − 1) when Σ1/|x_j| < ∞; the 2-adic limit is −x.
- **The mismatch does not even encode positivity.** For every non-periodic summable orbit of nonzero rationals with odd denominator, of either sign, Π is an absolutely convergent product of nonzero factors, so the two values always differ. They agree only when Π → 0, as on the −5 and −17 cycles (real sums 5.0000 and 16.9988 after 1600 steps).
- For orbits reaching 1, F_x = P_k + 2^k t^{a_k}·t/(1−4t) is rational and equals −x at t = 1/3 (checked for 27, 97, 871, 6171). So a consistent value at 1/3 exists exactly in the periodic case.
- 5n+1 orbit of 7: real sum 0.5158504481, 2-adic sum −7. arithmetic.md's "B1 passed: positivity is encoded as the mismatch" is therefore incorrect.

**(b) Verified, and upgraded from "no mechanism known" to a theorem.** The shift relation F_n = P_k + 2^k t^{a_k}F_{n_k} only says "series = partial sum + tail" (one step: F_n = 2F_{n/2}, F_n = t + 2tF_{T(n)}). Summing over n gives a t-deformed BM equation for Φ(t,x) = Σ F_n(t)xⁿ that is the same tautology coefficientwise; at t = 1/3, Φ = −x/(1−x)² 2-adically for every n (Bernstein–Lagarias again).

**Lemma D (adelic Pólya–Carlson)** [P; the standard Pólya–Bertrandias argument, probably known]. Let f ∈ Z[[t]] have archimedean radius R and 2-adic radius R₂. If f continues, even meromorphically, to a simply connected domain Ω ∋ 0 of conformal radius ρ with ρR₂ > 1, then f is rational. Hence **if R·R₂ = 1, f is rational or |t| = R is a natural boundary.**
*Proof.* Pólya's Hankel bound gives limsup|H_N|_∞^{1/N²} ≤ 1/ρ [mem: Pólya 1928; the slit-plane case and the Kronecker step are recalled in CDT24 Rem. 1.2.5]. Ultrametrically |H_N|₂ ≤ C^N(1/R₂+ε)^{N(N−1)}, and |H_N|_p ≤ 1 for odd p. If H_N ≠ 0 the product formula gives 1 ≤ |H_N|_∞|H_N|₂, while the two bounds force this product to 0 since (1/ρ)(1/R₂) < 1. So H_N = 0 for all large N, and Kronecker's criterion gives rationality. Continuation across an arc strictly enlarges the conformal radius. ∎

**Corollary** [P]: **F_n rational ⟺ F_n D-finite ⟺ the orbit of n is eventually periodic.** Bézivin: D-finite with coefficients in ⟨2⟩ ⟹ rational [via BCH Thm 6.2]. Pólya 1921: then 2^{d_{Lj+r}} = c_r β_r^j for large j [via BCH §6.1]. Since d increases, all slopes are equal, so the gaps are eventually periodic. A point of Z₂ with eventually periodic parity is eventually a rational cycle point, so an integer orbit with such parity is eventually periodic.
- For a divergent orbit with dᵢ/i → λ, **|t| = 2^{−λ} is a natural boundary of F_n**. In general F_n has no extension to a simply connected domain of conformal radius above 2^{−liminf dᵢ/i}. No functional equation can continue F_n: there is nowhere to continue it to.

**(c) Verified** [N: `hankel_test.py`, exact determinants (python-flint), 2 s]. s_N = log₂|H_N| − v₂(H_N) = log₂|odd part| ≥ 0 by the product formula.

| sequence (first 2N−1 odd times) | odd density | s₆₀ | s₆₀/N^1.5 | v₂ − min perm. term |
|---|---|---|---|---|
| 5n+1 orbit of 7 | 0.517 | 516 | 1.11 | 1 |
| 3n+1 orbit of 63728127 (before 1) | 0.652 | 310 | 0.67 | 3 |
| 3n+1 orbit of 8400511 (before 1) | 0.645 | 441 | 0.95 | 5 |
| iid parity ρ = 0.5, 3 seeds | 0.47–0.51 | 642–888 | 1.38–1.91 | 0–4 |
| iid parity ρ = 0.65, 2 seeds | 0.706 | 448–476 | 0.96–1.02 | 1–2 |
| "free" 3n+1 growing segment, n ≈ 2³⁰⁰ | 0.630 | 622 | 1.34 | 0 |
| −17 cycle (control) | – | H_N = 0 at every tested N ≥ 10 | – | – |

There is no cancellation at either place: log₂|H_N| is within ~30 bits of the largest permutation term (log₂ 60! = 272) and v₂(H_N) within 11 of the smallest. s_N ≍ N^{1.5} > 0 for every source, so s_N/N² → 0⁺, exactly the borderline; 3n+1, 5n+1 and random are indistinguishable. A parity word of length K is realised by some n < 2^K, so 3n+1 "growing segments" shorter than log₂n are arbitrary words by construction. Item (3) of the task was therefore only a confirmation: by Lemma D, (a)–(c) leave no room for a signal.

## 3. Salvage attempts
**(1) Multi-orbit functions with functional equations** [P; N: `bm_coefficients.py`].
- **The BM operator is a coefficient identity.** For h = Σ ηₙzⁿ (n ∈ Z), L[h] = h(z³) − h(z⁶) − (1/3z)Σωʲh(ωʲz²) has z^{3m}-coefficient η_m − η_{T(m)} and nothing else (exact check, |m| ≤ 1000). The holomorphic solutions on |z| < 1 are the constants plus functions constant on components of the Collatz graph. BM's Conjecture 3 is trivially equivalent to connectivity; the equation adds no analytic content.
- **Three unconditional obstructions to continuation across an arc:**
  1. Bell–Lagarias' natural-boundary proofs never use the equation; they use Pólya–Carlson, Skolem–Mahler–Lech (SML) and two disjoint infinite backward orbits.
  2. **Outer solutions.** z ↦ 1/z turns the BM equation into the 3x−1 equation (T(−m) = −T₋₁(m), checked to 10⁵). So 3x+1 on the negative integers gives 0/1 solutions holomorphic on |z| > 1 with natural boundary, f₋₁,₁, f₋₁,₅, f₋₁,₁₇ (BL Thm 1.3). Any argument blind to positivity proves a falsehood: B1 in analytic form.
  3. **Inhomogeneous solutions.** L[f_{1,m}] = z^{3m} exactly (checked m = 3, 5, 7, 16), and f_{1,5}, f_{1,16} have natural boundaries unconditionally (BL Thm 1.2). Propagating regularity through the equation is insensitive to an entire right-hand side, and there is no regular seed point.
- **Opfer (2011)** [pre; issuu copy read through a text tool, not the official PDF]. Thm 2.4: Collatz ⟺ ker U ∩ ker V = span{1, z/(1−z)}. Conclusion 4.18 rests on Thm 4.17, "Regardless of the start value 2ℓ > 8, the annihilation algorithm will always end with 2ℓ = 8", proved in full as: "Every start value 2ℓ > 8 defines a vertex of the graph and because of the tree structure it always ends at 2ℓ = 8." Unique downward neighbours ("Going from a vertex (2n, l) to a lower level is unique…") give only a forest, whose chains may be infinite (a divergent orbit) or end at another root (a cycle). By the coefficient identity the chains are the equations η_m = η_{T(m)}, so "every chain ends at 8" is the conjecture. **The gap:** the analytic reformulation was turned back into the combinatorial statement, which was then assumed.
- **Bonus lemma** [P]. Bell–Lagarias (arXiv v1, §7) call it open whether h_n(w) = Σ T^m(n)w^m can be rational for a divergent trajectory. It cannot. y_m = 2x_{m+1} − x_m is 0 when x_m is even and 2x_m + k ≠ 0 when x_m is odd (any 3x+k, k odd). If h_n is rational, y is a linear recurrence; by SML its zero set (the even steps) is eventually periodic, so the orbit is. If h_n is only D-finite, the zero set of the P-recursive y is a finite union of progressions plus a set of Banach density 0 (BGT15 Thm 1.4, as quoted in BCH): **a D-finite orbit series forces a zero-entropy parity sequence.** (Journal version not checked.)

**(2) Modern rationality criteria.** Each needs (A) continuation to a domain of (adelic) conformal size > 1 (Borel–Pólya, Pólya–Bertrandias, Borel–Dwork, André/Bost/Bost–Charles [mem], Calegari–Dimitrov–Tang: dim H(φ) ≤ e∫log⁺|φ|/log|φ′(0)| needs |φ′(0)| > 1); or (B) D-finiteness (Bézivin; van der Poorten–Shparlinski and Bell–Chen; Bell–Nguyen–Zannier I–III; Bombieri–André global relations, which need G-functions [mem]); or (C) interpolation of the coefficients by an entire function of small type (Carlson; Pólya's integer-valued entire functions; Wigert, Le Roy–Lindelöf [mem]). **For both siblings each hypothesis is equivalent to the conclusion:**
- (A) by Lemma D or Pólya–Carlson plus Schwarz's lemma: with a natural boundary every admissible φ maps D into the disc, so |φ′(0)| ≤ R;
- (B) because a D-finite series with coefficients in ⟨2⟩ ∪ {0}, or in a finite set, is rational;
- (C) because an integer-valued entire function of type < log 2 is a polynomial, and small type gives continuation.

At size exactly 1 the criteria are false without extra structure. CDT24 §2.1 exhibit infinitely many Q(x)-independent algebraic examples, and a non-algebraic one, at the borderline α = 1/16. Their unbounded-denominators proof crossed it using Nevanlinna's second main theorem, the congruence subgroup property of SL₂(Z[1/p]) and the uniformisation of C∖μ_N, for modular functions, which continue along every path avoiding finitely many points; Collatz series, with natural boundaries, have nothing comparable. Bombieri–André concerns relations valid at all places, whereas F(1/3) = −n holds 2-adically and fails at ∞, automatically by (a).

The one hypothesis Collatz might supply is growth, and growth gives no continuation: Σz^{2^k} has density zero and a natural boundary. The only growth statement that works is a counting statement. A nonempty exceptional set E contains a component, hence the backward tree of some a ≡ 2 (mod 3), and Krasikov–Lagarias' x^{0.84} bound (recorded in approaches.md §3) gives g_E(r) ≫ (1−r)^{−0.84}. So g_E(r) = o((1−r)^{−0.84}) implies Collatz, which is just "E(x) = o(x^{0.84})" in Abelian form. **Correction to arithmetic.md §7:** its key lemma |g(re^{iθ})| = o((1−r)^{−1}) on an arc is not "stronger than density zero". With non-negative coefficients, density zero implies it on the whole circle, and it does not imply continuation.

## 4. Frontier assessment
The method cannot prove a positive-entropy statement, or any statement: its engine (continuation → Hankel decay → H_N = 0) only runs on periodicity. By Lemma D, every non-periodic itinerary with a limiting frequency gives a natural boundary, for 3x+1, 5x+1 and YAH's H alike.
- **Smallest test case, YAH 4.14 (h⁺ = 0.321).** baby_collatz.md §2 gives m = −Σ_{E-steps} 2^{B_t}/3^{A_t+2}, so the H-series Σ 2^{B_t}u^{A_t+2} again has R·R₂ = 1. Because A_t strictly increases, SML makes "rational ⟹ eventually periodic itinerary" immediate. So every non-periodic itinerary gives a natural boundary, and the method has no input.
- **When h⁺ = 0**, rationality comes free from combinatorics (finitely many growing words), so the method adds nothing there either.
- **Support for the lead's hypothesis** [P]: holonomic inputs force zero entropy (bonus lemma; and by Bézivin, F_n D-finite ⟹ periodic). [H] Analytic-arithmetic criteria of this family can only "see" zero-entropy (quasi-periodic, automatic) itineraries.

## 5. Best next step
Retire shortlist #5 and #9. The only non-tautological datum in the two-place picture is that the 2-adic value −F_n(1/3) is a rational integer, which is Bernstein's 2-adic statement; it belongs to #4 ("past determines present"). Keep four tools: Lemma D; the SML parity lemma (settles Bell–Lagarias' remark and gives method #10 "holonomic ⟹ zero entropy"); the BM coefficient identity; and its two unconditional obstructions as a screening test (an analytic Collatz argument must fail for the outer 3x−1 equation and for L[h] = z^{3m}).

## Sources opened
- Bell–Lagarias, arXiv 1408.6884, Acta Arith. 170 (2015) [ref; full text read].
- Lagarias, annotated bibliography I, arXiv math/0309224, items 20–21 on Berg–Meinardus (Results Math. 25 (1994); Rostock Math. Kolloq. 48 (1995)) [ref, read through the annotations]. Bibliography II (math/0608208) and the overview (2111.02635) were opened; neither mentions Opfer. Rostock abstract page for BM 1995.
- Opfer, Hamburger Beiträge 2011-09, issuu.com/qount-it/docs/collatzconjecture [pre, read through WebFetch]. Withdrawal notices: i-programmer.info/news/112-theory/2525; experimentalmath.info blog post 1321.
- Calegari–Dimitrov–Tang, arXiv 2408.15403 (§§1.2, 2.1–2.2) and 2109.09040 (abstract) [pre].
- Bell–Chen–Hossain, arXiv 2005.04281, Algebra Number Theory 15 (2021) [ref]; §6 is my source for Pólya 1921 and Bézivin 1986.
- Bell–Nguyen–Zannier, arXiv 1905.06450 and 2205.02145; Bell–Chen–Nguyen–Zannier, arXiv 2306.02590 [pre, abstracts].
- Project notes: baby_collatz.md, approaches.md, arithmetic.md, lead_checks.py.
- [mem]: Pólya 1928, Kronecker's criterion, Carlson, Pólya's integer-valued entire functions, Bombieri–André, BGT15.
