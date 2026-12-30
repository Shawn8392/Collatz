# Baby Collatz: Yolcu–Aaronson–Heule Conjecture 4.14 (and 4.13)

Status as of 2026-12-23. Tags: [ref] refereed; [pre] preprint or code; [ours] this note. Code is in `collatz/baby/`: `h_basic.py` (equivalence, run lemmas, entropy, brute force), `hverify.c` (sieve), `h_cycles.py` (cycle bound), `verify_X*.txt` (outputs).

## 1. Statements
**Source.** Yolcu, Aaronson, Heule, arXiv:2105.14697v3 (31 Dec 2022), §4.5 "Collatz Trajectories Modulo 8", p. 34; the same numbering and wording appear in J. Autom. Reasoning 67 (2023), art. 15 [ref]. The paper uses C(n) = n/2 or 3n+1; a trajectory is convergent if it contains 1; a partial f "is convergent if all f-trajectories contain ⊥" (p. 12). After "we offer a $500 reward for a resolution of any of the following conjectures" come 4.11 (class 1), 4.12 (class 5) and:
> **Conjecture 4.13.** All nonconvergent C-trajectories contain some n ≡ 7 (mod 8).
> Even the following easier statement remains unproved, although we were able to prove (both manually and automatically) its versions with {1, 5} and {1, 7} as the residue classes.
> **Conjecture 4.14.** All nonconvergent C-trajectories contain either some n ≡ 5 (mod 8) or some n ≡ 7 (mod 8).

The paper's eq. (10) and Prop. 4.15 (p. 35) state that 4.14 ⟺ H is convergent, where H(n) = 3n/4 if 4 | n, (9n+1)/8 if n ≡ 7 (mod 8), and ⊥ otherwise. So the survey's H is correct, and 4.13 ⟹ 4.14.

