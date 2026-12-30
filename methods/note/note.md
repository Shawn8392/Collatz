# Parity words of Collatz orbits at the entropy frontier: four small results

*Draft for expert checking, 25 December 2026. Prepared by AI agents (Claude) in a methods-only project; not refereed. Nothing here proves the Collatz conjecture or any open statement it implies. Status tags: [proved] = complete proof given here; [sketch] = argument with a stated gap or an unchecked external input; [checked numerically] = saved computation, not a proof. [pre] marks an input taken from a preprint and not re-proved by us.*

## Abstract

We record four small results on parity words of the Collatz map T. R1 extends Dubickas's 2009 complexity bound for divergent orbits: a pairwise form that excludes the Thue–Morse word (E1); a version for rational starting points, so Φ(w) is irrational for Sturmian w (E2); a refinement by the actual growth rate (E3); and a sketch, with a stated gap, that Φ(w) is transcendental for Sturmian w (E4). R2: if the bad set of a residue statement has h+ > 0, no certificate of two stated forms built from bit length, top bits, residues, finitely many 2- and 3-adic valuations and bounded lookahead exists. R3: El Jaouhari's Question A is a two-block parity statement whose real side is vacuous, and, numerically, the real-side entropy of its window family becomes positive where Dubickas's method stops. R4 is a computational benchmark with matched controls.

## 1. Introduction

Many problems around 3x+1 are *two-base problems*: a set of itineraries is defined 2-adically, by parities, and one asks whether it contains an integer, rational or algebraic point. Let T(x) = x/2 for even x and (3x+1)/2 for odd x. The parity word s(x) = (T^t(x) mod 2)_{t≥0} gives a bijection Z_2 → {0,1}^N (Terras; Lagarias); following López and Stoll we call its inverse Φ. Our yardstick is h+(X), the largest entropy of an ergodic measure on a shift X whose itineraries do not shrink on average (Section 2); for full Collatz h+ = 0.950 bits per T-step. In the pointwise exclusion theorems of this kind that we found, either the bad set has h+ = 0 or the sharp constant sits where h+ becomes positive (Section 4).

## 2. Setting and notation

- x_t = T^t(n), s_t = x_t mod 2, a_t = s_0 + … + s_{t−1}, G(t) = a_t·log_2 3 − t, γ+ = limsup G(t)/t.
- p(m) is the number of distinct length-m factors of s. For t_1 < t_2, λ(t_1, t_2) is the length of the longest common prefix of the suffixes of s at t_1 and t_2.
- A word u of length p with b ones is *expanding* if 3^b > 2^p. Along u, T^p(x) = (3^b·x + c_u)/2^p, and the periodic point is Φ(u^∞) = c_u/(2^p − 3^b) ∈ Q.
- Weights g(1) = log_2(3/2), g(0) = −1. For a shift X, h+(X) = sup{h(μ) : μ ergodic on X, ∫g dμ ≥ 0}, in bits per T-step. For a subshift of finite type it is computed on each strongly connected component (SCC) of its graph.
- P(S), for S ⊆ Z/2^k: every positive integer's T-orbit reaches 1 or visits S mod 2^k. Its bad set X_S (parity words of 2-adic points whose orbits never meet S mod 2^k) is of finite type. For a set B of words of length 3, P(B) says that no positive integer has a T-parity word in B^N.

**Lemma 0** (Terras 1976; Everett 1977) [proved]. For x, y ∈ Z_2, x ≡ y (mod 2^k) if and only if s_t(x) = s_t(y) for all t < k. So if the parity words agree for exactly λ steps, then v_2(x − y) = λ.

*Proof.* (⇒) By induction: equal parities, and T(x) ≡ T(y) (mod 2^{k−1}). (⇐) With equal first k parities, T^k(x) = (3^a·x + c)/2^k and T^k(y) = (3^a·y + c)/2^k with the same a and c, so x − y = 2^k·(T^k x − T^k y)/3^a. ∎

Also T(x) + 1 ≤ (3/2)(x + 1) for x ≥ 0, so x_t + 1 ≤ (3/2)^t·(n + 1).

## 3. Results

### R1. Extensions E1–E4 of Dubickas's complexity theorem

**Theorem 1.0** (Dubickas 2009, Thm 5; explicit form) [proved]. If n ≥ 1 has an orbit that is not eventually periodic, then for every m ≥ 1

```latex
p(m) \;>\; \frac{m - \log_2(n+1)}{\log_2(3/2)} \;\approx\; 1.70951\,\bigl(m - \log_2(n+1)\bigr).
```

*Proof.* Among the factors of length m at times 0, …, p(m), two coincide, at t_1 < t_2 ≤ p(m). By Lemma 0, 2^m divides x_{t1} − x_{t2} ≠ 0, so 2^m < max(x_{t1}, x_{t2}) + 1 ≤ (3/2)^{p(m)}(n + 1). ∎

