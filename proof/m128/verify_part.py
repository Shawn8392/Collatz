"""Run proof/verify_cycles3_fast.py on one part of the candidates of one m: the lattice points (a, b) of its
candidate loop with b = PART (mod NPART).  The candidate loop is the driver's own candidates_iter, with only its
inner range stepped by NPART (made from its source text, checked to change exactly that line); everything else is the
driver's own code (run_m, rule_out, the tables).  The parts are disjoint and together give every candidate, because
(a, b) -> (K, P) is a bijection.
usage: verify_part.py m PART NPART [--extratable=PATH] [--m3table=PATH]
  prints the driver's lines for this part and writes runs/m128/verify_part_m<m>_<PART>of<NPART>.json"""
import sys, os, json, time, inspect
ROOT = '/mnt/project-files/collatz/'
sys.path.insert(0, ROOT + 'proof')
import verify_cycles3_fast as f
v = f.v
m, PART, NPART = int(sys.argv[1]), int(sys.argv[2]), int(sys.argv[3])
assert 0 <= PART < NPART
src = inspect.getsource(f.candidates_iter)
old = "        for b in range(blo, bhi + 1):\n"
assert src.count(old) == 1 and src.count("range(") == 3
src = src.replace(old, "        for b in range(blo + (PART - blo) % NPART, bhi + 1, NPART):\n")
src = src.replace("def candidates_iter(U, c):", "def candidates_iter_part(U, c):")
ns = dict(vars(f)); ns.update(PART=PART, NPART=NPART)
exec(src, ns)
f.candidates_iter = ns['candidates_iter_part']
opts = dict(a[2:].split("=", 1) for a in sys.argv[1:] if a.startswith("--") and "=" in a)
if "extratable" in opts:
    v.EXTRA = os.path.abspath(opts["extratable"])
if "m3table" in opts:
    v.M3TABLE = os.path.abspath(opts["m3table"])
v.load_table(extra=True)
v.load_m3()
t0 = time.time()
print(f"verify_part.py m = {m}, part {PART} of {NPART} (b = {PART} mod {NPART}); extra table: {os.path.basename(v.EXTRA)}; "
      f"M_3 table: {os.path.basename(v.M3TABLE)}")
print(f"M(N) table: {len(v.MN)} grid points, N <= {v.MN[-1]}; M_3(N) table: {len(v.M3N)} points, N = {v.M3N[0]}..{v.M3N[-1]}", flush=True)
s = f.run_m(m, m)
ok = not s["not_ruled_out"]
sec = time.time() - t0
print(f"{'PASS' if ok else 'FAIL'}: part {PART} of {NPART} of m = {m} ruled out ({s['candidates']} candidates; {sec:.0f} s; "
      f"{f.x0_fast.fallbacks} exact H**1024 fallbacks)", flush=True)
s.update(part=PART, nparts=NPART, sec=round(sec, 1), U=int(s["U"]))
path = ROOT + f"runs/m128/verify_part_m{m}_{PART}of{NPART}.json"
with open(path + ".tmp", "w") as fh:
    json.dump(s, fh, indent=1)
os.replace(path + ".tmp", path)
sys.exit(0 if ok else 1)
