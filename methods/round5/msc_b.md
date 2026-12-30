# Round 5, agent msc_b: breadth sweep by MSC area (37–94)

*28 Dec 2026. Methods only: nothing here proves Collatz or any open statement it implies, and nothing claims to. Tags as in BRIEF.md; [ours] = argued or computed here. Scripts and outputs: round5/msc_b/ (matchbound.py, barcode.c, weyl.py, weyl2.py; each writes a .txt). Final version.*

**Bottom line.** 49 methodologies from the 20 MSC groups 37–94. None is ALIVE. Almost every entry dies for one of four reasons: it is an averaged statement (B5/B6); it is a bounded-feature certificate in disguise (R2, reflexive splicing); it is invariant under the local 2-adic structure and so cannot tell 3n+1 from 3n−1 or 5n+1 (B1/B2); or it proves existence rather than non-existence. Three were kill-tested (§3), each with a control that must succeed and one that must fail. All three die. The semi-Fredholm and match-bound methods fail the zero-entropy control P({1,7,9}). The barcode's averaged laws cannot tell 3n+1 from its negative side.

## Verdict table
P/N = plausibility/novelty, 1–5. D = DEAD, R = REFORMULATION, T = TOOL, P = PARTIAL.

| # | MSC | Methodology | Verdict | P/N | What kills it |
|---|---|---|---|---|---|
| D1 | 37B | Conley index, complete Lyapunov functions, Conley–Morse graphs on a compactification | D | 1/2 | chain-recurrent set contains the 2-adic bad set and −1, −5, −17 (B1) |
| D2 | 37E | Kneading theory / real 1D dynamics of Chamberland's extension | D | 1/2 | integers are Lebesgue-null (B5) |
| F1 | 39B | Iterative roots / flow embedding of T (Isaacs criterion) | R | 1/2 | a component-pairing condition: graph connectivity again |
| F2 | 39B82 | Hyers–Ulam stability of the Abel equation h(Tn) = h(n) − 1 | D | 1/1 | an approximate time function bounded below is a ranking (R2) |
| S1 | 40/11M | Dirichlet series of a fully invariant set: exact residue-twisted functional equation + Tauberian abscissa | R | 1/3 | the χ mod 3^k hierarchy is the Krasikov–Lagarias system |
| A1 | 41A21 | Hermite–Padé / linear-independence measures for log 2, log 3 | T | 2/1 | cycles only (B3) |
| A2 | 41A | Best uniform approximation of the stopping time by bounded-feature potentials (Chebyshev defect) | D | 1/2 | R2: the defect cannot tend to 0 when h+ > 0 |
| H1 | 43A/42A | Uncertainty principles on Z/2^k × Z/3^m (Meshulam, Tao) for bad sets | D | 1/2 | residue-level (B1) |
| H2 | 42A55 | Lacunary-series CLT / Riesz products along a divergent orbit | D | 1/1 | a.e.-θ statements about a hypothetical orbit: wrong direction |
| I1 | 44A/45 | Wiener–Hopf / Mellin analysis of the drift walk (ladder heights, Lundberg exponent) | T | 2/2 | random model only (B5). Observation: B6's exponent 1 is the Lundberg root E[(Tn/n)^θ] = 1, θ = 1 |
| O1 | 47A53/47B37 | **Semi-Fredholm nullity method** for the Koopman operator on ℓ²(n^{−s}) (weighted shift on a directed forest) | **D (tested)** | 1/4 | divergent orbits ⟺ eigenvalues λ^h off the roots of unity; but finite growing segments give Weyl sequences, so those λ lie in σ_ess (operator splicing) — fails the zero-entropy control |
| O2 | 47B65 | Krein–Rutman / Birkhoff–Hopf contraction on integer cones | T | 2/2 | gives predecessor exponents (lower bounds, Krasikov–Lagarias), moves but does not cross the wall (F1′) |
| V1 | 49J53/93C | Viability kernels / maximal positively invariant sets via occupation-measure LPs | D | 1/2 | each level is a finite-feature certificate (R2) |
| V2 | 49Q15 | Calibrations / Smirnov decomposition of the orbit's 1-current | D | 1/2 | a calibration of a solenoidal current is a potential, i.e. a ranking (R2) |
| G1 | 53C21/51F | Ollivier–Ricci curvature and contraction metrics (Bessaga converse) | R | 1/3 | Bessaga: a contraction metric exists iff the conjecture holds |
| G2 | 52A/53C | Hilbert projective metric (Birkhoff–Hopf) on residue transfer operators | T | 2/1 | measure-level (B1) |
| T1 | 55N31 | **Persistent homology of value-filtered truncations G_N and its stabilisation** | **R (tested)** | 1/3 | sees every single orbit, but any averaged stabilisation law holds on the negative side, which has 3 extra infinite bars (B1) |
| T2 | 54D05 | Golomb/Furstenberg-type topologies on N: connectedness ⇒ one grand orbit | D | 1/3 | density-zero invariant sets are never open in a progression topology (B5) |
| T3 | 55M20/37C25 | Lefschetz / Artin–Mazur zeta of a branched-manifold model | D | 1/1 | counts all rational periodic points, negative ones included (B1) |
| M1 | 37E15/57M | Sharkovskii / braid forcing on a real extension | D | 1/1 | the real map already has all periods |
| M2 | 53D40/58E | Floer / Arnold-type fixed-point lower bounds | D | 1/1 | existence direction |
| P1 | 60J50 | Martin boundary of the backward walk on the inverse tree | R | 1/2 | minimal harmonic functions = ends (round 4 ends/Busemann) |
| P2 | 60J/60G40 | Doob h-transform / quasi-stationary law of survivors | T | 2/2 | random model (B5) |
| P3 | 60J05 | Foster–Lyapunov drift criteria | D | 1/1 | randomised: B1/B5 |
| P4 | 62L | Sequential tests / e-values as a calibration harness for methods | T | –/2 | meta-tool only |
| N1 | 65P/37C50 | Shadowing lemma, rigorous shadowing | T | –/2 | R2 is a shadowing argument |
| N2 | 65F15 | Pseudospectra of truncated transfer operators | D | 1/2 | windows cannot see a divergent orbit (B5) |
| N3 | 65G | Validated numerics of transfer-operator spectra | T | 2/1 | measure-level (B1) |
| C1 | 68Q42 | **Match-bounds / regularity-preserving termination certificates for a Collatz SRS** | **D (tested)** | 1/3 | reads the whole string (escapes R2 as stated), but match-bounded ⇒ linear derivational complexity, and every SRS of the family, controls included, is quadratic |
| C2 | 68N30 | Abstract interpretation with widening (congruence × interval × valuation domains) | D | 1/2 | feature-defined inductive invariants die by reflexive splicing |
| C3 | 68M15/68W15 | Self-stabilisation, convergence stairs | D | 1/2 | staged finite certificates (Nashida dichotomy, B4) |
| C4 | 68Q06 | OBDD / communication-complexity lower bounds for Collatz predicates | T | –/2 | barrier tool, no exclusion |
| Ph1 | 70F15 | McGehee regularisation of infinity, Chazy final motions | D | 1/2 | dynamics at infinity is the 2-adic skew product (B1) |
| Ph2 | 82B26 | Lee–Yang zeros of a stopping-time partition function | D | 1/2 | averaged over n (B5) and sign-blind (B2) |
| Ph3 | 82C22 | Carry exclusion process, hydrodynamic limit | D | 1/2 | measure-level (B1/B5) |
| Ph4 | 81Q10/82B44 | Anderson localisation of a Collatz graph Hamiltonian | D | 1/1 | spectral windows (killed in wildcards §10) |
| OR1 | 90C22 | LP/SDP moment hierarchy (Lasserre, Korda–Henrion) for "no divergent orbit" | D | 1/2 | dual = polynomial-in-n potential on residue classes = R2 form (ii) |
| OR2 | 90B15/60K25 | Fluid-limit stability (Dai) | D | 1/2 | needs i.i.d. inputs |
| OR3 | 90C10 | Integer programming / Lenstra for cycles with few odd steps | T | 2/1 | cycles only (B3) |
| GT1 | 91A46 | Loopy combinatorial games (draws = infinite plays) | R | 1/2 | computing draws is reachability |
| GT2 | 91A44/54E52 | Banach–Mazur games, Baire category | D | 1/1 | integers and X_S are both meagre |
| BI1 | 92C42/68Q85 | Chemical reaction network persistence (siphons), Petri nets | D | 1/3 | positivity is native, but parity needs zero tests (FRACTRAN priority ⇒ Turing power) |
| BI2 | 92D25/37B25 | Hofbauer average Lyapunov functions, permanence | D | 1/1 | = ergodic optimisation over boundary measures (round 4 M7) |
| SC1 | 93C41/94A | Data-rate theorem / topological feedback entropy | D | 1/2 | rules out stabilising sets of positive measure only |
| SC2 | 93D09 | Piecewise-affine / Lur'e absolute stability, LMI piecewise-quadratic Lyapunov | D | 1/1 | parity partition is not polyhedral |
| SC3 | 93D25 | ISS / small-gain for the (residue, size) interconnection | D | 1/2 | no feedback from size to residue |
| IT1 | 94A15 | Channel capacity of a divergent orbit | D | 1/2 | K(prefix) ≤ log₂n + O(log k) and Dubickas's 1.709m blocks are compatible |
| IT2 | 94A17/68W20 | Entropy compression (Moser–Tardos) | T | 2/2 | = Korec 2-adic counting: power saving only at moving thresholds (B6) |
| IT3 | 94B65 | Delsarte LP bounds for "Collatz codes" | D | 1/1 | no distance structure on bad sets (B5) |

