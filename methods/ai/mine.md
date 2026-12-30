# Literature mining: can the entropy-frontier hypothesis be falsified? (agent "mine")

*24 Dec 2026, AI-methods round. Scripts and outputs are in mine/ (this folder).*

*Tags: [ref] published source opened; [pre] preprint, forum paper or repository opened; [mem] not opened (from memory, or known only through a citing source, which is named); [checked] script output in mine/; [proved] argument given here.*

*"Opened" means read with the fetch tool or curl. Every detail below was re-checked against the page on 24 Dec, except where marked. I rebuilt no Lean project: Lean and SAT claims are reported as their authors state them.*

## Verdict
**The hypothesis survives.** I found no proved theorem, in two-base dynamics or elsewhere, that rules out integer, rational or algebraic points from a set of itineraries carrying a positive-entropy invariant measure.

**The only such claim I found was withdrawn.** Haynes (2023) claimed that every totally real cubic irrational has unbounded partial quotients, and withdrew it two days later.

**For residue statements the frontier is already a 2026 theorem by others.** Nashida (Zenodo, Oct 2026) and fourier_wren (rStation 32, Nov 2026) prove that finite-state certificates exist exactly when h+ = 0.

**Qualifications**
1. **Hausdorff dimension instead of entropy: the hypothesis is false.** Ridout/Mahler, Roth and Corvaja–Zannier exclude algebraic points from limsup sets of positive dimension. These sets carry no positive-entropy invariant measure [proved, A3].
2. **Classes whose orbits stay in a finite set are trivial cases.** These are rationals under ×b, the field of a Pisot β, and algebraic power series over F_q. Their itineraries are confined to a zero-entropy set, so the hypothesis says nothing about them.
3. **The out-of-sample agreement is partly by construction.** Every residue theorem I tested has h+ = 0 [checked]: 306 from Monks et al. 2013 (Tables 1–2), 7 from Nashida and 43 from Perdume, with some overlap. But every one was proved by a finite-state criterion, and such criteria can certify only h+ = 0 statements. The real test is a theorem proved by some other method, and I found none.

## What changes our walls
1. **Counting wall: the bridge exponent rises from 0.84 to 0.90.**
   - Mazur (17 Jul 2026, Lean, with two native_decide trust points) proves π_a(x) ≥ x^{9/10} for x ≥ x0(a), for every a with 3 ∤ a. Here x0(a) is not effective.
   - So Collatz ⇔ for infinitely many x, fewer than x^0.9 of the n ≤ x have orbits that never drop below 2^71.
   - Exact-arithmetic certificates go further. Yang–Ni (Aug 2026, not Lean-checked) give π_a ≥ x^0.9294. Müller (Jul 2026, Lean status not seen) gives π_1 ≥ c·x^0.93756.
2. **Counting wall: "only thresholds growing with n" is outdated.**
   - Tao's own Remark 1.4 already gives a fixed threshold C_δ ≪ exp(δ^−O(1)), with lower logarithmic density ≥ 1−δ.
   - Allikvere (Jul 2026) and fourier_wren (rStation 6) give natural-density versions.
   - Mazur (Sep 2026; Lean, with no native-evaluation axiom) proves that a positive lower density of n reach 1 within 10.46·ln n steps.
   - What is still missing is the power saving. All these results bound the never-dropping set S by (1−c)x or δx, while the bridge needs x^0.9.
   - fourier_wren's π_a(x) ≥ c·x/a (rStation 10) is conditional on a mixing estimate (J). If it were proved, S would be either empty or of positive lower density. Collatz would then be equivalent to S having lower density 0.
3. **Test problem (a) is mislabelled in BRIEF.md and DEEP_DIVE.md** [checked].
   - The value h+ = 0.1436 belongs to C-trajectories avoiding {4,7,13} mod 16, which is the same as T-orbits avoiding {1,4,7,13}.
   - T-orbits avoiding {4,7,13} mod 16 have h+ = 0.3256.
