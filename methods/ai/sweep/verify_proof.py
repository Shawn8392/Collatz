# verify_proof.py (agent "sweep"): independent re-check of a YAH-prover proof log (natural matrices).
# Parses every stage's printed interpretation [a]..[g] (ASCII), recomputes all rule interpretations with exact integer
# arithmetic, and checks YAH's conditions on the residual system of that stage:
#   every rule l -> r (weak or top): M_l >= M_r and v_l >= v_r entrywise;  removed top rules: (v_l)_0 > (v_r)_0;
#   all entries nonnegative.  Stage k's residual = original system minus rules removed at stages < k.
# Usage: python3 verify_proof.py SRS LOG
import sys, re
import numpy as np
sys.path.insert(0, '/home/user/work/prover')
import rules as R

def parse_interps(log, d):
    stages = []
    lines = log.split('\n')
    i = 0
    while i < len(lines):
        if lines[i].startswith('Natural: dimension %d' % d):
            interp = {}; i += 1
            while i < len(lines) and not lines[i].startswith('Relatively'):
                m = re.match(r'^\[([a-z])\]: (.*)$', lines[i])
                if m:
                    s = m.group(1); rows = [m.group(2)] + [lines[i + t][5:] for t in range(1, d)]
                    M = np.zeros((d, d), dtype=object); v = np.zeros(d, dtype=object)
                    for r, row in enumerate(rows):
                        # row = <bracket><entries><bracket>( x |   )  +  <bracket><v><bracket>
                        inner = row[1:1 + 2 * d - 1]
                        for c in range(d):
                            ch = inner[2 * c]
                            M[r, c] = 0 if ch == ' ' else int(ch)
                        vm = re.search(r'[/|\\](.)[/|\\]\s*$', row)
                        ch = vm.group(1); v[r] = 0 if ch == ' ' else int(ch)
                    interp[s] = (M, v); i += d
                else:
                    i += 1
            removed = []
            i += 1
            while i < len(lines) and lines[i].startswith('  '):
                removed.append(lines[i].strip()); i += 1
            stages.append((interp, removed))
        else:
            i += 1
    return stages

def ev(word, interp, d):
    M = np.identity(d, dtype=object); v = np.zeros(d, dtype=object)
    # [s1 s2 ... sn] = [s1] o ... o [sn]: M = M1...Mn, v = v1 + M1 v2 + M1 M2 v3 + ...
    for s in word:
        Ms, vs = interp[s]
        v = v + M.dot(vs); M = M.dot(Ms)
    return M, v

if __name__ == '__main__':
    srs, logf = sys.argv[1], sys.argv[2]
    log = open(logf).read()
    d = int(re.search(r'Natural: dimension (\d+)', log).group(1))
    system = R.parserules(srs, False)   # reversed automatically (->| rules)
    rules = [(''.join(r.left), ''.join(r.right), r.strict) for r in system.rules]
    stages = parse_interps(log, d)
    ok = True; remaining = list(rules)
    for k, (interp, removed) in enumerate(stages):
        bad = []
        for (l, r, strict) in remaining:
            Ml, vl = ev(l, interp, d); Mr, vr = ev(r, interp, d)
            if not ((Ml >= Mr).all() and (vl >= vr).all()): bad.append(('not weakly decreasing', l, r))
        rem = []
        for rr in removed:
            l, r = rr.split(' -> ')
            Ml, vl = ev(l, interp, d); Mr, vr = ev(r, interp, d)
            if not vl[0] > vr[0]: bad.append(('not strict', l, r))
            rem.append((l, r))
        assert all(any(x[0] == l and x[1] == r and x[2] for x in remaining) for l, r in rem), 'removed rule not in residual'
        remaining = [x for x in remaining if (x[0], x[1]) not in rem]
        print('stage %d: %d rules checked, removed %s, problems: %s' % (k + 1, len(remaining) + len(rem), rem, bad or 'none'))
        ok &= not bad
    left = [x for x in remaining if x[2]]
    print('strict rules left after last stage:', left)
    print('VERIFIED' if ok and not left else 'NOT VERIFIED')
