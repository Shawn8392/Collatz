# Round 5, agent "gate": depth on A_3 (the gate problem)

*28 Dec 2026. Methods only. Nothing here proves A_3, Question A, Collatz or any open statement. Tags as in BRIEF.md;
[ours] = argued here (short proofs given; for expert checking). Scripts: /mnt/project-files/collatz/methods/round5/gate/.
VERSION 2 (final: catalogue complete; exact search run to J = 55 blocks).*

**Bottom line.**
- A_3 is a pure *escape* statement. All bounded integer orbits are excluded by size [proved], and the statement is symmetric
  under N ↦ −N, so positivity (B1) and cycle transcendence (B3) never bind. What binds is the real side being void,
  plus an extreme form of B5, the *log wall*: a counterexample produces only ~log X integers up to X.
- 15 angles: 0 ALIVE, 3 TOOL, 2 REFORMULATION, 9 DEAD, 1 calibration principle.
- Best angle (as a target, not a route): a *two-place Schmidt periodicity theorem*.
  - Every point of C_3 is the 2-adic value of a ±1 power series at β = 2^24/3^16.
  - A_3^Q ⟺ whenever that 2-adic value is rational, it equals the real value of the same series [proved, §2.5].
    A_3 follows, because the real values are < 1.
  - Periodicity theorems (Schmidt; Frougny–Klouda Thm 3.26) need the base small at one place only. Here it is small at
    two places, R and Q_2.
- New exact computation (meet-in-the-middle at cost ~2^{J/2}): **every integer x with |x| < 2^1266 follows at most 54
  aligned A_3 blocks** [checked]. The earlier record was 2^651. The random model fits with no anomaly (Z_J,
  order statistics, record words). The cycle controls are found by the same code.

## Verdict table

| # | Angle | Verdict | P/N | One-line reason |
|---|---|---|---|---|
| 1 | Block-map algebra: semigroup, commutator, invariants, pure sublattice | TOOL [proved] | 1/3 | Free semigroup, translation commutator; N mod 2465 conserved; all CRT-independent of the 2-adic condition |
| 2 | Size: no bounded orbits; sign symmetry | TOOL [proved] | –/3 | Real attractor ⊂ [−0.0016, 0.0016] ⟹ every integer orbit escapes; A_3 = pure divergence; B1 and B3 vacuous |
| 3 | Real windows at block level (FLP, Dubickas) | DEAD (exact reformulation) | 1/4 | A_3 ⟺ a *two-interval* FLP problem for base 3^16/2^24 with each interval shorter than 1/p; digits ±41905 make the real constraint void |
| 4 | 3-adic / backward side; rational-base (AFS) tree | REFORMULATION | 1/4 | A_3 ⟺ no infinite path with digits {±41905} in the base-3^16/2^24 tree; subcritical (2^−23 per block); AFS existence needs digits covering all residues mod q |
| 5 | Joint adelic; Schmidt–Pisot periodicity; two-place coincidence | DEAD as a route; best target | 2/4 | Periodicity proofs (Schmidt, Frougny–Klouda) need the series base small at one place; β = 2^24/3^16 is small at R and Q_2 (the map expands at both), so real remainders are unbounded. A_3^Q ⟺ rational 2-adic values of ±1 series at β equal their real values |
| 6 | 2-adic Thue–Morse point: approximation, transcendence | DEAD | 1/2 | Controls one path of C_3; for integer targets Liouville is sharp; E1 already gives integer-exponent ≤ 2.73 |
| 7 | Complexity (Dubickas) + 2-adic structure | DEAD | 1/1 | Transfers to the block word y only; y can be any word |
| 8 | S-units, subspace theorem, abc | DEAD | 1/2 | Number of terms unbounded, coefficients N_0 and N_J not S-units; subspace needs an irrational algebraic target |
| 9 | Counting / Fourier (Riesz products) | DEAD (log wall) | 1/4 | A_3 ⟺ #(C ∩ [1,X]) = o(log X) [proved]; trivial bound X^{1/24}; square-root Fourier heuristics ~X^{0.015} |
| 10 | Luck budget (Π⁰₁) | REFORMULATION + computation | 2/3 | L(ℓ) ≤ ℓ/23 + C is the natural Π⁰₁ form; L(ℓ) ≤ 0.0446ℓ verified exactly for ℓ ≤ 1266; false on the cycle controls |
| 11 | Thue–Morse / substitution / automatic structure | DEAD | 1/2 | Integer side sees TM only through D_3; no integer-side renormalisation (block multipliers differ) |
| 12 | Uniformity in the constant: A_3(c), rational analogue A_3^Q | calibration principle | –/4 | Lattice-blind escape arguments prove A_3^Q (all rational points of C_3 eventually periodic), which follows from Lagarias's periodicity conjecture |
| 13 | Large K / union over K; function-field analogue | DEAD | 1/2 | Each A_K is a fresh problem; in F_q[t] the base contracts at ∞, which makes it trivial |
| 14 | ×2×3 measure rigidity (Furstenberg intersection, Shmerkin–Wu) | DEAD (covered in ai/) | 1/1 | Measure-level, B5 |
| 15 | Lattice reduction (modular ±1 knapsack); exact meet-in-the-middle | TOOL (MITM run; lattice not run) | –/3 | MITM is exact at cost 2^{J/2}; lattice reduction finds "too-lucky" integers (J > ℓ/21) heuristically |

