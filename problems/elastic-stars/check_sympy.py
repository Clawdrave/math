# usage: python check_sympy.py ../../results/elastic-stars/causal-c0.4639.txt 300      (needs sympy and mpmath)
# Independent check: starts from the energy function alone, n_r,n_t as unknowns, full 3x3 wave matrix in every direction.
import sys
from mpmath import mp, mpf, sqrt, matrix, eigsy, cos, sin, pi
import sympy as sp
mp.dps=30
def load(f):
    L=open(f).read().split('\n'); A=sp.Rational(1); cs=[]
    for l in L[1:]:
        v=l.split()
        if len(v)==4: cs.append((int(v[0]),int(v[1]),int(v[2]),sp.Rational(v[3])))
    return 0,cs
t0,cs=load(sys.argv[1]); scale=mpf('1.3')   # units only: compactness does not see it
n1,n2,n3=sp.symbols('n1 n2 n3',positive=True)
z=[n1**2-1,n2**2-1,n3**2-1]; E1=sum(z);E2=z[0]*z[1]+z[0]*z[2]+z[1]*z[2];E3=z[0]*z[1]*z[2]
rho=sum(c*E1**a*E2**b*E3**d for a,b,d,c in cs); N=(n1,n2,n3)
g=[sp.diff(rho,x) for x in N]; H=[[sp.diff(g[i],N[j]) for j in range(3)] for i in range(3)]
F=sp.lambdify(N,[rho]+g+[H[i][j] for i in range(3) for j in range(3)],'mpmath',cse=True)
def ev(a,b):
    v=F(a,b,b); v=[x*scale for x in v]; return v[0],v[1:4],[v[4:7],v[7:10],v[10:13]]
def rhs(r,s):
    m,a,b=s; e,g,h=ev(a,b); pr=a*g[0]-e; pt=b*g[1]-e; f=1-2*m/r
    phi=(m+r**3*pr)/(r*r*f)                         # units 4 pi = 1
    db=b/r*(a/b/sqrt(f)-1)                          # n_t = R/r, n_r=R' sqrt(f)
    dp=2*(pt-pr)/r-(e+pr)*phi                       # TOV
    # dp_r = a*(h00 da + 2 h01 db) + g0 da - g0 da - 2 g1 db
    da=(dp-2*(a*h[0][1]-g[1])*db)/(a*h[0][0])
    return [r*r*e,da,db],pr,pt,e
# Waves: energy as a function of the full 3x3 deformation matrix F; all 9x9 second derivatives taken by sympy, nothing by hand.
Fs=sp.Matrix(3,3,lambda i,j:sp.Symbol('F%d%d'%(i,j))); B=Fs*Fs.T-sp.eye(3)
I1=B.trace(); I2=(I1**2-(B*B).trace())/2; I3=B.det(method='berkowitz')
y1,y2,y3=sp.symbols('y1:4'); rhoy=sum(c*y1**a*y2**b*y3**d for a,b,d,c in cs); Y=(y1,y2,y3)
fl=list(Fs); dg={Fs[i,j]:(N[i] if i==j else 0) for i in range(3) for j in range(3)}
dI=[[sp.diff(I,v).subs(dg) for v in fl] for I in (I1,I2,I3)]; ddI=[[[sp.diff(I,v,w).subs(dg) for w in fl] for v in fl] for I in (I1,I2,I3)]
suby={y1:E1,y2:E2,y3:E3}; ry=[sp.diff(rhoy,v).subs(suby) for v in Y]; ryy=[[sp.diff(rhoy,v,w).subs(suby) for w in Y] for v in Y]
HF=[[sum(ryy[p][q]*dI[p][i]*dI[q][j] for p in range(3) for q in range(3))+sum(ry[p]*ddI[p][i][j] for p in range(3)) for j in range(9)] for i in range(9)]
HFl=sp.lambdify(N,sum(HF,[]),'mpmath',cse=True)
def waves(a,b,nth=90):
    e,g,h=ev(a,b); n=[a,b,b]; v=[x*scale for x in HFl(a,b,b)]; W=lambda A,i,B_,j:v[9*(3*A+i)+3*B_+j]
    lo,hi=mpf(10),mpf(-10)
    for t in range(nth+1):
        th=pi/2*t/nth; k=[cos(th),sin(th),mpf(0)]
        M=matrix(3,3)
        for A in range(3):
            for C in range(3): M[A,C]=sum(W(A,i,C,j)*k[i]*k[j] for i in range(3) for j in range(3))/sqrt(g[A]/n[A]*g[C]/n[C])
        ew=eigsy(M,eigvals_only=True); lo=min(lo,ew[0]);hi=max(hi,ew[2])
    return lo,hi
