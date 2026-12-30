# Sweep: do SAT-found matrix interpretations ever prove a positive-entropy baby Collatz statement?

*Agent "sweep", 24 Dec 2026. Scripts, logs and outputs: /mnt/project-files/collatz/methods/ai/sweep/. Tags: [proved] proof given, [checked] numerics in a saved script, [ref]/[pre] source opened, [code] code opened, [mem] not opened.*

## Verdict
**PARTIAL (zero-entropy only), with a discriminating calibration.** I ran Yolcu–Aaronson–Heule's own prover over 32 statements. It proved 11 of 16 zero-entropy controls: 9 at d ≤ 3, plus 2 genuinely mod-16 controls at d = 4 that each differ from the toy {1,7,13} mod 16 in one residue class. It proved 0 of 16 positive-entropy statements. The toy got about 60 minutes of wall time at d = 4 and 5, with cube splitting, and showed no progress at all, while those two controls were proved at the same settings in 165 s and 330 s on one core. Provability tracked h+ = 0 exactly here, and no stage of any run ever lowered a positive h+.

## What was tried
**1. Tooling (about 10 minutes).**
- Yolcu–Aaronson–Heule's prover is public: github.com/emreyolcu/rewriting-collatz, `prover/` [code, read before running]. It searches for natural (and arctic) matrix interpretations for relative top termination, stage by stage. Integers are order-encoded (unary). It runs CaDiCaL with negative phase and shuffled clauses.
- I built CaDiCaL 1.5.2 (the revision YAH pin) and kissat 4.0.5 from github.com/arminbiere. One patch was needed for Python 3.13: `random.randint(0, 1e9)` became `10**9` (copy saved as sweep/yah_sat_patched.py).
- **About 100 times faster than deep/ranking's z3 search** [checked, cal_results.jsonl]:
  - T-1mod4: 0.3 s (z3: 26 s).
  - T-1or5mod8: 0.3 s (z3: 62 s).
  - T-3mod8 at YAH's setting d=3, rw=11: 5.5 s.
- `rw` is YAH's "result width": every entry of every partial product lies in 0..rw-1.
- "UNSAT@stage1" at (d, rw) is a complete negative: no stagewise proof inside that box exists, because any proof would begin with such a stage.

**2. Family** (family.py, make_jobs.py, family.json).
- Statements: "every T-orbit reaches 1 or enters S mod 2^k", for k = 3, 4. The generator writes YAH's relative-termination format and reproduces YAH's relative/collatz-T-{1mod4, 3mod4, 1or5mod8, 1or7mod8, 3mod8}.srs exactly [checked].
- When S contains even classes, every allowed class gets a rule with a k-bit context.
- h+ is computed by deep/frontier/hplus.py with forbidden words {Tpar(r,k) : r in S}. It reproduces the references [checked]: {1,7,13} mod 16 = 0.1566; {5,7} mod 8 = 0.3209; 0.1436 for test problem (a).
- **Convention warning.** 0.1436 belongs to the *C-trajectory* statement "avoid {4,7,13} mod 16". That is the T-statement S = {1,4,7,13}, because 3x+1 ≡ 4 mod 16 exactly when x ≡ 1 mod 16. The T-statement S = {4,7,13} has h+ = 0.3256. Both are in the family.
- The full scan is in family_scan.txt (mod 8: all 254 sets; mod 16: |S| ≤ 4). In it, "h+ > 0" is equivalent to "a positive-entropy SCC with an expanding cycle", with no exceptions. The smallest T-convention value is 0.1247 ({2,3,7,13}).
- **16 controls.** Of these, 15 have h+ = 0 with an expanding cycle and 1 has no expanding cycle. There are 6 mod 8, 3 mod-16 controls that contain a lift of a YAH-proved set, and 7 genuinely mod-16 ones.
- **Every control is true** [proved; control_truth.py/.txt, using the SCC argument of deep/frontier.md §4(a)]. Every SCC is either shrinking (all cycle means negative, so a finite check suffices) or a single cycle whose rational 2-adic point is negative (−1, or −10 on the −5 cycle).
- **16 positive cases**, with h+ from 0.1247 to 0.3592. They include 4.14 ({5,7} mod 8), 4.13 ({7} mod 8), the toy {1,7,13}, and {1,4,7,13}.

**3. Main sweep: d = 1, 2, 3, natural matrices** (runner.py, main_results.jsonl, logs/).
- Time per run: d = 1 gets one run of 60 s (rw 16). d = 2 gets two runs of 150 s (rw 8, 16). d = 3 gets two runs of 150 s (rw 12, 16). That is 5 minutes per (statement, d) for d ≥ 2.
- 160 runs, 4 in parallel, 1 worker each, 2.2 core-hours in total.

