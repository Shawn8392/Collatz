# Round 5, agent "beyond": certificate classes outside the known barriers, and whether they certify anything

*28 Dec 2026. Methods only; nothing here proves Collatz or any open statement it implies. Scripts and outputs are in
/mnt/project-files/collatz/methods/round5/beyond/ (luck.py → luck.txt, a3luck.py → a3luck.txt, pin5.py → pin5.txt).
Tags as in BRIEF.md; [ours] = argued or computed here. I opened no new external sources this round. Everything cited is a
project file or is tagged [mem].*

**Bottom line.**
- **Generalized splicing (GS).** One adapted splicing argument kills five of the six proposed classes (i)–(v).
  - It works for any feature map whose "information budget" is at most ℓ − C, where ℓ is the bit length.
  - It covers valuations at primes ≥ 5 (checked numerically), lookahead up to ℓ − C, (1−ε)ℓ bits or trits, non-monotone
    potentials that are uniformly continuous in log u, rotation features, and finite-memory history.
- **The only certificates that escape are injective ones.** Their features fix u up to O(1) bits. The natural member is
  the **luck-budget certificate C1\***: every admissible u of bit length ℓ descends below u or hits S within cℓ + d steps.
- **C1\* is valid on huge ranges.** It holds for every u < 2^150 on the toy and on test (a) (2.6M and 1.0M tree nodes),
  and for every u < 2^300 on the controls.
  - Its size is two numbers. A finite-state certificate valid on [2^a, 2^b) needs at least 2^{b−2} states (proved below).
  - The slope it needs creeps upwards, from 1.115 to 1.153 (toy, b = 60 → 140), towards the random-model limit
    1/(1 − h+) = 1.186.
- **What kills C1\*.** Proving it for all ℓ is a counting lemma, a Π⁰₁ strengthening of the target. Its large-ℓ content is
  also sign-blind: the negative side has the same luck budget within ±3 bits. Only the base case sees −1 and −5.

## Verdict table
| # | Class (precise form in §1) | Escapes R2 / reflexive splicing / B4 / Büchi as stated? | Adapted splicing kills it? | Verdict | P/N |
|---|---|---|---|---|---|
| C1 | lookahead J(ℓ) = εℓ, any ε < 1 | yes / yes / yes / yes | **yes**, for J ≤ ℓ − C (GS). For J ≤ ℓ − 3 it is false outright | **DEAD** | 1/3 |
| C2 | v_q(aT^j u + b) for primes q ≥ 5, and u mod q^{m(ℓ)} | yes / yes / yes / yes | **yes**. Impose y ≡ r (mod q^s) once: 3^{b_j}/2^j is a q-adic unit. Checked: pin5.txt | **DEAD** | 1/3 |
| C3 | Θ(ℓ) trits: u mod 3^{m(ℓ)}, the 3-adic past | yes | **yes** while m·log₂3 ≤ ℓ − C. The full base-3 expansion is a base-3 weighted automaton | DEAD; full expansion is a REFORMULATION (ranking.md resonance gap) | 1/2 |
| C4 | non-monotone F(log u, ω, frac(θ_i u)) | yes (R2 needs monotone F) | **yes** if F is bounded below and uniformly continuous in log u and in the rotations (restart window plus Dirichlet) | **DEAD** (otherwise budget ≥ ℓ − C, i.e. C1\*) | 1/2 |
| C5 | history- and record-based potentials | yes (features of the past) | **yes**, for finite-automaton memory: y ≡ r (mod 3^{bn₀}) gives y a w-past, plus a bounded prefix. Unbounded memory (u₀, t, records) means stopping-time bounds | DEAD, or reduces to C1\* | 1/2 |
| C6 | backward-tree certificates (coverings by preimage sets) | n/a | each covering converts to a forward certificate with the same budget; counting versions hit the wall | **REFORMULATION** | 1/2 |
| **C1\*** | **injective lookahead = luck budget**: τ_S(u) ≤ cℓ + d | **yes, provably**: features determine u | **no** | **PARTIAL (ALIVE)**: valid to 2^150 on the toy and (a); uniform proof = counting lemma CL(c) | 2/3 |

