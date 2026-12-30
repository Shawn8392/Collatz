# Lead "baker": Baker bounds inside certificate search (test problem (b), G-map)

*Agent "baker", 24 Dec 2026. Scripts and outputs: /mnt/project-files/collatz/methods/ai/leads/baker/ (cycles.py → cycles.txt; certs.py → certs_A.txt and certs_run_1e7.log, the run with N = 10^7; chain.py → chain.txt). Tags: [proved], [checked] (saved script), [ref], [pre], [mem].*

## Verdict
**Cycle half: PARTIAL.** G has no positive cycle with fewer than **72,658,931,539 blocks** [proved, given Barina's verification to 2^71]. Baker's theorem contributes nothing to this bound: Rhin's bound alone gives p > 11.6. The bound comes from continued fractions plus one block fact: the cycle length is 3p. **Divergence half: DEAD for every state-based feature language.** A chaining theorem [proved, and checked on 40 explicit chains] shows that no function of bit length, top K bits, finitely many unbounded v2/v3 features, residues and bounded lookahead can serve as a certificate for (b). The same holds for any residue statement with h+ > 0. Features that read all the bits of u (a record over the ℓ/3-block horizon), or that read the history (n, Λ_n), reduce to stopping-time bounds, i.e. to the problem itself. **Baker-type information is only active near cycles:** along expanding chains the smallest near-return |Λ| is at least 8·10^22 times larger than Rhin's lower bound.

## What was tried
1. **Cycle half** (cycles.py).
   - Exact checks of the cycle formula and of "number of local minima = p".
   - A continued-fraction search for the smallest admissible p, validated against brute force and against Hercher's published thresholds.
   - Rhin's bound alone, for comparison.
   - A block-specific bound on μ = (1/K)Σ_{odd} 1/x.
   - Transfer to the toy, YAH 4.14 and (a) through their parity SFTs (chain.py [D]).
2. **Divergence half.**
   - Eight state-based candidate certificates (certs.py): Lend, log u plus unbounded valuations, and records over horizons J = 3, 10, 30, ℓ/6, ℓ/3 and ℓ blocks (ℓ = bit length).
   - Each was run on all 625,000 steps from u ≤ 10^7, on integers forced along periodic and random expanding words, and on the control Gb (A-runs ≤ 8, no expanding segment, h+ = 0).
   - The impossibility theorem, with its construction run explicitly (chain.py [B]).
   - Baker activity along forced chains (chain.py [C]).

## Results

### 1. Cycle half [checked: cycles.txt]
- **Setup is right.** On 388 random words (p ≤ 40), with 0 mismatches:
  - G^p(u0) = u0 for u0 = 36T/(8^p − 3^e), where e = 2j + m and T = Σ_{i∈B} 8^i Π_{k>i} a_k;
  - the T-parity word of the rational point x0 = u0 − 7 is the block word;
  - the number of local minima is p;
  - v3(u) = 2 + 2·(number of A's since the last B) along the cycle.

  So **m = p**: Hercher's "no m-cycles with m ≤ 91" gives only p ≥ 92.
- **The CF routine is calibrated** (records and minima match brute force). On general T-cycles it reproduces Hercher's numbers exactly:
  - the smallest admissible K is 72,057,431,991 at X0 = 704·2^60 (Hercher's "K > 7.2·10^10");
  - the jump to K = 137,528,045,312 happens between X0 = 3780·2^60 and 3781·2^60 with μ ≤ 1/X0 (Remark 28 says 3781);
  - with μ ≤ (3/4)/X0 it happens between 2835 and 2836 ·2^60 (Remark 28 says 2836).

| Bound used (X0 = 2^71) | general T-cycle: smallest admissible K | G-cycle: smallest admissible p (K = e) |
|---|---|---|
| Rhin alone: Λ > e^{−13.3(0.46057+log K)} | K > 22 | p > 11.6 |
| Hercher Thm 23 (m ≤ 91), with m = p | (not applicable) | p ≥ 92 |
| identity Λ < K/(3X0) + CF (Eliahou/Hercher Thm 16) | 72,057,431,991 | **72,658,931,539** (K = 137,528,045,312) |
| Hercher Thm 27, μ ≤ (3/4)/X0 | 72,057,431,991 | 72,658,931,539 |
| block bound: worst segment R = 0.642 (A^6B); closure LP R* = 0.573 (mix of A^8B, A^9B) | (not applicable) | 72,658,931,539 |
| Hercher Cor 29 (computer-assisted, X0 ≥ 3·2^69) | K > 1.375·10^11 | p > 7.26·10^10 (same) |

- **Why G does better than a general cycle at 2^71.** The general candidate K = 72,057,431,991 has length N = 114,208,327,604, which is not divisible by 3, so it is not a G-cycle. The next candidate, N = 217,976,794,617 = 3·72,658,931,539, is admissible.
  - So the block constraint gives, by a one-line argument, the bound that needs Hercher's 5-week computation (Cor 29) for general cycles. It does not give more.
  - Its composition would be m = 7,789,817,766 B-blocks and j = 64,869,113,773 A-blocks.
- **What blocks full exclusion.**
  1. At p = 72,658,931,539 the necessary condition holds with a wide margin. Λ is 4.6% of the allowed value with R = 1, and 8.1% with R* = 0.573. Excluding it needs X0 ≈ 2^74.6, or a size bound on the harmonic mean of the cycle elements that is 12–22 times better. Balanced ("flat") words keep every element within a factor of about e of x_min, and those have R ≈ 0.57. So no argument that uses only the size of the cycle elements can do it.
  2. Further out, the CF of log 3/log 2 keeps supplying admissible p: at X0 = 2^76 the smallest admissible p is 1,266,311,371,637. Against these, Baker/Rhin supplies only a polynomial lower bound, Λ > (1.89p)^{−13.3}·e^{−6.1}. The upper bound on Λ is only beaten for p < 12.
  3. The m-cycle method closes this gap for fixed m with K < 1.4784·m·δ^m (Simons–de Weger, Thm 3). That bound is vacuous when m = p. G-cycles are the opposite extreme from the regime where Baker helps: here every 1-run has length 1 or 2.

  Full exclusion would need the integrality condition (8^p − 3^e) | 36T. Nothing here touches it.
- **Transfer to the other test problems** [checked: chain.txt [D]]. In each case the positive-entropy SCC of the parity SFT is aperiodic (period 1), and its odd-density range contains log_3 2 = 0.6309 in its interior:
  - toy {1,7,13} mod 16: [0, 2/3];
  - YAH 4.14: [1/2, 2/3];
  - (a): [0, 2/3].

  So no length constraint like 3 | N exists. Their cycle halves get exactly the general bounds: K ≥ 72,057,431,991 elementarily, and K > 1.375·10^11 via Hercher Cor 29 plus Barina. The method transfers but gains nothing.

### 2. Divergence half [checked: certs_A.txt, chain.txt]
Entries are failures per interior expanding segment (A^m B with m ≥ 9) for the (A^mB)^6 and random-expanding columns, using 40–100 integers per family. The other columns give total failures: over all 625,000 steps from u ≤ 10^7, and over 100 integers for the 95%-A and Gb columns. Forced integers carry 40 random high bits.

| Candidate (state-based) | u ≤ 10^7 (625,000 steps) | (A^9B)^6 | (A^14B)^6 | random expanding (6 segments, m ∈ [9,14]) | 95% A, 80 blocks | control Gb (m ≤ 8) |
|---|---|---|---|---|---|---|
| Lend (evolve) | 0 | 1.00 | 1.00 | 1.00 | 246 | **0** |
| log2 u + .057 v2 − .02 v3 (unbounded valuations) | 0 | 1.00 | 1.00 | 1.00 | 305 | 68 |
| record, J = 3 blocks | 2441 | 7.2 | 13.2 | 10.2 | 6296 | 1013 |
| record, J = 10 | 0 | 1.00 | 6.8 | 3.8 | 4328 | 0 |
| record, J = 30 | 0 | 0.60 | 4.8 | 2.8 | 2787 | 0 |
| record, J = ℓ/6 | 2349 | 0.60 | 3.5 | 2.0 | 1835 | 0 |
| record, J = ℓ/3 (reads all bits) | 0 | 0 | 0 | 0 | 0 | 0 |
| record, J = ℓ | 0 | 0 | 0 | 0 | 0 | 0 |

**Theorem (chaining barrier) [proved].** Let Φ(u) collect:
- the bit length of u and its top K bits;
- for j ≤ J, with u_j = G^j(u): u_j mod M, and v2 and v3 of a_i·u_j + b_i for finitely many pairs (a_i, b_i).

Let F be either of:
- any map from feature vectors into a well-founded order;
- a real function F(log2 u, Φ′(u)) that is non-decreasing in log2 u and required to drop by a margin δ > 0, where Φ′ is Φ without its bit-length and top-bit components. This form covers log u + local terms, Lend and the evolve programs.

Then the set of steps u → G(u) where F fails to decrease is unbounded, i.e. not contained in any {u < U}. So F is not a certificate. Unrestricted real F(log2 u, ·) cannot be covered: it can encode the stopping time.

*Proof.*
1. **Choose an untailored expanding segment.** Take w = A^m B with m ≥ 9, so the segment expands. Its rational periodic orbit must avoid the finitely many zeros −b_i/a_i; distinct m give distinct orbits, so this excludes only finitely many m.
2. **The features stay controlled along w.** Consider an integer whose chain follows w^{S+R}, with R buffer periods. At period starts with at least R periods remaining:
   - the 2-adic features equal those of the periodic point u*_w;
   - the 3-adic valuations v3(a_i·u + b_i) are bounded by a constant t_0 that depends only on w and the features. Each period multiplies the 3-adic distance to u*_w by 3^{−(2m+1)}, and u*_w ≠ −b_i/a_i.
3. **Any such state restarts a new chain.** Let y be a period start of such a chain and let M′ be the prime-to-6 part of M. An integer y′ with the same Φ that follows w^{S′+R} exists whenever 3(m+1)(S′+R) + K + log2(3^t·M′) < ℓ(y), with t = t_0 + max_i v3(a_i) + J(2m+1) + 1. It is found by CRT:
   - y′ ≡ y mod 3^t·M′, which also matches the lookahead features, because G^j is affine along the known word;
   - y′ ≡ the w-residue mod 2^{3(m+1)(S′+R)};
   - y′ inside the interval fixed by the bit length and top K bits.

   For the monotone form of F, take y′ ≤ y in addition. Φ′ fixes no top bits, so a solution exists just below y.
4. **Chain the chains.** Start at any large y_1 and splice chains end-to-start; the bit length never decreases, because w expands. If F decreased along every step, F(y_1) ≻ F(end_1) ⪰ F(y_2) ≻ F(end_2) ⪰ … would be an infinite descent. In the monotone case, F(y_1) − F(end_k) ≥ δ·(total steps) → ∞, so F is unbounded below. All elements are ≥ (3/8)·y_1, so failures occur above every bound. ∎

**Checked instance** (chain.py [B]): w = A^10B, with Φ = bit length, top 16 bits, u mod 2^30, u mod 3^6·5005, and v2, v3 of u, u+12, 5u−36, all at G^j(u) for j ≤ 3.
- All 40 junctions match exactly, and every chain follows its word.
- The total number of forced steps is 2,684 and rises by at least 55 per chain, without bound.

**What the theorem implies.**
- **Scope.** The hypothesis is "infinitely many expanding periodic orbits". For residue SFTs this is equivalent to h+ > 0, because a positive-entropy SCC with an expanding cycle c also contains the expanding words c^k d.
- **Controls are consistent with it.** Gb has no expanding segment, and a certificate exists (Lend: 0 failures). The h+ = 0 YAH controls have a single expanding cycle (1^∞), which a tailored feature v2(n+1) handles.
- **Top bits are covered.** The theorem covers top bits up to a fixed fraction (1−ε)ℓ, with shorter chains; the J = ℓ/6 row is that case numerically.
- **The only escapes are reformulations.**
  - Reading all ℓ bits: the J = ℓ/3 record has 0 failures on every test. That is because forced chains live inside its horizon. Its failure set is "a new maximum enters the horizon", so it is a certificate exactly when no chain keeps setting records beyond its 2-adic freedom, which is the divergence half.
  - History features (n, e_n, Λ_n, records since the start): every such certificate is a function of (u_0, n). It is equivalent to an explicit stopping-time bound, i.e. a REFORMULATION.

**Baker is inactive for divergence** (chain.py [C]). Over 50 forced expanding chains of about 70 blocks, the smallest near-return over all pairs is |Λ_{k,n}| = 2.1·10^-3, at (Δn, Δe) = (28, 53). Rhin's bound there is 2.6·10^-26, so the ratio is at least 8·10^22. Baker's inequality only binds when the log-walk returns to within n^{-13} of an earlier level. A cycle needs such a return; a divergent chain does not.

## What it would take
- **Cycles.** Either verification to about 2^74.6 (this excludes only p = 72,658,931,539; the next candidate is 1.27·10^12), or an arithmetic handle on (8^p − 3^e) | 36T for balanced words. Linear forms in logarithms cannot supply the second: their only output is |Λ| ≥ poly(p)^{-1}.
- **Divergence.** A certificate must read essentially all ℓ bits of u in a way that is not just "run the chain for ℓ/3 blocks". That means control of the middle bits that link the archimedean size to the 2-adic word: frontier.md's Mahler-type statement about the binary digits of 3^B·V. No Baker-type feature does this. Baker-type features only constrain returns of Λ_n to near 0, and divergent chains never need those returns.
- **Partial theorems now proved.**
  1. No positive G-cycle has fewer than 72,658,931,539 blocks (conditional on Barina's 2^71).
  2. The chaining barrier. It extends the finite-state "certificates exist iff h+ ≤ 0" picture (Nashida; fourier_wren, as cited in rstation_post.md) to unbounded valuations plus bit length and top bits.

## Sources
- C. Hercher, "There are no Collatz-m-Cycles with m ≤ 91", arXiv:2201.00406 [pre, opened]; J. Integer Seq. 26 (2023) [mem]. Used: Def. 5, Thm 16, Thm 23, Cor 24 (Table 1), Thm 27, Remark 28, Cor 29.
- D. Barina, "Improved verification limit for the convergence of the Collatz conjecture", J. Supercomputing 81 (2025), art. 810, doi:10.1007/s11227-025-07337-0 [ref, abstract and PDF opened via WebFetch]: verified to 2^71. Earlier: J. Supercomputing 77 (2021) 2681–2688, 2^68 [mem, cited by Hercher].
- J. Simons, B. de Weger, "Theoretical and computational bounds for m-cycles of the 3n+1 problem", preprint v1.44 (2010), deweger.net [pre, opened via WebFetch]; Acta Arith. 117 (2005) 51–70 [mem]. Used: Lemma 12, Λ > exp(−13.3(0.46057 + log K)), attributed there to G. Rhin, "Approximants de Padé et mesures effectives d'irrationalité" (1987) [mem]; Thm 3, K < 1.4784·m·δ^m.
- S. Eliahou, Discrete Math. 118 (1993) 45–56 [mem, cited by Hercher].
- Internal: ai/evolve.md and evolve/ (Lend, Gb, failure rule), deep/frontier.md §4–5 (shadowing lemma, Baker remark §4(e), Mahler-type gap), deep/frontier/hplus.py (SFT construction), ai/leads/rstation_post.md (Nashida, fourier_wren criterion, as cited there).
