# persist.py (agent "sweep"): long YAH-prover runs split into <9-minute chunks with stage persistence.
# Each task runs prover/main.py (-any) on the current residual system and writes the residual after every successful
# stage (-out).  The next chunk resumes from the residual, so finished stages are never lost; an unfinished SAT call is
# restarted (new seed) in the next chunk.  Log of every chunk is appended to /home/user/work/plogs/<tag>.log
# Usage: python3 persist.py WALL_S tag:srs:d:rw:workers [tag:srs:d:rw:workers ...]
import sys, os, time, subprocess, signal, shutil, json
WORK = '/home/user/work'
def main():
    wall = float(sys.argv[1]); tasks = [t.split(':') for t in sys.argv[2:]]
    os.makedirs(WORK + '/plogs', exist_ok=True); os.makedirs(WORK + '/resid', exist_ok=True)
    procs = []
    for tag, srs, d, rw, wk in tasks:
        res = '%s/resid/%s.srs' % (WORK, tag)
        if os.path.exists(res + '.QED'):
            print(tag, 'already QED'); continue
        if not os.path.exists(res):
            shutil.copy(srs, res)
        log = open('%s/plogs/%s.log' % (WORK, tag), 'a'); log.write('\n=== chunk start %s ===\n' % time.ctime()); log.flush()
        cmd = ['python3', '-W', 'ignore', 'prover/main.py', res, '-i', 'natural', '-d', d, '-rw', rw, '-any', '-work', wk,
               '--printascii', '-out', res + '.next']
        p = subprocess.Popen(cmd, cwd=WORK, stdout=log, stderr=subprocess.STDOUT, start_new_session=True)
        procs.append((tag, res, p, log, time.time()))
    T0 = time.time()
    while any(p.poll() is None for _, _, p, _, _ in procs) and time.time() - T0 < wall:
        time.sleep(0.5)
        for tag, res, p, log, t0 in procs:
            # adopt the residual as soon as a stage finished
            if os.path.exists(res + '.next') and os.path.getmtime(res + '.next') > os.path.getmtime(res):
                pass
    for tag, res, p, log, t0 in procs:
        killed = p.poll() is None
        if killed:
            os.killpg(p.pid, signal.SIGKILL); p.wait()
        log.close()
        txt = open('%s/plogs/%s.log' % (WORK, tag)).read().split('=== chunk start')[-1]
        nst = txt.count('\nSAT (Attempt')
        if '\nQED' in txt:
            open(res + '.QED', 'w').write(time.ctime()); state = 'QED'
        elif '\nUNSAT' in txt:
            state = 'UNSAT at current stage'
        else:
            state = 'TIMEOUT' if killed else 'rc=%s' % p.returncode
        if os.path.exists(res + '.next') and nst > 0:
            shutil.copy(res + '.next', res)
        strict = sum(1 for l in open(res) if '|->' in l)
        print('%-28s %-24s stages this chunk=%d, strict top rules left=%d, %.0fs' % (tag, state, nst, strict, time.time() - t0), flush=True)
if __name__ == '__main__':
    main()
