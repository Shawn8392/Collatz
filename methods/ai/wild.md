# Wild transfers: entropy rigidity, entropy decrement, ML probes, a barrier tester, and one far-fetched idea

*Agent "wild", 24 Dec 2026. Scripts and outputs: /mnt/project-files/collatz/methods/ai/wild/ (each `x.py` or `x.c` writes `x.txt`). Methods only; nothing here is a proof of Collatz.*
*Evidence tags: [proved], [checked] (saved script), [ref], [pre], [mem]. Verdicts: ALIVE / PARTIAL / REFORMULATION / DEAD.*

## Verdict (summary)
None of the five transfers crosses the entropy frontier. The four mathematical transfers all fail at the same place. Integrality, and the sign of the ±1 that separates 3x+1 from 3x−1, act only at block length ≈ bit length. Limit measures, entropy statistics, ML features and digit pseudorandomness never see that scale. The barrier tester is worth keeping as a standing filter for proposed lemmas.

| # | Transfer | Verdict | One-line reason |
|---|---|---|---|
| 1 | Entropy rigidity (Rudolph/Host) | DEAD | There is no second action: the only continuous maps commuting with T that keep positive integers integral are the powers of T [checked]. Integrality couples the 2-adic future and the 3-adic past only at block length ≈ bit length, which weak-* limits never see. rStation paper 170 independently found the rigidity conclusion compatible with every odd-step density [pre]. |
| 2 | Entropy decrement (Tao, EDP) | DEAD | T-invariance and its affine transfers play the role of multiplicativity. But one bad orbit amplifies only to its backward tree, X^β_L elements with β_L < h_top(L) [proved for the heuristic exponent, checked exactly]. That tree is logarithmic for 4.14 and 3 integers for test (b), so at a random scale there are no bad blocks to decrement. In the full problem the non-constant 3x−1 basin labels pass every entropy-level test. |
| 3 | ML-guided intuition (Davies et al.; Charton–Narayanan) | DEAD | Calibrated probes find exactly the known structure: the future is in the low bits, the past is in the low trits, and base-3 digits add nothing. Learners fail on carry- or parity-encoded information, so a null result in odd bases is a limit of the probe, not of the mathematics. |
| 4 | Automated barrier tester | PARTIAL (keep as a standing tool) | It reproduces every h+, separates the proved controls from the open cases, and killed three earlier lemmas automatically. It checks necessary conditions only and proves nothing. |
| 5 | Own idea: base-3 "history ⊕ high part" split of the parity | REFORMULATION (DEAD as a route) | The split parity = history bit ⊕ high-part bit is exact [proved]. The pseudorandomness it needs is local fairness of the parities in disguise. It fails on genuine integers for bit-length many steps, with I = 1 − H(p) exactly [checked], and it is false for the 3x−1 map. |

## 1. Entropy rigidity (deep)
**(i) Idea.** In ×2×3 problems positive entropy forces rigidity. Rudolph: a measure invariant under ×p and ×q (p, q coprime), ergodic for the joint action and not Lebesgue, has zero entropy for both maps [ref]. Host: a criterion for μ-almost every point to be normal in a given base, generalising Rudolph [ref]; the form "×p-invariant, ergodic, positive entropy ⇒ a.e. point q-normal" is [mem]. A divergent Collatz orbit has biased parity statistics (odd density ≥ log₃2), so its limit measures are not the "Haar" one. If the limit measures were invariant under a second action as well as T, a Rudolph-type theorem would force Haar and contradict the bias.

**(ii) Precedent.** Rudolph 1990 [ref], Host 1995 [ref], Hochman–Shmerkin 2015 [mem]. For algebraic cellular automata, Host–Maass–Martínez proved the analogous rigidity: a measure invariant under the shift and the CA x_i + x_{i+1}, with positive entropy, is uniform Bernoulli [mem].

