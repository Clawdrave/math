"""First checker of the mass limit: 64-bit interval arithmetic with every operation rounded outwards.

Units 4 pi rho0 = G = c = 1, w = m/r, s = r^2, P = r^2 p_r. The fence is F(w,s) = (M^2 - w^2 s) pi(w,s).
For each small box of (w,s) the program encloses the three quantities of the Fence Lemma by mean value
forms and splits the box until their signs are certain. Usage: python check_mass.py [mass_fence.json]"""
import json, sys, time
import numpy as np
from fractions import Fraction as Fr
up=lambda a:np.nextafter(a,np.inf); dn=lambda a:np.nextafter(a,-np.inf)
class I:
    __slots__=('l','h')
    def __init__(s,l,h=None): s.l=l; s.h=l if h is None else h
    def __add__(s,o): o=ci(o); return I(dn(s.l+o.l),up(s.h+o.h))
    __radd__=__add__
    def __neg__(s): return I(-s.h,-s.l)
    def __sub__(s,o): o=ci(o); return I(dn(s.l-o.h),up(s.h-o.l))
    def __rsub__(s,o): return ci(o)-s
    def __mul__(s,o):
        o=ci(o); p=[s.l*o.l,s.l*o.h,s.h*o.l,s.h*o.h]; return I(dn(np.minimum.reduce(p)),up(np.maximum.reduce(p)))
    __rmul__=__mul__
    def inv(s): assert np.all(s.l>0); return I(dn(1/s.h),up(1/s.l))
    def sqrt(s): return I(np.maximum(dn(np.sqrt(np.maximum(s.l,0))),0),up(np.sqrt(np.maximum(s.h,0))))
    def cap(s,o): return I(np.maximum(s.l,o.l),np.minimum(s.h,o.h))
def ci(o):
    if isinstance(o,I): return o
    if isinstance(o,Fr):
        f=float(o); return I(np.float64(dn(f)),np.float64(up(f))) if Fr(f)!=o else I(np.float64(f))
    return I(np.float64(o))
class J:                                       # value and the two partial derivatives, all intervals
    def __init__(s,v,a,b): s.v,s.a,s.b=v,a,b
    def __add__(s,o): return J(s.v+o.v,s.a+o.a,s.b+o.b) if isinstance(o,J) else J(s.v+o,s.a,s.b)
    __radd__=__add__
    def __neg__(s): return J(-s.v,-s.a,-s.b)
    def __sub__(s,o): return s+(-o)
    def __rsub__(s,o): return (-s)+o
    def __mul__(s,o): return J(s.v*o.v,s.a*o.v+s.v*o.a,s.b*o.v+s.v*o.b) if isinstance(o,J) else J(s.v*o,s.a*o,s.b*o)
    __rmul__=__mul__
    def inv(s): r=s.v.inv(); q=-(r*r); return J(r,s.a*q,s.b*q)
    def sqrt(s): r=s.v.sqrt(); q=(r*2).inv(); return J(r,s.a*q,s.b*q)
from math import comb
def around(c,m,x,rM,rx):
    # enclosures over the box of F, its first and its second partial derivatives
    n=max(i for i,_ in c); k=max(j for _,j in c); one=I(np.ones_like(m)); pm=[one]; px=[one]
    for i in range(n): pm.append(pm[-1]*I(m))
    for j in range(k): px.append(px[-1]*I(x))
    t={}
    for a in range(n+1):
        for b in range(k+1):
            r=None
            for (i,j),v in c.items():
                if i>=a and j>=b:
                    q=(pm[i-a]*px[j-b])*(v*comb(i,a)*comb(j,b)); r=q if r is None else r+q
            if r is not None: t[a,b]=r
    u=[one]; w=[one]
    for i in range(n): u.append(u[-1]*I(-rM,rM))
    for j in range(k): w.append(w[-1]*I(-rx,rx))
    def d(p,q):
        r=None
        for (a,b),v in t.items():
            if a>=p and b>=q:
                z=v*(u[a-p]*w[b-q])*Fr(comb(a,p)*comb(b,q)*[1,1,2][p]*[1,1,2][q]); r=z if r is None else r+z
        return r
    return J(d(0,0),d(1,0),d(0,1)),J(d(1,0),d(2,0),d(1,1)),J(d(0,1),d(1,1),d(0,2))
