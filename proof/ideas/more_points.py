"""Compute exact M_3 points where the q43 chain asks for them (agent "math", second pass).
For each m and mode (plain / joint) the last-round chain of eval_q43 (M_2 = grid + extra_snapshot_18.json, M_3 =
mr_points.json) is built; every r = 3 lookup N' = ceil(g_j) <= Nmax with no cached point in [N', N' (1 + slack)]
is computed by mr3_fast (exact; validated against mr_exact, see validate_engines.py) and cached (atomic write).
Repeats until nothing is missing.
usage: python3 more_points.py Nmax m1,m2,.. [slack=0.004] [modes=plain,joint]"""
import json, os, subprocess, sys, time
sys.path.insert(0, '/mnt/project-files/collatz/proof/ideas')
import eval_q43 as ev
import chain_multi as cm
from validate_engines import parse, BIN

EXE = os.path.join(BIN, 'mr3_fast')


def save_points(new):
    """new: {N: record}; one atomic write, then a re-read 10 s later."""
    with open(ev.CACHE) as f:
        c = json.load(f)
    for N, d in new.items():
        c.setdefault('3', {})[str(N)] = d
    c['3'] = {k: c['3'][k] for k in sorted(c['3'], key=int)}
    tmp = ev.CACHE + '.tmp'
    with open(tmp, 'w') as f:
        json.dump(c, f, indent=0)
    os.replace(tmp, ev.CACHE)
    time.sleep(10)
    with open(ev.CACHE) as f:                      # re-read after the write (network mount)
        back = json.load(f)['3']
    assert all(back[str(N)]['M'] == d['M'] for N, d in new.items())


def compute(N):
    t = time.time()
    out = subprocess.run([EXE, str(N)], capture_output=True, text=True, check=True).stdout.strip()
    e = parse(out)
    w = out.split()
    return {'M': e['M'], 'pairs': [[S, K] for S, K in sorted(e['pairs'].items())], 'sec': round(time.time() - t, 2),
            'argmax': e['argmax'][:5], 'prog': EXE, 'by': 'math'}


def main():
    Nmax = int(sys.argv[1])
    ms = [int(x) for x in sys.argv[2].split(',')]
    slack, modes = 0.004, ['plain', 'joint']
    for a in sys.argv[3:]:
        if a.startswith('slack='):
            slack = float(a[6:])
        if a.startswith('modes='):
            modes = a[6:].split(',')
    m2 = cm.load_m2(extra_path=ev.SNAP)
    while True:
        m3, J = ev.load_m3()
        have = m3[0]
        want = set()
        for m in ms:
            for mode in modes:
                v, hist, G = ev.evaluate(m, mode, m2, m3, J)
                print(f"m = {m} {mode}: {v} sum/K {hist[0]['sumK']:.4f} -> {hist[-1]['sumK']:.4f} ({len(hist)} rounds)", flush=True)
                for g in G[:m - 3]:
                    Np = -((-g) >> cm.SC)
                    if Np <= Nmax and not any(Np <= N <= Np * (1 + slack) for N in have):
                        want.add(Np)
        if not want:
            break
        new = {}
        for N in sorted(want):
            d = new[N] = compute(N)
            if d['sec'] > 60:
                save_points({N: d})                    # save long computations at once
            print(f"   computed M_3({N}) = {d['M']} (excess {d['M'] - N}, W {max(0.5849625007211562 * K - S for S, K in d['pairs']):.4f}) "
                  f"in {d['sec']} s", flush=True)
        save_points(new)
    print("done: every lookup <= Nmax is covered")


if __name__ == '__main__':
    main()
