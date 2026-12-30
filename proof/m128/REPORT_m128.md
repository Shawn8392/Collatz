# m = 128: a faster M_3 engine, three new points, and the record run

Result: no Collatz cycle has 128 or fewer local minima, given (B), (L), (CF) and the tables (C). Computer-assisted,
not refereed. Everything below is in `proof/m128/` (code) and `runs/m128/` (raw outputs).

## 1. What m = 128 needed

* Ceiling. Part 1 of Lemma 5 fails at m = 128 with Q = 10^31 (f(10^31) is about 1.44 · 10^31 > 10^31), so the
  checker takes Q = 10^32 (its rule: the least e >= 30 that works). Exact f(10^32) < 1.6 · 10^31 and
  f'(K) < 0.005 for K >= 10^32. The last convergent with q_n <= 10^32 has q_n = 7.27 · 10^31 and
  eta_min = 3.35 · 10^-33, so U(128) = 7.90 · 10^27 (U(127) = 4.85 · 10^27).
* Points. The placement model `proof/m126/place3.py 128 205632218873398596256 30 30000` (pessimistic M_3 = N + 30 at
  each new point) asks for M_3 points at N = 13,715, 13,946 and 21,552. It also lists 8,565, but a lookup there uses
  the existing point 8,570 with M_3 = 8,595 = 8,565 + 30, the same value. With e3 = 32 or 34 it asks for one more
  point (near 13,591), so the real values must stay at or below N + 30: they do (E = 24, 28 and 27).
  Re-running the model with the two real values at 13,715 and 13,946 still asks only for 21,552.
* With mr3_fast.c and indepM3.c, N = 21,552 would take about 26 and 14 hours of CPU. So we wrote a faster engine.

## 2. Two new engines

Both use Lemma 7' in one closed form. With u_K = 3^-K in Z_2, s = N - k0, K1 = k0 + k1, L1 = l0 + k1,
Q = L1 + l1 and t = l0 + l1,

    C = u_k0 - 2^l0 u_k0 + 2^L1 u_K1 - 2^Q u_K1,   z = zero run of C from bit s,

the configuration (k0, l0, k1, l1) is realised by an odd a < 2^s iff Q + 1 <= s or z >= Q + 1 - s, and then its
best total is k0 + k1 + k2 = N - t + z, at a = C mod 2^s. (For Q + 1 <= s this is Lemma 7'; for Q >= s the zero
bits of a above s must match those of C, which gives the second condition and the same total.) Bits [s, s + 32) of
C are V(k0,0) - V(k0,l0) + V(K1,l0) - V(K1,t) + e with e in {-2,-1,0,1}, where V(k,h) is the 32-bit window of u_k at
bit N - k - h. A total > T needs z >= T + 1 - N + t, so a 32-bit (or shorter) test on that sum is necessary.

* `fastM3.c` (engine A): l0 in the outer loop (threads take l0 = 1, 2, ...). For each l0, K1 runs upward and the
  value V(k0,0) - V(k0,l0) of k0 = K1 - 1 is added to a table (a bitmap of its low 22 bits, smeared over the four
  e, plus a hash), so every (l0, K1, t) costs one sliding-window lookup: about N^3/6 lookups in all, against
  N^3/3 table operations in indepM3. Hits are decided exactly (64-bit windows with a 64-bit guard, else the full
  W-bit value), and every record is re-simulated on multi-word integers.
* `fastM3B.c` (engine B): K1 in the outer loop. For each K1 the table holds the windows V(K1,t) over t, and every
  (k0, l0) is looked up, with t >= l0 + 1 checked on the hit. Every hit is decided from the full W-bit value of C,
  and forced cases and records are evaluated by stepping the map x -> x/2, (3x+1)/2. It shares no code with A.
* Ranges (both): windows reach 32 bits past s, and the rest is covered by forced cases: Q >= s + 32 needs a zero
  run of D = C + 2^Q u_K1 of at least 32 (found by the lookup with V(K1,t) = 0, then t = N - K1 + z(D)); L1 >= s + 33
  needs a zero run of A = u_k0 - 2^l0 u_k0 of at least 33, and l0 >= s + 33 one of u_k0 (then a is forced and
  evaluated); k0 = N leaves n = 2^N - 1.
