"""Sigma g / K for q43 at m = 111..113 under hypothetical multi-climb tables (exact integer chain)."""
import sys, math
sys.path.insert(0, '/mnt/project-files/collatz/proof/ideas')
import chain_multi as cm

Ns, T = cm.load_m2()
GRID = Ns


def run(label, tabs, ms=(111, 112, 113)):
    out = []
    for m in ms:
        verdict, info, hist = cm.rule_out(m, cm.Q43, tabs)
        h = hist[-1]
        out.append(f"m={m}: {verdict:16s} sum/K={h['sumK']:.4g} x0={h['x0']:.2f}")
    print(f"{label:48s} | " + " | ".join(out), flush=True)


def ext_grid(Nmax, ratio=1.00625):
    g = [N for N in GRID]
    N = GRID[-1]
    while N < Nmax:
        N = int(N * ratio) + 1
        g.append(N)
    return g


if __name__ == "__main__":
    which = sys.argv[1] if len(sys.argv) > 1 else "all"
    base = {2: (Ns, T)}
    if which in ("all", "m2"):
        run("current", base)
        for Nmax in [1.2e6, 2e6, 3.2e6, 5.1e6, 8e6, 1.3e7]:
            g = ext_grid(Nmax)
            T2 = dict(T)
            for N in g:
                if N not in T2:
                    T2[N] = N + 20
            run(f"M2 extended to {Nmax:.2g} (M2=N+20 beyond)", {2: (sorted(T2), T2)})
    if which in ("all", "m3"):
        for exname, exf in [("opt", cm.ex_opt), ("cons", cm.ex_cons)]:
            for Nmax in [100, 200, 500, 1000, 2000, 5000, 1e4, 1e5, 8e5]:
                tabs = dict(base)
                tabs[3] = cm.model_table(GRID, 3, exf, Nmax)
                run(f"+M3({exname}) N<={Nmax:g}", tabs)
    if which in ("all", "m345"):
        for exname, exf in [("opt", cm.ex_opt), ("cons", cm.ex_cons)]:
            for R in [4, 5, 6, 8]:
                for Nmax in [200, 1000, 2000, 1e4, 1e5, 8e5]:
                    tabs = dict(base)
                    for r in range(3, R + 1):
                        tabs[r] = cm.model_table(GRID, r, exf, Nmax)
                    run(f"+M3..M{R}({exname}) N<={Nmax:g}", tabs)
