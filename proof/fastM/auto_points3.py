"""Add M(N) points where the chain for (m, K) asks for them, compute them with fastM, merge them into
two_rise_extra.json, and repeat until every (m, K) is ruled out (or a cap is reached).
auto_points3: the same as auto_points.py, but the chain is that of verify_cycles3 with the three-step term
(M_3 table two_rise3_table.json, re-read in every iteration), so the needs follow the new chain.

Usage: python3 auto_points3.py K m1 [m2 ...] [--max-points P] [--max-N X] [--threads T] [--dry] [--gaps[=slack]]
  --gaps: the needs also include two-step lookups N > 131072 inside the table range with no table point in
          [N, N (1 + slack)] (default slack 0.002), so that points can fill the gaps the new chain falls into.

For each unresolved m: run the refinement of verify_cycles.rule_out (as need_points_sharp.py does) on the
current table (grid + extra points) and take the chain values beyond the table at which a two-step lookup
would be used (the last Lemma 9 round). The smallest such value of each unresolved m is computed (all in one
fastM pass), merged, and the loop repeats. Values go to two_rise_extra.json (atomic write, re-read check,
must stay a superset of two_rise_extra_m110.json) and to proof/fastM/points.json (with timings)."""
import hashlib, json, os, subprocess, sys, time
from fractions import Fraction as Fr

ROOT = '/mnt/project-files/collatz/'
EXTRA = ROOT + 'two_rise_extra.json'
FROZEN = ROOT + 'two_rise_extra_m110.json'
POINTS = ROOT + 'proof/fastM/points.json'
BIN = '/home/user/fastM_build/fastM'
SRC = ROOT + 'proof/fastM/fastM.c'

sys.path.insert(0, ROOT + 'proof')
_argv = sys.argv
sys.argv = ['x']
import verify_cycles3 as v
sys.argv = _argv


def write_json_atomic(path, obj):
    tmp = path + '.tmp'
    with open(tmp, 'w') as f:
        json.dump(obj, f, indent=None)
        f.flush(); os.fsync(f.fileno())
    os.replace(tmp, path)
    time.sleep(10)
    with open(path) as f:
        back = json.load(f)
    assert back == obj, f"re-read of {path} differs"


GAPS = 0.0


def status(m, K):
    """('sum'|'n0'|None, sum/K, Lemma-9 bound/2^71 or None, needs) for the current table."""
    U = v.ceiling(m)
    c = Fr(m) / (v.LO * v.LN2_LO)
    P = -((-K * v.D_LO.numerator) // v.D_LO.denominator)          # ceil(K delta) (as in candidates(), checked below)
    eta_lo = P - K * v.D_HI
    assert 0 < eta_lo < c and 1 <= K < U, "K is not a candidate for this m"
    lam = eta_lo * v.LN2_LO
    hi = Fr(m) / lam
    last = None
    for it in range(30):
        H = -((-hi.numerator) // hi.denominator)
        X0 = (H ** 1024).bit_length() << (v.SC - 10)
        G = v.chain(X0, m)
        need = sorted({-((-g) >> 64) for g in G[:-2] if v.MN[-1] < -((-g) >> 64)})
        if GAPS:        # --gaps: also two-step lookups in the sparse part (N > 131072) with no point in [N, N (1 + GAPS)]
            for g in G[:-2]:
                Nl = -((-g) >> 64)
                i = v.bisect.bisect_left(v.MN, Nl)
                if 131072 < Nl <= v.MN[-1] and v.MN[i] > Nl * (1 + GAPS):
                    need.append(Nl)
            need = sorted(set(need))
        ratio = sum(G) / (K * 2 ** 64)
        if sum(G) <= K * v.ONE:
            return 'sum', ratio, None, need
        A, E, S = 0, Fr(0), 0
        for J in range(1, m):
            S += G[J - 1]
            num = K * v.ONE - S
            tf = num // (v.GEOM[m - J] * v.ONE) if num > 0 else 0
            tf = max(tf, v.target(K, S, J, m, G))
            if tf <= 71:
                A += 1
            else:
                E += Fr(1, 2 ** tf - 1) if tf < 4096 else Fr(1, 1 << 4095)
        if lam <= E:
            return None, ratio, None, need
        hi2 = (1 + A) / (lam - E)
        if hi2 <= v.LO:
            return 'n0', ratio, float(hi2 / 2 ** 71), need
        if hi2 >= hi:
            return None, ratio, float(hi2 / 2 ** 71), need
        hi = hi2
    return None, ratio, float(hi / 2 ** 71), need


def compute(Ns, threads):
    t = time.time()
    p = subprocess.run([BIN, '-j', str(threads)] + [str(N) for N in Ns], capture_output=True, text=True)
    if p.returncode != 0:
        raise RuntimeError(p.stderr)
    out = {}
    for line in p.stdout.split('\n'):
        if line.strip():
            f = line.split()
            assert f[3] == 'certified', line
            out[int(f[0])] = (int(f[1]), int(f[4][2:]))
    return out, time.time() - t, p.stderr


def main():
    args = [a for a in sys.argv[1:] if not a.startswith('--')]
    opt = {a.split('=')[0]: a.split('=')[1] if '=' in a else True for a in sys.argv[1:] if a.startswith('--')}
    K, ms = int(args[0]), [int(a) for a in args[1:]]
    maxp = int(opt.get('--max-points', 20)); maxN = int(opt.get('--max-N', 20_000_000))
    threads = int(opt.get('--threads', 2)); dry = '--dry' in opt
    global GAPS
    GAPS = float(opt.get('--gaps', 0.0)) if opt.get('--gaps') is not True else 0.002
    sha = hashlib.sha256(open(SRC, 'rb').read()).hexdigest()[:16]
    frozen = json.load(open(FROZEN))
    added = 0
    while True:
        v.load_table(extra=True)
        v.load_m3()
        todo = []
        for m in ms:
            how, ratio, b, need = status(m, K)
            print(f"m = {m}: {how or 'not ruled out'}, sum/K = {float(ratio):.4f}"
                  + (f", Lemma 9 bound {b:.4g} * 2^71" if b is not None else "") + f"; needs {need[:6]}", flush=True)
            if how is None and need:
                todo.append(need[0])
        todo = sorted(set(N for N in todo if N <= maxN))
        if not todo or added >= maxp or dry:
            break
        res, secs, log = compute(todo, threads)
        extra = json.load(open(EXTRA))
        pts = json.load(open(POINTS)) if os.path.exists(POINTS) else {}
        for N, (M, E) in sorted(res.items()):
            print(f"  computed M({N}) = {M} = N + {M - N} ({secs:.0f} s for this pass of {len(res)} point(s))", flush=True)
            extra[str(N)] = M
            pts[str(N)] = {"M": M, "excess": M - N, "seconds_pass": round(secs, 1), "points_in_pass": len(res),
                           "threads": threads, "E_certified": E, "engine_sha256_16": sha}
            added += 1
        assert all(k in extra and extra[k] == val for k, val in frozen.items()), "extra must contain the m110 points"
        write_json_atomic(EXTRA, extra)
        write_json_atomic(POINTS, pts)
        sys.stderr.write(log)


if __name__ == '__main__':
    main()
