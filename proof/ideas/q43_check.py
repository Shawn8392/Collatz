"""q43 = 205632218873398596256 at m = 111.. by the chain sum with exact M_3 points (generalised Lemma 7, r = 3).
Uses verify_cycles.py's exact integer conventions (chain_multi.py); M_2 = grid + the frozen extra table
two_rise_extra_m110.json; M_3 points from mr_points.json (computed by mr3_fast / mr_exact; see REPORT.md).
usage: python3 q43_check.py [m_max] [N3 points ...]   (default: every cached point)"""
import sys
sys.path.insert(0, '/mnt/project-files/collatz/proof/ideas')
import chain_multi as cm, ondemand as od

def check(m, pts, cache, verbose=False):
    Ns2, T2 = cm.load_m2()
    c2 = {3: {N: cache[3][N] for N in pts}}
    tabs = od.tabs_from_cache(c2, Ns2, T2, [3])
    verdict, info, hist = cm.rule_out(m, cm.Q43, tabs)
    return verdict, hist

if __name__ == "__main__":
    cache = od.load_cache()
    m_max = int(sys.argv[1]) if len(sys.argv) > 1 else 113
    pts = [int(a) for a in sys.argv[2:]] or sorted(cache[3])
    print("M3 points used:", {N: cache[3][N]['M'] for N in pts})
    for m in range(111, m_max + 1):
        verdict, hist = check(m, pts, cache)
        h = hist[-1]
        print(f"m = {m}: {verdict}: sum g / K = {h['sumK']:.4f} (x0 = {h['x0']:.3f}, rounds = {h['round']})")
