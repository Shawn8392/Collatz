/* basins.c (agent "wild"): control for idea 2 (entropy decrement).  The 3x-1 map on positive integers
   T(x) = x/2 (x even), (3x-1)/2 (x odd) is the 3x+1 map on negative integers (x -> -x).  It has three cycles,
   with minima 1, 5, 17 (i.e. -1, -5, -17).  Every n <= N is labelled by the cycle its orbit reaches.  The label is
   a T-invariant function, the exact analogue of the indicator of a grand orbit (the object an entropy-decrement
   argument would study), but here a non-constant one is known to exist.
   Output: binary label file (1 byte per n), plus densities on dyadic ranges.  Usage: basins N outfile */
#include <stdio.h>
#include <stdlib.h>
#include <stdint.h>
int main(int argc, char **argv) {
    long N = atol(argv[1]);
    unsigned char *lab = calloc(N + 1, 1);
    long maxval_overflow = 0;
    for (long n = 1; n <= N; n++) {
        unsigned __int128 x = n; int steps = 0;
        while (1) {
            if (x < (unsigned __int128)n && lab[(long)x]) { lab[n] = lab[(long)x]; break; }
            if (x == 1) { lab[n] = 1; break; }
            if (x == 5 || x == 7 || x == 10) { lab[n] = 2; break; }
            if (x == 17 || x == 25 || x == 37 || x == 55 || x == 82 || x == 41 || x == 61 || x == 91 ||
                x == 136 || x == 68 || x == 34) { lab[n] = 3; break; }
            if (x & 1) x = (3 * x - 1) / 2; else x = x / 2;
            if (++steps > 100000) { lab[n] = 9; break; }   /* would signal a non-terminating orbit */
            if (x > ((unsigned __int128)1 << 120)) { maxval_overflow++; lab[n] = 9; break; }
        }
    }
    FILE *f = fopen(argv[2], "wb"); fwrite(lab, 1, N + 1, f); fclose(f);
    long cnt[10] = {0};
    for (int j = 1; (1L << (j + 1)) - 1 <= N; j++) {
        long c[10] = {0}; long lo = 1L << j, hi = (1L << (j + 1));
        for (long n = lo; n < hi; n++) c[lab[n]]++;
        long tot = hi - lo;
        if (j >= 10) printf("[2^%d,2^%d): basin(1) %.5f  basin(5) %.5f  basin(17) %.5f  other %ld\n", j, j + 1,
               (double)c[1] / tot, (double)c[2] / tot, (double)c[3] / tot, c[9]);
    }
    for (long n = 1; n <= N; n++) cnt[lab[n]]++;
    printf("ALL n<=%ld: basin(1) %ld  basin(5) %ld  basin(17) %ld  unresolved %ld overflow %ld\n", N, cnt[1], cnt[2], cnt[3], cnt[9], maxval_overflow);
    return 0;
}
