# m = 126: four new M_3 points and the record run (2026-12-24)

## Result

**No Collatz cycle has 126 local minima** (with the tables below), so with the earlier records every cycle has at
least 127 local minima. The record run

```
python3 -I proof/verify_cycles3_fast.py 126 126 --extratable=two_rise_extra_m125.json --m3table=two_rise3_table_m126.json --summary > runs/verify_cycles3_fast_m126.log
```

(started 20:49, ended 21:41 UTC) prints

```
M(N) table: 1390 grid points, N <= 8354550
M_3(N) table: 451 points, N = 70..8570
m = 126: Part 1 of the ceiling with QCUT = 10^31 (no m-cycle has K >= 10^31)
m = 126: K < 3.061e+27, 235629259 candidates: 235629244 by the chain sum (largest sum/K 0.932), 15 by the sharper least-member bound (largest bound/2^71 0.377); 1 after lowering the bound for n_0
PASS: every m in [126, 126] ruled out (235629259 candidates; 3127 s; 0 exact H**1024 fallbacks)
```

Summary: `runs/verify_cycles3_fast_summary_m126-126.json` (`not_ruled_out: []`). The one candidate settled after
lowering the bound is q43 (one Lemma 9 round, then sum/K 0.9317).

A preview scan with only the first three new points (5398, 5449, 5541; 3,175 s, not kept as a record) left exactly
q43 open: 235,629,240 by the chain sum (0.955) and 18 by the least-member bound (0.622). So no other K at m = 126
needed the fourth point.

## The tables

* M: `two_rise_extra_m125.json` (69 extra points, N ≤ 8,354,550), unchanged since the m = 125 record. All 69 extra
  points are now cross-checked by indepM; the last one, N = 8,354,550, agreed at 20:50 UTC (5,676 s, witness ok,
  `runs/audit_points_m125_a.log`).
* M_3: `two_rise3_table_m126.json`, 451 points, N = 70..8,570, sha256 f75948a0fcf50533…. It is
  `two_rise3_table_447.json` plus the four points below. The live `two_rise3_table.json` is a copy of it. The table is
  nondecreasing.

## The four new points

| N | M_3(N) | M_3 − N | mr3_fast (1 core) | argmax (k0, l0, k1, l1, k2) | indepM3 (1 core) | indepM3 witness |
|---|---|---|---|---|---|---|
| 5398 | 5419 | 21 | 1,276 s | 1042, 2, 3081, 3, 1296 | 483 s, AGREE | 1041, 1, 3082, 3, 1296, ok |
| 5449 | 5471 | 22 | 1,259 s | 836, 4, 2110, 1, 2525 | 493 s, AGREE | 4554, 1, 373, 2, 544, ok |
| 5541 | 5562 | 21 | 1,256 s | 2760, 1, 1489, 1, 1313 | 782 s (shared CPU), AGREE | 2760, 1, 1489, 1, 1313, ok |
| 8570 | 8595 | 25 | 4,882 s | 7417, 5, 59, 1, 1119 | 2,217 s, AGREE | 7417, 5, 59, 1, 1119, ok |

Engines: `/tmp/m3t_bin/mr3_fast` (built from `proof/ideas/mr3_fast.c`, as in REPORT_m3push.md) and
`/home/user/audit3_build/indepM3` (from `proof/audit3/indepM3.c`). Each mr3_fast argmax was rebuilt into an explicit
n < 2^N by the residue formula and iterated (`m3_grid.check_argmax`); each indepM3 witness was checked by
`proof/audit3/check_witness3.py`. Raw outputs: `runs/m126/m3_N.txt` and `runs/m126/i3_N.txt`; the checks:
`runs/m126_m3_points.json` (written by `proof/m126/finalize3.py`, which can be rerun from those files).

## How the points were chosen

Only K = q43 = 205,632,218,873,398,596,256 was open at m = 126 (REPORT_m125.md). With the m125 tables Lemma 9 fails
for it already in round 0 (E/Λ = 1.20). `proof/m126/place3.py` iterates the rounds of `rule_out` and adds a model
point M_3 = N + e3 at the first three-step lookup ⌈g_(j−3)⌉ above 3,490 that has no table point, one point at a
time, until the model verdict is the chain sum.

* With e3 = 26 and with the more pessimistic e3 = 30, it asks for the same round-0 lookups j = 28, 29, 30 and 31:
  N = 5398, 5449, 5541 and 8568 (e3 = 26) or 8570 (e3 = 30). The model verdict is then the chain sum in round 1,
  sum/K 0.9324.
* Caps of 6,000 or 7,500 on N leave the model stuck (sum/K 1.10 after nine points); a cap of 8,400 needs eight points.
* The points were computed in parallel at the e3 = 30 positions. This is safe: every real value came out at most
  N + 25 ≤ N + 30, so the real chain is at most the model chain at every index, each real lookup is at most the
  model position, and the first table point at or above it is at most that point.

With the real values, `verify_cycles3.rule_out` gives for q43: m = 125 ('sum', 0.9341, 0 rounds) and m = 126
('sum', 0.9317, 1 round).

## Reruns on the final tables

Both runs use `--extratable=two_rise_extra_m125.json --m3table=two_rise3_table_m126.json`:

* m ≤ 124: PASS, 243,096,031 candidates, 3,277 s (`runs/verify_cycles3_fast_final126_m1-124.log`).
* m = 125: PASS, 147,470,246 candidates: 147,470,237 by the chain sum (0.934) and 9 by the least-member bound
  (0.293), none after lowering; 1,970 s (`runs/verify_cycles3_fast_final126_m125.log`).

So `python3 -I proof/verify_cycles3_fast.py 126 1 --extratable=two_rise_extra_m125.json --m3table=two_rise3_table_m126.json`
passes (about 2.3 h on one core). In all: 626,195,536 candidates, 626,195,498 by the chain sum, 38 by the least-member
bound, 1 after lowering (q43 at m = 126). The tightest cases are sum/K 0.982 at m = 124 and a bound of 0.377·2^71 at
m = 126. The results table of the proof tab is now taken from these three runs. With the new M_3 points q43 is settled
in round 0 for every m ≤ 125, and the rows for m = 100 to 125 improve (for example m = 122: 0.946 instead of 0.982).

The earlier records stay valid for the tables they used (m ≤ 124 with the m124 tables, m = 125 with the m125 M table and
the 447-point M_3 table).

## m = 127

In the same model (the four real points, e3 = 30), q43 at m = 127 needs three more M_3 points, at about 8,651,
8,797 and 13,598 (model verdict: the chain sum in round 1, 0.932). By the N^3.2 timing of mr3_fast that is about
1.5 h, 1.6 h and 7 h on one core, plus about 40 % of that for indepM3. No full m = 127 scan has been run, so other
K may need points too.
