# Deep dive: ranking functions given by weighted automata (N-rational series, YAH matrix interpretations)

*Agent "ranking", 24 Dec 2026. [P] proved here (sketch where stated), [N] checked numerically (script + .txt in deep/ranking/), [H] heuristic.*

## Verdict
**DEAD as a route across the entropy frontier, with a partial proof.**

- **Spectral obstruction** [P sketch, non-resonant series]. Suppose an expanding 2-adic cycle of the map lies in a positive-entropy SCC of its parity subshift. In all 802 variants scanned this condition is the same as h+ > 0. Then no N-rational ranking of exponential growth exists.
- **YAH's h+ = 0 proofs** really do use such exponential, value-like components. That is why they work.
- **Polynomial growth**, the only remaining room, is ruled out only heuristically. It depends on one precise normality lemma (§2.3).
- **Bounded SAT search: neutral.** It reproduces YAH's d = 2 proofs. On a mod-16 h+ = 0 control it fails in exactly the same way as on the positive-entropy toy and on 4.14.

## 1. Precise formulation
**Map.** P is partial and affine on residue classes mod 2^k. Example: T with a set A of odd classes made terminal. h+ is computed with the lead's deep/frontier/hplus.py.

**Ranking.** f(w) = u^T M_{w1}...M_{wL} v with M_0, M_1 in N^{d x d}. It is evaluated on w = bin(n), most significant bit first, with no leading zeros. It must satisfy f(bin P(n)) < f(bin n) for all n in dom P with n > n_0.

**Every step vs. bounded steps** [P]. n -> 3n+1 is computed most-significant-bit-first by an unambiguous transducer that guesses the carry. So f∘P is again N-rational. If f(P^J n) < f(n) for a fixed J, then F = sum_{i<J} f∘P^i decreases at every step. For fixed J the choice of model therefore does not matter.

**Leading zeros.** Every construction below evaluates f only on bin(n). YAH's canonical strings /x. (with / = the leading 1) are the same objects.

**From YAH to the binary model** [P sketch].
- One T-step follows a canonical rewrite path (DT rule at '.', X rules, B rule at '/'). Along it the first component of the interpretation of /x. never increases, and strictly decreases for the rules removed at that stage.
- So a stagewise YAH proof gives a lexicographic tuple (F_1..F_m) of N-rational series on binary strings, with F_1 non-increasing on all of T. Non-existence in the binary model implies non-existence of YAH proofs (not conversely); lazy ternary digits do not escape, since only the forced canonical path is used.

**Parameters.** γ = ρ(M_0+M_1)/2; λ = top Lyapunov exponent of uniform random products (λ <= log γ by Jensen); ℓ = dominant left eigenvector of M_0+M_1; ρ_* = limsup_k (ℓ^T M_1^k v)^{1/k}. Exponential regime: γ > 1. Polynomial regime: γ = 1. (γ < 1 is impossible: f >= 1 on dom P, which has positive density.)

## 2. What was proved / checked

### 2.1 YAH's published proofs, restricted to binary strings [N, yah_parse.py -> yah_parse.txt]
All 24 logs in the repository's proofs/, every stage evaluated on canonical strings.
- Every natural-matrix stage has ρ(D_0+D_1) = 2 (polynomial; max F linear or bounded), except T-3mod8 stages 1–2 (ρ = 4; stage 1 is the value-like F_1(n) = (m-1)/4 when the odd part m ≡ 1 mod 4, else 0), T-1or7mod8 stage 1 (ρ = 4), and T-3mod4 stage 1 and S-3mod4 (ρ = 2·golden ratio). Arctic stages grow at most linearly.
- **Where the growing cycle sits.** In every exponential case, any growing cycle lies in a zero-entropy SCC. For example, every run of trailing ones under T-3mod8 passes through ...011 = 3 mod 8, which is terminal. This is what the theorem below predicts.

### 2.2 Spectral obstruction, exponential regime [P sketch]

**A: shadowing the −1 cycle.**
- n = 2^k m - 1 maps to T^k n = 3^k m - 1. Sum the ranking inequality over m of length L, and let L -> ∞ with k fixed.
- The right-hand sides form an AP with odd difference 3^k. Apply the **uniform-share lemma**: for odd q and non-resonant f, the sum of f over {n ≡ c mod q, |n| = L} is (1+o(1)) q^{-1} times the full sum.
- Proof of the lemma: character sums equal u^T prod_i (M_0 + e(h 2^{L-i}/q) M_1) v. For strictly positive M_0 and M_1, |M_0 + e(θ)M_1| < M_0+M_1 entrywise when θ is not an integer. Wielandt's theorem then puts the spectral radius over one period of 2 mod q strictly below (2γ)^{ord_q 2}.
- [N, ap_share.py] For random positive 3x3 matrices the ratio is 1.0000 for k = 1..5 at L = 16–19. A resonant mod-3 counter gives a ratio of 0, which is why non-resonance is assumed.
- Result: **log ρ_* >= log2(3) · log γ**. For H/4.14 the factor is (2/3)·log2 3 = 1.057.

