# ladder_mod16.py  (agent "frontier", 23 Dec 2026)
# Exhaustive version of ladder.py Part A: ALL 65535 nonempty sets R of classes mod 16 (and |R| <= 3 mod 32):
# smallest positive h+ among YAH-type statements "every nonconvergent C-trajectory meets R (mod 2^k)".
# Run: python3 ladder_mod16.py  (4 worker processes)
import sys, os, itertools
from multiprocessing import Pool
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from hplus import forbidden, graph, analyse

def hp_of(args):
    R, k = args
    n, E = graph(forbidden(list(R), k), k)
    res = analyse(n, E)
    hp = [r[3] for r in res if r[3] is not None]
    return (max(hp) if hp else None), R

def run(k, sets, label):
    with Pool(4) as pool:
        out = pool.map(hp_of, [(R, k) for R in sets], chunksize=64)
    pos = sorted((round(h, 4), R) for h, R in out if h is not None and h > 1e-9)
    nz = sum(1 for h, R in out if h is not None and h <= 1e-9); nn = sum(1 for h, R in out if h is None)
    print(f"{label}: {len(out)} statements; no growing SCC {nn}, h+ = 0 {nz}, h+ > 0 {len(pos)}")
    vals = sorted(set(h for h, R in pos))
    print(f"   distinct positive h+ values (smallest 15): {vals[:15]}")
    for v in vals[:4]:
        ex = [R for h, R in pos if h == v]
        print(f"   h+ = {v}: {len(ex)} sets, smallest examples {sorted(ex, key=len)[:4]}")
    print(f"   statements with 0 < h+ < 0.1: {sum(1 for h, R in pos if h < 0.1)}")

if __name__ == "__main__":
    sets16 = [R for s in range(1, 17) for R in itertools.combinations(range(16), s)]
    run(4, sets16, "mod 16, all R")
    sets32 = [R for s in range(1, 4) for R in itertools.combinations(range(32), s)]
    run(5, sets32, "mod 32, |R| <= 3")
