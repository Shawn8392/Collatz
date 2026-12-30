"""Results table of the proof tab (Section 6) for m <= 129: the plain driver's log(s) given as arguments, then
verify_part.py's per-part summaries, first runs/m128/verify_part_m<m>_<p>of<n>.json (m <= 128 on the m = 128 tables), then
runs/m129/ (m = 129, and any m rerun on the m = 129 tables), a later folder replacing an earlier one for the same m."""
import re, json, glob, sys
R = '/mnt/project-files/collatz/runs/'
pat = re.compile(r'm = +(\d+): K < ([\d.e+]+),\s+(\d+) candidates: (\d+) by the chain sum \(largest sum/K ([\d.]+)\), '
                 r'(\d+) by the sharper least-member bound \(largest bound/2\^71 ([\d.]+)\); (\d+) after lowering')
d = {}
for f in sys.argv[1:]:
    for line in open(f):
        mm = pat.search(line)
        if mm:
            g = mm.groups()
            d[int(g[0])] = dict(U=float(g[1]), c=int(g[2]), s=int(g[3]), smax=float(g[4]), b=int(g[5]), bmax=float(g[6]), low=int(g[7]))
parts, src = {}, {}
for sub in ('m128', 'm129'):
    here = {}
    for p in glob.glob(R + sub + '/verify_part_m*_*of*.json'):
        s = json.load(open(p)); here.setdefault(s['m'], []).append(s)
    for m, ss in here.items():
        parts[m] = ss; src[m] = sub
for m, ss in parts.items():
    n = ss[0]['nparts']
    assert len(ss) == n and sorted(x['part'] for x in ss) == list(range(n)), m
    assert all(not x['not_ruled_out'] for x in ss), m
    d[m] = dict(U=float(ss[0]['U']), c=sum(x['candidates'] for x in ss), s=sum(x['chain_sum'] for x in ss),
                smax=max(x['max_sum_over_K'] for x in ss), b=sum(x['smallest_member'] for x in ss),
                bmax=max(x['max_bound_over_2^71'] for x in ss), low=sum(x['after_lowering'] for x in ss),
                sec=sum(x['sec'] for x in ss), nparts=n)
def u(x):
    a, e = f"{x:.1e}".split('e')
    return f"{a}e{int(e)}"
rows = ['| m | Ceiling U(m) for K | Candidates | Ruled out by chain sum | Ruled out by smallest member | Largest sum / K | Largest n\\_0 bound / 2^71 |',
        '| --- | --- | --- | --- | --- | --- | --- |',
        '| 1 to 81 | at most 2.9e18 | 0 | – | – | – | – |',
        '| 82 to 85 | 4.6e18 to 1.8e19 | 1 each | all | 0 | 0.000 | – |',
        '| 86 to 90 | 2.9e19 to 1.9e20 | 26 | all | 0 | 0.000 | – |']
assert all(d[m]['c'] == 1 for m in range(82, 86)) and sum(d[m]['c'] for m in range(86, 91)) == 26
tot = [0, 0, 0, 0]; ws = (0, 0); wb = (0, 0)
for m in range(82, max(d) + 1):
    x = d[m]
    assert x['c'] == x['s'] + x['b'], m
    tot[0] += x['c']; tot[1] += x['s']; tot[2] += x['b']; tot[3] += x['low']
    ws = max(ws, (x['smax'], m)); wb = max(wb, (x['bmax'], m))
    if m >= 91:
        rows.append(f"| {m} | {u(x['U'])} | {x['c']:,} | {x['s']:,} | {x['b']} | {x['smax']:.3f} | {('%.3f' % x['bmax']) if x['b'] else '–'} |")
print('\n'.join(rows))
print('TOTALS candidates %s, by sum %s, by smallest member %s, after lowering %s; worst sum %.3f at m=%d; worst bound %.3f at m=%d; m up to %d'
      % (f"{tot[0]:,}", f"{tot[1]:,}", f"{tot[2]:,}", tot[3], ws[0], ws[1], wb[0], wb[1], max(d)))
for m in sorted(parts):
    print('m', m, 'from', src[m], 'parts', d[m]['nparts'], 'sec', round(d[m]['sec']), 'after lowering', d[m]['low'])