Calibration (C1\*):
- Controls: certified, with complete proofs.
- Toy and (a): valid on [1, 2^150] at c = 1.2.
- Negative side (= 3n−1): fails at −1 and −5, as it must.
- A_3: luck budget measured to 18 blocks.

## 1. The six classes, precisely
Throughout, S ⊆ Z/16, a step u → Tu is admissible if u mod 16 ∉ S, and ℓ = ℓ(u) is the bit length. Each class gives a
map Ψ and a certificate of R2's form (i) or (ii), as in note.md §R2.
- **C1.** Ψ(u) holds R2's features of T^j u for all j ≤ J(ℓ) = ⌊εℓ⌋, including the parity word of length J(ℓ).
- **C2.** R2's features plus v_q(a·T^j u + b) for finitely many primes q ≥ 5 and forms (a, b). Optionally also u mod q^{m(ℓ)}.
- **C3.** R2's features plus u mod 3^{m(ℓ)}, with m(ℓ) up to ⌈ℓ·log₃2⌉ (the whole base-3 expansion). For an orbit point
  x_t, the low trits encode the past parities: x_t ≡ c_t·2^{−t} (mod 3^{a_t}).
- **C4.** F(log₂u, Ψ′(u), frac(θ₁u), …, frac(θ_m u)). Here F need not be monotone in log u and the θ_i are any reals. F must be
  bounded below on {u ≥ U}, otherwise it certifies nothing.
- **C5.** F(Ψ(x_t), m_t), where m_t is a function of the past x_0, …, x_{t−1}. Either m_t is the state of a finite automaton
  reading the past parity word, or it is unbounded data (u₀, t, a_t, the running maximum).
- **C6.** A family of preimage sets T^{−w}(S ∪ [1, U)) and a proof that they cover N_{≥U}.
- **C1\*.** The certificate is a pair (c, d) with τ_S(u) ≤ c·ℓ(u) + d for every admissible u with ℓ ≥ a. Here
  τ_S(u) = min{s ≥ 1 : T^s u mod 16 ∈ S or T^s u < u}. By strong induction this plus a finite check below 2^a proves P(S).
  It reads cℓ > ℓ future parities, which determine u (Lemma 0).

## 2. Generalized splicing (GS) [ours; sketch, with the q-adic step checked]
**Statement.** Let h+(X_S) > 0, and fix the expanding word w (length p, b ones) and periodic point r < 0 from R2 step 1.
Let Ψ be built from:
- bit length and the top K(ℓ) bits;
- residues mod M(ℓ);
- v_q(aT^j u + b) for finitely many primes q (any q) and finitely many forms;
- lookahead J(ℓ);
- uniformly continuous functions of log₂u and of frac(θ_i u);
- the state of a finite automaton reading the past parities.

Let B(ℓ) = K + J + log₂M′ + (constant pinning bits), where M′ is the part of M prime to 2. If B(ℓ) ≤ ℓ − C_w, then P(S)
has no certificate of form (i), nor of form (ii) with F bounded below and uniformly continuous (rather than monotone) in
log u. Here C_w ≈ p·(⌈1/(b·log₂3 − p)⌉ + 2).

**Proof sketch.** This is R2 steps 1–4, with five changes.
- **(a) Primes q ≥ 5.** Along w, T^j y − T^j r = (3^{b_j}/2^j)(y − r), and that factor is a q-adic unit.
  - So q-adic closeness to r is never gained or lost. Impose y₁ ≡ r (mod q^s) once, by CRT. Then every v_q < s is pinned
    to its value on r's orbit.
  - Each restart keeps y′ ≡ y (mod μ) with q^s | μ.
  - [checked, pin5.txt] The toy, with w = (011)^20 0001011 (p = 67, b = 43, +1.15 bits per period), and v₂, v₃, v₅, v₇ of
    x+1, x+12, 5x−36, 7x+3 at j ≤ 3:
    - With y ≡ r (mod 5^6·7^5), 27 of the 28 period starts carry exactly r's valuation vector. The exception is the first
      point, which has no w-past, and only its v₃ part differs, as R2 step 2 predicts.
    - Without the condition there are 10 distinct vectors, and none equals r's.
    - One restart from a 2111-bit junction gave y′ ≠ e with Ψ(y′) = Ψ(e) for the whole enlarged map.
