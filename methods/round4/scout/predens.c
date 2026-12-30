/* Protected predecessor densities (scout, round 4).
   For map T_q (q=3 or 5): n odd -> (q n + 1)/2, n even -> n/2, on positive or negative integers.
   For targets a (q-adic condition: 3 does not divide a for q=3), count N in [1,X] (or [-X,-1]) whose orbit
   visits a at some time tau with |T^t(N)| >= theta*|a| for all t <= tau.  Report c(a) = count*|a|/X.
   Hypothesis (U'): c(a) >= c > 0 uniformly (linear predecessor density of protected predecessors).
   Usage: predens q sign log2X  (sign = +1 or -1) */
#include <stdio.h>
#include <stdlib.h>
#include <stdint.h>
#define AMAX (1<<17)
int main(int argc, char **argv){
  int q = atoi(argv[1]); int sg = atoi(argv[2]); int lx = atoi(argv[3]);
  int64_t X = (int64_t)1 << lx;
  static int is_target[AMAX]; static int64_t cnt[AMAX];
  int targets[64]; int nt = 0;
  /* targets: a = 2^j + r, j = 10..16, a not divisible by 3, a odd, a not divisible by q */
  for (int j = 10; j <= 16; j++) for (int r = 1; r < 40 && nt < 64; r += 2) {
     int a = (1<<j) + r; if (a % 3 == 0 || a % q == 0) continue; 
     targets[nt++] = a; is_target[a] = nt; if (nt % 4 == 0) break; }
  int amin = AMAX; for (int i = 0; i < nt; i++) if (targets[i] < amin) amin = targets[i];
  const double theta = 0.5; const int64_t LIM = (int64_t)1 << 60;
  int64_t escaped = 0;
  for (int64_t N0 = 1; N0 <= X; N0++) {
    __int128 n = sg > 0 ? N0 : -N0;
    int64_t runmin = N0;   /* running min of |orbit| */
    for (int t = 0; t < 100000; t++) {
      int64_t an = (int64_t)(n < 0 ? -n : n);
      if (an < runmin) runmin = an;
      if (an < (int64_t)(theta * amin)) break;
      if (an < AMAX && is_target[an] && runmin >= theta * an) cnt[an]++;
      if (an > LIM) { escaped++; break; }
      /* parity of n (works for negative via two's complement on int128) */
      if (n & 1) n = (q * n + 1) / 2;   /* q n + 1 is even; exact division */
      else n = n / 2;
    }
  }
  printf("# q=%d sign=%+d X=2^%d theta=%.2f targets=%d escaped(>2^60)=%lld\n", q, sg, lx, theta, nt, (long long)escaped);
  double s = 0, mn = 1e9, mx = 0;
  for (int i = 0; i < nt; i++) { int a = targets[i]; double c = (double)cnt[a] * a / (double)X;
     printf("a=%6d count=%10lld c(a)=%.4f\n", sg*a, (long long)cnt[a], c); s += c; if (c<mn) mn=c; if (c>mx) mx=c; }
  printf("# mean c=%.4f min c=%.4f max c=%.4f\n", s/nt, mn, mx);
  return 0;
}
