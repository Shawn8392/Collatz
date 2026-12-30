import sys
sys.path.insert(0, "/tmp/cc_scripts")
from tworise import residue
out = []
for N in list(range(20, 101)) + [120, 150, 200, 250, 300]:
    r, ra = residue(N)
    out.append((N, r, r-N, ra))
for N, r, d, ra in out:
    print(N, r, "excess", d, ra)