*Prior work.* Dubickas states p(m) > 1.70951129·m for large m; his Theorem 3 gives liminf p(m)/m ≥ log q/log(p/q) for x_t = ⌈p·x_{t−1}/q⌉, which includes Mahler's 3/2 map. Douzi (HAL, Oct 2026) independently proves the explicit form (his Thm 2.3) and notes the Sturmian exclusion (Remark 2.5), without citing Dubickas. Stephan (arXiv 2607.11648, Remark 2.11) credits Dubickas with this floor; his superlinear bound for the explicit nearest-integer word of (3/2)^n uses the p-adic subspace theorem and has no analogue for a hypothetical orbit. An unrefereed rStation forum post (Oct 2026; claim not checked by us) asserts that a rational whose parity word codes a primitive-substitution fixed point has an eventually periodic orbit; if correct, it covers the Thue–Morse and substitutive Sturmian (e.g. Fibonacci) cases of the corollaries below. We found E1–E4 neither in these sources nor in Lagarias's annotated bibliographies (searched); this was not a systematic search.

**E1. Pairwise form** [proved]. For n ≥ 1 and t_1 < t_2 with λ = λ(t_1, t_2) finite, v_2(x_{t1} − x_{t2}) = λ and λ < log_2(n+1) + t_2·log_2(3/2).

*Proof.* Lemma 0 gives v_2 = λ, so x_{t1} ≠ x_{t2} and max(x_{t1}, x_{t2}) ≥ 2^λ + 1; and max + 1 ≤ (3/2)^{t2}(n+1). ∎

No divergence hypothesis is needed; the log term is necessary (n = 2^k − 1 has λ(0, 1) = k − 1).

*Corollary (Thue–Morse)* [proved]. No positive integer has as parity word the Thue–Morse word τ, its complement, or a word that agrees with either from some time t_0 on. *Proof.* Cut τ into blocks μ^k(0), μ^k(1) of length 2^k. The block sequences at positions 0 and 3·2^k begin 011 and 010, so λ(0, 3·2^k) = 2^{k+1}. For a word agreeing with τ (or its complement) from t_0 on, apply E1 to x_{t0} with t_1 = 0, t_2 = 3·2^k: it would need 2^{k+1} − t_0 ≤ λ < log_2(x_{t0} + 1) + 1.7549·2^k, false for large k. ∎ Theorem 1.0 misses τ, since p_τ(256) = 766. Sturmian words (p(m) = m + 1) and the period-doubling word (p(2^k) = 1.5·2^k) are already excluded by Theorem 1.0.

**E2. Rational starting points** [proved]. Let x = u/v with v odd and orbit not eventually periodic. The numerators follow u ↦ u/2 or (3u + v)/2, and

```latex
|u_t| + v \le (3/2)^t(|u|+v), \qquad
\lambda < 1 + \log_2(|u|+v) + t_2\log_2(3/2), \qquad
p(m) > \frac{m - 1 - \log_2(|u|+v)}{\log_2(3/2)}.
```

*Proof.* Each branch satisfies the growth bound, since |3u + v|/2 + v ≤ (3/2)(|u| + v). By Lemma 0, 2^λ ≤ |u_{t1} − u_{t2}| < 2·(3/2)^{t2}(|u| + v). Then apply the pigeonhole step of Theorem 1.0. ∎

*Corollary* [proved]. Φ(w) is irrational for every Sturmian w; more generally for every w that is not eventually periodic and has liminf p(m)/m < 1/log_2(3/2), or has λ(t_1, t_2) ≥ c·t_2 for infinitely many pairs, for some c > log_2(3/2) (Thue–Morse: c = 2/3). López and Stoll (Integers 9 (2009) A13) wrote that "it is unknown if there exists any aperiodic v with an eventually periodic Φ(v)" (quoted from our working notes, which read the paper through a summarizing tool; wording not re-verified). The corollary answers this for the classes above. In full, the question asks for a rational with odd denominator whose orbit is not eventually periodic, i.e. a counterexample to Lagarias's periodicity conjecture [not checked].

**E3. Growth refinement** [proved]. If n ≥ 1 has an unbounded orbit, then

```latex
\log_2 n + G(t) \;\le\; \log_2 x_t \;\le\; \log_2 n + G(t) + \log_2(t+1) \qquad (t \ge 0),
```

so γ+ = limsup (log_2 x_t)/t ≥ 0, and liminf p(m)/m ≥ 1/γ+ (read as ∞ if γ+ = 0).

*Proof.* The values x_t are distinct. Write x_t = 2^{G(t)}·Q_t with Q_0 = n. An even step fixes Q. An odd step gives x_{t+1} = 2^{G(t+1)}Q_t + 1/2, so Q_{t+1} = Q_t·(1 − 1/(2x_{t+1}))^{−1}, and 0 ≤ ln(Q_{t+1}/Q_t) ≤ 1/x_{t+1} because x_{t+1} ≥ 2. These x_{t+1} are distinct integers ≥ 2, so ln(Q_t/n) ≤ 1/2 + … + 1/(t+1) ≤ ln(t+1), which gives the display. Hence max_{t≤T} log_2 x_t ≤ (γ+ + ε)T + C_ε, and the pigeonhole step gives m < (γ+ + ε)p(m) + C_ε. ∎

