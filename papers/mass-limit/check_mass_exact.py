"""Second checker of the mass limit: whole numbers only (multiples of 2^-80, rounded outwards).

The three conditions are polynomials, so nothing is ever divided. Usage: python check_mass_exact.py [mass_fence.json]"""
import json, os, sys, time
from fractions import Fraction as Fr
from multiprocessing import Pool
B=80; ONE=1<<B
def fix(q): n=q.numerator<<B; return n//q.denominator,-((-n)//q.denominator)
add=lambda a,b:(a[0]+b[0],a[1]+b[1]); sub=lambda a,b:(a[0]-b[1],a[1]-b[0]); sc=lambda k,a:(k*a[0],k*a[1]) if k>=0 else (k*a[1],k*a[0])
def mul(a,b): p=(a[0]*b[0],a[0]*b[1],a[1]*b[0],a[1]*b[1]); return min(p)>>B,-((-max(p))>>B)
jadd=lambda a,b:tuple(map(add,a,b)); jsub=lambda a,b:tuple(map(sub,a,b)); jsc=lambda k,a:tuple(sc(k,t) for t in a)
jmul=lambda a,b:(mul(a[0],b[0]),add(mul(a[1],b[0]),mul(a[0],b[1])),add(mul(a[2],b[0]),mul(a[0],b[2])))
Z=(0,0); U=(ONE,ONE)
def shift(c,m,y):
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
def quantities(t,w,s,u,v):
    d=lambda p,q:deriv(t,p,q,u,v); a,b,ab=d(1,0),d(0,1),d(1,1); P=(d(0,0),a,b); A=(a,d(2,0),ab); E=(b,ab,d(0,2)); w=(w,U,Z); s=(s,Z,U)
    f=jsub((U,Z,Z),jsc(2,w)); e=jadd(w,P); fA=jmul(f,A); slope=jsub(jadd(e,fA),jsc(2,f))
    # rate(D) = D*slope + P*e - f*F_w*w - 2*f*s*F_s ... with the D-terms collected, unlike in the first checker
    rest=jadd(jsub(jmul(P,e),jmul(fA,w)),jsc(2,jmul(f,jmul(s,E))))
    return slope,jadd(jmul(P,slope),rest),jadd(jmul(s,slope),rest),jsub(s,P)
def work(a):
    c,K,start=a; N=16; todo=[start]; n=0
    while todo:
        i,j,l=todo.pop(); k=N<<l; wl,wh,sl,sh=Fr(i,2*k),Fr(i+1,2*k),Fr(3*j,2*k),Fr(3*(j+1),2*k)
        if sl>3*wh or wl*wl*sl>K: continue
        n+=1; m,y=(wl+wh)/2,(sl+sh)/2; t=shift(c,m,y); r,q=fix(wh-m)[1],fix(sh-y)[1]; u,v=(-r,r),(-q,q)
        whole=quantities(t,(fix(wl)[0],fix(wh)[1]),(fix(sl)[0],fix(sh)[1]),u,v); mid=quantities(t,fix(m),fix(y),Z,Z)
        lo,hi=[],[]
        for a,b in zip(whole,mid): z=add(b[0],add(mul(a[1],u),mul(a[2],v))); lo.append(max(a[0][0],z[0])); hi.append(min(a[0][1],z[1]))
        if lo[0]>0 and (lo[1]>0 or lo[3]>0) and (lo[2]>0 or hi[3]<0): continue
        if n>60000 or l>20: return False,n,'stuck near w=%.6f s=%.6f'%(m,y)
        todo+=[(2*i+a,2*j+b,l+1) for a in (0,1) for b in (0,1)]
    return True,n,''
def load(path):
    d=json.load(open(path)); M=Fr(d['M']); c={}
    for i,j,a in d['pi']: a=Fr(a); c[i,j]=c.get((i,j),0)+M*M*a; c[i+2,j+1]=c.get((i+2,j+1),0)-a
    return M,c
def prove(M,c,workers=None):
    with Pool(workers or min(7,os.cpu_count() or 1)) as p:
        n=0
        for ok,k,msg in p.imap_unordered(work,[(c,M*M,(i,j,2)) for i in range(64) for j in range(64)],chunksize=8):
            n+=k
            if not ok: p.terminate(); return False,n,msg
    return c[0,0]>0,n,''
if __name__=='__main__':
    M,c=load(sys.argv[1] if len(sys.argv)>1 else 'mass_fence.json'); t=time.time(); ok,n,msg=prove(M,c)
    print('%s: m sqrt(4 pi rho0) < %s, %d boxes, whole numbers only, %.1f s %s'%('PROVED' if ok else 'NOT PROVED',float(M),n,time.time()-t,msg)); sys.exit(not ok)
