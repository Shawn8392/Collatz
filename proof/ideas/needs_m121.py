"""m = 121, plain and joint: r = 3 lookups of every Lemma 9 round's chain in (lo, hi] with no exact point within slack,
for the real tables, and for the what-if with model N+22 filling (lo, hi] where no exact point exists."""
import sys
sys.argv = ['x']
sys.path.insert(0, '/mnt/project-files/collatz/proof/ideas')
import chain_multi as cm, eval_q43 as ev, scen_q43 as sc
lo, hi, slack, m = 2196, 3700, 0.004, 121
calls = []
_orig = ev._chain
def rec(X0, mm, tabs, joint=None):
    G = _orig(X0, mm, tabs, joint)
    calls.append((X0, G))
    return G
cm.chain = rec
Ns2, T2 = cm.load_m2(extra_path=ev.SNAP)
(Ns3, T3), J = ev.load_m3()
want = set()
for label, (N3b, T3b) in [("real", (Ns3, T3)), ("what-if", sc.merged(T3, sc.model_points(lo + 1, hi, 1.002, 22)))]:
    for mode in ("plain", "joint"):
        calls.clear()
        v, info, hist = cm.rule_out(m, cm.Q43, {2: (Ns2, T2), 3: (N3b, T3b)}, joint=J if mode == 'joint' else None)
        print(label, mode, v, [round(h['sumK'], 4) for h in hist], [round(h['x0'], 3) for h in hist])
        for X0, G in calls:
            need = [-((-g) >> cm.SC) for g in G[:m - 3]]
            miss = [n for n in need if lo < n <= hi and not any(n <= N <= n * (1 + slack) for N in Ns3)]
            print("   round x0 %.3f lookups in (%d, %d]: %s; missing %s" % (X0 / 2**64, lo, hi,
                  [n for n in need if lo < n <= hi], miss))
            if label == "what-if":
                want.update(miss)
print("WANT", sorted(want))
