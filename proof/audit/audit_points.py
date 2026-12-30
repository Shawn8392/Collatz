#!/usr/bin/env python3
"""audit: cross-check M(N) table points with the independent engine indepM (and its witness checker).

For every N in the given JSON files (default: two_rise_extra.json) that is not already in the log of
verified points, runs `indepM -w WITDIR N`, checks the witness with check_witness.py, and compares the
value with the table.  Appends one line per point to the log (default runs/audit_points.log).

Usage: python3 -I audit_points.py [--json PATH ...] [--log PATH] [--bin PATH] [--all] [--min N] [--max N]
  --all        re-run points already in the log
  --min/--max  restrict to table points in [min, max]
Run with nohup for big N (about 50 s at N = 8e5, growing like N^2; e.g. about 12 min at N = 3e6).
"""
import json
import os
import subprocess
import sys
import time

HERE = os.path.dirname(os.path.abspath(__file__))


def arg(name, default):
    if name in sys.argv:
        i = sys.argv.index(name)
        vals = []
        for v in sys.argv[i + 1:]:
            if v.startswith("--"):
                break
            vals.append(v)
        return vals
    return default


jsons = arg("--json", ["/mnt/project-files/collatz/two_rise_extra.json"])
log = arg("--log", ["/mnt/project-files/collatz/runs/audit_points.log"])[0]
binp = arg("--bin", ["/home/user/audit_build/indepM"])[0]
witdir = arg("--wit", ["/home/user/audit_build/wit"])[0]
nmin = int(arg("--min", ["0"])[0])
nmax = int(arg("--max", [str(10**9)])[0])
os.makedirs(witdir, exist_ok=True)

tab = {}
for p in jsons:
    with open(p) as f:
        for k, v in json.load(f).items():
            tab[int(k)] = int(v)
done = set()
if os.path.exists(log) and "--all" not in sys.argv:
    with open(log) as f:
        for line in f:
            w = line.split()
            if len(w) > 2 and w[0] == "POINT" and w[-1] == "AGREE":
                done.add(int(w[1]))
todo = sorted(N for N in tab if N not in done and nmin <= N <= nmax)
print(f"{len(tab)} table points, {len(todo)} to check: {todo}", flush=True)
bad = 0
for N in todo:
    t0 = time.time()
    out = subprocess.run([binp, "-w", witdir, str(N)], capture_output=True, text=True)
    line = [l for l in out.stdout.splitlines() if l.startswith("M ")]
    if out.returncode != 0 or not line:
        msg = f"POINT {N} table {tab[N]} indepM FAILED rc={out.returncode} {out.stderr.strip()} ERROR"
        bad += 1
    else:
        val = int(line[0].split()[2])
        wc = subprocess.run([sys.executable, "-I", os.path.join(HERE, "check_witness.py"),
                             os.path.join(witdir, f"witness_{N}.txt")], capture_output=True, text=True)
        wok = wc.returncode == 0
        status = "AGREE" if (val == tab[N] and wok) else "DISAGREE"
        bad += status != "AGREE"
        msg = (f"POINT {N} table {tab[N]} indepM {val} witness {'ok' if wok else 'FAILED'} "
               f"({time.time() - t0:.0f} s; {line[0]}) {time.strftime('%H:%M:%S')} {status}")
    print(msg, flush=True)
    with open(log, "a") as f:
        f.write(msg + "\n")
print("all checked points agree" if bad == 0 else f"{bad} PROBLEMS")
sys.exit(1 if bad else 0)