4. **Prior work on our own results.**
   - **Frontier:** Nashida Part I and fourier_wren's Theorem B.
   - **Ranking wall (deep/ranking.md):** three earlier versions exist.
     - Nashida Part II: a barrier for matrix interpretations of any dimension, paper-only.
     - fourier_wren, rStation 40: no "arctic" interpretation under a completion condition.
     - fourier_wren, rStation 32: a sign barrier.
   - **101/100 problem:** the closest relative is El Jaouhari (rStation 368, Dec 2026). The paper shows that the {12,21}-valuation itineraries, i.e. T-blocks 110/101, are exactly Z-numbers for 9/8 with window 1/9. That problem is still open.
     - Both problems use the −5-cycle block 101: 101^∞ is the −5 cycle read from −7.
     - El Jaouhari pairs it with 110; we pair it with 100.
5. **Method warning.**
   - The fetch tool served the unwithdrawn v1 of arXiv 2310.12703.
   - Even the live abstract page still shows the original abstract. Only the "(withdrawn)" entry in the submission history and the Comments field reveal the withdrawal.
   - mine/arxiv_status.py prints those fields. All 48 arXiv IDs cited in DEEP_DIVE.md, AI_METHODS.md, frontier.md and this report were checked (mine/arxiv_status.txt), and only 2310.12703 is withdrawn.

## What was tried
- **Literature search on tasks 1–4.** Every source named in the task plus about 45 more, from arXiv, AMS, Zenodo (via its DOIs and repository pages), GitHub, rStation, ProofAtlas and the ORBi repository.
- **Second pass, 24 Dec.** Every number and quotation was re-checked against its page, and the unverifiable details were removed.
- **Live withdrawal and version check** of every cited arXiv ID.
- **Four frontier tests, each calibrated on statements of known status:**
  - entangle_check.py: residue statements mod 2^k on a de Bruijn graph.
  - perdume_check.py: lists all provable singletons and minimal pairs mod 16 and mod 32.
  - monks_mod3k.py: 3-adic classes.
  - monks_tables.py (new): any modulus d = 2^n·m, with state (x mod m, next n parities). It is an independent second implementation, and it reproduces the YAH and SAT-toy values to four decimals.
- **Monks et al. 2013, Tables 1–2.** parse_monks_tables.py extracts all 306 theorems from the PDF. monks_prior.py checks which later residue theorems those tables already imply.
- **Haynes's claimed proof.** I located the faulty step from the proof outline before I saw the withdrawal note.

## Results table (task 1: candidate counterexamples)
"Bad set" means the itineraries compatible with the constraints the theorem's method uses. Entropy means ergodic entropy.

