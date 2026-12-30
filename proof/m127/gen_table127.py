"""Write the results table of the proof tab (Section 6) from the reruns on the final tables."""
import re
R = '/mnt/project-files/collatz/runs/'
pat = re.compile(r'm = +(\d+): K < ([\d.e+]+),\s+(\d+) candidates: (\d+) by the chain sum \(largest sum/K ([\d.]+)\), '
                 r'(\d+) by the sharper least-member bound \(largest bound/2\^71 ([\d.]+)\); (\d+) after lowering')
d = {}
for f in ['verify_cycles3_fast_final127_m1-124.log', 'verify_cycles3_fast_final127_m125.log', 'verify_cycles3_fast_final127_m126.log', 'verify_cycles3_fast_m127.log']:
    for line in open(R + f):
        mm = pat.search(line)
        if mm:
            d[int(mm.group(1))] = mm.groups()[1:]
def u(s):
    a, e = f"{float(s):.1e}".split('e')
    return f"{a}e{int(e)}"
rows = ['| m | Ceiling U(m) for K | Candidates | Ruled out by chain sum | Ruled out by smallest member | Largest sum / K | Largest n\\_0 bound / 2^71 |',
        '| --- | --- | --- | --- | --- | --- | --- |',
        '| 1 to 81 | at most 2.9e18 | 0 | – | – | – | – |',
        '| 82 to 85 | 4.6e18 to 1.8e19 | 1 each | all | 0 | 0.000 | – |',
        '| 86 to 90 | 2.9e19 to 1.9e20 | 26 | all | 0 | 0.000 | – |']
assert all(d[m][1] == '1' for m in range(82, 86)) and sum(int(d[m][1]) for m in range(86, 91)) == 26
tot = [0, 0, 0, 0]; worst_s = (0, 0); worst_b = (0, 0)
for m in range(82, 128):
    U, c, s, smax, b, bmax, low = d[m]
    tot[0] += int(c); tot[1] += int(s); tot[2] += int(b); tot[3] += int(low)
    worst_s = max(worst_s, (float(smax), m)); worst_b = max(worst_b, (float(bmax), m))
    if m >= 91:
        rows.append(f"| {m} | {u(U)} | {int(c):,} | {int(s):,} | {int(b)} | {smax} | {bmax if int(b) else '–'} |")
print('\n'.join(rows))
print('TOTALS candidates %s, by sum %s, by smallest member %s, after lowering %s; worst sum %s at m=%d; worst bound %s at m=%d'
      % (f"{tot[0]:,}", f"{tot[1]:,}", f"{tot[2]:,}", tot[3], worst_s[0], worst_s[1], worst_b[0], worst_b[1]))