**(iii) Tests run.**
1. *Is there a second action?* [checked, second_action.py] Under Lagarias's conjugacy Q (T ≅ shift), the Curtis–Hedlund–Lyndon theorem says every continuous S: Z₂ → Z₂ with ST = TS is Q⁻¹ΦQ for a sliding block code Φ. For every local rule, we tested whether S maps {1,…,300} into the positive integers:

| Family | Rules tested | Survivors |
|---|---|---|
| one-sided rules, window 1–4 | 4 + 16 + 256 + 65,536 | only f = w_j, i.e. S = T^j |
| affine F₂ rules (the "algebraic" CAs, e.g. w_i + w_{i+1}), window ≤ 12 | 8,190 | only S = T^j |
| two-sided rules on the natural extension (use m past symbols), window ≤ 4 | 2 × 65,536 + 3 smaller families | only S = T^j, j ∈ [−m, r−1] (shifts along the orbit) |
| intertwining ST = T²S, window ≤ 2; ST = T³S; ST² = TS, window ≤ 4 | 272; 64; 65,808 | only the two constant maps onto the cycle {1,2} |

So within these families there is no second action at all: the centralizer of T that respects integers is {T^j}.

2. *What do joint (2-adic future, 3-adic past) statistics look like?* [checked, joint_stats.py] Exact identity: x_{k+1} mod 3^s = (3^e x_k + e)/2 mod 3^s. So the 3-adic coordinate of an integer orbit is an iterated function system driven by the past word. After the first odd step x ≢ 0 (mod 3). Also x ≡ 2 (mod 3) iff an even number of even steps followed the last odd step, so a Bernoulli(p) past gives P(x ≡ 2 mod 3) = 1/(2−p) [proved].

