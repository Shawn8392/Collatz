# Three-climb table M_3 and the push past m = 115 — report (agent "m3-table", 2026-12-24)

## 0. Summary

* **M_3 table** `two_rise3_table.json`: exact M_3(N) at **447 points, N = 70..3490**:
  * 316 new points computed by mr3_fast on the 1 % grid ⌈70·1.01^i⌉ ≤ 2200;
  * the 113 points of `mr_points.json`, computed by mr3_fast or mr_exact (REPORT.md §3);
  * 18 points of the extension along the same grid above 2200 (2212..2619), by mr3_fast.

  The table is nondecreasing. Every witness was rebuilt into an explicit n < 2^N and iterated.
  Agent m3-check recomputed with its independent engine indepM3 (`proof/audit3/STATUS.md`, `runs/audit3_m3.log`):
  * all 429 points of the first version agree;
  * the 18 extension values equal the values indepM3 had computed in advance for those N.
* **Checker** `proof/verify_cycles3.py` = `proof/verify_cycles.py` + an optional three-step term (`--m3`), in `chain()`
  and in `tail_sum()`. The diff adds 34 lines and removes 1 (§2). Both tests pass:
  * without `--m3`, its m = 113 line is identical to `runs/verify_cycles_m1-113_final.log`;
  * with `--m3`, q43's chains, tail sums and verdicts are identical to `chain_multi.py` on the same tables, for m = 111..124.
* **Results.** The tables are M_2 = grid + the 30-point `two_rise_extra.json` (1351 points; frozen copy
  `two_rise_extra_m3push_base.json`) and M_3 = the 429-point version (frozen copy `two_rise3_table_m3push_429.json`).
  * The checker itself (`verify_cycles3.py --extra --m3`) **rules out m = 116, 117 and 118**.
  * The m = 119 checker run was still going when I stopped (§4).
  * `scan3.py` reproduces the checker's summary line exactly at m = 116, 117 and 118. It finds m = 119, 120, 121 and
    **122** ruled out as well. Every candidate is decided in round 0, either by the chain sum or by the sharper
    least-member bound.
* **No new M_2 points were needed**, so none were added and no cross-check runs were needed. `two_rise_extra.json`
  is unchanged; it still contains `two_rise_extra_m110.json`.
* **m = 123 is blocked by `ceiling()`, not by the tables.** Part 1 asserts rhs < QCUT = 10^30. Here rhs(122) = 8.6·10^29,
  but rhs(123) = 1.36·10^30, so `verify_cycles.py` and `verify_cycles3.py` both stop with an `AssertionError` at m ≥ 123.
  With QCUT = 10^31, Part 1 holds up to m = 127 (§6). A what-if scan with that ceiling gives the following for m = 123:
  **ruled out with the present tables**: 57,752,518 candidates, 57,752,507 by the chain sum (largest sum/K 0.945), 11 by the sharper least-member bound (largest 0.514·2^71), 1 of them (q43) after one Lemma 9 round; 685 s, `runs/scan3_m123_qcut31.log`.
* **Cost.** The checker took 1028 / 1803 / 2823 s at m = 116 / 117 / 118 (×1.6 per m). The candidate count grows like
  δ^m. Memoizing `chain()` saves only 19 %. Almost all of the rest is per-candidate work: the Fraction arithmetic for
  H, and `X0 = (H ** 1024).bit_length()`. scan3 computes exactly these two values with integers and a checked float
  log2. It needs 30 s instead of 1028 s at m = 116, and 393 s for m = 122 (34.8 M candidates).

## 1. The M_3 grid

* **Engine.** `proof/ideas/mr3_fast.c` (REPORT.md §2–3), rebuilt as `/tmp/m3t_bin/mr3_fast`
  (`gcc -O2 -o /tmp/m3t_bin/mr3_fast mr3_fast.c -lm`). The source sha256 starts `773abbc8c283d7de`, and the binary is
  identical to `/tmp/math_bin/mr3_fast`.
* **Driver.** `proof/ideas/m3_grid.py` (resumable) works smallest N first, with 2 workers.
  * After every batch it checks each new point's argmax witness (k0, l0, k1, l1, k2). It rebuilds the witness into an
    odd n < 2^N with the residue formula and iterates it exactly: the climbs and falls must be k0, l0, k1, l1, and the
    third climb must be ≥ k2.
  * It then checks that M_3 is nondecreasing over the whole table.
  * Finally it writes `two_rise3_table.json` (string keys, N → M_3) and `proof/ideas/m3_grid_points.json` (M, argmax,
    W, seconds, source) atomically, and re-reads both ≥ 10 s later.
