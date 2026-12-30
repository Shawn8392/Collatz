"""Placement driver (agent m125-push): for (m, K), compute the 2-step lookups of the chain at the given round's X0,
and call add_points.py (one point at a time, in j order) for every chosen j whose lookup has no exact table point.
Repeats until all chosen lookups have exact points.  usage: place.py m K jlist [--round=1] [--threads=2] [--dry]"""
import sys, subprocess, time
sys.path.insert(0, '/home/user/m125')
import model as md
m, K = int(sys.argv[1]), int(sys.argv[2])
J = [int(x) for x in sys.argv[3].split(',')]
rnd = int(next((a.split('=')[1] for a in sys.argv[1:] if a.startswith('--round=')), 1))
thr = next((a.split('=')[1] for a in sys.argv[1:] if a.startswith('--threads=')), '2')
dry = '--dry' in sys.argv
for it in range(100):
    md.setup()
    how, out = md.x0_rounds(m, K)
    X0 = out[min(rnd, len(out) - 1)][0]
    L, G = md.lookups_used(X0, m, 131072, 10 ** 9)
    Lj = dict(L)
    todo = [j for j in J if j in Lj and Lj[j] not in md.v.MTAB]
    print(time.strftime('%H:%M:%S'), f"it {it}: {how}, rounds {[(round(x / 2**64, 4), round(s, 4)) for x, s in out]}; "
          f"lookups {[(j, Lj.get(j)) for j in J]}; todo {[(j, Lj[j]) for j in todo]}", flush=True)
    if not todo or dry:
        break
    N = Lj[todo[0]]
    t = time.time()
    p = subprocess.run(['python3', '-I', '/mnt/project-files/collatz/proof/fastM/add_points.py', str(N), f'--threads={thr}'],
                       capture_output=True, text=True)
    print(p.stdout.strip(), f"[{time.time() - t:.0f} s, rc {p.returncode}]", flush=True)
    if p.returncode != 0:
        print(p.stderr[-2000:], flush=True)
        sys.exit(1)
