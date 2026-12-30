# m = 129: four new M_3 points and the record run

Result: no Collatz cycle has 129 or fewer local minima, given (B), (L), (CF) and the tables (C). Computer-assisted,
not refereed. Code in `proof/m129/` (and the engines in `proof/m128/`), raw outputs in `runs/m129/`.

## 1. What m = 129 needed

* Ceiling. Q = 10^32 still works: by the checker's bounds f(10^32) < 2.48 · 10^31 and f'(K) < 0.0066 for
  K >= 10^32, so U(129) = 1.252 · 10^28 (U(128) = 7.90 · 10^27). Q = 10^32 works up to m = 132.
* Points. The placement model `proof/m126/place3.py 129 205632218873398596256 30 40000` (pessimistic M_3 = N + 30 at
  each new point) asked for points near N = 21,553, 21,748, 22,117 and 34,175 (and 8,565, which the existing point
  8,570 with M_3 = 8,595 = 8,565 + 30 covers). We computed the three nearer points first; with their real values
  the model moved the far point to N = 34,172 and needed nothing else, if M_3(34,172) <= 34,202. It is 34,200.
  With all four real values the model gives 'sum' with nothing to add, at 0.9323 · K.
* As at m = 128, the new points are about 1.586 (close to delta) times points placed before: 21,553/13,589,
  21,748/13,715, 22,117/13,946 and 34,172/21,552 are all 1.586. (21,553 lands just above the existing 21,552, so
  that point does not cover it.)

## 2. The four points

Engine A is `proof/m128/fastM3.c` and engine B is `proof/m128/fastM3B.c`, unchanged (validated against brute force
for N = 8..32 and against all 454 earlier table points; see `proof/m128/REPORT_m128.md`).

| N | M_3 (A) | E | A time (4 threads) | M_3 (B) | B time (4 threads) | witness (k0, l0, k1, l1, k2) |
| --- | --- | --- | --- | --- | --- | --- |
| 21,553 | 21,579 | 26 | 1,024 s | 21,579 | 1,561 s | (7642, 4, 8116, 1, 5821) |
| 21,748 | 21,777 | 29 | 856 s | 21,777 | 1,593 s | A: (19448, 2, 1662, 1, 667); B: (19447, 1, 1663, 1, 667) |
| 22,117 | 22,143 | 26 | 745 s | 22,143 | 1,669 s | (4332, 7, 4385, 3, 13426) |
| 34,172 | 34,200 | 28 | 2,840 s | 34,200 | 8,446 s | (2170, 1, 11036, 2, 20994) |

E = M_3 - N. The two engines give the same value at all four points, and every witness passes
`proof/audit3/check_witness3.py`. At 21,553, 22,117 and 34,172 the witnesses are identical, including the odd
starting value a. At 21,748 both engines found the same a, but split its climbs in two ways with the same total
21,777; both splits check. Engine B took 1.5 to 3.0 times as long as A (1.5 times at 21,553, 3.0 at 34,172), so its
cost grows faster than A's. Scripts: `proof/m129/runA.sh` and `proof/m129/runB_now.sh` (outputs
`runs/m129/A_N.txt`, `B_N.txt` and their `.time` files).

`proof/m129/finalize129.py --write 21553 21748 22117 34172` checks both engines' values and witnesses and writes
`two_rise3_table_m129.json` (461 points, N = 70..34,172), the live `two_rise3_table.json` and
`runs/m129_m3_points.json`. The record run below used the table written earlier from engine A's values alone
(`--interim`); the final table is byte-identical to it (sha256 43cdabb108c4fa42...).

## 3. Record run

Command, for P = 0, ..., 7, four at a time on 4 cores (`runs/m129/recjob.sh`):

    python3 proof/m129/verify_part.py 129 P 8 --extratable=two_rise_extra_m125.json --m3table=two_rise3_table_m129.json

`proof/m129/verify_part.py` is `proof/m128/verify_part.py` writing its summaries to `runs/m129/`. Logs
`runs/m129/rec129_p0of8.log` to `rec129_p7of8.log`, summaries `runs/m129/verify_part_m129_Pof8.json`.

| part | candidates | by chain sum | by least member | after lowering | largest sum/K | largest bound/2^71 | time |
| --- | --- | --- | --- | --- | --- | --- | --- |
| 0 | 123,353,332 | 123,353,331 | 1 | 0 | 0.723 | 0.018 | 2,242 s |
| 1 | 123,353,332 | 123,353,330 | 2 | 0 | 0.807 | 0.094 | 2,218 s |
| 2 | 123,353,336 | 123,353,334 | 2 | 0 | 0.912 | 0.374 | 2,192 s |
| 3 | 123,353,341 | 123,353,338 | 3 | 0 | 0.608 | 0.267 | 2,217 s |
| 4 | 123,353,337 | 123,353,335 | 2 | 0 | 0.666 | 0.062 | 1,920 s |
| 5 | 123,353,337 | 123,353,336 | 1 | 0 | 0.892 | 0.042 | 1,902 s |
| 6 | 123,353,340 | 123,353,337 | 3 | 0 | 0.823 | 0.105 | 1,974 s |
| 7 | 123,353,339 | 123,353,337 | 2 | 1 | 0.932 | 0.377 | 1,933 s |
| all | 986,826,694 | 986,826,678 | 16 | 1 | 0.932 | 0.377 | 16,597 s |

PASS. With Q = 10^32, U(129) = 1.252 · 10^28, and every candidate K < U(129) is ruled out. The one candidate that
needs the lowered bound for n_0 is K = q_43: one round settles it by the chain sum at 0.9323 · K (m = 128: 0.9324 · K
on its tables). The largest least-member bound is 0.3768 · 2^71 (m = 128: 0.3767). No exact H^1024 fallbacks.
16,597 s of CPU, 69 minutes on 4 cores. Eight parts cost more CPU than four would: each part recomputes the chain
sums of its own X0 values (about 17,700 per part, whatever the number of parts).

With the rows for m <= 128 from the m = 128 tables (`proof/m128/REPORT_m128.md`, Section 5), m <= 129 has
2,607,214,854 candidates: 2,607,214,799 ruled out by the chain sum and 55 by the least member, 3 of them after one
lowering (K = q_43 at m = 127, 128 and 129). The tightest cases are 0.982 K (chain sum, m = 126) and 0.377 2^71
(least member, m = 129). The m = 129 table only adds points above every point of the m = 128 table, and a lookup
uses the first point >= ceil(g) with M_3 nondecreasing, so every chain sum for m <= 128 can only go down on it: those
rows were not run again (`proof/m129/gen_table129.py runs/m128/final128_m1-121.log` builds the table from both sets).

## 4. Next

* m = 130: K = q_43 will need a far point near delta times 34,172, about N = 54,200, and three points near
  N = 34,200 to 35,100. Engine A's cost grows like N^3: about 4 times 47 minutes, so about 3 hours on 4 cores for
  the far point, and engine B about 3 times that or more. The record run will cost about 1.6 times this one
  (about 7 hours of CPU). With both engines on all four points, m = 130 needs roughly a day on 4 cores, and each
  further m about 4 times more. From m = 133 on, the ceiling needs Q = 10^33.
