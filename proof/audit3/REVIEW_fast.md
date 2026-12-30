# Review of `proof/verify_cycles3_fast.py` (agent "fast-review", Dec 24 2026)

Reviewed: `verify_cycles3_fast.py` sha256 b8371a7f1b3b… (08:20), which imports `verify_cycles3.py` sha256
c6dadfb0e0e5…, the version reviewed in `REPORT.md` §6 (unchanged). Method: reading the code line by line against
`verify_cycles3.main` / `rule_out` / `chain` / `candidates` / `ceiling` and Lemma 5 of `notes/proof_cycles.md`; my own
tests (`review_fast_x0.py`, `review_fast_ceiling.py`, `review_fast_round0.py`; outputs in `review_fast_tests.log`);
comparison of the logs. One core, `python3 -I -B` (no `.pyc` written into `proof/`). Nothing in `proof/*.py`, the
tables, `notes/` or the running jobs was touched.

## 0. Verdict

**No defect found.** For every candidate the fast driver reaches the same verdict as `verify_cycles3.main`, and the
statistics (counts, largest sum/K, largest bound/2^71, rounds, the list of K not ruled out) are the same; nothing is
skipped or counted twice. `ceiling_q(m, 30)` equals `verify_cycles3.ceiling(m)` for m ≤ 122, and `ceiling_q(m, 31)`
is a valid ceiling for 123 ≤ m ≤ 127 (Lemma 5 with Q = 10^31). Lemma 5 needs the wording change in §2.3 to cover
m ≤ 127. The m = 119 comparison is in §4.

## 1. The code (task 1)

1. **Candidates.** `diff` of `candidates` and `candidates_iter`: only comments, the work cap (10^8 → 10^10) and
   `out.append … return sorted(set(out))` → `yield`. The convergent index k, the a-range, the b-range (both
   clamps), the filter `1 <= K < U`, `eta_hi > 0 and eta_lo < c` and the assert `eta_lo > 0` are identical. The map
   (a, b) ↦ (K, P) = a(q_k, p_k) + b(q_(k+1), p_(k+1)) has determinant ±1 (checked for every consecutive pair at import),
   so it is injective, and each (a, b) is visited once: the generator yields each element of `set(out)` exactly once.
   For a candidate, P is fixed by K (0 < P − Kδ < c < 1), so the K are distinct; `bad.sort()` therefore gives the
   order of `main` (candidates sorted by K) and the same `bad[:5]`.
   The cap only guards the running time: `candidates` would stop with its assert at m ≥ 125 (work 1.48·10^8 at m = 125,
   3.8·10^8 at m = 127).