## 1. Exact forms used below [proved unless noted; numbers re-checked in gate/gate_algebra.py]

Let λ = 9^8 = 3^16, μ = 8^8 = 2^24, Λ = λ/μ = 2.5658, D = D_3 = 41905 = 5·17²·29, E = λ − μ = 26269505 = 5·17·29·10657.
- **N-form.** On odd N, block T_3 acts as a(N) = (λN − D)/μ and T̄_3 as b(N) = (λN + D)/μ (Thue–Morse product:
  Σ(−1)^{t_i}z^i = Π(1 − z^{2^j}) at z = 8/9). Integrality forces the sign, since 2D ≢ 0 mod 2^24. Intermediate letters are
  automatically odd integers.
- **(F1) Integer-sequence form.** A_3 ⟺ no integer sequence (N_j)_{j≥0} has |2^24 N_{j+1} − 3^16 N_j| = 41905 for all j.
- **(F2) Partial bijection.** Each N has at most one successor and at most one predecessor. A predecessor needs
  2^24N ≡ ±D mod 3^16, and only one sign can hold. Backward orbits shrink by Λ^{-1} and stop. So integer orbits are
  chains with a first element.
- **(F3) No bounded orbits.** N_j = Λ^j(N_0 + θ_j) with |θ| ≤ D/E = 0.001595 < 1. The periodic points ∓(c_W)/(λ^p − μ^p)
  all lie in (−1, 1), and no odd integer does. So every infinite integer orbit escapes, with |N_j| = Λ^j|N_0|(1 + O(10^{−3})).
- **(F4) Symmetry.** N ↦ −N swaps a and b. In the T-form (y = N − 6), the negative side is the same statement. For K ≥ 1 the
  small N (|N| ≤ 5) follow no τ^K word. At K = 0 the fixed points N = ±1 are exactly the T-cycle {−5, −7}.
- **(F5) Invariants.** Λ ≡ 1 mod 5, 17 and 29, so N_j ≡ N_0 (mod 2465 = gcd(D, E)). Mod 17², Λ has order 17.
  Mod E, N_j ≡ N_0 + S_j·D·8^{−8}, where S_j is the signed count of blocks; this is a monovariant mod 10657.
- **(F6) Pure sublattice.** D·Z is invariant, with N = DN′ and N′ ↦ (λN′ ± 1)/μ. Hence *A_K ⟺ the ±1-digit problem in base
  (9/8)^{2^K} has no orbit in (1/D_K)Z*. At K = 0 this is Question A; at K = 3 it is that problem in base 3^16/2^24.
