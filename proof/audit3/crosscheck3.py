#!/usr/bin/env python3
"""Cross-check of the M_3 table by the independent engine (agent m3-check).

For every N in two_rise3_table.json (polled; it grows) and in proof/ideas/mr_points.json, smallest N first, run
/home/user/audit3_build/indepM3 N (one process per N, at most --workers at a time), verify its witness by direct
iteration (check_witness3.py), and write proof/audit3/m3_crosscheck.json atomically:
  {N: {"table": v, "mr_points": v', "indep": v2, "agree": v == v2, "witness_ok": bool,
       "witness": [k0, l0, k1, l1, k2, a_hex], "sec": t}}
Log: runs/audit3_m3.log.  Resumable (already checked N are kept).

usage: crosscheck3.py [--workers 2] [--minutes M] [--idle I] [--nmax X]
  stops starting new jobs after M minutes, or once nothing is left and the table has not grown for I minutes.
"""
import argparse
import json
import os
import re
import subprocess
import sys
import time

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.abspath(os.path.join(HERE, "..", ".."))
TABLE = os.path.join(ROOT, "two_rise3_table.json")
POINTS = os.path.join(ROOT, "proof", "ideas", "mr_points.json")
OUT = os.path.join(HERE, "m3_crosscheck.json")
LOG = os.path.join(ROOT, "runs", "audit3_m3.log")
BIN = "/home/user/audit3_build/indepM3"
WORKERS_FILE = "/home/user/audit3_build/workers"     # optional: current number of parallel jobs (0..2)
sys.path.insert(0, HERE)
from check_witness3 import check  # noqa: E402

LINE = re.compile(r"M3 N=(\d+) M=(\d+) E=-?\d+ k0=(\d+) l0=(\d+) k1=(\d+) l1=(\d+) k2=(\d+) a=([0-9a-f]+) sec=([\d.]+)")


def log(msg):
    s = time.strftime("[%H:%M:%S] ") + msg
    with open(LOG, "a") as f:
        f.write(s + "\n")
    print(s, flush=True)


def load(path, default):
    for _ in range(5):
        try:
            with open(path) as f:
                return json.load(f)
        except FileNotFoundError:
            return default
        except (json.JSONDecodeError, OSError):
            time.sleep(2)
    return default


def write_atomic(path, obj):
    tmp = path + ".tmp"
    with open(tmp, "w") as f:
        json.dump(obj, f, indent=1, sort_keys=False)
        f.flush()
        os.fsync(f.fileno())
    os.replace(tmp, path)


