# m = 125: the points added and the record run (agent m125-push, 2026-12-24)

## Result

**No Collatz cycle has 125 local minima** (with the tables below). The record run

```
python3 -I proof/verify_cycles3_fast.py 125 125 --extratable=two_rise_extra_m125.json --m3table=two_rise3_table_447.json --summary > runs/verify_cycles3_fast_m125.log
```

(started 14:23, ended 15:04 UTC) prints

```
M(N) table: 1390 grid points, N <= 8354550
M_3(N) table: 447 points, N = 70..3490
m = 125: Part 1 of the ceiling with QCUT = 10^31 (no m-cycle has K >= 10^31)
m = 125: K < 1.931e+27, 147470246 candidates: 147470234 by the chain sum (largest sum/K 0.974), 12 by the sharper least-member bound (largest bound/2^71 0.514); 1 after lowering the bound for n_0
PASS: every m in [125, 125] ruled out (147470246 candidates; 2453 s; 0 exact H**1024 fallbacks)
```

Summary: `runs/verify_cycles3_fast_summary_m125-125.json` (`not_ruled_out: []`). The one candidate settled "after lowering
the bound" is q43 = 205632218873398596256. Round 0 gives x0 = 80.2168, sum/K = 1.4805, and Lemma 9 gives |A| = 0 and
n_0 < 4.825·2^71. Round 1 then gives x0 = 73.2715 and sum/K = **0.6965**. verify_cycles3.rule_out on the frozen tables
returns the same: ('sum', 0.69653, 1 round).

The frozen table is `two_rise_extra_m125.json`. It has 69 points, N ≤ 8,354,550, sha256 77897132ae3c921a…, and it is a
copy of `two_rise_extra.json` as of 14:23. It is `two_rise_extra_m124.json` plus the 13 points below, and it is a
superset of `two_rise_extra_m110.json`. The table is nondecreasing.

The scan with the m124 tables (`runs/verify_cycles3_fast_m125_try1.log`, summary `..._summary_m125-125_try1.json`,
2564 s) left only q43 unresolved: 147470223 candidates by the chain sum (0.977) and 22 by the least-member bound (0.622).
Task 2 (other K) therefore had nothing to do.

## Why one point beyond the old table end was needed

Beyond the last table point the two-step term drops out, and the chain grows by δ per step instead of δ per two steps.
The sum is then about (the last value with a two-step term) × δ^(steps left). With every point capped at 7,795,643, the
round-1 chain stays at sum/K ≈ 1.10, even with an exact point at every lookup (model and needs3 `--m2max 7795643`).
The default needs3 what-if "works" only because its `--m2max` is 9·10^6, so it places points beyond 7.8M. A single
exact point at the round-1 lookup just above the old end, N = 8,354,550, lets the chain take two-step terms for one more
pair (lookups 8,318,695 and 8,354,550). That brings the sum from 1.10·K to 0.6965·K.

## How the points were chosen

I placed the points one at a time in chain order, each **exactly at a round-1 lookup** ⌈g_(j−2)⌉ of q43
(`/home/user/m125/place.py`, copies of it and its helpers in `runs/m125/`, log `runs/m125/place_q43.log`). Each point
was computed by add_points.py, and the chain was recomputed with the real value before the next point was placed.

The lookup indices were chosen with model values M = N + 32 (model.py). The model had sum/K 0.6966 with these 13
points, against 0.6936 with all 19 lookups covered. These lookups were left out:
* the even-index lookups j = 52, 54, 56: the one-step term from the odd partner is as good;
* the pair j = 58, 59 at about 5.2M: the existing point 5,309,786 is close above them;
* j = 60 at about 8.32M: the new 8,354,550 is 0.4 % above it.

Leaving these out saves about 180 core-minutes of indepM (the 8.14M and 5.1M/5.25M points). The round-0 lookups are not
needed, because round 0 already has |A| = 0 and adding points can only lower the chain and raise the targets.

## Points added (all certified by fastM, engine sha256 b9e35f28f22e79f7; cross-checked by indepM + witness check)

