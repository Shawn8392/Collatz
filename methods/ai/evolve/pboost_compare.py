# pboost_compare.py: PatternBoost-style loop vs. random restarts (same local search, same budget) vs. exact search.
import sys, os, math, json
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from pboost import run
exact = {}
for fn in ('b144.json', 'b150.json'):
    p = os.path.join(os.path.dirname(os.path.abspath(__file__)), fn)
    if os.path.exists(p):
        d = json.load(open(p))
        for k, m in enumerate(d['minr']):
            if m > 0 and k % 3 == 0: exact[k] = min(exact.get(k, m), m)
lines = []
for M in (30, 40, 50, 60, 80):
    L = 3 * M; pred = 2 * L / 3 - 0.83
    row = f"L={L:3d}: random model {pred:6.1f} (+1.3 observed offset -> {pred + 1.3:6.1f}); exact " + (f"{math.log2(exact[L]):6.2f}" if L in exact else "  n/a ")
    for use_model in (True, False):
        vals = []
        for seed in (1, 2):
            r, w, hist, ev, dt = run(M, 5, 20, seed, use_model)
            vals.append(math.log2(r))
        row += f" | {'PatternBoost' if use_model else 'restarts    '} {min(vals):6.2f} (seeds {', '.join(f'{v:.2f}' for v in vals)})"
    print(row, flush=True); lines.append(row)
open(os.path.join(os.path.dirname(os.path.abspath(__file__)), 'pboost_compare.txt'), 'w').write("\n".join(lines) + "\n")
