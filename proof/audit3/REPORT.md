# Independent check of the M_3 table — report (agent "m3-check")

2026-12-24. Folder `proof/audit3/`. Nothing outside this folder was edited (runs/ only received logs).

M_3(N) = max over odd n < 2^N of k_0 + k_1 + k_2 (three consecutive climbs, k = v2(n + 1)).
The proof uses table values only as **upper bounds**, so what has to be certain is that no odd n < 2^N has a
larger three-climb total. This report describes a second engine for that, written from the mathematics and
structured differently from `proof/ideas/mr3_fast.c`, its validation, the cross-check of every table value, and a
review of `proof/verify_cycles3.py`.

## 0. Summary

* **Result: every value checked agrees.** All 444 of the 444 points of
  `two_rise3_table.json` at the last poll (08:06 UTC; N = 70..3490: the 342 points ⌈70·1.01^i⌉ ≤ 2200 together
  with the 113 values of `proof/ideas/mr_points.json`, which add off-grid N such as 74, 81, 116, … and 2196, 2197,
  3172, 3208, 3268, 3400, 3432, 3490; plus the 15 grid points 2212..2542 that the table agent
  has been adding since 07:35, all of which indepM3 had computed in advance) and all 113 values of `mr_points.json`
  itself equal M_3(N) as computed by the independent engine `indepM3`. Disagreements: none; engine
  errors: none. Every engine witness (k0, l0, k1, l1, k2, a) was verified by iterating the Collatz map
  (`check_witness3.py`), so each value is attained (lower bound) and, by the exhaustive search of §2, not exceeded
  (upper bound).
* **Not yet checked: 0** of the table points present at the last poll. In addition,
  indepM3 computed (with verified witnesses) every point ⌈70·1.01^i⌉ with 2200 < N ≤ 4482 (72 points), i.e. the
  points the table agent is adding now; 57 of them are not yet in the table and sit in `m3_crosscheck.json`
  with `"table": null` (single-engine values). When the table grows, `python3 proof/audit3/summary3.py` compares
  them at once; points off this grid need a rerun of `crosscheck3.py`.
* **Engine validated before use:** brute force over every odd n < 2^37 (N = 1..37) and `mr_exact` (rebuilt from
  `proof/ideas/mr_exact.c`) at every N = 27..300 agree with indepM3 at every N. Variant builds (every window
  recomputed exactly; frequent exact paths; hash keys of 8 and 32 bits; clang; no pre-pass, so that the main hash
  search itself must find the maximum) give identical results at N = 200..3172.
* **Speed:** about N^3.3 on one core: N = 1500 → 5 s, 2200 → 19 s, 3172 → 74 s, 3490 → 110 s, i.e. 2.2–3.8× faster
  than mr3_fast (19.5 s, 60 s, 218 s, 253 s). The whole 429-point table took about 19 min wall (1–2 cores).
* **Review of `verify_cycles3.py`:** the diff against `verify_cycles.py` only adds the `--m3` table loading,
  `step3()` and the three-step term in `chain()` and `tail_sum()`; the term rounds upward, the lookup takes the first
  table point ≥ ⌈g⌉, and nothing else changed. Without `--m3` the output is identical (m = 113 line identical to
  `runs/verify_cycles_m1-113_final.log`; chain/tail_sum/rule_out identical on 21 hard cases). With `--m3` the integer
  chain dominates an exact-rational recomputation of the same recurrence. **No defect found** (§6).

## 1. The mathematics, re-derived

Notation: for odd n, n + 1 = a·2^k with a odd (climb k ≥ 1), peak a·3^k − 1, fall l = v2(peak) ≥ 1, next local
minimum N(n) = peak/2^l (odd). u_K = 3^−K in Z_2. For a three-step path write k0, l0, k1, l1, k2,
L1 = l0 + k1, K1 = k0 + k1, Q = L1 + l1, and

* A = u_k0 (1 − 2^l0),  D = A + 2^L1 u_K1,  C = D − 2^Q u_K1 = A + 2^L1 u_K1 (1 − 2^l1).

