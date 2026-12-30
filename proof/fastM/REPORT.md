# fastM: exact M(N) engine, validation, and the points beyond 797,738

## Engine
`proof/fastM/fastM.c` (sha256 prefix b9e35f28f22e79f7) computes exactly what `blocker_search.two_rise_max(N)` computes,
M(N) = max over odd n < 2^N of k(n) + k(next local minimum), via the residue method (Lemma 7): for k0 = 1..N,
s = max(N-k0, 1), u = 3^(-k0) as a 2-adic integer, r_l = u(1 - 2^l); j(k0,l) is the lowest 1-bit of r_l at or above s,
t = j - l, and M(N) = max(k0 + t). u is kept mod 2^P in 64-bit limbs (updated by u <- 3u going down in k0). For each
(N, k0) the l are split into (A) l > s (only l = ju matters, exact), (B) s < S0 (all l exactly), (C) s >= S0, l <= LS
(a 64-bit window test, survivors exact), (D) s >= S0, LS < l <= s (hash lookup of aligned limbs, hits checked and
evaluated exactly). Everything not evaluated exactly has k0 + t <= N + E - 1, so if the best exact value is >= N + E it
is M(N) ("certified"); otherwise rerun with a smaller E (E = 1 always certifies). Usage: `fastM -j threads N1 N2 ...`
prints "N M excess certified". Cost ~ N^2 (about 44 s at N = 2.8M with 2 threads).
`proof/audit/indepM.c` is an independent engine that also writes a witness (checked by `check_witness.py`).

## Validation of fastM (supplied logs)
`runs/fastM_validate_table.log`, `runs/fastM_validate_residue.log`, `runs/fastM_validate_residue2.log`,
`runs/fastM_validate_extra9.log`: 0 mismatches against all 1330 earlier table points and against `two_rise_max`
(rows and values, for several option sets incl. exact mode `-x`) up to N = 4000. (I did not re-run these; I read the
logs' tails only.)

## Extra points beyond 797,738 (all in `two_rise_extra.json`)
fastM time = wall time of the pass that computed the point (several points shared a pass; threads as stated). indepM
is the independent engine plus witness check (`runs/audit_points*.log`, new points in `runs/audit_points_push.log`).

| N | M(N) | M - N | fastM time | indepM cross-check |
|---|---|---|---|---|
| 1122799 | 1122816 | 17 | 8.5 s (2 thr, 2 pt/pass) | AGREE (98 s, 1 core) |
| 1128983 | 1128999 | 16 | 8.5 s (2 thr, 2 pt/pass) | AGREE (98 s, 1 core) |
| 1257043 | 1257062 | 19 | 12.0 s (2 thr, 2 pt/pass) | AGREE (120 s, 1 core) |
| 1264391 | 1264409 | 18 | 12.0 s (2 thr, 2 pt/pass) | value AGREE, witness re-checked by hand OK (driver run from wrong folder; 135 s) |
| 1779602 | 1779620 | 18 | 26.5 s (2 thr, 2 pt/pass) | value AGREE, witness re-checked by hand OK (driver run from wrong folder; 263 s) |
| 1787366 | 1787385 | 19 | 26.5 s (2 thr, 2 pt/pass) | value AGREE, witness re-checked by hand OK (driver run from wrong folder; 255 s) |
| 1787367 | 1787389 | 22 | 18.1 s (2 thr, 1 pt/pass) | value AGREE, witness re-checked by hand OK (driver run from wrong folder; 256 s) |
| 1999090 | 1999111 | 21 | 17.2 s (2 thr, 1 pt/pass) | value AGREE, witness re-checked by hand OK (driver run from wrong folder; 323 s) |
| 2831830 | 2831852 | 22 | 43.8 s (2 thr, 1 pt/pass) | value AGREE, witness re-checked by hand OK (driver run from wrong folder; 656 s) |
| 2958806 | 2958824 | 18 | 29 s (2 thr, 1 pt/pass) | AGREE (661 s, 1 core) |
| 3069561 | 3069583 | 22 | 51 s (2 thr, 3 pt/pass) | AGREE (688 s, 1 core) |
| 3161779 | 3161799 | 20 | 51 s (2 thr, 3 pt/pass) | AGREE (772 s, 1 core) |
| 3660546 | 3660567 | 21 | 51 s (2 thr, 3 pt/pass) | AGREE (1001 s, 1 core) |
| 3961928 | 3961956 | 28 | 89 s (2 thr, 3 pt/pass) | AGREE (1257 s, 1 core) |
| 4488355 | 4488374 | 19 | 89 s (2 thr, 3 pt/pass) | AGREE (1621 s, 1 core) |
| 4563719 | 4563738 | 19 | 89 s (2 thr, 3 pt/pass) | AGREE (1537 s, 1 core) |
| 4563720 | 4563738 | 18 | 104 s (2 thr, 2 pt/pass) | AGREE (1634 s, 1 core) |
| 5309786 | 5309809 | 23 | 104 s (2 thr, 2 pt/pass) | AGREE (2106 s, 1 core) |
| 6279520 | 6279540 | 20 | 437 s (1 thr, 2 pt/pass) | AGREE (3105 s, 1 core) |
| 7233327 | 7233348 | 21 | 437 s (1 thr, 2 pt/pass) | AGREE (4301 s, 1 core) |
| 7795643 | 7795663 | 20 | 391 s (1 thr, 1 pt/pass) | AGREE (4822 s, 1 core) |

Points marked "NOT YET CROSS-CHECKED" had no indepM result when this file was last generated (indepM needs ~25 min at
4.5M and ~1 h at 7M on one core); check `runs/audit_points_push.log`, and re-run
`cd /home/user/audit_build/src && python3 -I audit_points.py --log /mnt/project-files/collatz/runs/audit_points_push.log --min 2831831`.

## verify_cycles results (q43 = 205632218873398596256 is the hardest K)
| m | result | log |
|---|---|---|
| 114 | PASS, 816695 candidates, 499 s (table 1348 grid points, N <= 5,309,786) | `runs/verify_cycles_m114_extra_push.log` |
| 115 | PASS, 1305931 candidates, 616 s (table 1351 grid points, N <= 7,795,643) | `runs/verify_cycles_m115_extra_push.log` |
| 116 | not run: the chain for q43 needs M(8,415,823) (> the 8,000,000 cap), then ~11.5M, 18M, ... | `runs/push_auto_q43_b.log` |

Point computations: `runs/push_auto_q43.log` (m = 114, 115, 116, 2 threads, 8-point cap), `runs/push_auto_q43_b.log`
(m = 115, 116, 1 thread). Commands: `python3 proof/fastM/auto_points.py 205632218873398596256 114 115 116 --threads=2 --max-N=8000000 --max-points=8`;
`python3 proof/verify_cycles.py 114 114 --extra` (and 115). Only m = 114 and 115 were verified in full by verify_cycles
(it checks all K for that m, not only q43); the earlier m <= 113 results are from earlier runs.
