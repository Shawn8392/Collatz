# residual.py (agent "sweep"): h+ of the RESIDUAL statement after each stage of every run.
# A rule removed at a stage is used only finitely often in any derivation, so the remaining problem is the variant in
# which its residue class is terminal too: S' = S u {classes of removed rules} ('da -> d' = all even classes).
# ranking.md predicts (lexicographic version of the spectral obstruction) that no stage can lower h+ while h+ > 0
# except by removing rules outside the positive-entropy expanding SCC. We record h+ before/after every stage.
import json, sys
sys.path.insert(0, '/mnt/project-files/collatz/methods/ai/sweep')
from family import hp_T

def rule_classes(rule, k):
    l = rule.split(' -> ')[0][::-1]          # stored reversed (top symbol first); undo
    assert l.endswith('d')
    bits = l[:-1]
    if bits == 'a':                           # context-free even rule
        return [r for r in range(0, 1 << k, 2)]
    assert len(bits) == k, rule
    return [int(bits.replace('a', '0').replace('b', '1'), 2)]

def trace(r):
    k = r['k']; S = set(r['S']); h0 = hp_T(sorted(S), k)[0]
    out = [h0]
    for stage in r['removed']:
        for rule in stage:
            S |= set(rule_classes(rule, k))
        out.append(hp_T(sorted(S), k)[0])
    return out

if __name__ == '__main__':
    rows = []
    for f in sys.argv[1:]:
        for l in open(f):
            if l.strip(): rows.append(json.loads(l))
    fmt = lambda h: 'none' if h is None else '%.4f' % h
    drops = []
    for r in rows:
        tr = trace(r)
        for a, b in zip(tr, tr[1:]):
            if a is not None and a > 1e-9 and (b is None or b < a - 1e-6):
                drops.append((r['id'], fmt(a), fmt(b)))
        print('%-36s %-15s h+ trace: %s' % (r['id'], r['result'], ' -> '.join(fmt(h) for h in tr)))
    print('\nstages that LOWERED a positive h+ (would contradict the lexicographic obstruction):', drops if drops else 'none')