**Lemma 1 (one block).** Let n = a·2^k − 1 (a odd) and k' ≥ 1. "The fall from n is exactly l and the climb of
N(n) is ≥ k'" ⟺ a ≡ u_k (1 − 2^l) (mod 2^(l+k')). In that case a = u_k(1 − 2^l) + 2^(l+k') u_k a' with
N(n) + 1 = a'·2^(k') (a' an integer, odd iff the climb is exactly k').

*Proof.* (⇐) a·3^k ≡ 1 − 2^l mod 2^(l+k'), k' ≥ 1, so a·3^k − 1 ≡ −2^l mod 2^(l+1): the fall is exactly l, and
N(n) = (a3^k − 1)/2^l ≡ −1 mod 2^(k'), so its climb is ≥ k'. (⇒) a3^k − 1 = 2^l N(n) and N(n) + 1 = a' 2^(k'), so
a3^k = 1 − 2^l + a' 2^(l+k'); multiply by u_k. ∎

**Lemma 2 (three climbs).** For odd a, n = a·2^k0 − 1 has fall l0, climb k1, fall l1 (all exact) and third climb
≥ k2 ⟺ a ≡ C (mod 2^(Q+k2)).

*Proof.* By Lemma 1 (k' = k1), "fall l0, climb ≥ k1" ⟺ a ≡ A mod 2^L1, and then n_1 + 1 = a_1 2^k1 with
a_1 = 3^k0 (a − A)/2^L1. "Climb exactly k1, fall l1, next climb ≥ k2" ⟺ a_1 odd and (Lemma 1 for n_1)
a_1 ≡ u_k1(1 − 2^l1) mod 2^(l1+k2); the second congruence already forces a_1 odd (l1 ≥ 1). Multiplying by
2^L1 u_k0: ⟺ a − A ≡ 2^L1 u_K1 (1 − 2^l1) mod 2^(Q+k2) ⟺ a ≡ C mod 2^(Q+k2). ∎

**Size.** For k0 ≤ N, n < 2^N ⟺ a·2^k0 ≤ 2^N ⟺ a < 2^s with s = max(N − k0, 1) (a is odd and 2^(N−k0) is even
when k0 < N; a = 1 when k0 = N). k0 > N is impossible.

**Lemma 3 (best a of a configuration).** Fix (k0, l0, k1, l1) with Q ≤ s − 1 and let j = the lowest 1-bit of C at
or above bit s (C is never a non-negative integer, since 3^K1·C = 3^k1(1 − 2^l0) + 2^L1(1 − 2^l1) < 0; a 2-adic integer with
finitely many 1-bits is a non-negative integer, so C has 1-bits above any position and j exists).
Every odd a < 2^s on this path has third climb ≤ j − Q, and a = C mod 2^s attains it. Hence the best total is
k0 + k1 + j − Q = **k0 + s + z − l0 − l1**, z = j − s (the zero run of C at bit s); for k0 ≤ N − 1 this is
N + z − l0 − l1.

*Proof.* a's bits ≥ s are 0. If a ≡ C mod 2^(Q+k) with Q + k > j, bit j of a would be 1. And C mod 2^s agrees with
C on bits < s and (zeros) on [s, j), so it is ≡ C mod 2^j; it lies on the path because Q + 1 ≤ s. ∎

**Lemma 4 (partition).** Fix k0 ≤ N. Every odd a < 2^s, with its actual l0, k1, l1, satisfies one of
* P0: l0 ≥ s. Then a ≡ u_k0(1 − 2^l0) ≡ u_k0 mod 2^s, so **a = u_k0 mod 2^s** (one number per k0).
* P1: l0 ≤ s − 1 and L1 ≥ s. Then a ≡ A mod 2^L1, so **a = A mod 2^s** (one number per (k0, l0)).
* P2: L1 ≤ s − 1 and Q ≥ s. Then a ≡ C ≡ D mod 2^Q (the term 2^Q u_K1 vanishes mod 2^Q), so
  **a = D mod 2^s** (one number per (k0, l0, k1)).
* MAIN: Q ≤ s − 1. Then a lies on the path (k0, l0, k1, l1) and its total is ≤ the best total of Lemma 3.

The cases are exhaustive by construction. So M_3(N) is the maximum of the totals of the P0, P1, P2 numbers and of
the MAIN best totals; each of these is the total of an actual odd n < 2^N.

**Closed forms used by the fast tests** (all from Lemma 2, writing j(X) for the lowest 1-bit of X at or above s):
* P1: bits [s, j(A)) of A are 0, so the climb is k1 = j(A) − l0 ≥ s − l0 (and K1 may exceed N, up to N + 30 in the
  fast path); a − D = −2^L1((A >> L1) + u_K1), so l1 = v2((A >> L1) + u_K1) and
  k2 = v2((((A >> L1) + u_K1) >> l1) − u_K1).
* P2: l1 = j(D) − L1 (so Q = j(D) ≥ s) and k2 = v2((D >> j(D)) − u_K1); total = K1 + k2.
* MAIN: bits [s, s+32) of C = (Dh − ku − b) mod 2^32, where Dh = bits [s, s+32) of D, ku = bits [π, π+32) of
  u_K1 with π = s − Q ≥ 1, and b ∈ {0, 1} is the borrow (b = 1 iff D mod 2^s < 2^Q u_K1 mod 2^s).

**Comparison with `proof/ideas/REPORT.md` §2.** Its claim (the residue condition C_r mod 2^(P_(r−1)) < 2^s, the best
last climb j − P_(r−2) − l_(r−2), and "l over 1..max(s − P_t, 0) plus one special value") agrees with Lemmas 2–4:
its special values of l0 and l1 are exactly my pinned numbers P0/P1 and P2, and its l = s − P_t (Q = s) is in my
P2. I found no error in it; the formulation above was derived and tested independently (§3).

## 2. The engine `indepM3.c`

**u_K.** u_0 = 1, u_K = u_(K−1)/3 by exact 2-adic division word by word (y_i = (x_i − c)·3^−1 mod 2^64, carry from
3y_i + c; the routine checks 3y_i + c ≡ x_i for every word, i.e. 3u_K ≡ u_(K−1) mod 2^B). A separate check
multiplies u_K by 3^K (in chunks of 3^40) and requires exactly 1 mod 2^B, for every K < 50 and a spread of larger K
up to K_max = N + 64. B = 64·(⌊(N+256)/64⌋ + 2) ≥ N + 192 bits; each row has 64 zero bits below bit 0, so shifted
terms 2^t u (zero below t) are read exactly.

**Windows.** A 57-bit unaligned load gives bits [p, p+57) of u_K. D (3 terms) and C (4 terms) are summed at bit
s − 25: the true window is the sum plus a carry c ∈ {−1, 0, 1} (D) or {−2, …, 1} (C) from the bits below, so bits
[s, s+32) are exact unless the 25 guard bits are 0 or all-ones (or 1, for C). Those cases are recomputed exactly
(`exact_D_bits`, `exact_zrun`: the signed sum of shifted u_K as a big number, then read the bits). Such cases are
not rare for small K: u_K is periodic with period 2·3^(K−1), so for small k0, K1 and l0, l1 at multiples of the
period the window sums cancel exactly (e.g. u_1(1 − 2^l0) = −(2^l0 − 1)/3 is an integer for even l0, and C can be
a negative integer, all ones above bit s); the guard is then 0 or all-ones and the exact path decides. This is
where almost all exact computations happen (2.2·10^6 at N = 3490).

**Search.** T = the best total found so far; it is only ever set from a simulated integer (below), and it starts
from the P0 numbers and a quick pass over MAIN paths with l0, l1 ≤ 3. Loops: k0 = 1..N−2 (s = N − k0; P0 covers
every k0, including N − 1 and N where s = 1):
* P1 for l0 = 1..s−1: window of A at s; the formulas above give (k1, l1, k2) from 32 exact bits; if total > T, or
  if 32 bits do not decide (zero window, run too long), the number is simulated.
* block (k0, k1) for k1 = 1..s−2:
  * D-side, l0 = 1..s−1−k1: Dh (exact); P2 test (k2 from Dh; simulate if total > T or undecided); for
    l0 ≤ s−2−k1 insert Dh into a chained hash on its low κ bits, κ = min(20, T + 3 − N).
  * u-side, π = 1..s−2−k1: need = T + 1 − K1 − π (a MAIN path beats T iff z ≥ need; need does not depend on l0);
    probe ku + b for b = 0, 1; for each hit with l1 = s − π − k1 − l0 ≥ 1, require the low min(need, 32) bits of
    Dh − ku − b to vanish, then the exact 4-term window (or exact bits) of C must give total > T, then simulate.

*Why nothing is missed.* Lemma 4 reduces M_3 to P0, P1, P2 and MAIN. Every P0/P1/P2 number is either simulated or
excluded by an exact window computation of its total. For MAIN, every path with l0 ∈ [1, s−2−k1] and
π ∈ [1, s−2−k1] (all paths with Q ≤ s − 1) is visited as a (hash entry, probe) pair: if its total exceeds the
current T, then z ≥ need ≥ T + 3 − N ≥ κ, so Dh ≡ ku + b mod 2^κ for the true borrow b and the probe for that b
finds the entry; the later tests are exact. T only grows and is always attained, so the final T is the maximum.

*Exact arbiter.* Every value that raises T (and every undecided case) comes from **simulating the integer
n = a·2^k0 − 1** with big integers (peak = a·3^k − 1, fall = v2, next minimum, …). The simulated climbs/falls must
equal the configuration the window code predicted, else the program stops with FATAL. In addition every run does
3000 random self-tests (MAIN window vs simulation, also checking that the C window equals Dh − ku − b for b ∈ {0,1};
D window vs exact bits and the P2 prediction; the P1 prediction; the P0 fall) — any formula or window error would
stop the run.

*Different from mr3_fast.* mr3_fast loops over (k0, l0, k1) and replaces the innermost l1 loop by a 16-bit index of
u_K1 (with a direct loop over small l1 and a threshold function). indepM3 instead hashes the D-values of a whole
(k0, k1) block over l0 and probes them with every shift π of u_K1 (all l1 at once), treats large l0/l1 by the pinned
numbers P0/P1/P2 rather than by "special l" branches, uses 57-bit windows with a 25-bit guard instead of 128-bit
windows, and decides every candidate by simulating the integer. Only the mathematics (Lemma 2) is shared.

## 3. Validation

| check | result | log |
|---|---|---|
| `lemma_test.py` (Python, no engine code): for every odd n < 2^N, N = 1..21 (2,097,151 cases), Lemma 2 (exact third climb from C), the partition of Lemma 4 (P0/P1/P2 numbers) and Lemma 3 (best a = C mod 2^s) | all hold (P0 231, P1 1330, P2 5985, MAIN 2,089,605 cases) | `runs/audit3_lemma_test.log` |
| `bf3.c`: every odd n < 2^37, three climbs by iterating the definition in 128-bit integers, best per bit length, running max = M_3(N), N = 1..37 (2 threads, ~6 min) | indepM3 equal at all 37 N | `runs/audit3_bf37.log`, `runs/audit3_indep_1_300.txt` |
| `mr_exact` r = 3 (rebuilt from `proof/ideas/mr_exact.c`, sha256 d6dcc4d5…, into /home/user/audit3_build/mr_exact_src), every N = 27..300 | equal at all 274 N | `runs/audit3_mr_exact_27_300.txt` |
| variant `-DGB=1`: every D and C window and every P1 number recomputed exactly (big-number sums / simulation), N = 200, 400, 700 | M and witness identical | `runs/audit3_variant_test.log` |
| variants `-DGB=3` (frequent exact paths), `-DKEYBITS=8 -DHB=8`, `-DKEYBITS=32 -DHB=16`, clang `-O2`, N = 1000, 1500, 2000 | M and witness identical | `runs/audit3_variant_test.log` |
| variant `-DNO_PREPASS`: T starts from the P0 numbers only (N + 3..6), so the hash search must raise T to the maximum itself, N = 1000, 1500, 2000, 2196, 3172 | same M; 8–13 MAIN candidates simulated per run (the path is exercised at large N) | `runs/audit3_variant_test2.log` |
| in every run: u_K division check on every word, 3^K u_K ≡ 1 for a spread of K; 3000 random self-tests of the fast formulas against simulation; every simulated number must reproduce the predicted configuration | never failed (no FATAL in any of the ~850 runs) | `stats` field of `m3_crosscheck.json` |

Brute force and the engine agree including the irregular small N (e.g. M_3(5..8) = 8, 11, 12, 12; M_3(37) = 47).
For N ≤ 300 the hash key is narrower (κ = T + 3 − N < 20), so the comparison with mr_exact also covers the
κ-adaptive code; κ = 20 (N ≳ 600) is covered by the variants with 8- and 32-bit keys and by the table comparison.

## 4. Cross-check of the tables

Driver `crosscheck3.py` (polls the table every 30 s, smallest N first, one indepM3 process per N, ≤ 2 at a time),
output `m3_crosscheck.json` (written atomically: .tmp then rename) with, per N, `table`, `mr_points`, `indep`, `agree`,
`agree_mr_points`, `witness_ok`, `witness` = [k0, l0, k1, l1, k2, a in hex], `sec` and the engine statistics; log
`runs/audit3_m3.log`. `summary3.py` prints the table below from the JSON and the current table files.

| N range | table points | agree | disagree | not yet checked | mr_points: agree / disagree / unchecked |
|---|---|---|---|---|---|
| 1–130 | 58 | 58 | 0  | 0  | 9 / 0 / 0 |
| 131–300 | 89 | 89 | 0  | 0  | 10 / 0 / 0 |
| 301–1000 | 162 | 162 | 0  | 0  | 51 / 0 / 0 |
| 1001–2200 | 114 | 114 | 0  | 0  | 37 / 0 / 0 |
| 2201–3172 | 16 | 16 | 0  | 0  | 1 / 0 / 0 |
| 3173–3500 | 5 | 5 | 0  | 0  | 5 / 0 / 0 |

    table: 444 points, N = 70..3490; mr_points: 113; indep results: 501
    witnesses: 501 verified by iteration, bad: []
    computed but not (yet) in the table: 57 points [2568, 2593, 2619, 2645, 2672, 2699, 2725, 2753, 2780, 2808, 2836, 2864, 2893, 2922, 2951, 2981, 3011, 3041, 3071, 3102, 3133, 3164, 3196, 3228, 3260, 3293, 3325, 3359, 3392, 3426, 3461, 3495, 3530, 3565, 3601, 3637, 3673, 3710, 3747, 3785, 3822, 3861, 3899, 3938, 3978, 4017, 4058, 4098, 4139, 4181, 4222, 4265, 4307, 4350, 4394, 4438, 4482]
    engine errors: []
    table + extra values nondecreasing: True

Extra points computed by indepM3 that are not (yet) in the table (single-engine values, verified witnesses): 57, N = 2568..4482: 2568 → 2587, 2593 → 2613, 2619 → 2640, 2645 → 2667, 2672 → 2696, 2699 → 2720, 2725 → 2746, 2753 → 2773, 2780 → 2798, 2808 → 2828, 2836 → 2860, 2864 → 2884, 2893 → 2915, 2922 → 2948, 2951 → 2970, 2981 → 3004, 3011 → 3034, 3041 → 3060, 3071 → 3092, 3102 → 3122, 3133 → 3154, 3164 → 3184, 3196 → 3218, 3228 → 3249, 3260 → 3282, 3293 → 3313, 3325 → 3347, 3359 → 3379, 3392 → 3413, 3426 → 3447, 3461 → 3482, 3495 → 3517, 3530 → 3551, 3565 → 3586, 3601 → 3625, 3637 → 3660, 3673 → 3696, 3710 → 3732, 3747 → 3772, 3785 → 3807, 3822 → 3845, 3861 → 3885, 3899 → 3920, 3938 → 3959, 3978 → 4000, 4017 → 4038, 4058 → 4080, 4098 → 4121, 4139 → 4163, 4181 → 4204, 4222 → 4247, 4265 → 4286, 4307 → 4329, 4350 → 4373, 4394 → 4422, 4438 → 4459, 4482 → 4505.

* All witnesses: n = a·2^k0 − 1 is odd, < 2^N, and iterating T(x) = (3x+1)/2 / x/2 reproduces (k0, l0, k1, l1, k2)
  with k0 + k1 + k2 = M_3(N).
* The table agent's values are mr3_fast results (and the math agent's mr_points.json for the cached points, same
  engine); every one of them is now confirmed by a second engine with a different structure, which is the same
  standard as the M_2 table.
