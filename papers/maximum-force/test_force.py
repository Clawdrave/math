"""Tests: the formulas behind the theorems, and random matter trying to break every bound."""
import math, random, unittest
import sympy as sp
import orbit_constants as O
w,P,D,Q,k=sp.symbols('w P D Q k'); f=1-2*w; g=(w+P)/f; wd=D-w; Pd=2*Q-(D+P)*g
def along(C,w_,P_): return sp.diff(C,w)*w_+sp.diff(C,P)*P_
LIM={'dec':.4480904,'trace':1/6,'fluid':.3648410,'radiation':.1138677,'half':.5,'quarter':.25}
class Formulas(unittest.TestCase):
    def test_structure_equation(self):          # from the metric, 4 pi absorbed in rho, p, p_t
        r=sp.symbols('r',positive=True); m,N,p=[sp.Function(x)(r) for x in 'mNp']; F=1-2*m/r; rho=m.diff(r)/r**2; Np=N*(m+r**3*p)/(r**2*F)
        pt=(F*(Np.diff(r).subs(N.diff(r),Np)/N+Np/(r*N))+F.diff(r)/2*(Np/N+1/r))/2
        v={w:m/r,P:r**2*p,D:r**2*rho,Q:r**2*pt}
        self.assertEqual(sp.simplify(r*(r**2*p).diff(r)-Pd.subs(v,simultaneous=True)),0); self.assertEqual(sp.simplify(r*(m/r).diff(r)-wd.subs(v,simultaneous=True)),0)
    def test_charge_laws(self):
        u=sp.sqrt(f); C=(P+sp.Rational(1,2))/u+(2*k+sp.Rational(1,2))*u
        self.assertEqual(sp.expand(sp.simplify(along(C,wd,Pd)*f*u)-(2*k*w*f-(w+P)**2-2*(k*D-Q)*f)),0)
        C=(P+sp.Rational(1,2))/u+sp.Rational(3,2)*u
        self.assertEqual(sp.expand(sp.simplify(along(C,wd,Pd)*f*u)-(w-3*w**2-P-P**2-(D-P-2*Q)*f)),0)
    def test_crossing_laws(self):               # sides of the two barrier orbits
        s=(P-w,2*P-2*P*g); c=s[0]*Pd-s[1]*wd; self.assertEqual(sp.simplify(c+(D-P)*(2*w*f-(w+P)**2)/f+2*(D-Q)*(P-w)),0)
        a=sp.symbols('a'); s=(a*P-w,2*P-(a+1)*P*g); c=(s[0]*Pd-s[1]*wd).subs(Q,P); self.assertEqual(sp.simplify(c-(D-a*P)*((w+P)*g-2*P)),0)
    def test_closed_forms(self):
        L2=(k+1)*(4*k+1); self.assertEqual(sp.simplify(L2/(2*(4*k+1))-sp.Rational(1,2)-k/2),0); self.assertEqual(sp.expand(k+(2*k+1)**2-L2),0)
    def test_constants(self):
        lo,hi,_=O.follow(1,'force'); self.assertTrue(.36484<lo<hi<LIM['fluid']); lo,hi,_=O.follow(3,'force'); self.assertTrue(.113867<lo<hi<LIM['radiation'])
        c=math.sqrt(O.follow(1,'charge')[1]); self.assertLess(1-((c-math.sqrt(c*c-5))/5)**2,.96297)      # the 0.9630 in the corollary
        lo,hi,_=O.follow(1,'charge'); self.assertTrue(.44809<lo/10-O.Fr(1,2)<hi/10-O.Fr(1,2)<LIM['dec'])
def pick(kind,rnd,w,P):
    """A random state of matter that obeys the rules of its class, given the radial pressure."""
    size=rnd.choice((w,abs(P),.01,.1,1,10,200))*rnd.choice((1,rnd.random()))
    if kind in ('fluid','radiation'):
        a=3 if kind=='radiation' else 1; d=max(a*abs(P) if P>0 else abs(P),0)+rnd.choice((0,size)); return d,lambda D,P:P,lambda P:max(a*P,-P)
    if kind=='dec': d=abs(P)+rnd.choice((0,0,size)); z=rnd.choice((1,1,1,rnd.uniform(-1,1))); return d,lambda D,P:z*D,abs
    if kind=='trace': d=abs(P)+rnd.choice((0,size)); z=rnd.choice((1,1,rnd.random())); return d,lambda D,P:z*(D-P)/2,abs
    kk=.5 if kind=='quarter' else 1; d=rnd.choice((0,size,size)); z=rnd.choice((1,1,1,rnd.uniform(-1,1))); return d,lambda D,P:z*kk*D,lambda P:0