- **(F7) Block window.** For any δ ∈ [0.0016, 0.14): A_3 ⟺ no real ζ ≠ 0 has {ζΛ^n} ∈ I_+ ∪ I_− for all n, where
  I_± = ±r/2^24 + [−δ, δ]/2^24 and r ≡ −D·3^{−16} (mod 2^24).
  *Proof.* If {ζΛ^n} ∈ I_±, then N_n := 2^24⌊ζΛ^n⌋ + r_± satisfies 2^24N_{n+1} − 3^16N_n ≡ ±D (mod 2^24), and
  |2^24N_{n+1} − 3^16N_n| ≤ 2^24·3.57δ < 2^23. So it equals ±D. The converse holds with ζ = ξ/2^24. ∎
  Each interval has length 2δ/2^24 < 1/3^16 when δ < 0.195.

## 2. The angle catalogue

**1. Block-map algebra (TOOL).**
- The inverse maps a^{-1}, b^{-1} contract by Λ^{-1} = 0.39 < 1/2 with distinct fixed points, so the semigroup ⟨a, b⟩ is free
  (strong separation).
- ab − ba = 2D(λ − μ)/μ²: the commutator is a translation, so ⟨a, b⟩ is metabelian, of Baumslag–Solitar type.
- Every constraint mod an odd m (F5, F6) is independent of the 2-adic class by CRT. Each J-block class contains integers in
  every residue class mod m, so none of them excludes anything.
- Calibration: the same algebra holds verbatim on the control lattice (1/10657)Z, which has cycles (angle 12).

**2. Size and symmetry (TOOL, [proved]).** By F3 and F4, cycles are trivially absent and positivity is irrelevant. This
moves A_3 out of B1 and B3, and into the "divergence needs something else" column.
- Calibration: at K = 0 the same size argument correctly *fails* to exclude N = ±1. There D/E = 1, and the attractor
  touches the lattice.

**3. Real windows at block level (DEAD; exact reformulation F7).**
- FLP (Flatto–Lagarias–Pollington, Acta Arith. 70 (1995)) forbid one interval of length < 1/p [ref, as quoted in
  note.md].
- F7 is the *two-interval* version for p/q = 3^16/2^24. Each interval is shorter than 1/p, but they sit ±0.36 apart.
- In FLP-type proofs the real inequality forces the digits b_n = qg_{n+1} − pg_n to be consecutive and quasi-periodic.
  Here the digits are ±41905, gap 83810, and *every* sign sequence satisfies the real constraint. The 2-adic constraint (2
  of 2^24 residues) does all the work.
- This is b98proof's "used up" fact, now at the block level: the real side is void.
- A multi-interval FLP theorem would prove A_3, but it would be a 2-adic theorem in disguise.
- Calibration: window forms send cycles to ζ = 0, so they pass the cycle controls automatically. They must fail on
  supercritical systems (C5 below).

**4. 3-adic side; rational-base number systems (REFORMULATION).**
- Backward: N_j ≡ c_j·2^{−24j} mod 3^{16j}, fixed by the past signs. For large j, N_j is the balanced residue, so it is
  determined by the past.
- In the balanced Akiyama–Frougny–Sakarovitch tree of base p/q = 3^16/2^24 (AFS, Israel J. Math. 168 (2008) 53–91,
  doi 10.1007/s11856-008-1056-4 [ref; opened]), each node has about 2.57 children. A_3 says that no infinite path uses
  only the digits ±D.
- **AFS's Theorem 3** [ref; read via a summarizing tool]: for p > 2q − 1 there is a set Y_{p/q} ⊂ [0, 1) of measure q/p
  with countably infinitely many ξ such that {ξ(p/q)^n} ∈ Y_{p/q} eventually. Their Corollary 50 gives such sets of
  measure < ε.
  - 3^16 > 2^25 − 1, so Theorem 3 applies to A_3's own base. Y_{p/q} is made of q intervals of length 1/p, i.e. digits
    covering every residue class mod q.
  - A_3's window (F7) is 2 intervals of length < 1/p. It covers 2 of the 2^24 classes, so it is subcritical, with mean
    2^{−23} children per block.
  - So "small total measure ⟹ only ξ = 0" is false in general (AFS). What must be used is the *number* of intervals
    against q.
