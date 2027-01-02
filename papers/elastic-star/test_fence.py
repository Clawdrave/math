"""Tests: the formulas behind the proof, attempts to break the fence, and checks that bad fences are refused."""
import math, random, unittest
from fractions import Fraction as Fr
import sympy as sp
import check_fence as A, check_fence_exact as B
C,c=A.load('fence.json')
val=lambda p,M,x:sum(float(v)*M**i*x**j for (i,j),v in p.items())
FM={(i-1,j):i*v for (i,j),v in c.items() if i}; FX={(i,j-1):j*v for (i,j),v in c.items() if j}
def rate(M,x,P,D,Q):                                        # r d/dr of P - F(M,x)
    f=1-2*M; return 2*Q-(D+P)*(M+P)/f-val(FM,M,x)*(D-M)-val(FX,M,x)*(2*D-x-x*(D+P)/f)
class Formulas(unittest.TestCase):
    def test_laws(self):
        r=sp.symbols('r',positive=True); m,a,b=[sp.Function(k)(r) for k in 'mab']; u,v,w=sp.symbols('u v w',positive=True)
        e=sp.Function('e')(u,v,w)                           # any energy; its symmetry is used only through e_v = e_w at v = w
        at=lambda q:q.subs({u:a,v:b,w:b},simultaneous=True).doit()
        E1,E2,R,R1,R2=sp.symbols('E1 E2 R R1 R2')           # e_u, e_v = e_w, e and d(e_u)/dr kept abstract
        f=1-2*m/r; q=1/sp.sqrt(f); db=(a*q-b)/r
        p1,p2=a*E1-R,b*E2-R; da=sp.Symbol('da')
        # dp1/dr = a d(e_u)/dr - 2 e_v db/dr must equal the force balance; solve for d(e_u)/dr
        bal=2*(p2-p1)/r-(R+p1)*(m+r**3*p1)/(r**2*f); dE1=(bal+2*E2*db)/a
        D,P,Q=r**2*R,r**2*p1,r**2*p2; M=m/r; Y=r**2*b*E1
        dM=D-M; dP=2*P+r**3*bal; dY=2*Y+r**3*(db*E1+b*dE1)
        x=sp.sqrt(f)*Y-M-P; dx=sp.sqrt(f)*dY-Y*dM/sp.sqrt(f)-dM-dP
        vals={m:Fr(1,5),r:1,a:Fr(3,4),b:Fr(5,4),E1:Fr(7,5),E2:Fr(4,3),R:Fr(9,10)}
        for k in range(4):
            s={t:(g if t==r else g*Fr(17+3*k+i,17)) for i,(t,g) in enumerate(vals.items())}
            self.assertEqual(sp.simplify((dx-(2*D-x-x*(D+P)/f)).subs(s)),0)
            self.assertEqual(sp.simplify((dP-(2*Q-(D+P)*(M+P)/f)).subs(s)),0)
            self.assertEqual(sp.simplify((2*dM-dx-(-(2*M-x)+x*(D+P)/f)).subs(s)),0)
    def test_sideways_wave(self):
        a,b,E1,E2,s,t=sp.symbols('a b E1 E2 s t',positive=True); K=sp.Matrix([[a*a*(1+s*s),a*b*s],[a*b*s,b*b]])   # matter sheared by s
        g,d=K.trace(),K.det(); root=sp.sqrt(g*g-4*d); hi,lo=sp.sqrt((g+root)/2),sp.sqrt((g-root)/2)
        num={a:sp.Rational(2),b:sp.Rational(1)}; W=(E1*(hi-a)+E2*(lo-b)).subs(num); k=sp.series(W,s,0,3).removeO().coeff(s,2)
        h1,h2=2*E1,E2; self.assertEqual(sp.simplify(k/(h1/2)-4*(h2-h1)/(h1*(1-4))),0)
    def test_two_checkers_use_the_same_inequalities(self):
        rnd=random.Random(5)
        for _ in range(200):
            M=Fr(rnd.randrange(1,4651),10000); x=2*M*Fr(rnd.randrange(0,1001),1000); z=(0,0)
            T,low,h,W,S,small=[v[0][0]/B.ONE for v in B.quantities(B.shift(c,M,x),B.fix(M),B.fix(x),z,z)]
            M,x=float(M),float(x); f=1-2*M; P=val(c,M,x); y=x+M+P; D=(-P+math.sqrt(P*P+2*y*y/f))/2
            self.assertAlmostEqual(low,-f*rate(M,x,P,P,P),places=9)
            if D>=P: self.assertEqual(rate(M,x,P,D,D)<0,(h>0 and W>0) or S>0)
            self.assertAlmostEqual(T/f,(rate(M,x,P,2*P,P)-rate(M,x,P,P,P))/-P if P>1e-3 else T/f,places=6)
class Attack(unittest.TestCase):
    def test_random_matter_cannot_cross(self):
        rnd=random.Random(1); n=0; worst=-9
        while n<200000:
            M=float(C)*rnd.random()**rnd.choice((1,3)); x=2*M*rnd.random(); P=val(c,M,x)
            if P<0: continue
            f=1-2*M; Y2=(x+M+P)**2/f; D=P+rnd.expovariate(1)*rnd.choice((.01,.1,1,10)); lo=Y2/(D+P)-D
            if rnd.random()<.6:
                hi=min(D,lo)
                if hi<P or D+P>math.sqrt(Y2): continue
                Q=hi if rnd.random()<.5 else rnd.uniform(P,hi)
            else:
                if D+P<math.sqrt(Y2): continue
                Q=P if rnd.random()<.5 else rnd.uniform(max(lo,-D),P) if max(lo,-D)<=P else P
            n+=1; worst=max(worst,rate(M,x,P,D,Q))
        self.assertLess(worst,0)
class BadFences(unittest.TestCase):
    def build(self,C2,change=None):
        import json
        out={}
        for i,j,a in json.loads(open("fence.json").read())["pi"]:
            a=Fr(a)+(change or {}).get((i,j),0); out[i,j]=out.get((i,j),0)+C2*a; out[i+1,j]=out.get((i+1,j),0)-a
        return out
    def test_refused(self):
        for C2,ch in ((Fr(4648,10000),None),(C,{(0,0):Fr(-1,20)}),(C,{(1,1):Fr(2)}),(C,{(3,0):Fr(-20)})):
            bad=self.build(C2,ch); self.assertIsNot(A.run(bad,C2)[0],True)
    def test_refused_exact(self):
        self.assertFalse(B.check(self.build(Fr(4648,10000)),Fr(4648,10000),maxboxes=1500)[0])
if __name__=='__main__': unittest.main()
