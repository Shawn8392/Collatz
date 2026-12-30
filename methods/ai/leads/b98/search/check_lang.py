# check_lang.py: calibration of the kneading/automaton description of L_sigma against the exact interval DP
# (ninebyeight/realside.py, exact rationals, EXT extension steps), for sigma below and above c*.
import sys, time
sys.path.insert(0, "/mnt/project-files/collatz/methods/ai/leads/b98/search/")
sys.path.insert(0, "/mnt/project-files/collatz/methods/ai/leads/ninebyeight/")
from fractions import Fraction as Fr
from kneading import alpha_of
from lang import AC, patterns
import realside
N = 36
out = []
for sg in ["0.06", "9/145", "0.0624", "0.06245", "0.0624692", "0.06246925", "0.0624693", "0.0624696", "0.06248", "0.0625"]:
    s = Fr(sg); t = time.time()
    ex, _ = realside.run(9, 8, s, N, EXT=N)
    al = alpha_of(s, 400)
    ac = AC(patterns(al, 400))
    au = ac.counts(N)
    acl = AC(patterns(al, 400, lower=True)); al_ = acl.counts(N)
    same = all(a == b for a, b in zip(ex, au))
    first_diff = next((i + 1 for i in range(N) if ex[i] != au[i]), None)
    line = (f"sigma={sg:>11s}: exact DP counts n=1..{N} {'==' if same else '!='} automaton(F_400) counts"
            f"{'' if same else f' (first diff at n={first_diff}: {ex[first_diff-1]} vs {au[first_diff-1]})'}; lower F'_400 equal: {al_ == au}; "
            f"N({N}) = {ex[-1]}  ({time.time()-t:.1f}s)")
    print(line, flush=True); out.append(line)
open("/mnt/project-files/collatz/methods/ai/leads/b98/search/check_lang.txt", "w").write("\n".join(out) + "\n")