- No non-existence theorem for subcritical digit sets is known to us.
- Escape controls. **C6:** AFS's Y_{p/q} in base 3^16/2^24, where escaping ξ exist. **C5:** base 3/2 with digits {0, 1}
  (g ↦ (3g + [g odd])/2), where every integer escapes. A correct escape-exclusion method must use subcriticality and
  must fail on C5 and C6.

**5. Joint adelic; Schmidt–Pisot periodicity (DEAD, best diagnosis).**
- At the places (∞, 2, 3) the multiplier Λ has sizes (2.566, 2^24, 3^{−16}), with product 1. So the dynamics expands at
  R and Q_2 and contracts at Q_3.
- Periodicity is proved for rational points when the remainders are bounded at every place but the expansion place:
  then there are finitely many, so they are periodic.
  - Schmidt's argument for Pisot bases (Bull. LMS 12 (1980)) [mem].
  - Frougny–Klouda, RAIRO Theor. Inform. Appl. 46 (2012) 87–106, Thm 3.26 [ref; opened via a summarizing tool]: in the
    AFS-type r-adic system (r | p), a representation is eventually periodic iff x ∈ Q. The proof uses bounded MD
    remainders (their Lemma 3.3(vi)).
- **The A_3 analogue** [ours]. With β = 2^24/3^16 and ε_i = ±1, every point of C_3 is
  N = −(D/λ)·Σ ε_iβ^i evaluated in Q_2.
  - The same series also converges in R, since |β|_∞ = 0.39. So the base is small at *two* places (2 and ∞) and large
    only at 3.
  - The remainders are N_j = Λ^j(N − partial sum). In R they tend to Λ^j(N − ξ_R(ε)), where ξ_R(ε) is the real value
    of the same series.
  - So a rational N ∈ C_3 has bounded remainders, hence a periodic word, **iff its 2-adic and real values coincide**.
  - This gives: **A_3^Q ⟺ whenever ξ_2(ε) ∈ Q, ξ_2(ε) = ξ_R(ε)**. And A_3 follows, because |ξ_R| ≤ D/E < 1.
  - This is the two-place obstruction in its sharpest form. A Borel–Dwork/Pólya–Carlson-type two-place rationality
    criterion (covered in round 1) needs a product of radii > 1. Here F(z) = Σ ε_i z^i has R_∞·R_2 = 1.
- **What a proof needs:** a periodicity theorem for rational points of a positive-dimensional 2-adic Cantor set generated
  by an affine IFS over Z[1/6] whose base is small at two places. The equivalent form: "a ±1 power series at
  z = 2^24/3^16 cannot take a rational 2-adic value different from its real value".

**6. The 2-adic Thue–Morse point (DEAD).**
- ∩_K C_K = {x_t, x_t̄}. Here 2x_t + 1 = (1/9)Π(1 − (8/9)^{2^k}) is a value of a Mahler function at a 2-adic point.
  It is transcendental by the p-adic Mahler method [mem].
- An integer x following the first L letters of t has log_2 x ≥ 1.098L − 3. This is E1 with λ(0, 3·2^k) = 2^{k+1} and
  growth x_t + 7 ≤ (9/8)^t(x + 7), giving an integer approximation exponent ≤ 2.73 [ours, proved].
- But A_3 concerns all 2^J block paths of C_3, not one point. For rational and integer targets Liouville's bound is
  already sharp, so transcendence methods have no leverage.
- Calibration: it says nothing about any control. It is dead, not wrong.

**7. Complexity (DEAD).** Dubickas's bound transfers to the block word y (b98proof §5.2). Any word y with positive
entropy passes it.

**8. S-units, subspace, abc (DEAD).**
- The J-block identity 2^{24J}N_J − 3^{16J}N_0 = D·Σ_{i<J} ε_i 3^{16(J−1−i)}2^{24i} has J + 2 terms, two of them with
  non-unit coefficients. Evertse–Schlickewei–Schmidt bounds grow with the number of terms.
