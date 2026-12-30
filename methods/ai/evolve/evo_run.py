# evo_run.py (agent "evolve", 24 Dec 2026) -- one generation of the FunSearch/AlphaEvolve-style certificate search.
#   python3 evo_run.py <map> <gen> [llm_programs.json] [--gp N] [--arm llm|gp]
# Candidates of a generation = programs written by the LLM mutator (Claude, in llm_programs.json, written after reading
# the previous generation's failure report) + N automatic GP mutations of the current elite (seeded RNG).
# Exact evaluator: every step u -> P(u) with u <= N_SMALL (u, P(u) in the domain) + a fixed deep set of long chains;
# symbolic verifier on 2-adic classes for programs in the symbolic fragment.
# Score = 0.4*S_small + 0.6*S_deep + 0.5*bits/Amax + 10*[proved]; bits = -log2(unproved 2-adic measure fraction).
import sys, os, json, math, random, time, copy
import numpy as np
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from evo_lib import *

OUT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "evo")
os.makedirs(OUT, exist_ok=True)
N_SMALL = 2 * 10 ** 6
N_FINAL = 10 ** 7
AMAX = {'G': 30, 'T': 24, 'F': 0}
ELITE = 6

def vocab(kind):
    if kind == 'G':
        base = ['L0', 'L1', 'L2', 'L3', 'one']
        for j in range(3):
            base += [f'v2_{j}_1_0', f'v2_{j}_1_12', f'v2_{j}_5_-36', f'v3_{j}_1_0', f'v3_{j}_1_12', f'run_{j}', f'def_{j}',
                     f'm_{j}_8_0', f'm_{j}_8_4', f'm_{j}_3_0', f'm_{j}_9_0']
        base += ['ds_0_2', 'ds_0_3', 'ds_0_6', 'nd_0_3', 'm_0_64_32', 'm_0_64_52', 'Ls_0_5_-36', 'Ls_0_1_12']
        return base
    if kind == 'T':
        base = ['L0', 'L1', 'L2', 'L3', 'one']
        for j in range(3):
            base += [f'v2_{j}_1_0', f'v2_{j}_1_1', f'v2_{j}_1_-1', f'v3_{j}_1_0', f'v3_{j}_1_1', f'def_{j}',
                     f'm_{j}_2_1', f'm_{j}_4_3', f'm_{j}_4_1', f'm_{j}_8_7', f'm_{j}_16_11', f'm_{j}_3_0']
        base += ['ds_0_2', 'ds_0_3', 'ds_0_6', 'nd_0_3', 'Ls_0_1_1', 'gate_0_4_3*v2_0_1_1', 'gate_0_2_1*L0']
        return base
    base = ['L0', 'L1', 'L2', 'one', 'Ls_0_1_1', 'Ls_0_2_1']
    for j in range(2):
        base += [f'v2_{j}_1_0', f'v2_{j}_1_1', f'v3_{j}_1_0', f'v3_{j}_1_1', f'v3_{j}_2_1', f'm_{j}_2_1', f'm_{j}_3_1',
                 f'm_{j}_6_3', f'm_{j}_6_5', f'm_{j}_6_0', f'm_{j}_6_2']
    base += ['gate_0_3_1*Ls_0_2_1', 'gate_0_3_1*v3_0_2_1', 'gate_0_2_1*v2_0_1_1', 'gate_0_2_1*v3_0_1_1', 'ds_0_3', 'ds_0_2']
    return base

SEEDS = [  # generation 0, identical for every map
    {'name': 'seed_log', 'comps': [{'L0': 1}]},
    {'name': 'seed_neglog', 'comps': [{'L0': -1}]},
    {'name': 'seed_v2', 'comps': [{'v2_0_1_0': 1}]},
    {'name': 'seed_log_v2', 'comps': [{'L0': 1, 'v2_0_1_0': 0.1}]},
    {'name': 'seed_log_v3', 'comps': [{'L0': 1, 'v3_0_1_0': 0.1}]},
    {'name': 'seed_ds2', 'comps': [{'ds_0_2': 1}]},
    {'name': 'seed_ds3', 'comps': [{'ds_0_3': 1}]},
    {'name': 'seed_ds6', 'comps': [{'ds_0_6': 1}]},
    {'name': 'seed_nd3', 'comps': [{'nd_0_3': 1}]},
    {'name': 'seed_L1', 'comps': [{'L1': 1}]},
    {'name': 'seed_L0L1', 'comps': [{'L0': 1, 'L1': 1}]},
    {'name': 'seed_lex_v2_log', 'comps': [{'v2_0_1_0': -1}, {'L0': 1}]},
]

