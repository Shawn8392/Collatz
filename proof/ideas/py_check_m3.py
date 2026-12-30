import sys, time
sys.path.insert(0, '/mnt/project-files/collatz/proof/ideas')
from mr_residue import mr_residue
for N in [int(a) for a in sys.argv[1:]]:
    t = time.time()
    M, pairs, nodes = mr_residue(N, 3, want_pairs=True)
    print(f"python residue DFS: M3({N}) = {M}, pairs {sorted(pairs.items())[:6]}, nodes {nodes}, {time.time()-t:.1f} s", flush=True)