if __name__=='__main__':
    steps=int(sys.argv[2]); e,g,h=ev(mpf(1),mpf(1)); p=g[0]-e; print('centre rho,p',mp.nstr(e,8),mp.nstr(p,8))
    h_=ev(mpf(1),mpf(1)); cb=(h_[2][0][0]+2*h_[2][0][1])/3; print('squeeze speed^2 at centre (positive = resists squeezing)',mp.nstr(cb/(g[0]),6)); R=mpf(1)
    r=mpf(1)/200
    # series start: a=1+A r^2, b=1+B r^2 (regularity a=(r b)' sqrt f -> A=3B-e/3)
    # p_r = p + P r^2, p_t = p + Q r^2 ; R = r(1+B r^2): n_t=1+B r^2, n_r = 1+(3B - e/3) r^2 ; 2P = 2(Q-P) - (e+p)(e/3+p)
    def PQ(Bc):
        A=3*Bc-e/3; d=mpf(10)**-12; ee,gg,_=ev(1+A*d,1+Bc*d); pp=(1+A*d)*gg[0]-ee; qq=(1+Bc*d)*gg[1]-ee; return (pp-p)/d,(qq-p)/d
    res=lambda Bc:(lambda PQ_:2*PQ_[0]-2*(PQ_[1]-PQ_[0])+(e+p)*(e/3+p))(PQ(Bc)); r0_,r1_=res(mpf(0)),res(mpf(1)); Bc=-r0_/(r1_-r0_)
    s=[e*r**3/3,1+(3*Bc-e/3)*r*r,1+Bc*r*r]; hmax=mpf(1)/steps; hst=min(hmax,r/8)
    worst=dict(lo=mpf(9),hi=mpf(-9),dec=mpf(-9),pmin=mpf(9)); prev=None
    k=0
    while True:
        k1,pr,pt,e=rhs(r,s)
        if (k%(steps//100)==0 or r>mpf('0.95')) and pr>0:
            lo,hi=waves(s[1],s[2]); worst['lo']=min(worst['lo'],lo); worst['hi']=max(worst['hi'],hi)
            worst['dec']=max(worst['dec'],max(pr,pt)/e); worst['pmin']=min(worst['pmin'],pr,pt)
            print(*(mp.nstr(x,7) for x in (r,s[0]/r,e,pr,pt,lo,hi)))
        if pr<=0 or k>steps*1.2+900: break
        hst=min(hmax,r/8)
        if pr<mpf('0.1'): hst=hmax/10
        prev=(r,list(s),pr)
        q=lambda s,k,c:[x+c*y for x,y in zip(s,k)]
        k2=rhs(r+hst/2,q(s,k1,hst/2))[0]; k3=rhs(r+hst/2,q(s,k2,hst/2))[0]; k4=rhs(r+hst,q(s,k3,hst))[0]
        sn=[x+hst/6*(a+2*b+2*c+d) for x,a,b,c,d in zip(s,k1,k2,k3,k4)]
        if rhs(r+hst,sn)[1]<0:            # would overshoot the surface: halve the step until it is hit to 1e-12
            hmax/=2
            if hst>mpf(10)**-13 and pr>mpf(10)**-12: hmax=min(hmax,hst*5); continue
        s=sn; r+=hst; k+=1
    if pr<=0:
        z=prev[2]/(prev[2]-pr); rs=prev[0]+z*hst; ms=prev[1][0]+z*(s[0]-prev[1][0]); print('surface r',mp.nstr(rs,10),'C=',mp.nstr(ms/rs,10))
    print({k:mp.nstr(v,8) for k,v in worst.items()})
