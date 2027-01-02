"""The near-optimal star: density rho0 and sideways pressure rho0 everywhere, radial pressure falling from rho0 to 0.

With r = sqrt(3/2) sin(chi), z = sin^2(chi/2) and N(z) = sum c_k z^k, c_0 = 1, c_{k+1} = c_k (k^2+k+4)/(k+1)^2,
the radial pressure is p = ((1-2z) N'/N - 1)/3 and the mass is m = 2 sqrt(6) (z(1-z))^(3/2).
This program encloses the surface z* and the mass with fractions only."""
from fractions import Fraction as Fr
def series(z,K=60):                       # enclosures of N and N' for 0 <= z <= 1/2
    c=Fr(1); n=d=Fr(0); w=Fr(1)           # w = z^k
    for k in range(K):
        n+=c*w; c1=c*Fr(k*k+k+4,(k+1)**2); d+=(k+1)*c1*w; c=c1; w*=z
    # after K terms successive terms shrink at least by q = z (1+3/K)(1+2/K) in both series
    q=z*(1+Fr(3,K))*(1+Fr(2,K)); tail=(K+1)*c*Fr(K*K+K+4,(K+1)**2)*w/(1-q); return (n,n+tail),(d,d+(K+1)*tail)
def sign(z):                              # sign of (1-2z)N' - N, that is of the radial pressure
    n,d=series(z); lo,hi=(1-2*z)*d[0]-n[1],(1-2*z)*d[1]-n[0]; return 1 if lo>0 else -1 if hi<0 else 0
def surface(digits=12):
    a,b=Fr(0),Fr(1,2)
    while b-a>Fr(1,10**digits):
        m=Fr(round((a+b)/2*2**60),2**60); s=sign(m); assert s; a,b=(m,b) if s>0 else (a,m)
    return a,b
def mass_squared(z): return 24*(z*(1-z))**3
if __name__=='__main__':
    a,b=surface(); lo,hi=mass_squared(a),mass_squared(b); assert Fr('0.540058')**2<lo and hi<Fr('0.540059')**2
    print('surface at z* = %.10f, compactness %.6f'%(a,float(2*a*(1-a)))); print('PROVED: 0.540058 < m sqrt(4 pi rho0) < 0.540059 for this star (%.9f)'%float(lo)**.5)
