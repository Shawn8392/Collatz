"""Exact chain for one (m, K) with M_r (r >= 3) computed on demand by mr_exact (C residue DFS) at exactly
the points the chain asks for (cached in proof/ideas/mr_points.json).  M_2 = grid + frozen extra table.

usage: python3 ondemand.py m [rmax] [Nmax_r]      (K = q43)"""
import json, os, subprocess, sys, time
sys.path.insert(0, '/mnt/project-files/collatz/proof/ideas')
import chain_multi as cm

CACHE = '/mnt/project-files/collatz/proof/ideas/mr_points.json'
EXE = '/tmp/mr_exact'
EXE3 = '/tmp/mr3_fast'          # fast exact M_3 (validated against mr_exact)


def load_cache():
    if os.path.exists(CACHE):
        with open(CACHE) as f:
            d = json.load(f)
        return {int(r): {int(N): v for N, v in t.items()} for r, t in d.items()}
    return {}


def save_cache(c):
    tmp = CACHE + '.tmp'
    with open(tmp, 'w') as f:
        json.dump({str(r): {str(N): v for N, v in sorted(t.items())} for r, t in sorted(c.items())}, f, indent=0)
    os.replace(tmp, CACHE)


def compute(r, N):
    t = time.time()
    cmd = [EXE3, str(N)] if r == 3 else [EXE, str(r), str(N)]
    out = subprocess.run(cmd, capture_output=True, text=True, check=True).stdout.split()
    assert out[0] == 'N' and int(out[1]) == N and out[2] == f'M{r}'
    i, j = out.index('pairs'), out.index('argmax')
    pairs = [list(map(int, x.split(':'))) for x in out[i + 1:j]]
    return {'M': int(out[3]), 'pairs': pairs, 'sec': round(time.time() - t, 2),
            'argmax': [int(x) for x in out[j + 1:j + 2 * r]], 'prog': cmd[0]}


def tabs_from_cache(cache, Ns2, T2, rs):
    tabs = {2: (Ns2, T2)}
    for r in rs:
        if r in cache and cache[r]:
            Tr = {N: d['M'] for N, d in cache[r].items()}
            Nr = sorted(Tr)
            for a, b in zip(Nr, Nr[1:]):
                assert Tr[a] <= Tr[b], (r, a, b)
            tabs[r] = (Nr, Tr)
    return tabs


def chain_ondemand(X0, m, rs, Nmax, cache, log=print):
    """Main chain; whenever a lookup for r in rs at N' = ceil(G[j-r]) <= Nmax[r] is missing, compute it."""
    Ns2, T2 = cm.load_m2()
    G = [X0]
    for j in range(1, m):
        for r in rs:
            if j >= r:
                Np = -((-G[j - r]) >> cm.SC)
                if Np <= Nmax[r]:
                    have = cache.setdefault(r, {})
                    if not any(N >= Np for N in have) or min(N for N in have if N >= Np) > Np:
                        d = compute(r, Np)
                        have[Np] = d
                        save_cache(cache)
                        log(f"   computed M{r}({Np}) = {d['M']} (excess {d['M'] - Np}) in {d['sec']} s")
        tabs = tabs_from_cache(cache, Ns2, T2, rs)
        b = cm.step_bound(1, G[j - 1], tabs)
        for r in sorted(tabs):
            if j >= r:
                br = cm.step_bound(r, G[j - r], tabs)
                if br is not None and br < b:
                    b = br
        G.append(b)
    return G


if __name__ == "__main__":
    m = int(sys.argv[1])
    rmax = int(sys.argv[2]) if len(sys.argv) > 2 else 3
    nmax = int(sys.argv[3]) if len(sys.argv) > 3 else 1000
    rs = list(range(3, rmax + 1))
    cache = load_cache()
    K = cm.Q43
    eta_lo = cm.eta_lo_of(K)
    lam = eta_lo * cm.v.LN2_LO
    from fractions import Fraction as Fr
    hi = Fr(m) / lam
    H = -((-hi.numerator) // hi.denominator)
    X0 = (H ** 1024).bit_length() << (cm.SC - 10)
    print(f"m = {m}, K = q43, x0 = {X0/2**64:.4f} (Lemma 4 only), r in {[2] + rs}, on-demand up to N = {nmax}")
    G = chain_ondemand(X0, m, rs, {r: nmax for r in rs}, cache)
    tot = sum(G)
    print(f"sum g / K = {tot / (K * cm.ONE):.6f}  ->  {'RULED OUT by the chain sum' if K * cm.ONE >= tot else 'not ruled out'}")
    Ns2, T2 = cm.load_m2()
    tabs = tabs_from_cache(cache, Ns2, T2, rs)
    v = cm.rule_out(m, K, tabs)
    print("rule_out with cached tables:", v[0], v[1])
