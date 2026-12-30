# Scout (Team 1): literature audit for methodologies the project has not covered

*27 Dec 2026, round 4. Methods only: nothing here is, or claims, a proof of Collatz. Scripts and data are in round4/scout/: predens.c, out_*.txt, rstation_index.md.*

## Verdict table
| # | Method (source class) | Verdict | P/N | Barrier that stops it |
|---|---|---|---|---|
| M1 | Up-down graph: distance to provable maps (Vasilyev 2026) | REFORMULATION + TOOL | 1/3 | Its provable removals are finite-state certificates, so the entropy frontier applies; B5 |
| M2 | **Threshold-direction counting**: protected predecessor density (U′) × fixed-barrier density bound (D′) | **PARTIAL** (kill test run) | 2/3 | Counting wall, rewritten in the threshold coordinate: needs exponent > 1 in M; best is 5.6·10⁻⁴ (0.05 claimed); B3 sits inside (D′) |
| M3 | (p,q)-adic Wiener–Tauberian correspondence (Siegel) | REFORMULATION | 1/2 | B1: it ranges over all of Z (−1, −5, −17 included); no estimate |
| M4 | Definability barriers (Büchi/Cobham undefinability of reachability, 2026) | TOOL (a proved barrier) | –/3 | Stops automatic certificates for reachability itself (a formal cousin of B4/R2) |
| M5 | Single-orbit arithmetic: square classes, gcd, additive/multiplicative energy (rStation cluster) | DEAD as a route; TOOL | 1/3 | Local (blocks of length ≤ √log x), conditional on abc, or true on every real path |
| M6 | Autoconjugacy + periodicity conjecture: the divergence half for all rationals | REFORMULATION | 1/3 | Harder than Collatz-divergence; still positive entropy. But B1 does not bite on the divergence half |
| M7 | Ergodic optimisation (Mañé sub-actions as rankings) | DEAD | 1/2 | B1: the drift-maximising measure sits on the fixed point −1 |

