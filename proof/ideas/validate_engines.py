"""Cross-checks of the M_r engines (agent "math", second pass).  Binaries from the C sources in this folder,
built with  gcc -O2 -o $BIN/<name> <name>.c -lm  (BIN = env MR_BIN, default /tmp/math_bin).

  A. brute_mr.c re-run for b <= 26 reproduces runs/ideas_brute_mr32.log line by line;
  B. N = 1..32: mr_exact (r = 2..5), mr3_fast (r = 3), mr_fast (r = 3..5) against brute force: the max M_r(N)
     (cumulative over bit lengths b <= N) and, for r = 3, the joint value W = max_S ((delta-1) K(S) - S);
     mr_exact also against the full per-S maxima (S <= 24);
  C. mr_exact r = 2 against two_rise_table.json (computed by the separate M_2 engine proof/fastM) for N <= NT;
  D. mr3_fast and mr_fast (r = 3) against mr_exact r = 3 for every N in 33..N3 (M, W, argmax S, and no listed
     pair above mr_exact's per-S maximum);
  E. mr_exact with FORCE_EXACT=1 (no 128-bit windows) against the windowed run, r = 3 (N <= NE3), r = 4 (N <= NE4);
  F. mr_fast r = 4 against mr_exact r = 4 for N in 33..N4.
usage: python3 validate_engines.py [NT N3 NE3 NE4 N4]      (defaults 400 300 120 64 90)
"""
import json, os, subprocess, sys, time

BIN = os.environ.get('MR_BIN', '/tmp/math_bin')
ROOT = '/mnt/project-files/collatz/'
LOG = ROOT + 'runs/ideas_brute_mr32.log'
DM1 = 0.5849625007211562


def run(args, env=None):
    e = dict(os.environ)
    if env:
        e.update(env)
    return subprocess.run(args, capture_output=True, text=True, check=True, env=e).stdout


def parse(line):
    """-> dict(N, M, pairs {S: K}, argmax list, W (from pairs))"""
    w = line.split()
    d = {'N': int(w[1]), 'M': int(w[3])}
    i, j = w.index('pairs'), w.index('argmax')
    d['pairs'] = {int(a): int(b) for a, b in (x.split(':') for x in w[i + 1:j])}
    k = j + 1
    am = []
    while k < len(w) and w[k].lstrip('-').isdigit():
        am.append(int(w[k])); k += 1
    d['argmax'] = am
    d['W'] = max(DM1 * K - S for S, K in d['pairs'].items())
    d['Warg'] = max(d['pairs'].items(), key=lambda t: DM1 * t[1] - t[0])
    if 'fallbacks' in w:
        d['fallbacks'] = int(w[w.index('fallbacks') + 1])
    d['sec'] = float(w[-1])
    return d


def engine(prog, r, Ns, env=None):
    exe = os.path.join(BIN, prog)
    args = [exe] + ([] if prog == 'mr3_fast' else [str(r)]) + [str(N) for N in Ns]
    return [parse(l) for l in run(args, env).strip().split('\n')]


def brute_tables():
    best, bS = {}, {}
    for line in open(LOG):
        w = line.split()
        if w[0] == 'b':
            b = int(w[1])
            for i in range(2, len(w), 3):
                best[(b, int(w[i][1:]))] = int(w[i + 1])
        elif w[0] == 'S':
            bS[(int(w[2]), int(w[4]))] = [int(x) for x in w[6:]]
    return best, bS