- **(b) Budget.** The restart y′ ∈ [y(1−η), y], with y′ ≡ y (mod μ) and y′ ≡ r (mod 2^{N′p}), exists once
  N′p ≤ ℓ − B(ℓ) − log₂(1/η) − O(1). A chain advances N′ − R ≥ ⌈1/(b·log₂3 − p)⌉ + 1 periods when C_w free bits remain.
  - With lookahead J, the junction needs Rp ≥ J + (pinned valuations).
  - With trits u mod 3^m, take μ ⊇ 3^m, which uses m·log₂3 bits of the budget.
- **(c) Rotations.** The candidates y′ form an arithmetic progression of ≥ 1/η terms with step 2^{N′p}μ. By Dirichlet,
  one of them has every frac(θ_i y′) within η of frac(θ_i y). This costs m·log₂(1/η) bits.
- **(d) Finite-memory history.** If y′ ≡ r (mod 3^{bn₀}), then y′ = T^{n₀p}(z′) for a positive integer z′ following w^{n₀},
  because (2^{n₀p}y′ − c)/3^{bn₀} is an integer exactly when y′ ≡ r (mod 3^{bn₀}). Prefixing a word v of bounded length,
  with n₀ fixed modulo the automaton's period of w, reproduces any reachable automaton state.
- **(e) Non-monotone F.** Uniform continuity in log u absorbs |log y′ − log y| ≤ η < δ/2. The spliced sequence then has
  F → −∞, which contradicts the lower bound.

**C1 is even simpler.** If J ≤ ℓ − 3, every admissible non-descending word of length J has integers of every bit length
above J. Such words exist for every J when h+ > 0, so "descend within J(ℓ) steps" is false outright. This also holds for
the controls, through the −1 branch, which forces J ≥ ℓ − 3. So c > 1 is necessary, and C1 (ε < 1) is dead.

**What escapes GS.** Only features with budget ≥ ℓ − O(1), i.e. features that determine u up to O(1) bits.
- C1\* (lookahead ≥ ℓ).
- The full base-3 expansion. As a finitely described certificate this is a base-3 weighted automaton, which is
  deep/ranking.md's open "resonance gap" (a). I did not test it.
- Non-uniformly continuous archimedean features. These amount to an arbitrary function of u.
- Unbounded history (u₀, t, records). As R2 remark 3 says, these give stopping-time bounds, i.e. C1\*.
- C6. A covering of N_{≥U} by preimage sets gives each n a forward descent, so bounded-budget coverings fall to GS. The
  remaining ones are C1\*-type, or are density coverings (Krasikov–Lagarias type [mem]), which hit the counting wall.

So **GS reduces the brief's whole menu to one class.**

## 3. Tests of the surviving class C1\* (luck.py, a3luck.py)
**Method (exact).** A depth-first search runs over 2-adic classes u = r + 2^t·m, using T^t u = V + A·m with A = 3^{a_t}.
- A class dies when its 4-window of parities is the T-parity word of an element of S (a hit), or when 3^{a_t} < 2^t
  (descent). Descent is exact for u > θ, and θ ≤ 1529 < 2^12.
- Integers of bit length t still alive at depth t are the class representatives. They are simulated exactly: r on the
  positive side, r − 2^t on the negative side.
- All |u| < 2^12 are brute-forced.
- J\*(ℓ) is the maximum of τ_S over admissible u of bit length ℓ. Every class not alive at depth ℓ has τ ≤ ℓ. A finite
  J\* for all ℓ ≤ L verifies P(S) for all u < 2^L.

