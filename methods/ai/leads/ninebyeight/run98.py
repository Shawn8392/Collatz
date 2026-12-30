import sys
sys.path.insert(0, "/mnt/project-files/collatz/methods/ai/leads/ninebyeight/")
from realside import summarize
from fractions import Fraction as Fr
import time
print("== 9/8 deterministic regime (sigma < 1/16): El Jaouhari's cascade 1/17, 9/145=0.0620690, 0.0624003, 0.0624562, ... -> 0.0624693")
for sg in sys.argv[2:]:
    t = time.time()
    summarize(9, 8, Fr(sg), int(sys.argv[1]), int(sys.argv[1]), label="9/8")
    print(f"      ({time.time()-t:.1f}s)", flush=True)
