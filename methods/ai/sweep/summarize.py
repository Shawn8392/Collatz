# summarize.py (agent "sweep"): results table from the JSONL job results.
# Per (statement, d): PROVED (rw, seconds, stages) if any width proved it; else UNSAT@stage1 if every width was
# UNSAT at stage 1 (complete negative for those boxes); else the furthest stage reached before timeout/UNSAT.
import json, sys
fam = json.load(open('/mnt/project-files/collatz/methods/ai/sweep/family.json'))
res = {}
for f in sys.argv[1:]:
    for l in open(f):
        if l.strip():
            r = json.loads(l); res.setdefault((r['stmt'], r['d']), []).append(r)
def cell(rs):
    if not rs: return '-'
    pr = [r for r in rs if r['result'] == 'PROVED']
    if pr:
        b = min(pr, key=lambda r: r['seconds'])
        return 'PROVED rw%d %.0fs (%d st)' % (b['rw'], b['seconds'], b['stages_done'])
    parts = []
    for r in sorted(rs, key=lambda r: r['rw']):
        t = r['result'].replace('TIMEOUT', 'TO').replace('@stage', '@s')
        parts.append('rw%d %s' % (r['rw'], t))
    return ', '.join(parts)
dims = sorted(set(d for (_, d) in res))
print('| statement | mod | role | h+ | ' + ' | '.join('d=%d' % d for d in dims) + ' |')
print('|---|---|---|---|' + '---|' * len(dims))
for row in fam:
    hp = 'none' if row['hplus'] is None else '%.4f' % row['hplus']
    print('| S=%s | %d | %s | %s | ' % ('{' + ','.join(map(str, row['S'])) + '}', 1 << row['k'], row['role'], hp) +
          ' | '.join(cell(res.get((row['stmt'], d), [])) for d in dims) + ' |')
# tallies
for role in ('control', 'positive'):
    rows = [r for r in fam if r['role'] == role]
    pv = [r for r in rows if any(x['result'] == 'PROVED' for d in dims for x in res.get((r['stmt'], d), []))]
    print('\n%s: %d statements, proved at some d<=%d: %d  (%s)' % (role, len(rows), max(dims) if dims else 0, len(pv), ', '.join(r['stmt'] for r in pv)))