Counts: 49 methods: 0 ALIVE, 0 PARTIAL, 6 REFORMULATION, 32 DEAD, 11 TOOL. Tested: C1 (DEAD), T1 (REFORMULATION), O1 (DEAD).

## 1. Ground rules
Every entry is native to its MSC area. Each was checked as not covered against BRIEF.md, SYNTHESIS.md, the family files, DEEP_DIVE, ai/*, note.md, round4/* and the round-5 drafts of msc_a, beyond, solved and audit.

Covered items met and skipped:
- dynamical Mordell–Lang (= the Skolem–Mahler–Lech orbit series);
- AAK/Hankel operators of the orbit series;
- the cycle-mean polytope (= CJSR);
- weak KAM (= round 4 M7);
- turnpikes (= Dubickas: the max-drift turnpike Φ(w^∞) = c_w/(2^p − 3^b) is a negative rational);
- branching-random-walk predecessor exponents (= (U′)).

## 2. The sweep (idea; closest work; barrier; verdict)

**37 Dynamical systems.**
- **D1 Conley theory.** Conley's decomposition gives a complete Lyapunov function that decreases off the chain-recurrent set; computational versions (Conley–Morse graphs: Arai–Kalies–Kokubu–Mischaikow et al., SIAM J. Appl. Dyn. Syst. 2009 [mem]; Conley, CBMS 38, 1978 [mem]) compute it on grids. On any compact two-place model containing N densely, the chain-recurrent set contains the 2-adic bad set and the negative cycles (B1), and each grid level is a bounded-feature ranking (R2). DEAD.
- **D2 Real 1D dynamics.** Chamberland's analytic extension f(x) = x/2 + (x + ½)sin²(πx/2) (Dyn. Contin. Discrete Impuls. Syst. 2, 1996 [mem]) has f′(n) = ½ or 3/2 at integers, so integer orbits carry exactly the parity multipliers. Kneading theory, Mañé hyperbolicity and no-wandering-interval theorems (de Melo–van Strien [mem]) speak about critical or Lebesgue-typical orbits; integers are null (B5), and the same theory on R⁻ meets −1, −5, −17 (B1). Round 4's scout listed this as uncovered; it is DEAD.

**39 Difference and functional equations.**
- **F1 Iterative roots.** Whether T has a square root g∘g = T on N is decided by a pairing condition on the isomorphism types of components of its functional graph (Isaacs, Canad. J. Math. 1950 [mem]). A divergent component is an in-tree on a forward ray, so the criterion only restates the component structure. REFORMULATION.
- **F2 Hyers–Ulam stability** of the Abel equation h(Tn) = h(n) − 1 (Hyers, PNAS 1941 [mem]) turns an approximate time function into an exact one; one that is bounded below is a ranking, and bounded-feature ones die by R2. DEAD.

**40 Sequences, series, summability.**
- **S1 Dirichlet series of an invariant set.** For a fully invariant E, D_E(s) = Σ_E n^{−s} satisfies the exact identity (1 − 2^{−s})D_E(s) = (3/2)^s Σ_{j≥0} binom(s+j−1, j) 2^{−j} D_{E, 2 mod 3}(s + j) [ours], and twisting by characters mod 3^k gives the Krasikov–Lagarias hierarchy (arXiv math/0205002). A Delange/Wiener–Ikehara argument would read off the abscissa, but every value in [0.84, 1] is consistent with the hierarchy, and 3n−1's invariant sets satisfy the same identities. REFORMULATION of the counting wall (B6).

**41 Approximation.**
- **A1 Hermite–Padé / linear-independence measures** for log 2, log 3 (Rhin; Wu, Math. Comp. 2003 [mem]) sharpen |2^L − 3^K| and hence cycle bounds (as in Simons–de Weger and Hercher [mem]). TOOL for B3 only.
- **A2 Chebyshev defect.** Ask for the best uniform approximation of the stopping time by bounded-feature potentials. R2 says the defect stays bounded away from 0 whenever h+ > 0. DEAD.

**42–43 Harmonic analysis.**
- **H1 Uncertainty principles** on Z/2^k × Z/3^m (Meshulam, Europ. J. Combin. 2006; Tao, Math. Res. Lett. 2005 [mem]) bound how concentrated a set and its Fourier transform can be. Bad sets are residue-level objects (B1), and one orbit is density zero (B5). DEAD.
- **H2 Lacunary series.** Salem–Zygmund/Kac CLTs for Σ e(θT^k n) along a divergent orbit's records [mem] give a.e.-θ statements about an orbit that may not exist: the wrong direction. DEAD.

**44–45 Integral transforms and equations.**
- **I1 Wiener–Hopf / Lundberg.** Ladder-height and Mellin analysis of the drift walk log(Tn/n) ∈ {log 3/2, −log 2} (Feller II; Asmussen [mem]) gives the random-model survival exponent from E[(Tn/n)^θ] = 1. The roots are θ = 0 and θ = 1. So B6's "exponent 1" is the Cramér–Lundberg exponent of a walk whose value is a martingale [ours, elementary]. TOOL (B5).

**46–47 Functional analysis and operator theory.**
- **O1 Semi-Fredholm nullity method** [ours]. Let U g = g∘T act on ℓ²(N, n^{−s}); it is a weighted shift on a directed forest (Jabłoński–Jung–Stochel, arXiv 0911.3821, opened; their theory covers Fredholmness).
  - Exactly, U*U = M_ρ with ρ(m) = Σ_{Tn=m} (m/n)^s = 2^{−s} + [m ≡ 2 mod 3](3m/(2m−1))^s. So U is bounded below by 2^{−s/2}, and U − λ is semi-Fredholm with nullity 0 for |λ| < 2^{−s/2}.
  - A divergent grand orbit gives exact eigenfunctions λ^{h(n)} (h(Tn) = h(n) + 1) for every λ in an open annulus A, whose inner radius is about √λ(s), with λ(s) = 2^{−s}(1 + 3^{s−1}) = E[(Tn/n)^{s−1}] (< 1 exactly for 1 < s < 2; minimum 0.966 at s = 1.488).
  - Nullity is constant on components of the semi-Fredholm domain except at isolated points (Kato [mem]). So "A lies in the component of 0" would exclude divergence, positivity-blind, which B1 allows for the divergence half.
  - It dies because finite segments that follow an expanding admissible word yield Weyl sequences, so A ⊂ σ_ess (§3.3). This is an operator form of splicing, and it already defeats the zero-entropy control. DEAD (tested).
- **O2 Krein–Rutman / Birkhoff–Hopf** on cones of integer-supported functions gives spectral radii of predecessor operators, i.e. predecessor exponents. That moves the wall but does not cross it (round 4 F1′). TOOL.

**49 Calculus of variations and optimal control.**
- **V1 Viability kernels / MPI sets** (Aubin 1991; Saint-Pierre, Appl. Math. Optim. 1994; Korda–Henrion–Jones, SIAM J. Control Optim. 2014 [mem]) approximate from outside the set of states that stay in {n ≥ C, admissible}. On the switched-affine abstraction (mode = n mod 2^k) this is the finite-state drift certificate at every level. It works for controls; R2 kills it for h+ > 0. DEAD.
- **V2 Calibrations / Smirnov decomposition** (Harvey–Lawson 1982; Smirnov 1994 [mem]): a divergent orbit's occupation 1-current is solenoidal, and a calibration certifying that none exists is a potential, i.e. a ranking (R2). DEAD.

**51–53 Geometry.**
- **G1 Contraction metrics / Ollivier–Ricci curvature** (Ollivier, J. Funct. Anal. 2009; Bessaga, Colloq. Math. 1959 [mem]). Positive coarse curvature of the lazy chain means T contracts some metric. By Bessaga's converse, such a metric exists iff (with 1 made fixed) every orbit reaches 1, and a feature-defined metric gives the R2-type potential log d(n, 1). REFORMULATION.
- **G2 Hilbert projective metric** contraction (Birkhoff–Hopf) of residue transfer operators [mem]: mixing rates only (B1). TOOL.

**54–55 Topology.**
- **T1 Persistent homology of G_N** (Edelsbrunner–Letscher–Zomorodian, DCG 2002; Cohen-Steiner–Edelsbrunner–Harer, DCG 2007 [mem]). Filter the Collatz graph by value. In H₀:
  - bars are born at the odd v ≡ 1, 3 mod 6;
  - a bar dies, by the elder rule, at roughly the excursion maximum before the first drop;
  - infinite bars are exactly the cycles plus the divergent grand orbits.

  The method sees every single orbit. But an averaged stabilisation law cannot separate the two sides (§3.2), and the stability theorem has nothing to perturb. REFORMULATION (tested).
- **T2 Golomb-type topologies.** N is connected in Golomb's progression topology (Amer. Math. Monthly 1959 [mem]). Connectivity would give one grand orbit if invariant sets were open, but a density-zero invariant set contains no progression. DEAD.
- **T3 Lefschetz / Artin–Mazur zeta** (Artin–Mazur, Ann. Math. 1965 [mem]) of a branched-manifold model counts every rational periodic point, one per primitive word, negative ones included (B1). DEAD.

**57–58 Manifolds and global analysis.**
- **M1 Sharkovskii / braid forcing** on a real extension: the real map already has all periods, and forcing produces no integrality. DEAD.
- **M2 Floer / Arnold-type lower bounds** prove that fixed points exist; that is the wrong direction. DEAD.

**60, 62 Probability and statistics.**
- **P1 Martin boundary** of the backward walk on the inverse tree (Woess 2000 [mem]): minimal harmonic functions are the ends, i.e. round 4's Busemann time functions. REFORMULATION.
- **P2 Doob h-transform.** Since Tn/n is a mean-1 martingale in the random model, survivors conditioned to escape have i.i.d. parities with P(odd) = 3/4: drift +0.189 bits/step and entropy 0.811 < h+ = 0.950 [ours, elementary]. Random model (B5). TOOL.
- **P3 Foster–Lyapunov** criteria (Meyn–Tweedie [mem]): averaged over hidden bits they are measure-level (B1/B5); deterministic ones are rankings (R2). DEAD.
- **P4 E-values / sequential tests** (Ville's inequality) to calibrate methods across families: a meta-TOOL beside the existing barrier tester.

**65 Numerical analysis.**
- **N1 Shadowing** (Anosov–Bowen; Hammel–Yorke–Grebogi, J. Complexity 1987 [mem]): R2's splicing is a shadowing argument; it builds near-counterexamples. TOOL.
- **N2 Pseudospectra** of truncated transfer operators (Trefethen–Embree 2005 [mem]): windows (B5; wildcards §10). DEAD.
- **N3 Validated spectra** (Galatolo–Nisoli [mem]): measure-level. TOOL.

**68 Computer science.**
- **C1 Match-bounds** (Geser–Hofbauer–Waldmann, AAECC 15 (2004) 149–171, abstract opened: in a match-bounded system "match heights are globally bounded"; it also preserves regular languages). It reads the whole string, so it lies outside R2 as stated (note.md Remark 3). Killed by direct measurement: match heights grow linearly on the zero-entropy control (§3.1). DEAD (tested).
- **C2 Abstract interpretation** with widening over congruence × interval × valuation domains (Cousot–Cousot POPL 1977; Granger 1989 [mem]). A bounded-orbit safety invariant "x ≤ B(n₀)" that is feature-defined and inductive is violated by a reflexively spliced chain. DEAD.
- **C3 Self-stabilisation** convergence stairs (Dijkstra 1974; Gouda–Multari 1991 [mem]) are staged finite certificates (the Nashida dichotomy). DEAD.
- **C4 OBDD / communication complexity** of Collatz predicates (Bryant, IEEE Trans. Comput. 1991, middle bit of multiplication [mem]): lower bounds are barriers, not exclusions. TOOL.

**70–86 Physics.**
- **Ph1 McGehee blow-up / Chazy final motions** (J. Differential Equations 1973 [mem]): the "manifold at infinity" here is the 2-adic skew product (B1). Oscillatory final motions are impossible for integers, because unbounded implies → ∞. DEAD.
- **Ph2 Lee–Yang zeros** of Z_N(z) = Σ_{n≤N} z^{τ(n)}, with τ the number of steps to a cycle (Lee–Yang, Phys. Rev. 1952 [mem]). The zeros encode the stopping-time distribution, an average over n (B5), which 3n+1 and 3n−1 share in law (B2; cf. §3.2). DEAD (not run; the §3.2 survival data already show the same law on both sides).
- **Ph3 Carry exclusion process** with a Burgers hydrodynamic limit: measure-level. DEAD.
- **Ph4 Anderson localisation** of a graph Hamiltonian with potential log n: spectral windows. DEAD.

**90 Operations research.**
- **OR1 LP/SDP moment hierarchy** (Lasserre, SIAM J. Optim. 2001; Korda–Henrion [mem]). The level-(k, d) relaxation over occupation measures of (n mod 2^k, n) has 2^k(d+1) moment variables and 2^k moment matrices of size (⌊d/2⌋+1)². Its dual is a potential Σ_j c_{r,j} n^j that is polynomial on residue classes, i.e. R2 form (ii). Infeasibility of the primal certifies only h+ = 0 statements. DEAD.
- **OR2 Fluid-limit stability** (Dai, Ann. Appl. Probab. 1995 [mem]) needs i.i.d. inputs; the worst-case fluid limit of integer orbits is the all-odd slope (B5). DEAD.
- **OR3 Integer programming** (Lenstra in fixed dimension) for cycles with few odd steps: B3. TOOL.

**91 Game theory.**
- **GT1 Loopy games** (Smith, J. Combin. Theory 1966 [mem]): draw positions are infinite plays, and computing them is reachability. REFORMULATION.
- **GT2 Banach–Mazur games**: the integers and X_S are both meagre in Z₂. DEAD.

**92 Biology.**
- **BI1 CRN persistence / Petri nets** (Angeli–De Leenheer–Sontag, Math. Biosci. 2007; Conway's FRACTRAN [mem]). Positivity of species counts is native here, but the parity test needs priority or zero tests, which gives Minsky-machine power. The priority-free VASS relaxation has infinite runs. DEAD.
- **BI2 Hofbauer average Lyapunov functions** (Monatsh. Math. 1981 [mem]) require positive drift on every boundary ergodic measure: that is ergodic optimisation (round 4 M7). DEAD.

**93 Systems and control.**
- **SC1 Data-rate theorem** (Nair–Evans–Mareels–Moran, IEEE TAC 2004 [mem]). For A_3 the 2-adic expansion is 2^24 per block against 1 bit of ± control, so only a dimension-1/24 set survives. The theorem excludes positive-measure stabilisation, not special points: fractal windows again. DEAD.
- **SC2 Piecewise-affine / LMI absolute stability** (Johansson–Rantzer, IEEE TAC 1998; Blondel–Tsitsiklis, Automatica 1999 [mem]): the parity partition is a lattice coset, not polyhedral, and sector bounds contain 3n−1 and 5n+1 (B2). DEAD.
- **SC3 ISS / small-gain**: in the (residue, size) interconnection the residue part is autonomous, so the gain condition is the drift. DEAD.

**94 Information and communication.**
- **IT1 Channel capacity.** A divergent orbit's parity word has K(s_{<k}) ≤ log₂ n + O(log k) yet at least 1.709m distinct m-blocks (Dubickas). Computable points in positive-entropy shifts satisfy both, so there is no contradiction (logic §9). DEAD.
- **IT2 Entropy compression** (Moser–Tardos, JACM 2010 [mem]): encoding n by its first log₂ x parities gives #{n ≤ x stays up for log₂ x steps} ≤ x^{h}. That is Korec-type counting: a power saving at moving thresholds only (B6). TOOL.
- **IT3 Delsarte LP** bounds (1973 [mem]) need a distance/association-scheme structure on bad sets, and there is none (B5). DEAD.

## 3. Kill tests (three picks: the two that formally escape R2 or see one orbit exactly, plus the task's homology example)

### 3.1 C1, match-bounds (68Q42): msc_b/matchbound.py → matchbound.txt
- **System.** A YAH-style mixed SRS on {>, f, t, 0, 1, 2, <}. The value of ">w<" starts at 1; f/t append a bit, and a digit d sends v ↦ 3v + d. Rules: f< → <; t< → 2<, which is the odd step; six swaps bd → d′b′ with 3b + d = 2d′ + b′; >0 → >t, >1 → >ff, >2 → >ft. The normal form is >< (value 1).
- **Measurement.** Match heights (right-hand letters get 1 + min of the left-hand heights) along leftmost derivations. Match-boundedness needs one global bound over *all* derivations, so unbounded heights on one family refute it.

| Case | Role | Inputs, L = 8, 16, 32, 64, 128 | Max match height | Derivation length |
|---|---|---|---|---|
| halving {f< → <, t< → <} | machinery must succeed | random | 1 for every L | L |
| P({1,7,9}) mod 16 (stop when an all-binary string is ≡ 1, 7, 9) | **control, must succeed** | t^L (≡ 15 mod 16) | **6, 14, 30, 62, 126 = L − 2** | 65 → 20,924, exponent 2.03 |
| 3n+1 | target | t^L / random | 21, 81, 192, 307, 594 / 9 … 314 | exponent 1.70 / 2.50 |
| 5n+1 (t< → 3<) | must fail | n = 13 (cycle), 7 | no normal form in 2·10⁵ steps (heights 28,572 and 1,132) | ∞ |

**Reading.** The control is not match-bounded, so the method fails a provable statement: **DEAD**. The cause is local carry propagation: every ternary digit made at the right end must cross every binary digit to its left before > absorbs it, and each crossing raises the height. Any S gives the same result. So escaping R2's "bounded number of bits" hypothesis is not enough: whole-string automaton certificates of this kind die below the entropy frontier.

### 3.2 T1, persistent homology of G_N (55N31): msc_b/barcode.c → barcode.txt
Union–find with the elder rule over v = 1 … N = 2²⁴. 3n−1 on N is the negative side of 3n+1 (via n ↦ −n).

| Map | H₁ born at v | Alive bars with birth ≤ 1000 | Alive at N | Survival of bars born in [B, 2B) to B^1.25, B = 2⁸, 2¹⁰, 2¹¹ | To B^1.5 | To B² |
|---|---|---|---|---|---|---|
| 3n+1 | 2 | {1} | 0.1667 N | 0.259, 0.173, 0.127 | 0.035, 0.018, 0.016 | 0, 0, 0 |
| 3n−1 (negative side) | 1, 10, 136 | **{1, 5, 17}** | 0.1667 N | 0.271, 0.164, **0.127** | 0.059, 0.024, 0.013 | 0.012, 0, 0 |
| 5n+1 (must fail) | 8, 108, 208 | 70 bars (1, 5, 7, 17, 21, …) | 0.300 N | 0.631, 0.502, 0.474 | 0.359, 0.305, 0.286 | 0.175, 0.212, 0.199 |

**Reading.**
- *Control succeeds.* The barcode sees single orbits exactly: the three infinite bars are the cycles −1, −5, −17, and the H₁ births are their maxima.
- *Must-fail succeeds.* For 5n+1 the survival is flat at about 0.2 and does not tend to 0.
- *The averaged law cannot separate the sides.* The stabilisation statistic agrees on both sides within sampling error (0.127 vs 0.127), yet one side has three extra immortal bars. So a stabilisation theorem proved from barcode statistics would hold where it is false (B1). For divergence, one immortal bar among about x/3 births is invisible (B5).

Verdict: **REFORMULATION**. The bar of b dies at roughly the excursion maximum of b before its first drop, so persistence is orbit-maximum statistics.

### 3.3 O1, semi-Fredholm nullity (47A53): msc_b/weyl.py, weyl2.py → weyl.txt, weyl2.txt
- **Test.** Weyl ratio r = ‖(U − λ)g‖/‖g‖ in ℓ²(n^{−s}), for g = λ^h on a segment n₀ … n_L plus its backward trees to depth D. r → 0 for disjoint far-out supports means λ ∈ σ_ess.
- **Parameters.** s = 1.4878, where λ(s) = 0.966 (would-be annulus A ⊂ {0.983 < |λ| < e^{cs/2}}). For 5n+1, s = 0.8266 and λ₅ = 0.990.

| System (n₀) | Role | λ | (L, D) → r |
|---|---|---|---|
| 3n+1 (2⁶⁴ − 1) | target | 1.00 | (10,6) 0.124; (59,24) 0.066; (20,30) **0.044** |
| 3n+1 | target | 0.99 | (20,20) 0.121; (20,30) 0.057 |
| 3n+1 | target | 1.20 | (30,12) 0.016; (59,24) **0.0010** |
| 3n−1 (2⁶⁴ + 1) | negative side | 1.00 / 1.20 | (59,24) 0.066; (20,30) 0.076 (fluctuates) / (59,24) 0.0012 |
| P({1,7,9}), killed system (2⁶⁴ − 1) | **control, must succeed** | 1.00 / 0.99 | (59,24) **0.0027**; (20,30) **0.0014** / (20,30) 0.0014 |
| 5n+1 (2⁶⁴ + 7) | must fail | 1.00 / 1.20 | (59,24) 0.137 / 0.771 (outside its Weyl region) |
| 3n+1, typical random 64-bit n₀ | mechanism check | 1.00 | (59,18) 0.235 (end error 0.197: shrinking segments fail) |

**Reading.**
- Inside the would-be annulus, r falls towards 0 for 3n+1, 3n−1 and the zero-entropy control. It falls slowly at |λ| ≤ 1, about √(λ(s)/|λ|²) per level as predicted, and fast at 1.2.
- So a divergent orbit's eigenvalues would sit inside σ_ess, and Kato's constancy of nullity never applies. The control fails too, so the verdict is **DEAD**.
- The Weyl vectors need long *expanding* admissible segments (2^K − 1 follows the −1 word, and −1 ≡ 15 ∉ S). The method could only work when every admissible cycle contracts, i.e. when a finite-state drift certificate already exists. That is weaker than YAH.
- Caveat: r → 0 is observed up to D = 30, not proved; the rate assumes average branching.
- New barrier form [ours], **operator splicing**: finite pieces of real orbits imitate the eigenfunction of a divergent one.

## 4. Lessons
1. **Operator splicing [ours].** Finite expanding segments give Weyl vectors, so spectral detection of a divergent orbit fails even on the controls.
2. **Carries.** Whole-string certificates (match-bounds) die by carry propagation, so R2's Θ(ℓ)-bit gap does not help them.
3. **Barcodes.** They see single orbits exactly, but their averaged laws are the same on both sides.
4. **Identities [ours, elementary].** λ(s) = 2^{−s}(1 + 3^{s−1}) = E[(Tn/n)^{s−1}] has roots s = 1 and 2. The Lundberg root θ = 1 is B6's exponent 1. Survivors are Bernoulli(3/4), with entropy 0.811 < h+.
5. **Nothing in MSC 37–94 crosses the entropy frontier or the counting wall.**

## Sources opened
- Geser–Hofbauer–Waldmann, "Match-Bounded String Rewriting Systems", AAECC 15 (2004) 149–171, doi 10.1007/s00200-004-0162-8 (Springer abstract page and MaRDI record) [ref]. The abstract does not state linear derivational complexity; we use only the height criterion it states.
- Jabłoński–Jung–Stochel, "Weighted shifts on directed trees", arXiv 0911.3821 (ar5iv; abstract lists Fredholmness among the topics). Journal version Mem. AMS 216 (2012) is [mem], not re-checked.
- Krasikov–Lagarias, arXiv math/0205002, as cited in the project.

Every other citation is [mem]. No web source changes any verdict.
