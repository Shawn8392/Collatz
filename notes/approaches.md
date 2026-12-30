# Collatz: a skeptical map of proof strategies

*21 Dec 2026. T(n) = n/2 or (3n+1)/2; Syr = the odd-to-odd map. Tags: **[ref]** refereed; **[pre]** preprint or code, not refereed; **[mem]** from memory, not re-checked today. "Ours" = computed for this note. Scripts: copied to /mnt/project-files/collatz/approaches/ (they were first written in /tmp on the worker machine).*

**Bottom line.** Every known method either works in measure (Terras, Tao, transfer operators), and so cannot see a single bad orbit, or produces finite certificates that must grow without bound (cycle bounds, LP exponents, SAT). Nothing known turns "almost all" into "all". A laptop can still set certified records and use small Collatz-like variants to find exactly where a technique breaks.

## 1. Parity vectors and 2-adic methods
**Idea.** n mod 2^k fixes the first k parities of its T-orbit, and vice versa. On the 2-adic integers Z₂ the parity map Q∞ is a measure-preserving homeomorphism that conjugates T to the shift. Its inverse Φ is the Bernstein–Lagarias conjugacy.

**Best.** Terras 1976 and Everett 1977 [ref]: the stopping time is finite on a density-one set. Bernstein 1994 [ref]: the conjecture is equivalent to Z⁺ ⊆ Φ(⅓Z). Bernstein–Lagarias 1996 [ref]: Φ mod 2ⁿ is a permutation of order 2^{n−4}; ours (phi_perm.py) confirms this for n = 6–16.

**Barrier.** Z⁺ is a countable, Haar-null subset of Z₂. Anything proved for almost every 2-adic integer, or for every residue class, also holds for odd-denominator rationals, which carry other cycles: −1, −5 and −17 (ours, negcycles.py; the −17 cycle meets all 8 classes mod 8), plus many rational cycles (Lagarias 1990 [ref]). A proof must use size and positivity.

**Try.** Terras's coefficient-stopping-time (CST) conjecture says the first k with 3^{#odd}/2^k < 1 is already the stopping time. CST implies there are no nontrivial cycles: at a cycle's minimum the coefficient drops below 1, but the orbit never goes below its start. The latest range we found is κ < 105,000 (Garner 1981, using verification to 2·10⁹; Terras had κ ≤ 2593) [ref, via Lagarias's bibliography]. Redo Garner with X₀ = 2⁷¹.

## 2. Tao (arXiv 1909.03562; Forum Math. Pi 10 (2022) e12) [ref]
**Idea.** Follow Syr to its first passage below x. Show that log-uniform measures at scales y and y^α are approximately transported into each other, then iterate. The engine is Prop. 1.17: for 3∤ξ, the characteristic function of the "Syracuse random variable" Syrac(Z/3ⁿ) is ≪_A n^{−A}. It is proved with a two-dimensional renewal process that is forced through "white" points between "triangles".

**Best.** For any f → ∞, min-orbit(N) < f(N) for almost all N in logarithmic density. Gonçalves–Greenfeld–Madrid (Indiana Univ. Math. J. 74 (2025)) [ref] extend this to "divide by p, else multiply by q and translate" maps.

**Barrier.** The result is measure-theoretic by design: one divergent orbit, or infinitely many cycles, has density zero. Tao's Remark 1.4: even "≤ C₀ for almost all N" is "likely to be almost as hard to settle as the full Collatz conjecture", since a bad orbit would heuristically capture a positive density of N. Natural density, and whether a positive density of N reach 1, are open in refereed work (Tao's 2020 post).

**Try (ours, tao_charfn.py).** max_{3∤ξ}|φₙ(ξ)| = 0.577, 0.378, 0.252 … 0.0383 (n = 10), 0.0221 (n = 13). For n = 9–13 the worst ξ are ±2^j with 3ⁿ/2^j ≈ 14–32. The local log–log slope steepens from −1.7 (n = 6→9) to −2.1 (n = 9→13): superpolynomial decay is plausible, exponential is not yet visible. (Ben Green, in Tao: an explicit version plus verification could give Collatz on a positive log-density set; a long project.)

