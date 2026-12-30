# Logic, computation, formal and AI-assisted methods for the full Collatz conjecture

*Agent "logic", 23 Dec 2026. Tags: [ref] refereed, [pre] preprint/unrefereed, [mem] from memory, not re-checked today, [ours] argued or computed for this note. T(n) = n/2 or (3n+1)/2. The scratch script is /tmp/logicsc/s/hankel.py on the worker; it is not copied to the project folder.*

**Framing.** Collatz is a Π⁰₂ sentence: ∀n ∃k T^k(n) = 1. A nontrivial cycle is a Σ⁰₁ counterexample, so it would be refutable in very weak arithmetic. A divergent orbit is a Σ⁰₂ counterexample with no finite witness. Most of the methods below are about who certifies the "∃k", and how uniformly. The most useful thing this family offers may be the restatement in §2: **each barrier B1–B5 is a structure.** A model of the axioms a method uses, together with a non-convergent orbit inside that model, kills the method. Tests for every other family can be organised around that idea.

---

## 1. Richer termination interpretations (beyond YAH's matrices)
**Idea.** Yolcu–Aaronson–Heule (YAH) encode Collatz as the termination of a mixed binary/ternary string rewriting system (SRS). They then search for natural (ℕ,+,×) or arctic (max,+) matrix interpretations. A d-dimensional natural matrix interpretation is a weighted automaton, i.e. a rational series f(w) = vᵀM_w u. That object is **not** finite-state, because it can count. So B4, which only kills rankings of the form log n + g(n mod 2^k), does not directly apply. The richer classes worth considering are:
- (a) high-dimensional natural/arctic matrices with relative-termination chains;
- (b) ordinal interpretations, which Winkler–Zankl–Middeldorp used to prove Goodstein termination automatically;
- (c) polynomial interpretations over ordinals or over ℝ≥0 with δ-decrease;
- (d) weighted automata over a mixed radix that read binary and ternary digits at once.

**Closest work.**
- YAH, arXiv 2105.14697; J. Autom. Reasoning 67 (2023) art. 15 [ref]. Their Thm 3.8 shows that Zantema's *unary* Collatz SRS admits no natural-matrix proof of any dimension. The proof uses Berstel's theorem: an ℕ-rational sequence is eventually nondecreasing along arithmetic progressions, which is incompatible with x_{8n+1} > x_{9n+2}.
- YAH also note that a one-step natural-matrix proof forces exponential derivational complexity, and a one-step arctic proof forces linear derivational complexity.
- Winkler, Zankl, Middeldorp, "Beyond Peano Arithmetic – Automatically Proving Termination of the Goodstein Sequence", RTA 2013, LIPIcs 21:335 [ref].

**Key lemma needed.** A rational series f, or an ordinal-valued interpretation, on mixed-radix strings that decreases under every rule in every context.

**Barriers.**
- *B4:* passed formally. But my reading is that B4 has a natural strengthening, which I call the **Berstel barrier**: pumping a word gives ℕ-rational sequences in k (for prefix x, repeated block y, suffix z, the values f(x y^k z) as k varies), and these are eventually monotone. The Zantema contradiction came from one sequence being compared with itself at two indices. The mixed-radix system sends bin(a−1)·1^k ↦ tern(a−1)·2^k. That compares two *different* pumped sequences, which is exactly why the mixed system escapes Thm 3.8.
- *Ordinals:* I think they are the wrong tool. Their strength is certifying derivations that are *long* (Goodstein runs for an ε₀-length time). Collatz derivations are conjecturally O(log n) long; the difficulty is *irregularity*, not length.
- *B2:* every interpretation must fail for 5n+1, so it has to use 3 < 4. YAH's arctic proofs of Farkas's variant show this can happen locally.

**Cheap test (run) [ours].** If the true stopping time σ were a low-dimensional rational series, it would itself be a candidate interpretation. I computed the rank of the Hankel matrix H[u,v] = σ(bin(1uv)) over all words u, v of length ≤ L:

| L | 2 | 3 | 4 | 5 | 6 | 7 | 8 | 9 |
|---|---|---|---|---|---|---|---|---|
| rank | 5 | 8 | 13 | 22 | 39 | 70 | 128 | 236 |

(The LSB-first reading gives identical ranks.) For comparison, n itself has rank 2. The rank grows by about ×1.85 per digit, so σ is far from rational. Any matrix proof therefore needs a ranking that is "smarter" than σ yet more regular than it, which is a strange object to hope for.

