# Round 5 index (28 Dec 2026)

Request: "keep searching and coming up with new methods, use maximum breadth and depth".
Write-up (Claude Doc): "Round 5: a wider and deeper search for Collatz methods",
https://claude.ai/artifact/NrH3x9FG8RzsHtDoTFmbNo (doc id b0f13f90-1c3b-4286-836d-9664bbd3cc38).
Methods only. Nothing here proves Collatz or any statement it implies.

## Reports
| File | Team | Scope | Entries | Dead | Reform. | Tool | Partial | Other |
|---|---|---|---|---|---|---|---|---|
| msc_a.md | breadth | MSC 03-35 | 52 | 41 | 6 | 5 | 0 | 0 |
| msc_b.md | breadth | MSC 37-94 | 49 | 32 | 6 | 11 | 0 | 0 |
| solved.md | breadth | 22 solved / partly solved iteration problems | 22 | 13 | 6 | 1 | 1 | 1 (evidence only) |
| audit.md | breadth | Chang's 29 paradigms + Lagarias's 24 classes, gaps | 11 | 7 | 2 | 2 | 0 | 0 (+1 correction) |
| gate.md | depth | 15 angles on A_3 | 15 | 9 | 2 | 3 | 0 | 1 (calibration rule) |
| beyond.md | depth | certificate classes outside the barriers | 7 | 5 | 1 | 0 | 1 | 0 |
| **Total** | | | **156** | **107** | **23** | **22** | **2** | **2** |
ALIVE: 0. BRIEF.md is the brief all six teams worked from.

## Main results
1. Generalized splicing (beyond §2; msc_a Test 1): any certificate with information budget <= l - C fails when h+ > 0.
   Covers valuations at finitely many primes (q-adic unit identity, checked at 5 and 7), lookahead <= l - C, u mod 3^m,
   rotations, finite-memory history. Only injective certificates escape.
2. Luck-budget certificate C1* (beyond §3): tau_S(u) <= 1.2 l - 2.2 for every admissible u < 2^150 on the toy and test (a);
   controls proved; fails at -1, -5 as required. Needed slope 1.115 -> 1.153, random-model limit 1.186 (toy).
   Finite-state versions on [2^a, 2^b) need >= 2^(b-2) states. Uniform proof = counting lemma CL(c).
3. A_3 exact search (gate §4): every integer |x| < 2^1266 follows at most 54 aligned blocks (old: 2^651). MITM, cost 2^(J/2).
4. A_3 two-place form (gate §2.5): rational points of C_3 are eventually periodic iff 2-adic value = real value of the
   +-1 series at beta = 2^24/3^16. Known periodicity theorems need the base small at one place only.
5. Conjugacy blindness (msc_a Test 3): the bad SFT of proved P({1,7,9}) contains 5n+1's 17-cycle word (1100100)^inf.
6. Solved-problem meta-pattern (solved): monovariant + zero-entropy residual; pagoda potentials with v2(n+1) reproduce
   the frontier (controls feasible, toy margin 0); Schwartz covers need 2^(h+ k) families.
7. Chang audit (audit): Thm 12.1's trivial case (avoid 57 mod 64) has h+ = 0.921; -1 and -17 never visit 57 mod 64;
   the "0.68" dimension is for a subset (full set 0.950).

## Lead's independent re-checks (scratch code in /tmp/chk, not kept)
- A_3 m_J: brute force J = 6..12 and an independent Python MITM at J = 20, 30, 36 match gate/out/summary.txt exactly;
  the J = 55 record follows exactly 55 blocks (and -1-x too).
- Luck budget: brute force J*(l) at l = 10, 16, 20 matches luck.txt (toy 7, 21 at l = 10, 20; control l - 3).
- (1100100)^inf avoids 1010, 1110, 1011. h+(avoid 101101) = 0.9208. -1 and -17 Syracuse orbits avoid 57 mod 64.
- arXiv 2603.11066 v7 (Chang, 14 Dec 2026), 2111.02635, math/0309224, math/0608208, 0710.0173, 1809.04881 titles confirmed.
- Not re-checked: full GS proof, msc_b operator numerics, solved's LP margins, [mem] citations.

## Next steps (from the doc)
1. Lattice reduction (BKZ, fpylll) on the A_3 +-1 modular knapsack (density ~0.04) beyond 2^1266.
2. Put the two-place coincidence question to rational-base numeration experts.
3. Test the base-3 weighted-automaton certificate ("resonance gap", deep/ranking.md).

## Follow-up (28 Dec): next step 1 done, see lattice/lattice.md
Exhaustive lattice search on A_3: no |x| < 2^1282 / 2^1473 / 2^1659 / 2^2010 follows 60 / 70 / 80 / 100 blocks.
Checks: 41/41 small cases match brute force, the J = 17 record m_17 re-found, 17/17 planted solutions found.
Limit: it only reaches l/J <= ~21.4 bits per block (typical records ~23), so it does not approach a proof of A_3.
