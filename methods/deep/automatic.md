# Deep dive: automaticity and transcendence transfer (analogues.md §9)

*Agent "automatic", 23 Dec 2026 (resumed after an API cut-off). Scripts and outputs: `/mnt/project-files/collatz/methods/deep/automatic/`. Tags: [proved] proof given here, [checked] numerics in a saved script, [mem] not re-checked.*

**Correction (lead, 24 Dec 2026).** Theorem A(c) is not new: it is Theorem 5 of A. Dubickas, Glasgow Math. J. 51 (2009) 243–252, and his Theorem 3 covers Mahler's map. López–Stoll's "We have no proof" concerns their real function F, not the 2-adic Φ, so Theorem C does not answer it. See theorem/complexity_theorem.md.

## Verdict: PARTIAL
Proved, by an elementary argument: if a rational with odd denominator has an orbit that is not eventually periodic (for example, a divergent positive integer), then its parity word repeats more slowly than the orbit grows. Consequences: p(n) ≥ 1.709n − O(log n), no Sturmian word and no Thue–Morse or period-doubling coding can occur, and the p-adic subspace theorem upgrades the conclusion to "Φ(s) is transcendental". "Not automatic" is proved only for automatic words that repeat faster than the orbit grows; the general case needs a p-adic Mahler-method theorem that we did not find in the literature. The method is zero-entropy and cannot touch the frontier.

## Precise formulation
**Notation.**
- T(x) = x/2 or (3x+1)/2 on Z₂; s is the parity word; Φ(s) = −Σ 2^{d_i}3^{−(i+1)} (setup_check.txt).
- a_t = #{i<t : s_i=1}, and G(t) = a_t·log₂3 − t.
- λ(t₁,t₂) is the length of the common prefix of σ^{t₁}s and σ^{t₂}s.
- **Repetition rate:** c*(s) = limsup_t max_{t₁<t₂≤t} λ/t.
- **Growth rate:** γ⁺(s) = limsup G(t)/t ≤ γ₀ := log₂3 − 1 = 0.585.
- Bugeaud–Kim's exponent satisfies rep(s) = 1 + 1/c*(s) [proved, by unwinding their r(n)].

**Fact 1** (Terras/Everett). y ≡ y′ (mod 2^k) if and only if the first k parities of y and y′ agree.

**Lemma B** [proved]. If λ = λ(t₁,t₂) < ∞, then v₂(x_{t₁} − x_{t₂}) = λ exactly. This follows from Fact 1, since the next parities differ.

For x = u/v (v odd) with a non-eventually-periodic orbit, the numerators u_t are distinct and nonzero, and |u_t| ≤ |u|·2^{G(t)}·Π(1 + v/(3|u_j|)). Hence:
- λ(t₁,t₂) ≤ max(G(t₁),G(t₂)) + log₂|u| + (2v/3)·log₂(e·t₂) + 1;
- for positive integers, 1/3 replaces 2v/3.

Lemma B is exactly Liouville's inequality |n − ρ|₂ ≥ 1/(|n|Q + |P|) applied to the cycle-rational approximants ρ = Φ(WV^∞) = P/Q, with Q = 3^a(2^p − 3^b). The link is the identity nQ − P = 2^{t₂}(u_{t₁} − u_{t₂}).

**Theorem A** [proved]. Under the same hypothesis:
- (a) liminf a_t/t ≥ log₃2. This part is known: Lagarias 1985 and Monks–Yazinski 2004, as quoted by López–Stoll.
- (b) c*(s) ≤ γ⁺(s); equivalently, rep(s) ≥ 1 + 1/γ⁺ ≥ 2.7095.
- (c) p_s(n) ≥ (n − log₂|u| − (2v/3)·log₂(5n) − 1)/γ₀ ≈ 1.7095n for all n ≥ 8, and liminf p_s(n)/n ≥ 1/γ⁺. If γ⁺ = 0 (subexponential growth), then p(n)/n → ∞.

The lead's reading is therefore right once "average growth" is replaced by the *upper* rate γ⁺: Lemma B kills any s with λ ≥ c·t₂ infinitely often for some c > γ⁺, i.e. any s with rep(s) < 1 + 1/γ⁺.