**Next test.** Do SAT search with dimension 5–8 matrices on the YAH baby system for Conjecture 4.14, using relative termination. In parallel, try to *prove* a Berstel-type non-existence theorem for the mixed system. Either outcome is publishable (YAH ask for exactly this in their §6).

**Rating:** plausibility 2, novelty 2. The non-existence theorem has novelty 4.

## 2. Barriers as models: a model-theoretic test harness (unconventional)
**Idea.** Make the barrier checklist *formal*. For any proposed method, write down the axioms it actually uses (ring axioms, ordering, which induction, 2-adic continuity, measure). Then exhibit a structure that satisfies those axioms and has a non-convergent T-orbit. The concrete structures are:
- ℤ with the −1, −5 and −17 cycles: an ordered ring without induction for negatives;
- ℤ₂ and ℤ_(2): continuity and measure, but no order (this is B1);
- 5n+1 and 3n−1: the same axioms with different constants (B2);
- Shepherdson-type models of open induction (IOpen) [mem: Shepherdson 1964], in which parity exists but polynomial-time "elements at infinity" can loop;
- nonstandard models of PA (see §3).

A method survives only if *no* such structure exists for its axiom set. Read in the other direction, the minimal axiom set that excludes every known non-convergent structure is a precise specification of what a proof must use.

**Closest work.** This is standard Kreisel-style "unwinding" and independence methodology. I found no Collatz-specific instance. Approaches.md B1 is the informal version.

**Key lemma.** None. It is a filter. The cheap deliverable is a table of methods × structures.

**Barriers.** By design it *is* the barrier list, made checkable.