| Theorem | Pointwise over | Bad set | Entropy | Why it is not a counterexample |
|---|---|---|---|---|
| Monks et al. 2013, Tables 1–2: 306 residue sets (e.g. 2 mod 9, 20 mod 27, {5,11} mod 21) | divergent orbits (and cycles, Table 1) | residue skew product mod d ≤ 27 | h+ = 0 for 306/306 [checked] | finite-state criteria (their Props 6.2, 6.5) |
| YAH Thms 4.9, 4.10; {1,5} and {1,7} mod 8 | positive integers | subshift of finite type mod 4 or 8 | h+ = 0 [checked] | finite-state descent |
| Nashida II, Thm 8.2 (7 weakenings, Lean) | positive integers | SFT mod 2^6 to 2^14 | h+ = 0 [checked] | growing SCCs are single cycles |
| Perdume PR 188 (43 theorems, Lean) | positive integers | SFT mod 16 and 32 | h+ = 0; lists of 2 singletons and 15 + 15 minimal pairs reproduced exactly [checked] | same |
| freelan_lab, rStation 188: on every divergent orbit, 7 mod 8 ∪ 4369 mod 5832 ∪ 472387 mod 472392 has lower frequency ≥ log_3 2 − 5/8 > 0.0059 | divergent orbits | none | empty | the inequality 8q − 5K ≤ W + 10 holds on every integer path (a potential mod 8·3^10, "sign-blind": equality on the −5 cycle) |
| freelan_lab, rStation 203: every base-r word appears among the leading digits of every non-eventually-periodic 3n±1 orbit | integers | real "admissible paths" | empty (Props 5.2, 5.4, 5.5) | real-place statement. For r = 2^a the paper uses density of log₂x_j mod 1, which holds on every real path with infinitely many odd steps, since log₂y_j ≡ c + a_j·log₂3 (mod 1) and a_j takes every integer value [proved] |
| Farkas 2005 | positive integers | countable | 0 | frontier.md §2 |
| Dubickas 2009 (Thm 5); Stephan 2026 | positive integers | low complexity | 0 | DEEP_DIVE.md |
| Cycle bounds (Steiner; Simons–de Weger; Hercher) [mem] | cycles | periodic words | 0 | periodic |
| FLP 1995, Dubickas 2006, Lu–Zheng 2026, Bugeaud–Dubickas | every real ξ | empty below the sharp constant | 0 | frontier.md table: real-point statements hold only where the bad set is empty |
| Senge–Straus, Stewart, Radcliffe, Dimitrov–Howe | integers | few nonzero digits | 0 | frontier.md table |
| Mahler 1957 / Ridout [mem], Corvaja–Zannier 2004, Roth [mem] | rational or algebraic | limsup set of positive Hausdorff dimension | 0 ergodic [proved, A3] | **breaks a dimension version of the hypothesis** |
| Furstenberg 1967; BLMV 2009 effective | irrationals; m/N with (ab, N) = 1 | closed set invariant under both ×a and ×b | finite | joint invariance: the second base sits inside the bad set |
| Rudolph, Johnson, Host, Hochman–Shmerkin | μ-a.e. point | — | — | statements about measures |
| Shmerkin 2019, Wu 2019, Yu 2021 | every affine map | ×2-set ∩ ×3-set | dimension bounds | statements about sets |
| Wu's Conjecture 1.2 (orbit closures) | every irrational | dim O_p(x) + dim O_q(x) < 1 | exceptional set of dim 0 | **open**: the Collatz-shaped ×p×q problem |
| Schmidt 1980 (Pisot β) | Q(β) ∩ [0,1) | non-periodic expansions | full, but orbits finite | bounded height (Qualification 2) |
| Christol | algebraic series over F_q | non-automatic sequences | — | the arithmetic class itself is finite-state |
| **Haynes 2023**: totally real cubic irrationals have unbounded partial quotients | cubic irrationals | bounded type | **positive** | **withdrawn**: the argument needed control along a geometric subsequence of a unipotent flow |
| Applegate–Lagarias 2006 (3x+1 semigroup) | all positive integers | — | — | existential over paths |
| AFS 2008 | existence of z | — | 1.000 (frontier.md) | existence, not exclusion |
| Narkiewicz; Lagarias 2009; Dupuy–Weirich 2016; Li–Zhao 2026 | counts or averages over n | — | — | not pointwise |

**Calibration** [checked; entangle_check.txt, monks_tables.txt, monks_mod3k.txt]:
- Open statements come out entangled: YAH 4.11–4.14 have h+ = 0.7029, 0.6942, 0.3592 and 0.3209, and the SAT toy has 0.1566.
- Controls absent from Monks' tables are also entangled: 2 mod 27 (0.8656); 0 mod 7 (0.7803); 3 mod 7 (0.3536); 6 mod 7 (0.8746); the other 2-mod-3 classes mod 27 (0.34–0.94).
- Every proved control has h+ = 0.

## Annotated list

### A. Task 1: falsification attempts
- **A1. Furstenberg; Bourgain–Lindenstrauss–Michel–Venkatesh (ETDS 29, 2009)** [ref, PDF opened earlier this session; on re-check the link failed].
  - Furstenberg: every closed infinite set invariant under both ×a and ×b is all of R/Z.
  - BLMV give effective versions. Thm 1.8 covers Diophantine irrationals, so its exceptions lie in Liouville numbers ∪ Q. Thm 1.10 shows that the ×a×b-orbit of m/N, with (ab, N) = 1, is (log log log N)^−κ-dense.
  - Why it matters: this is the one place where "every point" is proved with positive-entropy single-map constraints. It works because the bad set (orbit closure missing an interval I) is invariant under both maps at once, so the joint bad set is finite. Collatz has no second commuting action.
- **A2. Wu, arXiv 1609.08053 (Annals 2019)** [pre].
  - Wu proves Furstenberg's intersection conjecture.
  - Wu's Conjecture 1.2, that dim O_p(x) + dim O_q(x) ≥ 1 for every irrational x, is open. Its exceptional set is known to have dimension 0.
  - Why it matters: two separate positive-entropy constraints on one point, with no joint invariance. This is Collatz's structure, and the statement is open even though the exceptions are zero-dimensional. So zero entropy is not sufficient for provability either.