* The table + my extra values are nondecreasing in N (a sanity check).

## 5. Timings

indepM3, one core per N, with all 4 cores of the machine busy (2 of my jobs + 2 of the table agent); mr3_fast
numbers from `proof/ideas/m3_grid_points.json` (2 parallel jobs) and `proof/ideas/REPORT.md` §4.3.

| N | 300 | 998 | 1500 | 2002 | 2190 | 3172 | 3208 | 3268 | 3400 | 3432 | 3490 |
|---|---|---|---|---|---|---|---|---|---|---|---|
| indepM3 (s) | 0.07 | 1.5 | 5.2 | 14.1 | 18.5 | 74 | 77 | 94 | 107 | 115 | 110 |
| mr3_fast (s) | | | 19.5 | 41.4 | 60.4 | 218 | 194 | 281 | 235 | 248 | 253 |

Work at N = 3490: 6.1·10^6 blocks (k0, k1), 7.07·10^9 D-values hashed, 7.07·10^9 probes, 3.3·10^7 hash hits,
2.2·10^6 exact zero-run computations (the exact cancellations of §2), 388 ambiguous D guards recomputed,
~9100 simulated integers (3490 P0, ~2600 P1 with an exact cancellation, 55 P2, 3000 self-tests), 0 MAIN candidates
after the pre-pass (which already reached 3511). The cost is ~9 ns per (D-value + probe) for N ≤ 2000 and ~16 ns at N = 3490 (machine fully loaded).

