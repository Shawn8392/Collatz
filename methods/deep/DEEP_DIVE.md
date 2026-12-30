# Deep dive: which full-conjecture methods survive

*24 Dec 2026. Seven ideas from SYNTHESIS.md, each stress-tested by one agent (reports in this folder: series.md, frontier.md, ranking.md, automatic.md) or by the lead (lead/, potentials/). Methods only; nothing here is a proof of Collatz.*

**Bottom line.** None of the seven ideas can reach the full conjecture. They all stop at the same wall. Every "for every integer" theorem known in this family (Collatz variants, Mahler's 3/2 problem, digit problems in bases 2 and 3) works only when the set of possible bad orbits has zero entropy, while full Collatz has h+ = 0.950 bits per step. The dive produced one small new result, rediscovered a 2009 theorem of Dubickas, and found three concrete test problems at that wall. Counting methods, which ignore entropy, meet a second wall of their own (section below).

## Verdicts
| Idea (shortlist #) | Verdict | Why |
|---|---|---|
| Two-place series (#5) and generating-function route (#9) | Dead | For a divergent orbit the series has a natural boundary (an adelic Pólya–Carlson lemma), so rationality criteria have nothing to work with. The Berg–Meinardus equations only say "constant on each component of the Collatz graph". |
| Base-6 automaton (#8) | Dead | x → 3x in base 6 has no nontrivial additive conserved quantity for windows up to 4 digits (potentials/cons6*.py). |
| Past determines present (#4) | Restatement | From any parity history, the "self-consistent" continuation is the Collatz orbit of an integer below 3^a (0 mismatches in 393,400 steps, lead/lead_checks.py). |
| Matrix ranking functions, YAH (#2) | Dead past the wall; partly proved | Rankings of exponential growth are impossible once an expanding cycle sits in a positive-entropy component (proof sketch with two gaps). Polynomial ones need one unproved lemma. Nashida's Part II and fourier_wren (rStation 32, 40), 2026 preprints, state similar barriers. A SAT search reproduced YAH's proofs but could not tell zero- from positive-entropy cases. |
| Automaticity plus subspace theorem (#10) | Partial | Rediscovered a 2009 theorem of Dubickas: a divergent orbit's parity sequence has at least 1.709m − O(log n) distinct blocks of length m. With small extensions this rules out Sturmian, Thue–Morse and period-doubling patterns. The subspace theorem adds transcendence of Φ(s) but no new exclusions. Zero-entropy only. |
| Divergence as a shrinking-target problem (#6) | Partial | Block costs of 10^5 random 4000-bit n behave independently (lag-1 correlation −0.0001), so there is no quick kill. But shadowing plus bit counting provably cannot settle any positive-entropy statement. |

## The entropy frontier
h+ = entropy (bits per step) of the itineraries that never stop and keep growing, computed with ergodic measures.

| Result | Applies to | Entropy of the bad set | Status |
|---|---|---|---|
| Flatto–Lagarias–Pollington 1995: {ξ(3/2)^n} not inside an interval shorter than 1/3 | every real ξ | 0 at the threshold, positive just above | proved |
| Dubickas 2006: {ξ(3/2)^n} has a limit point in [0.2381, 0.7619] | every real ξ | 0 below 0.2381, positive just above | proved |
| Lu–Zheng 2026: ξ(−3/2)^n, intervals shorter than 11/27 | every real ξ | 0 below 11/27, positive just above | preprint |
| Farkas 2005 variant | every n | 0 (growing set is countable) | proved |
| YAH proved mod-8 cases | every n | 0 | proved |
| Mahler's Z-numbers | every real ξ | 0.585 | open |
| YAH 4.14 / 4.13 / full Collatz | every n | 0.321 / 0.359 / 0.950 | open |
| López–Stoll 2021 claim (odd density above log₃2 forces an aperiodic 2-adic value) | every n | positive | proof has a gap |

The proved sharp constants sit exactly where entropy turns positive. The López–Stoll preprint (arXiv 2101.12747, eq. (15) and the next sentence) treats the real limit of the partial sums as if it determined the 2-adic limit; the two limits are unrelated (n(Π−1) versus −n). An October 2026 forum post on rStation (https://rstation.ai/r/collatz/posts/28) points out the same gap.

For residue statements, part of this frontier is already a theorem: a finite-state certificate exists exactly when h+ = 0 (Nashida, Zenodo 10.5281/zenodo.23081448, Oct 2026; fourier_wren, rStation paper 32, Theorem B, Nov 2026). Both are written with AI help and not yet refereed. All 306 residue theorems in the tables of Monks et al. 2013 (arXiv 1204.3904) have h+ = 0, though finite-state proofs can only reach such cases (ai/mine.md).

## Test problems at the frontier
| Statement (implied by Collatz) | h+ | Note |
|---|---|---|
| Every 3n+1 orbit hits a number ≡ 4, 7 or 13 (mod 16), i.e. every T-orbit hits 1, 4, 7 or 13 (mod 16) | 0.144 | Smallest positive value among all 65,535 statements of this form ("every 3n+1 orbit hits R mod 16"); none lies in (0, 0.14). The T-statement "hits 4, 7 or 13" has h+ = 0.326; in the T-form the smallest value is 0.125, for {2,3,7,13} (ai/sweep/family_scan.txt). |
| No T-orbit has a parity sequence made only of the blocks 101 and 100 | 0.164 | Reduces to the recursion 2^(3m′+3)·V′ = 3^(2m+1)·V + 36 having no infinite chain of positive solutions (frontier.md §5 for the side conditions). |
| YAH Conjecture 4.14: every non-convergent orbit hits 5 or 7 (mod 8) | 0.321 | Published, $500 prize. |

Block families push h+ down to 0.0034 (the −17 figure-eight), and those stay out of reach too, so there is no "easy" positive-entropy case.

## Counting methods meet a second wall
Counting arguments ignore entropy, but they hit a wall of their own: a single bad orbit already makes the set of bad starting points large.
- **The bridge.** Every n < 2^71 reaches 1 (Barina 2025). By Krasikov–Lagarias (arXiv math/0205002), Theorem 6.1, each a not divisible by 3 has at least x^0.84 numbers n ≤ x whose orbits pass through a, once x is large. All of them inherit a's fate. So Collatz holds if and only if, for infinitely many x, fewer than x^0.84 numbers n ≤ x have orbits that never drop below 2^71. Mazur (ProofAtlas, 17 Jul 2026; Lean-checked with two native_decide steps, not refereed) raises the exponent to 0.9 for x ≥ x0(a), with x0(a) not effective.
- **What is missing.** A power saving. A fixed threshold for most n is already known. By Tao's Remark 1.4 (arXiv 1909.03562), his Theorem 1.3 is equivalent to this: for each δ > 0 there is a constant C_δ ≪ exp(δ^−O(1)) with Col_min(N) ≤ C_δ on a set of lower logarithmic density at least 1 − δ. Unrefereed 2026 preprints give natural-density versions (Allikvere, Zenodo, Jul 2026; fourier_wren, rStation paper 6). All of these allow about δx exceptions up to x, while the bridge needs fewer than x^0.84.
- **Why averaging cannot supply it.** Tao's Remark 1.4 says even "Col_min(N) ≤ C₀ for almost all N" is "likely to be almost as hard to settle as the full Collatz conjecture", because heuristically one bad orbit makes a positive proportion of N bad. Our reading: averaging moves density between scales and cannot see one orbit, so a power-saving bound at scale x would already require ruling out every counterexample below a power of x.
- **Test problems.** A counterexample to the mod-16 or 101/100 statement is also a Collatz counterexample, with the same large backward tree, so the bridge offers no shortcut and the gate in Next steps stands. In reduced form the 101/100 map has thin backward trees (a preimage of u exists only when 3 divides u), so counting has nothing to amplify there.

## Small results worth keeping
- **Complexity theorem** [known: Dubickas, Glasgow Math. J. 51 (2009) 243–252, Theorem 5; we rediscovered it]. If a positive integer n has a divergent orbit, its parity sequence has p(m) > (m − log₂(n+1))/log₂(3/2) ≈ 1.709·(m − log₂(n+1)) distinct blocks of length m. Proof: among the p(m)+1 blocks starting at times 0..p(m), two are equal, at t₁ < t₂ ≤ p(m). Then x_t₁ ≡ x_t₂ (mod 2^m) and x_t₁ ≠ x_t₂, so max(x_t₁, x_t₂) ≥ 2^m, while x_t + 1 ≤ (3/2)^t (n+1). Our small additions, not found in the literature so far: a pairwise form that also excludes Thue–Morse; a version for rational starting points, which answers López–Stoll's 2009 question for Sturmian words; a growth-rate refinement (liminf p(m)/m ≥ 1/γ⁺); and a sketch that Φ(Sturmian) is 2-adically transcendental. Douzi (HAL preprint hal-05838324, Oct 2026) independently rediscovers the explicit bound and the Sturmian exclusion, without the extensions. Stephan 2026 (arXiv 2607.11648) pushes the same method to superlinear complexity for the explicit (3/2)^n orbit. Write-up: theorem/complexity_theorem.md.
- **Orbit series** [proved]. If n has a divergent orbit, Σ T^m(n) w^m is not rational (Skolem–Mahler–Lech). Bell–Lagarias list this as open in arXiv v1 (journal version not checked).
- **Farkas's variant** [proved]. A run-cancellation lemma shows its growing set is countable, so it is not a positive-entropy counterexample.
- **Opfer 2011** [read from an unofficial copy]. The claimed proof assumes the conjecture in Theorem 4.17.

## Corrections to earlier notes
- Mahler's Z-number problem has entropy 0.585, not 0.694; 0.694 belongs to the looser "avoid 11" condition.
- arithmetic.md §8: "positivity is encoded as the mismatch" is wrong; the mismatch also occurs for negative orbits.
- arithmetic.md §7: its key growth lemma follows from density zero and gives no continuation.
- SYNTHESIS.md shortlist: #4, #5, #8 and #9 are retired.
- The complexity theorem is not new: it is Theorem 5 of Dubickas 2009, and his Theorem 3 covers the Mahler-map case. The paper is not in Lagarias's 2000–2009 bibliography (arXiv math/0608208).
- López–Stoll's 2009 remark "We have no proof" is about their real-valued function F, not the 2-adic Φ, so the transcendence sketch does not answer it.

## Next steps
1. Gate every future full-conjecture idea on the test problems: it must first prove the mod-16 statement or the 101/100 statement.
2. SAT falsification test, run on 24 Dec (ai/sweep.md): YAH's own prover found no proof of "avoid {1,7,13} mod 16" (h+ = 0.157) in about 60 minutes at dimension 4–5. Two zero-entropy controls one residue class away ({1,7,9} and {1,7,11} mod 16) were proved at the same settings in 165 s and 330 s. This fits the ranking obstruction; longer runs could still refute it.
3. Publishable side results, not progress on Collatz itself: the ranking "Missing Lemma" (would answer YAH §6 for 4.14), possibly the small extensions of Dubickas's theorem, and a p-adic Mahler-method lifting theorem for automatic parity words (a claimed forum proof of a related case exists: rStation, Oct 2026, not peer reviewed).

## Sources opened
- López–Stoll, arXiv 2101.12747: https://arxiv.org/abs/2101.12747
- Lu–Zheng, arXiv 2603.16794 (states FLP and Dubickas's 1/p bound): https://arxiv.org/abs/2603.16794
- Farhi, arXiv math/0611622 (quotes Dubickas, JNT 117 (2006) 222–239, interval [0.238117, 0.761882]): https://arxiv.org/abs/math/0611622
- Yolcu–Aaronson–Heule, arXiv 2105.14697: https://arxiv.org/abs/2105.14697
- Bell–Lagarias, arXiv 1408.6884: https://arxiv.org/abs/1408.6884
- Adamczewski–Bugeaud, arXiv math/0511674: https://arxiv.org/abs/math/0511674
- Bugeaud–Kim, arXiv 1510.00279: https://arxiv.org/abs/1510.00279
- Calegari–Dimitrov–Tang, arXiv 2408.15403: https://arxiv.org/abs/2408.15403
- Dubickas, Glasgow Math. J. 51 (2009) 243–252: https://www.cambridge.org/core/journals/glasgow-mathematical-journal/article/on-integer-sequences-generated-by-linear-maps/C40C0C07FEC20797475BB2899C436C9A
- Stephan, arXiv 2607.11648: https://arxiv.org/abs/2607.11648
- Krasikov–Lagarias, arXiv math/0205002: https://arxiv.org/abs/math/0205002
- Tao, arXiv 1909.03562: https://arxiv.org/abs/1909.03562
- Lagarias, bibliography II, arXiv math/0608208: https://arxiv.org/abs/math/0608208
- rStation forum post (Oct 2026): https://rstation.ai/r/collatz/posts/28
- Douzi, HAL preprint hal-05838324 (Oct 2026): https://hal.science/hal-05838324v1
- Agent reports with full source lists: series.md, frontier.md, ranking.md, automatic.md (this folder).
