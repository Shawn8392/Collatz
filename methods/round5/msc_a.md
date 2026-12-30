# Round 5, agent msc_a: a breadth sweep by MSC area (03–35)

*28 Dec 2026. Methods only: nothing here proves Collatz or any open statement it implies. Tags are as in BRIEF.md, plus [ours] for things argued or computed here. Most citations are [mem]: there was no time to re-open them. Scripts and outputs are in round5/msc_a/. Each script writes its own .txt; lookahead.c prints to stdout, which was saved as lookahead.txt.*

## Bottom line
I swept 21 MSC areas and catalogued 52 methodologies the project had not covered. None is ALIVE and none is PARTIAL. The counts are:

| Verdict | Count |
|---|---|
| ALIVE | 0 |
| PARTIAL | 0 |
| TOOL | 5 |
| REFORMULATION | 6 |
| DEAD | 41 |

Almost every death has one of three causes:
1. **The method is an invariant of the Cantor-set system (Z₂, T)** (K-theory, groupoids, Thompson-type groups, IMG, Berkovich, coalgebra, lim¹). For every qn+r with q and r odd, (Z₂, T) is conjugate to the full 2-shift. So such a method cannot see the drift, the sign or the multiplier (B1 and B2 at once). Test 3 makes this concrete: **the bad SFT of the proved 3n+1 control P({1,7,9}) contains the 17-cycle of 5n+1.**
2. **The method is a finite-state or bounded-feature certificate in disguise** (discharging, abstract interpretation, Positivstellensatz, Conley–Morse graphs, homogenisation correctors, Carleman linearisation, covering systems). These die by B4, R2 and reflexive splicing.
3. **The method is a density or a.e. statement** (containers, Guth–Maynard, amenable ergodic theorems, Martin boundary, Hopf decomposition). These die by B5 and B6.

**Top 3** (§3), chosen because they sit in the explicit gaps of R2 or on the coordinator's group example:
- (i) valuation potentials at primes p ≥ 5, which extend R2: 40/40 junctions identical;
- (ii) lookahead-Cℓ certificates: controls ℓ−3, targets ℓ+3, the negative side capped exactly at −1, −5, −17;
- (iii) group and K-theory invariants: one SFT is both a true 3n+1 control and contains the 17-cycle of 5n+1.

Two small additions to the barrier map: R2 now covers valuations at finitely many auxiliary primes [sketch + checked], and §1's conjugacy-blind principle. Both are tested in §3.

## Verdict table
P/N = plausibility/novelty, 1–5. "Killer" = the barrier that stops it.