- abc on the 3-term step equation is trivially satisfied.
- Corvaja–Zannier and Adamczewski–Bugeaud need decaying approximations or an irrational algebraic target. Here
  ‖ξΛ^n‖ ≈ 0.0016 does not decay, and the target is an integer.

**9. Counting and Fourier: the log wall (DEAD, [proved]).**
- By F2 and F3, an infinite orbit is a single chain with N_j ≈ Λ^jN_0. So #(C ∩ [1, X]) ≥ log_Λ(X/N_0) − 1, and hence
  **A_3 ⟺ #(C ∩ [1, X]) = o(log X) ⟺ it is bounded**.
- The dimension bound gives X^{1/24}.
- A Riesz-product (2-adic Fourier) bound with average-case square-root cancellation would give
  #{x < X : J blocks} = 2^J X/2^{24J} + O(2^{0.35J}·J), hence X^{0.015} [heuristic].
- No polynomial saving reaches log X. Counting the T-preimages of the chain (Krasikov–Lagarias) instead gives the
  x^{0.84} wall of the brief. Both are far out of reach.

**10. Luck budget (REFORMULATION + computation).**
- L(ℓ) := the largest number of blocks followed by an integer of ℓ bits. A_3 ⟺ L(ℓ) < ∞ for all ℓ.
- The Π⁰₁ strengthening is L(ℓ) ≤ ℓ/23 + C (random model: ℓ/23 + O(1)).
- Provable: only L(ℓ) ≥ ⌊ℓ/24⌋ (every class mod 2^{24J} has a representative < 2^ℓ), and exact values for finite ℓ (§4).
- Calibration: the budget fails on C1 and C2 (cycles at 13 bits). A uniform proof must therefore use the lattice
  spacing, which is what the size step F3 does for bounded orbits. For escaping orbits it is open.

**11. Thue–Morse, substitution, automatic structure (DEAD).**
- On the integer side the blocks enter only through D_3 and the residues r_± = ∓D·3^{−16} mod 2^24. The block language is
  the full 2-shift.
- The real-side renormalisation τ has no integer-side counterpart. An affine conjugacy between the (9/8)^{2^K} and
  (9/8)^{2^{K+1}} block maps would need equal multipliers.
- So A_{K−1} ⟹ A_K holds only by restriction, and each A_K is a fresh problem.

**12. Uniformity in the constant; the rational analogue (calibration principle).**
- For odd c let A_3(c) be: the maps N ↦ (λN ± c)/μ have no escaping integer orbit. On (1/v)Z, A_3 is A_3(vD).
- Bounded orbits exist exactly when some periodic point lies on the lattice:
  - c = E is control C2, blocks {0^8, 1^8}, with fixed points ±1 (this is A_0 restricted);
  - c = 10657·D is control C1, the A_3 blocks on (1/10657)Z, with fixed points N = ±17/10657, i.e.
    x = −5320/10657, −5337/10657.
- An escape argument that does not see the lattice therefore proves **A_3^Q: every rational point of C_3 (odd
  denominator) is eventually periodic**. That is a periodicity-conjecture analogue, implied by Lagarias's periodicity
  conjecture for 3x+1 on rationals [ours].
- So the correct split is: bounded orbits by size (lattice-sensitive, done), and escape by an argument that may be
  lattice-blind but must be subcritical-sensitive (C5).

**13. Large K; function fields (DEAD).**
- Every A_K has the same structure: survival 2^{1−3M} per block, attractor D_K/E_K → 4.9·10^{−4}. Nothing is uniform in
  K, and a single K suffices anyway.
- In F_2[t] with 3 ↦ t+1, the base (t+1)^{16}/t^{24} has degree −8: it contracts at ∞, so every orbit is periodic. The
  transfer fails at exactly the place that matters (cf. analogues.md).

**14. ×2×3 rigidity (DEAD, covered in ai/).** Furstenberg-intersection results bound dimensions of sets and measures, not
membership of one integer (B5).