So a divergent orbit either has limsup (log x_t)/t > 0 or has p(m)/m → ∞. *Example* [proved]. In Yolcu–Aaronson–Heule's Conjecture 4.14 (orbits avoiding 5 and 7 mod 8), every 1 is followed by 01 or 10. Cutting a window greedily into triples that start with 1 (two ones each) and single 0s shows that a window of length L has at most (2L + 4)/3 ones, so G(t) − G(t′) ≤ γ(t − t′) + (4/3)log_2 3 with γ = log_2(9/8)/3 ≈ 0.0566. With the display, the pigeonhole step gives m < log_2 n + γ·p(m) + 2.12 + log_2(p(m) + 1). So a divergent orbit that avoids 5 and 7 mod 8 from time 0 has p(m) ≥ 17.65·m − O(log n + log m). Douzi's Thm 3.2 keeps the worst-case factor 3/2 per step (our reading).

**E4. Transcendence** [sketch]. *Claim:* Φ(w) is transcendental for every Sturmian w.

*Sketch.* Suppose α = Φ(w) is algebraic. For a repetition t_1 < t_2 = t_1 + p with agreement λ, let U = w[0, t_1), V = w[t_1, t_2), a = #1(U) and b = #1(V). Then ρ = Φ(UV^∞) = P/Q with Q = 3^a(2^p − 3^b), and |α − ρ|_2 ≤ 2^{−(t2+λ)}. Apply Schlickewei's p-adic subspace theorem [not checked; as quoted by Adamczewski–Bugeaud] with S = {∞, 2, 3} to x = (3^a·2^p, 3^{a+b}, P). At the place 2 use the forms X_1, X_2 and α(X_1 − X_2) − X_3; at 3 and ∞ use X_1, X_2, X_3. The S-units cancel, and the product of the nine forms is at most |P|·|P|_3·2^{−(t2+λ)}. Suppose

```latex
t_2 + \lambda - \log_2\bigl(|P|\,|P|_3\bigr) \;\ge\; \varepsilon \log_2 H(x)
```

for infinitely many repetitions with p → ∞. Then infinitely many of the x lie on one plane z_1X_1 + z_2X_2 + z_3X_3 = 0, with z_3 ≠ 0 because 2^p/3^b never repeats. Hence ρ → z_2/z_3 2-adically, so α = z_2/z_3. Moreover ρ − α = −(z_1 + z_2)·2^p/(z_3(2^p − 3^b)), and the precision 2^{−(t2+λ)} with λ → ∞ forces z_1 + z_2 = 0. So ρ = α, and w = UV^∞ is eventually periodic, a contradiction.

*Sturmian input, and the gap.* For slope θ, put g = max(θ·log_2 3 − 1, 0) ≤ log_2(3/2). Balance gives log_2 H ≤ (1 + g)t_2 + O(log t_2), and |P| ≤ H. So the condition holds once λ ≥ (g + ε(1+g))t_2 + O(log t_2). Our working notes claimed λ ≥ 1.5·t_2 for every Sturmian word; that holds for characteristic words (Fibonacci: λ/t_2 → 1.618) but not for every intercept. What we can show is weaker. For each convergent denominator q_n, the disagreements w_k ≠ w_{k+q_n} should come in adjacent pairs at least q_{n+1} − O(1) apart, by the three-gap and best-approximation properties. If k_0 is the first one and β = q_{n+1}/q_n, then λ(0, q_n) = k_0 and λ(k_0 + 2, k_0 + 2 + q_n) ≥ q_{n+1} − O(1). One of the two ratios λ/t_2 is therefore ≥ (√(1+4β) − 1)/2 − o(1) ≥ 0.618 − o(1) > log_2(3/2) = 0.585, so a small ε works. **Gap:** the pair-spacing step is not written out in full, and the margin is only 0.033. Numerically the pair structure held in all 226 (slope, scale) cases tested, with smallest ratio 0.616 [checked numerically]. Even if correct, E4 excludes no integer or rational start beyond E1–E2, and it is not López–Stoll's transcendence question (a real-valued function).

*What is new in R1, to our knowledge.* Theorem 1.0 is Dubickas's, and Douzi rediscovers its explicit form and the Sturmian case. E4 follows the subspace-theorem scheme of Adamczewski–Bugeaud for b-ary expansions. New, and small: E1, E2 with its López–Stoll corollary, E3, and the adaptation of the scheme to Φ (subject to the gap above).

### R2. The splicing barrier

Fix S ⊆ Z/2^k. A step u → T(u) is *admissible* if u mod 2^k ∉ S. A *feature map* of type (K, J, M, A), with A a finite set of integer pairs (a, b), a ≠ 0, is

```latex
\Psi(u) = \Bigl(\ell(u),\ \mathrm{top}_K(u);\ \bigl(T^j u \bmod M,\ v_2(a\,T^j u + b),\ v_3(a\,T^j u + b)\bigr)_{0\le j\le J,\ (a,b)\in A}\Bigr),
```