**Relation to T [ours; checked for m < 2·10⁵].** A C-trajectory that avoids 5 and 7 (mod 8) ends up on the class cycles (1,4,2,1) and (1,4,6,3,2,1). Its first-return map on n ≡ 1 (mod 8) is G(n) = (3n+1)/4 for n ≡ 1 (mod 32), (9n+7)/8 for n ≡ 57 (mod 64), and ⊥ otherwise, and G(8m+1) = 8H(m)+1. Under T(n) = n/2 or (3n+1)/2, a C-step (3m/4) is the parity block 10 and an E-step ((9m+1)/8) is the block 101. So the H-orbit of m is the T-orbit of 8m+1 for as long as the parity sequence avoids 00 and 111, i.e. while every odd member is ≡ 1 or 3 (mod 8). The fixed point of C is m = 0 (n = 1). The fixed point of E is m = −1 (n = −7, on T's −5 cycle).

**Later work (2023–2026).** We found no proof, disproof or verification specific to 4.11–4.14; search hits were general Collatz papers only, e.g. arXiv:2603.25753 [pre]. One consequence of known work: Barina, *J. Supercomput.* 81 (2025) art. 810 [ref], verified all n < 2⁷¹. A convergent trajectory cannot avoid 5 and 7 forever, so 4.14 holds for m < 2⁶⁸.

## 2. Structure [ours, with proofs]
Put u = m+1. Then E is u ↦ 9u/8 (u ≡ 0 mod 8) and C is m ↦ 3m/4 (m ≡ 0 mod 4).
- **Runs.** If m+1 = 8ʲa with 8∤a, the orbit takes exactly j E-steps and reaches 9ʲa−1. If m = 4ⁱb with 4∤b, it takes exactly i C-steps and reaches 3ⁱb.
- **Transitions.** After a maximal C-run the next step is E iff b ≡ 7·3ⁱ (mod 8), i.e. b ≡ 7 for even i and b ≡ 5 for odd i; otherwise ⊥. After a maximal E-run the next step is C iff a ≡ 1 (mod 4), since 9ʲa−1 ≡ a−1 (mod 8); otherwise ⊥. So orbits alternate maximal runs C^{i₁}E^{j₁}C^{i₂}… .
- **Full shift.** 4q ↦ 3q and 8q+7 ↦ 9q+8 carry uniform residues to uniform residues. Hence every word w ∈ {C,E}^s is the itinerary of exactly one class r_w mod 2^{b(w)}, where b(w) = 2#C+3#E. In particular P(H^s(m) ≠ ⊥) = (3/8)^s exactly for m uniform mod 2^{3s}. Runs: C continues with probability 1/4 and E with probability 1/8; C-run → E-run with probability 1/6; E-run → C-run with probability 2/7.
- **Growth.** H^s(m) = (3/4)^c(9/8)^e m + O(1) along the orbit. Not shrinking needs e/c ≥ ln(4/3)/ln(9/8) = **2.442475**, i.e. E-frequency p ≥ p* = 0.709511.
- **Entropy** (per bit of m, which is per T-step). The never-stopping set K ⊂ Z₂ has dimension log₂ρ = **0.405685**, where ρ is the plastic number (ρ³ = ρ+1). For growing itineraries h⁺ = H(p*)/(2+p*) = **0.320852**, confirming hplus.py. In the sieve the unresolved classes at depth k grow like 2^{0.326k}k^{−3/2} (fit for k = 60…112).
- **2-adic formula.** The inverse branches 4x/3 and (8x−1)/9 are 2-adic contractions. Hence the point of Z₂ with infinite itinerary w is m_w = −Σ_{t: w_t=E} 2^{B_t}/3^{A_t+2}, with (B_t, A_t) = (2#C+3#E, #C+2#E) counted over w₁…w_{t−1} (checked numerically). **4.14 ⟺ no word with infinitely many E's gives a positive integer.**

## 3. Cycles
(a) A positive H-cycle is, via n = 8m+1, a Collatz cycle with minimum ≥ 9, hence nontrivial. Its parity word is a concatenation of 10 and 101, so its number of local minima equals its number s of H-steps. Hercher, *J. Integer Seq.* 26 (2023) 23.3.5 [ref], then gives **s ≥ 92**.
(b) [ours] Multiplying m_{i+1}/m_i around the cycle gives 0 < L ln2 − K ln3 = Σ_E ln(1+1/(9mᵢ)) < k_E/(9m_min). Here K = k_C+2k_E (odd steps), L = 2k_C+3k_E, s = L−K and k_E < (2−log₂3)K. With m_min ≥ 2¹²⁴ (§4) and the upper semiconvergents of log₂3 (cross-checked against brute force), **every positive H-cycle has K ≥ 1.24·10¹⁹ odd steps and s ≥ 7.3·10¹⁸ H-steps** (from 2¹¹²: s ≥ 1.18·10¹⁷). Barina's bound (X = 68) gives only s ≥ 3.8·10¹⁰. No modular obstruction appeared: after C, m ≡ 0 (mod 3); after E, m ≡ 2 (mod 3); and the next step depends only on m mod 8. Excluding H-cycles entirely remains a restricted Collatz-cycle problem.

## 4. Verification [ours]
**Why the induction is valid.** H maps N⁺ into N⁺ ∪ {⊥}. So if every m ≥ 1 either stops or reaches some H^t(m) < m, then every m stops, by strong induction.

**The sieve (`hverify.c`).** A depth-first search runs over classes m ≡ r (mod 2ᵏ), keeping H^s(2ᵏt+r) = 3^c2^κt + d exactly. A class is resolved when the next step is ⊥ for all t, or when 3^c2^κ < 2ᵏ and d < r (all members have dropped). A class still unresolved at k = X has only one member below 2^X, namely r, and r is checked directly. The program confirms that the resolved weights sum to 2^X−1, and its distributions agree with brute force for all m < 2²¹.

**Result: every m < 2¹²⁴ stops.** This took 38.6 min on one core with 192-bit arithmetic (9.1·10¹⁰ nodes, 1.1·10¹⁰ direct checks); X = 112 takes 112 s. The bound is 56 bits beyond the 2⁶⁸ implied by Collatz verification. The sieve is cheap because only ≈2^{0.32X} classes survive.

**Statistics, m < 2¹²⁴.** Let σ be the first t with H^t(m) = ⊥ or H^t(m) < m. P(σ = 1, 2, 3, 4) = 7/8, 7/64, 7/512, 5/4096; after that the decay is irregular (P(σ=20) ≈ 4·10⁻¹³).
- **Slowest:** σ = 64, first at m = 6626825866112232224737907123922403327 ≈ 2^122.3. Its itinerary is E⁷C²E⁴CE⁸C²E²CE⁵CE⁵…; it never drops, peaks at 5.1m, and stops after 63 steps that consume 173 bits. That is ~19 steps beyond its own bits, about what the luckiest of ~2³³ frontier classes should achieve. Below 2¹¹² the record is σ = 57, at m ≈ 2^103.3.
- **Largest class growth:** (9/8)⁴¹ ≈ 125, at m = 2¹²³−1.
- **Number of defined steps ℓ:** P(ℓ ≥ s) = (3/8)^s exactly while 3s ≤ X. Below 2·10⁶ the maximum is ℓ = 14, at m = 357616; the survey's "15" counted the final ⊥. Such orbits are nearly pure C-runs, so σ is the informative statistic, not ℓ.

## 5. Where a proof breaks
1. **No finite-state potential.** Every word w is followed by some m ≤ 2^{b(w)}. Take w = (E³C)^p, which grows by 2187/2048 per period. If Φ = log m + ψ(m mod 2ᵏ) with |ψ| ≤ Ψ, then Φ increases along this orbit once p > 2Ψ/ln(2187/2048). So any ranking function must differ from log m without bound and read Θ(log m) digits. If only finitely many patterns grew (h⁺ = 0), ψ could add a term v₂(m − m*) for each pattern's 2-adic limit m*. With h⁺ > 0 there is a Cantor set of growing patterns, so special-casing cannot work.
2. **Counting stops at log m.** Each surviving word must have λ ≥ 1−o(1), so for m ∈ [N/2, N], #{σ(m) > s} ≤ 2^{o(s)}(N·2^{−1.840s} + 2^{0.869s}). At s = log₂N/2.71 both terms equal N^{0.321}. This proves **#{m ≤ N : the orbit never stops and never drops} ≤ N^{0.321+o(1)}**. Past that point each class is a single integer and measure arguments give nothing. In the data, survivors last only about 20 extra steps, but no argument bounds this excess.
3. **Run lengths and 2-adic closeness.** An E-run of length j needs m ≡ −1 (mod 8ʲ). So j ≤ log₈(m+1), the run multiplies m by at most (m+1)^{0.0566}, and it leaves m ≡ −1 (mod 9ʲ). A C-run trades 4ⁱ | m for 3ⁱ | m. The low binary digits encode the future itinerary and the low ternary digits the past one. By CRT these conditions are independent, so no contradiction arises run by run, and bounded runs already allow growth ((E³C)^∞).
4. **What a proof must show.** By §2, it must show that the Cantor set {−Σ_E 2^{B_t}/3^{A_t+2}} (dimension 0.406; growing part 0.321) contains no positive integer. This is Bernstein's 2-adic form of Collatz restricted to a thin set of words. As with Erdős's ternary digits of 2ⁿ, a small dimension yields density bounds but not emptiness. A proof needs simultaneous control of the size and the 2-adic digits of the same orbit.

## 6. Next steps
1. **Find where automated provers stop working.** Build variants with 0 < h⁺ < 0.321 by forbidding extra 4–5-bit T-words. Encode each as a mixed-base rewriting system (YAH §4.4) and run matrix/arctic interpretation provers, to find the largest h⁺ they can handle.
2. **Certificate.** Emit the X = 80 sieve tree (9·10⁶ nodes) and check it in Lean, together with the density bound of §5.2. This turns "4.14 below 2⁸⁰" and the cycle bound s ≥ 2.8·10¹² into checked lemmas.
3. **Conjecture 4.13.** Derive the avoid-7 partial map, which YAH do not give, compute its h⁺, and run the sieve, to see whether 4.13 is quantitatively close to 4.14.
