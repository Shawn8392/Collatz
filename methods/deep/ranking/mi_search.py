# Minimal search for natural matrix interpretations proving relative TOP termination (YAH-style, stepwise rule removal).
# Rules: "l ->| r" top rules (here: the dynamic rules, applied at the right end '.'), "l ->= r" weak rules (X and B).
# The system is reversed so that the top symbol 'd' (= '.') is leftmost; [s] = [s_1] o ... o [s_n], [s](x) = M_s x + v_s.
# Conditions (sufficient, entrywise, as in YAH Sec. 2.3.1): weak rules M_l >= M_r, v_l >= v_r; top rules only need the
# FIRST ROW (only the first component of the topmost vector matters): (M_l)_1 >= (M_r)_1, (v_l)_1 >= (v_r)_1, strict for
# removed rules.  Bounded domain: symbol entries <= win, every entry of every partial composition <= wres (YAH's widths).
# Alphabet (YAH repo): a=f (bin 0), b=t (bin 1), c='/', d='.', e,f,g = ternary 0,1,2.
import sys, time, itertools
import z3

def parse(text):
    top, weak = [], []
    for ln in text.strip().split('\n'):
        ln = ln.strip()
        if not ln: continue
        if '->|' in ln:
            l, r = [s.strip() for s in ln.split('->|')]; top.append((l, r))
        elif '->=' in ln:
            l, r = [s.strip() for s in ln.split('->=')]; weak.append((l, r))
    return top, weak

def search(top, weak, d, win, wres, timeout_s=300, bits=24, verbose=True, deadline=None):
    syms = sorted(set(''.join(l + r for l, r in top + weak)))
    rev = lambda s: s[::-1]
    top = [(rev(l), rev(r)) for l, r in top]; weak = [(rev(l), rev(r)) for l, r in weak]
    remaining = list(top); stages = []
    while remaining:
        tl = timeout_s if deadline is None else max(1, min(timeout_s, int(deadline - time.time())))
        s = z3.Solver(); s.set('timeout', tl * 1000)
        M = {c: [[z3.BitVec('M_%s_%d_%d' % (c, i, j), bits) for j in range(d)] for i in range(d)] for c in syms}
        V = {c: [z3.BitVec('v_%s_%d' % (c, i), bits) for i in range(d)] for c in syms}
        for c in syms:
            for i in range(d):
                s.add(z3.ULE(V[c][i], win))
                for j in range(d): s.add(z3.ULE(M[c][i][j], win))
        cache = {}
        def interp(w):
            if w in cache: return cache[w]
            if len(w) == 1:
                res = (M[w], V[w])
            else:
                Mt, Vt = interp(w[1:]); Mh, Vh = M[w[0]], V[w[0]]
                Mn = [[z3.simplify(sum(Mh[i][k] * Mt[k][j] for k in range(d))) for j in range(d)] for i in range(d)]
                Vn = [z3.simplify(sum(Mh[i][k] * Vt[k] for k in range(d)) + Vh[i]) for i in range(d)]
                for i in range(d):
                    s.add(z3.ULE(Vn[i], wres))
                    for j in range(d): s.add(z3.ULE(Mn[i][j], wres))
                res = (Mn, Vn)
            cache[w] = res; return res
        for l, r in weak:
            (Ml, Vl), (Mr, Vr) = interp(l), interp(r)
            for i in range(d):
                s.add(z3.UGE(Vl[i], Vr[i]))
                for j in range(d): s.add(z3.UGE(Ml[i][j], Mr[i][j]))
        strict = []
        for idx, (l, r) in enumerate(remaining):
            (Ml, Vl), (Mr, Vr) = interp(l), interp(r)
            for j in range(d): s.add(z3.UGE(Ml[0][j], Mr[0][j]))
            s.add(z3.UGE(Vl[0], Vr[0]))
            strict.append(z3.UGT(Vl[0], Vr[0]))
        s.add(z3.Or(strict))
        t0 = time.time(); res = s.check(); dt = time.time() - t0
        if res != z3.sat:
            if verbose: print('    stage %d: %s after %.1fs (d=%d win=%d wres=%d); remaining top rules %s' % (len(stages) + 1, res, dt, d, win, wres, remaining))
            return False, stages, remaining
        m = s.model()
        val = lambda e: m.eval(e, model_completion=True).as_long()
        removed = []
        for idx, (l, r) in enumerate(remaining):
            (Ml, Vl), (Mr, Vr) = interp(l), interp(r)
            if val(Vl[0]) > val(Vr[0]): removed.append((l, r))
        interp_vals = {c: ([[val(M[c][i][j]) for j in range(d)] for i in range(d)], [val(V[c][i]) for i in range(d)]) for c in syms}
        stages.append((removed, interp_vals))
        if verbose: print('    stage %d: SAT in %.1fs, removes %s' % (len(stages), dt, [(l[::-1], r[::-1]) for l, r in removed]))
        remaining = [x for x in remaining if x not in removed]
    return True, stages, []