def tight(full,mid,rM,rx): return full.v.cap(mid.v+full.a*I(-rM,rM)+full.b*I(-rx,rx))
def conditions(c,w,s,rw,rs,mw,ms):
    P,A,B=around(c,mw,ms,rw,rs); f=1-2*w; e=w+P
    slope=e+f*A-f*Fr(2)                                          # > 0 : more density never helps
    def rate(D): return (D+P)*e-f*(D*Fr(2)-A*(D-w)-s*B*Fr(2))    # > 0 : the pressure falls back below the fence
    return slope,rate(P),rate(s),s-P
def run(c,K,limit=3_000_000):
    z=lambda a:I(np.zeros_like(a)); o=lambda a:I(np.ones_like(a)); g=np.linspace(0,1,33); a,b=np.meshgrid(g[:-1],g[:-1])
    S=1.5; B=np.array([a.ravel()/2,a.ravel()/2+1/64,b.ravel()*S,(b.ravel()+1/32)*S]); n=lev=0; worst=np.full(3,9.); k=dn(float(K)); kh=up(float(K))
    while B.shape[1]:
        B=B[:,(B[2]<=up(3*B[1]))&(dn(dn(B[0]*B[0])*B[2])<=kh)]; n+=B.shape[1]
        if not B.shape[1]: break
        l,h,p,q=B; m,y=(l+h)/2,(p+q)/2; rw=up(np.maximum(h-m,m-l)); rs=up(np.maximum(q-y,y-p))
        full=conditions(c,J(I(l,h),o(l),z(l)),J(I(p,q),z(l),o(l)),rw,rs,m,y); mid=conditions(c,J(I(m),o(m),z(m)),J(I(y),z(m),o(m)),0*rw,0*rs,m,y)
        sl,rP,rs_,d=[tight(u,v,rw,rs) for u,v in zip(full,mid)]
        ok=(sl.l>0)&((rP.l>0)|(d.l>0))&((rs_.l>0)|(d.h<0))
        for j,(v,use) in enumerate(((sl,ok),(rP,ok&~(d.l>0)),(rs_,ok&~(d.h<0)))):
            if use.any(): worst[j]=min(worst[j],v.l[use].min())
        inside=(q<=3*l)&(h*h*q<=k); bad=inside&((sl.h<0)|((rP.h<0)&(d.h<0))|((rs_.h<0)&(d.l>0)))
        if bad.any(): i=np.where(bad)[0][0]; return False,n,'fails near w=%.5f s=%.5f'%(m[i],y[i])
        B=B[:,~ok]; lev+=1
        if n>limit or lev>40: return None,n,'undecided %d, e.g. w=%.6f s=%.6f'%(B.shape[1],B[0,0],B[2,0])
        m1,x1=(B[0]+B[1])/2,(B[2]+B[3])/2
        B=np.hstack([np.array([a,b,c_,d_]) for a,b in ((B[0],m1),(m1,B[1])) for c_,d_ in ((B[2],x1),(x1,B[3]))])
    return True,n,'levels %d smallest values: slope %.2e rate(D=P) %.2e rate(D=s) %.2e'%(lev,*worst)
def load(path):
    d=json.load(open(path)); M=Fr(d['M']); c={}
    for i,j,a in d['pi']: a=Fr(a); c[i,j]=c.get((i,j),0)+M*M*a; c[i+2,j+1]=c.get((i+2,j+1),0)-a
    return M,c
if __name__=='__main__':
    M,c=load(sys.argv[1] if len(sys.argv)>1 else 'mass_fence.json'); t=time.time(); ok,n,msg=run(c,M*M); ok=ok and c[0,0]>0
    print('%s: m sqrt(4 pi rho0) < %s, %d boxes, %.1f s\n%s'%('PROVED' if ok else 'NOT PROVED',float(M),n,time.time()-t,msg)); sys.exit(not ok)
