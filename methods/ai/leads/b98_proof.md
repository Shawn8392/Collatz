# b98proof: Q(σ) just past c* = 0.0624692536 (9/8 family)

*Agent "b98proof", 24–25 Dec 2026. Methods only; nothing here proves Collatz, Question A, or Q(σ) for any σ > c*.
Scripts and outputs: leads/b98/proof/ (each `x.py` writes `x.txt`). VERSION 2 (final; resumed after a cut-off).*

Tags: [proved] proof given here; [checked] exact or numerical check; [ref]/[pre] refereed/preprint source; [mem] from
memory, not re-checked.

## Verdict
**REFORMULATION (exact, proved).** Just past c*, the family is equivalent to a chain of purely 2-adic statements.

> **Theorem.** For every K ≥ 3, Q(ρ_K) ⟺ A_K. Hence "Q(σ) holds for some σ > c*" ⟺ "A_K holds for some K".

- **ρ_K** = π(τ^K(01^∞))/64. This is b98search's σ_K.
  - ρ_3 = 0.0624780151, ρ_4 = 0.0624695208, ρ_5 = 0.0624692543, ρ_6 = c* + 9.3·10⁻¹⁵.
  - ρ_K − c* ≈ (B_∞/8)·(8/9)^(3·2^K), with B_∞ = 4.92·10⁻⁴.
- **A_K:** no integer has a φ-word that is a concatenation of the Thue–Morse blocks T_K and T̄_K (length 2^K).
  - A_0 is Question A, and A_{K−1} ⟹ A_K.
  - Every A_K is implied by Collatz.
- **A_K = P(S_K)** with S_K = {β(T_K), β(T̄_K)} and β: 0 → 110, 1 → 101. These are aligned T-blocks of length 3·2^K.
- **Entropy:** h+ = h_top = 1/(3·2^K) bits per T-step. That is 0.0417 at K = 3, and 0.0026 at K = 7, which is below the
  −17 figure-eight's 0.0034.

No real-side information is left over. At σ = ρ_K the real-side words are exactly "eventually periodic, or eventually
τ^K(anything)". So A_K is the Question A wall at block length 2^K: a 2-adic Cantor set of dimension 1/(3·2^K) against Z.
Every known tool is blocked (§5, §7).

## 0. Notation, dictionary, cascade
- **φ(x) = ⌈9x/8⌉** on D = 8Z ∪ (8Z−1), with letter [x ≡ 7 mod 8].
  - word(x) ∈ {0,1}^N is defined when the orbit stays in D.
  - φ is injective. Its fixed points are 0 (word 0^∞) and −1 (word 1^∞).
- **Real side.** For a word s, f_n(s) = Σ_k s_{n+k} 8^k/9^(k+1) ∈ [0,1] and π(s) = 8f_0(s) = Σ_j s_j (8/9)^(j+1).
  - X^real_σ = {s : s_n = 0 ⟹ f_n ≤ 8σ, and s_n = 1 ⟹ f_n ≥ 1 − 8σ}.
