"""Compare mr_exact (C residue DFS) with brute force (brute_mr.c log) for r = 2..5, N <= 32, including the
pairs S -> max sum of climbs (S = l_0 + ... + l_{r-2} <= 24), and check each argmax by direct iteration."""
import subprocess, sys
LOG = '/mnt/project-files/collatz/runs/ideas_brute_mr32.log'
best = {}      # (b, r) -> max
bS = {}        # (b, r) -> list over S
for line in open(LOG):
    w = line.split()
    if w[0] == 'b':
        b = int(w[1])
        for i in range(2, len(w), 3):
            best[(b, int(w[i][1:]))] = int(w[i + 1])
    elif w[0] == 'S':
        b, r = int(w[2]), int(w[4])
        bS[(b, r)] = [int(x) for x in w[6:]]
Nmax = max(b for b, r in best)


def v2(x):
    return (x & -x).bit_length() - 1


def check_argmax(N, r, cfg, total):
    """cfg = k0, l0, k1, l1, ..., l_{r-2}, k_{r-1}: rebuild a from the residue and iterate."""
    k0 = cfg[0]; s = max(N - k0, 1)
    ks = [cfg[0]] + cfg[2::2]; ls = cfg[1::2]
    B = 64 * N + 256
    C, P, K = 0, 0, 0
    for t in range(r - 1):
        K += ks[t]
        C += (1 << P) * pow(3, -K, 1 << B) * (1 - (1 << ls[t]))
        P += ls[t] + ks[t + 1]
    a = C % (1 << P)
    assert a < (1 << s), (N, r, cfg)
    n = a * 2**k0 - 1
    assert 0 < n < 2**N and n % 2 == 1
    x, tot = n, 0
    for i in range(r):
        k = v2(x + 1); tot += k
        if i < r - 1:
            assert k == ks[i], (N, r, cfg, i, k)
        p = ((x + 1) >> k) * 3**k - 1; l = v2(p)
        if i < r - 1:
            assert l == ls[i]
        x = p >> l
    assert tot >= total, (N, r, cfg, tot, total)
    return n, tot


bad = 0
for r in range(2, 6):
    Ns = list(range(1, Nmax + 1))
    out = subprocess.run(['/tmp/mr_exact', str(r)] + [str(N) for N in Ns], capture_output=True, text=True).stdout
    for line in out.strip().split('\n'):
        w = line.split()
        N, M = int(w[1]), int(w[3])
        i = w.index('pairs'); j = w.index('argmax'); k = w.index('nodes')
        pairs = dict(tuple(map(int, x.split(':'))) for x in w[i + 1:j])
        cfg = [int(x) for x in w[j + 1:k]]
        bm = max(best[(b, r)] for b in range(1, N + 1))
        bp = [max(bS[(b, r)][S] for b in range(1, N + 1)) for S in range(25)]
        ok = bm == M and all(bp[S] == pairs.get(S, 0) for S in range(25))
        n, tot = check_argmax(N, r, cfg, M)
        if not ok:
            bad += 1
            print('MISMATCH', r, N, M, bm, pairs, bp)
    print(f"r = {r}: N = 1..{Nmax} {'all agree' if not bad else 'MISMATCHES'} (max, pairs S <= 24, argmax rebuilt); "
          f"last: N={N} M={M} n={n} fallbacks={w[w.index('fallbacks')+1]} sec={w[-1]}", flush=True)
print("PASS" if not bad else "FAIL")
