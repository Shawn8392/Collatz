/* brute.c -- M(N) by the definition (two_rise_brute): max over odd n < 2^N of k0 + v2(N(n) + 1).
   n + 1 = a 2^k0, peak = a 3^k0 - 1 < 2^(1.585 N + 1), so 128-bit arithmetic is exact for N <= 78.
   Usage: brute Nmax   (prints M(N) for N = 2..Nmax; cumulative over n, so one pass) */
#include <stdio.h>
#include <stdlib.h>
#include <stdint.h>
typedef unsigned __int128 u128;
static int ctz128(u128 x) { uint64_t lo = (uint64_t)x; return lo ? __builtin_ctzll(lo) : 64 + __builtin_ctzll((uint64_t)(x >> 64)); }
int main(int argc, char **argv) {
    int Nmax = atoi(argv[1]);
    if (Nmax > 40) { fprintf(stderr, "Nmax <= 40\n"); return 2; }
    u128 p3[64]; p3[0] = 1; for (int i = 1; i < 64; i++) p3[i] = p3[i - 1] * 3;
    int best = 0;
    for (int N = 1; N <= Nmax; N++) {
        uint64_t lo = N == 1 ? 1 : (1ULL << (N - 1)) + 1, hi = 1ULL << N;   /* new odd n in [2^(N-1), 2^N) */
        for (uint64_t n = lo; n < hi; n += 2) {
            int k0 = __builtin_ctzll(n + 1);
            u128 a = (n + 1) >> k0;
            u128 peak = a * p3[k0] - 1;
            int l = ctz128(peak);
            u128 n1 = peak >> l;
            int t = ctz128(n1 + 1);
            if (k0 + t > best) best = k0 + t;
        }
        if (N >= 2) printf("%d %d\n", N, best);
        fflush(stdout);
    }
    return 0;
}
