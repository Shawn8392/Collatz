"""indepM cross-check worker (agent m125-push).  Picks up, largest first, every point of two_rise_extra.json that is
not in two_rise_extra_m124.json, lies in [lo, hi], has no POINT line in any runs/audit_points_m125_*.log and is not
claimed by another worker (claim = file /home/user/m125/claims/<N> created with O_EXCL).  Runs audit_points.py on it
(one point per call, own log).  A DISAGREE/ERROR line writes /home/user/m125/DISAGREE and stops every worker.
STOP_<name> ends this worker.  usage: worker.py name lo hi"""
import glob, json, os, subprocess, sys, time
name, lo, hi = sys.argv[1], int(sys.argv[2]), int(sys.argv[3])
R = '/mnt/project-files/collatz/'
LOG = R + f'runs/audit_points_m125_{name}.log'
EXTRA, FROZEN = R + 'two_rise_extra.json', R + 'two_rise_extra_m124.json'
FLAG, CL = '/home/user/m125/DISAGREE', '/home/user/m125/claims/'
os.makedirs(CL, exist_ok=True)
for f in glob.glob(CL + '*'):                      # stale claims of this worker (after a restart)
    if open(f).read().strip() == name:
        os.remove(f)
frozen = set(json.load(open(FROZEN)))
while True:
    if os.path.exists(f'/home/user/m125/STOP_{name}'):
        break
    if os.path.exists(FLAG):
        sys.exit(2)
    done = {}
    for lg in glob.glob(R + 'runs/audit_points_m125_*.log'):
        for line in open(lg):
            w = line.split()
            if len(w) > 2 and w[0] == 'POINT':
                done[int(w[1])] = w[-1]
    bad = [(N, st) for N, st in done.items() if st != 'AGREE']
    if bad:
        with open(FLAG, 'a') as f:
            f.write(f'{name} {bad}\n')
        print(time.strftime('%H:%M:%S'), 'PROBLEM', bad, flush=True)
        sys.exit(2)
    try:
        tab = json.load(open(EXTRA))
    except Exception:                               # mid-rename on the network mount: retry
        time.sleep(5); continue
    todo = sorted((int(k) for k in tab if k not in frozen and lo <= int(k) <= hi and int(k) not in done
                   and not os.path.exists(CL + k)), reverse=True)
    N = None
    for c in todo:
        try:
            fd = os.open(CL + str(c), os.O_CREAT | os.O_EXCL | os.O_WRONLY)
            os.write(fd, name.encode()); os.close(fd); N = c; break
        except FileExistsError:
            continue
    if N is None:
        time.sleep(30)
        continue
    t = time.time()
    print(time.strftime('%H:%M:%S'), f'start {N}', flush=True)
    p = subprocess.run(['python3', '-I', 'audit_points.py', '--log', LOG, '--min', str(N), '--max', str(N)],
                       cwd='/home/user/audit_build/src', capture_output=True, text=True)
    out = p.stdout.strip().splitlines()
    print(time.strftime('%H:%M:%S'), f'done {N} rc {p.returncode} ({time.time() - t:.0f} s):', out[-2:], flush=True)
    if p.returncode != 0 or not any(l.startswith(f'POINT {N} ') and l.endswith(' AGREE') for l in out):
        with open(FLAG, 'a') as f:
            f.write(f'{name} {N} rc {p.returncode} {p.stdout[-800:]} {p.stderr[-800:]}\n')
        print(time.strftime('%H:%M:%S'), 'PROBLEM at', N, flush=True)
        sys.exit(2)