**15. Search tools (TOOL).**
- Exact MITM, §4.
- Lattice reduction: "x < 2^ℓ follows J blocks" is a ±1 modular knapsack of density J/(24J) ≈ 0.04. Solutions with
  J > ℓ/21 would be shorter than the Gaussian heuristic, so BKZ would find them heuristically, far beyond exact range. It
  cannot certify non-existence. Not run (fpylll not installed).

## 3. Calibration controls

| Control | What it is | Integer orbit | Who must fail on it |
|---|---|---|---|
| A_0 / T-form negative side | Question A, N ↦ (9N ∓ 1)/8 | N = ±1 (T-cycle {−5, −7}) | any "no orbit at all" method |
| C1 | A_3 maps on (1/10657)Z | fixed points ±17/10657 | lattice-blind cycle exclusion |
| C2 | blocks {0^8, 1^8}, N-constants ±E | N = ±1 | arguments using only "two expanding 8-blocks" |
| C3 | T-blocks of length 11 containing 11110111000 (the −17 cycle, 7 ones) | −17 | sign-blind T-system arguments |
| C5 | base 3/2, digits {0,1} | every integer escapes | escape arguments that ignore subcriticality |

## 4. Computations (exact)

Method: meet in the middle on the block classes (gate_mitm.c). x = r(w1) + 2^{24J1}·s with
s ≡ (r(w2) − F^{J1}(r(w1)))·9^{−8J1} (mod 2^{24J2}). Sorting the 2^{J2} suffix keys and scanning successors for each of the
2^{J1} prefixes finds the least x of all 2^J classes at cost ~2^{J/2}. Old DFS methods cost ~2^{B/24}.
- **Checks** [checked]:
  - brute force (J1 = 0) and MITM give identical top-256 lists at J = 20;
  - least x for J ≤ 15 equals b98proof's blockmin.txt exactly (e.g. J = 15: log_2 x = 346.92, Z = 3.787);
  - every reported x is recomputed in Python big integers and simulated letter by letter (gate_verify.py, "tm" mode);
  - consistent with b98search: m_28 = 2^642.9 < 2^651 ≤ m_29 = 2^666.4, so the maximal chain below 2^651 is 28 blocks.

Least integer m_J following J aligned blocks (x-form; negative x: |x| = m_J + 1 by reflection). Full table in
gate/out/summary.txt; record words and the 128 smallest classes per J in gate/out/A3_J.json.

| J | 10 | 17 | 28 | 29 | 35 | 40 | 44 | 47 | 50 | 51 | 52 | 53 | 54 | 55 |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| log_2 m_J | 227.7 | 381.9 | 642.9 | 666.4 | 805.3 | 916.2 | 1010.8 | 1077.5 | 1148.4 | 1166.4 | 1196.2 | 1217.9 | 1238.6 | 1266.4 |
| Z_J | 0.200 | 0.002 | 0.473 | 0.662 | 1.201 | 0.071 | 0.432 | 0.089 | 0.325 | 0.010 | 1.136 | 0.463 | 0.094 | 2.694 |

**Exact bound** [checked]: every integer x with |x| < 2^1266 follows at most 54 aligned A_3 blocks, i.e. 432 φ-letters
or 1296 T-steps of the T-form. Equivalently, every odd N with |N| < 2^1267 has a block orbit of length ≤ 54. The previous
record was 2^651 (b98search). The J = 55 run took 213 s on 2 cores and 2.1 GB; cost grows by √2 per block.

**Luck budget, finite version** [checked]. L(ℓ) ≤ 0.0446·ℓ for every ℓ ≤ 1266, with the maximum of J/log_2 m_J at
J = 6 (0.04458) and J = 17 (0.04451). For large J the ratio settles at 0.0435 ≈ 1/23, the random-model value. Every record
holder follows exactly J blocks and fails at block J + 1.

**Random model** [checked]. Model: the 2^J class representatives are uniform in [0, 2^{24J}).
- Z_J = m_J·2^J/2^{24J}, J = 6–55: mean 0.92 and median 0.63, against Exp(1) values 1 and 0.693. KS distance 0.140
  against a 5% critical value of 0.192.