X = '''ae ->= ea
af ->= eb
ag ->= fa
be ->= fb
bf ->= ga
bg ->= gb
ce ->= cb
cf ->= caa
cg ->= cab'''

def dyn_rules_T(k, allowed_odd):
    # T-trajectory system mod 2^k: even rule 'ad -> d' plus, for each allowed odd r mod 2^k,
    # bits(r).  ->  ternary(j) bits(s) .   where (3r+1)/2 = 2^{k-1} j + s
    B = lambda x, n: ''.join('b' if (x >> (n - 1 - i)) & 1 else 'a' for i in range(n))
    rules = ['ad ->| d']
    for r in allowed_odd:
        y = (3 * r + 1) // 2; j, s_ = divmod(y, 2 ** (k - 1))
        rules.append('%sd ->| %s%sd' % (B(r, k), 'efg'[j], B(s_, k - 1)))
    return '\n'.join(rules)

if __name__ == '__main__':
    which = sys.argv[1]
    if which == 'check_generator':
        print(dyn_rules_T(3, [1, 3, 5, 7]))   # must reproduce YAH collatz-T-odd-mod8 dynamic rules
        sys.exit()

def system_T(k, avoid):
    allowed = [r for r in range(1, 2 ** k, 2) if r not in avoid]
    return dyn_rules_T(k, allowed) + '\n' + X

def run_case(name, k, avoid, dims, win, wres, timeout_s, budget=1e9, bits=24):
    top, weak = parse(system_T(k, avoid))
    assert 4 * win * wres + win < 2 ** bits, 'bit-width too small: modular overflow possible'
    print('== %s: T mod %d avoiding odd classes %s; %d top rules, %d weak rules; bitvector width %d' % (name, 2 ** k, sorted(avoid), len(top), len(weak), bits))
    for d in dims:
        t0 = time.time()
        ok, stages, rem = search(top, weak, d, win, wres, timeout_s=timeout_s, deadline=time.time() + budget, bits=bits)
        print('  d=%d win=%d wres=%d -> %s (%d stages, %.1fs)' % (d, win, wres, 'PROOF FOUND' if ok else 'no proof (unsat or timeout at a stage)', len(stages), time.time() - t0))
        if ok:
            for si, (removed, iv) in enumerate(stages):
                print('    stage %d interpretation:' % (si + 1), {c: iv[c] for c in sorted(iv)})
            break
    sys.stdout.flush()

if __name__ == '__main__' and which == 'quick':
    run_case('sanity T-1mod4 (YAH: proved, h+=0)', 2, [1], [1, 2], 7, 63, 60)

if __name__ == '__main__' and which == 'case':
    # usage: case NAME k avoid(comma) dims(comma) win wres stage_timeout budget_per_dim
    name, k, avoid, dims, win, wres, to, bud = sys.argv[2:10]
    bits = int(sys.argv[10]) if len(sys.argv) > 10 else 24   # 12 suffices for d<=4, win=7, wres=63 (no wrap-around)
    run_case(name, int(k), [int(x) for x in avoid.split(',')], [int(x) for x in dims.split(',')], int(win), int(wres), int(to), float(bud), bits)
