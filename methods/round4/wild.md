# Round 4, Team 3 ("wild"): far-fetched cross-field ideas, each with a kill test

*27 Dec 2026. Methods only; nothing here proves Collatz or any open statement it implies. Scripts and outputs: /mnt/project-files/collatz/methods/round4/wild/ (each x.py writes x.txt). Tags as in BRIEF.md; [ours] = argued or computed here.*

**Bottom line.** Twelve ideas, ten from outside number theory and dynamics. Ten die quickly, mostly for one of two reasons: they cannot see the sign (3n+1 and 3n−1 look identical to them), or they cannot see a single orbit. Two were developed. Neither is a route to the conjecture. Both sharpen the barrier map:
- **(1) Program analysis.** A new *reflexive-splicing* barrier kills disjunctive termination certificates on every frontier target whose bad component is MIXED. These certificates are transition invariants, size-change graphs and cyclic proofs. R2 only covered single rankings. A_K is the one escape.
- **(2) Automata and logic.** The decidable-logic route is dead. It cannot even represent the zero-entropy controls.

## Verdict table
| # | Idea (field) | Verdict | P/N | One-line reason |
|---|---|---|---|---|
| 1 | Transition invariants / size-change termination / cyclic proofs (program analysis) | **PARTIAL (barrier tool)** | 1/4 | Reflexive splicing kills every disjunctive certificate over R2-type features when the bad SCC is MIXED (toy, (a), (b)). Verified witness: a 302,142-bit u. Impossible for the controls, trivial on the negative side. A_K (all-expanding) is the only gap, and there the route reduces to a Π⁰₁ counting bound. |
| 2 | Büchi/Presburger with V₂ and V₃; ω-regularity of the bad set (automata, logic) | **DEAD** (as a decision route) | 1/3 | Hieronymi–Schulz: base-2 plus base-3 structure is undecidable. The base-2 route needs the 2-adic bad set to be ω-regular. That fails even for the zero-entropy controls (≥784 automaton states needed at depth 22, growing about ×4.5 per 4 bits). A trivial control stays at 1. |
| 3 | Tropical / max-plus geometry of the cycle equation | DEAD | 1/2 | Sign-blind. Tropicalisation of n(2^L−3^K)=c_w is identical for 3n−1. The only signed remnant is 2^L>3^K, which is classical. |
| 4 | Perfectoid tilting Z₂ ↔ F₂[[t]] | DEAD | 1/3 | Tilting is local at the 2-adic place. The F₂[t] proof uses degree, which lives at the place at ∞. Anything 2-adic fails B1. |
| 5 | Integrable systems, Lax pairs, conserved currents | DEAD | 1/2 | T is exact on Z₂, so measurable invariants are constant. Integer invariants are component labels: non-constant only when the conjecture fails (3n−1). |
| 6 | Optimal transport, 2-adic ↔ size | DEAD | 1/2 | Measure-level (B5). Kantorovich duality is the Lyapunov/measure duality of wildcards §6. |
| 7 | Brauer–Manin-style obstructions for orbits | DEAD | 1/2 | Fibres are points, so integrality is purely local. −1, −5, −17 are global points, and only the real sign separates them. |
| 8 | Ends of the Collatz graph, Busemann functions | REFORMULATION | 1/2 | A divergent component carries a "time function" h(Tn)=h(n)−1. That is tautological. |
| 9 | Wang tiles / tiling formulation | REFORMULATION | 1/3 | Undecidability transfers only to the class. Compactness turns quiescent-boundary tilings into 2-adic ones (B1). |
| 10 | Abelian networks / sandpiles (Bond–Levine halting criterion) | DEAD | 1/4 | The criterion is spectral (drift only) and needs finitely many processors. The drift is the same for 3n−1, which has 3 cycles (B2). |
| 11 | Switched positive systems, constrained JSR (control theory) | DEAD | 1/2 | CJSR over the bad SFT is the maximal cycle mean, i.e. the finite-state drift certificate (h+=0 only). |
| 12 | T-functions / S-box view of the parity permutation (cryptanalysis) | DEAD | 1/3 | The parity map mod 2^k is triangular (a T-function), so all its invariants are 2-adic (B1). |

---

## 1. Kept: disjunctive termination certificates and the reflexive-splicing barrier

**Idea.** The seed asked: what is the strongest abstract domain that still certifies the controls, and why does it stop at h+>0? Program analysis has a certificate class that is easier to *find* than a single ranking function. A program terminates iff some *disjunctively well-founded transition invariant* exists: T⁺ ⊆ R₁ ∪ … ∪ R_m with each R_i well-founded (Podelski–Rybalchenko). Soundness is Ramsey's theorem on the hypothetical infinite run.
- Size-change termination is the special case where the R_i come from idempotent size-change graphs (Heizmann–Jones–Podelski).
- Cyclic proofs with a global trace condition are of the same kind [mem: Brotherston–Simpson].