* **Logs.** `runs/m3_grid.log` (70..2200) and `runs/m3_grid_ext3500.log` (extension).
* **Grid.** There are 342 points ⌈70·1.01^i⌉ ≤ 2200. Every integer up to 100 is included; the largest relative gap is
  1.75 %, from 114 to 116. 316 of the 342 were computed (2038 s of CPU, 1049 s wall on 2 workers). The other 26 are
  values of `mr_points.json`, the same engine and binary; their witnesses were re-checked the same way.
* **Above 2200.** The extension along the same formula to 3500 has 47 points. 18 of them, N = 2212..2619, were
  computed on one core (1511 s, 61–108 s each), in two runs: it was paused for the m = 123 scan and stopped at 08:11
  to finish. 29 points remain (N = 2645..3500, roughly 1 CPU-h); re-running `m3_grid.py --hi 3500 --workers 1` resumes
  it. m3-check has already computed all 47 values with indepM3 (`runs/audit3_m3.log`), so each new point can be
  compared at once.
* **Timings** of mr3_fast (one core): N = 500 0.7 s, 1000 5.7 s, 1500 19.5 s, 2000 41 s, 2190 60 s, 2619 106 s.
  This is about N^3.2.
* **M_3 − N by range:**

| N range | 70–130 | 130–300 | 300–600 | 600–1200 | 1200–2200 | 2200–3490 |
|---|---|---|---|---|---|---|
| points | 57 | 89 | 93 | 88 | 96 | 24 |
| M_3 − N | 8–15 | 10–20 | 12–25 | 15–26 | 16–23 | 18–24 |

## 2. The checker change (`proof/verify_cycles3.py`) and its tests

The step is Lemma 3 summed over three blocks (REPORT.md §1): for any N with n_{j−3} < 2^N,
x(n_j) < x(n_{j−3}) + (δ−1)·M_3(N) − 3 + 3ε. Here N is the first M_3 point ≥ ⌈G_{j−3}⌉. This is valid because M_3 is
nondecreasing and n + 1 = 2^{x(n)} ≤ 2^N gives n < 2^N.

The term uses the same fixed-point conventions as the two-step term:
* units of 2^−64;
* (δ−1)·M rounded up as ⌈(DH − 2^128)·M / 2^64⌉;
* + 3ε.

In `tail_sum()`, the restart at n_J uses x(n_{J−2}) ≤ G[J−2] and x(n_{J−1}) ≤ G[J−1] from the main chain, exactly as
the two-step term uses G[J−1]. For J = 1 there is no three-step term at j = J + 1. The tail stays nondecreasing in y,
so `target()`'s bisection is still valid: every step bound is a min of nondecreasing functions of earlier values.
Without `--m3`, `M3N` is empty and every new branch is skipped.

