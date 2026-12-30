# Check of the 2026 claims beyond Hercher's m <= 91

Status: DRAFT, being filled in (2026-12-21).

## Sources and limits
- Repository text was read only through the WebFetch service on GitHub blob pages (no git/gh, no clone, no Lean).
  The service returns only short exact quotes (<= ~125 characters each), so quotes below are fragments; every
  quote links to its file. Many pages stayed unread because of the fetch service's shared rate limit (not the
  site's); github.com tree/ and raw/ pages are robots-blocked for the service, and this session's proxy has no
  GitHub access to these repositories (one curl of a raw link returned "GitHub access to this repository is not
  enabled for this session"), so no file was downloaded.
- Several answers came from the service's stored copies: claim-1 README snapshot dated 2026-09-28, claim-2
  README snapshot 2026-12-13. The repositories may have changed since.
- curl to zenodo.org is refused by this session's proxy (HTTP 403); the Zenodo .tex was rate-limited twice and the
  PDF came back as binary, so claim 3 is judged from its record pages only.
- Hercher published a corrigendum (https://cs.uwaterloo.ca/journals/JIS/VOL26/Hercher/corrigendum.pdf, undated on the
  page): the derivation of an inequality in the proof of Theorem 21 (bottom of p. 14) was wrong; the corrected claim
  bounds T(n_{m-m2+1}) + sum_{i>m-m2+1} T(n_i) by about 3/(2^v-1) + 3(m2-1)/(2^{v delta}-1) with
  v = (m2/m) K (delta-1)/(delta^{m2}-1) (exponent placement read from a garbled extraction), proved via
  x_i = log2(n_i+1), Lemma 8 (k_i <= x_i), Lemma 20 (n_{i+1} < n_i^delta), Remark 7 (T(n_i) < 3/n_i). Credit to Xinjun
  Wang. Any claim that reuses Theorem 21 should use the corrected form.

## Background numbers (recomputed here, scripts in /tmp/cc_scripts and /tmp/cc_mine)
- log2 3 = [1; 1, 1, 2, 2, 3, 1, 5, 2, 23, 2, 2, 1, 1, 55, ...]; convergent 43 is
  P/K = 325919355854421968365 / 205632218873398596256, next partial quotient a_44 = 37 (then 4, 55, 1, 1, 49).
- Lambda = P ln2 - K ln3 = 8.9007552246e-23 for that pair; log2(1/Lambda) = 73.25, log2(2/Lambda) = 74.25,
  log2(92/Lambda) = 79.77 (our n_0 < 1.03e24).
- Simons-de Weger ceiling 1.4784 m delta^m: 2.14e20 (m=91), 3.43e20 (m=92), 1.41e21 (m=95), 2.38e22 (m=101),
  4.55e26 (m=122), 2.97e27 (m=126), 1.59e36 (m=169).
- Largest total of the first two climbs for odd n < 2^N (residue method of /tmp/cc_scripts/tworise.py, which matches
  brute force for N <= 18): M(71)=78, M(72..80)=84, M(90)=96, M(100)=105, M(118)=124, M(122)=128, M(189)=196,
  M(195)=200, M(301)=308, M(310)=318.
## Claim 1 - Justin Alick, Lean 4, "every nontrivial cycle has >= 102 local minima" (m <= 101)
Repo: https://github.com/justinalick/collatz-m-cycles-101-lean (README read from the fetch service's stored copy of
2026-09-28; Lean files read live on 2026-12-21). Toolchain per README: leanprover/lean4:v4.35.0-rc3. Not refereed;
README says it was prepared with Claude Code.

