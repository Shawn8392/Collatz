# Round 5 brief: widen and deepen the search for full-conjecture methods (28 Dec 2026)

**Goal.** Find solution METHODOLOGIES for the full conjecture (no nontrivial cycles AND no divergent orbits) that the
project has NOT already covered. Methods only: do not try to prove Collatz, and never claim a proof. Judge each method
honestly and run a cheap, calibrated kill test on the best ones.

## Already covered (do not repeat; a revisit must bring a genuinely new angle and say what is new)
Skim the headings of these files before you start (all under /mnt/project-files/collatz/methods/):
- SYNTHESIS.md and the five family files analogues.md, arithmetic.md, dynamics.md, logic.md, wildcards.md
  (about 50 methods: polynomial/q-analogues, other rings, Farkas, semigroups, stochastic models, Wirsching, CA and
  base-6 conserved quantities, automaticity/Christol, solenoid/adelic, Baker–Yu, subspace/S-units/abc, two-base digit
  rigidity, sum-product mod 2^k−3^m, sieves, Szegő/Pólya–Carlson/Berg–Meinardus, Borel–Dwork two-place series, S-adic
  product formula, Tao upgrades and zero-one laws, large deviations/Mahler shrinking targets, measure rigidity, transfer
  operators/zeta, Chowla for Collatz, invariant measures on Z2×R, non-finite-state Lyapunov functions, renormalisation,
  random-dynamics coupling, richer termination interpretations, barriers as models, provability strength/Goodstein,
  decidable theories, proof mining, ML ranking, Lean proof search, Busy-Beaver cryptids, incompressibility,
  self-reduction, past-determines-present, fractal-window counting (Maynard), holomorphic dynamics, carry deformation,
  invariant means/Stone–Čech/convex duality, minimal criminal + Kolmogorov, graph-connectivity reformulations
  (C*-algebras, homology), and the "killed in the brainstorm" list in wildcards.md §10).
- deep/DEEP_DIVE.md (entropy frontier h+, weighted-automata ranking, Dubickas complexity theorem and extensions).
- ai/AI_METHODS.md, ai/AI_ROUND.md, ai/wild.md, ai/mine.md (FunSearch/AlphaEvolve certificate search, PatternBoost
  extremal search, SAT/matrix interpretations, LLM+Lean, literature mining, ML intuition, ×2×3 entropy rigidity
  incl. Rudolph/Host/Hochman–Shmerkin/Shmerkin–Wu, Tao-style entropy decrement, base-3 history split, barrier tester).
- ai/leads/ (Baker bounds in certificate search, the constant offset, the 9/8 window family) and note/note.md
  (four small results, incl. the splicing barrier R2 and the Thue–Morse reformulation Q(ρ_K) ⟺ A_K).