**B: entering the −1 cycle from 3-adic points.**
- r_w = T_w^{-1}(-1) = p/3^a. If n ≡ r_w mod 2^{N+N'}, then T^N n ends in 1^{N'}.
- Read most-significant-bit-first, the low bits of n are the real binary expansion of c/3^a. Its period is 2·3^{a-1}. Because 2 is a primitive root mod 3^a, its ℓ-blocks are equidistributed as a -> ∞.
- Sub-multiplicativity, averaged over cut offsets, gives **log ρ_* <= λ <= log γ**.
- [N, b_entering.py] Denominators 3^j, periods 2·3^{j-1}; at a = 7 the 4-block frequencies lie in [0.0617, 0.0631] (uniform: 0.0625); per-bit growth along the period converges to λ (1.8544 vs 1.8541), where A would need >= 2.94.

**A + B together.**
- They give (log2 3 - 1)·log γ <= 0, so γ <= 1.
- For strictly positive matrices this is already a contradiction. With M_0+M_1 primitive, the averages stay bounded, but f >= stopping time >= log2 n along the −1 runs.
- For a general expanding cycle y with period block π, A gives ρ(M_π)^{1/|π|} >= γ^{1+g_y}, and B is unchanged.

**When A applies.**
- The run's outputs must stay in the domain and re-enter it, i.e. the expanding cycle lies in a positive-entropy SCC (hplus.py's COLLATZ-LIKE flag).
- [N, toy_scan.py] Over 14 mod-8, 92 mod-16 and 696 mod-32 T-variants, flag ⟺ h+ > 0, with no exceptions.
- So the obstruction sits exactly on the frontier. It is consistent with §2.1: YAH's exponential components all live in h+ = 0 systems.

**Lexicographic tuples** [P sketch].
- F_1 never increases at any step, so A and B (with <=) force γ_1 <= 1.
- In the same way, F_j is forced to be polynomial for as long as the remaining system T_j (with the rules removed so far made terminal) still has h+ > 0.
- Exponential components can appear only after the removed rules have killed all positive entropy.

**Gaps.**
- (a) Resonant f (disjoint supports of M_0, M_1 with phase cocycles, e.g. automata reading n mod 3^b). Bounded-depth resonance is killed by class cycling (f(2n) > f(n); 2 is a primitive root mod 3^b); unbounded depth needs a zero-label-entropy SCC. Sketched only.
- (b) Reducible M_0+M_1 with several dominant blocks: should go blockwise; not written out.

### 2.3 Polynomial regime (γ = 1) [H, partly P]

