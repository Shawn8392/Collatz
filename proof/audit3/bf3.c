/* bf3.c -- brute force M_3(N) for N <= NMAX (agent m3-check): every odd n < 2^NMAX, three climbs by
   iterating the definition with 128-bit integers; best per bit length, then running maximum.
   usage: bf3 NMAX [nthreads]      (NMAX <= 40) */
#include <stdio.h>
#include <stdlib.h>
#include <stdint.h>
#include <pthread.h>
typedef uint64_t u64; typedef unsigned __int128 u128;
static int NMAX, NT;
static u128 P3[90];
static int best[64][64];             /* [thread][bitlength] */
static int ctz128(u128 x) { u64 lo = (u64)x; return lo ? __builtin_ctzll(lo) : 64 + __builtin_ctzll((u64)(x >> 64)); }
static void *work(void *arg) {
    int id = (int)(long)arg;
    for (int b = 1; b <= NMAX; b++) {
        u64 lo = (b == 1) ? 1 : (1ULL << (b - 1)) + 1, hi = (1ULL << b);   /* odd n with bit length b */
        /* split [lo, hi) among threads in chunks of 2^16 odd numbers */
        for (u64 c = lo + 2 * (u64)id * 65536; c < hi; c += 2 * (u64)NT * 65536) {
            u64 e = c + 2 * 65536; if (e > hi) e = hi;
            for (u64 n = c; n < e; n += 2) {
                u128 x = n; int tot = 0;
                for (int i = 0;; i++) {
                    u128 y = x + 1; int k = ctz128(y); tot += k;
                    if (i == 2) break;
                    u128 a = y >> k;
                    if (k >= 90 || a > (~(u128)0) / P3[k]) { fprintf(stderr, "overflow n=%llu\n", (unsigned long long)n); exit(2); }
                    u128 p = a * P3[k] - 1;
                    int l = ctz128(p);
                    x = p >> l;
                }
                if (tot > best[id][b]) best[id][b] = tot;
            }
        }
    }
    return 0;
}
int main(int argc, char **argv) {
    NMAX = atoi(argv[1]); NT = argc > 2 ? atoi(argv[2]) : 1;
    if (NMAX < 1 || NMAX > 40 || NT < 1 || NT > 8) return 1;
    P3[0] = 1; for (int i = 1; i < 90; i++) P3[i] = P3[i - 1] * 3;
    pthread_t th[8];
    for (int t = 0; t < NT; t++) pthread_create(&th[t], 0, work, (void *)(long)t);
    for (int t = 0; t < NT; t++) pthread_join(th[t], 0);
    int run = 0;
    for (int b = 1; b <= NMAX; b++) {
        int m = 0; for (int t = 0; t < NT; t++) if (best[t][b] > m) m = best[t][b];
        if (m > run) run = m;
        printf("BF N=%d M3=%d bestlen=%d\n", b, run, m);
    }
    return 0;
}