```diff
--- verify_cycles.py	2026-12-23 15:41:46.399840000 +0000
+++ verify_cycles3.py	2026-12-24 06:00:35.495075000 +0000
@@ -12,6 +12,8 @@
 
 Usage:  python3 verify_cycles.py [m_max [m_min]] [--extra]   (default m = 1..105; about 20 s)
         --extra also loads two_rise_extra.json (M at a few N beyond the grid, used for m = 106)
+        --m3 also loads two_rise3_table.json (M_3(N) = largest k0 + k1 + k2 over odd n < 2^N) for the
+        three-step bound x(n_j) < x(n_(j-3)) + (delta - 1) M_3(N) - 3 + 3 eps (Lemma 3 summed over three blocks)
 The statements and the proof are in the ledger tab "Proof: at least 106 local minima" (notes/proof_106.md).
 """
 import bisect
@@ -175,6 +177,24 @@
 
 
 load_table()
+M3TABLE = os.path.join(HERE, "..", "two_rise3_table.json")    # M_3(N), used only with --m3
+M3TAB, M3N = {}, []
+
+
+def load_m3():
+    M3TAB.clear()
+    with open(M3TABLE) as f:
+        M3TAB.update({int(k): v for k, v in json.load(f).items()})
+    M3N[:] = sorted(M3TAB)
+    assert all(M3TAB[a] <= M3TAB[b] for a, b in zip(M3N, M3N[1:]))  # M_3 is nondecreasing (a sanity check)
+
+
+def step3(g):
+    """Three-step bound from 2^64 x(n_(j-3)) <= g: x + (delta - 1) M_3 - 3 + 3 eps, or None beyond the table."""
+    i = bisect.bisect_left(M3N, -((-g) >> SC))                        # smallest M_3 point N >= ceil x(n_(j-3))
+    if i < len(M3N):
+        return g + (-((-(DH - (1 << 128)) * M3TAB[M3N[i]]) >> 64)) - 3 * ONE + 3 * EPS
+    return None
 
 
 def chain(X0, m):
@@ -187,6 +207,10 @@
             if i < len(MN):
                 b2 = G[j - 2] + (-((-(DH - (1 << 128)) * MTAB[MN[i]]) >> 64)) - 2 * ONE + 2 * EPS
                 b = min(b, b2)                                         # two steps: x + (delta - 1) M - 2 + 2 eps
+        if M3N and j >= 3:
+            b3 = step3(G[j - 3])                                       # three steps (only with --m3)
+            if b3 is not None:
+                b = min(b, b3)
         G.append(b)
     return G
 
@@ -195,14 +219,19 @@
     """Upper bound for 2^64 (x(n_J) + ... + x(n_(m-1))) when 2^64 x(n_J) <= y: the chain of Lemma 8
     restarted at n_J, with x(n_(J-1)) <= G[J-1] for the first two-step bound (Lemma 9, sharper form)."""
     prev2, prev1, tot = G[J - 1], y, y
+    prev3 = G[J - 2] if J >= 2 else None                               # x(n_(J-2)) <= G[J-2] (three-step bound)
     for j in range(J + 1, m):
         b = -((-DH * prev1) >> 128) - ONE + EPS
         i = bisect.bisect_left(MN, -((-prev2) >> SC))
         if i < len(MN):
             b2 = prev2 + (-((-(DH - (1 << 128)) * MTAB[MN[i]]) >> 64)) - 2 * ONE + 2 * EPS
             b = min(b, b2)
+        if M3N and prev3 is not None:
+            b3 = step3(prev3)
+            if b3 is not None:
+                b = min(b, b3)
         tot += b
-        prev2, prev1 = prev1, b
+        prev3, prev2, prev1 = prev2, prev1, b
     return tot
 
 
@@ -264,10 +293,14 @@
     m_min = int(args[1]) if len(args) > 1 else 1
     if "--extra" in sys.argv:
         load_table(extra=True)
+    if "--m3" in sys.argv:
+        load_m3()
     t0 = time.time()
     print(f"delta in [{float(D_LO):.17f}, {float(D_HI):.17f}] (width {float(D_HI - D_LO):.1e}); "
           f"{len(CONV)} convergents, q up to {float(CONV[-1][1]):.2e}; eta(K) >= {float(ETA_MIN):.4e} for K < 10^30")
     print(f"M(N) table: {len(MN)} grid points, N <= {MN[-1]}")
+    if M3N:
+        print(f"M_3(N) table: {len(M3N)} points, N = {M3N[0]}..{M3N[-1]}")
     ok_all, total, summary = True, 0, []
     for m in range(m_min, m_max + 1):
         U = ceiling(m)
```

**Tests.**
1. `python3 proof/verify_cycles3.py 113 113 --extra` (no `--m3`, 230 s; `runs/verify_cycles3_m113_nom3_test.log`):
   * its m = 113 line is byte-identical to the one in `runs/verify_cycles_m1-113_final.log`, and so are both header lines;
   * m3-check got the same result independently (`runs/audit3_vc3_m113_nom3.log`).
2. `python3 proof/ideas/test_verify3.py 111 124` (M_2 = grid + extra, M_3 = the 429 points). For every m:
   * `verify_cycles3.chain()` equals `chain_multi.chain(·, tabs = {2: M_2, 3: M_3})` element by element, from the
     round-0 x0 and from x0 = 72, 73, 74, 75 and 78;
   * `tail_sum()` agrees at J = 1, 8, 15, … and y ∈ {0, 71, G_J, G_J + 5};
   * the `rule_out()` verdicts, ratios and round counts agree.
   * Output: "chains and tail sums identical; verdicts all agree".

   q43's sum/K (round 0, and after Lemma 9 rounds where there are any):