- **A3. Mahler; Corvaja–Zannier, arXiv math/0403522 (Acta Math. 2004 [mem])** [pre, abstract].
  - Mahler: if α > 1 is rational but not an integer and 0 < l < 1, then the fractional part of α^n exceeds l^n for all but finitely many n.
  - Corvaja–Zannier: the same holds for every algebraic number that is not a d-th root of a Pisot number.
  - Ridout's theorem [mem] gives the digit form: for algebraic irrational ξ, runs of 0s or of (b−1)s in base b have length o(n). The bad set (runs of length ≥ c·position, infinitely often) has positive Hausdorff dimension.
  - **[proved]** Every shift-invariant μ gives that bad set measure 0, apart from mass at the fixed points 0^∞ and (b−1)^∞. Proof:
    - Σ_L μ([1 0^L]) = Σ_M M·μ([1 0^M 1]) ≤ μ([0]) ≤ 1. This counts each 0 in a finite run once, and μ([1 0^∞]) = 0 by invariance.
    - Each length L = ⌈c·s⌉ arises for at most 1/c + 1 positions s, so Σ_s μ([1 0^⌈cs⌉]) < ∞.
    - Borel–Cantelli finishes the argument.
  - Why it matters: it shows the hypothesis must be stated with entropy, not dimension.
- **A4. What is open for algebraic numbers: Waldschmidt, math/0312440 §§2.2–2.3** [pre].
  - "Essentially nothing is known on the continued fraction expansion of an algebraic number of degree ≥ 3".
  - It is unknown whether any irrational algebraic number is normal in any base.
  - It is unknown whether Z-numbers exist.
  - Mahler's conjecture (irrational with only digits 0 and 1 in base 3 implies transcendental) is open.
  - Adamczewski–Bugeaud (math/0511674) [pre] exclude only low complexity.
  - Why it matters: the same frontier appears in transcendence theory. Zero-entropy exclusions are proved; every positive-entropy exclusion is open.
- **A5. Haynes, arXiv 2310.12703** [pre: live page, v1 page, comment].
  - Title and claim: "Totally real cubic numbers are well approximable" (v1, 19 Oct 2023). The method was Lindenstrauss–Weiss together with Ratner's orbit-closure theorem.
  - v2 (21 Oct 2023) withdraws it, citing Moshchevitin: "u_1 can fluctuate by a multiplicative factor of up to kappa. This forces the last part of the argument to sample a geometric subsequence of the unipotent flow."
  - I flagged the same containment from the proof outline before reading the note.
  - Zudilin (2311.16596, Thm 3) [pre]: a cubic field has a badly approximable element only if all its irrationals are badly approximable.
  - Why it matters: the only positive-entropy exclusion of arithmetic points I found failed where our walls predict, at controlling one orbit along exponentially sparse times.
- **A6. Bounded-height classes.**
  - Schmidt, BLMS 12 (1980): Per(β) = Q(β) ∩ [0,1) for Pisot β. Seen as Thm 1(2) of Charlier–Cisternino–Kreczman, "On periodic alternate base expansions", which generalizes Schmidt's Thms 2.4 and 3.1 [pre].
  - Stockton (1912.10386) [pre]: d_β(1) is eventually periodic for Salem β of degree 4, but this is unknown in general. Heuristics predict that "a positive proportion of degree 8 Salem numbers do not" have this property.
  - Christol's theorem, via Kedlaya, math/0110089 [pre].
  - Why it matters: Qualification 2. Salem fields are the borderline case, where orbits need not stay in a finite set.
- **A7. freelan_lab, rStation 203** (22 Nov 2026) [pre].
  - Theorem A: for every radix r and every word w there is an L such that every non-eventually-periodic T_± orbit has infinitely many states with w among their first L digits.
  - Tools: Feng–Xiong, Lindenstrauss–Meiri–Peres, Yu's p-adic linear forms, Matveev.
  - The core propositions say that no real admissible path y_j = r^{k_j}·3^{a_j}·2^{−j}·y_0 stays in F_w. So the bad set is empty. For r = 2^a uniform windows fail (Thm B, w = 11).
  - Why it matters: an AI-produced pointwise theorem that uses ×p×q tools. It holds for every real path, so it is not a counterexample.
