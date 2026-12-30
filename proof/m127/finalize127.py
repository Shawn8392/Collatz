"""Check the new M_3 points of the m = 127 push and write two_rise3_table_m127.json (with --write).
mr3_fast values come from runs/m127/m3_N.txt, or, for a split run, from runs/m127/m3p_N_<p>of<n>.txt (M3 = max over
the parts, witness from the part that attains it); indepM3 values from runs/m127/i3_N.txt. usage: finalize127.py [--write] N..."""
import sys, os, json, glob, subprocess, hashlib
ROOT = '/mnt/project-files/collatz/'
D = ROOT + 'runs/m127/'
saved = sys.argv; sys.argv = ['x']
sys.path.insert(0, ROOT + 'proof/ideas')
import m3_grid as g
sys.argv = saved
write = '--write' in sys.argv
Ns = [int(a) for a in sys.argv[1:] if not a.startswith('--')]
res, new = {}, {}
for N in Ns:
    r = {}
    files = [D + f'm3_{N}.txt'] if os.path.exists(D + f'm3_{N}.txt') else sorted(glob.glob(D + f'm3p_{N}_*of*.txt'))
    parts = []
    for p in files:
        line = next(l for l in open(p) if l.startswith('N '))
        d = g.parse(line); assert d['N'] == N
        parts.append(d)
    if parts:
        if 'of' in files[0]:
            n_of = int(files[0].rsplit('of', 1)[1].split('.')[0])
            assert len(parts) == n_of, (N, files)
        d = max(parts, key=lambda d: d['M'])
        g.check_argmax(N, d['argmax'], d['M'])
        r.update(fast=d['M'], argmax=d['argmax'], fast_sec=sum(x['sec'] for x in parts), fast_parts=len(parts),
                 fast_part_values=[x['M'] for x in parts], fast_witness_ok=True)
        new[N] = d['M']
    p = D + f'i3_{N}.txt'
    if os.path.exists(p):
        line = next(l for l in open(p) if l.startswith('M3 '))
        w = dict(t.split('=', 1) for t in line.split() if '=' in t)
        assert int(w['N']) == N
        q = subprocess.run(['python3', '-I', ROOT + 'proof/audit3/check_witness3.py', str(N), w['M'],
                            w['k0'], w['l0'], w['k1'], w['l1'], w['k2'], w['a']], capture_output=True, text=True)
        r.update(indep=int(w['M']), indep_sec=float(w['sec']),
                 indep_witness=[int(w[k]) for k in ('k0', 'l0', 'k1', 'l1', 'k2')] + [w['a']],
                 indep_witness_ok=(q.returncode == 0))
        if 'fast' in r:
            r['agree'] = r['fast'] == r['indep']
        elif '--indep-ok' in sys.argv and r['indep_witness_ok']:
            new[N] = r['indep']          # value from indepM3 alone (its witness checked); mr3_fast still to come
    res[N] = r
    print(N, {k: v for k, v in r.items() if k != 'indep_witness'})
base = {int(k): v for k, v in json.load(open(ROOT + 'two_rise3_table_m126.json')).items()}
assert len(base) == 451
tab = dict(base); tab.update(new)
ks = sorted(tab)
mono = all(tab[a] <= tab[b] for a, b in zip(ks, ks[1:]))
print(f'table: {len(tab)} points, N = {ks[0]}..{ks[-1]}, nondecreasing {mono}')
assert mono
if write:
    for path in (ROOT + 'two_rise3_table_m127.json', ROOT + 'two_rise3_table.json'):
        with open(path + '.tmp', 'w') as f:
            json.dump({str(k): tab[k] for k in ks}, f)
        os.replace(path + '.tmp', path)
        print(path, hashlib.sha256(open(path, 'rb').read()).hexdigest()[:16])
    with open(ROOT + 'runs/m127_m3_points.json.tmp', 'w') as f:
        json.dump({str(k): v for k, v in res.items()}, f, indent=1)
    os.replace(ROOT + 'runs/m127_m3_points.json.tmp', ROOT + 'runs/m127_m3_points.json')