| m | 111 | 112 | 113 | 114 | 115 | 116 | 117 | 118 | 119 | 120 | 121 | 122 | 123 | 124 |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| sum/K | 0.0042 | 0.0067 | 0.0106 | 0.0168 | 0.0267 | 0.0422 | 0.0670 | 0.1061 | 0.1682 | 0.2666 | 0.4226 | 0.6698 | 1.0615 → 0.9449 | 1.6825 → 1.6325 stuck |

   With M_2 alone, q43 was ruled out only up to m = 113, and with the 113-point prototype up to m = 121. The dense
   grid together with the 30 extra M_2 points now reaches m = 123.

## 3. `proof/fastM/auto_points3.py`

It is a copy of `auto_points.py` with three changes:
* `import verify_cycles3 as v`, and `v.load_m3()` after each `v.load_table(extra=True)`, so the needs follow the new chain;
* the candidate's eta_lo is computed directly as P − K·D_HI with P = ⌈Kδ⌉, asserting 0 < eta_lo < c and K < U. The old
  `next(… candidates(U, c) …)` enumerated all candidates of the m for each K (minutes and GBs at m ≥ 119);
* an option `--gaps[=slack]` adds to the needs the two-step lookups N > 131072 inside the table range that have no point
  in [N, N(1 + slack)].

The gaps option matters because the M_3 chain is ~7 steps behind the M_2-only chain, so it falls into the gaps between
the 30 extra points. The original rule only adds points above the table's top (7.8·10^6).

It merges into `two_rise_extra.json` with the superset check against `two_rise_extra_m110.json`, exactly as before. It
was not used to add points, since none were needed. Its `status()` calls `ceiling(m)`, so it too works only for m ≤ 122.

## 4. Results by m

All rows use M_2 = 1351 points (grid + 30 extra, N ≤ 7,795,643) and M_3 = 429 points, except m = 123, which uses
431 M_3 points. "sum" means ruled out by the chain sum (Lemma 8); "n0" means ruled out by the sharper least-member
bound (Lemma 9). "rounds" counts candidates decided only after lowering the bound for n_0; it is 0 for every m ≤ 122.

| m | K < | candidates | by sum (largest sum/K) | by n0 (largest bound/2^71) | rounds | program, time | log |
|---|---|---|---|---|---|---|---|
| 116 | 2.946e25 | 2,088,077 | 2,088,076 (0.282) | 1 (0.016) | 0 | **checker**, 1028 s | `runs/verify_cycles3_m116.log` |
| 117 | 4.670e25 | 3,338,427 | 3,338,426 (0.447) | 1 (0.047) | 0 | **checker**, 1803 s | `runs/verify_cycles3_m117.log` |
| 118 | 7.403e25 | 5,337,127 | 5,337,126 (0.716) | 1 (0.079) | 0 | **checker**, 2823 s | `runs/verify_cycles3_m118.log` |
| 119 | 1.173e26 | 8,531,745 | 8,531,743 (0.612) | 2 (0.111) | 0 | scan3, 131 s (checker: running at hand-back, PID 3052, started 07:27, expected ≈ 08:45, `runs/verify_cycles3_m119.log`) | `runs/scan3_m119.log` |
| 120 | 1.860e26 | 13,637,735 | 13,637,733 (0.971) | 2 (0.142) | 0 | scan3, 220 s | `runs/scan3_m120.log` |
| 121 | 2.948e26 | 21,797,784 | 21,797,779 (0.821) | 5 (0.174) | 0 | scan3 --stream, 246 s | `runs/scan3_m121.log` |
| 122 | 4.674e26 | 34,837,975 | 34,837,968 (0.950) | 7 (0.257) | 0 | scan3 --stream, 393 s | `runs/scan3_m122.log` |
| 123* | 7.685e26 | 57,752,518 | 57,752,507 (0.945) | 11 (0.514) | 1 | scan3 --stream --qcut31, 685 s | `runs/scan3_m123_qcut31.log` |

