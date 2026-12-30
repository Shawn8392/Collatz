"""Grid of exact M_3(N) values (agent "m3-table") for the three-step term of proof/verify_cycles3.py.

M_3(N) = max over odd n < 2^N of k(n) + k(N(n)) + k(N(N(n))) (three consecutive climbs), computed by mr3_fast
(proof/ideas/mr3_fast.c, see REPORT.md sections 2-3).  Every computed point's argmax (k0, l0, k1, l1, k2) is rebuilt
into an explicit odd n < 2^N and iterated exactly (lower-bound certificate M_3(N) >= value).  Points already in
mr_points.json (same engine, same binary) are taken from there, with their witnesses re-checked the same way.

Writes, atomically after every batch (smallest N first):
  /mnt/project-files/collatz/two_rise3_table.json        {"N": M_3(N)}  (string keys, sorted)
  /mnt/project-files/collatz/proof/ideas/m3_grid_points.json  per point: M, argmax, W, seconds, source
and checks that M_3 is nondecreasing over the whole table after each batch.

usage: python3 m3_grid.py [--lo 70] [--hi 2200] [--ratio 1.01] [--extra N1,N2,...] [--workers 2] [--bin PATH]
       (resumable: points already in m3_grid_points.json are not recomputed)"""
import hashlib
import json
import os
import subprocess
import sys
import threading
import time
from concurrent.futures import ThreadPoolExecutor, as_completed

ROOT = '/mnt/project-files/collatz/'
TABLE = ROOT + 'two_rise3_table.json'
DETAIL = ROOT + 'proof/ideas/m3_grid_points.json'
CACHE = ROOT + 'proof/ideas/mr_points.json'
SRC = ROOT + 'proof/ideas/mr3_fast.c'


def opt(name, default):
    if name in sys.argv:
        return sys.argv[sys.argv.index(name) + 1]
    return default


LO, HI, RATIO = int(opt('--lo', 70)), int(opt('--hi', 2200)), float(opt('--ratio', 1.01))
WORKERS = int(opt('--workers', 2))
BIN = opt('--bin', '/tmp/m3t_bin/mr3_fast')
EXTRA_NS = [int(x) for x in opt('--extra', '').split(',') if x]
DM1 = 0.5849625007211562


def v2(x):
    return (x & -x).bit_length() - 1


def check_argmax(N, cfg, total):
    """Rebuild n from (k0, l0, k1, l1, k2) (residue formula, REPORT.md section 2) and iterate it exactly."""
    k0, l0, k1, l1, k2 = cfg
    s = max(N - k0, 1)
    B = 16 * N + 512
    mod = 1 << B
    C = pow(3, -k0, mod) * (1 - (1 << l0)) + (1 << (l0 + k1)) * pow(3, -(k0 + k1), mod) * (1 - (1 << l1))
    P2 = l0 + k1 + l1 + k2
    a = C % (1 << P2)
    assert a < (1 << s) and a % 2 == 1, (N, cfg)
    n = a * 2 ** k0 - 1
    assert 0 < n < 2 ** N and n % 2 == 1
    x, ks, ls = n, [], []
    for i in range(3):
        k = v2(x + 1)
        ks.append(k)
        if i == 2:
            break
        p = ((x + 1) >> k) * 3 ** k - 1
        l = v2(p)
        ls.append(l)
        x = p >> l
    assert ks[0] == k0 and ks[1] == k1 and ls == [l0, l1] and ks[2] >= k2, (N, cfg, ks, ls)
    assert sum(ks) >= total, (N, cfg, ks, total)
    return n


def parse(line):
    w = line.split()
    assert w[0] == 'N' and w[2] == 'M3', line
    i = w.index('argmax')
    d = {'N': int(w[1]), 'M': int(w[3]), 'argmax': [int(t) for t in w[i + 1:i + 6]]}
    for key in ('W', 'triples', 'evals', 'fallbacks', 'sec'):
        d[key] = float(w[w.index(key) + 1])
    return d


def est_sec(N):
    return 50.0 * (N / 2100.0) ** 3.2 + 0.01


def run_batch(Ns):
    t = time.time()
    p = subprocess.run([BIN] + [str(N) for N in Ns], capture_output=True, text=True)
    if p.returncode != 0:
        raise RuntimeError(f"mr3_fast {Ns} rc={p.returncode}: {p.stderr.strip()}")
    out = [parse(l) for l in p.stdout.splitlines() if l.startswith('N ')]
    assert [d['N'] for d in out] == list(Ns), (Ns, p.stdout)
    return out, time.time() - t


def load_json(path, default):
    if os.path.exists(path):
        with open(path) as f:
            return json.load(f)
    return default


_last_write = {}