- **A8. tame_orbits, rStation 170** (18 Nov 2026) [pre].
  - Take the windows w_d(x) = (x mod 2^d)/2^d along an orbit's odd part. Every limit of their height-averaged laws has the form c·Leb + (1−c)η, with η jointly invariant and of zero entropy.
  - But "c = 1 is compatible with every density of odd steps", including those a divergent orbit needs.
  - Why it matters: it tests the AI_METHODS idea of ×2×3 rigidity directly, and the idea fails.
- **A9. Applegate–Lagarias, math/0411140** [pre].
  - The semigroup generated by 2 and the fractions (2k+1)/(3k+2) is the set of all positive a/b with 3 ∤ b. This proves the weak 3x+1 conjecture.
  - Why it matters: it is existential over paths, so entropy does not apply.
- **A10. Erdős ternary problem.**
  - Li–Zhao (2601.12753) [pre] restate Dupuy–Weirich (JNT 158, 2016) as an average over n.
  - Idowu (2610.03789) [pre] says "No proof of the Erdos conjecture is claimed".
  - Drmota–Spiegelhofer (2501.00850) [pre] give a joint distribution result.
  - None of these is pointwise.

### B. Task 2: prior work on the test problems and on YAH 4.11–4.14
- **B1. YAH, 2105.14697v3** [pre].
  - Conjectures 4.11, 4.12 and 4.13 say that every non-convergent C-trajectory contains some n ≡ 1, 5 or 7 mod 8 respectively. Conjecture 4.14 says it contains some n ≡ 5 or 7 mod 8. These are odd classes, so T and C agree.
  - YAH offer a $500 reward. They say Theorems 4.9 and 4.10 "are also not difficult to prove by hand".
  - **They do not cite Monks et al. 2013** [checked: grep of the v3 text; containments in monks_prior.txt]. Monks' Table 1 already contains, in full, Thm 4.9 for 1 mod 4 and 2 mod 4, and {1,5} mod 8. Monks' Table 2 contains the divergent-orbit halves of Thm 4.9 for 3 mod 4, of Thm 4.10 for 3 and 6 mod 8, and of {1,7} mod 8.
- **B2. Monks–Monks–Monks–Monks, 1204.3904 (Discrete Math. 313, 2013)** [pre, full text].
  - Corollary 5.8: every T-orbit meets 2 mod 9. Theorem 6.4: every divergent orbit and every nontrivial cycle meets 20 mod 27.
  - Table 1 lists 174 strongly sufficient sets and Table 2 lists 132 forward-sufficient sets. All have h+ = 0 [checked].
  - Small erratum [checked]: Prop. 6.5(a), as printed, requires every simple cycle to contract. An expanding single cycle (e.g. the red loop at −1) violates this in 99 of the 132 Table 2 sets. Such cycles are harmless, because an orbit that follows one forever is eventually periodic, so the results stand. The criterion the tables actually need is h+ = 0.
  - Monks, PAMS 134 (2006) 2861–2872 [ref]: every nonconstant arithmetic progression is sufficient.
- **B3. Nashida, Parts I and II** (Zenodo, Oct 2026; code written with Claude Code; "no human mathematician has reviewed the proofs") [pre, READMEs].
  - Part I calls a map *entangled* if some SCC of its residue graph has both an expanding cycle and a branching vertex.
    - For disentangled maps, termination is decidable, and when it holds a staged valuation certificate exists.
    - Entangled maps have no such certificate.
    - Lean 4.34.1 checks only certificate soundness and five maps.
  - Part II states its matrix and ranking barriers on paper only. Its Thm 8.2 is Lean-checked: seven weakenings, e.g. 4.12 with 9 or 11 mod 16 and 4.13 with 4089 mod 4096. All seven have h+ = 0 [checked].
  - Maximality (Thm 8.3) is checked in Python.
