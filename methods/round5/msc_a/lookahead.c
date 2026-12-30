/* Test 2 (MSC 03): lookahead certificates of length C*l (the Pi^0_1 strengthening, R2's "lookahead growing with l" gap).
   For each statement, cert(n) = least j such that the orbit leaves the bad set (visits S / leaves the block language /
   loses integrality) or drops below n. A lookahead-C certificate exists up to 2^l iff max cert(n)/l <= C there.
   Controls must stay bounded; the negative side and 5n+1 must produce infinite (capped) values. */
#include <stdio.h>
#include <stdint.h>
#include <stdlib.h>
#include <string.h>
typedef __int128 i128;
#define CAP 5000
static const i128 BIG = ((i128)1)<<100;
static i128 Tq(i128 n, int q, int r){ return (n & 1) ? (q*n + r)/2 : n/2; }  /* exact: q*n+r even when n odd */
/* full statement: drop below n (in absolute value) */
static int drop(i128 n, int q, int r){ i128 x=n, a = n<0?-n:n; for(int j=1;j<=CAP;j++){ x=Tq(x,q,r); i128 ax=x<0?-x:x; if(ax<a) return j; if(ax>BIG) return CAP+1;} return CAP+1; }
/* residue statement P(S) mod 16: visit S or drop below n */
static int dropS(i128 n, unsigned mask){ i128 x=n; for(int j=0;j<=CAP;j++){ if(mask>>(int)(x&15) &1) return j; if(j>0 && x<n) return j; x=Tq(x,3,1); if(x>BIG) return CAP+1;} return CAP+1; }
/* test (b): block-aligned word in {101,100}: count steps until the next block is neither, or value < n at a block start */
static int dropB(i128 n){ i128 x=n; int j=0; while(j<=CAP){ if(j>0 && x<n) return j; i128 a=x; int b0=a&1; a=Tq(a,3,1); int b1=a&1; a=Tq(a,3,1); int b2=a&1; a=Tq(a,3,1);
   if(!(b0==1 && b1==0)) return j; (void)b2; x=a; j+=3; if(x>BIG) return CAP+1;} return CAP+1; }
/* A_3: N -> (9^8 N -+ 41905)/8^8, integral steps of odd N */
static int lenA3(i128 N){ const i128 A=43046721, C=41905, D=((i128)1)<<24; int k=0; while(k<CAP){ i128 p=A*N-C, m=A*N+C; if(p%D==0){N=p/D;} else if(m%D==0){N=m/D;} else return k; k++; if(N>BIG) return CAP+1;} return CAP+1; }
int main(int argc, char**argv){
  int L=atoi(argv[1]);
  unsigned m_ctrl1=(1u<<1)|(1u<<7)|(1u<<9), m_ctrl2=(1u<<1)|(1u<<7)|(1u<<11), m_toy=(1u<<1)|(1u<<7)|(1u<<13), m_a=(1u<<1)|(1u<<4)|(1u<<7)|(1u<<13);
  printf("l | full+ | ctrl{1,7,9} | ctrl{1,7,11} | toy{1,7,13} | (a){1,4,7,13} | (b){101,100} | A_3 | neg side (3n-1) | 5n+1   [max cert time; #capped]\n");
  for(int l=2;l<=L;l++){
    i128 lo=((i128)1)<<(l-1), hi=((i128)1)<<l;
    int mx[9]={0}; long cap[9]={0};
    for(i128 n=lo;n<hi;n++){
      int v[9];
      v[0]= n>=2? drop(n,3,1):0;
      v[1]=dropS(n,m_ctrl1); v[2]=dropS(n,m_ctrl2); v[3]=dropS(n,m_toy); v[4]=dropS(n,m_a);
      v[5]=dropB(n);
      v[6]= (n&1)? lenA3(n):0;
      v[7]= drop(-n,3,1);
      v[8]= drop(n,5,1);
      for(int i=0;i<9;i++){ if(v[i]>CAP) cap[i]++; else if(v[i]>mx[i]) mx[i]=v[i]; }
    }
    printf("%2d",l); for(int i=0;i<9;i++) printf(" | %4d;%ld",mx[i],cap[i]); printf("\n"); fflush(stdout);
  }
  return 0;
}