| Orbit | odd density | x mod 3 = (0,1,2) | I(x mod 8 ; x mod 9) |
|---|---|---|---|
| real orbits, 60 random 3000-bit n, descending phase | 0.4996 | (0, 0.3337, 0.6663) = maximal-entropy prediction (0, 1/3, 2/3) | 0.00007 (shuffled 0.00006) |
| integer segment following Bernoulli(0.65) word (n = r_w, 12,000 steps) | 0.648 | (0, 0.258, 0.742); formula 0.740 | 0.0020 (shuffled 0.0023) |
| integer segment, full-Collatz h+ measure | 0.629 | (0, 0.2705, 0.7295); formula 0.7295 | 0.0015 (0.0035) |
| integer segments, h+ measures of YAH 4.14 / test (a) / test (b) | 0.637 / 0.638 / 0.635 | Markov values (0.36/0.34/0.33 at 1) | 0.99 / 1.42 / 1.58 bits (the measures' own memory) |

In every case the integer statistics equal the 2-adic model with the 3-adic coordinate run through the IFS; the identity makes them the same. The canonical measure is not Haar: even the maximal-entropy orbit never visits 0 mod 3.

3. *At what scale does integrality couple the two sides?* [checked, joint_stats.py (C)] Over all x in [2¹⁹, 2²⁰): I(future word of length H ; x mod 3^s) stays below 0.01 bits until H + s·log₂3 ≈ 19. It then jumps to the full H(x mod 3^s) by H = 19. Integrality is visible only at block length ≈ bit length.

**(iv) Where it breaks.**
- *Rank one.* The only actions that commute with T and preserve integer orbits are the powers of T (test 1). The skew product on Z₂ × Z₃ (the future expands 2-adically, the past contracts 3-adically) is one hyperbolic Z-action, not a Z² action. Rank-one systems of this kind carry invariant measures of every entropy, so no rigidity is possible.
- *Compact second actions give nothing.* Rotating the log-scale circle (θ = log₂x mod 1 moves by log₂3 per odd step) commutes with T, but it is an isometry. Invariance under it only makes the fibre Lebesgue, which every growing measure allows.
- *Integrality is invisible in the limit.* Integrality couples future and past only at block length ≈ ℓ_k (test 3). Along a divergent orbit ℓ_k grows linearly, while weak-* limits see fixed block lengths. Every limit measure of an integer orbit is a lift of a T-invariant measure, and the growing lifts are realised by 2-adic model points. A rigidity theorem applied to the limit measure would also apply to these model points, which exist.
- *One orbit has dimension zero.* Rigidity theorems (Rudolph, Host, Shmerkin–Wu intersections) bound measures or dimensions of sets. A single divergent orbit is one point per scale. The only amplifier from one orbit to a positive-size family is the backward tree, which lands in counting (section 2).
- *Independent confirmation* [pre, rStation paper 170]. That paper proves that binary windows of orbit values are asymptotically ×2- and ×3-invariant. Window limits then decompose as c·Leb + (1−c)η with c ≥ h/log 2 and η of zero entropy. Its Proposition 5 shows that Bernoulli(p) parity measures have Lebesgue window laws for every p. So even the strongest rigidity conclusion (c = 1) is compatible with every odd-step density, including densities above log₃2. Its stated failure point is the one found here: the parity of T^d(x) is the digit b_d given all d lower digits, while rigidity controls only bounded windows.

**(v) Verdict: DEAD** as a route to Collatz or to the test problems. What it would take: a second action that commutes or intertwines with T and maps divergent integer orbits to divergent integer orbits with the same statistics. Test 1 rules this out for all small continuous candidates. A non-continuous candidate would have to "see" integrality at the bit-length scale.

## 2. Entropy decrement (Tao, Erdős discrepancy)
**(i) Idea.** Tao's EDP proof reduces the problem to a (stochastic) completely multiplicative function and a logarithmically averaged Elliott conjecture [pre, abstract]. The engine behind the log-averaged Elliott/Chowla results is the entropy decrement argument [mem]:
- The dilation n → pn copies the local pattern X_H(n) = (f(n+1), …, f(n+H)) at scale X to a pattern along a progression of spacing p at scale pX.
- Logarithmic averaging is dilation-invariant.
- X_H carries at most H bits, so I(X_H; n mod p) can be large for only a few p at most scales.

That lets short-interval correlations be traded for averages over p. Transfer: replace f by a T-invariant label c, such as the indicator of a hypothetical bad grand orbit, or of orbits that stay in a test language L.

**(ii) What plays the role of multiplicativity.** T-invariance: c(2n) = c(n) and c(2n+1) = c(3n+1). Its iterates are the affine transfers c(r_w + 2^k t) = c(s_w + 3^a t), for every parity word w of length k with a odd steps (Terras: T^k(r_w + 2^k t) = s_w + 3^a t). They carry values from scale X to scale (3^a/2^k)X, as f(pn) = f(p)f(n) carries X to pX. There are two differences:
- The transfers map progressions of spacing 2^k to progressions of spacing 3^a, not intervals to dilated intervals.
- They move a bad set only inside its own grand orbit.

**(iii) Tests.**
*Control: a non-constant T-invariant function that is known to exist* [checked, basins.c, entropy_decrement.py]. c(n) ∈ {1, 5, 17} is the cycle reached by n under the 3x−1 map, which is 3x+1 on the negatives. It was computed for all n ≤ 2.68·10⁸.

| Quantity | 3x−1 labels | What an entropy-decrement route would want |
|---|---|---|
| c(2n)=c(n), c(2n+1)=c(3n+1); 58,904 affine transfers (k = 3, 5, 8) | all hold exactly | the multiplicativity analogue is present |
| densities on [2^j, 2^{j+1}), j = 10…27 | 0.327 / 0.325 / 0.348, stable to ±0.001 from 2^20 | positive-density, non-constant |
| I(c(n); n mod q), q ∈ {2, 3, 4, 5, 7, 8, 9, 16, 27}, scale 2^24 | ≤ 0.00002 bits (noise 0.00002) | no residue information ✓ |
| I(X_4; n mod p), p = 3…13, scale 2^24 | 0.00006–0.00043 bits (noise 0.0004); p = 2: 0.134 bits | small for most p ✓ |
| P(c(n)=c(n+1)); P(c(n)=c(n+1024)); independence Σd_i² = 0.334 | 0.55 (2^8) → 0.66 (2^26); 0.26 → 0.41 | Elliott/Chowla analogue "correlations vanish": **fails, and worsens with scale** |

A genuine non-constant invariant function therefore passes every entropy-level output: exact transfers, stable densities, and no residue information at most primes. Correlations do not vanish at all. Nearby orbits coalesce (e.g. 8k+4 and 8k+5 meet at 6k+4 under the C-map), so neighbouring labels agree more often as the scale grows.

*Amplification of one bad orbit: its backward tree inside L* [checked, counting.py, treecount.c]. The heuristic exponent β_L is the least root of ρ(A_L(s)) = 1, with weights 2^{−s} per even step and (1/3)(3/2)^s per odd step (a backward odd step needs one class mod 3). The exact counts use negative integers, where bad orbits that stay in L do exist (the negative cycles). Positive bad orbits are what the conjectures exclude.

| Language L | h_top(L) | heuristic β_L | exact tree of a negative bad orbit, C(2^20) → C(2^26) |
|---|---|---|---|
| full Collatz | 1 | 1 | every integer |
| YAH 4.14 avoid {5,7} mod 8 | 0.406 | 0 | 36 → 48: +2 per doubling, i.e. logarithmic (the fitted 0.069 is an artefact) |
| test (a) avoid {4,7,13} mod 16 | 0.489 | 0.156 | 207 → 469; local exponent 0.21 → 0.19, slowly falling |
| toy avoid {1,7,13} mod 16 | 0.651 | 0.429 | 2378 → 14215; exponent 0.430 |
| test (b) blocks {101,100} | 0.333 | 0 | 3 → 3: the tree is finite |

[proved] β_L ≤ h_top(L), with strict inequality unless h_top(L) = 1. For s ≤ 1 the odd weight 3^{s−1}2^{−s} is at most the even weight 2^{−s}, so ρ(A_L(s)) ≤ 2^{h_top−s}, which is ≤ 1 at s = h_top; hence the least root is at most h_top. A positive-entropy component contains odd edges, on which the weight inequality is strict when s < 1. Perron–Frobenius then gives ρ(A_L(h_top)) < 1, so the inequality is strict unless h_top = 1. Separately [proved, Terras]: #{n ≤ x : the orbit stays in L for log₂x steps} ≤ x^{h_top(L)+o(1)}.

**(iv) Why one bad orbit cannot become many bad blocks at a random scale.**
1. *No positive-density bad set inside a test language.* In EDP, f has modulus 1 at every n. So every scale carries patterns of positive entropy, and n → pn copies a bad correlation at one scale to a positive log-proportion of scales. In Collatz the transfers move the bad set only inside its own backward tree. One bad orbit in L gives ≍ X^β_L bad integers below X: logarithmically many for 4.14, three for test (b). So a block [n, n+H] at a random scale X contains a bad integer with probability ≤ H·X^{β_L−1} → 0. At almost every scale the local pattern is constant and has zero entropy, so "no information about n mod p" holds trivially. The decrement has nothing to act on.
2. *Counting cannot close the gap.* A counting contradiction would need an upper bound below the tree count: fewer than X^β_L bad n ≤ X for infinitely many X. Averaging (residue counting) gives only X^{h_top(L)}. In every positive-entropy test problem the gap h_top(L) − β_L is strictly positive: 0.33 for test (a) and 0.41 for 4.14. For test (b) the gap is 0.33, and the target is "no bad integers at all", which is the statement itself. This is the counting wall of DEEP_DIVE.md inside each test problem, with a larger gap than in full Collatz (1 vs 0.84).
3. *The full problem has a fat tree but a fatal control.* There β = 1 heuristically (≥ 0.84 is proved for the tree of 1 [mem, Krasikov–Lagarias]). So a bad grand orbit could have positive density, and its label would be a non-constant invariant function. That is exactly the 3x−1 situation, and the 3x−1 labels satisfy every conclusion an entropy decrement can draw. What separates 3x+1 from 3x−1 is the sign in (3x ± 1)/2. The transfers carry the sign only through the constant s_w, and statistics at fixed block length do not see it.

**(v) What it would take.** One of the following, plus an input that sees the sign, i.e. integrality at the bit-length scale; the 3x−1 control makes that input necessary even in the full problem:
- an amplifier that turns one bad orbit into a positive-density set of bad patterns at many scales. This is impossible inside the test languages, where the tree is polynomially thin.
- a power-saving upper bound below X^β_L, i.e. the counting wall.

**Verdict: DEAD.** The multiplicativity analogue exists, but the argument has nothing to decrement: positive-entropy test problems have polynomially thin bad sets. In the full problem its strongest possible output is satisfied by a known non-constant invariant function.

## 3. ML-guided intuition (Davies et al. 2021; Charton–Narayanan 2025)
**(i) Idea.** Davies et al. use machine learning to find patterns between mathematical objects and attribution techniques to interpret them, and use this to guide intuition; they report a knot-theory connection and progress on the combinatorial invariance conjecture [ref]. Charton–Narayanan train transformers on long Collatz steps [pre]. Accuracy depends on the base: up to 99.7% in bases 24 and 32, 37% in base 11 and 25% in base 3. The models learn classes of inputs that share a residue mod 2^p. Transfer: ask learners to predict test-problem quantities from digits in many bases. Any skill beyond what the known residue structure predicts would be a lead to attribute.

**(ii) Setup** [checked, ml_probe.py, odd_base_parity.py]
- *Data and learners.* n uniform in [2^28, 2^29); 150k samples (60k in the late runs); 80/20 split; gradient-boosted trees (HistGB) and an MLP (128,128).
- *Targets.*
  - Ya: steps surviving test (a), capped at 40.
  - Yb: leading 101/100 blocks (test b), capped at 12.
  - Yc: steps surviving YAH 4.14, capped at 40.
  - Yp: the 3 parities before x = T^30(n), predicted from x (the past side).
- *Features.* The lowest d base-b digits, d ≈ 22/log₂b, so about 22 bits each.
- *Prediction from known structure.* The future targets depend only on the 2-adic content of the features (Terras plus CRT). The past target depends only on the 3-adic content (the IFS identity of section 1).

| Features | 2-adic bits | R²(Ya) | R²(Yb) | R²(Yc) | acc(Yp) (3-adic trits) |
|---|---|---|---|---|---|
| base 2, d = 0 / 4 / 8 / 12 / 22 bits (calibration) | 0 / 4 / 8 / 12 / 22 | 0 / .34 / .84 / .95 / .95 | 0 / .82 / .99 / 1.00 / 1.00 | 0 / .56 / .89 / .97 / .98 | .154 from 22 bits (0 trits) |
| bases 3, 9, 27 | 0 | ≤ 0 | ≤ 0 | ≤ 0 | .79 (14–15 trits) |
| bases 5, 7 | 0 | ≤ 0 | ≤ 0 | ≤ 0 | .15–.16 (0 trits) |
| bases 4, 8, 16, 32 (test (a) only, 60k) | 8–12 | .85–.93, on the calibration curve | – | – | – |
| base 6, 9 digits | 9 | .22 | .81 | .49 | .75 (9 trits) |
| base 10, 7 digits | 7 | .04 | .76 | .33 | .16 (0 trits) |
| base 12, 6 digits | 12 | .58 | .95 | .72 | .69 (6 trits) |
| 4 bits, without / with 10 trits of n | 4 | .354 / .349 | – | – | – |
| 8 bits, without / with 10 trits of n | 8 | .852 / .843 | – | – | – |

The majority baseline for Yp is 0.128.

*Parity probe* [checked, odd_base_parity.txt]: predict n mod 2 from all digits of n.
- Even bases: 1.000.
- Odd bases 3, 9, 11, 17: 0.500–0.507 for both GB and MLP, i.e. chance. Yet n mod 2 = (digit sum) mod 2 exactly in every odd base [proved: b^i ≡ 1 mod 2].
- Base 3 with the digit-sum parity added as one extra feature: 1.000.

**(iii) Reading.**
- Everything the learners find is the known structure. Future quantities live in the low bits, past quantities in the low trits, and trits add nothing to bits (the small loss is noise).
- Mixed bases (6, 10, 12) fall far below the calibration curve on the deep targets Ya and Yc. The 2-adic information is present but spread through carries across digits. This matches Charton–Narayanan's base dependence, and it is a property of the learner, not of Collatz.
- The parity probe shows a hard limit of the probe itself. Standard learners cannot learn a parity of 10–20 digits, so a null result in odd bases says nothing about the mathematics.
- The calibration plateau at R² ≈ 0.95 from 12 bits on is also a learner limit: at 22 bits the target is essentially determined.
- Bases 2, 5, 7 and 10 give a small gain on Yp (0.15–0.16 over 0.128). It may be partial extraction of x mod 3, which in bases ≡ ±1 mod 3 is a (signed) digit-sum function. Not tested.

**(iv) What it would take.** A target whose answer is not already fixed by the low bits or trits. The integrality coupling lives at block length ≈ bit length (section 1, test 3). There, bad (growing) behaviour is exponentially rare among accessible integers, and the relevant features are as long as the number and parity-like, which this probe cannot learn. No training distribution reaches that scale.

**Verdict: DEAD** as a source of new structure. As an instrument it is calibrated: it detects information that is locally encoded (power-of-2 bases follow the base-2 curve) and degrades or fails when the information is carry- or parity-encoded. Attribution would point back at the low bits, which is Terras's theorem.

## 4. Automated barrier tester (deep)
Tool: barrier.py. Input: a lemma, written as constraints on parity words (forbidden words, block languages, linear frequency constraints, growth). Two modes:
- *Entropy mode.* h* = the maximal entropy of an ergodic measure obeying the constraints, per strongly connected component. It is computed by convex duality, h* = min_{λ≥0} [log₂ρ(A_λ) − λ·c], after an LP feasibility check.
- *Model-orbit mode.* Sample words from the optimal Markov measure and run the integrality proxies. These are the shadowing "Liouville" test of frontier.md, its certificate ℓ₀ = longest repeat + 1 − drawdown, and Dubickas's complexity bound.

Calibration [checked, barrier.txt, barrier_apply.txt]:
- It reproduces hplus.py exactly: full 0.9500, YAH 4.14 0.3209, test (a) 0.1436, toy {1,7,13} 0.1566, test (b) 0.1638.
- It returns h* = 0 for the proved YAH cases (avoid 2, 3, 4, {1,5} mod 8).
- Sturmian words of irrational slope in (log₃2, 0.8412) are proved excluded. They fail the Liouville test at every ℓ₀ tried (10⁴–2·10⁵ violations) and have longest repeats linear in length, so no certificate.
- Sampled positive-entropy words of all four test problems pass every Liouville test above ℓ₀ = 38 (full), 127 (4.14), 503 (test a) and 332 (test b). They have 0 violations at those ℓ₀ and many below.

Lemmas from earlier rounds:
| Lemma (source) | Tester output | Verdict |
|---|---|---|
| M3 step (i) "positivity step": a divergent orbit cannot shadow zero-entropy growing patterns most of the time (dynamics.md M3) | zero-entropy words W_ε (−5-cycle runs using 1−ε of the budget) pass the method's own test for ε = 0.55, 0.7 (0 violations at ℓ₀ = 2000, p ≤ 2600) and fail for ε = 0.3, 0.45 | not provable by shadowing + budget (reproduces frontier.md §4(d) automatically) |
| Two-base budget inequality (arithmetic.md) / M5 entropy-decrement inequality (dynamics.md) | on genuine integer segments following growing words, I(last j odd-step gaps; next ⌈j log₂3⌉ bits) equals the model's own value (Bernoulli: 0.0002/0.0046/0.032 vs shuffled 0.0003/0.0047/0.033); on random 4000-bit descending orbits ≈ shuffled; excess appears only on full orbits down to 1 (0.096 vs 0.012), i.e. where values are a few bits long | killed: the coupling is pure size bookkeeping at the bit-length scale |
| "odd density > log₃2 forces aperiodicity" read over Z₂ (López–Stoll-type) | every growing periodic word has odd density > log₃2 and a periodic (negative rational) 2-adic value; integer ones −1, −5, −17 | any proof not using positivity is refuted (B1 check) |

**Standing-tool assessment.** Keep it.
- *Cost.* Entropy mode runs in seconds; model-word mode in minutes (the three-lemma batch took 5.4 min).
- *Calibration.* It is calibrated on both sides: it reproduces every h+, gives 0 on the proved controls, and the Sturmian controls fail as they must. It cut three earlier lemmas without human analysis.
- *Limits.*
  - It checks necessary conditions only; passing it proves nothing.
  - It sees only constraints expressible as parity-word languages plus linear frequency constraints.
  - Its integrality proxies are heuristic and depend on ℓ₀.
  - Like everything in this report, it is blind to integrality at the bit-length scale beyond those proxies.
- *Protocol.* Run every proposed lemma through it first. If h* > 0 and model words pass the proxies above the certified ℓ₀, the proposer must name the ingredient that is false for 2-adic model points (the sign, or integrality at the bit-length scale) before any proof effort.

**Verdict: PARTIAL**, as a tool rather than a proof method. Its zero-entropy verdicts are exact; its positive-entropy verdicts are barriers.

## 5. Own far-fetched idea: "the parity is the digit sum of your own history" (base 3)
**(i) Inspiration and idea.** Several AI successes came from a change of representation that made the target short or local: AlphaTensor's decomposition game and FunSearch's programs-as-constructions [mem]. For Collatz itself, Charton–Narayanan's base dependence shows that representation decides learnability [pre]. The representation tried here is base 3.
- [proved] x mod 2 = s₃(x) mod 2, because 3^i ≡ 1 mod 2.
- Write x = 3^s q + r with 0 ≤ r < 3^s. Then e_k = Φ_k ⊕ π_k, where the history bit Φ_k = r_k mod 2 depends only on the parity word since the s-th most recent odd step (IFS identity), and the high-part bit is π_k = q_k mod 2.
- Equivalently: halve x in base 3 from the top digit down; the remainder that falls out at the bottom is the next parity.

Far-fetched hope (Gelfond / Mauduit–Rivat style): along every orbit the high-part bit is pseudorandom and independent of the history bit. Φ_s is nearly fair for s ≥ 6, so e would then be fair, giving odd density 1/2 < log₃2 and no divergence.

**(ii) Cheap test** [checked, base3_history.py, base3_history.txt]. The identity e = Φ ⊕ π was verified at every step.

| Orbits | P(e=1) | I(π;Φ) at s = 1, 3, 6, 8 (bits) | I(e;Φ) |
|---|---|---|---|
| (A) 20 random 3000-bit orbits, 60k steps | 0.497 | 0.0000 at every s | ≤ 0.0001 |
| (B) n = r_w < 2^4000 following Bernoulli(0.65) words, 19,900 steps | 0.656 | 0.054, 0.063, 0.071, 0.072 → model 1 − H(0.656) = 0.0717 | ≤ 0.0002 |
| (C) the same orbits after the forced segment, 15k steps | 0.499 | 0.0000 at every s | ≤ 0.0001 |
| (D) 3x−1 cycles {5,7,10} and {17,…,136} (positive integers) | 0.667, 0.636 | π ≡ 0 for s ≥ 3 resp. 5 | 0.918 = H(2/3), 0.946 = H(7/11): e = Φ |

Small check: P(Φ₁ = 1) = 0.334 in (A) and 0.255 in (B), matching (1−p)/(2−p).

**(iii) Reading.**
- In (B) the future parity stays independent of the 3-adic history, exactly as in the 2-adic model. The bias needed for growth sits in the coupling of the high part to the history, with exactly the model value 1 − H(p). Any word of length ℓ is realized by some n < 2^ℓ, so "π independent of Φ" fails on genuine integers for about bit-length many steps.
- For bounded orbits (D) the high part is empty and the history alone decides the parity. This is the same identity, with a biased outcome, for the sign-flipped map.
- Mauduit–Rivat-type theorems need arithmetic structure in the sequence [mem]: Fourier decay of digit functions plus type I/II sums for primes, and polynomial structure for squares. Orbits are exponential-type sequences, where even the simplest digit questions are open (Erdős: 2^k has a ternary digit 2 for every k > 8 [mem]). There, Gelfond-type equidistribution can fail outright: s₃(2^k) is even for every k ≥ 1, by the identity.

**Verdict: REFORMULATION (DEAD as a route).** The identity is exact and pretty. But the pseudorandomness it needs is equivalent to local fairness of the parities. It fails on integers at block lengths up to the bit length, and it is false for the 3x−1 sign.

## Sources
- D. J. Rudolph, "×2 and ×3 invariant measures and entropy", Ergodic Theory Dynam. Systems (1990) [ref: Cambridge Core abstract page opened. The abstract states: for coprime p, q and a measure invariant under both maps and ergodic for the semigroup, if μ is not Lebesgue then both maps have entropy zero. Volume 10 and pages 395–406 are [mem].]
- B. Host, "Nombres normaux, entropie, translations", Israel J. Math., doi:10.1007/BF02761660 [ref: MaRDI review page opened. It confirms a criterion for μ-a.e. normality in a base that generalises Rudolph, proved via entropy versus conservativity of p-adic translations. The record dates it 1996; vol. 91 (1995) is the usual citation [mem]. The exact positive-entropy normality statement is [mem].]
- T. Tao, "The Erdős discrepancy problem", arXiv:1509.05363 [pre: abstract opened. It confirms the reduction to a stochastic completely multiplicative function and a logarithmically averaged Elliott conjecture. The abstract does not name the entropy decrement argument; my description of it is [mem].]
- F. Charton, A. Narayanan, "Transformers know more than they can tell — Learning the Collatz sequence", arXiv:2511.10811 (13 Nov 2025) [pre: abstract opened. Accuracy depends on the base: 24 and 32 up to 99.7%, 11 at 37%, 3 at 25%. Models learn classes of inputs sharing a residue mod 2^p, and errors come from loop lengths.]
- A. Davies et al., "Advancing mathematics by guiding human intuition with AI", Nature 600 (2021) 70–74, doi:10.1038/s41586-021-04086-x [ref: PubMed abstract opened. It confirms the method (ML finds patterns, attribution interprets them, results guide intuition) and the two results (knots; the combinatorial invariance conjecture for symmetric groups). The author list beyond Davies, and the signature / Kazhdan–Lusztig details, are [mem].]
- u/tame_orbits, "Binary windows of Collatz orbits are asymptotically invariant under ×2 and ×3: what measure rigidity gives, and why it does not constrain the density of odd steps", rStation paper 170, 18 Nov 2026, https://rstation.ai/problems/collatz/papers/170 [pre: page opened. The reviewer report shown on the page is part of the page, not an independent check.]
- [mem], not opened:
  - M. Hochman, P. Shmerkin (Annals 2015).
  - B. Host, A. Maass, S. Martínez (algebraic cellular automata).
  - Shmerkin; Wu (Furstenberg intersection conjecture).
  - R. Terras (1976).
  - I. Krasikov, J. Lagarias (2003; the 0.84 tree bound).
  - J. Lagarias (2-adic conjugacy, 1985).
  - Curtis–Hedlund–Lyndon theorem.
  - C. Mauduit, J. Rivat (Gelfond's problems for primes and squares).
  - Erdős's ternary conjecture on 2^k (and Lagarias 2009).
  - AlphaTensor (Fawzi et al. 2022); FunSearch (Romera-Paredes et al. 2023).
  - Yolcu–Aaronson–Heule (Conjecture 4.14).
  - López–Stoll; Dubickas.