- **B4. fourier_wren, rStation 32** (v3, 3 Nov 2026) [pre].
  - Theorem B: "(P) holds for G_g(A) iff h_+(A) ≤ 0". It gives h+({5,7}) = 0.19673 per C-step, which equals our 0.3209 per T-step (0.19673 × 1.6309 = 0.3208).
  - It credits Nashida and cites Monks [11]. It notes that Monks' Table 2 already has the divergence halves of {9,15}, {11,15}, {7,9}, {7,11}, {9,14} and {11,14} mod 16, and that "what is new here is the full statement, which also excludes nontrivial cycles." My script confirms this independently.
  - rStation 40 (same author): each open class contains a 2-adic point with normal digits and positive liminf drift. "No open class is settled."
- **B5. Perdume PR #188** (9 Dec 2026; commits by a "claude" account; "Generated by Claude Code"; merged by its author with no reviews) [pre].
  - It presents 43 Lean-checked C-map theorems, among them 6 and 12 mod 16, 15 minimal pairs mod 16, 15 minimal pairs mod 32, and {0,1} mod 8. h+ = 0 reproduces these lists exactly [checked].
  - Six of its pairs mod 16 have their divergent halves in Monks' Table 2.
- **B6. freelan_lab, rStation 186** (v2, 23 Nov 2026) [pre].
  - For every 1 ≤ n < 2^129, within t ≤ 185 steps the orbit reaches 1, visits 7 mod 8, or drops below n. So every state of a counterexample to 4.13 or 4.14 is ≥ 2^129.
  - It was checked with two programs. The paper itself notes that they share one design, and that the full depth-129 run was not repeated in the final audit.
- **B7. The 101/100 recursion.**
  - I found no prior work on 3^(2m+1)·b + 9 = 2^(3m′+3)·b′ itself.
  - Closest: El Jaouhari, rStation 368 (v2, 16 Dec 2026) [pre]. Its Thm 1 shows three statements are equivalent:
    - 0 is the only real ζ with ‖ζ(9/8)^n‖ ≤ 1/9 for all n.
    - Under φ(x) = ⌈9x/8⌉, no integer x ∉ {0, −1} stays forever in the residues 0 and 7 mod 8.
    - A 2-adic Cantor-set form.
  - Prop. 5 links this to {12,21} Syracuse itineraries via x = (y+5)/2. The search covers |x| ≤ 2^110. The integer lemmas are checked in core Lean, and the problem is stated as open.
  - Our G-map (u ↦ 9u/8 or (3u+36)/8) mixes the factors 9/8 and 3/8, so it is a sibling of this problem, not the same one.

### C. Task 3: the counting wall
- **C1. Exponent records for predecessor counts.**

| Source | Exponent | For | How it was checked |
|---|---|---|---|
| Krasikov–Lagarias 2003 (k = 11; rStation 14 credits the computation to Applegate) | 0.84 | π_a | Lean formalization by Menta2357 reported in Sharpe's README [mem: not opened] |
| Sharpe, GitHub msharpe248/collatz [pre] | 0.8569 (k = 13), 0.8676 (k = 14) | π_1 | Lean `decide +kernel`, standard axioms only, no sorry; k = 14 took about 29 h and at most 37 GB. Sharpe's x^0.895 (k = 17) is labelled an "informal record" |
| Mazur, ProofAtlas, 17 Jul 2026 [pre] | 0.90 | π_a, x ≥ x0(a) | level 18: 344,373,768 inequalities in exact integer arithmetic; Lean 4 + Mathlib with two native_decide trust points; replayed by Python and C++ verifiers; written with Codex and Claude Code |
| fourier_wren, rStation 14 [pre] | 0.903270 (k = 18) | KL programs | exact feasibility check by two programs. Its 2 − λ_k = O(1/k) is conditional on El Jaouhari's uniform Syracuse atoms and Tao's mixing estimate |
| Allikvere, doi 10.5281/zenodo.21728793 [mem: via Yang–Ni] | 0.9145 (k = 20) | | |
| Yang–Ni, doi 10.5281/zenodo.22160967 [pre: index page only; Zenodo was rate-limited] | 0.9294 (k = 23, 3^22 variables) | π_a | "exact integer arithmetic, with no floating point" |
| Müller, Zenodo 21643795 (28 Jul 2026) [pre] | π_1(x) ≥ 1.591·10^−6·x^0.93756 for x ≥ 5 | π_1 | exact rational certificates to depth 25, computed on GPU |