2. **H.** m / (eta_lo · LN2_LO) = (m·d_η·d_ln)/(n_η·n_ln) with n_η > 0 (asserted) and n_ln > 0, and
   −((−a)//b) = ⌈a/b⌉ for every integer a and b > 0, reduced or not. So `ceil_div(...)` is rule_out's H.
3. **x0_fast is exact for every integer H ≥ 1, whatever W is.** Invariant after i squarings: lo ≥ 0 and
   lo·2^s ≤ H^(2^i) ≤ hi·2^s. It holds at i = 0; squaring keeps it (all terms ≥ 0); `lo >> t` = ⌊lo/2^t⌋ and
   `-((-hi) >> t)` = ⌈hi/2^t⌉ (Python's `>>` floors, also for negative numbers), so truncation moves lo down and hi up,
   and s + t is the right new exponent. After ten squarings lo·2^s ≤ H^1024 ≤ hi·2^s. If lo ≥ 1, bitlen(lo) + s =
   bitlen(lo·2^s) ≤ bitlen(H^1024) ≤ bitlen(hi·2^s) = bitlen(hi) + s (bitlen is nondecreasing), so equal ends fix
   the middle. If lo = 0 the identity bitlen(lo·2^s) = bitlen(lo) + s is false, hence the guard; it is in fact
   redundant (hi ≥ 1, so bitlen(hi) + s > s = a and the comparison already falls back), and harmless. Otherwise the
   exact `(H**1024).bit_length()` is used. The shift `<< (SC − 10)` = `<< 54` is rule_out's.
4. **Round 0 and the hand-off.** Round 0 of `rule_out` is: H, X0, G = chain(X0, m), tot = sum(G); success iff
   K·2^64 ≥ tot, returning ('sum', Fraction(tot, K·2^64), 0). The fast path computes the same H and X0, the same tot
   (the memo is a dict local to `run_m`, so m is fixed; `chain` is a pure function of X0, m and the tables, which
   `main` loads before the first `run_m` and never changes), and the same test. On success it counts "sum" and does
   not touch `again` (rounds = 0); otherwise it calls `v.rule_out(m, K, eta_lo)` unchanged, which recomputes the same
   failing round 0 and goes on exactly as in `main`.
5. **Statistics.** `ws_n/ws_d` always has ws_d > 0; `tot·ws_d > ws_n·K·2^64` and
   `r[1].numerator·ws_d > ws_n·r[1].denominator` are exact cross-multiplications of positive-denominator fractions,
   so the running maximum is the exact maximum of the same set of rationals as `main`'s `max(worst_sum, r[1])`;
   `Fraction(ws_n, ws_d)` normalises to the same Fraction, so the printed float is identical. `worst_n0`, `how`,
   `again`, the "no candidates" condition and the line format are copied from `main`. ncand = len(candidates).
6. **Observations (cosmetic, no action needed for correctness).**
   (a) The header still prints "eta(K) >= 4.5376e-31 for K < 10^30" when an m uses e = 31; for those m the bound is
   η_min = 2.7602·10^−32 (q_60). (b) For e ≠ 30 an extra "m = 123: Part 1 … 10^31" line precedes the usual one, so a
   grep for "^m = 123" returns two lines. (c) `verify_cycles3.ceiling`'s docstring says "For K >= 1 … b' <= 2.5 K";
   b' ≤ 2.4427K + 0.9102 ≤ 2.5K holds only for K ≥ 16. It is used only at K ≥ 10^e, so this is harmless.
   (d) The log comparisons assume the snapshot tables (`two_rise_extra_m3push_base.json`, 30 points;
   `two_rise3_table_m3push_429.json`, 429 points) are byte-identical to what the record runs loaded. The record logs
   show only point counts (1351; 429, N = 70..3490), which match. The two snapshots agree, at every N they hold, with
   the live `two_rise_extra.json` (now 47 points) and `two_rise3_table.json` (now 447 points). So the tables only grew.
   Printing a table hash in the logs would make this checkable directly.

## 2. The ceiling for e = 31 (task 2)

1. **(L) as used.** α1 = 2, α2 = 3, D = 1, log A1 = 1 ≥ max{h(2), log 2, 1}, log A2 = log 3 ≥ max{h(3), log 3, 1},
   b1 = K + L, b2 = K (positive integers), b′ = b1/(D log A2) + b2/(D log A1) = (K + L)/log 3 + K, m/D = 10:
   ln(1/Λ) < 25.2 · ln 3 · (max{ln b′ + 0.38, 10})². This matches the doc's (L). I did not re-read Laurent's paper
   (no network); the statement is taken as quoted in the doc.
   *b′ ≤ 2.5K:* K + L = ⌈Kδ⌉ ≤ Kδ + 1, so b′ ≤ K/ln 2 + K + 1/ln 3 = 2.4427K + 0.9102, which is ≤ 2.5K for K ≥ 16.
   *L:* L(e) is the least integer with 2.718281828^L > 2.5·10^e. That gives L(30) = 70, as in verify_cycles3, and
   L(31) = 73 (ln(2.5·10^31) = 72.2964, and 2.718281828^72 < 2.5·10^31). Since e > 2.718281828, ln(2.5·10^e) < L.
   So at K = 10^e, ln b′ + 0.38 < L + 0.38, and that is the max (L + 0.38 > 10).
   *f and its derivative:* f(K) = (1 + log2 m + 25.2 ln 3 (ln(2.5K) + 0.38)²/ln 2)·Σ_(j<m) δ^j, and every m-cycle with
   K ≥ 10^e has K < f(K) (by (∗) and x(n_0) < log2(2m/Λ), with max{ln b′ + 0.38, 10} = ln b′ + 0.38 there). The code's
   rhs bounds f(10^e) from above (ln 3 < 1.1, ln 2 > 0.69, log2_up(m) ≥ log2 m, GEOM[m] ≥ Σδ^j). Further,
   f′(K) = 2·25.2 ln 3 (ln(2.5K) + 0.38)Σδ^j/(K ln 2), and (ln(2.5K) + 0.38)/K decreases for K > 0.75. So for every
   K ≥ 10^e, f′(K) ≤ f′(10^e) < `deriv` < 1. Hence K − f(K) increases on [10^e, ∞) and is positive at 10^e, so no
   m-cycle has K ≥ 10^e. (`deriv` < 1 even follows from rhs < 10^e: deriv ≤ 2·rhs/((L + 0.38)·10^e).)
   *Part 2:* the last convergent ≤ 10^31 is q_60 = 2.1808·10^30, with q_61 = 3.5271·10^31 > 10^31 and
   η_min = |q_60 δ − p_60| = 2.7602·10^−32. By (CF), η(K) ≥ η_min for 1 ≤ K < 10^31 < q_61. The code's
   eta_min = min(|e_lo|, |e_hi|) lies below the true value (relative gap 2·10^−59).
2. **Numbers, recomputed independently** (`review_fast_ceiling.py`: Decimal logs; a separate 130-digit continued
   fraction of log2 3, whose convergents equal `CONV`; L by integer powers):
   - With the code's constants, Part 1 holds at 10^30 exactly for m ≤ 122 and at 10^31 exactly for m ≤ 127. It fails
     at m = 128 (rhs = 1.48·10^31), where e = 32 is used.
   - m = 115, 10^30: f ≤ 3.42·10^28, f′ < 9.72·10^−4 (the doc's "< 4·10^28, < 10^−3" holds).
     m = 122, 10^30: f ≤ 8.59·10^29, f′ < 0.0245. m = 123, 10^31: f ≤ 1.48·10^30, f′ < 0.0041.
     m = 127, 10^31: f ≤ 9.34·10^30, f′ < 0.0255. With the true constants: 3.40e28, 8.54e29, 1.44e30, 9.11e30.
   - U(m) rebuilt from the Decimal η_min equals `ceiling_q` exactly, for m ≤ 122 (e = 30) and 123..127 (e = 31):
     U(122) = 4.674·10^26, U(123) = 7.685·10^26, U(127) = 4.852·10^27. The jump at 123 (a factor of 1.644, not δ)
     comes from the smaller η_min: x0 rises from 108.26 to 112.31.
   - `ceiling_q(m, 30) == verify_cycles3.ceiling(m)` and `ceiling(m) == (…, 30)` for m = 1..122.
     `verify_cycles3.ceiling(123)` raises, and `ceiling_q(123, 30)` is None. e(m) = 31 for m = 123..127 and 32 for
     m = 128..132.
3. **Lemma 5: the wording that covers m ≤ 127.** Replace the statement with:

   > **Lemma 5 (size of K).** Let m ≤ 127, and put Q = 10^30 if m ≤ 122 and Q = 10^31 if 123 ≤ m ≤ 127. In an
   > m-cycle: (i) K < Q; (ii) K < U(m) := log2(m/(η\_min ln 2) + 1) · (1 + δ + … + δ^(m−1)), where
   > η\_min = |q\_n δ − p\_n| for the last convergent p\_n/q\_n of δ with q\_n ≤ Q: η\_min ≈ 4.54 · 10^−31
   > (q\_59 ≈ 3.78 · 10^29) for Q = 10^30, and η\_min ≈ 2.76 · 10^−32 (q\_60 ≈ 2.18 · 10^30) for Q = 10^31.

   In the proof of (i): "for K ≥ 10^30, ln(1/Λ) < …" becomes "for K ≥ Q, ln(1/Λ) < …". The sentence "For m ≤ 115,
   f(10^30) < 4·10^28 and f′(K) < 10^−3 for all K ≥ 10^30, so f(K) < K for every K ≥ 10^30" becomes:
   "For m ≤ 122, f(10^30) < 8.6·10^29 and f′(K) < 0.025 for all K ≥ 10^30. For 123 ≤ m ≤ 127, f(10^31) < 9.4·10^30
   and f′(K) < 0.026 for all K ≥ 10^31. So f(K) < K for every K ≥ Q: a contradiction." In (ii):
   "For 1 ≤ K < 10^30 < q\_(n+1)" becomes "For 1 ≤ K < Q < q\_(n+1)". Optionally add to the examples: "U(122) ≈ 4.7·10^26,
   U(123) ≈ 7.7·10^26 and U(127) ≈ 4.9·10^27". Outside Lemma 5 the same range has to change in Lemma 4(b) ("if m ≤ 127,
   then Λ < 127/2^71 < ln 2") and in Section 6 ("m ≤ 115"). Section 7 has to name the driver, and the three-climb
   bound needs Lemma 3 summed over three blocks and M\_3 (REPORT.md §6, 8(d)).

## 3. Tests (task 3; all outputs in `review_fast_tests.log`)

- **(a) Round 0, per candidate** (`review_fast_round0.py`). `run_m` was run on a given sample, with `x0_fast`,
  `chain` and `rule_out` wrapped to record their arguments. For every candidate I compared it with a direct evaluation:
  H = `math.ceil(Fraction(m)/(eta_lo·LN2_LO))`, X0 = bitlen(H**1024) << 54, tot = sum(chain(X0, m)).
  H, X0 and the memoized sum agree. Round 0 fails exactly for the K that `run_m` passed to `rule_out`.
  `verify_cycles3.rule_out` itself returns exactly ('sum', Fraction(tot, K·2^64), 0) for every round-0 success.
  The "m = …" line of `run_m` equals the line built as `main` builds it (`rule_out` on every candidate, sorted). Each
  sampled candidate was re-certified with a separate 130-digit δ.
  Samples: m = 112 (record tables, 5,200: the first 4,000 of the generator and 8 random a-slices), m = 120 (M_3 429,
  8,569), m = 123 (e = 31, M_3 447, 8,682: 12 round-0 failures, 11 least-member, 1 after lowering), m = 108 grid-only
  (586, q43 not ruled out).
  Whole candidate sets (`candidates_iter` == `candidates` too): m = 109 grid-only (78,038). Every branch occurs
  there: sum, 22 least-member, 1 after lowering, and q43 NOT ruled out. m = 110 with the extra and M_3 447 tables
  (124,817). Every line is identical.
- **(b) x0_fast** (`review_fast_x0.py`): 0 mismatches against the exact value. Tested: 2^j + d for j ≤ 300 and
  |d| ≤ 3 (the fallback runs for H ≥ 2^188 − 1); H = ⌊2^(k/1024)⌋ and ⌈2^(k/1024)⌉ for the 3,000 k in
  [70·1024, 141·1024) where H^1024 lies closest to 2^k, and their neighbours (8,124 values; for 400 of them the side
  of 2^k was confirmed exactly); 20,000 random H in [2^70, 2^141); and the invariant/fallback logic at W = 2, 4, 8,
  16, 24, 32, 48, 64, 96 (2,213 H each; the fallback runs 798 to 2,147 times, and the result is always exact).
- **(c) Ceiling** (`review_fast_ceiling.py`): §2.2.
- **Logs.** The fast lines are identical to the record lines: m ≤ 115 (39 lines, against `verify_cycles_m1-113_final`,
  `_m114_final` and `_m115_extra_push`) and m = 116..118 (against `verify_cycles3_m11{6,7,8}.log`).

## 4. m = 119 (task 4)

`runs/verify_cycles3_m119.log` (verify_cycles3.py 119 119 --extra --m3, 4,817 s) finished at 08:48. Its line
is identical to the one in `runs/verify_cycles3_fast_m116-119_t429.log`, where the fast run did m = 116..119 in 325 s:

    m = 119: K < 1.173e+26, 8531745 candidates: 8531743 by the chain sum (largest sum/K 0.612), 2 by the sharper
    least-member bound (largest bound/2^71 0.111); 0 after lowering the bound for n_0

(one line in both logs, wrapped here). Both runs print PASS.

## 5. Files (all in `proof/audit3/`)

`REVIEW_fast.md` (this file), `review_fast_x0.py`, `review_fast_ceiling.py`, `review_fast_round0.py` (usage in its
docstring), `review_fast_tests.log`.
