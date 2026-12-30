"""Negative side of 3x+1 under Chamberland's real interpolation: classify where critical points go."""
import sys
sys.argv = ['x', '5']
import os
exec(open(os.path.join(os.path.dirname(os.path.abspath(__file__)), 'realext.py')).read().split("N = int(sys.argv[1])")[0])
f, fp = make(3, 1)
from collections import Counter
cnt = Counter(); examples = {}
for n in range(-3, -401, -1):
    x = crit_near(fp, n, 3, 1)
    for t in range(2500):
        x = f(x)
        if abs(x) > 1e40: break
    if abs(x) > 1e40: key = 'escape'
    elif abs(x) < 1e-20: key = 'fixed point 0'
    else:
        pts = [x]; y = f(x); p = None
        for k in range(1, 80):
            if abs(y - x) < mp.mpf(10) ** -25: p = k; break
            pts.append(y); y = f(y)
        if p is None: key = 'no period <= 80'
        else:
            mind = min(abs(v - mp.nint(v)) for v in pts[:p])
            key = 'period %d cycle, min %s, %s' % (p, mp.nstr(min(pts[:p]), 6), 'INTEGER' if mind < 1e-20 else 'non-integer (dist to Z >= %s)' % mp.nstr(mind, 2))
    cnt[key] += 1
print('NEGFATE'); [print('NEG %d  %s' % (v, k)) for k, v in cnt.most_common()]
