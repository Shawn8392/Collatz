#!/usr/bin/env python3
"""audit: compare brute force (bf log: "N M row_1..row_N") with indepM -rows output and with the table.

Usage: python3 -I cmp_bf.py BF_LOG INDEPM_ROWS_OUT [TABLE_JSON]
"""
import json
import sys
from collections import defaultdict

bf = {}
with open(sys.argv[1]) as f:
    for line in f:
        w = line.split()
        if len(w) >= 3 and all(x.isdigit() for x in w):
            N = int(w[0])
            if len(w) == N + 2:
                bf[N] = (int(w[1]), [int(x) for x in w[2:]])
eng, engM = defaultdict(dict), {}
with open(sys.argv[2]) as f:
    for line in f:
        w = line.split()
        if w and w[0] == "ROW":
            eng[int(w[1])][int(w[2])] = int(w[3])
        elif w and w[0] == "M":
            engM[int(w[1])] = int(w[2])
tab = {}
if len(sys.argv) > 3:
    with open(sys.argv[3]) as f:
        tab = {int(k): v for k, v in json.load(f).items()}
bad = 0
for N in sorted(bf):
    M, rows = bf[N]
    rb = sum(rows[k - 1] != eng[N].get(k) for k in range(1, N + 1)) if N in eng else None
    mt = tab.get(N)
    ok = (N not in engM or engM[N] == M) and (rb in (None, 0)) and (mt is None or mt == M)
    bad += not ok
    print(f"N={N:2d} brute M={M:3d} engine={engM.get(N)} table={mt} per-climb rows differing={rb} "
          f"{'ok' if ok else 'MISMATCH'}")
print(f"{len(bf)} values of N compared: " + ("ALL AGREE" if bad == 0 else f"{bad} MISMATCHES"))
sys.exit(1 if bad else 0)
