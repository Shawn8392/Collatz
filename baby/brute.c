/* brute.c: sigma distribution for 1 <= m < 2^X by direct iteration (cross-check of hverify mode 0) */
#include <stdio.h>
#include <stdlib.h>
#include <stdint.h>
typedef unsigned __int128 u128;
int main(int c, char **v) {
    int X = atoi(v[1]); uint64_t N = 1ULL << X, cnt[200] = {0}; int best = 0; uint64_t arg = 0;
    for (uint64_t m = 1; m < N; m++) {
        u128 x = m; int t = 0;
        for (;;) {
            unsigned r = (unsigned)(x & 7);
            if ((r & 3) == 0) x = (x >> 2) * 3; else if (r == 7) x = (x >> 3) * 9 + 8; else { t++; break; }
            t++; if (x < m) break;
        }
        cnt[t]++; if (t > best) { best = t; arg = m; }
    }
    printf("max sigma %d at %llu\n", best, (unsigned long long)arg);
    for (int s = 0; s < 200; s++) if (cnt[s]) printf("  %3d: %llu\n", s, (unsigned long long)cnt[s]);
}