def attack(kind,trials,seed):
    rnd=random.Random(seed); best=-9; low=9; dense=0
    for _ in range(trials):
        w=10**rnd.uniform(-6,-3); P=rnd.choice((0,3*w*rnd.random() if kind in('dec','fluid') else w*rnd.random())); hole=rnd.random()<.25
        if hole: w=.4999*rnd.random()**.3; P=0.                       # start outside a black hole or any other core
        for _ in range(rnd.randrange(1,9)):
            d,q,least=pick(kind,rnd,w,P); stiff=rnd.random()<.4; T=rnd.choice((.02,.1,.4,2))/(1+d); n=40; h=T/n
            for _ in range(n):
                def v(w,P): D=max(d if not stiff else 0,least(P)); return D-w,2*q(D,P)-(D+P)*(w+P)/(1-2*w)
                a,b=v(w,P); w1,P1=w+h/2*a,P+h/2*b
                if not 0<=w1<.499: break
                a,b=v(w1,P1); w,P=w+h*a,P+h*b
                if not 0<=w<.499: break
                best=max(best,P); low=min(low,P) if not hole else low; dense=max(dense,w) if P>=0 and not hole else dense
            if not 0<=w<.499: break
    return best,low,dense
class Attack(unittest.TestCase):
    def test_random_matter(self):
        for kind,trials in (('dec',5000),('trace',4000),('fluid',4000),('radiation',4000),('half',4000),('quarter',3000)):
            best,low,dense=attack(kind,trials,7); self.assertLess(best,LIM[kind]+2e-3,kind); self.assertGreater(best,.6*LIM[kind],kind); self.assertTrue(kind in ('half','quarter') or low>-1.5,kind)   # tension is limited only if |p| <= rho
            k_=.5 if kind=='quarter' else 1; self.assertLess(2*dense,1-(math.sqrt(k_+1)-math.sqrt(k_))**2/(4*k_+1) if kind!='dec' else .96297)
            print('   %-10s limit %.4f, best of %d random bodies %.4f'%(kind,LIM[kind],trials,best))
    def run_to_top(self,w,P,D,Q,h):
        while True:
            v=lambda w,P:(D(w,P)-w,2*Q(w,P)-(D(w,P)+P)*(w+P)/(1-2*w)); a,b=v(w,P); a,b=v(w+h/2*a,P+h/2*b)
            if b<=0: return w,P
            w,P=w+h*a,P+h*b
    def test_bounds_are_reached(self):
        N=2e5
        for kk in (.25,.5,1,2):                 # a steady core, then a heavy thin shell
            u=(2*kk+1)/math.sqrt((kk+1)*(4*kk+1)); w0=(1-u*u)/2; P0=u*math.sqrt(2*kk*w0)-w0; _,top=self.run_to_top(w0,P0*.9999,lambda w,P:N,lambda w,P:kk*N,1e-4/N); self.assertAlmostEqual(top,kk/2,places=3)
        _,top=self.run_to_top(0,0,lambda w,P:N,lambda w,P:(N-P)/2,1e-4/N); self.assertAlmostEqual(top,1/6,places=3)
        y=(1e-7/3,1e-7)                          # stiff core up to the best switching point, then the shell
        while 2*y[0]*(1-2*y[0])>(y[0]+y[1])**2:
            v=lambda w,P:(P-w,2*P-2*P*(w+P)/(1-2*w)); a,b=v(*y); a,b=v(y[0]+5e-4*a,y[1]+5e-4*b); y=(y[0]+1e-3*a,y[1]+1e-3*b)
        _,top=self.run_to_top(*y,lambda w,P:N,lambda w,P:N,1e-4/N); self.assertAlmostEqual(top,LIM['dec'],places=3)
if __name__=='__main__': unittest.main()
