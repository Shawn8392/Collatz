"""Run an M_3 engine on every point of the M_3 table and compare: value equal, witness valid (check_witness3)."""
import json, subprocess, sys, time, re
sys.path.insert(0, '/mnt/project-files/collatz/proof/audit3')
import check_witness3 as cw
eng, threads, table, log = sys.argv[1], sys.argv[2], sys.argv[3], sys.argv[4]
lo = int(sys.argv[5]) if len(sys.argv) > 5 else 0
hi = int(sys.argv[6]) if len(sys.argv) > 6 else 10**9
tab = {int(k): v for k, v in json.load(open(table)).items()}
pat = re.compile(r'M3 N=(\d+) M=(\d+) E=-?\d+ k0=(\d+) l0=(\d+) k1=(\d+) l1=(\d+) k2=(\d+) a=([0-9a-f]+) sec=([\d.]+)')
bad = 0; n = 0; tsum = 0.0
with open(log, 'a') as f:
    for N in sorted(tab):
        if not (lo <= N <= hi):
            continue
        M = tab[N]
        T0 = max(N, M - 3)
        out = subprocess.run([eng, '-j', threads, '-T', str(T0), '-s', '100', str(N)], capture_output=True, text=True)
        if out.returncode == 3:          # nothing above T0: rerun from T0 = N
            out = subprocess.run([eng, '-j', threads, '-T', str(N), '-s', '100', str(N)], capture_output=True, text=True)
        m = pat.search(out.stdout)
        if not m:
            f.write(f'N={N} ERROR rc={out.returncode} {out.stdout[:200]} {out.stderr[:300]}\n'); f.flush(); bad += 1; continue
        g = [int(x) for x in m.groups()[:7]]
        a = int(m.group(8), 16); sec = float(m.group(9)); tsum += sec
        ok_w = cw.check(N, g[1], (g[2], g[3], g[4], g[5], g[6], a))
        ok = (g[1] == M) and ok_w
        bad += not ok; n += 1
        f.write(f'N={N} table={M} engine={g[1]} witness={"ok" if ok_w else "BAD"} {"AGREE" if ok else "MISMATCH"} sec={sec}\n'); f.flush()
    f.write(f'DONE points={n} bad={bad} engine_sec={tsum:.1f}\n')
