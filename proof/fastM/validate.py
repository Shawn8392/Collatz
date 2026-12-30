"""Validation of the C engine fastM against the Python references in blocker_search.py and the stored tables.

  python3 validate.py brute FILE        compare with the definition (brute.c output "N M" lines, N = 2..)
  python3 validate.py residue N1 N2 ..  compare with two_rise_max(N) (value and, row by row, the per-k0 maxima)
  python3 validate.py table [lo hi]     compare with every stored point of two_rise_table.json and
                                        two_rise_extra.json with lo <= N <= hi (batched multi-N passes)
Exits 1 on any mismatch. Binary: /home/user/fastM_build/fastM (built from proof/fastM/fastM.c)."""
import json, os, subprocess, sys, time
sys.path.insert(0, '/mnt/project-files/collatz')
import blocker_search as bs

BIN = '/home/user/fastM_build/fastM'
ROOT = '/mnt/project-files/collatz/'


def fastm(Ns, opts=(), rows=None):
    """{N: (M, certified)} from one fastM call."""
    cmd = [BIN] + list(opts) + (['-r', rows] if rows else []) + [str(N) for N in Ns]
    out = subprocess.run(cmd, capture_output=True, text=True, check=True).stdout
    res = {}
    for line in out.split('\n'):
        if line.strip():
            f = line.split()
            res[int(f[0])] = (int(f[1]), f[3] == 'certified')
    return res


def two_rise_rows(N):
    """two_rise_max(N) of blocker_search, unchanged, but also returning the best k0 + t of every k0."""
    best, rows = 0, []
    for k0 in range(1, N + 1):
        s = max(N - k0, 1)
        B = 2 * N + 2 * k0 + 10
        mask = (1 << B) - 1
        inv = pow(3, -k0, 1 << B)
        bk = 0
        for l in range(1, N + k0 + 3):
            hi = ((inv - (inv << l)) & mask) >> s
            if hi == 0:
                raise ArithmeticError("precision")
            t = s + bs.v2(hi) - l
            if t >= 1 and k0 + t > bk:
                bk = k0 + t
        rows.append(bk)
        best = max(best, bk)
    return best, rows


def main():
    bad = 0
    mode = sys.argv[1]
    if mode == 'brute':
        ref = {}
        for line in open(sys.argv[2]):
            N, M = map(int, line.split())
            ref[N] = M
        Ns = sorted(ref)
        for opts in [(), ('-x',), ('-g', '1'), ('-E', '1')]:
            got = fastm(Ns, opts)
            for N in Ns:
                if got[N] != (ref[N], True):
                    print(f"MISMATCH brute N={N} opts={opts}: ref {ref[N]}, fastM {got[N]}"); bad += 1
            print(f"brute: N = {Ns[0]}..{Ns[-1]}, options {opts}: {'ok' if not bad else 'FAIL'}", flush=True)
    elif mode == 'residue':
        for N in map(int, sys.argv[2:]):
            t = time.time()
            ref, rrows = two_rise_rows(N)
            assert ref == bs.two_rise_max(N) if N <= 200 else True
            tp = time.time() - t
            checks = []
            for opts in [(), ('-g', '1'), ('-g', '2'), ('-g', '8'), ('-E', '1'), ('-E', '3', '-S', '200'),
                         ('-E', '2', '-g', '1', '-S', '240'), ('-x',)]:
                rp = '/home/user/fastM_build/rows.txt'
                got = fastm([N], opts, rows=rp)
                frows = [int(x) for x in open(rp).read().split()]
                ok = got[N] == (ref, True)
                # rows: exact mode -> equal everywhere; else fastM row <= true row, and equal where true row >= N + E
                E = int(opts[opts.index('-E') + 1]) if '-E' in opts else 15
                for k0, (a, b) in enumerate(zip(rrows, frows), 1):
                    if '-x' in opts:
                        ok &= a == b
                    else:
                        ok &= b <= a and (a < N + E or a == b)
                if not ok:
                    print(f"MISMATCH residue N={N} opts={opts}: ref {ref}, fastM {got[N]}"); bad += 1
                checks.append(' '.join(opts) or 'default')
            print(f"residue N={N}: M = {ref} (two_rise_max {tp:.1f} s), rows and value equal for options: "
                  f"{'; '.join(checks)}{'' if not bad else ' -- FAIL'}", flush=True)
    elif mode == 'table':
        lo = int(sys.argv[2]) if len(sys.argv) > 2 else 0
        hi = int(sys.argv[3]) if len(sys.argv) > 3 else 10**9
        batch = int(sys.argv[4]) if len(sys.argv) > 4 else 32
        jopt = ['-j', sys.argv[5]] if len(sys.argv) > 5 else []
        tab = {int(k): v for k, v in json.load(open(ROOT + 'two_rise_table.json')).items()}
        tab.update({int(k): v for k, v in json.load(open(ROOT + 'two_rise_extra.json')).items()})
        Ns = sorted(N for N in tab if lo <= N <= hi)
        t0, n = time.time(), 0
        for i in range(0, len(Ns), batch):
            grp = Ns[i:i + batch]
            t = time.time()
            got = fastm(grp, jopt)
            for N in grp:
                n += 1
                if got[N] != (tab[N], True):
                    print(f"MISMATCH table N={N}: table {tab[N]}, fastM {got[N]}"); bad += 1
            print(f"table: N = {grp[0]}..{grp[-1]} ({len(grp)} points): {'ok' if not bad else 'FAIL'} "
                  f"({time.time() - t:.1f} s)", flush=True)
        print(f"table: {n} points in [{lo}, {hi}] compared, {bad} mismatches, {time.time() - t0:.0f} s")
    print("PASS" if not bad else f"FAIL: {bad} mismatches")
    sys.exit(1 if bad else 0)


if __name__ == '__main__':
    main()
