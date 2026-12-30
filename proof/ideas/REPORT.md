# Multi-climb tables M_r for the cycle checker — report

Agent "math", 2026-12-24. This continues the earlier agent's files in this folder, whose run was cut off. Everything here
is exploratory: nothing in `proof/verify_cycles.py`, `notes/`, `lean/` or the JSON tables was changed. All q43 numbers
use M_2 = `two_rise_table.json` + **`extra_snapshot_18.json`** (a frozen copy of `two_rise_extra.json` with 18 points, N ≤ 2,831,830,
taken at the start of this run; another agent is still adding points to the live file).

## 0. Summary

* **Multi-climb lemma** (§1): summing Lemma 3 over r consecutive blocks gives
  x(n_j) < x(n_{j−r}) + (δ−1)·M_r(N) − r + rε. Its joint form uses W_r(N) = max over n of ((δ−1)Σk − Σ'l) instead, where Σ'l omits the last fall.
  The proof is three lines and uses nothing beyond Lemma 3.
* **Exact M_3 values** come from the generalised residue method (§2), which reduces to Lemma 7 when r = 2. Three C engines
  implement it. On every test they agree with brute force (N ≤ 32, r = 2..5), with each other (every N in 33..300, r = 3),
  with the existing M_2 table (205 grid points, N ≤ 400), and with a run that has the 128-bit windows switched off (r = 3,
  N ≤ 120). Their 3^−K tables pass a self-test at every K used. Every cached point carries a witness n that is checked
  by direct iteration (§3).
* **q43** = 205632218873398596256 (§4):
  * With M_2 alone (the snapshot), q43 is ruled out for m ≤ 113. This reproduces `verify_cycles.rule_out` exactly.
  * With the earlier agent's 23 exact M_3 points (N = 81..2196), it is ruled out for **m ≤ 119**.
  * With 106 points (83 added here at the chain's lookups for m = 120), it is ruled out for **m ≤ 120**; at m = 120,
    Σg/K goes 1.0206 → 0.9376.
  * Both of these hold for the plain and the joint form alike.
  * With **113 exact points (N = 74..3490)**, it is ruled out for **m ≤ 121** (plain 1.0217 → 0.9376, joint 0.9374,
    2 rounds). These 113 are the 106 above plus 7 at the next δ-level (2197, 3172, 3208, 3268, 3400, 3432, 3490).
  * m = 122 is not ruled out (1.6193). With the earlier 112 points, the joint form already ruled out m = 121 when the
    plain form did not.
  * My 90 points took 2611 s of CPU on one core.
  * At m = 111, Σg/K drops from 0.644 to 0.016, a factor of 40 ≈ δ^8.
* **How the gain grows** (§5; this uses model table values, so it is not a proof):
  * Each further δ-level of M_3 coverage moves the frontier by +1 in m. Model M_3 = N+22 (also N+26) up to
    3600 / 5600 / 9000 / 14000 gives m ≤ 121 / 122 / 123 / 124.
  * The 18 extra M_2 points sit at the lookups of the M_2-only chain, so they waste part of the M_3 gain. M_2 points at
    the M_3 chain's own lookups would add about +2 (dense model M_2 = N+22 to 4·10^6) or about +5 (to 2·10^7).
  * Both extensions together, M_3 to 3600 and M_2 to 4·10^6, give m ≤ 123.
* **Joint form:** with the same points it is never worse than the plain form at deciding an m, and it decided one m
  earlier only once (m = 121, §4.3). Its Σg/K differs from the plain value by < 1 % except at m = 118–121, where its
  round-0 sum is one step (×1/δ) smaller; the Lemma 9 rounds then mostly make up the difference. It is cheap (the
  pairs come with every M_3 run), so keep it, but it is not a separate lever.
* **Lemma 9 split** (§5): any J may be counted in A instead of E. Choosing the split optimally removes the
  "E ≥ Λ" dead ends (e.g. for M_2 only, m = 114 now reaches n_0 < 15.4·2^71 after 3 rounds), but it moves no frontier
  for q43.
* **Cost** (§6): mr3_fast takes one core and grows like N^3–N^3.5: 2100 → 50 s and 3200 → 3–5 min. Extrapolated,
  5000 → ~20 min, 8000 → ~1.5 h and 13,000 → ~8 h. So with the present algorithm, M_3 covers only the first ~9–10 chain
  levels. Each level costs ~4–5× the previous one and buys +1 in m.
* **Rigor** (§6):
  * The lemma and the residue formula are proved (proof sketches below).
  * The engines enumerate every l (the ones not tried directly provably give a next climb of 0), and their exact
    fallback stops with an error rather than guess.
  * The witnesses certify M_3 ≥ value. The upper bound, which is the direction the proof uses, rests on the engine
    code. Above N = 865, only one engine (mr3_fast) has computed the points. An independent recheck there is the first
    item in §7.

## 1. The multi-climb lemma (statement and proof)

Notation as in the proof: for odd n, n+1 = a·2^k (a odd), peak a·3^k − 1, l = v2(peak) ≥ 1, N(n) = peak/2^l,
x(n) = log2(n+1), δ = log2 3, ε = 2^−60. In a nontrivial cycle with local minima n_0, …, n_{m−1} (cyclic order,
n_{i+1} = N(n_i)), every member is ≥ 2^71 + 1 (input (B)), so Lemma 3 holds for every block:

  x(n_{i+1}) < x(n_i) + (δ−1)k_i − l_i + ε.                                         (Lemma 3)

**Definition.** For r ≥ 1 and an integer N ≥ 1:
* M_r(N) = max over odd n < 2^N of k(n) + k(N(n)) + … + k(N^{r−1}(n)).
* W_r(N) = max over odd n < 2^N of ((δ−1)(k_0 + … + k_{r−1}) − (l_0 + … + l_{r−2})), where k_t, l_t are the climbs
  and falls along n, N(n), … . Note that the *last* fall l_{r−1} is not counted.

M_1(N) = N and M_2 = M (Lemma 6).

**Lemma 3_r (multi-climb).** Let r ≤ j < m and let N be an integer with N ≥ x(n_{j−r}). Then
  (plain) x(n_j) < x(n_{j−r}) + (δ−1)·M_r(N) − r + rε,
  (joint) x(n_j) < x(n_{j−r}) + W_r(N) − 1 + rε.
Since M_r and W_r are nondecreasing in N, any upper bound for M_r(N') or W_r(N') at a table point N' ≥ ⌈x(n_{j−r})⌉ may
be used in place of M_r(N) or W_r(N).

*Proof.* Add Lemma 3 for the r blocks i = j−r, …, j−1:
x(n_j) < x(n_{j−r}) + (δ−1)Σ_{t<r} k_{j−r+t} − Σ_{t<r} l_{j−r+t} + rε.
The number n = n_{j−r} is odd and n + 1 ≤ 2^{x(n)} ≤ 2^N, so n < 2^N. Its next local minima are n_{j−r+t} = N^t(n), so
Σk ≤ M_r(N). Every l ≥ 1, so Σ_{t<r} l ≥ r; this gives the plain form. For the joint form,
Σ_{t<r} l ≥ Σ_{t<r−1} l + 1, and (δ−1)Σk − Σ_{t<r−1} l ≤ W_r(N). No index wraps around the cycle (j < m). ∎

**Chain (Lemma 8_r).** g_0 = x0, and g_j = min over r ∈ {1, 2, 3} with r ≤ j of the bound from g_{j−r}. Here r = 1 is
δg − 1 + ε, r = 2 is the present two-step bound, and r = 3 is the bound above, used only if a table point
N' ≥ ⌈g_{j−3}⌉ exists. Lemma 9 carries over word for word: the restarted chain h is still nondecreasing in y, and it
uses g_i for i < J in the r = 3 step. `chain_multi.py` implements this in the checker's integer conventions (units
2^−64, every rounding upward, (δ−1) ≤ DM1/2^128 with DM1 = DH − 2^128). The joint step uses
max_i(⌈DM1·K_i/2^64⌉ − S_i·2^64) over the recorded pairs (K_i, S_i), and that maximum is ≥ 2^64·W_3. Given only M_2, its
`rule_out` reproduces `verify_cycles.rule_out` exactly. Checked for q43 at m = 111..114 with the snapshot:
0.6437 / 0.5916 / 0.9377 / not ruled out, in both programs.

## 2. Generalised residue formula (Lemma 7_r)

Fix climbs k_0, …, k_{r−1} ≥ 1 and falls l_0, …, l_{r−2} ≥ 1. Let u_K = 3^{−K} (2-adic), K_t = k_0 + … + k_t, P_0 = 0,
P_{t+1} = P_t + l_t + k_{t+1}, s = max(N − k_0, 1), and

  C_r = Σ_{t=0}^{r−2} 2^{P_t} u_{K_t} (1 − 2^{l_t}).

**Claim.** An odd n < 2^N whose climbs are exactly k_0..k_{r−2}, whose falls are exactly l_0..l_{r−2}, and whose last
climb is ≥ k_{r−1} exists iff C_r mod 2^{P_{r−1}} < 2^s.

*Proof sketch.* Write n_t + 1 = a_t 2^{k_t}. The condition "the fall from n_t is exactly l_t and the next climb is
≥ k_{t+1}" means a_t 3^{k_t} = 1 − 2^{l_t} + a_{t+1} 2^{l_t + k_{t+1}}. Then a_t ≡ u_{k_t}(1 − 2^{l_t}) is odd, so
the exact climbs and falls follow. Iterating gives a_0 = C_r + 2^{P_{r−1}} u_{K_{r−1}} a_{r−1}. So the admissible a_0
form exactly the class C_r mod 2^{P_{r−1}} (C_r is odd), and n < 2^N ⟺ a_0 < 2^s.

**Consequences used by the engines.**
* The best last climb is k_{r−1} = j − P_{r−2} − l_{r−2}, where j is the lowest 1-bit of C_r at or above bit s (C_r
  does not depend on k_{r−1}). The prefix is feasible iff this is ≥ 1.
* At each level t, let D = C_t + 2^{P_t}u_{K_t}, so that C_{t+1} = D − 2^{P_t+l_t}u_{K_t}. If P_t + l_t > s, then
  C_{t+1} ≡ D mod 2^{P_t+l_t} and bit P_t + l_t of C_{t+1} is that bit of D minus 1 (u is odd). So a next climb ≥ 1
  forces l_t = j(D, s) − P_t. Hence l_t ranges over 1..max(s − P_t, 0) plus that single value, and **every l is
  covered**.
* M_r(N) = max over feasible prefixes of K_{r−2} + k_{r−1} (k_0 = 1..N), and W_r is the same maximum taken over
  (δ−1)·total − S.

For r = 2 this is Lemma 7: t = s + v2(r_l >> s) − l with r_l = u(1 − 2^l).

**Engines** (C; 128-bit windows over the sum of shifted u's; exact mod-2^B fallback):
* `mr_exact.c` (any r): plain DFS.
  * The carry into the window lies in [−nneg, npos−1], so the bits from s are taken as certain only when the low half
    cannot wrap.
  * Otherwise, or when 64 zero bits follow s, it recomputes C mod 2^B exactly (B ≈ 2N·Σδ^i + 512).
  * If the 1-bit lies above B − 256 it stops with `FATAL: precision`.
* `mr3_fast.c` (r = 3): the same, but the innermost loop over l_1 is replaced by a 16-bit index of u_{K1}.
  * A configuration only matters if total > thr(S) = min(best, ⌊(W+S)/(δ−1) − 10^−6⌋) − 1, which needs a zero run
    z = j − s ≥ need(l_1) at bit s.
  * When need ≥ 16 and s ≥ 64, the bits [s, s+16) of C_2 equal Dh − Xh + f (mod 2^16) with f ∈ {−2..1}. So only
    positions π = s − P_1 − l_1 whose key matches are evaluated (exactly).
  * need(l_1) increases strictly with l_1, so the direct loop may stop at the first l_1 with need ≥ 16.
  * Skipped configurations have total ≤ best − 1 and (δ−1)·total − S ≤ W − 0.58 (double rounding ~10^−13). So M_3 is
    exact, and the recorded pairs still attain W, which is all the joint step needs. Configurations with S ≥ 8192 are
    covered by the pair (M_3, 4096) that `eval_q43.py` adds.
* `mr_fast.c` (any r): the same idea with 12-bit keys in the generic DFS. It is used for no cached point.

## 3. What was verified

Logs are in `runs/`. Binaries were rebuilt from the sources here (`gcc -O2 -o /tmp/math_bin/<name> <name>.c -lm`). The
earlier agent's `/tmp` binaries still exist and agree on spot checks.

| check | result | log |
|---|---|---|
| A. `brute_mr` re-run, bit lengths b ≤ 26 | 130 lines identical to `ideas_brute_mr32.log` | ideas_validate_engines.log |
| B. N = 1..32 vs brute force (cumulative over b ≤ N): mr_exact r = 2..5 (M and every per-S max, S ≤ 24); mr3_fast (M, W); mr_fast r = 3..5 (M; W for r = 3) | all agree; M_2..M_5(32) = 35, 42, 44, 50 | same |
| B'. `validate_exact.py` (mr_exact vs brute, argmax rebuilt and iterated), r = 2..5 | PASS | console |
| B''. `mr_residue.py` (Python, exact big integers) vs Python brute force, N ≤ 14, r = 2, 3, 4 | agree, including all pairs | console |
| C. mr_exact r = 2 vs `two_rise_table.json` (a different engine) at 205 grid points N = 16..400 | all agree | ideas_validate_engines.log |
| D. mr3_fast and mr_fast vs mr_exact, r = 3, **every N = 33..300** | M and W agree; no listed pair above the exact per-S max; max excess 22; 850,071 exact fallbacks exercised | same |
| E. mr_exact windowed vs `FORCE_EXACT=1`, r = 3, N ≤ 120 | identical (M and all pairs) | same |
| E'. the same for r = 4, N ≤ 36; mr_fast vs mr_exact, r = 4, N = 33..40 | identical / agree (quick run; the larger r = 4 run was stopped as too slow) | console |
| Cache: the 16 mr_exact points (N = 81..865) recomputed by mr3_fast; N = 328 (mr3_fast) recomputed by mr_exact | all agree (M and W) | ideas_check_cache_a.log |
| Cache: every witness (k0, l0, k1, l1, k2) rebuilt into n < 2^N and iterated exactly | 113 of 113 give k0+k1+k2 = the cached M_3 | ideas_check_cache_b.log |
| u tables: `test_u.c` includes each engine's source and checks U[0] = 1 and 3·U[K] ≡ U[K−1] mod 2^B for every K ≤ KMAX (mr3_fast at N = 3268, which covers every smaller N; mr_exact r = 2..5 and mr_fast r = 3, 4) | no failure | ideas_test_u.log |

**Not verified (open):**
1. The points above N = 865 (the earlier agent's 1345..2196 and most new ones, all from mr3_fast) have no
   second-engine recomputation. mr_exact needs ~20 min at N ≈ 1300 and grows like N^4.3. mr_fast is a second
   implementation of the same pruning, not an independent method.
2. r = 4 and r = 5 are checked only for N ≤ 40.

## 4. q43 numbers (exact tables, exact integer chain)

### 4.1 Σg/K, round 0 → last round, and verdict

The Lemma 9 rounds lower x0 from ≈ 80 to ≈ 73.3. `sum` = ruled out by Lemma 8 in the last round; `stuck` and `E≥Λ`
mean not ruled out. Logs: `ideas_eval_q43_m111-132_23pts.log`, `ideas_eval_q43_m111-128_106pts.log`,
`ideas_eval_q43_m111-124_109pts.log`.

| m | M_2 only | + 23 M_3 pts, plain | 23 pts, joint | + 106 M_3 pts, plain | 106 pts, joint |
|---|---|---|---|---|---|
| 111 | 0.6437 sum | 0.0162 sum | 0.0162 sum | 0.0162 sum | 0.0162 sum |
| 112 | 1.0203 → 0.5916 sum | 0.0257 sum | 0.0256 sum | 0.0257 sum | 0.0256 sum |
| 113 | 1.6171 → 0.9377 sum | 0.0407 sum | 0.0407 sum | 0.0407 sum | 0.0407 sum |
| 114 | 2.5631 E≥Λ | 0.0645 sum | 0.0644 sum | 0.0645 sum | 0.0644 sum |
| 115 | 4.0624 E≥Λ | 0.1022 sum | 0.1021 sum | 0.1022 sum | 0.1021 sum |
| 116 | 6.4387 E≥Λ | 0.1619 sum | 0.1619 sum | 0.1619 sum | 0.1619 sum |
| 117 | 10.205 E≥Λ | 0.2566 sum | 0.2566 sum | 0.2566 sum | 0.2566 sum |
| 118 | 16.176 E≥Λ | 0.6442 sum | 0.4066 sum | 0.6442 sum | 0.4066 sum |
| 119 | 25.638 E≥Λ | 1.0211 → 0.6439 sum | 0.6445 sum | 1.0211 → 0.5916 sum | 0.6445 sum |
| 120 | 40.636 E≥Λ | 1.6184 → 1.0206 stuck | 1.0215 → 1.0204 stuck | 1.6184 → **0.9376 sum** | 1.0215 → **0.9374 sum** |
| 121 | 64.406 E≥Λ | 2.5651 → 1.6176 stuck | 1.6190 → 1.6173 stuck | 2.5651 → 1.6176 stuck | 1.6190 → 1.6165 stuck |
| 122 | 102.08 | 4.0656 → 2.5639 | 2.5661 → 2.5633 | 4.0656 → 2.5639 | 2.5661 → 2.5633 |
| 123 | 161.80 | 6.4438 → 4.0636 | 4.0672 → 4.0627 | 6.4438 → 4.0656 | 4.0672 → 4.0648 |
| 124 | 256.44 | 10.213 → 6.4407 | 6.4464 → 6.4392 | 10.213 → 6.4438 | 6.4464 → 6.4426 |
| 125 | 406.45 | 16.187 → 10.211 | 10.217 → 10.211 | 16.187 → 10.213 | 10.217 → 10.211 |

The largest m at which q43 is ruled out:

| tables | plain | joint |
|---|---|---|
| M_2 only | 113 | 113 |
| + 23 M_3 points | 119 | 119 |
| + 106 M_3 points | 120 | 120 |
| + 109 points (3172, 3208, 3268 added) | 120: m = 121 gives 1.6314 → 1.6176, stuck | 120 |

| + 112 points (2197, 3400, 3432 for the round-0 chain) | 120: m = 121 gives 1.6181 → 1.0204 → 1.0198, stuck | **121** (1.6181 → 1.0200 → 0.9374) |
| + 113 points (3490), N = 74..3490 | **121** (1.0217 → 0.9376) | **121** (1.0217 → 0.9374) |

With 113 points, m = 122 gives 1.6193 (E ≥ Λ; with the best Lemma 9 split of §5, 1.6174 → stuck), and m = 123 and 124
give 2.5666 and 4.0679 (`ideas_eval_q43_m118-124_113pts.log`).

Each further m multiplies Σg/K by δ. This is because the end of the chain lies beyond the M_2 table, where only the
one-step bound applies.

### 4.2 Where the chain asks for M_3

For m = 120 in the last round (x0 ≈ 73.27), the r = 3 lookups ⌈g_j⌉ come in triples, one triple per δ-level:
74 116 121 123 | 193 196 201 | 314 319 324 | 508 517 523 | 824 833 839 | 1327 1336 1342 | 2122 2131 2137 | 3382 3391 3397 |
5380 5404 | 8540 8573 | 13541 13594 … (`eval_q43.py 118 123 --needs`).

* The earlier agent's points sit at the round-0 lookups (x0 ≈ 80).
* My points (`more_points.py 2200 120`, slack 0.4 %) follow the last-round lookups, which move down as points are
  added.
* For m = 121, the round-0 chain looks up 2197, 3400 and 3432. The second round (what-if, x0 = 74.27) and the third
  (x0 = 73.27) look up 3172, 3208 and 3268 and their neighbours. Ruling out m = 121 needs all of them, which is why
  the three points of §4.3 alone did not suffice.

Exact M_3 − N on the points, with M_2 − N from the grid for comparison:

| N range | 70–130 | 180–215 | 300–345 | 480–545 | 780–870 | 1240–1385 | 1980–2200 | 3172–3490 |
|---|---|---|---|---|---|---|---|---|
| M_3 − N | 8–15 | 12–16 | 13–18 | 14–19 | 15–24 | 16–22 | 18–22 | 20–22 |
| M_2 − N | 3–12 | 5–10 | 6–10 | 6–11 | 8–9 | 8–15 | 7–16 | 8–12 (3100–3300) |

M_3 − N grows like about 2·log2 N. This matches the earlier agent's heuristic (r−1)·log2(eN/(2(r−1))) + 1, which is
about 22 at N = 2000.

### 4.3 The next level, for m = 121

* The what-if of §5 with model M_3 on (2196, 3600] rules out m = 121 (N+22 and N+26 alike). Its last round
  (x0 = 73.265) looks up 3172, 3208 and 3268.
* Exact values: **M_3(3172) = 3193, M_3(3208) = 3229, M_3(3268) = 3289**, all N + 21, taking 218, 194 and 281 s
  (`runs/ideas_more_points_3200_m121.log`).
* With them, m = 121 is still not ruled out (1.6314 → 1.6176). The round-0 chain (x0 = 80.17) looks up 2197, just
  above the last point 2196, so it falls through to 3172, and also 3400 and 3432.
* A what-if with real points up to 3268 and model values only above 3268 rules m = 121 out in 3 rounds
  (1.6181 → 1.0204 → 0.9376).
* Exact points at 2197, 3400 and 3432 were then computed (`runs/ideas_more_points_3400_m121.log`):
  **M_3(2197) = 2217, M_3(3400) = 3420, M_3(3432) = 3454**, taking 63, 235 and 248 s.
* With those 112 points, the joint form rules out m = 121 in 3 rounds (1.6181 → 1.0200 → 0.9374). The plain form is
  stuck at 1.0198, missing round-0 lookup 3490 and round-1/2 lookups 3335 and 3301 (`runs/ideas_needs_m121.log`).
* **M_3(3490) = 3511** (253 s) then lets the plain form rule out m = 121 as well, in 2 rounds (1.0217 → 0.9376).
* So one δ-level of M_3 (7 points, ~22 min of CPU) bought +1 in m, as the what-if predicted.

## 5. What-if runs and the Lemma 9 split

**What-ifs** (model table values, not proofs; `scen_q43.py`, log `ideas_scen_q43.log`). All rows are on top of the
snapshot M_2 + 106 exact M_3 points.

| extension | q43 ruled out up to m = |
|---|---|
| none | 120 |
| model M_3 = N+22 on 2197·1.002^i up to 3600 (also N+26) | 121 |
| … up to 5600 / 9000 / 14000 | 122 / 123 / 124 |
| model M_2 = N+22 on the 1.00625 grid 131072..4·10^6 (exact extra points kept) | 122 |
| … up to 2·10^7 | 125 |
| model M_3 to 3600 and M_2 to 4·10^6 | 123 (124: 1.1745 → 1.1036, stuck) |

How to read this table:
* **Each δ-level of M_3 coverage is worth +1 in m.** In the covered range the chain advances one δ-level per 3 steps
  instead of 2. Every step saved there divides the end of the chain, which grows by δ per step, by δ.
* **The extra M_2 points should follow the M_3 chain.** The snapshot's 18 points sit at the lookups of the M_2-only
  chain. Where M_2 is sparse, a smaller g_{j−2} lowers g_j only additively, until a lower table point becomes usable.
  The M_3 chain lies about 7 steps behind and is served badly by those points.
* The real M_2 excess at 2–5·10^6 is 16–28, so N+22 is a typical rather than a worst value.
* fastM (the other agent's engine) computes such points in about 0.5–1.5 min per pass on 2 threads.

**Lemma 9 with the best split** (`lemma9_split.py`, log `ideas_lemma9_split_m113-124.log`).
* Lemma 9 bounds 1/n_J by 1/n_0 for J ∈ A (t_J ≤ 71) and by 1/(2^t_J − 1) otherwise. Since n_J ≥ n_0, its proof
  allows *any* J to be put in A.
* When some t_J is just above 71, the fixed split gives E ≥ Λ and Lemma 9 is useless. Moving the largest E-terms into
  A (trying every prefix) always gives a bound.
* For q43 it removes every "E ≥ Λ". For M_2 only, m = 114 gets 2.5631 → 1.9259 and n_0 < 15.4·2^71. With M_3, m = 121
  stays at 1.6176 and n_0 < 14.3·2^71.
* It rules out no additional m. It costs nothing, though, and may matter for other candidates: worth a one-line change
  to the checker (with the proof sentence "A may be any set containing every J with t_J ≤ 71").

## 6. Rigor and cost

**What the engines prove.**
* *Exhaustiveness.* For each k_0 ≤ N, every feasible prefix (l_0, k_1, …, l_{r−2}) is enumerated: all l ≤ s − P_t plus
  the single special l (§2). mr3_fast skips only configurations whose total cannot exceed the running best or W.
* *Arithmetic.* Windows are used only when the carry bound proves them exact; otherwise C mod 2^B is recomputed, and
  the engine dies if the 1-bit lies above B − 256. Silent precision loss would need a wrong 3^−K table, and those
  pass the self-test.
* *Witnesses.* Each result carries an argmax (k_0, l_0, k_1, l_1, k_2) that rebuilds into an explicit n < 2^N,
  checked by iteration in `check_cache.py argmax`. This certifies only the lower bound M_3 ≥ value. The proof uses
  the upper bound, which rests on exhaustiveness, that is on the code.

**Independent cross-checks of M_3 that are possible.**
1. *A second engine on the same lemma.* mr_exact (no index, no thresholds), ~3 min at N ≈ 850, ~20 min at 1300, and
   N^4.3. It is done for the 17 points ≤ 865.
2. *Exact Python implementation* (`mr_residue.py`, big integers, no windows). The earlier agent ran it at N = 81
   (`py_check_m3.py`); larger N was not timed.
3. *Brute force* over n < 2^N: done to N = 32 (`brute_mr.c`); each +1 in N doubles the cost.
4. *A different upper-bound method.* One option is a certificate: per (k_0, l_0, k_1), the engine lists the l_1 it
   evaluated and the threshold it used, so that a short independent program can recheck the threshold claims. Another
   is a 2-adic tree search over n mod 2^T. Neither exists yet.

**Cost to cover the chain.**
* mr3_fast on one core (with the other agent's jobs running): 865 → 4 s, 1330 → 13 s, 2100 → 50 s, 3200 → 194–281 s.
  That is about N^2.9 below 2100 and N^3.5 above.
* Extrapolated: 5000 → ~20 min, 8000 → ~1.5 h, 13,000 → ~8 h per point. Each δ-level needs a triple of points per
  round of each m that matters (a few triples in practice).
* For the whole checker, every candidate needs points at its own lookups. A dense grid (ratio 1.006) costs about
  1/(1 − 1.006^−3.5) ≈ 50 times the top point: ~1 CPU-h to 2200, ~4 h to 3500, ~15 h to 5000.
* The chain passes 10^3 at level ~6 and 10^4 at level ~11. Replacing M_2 by M_3 everywhere up to where the M_2 extra
  points take over (10^5–10^6) is out of reach: N = 10^5 would cost ~10^4 h per point.
* A better M_3 algorithm would use a fixed excess threshold E, as fastM does for M_2. It would only visit (k_0, l_0, k_1)
  whose zero run at s can reach E + l_0 + l_1, and certify by rerunning with a lower E. That is research and was not
  attempted.
* M_4 by mr_fast is ~N^6 (48 → 0.16 s, 64 → 0.9 s, so 128 → ~1 min and 200 → ~15 min). Only the first 2–3 levels are
  reachable, with M_4 − N = 12–16 at N = 32..64. Its benefit was not evaluated.

## 7. Next steps (ranked)

1. **Recheck the large M_3 points independently.** Run mr_exact on a sample above 865 (e.g. 1293, 2083, 3172; 20 min
   to a few hours each, in the background), or write the certificate checker of §6. This settles open item 1 for the
   values used.
2. **Compute M_2 extra points at the M_3 chain's lookups** with fastM: about 6–10 points at 2–8·10^6 per m. The models
   predict +2 (to 4·10^6) to +5 (to 2·10^7) over the present frontier, at minutes per point, so this is the cheapest
   gain.
3. **Add the r = 3 step to the checker** as an optional table (`--m3 file`), with the chain min over r ∈ {1, 2, 3}
   exactly as in `chain_multi.py`.
   * Run every candidate for m = 114..121, not only q43. At m = 113 the other 510,665 candidates already reach
     sum/K 0.969 with M_2 alone (`runs/verify_cycles_m113_extra.log`), so they will need the r = 3 step too.
   * Their x0 = log2(m/Λ) range over about 71..108, so instead of on-demand points they need a dense M_3 grid. With
     ratio ~1.006 like the M_2 grid, that is ~650 points from 71 to 3500, ~4 CPU-hours, dominated by the top level
     (§6).
   * The proof text needs Lemma 3_r and Lemma 7_r (§1–2). The best Lemma 9 split (§5) can go in at the same time.
4. **One more M_3 level per further m**: about 3–6 points at ~5000 (~20 min each) for m = 122, ~8000 (~1.5 h each) for
   m = 123, always including the round-0 lookups.
5. **A faster M_3 engine** (threshold pruning, §6). It is the only route to many more levels.
6. **M_4 at the first 2–3 levels** (N ≤ 200), after a what-if run shows the gain.

## 8. Files (this folder)

* Earlier agent:
  * `brute_mr.c` (+ log `runs/ideas_brute_mr32.log`, per bit length b ≤ 32, r = 2..5; exact for r ≤ 4, and for r = 5
    the 5th climb is computed mod 2^128)
  * `mr_residue.py`, `mr_exact.c`, `mr3_fast.c`, `mr_fast.c`
  * `validate_exact.py`, `py_check_m3.py`
  * `chain_multi.py` (chain/Lemma 9 with any r; its default M_2 extra is the old 9-point file, and `eval_q43.py` passes
    the snapshot instead)
  * `ondemand.py` (uses the /tmp binaries and the old 9-point extra)
  * `q43_check.py`, `joint_eval.py`, `scenarios.py` (model tables; excess models ex_opt / ex_cons)
* This run:
  * `validate_engines.py` (checks A–F)
  * `check_cache.py` (witnesses; recomputation of cached points)
  * `test_u.c` (3^−K table self-test)
  * `eval_q43.py` (§4 table)
  * `more_points.py` (on-demand M_3 at the chain's lookups, atomic cache writes)
  * `scen_q43.py` (§5 what-ifs)
  * `lemma9_split.py` (§5)
  * `needs_m121.py` (per-round M_3 lookups for m = 121, §4.3)
  * `extra_snapshot_18.json` (the frozen M_2 extra table)
* `mr_points.json` holds the exact M_3 points: the earlier agent's 23, plus the points tagged `"by": "math"`, each with
  its M, the pairs above the thresholds, its argmax witness and its run time.
