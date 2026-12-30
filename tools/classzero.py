"""Class-zero test over a whole table of open cases.

    python tools/classzero.py path/to/ds.json        rule out open cases
    python tools/classzero.py path/to/ds.json -c     control: no known set may be flagged

ds.json is the table in https://github.com/dmgordo/difference-sets.
 D a (v,k,l) difference set in abelian G, n=k-l, p | v an odd prime not dividing n, w=v/p.
E = image of D in Z[C_p]: 0<=E_i<=w, sum k, sum of squares n+l*w, every other autocorrelation l*w.
Write n = N1*Q with Q=1 or Q = q^e the full power of q in n.
LEMMA(p,Q): every X in Z[C_p] with X X^(-1)=Q^2 is +-Q*g. Q=1 trivial. Otherwise q fixes a translate of X (classical, Q^2 is a
 power of q), so X = x0 on 0 and y_j on the r orbits of <q>, each of length L=ord_p(q). With sum +Q: x0 = Q - L*a, a = sum y_j,
 L*S = Q^2-x0^2, S = sum y_j^2. Need S>=|a|, S=a mod 2, a^2<=r*S. If only a=0 (so x0=Q,S=0) survives, the lemma is proved.
Then T = intersection of <q'> mod p over primes q' | N1 consists of multipliers of E: B = E^(t)E^(-1)-l*w*C_p is divisible by N1
 in Z[C_p] (p does not divide n) and X=B/N1 has X X^(-1)=Q^2, sum Q, so X=Q*g and E^(t)=E*g. A translate of E is fixed by all of T.
So E = e0 on 0 and constant on the (p-1)/o orbits of T, o=|T|. Test: e0=k mod o, e0^2 = n+l*w mod o, 0<=e0<=w,
 Cauchy-Schwarz on the rest, and complete enumeration when there are at most 4 orbits."""
import json,sys
from math import gcd
def fac(x):
    r={};d=2
    while d*d<=x:
        while x%d==0:r[d]=r.get(d,0)+1;x//=d
        d+=1
    if x>1:r[x]=r.get(x,0)+1
    return r
def order(q,p,fp={}):
    if p not in fp:fp[p]=list(fac(p-1))
    o=p-1
    for f in fp[p]:
        while o%f==0 and pow(q,o//f,p)==1:o//=f
    return o
def lemma(p,q,Q):
    if Q==1:return 'trivial'
    L=order(q,p);r=(p-1)//L
    if L%2==0:return f'{q} self-conjugate'   # -1 lies in <q>, so Q divides X (Turyn) and X=+-Qg
    todo=[]
    for a in range(-(2*Q//L)-1,2*Q//L+2):
        x0=Q-L*a
        if a==0 or abs(x0)>Q or (Q*Q-x0*x0)%L:continue
        S=(Q*Q-x0*x0)//L
        if S>=abs(a) and (S-a)%2==0 and a*a<=r*S:todo.append((x0,a,S))
    # a=0 also allows x0=Q, S=0 only
    if not todo:return f'ord={L}'
    return enum(p,q,L,r,todo)
def enum(p,q,L,r,todo,cap=150000):
    # exhaustive: all X = x0 + sum y_j O_j with the listed (x0, sum y, sum y^2); up to units of Z_p the first nonzero orbit is O_0
    from math import comb
    for x0,a,S in todo:
        if S>8 or comb(r-1+S-1,S-1)*2**S>cap or S*L>4000:return None
    H=[1]
    while H[-1]*q%p!=1:H.append(H[-1]*q%p)
    seen=set();O=[]
    for i in range(1,p):
        if i not in seen:o=[i*h%p for h in H];seen.update(o);O.append(o)
    cnt=0
    def zero_ac(X):
        for o in O:
            g=o[0]
            if sum(c*X.get((i+g)%p,0) for i,c in X.items()):return False
        return True
    for x0,a,S in todo:
        def rec(j,a,S,X,first):
            nonlocal cnt
            if S==0:
                if a==0:
                    cnt+=1
                    return zero_ac(X)
                return False
            if abs(a)>S or j>=r:return False
            if not first and rec(j+1,a,S,X,False):return True
            for y in range(1,int(S**.5)+1):
                for t in(y,-y):
                    if rec(j+1,a-t,S-y*y,{**X,**{c:t for c in O[j]}},False):return True
            return False
        if rec(0,a,S,{0:x0} if x0 else {},True):return None
    return f'ord={L}, {cnt} vectors enumerated'
def cz(p,o,k,n,l,w):
    m=(p-1)//o;S2=n+l*w
    for e0 in range(k%o,w+1,o):
        A,R=k-e0,S2-e0*e0
        if R<0 or A<0 or A%o or R%o:continue
        A//=o;R//=o
        if A*A>m*R or R>A*w or (A-R)%2:continue
        if m<=4:
            def rec(i,a,b):
                if i==0:return a==0 and b==0
                if a<0 or b<0 or a*a>i*b:return False
                return any(rec(i-1,a-x,b-x*x) for x in range(min(a,w)+1))
            if w>3000 or rec(m,A,R):return False
        else:return False
    return True
def test(v,k,l,fv=None):
    n=k-l;F=fac(n)
    for p in (fv or fac(v)):
        if p==2 or n%p==0:continue
        w=v//p
        for q in [None]+sorted(F,key=lambda q:q**F[q]):
            Q=q**F[q] if q else 1;P=[x for x in F if x!=q]
            if not P:continue
            o=0
            for x in P:o=gcd(o,order(x%p,p))   # subgroups of the cyclic group mod p: intersection has order gcd
            if o<2 or not cz(p,o,k,n,l,w):continue
            why=lemma(p,q,Q)
            if why:return p,o,Q,why
if __name__=='__main__':
    d=json.load(open(sys.argv[1],encoding='utf8'));bad=0;y=0;seen={}
    def T(key):
        v,k,l,g=eval(key[2:]);c=(v,k,l)
        if c not in seen:seen[c]=test(*c)
        return seen[c]
    for key,e in d.items():
        if e['status'] in('Yes','All') and '-c' in sys.argv:
            y+=1
            if T(key):bad+=1;print('FALSE ALARM',key,T(key))
    print('control: known difference sets',y,'false alarms',bad)
    if '-c' in sys.argv:sys.exit()
    hits=[(key,T(key)) for key,e in d.items() if e['status']=='Open'];hits=[h for h in hits if h[1]]
    print('unsettled cases ruled out:',len(hits),'parameter triples',len({eval(h[0][2:])[:3] for h in hits}))
    for h in hits:print(h[0],'p=%d |T|=%d Q=%d %s'%h[1])