\* m = 123 is a what-if: the checker's `ceiling()` stops at m ≥ 123 (rhs = 1.36e30 > QCUT = 1e30), so the row uses `scan3.ceiling_q31` (QCUT = 10^31, §6), and 431 M_3 points.

**scan3** (`proof/ideas/scan3.py`; exploration, not the record). It runs the same `candidates()` and `chain()`, and
calls the checker's own `rule_out()` for every candidate the round-0 sum does not settle. Only the round-0 values are
computed differently:
* H = ⌈m/(eta_lo·ln2_lo)⌉ with exact integers instead of Fractions;
* X0 = bitlen(H^1024)·2^54 from a float log2 of the top 64 bits of H. The exact `H**1024` is used whenever
  1024·log2 H is within 10^−6 of an integer; the float error is below 10^−10, so the value is exact. A test of 3000
  random H in [2^71, 2^110] plus 2^a and 2^a ± 1 gave 0 mismatches;
* the chain sum is memoized on X0. `--stream` takes the candidates from a generator copy of `candidates()` (same
  lattice, filters and asserts, no sort), to save memory.

Its m = 116, 117 and 118 lines are identical to the checker's (`runs/scan3_m11{6,7,8}.log`); m = 118 was run with
`--stream`.

**Hardest candidates.** Ranked by round-0 sum/K at m = 122 (x0 ≈ 71–75; they recur at every m, each ×δ per m):

| K | x0 (m = 122) | sum/K | verdict |
|---|---|---|---|
| 4640282259296926456 | 71.94 | 16.9 | n0 |
| 27444133206411171953 | 73.35 | 4.52 | n0 |
| 32084415465708098409 | 71.48 | 2.44 | n0 |
| 54888266412822343906 | 72.35 | 2.23 | n0 |
| 77692117359936589403 | 74.92 | 1.72 | n0 |
| 59528548672119270362 | 71.13 | 1.30 | n0 |
| 105136250566347761356 | 72.93 | 1.17 | n0 |
| 82332399619233515859 | 71.77 | 0.950 | sum (the largest sum/K) |
| q43 = 205632218873398596256 | 80.18 | 0.670 | sum |

* All of these K are below 2.1·10^20. The Lemma 9 bound settles the first seven in round 0, with n_0 < 0.26·2^71.
* `needs3.py` (per-K rounds and lookups; logs `runs/needs3_m121.log`, `runs/needs3_m122.log`, `runs/needs3_m123.log`)
  shows that at m = 123 the 12 hardest are still ruled out: 11 by n0 (≤ 0.51·2^71) and q43 by the sum after one round.

**The memo runner** `proof/verify_cycles3_memo.py` caches `chain()` on (X0, m) and otherwise runs `verify_cycles3.main()`
unchanged. At m = 116 its output was identical to the checker's, but it saved only 19 % (835 s against 1028 s, with
99.5 % cache hits). So chain() is not where the time goes; the per-candidate H and X0 are (see scan3).

## 5. New M_2 points and their cross-checks

None. No K failed at any m ≤ 122, so `auto_points3` was not run to add points, and there was nothing to cross-check
(no `audit_points` runs; `runs/audit_points_m3push.log` was not created). `two_rise_extra.json` is unchanged:
30 points, all already cross-checked by the earlier audits.

## 6. What the next m needs

1. **`ceiling()`, for m ≥ 123.** This is a change to the checker itself, so it is not made here. Part 1 needs
   rhs = (1 + log2 m + l2inv)·GEOM[m] < QCUT, which fails from m = 123 on. Proposed fix, in `verify_cycles3.py` (or both):
   * set QCUT = 10^31;
   * replace `** 70` by `** 73` in the e-power assert (e^73 > 2.5·10^31);
   * replace 7038/100 by 7338/100 in `l2inv` and `deriv`, and say K < 10^31 in the comments and the printed line.

   QCUT also sets ETA_MIN: the last convergent ≤ 10^31 is q = 2.18·10^30, with η = 2.76·10^−32, and the next
   convergent is q = 3.53·10^31 > QCUT, so the Lagrange step still holds.

   Part 1 then holds for m ≤ 127. QCUT = 10^32 gives m ≤ 132, and 10^35 gives m ≤ 146. With 10^31, U(m) grows by
   3.7 % (x0 ≈ log2(m/(η ln 2)) goes from ~108 to ~112), and with it the candidate count.

   `scan3.ceiling_q31` is exactly this what-if. With it, m = 123 gives: **ruled out with the present tables**: 57,752,518 candidates, 57,752,507 by the chain sum (largest sum/K 0.945), 11 by the sharper least-member bound (largest 0.514·2^71), 1 of them (q43) after one Lemma 9 round; 685 s, `runs/scan3_m123_qcut31.log`.