## 6. Review of `proof/verify_cycles3.py`

Reviewed version: `verify_cycles3.py` sha256 c6dadfb0… (modified 06:00:35, unchanged since), against
`verify_cycles.py` sha256 2fcbcedb…. Method: `diff -u`, reading the changed code against Lemma 3 summed over three
blocks, the tests in `review3_tests.py` (log `runs/audit3_review3_tests.log`) and a full run.

1. **Scope of the change.** The diff adds only: two usage lines; `M3TABLE`, `load_m3()` (reads
   `two_rise3_table.json`, asserts monotonicity) and `step3()` after `load_table()`; in `chain()` the term
   `b = min(b, step3(G[j−3]))` for j ≥ 3 when a table is loaded; in `tail_sum()` a third state `prev3`
   (= G[J−2] for J ≥ 2, else None) with the same term and the rotation `prev3, prev2, prev1 = prev2, prev1, b`;
   in `main()` the `--m3` flag and one print line. Nothing else changed (the one- and two-step terms, `target`,
   `rule_out`, `ceiling`, `candidates` and all constants are byte-identical).
2. **The bound.** For j < m and N ≥ x(n_(j−3)), Lemma 3 summed over the blocks j−3, j−2, j−1 gives
   x(n_j) < x(n_(j−3)) + (δ−1)(k + k' + k'') − (l + l' + l'') + 3ε ≤ x(n_(j−3)) + (δ−1)M_3(N) − 3 + 3ε, since
   n_(j−3) + 1 ≤ 2^N, the three climbs are those of n_(j−3) and its next two minima, and every l ≥ 1. `step3`
   implements exactly this.
