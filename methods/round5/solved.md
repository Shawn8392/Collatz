# Round 5, agent "solved": proof mechanisms from SOLVED iteration/termination problems, tested for transfer

*28 Dec 2026. Methods only: nothing here proves Collatz or any open statement it implies. Scripts and outputs: round5/solved/ (pagoda_lp.py → pagoda_lp.txt, pagoda_strict.py → pagoda_strict.txt, pagoda_adv.py → pagoda_adv.txt, cover_count.py → cover_count.txt). Tags as in BRIEF.md; [ours] = argued or computed here; "opened" = I read the abstract/PDF page today.*

**Bottom line.** 22 problems audited (17 solved, 5 open with partial results). Their proofs use one of five routes. Every route leaves a zero-entropy **residual**: the set of behaviours on which the proof's monovariant fails to decrease strictly is finite, or a finite union of explicit families. Collatz lacks every ingredient that produces such a residual:
- it has no conserved height;
- it has an expanding branch;
- it has no size-blind well-order that commutes with the map;
- its orbits have no self-similar description;
- it has no finite recurrent set.

Two kill tests were run:
- **KT1, the pagoda class.** Linear potentials in all bits, from Conway's soldiers, Bulgarian solitaire energy, the Zeckendorf game and chip-firing energy, are outside the R2 feature class. In pure form they fail even the zero-entropy controls. With R2's valuation feature added, they certify the controls and fail the toy. They are the frontier again.
- **KT3, Schwartz-style finite covers of Z₂.** The controls need exactly 1 infinite family. Every positive-entropy target needs 2^(h₊k) families.

ALIVE: 0.

## Verdict table
P/N = plausibility/novelty, 1–5. Killing barriers refer to BRIEF.md.