**Degree 1.**
- Write E_x f(xw) = c·L·σ(w) + c'·τ(w) + o(1). Here σ(w) = ℓ^T M_w v, which is a martingale under prepending a digit, and τ is the analogous functional for the generalized eigenvector.
- Averaged A, using uniform share, gives σ(1^k) >= σ(ε). When equality holds, c'τ(1^k) >= (log2(3)·S + 1)·k - O(1), where S = c·σ(ε) is the average slope. So **runs of ones must be log2 3 times steeper than average**.
- B requires the slope along the period π_a of c/3^a to be at least the slope along 1^{N'}.
- These contradict each other provided the following lemma holds.

**Missing Lemma (normality of 3-adic entry points along automata).** For every N-weighted automaton of polynomial growth, the linear growth rate in j of f(x π_a^j y), divided by |π_a|, tends to the average slope S as a -> ∞.

- Block equidistribution of π_a is proved. It implies the lemma for automata whose state is fixed by a bounded window.
- For permutation-type automata (e.g. the parity of the number of ones), block statistics are not enough. This is a quantitative Agafonov/Schnorr–Stimm question [mem].
- A second gap: thin-label exponential subcomponents with ρ(M_π)^{1/|π|} slightly above 1 for every a.
- [N, lemma_check.py] On non-local permutation automata (zeros counted in one state of a ones-counter mod m; random transitive permutation automata, m <= 9), slope/S along π_a tends to 1: within 0.5% at a = 12 for random automata, but slowly and non-monotonically when 3 | m (m = 3: 3.0, 1.67, 0.89, ..., 1.016, 1.008, 1.000).
- Higher degree has not been done.
- The lemma is about rationals c/3^a, not about Collatz orbits, so it is not equivalent to Collatz.

### 2.4 Bounded SAT/SMT search [N, mi_search.py -> mi_*.txt]

z3 bit-vectors with YAH's sufficient conditions (weak X/B rules entrywise, top DT rules first row only, stagewise removal). Bounds "e/c": symbol entries <= e, every partial composition <= c; default 7/63. The rule generator reproduces YAH's mod-4 and mod-8 rules.

| Case | h+ | Result |
|---|---|---|
| T-1mod4 (sanity) | 0 | proof found at d=2, 2 stages, 26 s (d=1 UNSAT) |
| T-1or5mod8 (sanity) | 0 | proof found at d=2, 3 stages, 62 s (d=1 UNSAT) |
| T mod 16 avoiding {1,3,7} (control) | 0 (not in YAH) | d=1 UNSAT; d=2 3/31 UNSAT (69 s); d=2 7/63 timeout 540 s; d=3 timeout 200 s |
| Toy: T mod 16 avoiding {1,7,13} | 0.157 | d=1 UNSAT; d=2 3/31 UNSAT (64 s); d=2 7/63 timeout 540 s; d=3 timeout 200 s |
| Conj. 4.14 = T avoiding {5,7} mod 8 | 0.321 | d=1 UNSAT; d=2 7/63 timeout 540 s; d=3 timeout 200 s |

Both the 12-bit and 24-bit encodings are free of wrap-around and reproduce the sanity proofs. **The search does not discriminate:** the h+ = 0 control behaves exactly like the toy. At sizes z3 can reach it is neutral evidence (YAH needed d = 3 for some mod-8 cases).

## 3. Frontier assessment
- **h+ = 0 statements: yes.** The method proves them. YAH did this, and I reproduced it.
- **h+ > 0 statements: no, conditionally.** Exponential components are impossible (proved for non-resonant f); polynomial ones are heuristically impossible. So matrix interpretations should not prove 4.14 (h+ = 0.321), 4.13, 4.11/4.12, or Collatz. **The method cannot prove any positive-entropy statement**, conditional on the Missing Lemma and the resonance gap.
- **Smallest test case:** T avoiding {1,7,13} mod 16 (h+ = 0.157, toy_scan.txt). It is smaller than 4.14. The smallest mod-8 case is {5,7}, which is 4.14 itself.
- **An h+ > 0 toy with a rational ranking** (the would-be major finding): none found; the obstruction says none exists in the exponential regime.
- **Transfer to YAH's mixed system: yes, via §1.** Any YAH proof gives a binary lexicographic ranking, and ternary laziness does not help because the canonical path is forced. So the non-existence result YAH §6 asks for (for T and for 4.14) follows once the resonance gap and the Missing Lemma are closed. This is a partial answer to §6.

## 4. Best next step
1. **Prove the Missing Lemma.** Bounded-window automata are done. Reduce general polynomial N-automata to finite-to-one factors of the full shift with group extensions, then use that c·2^i mod 3^a runs through all units, so the holonomy of π_a should average over the group.
2. **Close the resonance gap** (§2.2(a)).
3. **Then state the full theorem:** no N-rational (lexicographic) ranking exists for any T-variant whose expanding cycle sits in a positive-entropy SCC. This would settle YAH §6 for 4.14.
4. **Cheap stress test before that:** a larger SAT run on the {1,7,13} mod 16 toy at d = 4–5 with YAH's own kissat pipeline. A proof found there would refute this report.

## 5. Sources opened
- [ref] E. Yolcu, S. Aaronson, M. Heule, "An automated approach to the Collatz conjecture", J. Autom. Reasoning 67 (2023); arXiv 2105.14697v3. I opened §2.3, §3 (Thm 3.2/3.5/3.8, Def. 3.11, Lemmas 3.15–3.18), §4.1–4.5 (Conj. 4.11–4.14, Prop. 4.15) and §6.
- [code] github.com/emreyolcu/rewriting-collatz (README, proofs/*.log, proofs.sh, relative/*.srs, prover/natural.py), downloaded as a zip and parsed as data.
- [mem] Berstel's theorem as quoted in YAH; Wielandt's theorem; Agafonov and Schnorr–Stimm on normal sequences and automata. None of these were opened.
- Project files: deep/BRIEF.md, SYNTHESIS.md, logic.md §1, wildcards.md §2, notes/baby_collatz.md, notes/approaches.md, deep/series.md, deep/lead/lead_checks.py, potentials/cons6.py, deep/frontier/hplus.py.