| target (h+) | L | DFS nodes (time) | alive at depth 60 / 100 / 140 | log₂(alive)/ℓ at 140 | J\*(ℓ) − ℓ at ℓ = 60 / 100 / 140 | slope needed, b ≤ 60 / 100 / 140 | c = 1.0, 1.1, 1.2 fitted on ℓ ≤ 60: first failure |
|---|---|---|---|---|---|---|---|
| control {1,7,9} (0) | 300 | **303** (0.0 s) | 1 / 1 / 1 | 0 | −3 / −3 / −3 (= ℓ − 3 exactly, witness 2^ℓ − 1) | 0.95 / 0.97 / 0.98 | none, none, none (to 300) |
| control {1,7,11} (0) | 300 | **302** (0.0 s) | 1 / 1 / 1 | 0 | −3 / −3 / −3 | same | none (to 300) |
| toy {1,7,13} (0.157) | 150 | 2,597,713 (89 s) | 77 / 2,120 / 89,593 | 0.118 | +4 / +10 / +16 | 1.115 / 1.143 / 1.153 | ℓ = 66, 71, **none (to 150)** |
| test (a) {1,4,7,13} (0.144) | 150 | 990,445 (34 s) | 67 / 1,200 / 33,608 | 0.107 | +4 / +7 / +14 | 1.115 / 1.133 / 1.153 | ℓ = 66, 71, **none (to 150)** |
| negative side of the toy (= 3n−1) | 150 | same tree | same | same | +7 / +10 / +16 | — | **base case fails: τ(−1) = τ(−5) = ∞** |

**Reading.**
1. **Controls: certified, with complete proofs.**
   - Beyond depth about 10, the only alive branch is u ≡ −1 (mod 2^t).
   - One symbolic line closes it: T^s(2^t m − 1) = 3^s·2^{t−s}m − 1, which is ≡ 7 (mod 16) at s = t − 3, and 7 ∈ S.
   - So the C1\* proof is a handful of tree nodes (303 nodes to depth 300, almost all on the −1 branch) plus one periodic
     branch. This is about as compact as the finite-state
     certificate (16 residues plus a v₂(u+1) term), not more compact. **No class certifies the control more compactly in a
     meaningful sense.**
2. **Toy and (a): valid far beyond any brute force.** The certificate τ_S ≤ 1.2ℓ − 2.2 holds for every admissible
   u < 2^150. Slopes 1.0 and 1.1 fail at ℓ = 66 and ℓ = 71.
3. **The needed slope creeps upward.** It rises from 1.115 to 1.153 for both targets. The alive count grows like
   2^{h_eff·t}, with h_eff = 0.104 → 0.118 (toy), still below h+ = 0.157.
   - The first-moment (random-residue) model predicts J\*(ℓ) ≈ ℓ/(1 − h+): limit slope 1.186 (toy) and 1.168 (a).
   - The measured slope is approaching this from below. So c = 1.2 is heuristically valid for every ℓ, but with only a 1%
     margin. c = 1.25 is the safe choice.
4. **Sign-blindness.** For ℓ ≥ 60 the negative-side J\*(ℓ) agrees with the positive side to within 3 bits.
   - The large-ℓ content of C1\* is therefore a statement about 2-adic classes and sizes, not about the sign.
   - Positivity enters only through the base case, where −1 and −5 give τ = ∞. This is exactly round 4's "B1 binds
     cycles, not divergence".
