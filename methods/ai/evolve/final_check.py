# final_check.py: exact check of the best programs on every step from u <= 10^7 (target and controls).
import sys, os, json, math
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from evo_lib import *
CASES = [
 ('G',  {'name': 'Lend', 'comps': [{'L0': 1, 'run_0': 'log2(9/8)'}, {'run_0': 1}]}),
 ('G',  {'name': 'logv2_tight', 'comps': [{'L0': 1, 'v2_0_1_0': 0.0570}]}),
 ('G',  {'name': 'record J=3', 'comps': [{'maxLend_3': 1}, {'argmaxLend_3': 1}, {'run_0': 1}]}),
 ('G',  {'name': 'L2 + v2(P^2)', 'comps': [{'L2': 1, 'v2_2_1_0': 0.058}]}),
 ('Gb', {'name': 'logv2_tight', 'comps': [{'L0': 1, 'v2_0_1_0': 0.0570}]}),
 ('Ty3', {'name': 'phase + log + v2(n+1) - 0.2 odd', 'comps': [{'m_0_4_3': -1}, {'L0': 1, 'v2_0_1_1': 1, 'm_0_2_1': -0.2}]}),
 ('T15', {'name': 'phase(odd) + log + v2(n+1)', 'comps': [{'m_0_2_1': -1}, {'L0': 1, 'v2_0_1_1': 1}]}),
]
F2 = json.load(open(os.path.join(os.path.dirname(os.path.abspath(__file__)), 'llm', 'F_gen2.json')))[0]
CASES.append(('F', F2))
out = []
for m, p in CASES:
    mp = MAPS[m]; S = small_steps(mp, 10 ** 7)
    dec = S.score(p)
    # minimal decrease margin of the first component that changes (diagnostic of uniformity)
    FX, FY = eval_prog(p, S.ps0), eval_prog(p, S.ps1)
    d0 = FY[0] - FX[0]
    strict = d0 < -1e-6
    marg = float(-d0[strict].max()) if strict.any() else float('nan')
    out.append(f"{m:4s} {p['name'][:45]:45s} steps {S.n:8d}  failing {int((~dec).sum()):6d}  min strict decrease of comp 1: {marg:.4g}")
    print(out[-1], flush=True)
open(os.path.join(os.path.dirname(os.path.abspath(__file__)), 'final_check.txt'), 'w').write("\n".join(out) + "\n")