3. **Rounding (upward).** step3(g) = g + ⌈(DH − 2^128)·M_3/2^64⌉ − 3·2^64 + 3·2^4 with (DH − 2^128)/2^128 ≥ δ − 1
   (R1), so step3(g) ≥ 2^64(x + (δ−1)M_3 − 3 + 3ε) whenever 2^64 x ≤ g; tested exactly on 4287 values of g (R1, the
   rounding adds < 1 unit).
4. **Lookup.** `bisect_left(M3N, ⌈g/2^64⌉)` is the first table point N' ≥ ⌈g/2^64⌉ ≥ x(n_(j−3)); M_3(N') ≥ M_3(N)
   by monotonicity, so using N' is valid; beyond the last point the term is skipped (None). Checked against a
   linear scan at random g and at every table point ± 1 unit (R2).
5. **Lemma 9 / restarted chain.** In `tail_sum`, the first two three-step terms use G[J−2] and G[J−1], which are
   upper bounds valid for every cycle, so the restarted chain is still an upper bound, and it stays nondecreasing in
   y (R5, all J, y ≤ 200, q43 at m = 116 and 120). tail_sum(G[J], J) = Σ G[J:] for every J (R4), i.e. the restart
   reproduces `chain()` exactly (also at J = 1, where the term for j = 2 is skipped in both).