(a) Statement and hypotheses.
- [Collatz/MCycle101.lean](https://github.com/justinalick/collatz-m-cycles-101-lean/blob/main/Collatz/MCycle101.lean)
  (85 lines; `Collatz.lean` just does `import Collatz.MCycle101`):
  `theorem no_101_cycle_2_71 (hX : ∀ n, 0 < n → n ≤ 2 ^ 71 → Reaches T n 1) (hR : RhinBound) :`
  conclusion (README): `∀ x p, 0 < x → 0 < p → T^[p] x = x → x ≠ 1 → x ≠ 2 → 102 ≤ numLocalMin x p`.
  The proof combines `no_92_cycle_2_71`, `no_94_cycle_2_71`, `no_96_cycle_2_71` (`have h96 := no_96_cycle_2_71 hX hR x p hx hp hcyc hx1 hx2`),
  per-m "floor" lemmas for 97..101, and ends with `omega`.
- [Collatz/Defs.lean](https://github.com/justinalick/collatz-m-cycles-101-lean/blob/main/Collatz/Defs.lean):
  `def T (n : ℕ) : ℕ := if n % 2 = 0 then n / 2 else (3 * n + 1) / 2`;
  `def Reaches (f : ℕ → ℕ) (n m : ℕ) : Prop := ∃ k, f^[k] n = m`;
  `oddCount f n (k+1) = oddCount f n k + f^[k] n % 2`. So p = K + L in the shortcut-map convention used by Hercher.
  (`numLocalMin` is defined in another file; its definition was not read - rate limit.)
- Hypothesis 1, hX: Barina's verification. README: "Bařina verified that every n < 2^71 reaches 1" and
  "n = 2^71 is a power of 2." Matches Barina (J. Supercomput. 81 (2025), art. 810) as cited.
- Hypothesis 2, RhinBound, [Collatz/HercherRhin.lean](https://github.com/justinalick/collatz-m-cycles-101-lean/blob/main/Collatz/HercherRhin.lean)
  (149 lines), docstring "Simons and de Weger, Lemma 12 (from Rhin's transcendence measure for `log 3/log 2`":
  `∀ x p : ℕ, 0 < x → 0 < p → T^[p] x = x → x ≠ 1 → x ≠ 2 → 1 ≤ oddCount T x p →`
  `Real.exp (-(133 / 10 * (46057 / 100000 + Real.log (oddCount T x p)))) <`
  `(p : ℝ) * Real.log 2 - (oddCount T x p : ℝ) * Real.log 3`
  i.e. Lambda > exp(-13.3 (0.46057 + ln K)) but only for (K, p) coming from a nontrivial T-cycle. README: these are
  theorem parameters, "not axioms"; the README says the axiom audit shows only propext, Classical.choice, Quot.sound.
  Same file: `K_lt_of_rhin` (91 minima => K < 7,941,964,418,702,608,664,581) and `no_91_cycle_of_rhin`, i.e. the
  Simons-de Weger ceiling is NOT used; ceilings are re-derived in Lean from RhinBound + (corrected) Theorem 21.

- README on Hercher: "formalized in full from the same two hypotheses (`Collatz.hercher_theorem`, `Collatz/Hercher*.lean`)",
  "with the corrigendum of June 2026; the error it repairs was found by Xinjun Wang". Rhin is cited as
  "G. Rhin, "Approximants de Padé et mesures effectives d'irrationalité", Progr. Math. 71 (1987) 155–164," and kept as a
  hypothesis because "It is a transcendence-theory input that is not in Mathlib."

(b) New ingredient beyond Hercher: a "two-rise bound" plus a chain argument over consecutive local minima.
- README: for odd n < 2^N, "the first two ascending runs of its orbit have total length at most" M(N);
  "M(N) is only slightly larger than N (for example M(74) ≤ 84)", "checked by the kernel for every N used (up to 23 446)".
  Independent check here: M(74) = 84 exactly (tworise.py residue method), so the example is right and tight.
- [Collatz/MCycleChain.lean](https://github.com/justinalick/collatz-m-cycles-101-lean/blob/main/Collatz/MCycleChain.lean)
  (428 lines), docstring: "For a cycle with `m` local minima, `K` odd elements and period `p`, label the minima cyclically",
  "`Σ_{t<m} Y_t < K 2^S` is a contradiction (`shape_false`)." Facts used: x_{t+1} <= delta x_t (Lemma 20,
  `logb_nextMin_lt`), k_t <= x_t (Lemma 8), so K = sum k_t <= sum x_t (`K_le_sum_logb`); least element < U_b
  (`least_lt_Ub`, "from Theorem 21 and a lower bound on Λ"); two-step bound from the two-rise table: x_{t+2} <= x_t +
  (delta-1) B - 2 when n_t < 2^N (`def chainG (S B Y : ℕ) : ℕ := Y + (584962501 * B * 2 ^ S + 999999999) / 1000000000 + 1 - 2 * 2 ^ S`).
  `structure ShapeCert` has fields K, P, m₂, N, M, Ub, Pe, Q. `shapeOK` needs `uOK` and either Ub <= 2^71 + 1 or
  (Ub^Q <= 2^Pe and chain sum < K 2^S).
- Two-rise table, [Collatz/MCycleGridLo.lean](https://github.com/justinalick/collatz-m-cycles-101-lean/blob/main/Collatz/MCycleGridLo.lean)
  (99 lines, "Two-rise bounds for the chains: the grid `gridLo` (35 values of `N`)",
  `theorem gridLo_ok : ∀ e ∈ gridLo, TwoRiseBound e.1 e.2`, proved via `twoRiseBound_of_allPairs TwoRise.allPairsN`).
  INDEPENDENT CHECK: the 30 pairs we could read - (72,84) (73,84) (74,84) (75,84) (76,84) (114,120) (115,120)
  (116,120) (117,124) (118,124) (119,124) (120,125) (121,127) (122,128) (123,128) (187,194) (188,196) (189,196)
  (190,196) (191,196) (193,197) (194,199) (195,200) (196,206) (301,308) ... (483,491) (487,495) (501,512) (775,782)
  (799,805) - all equal the exact maximum M(N) from the residue method (tworise.py), none is violated, every one is
  tight (output: /tmp/cc_mine/grid_check.out). So the table is the true two-climb maximum, not a guess.
- README chain paragraph: "Along a cycle, the sizes of consecutive local minima can grow by a factor of at most" /
  "log₂ 3 in the exponent per step, but by the two-rise bound only by about that factor over two steps." /
  "Starting from the least minimum, whose size Hercher's Theorem 21 bounds" ... "the minima cannot reach the total size
  that a cycle with the required number of odd steps needs"; "the finitely many cycle shapes (numbers of odd steps K)
  that survive the bootstrap below the Rhin ceiling" "are listed by a Farey walk and each is excluded by the chain bound."
  Two-rise proof: "This is a finite 2-adic computation, checked by the kernel for every N used (up to 23 446)" "by a
  checker proved sound in `Collatz/TwoRiseCheck.lean`."
- K range per m: bootstrap at the floor 2^71+1, a "stair", a Rhin ceiling, and a Farey walk; shapes that survive are
  listed and killed by chain certificates (MCycle92 docstring below). This replaces both Hercher's last step and the
  Simons-de Weger ceiling.

(c) m = 92 with K = 205632218873398596256. Found verbatim in
  [Collatz/MCycle92.lean](https://github.com/justinalick/collatz-m-cycles-101-lean/blob/main/Collatz/MCycle92.lean) (77 lines):
  docstring "`2⁷¹ + 1` (7 steps, `K ≥ 205632218873398596256`), the stair (31 entries), the Rhin",
  "ceiling `K < 4255360454732984084104`, the Farey walk (43 nodes), 1 listed shape(s)",
  "with their chain certificates (two-rise bounds from `gridLo`).";
  `Ks := 205632218873398596256`, `Kceil := 4255360454732984084104`,
  `certs := [⟨205632218873398596256, 325919355854421968365, 90, 117, 185, 22470003712282620694381, 4753, 64⟩]`,
  `theorem data92_ok : mOK 92 20 gridLo data92 = true := by` (proof `decide +kernel`),
  `theorem no_92_cycle_of_floor (hR : RhinBound) {x p : ℕ} (hx : 0 < x) (hp : 0 < p)` (concl. `numLocalMin x p ≠ 92`).
  Reading of the certificate (checked numerically here): K = q43, P = p43, m₂ = 90, N = 117, M = 185 = floor(delta*117)
  (the corrected-Theorem-21 shape 1/(2^N-1) + (m₂-1)/(2^M-1)), Ub = 22470003712282620694381 = 2/Lambda to 8 digits
  (Ub*Lambda = 2.0000000294), so x(n_0) <= 4753/64 = 74.27 (log2 Ub = 74.25). So the single surviving case is
  killed by the same idea as ours (least element small => minima must grow nearly maximally => sum of x_t < K),
  with Ub = 2/Lambda (ours: ~92/Lambda = 1.03e24) and two-rise bounds instead of a full 2-adic search.
  Rough re-run here with only M(N) for N <= 120 / 200 / 320 already gives sum x_t / K = 0.99 / 0.41 / 0.26 for m = 92,
  so the certificate has a large margin; the 23,446-bit table is needed for larger m (README: worst case "about 80 %",
  m = 101, K = 77 692 117 359 936 589 403 = q41).
  Root node of the Farey walk: `root := ⟨91, 74, 118, 335 / 10 ^ 44, 202780263237295321099, 127940101513462006853, `
  `123139092617126647266, 77692117359936589403⟩` (convergents 42 and 41).

(d) Red flags / caveats.
- Two hypotheses, both stated openly. hX is a computation (Barina 2025) - fine. RhinBound is a numeric/transcendence fact
  taken as a hypothesis; it is weaker than Rhin's theorem because it only speaks about hypothetical cycles, so it is not
  vacuous. Whether the constant form exp(-13.3(0.46057 + log K)) is word-for-word Simons-de Weger Lemma 12 was not
  checked here (paper not accessible); note 0.46057 < ln(log2 3) = 0.4605732, so it is not literally Rhin's H^-13.3 with
  H = K+L; a referee should compare with SdW Lemma 12.
- `decide +kernel` (kernel reduction) is used for the data checks; no `native_decide`, `sorry`, `admit` or `axiom` was
  seen in the files read (MCycle101, MCycle92, MCycleChain, HercherRhin, Defs). The axiom audit / CI result itself could
  not be inspected (Actions pages not fetched).
- CI, [.github/workflows/lean.yml](https://github.com/justinalick/collatz-m-cycles-101-lean/blob/main/.github/workflows/lean.yml)
  (29 lines): `if grep -rnE '(^|[^`])\bsorry\b|(^|[^`])native_decide|^\s*axiom\b' Collatz Collatz.lean; then` ... `exit 1`,
  then `run: lake env lean scripts/AxiomAudit.lean` and `run: lake env lean scripts/Statement.lean`. The grep does not
  look for `admit`, and the workflow does not compare the axiom-audit output with an expected list (it relies on the
  exit status; `#print axioms` does not fail on `sorryAx`), unless AxiomAudit.lean asserts it itself (not read). So
  "the workflow checks this" is only partly backed; a referee should run the audit and read its output.
- Ceiling arithmetic: the m = 91 ceiling 7,941,964,418,702,608,664,581 in `K_lt_of_rhin` equals q44 + q43 exactly
  (the same number Hercher's bootstrap reaches); Kceil for m = 92 is 20.7 * q43.
- Not read (rate limit): TwoRiseCheck.lean (how M(N) <= B is kernel-checked up to N = 23,446), Statements.lean
  (`numLocalMin`), MCycleWalk.lean (`mOK_sound`), scripts/Statement.lean, scripts/AxiomAudit.lean, lean.yml.
- README snapshot is from 2026-09-28; later commits not seen.
## Claim 2 - Syed Abdur Rehman Ali (Abd0r), "launch gates", m <= 126 (certificates m <= 122)
Repo: https://github.com/Abd0r/collatz-m-cycles-launch-gate (README read from the fetch service's stored copy of
2026-12-13). Preprint DOI 10.5281/zenodo.24637571 (record not readable: rate limit). README calls paper/main.pdf a
"Standalone 4-page paper". License MIT.

(a) Statement and hypotheses (README).
- "there is no nontrivial positive integer Collatz ($3n+1$) $m$-cycle for any $m \le 126$"
- "Assuming Bařina's (2025) exhaustive verification that every positive integer $n < X_0 = 2^{71}$ converges to $1$"
- Other inputs visible only indirectly: "Hercher ($m \le 91$, corrigendum 2026)" and a verifier row citing
  "Laurent's explicit Corollary 2 tail ($k \ge q_{119} > 10^{60}$)" plus "all convergents $j \le 118$", i.e. a
  linear-forms-in-two-logarithms bound (Laurent 2008) for huge K and continued-fraction data below q_119. Rhin and the
  Simons-de Weger ceiling are not mentioned. How the start heights 73.30 / 94.00 / 110.00 are derived is not said.

- Further named inputs (README): "Arc-Splitting Theorem ($\Delta = 13$)" ("Partitions the $m$ local minima by proximity
  to $x_{\min}$"), "Upgraded $2.3588$-Bit $2$-Adic Step Lemma" ("Proves $s_i = 1, h_i \in {1, 3, 9}$ forces
  $t_{i+1} \le 1$"), and a "3-adic termination" step: "Applies $3$-adic linear forms in two logarithms to the final
  block", citing "Bugeaud–Laurent 1996, Theorem 4". So besides Barina the proof leans on Hercher (+ corrigendum),
  Laurent 2008 Cor. 2 and Bugeaud-Laurent 1996 Thm 4; none of these is listed as an assumption next to the main result.
- Verifier: "python3 certify_hybrid_record.py" ("Re-run the Outward-Interval Certification (`mpmath.iv`, ~98s)"); no
  expected output given.

(b) New ingredient: bounds on 2, 3, 4 and 5 consecutive climbs ("Hybrid $5$-, $4$-, $3$-, and $2$-Step $2$-Adic Inverse
  Launch-Gates"), computed by C programs ("Multi-threaded exact 4-Step 2-Adic Inverse Launch-Gate engine ($G_4$)",
  "Branchless 64-bit sliding-window + $f_1$-pruned exact 2-Step Launch-Gate engine ($G_2$)", a Metal GPU version), and a
  chain of gated steps:
  "Compresses 60 consecutive steps from naive growth $\approx 7.04 \times 10^{13}$ down to $L_{60} \le 8{,}198{,}880.393$".
  Chain table rows (Chain | Initial L_cap | Gated Steps | Certified Final L_end | Naive Final L):
  "`73.30` hybrid ($1G_5 + 2G_4 + 3G_3 + 19G_2$) | `73.300` | `60` | `8,198,880.393` | $\approx 7.0 \times 10^{13}$"
  "`94.00` hybrid ($1G_5 + 2G_4 + 3G_3 + 18G_2$) | `94.000` | `58` | `6,505,550.136` | $\approx 3.6 \times 10^{13}$"
  "`110.00` ($24G_2$) | `110.000` | `48` | `7,273,892.038` | $\approx 4.3 \times 10^{11}$"
  (Consistent with each k-step gate multiplying the height by about delta: 73.3*delta^25 = 7.3e6.)
  Plausibility check here (brute force, /tmp/cc_mine/kclimb.py): the largest total of the first k climbs over odd
  n < 2^N exceeds N by +2..+6 (k=2), +3..+9 (k=3), +6..+14 (k=4), +9..+16 (k=5) for N = 8..22, i.e. k-climb totals stay
  near N with an excess growing in k, as the gate idea needs. This says nothing about their specific gate numbers.
  Numerics: "Outward interval-arithmetic (`mpmath.iv`) referee verifier for all $m \le 122$, all $r \in {1..m}$".
  Lean: "Zero-dependency Lean 4 (`v4.37.0-rc1`) formalization (7 modules, 0 `sorry`s, standard axioms only)".
  [lean/CollatzCycles/LaunchGate.lean](https://github.com/Abd0r/collatz-m-cycles-launch-gate/blob/main/lean/CollatzCycles/LaunchGate.lean)
  (252 lines, docstring "Half 1 (Idea 4 — Launch-Gate Engine): Exact 2-Adic Step & Congruence Lower Bounds.") contains
  only algebraic lemmas: `theorem three_pow_mod_eight (t : Nat) : 3 ^ t % 8 = if t % 2 = 0 then 1 else 3`,
  `theorem not_eight_dvd_three_pow_add_one (k : Nat) : ¬ (8 ∣ (3 ^ k + 1))`, `launch_gate_mod_zero`,
  `launch_gate_x0_lower_bound`, 3/4/5-step identities. No theorem about cycles; the docstring names
  `launch_gate_h_lower_bound` but the code defines `launch_gate_x0_lower_bound`.

(c) m = 92 / K = q43: nothing in the README singles it out (no 205632218873398596256, no "m = 92"); the visible design
  covers all K at once by start height + gated chain, so q43 would fall under whichever start height applies to it.
  For q43, log2(1/Lambda) = 73.25 and log2(2/Lambda) = 74.25, so the 73.30 row only covers q43 if their least-element
  bound has constant <= ~1.04 (claim 1 needs 2). Not verifiable without paper/main.tex, certify_hybrid_record.py and
  hybrid_record_certificates.json, which the fetch service would not return (rate limit, two tries each).

(d) Red flags.
- Headline m <= 126 vs certificates m <= 122: README: "Machine-readable certified Launch-Gate chains and $m \le 122$
  certificate"; no README sentence mentions 123, 124 or 125. Nothing visible covers m = 123..126.
- The Lean part does not state the theorem; "Every structural identity is machine-checked" is true only of small lemmas.
- Gate bounds (the key numeric facts) come from C/GPU programs described as "exact" but not as exhaustive proofs; the
  Python referee checks the chain arithmetic with interval arithmetic; whether it recomputes the gates was not visible.
- A 4-page paper for a result of this size; the derivation of the start heights is not in the README.
## Claim 3 - Zenodo 25217463, Qiyuan (Alex) Gu (University of Chicago), m <= 169
Record https://zenodo.org/records/25217463 = v5, "There are no Collatz m-cycles with m ≤ 169", published 2026-12-14,
CC-BY-4.0, files collatz_m170.tex (62.6 kB), collatz_m170.pdf, collatz_m170.bib. A newer version exists:
https://zenodo.org/records/25225225 = v6 (2026-12-15) "Nontrivial Collatz cycles have at least 170 local minima",
files collatz_m170.pdf (487.7 kB) and collatz_m170.zip (21.4 kB).
Only the record pages could be read (tex rate-limited twice; PDF returned as binary; proxy refuses zenodo.org).

(a) Statement (v6 description): "every nontrivial cycle of the Collatz map on the positive integers has at least 170
  local minima". v5 abstract: "There are no Collatz m-cycles with m ≤ 169 other than the trivial cycle." Assumptions
  are not spelled out on the record: v5 says it uses "linear forms in logarithms" combined with "published verified
  computations"; the record does not mention 2^71, Barina or Rhin.
(b) New ingredient (as described): "The proof uses an auxiliary polynomial to compare divisibility by powers of two and
  three"; v5: an auxiliary-polynomial argument that treats peaks at widely separated heights together and bounds how
  fast local minima can grow. Keywords: linear forms in logarithms, auxiliary polynomials, Diophantine approximation.
(c) Endgame: "For a nontrivial cycle with at most 169 local minima, the resulting estimates leave just two possible
  periods"; "These restrictions allow us to exclude both periods by published integer computations." (v5: "an
  existing integer computation excludes"). The two periods and the computation are not named on the record pages, so
  whether one of them is P = 325919355854421968365 (K = q43, followed by a_44 = 37) could not be checked. (Plausible
  candidates are convergents followed by large partial quotients, e.g. q43 (a_44 = 37) and q45 (a_46 = 55).)
(d) Red flags: six versions in about a day or two (v5 2026-12-14, v6 2026-12-15) with a retitled claim; single
  author preprint, not refereed; "published integer computations" for two specific periods is the load-bearing step
  and is unnamed on the record. m <= 169 is far beyond the other claims (the Simons-de Weger ceiling at m = 169 is
  1.6e36), so the auxiliary-polynomial growth bound must be much stronger than two-rise bounds; untested here.

## Claim 4 - ResearchGate 408180567, "NON-EXISTENCE OF COLLATZ m-CYCLES FOR m ≤ 95"
One fetch attempt: failed at the site (client_error), nothing retrieved. A web search for the title found no other
copy (only Hercher's paper). Nothing about authorship, method, assumptions or the m = 92 case could be checked.
