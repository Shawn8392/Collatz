# brute-force check of dfs3 problems q, r, u, b for small L: least n >= 1 whose first L T-parities lie in the language
import sys
def T(x): return (3*x+1)//2 if x & 1 else x//2
LANG = {'q': {'101','110'}, 'r': {'100','110'}, 'u': {'100','101','110'}, 'b': {'100','101'}}
def ok(n, L, S):
    w = ''
    for _ in range(L): w += str(n & 1); n = T(n)
    for i in range(0, L, 3):
        blk = w[i:i+3]
        if len(blk) == 3:
            if blk not in S: return False
        else:
            if not any(b.startswith(blk) for b in S): return False
    return True
for prob in 'qrub':
    S = LANG[prob]; mins = []
    for L in range(1, 17):
        n = 1
        while not ok(n, L, S): n += 1
        mins.append(n)
    print(prob, mins)
