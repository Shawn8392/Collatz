# Methods for the full Collatz conjecture: team synthesis

*23 Dec 2026. Five scouting agents (arithmetic, dynamics, logic, analogues, wildcards) catalogued 47 candidate methods; family files are in this folder. Methods only: nothing here is an attempt at a proof. Ratings are plausibility/novelty, 1–5.*

**Bottom line.** No method found passes every known barrier. Every surviving idea either (a) proves an "almost all" statement, or (b) turns a single counterexample into an object that needs a pointwise rigidity theorem nobody has (Mahler 3/2, ×2×3, Erdős ternary digits). Cycles and divergence need different tools: nothing passes the cycle barrier (B3) except transcendence bounds on 2^a vs 3^b.

**Update, 24 Dec 2026.** Deep-dive verdicts are in deep/DEEP_DIVE.md: ideas #4, #5, #8 and #9 are retired, and none of the rest can reach the full conjecture (all stop at the zero-entropy wall).

## Convergent finding
Three agents independently reached the same picture: **once k ≥ log₂ n, the orbit value T^k(n) is the least non-negative residue of c_w·2^(−k) mod 3^a**, where w is the parity history (a = odd steps). So the 3-adic digits encode the past, the 2-adic digits the future, and positivity is exactly one choice: the representative in [0, 3^a) instead of (−3^a, 0], which gives the −1, −5, −17 cycles. (Lemma checked here: if 0 ≤ n < 2^k then T^k(n) < 3^a, by induction.) This passes B1 and B4 by construction and sits next to Stérin–Woods, arXiv 2007.06979. Likely folklore; it is a reformulation, not leverage.

## Shortlist
| # | Method | Family | What it would give | P/N | First cheap test |
|---|---|---|---|---|---|
| 1 | Tao to natural density + zero-one law for fully invariant sets | dynamics M1 | density 1 (not "all"); law is false for 3n−1, a sharp target | 4/2 (law 2/4) | basin densities of 3n−1 and 5n+1 up to 10^8 |
| 2 | Matrix-interpretation non-existence theorem, or SAT proof, for YAH 4.14 | logic §1 | settles a $500 baby conjecture or shows why provers stop | 2/4 | rerun YAH search on the h+ ladder of baby variants |
| 3 | Barriers as models: Lean harness of structures with non-convergent orbits | logic §2 | a test every proposed method must pass | 3 (tool)/4 | Shepherdson open-induction model with a loop |
| 4 | Past determines present (3-adic autoregression) | wildcards §1, arithmetic §4 | pointwise reformulation; positivity = one choice | 2/3 | iterate from fake pasts; time to (10)^∞ |
| 5 | Two-place series at the Borel–Dwork borderline | arithmetic §8 | divergence ⇒ series with two different values at two places; product of radii = 1 exactly | 2/4 | Hankel determinants, 3n+1 vs 5n+1, N ≤ 60 |
| 6 | Divergence as a Mahler-type shrinking-target problem (Host / Flatto–Lagarias–Pollington style) | dynamics M2+M3 | divergence-only; uses drift sign, so fails correctly for 5n+1 | 2/4 | block-cost correlations on 4000-bit orbits |
| 7 | Solenoid geometry of numbers (lattice vs growing Cantor set) | analogues §10 | positivity as geometry | 2/3 | H-map survival counts at k ≈ log₂ X |
| 8 | Base-6 automaton: conserved quantities + boundary flux | wildcards §2 | Lyapunov function from local CA rule | 2/4 | linear solve for conserved quantities, windows ≤ 4 |
| 9 | Szegő / Pólya–Carlson: Collatz ⇔ g continues across an arc | arithmetic §7 | exact analytic equivalent | 1/3 | rigidity of Berg–Meinardus truncations, 3n+1 vs 5n+1 |
| 10 | Automaticity transfer (Christol vs Adamczewski–Bugeaud) | analogues §9 | rules out low-complexity divergent orbits only | 1/5 | itinerary complexity of growing words |

## Dead ends (with reason)
- abc / effective abc / S-units / subspace theorem: control boundedly many {2,3}-unit terms; an orbit has ~0.63k terms (arithmetic §2–3).
- Sieves on the inverse tree: backward-invariant sets meet every allowed class (arithmetic §6).
- C*-algebras, homology, semigroups, Stone–Čech: restate "the graph is connected"; the non-deterministic 3x+1 semigroup is already solved (wildcards §9, analogues §5).
- Polynomial analogue over F₂[t]: works only because degree never rises; maps whose degree can rise are already Collatz-hard (analogues §1, own experiment).
- q-analog (Monks 2025): degree = stopping time, a reformulation.
- ML ranking functions: blocked by B4 except as lemma generators for baby cases.
- Stochastic models, Kolmogorov/minimal-criminal arguments: no pointwise content.

## Recommended order
1. Run the cheap kill tests for #4, #5, #8 (each minutes on a laptop).
2. Pursue #1 as the most achievable new theorem and #2 on YAH 4.14 (ties to baby_collatz.md).
3. Build #3 so every later idea is screened automatically.

## Caveats
Several citations are from memory and tagged [mem] in the family files (e.g. Szegő's theorem, Adamczewski–Bugeaud, Host's volume, Shepherdson). Spot-checked here on arXiv: 1408.6884 (Bell–Lagarias), 2306.15284 (Rozier), 2508.10153 (Monks), 2411.08084 (Mori), 2007.06979 (Stérin–Woods). Agents' scratch scripts stayed on their worker /tmp and are not saved. Unrefereed claimed proofs (Bork 1208.2556, Feinstein math/0312309) were judged not credible.
