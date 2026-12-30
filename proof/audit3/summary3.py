#!/usr/bin/env python3
"""Summary of proof/audit3/m3_crosscheck.json against the current two_rise3_table.json and mr_points.json.

usage: python3 summary3.py          prints agree / disagree / unchecked by N range, witness status and timings
"""
import json
import os

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.abspath(os.path.join(HERE, "..", ".."))
cc = json.load(open(os.path.join(HERE, "m3_crosscheck.json")))
table = {int(k): int(v) for k, v in json.load(open(os.path.join(ROOT, "two_rise3_table.json"))).items()}
pts = {int(k): int(v["M"]) for k, v in json.load(open(os.path.join(ROOT, "proof", "ideas", "mr_points.json")))["3"].items()}
ind = {int(k): r for k, r in cc.items() if r.get("indep") is not None}

ranges = [(1, 130), (131, 300), (301, 1000), (1001, 2200), (2201, 3172), (3172, 3500), (3501, 10**9)]
print(f"table: {len(table)} points, N = {min(table)}..{max(table)}; mr_points: {len(pts)}; indep results: {len(ind)}")
print("| N range | table points | agree | disagree | not yet checked | mr_points: agree / disagree / unchecked |")
print("|---|---|---|---|---|---|")
for lo, hi in ranges:
    if lo == 3172:
        lo = 3173
    tN = [n for n in table if lo <= n <= hi]
    pN = [n for n in pts if lo <= n <= hi]
    if not tN and not pN:
        continue
    ag = sum(1 for n in tN if n in ind and ind[n]["indep"] == table[n])
    dis = [n for n in tN if n in ind and ind[n]["indep"] != table[n]]
    un = [n for n in tN if n not in ind]
    pag = sum(1 for n in pN if n in ind and ind[n]["indep"] == pts[n])
    pdis = [n for n in pN if n in ind and ind[n]["indep"] != pts[n]]
    pun = [n for n in pN if n not in ind]
    print(f"| {lo}–{hi if hi < 10**9 else '∞'} | {len(tN)} | {ag} | {len(dis)} {dis[:5] if dis else ''} | "
          f"{len(un)} {un[:8] if un else ''} | {pag} / {len(pdis)} / {len(pun)} |")
bad = [n for n, r in ind.items() if not r.get("witness_ok")]
extra = sorted(n for n in ind if n not in table and n not in pts)
print(f"witnesses: {len(ind) - len(bad)} verified by iteration, bad: {bad}")
print(f"computed but not (yet) in the table: {len(extra)} points {extra[:60]}")
print(f"  their values: {[(n, ind[n]['indep']) for n in extra][:60]}")
err = [k for k, r in cc.items() if r.get("indep") is None]
print(f"engine errors: {err}")
for n in (300, 1000, 1500, 2196, 3172, 3490):
    near = min(ind, key=lambda m: abs(m - n))
    print(f"  time at N = {near}: {ind[near]['sec']:.2f} s")
# monotonicity of the union (table + extra indep values)
allv = dict(table)
allv.update({n: ind[n]["indep"] for n in extra})
ks = sorted(allv)
print("table + extra values nondecreasing:", all(allv[a] <= allv[b] for a, b in zip(ks, ks[1:])))
