// N M CEN S(multiple of 4) TEMP TEN RS SIDE NO given by -D ; one chain per work item
#define NP (2*M+CEN)
#define G 32
typedef struct{int t,low,last,mv,kick,best;uint a,b;}St;
inline uint rnd(uint2*r){uint x=(*r).x*0xD256D193u+(*r).y;(*r).x=(*r).x*747796405u+2891336453u;uint w=(((*r).x>>(((*r).x>>28)+4u))^(*r).x)*277803737u;return ((w>>22)^w)^((*r).y*2654435769u)^x*0;}
inline float gum(uint2*r){float u=((float)(rnd(r)>>8)+0.5f)/16777216.0f;return native_log(-native_log(u)+1e-9f);}
#define NV ((2+M+CEN+15)/16)
#define L1(c) ((c)*G+lane)
inline int orb(int x,int y){int c=y*N+x;return min(c,N*N-1-c);}
inline void hit(global uchar*con,int c,int p,int q,int r,int s){global uchar*w=con+c*64;*(global short*)w+=s;w+=2;w[p]+=s;if(q!=p)w[q]+=s;if(r!=q)w[r]+=s;}
#define COST(c) (*(global short*)(con+(c)*64))
#define CON(c,s) (con[(c)*64+2+(s)])
void flush(global const char2*cells,global uchar*con,uint lane,uint4*Q,int nq,int2 a,int k,int s){int acc=0;
 if(s==0){con[0]+=(nq==12345);return;}
 for(int z=0;z<nq;z++){uint4 q=Q[z];uint f=q.x;int fl=q.y;int si=q.z&255,sj=(q.z>>8)&255;int rc=q.w;int len=(uchar)cells[f].x+256*(int)(uchar)cells[f].y;
  for(int i=1;i<=len;i++){int2 c=convert_int2(cells[f+i]);if(fl&4)c=c.yx;if(fl&1)c.x=-c.x;if(fl&2)c.y=-c.y;c+=a;if(c.x<0||c.y<0||c.x>=N||c.y>=N)continue;int w=c.y*N+c.x;if(w==rc||(N&1&&w==N*N/2))continue;if(s==5){acc+=w;continue;}hit(con,min(w,N*N-1-w),k,si,sj,s);}}if(s==5)con[0]+=(acc==12345);}
inline int frame(int2 d,int*fl){int f=0;if(d.x<0){f|=1;d.x=-d.x;}if(d.y<0){f|=2;d.y=-d.y;}if(d.y>d.x){f|=4;d=d.yx;}*fl=f;return d.x*(d.x+1)/2+d.y;}
inline int look(int2 v,int f){if(f&1)v.x=-v.x;if(f&2)v.y=-v.y;if(f&4)v=v.yx;return (v.y+N-1)*SIDE+v.x+N-1;}
#define QM 1024
void mark(global const ushort*ids,global const uint*st,global const uint*db,global const char2*cells,global uchar*con,uint lane,char2*P,uint4*Q,int k,int L,int s){
 // live slots 0..L-1 (and k); centre at 2M
 int2 a=convert_int2(P[2*k]),t=convert_int2(P[2*k+1]);int nq=0;
 for(int i=0;i<NP;i++){int si=i>>1;if(i<2*M&&(si==k||si>=L))continue;int fl;int2 q=convert_int2(P[i]);int d=frame(q-a,&fl);global const ushort*id=ids+d*SIDE*SIDE;uint b=db[d];
  for(int j=i+1;j<NP;j++){int sj=j>>1;if(j<2*M&&(sj==k||sj>=L))continue;int2 r=convert_int2(P[j]);uint c=id[look(r-a,fl)];if(c!=65535){Q[nq++]=(uint4)(st[b+c],fl,si|(sj<<8),r.y*N+r.x);}}
  if(nq>QM-2*M-2){flush(cells,con,lane,Q,nq,a,k,s);nq=0;}}
 {int fl;int d=frame(t-a,&fl);global const ushort*id=ids+d*SIDE*SIDE;uint b=db[d];for(int j=0;j<2*L;j+=2){if((j>>1)==k)continue;int2 r=convert_int2(P[j]);uint c=id[look(r-a,fl)];if(c!=65535)Q[nq++]=(uint4)(st[b+c],fl,k|((j>>1)<<8),r.y*N+r.x);}}
 flush(cells,con,lane,Q,nq,a,k,s);
#if CEN
 int2 e=t-a;int x=abs(e.x),y=abs(e.y);while(y){int z=x%y;x=y;y=z;}e/=x;int2 c=convert_int2(P[2*M])+e;int o=orb(a.x,a.y);while(c.x>=0&&c.y>=0&&c.x<N&&c.y<N){int w=orb(c.x,c.y);if(w!=o)hit(con,w,k,k,M,s);c+=e;}
#endif
}
inline int joint(global const ushort*jt,char2*P,uchar*cnt,ushort*T,int o,int skip,int L){int e=0;global const ushort*J=jt+o*N*N;
 for(int i=0;i<NP;i++){int s=i>>1;uint c=(i<2*M&&(s==skip||s>=L))?2047:J[P[i].y*N+P[i].x];T[i]=c;if(c!=2047){e+=cnt[c];cnt[c]++;}}return e;}