**4. Residual-entropy trace** (residual.py, residual.txt).
- A rule removed at a stage is used only finitely often. So the remaining problem is the statement with S' = S ∪ {classes of the removed rules}.
- For every run I recomputed h+(S') after every stage. ranking.md's lexicographic obstruction predicts that no stage lowers a positive h+.

**5. Dimension-4/5 falsification test with matched controls** (cubes.py, persist.py, d4_chunk.sh, d4/).
- **The {1,7,x} mod 16 family is one class apart from the toy.** x = 3, 9, 11 give h+ = 0 controls. x = 5, 13 (the toy), 15 give h+ = 0.233, 0.157, 0.241.
- **Cube-and-conquer at stage 1.**
  - I used YAH's own encoder, split into one cube per top rule: cube j forces rule j to be strictly decreasing. The union of the cubes is exactly YAH's "-any" stage.
  - I added symmetry breaking: coordinates 1..d−1 can be permuted freely, so the first row of the top symbol's matrix can be taken nonincreasing.
  - Solver: kissat with YAH's negative phase.
- **Then YAH's prover itself**, in 8.4-minute chunks with stage persistence (the residual system is saved after each stage).
- **Toy resources** (wall time, 4-core machine):
  - Stage-1 cubes: 8 min on 2 cores.
  - d = 4 YAH runs: 3 × 8.4 min on 2 workers.
  - d = 5: 8.4 min on 4 workers.
  - In total, about 50 minutes of wall time and about 2 core-hours. That is more per statement than any control got.
- **Every proof found is independently re-verified** (verify_proof.py). It re-parses the printed matrices and re-checks every inequality in exact integer arithmetic. A corrupted copy of a proof is rejected [checked].

## Results

**Main sweep, natural matrices, d = 1–3** [checked: main_results.jsonl, logs/]. rw = result width; UNSAT@sN = no interpretation at stage N in that box; TO@sN = timeout at stage N.

| statement | mod | role | h+ | d=1 | d=2 | d=3 |
|---|---|---|---|---|---|---|
| S={3} | 8 | control | 0.0000 | rw16 UNSAT@s1 | rw8 UNSAT@s1, rw16 UNSAT@s1 | PROVED rw16 38s (4 st) |
| S={1,5} | 8 | control | 0.0000 | rw16 UNSAT@s1 | PROVED rw8 1s (3 st) | PROVED rw12 5s (3 st) |
| S={1,7} | 8 | control | none | rw16 UNSAT@s1 | rw8 UNSAT@s1, rw16 UNSAT@s1 | PROVED rw12 19s (3 st) |
| S={1,3} | 8 | control | 0.0000 | rw16 UNSAT@s1 | rw8 UNSAT@s1, rw16 UNSAT@s1 | PROVED rw16 9s (3 st) |
| S={3,5} | 8 | control | 0.0000 | rw16 UNSAT@s1 | rw8 UNSAT@s1, rw16 UNSAT@s1 | PROVED rw12 23s (3 st) |
| S={1,3,5} | 8 | control | 0.0000 | rw16 UNSAT@s1 | PROVED rw8 1s (2 st) | PROVED rw16 2s (2 st) |
| S={3,11} | 16 | control | 0.0000 | rw16 UNSAT@s1 | rw8 UNSAT@s2, rw16 UNSAT@s2 | PROVED rw16 38s (6 st) |
| S={1,5,9,13} | 16 | control | 0.0000 | rw16 UNSAT@s1 | PROVED rw8 2s (3 st) | PROVED rw16 6s (4 st) |
| S={7,9} | 16 | control | 0.0000 | rw16 UNSAT@s1 | rw8 UNSAT@s1, rw16 UNSAT@s1 | rw12 TO@s1, rw16 TO@s1 |
| S={7,11} | 16 | control | 0.0000 | rw16 UNSAT@s1 | rw8 UNSAT@s1, rw16 UNSAT@s1 | rw12 TO@s1, rw16 TO@s1 |
| S={1,3,7} | 16 | control | 0.0000 | rw16 UNSAT@s1 | rw8 UNSAT@s1, rw16 UNSAT@s1 | rw12 TO@s1, rw16 TO@s1 |
| S={1,7,9} | 16 | control | 0.0000 | rw16 UNSAT@s1 | rw8 UNSAT@s1, rw16 UNSAT@s1 | rw12 TO@s2, rw16 TO@s2 |
| S={1,7,11} | 16 | control | 0.0000 | rw16 UNSAT@s1 | rw8 UNSAT@s1, rw16 UNSAT@s1 | rw12 TO@s1, rw16 TO@s1 |
| S={3,5,11} | 16 | control | 0.0000 | rw16 UNSAT@s1 | rw8 UNSAT@s2, rw16 UNSAT@s2 | PROVED rw12 84s (5 st) |
| S={5,7,9} | 16 | control | 0.0000 | rw16 UNSAT@s1 | rw8 UNSAT@s1, rw16 UNSAT@s1 | rw12 TO@s1, rw16 TO@s1 |
| S={5,7,11} | 16 | control | 0.0000 | rw16 UNSAT@s1 | rw8 UNSAT@s1, rw16 UNSAT@s1 | rw12 TO@s1, rw16 TO@s1 |
| S={5,7} | 8 | positive | 0.3209 | rw16 UNSAT@s1 | rw8 UNSAT@s1, rw16 UNSAT@s1 | rw12 TO@s1, rw16 TO@s1 |
| S={7} | 8 | positive | 0.3592 | rw16 UNSAT@s1 | rw8 UNSAT@s1, rw16 UNSAT@s1 | rw12 TO@s1, rw16 TO@s1 |
| S={2,7} | 8 | positive | 0.2206 | rw16 UNSAT@s1 | rw8 UNSAT@s1, rw16 UNSAT@s1 | rw12 TO@s1, rw16 TO@s1 |
| S={0,2,7} | 8 | positive | 0.2074 | rw16 UNSAT@s1 | rw8 UNSAT@s1, rw16 UNSAT@s1 | rw12 TO@s1, rw16 TO@s1 |
| S={2,3,7,13} | 16 | positive | 0.1247 | rw16 UNSAT@s1 | rw8 UNSAT@s1, rw16 UNSAT@s1 | rw12 TO@s2, rw16 TO@s2 |
| S={1,4,7,13} | 16 | positive | 0.1436 | rw16 UNSAT@s1 | rw8 UNSAT@s1, rw16 UNSAT@s1 | rw12 TO@s3, rw16 TO@s3 |
| S={1,7,13} | 16 | positive | 0.1566 | rw16 UNSAT@s1 | rw8 UNSAT@s1, rw16 UNSAT@s1 | rw12 TO@s1, rw16 TO@s1 |
| S={1,5,7} | 16 | positive | 0.2334 | rw16 UNSAT@s1 | rw8 UNSAT@s1, rw16 UNSAT@s1 | rw12 TO@s1, rw16 TO@s1 |
| S={1,7} | 16 | positive | 0.2411 | rw16 UNSAT@s1 | rw8 UNSAT@s1, rw16 UNSAT@s1 | rw12 TO@s1, rw16 TO@s1 |
| S={1,7,15} | 16 | positive | 0.2411 | rw16 UNSAT@s1 | rw8 UNSAT@s1, rw16 UNSAT@s1 | rw12 TO@s1, rw16 TO@s1 |
| S={1,3,15} | 16 | positive | 0.2878 | rw16 UNSAT@s1 | rw8 UNSAT@s1, rw16 UNSAT@s1 | rw12 TO@s1, rw16 TO@s1 |
| S={5,7,13} | 16 | positive | 0.3209 | rw16 UNSAT@s1 | rw8 UNSAT@s1, rw16 UNSAT@s1 | rw12 TO@s2, rw16 TO@s2 |
| S={3,7,13} | 16 | positive | 0.3229 | rw16 UNSAT@s1 | rw8 UNSAT@s1, rw16 UNSAT@s1 | rw12 TO@s1, rw16 TO@s1 |
| S={4,7,13} | 16 | positive | 0.3256 | rw16 UNSAT@s1 | rw8 UNSAT@s1, rw16 UNSAT@s1 | rw12 TO@s2, rw16 TO@s2 |
| S={7,13} | 16 | positive | 0.3269 | rw16 UNSAT@s1 | rw8 UNSAT@s1, rw16 UNSAT@s1 | rw12 TO@s1, rw16 TO@s1 |
| S={3,7} | 16 | positive | 0.3346 | rw16 UNSAT@s1 | rw8 UNSAT@s1, rw16 UNSAT@s1 | rw12 TO@s1, rw16 TO@s1 |

control: 16 statements, proved at some d<=3: 9  (m8_3, m8_1-5, m8_1-7, m8_1-3, m8_3-5, m8_1-3-5, m16_3-11, m16_1-5-9-13, m16_3-5-11)

positive: 16 statements, proved at some d<=3: 0  ()


**Dimension 4–5 falsification test** [checked: d4/A_ctl.txt, d4/A_toy.txt, d4/P.txt, resid/].

| system | stage-1 cubes at d = 4 (160 s each) | YAH prover at d = 4, 8.4-min chunks | result |
|---|---|---|---|
| control, one class from the toy (ctl4a) | 4 SAT, 2 timeout | QED (5 stages) | proved |
| control, one class from the toy (ctl4b) | – | QED (4 stages) | proved |
| control {1,3,7} (ctl4c) | – | 2 stages, then timeouts | partial |
| toy {1,7,13} mod 16 (toy4, toy5 at d = 5) | 6 of 6 timeout | 0 stages in 3 chunks at d = 4 and 1 chunk at d = 5 | no progress |
| positive-entropy neighbours (pos4a, pos4b) | – | 0 stages | no progress |

**Residual-entropy trace** [checked: residual.txt]: no stage of any run lowered a positive h+.

*Note added by the lead (24 Dec): the agent stopped at a usage cut-off after writing this report in parts; the lead assembled it from the agent's own files without changing its content. Scripts, inputs (srs/, resid/), YAH's prover as run (prover_yah/), logs and results are in sweep/.*

## What it would take to work
- **Two stalls look alike in the logs, but only one is a search problem.**
  - The genuinely mod-16 controls stall at d ≤ 3 because the dimension is too small: two of them fall at d = 4 in minutes. More compute fixes that.
  - The positive cases stall where the theory says they must. Every stage that succeeded removed a rule outside the positive-entropy expanding SCC. Crossing the frontier needs a stage that removes a rule *inside* it, which would lower h+.
  - For the toy, that means removing class 3, 5, 9 or 11, or the even rule. Any one of these sends h+ to 0, and its stage-1 cube never finished. Class 15 leaves h+ at 0.157, so the obstruction does not forbid it; its cube timed out too.
- **More compute is the wrong lever.**
  - YAH already report thousands of CPU hours without interpretations for their hardest systems [pre].
  - ranking.md's spectral obstruction (conditional) explains why: natural matrix interpretations are N-rational series, and a series that never increases on a positive-entropy SCC with an expanding cycle cannot grow exponentially.
  - To work, a prover would need a certificate class outside N-rational rankings. Candidates are interpretations that read 3-adic or residue information unboundedly (Farkas-type), non-linear or ordinal weights, or a SAT search combined with an arithmetic lemma that a finite automaton cannot express (the Mahler or Baker-type input that frontier.md identifies).
- **What the SAT pipeline can still deliver: complete negative certificates.**
  - "No stagewise proof exists with d ≤ 2 and values ≤ 15" is already established for all 16 positive cases (UNSAT at stage 1). It is equally established for the genuinely mod-16 controls, so on its own it does not separate them.
  - Pushing stage-1 UNSAT certificates to d = 4 for the toy, while the controls are SAT there, would be a Konev–Lisitsa-style computer proof of a barrier: "no d ≤ 4 natural interpretation removes any core rule". That would be a theorem about the method, not about Collatz. It needs a cluster and DRAT logging; the 160–500 s cubes here only timed out.
- **A cheap benchmark for any future automated idea: the {1,7,x} mod 16 family.**
  - x ∈ {9, 11}: proved here at d = 4. x = 3: partial.
  - x ∈ {5, 13, 15}: positive entropy.
  - A method that proves x = 13 by removing a core rule would be the first positive-entropy pointwise theorem in this family.

## Sources
- [pre] E. Yolcu, S. Aaronson, M. Heule, "An automated approach to the Collatz conjecture", arXiv 2105.14697 (PDF opened). The journal version, J. Autom. Reasoning 67 (2023), was not opened. Used from the paper:
  - the order encoding;
  - the parallel CaDiCaL runs on shuffled clauses;
  - the search up to dimension 7 with at most 8 coefficient values;
  - Conjectures 4.11–4.14 and Theorems 4.9–4.10;
  - "thousands of CPU hours" for S1/S2 without interpretations;
  - the conclusion: "it might still be the case that there exist no such interpretations to establish the termination of the Collatz system T".
- [code] github.com/emreyolcu/rewriting-collatz: prover/, relative/*.srs, proofs.sh, subsystems.log; downloaded and read 24 Dec 2026. CaDiCaL rel-1.5.2 and kissat 4.0.5 from github.com/arminbiere.
- [pre] B. Konev, A. Lisitsa, "A SAT attack on the Erdős discrepancy conjecture", arXiv 1402.2184 (PDF opened): length 1160 found; 1161 UNSAT with a DRUP certificate of about 13 GB.
- [pre] M. Heule, M. Scheucher, "Happy ending: an empty hexagon in every set of 30 points", arXiv 2403.00737 (abstract opened).
- [mem] T. Tao, arXiv 1509.05363 (the general Erdős discrepancy proof), as cited in ai/AI_METHODS.md; not opened.
- Internal: ai/BRIEF.md, ai/AI_METHODS.md, deep/ranking.md (and ranking/mi_search.py with its outputs), deep/frontier.md, deep/frontier/hplus.py.