**Cheap test.** Build one discretely ordered ring that models IOpen (Shepherdson's Puiseux-series model) and compute T on an infinite element. If an orbit cycles or diverges, then "Collatz is not provable in IOpen". That would be a genuine micro-theorem, and it would say that induction on formulas involving parity of *iterates* is essential.

**Rating:** plausibility 3 as a tool, 1 as a proof route. Novelty 4.

## 3. Provability strength, nonstandard counterexamples, and the Goodstein analogy
**Facts.**
1. *Some Collatz-like map has convergence independent of PA [ours, standard].* Kurtz–Simon (TAMC 2007) [ref, via approaches.md] proved that convergence of generalized Collatz maps is Π⁰₂-complete, by a reduction that is provable in weak arithmetic. Hence there is an explicit map g whose convergence is PA-provably equivalent to Goodstein's theorem, so PA ⊬ "g converges". Any method must therefore use 3x+1-specific arithmetic (this is B2), and "methods formalizable in PA" are not uniform over Conway maps.
2. If PA ⊢ Collatz, then the stopping-time function is dominated by some F_α with α < ε₀ (Wainer) [mem]. If WKL₀ ⊢ Collatz, then by Π⁰₂-conservativity over PRA the stopping time is primitive recursive [mem: Friedman/Parsons]. Friedman's "grand conjecture" predicts that ordinary number theory lives in EFA [mem]. So a conventional proof would yield an elementary bound on σ. This is a useful **sanity filter**: a proof sketch that cannot plausibly give an elementary bound uses something non-arithmetic.
3. Conway (Amer. Math. Monthly 120 (2013) 192–198) [ref] speculates that Collatz may be "unsettleable" (true but unprovable). Feinstein's arXiv math/0312309 (math.GM, 19 versions) "proves" unprovability. It is not credible; ignore it.

**What a nonstandard counterexample looks like.** Suppose M ⊨ PA + ¬Collatz. Every standard theorem holds internally in M: Tao's density result, the Krasikov–Lagarias (KL) bounds, Baker-type bounds on |2^K − 3^L|, Hercher's m ≤ 91 bound. So the bad orbit starts at a nonstandard n and is internally density-zero. A nonstandard *cycle* would need a nonstandard length L, plus a near-solution of n(2^K − 3^L) = S that is consistent with Baker's bound *inside M*.

**Method.** Strengthen Collatz to a Π⁰₁ statement and try to prove *that* in bounded arithmetic. The candidate is the explicit bound σ(n) ≤ C·log n, with C ≈ 42 suggested by records [mem]. A Π⁰₁ target can be attacked by local, induction-on-bits arguments (S¹₂-style) and checked by SAT for each bit-length. The point is that proofs of bounded statements can use a different toolkit.

**Barriers.** This changes the target; it does not lower the bar. The Π⁰₁ form is still blocked by B3 and B5. Its value is that B5 becomes "every n of each length", which can be stated finitely.

**Cheap test.** Fit max σ(n)/log n over records (Oliveira e Silva / Barina data). Check whether the bound σ ≤ C log n is ever close to violated. If records creep upward, the Π⁰₁ form is false and the route dies.

**Rating:** plausibility 2, novelty 3.

## 4. Decidable theories: where the frontier sits exactly (unconventional)
**Idea.** Try to prove that Collatz is equivalent to a sentence of a decidable theory. Here is a map of the frontier [ours, from the cited theorems]:
- One step of T, and any *fixed* k steps, are definable in Presburger arithmetic and are 2-automatic. So every statement of the form "all n ≡ r mod 2^k do X within j steps" is decidable (Büchi/Walnut).
- The theory of **all rings ℤ/mℤ** is decidable (Derakhshan–Macintyre, Forum Math. Sigma 11 (2023) e64) [ref], through the adele ring of ℚ (arXiv 1603.09698).
- So every "for all moduli m" residue statement about T lives in a decidable theory, and that is *exactly* the B1 class: true for 2-adic or rational points, and hence unable to imply Collatz.
- Going one step further to orbits that need both 2^k and 3^l hits the Hieronymi–Schulz theorem: FO(ℕ, +, 2^ℕ, 3^ℕ) is **undecidable** (arXiv 2110.11858, STOC 2022) [ref].
- My reading: the boundary between decidable and undecidable falls exactly between B1 (residue/adelic information) and B3 (joint 2-power/3-power information).

**Key lemma (if one were brave).** A *weak fragment* that is still decidable: for example ⟨ℕ, +, V₂, 3^ℕ restricted to a sparse set⟩, or Semenov-type ⟨ℕ, +, 2^x⟩ [mem] plus a *single* rational-coefficient constraint linking log 3. It would have to express "no divergent parity path above height h". I see no candidate.

**Barriers.**
- *B1:* this item explains B1 rather than escaping it.
- *B3:* undecidability of the joint theory is a *logical* form of Tao's "transcendence needed".

**Cheap test.** In Walnut, re-derive YAH's proved mod-8 lemmas (classes 2, 3, 4, 6) as first-order automatic statements with an explicit step bound. If they come out decidable this way, the baby conjectures 4.13/4.14 become "find the right step bound", which can be checked mechanically. Shallit, *The Logical Approach to Automatic Sequences* (LMS LN 482, CUP 2022) [ref] covers the tool.

**Rating:** plausibility 1 for full Collatz, 4 as a tool for baby cases. Novelty 4.

## 5. Proof mining (Kohlenbach) of the density theorems
**Idea.** Apply functional interpretation to Tao's log-density theorem and to the KL inequalities to extract fully explicit constants. Then combine them with verification up to 2⁷¹, following Ben Green's suggestion in Tao (2022). The goal is "Collatz holds on a set of positive lower logarithmic density, with an explicit constant". Proof mining is good at turning "for every ε there is N" into explicit rates and metastability bounds.

**Closest work.** Kohlenbach, *Applied Proof Theory*, Springer 2008 [ref]. Tao, Forum Math. Pi 10 (2022) e12 [ref], whose remarks point to this route.

**Key lemma.** An explicit version of Tao's Prop. 1.17 (decay of the Syracuse characteristic function), with constants good enough that the approximate transport of log-uniform measures begins before scale 2⁷¹.

**Barriers.** Fails B5 by design: it is still an "almost all" statement. It passes B1 because it is combined with integer verification, and B2 because it is constant-specific.

**Cheap test.** Approaches.md has max|φₙ| measured for n ≤ 13 (0.0221 at n = 13). Plug these into the renewal argument by hand and see whether the implied threshold is ≤ 2⁷¹ or astronomically larger. My guess is a tower; if so, the route dies cheaply.

**Rating:** plausibility (as a step) 2, (for full Collatz) 1. Novelty 2.

## 6. ML-synthesised ranking functions with verified checking
**Idea.** Train neural or symbolic regressors to find a potential V with V(T^{j(n)}(n)) < V(n). Then verify V exactly, by SMT/Presburger checking on each piece. This is the pattern of Giacobbe–Kroening–Parsert, "Neural Termination Analysis" (ESEC/FSE 2022, arXiv 2102.03824) [ref].

**Barrier analysis [ours].**
- B4 says that every V of the form log n + g(n mod 2^k) with fixed k fails. Any verifiable piecewise V uses finitely many residue pieces, so it fails, unless the pieces are *size-dependent* (depth k growing with log n).
- A size-dependent V is just the Terras stopping-time sieve in disguise. The unresolved classes at depth k grow like 2^{0.95k}, so the sieve never closes.
- ML therefore helps only if it finds a *non-residue* feature, such as the Bernstein–Lagarias conjugacy Φ, digit statistics of n in base 3, or mixed archimedean/2-adic quantities.

**Cheap test.** Train predictors of σ(n) − c·log n on (n mod 2^k, n mod 3^l, leading digits). If base-3 or leading-digit features give no lift over the low binary bits, the ML route has nothing new to find.

**Rating:** plausibility 1, novelty 2. Its real use is as a **lemma generator** for baby conjectures.

## 7. Large-scale Lean proof search as infrastructure, not oracle
**Idea.** Use Lean 4 (or Coq/Isabelle) plus AI provers to formalise every *certificate* family: KL LP certificates (kollatz [pre]), Hercher's cycle bounds, Barina-style verification, YAH SAT proofs. Also add a **barrier-aware harness**: state each lemma over a typeclass "Collatz-like structure" (parameters a, b, the ring, the order). Any AI-produced lemma chain that would imply Collatz is then automatically instantiated at 5n+1, 3n−1, ℤ, ℤ₂, and must fail in at least one of them.

**Closest work.** bbchallenge's Coq-verified BB(5) (arXiv 2509.12337) [pre] shows how to organise many deciders into one verified result. The Mazur/ProofAtlas Lean density-one work [pre] and Chang arXiv 2603.11066 [pre] are AI-assisted and unreviewed.

**Key lemma.** None. This is plumbing. It guards against the flood of wrong "proofs" (cf. Opfer 2011, now withdrawn).

**Barriers.** It enforces B1 and B2 mechanically.

**Cheap test.** Formalise the −1/−5/−17 cycles and the 5n+1 cycles (13, 17) as Lean `example`s. Then feed a known-wrong online proof through the harness and see which instance fails.

**Rating:** plausibility (to prove Collatz) 1, (as a tool) 5. Novelty 3.

## 8. Busy-Beaver cryptids: what bbchallenge teaches
**Lessons.**
- (i) bbchallenge certifies *non-halting* with closed regular languages (FAR), and with weighted automata for irregular machines (MITMWFAR). That is co-invariants, i.e. the divergence side. Collatz needs the opposite certificate, "every configuration halts", and bbchallenge only ever proves that by simulating each machine. No BB technique certifies universal halting of an infinite family.
- (ii) Antihydra iterates f(n) = ⌊3n/2⌋ + 2 with a counter c (c += 2 on even, c −= 1 on odd). It halts iff c reaches −1. Odlyzko–Wilf put its parities in the setting of Mahler's 3/2 problem. The heuristic non-halting probability at the current simulation depth is about 10^{-2.9·10^{10}}, yet there is no proof (wiki.bbchallenge.org/wiki/Antihydra [pre]).

So the analogue of Collatz in the cryptid world is "one specific orbit of ⌊3n/2⌋ is equidistributed enough". That is the single-orbit, Mahler/Erdős type of problem (B5 in its purest form).

**Method.** Build a *reduction ladder*: prove implications among Collatz, YAH 4.11–4.14, Mahler M(n) = ⌈3n/2⌉ hitting 3 mod 4, and Antihydra. Each would then be a benchmark, and progress on the easiest rung would be measurable.

**Barriers.** Each rung is B5-hard; the ladder only helps to calibrate.

**Cheap test.** Check whether Antihydra's parity sequence is the parity sequence of a T-orbit of some 2-adic integer (via Φ). If it is a *rational* 2-adic point, there might be a direct reduction.

**Rating:** plausibility 1, novelty 3.

## 9. Incompressibility: a divergent orbit is a sequence of absurdly simple huge numbers (unconventional)
**Idea.** If n diverges, then n_t = T^t(n) has log n_t ≈ c·t, but K(n_t) ≤ K(n) + O(log t). So n_t is an exponentially large number of logarithmic complexity, and its low bits must keep giving an odd-step frequency ≥ log 2/log 3 forever. The hoped-for lemma is: "numbers of complexity O(log log x) cannot keep prescribed base-2 digit statistics along the ×3/2 dynamics". This is the Erdős ternary-digits-of-2ⁿ shape (Lagarias 2009 [ref, via approaches.md]).

**Barriers.**
- *B1:* fails as stated. The rational 2-adic cycles are also K-simple, and they keep statistics forever. The argument has to use the *archimedean* size of n_t, e.g. through time-bounded complexity Kt or logical depth: a divergent orbit would make n_t deep yet shallow.
- *B5:* it targets single orbits, which is good in principle, but every known incompressibility proof is an averaging (counting) argument. So it collapses to almost-all.

**Cheap test.** Look for a *counting* version that is still useful: bound the number of integers below x with K ≤ log log x whose orbit climbs for t steps. If even the heuristic count stays ≫ 1, the method gives nothing.

**Rating:** plausibility 1, novelty 3.

## 10. Proof by self-reduction / renormalisation descent (unconventional)
**Idea.** Find a map R from non-convergent integers to strictly smaller non-convergent integers; minimality then gives a contradiction. The source is a renormalisation. The baby problem already has one: the first-return map G of T on 8m+1 satisfies G(8m+1) = 8H(m) + 1 (baby_collatz.md). Generalise: look for residue classes r mod 2^k such that the first-return map of T to the class, or the induced map on its "digits above k", is affine-conjugate to T itself or to a map known to be dominated by T. Then a non-convergent orbit that visits the class infinitely often would yield a non-convergent orbit of the conjugated map, at a smaller starting value.

**Key lemma.** (a) A self-similar class exists. (b) Every non-convergent orbit visits such a class infinitely often.

**Barriers.**
- (b) is an "all orbits" statement, so it is B5-hard unless it follows from a finite-state fact. The h⁺ analysis of approaches.md says which classes are unavoidable: classes 2, 3, 4 and 6 mod 8 are proved unavoidable.
- *B2:* the conjugacy must break for 5n+1.

**Cheap test.** Enumerate classes up to k ≤ 20 and compute first-return maps n ↦ (3^a n + b)/2^k on each class. Test them for affine conjugacy to T, T², … or to the YAH H map. The likely outcome is "none, because 3^a/2^k never equals 3/2 after rescaling". That would kill the idea in an afternoon, or reveal a hidden self-similarity.

**Rating:** plausibility 1, novelty 4.

---

## Summary table
| # | Method | Plaus. | Novelty | Main killer |
|---|---|---|---|---|
| 1 | Richer matrix/ordinal interpretations, Berstel barrier | 2 | 2 (4 for the barrier theorem) | rational-series rigidity; Hankel rank of σ is exponential |
| 2 | Barriers-as-models harness | 3 (tool) | 4 | — (it is the filter) |
| 3 | Proof strength, Π⁰₁ strengthening | 2 | 3 | B3, B5 |
| 4 | Decidable-theory frontier (ℤ/mℤ decidable, (ℕ,+,2^ℕ,3^ℕ) undecidable) | 1 (4 baby) | 4 | B1 / B3 exactly |
| 5 | Proof mining of Tao / KL | 2 (step) | 2 | B5 |
| 6 | ML rankings + verification | 1 | 2 | B4 |
| 7 | Lean barrier-aware harness | 5 (tool) | 3 | — |
| 8 | Cryptid reduction ladder | 1 | 3 | B5 |
| 9 | Incompressibility / depth | 1 | 3 | B1, averaging |
| 10 | Renormalisation descent | 1 | 4 | B5 |

**Top picks.** (1) A **Berstel-type non-existence theorem**, or a matrix proof, for the mixed-radix SRS on YAH 4.14 (method 1); YAH explicitly ask for this. (2) The **barriers-as-models harness** (methods 2 and 7) as shared project infrastructure; the IOpen/Shepherdson computation is a cheap genuine result.

## Sources opened
- YAH arXiv 2105.14697v3, full text (pp. 13–15, 30, 38–39)
- Hieronymi–Schulz https://ar5iv.labs.arxiv.org/html/2110.11858
- Derakhshan–Macintyre, Forum Math. Sigma 2023 (Cambridge PDF); arXiv 1603.09698
- Winkler–Zankl–Middeldorp https://drops.dagstuhl.de/entities/document/10.4230/LIPIcs.RTA.2013.335
- Giacobbe et al. https://arxiv.org/abs/2102.03824 (search result)
- Conway 2013 Monthly (search result)
- Feinstein https://arxiv.org/abs/math/0312309
- bbchallenge Antihydra and MITMWFAR wiki pages
- Kohlenbach (Springer record)
- Shallit (CUP record)
