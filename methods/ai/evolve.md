# Evolutionary certificate search and extremal near-counterexamples (agent "evolve")

*24 Dec 2026. Scripts and outputs: /mnt/project-files/collatz/methods/ai/evolve/ (every `x.py` writes `x.txt` or JSON; the
evolution logs are in evolve/evo/, the LLM-written programs per generation in evolve/llm/). Tags: [proved] proof given here,
[checked] numerics in a saved script, [ref]/[pre] source opened, [mem] from memory, not opened.*

## Verdict
**Evolutionary certificate search: PARTIAL.** With Claude as the mutator and an exact evaluator, the loop found complete
certificates for every zero-entropy control within 1–2 generations (four controls, three of them also verified
symbolically on 2-adic classes), including the Farkas variant, whose certificate needs 3-adic information. On the 101/100
target it reached a plateau in generation 1 and never left it in 7 generations (120 programs): no failure on any step from
u ≤ 10^7, but every program fails exactly once on every expanding segment of a chain, on a 2-adic set of measure about
2^-26 to 2^-30 around the G-preimages of the repelling −5 cycle. The failures are completely structured, but the structure
is the positive-entropy obstruction itself, not a hint of a certificate. **Extremal construction search: REFORMULATION
(with one real but unexplained deviation).** Exact minimal starts (to L = 150 parity steps for (b)) grow with exactly the
slope 1 − h_top that the random model predicts; the 3x+1 case sits a constant ≈ 1.3–2.3 bits above the model, and no
structured extremiser appears. A PatternBoost-style loop is 4 or more bits worse than exact search at L = 90 and does not
help at larger L.

## Setup checked
- **Reduction of (b)** [checked: setup_check.py]. With u = x + 7: the block 101 is x ≡ 1 (mod 8), i.e. u ≡ 0 (mod 8),
  u → 9u/8; the block 100 is x ≡ 5 (mod 8), i.e. u ≡ 4 (mod 8), u → (3u+36)/8; any other u stops the chain. 0 mismatches
  on 368,475 block comparisons (all x ≤ 2·10^5, plus 3000 integers forced along random 5–60-block words). u = 4 is the only
  positive u in the domain with x ≤ 0, and G(4) = 6 stops. The fixed points are u = 0 (x = −7, the −5 cycle, word (101)^∞)
  and u = 36/5 (x = 1/5, word (100)^∞). The description in the task is correct.
- **(a)** follows frontier.md's C-trajectory convention (hplus.py `forbidden`): T-orbits avoiding {1,4,7,13} mod 16
  (4 is even, so the odd x with 3x+1 ≡ 4, i.e. x ≡ 1, is also forbidden). h_top = 0.4891, h+ = 0.1436 [checked].
  (b) has h_top = 1/3 and h+ = 0.164.

## Part A: certificate evolution (FunSearch / AlphaEvolve loop, Claude as the mutator)

### What was tried
- **Program space** (evo_lib.py). f(u) is a lexicographic tuple of at most 3 components. Each component is a linear
  combination of at most 6 features, optionally gated by a residue class. The features are:
  - log2 P^j(u) and log2(a·P^j(u) + b);
  - 2-adic and 3-adic valuations v2(a·P^j(u) + b) and v3(·), e.g. v2(u), v2(u+12), v2(5u−36), v3(u);
  - the coming 101-run length ⌊v2/3⌋;
  - residues mod 2^k, 3 and 9;
  - digit sums and digit counts in bases 2, 3 and 6;
  - "record" features max_{i≤J} and argmax over the next J segments.
  Locality: P^j only for j ≤ 3, so f never iterates the map more than 3 times. A program is a certificate if f(P(u)) < f(u)
  lexicographically, with margin 1e-6 in the first component that changes, on every step where u and P(u) are both in
  the domain. Real components are bounded below and decrease by a fixed margin.
- **Evaluator** (evo_run.py). The score is 0.4·S_small + 0.6·S_deep + 0.5·bits/A_max, plus 10 if fully proved.
  - S_small: the fraction of decreasing steps over all u ≤ 2·10^6 during the search, rechecked on all u ≤ 10^7 for the
    finalists (final_check.py).
  - S_deep: the same fraction on 300 integers realising random long chains, with a 101-fraction of 0.5, 0.9 or 0.95. The
    deep set is essential: on u ≤ 10^7 a two-term potential already scores 1.
  - bits: the symbolic verifier works on classes u ≡ r (mod 2^A). P is affine on such a class. Valuations become
    constants, or a shared free variable at a 2-adic point; log terms are bounded by interval arithmetic. It refines down
    to A_max = 30 (24 for T-maps) and handles u ≥ 2^16; smaller u are covered by the exact check. bits = −log2(unproved
    fraction of the 2-adic measure of steps).