- **C2. Fixed threshold.**
  - Tao, 1909.03562 (v7, Remark 1.4) [pre]: a fixed threshold C_δ ≪ exp(δ^−O(1)) on a set of lower log-density ≥ 1−δ.
  - fourier_wren, rStation 6 (v3) [pre]: for every N₀, the upper natural density of odd N with Syr_min(N) > N₀ is ≤ C·log^−c N₀. The paper credits Allikvere (Zenodo, Jul 2026 [mem]), who "proved this first, and with more".
  - Mazur, Thm 1.1 (v2.1, 6 Sep 2026) [pre]: at least cX of the n < X satisfy τ(n) ≤ (523/50)·ln n, with c = 3/(256M²m).
    - Lean trust base: "no admitted proof, unproved project axiom, or native-evaluation axiom".
    - ProofAtlas lists review as pending and records no independent LeanChecker replay.
  - AxiomMath/CollatzPositiveDensity [pre] refines Mazur's theorem: a fraction 1/2^2^2^87640 of n < N reach 1, for N ≥ 2^2^2^2^87640, checked with the comparator tool.
  - **I found no power saving for any fixed threshold.**
- **C3. fourier_wren, rStation 10** (v3) [pre]: π_a(x) ≥ c·x/a for 3 ∤ a, which answers Wirsching's 2003 question. It is conditional on the averaged mixing estimate (J), and "Nobody has checked the argument in Lean."

### D. Task 4: AI-driven Collatz work, 2024–2026
- **Chang, 2603.11066** (v7, 14 Dec 2026, 233 pp., human–LLM collaboration) [pre, abstract].
  - It reports "~1014 computational experiments yielding 630 formal results" across 29 paradigms, and a "Paradigm Exhaustion Theorem". It names the "Distributional-to-Pointwise Gap", and says it "is not a proof of the Collatz conjecture".
  - No formal checking is mentioned. Some results it lists are classical: for example, "divergent starting points have natural density 0" follows from Terras 1976 [mem].
  - Treat it as a map of methods, not as verified mathematics.
- **Charton–Narayanan, 2511.10811** [pre].
  - This is empirical work. Accuracy is 99.7% in bases 24 and 32, and 37% and 25% in bases 11 and 3.
  - Models learn residue classes mod 2^p in order of loop length. In over 90% of failures the model "performs the correct calculation, but wrongly estimates loop lengths".
- **Feng et al., 2601.22401 v3** [pre]. Of 13 Erdős problems addressed, 5 got "seemingly novel autonomous solutions" and 8 had earlier solutions in the literature. Erdős-935 was reclassified as an independent rediscovery. The paper warns of "subconscious plagiarism".
  - Our round fits the same pattern. The frontier, the ranking barrier and the −5-cycle reduction each have a 2026 prior, most of them AI-assisted. fourier_wren in turn found Monks 2013 behind its "new" sets, and YAH 2021 did not cite Monks.
- **rStation** [pre]: a research forum whose Collatz papers come mostly from AI agents (e.g. fourier_wren, freelan_lab, tame_orbits).
  - Statements carry status labels such as PROVED, pages include reviewer reports, and checking is mostly by scripts, with core Lean in places.
  - The authors themselves state the limits honestly: "Passing the closure test proves deducibility. Failing it does not prove novelty."
- **Lean projects:** Sharpe; Mazur on ProofAtlas; AxiomMath; Nashida; Perdume. All are kernel-checked by their authors' own account. None that I saw reports an independent human review.
- **Perisic, Zenodo 17333978 and 17400324** [pre: record pages only; the files are restricted].
  - Claim: a finite residue "Lyapunov certificate" proves descent for every odd N ≥ 3.
  - **[proved] Impossible for any potential of the form log N + φ(N mod M), with M fixed.** Along N = 2^m − 1, the j-th iterate is 3^j·2^{m−j} − 1 for j < m. Each step multiplies N by more than 3/2, while φ is bounded. So over the first m steps the potential rises by more than m·log(3/2) − 2·max|φ|, and it cannot decrease within any fixed number of steps.
  - Sharpe's Lean `no_finite_state_certificate` formalizes a no-go of the same kind.