2. **Checker speed.** The checker's time grows ×1.6 per m:
   * m = 119 ≈ 75 min, m = 120 ≈ 2 h, m = 121 ≈ 3.2 h, m = 122 ≈ 5 h on one core.
   * Memory is also high, about 400 B per candidate: 3.3 GB at m = 119 (measured) and ~13 GB at m = 122
     (extrapolated). The sort in `candidates()` keeps them all.

   Replacing `X0 = (H ** 1024).bit_length() << (SC - 10)` by an exact fast equivalent (`scan3.x0_of`), and computing H
   with integers, would make each m take minutes (scan3: m = 122 in 393 s). Alternatively, scan3 could be reviewed and
   adopted as a second checker. Either way it is a checker change for review, so it is not made here.
3. **Tables for m ≥ 124** (q43 is the limiting candidate).
   * At m = 124, q43 is not ruled out: 1.6825 → 1.6325, stuck.
   * M_3 points ≤ 3500 do not help it. The `needs3 --whatif3` model with N + 21 at all its M_3 lookups still gives
     1.68 → 1.68.
   * M_2 points at the M_3 chain's lookups in the sparse M_2 range do help. The `needs3 --whatif2` model, with
     M_2 = N + 18 or N + 22 at its 26 lookups ≤ 3.1·10^6 in rounds 0 and 1, gives round-0 sum/K **0.934**.
   * The 14 round-0 lookups ≤ 3.1·10^6 are 137746, 140060, 221988, 252961, 400933, 431908, 684556, 722034,
     1135587, 1173065, 1859263, 1908397, 3024737 and 3077800. They come in pairs, one pair per δ-level.
   * `auto_points3 --gaps` would choose such points, but it cannot run at m ≥ 123 until `ceiling()` is fixed.
   * Cost of those points: fastM takes minutes for all of them, and indepM takes ≤ 12 min per point at ≤ 3.1·10^6, about
     40 min of CPU in all.
   * So m = 124 (after the `ceiling()` fix) most likely needs about 14 audited M_2 gap points for q43, plus whatever
     the full scan then shows.
4. **The M_3 extension 2200 → 3500** (29 points left, N = 2645..3500, ~1 CPU-h with mr3_fast). It is not needed
   for m ≤ 123 with the fixed ceiling. It raises the margin for candidates whose third δ-level falls in (2619, 3172).

## 7. Files and commands

* New files:
  * tables: `two_rise3_table.json` (447 points); snapshots `two_rise3_table_m3push_429.json` (the version used in §4) and
    `two_rise_extra_m3push_base.json` (= `two_rise_extra.json`, 30 points);
  * scripts: `proof/verify_cycles3.py`, `proof/verify_cycles3_memo.py`, `proof/fastM/auto_points3.py`,
    `proof/ideas/m3_grid.py`, `proof/ideas/m3_grid_points.json`, `proof/ideas/test_verify3.py`, `proof/ideas/scan3.py`,
    `proof/ideas/needs3.py`;
  * notes: this report and `STATUS_m3push.md`.
* Commands (from `/mnt/project-files/collatz/`):
  * `python3 proof/ideas/m3_grid.py --lo 70 --hi 2200 --ratio 1.01 --workers 2`, which resumes; use `--hi 3500` for
    the extension.
  * `python3 proof/verify_cycles3.py 113 113 --extra` (test 1)
  * `python3 proof/ideas/test_verify3.py 111 124` (test 2)
  * `python3 proof/verify_cycles3.py M M --extra --m3` for M = 116, 117, 118, 119
  * `python3 proof/ideas/scan3.py M --extra --m3 [--stream] [--top 12] [--dump F]`
  * `python3 proof/ideas/scan3.py 123 --extra --m3 --stream --qcut31` (what-if)
  * `python3 proof/ideas/needs3.py M K1,K2,.. [--whatif2 E] [--whatif3 E] [--m2max X]`