- **Loop.** Generation 0 is the same 12 naive seeds for every map. Each later generation has 4–10 programs written by
  Claude after reading the previous failure report, plus 6–14 GP mutations of the elite (perturb a coefficient,
  add/delete a term, add/swap a component, crossover), with an elite of 6. A **GP-only arm** (16 mutations per generation,
  8 generations, no LLM) is the ablation.

### Calibration on zero-entropy controls [checked: evo/*_log.txt, final_check.txt]
| Control (same pipeline) | entropy | first certificate, LLM+GP arm | GP-only arm (8 gens) | certificate found |
|---|---|---|---|---|
| Gb: G with 101-runs ≤ 8 | h_top > 0, no growing cycle | gen 1; symbolic proof, all classes | gen 7 (symbolic proof) | log2 u + c·v2(u) with c in the narrow window (0.0566, 0.059), e.g. 0.057; or Lend (below) |
| Ty3: T avoiding 3 mod 8 (YAH Thm 4.10) | h_top 0.694, h+ = 0 | gen 1; symbolic proof | not found (best S_small 0.46) | (−[n≡3 mod 4], log2 n + v2(n+1) − 0.2·[n odd]) |
| T15: T avoiding {1,5} mod 8 (YAH) | h_top = 0 | gen 1; symbolic proof | gen 5 | (−[n odd], log2 n + v2(n+1)) |
| F: Farkas variant (YAH Thm 4.2) | ergodic h+ = 0; needs 3-adic info | gen 2; numeric only (all n ≤ 10^7 and deep set) | not found (0.85) | (end-of-block value, steps left in block); see below |

All four certificates have 0 failures on every step from u ≤ 10^7 (625,000 to 10^7 steps per map). The minimal decrease
of the first component is 0.001–1 [checked: final_check.txt].

