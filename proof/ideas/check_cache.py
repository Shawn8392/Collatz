"""Re-check the cached M_3 points of mr_points.json (agent "math", second pass).
  argmax : every cached argmax (k0, l0, k1, l1, k2) is rebuilt into an odd n < 2^N (n + 1 = a 2^k0, a = C_3 mod 2^P2)
           and iterated with exact integers: its climbs/falls are k0, l0, k1, l1 and its third climb is >= k2, so
           M_3(N) >= the cached value (lower bound certificate, independent of the engines' search).
  recompute: each point is recomputed by a second engine (points from mr_exact by mr3_fast, points from mr3_fast
           by mr_fast or mr_exact) and M and W = max_S ((delta-1) K(S) - S) are compared.
usage: python3 check_cache.py [argmax] [recompute [Nmax]]      binaries in $MR_BIN (default /tmp/math_bin)"""
import json, os, subprocess, sys, time
sys.path.insert(0, '/mnt/project-files/collatz/proof/ideas')
from validate_engines import parse, BIN, DM1

CACHE = '/mnt/project-files/collatz/proof/ideas/mr_points.json'


def v2(x):
    return (x & -x).bit_length() - 1


def check_argmax(N, cfg, total):
    k0, l0, k1, l1, k2 = cfg
    s = max(N - k0, 1)
    B = 16 * N + 512
    mod = 1 << B
    C = pow(3, -k0, mod) * (1 - (1 << l0)) + (1 << (l0 + k1)) * pow(3, -(k0 + k1), mod) * (1 - (1 << l1))
    P2 = l0 + k1 + l1 + k2
    a = C % (1 << P2)
    assert a < (1 << s) and a % 2 == 1, (N, cfg)
    n = a * 2 ** k0 - 1
    assert 0 < n < 2 ** N
    x, ks, ls = n, [], []
    for i in range(3):
        k = v2(x + 1); ks.append(k)
        if i == 2:
            break
        p = ((x + 1) >> k) * 3 ** k - 1; l = v2(p); ls.append(l); x = p >> l
    assert ks[0] == k0 and ks[1] == k1 and ls == [l0, l1] and ks[2] >= k2, (N, cfg, ks, ls)
    assert sum(ks) >= total
    return n, sum(ks)


def main():
    with open(CACHE) as f:
        pts = {int(N): v for N, v in json.load(f)['3'].items()}
    if 'argmax' in sys.argv:
        for N in sorted(pts):
            d = pts[N]
            n, tot = check_argmax(N, d['argmax'], d['M'])
            print(f"argmax N = {N}: n = {n} (bit length {n.bit_length()}) has k0 + k1 + k2 = {tot} >= cached M_3 = {d['M']}: ok",
                  flush=True)
    if 'recompute' in sys.argv:
        i = sys.argv.index('recompute')
        Nmax = int(sys.argv[i + 1]) if len(sys.argv) > i + 1 else 10 ** 9
        for N in sorted(pts):
            if N > Nmax:
                continue
            d = pts[N]
            src = d.get('prog', 'mr_exact (no prog field)')
            if 'mr3_fast' in src:
                prog, args = ('mr_exact', ['3', str(N)]) if N <= 600 else ('mr_fast', ['3', str(N)])
            else:
                prog, args = 'mr3_fast', [str(N)]
            t = time.time()
            out = subprocess.run([os.path.join(BIN, prog)] + args, capture_output=True, text=True, check=True).stdout
            e = parse(out.strip())
            Wc = max(DM1 * K - S for S, K in d['pairs'])
            ok = e['M'] == d['M'] and abs(e['W'] - Wc) < 1e-9
            print(f"recompute N = {N}: cached M_3 = {d['M']} (W {Wc:.4f}, from {src}); {prog}: M_3 = {e['M']} (W {e['W']:.4f}) "
                  f"{'agree' if ok else 'MISMATCH'} ({time.time() - t:.1f} s)", flush=True)


if __name__ == '__main__':
    main()
