# Lattice reduction on A_3: does it work? (28 Dec 2026)

Request: "yes try that and see if it works" (next step 1 of the round 5 doc).
Methods only. Nothing here proves A_3, Question A or Collatz.

## Bottom line
- **It works, within a narrow regime.** The lattice search is exact (exhaustive) and passes every check. It certifies that
  no integer of size below 2^1282 follows 60 blocks, 2^1473 follows 70, 2^1659 follows 80, and 2^2010 follows 100.
  These ranges go past the meet-in-the-middle (MITM) range of 2^1266.
- **It finds nothing unusual.** Every run on the real A_3 target came back empty, as the random model predicts.
- **It cannot reach the frontier.** It only rules out integers that are far luckier than the random model: about
  l/J <= 21.4 bits per block at best, while typical records sit at l/J ~ 23. Near the frontier, the ball it must list
  holds ~2^(l - 21.4J) lattice points, so the method costs more than MITM there. So it does not move A_3 toward a proof.

## Method
- x follows J aligned blocks iff 9^(8J) x + C(w) = 0 mod 2^(24J), with C(w) = sum_j c_{b_j} 9^(8(J-1-j)) 2^(24j).
  In +-1 variables s_j = 2b_j - 1: 2x = B0 + sum_j s_j a_j (mod 2^(24J+1)). This is a +-1 modular knapsack.
- Round all weights by 2^sh, with sh = l + 1 - t and t = ceil(log2(J+1)) + 4. The rounding error is at most (J+1)/2 units,
  so every true solution with |x| < 2^l has rounded residue |z| <= 2^t + (J+1)/2.
- Lattice: rows (W e_j, a_j'), the modulus row, and the target row (0, B0', K) (Kannan embedding), dimension J + 2,
  with W ~ Z/sqrt(J) and K = W. Every solution is a vector of norm^2 < J W^2 + Z^2 + K^2.
- LLL, then BKZ-20. Then fplll enumeration with that radius and no pruning lists every lattice vector inside it. Vectors
  of the form (+-W, ..., +-W, z, +-K) give candidate words; each is re-verified exactly (big integers + block simulation).
- fplll's CVP mode stalled above ~24 dimensions here, so the embedding (SVP-mode) enumeration is used instead.
- Caveat: the enumeration runs in floating point (long double GSO) with a safety margin on the radius. That is
  standard, but it is not a formally verified proof.

## Checks (all passed)
1. **Small cases vs brute force** (calib_small.txt). For J = 4..14 and 41 (J, l) pairs around the known minima, the
   lattice returns exactly the brute-force set {x : |x| < 2^l, x follows J blocks}.
   - The lattice-point counts match the Gaussian heuristic, e.g. 2,082,476 points vs 2^19.9 predicted.
2. **A known lucky record.** At J = 17 (the MITM record with Z = 0.0018), the search at l = 382 and 383 returns exactly
   m_17 = 2^381.92 and its mirror -1 - m_17, matching gate/out/A3_17.json.
3. **Planted solutions** (planted2.py). The target is moved so that a random word and a random x with |x| just under 2^l
   become a solution, on the real A_3 lattice. Found: 5/5 at J = 20, 30 and 40, and 2/2 at J = 50 (17/17 in all).
4. An earlier planted design (block constants scaled by 9^(8p) - 2^(24p)) was discarded. It makes many weights equal
   after rounding, so its lattice is unlike A_3's, and the enumeration overflowed its 2M-point cap.

## Results on A_3 (exhaustive, none found)
| Blocks J | Certified: no integer of size below | l/J | Random-model expected count 2^(l+1-23J) | Typical least x (~2^(23J)) |
|---|---|---|---|---|
| 50 | 2^1082 | 21.64 | 2^-67 | 2^1150 (MITM: 2^1148.4) |
| 60 | 2^1282 | 21.37 | 2^-97 | 2^1380 |
| 70 | 2^1473 | 21.04 | 2^-136 | 2^1610 |
| 80 | 2^1659 | 20.74 | 2^-180 | 2^1840 |
| 100 | 2^2010 | 20.10 | 2^-289 | 2^2300 |

Each line means: every integer with |x| below that bound follows fewer than J aligned blocks. Run times were up to
about 2 minutes per line on 2 cores (frontier_log.txt, frontier.jsonl).

## Heuristic search (BKZ only, not exhaustive)
- At J = 100, BKZ-20/30 put 8 of 9 planted solutions into the reduced basis at ratios 19.5 and 20.0 (0 of 1 at 20.5).
  On the real target
  it found nothing at ratios 19.5 and 20.0. The exhaustive J = 100 run above already supersedes this.
- At J = 200, BKZ-30 found 0 of 5 planted solutions at ratios 18.0 to 19.5, and two runs crashed inside fplll
  ("infinite loop in babai", a floating-point failure). So no claim is made at 200 blocks.

## Why it cannot reach the frontier
- At ratio l/J above ~21.4, the search radius exceeds the Gaussian heuristic. The ball then holds about 2^(l - 21.4J)
  lattice points, almost all with entries other than +-1.
- At the frontier (l ~ 23J) that is ~2^(1.6J) points, against MITM's 2^(J/2). So the two tools cover different regions.
  MITM is exact at the frontier up to 55 blocks. Lattices certify the extreme-luck region at larger sizes.
- This matches the gate team's prediction ("finds too-lucky integers, J > l/21"), now made exact and checked.

## Files
a3lat.py (setup, exhaustive search, planting), calib_small.py/.txt, planted2.py, cert.py, frontier.py,
frontier_log.txt, frontier.jsonl, bkzsearch.py. Environment: Python 3.13, fpylll 0.6.4 (pip, with cysignals).