- Smallest value Z_17 = 0.0018: P(min of 50 Exp(1) draws ≤ 0.0018) ≈ 0.086.
- Pooled gaps of the 10 smallest classes per J (450 gaps): mean 1.038 (model 1).
- The 128th smallest normalised class averages 128.5 (model 128 ± 11.3).
- Record words: fraction of T̄ blocks 0.35–0.71, longest runs 3–8. No Thue–Morse, periodic or balance structure.
  J = 8 gave T_3^8, which has probability 1/256 per J and was seen once in 50.
- **No anomaly** against the random model, at scales 2^600 times beyond earlier searches' reach.

**Controls through the same machine** [checked]. C1 (A_3 maps on (1/10657)Z, u-form constants −10657·c_β) returns
u = 5320 and 5337, words 0^J and 1^J, at every J tested (12, 30); both follow forever. C2 ({0^8, 1^8}) returns x = 0. So the
search finds cycles when they exist, and the A_3 results are not an artefact.

## 5. Conclusion: what a proof of A_3 needs, and the ranking

**The two parts of a proof.**
1. **Bounded orbits: done** (F3, [proved]). |D/E| < 1, so no periodic point is an integer. This is the only place the
   lattice spacing matters, and C1 and C2 show that it must matter there.
2. **Escape: open.** An argument must show that no integer lies in C_3, i.e. that no ±1 power series at z = 2^24/3^16 has
   an odd-integer 2-adic value. It must meet all six conditions below:
   - (a) It is not a counting or density argument. By the log wall (angle 9), a counterexample yields only about log X
     integers up to X.
   - (b) It is not a real-side argument. The real constraint is void at the block level (angle 3, F7).
   - (c) It uses subcriticality: 2 of the 2^24 residue classes per block. It must fail on C5 and C6, where escaping
     orbits exist, including AFS's sets in A_3's own base.
   - (d) It may be blind to the lattice, but it must then also prove A_3^Q, the two-place coincidence statement (angle 5).
     It must not "exclude" the bounded orbits of C1 and C2.
   - (e) It does not need positivity or B3: by symmetry, A_3's negative side is A_3 itself. A sign-blind method must
     still not apply to the T-system control C3 (−17).
   - (f) It cannot be finite-state, and no disjunctive certificate over R2 features can exist, since bit length grows
     along every orbit. Only certificates with unbounded memory, or the Π⁰₁ luck budget, remain (wild.md §1).
- **Nearest precedent:** Schmidt / Frougny–Klouda periodicity for rational-base expansions. It works because remainders
  are bounded at every place but the one where the base is small. A_3 is the first case of that machinery with two
  such places (R and Q_2), and there the machinery has no input.

**Ranking (as routes; all P ≤ 2).**
1. Angle 5, the two-place Schmidt / coincidence form. It is the sharpest statement of the missing theorem. Blocked
   because nothing bounds the real remainders N_j.
2. Angle 4, the subcritical AFS tree. Same content in combinatorial form, with a ready-made escape control (AFS Thm 3).
   Blocked because only existence theorems are known.
3. Angle 10, the luck budget plus exact computation. It gives the strongest finite evidence (|x| < 2^1266). Blocked
   because a uniform bound is A_3 itself.
4. Angle 3, the two-interval FLP form. Clean, but the real side is void.
5. Angle 9, counting. Blocked by the log wall.
6–15. The rest are dead or tools: algebra, size, the TM point, complexity, S-units, TM structure, large K and function
   fields, ×2×3, lattice reduction.

**What is new here, to our knowledge** [ours; for expert checking]:
- the integer-sequence form F1;
- the exact two-interval block-window form F7;
- the log wall;
- the two-place coincidence form of A_3^Q;
- the lattice-rescaled cycle control C1, with fixed points x = −5320/10657 and −5337/10657, and AFS Theorem 3 as the
  escape control in A_3's own base;
- the MITM exact search, which raises the verified range from 2^651 to 2^1266.

None of this moves A_3 toward a proof. It pins down where the wall is.
