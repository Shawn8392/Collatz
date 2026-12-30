# Lead "ninebyeight": the 9/8 family (El Jaouhari's Z-numbers for 9/8, and test problem (b))

*Agent "ninebyeight", 24 Dec 2026. Methods only; nothing here proves Collatz or Question A. Scripts and outputs are in
leads/ninebyeight/; each `x.py` writes `x.txt`.*

## Verdict
**REFORMULATION.** El Jaouhari's Question A is exactly the aligned-block statement P({101,110}) of our family. At his window
σ = 1/9 the real place imposes no constraint: every sign sequence is realized, so the real-side set is the full 2-shift
(1 bit per 9/8-step = 1/3 bit per T-step = h+). Real-side methods (FLP, Dubickas) therefore have nothing to work on. Test
problem (b) has no window form of this kind; its only real-side constraint is growth (h+ = 0.164). On the one-parameter
family "‖ζ(9/8)^n‖ ≤ σ" (Collatz-implied for every σ ≤ 1/9), the proved range ends exactly where the real-side entropy
becomes positive, at σ = c* = 0.0624692536 (our 3/2 control reproduces Dubickas's 0.238117). This is a clean
confirmation of the frontier hypothesis on a Collatz-implied family. It gives no route past the frontier.

## What was tried
1. Read rStation 368 (v2) in six WebFetch passes (the tool paraphrases; every formula used here was re-derived), plus its
   review. Opened Lu–Zheng (arXiv 2603.16794) for the exact FLP and Dubickas 1/p statements. FLP's own PDF (impan/matwbn)
   could not be fetched.
2. Task 1: `family.py` computes h_top and h+ for all 15 languages S ⊆ {100,101,110,111} in two ways: closed form, and
   wild/barrier.py's maxent on the block graph. `recursions.py` checks the exponential-recursion forms, El Jaouhari's
   conjugacy, and the involution.
3. Task 2: `realside.py`, `run98.py` and `overlap.py` give exact rational DP counts of the words realized by the real-only
   system, for 9/8 and for the 3/2 control. `cascade_words.py` shows which words survive below the threshold.
4. Task 3: elementary analysis of the real tail in (b) (proof below).
5. Task 4: `dfs3.c` is evolve's dfs2.c plus the languages q = {101,110}, r = {100,110} and u = {100,101,110}. It matches
   brute force for L ≤ 16 on q, r, u and b (brute.py; outputs side by side in brute.txt). It gives exact minimal
   starts:
   - Q to 46 blocks (2.9·10^10 nodes, 149 s);
   - R = {100,110} to 44 blocks;
   - (b) taken from evolve/b144.json.

   `records.py` compares them, and `check_record.py` checks El Jaouhari's L = 54 record.

## Results

### Table 1. The aligned 3-block family (family.txt) [checked]
Block ↔ odd residue mod 8 at block starts: 101 ↔ 1 (x → (9x+7)/8, fixed point −7), 110 ↔ 3 ((9x+5)/8, fixed point −5),
100 ↔ 5 ((3x+1)/8, fixed point 1/5), 111 ↔ 7 ((27x+19)/8, fixed point −1). P(S): no positive integer keeps T^{3i}(x) in
R(S) mod 8 for all i. All P(S) are implied by Collatz. Entropies are in bits per T-step. The closed form and barrier.py
agree to 4 decimals.

| S | R mod 8 | h_top | h+ | status |
|---|---|---|---|---|
| any single block | – | 0 | 0, or none for {100} | trivial (fixed point not a positive integer) |
| {100,101} = **(b)** | 1, 5 | 1/3 | 0.1638 | open |
| {100,110} | 3, 5 | 1/3 | 0.1638 | open (same drift data as (b)) |
| {101,110} = **Question A** | 1, 3 | 1/3 | **1/3** (= h_top; every block ×9/8) | open, ⟺ El Jaouhari's Question A |
| {100,111}, {101,111}, {110,111} | | 1/3 | 1/3 | open |
| {100,101,110} | 1, 3, 5 | 0.5283 | 0.4614 | open; smallest common generalization of (b) and Q |
| other triples | | 0.5283 | 0.5283 | open |
| all four | odd | 2/3 | 2/3 | open |

Your unchecked computation is right: h+ = h_top = 1/3 for {110,101}.

### Table 2. Real-side entropy of ‖ζ(p/q)^n‖ ≤ σ (realside.txt) [checked; exact rational DP]
Bits per factor-p/q step; one 9/8-step is one aligned block, i.e. 3 T-steps. "poly d" means the word count grows like n^d.

| σ (9/8) | real-side words | note |
|---|---|---|
| < 1/17 | 2 (constant) | trivial |
| 1/17, 0.06 | poly 1 | level 1 (alternation) |
| 9/145, 0.0622, 0.0624 | poly 2 | level 2; El Jaouhari Thm 2 starts here |
| 0.06245 / 0.06246 / 0.062468 | poly 3 / 4 / 5 | cascade levels 0.0624003, 0.0624562, … |
| 0.0624690, 0.0624692 / 0.06246925 | poly 5 / poly 6 | |
| **0.0624693** | **exponential, ≈ 0.04** | threshold between 0.06246925 and 0.0624693; referee's c* = 0.062469253571 |
| 0.06248 | ≈ 0.13 | |
| 1/16 | **0.1699 = log2(9/8)** | El Jaouhari Prop. 3's lower bound, attained |
| 0.07 | ≈ 0.83 (n = 30) | |
| **1/12 (Question B)** | **≈ 0.99** (n = 27) | all 1024 words of length 10 occur; 997,250 of 2^20 at length 20 |
| 0.1 | ≈ 1.000 | |
| **1/9 (Question A)** | **exactly 1 (full shift)** | [proved] |

**Control, 3/2** (Dubickas JNT 2006 constant 0.238117):
- poly 1 at σ = 0.2 and 0.23; poly 3 and 4 at 0.238 and 0.2381;
- exponential at 0.23812 (≈ 0.15) and 0.24 (0.35);
- log2(3/2) = 0.585 at 1/4; 0.71 at 0.26; 0.95 at 0.3; exactly 1 at 1/3.

The calibration therefore reproduces the known threshold.

### Table 3. Minimal starts (records.txt) [checked]
Z = min/2^(2k) at depth 3k (k blocks; N = 2^k words). The random model gives Z ~ Exp(1): median 0.693, mean log2 Z = −0.83.

| language | blocks k | Z median | mean log2 Z | #(Z < 0.693) |
|---|---|---|---|---|
| Q {101,110} | 10–46 | 1.13 | −0.44 | 15/37 |
| R {100,110} | 10–44 | 1.01 | −0.68 | 14/35 |
| (b) {101,100} | 10–47 | **2.62** | **+1.34** | **2/38** |

- Consecutive k share minimisers, so the effective sample size is small.
- El Jaouhari's least x with L = 54, x = 38633279397296859081032073729415, checks out: L = 54 both via φ and via the T-orbit of
  y = 2x − 5 (check_record.txt). It has Z = 0.119. His second value, 699375836273377241496660550030784, also has L = 54.
- In the minimisers' words, Q's blocks are about 50/50 between 101 and 110. In (b), 101 makes up 47–69%.

## Findings
1. **Question A is exactly P({101,110})** [checked; proof from El Jaouhari's lemmas].
   - Prop. 5: y odd ↦ x = (y+5)/2 conjugates the aligned {101,110} T-blocks to φ(x) = ⌈9x/8⌉ on D = 8Z ∪ (8Z−1).
   - His Lemma 2.2 reflection x ↦ −1−x is, in T-coordinates, y ↦ −12−y. It swaps 101 and 110 and commutes with both
     block maps (0 failures in 3000 words of both signs).
   - So negative integers add nothing: the odd y in [−11,−1] other than −5 and −7 are not in {9,11} mod 16. Hence Question A
     ⟺ no positive integer has a T-word in {101,110}^N.
   - His search already uses this symmetry.
2. **(b) and Q: no implication.**
   - The languages are not nested.
   - The natural 2-adic conjugacy between their Cantor sets (letter substitution) does not preserve Z.
   - Growth along Q is exactly (9/8)^k, while (b) grows by (9/8)^a(3/8)^b.
   - Common generalization: P({100,101,110}), with h+ = 0.461.
   - Exact forms, with u = x+7, both sharing the A-branch u ↦ 9u/8 on 8Z (the −5 cycle), checked on 2400 run pairs each:
     - (b): 2^(3m'+3)·b' = 3^(2m+1)·b + 9;
     - Q: 2^(3m'+3)·W' = 3^(2m+2)·W − 1.
3. **FLP versus the 1/9 window** [pre for the statements; proved for the rest].
   - FLP's Thm 1.4 is spread ≥ 1/p for {ξ(p/q)^n} in [0,1).
   - Dubickas's shifted version, (1.1) of Lu–Zheng (spread of {ξα^n + η} ≥ 1/p), applied with η = σ, excludes the centred
     arc only for σ < 1/(2p) = 1/18.
   - El Jaouhari's σ = 1/9 is a half-width (arc length 2/9 = 2/p). For p − q = 1 it is exactly the window at which the
     real-only system becomes the full shift.
     - Proof: with f_n = Σ s_{n+k} q^k/p^(k+1), the condition is s_n = 0 ⇒ f_{n+1} ≤ pσ and s_n = 1 ⇒ f_{n+1} ≥ 1 − pσ.
       This is vacuous iff pσ ≥ 1. For σ < 1/p the word 01^∞ is excluded.
   - So Question A is the largest window at which the problem is still the φ-problem, and the real side says nothing
     there. For 3/2 the same window is the Akiyama–Frougny–Sakarovitch case: D = Z, so every integer gives a point.
4. **The σ-family is a calibrated frontier crossing.**
   - For σ ≤ 1/9 every member is implied by Collatz.
   - Below c* the real-side words look like staircase words with periods 2^m [checked on windows only, not proved]:
     among length-24 windows, the only periods below 12 are 1, 2, 4 and 8 (cascade_words.txt). If every such word is
     eventually periodic, the integer side excludes them by El Jaouhari's eventual-periodicity lemma. This is a
     zero-entropy mechanism.
   - Above c* the entropy is positive and the problem is open.
   - El Jaouhari's Prop. 3 already says σ ≥ 1/16 is out of reach of real constraints alone. New here:
     - the exact curve;
     - positive entropy already on (c*, 1/16);
     - the full shift at 1/9;
     - Question B's ≈ 0.99 bits. Entropy gives no support for calling B "a more accessible first target".
   - The reviewer does not address entropy.
5. **(b) has no Z-number form** [proved].
   - Write u_n = Λ_n ζ − r_n, with r_n = 12·[s_n = B] + r_{n+1}/λ_n ≥ 0.
   - r_n ≥ 12 at every B-step, and B-runs make it unbounded. So no window determines u_n mod 8 from Λ_n ζ, and Λ_n itself
     depends on the word.
   - The only real-side constraints are convergence of r (growth, entropy h+ = 0.164 per T-step) for divergent
     counterexamples, and positivity for cycles.
   - In Q both constraints are vacuous, which matches the full shift at 1/9. In both problems "h+" is the real-side entropy.
6. **Numerics.**
   - Evolve's unexplained constant excess for (b) does not appear for Q or R. It is therefore not a 101 (−5 cycle) effect
     and not a 100 effect.
   - One untested guess: in (b) both blocks begin with 10, so T^{3i}(n) ≡ 1 mod 4 at every block start.
   - No shared record structure was found.

## What it would take
- **Question A, or any σ > c*,** needs a 2-adic or integrality argument on a positive-entropy Cantor set: K ∩ Z = {0,1} with K
  of dimension 1/3. This is the same two-base wall.
- **The cheapest new target** is σ just above c*: real-side entropy about 0.04 bits per block at σ = 0.0624693, tending to 0.
  Proving any σ > c* would be the first positive-entropy theorem in this Collatz-implied family.
- **For (b),** the Z-number route is closed. Only methods that use the growth constraint together with integrality can apply.

## Sources
- El Jaouhari, rStation 368 v2, 16 Dec 2026, with its review [pre]: https://rstation.ai/problems/collatz/papers/368. Opened
  via WebFetch (paraphrased). Used: Thm 1, Thm 2 (σ < p/(p²+q²)), Prop. 3, Prop. 5, Lemma 2.2, sec. 4 counts, the cascade
  levels and c*. Reference list: Dubickas Acta Arith. 137 (2009) 233–239 and JNT 117 (2006) 222–239; AFS Israel J. Math.
  168 (2008).
- Lu–Zheng, arXiv 2603.16794 [pre], p. 1: restates FLP Thm 1.4 (ξ > 0, coprime p > q > 1) and Dubickas's (1.1) (all
  ξ ≠ 0 and η, α = p/q with p > q ≥ 1, ξ ∉ Q or α ∉ Z).
- FLP, Acta Arith. 70 (1995) 125–147: metadata only (https://eudml.org/doc/206742); statement [pre via Lu–Zheng].
- Dubickas 2006/2009 and AFS 2008: not opened [mem/El Jaouhari].
- Internal: deep/frontier.md (sec. 5, census), evolve.md, evolve/dfs2.c, evolve/b144.json, wild/barrier.py.