**Corollaries** [proved]. None of the following is the parity word of a rational with a non-eventually-periodic orbit:
- (i) any word with liminf p(n)/n < 1.7095, in particular every Sturmian or quasi-Sturmian word (Bugeaud–Kim's rep ≤ √10 − 3/2 gives c* ≥ 1.51 directly);
- (ii) any non-erasing coding of Thue–Morse: r(2^m, t) = 5·2^{m−1} gives c* = 2/3 > γ₀, and the relevant prefixes are balanced, so the ratio survives coding;
- (iii) any non-erasing coding of period-doubling: λ(0, 2^j) = 2^j − 1, so c* = 1.

**Theorem C** [proved, assuming Schlickewei's p-adic subspace theorem as quoted in AB 2007].

*Statement.* Suppose s is aperiodic and has infinitely many repetitions with |V| → ∞ and t₂ + λ − log₂(|P|·|P|₃) ≥ ε·log₂H, where H = max(3^a2^p, 3^{a+b}, |P|). Then Φ(s) is transcendental in Q₂. This holds for every Sturmian s (λ ≥ 1.5t₂ beats log₂H − t₂ ≤ 0.585t₂ + O(log t₂)) and for Thue–Morse codings.

*Proof sketch.*
- Take the points (3^a2^p, 3^{a+b}, P), with S = {∞,2,3}.
- At the place 2 use the forms x₁, x₂, Φ·(x₁−x₂) − x₃; at the places 3 and ∞ use x₁, x₂, x₃.
- The S-units cancel, so the product of the nine forms is 2^{−(t₂+λ)}·|P|·|P|₃.
- If Φ(s) is algebraic, infinitely many points lie on one plane z₁x₁ + z₂x₂ + z₃x₃ = 0. Then z₃ ≠ 0 and ρ_k → z₂/z₃ = Φ(s).
- Since ρ_k − Φ(s) = −(z₁+z₂)·2^p/(z₃(2^p − 3^b)), the precision forces z₁ + z₂ = 0. Then ρ_k = Φ(s) and s = W_kV_k^∞, which is impossible.

**Conditional Theorem M** (Mahler route). This assumes a p-adic version of Philippon's lifting theorem; AF 2017, Thm 1.2, is archimedean only.

*Setup.* Let x = σ(x) be aperiodic, with σ k-uniform, and let s = τ(x), where τ is injective with blocks of common length L and common weight w.

*Structure [checked].* Φ(s) = h(α), where h(z) = Σ_q φ(x_q)z^q, α = 2^L/3^w, and φ(a) = Φ(block τ(a)). The letter series satisfy g(z) = M(z)g(z^k). By Fatou's theorem, h is a transcendental k-Mahler function, and |α|₂ = 2^{−L} < 1.

*Conclusion.* Assume p-adic lifting holds, α is regular, and two letters carry identical coefficients in every Q̄(z)-relation among 1 and the g_a. Lifting "Φ(s) = n" then forces φ to take equal values on those two letters, which is impossible. So Φ(s) is transcendental, whatever c* is.

## What was checked (scripts)
- **setup_check.txt.**
  - Φ formula: verified on 109 integers mod 2^256; cycle-rational formula verified on 300 words.
  - v₂ = λ: 0 failures over 3.2·10⁵ pairs on 15 orbits (integers, negative integers, rationals).
  - The explicit bound holds with slack ≥ 2.97.
  - Typical integer orbits: the longest repeated future is about 2log₂(steps), namely 18 and 25 steps, against a Lemma B allowance of 500+.
- **excluded.txt.** All pairs t₁ < t₂ < 8192, for 20 words. (The previous run hung; fixed.)
  - Excluded: Sturmian words at 7 slopes/intercepts; Thue–Morse codings (c* = 0.67 > γ⁺ ≤ 0.39); period-doubling (1.00); Rudin–Shapiro coded (0.51); Tribonacci coded (1.19; its complexity is 2n+1, so here the repetitions decide, not the complexity).
  - **Not** excluded: primitive 2-uniform morphisms with 4, 64 and 256 letters (c* = 0.36, 0.11, 0.065) and a 4-uniform one with 64 letters (0.085), against γ⁺ ≈ 0.29–0.39, and the Bernoulli control.
  - Borderline: the 16-letter morphism.
- **subspace_heights.txt, compare_bs.txt.**
  - log₂H ≈ (1+γ)t₂.
  - With reduced fractions, D_S − D_B ≤ 0.82 bits for every repetition with t₂ ≥ 64 in four words: there are no subspace-only exclusions.
  - Best ε: 4.4 for Sturmian, 0.22 for a Thue–Morse coding.
- **mahler_check.txt.**
  - The series identity and the Mahler relation hold mod 2^4096 for 5 automatic codings, including the 4 that Lemma B misses.
  - α is regular for all 5. This is rigorous: det M mod primes for small l, and a 2-adic argument beyond that.
  - Rational reconstruction gives log₂(shortest vector)/N ≈ 0.5, the generic value.
  - Part (d): n + S_t = 2^{−G(t)}u_t exactly. Real partial sums tend to κ − n (1 for n = 2^400 − 1); the 2-adic ones tend to −n.
- **relations_check.txt** (evidence only, degree ≤ 3). Only the trivial relation (1−z)Σg_a = 1 appears, except for the 64-letter 2-uniform word, which has 4 extra relations. Even there 55 letters share coefficients, so Theorem M's hypothesis still holds.
- **frontier.txt.**
  - 4.14 words and Collatz words: see Entropy below.
  - 5x+1 orbit of 7 (believed divergent): λ*(16384) = 24, and v₂ = λ on 2000 pairs. Theorem A is silent there, as it must be.

## Answers to the four questions
1. **Subspace fit.**
   - It fits. Q = 3^a2^p − 3^{a+b} is a difference of two S-units, and the nine forms are as in AB's p-adic Theorem 6.
   - But heights are inflated to 2^{(1+γ)t₂}, so AB-stammering (w > 1, |U|/|V| bounded) is **not enough**; one needs (w−1)/(1+|U|/|V|) > γ⁺.
   - For a *rational* target it is no stronger than Liouville. For the reduced fraction, D_S − D_B = log₂((|Q|+|P|)/(|P|·|P|₃)), which is ≤ 0.82 bits in every test, and D_S must still exceed ε·log₂H. It could win only if |P| ≪ |Q| or if 3 divides the reduced numerator. Its gain is transcendence (Theorem C).
   - AB's machinery has two halves: "algebraic ⟹ rational" (subspace or Mahler) and "rational ⟹ eventually periodic", which is trivial for b-ary expansions. For Φ the second half is Lagarias's Periodicity Conjecture (Rozier 2019), the Collatz-type core, and Lemma B is its Liouville-strength partial form. Mahler lifting excludes rational values directly, which is why Theorem M would beat Lemma B.
2. **Strongest class.**
   - Proved: c* > γ⁺, or lower density of 1s < log₃2. In complexity terms this is liminf p(n)/n < 1/γ⁺, with unconditional threshold 1.7095. For orbits with γ⁺ = 0 it covers all linear-complexity words.
   - Lemma B is sharp pairwise: v₂ = λ exactly, and the only slack is |Δu| ≤ 2max|u|.
   - Conditional: all constant-weight codings of automatic words.
   - Open: general automatic and morphic words.
   - YAH 4.14: γ⁺ ≤ log₂(9/8)/3 = 0.0566, so a counterexample needs T-parity complexity ≥ 17.65n.
   - **Cycles:** nothing. Lemma B is vacuous on periodic orbits, Φ(periodic) is rational by construction, and integrality of c_U/(2^p − 3^b) is an archimedean question for Baker bounds. B3 is not passed.
   - The same proof covers any map (m_ix + r_i)/d with gcd(m_i,d) = 1. For Mahler's ⌈3g/2⌉ map, γ⁺ = log₂(3/2), so no M-orbit of a positive integer has a Sturmian parity word.
3. **Novelty.**
   - We found no prior statement.
   - López–Stoll (Integers 9 (2009) A13) studied Φ(Sturmian), leaving aperiodicity unproved and transcendence with "no proof". Corollary (i) and Theorem C answer them.
   - Their arXiv 2101.12747 claims: liminf h/ℓ > log₃2 ⟹ Φ(v) irrational. That would be a *positive-entropy* pointwise theorem. Its proof infers 2-adic aperiodicity from irrationality of the *real* sum of the same series (eq. (15) and the line after it). Those two limits are unrelated, n versus κ − n (mahler_check (d)). As far as we can see the claim is unproven, and the frontier hypothesis survives.
   - Theorem A is elementary and may be folklore. Theorem M would be new.
4. **Entropy.** No.
   - E = {c* > γ⁺} is shift-invariant and null for every ergodic μ with h(μ) > 0. If λ ≥ ct₂, the prefix of length t₂ + λ compresses to about t₂ symbols, contradicting Brudno's theorem [mem].
   - Growing i.i.d. 4.14 words (P(E) = 0.72–0.9, entropy 0.16–0.32 bits/step) have λ*(16384) = 100–234, growing like log N. Growing Bernoulli Collatz words have λ* = 29–90. None is excluded; every Sturmian word is (frontier.txt).
   - The untouched measures have entropies up to h⁺ = 0.321 (4.14) and 0.950 (Collatz). The smallest test case, YAH 4.14, is not reached.
   - **Combination:** the method would finish any argument that *derives* self-similarity from divergence, as Christol's theorem does over F₂[t] (analogues §1). Over Z no such input exists, and B4 predicts random-looking itineraries. Kolmogorov complexity cannot substitute: every integer orbit's itinerary is O(log N)-compressible, convergent ones included.

## Frontier assessment
The method is zero-entropy. It converts "Φ(s) is a positive integer" into "no linear-scale self-repetition beating the growth rate", and adds transcendence for free. It cannot prove any avoidance statement with h⁺ > 0: not 4.14 (0.321), not 4.13, not Mahler's 3/2 problem (0.694), not Collatz (0.950). The lead's hypothesis stands.

## Best next step
Prove Theorem M's missing input: a **p-adic Philippon / Adamczewski–Faverjon lifting theorem** at a regular point with |α|₂ < 1. This is well-posed and not equivalent to Collatz.
- Related results exist: p-adic algebraic-independence results for Mahler-type lacunary series (Bundschuh–Nishioka 2004), and an ultrametric Nishioka analogue in positive characteristic (Fernandes, arXiv 1707.08033; title only).
- The proof ingredients (zero estimate, functional equation, one-place Liouville) look place-independent, but this is unchecked.
- Payoff: no rational has a constant-weight automatic parity word. A several-variable version (AF, arXiv 1809.04823; not opened) might reach all automatic words.
- Value for the full conjecture: nil, since it is still zero-entropy.

## Sources opened
- Adamczewski–Bugeaud, Ann. of Math. 165 (2007) 547–565, arXiv math/0511674 [ref]: Condition (∗)_w, Thm 5, p-adic Thm 6.
- Bugeaud–Kim, arXiv 1510.00279 [pre; Trans. AMS 2019 [mem]]: r(n), rep ≤ √10 − 3/2, Thue–Morse formula. Abstracts of 2003.10721 and 2106.11628 confirm the bound.
- Adamczewski–Faverjon, arXiv 1508.07158 [pre; Proc. LMS 2017 [mem]]: Thms 1.1, 1.2, 1.4, Cor 1.8.
- López–Stoll, Integers 9 (2009) A13 [ref] (WebFetch summary); López–Stoll, arXiv 2101.12747 [pre] (Thm 1, eq. (15)).
- Rozier, Integers 19 (2019) A8, arXiv 1805.00133 [ref] (Periodicity Conjecture).
- Lagarias, arXiv math/0309224 and math/0608208 (entry 67).
- Bundschuh–Nishioka, JTNB 16 (2004) 519–533 [ref] (abstract page).
- Bugeaud, *Distribution modulo one…* (CUP 2012): table of contents only (Ch. 8).
- [mem], not opened: Schlickewei's subspace theorem (as quoted in AB), Monks–Yazinski 2004, Lagarias 1985, Brudno 1983.