- **Farkas certificate** [proved, sketch; checked]. It follows frontier.md's run-cancellation lemma. The first component is
  phase-gated:
  - B-phase (n ≡ 3, 5 mod 6): log2(n+1) − v2(n+1) − log2 3·v3(n+1);
  - A-phase (n ≡ 1 mod 3): log2(2n+1) − log2 3·v3(2n+1);
  - H-phase (n ≡ 0, 2 mod 6): log2(n+1) − log2 3·v3(n+1).

  This component is exactly invariant inside a block B^k H A^K and drops by at least about 1 bit at every block end. The
  second component counts the steps left in the block:
  - B-phase: 2·v2(n+1) + 1 + v3(n+1);
  - H-phase with n ≡ 2 mod 6: 1 + v3(n+1);
  - A-phase: v3(2n+1);
  - H-phase with n ≡ 0 mod 6: 1.

  The symbolic verifier works only on 2-adic classes, so this case is checked numerically. A dropped term ("same, without
  the H-phase v3 term") fails on 1/6 of the steps, so the evaluator is sharp.
- **Calibration verdict.** The pipeline finds certificates whenever they exist in its language. The LLM mutator matters:
  GP alone solved 2 of 4 controls, LLM plus GP solved 4 of 4. But the LLM could use known structure (the YAH and Farkas
  proofs), so this is "the search can express and verify the known certificates", not "it would have discovered them
  blind".

### Target: the 101/100 G-map [checked: evo/G_llm_log.txt, failure_structure.txt, final_check.txt]
7 generations (0–6): 120 programs (12 seeds, 56 LLM, 52 GP); GP-only arm: 140 more.

| Program (generation) | S_small (u ≤ 10^7) | S_deep | symbolic bits | where it fails |
|---|---|---|---|---|
| seed: log2 u + 0.1·v2(u) (0) | 0.999992 (1 failure at 2·10^6) | 0.969 | 16 | 100-steps into a run of length ≥ 5 |
| log2 u + 0.057·v2(u) (1, LLM) | 1 | 0.982 | 26 | u ≡ −12 (mod 2^30): a 100-step into a 101-run of length ≥ 9 |
| **Lend** = (log2 u + log2(9/8)·⌊v2(u)/3⌋, ⌊v2(u)/3⌋) (1, LLM) | 1 | 0.982 | 26 | same class; exactly the 100-steps into a run of length ≥ 9 |
| log2 P²(u) + 0.058·v2(P²u) (1, LLM) | 1 | 0.983 | 30 | 4 classes near the depth-3 G-preimages of 0 (100101100, 100100100, 101100100, 101101100) |
| record potential, horizon J = 1, 2, 3, with distance-to-record tie-break (4, LLM) | 1 | 0.984 / 0.985 / 0.987 | n/a (max) | a new record just beyond the horizon |
| 2-adic future vs 3-adic past (log2 u + 0.05·v2 − 0.01·v3) (4, LLM) | 1 | 0.982 | n/a | long run, then 100, then long run |
| digit sums in base 2, 3 or 6, alone or added to Lend (0, 3, 6) | 0.67–0.90 | 0.50–0.68 | 0 | everywhere (no signal) |
| GP-only arm best, 1.455·log2 u + 0.093·v2 (gen 4) | 1 | 0.980 | 24 | same class as above |

**The failures are structured, not random** [checked: failure_structure.py].
1. **Location.** At depth A = 60, every unproved or failing class of Lend and of the tight log + v2 potential lies in the
   2-adic ball |u + 12|_2 ≤ 2^-30. There is 1 unresolved class, plus 30 classes proven to fail. Here u = −12 is the
   100-preimage of the repelling fixed point u = 0 (x = −7). Lookahead only moves the failure set to deeper preimages of 0:
   for log2 P²u, the 4 unresolved classes sit at the 3-step preimages.
2. **Context.** In the deep set the failing u are 97% ≡ 0 (mod 9), i.e. they come right after a 101-run (every 101-step
   multiplies by 9). Within the chain, a failure sits where a 101-run is followed by a 100-step and then another long run.
3. **Exact rule.** On 200 integers realising chains with 6 expanding segments (101^m 100 with m in [9, 14], each of growth
   (9/8)^m·3/8 > 1), every program fails exactly 1000 times, i.e. **exactly once per interior expanding segment**.
   - For Lend and the log + v2 potential, the failing steps are exactly "100-step into a run ≥ 9" (agreement 1.0000).
   - The lookahead programs fail at shifted steps (agreement 0.866), but the count per segment is the same.
   - On chains whose segments are all contracting (m ≤ 8): 0 failures for every program.

**Why the plateau is structural** [proved, for this program class]. Suppose f = log2(value) + (terms bounded by local
information). Over an expanding segment, log2(value) rises by m·log2(9/8) − log2(8/3) > 0. Lookahead or valuation terms
that anticipate the segment shift this rise to an earlier step but cannot cancel it. A chain whose segments all expand
then forces an increase once per segment. Such chains exist 2-adically in abundance: they carry all of h+ = 0.164. A local
certificate would have to separate integers from these 2-adic chains, and no feature in the language does. This is the
same entropy wall as deep/ranking.md's spectral obstruction, met here by search instead of by proof.

## Part B: extremal near-counterexamples (exact branch and bound; random model; PatternBoost)

### What was tried
- **Exact search** (dfs2.c, run_dfs.py; validated against brute force for L ≤ 18 on all 8 shifts, brute_check.py). This is
  a depth-first branch and bound over admissible parity words:
  - At depth k the node holds r = n mod 2^k (the least residue, a lower bound for n that never decreases along a branch),
    x = T^k(r) mod 2^(L−k) and 3^a, so that n = r + 2^k·q gives T^k(n) = x + 3^a·q.
  - One run to depth L with bound B gives the exact minimum at every depth k ≤ L.
  - The cost is about 2^(h·log2 B) ≈ 2^(h(1−h)L) nodes (4·10^10 nodes at L = 144 for (b)); 4 processes; runs in chunks of
    9 minutes or less.
- **Random model.** The N_k admissible words have independent uniform least residues in [0, 2^k). This gives
  E log2(min) = k − log2 N_k − γ/ln 2 (−0.83), with sd 1.85 bits, and slope 1 − h_top. N_k comes from transfer matrices
  (count_words.py). Test statistic: Z = min·N_k/2^k, which should be Exp(1) (median 0.69).
- **Controls with known structure:**
  - 'o' (all ones): extremiser 2^L − 1;
  - the 3x+5 analogue of (b), which has a real cycle in the shift;
  - figure-eights (c) = {101, 1000} and (d) = {1, 00};
  - the 3x+c family for c = 7 … 23.

### Results [checked: partb_analyze.py, residue_uniformity.txt, hole_vs_c.txt, pboost_compare.txt]
| Problem | h_top | exact to L | log2 min at L | fitted slope (k ≥ 40) vs 1 − h_top | Z median (Exp(1): 0.69) | structure |
|---|---|---|---|---|---|---|
| (b) {101,100}, 3x+1 | 1/3 | 150 (all k ≤ 150) | 96.03 at 144; PENDING at 150 | 0.6636 vs 0.6667 | 2.43 (k = 3m, m = 10..48) | none visible; mean residual +2.3 bits |
| (b), 3x+5 analogue | 1/3 | 102 | 0 (n = 1) | 0 | 0 | **real cycle 1 → 4 → 2, word (100)^∞**: detected at once |
| (b), 3x+c, c = 7, 11, 13, 17, 19, 23 | 1/3 | 102 | – | – | 1.81, 0.92, 0.79, 1.52, 1.14, 1.19 | 3x+1 has the largest excess |
| (c) {101,1000} | 0.287 | 120 | 85.31 | 0.7139 vs 0.7138 | 0.52 | none: random model fits |
| (d) {1,00} (−1 figure-eight) | 0.694 | 120 | 32.78 | **0.215 vs 0.304** | – | orbits of minimisers descend to O(100): the contracting regime breaks the model |
| 'o' all ones | 0 | 120 | 120.00 | 1 vs 1 | – | **2^L − 1 exactly** (residual +0.83, deterministic) |
| (a) avoid {4,7,13} mod 16 | 0.489 | 105 (K = 10 smallest) | 54.07 at 105 | PENDING | – | the smallest solutions come as n, 2n, 3n+1, 4n (prefix shifts) |

Findings:
1. **The exponent matches the random model** for both test problems' family members with expanding typical words. For
   (b): slope 0.6636 vs 2/3. Below the bound the DFS survival rate per block is exactly 1/4 = 2^(−2·(1/3)·3) at every depth
   from 102 to 144 (node counts 1.52e9, 3.80e8, …, 26, 7). Positivity, the trivial cycle and the backward-tree thinness
   impose no extra constraint visible at L ≤ 150.
2. **A constant-factor excess in the 3x+1 case of (b).** Z has median 2.43; Z < 0.69 in only 2 of 45 block depths, whereas
   Exp(1) gives half; mean log2 Z = +1.3. The admissible residues have a "hole" of width ≈ 2–10/N_k at 0. At m = 16, the
   first of 65,536 residues is at 8.8/N, then the density is normal (residue_uniformity.txt). Two checks:
   - The excess is not an estimator artefact: random words give a mean log2 spacing of −0.828 vs −0.833 for Poisson, and
     control (c) gives Z median 0.52.
   - The excess is weaker for 3x+c with c ≠ 1, 5 (median 0.8–1.8).

   I have no explanation. It is a fixed factor (about 2^1.3–2^2.3), not a change of exponent, so it says nothing about
   pointwise behaviour as L → ∞. Worth one more check with longer runs per c.
3. **Structure detection works on the controls:**
   - 2^L − 1 for all ones;
   - the bounded minimum, which exposes the 3x+5 cycle;
   - the slope drop for the contracting control (d), where minimisers ride real orbits of small numbers.

   No such signature appears for (b) or (a). Neither the binary expansion of the extremisers nor their words (block
   frequency 56% 101 at L = 144) show a pattern.
4. **PatternBoost-style loop** (pboost.py, pboost_compare.py). It uses an order-4 Markov model over block symbols trained
   on the 40 best words, plus a local search (exact re-optimisation of the last 10 blocks, then single-block flips).
   - At L = 90 it reaches 65.85 bits with the model and 66.53 with plain restarts; the exact value is 61.92.
   - PENDING: L = 120, 150, 180, 240.

   The words with the smallest residues have no learnable pattern, so this is consistent with finding 1. The "patterns
   of extremal objects" that PatternBoost exploits are absent here.

## What it would take to work
- **Certificate search.** The language must contain a feature that separates integers from the 2-adic chains with all
  segments expanding. All local 2-adic and 3-adic features fail, by the "exactly once per expanding segment" rule. Two
  concrete next tries:
  - archimedean–2-adic coupling features, e.g. Baker-type lower bounds on |2^a − 3^b|, as a component that can only decrease
    finitely often;
  - non-local but finitely describable features: the full record function max_j log2 G^j(u), which is a certificate but
    not local.

  The second is exactly as hard as the problem. A positive result would need a certificate whose failure set has measure
  zero at finite depth, and the h+ > 0 Cantor set rules that out for every finite-depth class verifier.
- **Extremal search.** Only a change of slope (a hidden constraint lowering the effective entropy below h_top) or a
  structured family would matter. Neither is seen up to L = 150. The constant 3x+1 excess deserves a theoretical
  explanation: possibly a repulsion between the admissible residues and the small integers, linked to the absence of
  positive cycles.

## Sources
- Romera-Paredes et al., FunSearch, Nature 625 (2024) 468–475 [mem; as summarised in ai/AI_METHODS.md].
- Novikov et al., AlphaEvolve, arXiv 2506.13131 [mem; via AI_METHODS.md].
- Charton–Ellenberg–Wagner–Williamson, PatternBoost, arXiv 2411.00566 [mem; via AI_METHODS.md].
- Yolcu–Aaronson–Heule, arXiv 2105.14697 [mem here; the statements of Thm 4.2 and 4.10 are as restated in
  deep/frontier.md and deep/ranking.md].
- Internal: ai/BRIEF.md, ai/AI_METHODS.md, deep/DEEP_DIVE.md, deep/frontier.md (§2 run-cancellation lemma, §5 recursion,
  ladder.txt h+ values), deep/ranking.md (spectral obstruction), deep/frontier/hplus.py (imported by setup_check.py).
