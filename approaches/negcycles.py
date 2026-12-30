# Verify negative-integer cycles of C(n)=3n+1 (odd), n/2 (even) and their residues mod 8.
def C(n):
    return 3*n+1 if n % 2 else n//2
def cycle_from(n, limit=1000):
    seen = []
    x = n
    for _ in range(limit):
        if x in seen:
            i = seen.index(x)
            return seen[i:]
        seen.append(x)
        x = C(x)
    return None
cycles = {}
for n in range(-1, -2000, -1):
    cyc = cycle_from(n)
    if cyc:
        key = min(cyc, key=abs) if False else max(cyc)  # canonical: largest (closest to 0)
        cycles[tuple(sorted(cyc))] = cyc
for cyc in cycles.values():
    start = max(cyc)
    i = cyc.index(start); cyc = cyc[i:] + cyc[:i]
    res = sorted(set(x % 8 for x in cyc))
    print(f"cycle len {len(cyc)} starting {start}: residues mod 8 visited {res}; avoids {sorted(set(range(8))-set(res))}")
# Also check the H map from YAH Conj 4.14: H(n)=3n/4 if n%4==0, (9n+1)/8 if n%8==7, else stop.
def H(n):
    if n % 4 == 0: return 3*n//4
    if n % 8 == 7: return (9*n+1)//8
    return None
mx = 0; arg = None
for n in range(1, 2_000_000):
    x = n; steps = 0
    while x is not None and steps < 10_000:
        x = H(x); steps += 1
    if x is not None:
        print("H-trajectory did not stop:", n); break
    if steps > mx: mx, arg = steps, n
print("max H-trajectory length below 2e6:", mx, "at n =", arg)