def mutate(prog, elite, voc, rng):
    p = copy.deepcopy(prog); p['comps'] = [dict(c) for c in p['comps']]
    op = rng.choice(['coef', 'coef', 'add', 'del', 'comp', 'swap', 'cross'])
    ci = rng.randrange(len(p['comps']))
    c = p['comps'][ci]
    if op == 'coef' and c:
        f = rng.choice(list(c)); w = coef(c[f])
        c[f] = w * math.exp(rng.gauss(0, 0.3)) if rng.random() < 0.6 else w + rng.gauss(0, 0.05)
    elif op == 'add' and len(c) < 6:
        c[rng.choice(voc)] = rng.choice([1, -1]) * rng.choice([0.01, 0.03, 0.06, 0.1, 0.2, 0.5, 1.0])
    elif op == 'del' and len(c) > 1:
        del c[rng.choice(list(c))]
    elif op == 'comp' and len(p['comps']) < 3:
        p['comps'].insert(rng.randrange(len(p['comps']) + 1), {rng.choice(voc): rng.choice([1, -1])})
    elif op == 'swap' and len(p['comps']) > 1:
        i, j = rng.sample(range(len(p['comps'])), 2); p['comps'][i], p['comps'][j] = p['comps'][j], p['comps'][i]
    elif op == 'cross' and len(elite) > 1:
        other = rng.choice(elite)['prog']; oc = rng.choice(other['comps'])
        p['comps'][ci] = dict(oc)
    else:
        c[rng.choice(voc)] = rng.choice([1, -1]) * rng.choice([0.03, 0.1, 0.3, 1.0])
    p['name'] = f"gp({prog['name']}:{op})"
    return p

def analyse_failures(prog, S, mp):
    """where do the failing steps sit?  residues mod 64 and mod 9, branch, valuations."""
    dec = S.score(prog); fail = ~dec
    nf = int(fail.sum())
    if nf == 0: return {'nfail': 0}
    U = S.U[fail]
    Ui = np.array([int(x) % (1 << 12) for x in U]) if U.dtype == object else (U % (1 << 12))
    out = {'nfail': nf, 'frac': nf / S.n}
    for mod in (8, 64):
        vals, cnts = np.unique(Ui % mod, return_counts=True)
        allv = np.array([int(x) % mod for x in S.U]) if S.U.dtype == object else S.U % mod
        av, ac = np.unique(allv, return_counts=True); base = dict(zip(av.tolist(), ac.tolist()))
        top = sorted(zip(cnts.tolist(), vals.tolist()), reverse=True)[:4]
        out[f'mod{mod}'] = [(int(v), int(c), round(c / max(1, base.get(int(v), 1)), 4)) for c, v in top]
        # concentration: share of failures in the top class vs that class's share of all steps
    U9 = np.array([int(x) % 9 for x in U])
    vals, cnts = np.unique(U9, return_counts=True); out['mod9'] = dict(zip(vals.tolist(), cnts.tolist()))
    if mp.kind == 'G':
        V = S.V[fail]
        v2n = np.array([v2_int(int(x)) for x in V[:20000]])
        out['v2_next_hist'] = dict(zip(*[a.tolist() for a in np.unique(v2n, return_counts=True)]))
        br = np.array([int(x) % 8 for x in U]); out['branch101_frac'] = float((br == 0).mean())
    else:
        V = S.V[fail]
        v = np.array([v2_int(int(x) + 1) for x in U[:20000]])
        out['v2(n+1)_hist'] = dict(zip(*[a.tolist() for a in np.unique(v, return_counts=True)]))
    return out

def evaluate(prog, mp, S, D, amax):
    t = time.time()
    s_small = float(S.score(prog).mean()); s_deep = float(D.score(prog).mean())
    sym = None; bits = 0.0; proved = False
    if amax and sym_capable(prog):
        r = sym_verify(prog, mp, Amax=amax, max_classes=20000)
        if r['dom'] > 0:
            frac = r['proved'] / r['dom']
            bits = amax if frac >= 1 else min(amax, -math.log2(max(1e-300, 1 - frac)))
            proved = (frac >= 1 and not r['unresolved'] and not r['failed'])
        sym = {'proved_frac': r['proved'] / r['dom'] if r['dom'] else 0, 'n_unres': len(r['unresolved']),
               'unres': [(int(a), int(b), c) for a, b, c in r['unresolved'][:6]], 'n_failed': len(r['failed']),
               'failed': [(int(a), int(b)) for a, b in r['failed'][:6]], 'nclass': r['nclass']}
    full = False
    score = 0.4 * s_small + 0.6 * s_deep + (0.5 * bits / amax if amax else 0)
    if proved and s_small == 1.0:
        score += 10; full = True
    return {'s_small': s_small, 's_deep': s_deep, 'bits': bits, 'proved': full, 'sym': sym, 'score': score, 'secs': time.time() - t}