- **Dictionary** [proved; derivation in cascade.py's header]. Let σ < 1/9.
  - A nonzero ζ with ‖ζ(9/8)^n‖ ≤ σ for all n gives a sign word s ∈ X^real_σ and integers a_n with
    8a_{n+1} − 9a_n = s_{n+1} − s_n.
  - Then y_n = 9a_n − s_n is a φ-orbit with word(y_n) = S^(n+1)s, and y_n ∉ {0, −1}.
  - Conversely, an integer x ∉ {0,−1} with word w ∈ X^real_σ gives such a ζ ≠ 0: take a_n = (y_{n−1} + w_{n−1})/8
    for n ≥ 1, and δ_n from the word.
  - **So Q(σ) ⟺ no integer x ∉ {0,−1} has word(x) ∈ X^real_σ.**
- **Substitution.** τ: 0 → 01, 1 → 10. T_K = τ^K(0), T̄_K = τ^K(1), M = 2^K, and t is the Thue–Morse word.
- **Lexicographic sets.** X^lex_α = {s : S^n s ∉ (α, ᾱ) for all n}, with the open interval and α starting with 0.
- **Lorenz map** T(u) = 9u/8 for u ≤ 4 and 9u/8 − 1 for u > 4, on [0,8]. Along a word, u_n = π(S^n s) satisfies
  u_{n+1} = 9u_n/8 − s_n.
- **Kneading words.** α_K = τ^K(01^∞) = T_K T̄_K^∞, and ρ_K = π(α_K)/64 = |δ_0(α_K)|.
- **Cascade** (cascade.txt) [checked; exact rationals]. The level-k threshold max_n |δ_n| on T_k^∞ is
  1/17, 9/145, 665/10657 = 0.0624003, 0.0624562, 0.06246777, 0.06246922, …. This matches El Jaouhari's list.
- **Closed form for c*** [proved from Σ (−1)^(t_i) z^i = Π_j (1 − z^(2^j))]: c* = 1/16 − (1/144)·Π_{j≥0}(1 − (8/9)^(2^j))
  = 0.0624692535712.
  - The same formula for 3/2 gives 1/4 − (1/12)·Π(1 − (2/3)^(2^j)) = 0.238117, Dubickas's constant.

## 1. Main theorem
**Theorem 1.**
- **(a) Full shift.** For every K ≥ 0: τ^K({0,1}^N) ⊆ X^real_σ ⟺ σ ≥ ρ_K.
  - Proved for K ≥ 3 (§2.6). For K ≤ 8 it is also checked with exact rationals (obstruction.txt).
  - Hence Q(σ) ⟹ A_K whenever σ ≥ ρ_K. This holds for every K, including K ≤ 2.
- **(b) Renormalization.** Let K ≥ 3 and σ ≤ ρ_K. Then every word of X^real_σ is eventually periodic, or has a shift
  that is an aligned τ^K-word. Hence A_K ⟹ Q(σ).
  - The same holds with K = 2 for every σ < 1/16 [checked: kminus_check.txt].
- **(c) Equivalences.**
  - For K ≥ 3: Q(ρ_K) ⟺ A_K.
  - On [ρ_K, ρ_{K−1}] (K ≥ 4), and on [ρ_3, 1/16): A_{K−1} ⟹ Q(σ) ⟹ A_K.
  - ∃σ > c*: Q(σ) ⟺ ∃K ≥ 3: A_K.
- **(d) Below c*.** For σ < c*, every word of X^real_σ is eventually periodic, so Q(σ) holds. This reproves the known
  range.
- **(e) Entropy.** h(X_σ) ≤ 2^−K for σ ≤ ρ_K, with equality at ρ_K. h(c*) = 0. On [ρ_{K+1}, ρ_K], 2^K·h(σ) ∈ [1/2, 1].

## 2. Proof

### 2.1 Itineraries [proved]
Let σ < 1/16, so a = 64σ < 4. If s ∈ X^real_σ, then s_n = 0 forces u_n ≤ a < 4, and s_n = 1 forces u_n ≥ 8 − a > 4.
So s is the T-itinerary of π(s) (letter [u > 4]), and the orbit stays in [0,a] ∪ [8−a, 8]. It never meets 4.

### 2.2 Monotonicity [proved]
If u < v, then itin(u) ≤ itin(v).
- Both branches are increasing. Up to the first differing letter, both orbits use the same branch, so the order is kept.
- At the first difference, the smaller point has letter 0.

Used form: if s and s′ are itineraries of points that never hit 4, and s ≤ s′, then π(s) ≤ π(s′).

### 2.3 Lemma 1: one-step renormalization [proved; checked]
*If α ≤ τ(01^∞) = 011(01)^∞, every s ∈ X^lex_α is 0^∞, 1^∞, or has a shift in τ({0,1}^N).*

Proof.
1. A suffix that starts with 0 is < ᾱ, so it must be ≤ α.
2. Hence 0111 never occurs.
3. After an occurrence of 011, the next letters x satisfy x ≤ (01)^∞. So x = (01)^∞ or x = (01)^j 00….
   Dually, after 100 comes (10)^∞ or (10)^j 11….
4. So after the initial run, each double run (00 or 11) is followed by an even number of single letters, and then by the
   opposite double run (or by alternation forever).
5. Pair the letters starting at the second letter of the first double run: every pair is 01 or 10.
6. If no double run follows the initial run, s is 0^r(10)^∞, 1^r(01)^∞, or constant. ∎

Check (reduction_check.txt (b)):
- All 2^20 words of length 20: 7122 respect the hole, and none violates the parsing claim.
- Control α = 011011 0^∞ (just above the hypothesis): 1422 violations among length-16 words, as it should be.

### 2.4 Lemma 2: substitution [proved]
τ is strictly order-preserving and commutes with complement.
- **(i)** For every α′: τ(y) ∈ X^lex_{τ(α′)} ⟹ y ∈ X^lex_{α′}. This uses the even shifts S^(2n)τ(y) = τ(S^n y).
- **(ii)** If α′ starts with 01, the converse also holds. An odd shift S^(2n+1)τ(y) = ȳ_n τ(S^(n+1)y) that starts with 0
  starts with 00 or 010. Both are < 0110… = τ(α′). Dually for 1.

### 2.5 Lemma R^K [proved; numerics in renorm_check.txt]
*If α ≤ τ^K(01^∞) (K ≥ 1), every s ∈ X^lex_α is eventually periodic or has a shift in τ^K({0,1}^N).*

Induction on K.
1. Lemma 1 gives S^m s = τ(y).
2. τ(y) ∈ X^lex_α ⊆ X^lex_{τ(τ^{K−1}(01^∞))}.
3. Lemma 2(i) gives y ∈ X^lex_{τ^{K−1}(01^∞)}.
4. Apply R^{K−1} to y. ∎

### 2.6 Part (a): ρ′_K = ρ_K
Let ρ′_K = sup of |δ_n(w)| over τ^K-words w and positions n.
- **The sup is a finite maximum, and it is attained.** We have f(τ^K(y′)) = f(T_K^∞) + B_K·Σ_j y′_j (8/9)^(Mj), with
  B_K = (1/9)·Π_{j<K}(1 − (8/9)^(2^j)) > 0. So the worst future after a block is T̄_K^∞ (current letter 0) or T_K^∞
  (current letter 1). [proved; obstruction.py]
- **K ≤ 8, exact rationals:** the maximum is at in-block position 0, so ρ′_K = ρ_K. [checked]
- **All K ≥ 3, by induction** [proved]. Assume every τ^{K−1}-word lies in X^real_{ρ_{K−1}} with ρ_{K−1} < 1/16. This
  holds for K−1 = 3.
  1. Every τ^K-word w is a τ^{K−1}-word, so it is an itinerary (§2.1). So is α_K.
  2. Lemma 2(ii), iterated from the full shift X^lex_{01^∞}, gives w ∈ X^lex_{α_K}. So S^n w ≤ α_K when w_n = 0.
  3. §2.2 then gives π(S^n w) ≤ π(α_K), that is, |δ_n(w)| ≤ ρ_K.
  4. Complement symmetry handles w_n = 1. ∎
- **"Only if":** α_K is itself a τ^K-word with |δ_0| = ρ_K.
- **Consequence:** if A_K fails, then Q(σ) fails for every σ ≥ ρ_K (by the dictionary). This direction does not need
  σ < 1/16.

### 2.7 Part (b) [proved]
Let K ≥ 3, σ ≤ ρ_K and s ∈ X^real_σ.
- α_K is the itinerary of a_K = 64ρ_K ≥ 64σ. So s_n = 0 ⟹ π(S^n s) ≤ a_K ⟹ S^n s ≤ α_K, and dually.
- Hence X^real_σ ⊆ X^lex_{α_K}, and R^K applies.
- **Eventually periodic case.** δ_n is eventually periodic. Then η = ζ((9/8)^P − 1)(9/8)^(n_0) satisfies
  η(9/8)^k ∈ Z for all k. So 8^k divides η for all k, η = 0, and ζ = 0.
- **τ^K case.** Suppose S^m s = τ^K(y). Then S^(m+M) s = τ^K(Sy), and the orbit integer y_{m+M−1} has this aligned
  τ^K-word. It is not 0 or −1, because ζ ≠ 0. This contradicts A_K. ∎
- **K = 2.** The left kneading word k_− = itin(4^−) equals τ^2((011)^∞) and is < α_2 (first difference at index 12).
  So for every σ < 1/16, X^real_σ ⊆ X^lex_{α_2}. [checked: kminus_check.txt]

### 2.8 Part (c) [proved]
- ρ_K decreases strictly to c*.
  - α_K > t lexicographically, and both are itineraries, so ρ_K > c*.
  - ρ_K − c* ≤ (8/9)^(3M)/8: α_K and t share their first 3M letters.
- Combine (a), (b), and the monotonicity of Q in σ.
- **Inside a window σ ∈ (ρ_K, ρ_{K−1}).** Q(σ) is equivalent to: no integer has a word that is eventually τ^{K−1}(y)
  with y ∈ Y_σ, where Y_σ = {y : τ^{K−1}(y) ∈ X_σ} ⊇ τ(full).
  - Y_σ is a level-0 real-side set with renormalized σ′ ∈ (ρ_1, 1/9].
  - So each window of the staircase interpolates between A_{K−1} (Y = full shift) and A_K (Y = τ(full)).

### 2.9 Part (d) [proved]
1. Let σ < c*. The cascade levels σ(T_k^∞) increase to c*, so σ < σ(T_k^∞) for some k ≥ 3.
   - T_k^∞ = τ^(k−1)((01)^∞). Lemma 2(ii), iterated from (01)^∞ ∈ X^lex_{(01)^∞}, gives T_k^∞ ∈ X^lex_{T_k^∞}.
   - T_k^∞ is a τ^k-word, so it is an itinerary by (a). Hence σ(T_k^∞) = π(T_k^∞)/64, which tends to π(t)/64 = c*.
2. By the argument of §2.7, using the itinerary T_k^∞: X^real_σ ⊆ X^lex_{τ^k(0^∞)}.
3. R^k gives S^m s = τ^k(y) with τ^k(y) ∈ X^lex_{τ^k(0^∞)}.
4. Applying Lemma 2(i) k times gives y ∈ X^lex_{0^∞} = {0^∞, 1^∞}.
5. So s is eventually periodic. ∎

### 2.10 Part (e) [proved; checked against b98search]
- An ergodic measure on X_σ (σ ≤ ρ_K) that is not carried by periodic points gives mass 1 to the forward-invariant tower
  ∪_{i<M} S^i τ^K(full). That tower has entropy 2^−K.
- b98search's numbers agree: h(σ_3) = 1/8 and h(σ_5) = 1/32 exactly, and all 12 tabulated σ satisfy 2^K h ∈ [1/2, 1]
  with the correct K.

## 3. A_K as an integer or 2-adic statement (task 1)
Four equivalent forms. All are proved; (c)–(e) of reduction_check.txt check them numerically.

1. **φ-form.** No integer x has word(x) ∈ τ^K({0,1}^N). Negative x add nothing, because x ↦ −1−x complements words.
2. **T-parity form.** Use El Jaouhari's Prop. 5 with y = 2x − 5 [pre; re-checked 300/300].
   - A_K = P(S_K): no positive integer has its T-parity sequence in S_K^N.
   - S_1 = {110101, 101110} and S_2 = {110101101110, 101110110101}.
3. **Two-branch block map.** Let N = 2x + 1 (odd). Then N ↦ (9^M N ± D_K)/8^M, where integrality forces the sign.
   - D_K = Π_{j<K}(9^(2^j) − 8^(2^j)): D_1 = 1, D_2 = 17, D_3 = 41905.
   - The block constants satisfy c(T_K) + c(T̄_K) = 9^M − 8^M, and their difference is D_K (Thue–Morse product formula).
   - **A_K ⟺ no odd N has an infinite integral orbit.**
   - For K = 0 this is Question A in the form "N ↦ (9N ± 1)/8 has no orbits except ±1".
   - D_K·Z is invariant and carries the pure map N′ ↦ (9^M N′ ± 1)/8^M.
   - A_{K+1} is A_K restricted to the sign pairs ±(−,+).
4. **2-adic series.** For every word, x = −Σ_j w_j 8^j/9^(j+1) in Z_2.
   - For w = τ^K(y): 2x + 1 = −(D_K/9^M)·Σ_j ε_j q^j, with ε_j = 2y_j − 1 and q = (8/9)^M.
   - So A_K ⟺ the signed 2-adic Cantor series Σ_j ε_j q^j never lies in (9^M/D_K)(2Z+1).
   - The set C_K of 2-adic points with τ^K-words has dimension 1/(3M).

**Collatz ⟹ Question A ⟹ A_K** [proved]. An S_K-word grows by a factor (9/8)^M per block, so the trajectory would
diverge.

**h+ in the frontier sense** [proved]. Every 3-block (110 or 101) has drift log₂(9/8) > 0, so h+ = h_top = 1/(3·2^K)
bits per T-step:

| K | 0 | 1 | 2 | 3 | 4 | 5 | 6 | 7 | 8 |
|---|---|---|---|---|---|---|---|---|---|
| h+ | 0.3333 | 0.1667 | 0.0833 | 0.0417 | 0.0208 | 0.0104 | 0.0052 | 0.0026 | 0.0013 |

- The frontier's reach theorem carries over to the τ^K-image of the Bernoulli measure. Typical words repeat at length
  O(M·log t), while the bit budget grows like 0.0566·t. So shadowing plus bit budget (method E) settles no A_K.
  [proved, sketch]
- **The limit K → ∞.** ⋂_K C_K = {x_t, x_t̄}, where 2x_t + 1 = (1/9)·Π_k(1 − (8/9)^(2^k)) in Z_2.
  - This is the same product as in c* [checked mod 2^3072].
  - x_t is not rational: Thue–Morse has p(m) ≈ 3m < 17.65m.
  - So the limit statement is trivial, while every finite K is open.

## 4. Why the proof below c* stops exactly at c* (task 2)
- **σ < c*.** By Theorem 1(d), all words are eventually periodic, and eventual periodicity plus integrality forces ζ = 0.
  The mechanism needs zero entropy and a countable set of words.
- **σ = c*.** X_{c*} contains the Thue–Morse subshift: uncountable, with h = 0.
  - The eventual-periodicity mechanism already fails here.
  - Words in the Thue–Morse orbit closure are excluded by Dubickas's complexity bound: p(m) ≤ 10m/3 < 17.65m.
  - I did not check that every non-periodic word of X_{c*} has complexity below 17.65m, so Q(c*) is not claimed.
- **σ > c*.** Some ρ_K ≤ σ, so X_σ ⊇ τ^K(full): uncountable, with h ≥ 2^−K.
  - C_K has 2-adic dimension 1/(3·2^K) > 0.
  - Both zero-entropy mechanisms (eventual periodicity and complexity) fail for every σ > c*, with no gap.

## 5. Integrality tools on A_K (task 3)
Calibration: a tool must succeed for σ < c*, and must fail at σ = 1/9 (A_0 = Question A) unless it proves Question A.

1. **Eventual-periodicity mechanism.** Succeeds for σ < c*. Fails on A_K, because C_K is uncountable.
2. **Complexity.** Dubickas 2009 Thm 3 [ref] for ⌈9x/8⌉ gives liminf p(m)/m ≥ log 8/log(9/8) = 17.65.
   - Transfer: p_{τ^K(y)}(m) ≤ M·p_y(⌈m/M⌉ + 1). So τ^K(y) is excluded when liminf p_y(n)/n < 17.65 [proved].
   - Example: τ^3(Fibonacci) has p(m)/m = 1.06 at m = 256, so it is excluded.
   - For τ^3(random y), all 31745 windows of length 256 are distinct, so it passes. Positive entropy defeats this tool.
3. **Pairwise repetition (E1).** The rate threshold is log₂(9/8)/3 = 0.0566 per letter.
   - For aligned pairs, LCP_w(Mj₁, Mj₂)/(Mj₂) = LCP_y(j₁, j₂)/j₂ exactly, because T_K and T̄_K differ in their first
     letter.
   - Measured maxima are identical for w and y: 1.604 for Fibonacci, and 0.157 for random y at these small t.
   - So the Thue–Morse coding passes the test down to y with the same threshold. No gain [proved; checked].
4. **Carries and minimal starts** (blockmin.txt; b98search analyze.txt).
   - The least x with J aligned blocks has log₂ x ≈ 3L − J. Z_J is spread like Exp(1) for K = 0..4.
   - b98search's depth census at σ_3 and σ_5 gives observed/expected = 1.0000.
   - No carry obstruction is visible.
5. **Joint real/2-adic constraints.**
   - At σ = ρ_K the block structure implies the real-side condition (Theorem 1(a)), so A_K has no real input.
     ξ = x + f_∞(w) is unconstrained.
   - Inside the window (ρ_K, ρ_{K−1}) the residual real constraint is Y_σ, with entropy in [1/2, 1]. That is the
     Question A/B regime of the renormalized map, not an easier problem.
6. **FLP-type spread.** At block boundaries, {ξλ^j} with λ = (9/8)^M lies in an interval of length D_K/E_K → 4.9·10⁻⁴.
   FLP needs length below 1/9^M. It misses by a factor of about D_K. Dead.
7. **Thue–Morse structure beyond this.** It gives exact algebra: D_K, E_K = 9^M − 8^M, the pure sublattice, and the fact
   that AB − BA is constant for the two block maps. It gives no exclusion.

## 6. Gap hunt (adversarial)
1. **σ < 1/9** is needed for c_n ∈ {−1,0,1}. All σ used are below 0.065.
2. **σ < 1/16** is needed for deterministic itineraries (§2.1). That is why (b) needs K ≥ 3; K = 2 works only for
   σ < 1/16. Direction (a) does not use it.
3. **Open versus closed hole, and the point 4.** Surviving orbits avoid (a, 8−a), which contains 4.
4. **α_K must be an itinerary.** This follows from the induction in §2.6, whose base K = 3 is an exact rational check.
5. **Trivial integers.** ζ ≠ 0 ⟺ the orbit avoids {0,−1}, using that φ is injective.
6. **Alignment and negative integers.** Alignment: shift by multiples of M. Negative integers: the reflection
   x ↦ −1 − x.
7. **K ≤ 2.** ρ′_K = ρ_K is only checked exactly there, and only the direction Q ⟹ A is used.
8. **Novelty of the real side.** The lexicographic renormalization (Lemmas 1–2) is the symmetric-hole version of the
   Thue–Morse/Komornik–Loreti renormalization for unique β-expansions (Glendinning–Sidorov 2001; Allouche–Cosnard;
   Alcaraz Barrera–Baker–Kong 2019) [mem]. Real-side novelty is small; what is new is the coupling to the φ integer side.
9. **Residual risk.** The T-parity form rests on El Jaouhari's Prop. 5 [pre], re-checked numerically. No gap found in the
   real-side chain.

## 7. Verdict and what blocks each approach
**REFORMULATION.** The question "Q(σ) for some σ > c*" is proved equivalent to "A_K for some K". Each A_K is Question A
at block length 2^K: a Collatz-implied statement with h+ = 1/(3·2^K) > 0.

| Approach | Status | What blocks it |
|---|---|---|
| Eventual periodicity (proves σ < c*) | dead past c* | τ^K(full) ⊆ X_σ for σ ≥ ρ_K: uncountable, h = 2^−K |
| Complexity (Dubickas Thm 3/5, E3) | dead | positive entropy; only y with p_y(n) < 17.65n (Sturmian, automatic) are excluded |
| Pairwise repetition (E1) and method E | dead | the coding keeps the repetition rate (ratio 1); reach theorem with h+ > 0 |
| Real side (FLP spread, cascade) | dead | used up by the reduction; spread 4.9·10⁻⁴ against the needed 9^−M |
| Joint real/2-adic | dead at ρ_K | no real constraint is left at ρ_K; inside a window it is Question A/B-type |
| 2-adic, carries | open (the wall) | C_K ∩ Z = ∅ for a 2-adic Cantor set of dimension 1/(3·2^K); data match the random model |

**Smallest honest target:** A_K for any single K. A_3 has 24-letter T-blocks S_3 and h+ = 1/24; A_7 has h+ = 0.0026.
Proving one would give Q(ρ_K), the first positive-entropy theorem in the family. It needs a 2-adic-versus-Z argument on a
positive-dimensional Cantor set, and no current tool provides one.

## Files (leads/b98/proof/)
- `cascade.py/.txt`: cascade levels, c*, the closed form.
- `obstruction.py/.txt`: ρ′_K = ρ_K with exact rationals for K ≤ 8, and B_K.
- `renorm_check.py/.txt`: τ-depth of random admissible words.
- `blockmin.py/.txt`: least x with J aligned Thue–Morse blocks, K ≤ 4.
- `reduction_check.py/.txt`: Lemma 1 exhaustive check, conjugacy, N-form, 2-adic forms, h+, complexity and repetition
  transfer, 2-adic Thue–Morse point.
- `kminus_check.py/.txt`: k_− = τ^2((011)^∞) < α_2.

## For b98search
- Your σ_n is my ρ_n. Theorem 1(e) gives h(σ_n) = 2^−n exactly.
- Depth labels: c* + 10⁻¹⁴ and c* + 10⁻¹² lie in (ρ_6, ρ_5], so K = 5. c* + 10⁻⁹ and c* + 10⁻⁸ give K = 4.
- With those labels, 2^K h = 0.597, 0.694, 0.597, 0.694: the same plateau values at two depths, as renormalization
  predicts.
- At σ = 1/16 the renormalized kneading word is (011)^∞ at depth 2.