with ℓ(u) the bit length and top_K(u) the top K bits; Ψ′ omits ℓ and top_K. A *Ψ-certificate* for P(S) is either (i) a map F from feature vectors into a well-founded order with F(Ψ(Tu)) ≺ F(Ψ(u)) on every admissible step with u ≥ U; or (ii) a real F(r, ω), non-decreasing in r, and δ > 0, with F(log_2 Tu, Ψ′(Tu)) ≤ F(log_2 u, Ψ′(u)) − δ on every admissible step with u ≥ U. Form (ii) covers potentials such as log u + φ(u mod M) + (valuation terms).

**Theorem R2** [proved]. If h+(X_S) > 0, then P(S) has no Ψ-certificate of any type. Equivalently, for every such F, the admissible steps at which F fails to decrease (by δ, in form (ii)) are not contained in any {u < U}.

*Proof.*

1. **Expanding words.** Some SCC C of the graph of X_S carries an ergodic measure of positive entropy with ∫g ≥ 0, so C is not a single cycle. The maximum of ∫g over invariant measures on C is a maximal cycle mean, which is ≥ 0, hence > 0 because no cycle has mean 0 (3^b ≠ 2^p). So C contains a primitive expanding cycle c and a closed walk d through a vertex of c that is not a power of c, and the words c^j d (j large) are distinct, primitive (Fine–Wilf) and expanding, with periodic words in X_S. Their periodic orbits in Z_2 are pairwise disjoint, so all but finitely many avoid the zeros −b/a. Fix such a word w (length p, b ones) and put r = Φ(w^∞). Its denominator 2^p − 3^b is prime to 6.
2. **Pinned features.** Let y be a period start of an integer that has followed w for N periods and will follow it for R more. For j ≤ J, T^j(y) ≡ T^j(r) (mod 2^{Rp−j}). Along w, T^j(z) − T^j(r) = (3^{b_j}/2^j)(z − r), where b_j counts the ones among the first j letters, so |y − r|_3 ≤ 3^{−bN}. For R and N large, every v_2 and v_3 entry of Ψ′(y) equals the finite valuation at the corresponding point of r's orbit, and Ψ′(y) lies in a finite set Ω.
3. **Restart.** Let ℓ = ℓ(y), M = 2^e·3^f·M′ with gcd(M′, 6) = 1, and μ = 3^t·M′, where t exceeds f and every pinned 3-adic valuation. If 2^{N′p}μ ≤ 2^{ℓ−K}, the Chinese remainder theorem gives y′ with the top K bits of y, y′ ≡ y (mod μ) and y′ ≡ r (mod 2^{N′p}). Then y′ follows w for N′ periods. For j ≤ J, T^j(y′) and T^j(y) come from the same affine map, and 2 is invertible mod μ, so T^j(y′) ≡ T^j(y) (mod μ) and Ψ(y′) = Ψ(y). For form (ii), take y′ ∈ [y − 2^{N′p}μ, y] with 2^{N′p}μ ≤ y/2; then Ψ′(y′) = Ψ′(y) and y′ ≤ y. N′ can be taken ≥ (ℓ − K − log_2 μ)/p − 1, which tends to ∞ with ℓ.
4. **Splicing.** Start from a large y_1 following w. Take as junction e_1 a period start with R periods left, and restart from y_2 := e_1′ by step 3. Repeat, crossing at least ⌈1/log_2(3^b/2^p)⌉ + 1 periods per chain, so that period starts never decrease across restarts. All steps are admissible and all values are ≥ 2^{−p−1}y_1 ≥ U.
   - In form (i), F(Ψ(y_1)) ≻ … ≻ F(Ψ(e_1)) = F(Ψ(y_2)) ≻ … is an infinite descent.
   - In form (ii), F(log_2 e_k, Ψ′(e_k)) ≤ F(log_2 y_1, Ψ′(y_1)) − δ·(steps so far) → −∞. But log_2 e_k ≥ log_2 y_1 and Ψ′(e_k) ∈ Ω, so it is at least min over ω ∈ Ω of F(log_2 y_1, ω). ∎

*Remarks.*
1. The argument was first written for the reduced map G of test problem (b) (Section 4); the general version above is our re-derivation. It was checked on an explicit instance: w = A^{10}B; Ψ = bit length, top 16 bits, u mod 2^{30}, u mod 3^6·5005, and v_2, v_3 of u, u + 12 and 5u − 36 at G^j(u), j ≤ 3. All 40 junctions matched, over 2,684 forced steps [checked numerically, re-run].
2. Only infinitely many expanding periodic words in X_S are used. For residue statements that is equivalent to h+ > 0.
3. Not covered: valuations at primes ≥ 5, lookahead growing with ℓ, and features reading Θ(ℓ) bits (top bits up to (1 − ε)ℓ work with shorter chains [sketch]). Records over a horizon of ℓ/3 blocks, history features (n, a_n, records) and non-monotone F(log_2 u, ·) all reduce to stopping-time bounds, i.e. to the problem itself.