6. **Identical without `--m3`.** `verify_cycles3.py 113 113 --extra`: header and the m = 113 line identical to
   `runs/verify_cycles_m1-113_final.log` (510695 candidates, sum/K 0.825, 228 s; `runs/audit3_vc3_m113_nom3.log`).
   On 21 hard cases (q43 at m = 113..121; the 3 smallest-η and 3 random candidates of m = 110 and 113) `chain`,
   `tail_sum` and `rule_out` are identical to `verify_cycles.py` (R6).
7. **Exact recomputation with `--m3`.** For the same 21 cases the integer chain is ≥ the recurrence recomputed in
   exact rationals (δ := DH/2^128, ε = 2^−60, lookups by linear scan) at every j; the excess is ≤ 1.9·10^−6 (R3).
   Adding the term never raises any G_j (R7). For q43 at round 0 the chain sum / K drops from 0.650 / 1.030 / … /
   26.7 (M_2 only) to 0.011 / 0.017 / … / 0.42 at m = 113 / 114 / … / 121.
8. **Observations (no action needed).** (a) The checker trusts the table values as upper bounds; that is what
   §4 confirms. (b) The gap 2197 < N < 3172 in the table is handled correctly (lookups there use M_3(3172), valid but
   looser). (c) `proof/verify_cycles3_memo.py` (not in my brief; read, not run): it memoizes `chain(X0, m)` as a tuple;
   `main()` loads all tables before the first call and nothing writes to G, so its output must be the same.
   (d) The proof text will need Lemma 3_r (r = 3) and the definition of M_3; the joint form W_3 is not used.

