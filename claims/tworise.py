import sys
def brute(N):
    best = 0; arg=None
    for n in range(1, 1<<N, 2):
        x = n; k1 = 0
        while x & 1:
            x = (3*x+1)>>1; k1 += 1
        while not x & 1:
            x >>= 1
        k2 = 0
        while x & 1:
            x = (3*x+1)>>1; k2 += 1
        if k1+k2 > best: best = k1+k2; arg = n
    return best, arg

def residue(N):
    best = 0; arg=None
    for k1 in range(1, N+1):
        A = (1 << (N-k1))  # a <= 2^(N-k1) ; n = 2^k1 a - 1 < 2^N  <=> a <= 2^(N-k1)
        # a odd, a < 2^(N-k1) + 1/2^k1 -> a <= 2^(N-k1) but a odd so a <= 2^(N-k1)-1 unless N==k1 (a=1)
        Amax = A - 1 if N > k1 else 1
        lmax = N + k1 + 2
        B = 2*N + 2*k1 + 10
        mod = 1 << B
        inv3k = pow(3, -k1, mod)
        for l1 in range(1, lmax+1):
            r = ((1 - (1 << l1)) * inv3k) % mod
            # need a ≡ r mod 2^(l1+t), a odd, 1<=a<=Amax ; max t>=1? (k2>=1 always since n' odd => k2>=1)
            # find max t with (r mod 2^(l1+t)) <= Amax  OR 2^(l1+t) <= Amax (then a = r mod ... exists?)
            t = 0
            while l1 + t + 1 <= B:
                j = l1 + t + 1
                rm = r % (1 << j)
                if rm <= Amax and rm >= 1:
                    t += 1
                else:
                    break
            # check: also requires that some a with exactly this residue exists, rm <= Amax ensures a=rm works
            if t >= 1 and k1 + t > best:
                best = k1 + t; arg = (k1, l1)
    return best, arg

if __name__ == "__main__":
    for N in range(2, 19):
        b, a = brute(N)
        r, ra = residue(N)
        print(N, "brute", b, a, "residue", r, ra, "OK" if b == r else "MISMATCH")
