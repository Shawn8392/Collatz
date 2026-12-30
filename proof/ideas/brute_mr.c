/* Brute force M_r(N) for r = 2..5, N <= 32:
   M_r(N) = max over odd n < 2^N of k_0 + ... + k_{r-1}  (climbs along consecutive local minima).
   Also, for the sharper "joint" version, for each r and each S = l_0 + ... + l_{r-2} (falls between
   the counted climbs) the max sum of climbs.  Exact: n_1, n_2, n_3 fit in unsigned __int128 for N <= 32
   (x(n_3) < 123); the 4th fall/5th climb are computed mod 2^128 (2-adically) with an overflow flag.
   Output: per bit length b (n in [2^(b-1), 2^b)), so M_r(N) = max over b <= N. */
#include <stdio.h>
#include <stdlib.h>
#include <stdint.h>
typedef unsigned __int128 u128;
static int ctz128(u128 x) {
    uint64_t lo = (uint64_t)x;
    if (lo) return __builtin_ctzll(lo);
    uint64_t hi = (uint64_t)(x >> 64);
    if (hi) return 64 + __builtin_ctzll(hi);
    return 128;
}
#define RMAX 5
#define SMAX 24
int main(int argc, char **argv) {
    int NMAX = argc > 1 ? atoi(argv[1]) : 32;
    if (NMAX > 32) { fprintf(stderr, "NMAX <= 32\n"); return 1; }
    u128 p3[200]; p3[0] = 1; for (int i = 1; i < 200; i++) p3[i] = p3[i-1] * 3;   /* mod 2^128 */
    /* best[b][r] max sum of r climbs; bestS[b][r][S]; arg[b][r] */
    static int best[40][RMAX+1]; static int bestS[40][RMAX+1][SMAX+1]; static uint64_t arg[40][RMAX+1];
    long flags = 0;
    for (uint64_t n = 1; n < ((uint64_t)1 << NMAX); n += 2) {
        int b = 64 - __builtin_clzll(n);
        u128 x = n; int K = 0, S = 0;
        int ks[RMAX], ls[RMAX];
        int exact = 1;   /* x is exact while true */
        for (int i = 0; i < RMAX; i++) {
            u128 xp = x + 1;
            int k = ctz128(xp);
            if (k >= 128 || (!exact && k >= 100)) { flags++; break; }
            ks[i] = k; K += k;
            int r = i + 1;
            if (r >= 2) {
                if (K > best[b][r]) { best[b][r] = K; arg[b][r] = n; }
                if (S <= SMAX && K > bestS[b][r][S]) bestS[b][r][S] = K;
            }
            if (i == RMAX - 1) break;
            u128 a = xp >> k;
            u128 peak = a * p3[k] - 1;      /* exact if no overflow (true for i <= 2 when N <= 32) */
            if (i >= 3) exact = 0;
            int l = ctz128(peak);
            if (l >= 100) { flags++; break; }
            ls[i] = l; S += l;
            x = peak >> l;
        }
        (void)ls;
    }
    printf("flags %ld\n", flags);
    for (int b = 1; b <= NMAX; b++) {
        printf("b %d", b);
        for (int r = 2; r <= RMAX; r++) printf(" r%d %d n=%llu", r, best[b][r], (unsigned long long)arg[b][r]);
        printf("\n");
        for (int r = 2; r <= RMAX; r++) {
            printf("S b %d r %d :", b, r);
            for (int s = 0; s <= SMAX; s++) printf(" %d", bestS[b][r][s]);
            printf("\n");
        }
    }
    return 0;
}