| # | Area | Methodology | Verdict | P/N | Killer |
|---|---|---|---|---|---|
| 03.1 | Logic | Ordinal-notation rankings | DEAD | 1/2 | order type ω: just stopping time |
| 03.2 | Logic | Π⁰₁ strengthening / proof complexity of the lookahead-Cℓ tautologies | TOOL | 1/3 | the problem itself (Test 2) |
| 05.1 | Comb. | Unavoidable reducible configurations (discharging) | DEAD | 1/2 | fails on the control (−1 class) |
| 05.2 | Comb. | Hypergraph containers for bad residue patterns | DEAD | 1/2 | SFT counts exact; B5/B6 |
| 05.3 | Comb. | Combinatorial Nullstellensatz on cycle words | DEAD | 1/2 | c_w is not low-degree |
| 06.1 | Order | Simplification orders (Higman/Kruskal wqo) | DEAD | 1/3 | self-embedding 3→5 on the control |
| 06.2 | Order | Abstract interpretation (gfp over lattice domains) | DEAD | 1/2 | B1 (−1 class), R2 |
| 08.1 | Alg. sys. | Mono-unary algebra classification | REFORM. | 1/2 | Collatz ⟺ (N,T) connected |
| 08.2 | Alg. sys. | Birkhoff HSP on Collatz algebras | DEAD | 1/2 | barrier models only (covered) |
| 11.1 | NT | **Valuation potentials at primes p ≥ 5** | TOOL (barrier) | 1/4 | R2 extended (Test 1) |
| 11.2 | NT | Large values of Dirichlet polynomials (Guth–Maynard) | DEAD | 1/2 | no multiplicative structure; B5 |
| 11.3 | NT | Dynamical Zsigmondy / canonical heights | DEAD | 1/2 | branches have degree 1 |
| 11.4 | NT | Covering systems with moduli 2^a3^b (Hough) | DEAD | 1/2 | finite-state (B4/R2) |
| 12.1 | Fields | Positivstellensatz/SOS Lyapunov functions | DEAD | 1/2 | parity not semialgebraic; R2 |
| 12.2 | Fields | Ax–Kochen–Ershov transfer | DEAD | 1/2 | p = 2 fixed; B1 |
| 12.3 | Fields | Cobham for Mahler functions (Adamczewski–Bell, Schäfke–Singer) | DEAD | 1/3 | relations mix 2 and 3; B2 |
| 13.1 | Comm. alg. | Cokernel/Fitting ideal of the cycle equations | REFORM. | 1/3 | = c_w ≡ 0 mod 2^L−3^K |
| 13.2 | Comm. alg. | Noetherian (ACC) termination | REFORM. | 1/2 | a ranking in disguise |
| 14.1 | Alg. geom. | Berkovich / non-archimedean dynamics | DEAD | 1/2 | conjugate to shift; B1, B2 |
| 14.2 | Alg. geom. | Unlikely intersections / Zilber–Pink for cycles | DEAD | 1/2 | term count grows (as S-units) |
| 14.3 | Alg. geom. | Algebraic correspondences (Bullett–Penrose) | DEAD | 1/2 | parity not algebraic |
| 15.1 | Lin. alg. | Carleman/Koopman linearisation | DEAD | 1/2 | block-reduces to residues; B4 |
| 15.2 | Lin. alg. | Skolem/Positivity toolbox (Ouaknine–Worrell) | DEAD | 1/2 | switching = Conway class; B2 |
| 15.3 | Lin. alg. | Birkhoff–Hopf cone contraction on predecessor vectors | TOOL | 2/2 | counting wall (as KL) |
| 16.1 | Rings | Leavitt path algebra of the Collatz graph | REFORM. | 1/2 | ideals = vertex sets (connectivity) |
| 16.2 | Rings | Weyl algebra / D-modules of orbit series | DEAD | 1/2 | covered (holonomic, zero entropy) |
| 18.1 | Categories | Coalgebra / bisimulation up-to | DEAD | 1/2 | liveness needs rankings; R2 |
| 18.2 | Categories | lim¹ / Mittag-Leffler on bad sets | DEAD | 1/2 | limit is 2-adic; B1 |
| 19.1 | K-theory | K-theory of the groupoid C*-algebra | DEAD | 1/2 | O₂ for all qn+r (Test 3) |
| 19.2 | K-theory | Bowen–Franks / dimension groups of bad SFTs | DEAD | 1/3 | blind to drift (Test 3) |
| 20.1 | Groups | Collatz in a Thompson/Nekrashevych group | DEAD | 1/3 | conjugate to prefix maps (Test 3) |
| 20.2 | Groups | RCWA groups (Kohl), tame/wild | REFORM. | 1/2 | tame = finite-state; CT(Z) ⊃ Conway; B2 |
| 20.3 | Groups | Iterated monodromy groups | DEAD | 1/2 | no finite post-critical set |
| 22.1 | Lie groups | Unipotent (Ratner) orbit-closure rigidity | DEAD | 1/2 | no unipotents but translations |
| 22.2 | Lie groups | Amenable pointwise ergodic theorems (Lindenstrauss) | DEAD | 1/2 | a.e.; B1/B5 |
| 26.1 | Real fns | Kneading theory of the real extension | DEAD | 1/2 | infinitely many turning points |
| 26.2 | Real fns | Singular-function geometry of Φ on [0,1] | DEAD | 1/2 | a.e. metric data; B1 |
| 28.1 | Measure | Hopf decomposition, infinite ergodic theory on (N, #) | DEAD | 1/2 | all non-periodic points wander |
| 28.2 | Measure | Furstenberg correspondence + multiple recurrence | DEAD | 1/2 | finds patterns; exclusion needed |
| 30.1 | Complex | Pólya integer-valued entire functions | DEAD | 1/2 | orbit type ≥ log(3/2) |
| 30.2 | Complex | Transcendental Hénon maps in C² | DEAD | 1/2 | integers are special points |
| 31.1 | Potential | Harmonic measure / Martin boundary on the Collatz tree | DEAD | 1/2 | boundary = Z₂; B1/B5 |
| 31.2 | Potential | Adelic capacity (Fekete–Szegő–Cantor–Rumely) on A_K | DEAD | 1/3 | degree 1: finiteness only below 1/γ |
| 31.3 | Potential | Superharmonic certificates mod 3^k | TOOL | 2/1 | = Krasikov–Lagarias; counting wall |
| 33.1 | Special fns | Riemann–Hilbert asymptotics of Hankel determinants | DEAD | 1/2 | no weight; B5 |
| 33.2 | Special fns | q-hypergeometric closed forms for c_w | DEAD | 1/1 | covered (q-analogue) |
| 34.1 | ODE | Abel/Schröder embedding in a flow | DEAD | 1/2 | critical points; integers invisible |
| 34.2 | ODE | Conley index / Morse graphs on (size × residue) grids | TOOL | 1/2 | finite combinatorial ⇒ R2 |
| 34.3 | ODE | Filippov differential inclusions | DEAD | 1/2 | drift only; 3n−1 same (B2) |
| 35.1 | PDE | Two-scale homogenisation corrector | DEAD | 1/2 | corrector = finite-state potential |
| 35.2 | PDE | Liouville / maximum principle for T-invariant functions | REFORM. | 1/2 | = connectedness (covered) |
| 35.3 | PDE | Hamilton–Jacobi / viscosity for rate functions | DEAD | 1/1 | covered (large deviations) |

## 1. One principle that kills a whole column (used in 14, 18, 19, 20, 22)
For T_{q,r}(n) = n/2 or (qn+r)/2 with q and r odd, the parity-vector map mod 2^k is a bijection. This is Terras's argument [mem]. It holds for 3n+1, 3n−1, 5n+1 and 7n+1 for k ≤ 14 [checked, conj_invariants.txt].
- So Q: Z₂ → Z₂ conjugates every such T to the one-sided full 2-shift (Lagarias 1985; Bernstein–Lagarias, Canad. J. Math. 48 (1996)) [mem].
- Under Q the two branches of T become prefix deletions.
- Any structure built from the action on the Cantor set is therefore the same for 3n+1, 5n+1 and 3n−1 (= the negative side). That covers étale groupoids, topological full groups, Thompson- or Nekrashevych-type groups, Cuntz–Pimsner algebras, Schreier graphs mod 2^k, lim¹ and coalgebra semantics.

Information enters only through data that Q does not preserve: the archimedean size, the multiplier q (the drift cocycle), or the subset N ⊂ Z₂. Each surviving method below must carry one of these explicitly.

## 2. The sweep, area by area (idea; closest work; barrier; verdict)

**03 Logic.**
- **03.1 Ordinal rankings.** Give each n an ordinal notation that decreases along T, as Goodstein or hydra proofs do.
  - For a deterministic terminating orbit relation the rank is the stopping time, so order type ω is always enough. A notation helps only through *how* it is defined, and a bounded-feature definition dies by R2.
  - Closest: Kirby–Paris 1982 [mem]. DEAD.
- **03.2 Π⁰₁ strengthening.** CT_C says: every n ≥ 2 visits S or drops below n within C·ℓ(n) steps. For full Collatz the statement is Π⁰₁ and implies the conjecture. Its propositional versions are poly(ℓ)-size tautologies, and proof-complexity lower bounds (resolution, cutting planes, bounded-depth Frege) would be barrier theorems.
  - Closest: Krajíček, *Proof Complexity* (CUP 2019); Cook–Nguyen (CUP 2010) [mem].
  - It sits exactly in R2's "lookahead growing with ℓ" gap. TOOL (Test 2).

**05 Combinatorics.**
- **05.1 Discharging.** Use the four-colour template: an unavoidable set of reducible configurations (residue classes that provably descend) excludes a minimal counterexample.
  - It fails on the *control* P({1,7,9}): the class −1 mod 2^k (≡ 15 mod 16) avoids S and grows for k steps. The control needs lookahead ℓ−3 (Test 2).
  - Closest: Appel–Haken; Robertson–Sanders–Seymour–Thomas 1997 [mem]. DEAD.
- **05.2 Containers.** Count bad residue patterns as independent sets of a hypergraph (Balogh–Morris–Samotij, JAMS 2015; Saxton–Thomason, Invent. 2015 [mem]). The bad sets are SFTs, and transfer matrices already count them exactly. Counting is measure-level (B5, B6). DEAD.
- **05.3 Nullstellensatz.** Apply Alon's Combinatorial Nullstellensatz, or Alon–Füredi, on {0,1}^L to "c_w ≡ 0 mod 2^L−3^K". In the indicator bits, c_w has exponents of 3 that depend on whole suffixes, so its degree is not small. This is the same death as round-4's polynomial method. DEAD.

**06 Order and lattices.**
- **06.1 Simplification orders.** Kruskal- and Higman-based orders (RPO, LPO, KBO; Dershowitz, TCS 1982 [mem]) are the classical termination tools.
  - In the binary encoding, the admissible step 3 → 5 of the control embeds 11 into 101 as a subsequence. So the control is not simply terminating, and wqo orders fail before reaching the frontier.
  - YAH needed matrix interpretations, which are not simplification orders (arXiv 2105.14697). DEAD [ours, by hand].
- **06.2 Abstract interpretation.** Over-approximate the greatest fixed point of X ↦ {n ≠ 1: T n ∈ X} in congruence, interval or polyhedral domains (Cousot–Cousot 1977; Granger 1989 [mem]).
  - The abstract gfp contains the class of −1 (B1). Every finite domain is an R2 feature set, and disjunctive refinements die by reflexive splicing. DEAD.

**08 General algebraic systems.**
- **08.1 Mono-unary algebras.** (N_{>0}, T) is a mono-unary algebra, classified by its component trees (Jónsson, LNM 250 [mem]). Collatz says it is connected; a divergent orbit is a separate component. REFORMULATION, covered by wildcards §9.
- **08.2 Birkhoff HSP.** Varieties of "Collatz algebras" (halve, triple-plus-one, parity) give countermodels only, and those are the barrier models of logic §2. DEAD.

**11 Number theory.**
- **11.1 Valuations at p ≥ 5.** Potentials of the form log u + φ(residues) + Σ_{p≥5} ψ_p(v_p(aT^ju+b)) fill the gap R2 explicitly left open.
  - Key fact: for p ∤ 6, both x/2 and (3x+1)/2 are p-adic isometries. Bounded p-adic data therefore telescope around every cycle, and unbounded valuations can be re-pinned by CRT at each restart.
  - Closest: note.md R2 [ours]; Nashida and fourier_wren finite-state dichotomies [pre]. TOOL (Test 1).
- **11.2 Guth–Maynard.** Large-value estimates for Dirichlet polynomials (Guth–Maynard, arXiv 2405.20552 [mem]) feed zero-density bounds and primes in short intervals.
  - Collatz bad sets carry 2- and 3-adic congruence structure, not multiplicative-character structure. The best possible output is a short-interval density statement (B5, B6). DEAD.
- **11.3 Arithmetic dynamics.** Dynamical Zsigmondy (Ingram–Silverman, Math. Proc. Camb. 2009 [mem]) and canonical heights need degree ≥ 2. Collatz branches are affine, the height grows linearly, and no primitive divisor is forced. DEAD.
- **11.4 Covering systems.** Hough's distortion method (Ann. Math. 2015 [mem]) for coverings by descending classes mod 2^a3^b. Any finite covering is a finite-state certificate (B4), and for the full conjecture the class of −1 is never covered. DEAD.

**12 Field theory.**
- **12.1 Positivstellensatz/SOS.** Search for Lyapunov functions with Stengle/Putinar/SOS certificates (Parrilo 2000 [mem]). Parity is not semialgebraic, and adding residue variables makes it an R2 feature set. DEAD.
- **12.2 Ax–Kochen–Ershov.** Transfer between Q_p and F_p((t)) works only as p → ∞, but Collatz lives at the fixed prime 2. The perfectoid route is already dead (round 4), and anything local at 2 fails B1. DEAD.
- **12.3 Cobham for Mahler functions.** A series that is both 2-Mahler and 3-Mahler is rational (Adamczewski–Bell, Ann. SNS Pisa 2017; Schäfke–Singer, JEMS 2019 [mem]).
  - The new angle here is that the Berg–Meinardus relations, f(2n) = f(n) and f(2n+1) = f(3n+2), are *mixed* (2,3)-recursions, not separate 2- and 3-Mahler equations. Mixed recursions include Conway maps (B2).
  - This extends round-4 transfer #8. DEAD.

**13 Commutative algebra.**
- **13.1 Cycle equations.** The ideal of the cycle equations 2^{k_i}n_{i+1} − 3n_i = 1 has matrix M = D·P − 3I, with |det M| = |2^L−3^K|.
  - Deleting a row and a column gives (K−1)-minors equal to ∏2^{k_i} (for i < K−1) and to (−3)^{K−1}. These are coprime, so coker M ≅ Z/|2^L−3^K| is cyclic [ours, proved].
  - An integer cycle exists iff the class of (1,…,1), which is c_w, vanishes. This is a sandpile-group picture of sum-product mod 2^L−3^K (covered). The negative side gives −1 (L=K=1, det −1). REFORMULATION.
- **13.2 Noetherian termination.** Attach ideals I(n) that strictly ascend along orbits. That is a ranking in disguise; no construction. REFORMULATION.

**14 Algebraic geometry.**
- **14.1 Berkovich dynamics.** T is a locally analytic expanding Markov map of the closed 2-adic disk, like Lubin's maps (Compositio 1994) and Benedetto's Julia sets (AMS GSM 198) [mem]. Its "Julia" dynamics is the shift, so §1 applies. DEAD.
- **14.2 Unlikely intersections.** Treat cycles as unlikely intersections in G_m^n (Bombieri–Masser–Zannier [mem]). The number of terms grows with K, so it dies like the S-unit route. DEAD.
- **14.3 Algebraic correspondences.** Model T⁻¹ as a correspondence and apply Bullett–Penrose/Lomonaco matings (Invent. 2020 [mem]). The branch is chosen by parity, which is not algebraic, so any algebraic model is either sign-blind or 2-adic. DEAD.

**15 Linear and multilinear algebra.**
- **15.1 Carleman linearisation.** Use a Koopman basis n^j·1_{r mod 2^k}. It is block-triangular onto the residue transfer operator, so it is finite-state at each level (B4). DEAD.
- **15.2 Skolem/Positivity toolbox.** Apply Ouaknine–Worrell (SODA 2014 [mem]) to switched affine recurrences. A fixed word is trivial (order 2). The switching is a 1-dimensional integer piecewise affine map with residue guards, i.e. the Conway class (B2; Koiran–Cosnard–Garzon 1994 [mem]). DEAD.
- **15.3 Birkhoff–Hopf contraction.** Apply cone contraction to Krasikov–Lagarias predecessor vectors. It gives profiles and exponents only, so it stays at the counting wall and B6. TOOL.

**16–17 Rings and algebras.**
- **16.1 Leavitt path algebra.** Graded ideals correspond to hereditary saturated vertex sets (Tomforde 2007 [mem]), i.e. to unions of components. A restatement of connectivity, like the C*-algebra route. REFORMULATION.
- **16.2 D-modules.** Weyl-algebra holonomy of orbit series is covered (holonomic rigidity, zero entropy). DEAD.

**18 Category theory and homological algebra.**
- **18.1 Coinduction.** Bisimulation up-to (Pous–Sangiorgi 2011 [mem]) proves safety and equivalence. Termination is liveness, which needs well-founded rankings (R2). DEAD.
- **18.2 lim¹.** Apply Mittag-Leffler and lim¹ to the bad sets S_k ⊂ Z/2^k. lim S_k is the 2-adic bad set, which contains −1, −5 and −17 (B1). DEAD.

**19 K-theory.**
- **19.1 Groupoid K-theory.** The Deaconu–Renault groupoid C*-algebra of (Z₂, T) is O₂ for every qn+r (§1). DEAD.
- **19.2 Bowen–Franks groups.** Bowen–Franks groups, dimension groups and zeta functions of the bad SFTs are topological invariants, but h+ needs the drift cocycle. Test 3 shows one SFT that is true for 3n+1 and false for 5n+1. DEAD.

**20 Group theory.**
- **20.1 Thompson/Nekrashevych groups.** This is the coordinator's example.
  - T's branches are a prefix deletion and σ∘(x ↦ 3x+1). Multiplication by 3 is a finite-state tree automorphism; with the adding machine it generates BS(1,3) as an automaton group (Bartholdi–Šunić 2006 [mem]). So T lives in the Nekrashevych/Exel–Pardo framework.
  - But under Q the branches become prefix deletions, the generators of the Cuntz semigroup, and the group they generate is Thompson-V-type. Growth, amenability or simplicity of these objects is therefore the same for 5n+1 and 3n−1 (§1, Test 3).
  - What a growth or amenability theorem would imply: nothing about integers. DEAD.
- **20.2 RCWA groups.** Kohl's residue-class-wise affine groups: Kohl, "Wildness of iteration…", Adv. Appl. Math. 2007 [mem]; CT(Z) is simple (Math. Z. 2010 [mem]); horizontal class transpositions, arXiv 2604.12553 (listed in round 4).
  - "Tame" means respecting a finite residue partition, i.e. finite-state. T is wild. CT(Z) contains Conway-type maps (B2).
  - Round 4 covered this in substance; the new angle is to use tame/wild as a classifier of certificate classes. REFORMULATION.
- **20.3 Iterated monodromy groups.** Z₂ is totally disconnected, and the real and entire extensions have infinite post-critical sets (Nekrashevych 2005 [mem]). DEAD.

**22 Topological and Lie groups.**
- **22.1 Ratner rigidity.** Ratner/Margulis orbit-closure theorems are pointwise, which beats B5. But they need unipotent flows, and the branch group sits in the solvable group Aff(Z[1/6]), whose only unipotents are translations. The pointwise rigidity that remains is Furstenberg–Berend ×2×3, which is covered (mine.md). DEAD.
- **22.2 Amenable ergodic theorems.** Lindenstrauss's pointwise theorem for amenable groups (Invent. 2001 [mem]) on the S-arithmetic solenoid gives a.e. statements (B1, B5). DEAD.

**26 Real functions.**
- **26.1 Kneading theory.** Milnor–Thurston kneading of Chamberland's real extension (1996 [mem]) fails: there are infinitely many turning points, and integrality is invisible. DEAD.
- **26.2 Singular function Φ.** Φ on [0,1] is a measure-preserving singular function, and its graph and level-set dimensions are a.e. data (B1). DEAD.

**28 Measure and integration.**
- **28.1 Hopf decomposition.** For counting measure on N, the conservative part is the periodic points. Convergent non-periodic points and divergent points are both wandering, so the decomposition is blind. DEAD.
- **28.2 Furstenberg correspondence.** Apply multiple recurrence to a divergent orbit's parity sequence (Furstenberg 1977 [mem]). It produces patterns, but Collatz needs their exclusion. DEAD.

**30–32 Complex analysis.**
- **30.1 Pólya.** Pólya's theorem (type < log 2 ⇒ polynomial) applied to Newton interpolation of an orbit. Orbits have exponential type ≥ log(3/2), so the theorem gives nothing; orbit series are covered (DEEP_DIVE). DEAD.
- **30.2 Transcendental Hénon maps.** Embed the parity choice in a transcendental Hénon map (Arosio–Benini–Fornæss–Peters, Math. Ann. 2019 [mem]). Integer orbits are special points, and the theory has no pointwise theorem for them. DEAD.

**31 Potential theory.**
- **31.1 Harmonic measure.** This is the coordinator's example: the Martin boundary of the inverse-branch walk on the Collatz tree.
  - Both inverse branches contract Z₂ by 1/2, so the boundary is Z₂ and harmonic measure is a measure on Z₂ (B1, B5).
  - Undirected walks and resistance were killed in round 4 (rS 365/367). DEAD.
- **31.2 Adelic capacity.** Fekete–Szegő–Cantor–Rumely adelic capacity for the integers of the 2-adic Cantor set of A_K [mem].
  - Rational integers have degree 1. The product formula bounds #(C ∩ [0, X]) only when X·γ₂(C) < 1, the same borderline as the two-place series. DEAD.
- **31.3 Superharmonic certificates.** Superharmonic functions on the mod-3^k predecessor graph are the Krasikov–Lagarias LP. TOOL, covered.

**33 Special functions.**
- **33.1 Riemann–Hilbert.** Riemann–Hilbert asymptotics need a weight; Hankel tests are covered (B5). DEAD.
- **33.2 q-hypergeometric sums.** q-hypergeometric forms for c_w are the q-analogue (Monks), covered. DEAD.

**34 ODE.**
- **34.1 Abel/Schröder.** An Abel/Schröder flow embedding of the real extension is blocked by its critical points, and integers stay invisible. DEAD.
- **34.2 Conley–Morse graphs.** Conley index and Morse graphs (Arai–Kalies–Kokubu–Mischaikow et al., SIADS 2009 [mem]) on (bit length × residue) cubical grids are finite combinatorial certificates. They can reproduce the controls (with a v₂ feature for the isolated −1 cycle) but die by R2 past the frontier. TOOL.
- **34.3 Filippov inclusions.** A Filippov relaxation of log-size sees only the drift, which is the same for 3n−1 (B2). DEAD.

**35 PDE.**
- **35.1 Homogenisation.** Two-scale homogenisation over the fast 2-adic variable has as its corrector the Poisson equation of the residue chain. That corrector is exactly the finite-state potential φ (B4, R2). DEAD.
- **35.2 Liouville theorems.** "Bounded T-harmonic functions are constant" ⟺ connectedness ⟺ Collatz. REFORMULATION.
- **35.3 Hamilton–Jacobi.** Viscosity solutions for stopping-time rate functions are large deviations, covered. DEAD.

## 3. Kill tests on the top 3
### Test 1: valuations at auxiliary primes, which extends R2 (11.1). splice_p5.py → splice_p5.txt
**Lemma [proved].** For p ∤ 6, |1/2|_p = |3/2|_p = 1, so x/2 and (3x+1)/2 are p-adic isometries. Hence:
- (a) Bounded p-adic data φ(u mod p^e) telescopes around every cycle of the product graph, so the maximal cycle mean of the drift does not move.
- (b) At each restart of the R2 splice, the CRT constraint y′ ≡ e (mod 5^{t₅}·7^{t₇}) fixes every v₅ and v₇ entry below t, independently of the 2-adic future and the 3-adic past.
- (c) For form (ii) of R2, Ω must be finite. If every chain has the same length, the junction residues mod p^t follow one affine permutation x ↦ αx + β with α = (3^b/2^p)^N. When p ∤ 2^p − 3^b, this permutation has non-transitive orbits, and a suitable start avoids the zero classes.
- The infinite family c^j d in R2 can be chosen with 2^p − 3^b prime to the finitely many feature primes [sketch].

**Construction.** Test problem (b), with w = A^{10}B (period 33, 21 ones, growth 1.2177), and gcd(2^p−3^b, 5·7·11·13) = 1.
- Features: bit length; the top 16 bits; T^j u mod 2^40·3^6·5^4·7^4·11·13; and v₂, v₃, v₅, v₇ of aT^ju+b for 7 pairs (a, b), for j ≤ 6.
- Chain parameters: 20 periods per chain, μ = 3^40·5^30·7^30·11·13 (225 bits).

**Result.**
- **40/40 junctions have identical feature vectors, over 26,400 forced admissible steps.** Restart bit lengths never decrease (3025 → 3247).
- The junction values of v₅ are {0, 1} and of v₇ are {0}, so Ω is finite.
- Isometry spot-check: 0 violations in 8000 trials, p ∈ {5, 7, 11, 13}.

**Calibration.**
- *Control (must stay certifiable; the splice must not exist).* In P({1,7,9}) and P({1,7,11}), the only expanding cycle is the isolated loop 1111 (the class of −1). The non-trivial SCCs (6 and 7 vertices) contain no expanding cycle, so R2's hypothesis fails, as it must.
- *Targets.* The toy and test (a) have an expanding cycle inside a non-trivial SCC, so the splice applies.
- *Must-fail (negative side).* The machine finds a genuine infinite admissible orbit with no junctions: the −5 cycle, read from −7, has word (101)^∞ ∈ {101,100}^N.

**Verdict.** p-adic data at auxiliary primes cannot certify any h+ > 0 statement. DEAD as a route; TOOL (R2 now covers all valuations at finitely many primes).

### Test 2: lookahead-Cℓ certificates, the Π⁰₁ strengthening (03.2). lookahead.c → lookahead.txt
**Definition.** cert(n) is the least j at which the orbit leaves the bad set or drops below n: it visits S, leaves the {101,100} blocks, or (for A₃) becomes non-integral. Statements are in T-form. The table gives max cert over n < 2^ℓ, with a cap of 5000 steps or 2^100.

| ℓ | full 3n+1 | ctrl {1,7,9} | ctrl {1,7,11} | toy {1,7,13} | (a) {1,4,7,13} | (b) | A₃ | negative side | 5n+1 (#capped) |
|---|---|---|---|---|---|---|---|---|---|
| 14 | 105 | 11 | 11 | 16 | 16 | 15 | 0 | 111 | 277 (1,436) |
| 20 | 183 | 17 | 17 | 21 | 21 | 21 | 0 | 195 | 1187 (92,220) |
| 26 | 376 | 23 | 23 | 29 | 29 | 27 | 1 | 276 | 1217 (5,906,955) |

**Calibration.**
- *Control (must succeed).* The controls need exactly ℓ−3 for every ℓ from 8 to 26. The extremal class is 2^ℓ−1, the isolated expanding −1 class. This bounded ratio is the success.
- *Must-fail.* The negative side is capped at exactly **−1, −5 and −17** (|n| < 40). 5n+1 is capped at 5, 7, 9, 13, 17, … plus millions of escapes.
- *A₃.* The least odd N in the two admissible classes mod 2^24 are 4,825,201 and 11,952,015, and each makes one integral step. This is consistent with an orbit length ≲ ℓ/23.

**Frontier targets.** They track the controls (ℓ+3 against ℓ−3), with slope about 1.08 for the toy. This is consistent with the random-model slope 1/(1−h) seen in evolve.md Part B.

**Verdict.** "cert(n) ≤ 1.2·ℓ(n) + c" is numerically safe for every target up to 2^26, and it is a sharp Π⁰₁ conjecture. Proving it is the problem itself. TOOL/REFORMULATION.

### Test 3: group, groupoid and K-theory invariants (19.1, 19.2, 20.1). conj_invariants.py → conj_invariants.txt
- The parity-vector map mod 2^k is a bijection for 3n+1, 3n−1, 5n+1 and 7n+1 (k ≤ 14). So all four Cantor-set actions are conjugate to the 2-shift.
- The proved 3n+1 control P({1,7,9}) is the SFT X with forbidden parity blocks {1010, 1011, 1110}. Its invariants: h_top = 0.6942, Bowen–Franks group Z^8/(I−A) ≅ Z, and zeta det(I−tA)^{−1}.
- **X contains the 17-cycle word (1100100)^∞ of 5n+1.** So the same SFT encodes "every 5n+1 orbit reaches 1 or visits {7, 13, 15} mod 16", which is false (17 → 43 → 108 → 54 → 27 → 68 → 34 → 17).
- The same happens for P({1,7,11}), {7,9}, {7,11}, {5,7,9} and {5,7,11}.
- Only the drift-weighted maximal cycle mean separates the two maps: +0.585 bits/step for 3n+1 against +1.322 for 5n+1, both attained at the loop 1111. h+ is not a topological invariant.
- *Calibration.* The invariant must certify the control and must fail for 5n+1. It is identical for both, so it cannot do either. DEAD.

Sources: everything not opened is tagged [mem]. Only the project files were opened, plus round 4's arXiv listing for Kohl (2604.12553). No online "proof" was consulted.
