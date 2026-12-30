# cubes.py (agent "sweep", 24 Dec 2026): cube-and-conquer for ONE stage of YAH's stagewise search.
# Builds the stage CNF with YAH's own encoder (prover/main.py:encode, natural matrices, -any semantics), then
#  * splits it into cubes: cube j forces top rule j to be strictly decreasing (unit clause on YAH's aux literal
#    ('>', l, r)); the disjunction of the cubes is exactly YAH's "-any" stage;  optional 2nd-level split on the
#    value of the first-row entry M_top[0][0] (0 / 1 / >= 2);
#  * adds symmetry breaking: coordinates 1..d-1 can be permuted simultaneously in all matrices/vectors without
#    changing any constraint (only coordinate 0 is special), so WLOG the first row of the top symbol's matrix is
#    nonincreasing on 1..d-1 (order encoding: value(x) >= value(y) iff y_i -> x_i for all bits i);
#  * solves the cubes in parallel with kissat/cadical (hard wall limit each).
# All cubes UNSAT => no natural (d, rw) interpretation can remove ANY rule at this stage (complete negative).
# Usage: python3 cubes.py SRS d rw solver per_cube_limit parallel [split2] [removed_rules_file]
import sys, os, time, subprocess, signal, json, tempfile, argparse
sys.path.insert(0, '/home/user/work/prover')
import rules as R
import main as YM

def build(srsfile, d, rw, drop=()):
    sysm = R.parserules(srsfile, False)
    if drop:
        sysm.rules = [r for r in sysm.rules if ''.join(r.left) + ' -> ' + ''.join(r.right) not in drop]
        sysm.symbols = set((x,) for xs in ((r.left + r.right) for r in sysm.rules) for x in xs)
    class A: pass
    a = A(); a.interpretation = 'natural'; a.negwidth = 0; a.dimension = d; a.resultwidth = rw - 1
    a.removeany = True; a.inputwidth = None; a.marktop = None; a.markbot = None
    E = YM.encode(sysm, a)
    return sysm, E

def sym_break(E, sysm, d):
    top = [r for r in sysm.rules if r.strict]
    tsym = (top[0].left[0],)          # after reversal every top rule starts with the top symbol ('d')
    W = E.width
    for j in range(1, d - 1):
        for i in range(W):
            # M[0][j+1] > i  ->  M[0][j] > i
            E.add((-E.index(('M', tsym, 0, j + 1, i)), E.index(('M', tsym, 0, j, i))))
    return tsym

def write_cnf(E, extra, path):
    with open(path, 'w') as f:
        f.write('p cnf %d %d\n' % (len(E.variables), len(E.clauses) + len(extra)))
        for c in E.clauses: f.write(' '.join(map(str, c)) + ' 0\n')
        for c in extra: f.write(' '.join(map(str, c)) + ' 0\n')

def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('srs'); ap.add_argument('d', type=int); ap.add_argument('rw', type=int)
    ap.add_argument('solver'); ap.add_argument('limit', type=float); ap.add_argument('par', type=int)
    ap.add_argument('--split2', action='store_true'); ap.add_argument('--drop', default='')
    ap.add_argument('--only', default=''); ap.add_argument('--tag', default='')
    ap.add_argument('--nosym', action='store_true')
    a = ap.parse_args()
    drop = [x.strip() for x in a.drop.split(';') if x.strip()]
    t0 = time.time()
    sysm, E = build(a.srs, a.d, a.rw, drop)
    tsym = None if a.nosym else sym_break(E, sysm, a.d)
    top = [r for r in sysm.rules if r.strict]
    cubes = []
    for r in top:
        lit = E.index(('>', r.left, r.right))
        name = ''.join(r.left) + '->' + ''.join(r.right)
        if a.split2:
            m00 = lambda i: E.index(('M', (r.left[0],), 0, 0, i))
            cubes += [(name + '|M00=0', [[lit], [-m00(0)]]), (name + '|M00=1', [[lit], [m00(0)], [-m00(1)]]),
                      (name + '|M00>=2', [[lit], [m00(1)]])]
        else:
            cubes.append((name, [[lit]]))
    if a.only:
        cubes = [c for c in cubes if c[0] in a.only.split(',')]
    print('system %s d=%d rw=%d: %d vars %d clauses (+symbreak=%s), %d cubes, build %.1fs' % (
        os.path.basename(a.srs), a.d, a.rw, len(E.variables), len(E.clauses), not a.nosym, len(cubes), time.time() - t0), flush=True)
    os.makedirs('/home/user/work/cnf', exist_ok=True)
    paths = []
    for i, (nm, extra) in enumerate(cubes):
        p = '/home/user/work/cnf/%s_c%d.cnf' % (a.tag or 'x', i); write_cnf(E, extra, p); paths.append(p)
    # YAH's setting (prover/sat.py): negative initial phase, forced
    solver = {'kissat': ['/home/user/tools/kissat/build/kissat', '-q', '--phase=false', '--forcephase=true'],
              'cadical': ['/home/user/tools/cadical152/build/cadical', '-q', '--phase=false', '--forcephase=true']}[a.solver]
    queue = list(range(len(cubes))); running = {}; results = {}
    T0 = time.time()
    while queue or running:
        while queue and len(running) < a.par:
            i = queue.pop(0)
            out = open(paths[i] + '.out', 'w')
            running[i] = (subprocess.Popen(solver + [paths[i]], stdout=out, stderr=subprocess.STDOUT, start_new_session=True), time.time(), out)
        time.sleep(0.2)
        for i in list(running):
            p, ts, out = running[i]
            if p.poll() is None and time.time() - ts > a.limit:
                os.killpg(p.pid, signal.SIGKILL); p.wait()
                results[i] = ('TIMEOUT', time.time() - ts)
            elif p.poll() is not None:
                results[i] = ({10: 'SAT', 20: 'UNSAT'}.get(p.returncode, 'rc%d' % p.returncode), time.time() - ts)
            if i in results:
                out.close(); del running[i]
                print('  cube %-40s %-8s %7.1fs' % (cubes[i][0], results[i][0], results[i][1]), flush=True)
                if results[i][0] == 'SAT':
                    # decode the interpretation with YAH's decoder and verify it independently
                    model = [None] + [False] * len(E.variables)
                    for ln in open(paths[i] + '.out'):
                        if ln.startswith('v '):
                            for x in ln.split()[1:]:
                                x = int(x)
                                if x != 0 and abs(x) <= len(E.variables): model[abs(x)] = x > 0
                    from natural import NaturalDecoder
                    D = NaturalDecoder(E.full, sysm.symbols, E.variables, a.d, E.width, True, True)
                    interp = D.parseinterp(model)
                    rem = D.check(sysm, interp)
                    print('    verified by YAH decoder; strictly decreasing top rules:', [''.join(r.left) + '->' + ''.join(r.right) for r in rem], flush=True)
                    print('    interp:', json.dumps({s[0]: (interp[s][0].tolist(), interp[s][1].tolist()) for s in sorted(sysm.symbols)}), flush=True)
    summ = {}
    for i in results: summ[results[i][0]] = summ.get(results[i][0], 0) + 1
    print('summary:', summ, 'wall %.1fs' % (time.time() - T0), flush=True)
    for p in paths:
        try: os.remove(p)
        except OSError: pass

if __name__ == '__main__':
    main()