* Small K1 (up to about 9) have periodic u_K1, so many windows cancel exactly; those hits go to the full value and
  are all rejected. They cost a few percent of the run.

Validation before use:

* Brute force (`proof/audit3/bf3.c`, every odd n < 2^32): both engines agree for every N from 8 to 32, with the
  weakest threshold T0 = N.
* All 454 points of the M_3 table (`runs/m128/validate_A.log`, `validate_B.log`): every value equal and every witness
  confirmed by `proof/audit3/check_witness3.py`. Engine time in all: 587 s (A) and 1,518 s (B) on 3 cores.
* A built-in self-test (A, 2,000 random configurations per run) checks the window identity and the realisation
  statement against simulation.
* The two engines' internal counts agree closely (for N = 5,398: 5,488,040 and 5,488,041 window hits passing the
  test, 11,500 unrealised in both, 4,074 forced-D checks in both).

Speed (3 threads): N = 13,589 in 261 s (A) and 629 s (B), against 11,116 s for indepM3 and 19,777 s of CPU for
mr3_fast. A at N = 21,552: 1,243 s, about 1.68 · 10^12 lookups.

## 3. The three points

| N | M_3 (A) | E | A time (3 threads) | M_3 (B) | B time (4 threads) | witness (k0, l0, k1, l1, k2) |
| --- | --- | --- | --- | --- | --- | --- |
| 13,715 | 13,739 | 24 | 294 s | 13,739 | 333 s | (2022, 1, 4897, 1, 6820) |
| 13,946 | 13,974 | 28 | 270 s | 13,974 | 348 s | (5175, 3, 8441, 2, 358) |
| 21,552 | 21,579 | 27 | 1,243 s | 21,579 | 1,345 s | (7642, 4, 8116, 1, 5821) |

The two engines give the same value and the same witness, a included, at all three points, and every witness is
confirmed by `check_witness3.py` (outputs `runs/m128/A_N.txt` and `B_N.txt`). The model needed at most N + 30 at
each point.
`finalize128.py` checks the outputs and writes `two_rise3_table_m128.json` and the live `two_rise3_table.json`
(457 points, N = 70..21,552, nondecreasing; SHA-256 70e86de6dffb9e1e...).

## 4. Record run

Command, for P = 0, 1, 2, 3 at once on 4 cores:

    python3 proof/m128/verify_part.py 128 P 4 --extratable=two_rise_extra_m125.json --m3table=two_rise3_table_m128.json

Logs `runs/m128/rec128_p0.log` to `rec128_p3.log`, summaries `runs/m128/verify_part_m128_Pof4.json`.
`verify_part.py` changes one line of `proof/verify_cycles3_fast.py` (the lattice loop: part P takes b = P mod 4) and
runs the rest unchanged. On m = 119 the four parts add up exactly to the single run (`runs/m128/parttest/`).

| part | candidates | by chain sum | by least member | after lowering | largest sum/K | largest bound/2^71 | time |
| --- | --- | --- | --- | --- | --- | --- | --- |
| 0 | 154,432,271 | 154,432,268 | 3 | 0 | 0.723 | 0.062 | 2,063 s |
| 1 | 154,432,271 | 154,432,268 | 3 | 0 | 0.892 | 0.094 | 2,074 s |
| 2 | 154,432,274 | 154,432,269 | 5 | 0 | 0.912 | 0.374 | 2,032 s |
| 3 | 154,432,278 | 154,432,273 | 5 | 1 | 0.932 | 0.377 | 2,057 s |
| all | 617,729,094 | 617,729,078 | 16 | 1 | 0.932 | 0.377 | 8,225 s |

