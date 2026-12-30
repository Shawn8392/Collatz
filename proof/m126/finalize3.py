"""Check the new M_3 points of the m = 126 push and write the M_3 table two_rise3_table_m126.json.
For each N: mr3_fast's value and argmax witness (rebuilt by the residue formula and iterated, m3_grid.check_argmax),
and, when present, indepM3's value and witness (check_witness3.py). usage: finalize3.py [--write] N..."""
import sys, os, re, json, subprocess, hashlib
ROOT = '/mnt/project-files/collatz/'
sys.argv_saved = sys.argv; sys.argv = ['x']
sys.path.insert(0, ROOT + 'proof/ideas')
import m3_grid as g
sys.argv = sys.argv_saved
write = '--write' in sys.argv
Ns = [int(a) for a in sys.argv[1:] if not a.startswith('--')]
res, new = {}, {}
for N in Ns:
    r = {}
    p = ROOT + f'runs/m126/m3_{N}.txt'
    if os.path.exists(p):
        line = next(l for l in open(p) if l.startswith('N '))
        d = g.parse(line)
        assert d['N'] == N
        n = g.check_argmax(N, d['argmax'], d['M'])
        r.update(fast=d['M'], argmax=d['argmax'], fast_sec=d['sec'], fast_witness_ok=True)
        new[N] = d['M']
    p = ROOT + f'runs/m126/i3_{N}.txt'
    if os.path.exists(p):
        line = next(l for l in open(p) if l.startswith('M3 '))
        w = dict(t.split('=', 1) for t in line.split() if '=' in t)
        assert int(w['N']) == N
        q = subprocess.run(['python3', '-I', ROOT + 'proof/audit3/check_witness3.py', str(N), w['M'],
                            w['k0'], w['l0'], w['k1'], w['l1'], w['k2'], w['a']], capture_output=True, text=True)
        r.update(indep=int(w['M']), indep_sec=float(w['sec']), indep_witness=[int(w[k]) for k in
                 ('k0', 'l0', 'k1', 'l1', 'k2')] + [w['a']], indep_witness_ok=(q.returncode == 0))
        if 'fast' in r:
            r['agree'] = r['fast'] == r['indep']
    res[N] = r
    print(N, r)
base = {int(k): v for k, v in json.load(open(ROOT + 'two_rise3_table_447.json')).items()}
assert len(base) == 447
tab = dict(base); tab.update(new)
ks = sorted(tab)
mono = all(tab[a] <= tab[b] for a, b in zip(ks, ks[1:]))
print(f'table: {len(tab)} points, N = {ks[0]}..{ks[-1]}, nondecreasing {mono}')
assert mono
if write:
    for path in (ROOT + 'two_rise3_table_m126.json', ROOT + 'two_rise3_table.json'):
        with open(path + '.tmp', 'w') as f:
            json.dump({str(k): tab[k] for k in ks}, f)
        os.replace(path + '.tmp', path)
        print(path, hashlib.sha256(open(path, 'rb').read()).hexdigest()[:16])
    with open(ROOT + 'runs/m126_m3_points.json.tmp', 'w') as f:
        json.dump({str(k): v for k, v in res.items()}, f, indent=1)
    os.replace(ROOT + 'runs/m126_m3_points.json.tmp', ROOT + 'runs/m126_m3_points.json')