5. **Finite-state comparison** [proved, ours]. Suppose log₂u + φ(u mod 2^k) decreases on every admissible toy step from
   u ∈ [2^a, 2^b), with 2^{k+1} ≤ 2^b − 2^a − 10.
   - Then the classes −5, −7, −10 (mod 2^{k+1}) have admissible representatives in range (11, 9, 6 mod 16 ∉ S).
   - Their three edges close a cycle on states mod 2^k, with Σ log₂(Tu/u) ≥ 2·log₂(3/2) − 1 > 0. The φ terms telescope:
     contradiction.
   - So a finite-state certificate valid on [2^a, 2^b) needs at least 2^{b−2} states, i.e. no compression at all.
   - Valuation terms (R2's class) can absorb this one cycle. R2 says some failure survives every finite feature set:
     ai/evolve.md saw one failure per expanding segment.
   - C1\* needs 2 numbers. Checking it at bit length ℓ costs about 2^{h_eff·cℓ} nodes instead of 2^ℓ.
6. **A_3, the gate problem** (a3luck.txt, 0.8 s).
   - M(n), the least bit length of a positive integer whose parity word starts with n blocks, is 23, 45, 69, 94, 116,
     136, 161, 182, 205, 229, 253, 279, 300, 322, 348, 366, 383, 415 for n = 1…18.
   - 24n − M(n) ≈ n, which is the random-model value log₂(2^n words). The largest excess is 25, at n = 17.
   - So an integer of bit length ℓ follows at most about (ℓ + 8)/22.5 blocks (n ≤ 18). The negative side gives identical
     numbers.

**What kills C1\*.** Validity for all ℓ is the counting lemma
**CL(c): for every J, no admissible non-descending class at depth J has a positive representative below 2^{J/c}.**
- CL(c) is a Π⁰₁ strengthening of P(S).
- A union bound proves it if the alive representatives r_w ≡ −c_w·3^{−a_w} (mod 2^J) behave like random residues.
- That is a joint (2-adic residue, real size) equidistribution for the h+ part of the bad shift: the fractal-window
  counting of wildcards §3, now with a measured target slope.
- The large sieve alone is too weak. With N = 2^{0.157J} alive classes and a window of 2^{J/1.2}, the average-case error
  is about 2^{0.16J}, against a main term of 2^{−0.01J}. Pointwise cancellation is needed.

## 4. Barrier check for C1\* (B1–B6, frontier)
- **B1.** Passed only through the base case. At large ℓ it is sign-blind (item 4). That is allowed for the divergence half,
  but C1\* proves nothing about cycles above 2^a beyond what the tree search verifies (none below 2^150).
- **B2.** For 5n+1 the alive tree grows like 2^{t·h} with h near 1, and orbits that look divergent make J\* = ∞. Not run,
  since it is trivial. 3n−1 is the negative side: it fails.
- **B3.** Untouched: cycles still need separation of 2^a from 3^b inside CL.
- **B4, R2, reflexive splicing, GS.** Escaped, provably (injective features).
- **B5.** CL is a pointwise ("all") statement, so no almost-all-to-all gap.
- **B6, counting wall.** CL(c) is stronger than a density bound. It is a zero-count statement in a shrinking window, which
  is what the wall says is needed. So C1\* moves the problem; it does not cross it.
- **Frontier.** h+ enters as the exponent of the alive count. The certificate exists heuristically exactly when c > 1/(1 − h+).
  For full Collatz (h+ = 0.95) that means c > 20: the stopping-time-is-O(log n) conjecture.

## 5. Conclusion and the precise next step
- **Most promising class.** C1\*, the luck-budget descent certificate. It is the only class the generalized splicing
  argument leaves standing. It is compact (2 numbers), cheap to check per bit length (exponent h_eff instead of 1), and
  calibrated: controls proved, −1 and −5 refused, toy and (a) valid to 2^150 at c = 1.2.
- **Its weakness.** Uniform validity is CL(c), a counting lemma as hard as fractal-window counting. Its large-ℓ content
  cannot see the sign.
- **Next step 1: attack CL on A_3 first.** There the alive set is fully explicit: 2^n words, r_w a partial sum of a 2-adic
  geometric series with digits ±41905, ratio 2^{24}/3^{16}.
  - "No integer of bit length ℓ follows more than (ℓ + d)/c′ blocks" is then a **low-density subset-sum problem** (density
    about 1/24). Lagarias–Odlyzko lattice reduction [mem] solves such problems and certifies the minimum per n.
  - The experiment: compute M(n) exactly to n ≈ 40 (C code or LLL/BKZ with enumeration bounds). Then ask whether the reduced
    bases of the geometric knapsack lattices follow a pattern uniform in n. A pattern would give a uniform CL for A_3. This
    is the first certificate-generation route that the barriers do not already exclude.
- **Next step 2: the toy.** State CL(1.25) as an exponential-sum bound over the alive classes. This is a 2-adic,
  h+-restricted analogue of Tao's 3-adic characteristic-function estimate [mem: arXiv 1909.03562]. Then check numerically,
  with luck.py's tree, whether Σ_w e(k·r_w/2^J) shows pointwise square-root cancellation for k ≤ 2^{J/6} at J ≤ 150.