def main():
    mname, gen = sys.argv[1], int(sys.argv[2])
    llm_file = None; n_gp = 8; arm = 'llm'
    args = sys.argv[3:]
    i = 0
    while i < len(args):
        if args[i] == '--gp': n_gp = int(args[i + 1]); i += 2
        elif args[i] == '--arm': arm = args[i + 1]; i += 2
        else: llm_file = args[i]; i += 1
    mp = MAPS[mname]; amax = AMAX[mp.kind]
    tag = f"{mname}_{arm}"
    popf = os.path.join(OUT, f"{tag}_pop.json"); logf = os.path.join(OUT, f"{tag}_log.jsonl"); txtf = os.path.join(OUT, f"{tag}_log.txt")
    rng = random.Random(1000 * gen + hash(tag) % 997)
    S = small_steps(mp, N_SMALL)
    D = deep_steps(mp, 300, 40 if mp.kind == 'G' else 60, random.Random(12345))
    elite = json.load(open(popf)) if (os.path.exists(popf) and gen > 0) else []
    cands = []
    if gen == 0:
        cands = [(copy.deepcopy(p), 'seed') for p in SEEDS]
    else:
        if llm_file and arm == 'llm':
            for p in json.load(open(llm_file)): cands.append((p, 'llm'))
        voc = vocab(mp.kind)
        for k in range(n_gp):
            par = elite[min(len(elite) - 1, int(abs(rng.gauss(0, 2))))]['prog']
            cands.append((mutate(par, elite, voc, rng), 'gp'))
    lines = []
    results = []
    for prog, origin in cands:
        try:
            ev = evaluate(prog, mp, S, D, amax)
        except Exception as ex:
            ev = {'score': -1, 'error': repr(ex)[:200], 's_small': 0, 's_deep': 0, 'bits': 0, 'proved': False, 'sym': None}
        rec = {'gen': gen, 'origin': origin, 'prog': prog, **ev}
        results.append(rec)
        with open(logf, 'a') as fh: fh.write(json.dumps(rec) + "\n")
    allp = elite + results
    # dedupe by program text
    seen = set(); uniq = []
    for r in sorted(allp, key=lambda r: -r['score']):
        key = json.dumps(r['prog']['comps'], sort_keys=True)
        if key in seen: continue
        seen.add(key); uniq.append(r)
    elite = uniq[:ELITE]
    json.dump(elite, open(popf, 'w'))
    lines.append(f"=== {tag} generation {gen}: {len(results)} candidates ({sum(1 for r in results if r['origin']=='llm')} llm, "
                 f"{sum(1 for r in results if r['origin']=='gp')} gp, {sum(1 for r in results if r['origin']=='seed')} seed)")
    for r in sorted(results, key=lambda r: -r['score']):
        sy = r.get('sym') or {}
        lines.append(f"  [{r['origin']:4s}] score {r['score']:7.4f} small {r['s_small']:.6f} deep {r['s_deep']:.4f} bits {r['bits']:5.1f} "
                     f"proved {r['proved']}  {r['prog']['name'][:40]:40s} {json.dumps(r['prog']['comps'])[:150]}"
                     + (f"  ERR {r['error']}" if 'error' in r else ""))
    lines.append(f"  elite: " + " | ".join(f"{e['prog']['name'][:30]} {e['score']:.4f}" for e in elite))
    best = elite[0]
    lines.append(f"  best sym: {json.dumps(best.get('sym'))[:400]}")
    fa = analyse_failures(best['prog'], S, mp); fd = analyse_failures(best['prog'], D, mp)
    lines.append(f"  best failures (small): {json.dumps(fa)[:500]}")
    lines.append(f"  best failures (deep):  {json.dumps(fd)[:500]}")
    txt = "\n".join(lines)
    print(txt)
    with open(txtf, 'a') as fh: fh.write(txt + "\n")

if __name__ == "__main__":
    main()