## 7. Files and commands

All in `proof/audit3/` unless noted.

* `indepM3.c` — the engine (§2). `build.sh` — builds it (gcc and clang), the brute force and the variants into
  `/home/user/audit3_build/`. Final source sha256 a0fcd05d…. The cross-check runs used builds from 06:20, 06:41 and 06:49
  whose sources differ only by the `#ifndef` wrappers for the variant macros (same defaults); rerunning N = 998, 1500
  and 2196 (computed by the 06:20 build) with the final binary gives identical M and witnesses.
* `bf3.c` — brute force (`bf3 NMAX [threads]`).
* `check_witness3.py` — witness checker by direct iteration (`--selftest` compares with a step-by-step Collatz
  iteration for all odd n < 2^12).
* `crosscheck3.py` — the cross-check driver; `summary3.py` — the summary table; `m3_crosscheck.json` — results.
* `lemma_test.py` — direct test of Lemmas 2–4 on every odd n < 2^N (§3). `variant_test.sh`, `variant_test2.sh` —
  robustness tests (§3). `review3_tests.py` — tests R1–R7 (§6).
* `STATUS.md` — resume notes. Logs in `runs/`: `audit3_m3.log`, `audit3_bf37.log`, `audit3_indep_1_300.txt`,
  `audit3_mr_exact_27_300.txt`, `audit3_variant_test.log`, `audit3_variant_test2.log`, `audit3_review3_tests.log`,
  `audit3_vc3_m113_nom3.log`, `audit3_lemma_test.log`, `audit3_crosscheck_driver*.out`.

Commands (from /mnt/project-files/collatz/):

    sh proof/audit3/build.sh
    /home/user/audit3_build/bf3 37 2                                   # brute force, N <= 37 (~6 min, 2 threads)
    /home/user/audit3_build/indepM3 $(seq 1 300)                       # vs brute force and mr_exact
    /home/user/audit3_build/mr_exact_src 3 $(seq 27 300)               # gcc -O2 proof/ideas/mr_exact.c -lm
    /home/user/audit3_build/indepM3 3490                               # one point (~2 min)
    python3 proof/audit3/crosscheck3.py --workers 2 --minutes 120 --idle 20 [--predict-hi 3500]
    python3 proof/audit3/summary3.py
    sh proof/audit3/variant_test.sh; sh proof/audit3/variant_test2.sh
    python3 -I proof/audit3/review3_tests.py; python3 -I proof/audit3/lemma_test.py 21
    cd proof && python3 verify_cycles3.py 113 113 --extra                # compare with runs/verify_cycles_m1-113_final.log
