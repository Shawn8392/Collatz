# m = 127: three new M_3 points and the record run (2026-12-25)

## Result

**No Collatz cycle has 127 local minima** (with the tables below), so with the earlier records every cycle has at
least 128 local minima. The record run

```
python3 -I proof/verify_cycles3_fast.py 127 127 --extratable=two_rise_extra_m125.json --m3table=two_rise3_table_m127.json --summary > runs/verify_cycles3_fast_m127.log
```

(started 03:24, ended 04:54 UTC on Dec 25) prints

```
M(N) table: 1390 grid points, N <= 8354550
M_3(N) table: 454 points, N = 70..13589
m = 127: Part 1 of the ceiling with QCUT = 10^31 (no m-cycle has K >= 10^31)
m = 127: K < 4.851e+27, 376463530 candidates: 376463515 by the chain sum (largest sum/K 0.932), 15 by the sharper least-member bound (largest bound/2^71 0.377); 1 after lowering the bound for n_0
PASS: every m in [127, 127] ruled out (376463530 candidates; 5420 s; 0 exact H**1024 fallbacks)
```

Summary: `runs/verify_cycles3_fast_summary_m127-127.json` (`not_ruled_out: []`). The one candidate settled after
lowering the bound is q43 (one Lemma 9 round, then sum/K 0.9324). The record run started from indepM3's value at
N = 13,589; the split mr3_fast run agreed with it about 10 minutes later, before any result was used.

## The tables

* M: `two_rise_extra_m125.json` (69 extra points, N ≤ 8,354,550), unchanged since m = 125.
* M_3: `two_rise3_table_m127.json`, 454 points, N = 70..13,589, sha256 1d1244ee34b7c745…. It is
  `two_rise3_table_m126.json` plus the three points below. The live `two_rise3_table.json` is a copy of it. The table
  is nondecreasing.

## The three new points

| N | M_3(N) | M_3 − N | mr3_fast (1 core each) | argmax (k0, l0, k1, l1, k2) | indepM3 (1 core) | indepM3 witness |
|---|---|---|---|---|---|---|
| 8647 | 8669 | 22 | 5,636 s | 1284, 1, 5616, 1, 1769 | 2,400 s, AGREE | ok |
| 8792 | 8816 | 24 | 5,215 s | 5062, 1, 700, 1, 3054 | 2,507 s, AGREE | ok |
| 13589 | 13618 | 29 | 3 parts: 6,717 + 6,408 + 6,653 s (13617, 13618, 13616) | 1814, 3, 692, 4, 11112 | 11,116 s, AGREE | ok |

All times are with four jobs sharing four cores. Each mr3_fast argmax was rebuilt into an explicit n < 2^N and
iterated (`m3_grid.check_argmax`); each indepM3 witness was checked by `proof/audit3/check_witness3.py`. Raw outputs
are in `runs/m127/`; the checks are in `runs/m127_m3_points.json`, written by `proof/m127/finalize127.py` (it reruns
from the raw outputs).

### The split run of mr3_fast at N = 13,589

`proof/m127/mr3_fast_part.c` is `proof/ideas/mr3_fast.c` with one added condition in the full pass: with NPART = n and
PART = p in the environment, the process skips every K1 = k0 + k1 with K1 mod n ≠ p. The level-0 lists and the
pre-pass are done by every part. The pruning in each part uses that part's own best value, which is at most the global
maximum, so it only skips configurations that cannot raise that part's maximum; the maximum over the parts is
therefore M_3(N). Without NPART the program is mr3_fast. Test: with n = 3, the maximum over the three parts equals
the table value at N = 998 (1015), 2002 (2021), 2619 (2640) and 3490 (3511), and the parts' own maxima differ
(for example 3511, 3510, 3510 at N = 3490), so the split does divide the work. At N = 13,589 the parts found
13617, 13618 and 13616; indepM3, unsplit, found 13618.

## How the points were chosen

Only K = q43 = 205,632,218,873,398,596,256 is open at m = 127 with the m126 tables: the preview scan
(`runs/m127/preview_m127.log`, 5,941 s) gives 376,463,530 candidates, 376,463,507 by the chain sum (0.977) and 22 by
the least-member bound (0.623), and q43 not ruled out. `proof/m126/place3.py` (model M_3 = N + 30 at new points, the
four m126 points at their real values) asks for the round-0 three-step lookups j = 32, 33 and 34 at N = 8,647, 8,792
and 13,589 (the lookup j = 31 at 8,565 is served by the point 8,570 with the same value). Model verdict: the chain sum
in round 1, 0.9324. All three real values are at most N + 29 ≤ N + 30, so the real chain is at most the model chain.
With the real values `verify_cycles3.rule_out` gives for q43: m = 126 ('sum', 0.588, 1 round) and m = 127 ('sum',
0.9324, 1 round).

## Reruns on the final tables

All four runs use `--extratable=two_rise_extra_m125.json --m3table=two_rise3_table_m127.json`:

* m ≤ 124: PASS, 243,096,031 candidates, 3,685 s (`runs/verify_cycles3_fast_final127_m1-124.log`).
* m = 125: PASS, 147,470,246 candidates, 2,205 s (`runs/verify_cycles3_fast_final127_m125.log`).
* m = 126: PASS, 235,629,259 candidates: 235,629,250 by the chain sum (0.912) and 9 by the least-member bound
  (0.293), 1 after lowering (q43, then 0.588); 3,554 s (`runs/verify_cycles3_fast_final127_m126.log`).
* m = 127: the record run above, 5,420 s.

So `python3 -I proof/verify_cycles3_fast.py 127 1 --extratable=two_rise_extra_m125.json --m3table=two_rise3_table_m127.json`
passes (about 4 hours on one core). In all: 1,002,659,066 candidates, 1,002,659,028 by the chain sum, 38 by the
least-member bound, 2 after lowering (q43 at m = 126 and 127). The tightest cases are sum/K 0.982 at m = 125 and a
bound of 0.377·2^71 at m = 127. The results table of the proof tab is taken from these four runs; the new points shift
the hardest rows by one m (for example the 0.982 moves from m = 124 to m = 125).

## m = 128

In the same model, q43 at m = 128 needs M_3 points near N = 13,719, 13,949 and 21,553. The last one would take
mr3_fast about 26 hours of CPU (by the N^3.2 timing) and indepM3 about 12, so this route stops being practical here.
Each further m needs one more point about δ ≈ 1.585 times larger, at about 4.4 times the cost. A faster M_3 engine
(for example one that uses the word-hash lookups of fastM.c, which handles M at N = 8.35 million in minutes) would be
the next step.