def main():
    NT, N3, NE3, NE4, N4 = ([int(a) for a in sys.argv[1:]] + [400, 300, 120, 64, 90][len(sys.argv) - 1:])[:5]
    fails = []
    t0 = time.time()
    # ---- A
    out = run([os.path.join(BIN, 'brute_mr'), '26']).strip().split('\n')
    ref = [l.rstrip('\n') for l in open(LOG)]
    refmap = {}
    for l in ref:
        w = l.split()
        if w[0] == 'b':
            refmap[('b', int(w[1]))] = l
        elif w[0] == 'S':
            refmap[('S', int(w[2]), int(w[4]))] = l
    nA = 0
    for l in out[1:]:
        w = l.split()
        key = ('b', int(w[1])) if w[0] == 'b' else ('S', int(w[2]), int(w[4]))
        nA += 1
        if refmap.get(key) != l:
            fails.append(('A', key))
    print(f"A: brute_mr re-run b <= 26: {nA} lines, {'all identical to the log' if not any(f[0]=='A' for f in fails) else 'DIFFER'}"
          f" ({out[0]})", flush=True)
    # ---- B
    best, bS = brute_tables()
    Ns = list(range(1, 33))
    cum = {r: [max(best[(b, r)] for b in range(1, N + 1)) for N in Ns] for r in range(2, 6)}
    cumS = {r: [[max(bS[(b, r)][S] for b in range(1, N + 1)) for S in range(25)] for N in Ns] for r in range(2, 6)}
    for r in range(2, 6):
        progs = [('mr_exact', r)] + ([('mr3_fast', 3)] if r == 3 else []) + ([('mr_fast', r)] if r >= 3 else [])
        for prog, rr in progs:
            res = engine(prog, rr, Ns)
            bad = []
            for i, d in enumerate(res):
                Wb = max(DM1 * K - S for S, K in enumerate(cumS[r][i]) if K)
                if d['M'] != cum[r][i]:
                    bad.append((d['N'], 'M', d['M'], cum[r][i]))
                if r == 3 and abs(d['W'] - Wb) > 1e-9:
                    bad.append((d['N'], 'W', d['W'], Wb))
                if prog == 'mr_exact' and any(d['pairs'].get(S, 0) != cumS[r][i][S] for S in range(25)):
                    bad.append((d['N'], 'pairs'))
            if bad:
                fails.append(('B', prog, r, bad[:5]))
            print(f"B: {prog:8s} r = {r}, N = 1..32 vs brute force: {'agree' if not bad else 'MISMATCH ' + str(bad[:5])}"
                  f" (M, {'W, ' if r == 3 else ''}{'all S <= 24' if prog == 'mr_exact' else ''}); M_{r}(32) = {res[-1]['M']}",
                  flush=True)
    # ---- C
    with open(ROOT + 'two_rise_table.json') as f:
        T = {int(k): v for k, v in json.load(f).items()}
    NsC = [N for N in sorted(T) if N <= NT]
    res = engine('mr_exact', 2, NsC)
    bad = [(d['N'], d['M'], T[d['N']]) for d in res if d['M'] != T[d['N']]]
    if bad:
        fails.append(('C', bad[:5]))
    print(f"C: mr_exact r = 2 vs two_rise_table.json at {len(NsC)} grid points N = {NsC[0]}..{NsC[-1]}: "
          f"{'agree' if not bad else 'MISMATCH ' + str(bad[:5])} ({time.time() - t0:.0f} s)", flush=True)
    # ---- D
    NsD = list(range(33, N3 + 1))
    ex = engine('mr_exact', 3, NsD)
    for prog in ('mr3_fast', 'mr_fast'):
        fa = engine(prog, 3, NsD)
        bad = []
        for a, b in zip(ex, fa):
            if a['M'] != b['M'] or abs(a['W'] - b['W']) > 1e-9 or any(b['pairs'][S] > a['pairs'].get(S, 0) for S in b['pairs']):
                bad.append((a['N'], a['M'], b['M'], a['W'], b['W']))
        if bad:
            fails.append(('D', prog, bad[:5]))
        tex, tfa = sum(d['sec'] for d in ex), sum(d['sec'] for d in fa)
        print(f"D: {prog} vs mr_exact, r = 3, every N = 33..{N3}: {'agree' if not bad else 'MISMATCH ' + str(bad[:5])} "
              f"(M, W, pairs <= exact); cpu {tfa:.0f} s vs {tex:.0f} s; max excess {max(d['M'] - d['N'] for d in ex)}, "
              f"exact fallbacks {sum(d.get('fallbacks', 0) for d in ex)}", flush=True)
    # ---- E
    for r, NE in ((3, NE3), (4, NE4)):
        NsE = list(range(1, NE + 1))
        a = engine('mr_exact', r, NsE)
        b = engine('mr_exact', r, NsE, env={'FORCE_EXACT': '1'})
        bad = [(x['N'], x['M'], y['M']) for x, y in zip(a, b) if x['M'] != y['M'] or x['pairs'] != y['pairs']]
        if bad:
            fails.append(('E', r, bad[:5]))
        print(f"E: mr_exact r = {r}, N = 1..{NE}: windowed vs FORCE_EXACT {'identical (M and all pairs)' if not bad else 'DIFFER ' + str(bad[:5])}",
              flush=True)
    # ---- F
    NsF = list(range(33, N4 + 1))
    a = engine('mr_exact', 4, NsF)
    b = engine('mr_fast', 4, NsF)
    bad = [(x['N'], x['M'], y['M']) for x, y in zip(a, b) if x['M'] != y['M'] or abs(x['W'] - y['W']) > 1e-9]
    if bad:
        fails.append(('F', bad[:5]))
    print(f"F: mr_fast vs mr_exact r = 4, N = 33..{N4}: {'agree (M, W)' if not bad else 'MISMATCH ' + str(bad[:5])}; "
          f"M_4(N) - N up to {max(d['M'] - d['N'] for d in a)}; cpu {sum(d['sec'] for d in b):.0f} s vs {sum(d['sec'] for d in a):.0f} s",
          flush=True)
    print(f"{'PASS' if not fails else 'FAIL ' + str(fails)} ({time.time() - t0:.0f} s)")


if __name__ == '__main__':
    main()
