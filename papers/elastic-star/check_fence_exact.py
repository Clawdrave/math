"""Second checker of the fence: whole numbers only (multiples of 2^-80, rounded outwards).

It shares no formula with check_fence.py: the inequalities are first turned into polynomial ones,
so there are no square roots and no divisions. M stands for m/r, called w in the paper.
Usage: python check_fence_exact.py [fence.json]"""
import json, sys, time
from multiprocessing import Pool
from fractions import Fraction as Fr
B=80; ONE=1<<B
def fix(q): n=q.numerator<<B; return (n//q.denominator, -((-n)//q.denominator))
add=lambda a,b:(a[0]+b[0],a[1]+b[1]); neg=lambda a:(-a[1],-a[0]); sub=lambda a,b:(a[0]-b[1],a[1]-b[0])
def mul(a,b):
    p=(a[0]*b[0],a[0]*b[1],a[1]*b[0],a[1]*b[1]); return (min(p)>>B, -((-max(p))>>B))
sc=lambda k,a:(k*a[0],k*a[1]) if k>=0 else (k*a[1],k*a[0])
# a jet: value, d/dM, d/dx
jadd=lambda a,b:tuple(map(add,a,b)); jsub=lambda a,b:tuple(map(sub,a,b)); jsc=lambda k,a:tuple(sc(k,t) for t in a)
jmul=lambda a,b:(mul(a[0],b[0]),add(mul(a[1],b[0]),mul(a[0],b[1])),add(mul(a[2],b[0]),mul(a[0],b[2])))
Z=(0,0); U=(ONE,ONE); const=lambda k:((k*ONE,k*ONE),Z,Z)
def shift(c,m,y):
    # exact Taylor coefficients of F about the rational point (m,y), then rounded outwards
    n=max(i for i,_ in c); k=max(j for _,j in c); a=[[c.get((i,j),Fr(0)) for j in range(k+1)] for i in range(n+1)]
    for r in a:
        for s in range(k):
            for j in range(k-1,s-1,-1): r[j]+=y*r[j+1]
    for s in range(n):
        for i in range(n-1,s-1,-1):
            for j in range(k+1): a[i][j]+=m*a[i+1][j]
    return [[fix(v) for v in r] for r in a]
def deriv(t,p,q,u,w):
    r=Z
    for a in range(len(t)-1,p-1,-1):
        s=Z
        for b in range(len(t[0])-1,q-1,-1): s=add(mul(s,w),sc((1,b,b*(b-1))[q],t[a][b]))
        r=add(mul(r,u),sc((1,a,a*(a-1))[p],s))
    return r
def quantities(t,M,x,u,w):
    d=lambda p,q:deriv(t,p,q,u,w); d1,d2,d11=d(1,0),d(0,1),d(1,1)
    P=(d(0,0),d1,d2); A=(d1,d(2,0),d11); E=(d2,d11,d(0,2)); M=(M,U,Z); x=(x,Z,U)
    f=jsub(const(1),jsc(2,M)); T=jadd(jadd(jadd(M,P),jmul(f,A)),jmul(E,jsub(jsc(2,f),x)))     # f * slope
    S=jsub(jsc(2,f),T); h=jsub(jadd(jmul(jmul(f,A),M),jmul(jmul(E,x),jadd(f,P))),jmul(P,jadd(M,P)))
    y=jadd(jadd(x,M),P); yy=jmul(y,y); SP=jmul(S,P)
    return T, jsc(-1,jadd(SP,h)), jsc(-1,h), jsub(jsc(2,jmul(f,jmul(h,jsub(h,SP)))),jmul(yy,jmul(S,S))), jsc(-1,S), jsub(jsc(4,jmul(jmul(P,P),f)),yy)
def work(a):
    c,C,start,maxboxes=a; N=16; todo=[start]; n=deepest=0
    while todo:
        i,j,l=todo.pop(); k=N<<l; n+=1; deepest=max(deepest,l)
        Ml,Mh,xl,xh=C*i/k,C*(i+1)/k,2*C*j/k,2*C*(j+1)/k
        if xl>2*Mh: continue                                 # outside the triangle 0 <= x <= 2M
        m,y=(Ml+Mh)/2,(xl+xh)/2; t=shift(c,m,y); r,s=fix(Mh-m)[1],fix(xh-y)[1]; u,w=(-r,r),(-s,s)
        Mi=(fix(Ml)[0],fix(Mh)[1]); xi=(fix(xl)[0],fix(xh)[1])
        whole=quantities(t,Mi,xi,u,w); mid=quantities(t,fix(m),fix(y),Z,Z)
        slope,low,h,W,S,small=[max(a[0][0],b[0][0]+add(mul(a[1],u),mul(a[2],w))[0])>0 for a,b in zip(whole,mid)]
        if slope and low and ((h and W) or S or small): continue
        if n>maxboxes or l>14: return False,n,'stuck near M=%.6f x=%.6f'%(m,y)
        todo+=[(2*i+a,2*j+b,l+1) for a in (0,1) for b in (0,1)]
    return True,n,deepest
def check(c,C,maxboxes=20000,procs=6):
    jobs=[(c,C,(i,j,0),maxboxes) for i in range(16) for j in range(16)]
    with Pool(procs) as p: res=p.map(work,jobs,chunksize=2)
    bad=[r for r in res if not r[0]]
    return not bad, sum(r[1] for r in res), bad[0][2] if bad else max(r[2] for r in res)
def load(p):
    d=json.load(open(p)); C=Fr(d['C']); c={}
    for i,j,a in d['pi']: a=Fr(a); c[i,j]=c.get((i,j),0)+C*a; c[i+1,j]=c.get((i+1,j),0)-a
    return C,c
if __name__=='__main__':
    C,c=load(sys.argv[1] if len(sys.argv)>1 else 'fence.json'); t=time.time(); ok,n,info=check(c,C); ok=ok and c[0,0]>0
    print('boxes: %d, deepest split or trouble: %s, %.1f s'%(n,info,time.time()-t))
    print('PROVED: GM/(Rc^2) < %s'%float(C) if ok else 'NOT PROVED'); sys.exit(not ok)
