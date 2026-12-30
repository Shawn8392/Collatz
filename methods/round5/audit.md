# Round 5, agent "audit": the literature audit round 4 could not finish

*28 Dec 2026. Methods only: nothing here is, or claims, a proof of Collatz. Scripts and outputs: round5/audit/
(fiber57.py/.txt, realext.py/.txt, negfate.py/.txt).*

**Bottom line.**
- **Chang:** all 29 paradigms read, from the full v7 PDF (233 pp.; curl fetches it whole, the fetch tool's copy stops
  at 120k characters).
  - 24 map to existing project files; 3 are covered only superficially and 1 partially.
  - 1 (Iwasawa towers) is not covered.
- **Chang's "sharpest reduction" (Thm 12.1 / Conj 12.2) fails the negative-side control.** Its trivially satisfied case
  carries h+ = 0.921.
- **Chang's abstract dimension "≈ 0.68"** is for a restricted subset. The full never-below-start set has dimension 0.950.
- **Lagarias:** 24 classes, 5 of them not covered.
- **In all:** 11 classes are uncovered or superficial. None crosses the walls.

## Verdict table
| # | Class (source) | Before | Verdict | P/N | What stops it |
|---|---|---|---|---|---|
| U11 | Fiber-57 information-rate reduction (Chang Thm 12.1 / Conj 12.2) | not covered | **DEAD as a reduction** (test A) | 1/3 | Its step "bounded chains ⇒ descent" fails on Z₂: −1 and −17 never visit fiber 57 and never contract. The trivial case R = 0 has h+ = 0.921 (calibrated), so R2 applies |
| U2 | Real-line interpolation + Singer's theorem (Chamberland 1996) | flagged in round 4, not covered | **REFORMULATION** (test B) | 1/3 | Positive cycle ⟺ attracting (passes B1 for cycles). But critical points just shadow the integer orbits (387 of 398), and non-integer attracting "shadow" cycles sit beside integer cycles of both signs |
| C | Chang's dimension claim (abstract (iii)) | — | **CORRECTION** (test C) | — | 0.6942 is for the safe-class subshift C∞. {x ∈ Z₂ : never below start} has dimension H₂(log₃2) = 0.950 = h+ |
| U1 | Iwasawa / cyclotomic towers (Chang #23) | not covered | DEAD | 1/2 | Residue data (B1, R2). Counts grow like 2^0.95k, which is not Iwasawa form |
| U3 | Post tag systems (De Mol 2008) | not covered | REFORMULATION | 1/2 | Tag systems with ν = 2 are universal (B2). Word potentials are rankings (B4/R2) |
| U4 | Binomial arithmetisation (Margenstern–Matiyasevich 1999) | not covered | DEAD | 1/2 | Congruences are local, so −1, −5, −17 satisfy them (B1) |
| U5 | Quasi-polynomial iteration (Lagarias overview §8) | not covered | DEAD | 1/1 | Contains Conway maps (B2) |
| U6 | Permutation siblings (Collatz's U(n), Venturini; C4, C5) | not covered | TOOL (control) | –/3 | Zero-drift bijection: a free negative control for drift methods |
| U7 | Coalescence / orbit merging (Chang #17, #25) | superficial | DEAD | 1/1 | Merging with a convergent orbit is Collatz itself (B5) |
| U8 | Digit-sum / Hamming-weight Lyapunov (Chang #18) | superficial | DEAD | 1/1 | An expectation only (B5). As a ranking, B4/R2 apply |
| U9 | Archimedean phase, Galperin analogy, Benford (Chang Rem. C.42; Lagarias–Soundararajan; Kontorovich–Miller) | superficial | DEAD | 1/2 | θ_t mod 1 = t·log₂3 mod 1 exactly. Benford is distributional |
| U10 | Pseudorandomness / complexity hardness (Lagarias §7; Chang Conj 13.6) | partial | TOOL (framing) | 1/2 | Conj 13.6, read literally, is false for f = (log m)². Fooling finite tests is B4/R2 |

**Top two.**
1. U11, an audit result: do not cite Chang's Theorem 12.1 as a reduction.
2. U2, the only uncovered class with a clean positivity mechanism. The kill test shows it is a reformulation.

## 1. Chang, arXiv 2603.11066 v7 (14 Dec 2026), all 29 paradigms
Full PDF, fetched with curl from arxiv.org/pdf/2603.11066 (6.06 MB, 233 pages). [pre]: unrefereed, written with Claude
Opus 4.6 and GPT 5.4 (its acknowledgements).

**Theorem 13.1 (Paradigm Exhaustion), verbatim:**
> "Every known mathematical framework for converting distributional convergence statements ("almost all orbits
> descend") into pointwise statements ("all orbits descend") encounters an irreducible obstruction when applied to
> the Syracuse map. Specifically, the following 29 paradigms each produce density-1 convergence results but fail to
> reach the all-n conclusion: […]"

**Theorem 13.2 (Barrier Characterization), verbatim:**
> "The distributional-to-pointwise gap for the Syracuse map is equivalent to the divergence component of the Collatz
> conjecture. That is, proving "no orbit diverges" is exactly as hard as bridging from "density-1 of orbits converge"
> to "all orbits converge." No reduction to a simpler statement is achieved by any of the 29 paradigms above."

The abstract: "We identify the Distributional-to-Pointwise Gap as the irreducible core of the conjecture and prove it is
equivalent to the divergence component: no reduction to a simpler statement is achieved."

**Comment.** Neither has mathematical content.
- 13.1 ranges over "every known framework", which is not a formal class.
- 13.2 is a tautology: density 1 is classical (Terras, Everett [mem]), so bridging density 1 to all n is the
  divergence half itself. It restates the project's B5.

| # | Chang's paradigm (his stated failure) | Project coverage |
|---|---|---|
| 1 | Transfer-operator spectral analysis | dynamics M4; round4 transfer #1 |
| 2 | Affine Fractional Identity (tautological) | SYNTHESIS "convergent finding"; wildcards §1 |
| 3 | 2-adic Mahler series | arithmetic §8; deep/series |
| 4 | Measure rigidity (Furstenberg/Rudolph/Shmerkin–Wu) | dynamics M3; ai/wild §1 |
| 5 | Carry propagation / bit mixing | wildcards §5; analogues §8; dynamics M5 |
| 6 | Automata-theoretic complexity | logic §1, §4; deep/automatic; round4 wild §2, scout M4 |
| 7 | S-unit / subspace theorem | arithmetic §2–3 |
| 8 | Baker / irrationality measure of log₂3 | arithmetic §1; ai/leads/baker |
| 9 | Renewal theory | analogues §6; dynamics M2 |
| 10 | Martingales | dynamics M1–M2; analogues §6 |
| 11 | Modular sieve / finite extinction (Mersenne bypass) | arithmetic §6; note R2 (stronger) |
| 12 | Boolean Fourier analysis | round4 wild §12; dynamics M5 |
| 13 | Tao amplification | dynamics M1 |
| 14 | Borel–Cantelli | B5; dynamics M1 |
| 15 | Compactness in Z₂ | wildcards §6; round4 wild §9 |
| 16 | 2-adic potential theory | dynamics M7; round4 scout M7; deep/ranking |
| 17 | Orbit coalescence | wildcards §8, superficial → **U7** |
| 18 | Digit sum / Hamming weight | dynamics (one line), superficial → **U8** |
| 19 | Ising / spin-chain entropy | wildcards §10 (killed) |
| 20 | Expander-sieve rigidity | round4 transfer #2 |
| 21 | Diophantine fractional-part cancellation | arithmetic §1, §4 |
| 22 | p-adic interpolation / Strassmann | arithmetic §8–9; analogues §10 |
| 23 | **Iwasawa / cyclotomic tower** | **not covered** → U1 |
| 24 | Height descent | arithmetic §9; dynamics M7 |
| 25 | Coalescence / orbit merging | as #17 → U7 |
| 26 | Cascade algebra / "BF staircase" | wildcards §5, partial |
| 27 | CRT hierarchy / exponential sums | arithmetic §5; ai/leads/baker |
| 28 | Lattice reduction / LLL | in substance (Simons–de Weger): arithmetic §1, ai/leads/baker |
| 29 | Discrete-logarithm obstruction | arithmetic §5 |

**Results there that the project lacks** (all [pre]):
- **(a) Thm 12.1 / Conj 12.2:** see U11.
- **(b) Dimension.** Abstract (iii) claims "Hausdorff dimension ≈ 0.68" for "the set of potential divergent starting
  points". The §10 computation is for the safe-class subshift C∞ (0.6942, reproduced). The full set has 0.950.
- **(c) Cycle facts.**
  - D = 2^E − 3^L > 2^F for all L ≥ 3 (computation to L = 2500, plus Laurent 2008). F is the paper's exponent budget;
    F = 13 at L = 22.
  - ord_D(2) > F.
  - A "triple filter" blocks 100% of tested L.
  - All incremental; B3 is unchanged.
- **(d) L_div is not context-free.** Weaker than the project's non-ω-regularity and Büchi undefinability.
- **(e) Appendix C:** cylinder-averaged density-1 convergence via ρ ≤ 5/32. Measure level (B5).
- **(f) Conj 13.6:** see U10.

## 2. Lagarias: overview, the book, and both bibliographies
**Opened in full (curl from arxiv.org):**
- the overview, arXiv 2111.02635, which is the survey chapter of *The Ultimate Challenge* (AMS 2010), pp. 3–29;
- bibliography I, math/0309224 v13 (1963–1999);
- bibliography II, math/0608208 v6 (2000–2009).

**Book contents.** The AMS page was not opened. This list is rebuilt from the overview's "(in this volume)" references:
- Lagarias's overview, and his 1985 survey (reprinted);
- surveys by Chamberland (number theory and dynamics), Matthews (Markov chains and ergodic theory), Michel–Margenstern
  (computation) and Kontorovich–Lagarias (stochastic models);
- Oliveira e Silva (verification);
- reprints of Coxeter, Conway ("Unpredictable iterations", FRACTRAN) and Guy;
- the 1963–1999 bibliography.

**Frame.**
- §5 lists six areas: number theory, dynamical systems, ergodic theory, logic/computation, stochastic models, and
  computer science.
- §7 gives two hardness mechanisms: pseudorandomness and non-computability.
- §8 lists conjectures C1–C5, the bound π₁(x) > x^(1−ε), and research directions: Matthews's Markov models, ergodic
  maps simulating computation, quasi-polynomials, finite-ring toys, and Farkas/Klarner–Rado semigroups.

**Classes.** The bibliographies carry no taxonomy, so this grouping is mine. Every name was checked in the text.

| Class (examples) | Project coverage |
|---|---|
| L1 Cycles via linear forms / continued fractions (Steiner, Chisala 1994, Eliahou 1993, Halbeisen–Hungerbühler, Simons–de Weger, Brox) | arithmetic §1; ai/leads/baker |
| L2 Rational cycles, 3x+k (Lagarias 1990, Belaga–Mignotte) | B1; arithmetic |
| L3 Stopping-time densities (Terras, Everett, Allouche, Korec, Venturini) | dynamics M1 |
| L4 Predecessor counts, trees, difference inequalities (Krasikov–Lagarias, Applegate–Lagarias, Wirsching) | DEEP_DIVE counting wall; round4 M2 |
| L5 2-adic conjugacy, ergodicity, autoconjugacy (Akin 2004, Bernstein, Monks–Yazinski) | analogues §10; round4 M6 |
| L6 Generalized maps, Markov chains, Borel measures (Matthews–Watts, Matthews 1992, Leigh, Heppner) | dynamics M4; analogues §6–7 |
| L7 Undecidability (Conway, Kurtz–Simon, Michel, Margenstern) | logic §3, §8 |
| L8 **Tag systems** (Post; De Mol 2008) | **not covered** → U3 |
| L9 **Binomial arithmetisation** (Margenstern–Matiyasevich 1999) | **not covered** → U4 |
| L10 **Real-line extension** (Chamberland 1996; Dumont–Reiter 2003) | **not covered** → U2 |
| L11 Complex extension (Letherman–Schleicher–Wood, Exp. Math. 8 (1999)) | wildcards §4 |
| L12 Functional equations (Berg–Meinardus) | arithmetic §7; deep/series |
| L13 Stochastic models (Lagarias–Weiss, Kontorovich–Lagarias, Kontorovich–Sinai, Borovkov–Pfeifer) | analogues §6; dynamics M2 |
| L14 Benford's law (Lagarias–Soundararajan 2006; Kontorovich–Miller 2005) | analogues §6, one line → U9 |
| L15 Semigroups (Klarner–Rado, Farkas, Applegate–Lagarias) | analogues §4–5 |
| L16 Ring analogues (Hicks–Mullen–Yucas–Zavislak 2008; number fields) | analogues §1, §3 |
| L17 Cellular automata, digit pictures | analogues §8; wildcards §2 |
| L18 **Permutation siblings** (Collatz's U(n), Venturini; C4, C5) | **not covered** → U6 |
| L19 Verification records (Oliveira e Silva, Roosendaal) | counting wall |
| L20 Hardness: pseudorandomness, unprovability | logic §3, §9; dynamics M5 → U10 |
| L21 **Quasi-polynomial functions** | **not covered** → U5 |
| L22 Mahler 3/2, Z-numbers (Flatto) | ai/leads/ninebyeight |
| L23 Kohl's RCWA groups | round4, in substance (B4) |
| L24 "Ergodic + universal?" problem | logic + B2, in substance |

Bibliography II calls the claimed proofs of Yamada 1981, Cadogan 2006 and Bruckman 2008 incomplete.

## 3. Other surveys
- **Wirsching, LNM 1681** (contents from a library catalogue, find.library.upatras.gr):
  1. Some ideas around 3n+1 iterations;
  2. Analysis of the Collatz graph;
  3. 3-adic averages of counting functions;
  4. An asymptotically homogeneous Markov chain;
  5. Mixing and predecessor density.

  All covered (analogues §7; round4 M2).
- **Chamberland's English survey** is on his web page (per bibliography II). people.grinnell.edu did not resolve. Not
  read.
- **Matthews's notes:** numbertheory.org did not resolve. A search returned three unrefereed arXiv papers by Tremblay
  (1907.13302, 1909.00213, 1910.11798; first pages read). They claim cycle counts are finite. Not credible.
- **Tao's blog** is not allowed by this session's network settings. An archive-mirror attempt was blocked by the
  permission system. Not read. His arXiv 1909.03562 is in dynamics.md, ai/mine.md and DEEP_DIVE.md.

## 4. Write-ups (template compressed)
**U11. Chang's fiber-57 information-rate reduction.**
- **(1) Idea.** Thm 12.1: Collatz holds if every orbit's normalised rate R_r stays below 1. R_r is the share of
  "inter-chain" fiber-57 visits (odd n ≡ 57 mod 64) whose ⌊n/64⌋ mod 8^r lies in I₂ = {7, 27, 31, 59, 63}, divided by
  the baseline 5/64. Chang calls it "the sharpest known quantitative reduction".
- **(2) Closest work.** Chang §12 and App. B (Prop. B.1–B.8, Thm B.13, Lemma B.15, Thm B.18) [pre].
- **(3) Key lemma.** R_r < 1 ⇒ chain lengths bounded ⇒ the orbit descends below its start.
- **(4) Barriers.**
  - An orbit with no fiber-57 visits has zero "supply", so it meets the hypothesis trivially.
  - −1 and −17 are such orbits on Z₂, and they never contract. So the step must use positivity, which residue-class
    kernels cannot see (B1).
  - On positive integers, the R = 0 case alone is "every orbit that eventually avoids the T-parity word 101101
    converges". Its bad set has h+ = 0.921 (full Collatz: 0.950), so R2/B4 forbid any residue or frequency certificate.
  - The whole problem therefore sits in the chain B.13 → B.15 → B.18, which I did not audit line by line.
- **(5) Test.** §5A.
- **(6) Verdict.** DEAD as a reduction. P 1, N 3.

**U2. Real-line interpolation plus Singer.**
- **(1) Idea.**
  - f(x) = x + 1/4 − (x/2 + 1/4)cos πx interpolates T, with negative Schwarzian on R⁺ (Chamberland).
  - f′ = 1/2 or 3/2 at integers, so an integer cycle has multiplier 3^a/2^L.
  - n(2^L − 3^a) = c_w > 0 for n > 0, so positive cycles are exactly the attracting ones and negative cycles repel
    [proved; checked |n| ≤ 2000].
  - Singer [mem]: each attracting cycle attracts a critical point. So "no new positive cycle" ⟸ "no critical point
    goes to an unknown cycle".
- **(2) Closest work.**
  - Chamberland, *Dyn. Contin. Discrete Impuls. Syst.* 2 (1996) 495–509, via bibliography I #35: attracting A1 = {1, 2}
    and A2 = {1.19253…, 2.13865…}, plus a chaotic null set.
  - Letherman–Schleicher–Wood 1999; Dumont–Reiter 2003.
- **(3) Key lemma.** Classify the fates of all critical points. There is one at distance 0.09/n to 0.30/n from each
  integer n (checked for 3 ≤ n ≤ 400).
- **(4) Barriers.**
  - B1 passes for cycles.
  - No leverage:
    - critical orbits shadow integer orbits;
    - when an orbit climbs, they decouple into chaotic real dynamics;
    - attracting non-integer shadows of integer cycles exist on both sides, so arithmetic is still needed.
  - B2: for 5x+1 it finds the 13- and 17-cycles, as it must, so nothing is specific to 3.
  - It says nothing on divergence, and B3 is absent.
- **(5) Test.** §5B.
- **(6) Verdict.** REFORMULATION. P 1, N 3.

**U1. Iwasawa towers.**
- **(1) Idea.** Treat Z/2^k and Z/3^k as Z_p-towers, and look for invariants growing like μp^k + λk + ν that detect bad
  orbits.
- **(2) Closest work.** Chang Result 297 ("λ ≈ 0.14 distinguishes late from early crossers") [pre]; Wirsching ch. 3.
- **(4) Barriers.** Residue data: −1, −5 and −17 live in every tower (B1), and R2 applies. The never-below-start counts
  grow like 2^0.95k, which is not Iwasawa form.
- **(6) Verdict.** DEAD. P 1, N 2.

**U3. Tag systems.**
- **(1) Idea.** De Mol (*TCS* 390 (2008) 92–101; bibliography II #26; overview §7) shows 3x+1 is the reachability
  question 0ⁿ →* 0 for T_C ∈ T(3,2), with rules 0→12, 1→0, 2→000. Extend Post's T(2,2) decision method, or find a
  word potential.
- **(4) Barriers.** ν = 2 tag systems are undecidable in general (Cocke–Minsky, Wang, as cited in the overview), so any
  method needs T_C's rules (B2). A word potential is a ranking (B4/R2).
- **(6) Verdict.** REFORMULATION. P 1, N 2.

**U4. Binomial arithmetisation.**
- **(1) Idea.** Margenstern–Matiyasevich (*Acta Arith.* 91 (1999) 367–378; bibliography I #120) give a ∀∃ binomial
  formula for Collatz. Attack the cycle half with Kummer/Lucas congruences.
- **(4) Barriers.** Congruences are local, so −1, −5, −17 satisfy them (round 4 wild §7). Divergence has no "no
  solution" form.
- **(6) Verdict.** DEAD. P 1, N 2.

**U5. Quasi-polynomial iteration** (overview §3, §8). The class contains every generalized Collatz map (B2), so nothing
in it is specific to 3. DEAD (a generalisation, not a method). P 1, N 1.

**U6. Permutation siblings.** U(2n) = 3n, U(4n±1) = 3n±1 is a zero-drift bijection; C4 and C5 ask about its cycles and
orbit densities. Use it as a free negative control: a drift-based method must say nothing about U. TOOL. N 3.

**U7. Coalescence.** Chang (Result 302): 94% of orbits merge within 100 steps. A divergent orbit merges only inside its
own thin backward tree (ai/wild §2), and "merges with a convergent orbit" is Collatz itself (B5). DEAD. P 1, N 1.

**U8. Digit-sum Lyapunov functions.** E[Δhw] < 0 holds only in expectation (B5). On Z₂, −1 = …111 is fixed with
infinite weight. Corrected forms (hw + c·log n) are dynamics M7. DEAD. P 1, N 1.

**U9. Archimedean phase.** Chang pairs the 2-adic coordinate with θ_t = Σ(log₂3 − v_i) and asks for a "deterministic
discrepancy theorem".
- θ_t mod 1 = t·log₂3 mod 1 exactly (S_t is an integer), so the claimed equidistribution is Weyl's theorem and carries
  no orbit information.
- Benford along an orbit is distributional (B5). θ is defined identically on the negative side (B1).
- DEAD. P 1, N 2.

**U10. Pseudorandomness / complexity.**
- Lagarias (§7) links 3x+1 pseudorandomness to the existence of pseudorandom generators.
- Chang's Conj 13.6: no poly-time algorithm decides from m whether S_L > L·log₂3 for some L ≤ f(m), "where f is any
  fixed computable function growing slower than m". Read literally it is false: for f = (log m)², simulation is
  polynomial in log m. It needs f ≥ m^ε.
- Fooling finite test classes is B4/R2.
- TOOL. P 1, N 2.

## 5. Kill tests (single-threaded Python; each under 3 min)
**A. fiber57.py (U11, C).** h+ is computed as the maximum over SCCs of min over s ≥ 0 of log₂ρ(M_s), in bits per T-step.

*Calibration (must succeed):*

| Target | h+ computed | Brief |
|---|---|---|
| Full map | 0.9500 | 0.95 |
| P({1,7,9}) mod 16 | 0 | 0 |
| P({1,7,11}) mod 16 | 0 | 0 |
| P({1,7,13}) mod 16 | 0.1566 | 0.157 |

*Target:*
- The T-word of 57 mod 64 is 101101.
- "Never visits 57 mod 64": **h+ = 0.9208**. Avoiding {57, 25}: 0.9003.

*Control that must fail (Z₂):*

| Cycle | Fiber-57 visits | Multiplier |
|---|---|---|
| −1 | 0 | 1.5 |
| −17 | 0 | 2187/2048 = 1.068 |
| −5 | every second step, q ≡ 63 ∈ I₂ (R₂ = 12.8) | 1.125 |

*Positive orbits (20,000 random n ≈ 2⁶⁴):* 94,478 fiber-57 visits, 6,656 in I₂. That is 0.902 × baseline,
unfiltered; Chang's inter-chain figure is ≤ 0.70.

**B. realext.py, negfate.py (U2; c_n for n = 3…400; 120 digits).**

*Multipliers (|n| ≤ 2000):*
- 3x+1: {1,2} 0.75, attracting. The cycles at −1, −10 and −136 (the −17 cycle) repel: 1.5, 1.125, 1.068.
- 5x+1: 1, 13 and 17 attract (0.781, 0.977, 0.977). −2 repels (1.25).
- 3x−1: 1, 5 and 17 repel. −2 attracts (0.75).

*Where the critical points go:*

| Map, side | Fates of the 398 critical points | Shadow the integer orbit to the end |
|---|---|---|
| 3x+1, positive (must succeed) | 396 → A1, 2 → A2 | 387 of 398 |
| 5x+1, positive (must find its cycles) | 350 escape; 31 → 1-cycle; 9 → 17-cycle; 8 → 13-cycle | — |
| 3x+1, negative side | none to integer cycles; 64 → 0 | — |

The other 334 negative-side critical points:

| Count | Attractor |
|---|---|
| 80 | non-integer fixed point −1.2777 |
| 71 | period-11 cycle near −136 |
| 68 + 58 | two period-3 cycles near −5 / −7 / −10 |
| 57 | no period ≤ 80 |

Long chaotic transients are not certified at 120 digits.

**Note on realext.txt.** Its negative-side line reports 65 orbits as "neg-int-cycles". That count comes from a
1,500-step run with a 300-step persistence check, and these are slow transients next to the weakly repelling −136
cycle (multiplier 1.068 per 11 steps). negfate.py runs 2,500 steps with exact period detection, and its table above
replaces that line: no critical point ends on an integer cycle.

**C. Dimension.**
- Chang's 3×3 matrix gives ρ(T(s)) = 1 at s = 0.6942, matching the paper.
- dim{x ∈ Z₂ : 3^a_k > 2^k for all k} = H₂(log₃2) = 0.9500. The parity map is a 2-adic isometry.

## Sources opened (28 Dec 2026)
- Full PDFs via curl from arxiv.org:
  - Chang 2603.11066 v7;
  - Lagarias 2111.02635, math/0309224 v13, math/0608208 v6;
  - Tremblay 1907.13302, 1909.00213, 1910.11798 (first pages).
- Wirsching contents (library catalogue).
- Read only through Lagarias's annotations: Chamberland 1996; Letherman–Schleicher–Wood 1999; Margenstern–Matiyasevich
  1999; De Mol 2008; Hicks et al. 2008; Dumont–Reiter 2003; Kontorovich–Miller 2005.
- Not reached:
  - Chamberland's survey and numbertheory.org (DNS);
  - terrytao.wordpress.com and link.springer.com (network settings; the Tao mirror attempt was blocked).
