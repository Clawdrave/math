"""Tests of the mass limit: the formulas, attempts to break it, and checks that wrong fences are refused."""
import json, math, random, unittest
from fractions import Fraction as Fr
import sympy as sp
import check_mass as A, check_mass_exact as B, uniform_star as U
M,c=A.load('mass_fence.json'); CF={k:float(v) for k,v in c.items()}
val=lambda p,w,s:sum(v*w**i*s**j for (i,j),v in p.items())
FW={(i-1,j):i*v for (i,j),v in CF.items() if i}; FS={(i,j-1):j*v for (i,j),v in CF.items() if j}
def rate(w,s,P,D,Q): return 2*Q-(D+P)*(w+P)/(1-2*w)-val(FW,w,s)*(D-w)-val(FS,w,s)*2*s      # r d/dr (P - F)
def star(rho,pt,pc,h=.004):
    """Integrate the structure equations for given rho(r) and p_t(r,rho,p); returns m where p_r reaches 0."""
    f=lambda r,m,p:(r*r*rho(r),2*(pt(r,rho(r),p)-p)/r-(rho(r)+p)*(m+r**3*p)/(r*(r-2*m)))
    r=1e-3; m=rho(0)*r**3/3; p=pc
    while r<1.3:
        k1=f(r,m,p); k2=f(r+h/2,m+h/2*k1[0],p+h/2*k1[1]); k3=f(r+h/2,m+h/2*k2[0],p+h/2*k2[1]); k4=f(r+h,m+h*k3[0],p+h*k3[1])
        q=p+h/6*(k1[1]+2*k2[1]+2*k3[1]+k4[1])
        if q<0 or q>rho(r+h):
            if h<1e-6: return m,r,q<0
            h/=4; continue
        m+=h/6*(k1[0]+2*k2[0]+2*k3[0]+k4[0]); p=q; r+=h
        if 2*m>=r: return m,r,False
    return m,r,False
class Formulas(unittest.TestCase):
    def test_laws_from_einstein(self):
        r=sp.symbols('r',positive=True); m,N,p=[sp.Function(k)(r) for k in 'mNp']; f=1-2*m/r
        rho=m.diff(r)/r**2; Np=N*(m+r**3*p)/(r**2*f)
        # tangential Einstein equation, in units where 4 pi is absorbed: 2 p_t = f(N''/N + N'/(rN)) + f'/2 (N'/N + 1/r)
        pt=(f*(Np.diff(r).subs(N.diff(r),Np)/N+Np/(r*N))+f.diff(r)/2*(Np/N+1/r))/2
        w,s,P=m/r,r**2,r**2*p; D,Q=r**2*rho,r**2*pt
        self.assertEqual(sp.simplify(r*P.diff(r)-(2*Q-(D+P)*(w+P)/f)),0); self.assertEqual(sp.simplify(r*w.diff(r)-(D-w)),0)
    def test_uniform_star(self):
        z=sp.symbols('z',positive=True); n=sp.Function('N')
        # N'' from the equation z(1-z)N'' + (1-2z)N' - 4N = 0, whose series is c_{k+1}(k+1)^2 = c_k (k^2+k+4)
        k=sp.symbols('k'); self.assertEqual(sp.expand((k+1)*k+(k+1)-(k+1)**2),0); self.assertEqual(sp.expand(k*(k-1)+2*k+4-(k*k+k+4)),0)
        a,b=sp.symbols('a b'); y=a/b; dy=((4*b-(1-2*z)*a)/(z*(1-z))*b-a*a)/b**2; p=((1-2*z)*y-1)/3; dp=(-2*y+(1-2*z)*dy)/3
        # r = sqrt(6 z(1-z)), m = r^3/3, rho = p_t = 1: compare r dp/dr = dp/dz * 2z(1-z)/(1-2z) with the force balance
        R2=6*z*(1-z); w=R2/3; self.assertEqual(sp.simplify(dp*2*z*(1-z)/(1-2*z)-(2*(1-p)-(1+p)*(w+R2*p)/(1-2*w))),0)
    def test_two_checkers_use_the_same_inequalities(self):
        rnd=random.Random(5); z=(0,0)
        for _ in range(200):
            w=Fr(rnd.randrange(1,4999),10000); s=min(3*w,M*M/w**2)*Fr(rnd.randrange(0,1001),1000); s=Fr(round(s*10**6),10**6)
            slope,atP,atS,d=[v[0][0]/B.ONE for v in B.quantities(B.shift(c,w,s),B.fix(w),B.fix(s),z,z)]
            w,s=float(w),float(s); f=1-2*w; P=val(CF,w,s); big=1+abs(P)**2+abs(val(FW,w,s))+abs(val(FS,w,s))
            self.assertLess(abs(atP+f*rate(w,s,P,P,P)),1e-8*big); self.assertLess(abs(atS+f*rate(w,s,P,s,s)),1e-8*big)
            self.assertLess(abs(slope-f*(rate(w,s,P,0,0)-rate(w,s,P,1,1))),1e-8*big); self.assertLess(abs(d-s+P),1e-8*big)
class Attack(unittest.TestCase):
    def test_random_matter_cannot_cross(self):
        rnd=random.Random(1); n=0; worst=-9
        while n<200000:
            w=.5*rnd.random()**rnd.choice((1,3)); s=min(3*w,float(M)**2/w**2)*rnd.random()**rnd.choice((.2,1)); P=val(CF,w,s)
            if P<0: continue
            D=max(P,s)+rnd.expovariate(1)*rnd.choice((0,.01,.1,1,10)); Q=D if rnd.random()<.5 else rnd.uniform(-D,D); n+=1; worst=max(worst,rate(w,s,P,D,Q))
        self.assertLess(worst,0)
    def test_random_stars_stay_below(self):
        rnd=random.Random(2); best=0
        for _ in range(1500):
            k=rnd.randrange(1,5); cut=sorted(rnd.uniform(0,1.2) for _ in range(k)); amp=rnd.choice((.02,.3,3)); lev=[1+amp*rnd.random()**2 for _ in range(k+1)]
            rho=lambda r:lev[sum(r>=x for x in cut)]; q=rnd.choice((1,1,.9,.5)); pc=min(lev)*rnd.choice((1,.9,.5))
            if pc>lev[0]: pc=lev[0]
            best=max(best,star(rho,lambda r,e,p:p+q*(e-p),pc)[0])
        self.assertLess(best,float(M)); self.assertGreater(best,.5)
    def test_uniform_star_by_direct_integration(self):
        m,r,ok=star(lambda r:1.,lambda r,e,p:1.,1.-1e-9); self.assertTrue(ok); self.assertAlmostEqual(m,.540058,places=4)
        a,b=U.surface(8); self.assertAlmostEqual(float(U.mass_squared(a))**.5,m,places=4)
class WrongFences(unittest.TestCase):
    def build(self,M2,change=None):
        out={}
        for i,j,a in json.load(open('mass_fence.json'))['pi']:
            a=Fr(a)+(change or {}).get((i,j),0); out[i,j]=out.get((i,j),0)+M2*a; out[i+2,j+1]=out.get((i+2,j+1),0)-a
        return out
    def test_refused(self):
        for m,ch in ((Fr(54,100),None),(M,{(0,0):Fr(-1,10)}),(M,{(1,1):Fr(-9)}),(M,{(4,1):Fr(300)})):
            bad=self.build(m*m,ch); self.assertIsNot(A.run(bad,m*m)[0],True); self.assertFalse(B.prove(m,bad)[0])
if __name__=='__main__': unittest.main()
