/* T1 kill test: H0 persistence (elder rule) of the value-filtered Collatz graph G_N.
   Vertices 1..N added in increasing order; when v is added it is joined to its neighbours < v:
   T(v) if T(v) < v, and every preimage p < v.  Maps on positive integers:
     m=0: 3n+1 (T(v)=(3v+1)/2 odd); m=1: 3n-1 = negative side of 3n+1 (|n|); m=2: 5n+1.
   Output: number of H1 classes (loops closed), bars still alive at N with small birth,
   and survival fractions of bars born in [B,2B) at filtration values B^g.  usage: barcode m N */
#include <stdio.h>
#include <stdlib.h>
#include <math.h>
static int *par; static int *birth; static long long *death;
static int find(int x){ while(par[x]!=x){ par[x]=par[par[x]]; x=par[x]; } return x; }
static long long loops=0; static long long loopv[64]; static int nloops=0;
static void unite(int a,int b,long long t){
  int ra=find(a), rb=find(b);
  if(ra==rb){ if(nloops<64) loopv[nloops++]=t; loops++; return; }
  if(birth[ra]<birth[rb]){ int tmp=ra; ra=rb; rb=tmp; }   /* ra younger */
  death[birth[ra]]=t; par[ra]=rb;
}
int main(int argc,char**argv){
  int m=atoi(argv[1]); long long N=atoll(argv[2]);
  par=malloc((N+1)*sizeof(int)); birth=malloc((N+1)*sizeof(int)); death=malloc((N+1)*sizeof(long long));
  for(long long v=1; v<=N; v++){
    par[v]=v; birth[v]=v; death[v]=-1;
    if(v%2==0) unite(v,v/2,v);
    if(m==0 && v%3==2){ long long p=(2*v-1)/3; if(p<v) unite(v,p,v); }
    if(m==1 && v%3==1){ long long p=(2*v+1)/3; if(p<v && p!=v) unite(v,p,v); }
    if(m==2 && v%5==3){ long long p=(2*v-1)/5; if(p<v) unite(v,p,v); }
    if(m==1 && v==1) unite(1,1,1);      /* fixed point 1 of 3n-1 closes a loop at once */
  }
  printf("map=%s N=%lld loops(H1 births)=%lld at v =", m==0?"3n+1":m==1?"3n-1 (= negative side of 3n+1)":"5n+1", N, loops);
  for(int i=0;i<nloops && i<12;i++) printf(" %lld", loopv[i]); printf("\n");
  /* bars alive at N: births of current roots */
  long long alive=0, alive_small=0; printf("alive bars with birth <= 1000:");
  for(long long v=1; v<=N; v++) if(par[v]==v){ alive++; if(birth[v]<=1000){ alive_small++; printf(" %d", birth[v]); } }
  printf("\nalive bars total=%lld (fraction of N %.4f)\n", alive, (double)alive/N);
  /* survival of bars born in [B,2B) to filtration value B^g */
  long long Bs[3]={1LL<<8, 1LL<<10, 1LL<<11};
  for(int i=0;i<3;i++){ long long B=Bs[i]; long long born=0;
    double gs[5]={1.25,1.5,1.75,2.0,2.2}; long long surv[5]={0,0,0,0,0};
    for(long long b=B;b<2*B;b++){ if(death[b]==0) continue; /* never a birth */ }
    for(long long b=B;b<2*B;b++){
      /* b is a birth iff it was a root when added: equivalently death[b]!=-1 or still root with birth b */
      int isbirth = (death[b]>b) || (death[b]==-1 && par[b]==b);
      if(!isbirth) continue; born++;
      for(int j=0;j<5;j++){ double lim=pow((double)B,gs[j]); if(lim>N) { surv[j]=-1; continue; }
        if(death[b]==-1 || death[b]>lim) if(surv[j]>=0) surv[j]++; }
    }
    printf("B=%lld births=%lld survival to B^g:", B, born);
    for(int j=0;j<5;j++){ if(surv[j]<0) printf(" g=%.2f:n/a", gs[j]); else printf(" g=%.2f:%.4f", gs[j], (double)surv[j]/born); }
    printf("\n");
  }
  return 0;
}
