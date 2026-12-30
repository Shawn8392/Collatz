import numpy as np, random, itertools
exec(open('cons6.py').read().split("for w in (1,2,3):")[0])
import time;t=time.time()
print("x3 w=4", run(4,lambda n:3*n,N=7000,maxdig=16,seed=2), round(time.time()-t,1),"s")
# 5n+1 analogue: x5 in base 10 is also a CA; sanity check same code for base 10? skip