def refresh(results, table, pts):
    out = {}
    for k in sorted(results, key=int):
        r = dict(results[k])
        tv = table.get(k)
        pv = pts.get(k, {}).get("M") if isinstance(pts.get(k), dict) else None
        r["table"] = int(tv) if tv is not None else None
        r["mr_points"] = int(pv) if pv is not None else None
        r["agree"] = (r["table"] == r["indep"]) if r["table"] is not None else None
        r["agree_mr_points"] = (r["mr_points"] == r["indep"]) if r["mr_points"] is not None else None
        out[k] = r
    return out


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--workers", type=int, default=2)
    ap.add_argument("--minutes", type=float, default=120)
    ap.add_argument("--idle", type=float, default=15)
    ap.add_argument("--nmax", type=int, default=10**9)
    ap.add_argument("--predict-hi", type=int, default=0,
                    help="after the table's N, also run the 1.01-grid points ceil(70*1.01^i) <= this bound "
                         "(the N the table agent's m3_grid.py would add), so they are checked when they appear")
    args = ap.parse_args()
    t_start = time.time()
    deadline = t_start + 60 * args.minutes
    results = load(OUT, {})
    for k in list(results):
        if "indep" not in results[k]:
            del results[k]
    log(f"crosscheck3 start: {len(results)} already checked; workers {args.workers}; bin {BIN}")
    running = {}
    pred, i = [], 0
    while args.predict_hi:
        n = -int(-70 * 1.01 ** i // 1)             # the same expression as proof/ideas/m3_grid.py
        if n > args.predict_hi:
            break
        if n > 2200:
            pred.append(n)
        i += 1
    last_growth, last_count = time.time(), -1
    last_load, table, pts = 0.0, {}, {}
    while True:
        if time.time() - last_load > 30 or not table:
            table = load(TABLE, {})
            pts = load(POINTS, {}).get("3", {})
            last_load = time.time()
        want = sorted({int(k) for k in table} | {int(k) for k in pts})
        want = [n for n in want if n <= args.nmax]
        if len(want) != last_count:
            last_count, last_growth = len(want), time.time()
        todo = [n for n in want if str(n) not in results and n not in running]
        todo += [n for n in pred if n not in set(want) and str(n) not in results and n not in running]
        try:                                   # the worker count may be changed while running
            with open(WORKERS_FILE) as f:
                args.workers = max(0, min(2, int(f.read().strip())))
        except (OSError, ValueError):
            pass
        while len(running) < args.workers and todo and time.time() < deadline:
            n = todo.pop(0)
            p = subprocess.Popen([BIN, str(n)], stdout=subprocess.PIPE, stderr=subprocess.PIPE, text=True)
            running[n] = (p, time.time())
        done = [n for n, (p, _) in running.items() if p.poll() is not None]
        for n in done:
            p, t0 = running.pop(n)
            so, se = p.communicate()
            m = LINE.search(so)
            if p.returncode != 0 or not m or int(m.group(1)) != n:
                log(f"N={n}: ENGINE ERROR rc={p.returncode} stderr={se.strip()[:300]}")
                results[str(n)] = {"indep": None, "error": (se.strip() or so.strip())[:500], "witness_ok": False}
            else:
                M = int(m.group(2))
                k0, l0, k1, l1, k2 = (int(m.group(i)) for i in range(3, 8))
                a_hex = m.group(8)
                ok = check(n, M, (k0, l0, k1, l1, k2, int(a_hex, 16)))
                results[str(n)] = {"indep": M, "witness_ok": ok, "witness": [k0, l0, k1, l1, k2, a_hex],
                                   "sec": float(m.group(9)), "stats": so.strip().split(" sec=")[1][:400]}
                tv = table.get(str(n))
                pv = pts.get(str(n), {}).get("M")
                flag = "agree" if (tv is None or int(tv) == M) and (pv is None or int(pv) == M) else "DISAGREE"
                if tv is None and pv is None:
                    flag = "no table value yet"
                log(f"N={n}: indep {M} (N+{M - n}) table {tv} mr_points {pv} -> {flag}; witness "
                    f"{'ok' if ok else 'BAD'}; {float(m.group(9)):.2f} s")
            write_atomic(OUT, refresh(results, table, pts))
        if not running:
            idle_long = time.time() - last_growth > 60 * args.idle
            if time.time() >= deadline or (not todo and idle_long):
                break
        if running or (todo and time.time() < deadline and args.workers > 0):
            time.sleep(0.05)
        else:
            time.sleep(20.0)
    table = load(TABLE, {})
    pts = load(POINTS, {}).get("3", {})
    final = refresh(results, table, pts)
    write_atomic(OUT, final)
    want = sorted({int(k) for k in table} | {int(k) for k in pts})
    unchecked = [n for n in want if str(n) not in final or final[str(n)].get("indep") is None]
    dis = [k for k, r in final.items() if r.get("agree") is False or r.get("agree_mr_points") is False]
    bad = [k for k, r in final.items() if r.get("indep") is not None and not r.get("witness_ok")]
    log(f"crosscheck3 end: checked {len(final)}; disagree {dis}; bad witness {bad}; unchecked {len(unchecked)}"
        f" {unchecked[:20]}{'...' if len(unchecked) > 20 else ''}; elapsed {time.time() - t_start:.0f} s")


if __name__ == "__main__":
    main()