The splicing barrier R2 (note.md) kills *single* rankings by gluing real segments at feature-equal junctions. Ramsey only needs the pairs (u, T^j u) of one real run, so spliced chains do not refute a disjunctive certificate. R2 therefore leaves this class open. We close most of it.

**Closest work (opened).**
- Podelski–Rybalchenko, "Transition Invariants", LICS 2004, 32–41 (https://lics.siglog.org/archive/2004/PodelskiRybalchenko-TransitionInvariant.html) [ref].
- Heizmann–Jones–Podelski, "Size-Change Termination and Transition Invariants", SAS 2010, LNCS, 22–50, doi 10.1007/978-3-642-15769-1_4 (Crossref record opened) [ref].
- Lee–Jones–Ben-Amram, POPL 2001 [mem].
- R2 and the Nashida / fourier_wren finite-state dichotomy, as summarised in note.md [pre].

**Key lemma (new, [ours]).** Let Ψ be a feature map of R2's type: bit length, top K bits, residues mod M, finitely many v₂ and v₃ values, and lookahead J.
- *Reflexive splicing.* Suppose an SCC of the bad graph is MIXED, i.e. it contains an expanding and a contracting cycle. Then for every U there are an integer u ≥ U and j ≥ 1 such that every step of u→T^j u is admissible and Ψ(T^j u) = Ψ(u).
- *Consequence.* A well-founded relation is irreflexive. So no certificate T⁺|adm ⊆ ∪R_i with R_i ⊆ Ω×Ω well-founded on feature values exists. This covers size-change graphs, Ψ-traced cyclic proofs, lexicographic Ψ-rankings and R2's forms.

*Proof sketch.*
1. In a MIXED SCC, closed walks at a common vertex realise every large lattice point (j, a) in the open cone between the two cycle slopes, subject to congruence conditions. Convergents of log₂3 lie in that cone, so there are closed walks L with 0 < |a·log₂3 − j| < η for any η.
2. Let u follow L·L[:e]; this fixes u mod 2^{j+e}. Then T^j u ≡ u (mod 2^e) by Lemma 0.
3. Solve u(3^a − 2^j) ≡ −c_L mod μ = 3^t·M′ (3 never divides 3^a − 2^j; for M′, choose L with gcd 1). Then T^j u ≡ u (mod μ), and lookahead residues and valuations below e and t agree.
4. Since T^j u = ρu + c_L/2^j with |ρ−1| < η, put u mid-bucket at bit length ≥ j + e + log₂μ + K + O(1). Then bit length and top K bits agree. ∎

[sketch: the valuation features must be pinned below e and t. Here that was checked on the instance, not proved in general.]

**The dichotomy this gives** [ours; classification computed in scc_classify.txt]:

| Statement | positive-entropy SCC | cycle-mean range (bits/step) | reflexive pairs? |
|---|---|---|---|
| controls P({1,7,9}), P({1,7,11}) | CONTRACTING (h_top 0.694, 0.732); the −1 loop is a separate trivial SCC | [−1, −0.2075]; loop +0.585 | none for K ≥ 6 [sketch] |
| toy P({1,7,13}) | MIXED (h_top 0.651) | [−1, +0.0566] | yes (built, below) |
| test (a) | MIXED (h_top 0.489) | [−1, +0.0566] | yes (by the lemma) |
| test (b) {101,100}^N | MIXED (h_top 0.333) | [−0.4717, +0.0566] | yes (built, §1a: 377,373-bit u, top 12 bits) |
| A_3 (and every A_K) | ALL-EXPANDING (h_top 1/24) | every cycle exactly +0.0566 | impossible: bit length grows |

Why the controls have none: equal residues mod 16 force the segment to be a closed walk inside one SCC. In the contracting SCC, the potential log₂u + φ(state) drops ≥ 0.2075 per step. This forces u ≈ Φ(L^∞) = O(1). In the −1 loop the ratio is (3/2)^m.

**Test run (calibrated).**
- **Must succeed: toy target {1,7,13}** (reflexive.py, 119 s). The feature class mirrors R2's check: top 16 bits, x mod 2³⁰, x mod 3⁶·5005, v₂ and v₃ of x+1, x+12, 5x−36, lookahead 0–3. Run:
  - Loop: the expanding loop 011 and the contracting loop 0001011 share a state, with zeros inserted at 000.
  - Segment: j = 301,994 steps, a = 190,537 odd steps, drift −9.3·10⁻⁸ bits.
  - Result: u has 302,142 bits. Every step avoids {1,7,13} mod 16, and the orbit peaks at 318,330 bits. T^j(u)/u − 1 = −6.45·10⁻⁸, and **Ψ(T^j u) = Ψ(u) exactly**, at all four lookahead positions (bit length 302,142; top bits 33445; residues 1073741814 and 2927927; valuations ((0,1),(1,0),(1,0))).
- **Must fail: controls.** The construction stops at step 1: no closed walk has |drift| < 0.2075 bits/step (reflexive_more.txt). This is consistent with the controls being certifiable (YAH prover, 165 s and 330 s per ai/sweep.md).
- **Negative side (B1).** −1 (residue 15) avoids {1,7,9} and {1,7,13}. The −5 cycle (residues 6, 9, 11) avoids {1,7,13}. Every cycle is a reflexive pair (u = T^p u), so the method correctly refuses to certify the negative side and finds −1 and −5. The −17 cycle meets 7, so it is not bad for these S.
- **B2.** 3n−1 has positive cycles {1}, {5,7,10} and {17,…,34}, which are reflexive for every S they avoid. 5n+1 has the cycles 13 and 17, likewise.

**Answer to the seed question.**
- *What certifies the controls.* The reduced product (residue mod 2^K) × (log-size, slope-1 potential) × (one unbounded valuation v₂(u+1) for the −1 run) is enough. It lies inside R2's class. Positivity enters only through the reduction u>0 ∧ v₂(u+1) ≥ m ⇒ u ≥ 2^m − 1. On the negative side the same reduction allows the −1 loop.
- *Why it stops at h+>0.* Single rankings die by R2. Disjunctive ones (size-change, transition invariants, cyclic proofs) die by reflexive splicing on every MIXED target.
- *What is left.* Only ALL-EXPANDING targets, the A_K family. There a disjunctive certificate would have to encode a *luck budget*: no integer of bit length ℓ follows the language for more than Cℓ blocks. That is a Π⁰₁ strengthening of A_K, i.e. the fractal-window counting of wildcards §3. We did not settle whether one exists.

**Barriers.**
- B1: passed (it is a negative-side detector).
- B2: passed trivially.
- B3: untouched.
- B4/R2: this item *is* an extension of them.
- Frontier: it explains another way the frontier bites, and points to A_K as structurally special, since its bad set has no contracting cycles.

**Verdict: PARTIAL** (barrier tool; plausibility 1 as a route, novelty 4). Next steps:
- Prove the valuation step in general.
- Check whether the A_K gap closes with an all-pairs splicing argument.
- Run the construction on YAH 4.14.

### 1a. Test (b) instance
Second MIXED instance (reflexive_more.py, a few minutes), feature class as above but with the top **12** bits; the top-16 version would need a loop of about 9·10⁵ steps.
- Loop: (101)^112262 (100)^13481, i.e. j = 377,229 steps and a = 238,005 odd steps, with drift −1.59·10⁻⁵ bits.
- An earlier loop was rejected because 3^a − 2^j shared a factor with 5005, so the script selects loops with gcd 1.
- Result: u has 377,373 bits and its parity word stays in {101,100}^N for the whole segment. T^j(u)/u − 1 = −1.10·10⁻⁵, and **Ψ(T^j u) = Ψ(u)**.

So test (b), like the toy, has no disjunctive certificate over this feature class.

## 2. Kept: decidable fragments (Büchi/Presburger with V₂, V₃) and ω-regularity of the bad set

**Idea.** One Collatz step, and any fixed number of steps, is Presburger-definable and 2-automatic (logic.md §4). The seed asks: is anything with both V₂ and V₃ decidable, and can A_3 be put in a decidable fragment?

**Closest work (opened).** Hieronymi–Schulz, "A strong version of Cobham's theorem", arXiv 2110.11858 (v2 2023) [pre on the arXiv page; logic.md lists STOC 2022]. Let k, l be multiplicatively independent. If X is k-recognizable, Y is l-recognizable, and neither is Presburger-definable, then Th(N, +, X, Y) is undecidable. So *no* decidable expansion of Presburger arithmetic carries a genuine base-2 predicate (V₂, 2^N, the bad set) together with a genuine base-3 one (V₃, 3^N, the 3-adic past). That answers the V₂+V₃ question in full generality, which goes beyond the ⟨N,+,2^N,3^N⟩ case quoted in logic.md.

**Single-base route and its key lemma.** In base 2 alone, iterating T needs 3^a, which is not automatic. The natural decidable formulation is therefore "the closed bad set B_S ⊂ Z₂ is ω-regular, and no eventually-0 word (positive integer) lies in it". That is decidable by automaton emptiness, and on the negative side the automaton would accept 1^ω = −1.

**Lemma [ours, proved].** Take a length-k prefix r with SFT state q and a odd steps. Its residual is F(r) = 3^{−a}(B_q − z_r), with z_r = T^k(r) = (c_w·2^{−k} mod 3^a). Each B_q is closed, non-empty and Haar-null. Such a set is invariant under no nonzero integer translation (else it would contain a coset of dZ₂). So for fixed (q, a), distinct z_r give distinct residuals. Hence N_k := max_{(q,a)} #{z_r} is a lower bound on the number of states of any (Büchi) automaton for B_S. For a closed set, Büchi and deterministic safety automata are equivalent.

**Test run** (regular.py, seconds):

| Bad set | h_top | N_k at k = 6 / 10 / 14 / 18 / 22 |
|---|---|---|
| trivial control: avoid every odd residue but 15 (B = {0, −1, −2, −4, …}) | 0 | 1 / 1 / 1 / 1 / 1 (regular, as it must be) |
| zero-entropy control {1,7,9} | 0.694 | 2 / 9 / 38 / 165 / **784** |
| zero-entropy control {1,7,11} | 0.732 | 2 / 10 / 41 / 232 / **1130** |
| toy {1,7,13} | 0.651 | 3 / 8 / 34 / 148 / 659 |
| A_3 Cantor set, depth b blocks | 1/24 | 2^b exactly (16,384 at b = 14) |

The calibration that had to succeed did: the trivial set is regular. The route then fails on the *zero-entropy controls*. What blocks regularity is the topological entropy of the whole bad set, including its contracting part, not h+. So exact automatic representation is strictly weaker than finite-state drift certificates, which do prove the controls. A_3's natural set is non-regular.

What remains is an automatic *certificate*, i.e. regular model checking. For liveness that needs a ranking: weighted automata (deep/ranking.md) or R2/§1 here.

**Barriers.** B1: passed in form (the negative words are visible). Its real failure is structural: it fails at h_top > 0, which is below the frontier.

**Verdict: DEAD** as a decision route (plausibility 1, novelty 3). The Hieronymi–Schulz statement is the citation the project should use for "two bases ⇒ undecidable".

---

## 3–12. Killed ideas (short)

**3. Tropical / max-plus.** The cycle equation n(2^L−3^K) = Σ3^{K−1−i}2^{j_i} tropicalises to "two monomials tie" (2^L ≈ 3^K), which re-derives the need for Baker bounds without supplying them.
- Kill test: replace +1 by −1. The tropical data are unchanged: the 3n−1 cycle {5,7,10} (word 110) and the 3n+1 cycle of −5 (−7 → −10 → −5) have the same parity word, and likewise {17,…} and −17. Signed (real) tropicalisation keeps only 2^L > 3^K.
- Fails B1 and B2 by construction. DEAD (1/2).

**4. Perfectoid tilting.** Tilting identifies the 2-adic place of Q₂(2^{1/2^∞}) with the t-adic place of F₂((t^{1/2^∞})) [mem: Scholze, Publ. IHES 116 (2012)]. It is multiplicative and is additive only mod 2, so the "+1" is exactly the carry deformation already killed (wildcards §5, analogues §1).
- More decisively, the polynomial proof (Hicks–Mullen–Yucas–Zavislak, via analogues §1) uses *degree*, the place at infinity of F₂(t). Its counterpart is the archimedean place of Q, which tilting never touches.
- Monks's conjugacy already transports the 2-adic dynamics, and there deg H(n) = stopping time (analogues §2).
- DEAD (1/3).

**5. Integrable systems / conserved currents.** T on Z₂ is conjugate to the one-sided shift, hence exact. Every measurable invariant I∘T = I is a.e. constant, and a Lax pair would give such invariants (its spectrum).
- On N, invariants are functions of the connected component. They are non-constant exactly when there are several components: 3n−1 has three (calibration), 3n+1 conjecturally one.
- So the method can refute but never prove. Noether needs a symmetry, and the only integrality-preserving maps commuting with T are its powers (ai/wild.md §1 [checked]). The base-6 CA version is dead (deep dive).
- DEAD (1/2).

**6. Optimal transport.** A transport plan or Wasserstein contraction between log-uniform size measures and 2-adic Haar measure is a measure statement, like Tao's TV transport. It cannot see one orbit (B5, counting wall). The dual potentials are the Lyapunov/measure duality of wildcards §6. DEAD (1/2).

**7. Brauer–Manin.** For fixed (K, L, w) the cycle "variety" is one rational point n = c_w/(2^L−3^K). Integrality is the purely local condition v_p(c_w) ≥ v_p(2^L−3^K), so there is no room for a global obstruction.
- Reciprocity laws (Hilbert symbols of consecutive iterates) hold automatically for −1, −5 and −17, which are global points. The only local invariant that separates them from a hypothetical positive cycle is the real sign, which is the size input the method was supposed to supply.
- DEAD (1/2).

**8. Ends / Busemann.** A divergent orbit's component is an infinite tree with one forward end. Its Busemann function is an integer "time" with h(Tn) = h(n) − 1; cycle components carry none. So "no divergence" ⟺ "no component admits a time function". This restates graph connectivity (wildcards §9). REFORMULATION (1/2).

**9. Wang tiles.** Orbits are space–time diagrams with local rules (base-2 rows, base-3 columns; Stérin–Woods, via SYNTHESIS). Kari's tile sets simulate piecewise-affine maps on reals, and their aperiodicity is just 2^a ≠ 3^b [mem: Kari, Discrete Math. 160 (1996); "The tiling problem revisited", 2007].
- Undecidability transfers to the class (Kurtz–Simon), not to a fixed tile set.
- The main tiling tool, compactness, turns limits of finite tilings with a quiescent left boundary (positive integers) into tilings without one (2-adic integers). So compactness *is* B1.
- A Collatz-specific property would need a non-closed boundary condition preserved under limits, which is the conjecture. REFORMULATION (1/3).

**10. Abelian networks (new seed).**
- *Theorem.* Bond–Levine, "Abelian networks II. Halting on all inputs", arXiv 1409.0169 [opened; Selecta Math. per DOI 10.1007/s00029-015-0192-z]: a finite irreducible abelian network halts on all inputs iff its production matrix has all eigenvalues inside the unit disc.
- *Why it does not apply.* Binary carries are sandpile topplings, but Collatz needs unboundedly many sites (infinite network) and a state-dependent parity branch (not abelian).
- *Kill test.* Any finite truncation's criterion sees only multipliers and divisors, i.e. the drift. That is identical for 3n−1, which has three cycles, so the criterion would "prove" a false statement.
- DEAD (1/4).

**11. Switched positive systems / constrained JSR.** Homogenise the branches to 2×2 matrices and constrain the switching to the bad SFT. The CJSR is then 2^{maximal cycle mean}. CJSR < 1 is exactly the finite-state drift certificate (h+ = 0 cases), and positivity (cone invariance) is again the sign of the +1. DEAD (1/2).

**12. T-functions (cryptanalysis).** n mod 2^k ↦ (first k parities) is a triangular permutation, a T-function in the Klimov–Shamir sense [mem]. Its cycle structure is that of the 3x+1 conjugacy mod 2^k [mem: Bernstein–Lagarias, Canad. J. Math. 1996]. Every such invariant is 2-adic, true for −1, −5 and −17 as well (B1). DEAD (1/3).

## Lessons for the project
1. **Two cheap universal kill tests** removed eight of the ten killed ideas: flip the sign (3n−1 / negative side), and ask whether the method sees one orbit.
2. **A new structural split of the frontier targets.**
   - The toy, (a) and (b) all have a MIXED bad SCC. They are therefore out of reach of every bounded-precision certificate, single (R2) or disjunctive (§1).
   - A_K is ALL-EXPANDING. It is the only family where a disjunctive certificate is not ruled out, and the question there is a Π⁰₁ luck-budget bound.
   - This supports A_3 as the gate problem, now for a second reason.
3. **Regularity versus entropy.** Exact automata fail at h_top > 0, below the frontier (h+ > 0). The decidable-logic family therefore sits strictly inside the finite-state family.

## Sources opened
- https://lics.siglog.org/archive/2004/PodelskiRybalchenko-TransitionInvariant.html (Podelski–Rybalchenko, LICS 2004)
- https://api.crossref.org/works/10.1007%2F978-3-642-15769-1_4 (Heizmann–Jones–Podelski, SAS 2010)
- https://arxiv.org/abs/2110.11858 (Hieronymi–Schulz)
- https://arxiv.org/abs/1409.0169v1 (Bond–Levine)

[mem] items: Lee–Jones–Ben-Amram (POPL 2001), Brotherston–Simpson, Scholze, Kari, Klimov–Shamir, Bernstein–Lagarias. A University of Turku page for a Kari paper was blocked by a bot filter and was not read.
