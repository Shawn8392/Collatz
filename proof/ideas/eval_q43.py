"""q43 = 205632218873398596256 with M_2 = two_rise_table.json + the frozen snapshot extra_snapshot_18.json
(18 extra points, N <= 2831830) and the exact M_3 points of mr_points.json (agent "math", second pass).

For each m: rule_out (chain sum, then the Lemma 9 rounds, as verify_cycles.rule_out; chain_multi.py) with
  base  : M_2 only (must reproduce verify_cycles.py with the same table),
  plain : M_2 and M_3, three-block step  x(n_j) < x(n_{j-3}) + (delta-1) M_3(N) - 3 + 3 eps,
  joint : M_2 and the M_3 pairs, x(n_j) < x(n_{j-3}) + max_pairs((delta-1) K - S) - 1 + 3 eps.
Prints sum g / K in round 0 (x0 from Lemma 4 only) and in the last round, and the verdict
('sum' = Lemma 8, 'n0' = Lemma 9, 'none(...)' = not ruled out).
usage: python3 eval_q43.py m_min m_max [cap3] [--needs] [--modes=base,plain,joint]
  cap3: use only M_3 points with N <= cap3;  --needs: list the r = 3 lookups ceil(g_j) of the last chain."""
import json, sys, time
sys.path.insert(0, '/mnt/project-files/collatz/proof/ideas')
import chain_multi as cm

SNAP = '/mnt/project-files/collatz/proof/ideas/extra_snapshot_18.json'
CACHE = '/mnt/project-files/collatz/proof/ideas/mr_points.json'
SMAXP = 4096                      # every S >= SMAXP is covered by the pair (M, SMAXP)
_last = {}
_chain = cm.chain


def _rec_chain(X0, m, tabs, joint=None):
    G = _chain(X0, m, tabs, joint)
    _last['X0'], _last['G'] = X0, G
    return G


cm.chain = _rec_chain


def load_m3(cap=None):
    with open(CACHE) as f:
        d = json.load(f)['3']
    pts = {int(N): v for N, v in d.items() if cap is None or int(N) <= cap}
    Ns = sorted(pts)
    T = {N: pts[N]['M'] for N in Ns}
    assert all(T[a] <= T[b] for a, b in zip(Ns, Ns[1:]))
    J = {3: {N: [(K, S) for S, K in pts[N]['pairs']] + [(pts[N]['M'], SMAXP)] for N in Ns}}
    return (Ns, T), J


def evaluate(m, mode, m2, m3, J):
    tabs = {2: m2}
    if mode != 'base':
        tabs[3] = m3
    v, info, hist = cm.rule_out(m, cm.Q43, tabs, joint=J if mode == 'joint' else None)
    return v, hist, list(_last['G'])


if __name__ == '__main__':
    args = [a for a in sys.argv[1:] if not a.startswith('--')]
    m_min, m_max = int(args[0]), int(args[1])
    cap = int(args[2]) if len(args) > 2 else None
    modes = ['base', 'plain', 'joint']
    for a in sys.argv:
        if a.startswith('--modes='):
            modes = a[8:].split(',')
    m2 = cm.load_m2(extra_path=SNAP)
    m3, J = load_m3(cap)
    print(f"M_2: {len(m2[0])} points, N <= {m2[0][-1]};  M_3: {len(m3[0])} points, N in [{m3[0][0]}, {m3[0][-1]}]", flush=True)
    for m in range(m_min, m_max + 1):
        row = []
        for mode in modes:
            t = time.time()
            v, hist, G = evaluate(m, mode, m2, m3, J)
            row.append(f"{mode}: {v:<15s} sum/K {hist[0]['sumK']:8.4f} -> {hist[-1]['sumK']:8.4f} ({len(hist)} rd, x0 {hist[-1]['x0']:.2f}, {time.time()-t:.0f}s)")
            if '--needs' in sys.argv:
                needs = [-((-g) >> cm.SC) for g in G[:m - 3]]
                row.append(f"   {mode} lookups ceil(g_j) j<m-3: " + " ".join(str(x) for x in needs if x <= 20000))
        print(f"m = {m}: " + " | ".join(row), flush=True)
