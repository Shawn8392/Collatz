"""What-if runs for q43 (agent "math", second pass): which table extensions would move the frontier further.
NOT a proof: model values are used where no exact point exists.  M_2 = grid + extra_snapshot_18.json, M_3 = the exact
points of mr_points.json, plus optionally
  m3model=X:e   M_3(N) = N + e at N = 2197 * 1.002^i up to X (beyond the exact points),
  m2model=X:e   M_2(N) = N + e on the grid ratio 1.00625 from 131072 to X, kept with the exact extra points
                (monotone envelope).
usage: python3 scen_q43.py m_min m_max [m3model=X:e] [m2model=X:e] [--modes=plain,joint]"""
import sys
sys.path.insert(0, '/mnt/project-files/collatz/proof/ideas')
import chain_multi as cm
import eval_q43 as ev


def model_points(lo, hi, ratio, e):
    out, N = {}, lo
    while N <= hi:
        out[N] = N + e
        N = int(N * ratio) + 1
    return out


def merged(base, extra):
    T = dict(extra)
    T.update(base)                    # exact values win
    Ns = sorted(T)
    for a, b in zip(Ns, Ns[1:]):      # monotone envelope (an upper bound stays an upper bound)
        if T[b] < T[a]:
            T[b] = T[a]
    return Ns, T


if __name__ == '__main__':
    args = [a for a in sys.argv[1:] if not a.startswith('--')]
    m_min, m_max = int(args[0]), int(args[1])
    opts = dict(a.split('=') for a in args[2:])
    modes = ['plain', 'joint']
    for a in sys.argv:
        if a.startswith('--modes='):
            modes = a[8:].split(',')
    Ns2, T2 = cm.load_m2(extra_path=ev.SNAP)
    (Ns3, T3), J = ev.load_m3()
    label = []
    if 'm3model' in opts:
        X, e = map(int, opts['m3model'].split(':'))
        mod = model_points(Ns3[-1] + 1, X, 1.002, e)
        Ns3, T3 = merged(T3, mod)
        # (joint form: model points have no pairs, so chain_multi uses the plain three-block step there)
        label.append(f"M_3 model N + {e} up to {X}")
    if 'm2model' in opts:
        X, e = map(int, opts['m2model'].split(':'))
        Ns2, T2 = merged(T2, model_points(131072, X, 1.00625, e))
        label.append(f"M_2 model N + {e} on the 1.00625 grid up to {X}")
    print("tables: exact M_2 (snapshot) + exact M_3 (cache)" + ("; " + "; ".join(label) if label else ""), flush=True)
    for m in range(m_min, m_max + 1):
        row = []
        for mode in modes:
            tabs = {2: (Ns2, T2), 3: (Ns3, T3)}
            v, info, hist = cm.rule_out(m, cm.Q43, tabs, joint=J if mode == 'joint' else None)
            row.append(f"{mode}: {v:<15s} sum/K {hist[0]['sumK']:8.4f} -> {hist[-1]['sumK']:8.4f} ({len(hist)} rd)")
        print(f"m = {m}: " + " | ".join(row), flush=True)