## 3. Krasikov–Lagarias inverse-tree counting
**Idea.** φ_k^m(y) is the fewest predecessors ≤ 2^y·a over a ≡ m (mod 3^k). These quantities satisfy difference inequalities mod 3^k. A positive feasible point of the linear program L_k(λ) gives φ ≥ c·λ^y, hence π_a(x) ≫ x^{log₂λ}.

**Best.** x^{0.84} (k = 11; Acta Arith. 109 (2003)) [ref]. Unrefereed 2026 code, dpalmqvist/kollatz [pre], certifies k = 12–22 with exact integer checks and reaches γ = 0.925 at k = 22. It also has Lean checks up to 0.914 (k = 20), built on Lech Mazur's framework.

**Ours.** kl_pf.py recasts the LP as a monotone Perron–Frobenius problem. It reproduces KL's Table 2 to 6–7 digits for k = 2–11 in about a second, and gives λ₁₂ = 1.80642 (γ = 0.85314), which matches the kollatz k = 12 row.

**Barrier.** Even λ_k → 2 only gives x^{1−ε}, which is still density zero, and KL believe the LP already extracts everything the inequalities contain. Whether λ_k → 2 at all is open: the kollatz values γ₁₂…γ₂₂ are consistent both with a geometric approach to about 0.98 (increment ratio 0.92) and with a power law 1−γ ≈ 3.6·k^{−1.25} tending to 1 (ours).

**Correlation (ours).** The optimal KL weights c_k^m track Tao's distribution P(Syrac(Z/3^k) = m). The correlation of logs is 0.976, 0.980, 0.982 and 0.984 for k = 6–9 (kl_vs_syrac.py), and c ≈ P^s with s rising from 0.64 to 0.73. Plugging c = P^s itself into the LP fails, because the m ≡ 5 (mod 9) rows break (kl_ansatz.py). The kollatz notes (AVENUES, avenue 28) report a related identification of the Perron vectors with a 3-adic stationary measure, so this link is not new.

Tao (blog, 25 Jan 2020) shows that if c_n := min_b P(Syrac(Z/3ⁿ) = b) = 3^{−n+o(n)} (that is, β = 1), then γ → 1. Ours (syrac_cn.py): c_n·3ⁿ falls from 1 to 0.0441 at n = 15. His Lemma 2 (c_{a+b−1} ≥ c_a·c_b) then gives the rigorous bound β ≤ 1.274, but the data cannot tell β = 1 from β ≈ 1.05.

## 4. Cycle exclusion (brief; already done here)
- Steiner 1977 [mem] ruled out 1-cycles.
- Simons–de Weger (Acta Arith. 117 (2005)) [ref], then Hercher (J. Integer Seq. 26 (2023) 23.3.5) [ref]: no m-cycles for m ≤ 91. Hercher's June 2026 corrigendum repairs the proof of Thm 21; the statement is unchanged.
- The verification bound is 2⁷¹ (Barina, J. Supercomput. 81 (2025)) [ref].

**Barrier.** Each new m needs a larger verified range and a favourable continued fraction of log₂3, so m grows only about like log X₀. Tao (2011 blog) argues that a proof of "no cycles" must use transcendence theory, or new ideas that "create exponential separation" between powers of 2 and 3.

## 5. Yolcu–Aaronson–Heule (arXiv 2105.14697; J. Autom. Reasoning 67 (2023) art. 15) [ref]
**Idea.** Build a mixed binary–ternary string rewriting system whose termination is equivalent to Collatz. Search for natural or arctic matrix interpretations (ranking functions) with SAT.

**Could.** They proved the equivalence, and that Zantema's unary system admits no natural-matrix proof. They found automated proofs for:
- Farkas's variant;
- all 11 subsystems with one rule deleted;
- "every nonconvergent orbit meets each class mod 4, and the classes 2, 3, 4 and 6 mod 8".

**Could not.** Conjectures 4.11–4.14, with a $500 prize for resolving any of them: every nonconvergent orbit meets 1, 5, 7, or {5 or 7} (mod 8). Conjecture 4.14 is equivalent to the convergence of H(n) = 3n/4 if 4 | n, (9n+1)/8 if n ≡ 7 (mod 8), and stop otherwise.