| j | N | M(N) | M − N | fastM (2 threads) | indepM (1 core) |
|---|---|---|---|---|---|
| 43 | 131776 | 131794 | 18 | 0.3 s | AGREE (2 s) |
| 44 | 204470 | 204484 | 14 | 0.9 s (E = 10) | AGREE (3 s) |
| 45 | 208869 | 208886 | 17 | 0.4 s | AGREE (3 s) |
| 46 | 324083 | 324102 | 19 | 0.9 s | AGREE (9 s) |
| 47 | 331057 | 331073 | 16 | 1.0 s | AGREE (9 s) |
| 48 | 513669 | 513686 | 17 | 1.8 s | AGREE (23 s) |
| 49 | 524721 | 524741 | 20 | 2.2 s | AGREE (22 s) |
| 50 | 814154 | 814171 | 17 | 4.1 s | AGREE (55 s) |
| 51 | 831672 | 831694 | 22 | 2.9 s | AGREE (54 s) |
| 53 | 1318180 | 1318203 | 23 | 8.4 s | AGREE (138 s) |
| 55 | 2089278 | 2089298 | 20 | 24.1 s | AGREE (381 s) |
| 57 | 3311437 | 3311458 | 21 | 58.6 s | AGREE (1332 s, shared CPU) |
| 61 | 8354550 | 8354572 | 22 | 331.8 s | PENDING (indepM started 14:23 UTC, about 95 min on one core) |

The fastM times are from `proof/fastM/points.json`, with one point per pass. The indepM lines are in
`runs/audit_points_m125_a.log` (8354550) and `runs/audit_points_m125_b.log` (the other twelve). Each line holds the
value, the witness check by `check_witness.py`, the time and AGREE. The workers were `/home/user/m125/worker.py`.

## m = 126 (q43; the m125 tables)

**needs3, no what-if** (`python3 -I proof/ideas/needs3.py 126 205632218873398596256`):
```
round 0: x0 = 80.2285, sum/K = 2.3465; M_3 needs [127]; M_2 needs [218329, 221996, 348192, 367030, 578060, 596898,
         946059, 992674, 1573351, 1649478, 2614359, 2690487, 4264319, 4347012, 6889848, 6972540]
K = 205632218873398596256, m = 126: none(E>=Lambda)
```

Lemma 9 fails already in round 0, for two reasons:
* t_1 = 73, so 1/(2^73 − 1) alone exceeds Λ ≈ 2^−73.26, and E/Λ = 1.20;
* t_125 = 0, so |A| = 1.

So m = 126 has to be won in round 0 (x0 = 80.23), or the targets must first be raised. Even then round 1 would start
from about 2/Λ (x0 ≥ 74.3), and the chain there is still at 1.10·K.

**What-if** (`--whatif2 22`):
* with the default `--m2max 9e6`: stuck at sum/K 1.099 after 8 passes;
* with `--m2max 8354550`: stuck, because E ≥ Λ in round 0 (sum/K 1.85);
* with `--m2max 2e7`: ruled out in pass 0, with 19 model points (round 0, sum/K 0.888).

So **m = 126 needs M points beyond 9 million.**

**Cheapest M-route found** (model.py, the same exact sequential placement, round 0, M = N + 32): 13 points.
* Ten are at the lookups j = 44..53, from 218,329 to 1,401,100.
* One is at about 2,220,707.
* Two are beyond the table: **≈ 9.33M and ≈ 14.79M**.
* Model sum/K is about 0.78.
* Cost: indepM about 115 + 290 core-minutes for the two big points (≈ 7 h in all), fastM about 7 + 17 min on 2 threads.
* Points at the exact positions must be placed in order, as here, because the big positions shift with the real values.

**Alternative (likely cheaper and it scales): extend M_3 at the three-step lookups beyond 3490.** In the model
(M_3 = N + 26, placed exactly):
* 6 M_3 points at about 5031, 5093, 5189, 7986, 8084 and 8236 rule out q43 at m = 126 (round 1, x0 = 74.48,
  sum/K 0.70);
* 9 points, up to about 13,066, also rule out m = 127 (sum/K 0.70).

Each further triple of points, one factor δ higher in N, buys about one more m. The cost: mr3_fast is about N^3.2, so
roughly 13 min at 5000, 1 h at 8200 and 4.5 h at 13,000 per point, plus the indepM3 cross-checks. This needs a new
M_3 table file (passed with `--m3table`), not an edit of `two_rise3_table*.json`.

Other K at m = 126 (the current tables, all candidates K < 10^22, verify_cycles3.rule_out): only q43 is not ruled out.
18 are ruled out by the least-member bound (largest 0.771·2^71), and the largest chain-sum ratio is 0.9965, which is
tight. Every K ≥ 10^22 is ruled out in round 0: the chain is monotone in x0, and for x0 ≤ 120 its sum at m = 126 is at most 9.1·10^20. A full m = 126 scan has not been run.