- **round4/** (28 more methods; read round4/INDEX.md and the verdict tables of scout.md, transfer.md, wild.md):
  Vasilyev up-down maps, threshold-form counting (U′)+(D′), Siegel (p,q)-adic Tauberian, Büchi undefinability,
  single-orbit arithmetic, periodicity conjecture, ergodic optimisation; Hochman/Varjú entropy growth on Tao's measure,
  Bourgain–Gamburd/BGK, Koukoulopoulos–Maynard, Kelley–Meka, Wang–Zahl, Green–Tao transference, Pila–Wilkie /
  Cluckers–Comte–Loeser, Mahler's method, polynomial method; transition invariants / size-change / cyclic proofs,
  Büchi–Presburger with V2,V3, tropical, perfectoid tilting, integrable systems, optimal transport, Brauer–Manin,
  ends/Busemann, Wang tiles, abelian networks/sandpiles, constrained JSR, T-functions.

## Barrier checklist every method must face
- **B1 Measure/density.** Statements true for almost all 2-adic integers also hold for odd-denominator rationals, which
  have other cycles (−1, −5, −17). A proof must use positivity or size of integers. Run the negative-side control: the
  same machine on negative integers must find −1, −5, −17.
- **B2 Generalisation.** The method must fail for 5n+1 and for 3n−1, and must not apply to Conway-type maps in general
  (undecidable; Kurtz–Simon Π⁰₂-complete).
- **B3 Cycles** need transcendence-type input (separation of 2^a and 3^b). Divergence needs something else.
- **B4 Finite-state rankings** cannot exist (h+ = 0.95 bits/step for full Collatz).
- **B5 Almost all → all.** One exceptional orbit has density zero.
- **Entropy frontier.** Every proved pointwise theorem in this family that we know has a zero-entropy bad set. Does the
  method say anything about a statement with h+ > 0? Calibrate: it must handle a zero-entropy control and should be
  tested on the smallest positive-entropy targets.
- **Splicing barrier (note R2).** No certificate from bit length, top bits, residues, finitely many 2- and 3-adic
  valuations and bounded lookahead exists when h+ > 0.
- **B6, bottom-scale obstruction (round 4).** A density method at a fixed threshold gives at best exponent 1 unless it
  knows that no bad orbit has its minimum near the threshold. Mixing, however strong, cannot supply that.
- **Reflexive splicing (round 4).** On every target whose bad graph has a MIXED component (an expanding and a
  contracting cycle), there are integers u and admissible segments with all bounded features equal at both ends, so no
  disjunctive certificate (transition invariants, size-change, cyclic proofs) over R2-type features exists. Only the
  ALL-EXPANDING family A_K escapes.
- **B1 binds cycles, not divergence (round 4).** Positivity-blind methods are still allowed for the divergence half.
- **Two universal kill tests.** Run the method on 3n−1 or the negative side; ask whether it can see a single orbit.
- **Counting wall.** Collatz ⟺ for infinitely many x, fewer than x^0.84 of the n ≤ x never drop below 2^71
  (Krasikov–Lagarias + Barina; Mazur 2026 raises 0.84 to 0.9, unrefereed). A density method must reach a power
  saving that strong; Tao's theorem gives only o(x) in log density.

## Calibration targets
- Zero-entropy controls (true, provable): P({1,7,9}) and P({1,7,11}) mod 16 ("every T-orbit reaches 1 or visits the set").
- Smallest positive-entropy targets (all implied by Collatz, all open). The gate problem is A_3:
  - A_3: no positive integer has its T-parity word in {β(T_3), β(T̄_3)}^N with β: 0→110, 1→101 and T_3 = 01101001,
    T̄_3 = 10010110 (24-letter blocks), h+ = 1/24. Equivalently no odd N has an infinite orbit under
    N ↦ (9^8 N ∓ 41905)/8^8. A_K: blocks of length 3·2^K, h+ = 1/(3·2^K).
  - Test problem (a): every 3n+1 orbit hits 4, 7 or 13 mod 16 (h+ 0.144). Toy: P({1,7,13}) mod 16 (h+ 0.157).
  - Test problem (b): no T-parity word in {101,100}^N (h+ 0.164).
- Negative controls: 5n+1 (cycles 13, 17; divergent-looking orbits), 3n−1 (three cycles), the negative side of 3n+1.

## For each method
1. Idea in 3–6 sentences.
2. Closest existing work, with real citations you opened (author, venue, year, arXiv id or URL). Never invent one.
3. What it would need to prove (the key lemma), and what theorem it would give if it worked.
4. Which barriers it passes or fails, and why (B1–B5, frontier, R2, counting wall).
5. A first cheap test (laptop scale, minutes). For your best 1–3 methods, RUN it, with a calibration that must
   succeed (a control) and one that must fail (5n+1, 3n−1, or the negative side), and report the numbers.
6. Verdict: ALIVE / PARTIAL / REFORMULATION / DEAD / TOOL, plus plausibility 1–5 and novelty 1–5.

Tags: [proved] [checked] [ref] refereed, [pre] preprint/unrefereed, [mem] from memory, not re-checked.
Prefer refereed and authoritative sources. Many online "proofs" are wrong: say so when you meet one.

## Rules
- /mnt/project-files is a network mount: use trailing slashes on its directory paths, never search the whole folder,
  re-read a file about 10 s after writing it, and write only your own files (round5/<team>.md and round5/<team>/).
- Keep each command under 9 minutes. Keep scratch work in /tmp; copy scripts you cite into round4/<team>/.
- Write your report early and update it as you go (a cut-off can stop you at any time).
- Post nothing outside the project folder; contact no one; create no accounts; send no personal data anywhere.
- Report: Markdown, at most ~3,500 words, with a verdict table at the top. Write it within your first 15 minutes and
  keep updating it: usage cut-offs have stopped agents mid-run before.
- WebFetch reads long pages in parts: pass its `offset` parameter to continue past the first 100,000 characters.
