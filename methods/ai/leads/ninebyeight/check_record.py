# check_record.py: El Jaouhari's reported least x with L(x) = 54 (rStation 368, sec. 4), checked two ways:
# directly with phi(x) = ceil(9x/8) on D = 8Z u (8Z-1), and via the T-orbit of y = 2x - 5 (aligned blocks 101/110).
def T(n): return (3*n+1)//2 if n & 1 else n//2
def phi(x): return -((-9*x)//8)
def Lphi(x):
    L = 0
    while x % 8 in (0, 7):
        x = phi(x); L += 1
        if L > 10**4: return None
    return L
def Lblocks(y):          # number of aligned blocks in {101,110}, each followed by an odd number (start of next block)
    L = 0
    while True:
        w = []
        z = y
        for _ in range(3): w.append(z & 1); z = T(z)
        if w not in ([1,0,1],[1,1,0]) or (z & 1) == 0: return L
        L += 1; y = z
for x in (38633279397296859081032073729415, 699375836273377241496660550030784):
    y = 2*x - 5
    print(f"x = {x} (log2 = {x.bit_length()-1}+), L_phi(x) = {Lphi(x)}, y = 2x-5 = {y}, aligned {{101,110}} blocks of y = {Lblocks(y)}; "
          f"x/4^54 = {x/4**54:.4f}")
