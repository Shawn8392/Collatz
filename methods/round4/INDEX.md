# Round 4 (27 Dec 2026): other methodologies, index

Claude Doc: "Round 4: other methodologies for the full Collatz conjecture" (https://claude.ai/artifact/MgRgCHeWjBBYiRywLJjLFv).
Brief: BRIEF.md. Reports: scout.md (Team 1, literature), transfer.md (Team 2, recent breakthroughs), wild.md (Team 3, far-fetched).

Totals: 28 methods. 2 PARTIAL, 4 TOOL, 4 REFORMULATION, 18 DEAD. Nothing crosses the walls.

| Finding | Report | Status |
|---|---|---|
| Threshold-form counting: (U') linear protected-predecessor density + (D') dens S_M < c/(2M+2) => Collatz. (U') stable for 3n+1 and the negative side, fails for 5n+1 (X^0.66). (D') needs threshold exponent > 1; rStation 55 gives 5.6e-4 [pre] | scout.md M2, scout/predens.c | PARTIAL; lead re-ran q=3 x=2^24 and q=5 x=2^22: identical |
| Bottom-scale obstruction B6: any fixed-threshold mixing argument gives exponent 1. Tao's measure: entropy 2 bits > log2 3 (not log2 5); sum 4^-a = 1/3 (L2-critical); spikes at -1,-5,-7,-17 | transfer.md F1-F4, transfer/spikes.py | sketch + checked; lead re-ran spikes.py: identical |
| Reflexive splicing: no disjunctive certificate (transition invariants, size-change, cyclic proofs) over R2 features on MIXED targets (toy, (a), (b)); A_K all-expanding escapes | wild.md §1, wild/reflexive*.py, scc_classify.txt | PARTIAL (barrier); lead re-ran reflexive.py: identical |
| B1 binds cycles only (positivity-blind methods allowed for divergence) | scout.md M6 | observation |
| Decidable logic dead: Hieronymi-Schulz (base 2 + base 3 undecidable); bad sets not omega-regular even for controls | wild.md §2, wild/regular.py | DEAD; lead re-ran regular.py: identical |

Citations verified by the lead (abstract pages): arXiv 2611.20344 (Vasilyev), 2602.06066 (Dhiman-Pandey), rStation 55.
Gaps: only 9 of Chang's 29 paradigms readable; HAL API blocked.
