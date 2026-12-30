#!/usr/bin/env python3
"""audit: compare `indepM` output lines "M N value ..." with the M(N) tables.

Usage: python3 -I cmp_table.py INDEPM_OUT [TABLE_JSON ...]
(default tables: two_rise_table.json, two_rise_extra.json, two_rise_extra_m110.json)
"""
import json
import sys

files = sys.argv[2:] or ["/mnt/project-files/collatz/two_rise_table.json",
                         "/mnt/project-files/collatz/two_rise_extra.json",
                         "/mnt/project-files/collatz/two_rise_extra_m110.json"]
tab = {}
for p in files:
    with open(p) as f:
        for k, v in json.load(f).items():
            N = int(k)
            if N in tab and tab[N] != v:
                print(f"CONFLICT between tables at N={N}: {tab[N]} vs {v}")
            tab[N] = v
eng = {}
with open(sys.argv[1]) as f:
    for line in f:
        w = line.split()
        if w and w[0] == "M":
            eng[int(w[1])] = (int(w[2]), line.strip())
agree = differ = missing = 0
for N in sorted(eng):
    if N not in tab:
        missing += 1
        continue
    if eng[N][0] == tab[N]:
        agree += 1
    else:
        differ += 1
        print(f"DIFFER N={N}: table {tab[N]}, indepM {eng[N][0]}   [{eng[N][1]}]")
print(f"{len(eng)} values from indepM: {agree} agree with the tables, {differ} differ, {missing} not in the tables")
big = [N for N in sorted(eng) if N > 131072]
for N in big:
    print(f"  N={N}: indepM {eng[N][0]}  table {tab.get(N)}  M-N={eng[N][0]-N}")
sys.exit(1 if differ else 0)
