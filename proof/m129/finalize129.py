"""Check the new M_3 points of the m = 129 push and write two_rise3_table_m129.json (with --write).
Values come from runs/m129/A_N.txt (fastM3, l0-outer loop) and runs/m129/B_N.txt (fastM3B, K1-outer loop); an optional
third value from runs/m129/m3p_N_<p>of<n>.txt (mr3_fast split run).  Every witness is checked with
proof/audit3/check_witness3.py.  With --interim, write only two_rise3_table_m129.json from the A values (for the
record run before B confirms them); --write needs A and B to agree and also writes the live two_rise3_table.json.
usage: finalize129.py [--write | --interim] N..."""
import sys, os, json, glob, subprocess, hashlib
ROOT = '/mnt/project-files/collatz/'
D = ROOT + 'runs/m129/'
write = '--write' in sys.argv
interim = '--interim' in sys.argv
Ns = [int(a) for a in sys.argv[1:] if not a.startswith('--')]
res, new = {}, {}


def witness(N, w):
    q = subprocess.run(['python3', '-I', ROOT + 'proof/audit3/check_witness3.py', str(N), w['M'],
                        w['k0'], w['l0'], w['k1'], w['l1'], w['k2'], w['a']], capture_output=True, text=True)
    return q.returncode == 0


for N in Ns:
    r = {}
    for tag in ('A', 'B'):
        p = D + f'{tag}_{N}.txt'
        if not os.path.exists(p):
            continue
        line = next(l for l in open(p) if l.startswith('M3 '))
        w = dict(t.split('=', 1) for t in line.split() if '=' in t)
        assert int(w['N']) == N
        r[tag] = int(w['M']); r[tag + '_sec'] = float(w['sec'])
        r[tag + '_witness'] = [int(w[k]) for k in ('k0', 'l0', 'k1', 'l1', 'k2')]
        r[tag + '_witness_ok'] = witness(N, w)
    parts = sorted(glob.glob(D + f'm3p_{N}_*of*.txt'))
    if parts:
        saved = sys.argv; sys.argv = ['x']
        sys.path.insert(0, ROOT + 'proof/ideas')
        import m3_grid as g
        sys.argv = saved
        ds = [g.parse(next(l for l in open(p) if l.startswith('N '))) for p in parts]
        n_of = int(parts[0].rsplit('of', 1)[1].split('.')[0])
        if len(ds) == n_of:
            d = max(ds, key=lambda d: d['M'])
            g.check_argmax(N, d['argmax'], d['M'])
            r.update(mr3=d['M'], mr3_sec=sum(x['sec'] for x in ds), mr3_parts=[x['M'] for x in ds])
    vals = [r[k] for k in ('A', 'B', 'mr3') if k in r]
    r['agree'] = len(set(vals)) == 1 and 'A' in r and 'B' in r and r['A_witness_ok'] and r['B_witness_ok']
    if r['agree'] or (interim and 'A' in r and r['A_witness_ok']):
        new[N] = r['A']
    res[N] = r
    print(N, r)
base = {int(k): v for k, v in json.load(open(ROOT + 'two_rise3_table_m128.json')).items()}
assert len(base) == 457
tab = dict(base); tab.update(new)
ks = sorted(tab)
mono = all(tab[a] <= tab[b] for a, b in zip(ks, ks[1:]))
print(f'table: {len(tab)} points, N = {ks[0]}..{ks[-1]}, nondecreasing {mono}, new {sorted(new)}')
assert mono
if write or interim:
    assert len(new) == len(Ns), 'not every point agrees' if write else 'a point has no checked A value'
    for path in (ROOT + 'two_rise3_table_m129.json',) + ((ROOT + 'two_rise3_table.json',) if write else ()):
        with open(path + '.tmp', 'w') as f:
            json.dump({str(k): tab[k] for k in ks}, f)
        os.replace(path + '.tmp', path)
        print(path, hashlib.sha256(open(path, 'rb').read()).hexdigest()[:16])
    if write:
        with open(ROOT + 'runs/m129_m3_points.json.tmp', 'w') as f:
            json.dump({str(k): v for k, v in res.items()}, f, indent=1)
        os.replace(ROOT + 'runs/m129_m3_points.json.tmp', ROOT + 'runs/m129_m3_points.json')
