"""First checker of the fence: 64-bit interval arithmetic with every operation rounded outwards.

For each small box of (M,x) it encloses the quantities of the Fence Lemma by mean value forms and
splits the box until the three inequalities are certain. M stands for m/r, called w in the paper.
Usage: python check_fence.py [fence.json]"""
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
def conditions(c,M,x,rM,rx,m,xm):
    P,A,B=around(c,m,xm,rM,rx); f=1-2*M; fi=f.inv(); g=(M+P)*fi; k=2-x*fi
    slope=g+A+B*k                              # must be > 0
    S=2-slope; h0=A*M+B*x*(1+P*fi)-P*g         # rate of P-F when D=Q is S*D+h0
    lowD=S*P+h0                                # must be < 0
    y=x+M+P; rad=P*P+2*(y*y*fi); sure=rad.v.l>1e-12      # the root is only used where its argument is surely positive
    rad=J(I(np.where(sure,rad.v.l,1.),np.where(sure,rad.v.h,1.)),rad.a,rad.b)
    D=(rad.sqrt()-P)*Fr(1,2); top=S*D+h0                    # must be < 0 unless D<P
    return sure,(P,slope,-lowD,-top,D-P)
def tight(full,mid,rM,rx): return full.v.cap(mid.v+full.a*I(-rM,rM)+full.b*I(-rx,rx))
def run(c,C,limit=4_000_000,verbose=False):
    Cf=up(float(C)); z=lambda a:I(np.zeros_like(a)); o=lambda a:I(np.ones_like(a))
    g=np.linspace(0,1,33); a,b=np.meshgrid(g[:-1],g[:-1]); w=1/32
    B=np.array([a.ravel()*Cf,(a.ravel()+w)*Cf,b.ravel()*2*Cf,(b.ravel()+w)*2*Cf]); B[1]=np.minimum(up(B[1]),Cf); B[3]=up(B[3]); n=0; lev=0; worst=np.array([9.]*3)
    while B.shape[1]:
        B=B[:,B[2]<=up(2*B[1])]; n+=B.shape[1]
        Ml,Mh,xl,xh=B; mm,xm=(Ml+Mh)/2,(xl+xh)/2; rM=up(np.maximum(Mh-mm,mm-Ml)); rx=up(np.maximum(xh-xm,xm-xl))
        sure,full=conditions(c,J(I(Ml,Mh),o(Ml),z(Ml)),J(I(xl,xh),z(Ml),o(Ml)),rM,rx,mm,xm); sure2,mid=conditions(c,J(I(mm),o(mm),z(mm)),J(I(xm),z(mm),o(mm)),0*rM,0*rx,mm,xm)
        P,s,l,t,d=[tight(p,q,rM,rx) for p,q in zip(full,mid)]
        ok=(s.l>0)&(l.l>0)&((t.l>0)|(d.h<0))&sure&sure2
        if ok.any(): worst=np.minimum(worst,[s.l[ok].min(),l.l[ok].min(),t.l[ok&~(d.h<0)].min() if (ok&~(d.h<0)).any() else 9])
        bad=(s.h<0)|(l.h<0)|((t.h<0)&(d.l>0)&sure&sure2)
        bad&=(xh<=2*Ml)
        if bad.any(): i=np.where(bad)[0][0]; return False,n,'fails near M=%.5f x=%.5f'%(mm[i],xm[i])
        if verbose: print('   level',lev,'boxes',B.shape[1],'left',int((~ok).sum()),'failing slope/low/top',int((s.l<=0).sum()),int((l.l<=0).sum()),int(((t.l<=0)&(d.h>=0)).sum()),'undecided root',int((~sure).sum()),'near M %.3f..%.3f x %.3f..%.3f'%((Ml[~ok].min(),Ml[~ok].max(),xl[~ok].min(),xl[~ok].max()) if (~ok).any() else (0,0,0,0)),flush=True)
        B=B[:,~ok]; lev+=1
        if n>limit or lev>40: return None,n,'undecided: %d boxes left, e.g. M=%.6f x=%.6f'%(B.shape[1],B[0,0],B[2,0])
        m1=(B[0]+B[1])/2; x1=(B[2]+B[3])/2
        B=np.hstack([np.array([p,q,r,s]) for p,q in ((B[0],m1),(m1,B[1])) for r,s in ((B[2],x1),(x1,B[3]))])
    return True,n,'levels %d, smallest certified values: slope %.2e  rate at D=P %.2e  rate at D=D* %.2e'%(lev,*worst)
def load(path):
    d=json.load(open(path)); C=Fr(d['C']); c={}
    for i,j,a in d['pi']:                      # F = (C-M) * pi(M,x)
        a=Fr(a); c[i,j]=c.get((i,j),0)+C*a; c[i+1,j]=c.get((i+1,j),0)-a
    return C,c
if __name__=='__main__':
    C,c=load(sys.argv[1] if len(sys.argv)>1 else 'fence.json'); t=time.time(); ok,n,msg=run(c,C)
    origin=c[0,0]; print('fence at the centre: %.6f (must be positive)'%float(origin))
    print('boxes: %d, %s, %.1f s'%(n,msg,time.time()-t)); ok=ok is True and origin>0
    print('PROVED: GM/(Rc^2) < %s'%float(C) if ok else 'NOT PROVED'); sys.exit(not ok)