**Ours: a growth-entropy test (hplus.py).** "Avoid class r" amounts to forbidding certain 3-bit words in the T-parity sequence. For each strongly connected component of the resulting subshift we compute its entropy and the growth of its cycles. h⁺ is the largest entropy of a growing invariant measure, in bits per step.

| variant (orbit avoids) | status | h⁺ |
|---|---|---|
| nothing (full Collatz) | open | 0.950 |
| 1 / 5 (0 behaves like 5) | open | 0.703 / 0.694 |
| 7 | open | 0.359 |
| 5 and 7 | open | 0.321 |
| 2, 3, 4, 6; {1,5}; {1,7}; any class mod 4 | proved | 0 or none |

The proved/open split is exactly "no positive-entropy component contains an expanding cycle". In that case an elementary argument works (our sketch, not written out): finite-state descent in the contracting components, plus the fact that an orbit stuck on an expanding cycle is that cycle's rational 2-adic point. Of the 28 pairs of classes mod 8, only {0,5}, {0,7} and {5,7} come out Collatz-like.

In 4.13 and 4.14 the only expansion comes from shadowing the −5 cycle (parity 110, max growth log₂(9/8)/3 ≈ 0.057 bits/step). All four open statements fail on the negative integers (the −1 and −5 cycles), so a proof must use positivity. H-orbits below 2·10⁶ stop within 15 steps (ours).

**Barrier.** No finite-state ranking function can exist once there is a positive-entropy family of growing patterns. Matrix interpretations are richer than that, but YAH found none for these cases.

**Feasible for us?** Not 4.11–4.14 by brute-force SAT. The h⁺ = 0 cases are feasible as machine-checkable lemmas, and the diagnostic can pick intermediate targets.

