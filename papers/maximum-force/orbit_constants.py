"""Guaranteed enclosures of the three constants that come from one fixed star (matter with rho = a p, p_t = p).

State w = m/r and P = 4 pi r^2 p, time t = log r, units G = c = 1. The star leaves the centre with P/w -> 3/a and is
followed with Taylor steps of order 14. Every number is an interval of multiples of 2^-120, rounded outwards, and the
remainder of each step is bounded on a box that contains the whole step. Usage: python orbit_constants.py"""
from fractions import Fraction as Fr
B=120; ONE=1<<B
class I:
    __slots__=('l','h')
    def __init__(s,l,h): s.l=l; s.h=h
    def __add__(s,o): return I(s.l+o.l,s.h+o.h)
    def __sub__(s,o): return I(s.l-o.h,s.h-o.l)
    def __mul__(s,o):
        p=(s.l*o.l,s.l*o.h,s.h*o.l,s.h*o.h); return I(min(p)>>B,-((-max(p))>>B))
    def scale(s,k): return I(s.l*k,s.h*k) if k>=0 else I(s.h*k,s.l*k)
    def div(s,k): return I(s.l//k,-((-s.h)//k))
    def inv(s): assert s.l>0; return I((ONE*ONE)//s.h,-((-ONE*ONE)//s.l))
    def hull(s,o): return I(min(s.l,o.l),max(s.h,o.h))
    def inside(s,o): return o.l<s.l and s.h<o.h
    def lo(s): return Fr(s.l,ONE)
    def hi(s): return Fr(s.h,ONE)
def q(x): x=Fr(x); n=x.numerator<<B; return I(n//x.denominator,-((-n)//x.denominator))
def coeffs(w,P,a,N):
    """Taylor coefficients in t of w, P and v = 1/(1-2w) for w' = aP - w, P' = 2P - (a+1) P (w+P) v, v' = 2 v^2 w'."""
    W,Q,V=[w],[P],[(q(1)-w.scale(2)).inv()]
    conv=lambda A,C,n:sum((A[i]*C[n-i] for i in range(1,n+1)),A[0]*C[n])
    S=[]; T=[]; V2=[]
    for n in range(N):
        S.append(W[n]+Q[n]); T.append(conv(Q,S,n)); V2.append(conv(V,V,n))
        dW=[(Q[i].scale(a)-W[i]) for i in range(n+1)]
        W1=dW[n].div(n+1); P1=(Q[n].scale(2)-conv(T,V,n).scale(a+1)).div(n+1); v1=conv(V2,dW,n).scale(2).div(n+1)
        W.append(W1); Q.append(P1); V.append(v1)
    return W,Q
def step(w,P,a,h,N=14):
    H=I(0,q(h).h); r=q(Fr(1,20)); d=lambda w,P:(P.scale(a)-w,P.scale(2)-(P*(w+P)*(q(1)-w.scale(2)).inv()).scale(a+1))
    bw,bP=w+I(-r.h,r.h),P+I(-r.h,r.h)
    dw,dP=d(bw,bP); nw,nP=w+H*dw,P+H*dP; assert nw.inside(bw) and nP.inside(bP)      # the orbit stays in the box during the step
    W,Q=coeffs(w,P,a,N); RW,RQ=coeffs(nw,nP,a,N)
    def at(x):                                     # x: interval of times inside [0,h]
        sw,sP=RW[N],RQ[N]
        for i in range(N-1,-1,-1): sw=sw*x+W[i]; sP=sP*x+Q[i]
        return sw,sP
    return at,(nw,nP)
def start(a,s=Fr(1,10**9)):
    """Near the centre: with x = P/w and small w, x stays in [3/a - 40 w, 3/a + 40 w] (see the paper); start at w = s."""
    return q(s),I(q(Fr(3,a)-40*s).l,q(Fr(3,a)+40*s).h)*q(s)
def follow(a,quantity):
    """Largest value of P ('force') or of C^2 ('charge') on the orbit, up to its first maximum: returns (low, high, w there)."""
    w,P=start(a,Fr(1,10**12)); low=high=Fr(0); m=256
    def value(w,P):
        f=q(1)-w.scale(2)
        if quantity=='force': return P,P.scale(2)-(P*(w+P)*f.inv()).scale(a+1)
        g=P+q(Fr(1,2))+f.scale(5).div(2); K=(w*f).scale(2)-(w+P)*(w+P); return g*g*f.inv(),(K*g*f.inv()*f.inv()).scale(2)
    for n in range(4000):
        h=Fr(1,32); at,_=step(w,P,a,h); v,d=value(*at(I(0,q(h).h)))
        if d.l>0: w,P=at(q(h)); continue          # still growing: the largest value is at the end
        for i in range(m):                        # near the top: value(t) lies in value(t_i) + [0,h/m] * slope
            x0,x1=q(h*i/m),q(h*(i+1)/m); p0,_=value(*at(x0)); _,s=value(*at(I(x0.l,x1.h))); z=p0+I(0,(x1-x0).h)*s
            low=max(low,p0.lo()); high=max(high,z.hi())
            if s.h<0: return low,high,at(x0)[0].hi()
        w,P=at(q(h))
    raise SystemExit('no maximum found')
if __name__=='__main__':
    import time; t=time.time()
    out=[('fluid, p <= rho',1,'force'),('fluid, 3p <= rho',3,'force'),('any matter, pressures <= rho: C^2',1,'charge')]
    for name,a,kind in out:
        lo,hi,w=follow(a,kind); print('%-36s %.9f .. %.9f   at m/r = %.5f'%(name,float(lo),float(hi),float(w)))
        if kind=='charge': print('%-36s %.9f .. %.9f'%('   force C^2/10 - 1/2',float(lo/10-Fr(1,2)),float(hi/10-Fr(1,2))))
    print('%.1f s'%(time.time()-t))