**Top two picks:** M2 (it is a cleaner statement of the counting wall, and its weak lemma (U′) survives the test) and M1 (as a tool: Vasilyev's families give a ready supply of provable maps next to Collatz for calibration).

**Does anything change the walls?** No. Details in §4: rStation 55's power saving is in the threshold, not in x. rStation 303's "base 0.837" is a weighted growth rate, not a counting exponent. Tavares 2608.27617 closes 2 of Wirsching's 3 conjectures, which is partial and unrefereed. The cycle results (rStation 247: ≤ 168 local minima; 277: ≥ 100 runs) are incremental. Chang's "29 paradigms": only 9 are reachable (see §1).

## 1. Coverage matrix
Format: methodology → where the project covers it, or **not covered**. "rS N" is rStation paper N. The full classified rStation index (470 papers, 1–470) is in scout/rstation_index.md.

**(a) Chang, arXiv 2603.11066 (v6 abstract page; the closing note is dated 14 Dec 2026).** The abstract names 9 of its 29 paradigms. The fetch tool's stored copies of the HTML (v1, v4, latest) and of the PDF stop at 120k characters, inside §7, so §13 ("architecture of the Syracuse obstruction"), where the full list presumably sits, could not be read. **The other 20 paradigms are not audited.**
| Chang paradigm | Project coverage |
|---|---|
| transfer-operator spectral theory | dynamics M4 |
| S-unit equations | arithmetic §2 (dead) |
| p-adic interpolation ("2^z non-analytic on Z₂") | arithmetic §8–9, analogues §10 |
| martingale methods | dynamics M1–M2, analogues §6 |
| modular sieving ("Mersenne bypass") | arithmetic §6 |
| formal language theory | logic §1, deep/automatic |
| cascade algebra / carry contamination | wildcards §5 (partial) |
| discrete-logarithm cycle filter | arithmetic §5 |
| Diophantine approximation | arithmetic §1, leads/baker |
| TOC items: persistent-transition law, scrambling lemma, known-zone decay | stochastic models, analogues §6 |
| phantom cycles / affine census | analogues §10, solenoid |
| Weak Mixing Hypothesis / orbit equidistribution | dynamics M5 |
| Sturmian obstruction | DEEP_DIVE complexity theorem |
| modular ranking certificates | logic §1 |

**(b) rStation (470 papers; the index pages give titles and truncated abstracts).**
| rStation class | Project coverage |
|---|---|
| A. Fourier decay and mixing, ~75 papers | dynamics M1/M4/M5 |
| B. Counting / predecessor density / fixed barriers, ~60 | DEEP_DIVE counting wall. rS 55, 303 opened, see §4 |
| C. Cycles, ~70 | arithmetic §1, leads/baker |
| D. Ranking and certificate barriers, ~27 | logic §1, deep/ranking, ai/sweep |
| E. Low-complexity parity words, ~40 | DEEP_DIVE, analogues §9 |
| F. Mahler / 9/8, 7 papers | leads/ninebyeight |
| G. Coalescence, first meetings, smaller sources, ~140 | wildcards §8, superficially (minimal criminal) |
| H. Vasilyev up-down maps and games (rS 257, 261, 264, 351, 352, 461) | **not covered** → M1 |
| H. Maps commuting with Collatz (rS 458) | ai/wild.md §1 ("only powers of T") |
| H. Closed invariant sets of shift + Collatz (rS 456) | **not covered** (Nashida's countability question) |
| H. Single-orbit arithmetic (rS 31, 137, 144, 155–165, 316, 357, 376–380) | **not covered** → M5 |
| H. Undirected-graph walks, percolation, resistance (rS 365, 367, 446) | wildcards §10 (killed: spectral windows) |
| H. De Mol's 2-tag system (rS 362) | logic (Conway/Kurtz–Simon); tag-system view **not covered** |
| H. Klarner–Rado semigroups (rS 361) | analogues §5 |
| H. Tripling implications, "fivefold–sevenfold criterion" (rS 227, 232, 343, 345) | ai/mine.md B2 (sufficient sets) |
| H. Holonomic orbit rigidity (rS 106) | DEEP_DIVE orbit series (SML); zero entropy |
| H. Chamberland's entire map (rS 462) | wildcards §4 |

**(c) arXiv 2024–2026.** arXiv search is robots-blocked, so I used OpenAlex (search "collatz" and "3x+1", arXiv source, 2024+; 285 hits, the relevant ones are all in the first page).
| arXiv paper | Project coverage |
|---|---|
| 2611.10311, 2611.20344 (Vasilyev) | **not covered** → M1 |
| 2412.02902, 2601.17030, 2507.13358 (Siegel) | dynamics M4, one line → M3 |
| 2601.12772, 2602.06066 (Büchi undefinability) | logic §4, partly (decidability of fixed k) → M4 |
| 2608.27617 (Tavares, Wirsching program) | analogues §7, partly → M2 |
| 2612.19161 (denominator-weighted thermodynamic formalism) | dynamics M4 (measure-level) |
| 2609.33018 (number rings, Archimedean) | analogues §3 |
| 2612.13882 (real step maps, Terras theorem) | analogues §6 |
| 2603.25753 ("reduction to one-bit orbit mixing") | dynamics M5 (a mixing hypothesis) |
| 2607.24844 (Christoffel words extremal) | cycles, B3 |
| 2601.15463 (determinants of modular Collatz graphs) | dynamics M4 |
| 2612.16290 (Cuntz algebra, qx+r) | wildcards §9 (killed) |
| 2611.11641 (holomorphic extensions) | wildcards §4 |
| 2512.13760, 2402.03276, 2404.12279 | stochastic / counting |
| 2511.10811 (transformers) | ai/wild §3 |
| 2610.22603 (Busy Beaver AI) | logic §8 |
| 2604.12553 (horizontal class transposition group, Kohl) | **not covered as such**; in substance it is the residue skew product (B4) |

**(d) HAL / Zenodo 2025–2026.** The HAL API is robots-blocked. OpenAlex lists 6,862 "collatz" works since 2025. In its first 89 rows, at least 25 Zenodo, Figshare, OSF and SSRN records are titled "Proof of …" or "Solution …" and are not credible (no refereeing, and several are obvious restatements). The non-proof Zenodo items are classes A and G: "Exact rates in Collatz synchronization" (10.5281/zenodo.23268750), "Quantitative synchronization…" (23268754), "Brownian motion in Collatz orbits" (23252394). Refereed 2025–26 items seen only as listing entries (not opened) are Barina, J. Supercomputing 2025 (the 2^71 bound), and papers in Discrete Math. 2025–26 (cycles; paradoxical sequences), Exp. Math. 2025 (abc) and Axioms 2025 (Furstenberg topology). All fall in classes already covered.

**(e) Older classes (Lagarias's bibliographies math/0309224 and math/0608208; Tao's blog), from memory [mem]; not re-opened.**
| Older class | Project coverage |
|---|---|
| Margenstern–Matiyasevich binomial-coefficient arithmetisation (Acta Arith. 1999) | **not covered** (→ M4 remark) |
| Monks–Yazinski autoconjugacy (Discrete Math. 2004) and Lagarias's periodicity conjecture | **not covered** → M6 |
| Kohl's RCWA transition graphs | **not covered by name**; covered in substance (B4) |
| De Mol's tag systems (2008) | **not covered** (reformulation) |
| Chamberland's real-line extension and kneading theory (1996) | wildcards §4 covers only the complex case |
| Gluck–Taylor orbit quadratic-form inequality | **not covered** (holds on all real paths: no leverage) |
| Belaga–Mignotte 3x+d embedding | B1 (rational cycles) |
| Halbeisen–Hungerbühler, Eliahou | B3 |
| Ergodic optimisation (Jenkinson's survey [mem]) | **not covered** → M7 |
| Tao's "no self-defeating object" meta-argument | wildcards §8 |

## 2. Method write-ups

### M1. Up-down graph: how far is Collatz from a provable map?
1. **Idea.** Vasilyev embeds Collatz in a lattice of maps T_S(x) = ⌈3x/2⌉ if x ∈ S, else ⌈x/2⌉. S = odds gives Collatz, and S = ℕ gives Mahler's map. All the T_S are subgraphs of one "up-down graph" G. A family of maps is bounded exactly when its subgraph has no ray (König). The method asks for the smallest change to S that makes T_S provably convergent, and tries to send that distance to 0.
2. **Closest work.** Vasilyev, arXiv 2611.10311 (Nov 2026) and 2611.20344 v2 (Nov 2026) [pre, abstracts and PDF to §7.5 opened].
   - Thm 6.4: removing the odd classes 9, 15 mod 16 gives a map all of whose orbits reach (1, 2).
   - Removing 22 classes mod 512 (density 0.043) also suffices.
   - The proofs are by "uniform descent" weight certificates (Thm 5.11) on the residue graph.
   - rS 257, 261, 264, 351, 352 and 461 answer or extend his questions; rS 246 builds related provably convergent variants [index only].
3. **Key lemma needed.** A sequence S_k ↑ odds of provably convergent sets whose removed classes R_k satisfy "every Collatz orbit visits R_k or converges", plus a way to pass to the limit. It would give only "every divergent orbit meets R_k for all k".
4. **Barriers.**
   - Every proved removal is a finite-state certificate, so by Nashida / fourier_wren (rS 32, Thm B) its avoidance set has h+ = 0.
   - {9,15} and {11,15} mod 16 are exactly fourier_wren's h+ = 0 pairs, already in ai/mine/entangle_check.py (h+ = 0 [checked in ai/mine.md]; not re-run here, because scipy is missing on this worker).
   - The limit step is B5. Fails R2. B1 is fine on the integer side, but nothing is gained.
5. **Cheap test** (not run; finite-state, so its outcome is predicted by the frontier theorem). Compute the minimal density d(k) of removed odd classes mod 2^k that makes h+ = 0 (k ≤ 6 by exhaustive search; Vasilyev's 0.125 at k = 4 and 0.043 at k = 9 are data points). Whether d(k) → 0 says how close Collatz sits to the frontier, but even d(k) → 0 is a density-zero statement.
6. **Verdict.** REFORMULATION + TOOL. P 1, N 3. Use: a ready supply of provable neighbours of Collatz on which to calibrate any new method. Each must pass on T_S(9,15) and fail on 5n+1.

### M2. Threshold-direction counting (best pick; test run)
1. **Idea.** The project's counting wall bounds the size in x of S = {N : orbit never below 2^71} (fewer than x^0.9 needed). Here a counterexample is turned into a density lower bound at a scale tied to its own minimum, and that is played against density bounds that decay in the threshold M.
   - Let a be the minimum of the tail of a bad orbit after its first odd step, so 3 ∤ a and a > 2^71.
   - Every N whose orbit reaches a while staying ≥ a/2 lies in S_M = {N : T^t(N) > M for all t}, with M = a/2 − 1.
2. **Closest work.**
   - fourier_wren, rS 55 (29 Oct 2026, one "Accept" review; assembly not formalised) [pre, opened]: E(X, N₀) = #{N ≤ X : Col^m(N) > N₀ ∀m} ≤ K·X·N₀^(−c′)·exp(C√log N₀), with c′ = c_B/ln 2 ≈ 5.61·10⁻⁴. Its Thm 4 claims c′ up to about 0.05.
   - fourier_wren, rS 10: π_a(x) ≥ c·x/a, conditional on (J) [pre, via ai/mine.md].
   - Tavares, arXiv 2608.27617 (Aug 2026, math.GM) [pre, abstract]: proves Wirsching's Conjecture 1 and Conjecture 3 on a comparison class. Conjecture 2 and (⋆3) remain open, so uniform positive predecessor density is not proved.
3. **Key lemmas; the implication is proved here.**
   - (U′): lower density of P(a) = {N : orbit visits a, staying ≥ a/2 until then} is ≥ c/a for all a > 2^71 with 3 ∤ a.
   - (D′): upper density of S_M is < c/(2M+2) for all M ≥ 2^70.
   - Proof that (U′) + (D′) + Barina imply Collatz, cycles included: P(a) ⊆ S_{a/2−1}, because the orbit stays ≥ a/2 before a and ≥ a after it. So c/a ≤ dens S_{a/2−1} < c/a, a contradiction.
4. **Barriers.**
   - B1 passes. (U′) is positivity-blind (it holds on the negative side, see the test). On the negative side the scheme correctly stops at the cycles: there S_M = ∅ for M ≥ 17, and −1, −5, −17 are left to the computation below 2^71.
   - B2 passes: (U′) fails for 5n+1 (test), and it is a statement about the backward tree, which general Conway maps lack.
   - B3: a cycle with minimum a forces dens S_{a/2} ≥ c/a, so any proof of (D′) must exclude cycles. The transcendence input has to hide in (D′).
   - B5 and the counting wall: (D′) needs a threshold exponent > 1, with explicit constants for every M ≥ 2^70. Proved: 5.6·10⁻⁴ (0.05 claimed). This is the same wall in a new coordinate. Tao-type Fourier bounds lose a small power of the scale at each stage, and nothing in sight reaches exponent 1.
   - Entropy frontier: silent, since this is a counting method.
5. **Test (run)**: §3.
6. **Verdict.** PARTIAL. P 2, N 3.
   - New for the project: (i) the threshold form of the counting wall, which treats cycles and divergence together; (ii) evidence that the predecessor half (U′) is not the obstacle.

### M3. (p,q)-adic Wiener–Tauberian correspondence
1. **Idea.** Siegel attaches to a Collatz-type H a function χ_H: Z_p → Z_q.
   - A nonzero integer x is periodic exactly when x = χ_H(z) for some rational p-adic z that is not a nonnegative integer.
   - Periodicity of x is "essentially equivalent" to the translates of the Fourier transform of χ_H − x spanning a dense subspace, by a (p,q)-adic Wiener Tauberian theorem.
   - The method would prove non-vanishing or Tauberian conditions for all x except the known cycles.
2. **Closest work.** Siegel, arXiv 2412.02902 (Dec 2024) [pre, abstract]. The same author: 2601.17030 (Hydra maps, numens) and 2507.13358 [listing only]. The project cites him in one line (dynamics.md M4).
3. **Key lemma needed.** A Tauberian non-degeneracy estimate uniform in x ∈ Z∖{−1, −5, −17, 1, 2}. It would settle cycles; divergence needs Siegel's conditional extension to irrational z.
4. **Barriers.** B1 is explicit: the statement ranges over x ∈ Z∖{0}, so the negative cycles are values of χ₃ too, and any proof must single them out by hand. It passes B2 only if the estimate is specific to 3. B3: it is a reformulation of cycle equations, with no 2^a/3^b separation. No estimates exist.
6. **Verdict.** REFORMULATION. P 1, N 2.

### M4. Definability barriers as formal B4
1. **Idea.** Turn "no automatic certificate" into theorems.
   - Dhiman–Pandey prove that the reachability relation of T_{q,d} (q + d a power of 2; T_{3,1} included) is not first-order definable in Büchi arithmetic ⟨ℕ, +, V_q⟩. Equivalently, no finite automaton recognises it in base q.
   - The proof: otherwise the powers of 2 would be definable, contradicting Cobham.
   - Combine this with logic §4 (fixed k is decidable) and R2.
2. **Closest work.** arXiv 2602.06066 v2 (Jun 2026) [pre, abstract]; 2601.12772 (transition relation, listing only); rS 466 (Cobham collapse, all-base non-automaticity) [index only].
3. **Use.** A proved, unconditional barrier: any certificate that defines reachability inside an automatic structure is impossible. It does not touch rankings (which need not define reachability), so B4/R2 remain the operative walls.
4. **Barriers.** Not applicable: it is a barrier, not a route.
6. **Verdict.** TOOL. N 3.

### M5. Single-orbit arithmetic (square classes, gcd, energies)
1. **Idea.** Use the multiplicative structure of the odd states themselves, not just their sizes and residues, to force descent.
   - rS 376 (lean_assurance_lab, 16 Dec 2026, one "Accept" review) [pre, opened]: for large x and k ≤ √(log₂ x)/8, if a block x₀…x_{k−1} has square-class rank r₂ < k − 2, then x_{k−1} < 2^(−k)·x.
   - Its proofs use the abc conjecture and an external "moving binary forms" inequality.
   - The cluster rS 31, 144, 155–165 and 357 proves power-saving energy bounds for N consecutive states [index only].
2. **Key lemma needed.** Long-range control: low multiplicative rank along a divergent orbit.
3. **Barriers.**
   - rS 376 is local (block length ≤ √log x), conditional on abc, and "leaves convergence open". It is the arithmetic analogue of bounded lookahead (R2).
   - The energy bounds plausibly hold for every real admissible path (lacunary-type growth), so they cannot separate integers. This is the empty-bad-set pattern of freelan_lab rS 203.
   - It does use integrality, so B1 is respected in principle.
4. **Verdict.** DEAD as a route; TOOL for local lemmas. P 1, N 3.

### M6. The divergence half for all rationals (autoconjugacy / periodicity conjecture)
1. **Idea.** Lagarias's periodicity conjecture says every rational 2-adic integer has an eventually periodic parity vector. That is "no rational orbit diverges", and it is equivalent to the Bernstein–Lagarias conjugacy Φ mapping eventually periodic words onto Q ∩ Z₂. Monks–Yazinski's autoconjugacy Ω = Φ∘V∘Φ⁻¹ (V = bit complement) recasts it as "Ω preserves Q" [mem].
2. **Point new for the project.** B1 is a cycle barrier. For the divergence half, a positivity-blind method is allowed, because no rational orbit is believed to diverge: the negative side has cycles but no divergence. The method fits the project's split: cycles need transcendence (B3); divergence may come from a theorem about all rationals.
3. **Barriers.**
   - It is stronger than Collatz-divergence.
   - The bad set (aperiodic words with odd density > log₃2) has positive entropy, so it sits behind the frontier.
   - B2: for 5n+1 the analogous statement is false (integers diverge), so a proof must use 3.
4. **Verdict.** REFORMULATION. P 1, N 3. Recommend writing "B1 applies to cycles only" into the barrier checklist.

### M7. Ergodic optimisation (sub-actions as rankings)
1. **Idea.** Mañé's lemma gives a continuous sub-action u with f ≤ m(f) + u∘T − u. Take f = log-drift on Z₂, so that u is a ranking certificate.
2. **Barriers.** It fails B1 at once: the drift-maximising invariant measure is the fixed point −1 (all odd steps, drift log₂(3/2) > 0), so m(f) > 0. Restricting to "measures charged by integers" is not a closed invariant condition. This is the measure version of deep/ranking.md.
3. **Verdict.** DEAD. P 1, N 2.

## 3. Kill test for M2: is the predecessor half (U′) the obstacle?
**Script.** scout/predens.c (C, about 15 min in all on 4 cores; outputs in scout/out_q*_s*_x*.txt). Map: n odd → (qn+1)/2, n even → n/2.
- For 28 targets a ∈ [2^10, 2^16] (odd, prime to 3 and to q), count N ≤ X (or N ≥ −X) whose orbit hits a while every earlier state is ≥ a/2 in absolute value.
- Report c(a) = count·|a|/X. If (U′) holds, c(a) is stable in X and bounded below in a.

| Run | X | mean c | min c | max c | Verdict |
|---|---|---|---|---|---|
| 3n+1, positive | 2^24 | 5.29 | 0.430 | 29.2 | |
| 3n+1, positive | 2^28 | 5.24 | 0.414 | 28.8 | stable: each a moves ≤ 6% (2^24 → 2^28); no decay over 2^10 → 2^16 (per-octave minima 0.78, 0.41, 2.12, 2.34, 0.61, 3.42, 1.40) |
| 3n+1, negative side (control) | 2^28 | 6.20 | 0.519 | 20.1 | linear too: (U′) is positivity-blind, as predicted |
| 5n+1, positive (must fail) | 2^22 | 0.681 | 0.081 | 3.47 | |
| 5n+1, positive (must fail) | 2^24 | 0.430 | 0.052 | 2.21 | |
| 5n+1, positive (must fail) | 2^26 | 0.269 | 0.032 | 1.38 | |
| 5n+1, positive (must fail) | 2^28 | 0.165 | 0.020 | 0.84 | decays steadily: ×0.63, ×0.625, ×0.615 per ×4 in X |

**Reading.**
- (U′) passes on 3n+1 and on the negative side.
- It fails on 5n+1: c falls by about ×0.62 for each ×4 in X (four sizes, 2^22 to 2^28), so counts grow like X^0.66. Predecessor sets of 5n+1 are density-zero, as they should be (most 5n+1 orbits escape; 1.6·10⁷ of 2^24 passed 2^60).
- The large spread of c(a) is Wirsching's 3-adic class effect, and it does not grow with a.
- So the predecessor half is not where M2 fails. All the difficulty sits in (D′): a threshold exponent > 1 against a proved 5.6·10⁻⁴.
- Calibration status:
  - The must-succeed control passes: 3n+1 stable.
  - The must-fail control fails as required: 5n+1 sublinear.
  - The negative side behaves like the positive side, which shows that positivity must enter through (D′) plus the computation, not through (U′).

## 4. Does anything from 2025–2026 change the walls?
- **Counting wall: no.**
  - rS 55 bounds the density of {N : orbit stays above N₀ forever} by K·N₀^(−5.6·10⁻⁴)·exp(C√log N₀). This is linear in x, so the x^0.9 bridge is untouched. In the threshold coordinate of M2 it falls short of the needed exponent 1 by a factor ≥ 20 even with the claimed 0.05.
  - rS 303 ("avoidance base 0.766 → 0.837") is the growth rate β of a v⁻²-weighted mass of avoiders, H_{k+s} ≥ c·β^s·H_k, not an exponent of x. The paper itself caps the method at about 0.953.
  - Tavares 2608.27617 leaves Wirsching's chain open at Conjecture 2 / (⋆3).
- **Entropy frontier: no counterexample.**
  - Vasilyev's proved removals ({9,15} and {11,15} mod 16, 22 classes mod 512) are finite-state certificates, hence h+ = 0 by the 2026 dichotomy.
  - rS 376 is local and conditional on abc.
  - Dhiman–Pandey (2602.06066) adds a proved barrier: no automatic structure defines reachability.
- **Cycles: incremental only.** rS 247 (no cycle with ≤ 168 local minima), rS 277 (≥ 100 runs), rS 141/151 (canonical height ≤ 1: ≥ 4.78·10^15 odd steps), and a Discrete Math. 2025 note "Collatz high cycles do not exist" (listing only, not opened).
- **Claimed proofs.** At least 25 2025–26 Zenodo, Figshare, OSF and SSRN records titled "Proof of…" (OpenAlex); arXiv 2502.20642 and 2310.13035 ("Collatz conjecture becomes theorem"), seen in search results only. None is refereed, and none was read in depth. Treat them as not credible.

## Sources opened (27 Dec 2026)
- arXiv abstracts:
  - Chang 2603.11066 (also the HTML v1 and v4, and the PDF, truncated)
  - Vasilyev 2611.10311, and 2611.20344 v2 (abstract and PDF to §7.5)
  - Tavares 2608.27617
  - Siegel 2412.02902
  - Dhiman–Pandey 2602.06066
- rStation: the index https://rstation.ai/problems/collatz/papers and 9 continuation pages; papers 55, 303, 376.
- OpenAlex API: works?search=collatz (2025+, all sources; 2024+, arXiv source S4306400194), and works?search=3x+1 problem (arXiv, 2024+).
- Also opened: sotaverified.org/papers/260311066 and the themoonlight review of Chang (no paradigm list in either).
- Blocked: arxiv.org/search (robots), api.archives-ouvertes.fr (robots), curl to rstation.ai and export.arxiv.org (proxy), arxiv.org/a/lagarias_j_1 (rate limit).
- [mem], not re-opened: Lagarias math/0309224 and math/0608208 contents; Margenstern–Matiyasevich 1999; Monks–Yazinski 2004; De Mol 2008; Chamberland 1996; Gluck–Taylor; Jenkinson's ergodic-optimisation survey; Kohl's RCWA papers.