| # | Problem (status) | Exact proof mechanism | Transfer verdict | P/N | What kills the transfer |
|---|---|---|---|---|---|
| 1 | Bulgarian solitaire (solved) | n conserved ⇒ finite state; energy Σ(row+col) non-increasing, constant only on rotations | DEAD | 1/1 | no conserved height |
| 2 | Ducci, n=2^k (solved) | max non-increasing (∞-place bound) + mod 2 the map is I+S, nilpotent over F₂ + scaling equivariance ⇒ v₂ grows ⇒ 0 | REFORMULATION | 1/2 | two-place squeeze = Dubickas complexity (DEEP_DIVE); +1 breaks scaling; parity map is a bijection mod 2^k (B4) |
| 3 | Look-and-say, cosmological theorem (solved) | splitting theorem + finite "chemistry" (92 elements) + Perron–Frobenius (λ≈1.3036) | DEAD | 1/2 | Collatz splitting is exact but lasts exactly p steps (lemma §4) |
| 4 | Chip-firing termination (solved), new angle | confluence ⇒ order independence; "infinite ⇒ every vertex fires infinitely often" + chip conservation; Tardos odometer gradient bound | DEAD | 1/2 | deterministic map, no conservation, odometer a_t not Lipschitz in n |
| 5 | Conway's soldiers / pagoda functions (solved) | position-weighted token potential (φ²+φ=1); infinite configuration has finite total weight | **PARTIAL (barrier), KT1 run** | 1/3 | pure form fails the controls (proved for J≤3, LP for J≤12); with v₂(n+1) it reproduces the frontier: controls δ*>0, toy δ*=0 |
| 6 | Langton's ant unboundedness (solved; highway open) | bounded ⇒ finite recurrent set; colour toggles at an extremal cell ⇒ escape | REFORMULATION | 1/2 | no environment memory; extremal argument on a cycle = non-dropping prefixes = KT3 residual (B3, frontier) |
| 7 | Kaprekar routine (solved) | map factors through the sorted-digit multiset ⇒ small finite quotient, exhaustive check | DEAD | 1/1 | no finite factor beyond k steps (Terras bijection, B4) |
| 8 | Happy numbers (solved) | f(n)<n off a finite ball, then finite check | REFORMULATION | 1/1 | uniform-time absorption ⟺ finite-state drift; holds for controls only (KT3) |
| 9 | Euclid/Lamé; Lagrange periodicity (solved) | integer descent; conserved discriminant + conjugate-place contraction into the reduced set ⇒ finite ⇒ periodic | REFORMULATION | 1/2 | contracting place is 3-adic (past determines present, covered); no conserved height |
| 10 | Binary GCD, Stein/Vallée (solved; calibration) | branch chosen 2-adically, potential max(u,v) archimedean, every branch contracts | DEAD | 1/2 | shows place mismatch alone is harmless; the expanding 3/2 branch is the issue |
| 11 | Iterated totient, Pillai/Shapiro (solved) | φ(n)<n; Shapiro's height almost additive | DEAD | 1/1 | T not multiplicative; no additive stopping time |
| 12 | Aliquot / Catalan–Dickson (open) | partial: Erdős local monotonicity for almost all n; Guy–Selfridge drivers; Bosma–Kane mean | DEAD (as route) | 1/1 | "almost all, bounded horizon" = Terras/Tao type (B5) |
| 13 | 196 / reverse-and-add (open in base 10; base-2 Lychrel proved) | base 2: explicit pumped digit pattern (zero complexity) | DEAD | 1/2 | pumping proves only zero-complexity behaviour; Dubickas forbids it for divergent parity words |
| 14 | Goodstein / hydra (solved), new angle | size-blind ordinal potential: state (n, base b), invariant under bumping b | DEAD | 1/2 | ordinal of n alone ≅ size; no commuting "bump" (§4) |
| 15 | Numbers game / IMO 1986 pentagon (solved) | potential falls by 2S·\|y\| with a conserved sum S>0; terminates from dominant positions ⟺ finite Coxeter group | DEAD | 1/3 | branches are not reflections of any form; sign of n is conserved but multiplies no decrement |
| 16 | Masur; Schwartz 100° (solved) | Masur: Teichmüller recurrence + compactness. Schwartz: finite cover by about 221 stable "orbit tiles" + explicit infinite families near degenerate points | **TOOL / REFORMULATION, KT3 run** | 1/2 | families needed grow like 2^(h₊k): controls 1, toy 2^(0.148k) |
| 17 | Rule 110 universality vs rule-30 problems | constructive gliders; Jen-type permutivity ⇒ aperiodicity | REFORMULATION | 1/1 | permutivity analogue = Terras bijection ⇒ Φ rational on periodic words (covered) |
| 18 | Zeckendorf greedy / Zeckendorf game (solved) | descent; the game ends at the Zeckendorf form within about n log n moves | DEAD (in KT1) | 1/2 | position-weighted token class, killed by KT1 |
| 19 | Topswops, pancake sorting (solved) | lexicographic monovariant on a finite state space; "largest card ever on top" extremal argument | DEAD | 1/1 | finite state |
| 20 | Kolakoski (open) | Chvátal: finite-state relaxation, upper density ≤ 0.50084 | DEAD (as route) | 1/2 | Collatz relaxation = the bad SFT, exact on Z₂ ⇒ stops at h₊ (B1, B4) |
| 21 | Conway's $10,000 sequence (solved) vs Hofstadter Q (open) | Mallows: exact dyadic self-similarity, induction on dyadic blocks | REFORMULATION | 1/1 | renormalisation covered (dynamics M8, wildcards §7) |
| 22 | Paterson's worms (one rule open) | exhaustive simulation; the open rule is chaotic | n/a (evidence) | – | – |