def write_atomic(path, obj):
    # re-read check of the previous write of this file (>= 10 s ago), then the new write
    if path in _last_write:
        t, prev = _last_write[path]
        if time.time() - t < 10:
            time.sleep(10 - (time.time() - t))
        with open(path) as f:
            assert json.load(f) == prev, f"re-read of {path} differs from what was written"
    tmp = path + '.tmp'
    with open(tmp, 'w') as f:
        json.dump(obj, f, indent=0 if path == DETAIL else None)
        f.flush()
        os.fsync(f.fileno())
    os.replace(tmp, path)
    _last_write[path] = (time.time(), obj)


def final_reread():
    for path, (t, prev) in _last_write.items():
        if time.time() - t < 10:
            time.sleep(10 - (time.time() - t))
        with open(path) as f:
            assert json.load(f) == prev, f"re-read of {path} differs"
        print(f"re-read {path}: ok", flush=True)


def main():
    sha = hashlib.sha256(open(SRC, 'rb').read()).hexdigest()[:16]
    detail = load_json(DETAIL, {})
    cache = {int(k): v for k, v in load_json(CACHE, {'3': {}})['3'].items()}
    # cached mr_points.json values (all of them): witness check, then into the table
    for N in sorted(cache):
        if str(N) not in detail:
            d = cache[N]
            check_argmax(N, d['argmax'], d['M'])
            W = max(DM1 * K - S for S, K in d['pairs'])
            detail[str(N)] = {'M': d['M'], 'argmax': d['argmax'][:5], 'W': round(W, 4), 'sec': d.get('sec'),
                              'source': 'mr_points.json (' + d.get('by', 'earlier agent') + ')', 'witness': 'ok'}
    grid, i = set(), 0
    while True:
        N = -int(-LO * RATIO ** i // 1)        # ceil(LO * RATIO^i)
        if N > HI:
            break
        grid.add(N)
        i += 1
    grid |= set(EXTRA_NS)
    todo = sorted(N for N in grid if str(N) not in detail)
    print(f"[{time.strftime('%H:%M:%S')}] m3_grid: bin {BIN} (source sha256 {sha}); grid {LO}..{HI} ratio {RATIO}: "
          f"{len(grid)} points, {len(todo)} to compute; {len(cache)} cached points from mr_points.json; "
          f"workers {WORKERS}", flush=True)
    # batches of consecutive N with ~30 s estimated time each (one N per batch above ~1500)
    batches, cur, acc = [], [], 0.0
    for N in todo:
        cur.append(N)
        acc += est_sec(N)
        if acc >= 30:
            batches.append(cur)
            cur, acc = [], 0.0
    if cur:
        batches.append(cur)
    lock = threading.Lock()
    t_all = time.time()

    def save(new):
        with lock:
            for d in new:
                N = d['N']
                check_argmax(N, d['argmax'], d['M'])
                detail[str(N)] = {'M': d['M'], 'argmax': d['argmax'], 'W': d['W'], 'sec': d['sec'],
                                  'triples': int(d['triples']), 'evals': int(d['evals']),
                                  'fallbacks': int(d['fallbacks']), 'source': f'mr3_fast sha256 {sha}',
                                  'witness': 'ok', 'time': time.strftime('%Y-%m-%d %H:%M:%S')}
            Ns = sorted(int(k) for k in detail)
            tab = {str(N): detail[str(N)]['M'] for N in Ns}
            bad = [(a, b) for a, b in zip(Ns, Ns[1:]) if tab[str(a)] > tab[str(b)]]
            if bad:
                print(f"MONOTONICITY FAILURE: {bad[:10]}", flush=True)
                raise SystemExit(3)
            write_atomic(TABLE, tab)
            write_atomic(DETAIL, {str(N): detail[str(N)] for N in Ns})
            for d in new:
                print(f"[{time.strftime('%H:%M:%S')}] M_3({d['N']}) = {d['M']} (N + {d['M'] - d['N']}), W {d['W']:.4f}, "
                      f"{d['sec']:.2f} s, witness ok", flush=True)
            print(f"   table: {len(Ns)} points, N = {Ns[0]}..{Ns[-1]}, nondecreasing; elapsed {time.time() - t_all:.0f} s",
                  flush=True)

    if not todo:
        save([])
    with ThreadPoolExecutor(max_workers=WORKERS) as ex:
        futs = {ex.submit(run_batch, b): b for b in batches}
        for f in as_completed(futs):
            out, secs = f.result()
            save(out)
    final_reread()
    print(f"[{time.strftime('%H:%M:%S')}] done: {len(todo)} points computed in {time.time() - t_all:.0f} s wall", flush=True)


if __name__ == '__main__':
    main()