*Prior work and what is new.*
- **The finite-state dichotomy** for residue statements is known: Nashida (Zenodo, Oct 2026, Part I: "entangled" maps admit no staged valuation certificate) and fourier_wren (rStation paper 32, Thm B, as we read it: finite-state drift certificates exist iff h+ ≤ 0). Both are AI-assisted and unrefereed; we read the READMEs and paper pages, not every proof.
- **Other certificate classes.** Barriers for matrix-interpretation and arctic rankings appear in Nashida's Part II and fourier_wren's paper 40. Sharpe's repository contains a Lean no-go for finite-state certificates (statement not checked by us).
- **New, to our knowledge:** the barrier beyond finite state, for unbounded 2- and 3-adic valuations, archimedean size (bit length, top bits, monotone dependence on log u) and bounded lookahead, for every residue statement with h+ > 0. The proof is by splicing.
- **Not new.** A continued-fraction computation for G gives no positive G-cycle with fewer than 72,658,931,539 blocks (given Barina's verification to 2^71) [checked numerically]. Hercher's computer-assisted bound for general cycles (his Cor. 29) already gives the same, so we claim nothing there.

### R3. The 9/8 window family

Following El Jaouhari (rStation paper 368, v2, 16 Dec 2026) [pre], call ζ σ-admissible if ‖ζ(9/8)^n‖ ≤ σ for all n ≥ 0 (our reading of his definition). Question A asks whether 0 is the only 1/9-admissible real number, and Question B the same for 1/12. Let φ(x) = ⌈9x/8⌉, D = 8Z ∪ (8Z − 1), and let L(x) be the number of steps the φ-orbit of x stays in D. His Theorem 1 [pre]: Question A ⟺ L(x) < ∞ for every integer x ∉ {0, −1}.

**Proposition 3.1** [proved, given his Theorem 1]. Question A ⟺ P({101, 110}).

*Proof.* (a) Conjugacy (his Prop. 5, re-verified). For odd y put x = (y + 5)/2. Since φ(8j) = 9j and φ(8j − 1) = 9j − 1, the two branches correspond to y = 16j − 5 (parities 1101…) and y = 16j − 7 (parities 1011…). In both cases φ(x) = (T^3(y) + 5)/2. Both blocks begin with 1, so the word of y lies in {101, 110}^N iff every T^{3i}(y) is ≡ 9 or 11 mod 16, i.e. iff L(x) = ∞. (b) Reflection (his Lemma 2.2, re-verified). ρ(x) = −1 − x preserves D and commutes with φ there. It maps {x ≤ −2} onto {x ≥ 1}, and 1, 2 ∉ D. So some x ∉ {0, −1} has L(x) = ∞ ⟺ some x ≥ 3 does ⟺ some odd y ≥ 1 has its word in {101, 110}^N. ∎

Both blocks expand, so P({101, 110}) follows from the absence of divergent orbits. Here h+ = h_top = 1/3 bit per T-step [proved: every aligned block has two ones, so ∫g = (2·log_2(3/2) − 1)/3 > 0 for every invariant measure]. The conjugacy and reflection were also checked for all |x| ≤ 2·10^5 [checked numerically].

**Proposition 3.2** (the real side is vacuous at σ = 1/9) [proved]. Drop integrality: write ζ(9/8)^n = a_n + δ_n and keep only |δ_n| ≤ σ. Set s_n = [δ_n < 0] and f_n = s_n + 8δ_n; this is El Jaouhari's coding, in which 8a_{n+1} − 9a_n = s_{n+1} − s_n. Then

```latex
f_n = \sum_{k\ge0} s_{n+k}\,\frac{8^k}{9^{k+1}} \in [0,1],\qquad
|\delta_n| \le \sigma \iff \bigl(s_n=0,\ f_{n+1}\le 9\sigma\bigr)\ \text{or}\ \bigl(s_n=1,\ f_{n+1}\ge 1-9\sigma\bigr).
```

At σ = 1/9 both conditions always hold, so every s ∈ {0,1}^N is realized (up to the boundary convention for words ending in 1^∞). The real side is therefore the full 2-shift: 1 bit per 9/8-step, i.e. 1/3 bit per T-step = h+. For σ < 1/9 the word 01^∞ is excluded.

*Proof.* From δ_{n+1} = (9/8)δ_n − (s_{n+1} − s_n)/8 we get f_n = s_n/9 + (8/9)f_{n+1}. So δ_n = f_{n+1}/9 if s_n = 0, and δ_n = (f_{n+1} − 1)/9 if s_n = 1. ∎

So at Question A's window, methods that use only the real constraint (Flatto–Lagarias–Pollington, Dubickas) have nothing to work with.

**Proposition 3.3** (entropy curve) [checked numerically]. For σ < 1/16 the real-only system is a two-branch map with a hole. We count its words exactly (rational interval DP, length N = 800, each word required to survive 800 further steps):
- **Zero entropy below c*.** At every tested σ ≤ 0.06246925 the counts are polynomial (degree ≤ 6).
- **Positive entropy above c*.** At σ = 0.0624693 they grow exponentially, at about 0.04 bits per 9/8-step (a finite-N estimate; we expect the rate to tend to 0 as σ ↓ c*), and at 0.06248 at about 0.13.
- **Agreement with El Jaouhari's evaluation.** He gives the cascade of thresholds of Dubickas's method at 9/8 as 1/17, 9/145, 0.0624003, 0.0624562, … "with limit about 0.0624693"; his referee for v1 gives 0.062469253571… [pre]. Our threshold lies between 0.06246925 and 0.0624693, consistent with both.
- **Further values.** At σ = 1/16 the rate is log_2(9/8), attaining the lower bound of his Prop. 3. At 1/12 (Question B) it is about 0.99 (words of length 27).
- **Control.** The same code puts the 3/2 threshold between 0.2381 and 0.23812, matching Dubickas's 0.238117.

**Status on the σ-axis.**
- **σ < 9/145 ≈ 0.0621: proved** (El Jaouhari, Thm 2: σ < p/(p² + q²)) [pre, not re-proved]: 0 is the only σ-admissible number.
- **[9/145, c*): zero entropy, no written proof.** The real side has zero entropy (computed), and El Jaouhari reports that Dubickas's full method reaches about 0.06247. Below c* the real-side words look eventually periodic with periods 2^m (checked on length-24 windows only), which would let his eventual-periodicity lemma finish. We know of no written proof for this range.
- **(c*, 1/9]: positive entropy, open.** Every statement in this range is implied by Question A, hence by Collatz.

A proof for any σ > c* would be, to our knowledge, the first positive-entropy theorem in this Collatz-implied family.

*Remark* [sketch]. Test problem (b), P({100, 101}), has no window form of this kind: for its reduced map G (multipliers 9/8, 3/8), u_n = Λ_nζ − r_n with r_n = 12·[step n is 100] + r_{n+1}/λ_n, unbounded along runs of 100, and Λ_n depends on the word. We have no theorem excluding every window reformulation.

*What is ours.* Theorems 1–2, Props 3 and 5, Lemma 2.2 and the cascade are El Jaouhari's. Ours are the identification with the aligned-block family and its entropies; the full shift at σ = 1/9; positive real-side entropy already on (c*, 1/16) (his Prop. 3 gives entropy ≥ log(9/8) on [1/16, 1/2)); Question B's ≈ 0.99 bits; and the computed curve, which places the entropy threshold at the method's threshold to about seven digits. To our reading, neither he nor his referee locates where the entropy becomes positive. We read his v2 and the referee report through a summarizing tool.

#### R3 addendum: the first windows above c* (25 Dec 2026)

*Full statements and proofs: ai/leads/b98_proof.md (theorem) and ai/leads/b98_search.md (entropy and integer search). The Claude Doc version of this note is the current text.*

- **Coding** [proved]. For σ ≤ 1/9, a nonzero σ-admissible ζ gives a 0/1 word s with δ_n = (f_n − s_n)/8, f_n = Σ_k s_{n+k} 8^k/9^{k+1}, and integers y_n = 9a_n − s_n forming a φ-orbit with word S^{n+1}s. So Q(σ) ⟺ no integer x ∉ {0, −1} has its φ-word in X_σ = {s : s_n = 0 ⟹ f_n ≤ 8σ, s_n = 1 ⟹ f_n ≥ 1 − 8σ}.
- **Threshold** [proved]. c* = π(t)/64 = 1/16 − (1/144)·Π_{j≥0}(1 − (8/9)^(2^j)) = 0.0624692535712…, with t the Thue–Morse word and π(s) = Σ s_j (8/9)^(j+1). The same formula for 3/2 gives Dubickas's 0.238117.
- **Theorem 3.4** [proved in b98_proof.md; reviewed by the lead, not refereed]. Let ρ_K = π(τ^K(01^∞))/64 (ρ_3 = 0.0624780151, ρ_4 = 0.0624695208, ρ_5 = 0.0624692543, ρ_6 = c* + 9.3e−15). For K ≥ 3: Q(ρ_K) ⟺ A_K, where A_K says no integer has a φ-word made of the Thue–Morse blocks T_K, T̄_K. Hence "Q(σ) for some σ > c*" ⟺ "A_K for some K". For σ < c*, every word of X_σ is eventually periodic and Q(σ) holds (re-deriving the range El Jaouhari attributes to Dubickas 2006).
- **A_K** [proved]. A_K = P(S_K), S_K = {β(T_K), β(T̄_K)}, β: 0 → 110, 1 → 101; h+ = 1/(3·2^K). Equivalently, no odd N has an infinite orbit under N ↦ (9^M N ∓ D_K)/8^M, D_K = Π_{j<K}(9^(2^j) − 8^(2^j)).
- **Entropy** [checked numerically]. h(ρ_K) = 2^−K; on each window (ρ_{K+1}, ρ_K], h = 2^−K·H with H ∈ [1/2, 1] recurring (0.597, 0.694). At 0.0624693 the rate is 0.0434 bits per 9/8-step.
- **Integer search** [checked numerically]. 15 exact searches (x < 2^B, B ≤ 4200) match a random 2-adic model (obs/exp 0.998–1.0003) identically below and above c*: no evidence either way.
- **Verdict.** REFORMULATION. Every known tool stops at A_K: a 2-adic Cantor set of dimension 1/(3·2^K) that must contain no integer.

### R4. The one-class-apart benchmark [checked numerically; computational evidence, not a theorem]

In the family P({1, 7, x}) mod 16, h+ is 0 for x = 3, 9, 11 and 0.157, 0.233, 0.241 for x = 13, 5, 15. We ran Yolcu–Aaronson–Heule's own prover (natural matrix interpretations, CaDiCaL 1.5.2):
- **Controls.** x = 9 and x = 11 were proved at dimension 4, in 165 s and 330 s on one core. Each proof was re-checked in exact integer arithmetic by an independent verifier, which also rejects a corrupted copy. x = 3 was not proved: at dimension 4 it passed two stages and then timed out.
- **x = 13 not proved.** Nothing at dimension ≤ 3 (about 5 minutes per setting), nor at dimensions 4–5 in about 50 minutes of wall time (about 2 core-hours) with cube splitting, more than any control received.
- **x = 5 and x = 15 not proved.** Nothing at dimension ≤ 3.
- **Wider sweep.** 11 of 16 zero-entropy controls proved and 0 of 16 positive-entropy statements. No stage lowered a positive h+.

Timeouts are not non-existence proofs. The only complete negatives are "UNSAT at stage 1" boxes (dimension ≤ 2, entries ≤ 15); they hold for all positive cases but also for some controls. Every control is true: each SCC of its graph is either shrinking (all cycle means negative, so a finite check suffices) or a single cycle whose 2-adic point is a negative rational (project script control_truth.py, in the spirit of the Nashida/fourier_wren dichotomy). We did not check whether published residue tables (Monks et al. 2013, Perdume's Lean list) already contain the controls.

A method that proves neither x = 9 nor x = 11 is too weak; one that proves x = 13 does something no certificate covered by R2 can do.

## 4. The entropy-frontier observation

**Observation (a pattern, not a theorem).** In every pointwise exclusion theorem we found in the two-base family ("no integer, rational, algebraic or real point has its itinerary in X"), either h+(X) = 0 or the sharp constant is exactly where the relevant entropy becomes positive.

*Evidence* [checked numerically unless marked]:
- **Sharp real constants.** Flatto–Lagarias–Pollington's 1/3 and Dubickas's 0.238117 for ξ(3/2)^n, and Lu–Zheng's 11/27 for ξ(−3/2)^n [pre], are each the point where the entropy of the avoidance shift turns positive; so is the 9/8 family of R3.
- **Residue theorems.** Every one we tested has h+ = 0: all 306 in Tables 1–2 of Monks et al. 2013, the proved cases of Yolcu–Aaronson–Heule, Nashida's 7 and Perdume's 43 Lean-checked statements (with overlap).
- **Farkas's variant.** Its growing set is countable, so the ergodic h+ is 0 [sketch; argument in the project notes]; a finite-window estimate wrongly suggests a positive value.
- **Positive entropy** appears only in existence results (Akiyama–Frougny–Sakarovitch) and counting results, never in the pointwise ones we found.

*Counter-checks.*
1. The only positive-entropy exclusion of arithmetic points we found, Haynes's 2023 claim that totally real cubic irrationals are not badly approximable (arXiv 2310.12703), was withdrawn two days later.
2. The dimension version is false: Ridout- and Corvaja–Zannier-type theorems exclude algebraic points from limsup sets of positive Hausdorff dimension that carry no positive-entropy invariant measure.
3. The agreement on residue theorems is partly by construction: finite-state criteria certify only h+ = 0.
4. Zero entropy is not sufficient: Wu's orbit-closure conjecture is open although its exceptional set has dimension 0.

*Priors.* For residue statements and finite-state certificates the pattern is a theorem of Nashida and fourier_wren. We have not seen the general pattern stated elsewhere [not checked].

**Test problems at the frontier** (all implied by Collatz; h+ in bits per T-step):

| Statement | h+ |
|---|---|
| (a) every 3n+1 orbit hits 4, 7 or 13 mod 16 (T-form: hits 1, 4, 7 or 13) | 0.144 |
| (b) no T-parity word in {101, 100}^N; equivalently 2^{3m′+3}V′ = 3^{2m+1}V + 36 has no infinite chain of positive solutions (with side conditions fixing run lengths) | 0.164 |
| (c) Yolcu–Aaronson–Heule Conj. 4.14: every non-convergent orbit hits 5 or 7 mod 8 | 0.321 |
| R4: P({1, 7, 13}) mod 16 | 0.157 |

Value (a) is the smallest positive h+ among all 65,535 statements "every 3n+1 orbit hits R mod 16". Block families (e.g. figure-eights {101, 10^j}^N) give Collatz-implied statements with h+ down to 0.0034, with infimum 0 [checked numerically], so there is no smallest unsettled case.

**A second wall, for counting methods** [proved, given Barina and Krasikov–Lagarias]. Every n < 2^71 reaches 1 (Barina 2025). By Krasikov–Lagarias, Thm 6.1, each a with 3 ∤ a has at least x^{0.84} preimages n ≤ x for large x. A counterexample orbit contains such an a, and no preimage of it ever drops below 2^71. Hence Collatz holds if and only if, for infinitely many x, fewer than x^{0.84} numbers n ≤ x have orbits that never drop below 2^71. Mazur (ProofAtlas, 2026; Lean with two native_decide steps; unrefereed) raises the exponent to 0.9 for x ≥ x_0(a), with x_0(a) not effective; Sharpe's Lean-checked 0.8569 and 0.8676 concern the predecessors of 1 only. Fixed-threshold density theorems (Tao, Remark 1.4) allow δx exceptions; a power saving is the missing step.

## 5. Open questions

1. Prove that 0 is the only σ-admissible number for some σ ∈ (c*, 1/9], e.g. σ just above c*, where the real-side entropy is small (about 0.04 bits per 9/8-step at 0.0624693).
2. Prove P({1, 7, 13}) mod 16, or its cycle half or divergence half, or show it is as hard as a known open problem.
3. Does R2 extend to valuations at primes ≥ 5, or to lookahead J ≥ εℓ? What is the weakest feature class that escapes it without reducing to stopping times?
4. Is p(m)/m → ∞ for the parity word of every rational with odd denominator whose orbit is not eventually periodic (E3 gives this when γ+ = 0)? This would be a Φ-analogue of Adamczewski–Bugeaud's theorem on b-ary expansions.
5. For (b) with bounded run lengths (the typical-point regime), do S-unit or Pillai-type methods exclude infinite chains of the recursion?

## 6. References

[o] = opened by us or recorded as opened in the project files; [s] = read only through a summarizing fetch tool; [n] = not checked.

- Dubickas, On integer sequences generated by linear maps, Glasgow Math. J. 51 (2009) 243–252 [s, with verbatim fragments]. Dubickas, J. Number Theory 117 (2006) 222–239 [n; constant as quoted in Farhi, arXiv math/0611622, o].
- Douzi, Parity-word complexity and exponent growth in non-bounded Collatz orbits, HAL hal-05838324 (Oct 2026) [o]. Stephan, arXiv 2607.11648 [o]. rStation forum post "Automatic parity and every coded primitive fixed word" (Oct 2026) [n].
- López, Stoll, Integers 9 (2009) A13 [s]; arXiv 2101.12747 [o].
- El Jaouhari, rStation paper 368, v2 (16 Dec 2026), with the referee report of v1, rstation.ai/problems/collatz/papers/368 [s; re-fetched 24 Dec 2026].
- Lu, Zheng, arXiv 2603.16794 [o], for the statements of Flatto–Lagarias–Pollington, Acta Arith. 70 (1995) [n].
- Yolcu, Aaronson, Heule, An automated approach to the Collatz conjecture, arXiv 2105.14697, and github.com/emreyolcu/rewriting-collatz [o].
- Nashida, Parts I–II, Zenodo 10.5281/zenodo.23081447 and 10.5281/zenodo.23081491 [o: record pages, READMEs]. fourier_wren, rStation papers 32 and 40 [o]. Sharpe, github.com/msharpe248/collatz [o in the project files].
- Monks, Monks, Monks, Monks, Discrete Math. 313 (2013), arXiv 1204.3904 [o].
- Hercher, There are no Collatz-m-cycles with m ≤ 91, arXiv 2201.00406 [o]. Barina, J. Supercomputing 81 (2025), art. 810 [o].
- Krasikov, Lagarias, arXiv math/0205002 [o]. Mazur, ProofAtlas, 17 Jul 2026 [o]. Tao, arXiv 1909.03562 [o]. Lagarias, bibliographies arXiv math/0309224, math/0608208 [o].
- Haynes, arXiv 2310.12703 (withdrawn) [o]. Corvaja, Zannier, arXiv math/0403522 [o, abstract]. Wu, arXiv 1609.08053 [o]. Adamczewski, Bugeaud, arXiv math/0511674 [o in the project files].
- Akiyama, Frougny, Sakarovitch, Israel J. Math. 168 (2008) [zbMATH review only].
- [n]: Terras, Acta Arith. 30 (1976); Everett, Adv. Math. 25 (1977); Schlickewei's p-adic subspace theorem; Lagarias's periodicity conjecture; Farkas, Contemp. Math. 387 (2005); Ridout's theorem; Perdume, github.com/Perdume/proofworks PR 188.

## Appendix: checks re-run for this note

All checks are in /mnt/project-files/collatz/methods/note/checks/, and every re-run reproduced its saved output exactly.

| Script | Result |
|---|---|
| deep/theorem/check_theorem.py → rerun_check_theorem.txt | Lemma 0: 0 violations in 2,608,915 pairs; E1 slack ≥ 59 bits |
| deep/theorem/check_extensions.py → rerun_check_extensions.txt | E2: 0 failures in 19,966,249 pairs; p(m)/m = 2.99, 1.50, 1.004 |
| ai/leads/baker/chain.py (copy chain_copy.py) → rerun_chain.txt | R2 instance: 40/40 junctions matched |
| ai/leads/ninebyeight/run98.py → rerun_run98.txt | R3: polynomial counts at 0.06246925, exponential at 0.0624693 |
| note_checks.py → note_checks.txt (new) | Thue–Morse λ(0, 3·2^k) = 2^{k+1}, k ≤ 14; E3 identity exact (19,191 steps); 4.14 window bound (L ≤ 60); Sturmian ratio ≥ 0.616 (226 cases); Prop. 3.1 conjugacy (0 failures); Prop. 3.2 |