**Counts:** DEAD 13, REFORMULATION 6, TOOL/REFORMULATION 1 (#16), PARTIAL (barrier) 1 (#5), n/a 1 (#22), ALIVE 0. The 22 cases are 17 solved and 5 open: #12, #13 in base 10, #20, the Q half of #21, and #22.

## 1. The meta-pattern, and how to measure it
**Pattern [ours].** Each solved proof has the form "monovariant V + residual". The residual is the set of behaviours on which V does not strictly decrease. In all 17 solved cases it is finite or a finite union of explicit families. The proofs reach this by five routes:
- **(R1) Conserved or monotone height ⇒ finite state:** #1, 2, 4, 7, 8, 9, 11, 15, 19.
- **(R2) Every branch contracts:** #9, 10, 18. Binary GCD is the instructive case: it branches 2-adically and decreases archimedeanly, like Collatz, yet it is trivial because no branch expands.
- **(R3) A size-blind well-order that commutes with the dynamics:** #14. This is the only route that tolerates astronomically expanding values.
- **(R4) An explicit self-similar description of the orbit:** #3, 13 in base 2, 16 (Masur), 21.
- **(R5) A local extremal argument on a finite recurrent set:** #6, 19.

The open cases share three features. They have no conserved height. Some branch expands. And the set of itineraries an adversary can steer through has positive entropy: the 196 carries, the aliquot drivers, the Q-sequence, rule 30, the Langton transient, and the open worm all look random, while the solved twins (base-2 Lychrel, Mallows, the highway itself) are zero-complexity.

**Measurement.** Two numbers capture the pattern.
- **Residual entropy** h_res = lim (1/k)·log₂|R_k|. Here R_k is the set of depth-k admissible 2-adic cylinders with no stopping prefix; this is KT3. For P(S) targets it equals h₊ (checked below).
- **Cycle-mean sign.** Look at the SCCs of the residual graph. A proof of the solved kind exists when every positive-entropy SCC has negative maximal cycle mean (CONTRACTING). Otherwise the residual is a closed explicit family.

On the project's ladder:

| Target | \|R_k\|, k=24…384 | h_res (slope 192→384) | known h₊ |
|---|---|---|---|
| controls P({1,7,9}), P({1,7,11}) | **1, 1, 1, 1, 1** | 0 | 0 |
| toy P({1,7,13}) | 9, 27, 1479, 1.5e7, 5.8e15 | 0.148 | 0.157 |
| test (a) P({1,4,7,13}) | 9, 27, 818, 4.0e6, 2.7e14 | 0.135 | 0.144 |
| test (b) {101,100}^N | 2, 16, 2032, 2.6e7, 3.3e16 | 0.157 | 0.164 |
| **A₃** | 16, 32, 128, 2048, 524288 | **0.0417 = 1/24 exactly** | 1/24 |
| full 3n+1 | 2.9e5 … 8.3e106 | 0.943 | 0.950 |
| negative side (3m−1) | identical to full 3n+1 | 0.943 | – (sign-blind) |
| 5n+1 (must not be provable) | 3.6e6 … 6.9e114 | 1.000 | – |

The slopes approach h₊ from below, as the polynomial prefactors predict. The controls' single residual word is 1^k, the −1 family. It is closed off by S itself: 1110 is the parity word of 7 mod 16, and 7 ∈ S, so a run of ones can end only by visiting S. In Schwartz's language, the controls need one hand-analysed infinite family. This is exactly what his 100° proof did near the right-angle boundary.

**What the pattern says about Collatz.** Collatz is a MIXED-residual problem. No solved problem in the sample is MIXED. Each one has a residual that is finite or CONTRACTING. The project's entropy frontier is therefore not special to number theory: it is the common shape of every solved iteration problem we found. The measurable gap is h_res: 0 for every solved case, and 1/24 for the gate problem A₃.

## 2. KT1: pagoda potentials (Conway's soldiers transfer). Verdict PARTIAL (barrier); P1/N3
1. **Idea.**
   - Conway's soldiers is solved by a weight w(cell) = φ^distance that no jump increases. The infinite starting army has finite total weight, equal to that of the target.
   - The same linear-in-tokens form proves termination for Bulgarian solitaire (energy), the Zeckendorf game and chip-firing (Σ position × chips).
   - The Collatz analogue: tokens are 1-bits. Take V(n) = Σ_i α_i·bit_i(n), optionally plus φ(n mod 16) and β·v₂(n+1).
   - The certificate is V(T^J n) ≤ V(n) − δ on every admissible J-block with n ≥ U.
   - V reads all ℓ bits. That is exactly the case R2 lists as **not covered** ("features reading Θ(ℓ) bits").
   - Unusually, V is sign-sensitive: positive integers have finitely many 1-bits, negative ones finitely many 0-bits.
2. **Closest work.**
   - Berlekamp–Conway–Guy, *Winning Ways* vol. 2 (1982), ch. 23 [mem].
   - Baird-Smith, Epstein, Flint, Miller, "The Zeckendorf Game", arXiv 1809.04881 (2018) [pre, opened]. The game ends at the Zeckendorf decomposition; the number of moves is at least n − Z(n) and at most about n log n. The abstract does not state the potential.
   - Björner–Lovász–Shor, Europ. J. Combin. 12 (1991) [mem].
   - R2 in note.md.
3. **Key lemma needed.** A linear bit potential (+φ, +β) whose J-block decrease holds on every admissible block. If one existed for P(S), then P(S) would follow, by descent and a finite check below U.
4. **Barriers.**
   - B1 does not bite directly: there is a threshold, and the negative cycles sit below it. The class is sign-sensitive.
   - B2: 5n+1 must fail, and it does.
   - Frontier: see the test.
5. **Test (run).** pagoda_lp.py, pagoda_strict.py, pagoda_adv.py. HiGHS LP, maximising δ with all coefficients in [−1,1], so δ* ≤ 0 is a scale-free non-existence statement on the sampled real constraints, and hence for the whole class.

   **Theory [proved, ours].** For P({1,7,9}), take n₀ = 2^k+3. Its orbit runs 3 → 5 → 8 → 4 → 2 → 1 mod 16; the first five values are admissible.
   - The constraints for J = 1, 2, 3 read α₂+α_{k−1} < α₁, α_{k−2}+α_{k+1}+α₃ < α₀+α₁+α_k, and α_{k−3}+α₂ < α₀+α₁. The φ and β values along this path do not depend on k.
   - Halving 2^k → 2^{k−1} forces α_k ≥ α_{k−1}+δ, so α_k → ∞.
   - Hence no pagoda certificate (+φ, +β) exists for the control with J ≤ 3. The cause is that odd steps densify sparse numbers.

   **LP results** (δ*; sample sizes are in the .txt files):

   | target | pure α, J=1…12 | α+φ, J=1…12 | α+φ+β·v₂(n+1), J=4/8/12/16 (L=64) | adversarial, J=12/16/24 (L=128, long growth words) |
   |---|---|---|---|---|
   | sanity (S = all odd residues) | +0.08 … +1.43 | +0.09 … +1.56 | +0.38 / +0.91 / +2.1 / +2.3 | – |
   | control P({1,7,9}) | 0 (all J) | 0 | +2.0e−5 / +1.3e−3 / +2.7e−2 / +0.14 | +7.6e−4 / +1.1e−2 / +4.8e−2 |
   | control P({1,7,11}) | 0 | 0 | 0 / +4.9e−5 / +4.6e−3 / +5.6e−2 | +1.0e−5 / +8.4e−4 / +3.2e−2 |
   | toy P({1,7,13}) | 0 | 0 | 0 / 0 / +2.9e−3 / +7.9e−2 (**sampling artefact**) | **0 / 0 / 0** (776 growth words, about 45k adversarial rows) |
   | full 3n+1 | 0 | 0 | 0 (all J) | – |
   | 5n+1 (must fail) | 0 | 0 | 0 | – |
   | negative side (3m−1, mirrored toy) | 0 | 0 | 0 | – |

   **Reading the results.**
   - The pure pagoda class fails calibration: δ* = 0 on the controls.
   - Adding the R2 feature v₂(n+1), which measures the remaining −1-loop fuel, makes the controls feasible on the sample. Feasibility on a sample is a necessary condition only.
   - The toy dies once the sample contains long admissible words of non-negative growth from its MIXED SCC. They mix the expanding 110 cycle (the −5 word) with contracting blocks. Their 2-adic patterns have bit density about 1/2, so a linear V rises at rate ≈ c·ℓ·G/2 along them.
   - With the same block alphabet, the generator finds **no** admissible growth words for the controls (0 accepted in 200,000 tries), consistent with h₊ = 0.
   - The generic-sample "feasibility" of the toy at J = 12 and 16 disappears under the adversarial sample. I report it as an artefact.
   - A₃ is not run, because it is not of P(S) form. Its words are all-expanding with density-1/2 patterns, so the same rise is predicted [sketch].
6. **Verdict.** PARTIAL (barrier). The all-bit linear class does not cross the frontier. This empirically closes, for this class with J ≤ 24 and bit length ≤ 112, the "Θ(ℓ)-bit features" gap that R2 left open. It is not a theorem.

## 3. KT3: Schwartz/McBilliards finite covers of Z₂. Verdict TOOL / REFORMULATION; P1/N2
1. **Idea.** Schwartz proved that every obtuse triangle with largest angle ≤ 100° has a periodic billiard path. His method:
   - cover the compact parameter region by finitely many stable orbit tiles;
   - handle neighbourhoods of degenerate points (right triangles) by explicit infinite families of words analysed by hand.

   **Transfer.** The parameter space becomes Z₂. A tile is a stopping cylinder: an admissible prefix with q^a < 2^t, so that every large n in it satisfies T^t n < n. A proof exists if the uncovered residual is finitely many explicit families.
2. **Closest work.**
   - R. E. Schwartz, "Obtuse triangular billiards II: one hundred degrees worth of periodic trajectories", Experimental Math. 18(2) (2009). Preprint dated 19 Aug 2008, opened at math.brown.edu/reschwar/Papers/deg100.pdf. About 221 tiles; exact BigInteger certificates; infinite families A_n, B_n near the right-angle boundary; 112.5° is a hard barrier for the approach [ref].
   - Masur, Duke Math. J. 53 (1986) [mem].
   - Terras's stopping-time cylinders [mem].
3. **Key lemma needed.** |R_k| = O(1) families. Result: P(S).
4. **Barriers.**
   - B1: the counts are sign-blind (the negative-side row equals the full 3n+1 row). The negative cycles lie inside the residual families, so the finite check finds them.
   - B2: 5n+1 has h_res = 1, so it is correctly not provable.
   - Frontier: h_res = h₊.
5. **Test (run).** cover_count.py, an exact DP, 0.9 s. Results are in the §1 table:
   - controls: |R_k| = 1 for all k ≤ 384;
   - toy: slope 0.148;
   - A₃: exactly 1/24.
6. **Verdict.** It reproduces the controls with one family and certifies the impossibility for every positive-entropy target. It is a reformulation of h₊, useful as a one-line screen: *count families*.

## 4. Short notes on the other transfers (new angles only)
- **Look-and-say splitting (#3) [proved, ours; folklore-level].** For n = 2^p·h + l with 0 ≤ l < 2^p, and j ≤ p: T^j(n) = 3^{a_j}·2^{p−j}·h + T^j(l). This follows from Lemma 0, because n and l share their first p parities. So Collatz splits exactly, but only for p steps; then the high part's parities depend on T^p(l). Conway's splitting is permanent. Collatz's lasts exactly as long as the low part's "fuel".
- **Ducci (#2).** The proof is a two-place squeeze: bounded at ∞, divisible by 2^m. The Collatz squeeze of that shape is the Dubickas pigeonhole (2^λ | x_{t₁} − x_{t₂} and x_t+1 ≤ (3/2)^t(n+1)), which is already in DEEP_DIVE and works at zero entropy only.
- **Numbers game (#15).** Donnelly, "Eriksson's numbers game and finite Coxeter groups", arXiv 0710.0173 (Eur. J. Combin., to appear at the time) [opened]:
  - Strong convergence (Eriksson): every play from a position either diverges or converges to the same terminal position in the same number of steps.
  - From dominant positions, the game terminates ⟺ the graph's Coxeter group is finite.
  - Mozes treated the symmetrisable integer case.

  This is the cleanest solved example of how **positivity enters a termination proof**: as a conserved positive multiplier of the decrement, as in the pentagon game's 2S·|y| [mem: IMO 1986 Q3]. Collatz's sign is conserved too, but it multiplies nothing.
- **Goodstein (#14).** For this route Collatz would need a state (n, b) and a "bump" that commutes with T. One near miss [ours]: in the Akiyama–Frougny–Sakarovitch rational base 3/2 (n = Σ (d_i/2)(3/2)^i, with d_i ∈ {0,1,2} generated by 2n_j = 3n_{j+1} + d_j), the odd step (3x+1)/2 is exactly *prepend digit 1*. But halving then becomes a carry cascade. This is the mirror image of base 2, where halving is a shift and ×3 is the cascade. No base makes both branches local [mem: AFS, Israel J. Math. 168 (2008)].
- **Langton (#6).** The escape uses the toggling environment. Bunimovich–Troubetzkoy, J. Stat. Phys. 67 (1992) 289–302, doi 10.1007/BF01049035 [listing opened]. Collatz has no state that changes on revisits, so the extremal-element argument reduces to "the cycle minimum has non-dropping prefixes": the KT3 residual, then Baker (B3).
- **Binary GCD (#10)** is the calibration that refines the pattern. Branch and potential at different places is harmless when every branch contracts [mem: Vallée, Algorithmica 22 (1998); Brent 1976].
- Remaining citations are [mem], not re-checked today:
  - Brandt, Proc. AMS 85 (1982); Igusa, Math. Mag. 58 (1985); Etienne, JCTA 58 (1991); Akin–Davis, Amer. Math. Monthly 92 (1985);
  - Ehrlich, Fibonacci Quart. 28 (1990); Burmester–Forrester–Intrator (1993);
  - Conway, "The weird and wonderful chemistry of audioactive decay" (Eureka 46, 1986);
  - Tardos, SIAM J. Discrete Math. 1 (1988);
  - Shapiro, Amer. Math. Monthly 50 (1943); Erdős, Math. Comp. 30 (1976); Bosma–Kane (2012);
  - Cook, Complex Systems 15 (2004); Jen, Physica D (1990);
  - Mallows, Amer. Math. Monthly 98 (1991); Chvátal, DIMACS TR 93-84 (1993);
  - Morales–Sudborough, TCS 411 (2010); Knuth, TAOCP 4A §7.2.1.2;
  - Gardner (1973) on Paterson's worms.

  The base-2 Lychrel proof (10110) is [mem], attribution unverified.

## 5. What would change the verdict
A solved iteration problem whose bad set is MIXED: it has expanding and contracting cycles in one positive-entropy component, yet a pointwise theorem is proved. None of the 22 cases qualifies. The best places to look next are the solved halves of problems that look chaotic:
- the full Cohen–Kong theorem for generalised ants (multi-colour turmites);
- Schwartz's barrier at 112.5°;
- proved results on Paterson's worms.

None of these was audited here.