PASS. With Q = 10^32, U(128) = 7.898 · 10^27, and every candidate K < U(128) is ruled out. The one candidate that
needs the lowered bound for n_0 is K = q_43 again: one round settles it by the chain sum at 0.932 · K (the "after
lowering" column counts it inside "by chain sum"). No exact H^1024 fallbacks. In all 8,225 s of CPU, 35 minutes
on 4 cores.

## 5. Reruns of every m up to 127 on the new tables

Every m <= 127 was run again on the m = 128 tables (`--extratable=two_rise_extra_m125.json
--m3table=two_rise3_table_m128.json`), in 15 jobs on 4 cores (`runs/m128/jobs.txt`, `job.sh`): the plain driver for
m <= 121 and `verify_part.py` for m = 122 to 127 (m = 124 and 125 in two parts, m = 126 and 127 in four). Logs
`runs/m128/final128_*.log`, summaries `runs/m128/verify_part_m*.json`. All PASS, in 54 minutes.

| m | candidates | by chain sum | by least member | after lowering | largest sum/K | largest bound/2^71 | CPU |
| --- | --- | --- | --- | --- | --- | --- | --- |
| 1 to 121 | 58,216,147 | 58,216,145 | 2 | 0 | 0.655 (m = 119) | 0.047 (m = 121) | 696 s |
| 122 | 34,837,975 | 34,837,974 | 1 | 0 | 0.441 | 0.079 | 470 s |
| 123 | 57,752,518 | 57,752,517 | 1 | 0 | 0.698 | 0.110 | 718 s |
| 124 | 92,289,391 | 92,289,389 | 2 | 0 | 0.947 | 0.141 | 1,234 s |
| 125 | 147,470,246 | 147,470,243 | 3 | 0 | 0.877 | 0.173 | 1,846 s |
| 126 | 235,629,259 | 235,629,254 | 5 | 0 | 0.982 | 0.209 | 2,947 s |
| 127 | 376,463,530 | 376,463,521 | 9 | 1 | 0.912 | 0.293 | 4,631 s |
| 128 (Section 4) | 617,729,094 | 617,729,078 | 16 | 1 | 0.932 | 0.377 | 8,225 s |

In all, for m <= 128: 1,620,388,160 candidates, 1,620,388,121 ruled out by the chain sum and 39 by the least member;
2 need one lowering of the bound for n_0 (K = q_43 at m = 127, 0.588 K, and at m = 128, 0.932 K). The tightest cases
are 0.982 K (chain sum, m = 126) and 0.377 2^71 (least member, m = 128). CPU 20,767 s, so the single command
`python3 proof/verify_cycles3_fast.py 128 1 --extratable=two_rise_extra_m125.json --m3table=two_rise3_table_m128.json`
takes about 6 hours on one core. `proof/m128/gen_table128.py runs/m128/final128_m1-121.log` prints the results table
of the proof tab.

Checks against the m = 127 tables (`runs/verify_cycles3_fast_final127_*.log`, `runs/verify_cycles3_fast_m127.log`):

* Every m has the same number of candidates (the candidates depend only on m, not on the tables): 1,002,659,066
  for m <= 127 in both.
* Every candidate's chain sum can only go down when points are added (a lookup uses the first point >= ceil(g), and
  M_3 is nondecreasing), and that is what the logs show: 6 candidates at m = 127, 4 at m = 126, and so on, move from
  the least-member test to the chain sum. That is why a column maximum can go up: the tightest chain sum at m = 126
  is now 0.982 K (it was 0.912 K) because a candidate that the least-member test settled before is now settled by
  the chain sum.
* K = q_43 (`proof/m128/q43check.py`, exact `rule_out`): m = 126 is now settled in round 0 (0.680 K; it needed a
  lowering before), m = 127 needs one lowering and then gives 0.588 K (it was 0.932 K), m = 128 gives 0.932 K.
* For every m from 92 to 127, the new row has the same least-member count, the same largest sum/K and the same
  largest bound as the old row of m - 1 (m = 128 has 16 least-member candidates against 15 at m = 127 before; its
  maxima are the same). The three new points are about delta times the three points placed for m = 127
  (13,715/8,647, 13,946/8,792 and 21,552/13,589 are all about 1.586), so the chain at m on the new tables follows the
  chain at m - 1 on the old ones.

## 6. Next

* m = 129: K = q_43 will again need a "far" point, about delta times 21,552, near N = 34,200. Engine A's cost grows
  like N^3: about 4 times 21 minutes on 3 cores, so it is feasible.
* The candidate count grows by about 1.6 per m, and the split checker (`verify_part.py`) uses all cores.
