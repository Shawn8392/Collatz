# runner.py (agent "sweep", 24 Dec 2026)
# Resumable job queue around Yolcu-Aaronson-Heule's prover (github.com/emreyolcu/rewriting-collatz, prover/main.py,
# copied to /home/user/work/prover with one patch: random.randint(0, 1e9) -> randint(0, 10**9) for Python 3.13).
# Each job = (statement, interpretation, dimension d, result width rw).  The prover does YAH's stagewise
# relative-top-termination search (-any: each stage must strictly orient at least one remaining top rule).
# Each job runs in its own process group with a hard wall limit; results are appended to a JSONL file.
# Usage: python3 runner.py JOBFILE RESULTFILE WALL_BUDGET_S [PARALLEL]
import sys, os, json, time, subprocess, signal, re

WORK = '/home/user/work'
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from family import srs_T

def parse_log(txt):
    stages = len(re.findall(r'^SAT \(Attempt', txt, re.M))
    unsat = re.search(r'^UNSAT \(([\d.]+) s\)', txt, re.M)
    qed = '\nQED' in txt or txt.startswith('QED')
    cnf = re.findall(r'CNF: (\d+) variables, (\d+) clauses', txt)
    removed = re.findall(r'Relatively top-terminating rules:\n((?:  .*\n)+)', txt)
    return dict(stages=stages, qed=qed, unsat=bool(unsat), cnf_first=cnf[0] if cnf else None,
                removed=[r.strip().split('\n  ') for r in removed])

def start_job(job):
    name = job['id']
    os.makedirs(WORK + '/srs', exist_ok=True); os.makedirs(WORK + '/logs', exist_ok=True)
    srs = '%s/srs/%s.srs' % (WORK, job['stmt'])
    if not os.path.exists(srs):
        open(srs, 'w').write(srs_T(job['k'], job['S']))
    log = open('%s/logs/%s.log' % (WORK, name), 'w')
    cmd = ['python3', '-W', 'ignore', 'prover/main.py', srs, '-i', job['interp'], '-d', str(job['d']), '-rw', str(job['rw']),
           '-any', '-work', str(job.get('workers', 1)), '--printascii', '-sol', job.get('solver', 'cadical')]
    p = subprocess.Popen(cmd, cwd=WORK, stdout=log, stderr=subprocess.STDOUT, start_new_session=True)
    return p, log, time.time()

def finish(job, p, log, t0, killed):
    log.close()
    dt = time.time() - t0
    txt = open('%s/logs/%s.log' % (WORK, job['id'])).read()
    info = parse_log(txt)
    if info['qed'] and p.returncode == 19:
        res = 'PROVED'
    elif info['unsat']:
        res = 'UNSAT@stage%d' % (info['stages'] + 1)
    elif killed:
        res = 'TIMEOUT@stage%d' % (info['stages'] + 1)
    else:
        res = 'ERROR(rc=%s)' % p.returncode
    out = dict(job); out.update(result=res, seconds=round(dt, 2), stages_done=info['stages'], cnf_stage1=info['cnf_first'],
                                removed=info['removed'])
    return out

def main():
    jobfile, resfile, budget = sys.argv[1], sys.argv[2], float(sys.argv[3])
    par = int(sys.argv[4]) if len(sys.argv) > 4 else 4
    jobs = [json.loads(l) for l in open(jobfile) if l.strip()]
    done = set()
    if os.path.exists(resfile):
        done = set(json.loads(l)['id'] for l in open(resfile) if l.strip())
    todo = [j for j in jobs if j['id'] not in done]
    T0 = time.time(); running = []
    while todo or running:
        # launch
        while todo and len(running) < par:
            j = todo[0]
            if time.time() - T0 + j['limit'] > budget:
                break
            todo.pop(0); p, log, t0 = start_job(j); running.append((j, p, log, t0))
        if not running:
            break
        time.sleep(0.2)
        still = []
        for (j, p, log, t0) in running:
            killed = False
            if p.poll() is None and time.time() - t0 > j['limit']:
                try: os.killpg(p.pid, signal.SIGKILL)
                except ProcessLookupError: pass
                p.wait(); killed = True
            if p.poll() is not None:
                r = finish(j, p, log, t0, killed)
                with open(resfile, 'a') as f: f.write(json.dumps(r) + '\n')
                print('%-40s %-16s %7.1fs stages=%d' % (j['id'], r['result'], r['seconds'], r['stages_done']), flush=True)
            else:
                still.append((j, p, log, t0))
        running = still
    print('remaining jobs:', len(todo), ' wall used: %.0fs' % (time.time() - T0))

if __name__ == '__main__':
    main()