inline void clr(uchar*cnt,ushort*T){for(int i=0;i<NP;i++)cnt[T[i]]=0;}
#define ARGS global const ushort*ids,global const uint*st,global const uint*db,global const char2*cells,global const ushort*jt,global uchar*restrict con,global uint*restrict tabu,global ushort*restrict slot,global St*restrict state,global int*hist
#define SETUP uint gid=get_global_id(0),grp=gid/G,lane=gid%G;con+=(size_t)gid*NO*64;tabu+=grp*G*NO;slot+=grp*G*M;St z=state[gid];uint2 r=(uint2)(z.a,z.b);char2 P[NP+1];uint4 Q[QM];uchar cnt[2048];ushort T[NP+1];for(int i=0;i<2048;i++)cnt[i]=0;if(CEN)P[2*M]=(char2)(N/2,N/2);
kernel void init(ARGS){SETUP
 for(int i=0;i<NO;i++){vstore16((uint16)(0),i,(global uint*)con);tabu[L1(i)]=0;}
 for(int i=0;i<2*M;i++)P[i]=(char2)(0,0);int t=0;
 for(int k=0;k<M;k++){int o;do o=rnd(&r)%NO;while(tabu[L1(o)]==~0u);P[2*k]=(char2)(o%N,o/N);P[2*k+1]=(char2)(N-1-o%N,N-1-o/N);t+=2*COST(o)+joint(jt,P,cnt,T,o,k,k);clr(cnt,T);tabu[L1(o)]=~0u;slot[L1(k)]=o;mark(ids,st,db,cells,con,lane,P,Q,k,k,1);}
 z.t=t;z.low=t;z.best=t;z.last=0;z.mv=0;z.kick=0;z.a=r.x;z.b=r.y;state[gid]=z;}
kernel void run(ARGS,int steps){SETUP
 if(z.t==0&&z.kick==0)return;
 for(int k=0;k<M;k++){int o=slot[L1(k)];P[2*k]=(char2)(o%N,o/N);P[2*k+1]=(char2)(N-1-o%N,N-1-o/N);}
 for(int it=0;it<steps;it++){if(z.t==0&&z.kick==0)break;
#if XM
  mark(ids,st,db,cells,con,lane,P,Q,it%M,M,XM==1?-1:XM==2?0:5);mark(ids,st,db,cells,con,lane,P,Q,it%M,M,XM==1?1:XM==2?0:5);
#endif
#if XJ
  for(int s=0;s<M;s++){z.b^=2*joint(jt,P,cnt,T,slot[L1(s)],s,M);clr(cnt,T);}
#endif
z.mv++;float te=z.kick>0?HOT:TEMP;
  short g[S];for(int s=0;s<S;s++)g[s]=-9999;
  for(int s=0;s<M;s++){int o=slot[L1(s)];int j=joint(jt,P,cnt,T,o,s,M);clr(cnt,T);g[s]=2*COST(o)-j;}
  short gg[64];for(int q=0;q<64;q++)gg[q]=(q>=2&&q<M+2)?-g[q-2]:9999;short16 g4[NV];for(int q=0;q<NV;q++)g4[q]=vload16(q,gg);
  int cand[NB];int o=rnd(&r)%NO;
  for(int b=0;b<NB;b++){float bv=1e9f;int bo=-1;int cntb=NO/NB+(b<NO%NB);for(int y=0;y<cntb;y++){
    if(tabu[L1(o)]<=(uint)z.mv){global uchar*rw=con+o*64;short16 v=(short16)(9999);for(int q=0;q<NV;q++)v=min(v,g4[q]-(short16)(2)*convert_short16(vload16(q,rw)));short8 v8=min(v.lo,v.hi);short4 v4=min(v8.lo,v8.hi);short2 w=min(v4.xy,v4.zw);float x=(float)(min(w.x,w.y)+2*COST(o))+te*gum(&r);if(x<bv){bv=x;bo=o;}}
    if(++o==NO)o=0;}cand[b]=bo;}
  float bv=1e9f;int bo=-1,bs=0,bd=0;
  for(int b=0;b<NB;b++){int c=cand[b];if(c<0)continue;int j=joint(jt,P,cnt,T,c,-1,M);int cc=2*COST(c);
   for(int s=0;s<M;s++){int p=T[2*s],q=T[2*s+1];int fp=p==2047?0:cnt[p]-1,fq=q==2047?0:cnt[q]-1;int jj=(p==q&&p!=2047)?j-(2*fp-1):j-fp-fq;int d=cc-2*(int)CON(c,s)-g[s]+jj;if((float)d-6.0f*te<bv){float x=(float)d+te*gum(&r);if(x<bv){bv=x;bo=c;bs=s;bd=d;}}}clr(cnt,T);}
  if(bo<0)continue;
  int old=slot[L1(bs)];mark(ids,st,db,cells,con,lane,P,Q,bs,M,-1);tabu[L1(old)]=z.mv+1+TEN/2+rnd(&r)%(TEN+1);
  slot[L1(bs)]=bo;tabu[L1(bo)]=~0u;P[2*bs]=(char2)(bo%N,bo/N);P[2*bs+1]=(char2)(N-1-bo%N,N-1-bo/N);mark(ids,st,db,cells,con,lane,P,Q,bs,M,1);z.t+=bd;
  if(z.kick>0){z.kick--;z.low=z.t;z.last=z.mv;}
  else{if(z.t<z.low){z.low=z.t;z.last=z.mv;if(z.t<z.best)z.best=z.t;}
   if(z.mv-z.last>RS){atomic_inc(hist+min(z.low,63));z.kick=KICK;}}}
 z.a=r.x;z.b=r.y;state[gid]=z;}