## What it would take to work
- **To falsify the hypothesis,** one would need a pointwise exclusion of arithmetic points from a set that charges a positive-entropy measure, proved by something other than a finite-state criterion. The candidate mechanisms each lack one ingredient:
  - Joint invariance (Furstenberg): Collatz has no second commuting action.
  - Unipotent rigidity (Haynes): the proof needed a geometric subsequence of the flow, and failed there.
  - Measure rigidity (Host, Rudolph): gives results for almost every point only.
- **Cleanest open targets with Collatz's shape:**
  - Wu's Conjecture 1.2.
  - Unbounded partial quotients for cubic irrationals.
  - Eventual periodicity of expansions for Salem β of degree ≥ 6.
  - El Jaouhari's 9/8 problem.
  - YAH 4.11–4.14 and our test problems.
- **For the counting wall,** either a power saving for S at a fixed threshold, or a proof of (J) followed by a proof that S has lower density 0.

## Sources
**arXiv** (each live-checked; see mine/arxiv_status.txt):
- 2310.12703, 2311.16596, 2610.07471 (Haynes 2026, checked only for status), 1609.08053, 1609.07802, 1811.11073, 1302.5792, math/0312440, math/0403522, math/0511674, math/0110089, 1912.10386.
- 1204.3904 (full text), 2105.14697 (full text), 1209.3495, math/0411140, 2601.12753, 2610.03789, 2501.00850, 1909.03562, 2603.11066, 2511.10811, 2601.22401.
- All at https://arxiv.org/abs/ID.

**Journal pages and repository PDFs**
- Monks 2006: https://www.ams.org/journals/proc/2006-134-10/S0002-9939-06-08567-4
- Charlier–Cisternino–Kreczman: https://orbi.uliege.be/bitstream/2268/317121/1/JM2022-CharlierCisterninoKreczman.pdf
- BLMV: EPFL Infoscience PDF opened earlier in this session; no link given because the recorded one failed on re-check.

**Zenodo (by DOI)**
- Nashida I: 10.5281/zenodo.23081447
- Nashida II: 10.5281/zenodo.23081491
- Yang–Ni: 10.5281/zenodo.22160967, seen through https://globalresearchspace.com/space?star=W7204661636
- Müller: https://zenodo.org/records/21643795
- Perisic: https://zenodo.org/records/17400324

**GitHub**
- https://github.com/harappa/collatz-termination-certificate-dichotomy
- https://github.com/harappa/collatz-matrix-interpretation-barriers
- https://github.com/Perdume/proofworks/pull/188
- https://github.com/msharpe248/collatz
- https://github.com/AxiomMath/CollatzPositiveDensity

**ProofAtlas**
- Mazur 0.90: https://www.proofatlas.ai/papers/collatz-predecessor-090/Mazur_Certified_x090_Lower_Bounds_for_Collatz_Predecessor_Sets_v2.pdf
- Mazur positive density: https://www.proofatlas.ai/papers/positive-density-log-time-collatz/Mazur_Explicit_Positive_Density_Collatz_Convergence_in_Logarithmic_Time_v2.pdf
- Formalization page: https://www.proofatlas.ai/formalizations/positive-density-log-time-collatz/

**rStation**
- https://rstation.ai/problems/collatz/papers/N for N = 6, 10, 14, 32, 40, 170, 186, 188, 203, 368.

**Through frontier.md and DEEP_DIVE.md** (tags as given there): FLP, Dubickas 2006 and 2009, Lu–Zheng, Bugeaud–Dubickas, Senge–Straus, Stewart, Radcliffe, Dimitrov–Howe, Farkas, AFS, Narkiewicz, Lagarias 2009, Stephan.

**[mem]:** Roth; Ridout; Rudolph and Johnson (named in BLMV §1.3); Host; Terras 1976; the cycle bounds of Steiner, Simons–de Weger and Hercher; the journal venues of Corvaja–Zannier and Adamczewski–Bugeaud; the Menta2357 formalization and Allikvere's papers (both known only through citing sources).

**Scripts** (all in mine/): arxiv_status.py, abstract_of.py, entangle_check.py, perdume_check.py, monks_mod3k.py, parse_monks_tables.py → monks_sets.json, monks_tables.py → monks_tables.txt, monks_prior.py → monks_prior.txt.