## 6. Conway's undecidability
Conway (1972) [ref, via Lagarias's bibliography] showed that maps affine on residue classes simulate Minsky machines. For such maps, "does the orbit of 2ⁿ reach another power of 2?" is undecidable (FRACTRAN followed in 1987). Kurtz–Simon (TAMC 2007, LNCS 4484) [ref, via the bbchallenge wiki] showed that "does every orbit reach 1?" is Π⁰₂-complete for this class.

**Implications.** (1) No uniform method proves convergence for all such maps, so a proof must use 3x+1-specific arithmetic: the drift log(3/4) < 0, Baker-type bounds for log₂3, the residue structure. (2) It says nothing about 3x+1 itself; independence from ZFC is speculation [mem]. (3) BB(5) is settled and Coq-verified (bbchallenge, arXiv 2509.12337) [pre]; the 6-state "Antihydra" iterates ⌊3h/2⌋ with a parity counter and must be understood before BB(6) can be settled. **Sanity test:** run any automated method on maps known to have divergent orbits; if it "proves" them convergent, it is unsound.

## 7. Links to other hard problems
- **Furstenberg ×2×3.** Measure rigidity is still open; Rudolph (1990) settled the positive-entropy case [mem]. The intersection conjecture is proved (Wu, Ann. of Math. 189 (2019)) [ref]. The shared theme is that multiplicatively independent 2 and 3 should equidistribute digits; Tao's Prop. 1.17 is a quantitative 3-adic instance of it. We found no reduction in either direction.
- **Mahler's 3/2 problem.** Z-numbers are at most countable, with at most x^{0.7} below x (Mahler 1968) [ref]. By Mahler (YAH Thm C.2), a Z-number in [n, n+1) forces the orbit of n under M(n) = ⌈3n/2⌉ to avoid 3 (mod 4). So "every M-orbit hits 3 mod 4", a generalized-Collatz statement, implies Mahler's conjecture. That is a genuine reduction, but to a cousin of 3x+1, not to 3x+1 itself.
- **Erdős on the ternary digits of 2ⁿ.** At most 1.62·X^{0.631} exponents n ≤ X give 2ⁿ with no digit 2 (Narkiewicz 1980). Lagarias (J. London Math. Soc. 2009) [ref] notes that the methods see only the top or bottom ~log X digits. This is the same "orbit must avoid a Cantor set" shape as YAH 4.14, whose avoiding set is a Cantor set of dimension 0.406 in Z₂ (ours).
- **Verdict.** No implication between 3x+1 and any of these is known. They share one obstacle: combining archimedean (leading-digit) and p-adic (trailing-digit) information about the same orbit.

## 8. Transfer-operator, ergodic and spectral approaches
**Known.** On Z₂, T is strongly mixing, Haar measure is preserved and Syr valuations are iid Geom(2) (Matthews–Watts 1984; Tao Rem. 1.10) [ref]: a perfect spectral gap that says nothing about Z⁺. Residue-class Markov chains (Matthews–Watts 1985; Buttsworth–Matthews 1990; Leigh 1986) [ref] predict class frequencies of divergent orbits under Leigh's "guiding conjecture" that probability-zero events do not occur. Berg–Meinardus 1994/95 [ref] restate the conjecture via generating functions; Berg–Opfer (CMFT 13 (2013)) [ref] reduce the negative-start case to "at most three independent holomorphic solutions"; Opfer's 2011 claimed proof on this route was withdrawn after flaws were found. Siegel (arXiv 2412.02902, math.GM) [pre] recasts periodic points with (p,q)-adic Fourier analysis; it claims no proof.

**Barrier.** These are equivalences or averaged statements. An operator argument that never uses positivity must also accept the −1, −5 and −17 cycles and the three cycles of 3n−1. Tao's 3-adic estimate is the only spectral input that has produced a theorem.

**Try.** Our c_n and φₙ data (§2–3) are exactly these spectral quantities; push them to n = 16–17 with FFT convolution.

## 9. Other 2020–2026 work, by status
**Refereed:** Tao (2022); Gonçalves–Greenfeld–Madrid (2025); YAH (2023); Hercher (2023, with the 2026 corrigendum); Barina (2⁶⁸ in 2021, 2⁷¹ in 2025).

**Not refereed:** kollatz (2026; certified LP exponents, the most substantive); Rees (arXiv 2404.12279, 2024; conditional only); Mazur/ProofAtlas (2026; Lean formalization of density-one descent in O(log N) steps, AI-developed, reviewed only by an AI); Chang (arXiv 2603.11066, 2026; LLM-assisted, "630 formal results", says it is not a proof); Petojević–Tamura (arXiv 2611.39424, 2026; coalescence rates, partly garbled text). Treat all as unverified until re-derived. We saw no credible claim of a full proof.

## Three directions for us
**A. Preimage density through the Syracuse measure (KL ↔ Tao).**
- *Why:* this is the one line where laptop-scale hardware set records recently, our code reproduces it in seconds, and the 0.98 correlation suggests an explicit feasible vector built from Syrac.
- *First experiment:* look for a corrected ansatz, such as c = P^s·w(m mod 9) or a "min over lifts" smoothing of P_k, and test its feasibility with kl_ansatz.py for k ≤ 12. Separately, re-verify one kollatz certificate in exact rationals.
- *Positive result:* an analytic proof that λ_k → 2, so that x^{1−ε} of the integers below x reach 1. That is the strongest possible statement of this kind, but it is still not positive density.

**B. "Baby Collatz" problems with the growth-entropy lens.**
- *Why:* 4.13 and 4.14 are published conjectures with a prize, strictly weaker than Collatz, and they have one expanding mechanism: shadowing −5. That is the setting the project's 2-adic climb search was built for. An H-climb sends n + 1 = a·8^j to a·9^j − 1.
- *First experiment:* port blocker_search.py to H. Bound survival time in terms of log n, and exclude H-cycles in Hercher's style. Use hplus.py to build a ladder of variants with 0 < h⁺ < 0.32 by forbidding extra words mod 16 or 32.
- *Positive result:* a proof of 4.14, which would be the first published Collatz-like conjecture settled by a "for all" argument. Failing that, a sharp record of which variants the method reaches, which locates the obstruction.

**C. Terras's CST conjecture on the cycle side.**
- *Why:* CST implies there are no nontrivial cycles, it can be checked one parity vector at a time, and it reuses the project's continued-fraction and 2-adic code. The latest published range we found dates from 1981.
- *First experiment:* re-derive Garner's criterion with X₀ = 2⁷¹, then let the blocker search prune parity vectors with κ ≤ L directly.
- *Positive result:* a new verified CST range, with cycle bounds as a corollary. This is modest but likely to work.

## Sources (pages opened for this note)
- Tao, arXiv abstract: https://arxiv.org/abs/1909.03562 — full text read from the local copy of the arXiv PDF
- Tao, Forum Math. Pi PDF (citation data only): https://cambridge.org/core/services/aop-cambridge-core/content/view/1008CC2DF91AF87F66D190C5E01C907F/S2050508622000087a.pdf/almost-all-orbits-of-the-collatz-map-attain-almost-bounded-values.pdf
- NSF record for Tao: https://par.nsf.gov/biblio/10527592
- Tao blog posts:
  - https://terrytao.wordpress.com/2019/09/10/almost-all-collatz-orbits-attain-almost-bounded-values/
  - https://terrytao.wordpress.com/2020/01/25/equidistribution-of-syracuse-random-variables-and-density-of-collatz-preimages/
  - https://terrytao.wordpress.com/2011/08/25/the-collatz-conjecture-littlewood-offord-theory-and-powers-of-2-and-3/comment-page-3/
  - https://terrytao.wordpress.com/tag/collatz-conjecture/
- Krasikov–Lagarias: https://arxiv.org/abs/math/0205002 (and local text)
- kollatz (dpalmqvist):
  - https://github.com/dpalmqvist/kollatz
  - https://github.com/dpalmqvist/kollatz/blob/main/RESULTS.md
  - https://github.com/dpalmqvist/kollatz/blob/main/AVENUES.md
- Lagarias bibliographies and overview: https://arxiv.org/abs/math/0309224, https://arxiv.org/abs/math/0608208 (with local texts), https://arxiv.org/abs/2111.02635
- Terras 1976: https://www.impan.pl/en/publishing-house/journals-and-series/acta-arithmetica/all/30/3/101028/a-stopping-time-problem-on-the-positive-integers
- Bernstein–Lagarias 1996: https://www.cambridge.org/core/journals/canadian-journal-of-mathematics/article/3x-1-conjugacy-map/6975BB4A8C46CF6842217043AAF9EC13
- Simons–de Weger: https://impan.pl/en/publishing-house/journals-and-series/acta-arithmetica/all/117/1/82263/theoretical-and-computational-bounds-for-m-cycles-of-the-3n-1-problem
- Hercher: https://www.cs.uwaterloo.ca/journals/JIS/VOL26/Hercher/hercher5.html (and local corrigendum text)
- Barina 2025: https://link.springer.com/article/10.1007/s11227-025-07337-0
- Yolcu–Aaronson–Heule:
  - https://arxiv.org/abs/2105.14697 (and local text)
  - https://link.springer.com/doi/10.1007/S10817-022-09658-8
- Gonçalves–Greenfeld–Madrid:
  - https://arxiv.org/abs/2111.06170 (and local text)
  - https://cris.biu.ac.il/en/publications/generalized-collatz-maps-with-almost-bounded-orbits/
- Generalized Collatz functions, Conway, Kurtz–Simon: https://wiki.bbchallenge.org/wiki/Generalized_Collatz_Function
- Antihydra:
  - https://wiki.bbchallenge.org/wiki/Antihydra
  - https://bbchallenge.org/antihydra
- BB(5): https://arxiv.org/abs/2509.12337
- Lagarias, ternary expansions of 2ⁿ: https://arxiv.org/abs/math/0512006 (and local text)
- Wu 2019: https://annals.math.princeton.edu/2019/189-3/p02
- Mahler 1968 (reprint): https://ems.press/books/dms/252/4994
- Berg–Opfer 2013: https://link.springer.com/article/10.1007/s40315-013-0017-z
- Opfer withdrawal: https://www.i-programmer.info/news/112-theory/2525-collatz-conjecture-proved.html
- Siegel: https://arxiv.org/abs/2412.02902
- Rees: https://arxiv.org/abs/2404.12279
- Chang: https://arxiv.org/abs/2603.11066
- Petojević–Tamura: https://arxiv.org/html/2611.39424
- ProofAtlas: https://www.proofatlas.ai/formalizations/natural-density-log-time-collatz/
