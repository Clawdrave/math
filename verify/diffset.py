"""Independent check that certain abelian difference sets cannot exist.

    python verify/diffset.py [results/difference-sets/ruled-out.json]

Shares no code with the search in tools/classzero.py. The argument is in
problems/difference-sets/README.md. Everything is recomputed with plain sets
and lists: the lemma is checked by enumerating ALL vectors, with no symmetry
shortcuts, and testing the full autocorrelation of each one.
"""
import json
import sys
from itertools import combinations, permutations
from pathlib import Path

DEFAULT = Path(__file__).resolve().parent.parent / "results" / "difference-sets" / "ruled-out.json"


def powers(q,p):
    out=[1];x=q%p
    while x!=1:out.append(x);x=x*q%p
    return out
def primes(n):
    out=[];d=2
    while n>1:
        if n%d==0:out.append(d)
        while n%d==0:n//=d
        d+=1 if d*d<=n or n==1 else n-d if n>d else 1
    return out
def signed(S,a):
    """multisets of nonzero integers with sum of squares S and sum a, as sorted tuples"""
    def go(S,a,m):
        if S==0:
            if a==0:yield ()
            return
        for y in range(min(m,int(S**.5)),0,-1):
            for t in(y,-y):
                for r in go(S-y*y,a-t,y):yield (t,)+r
    return {tuple(sorted(x)) for x in go(S,a,S)}
def arrangements(ms,places):
    if not ms:yield {};return
    for c in combinations(range(places),len(ms)):
        for s in set(permutations(ms)):yield dict(zip(c,s))
def lemma(p,Q,q):
    H=powers(q,p);L=len(H);left=set(range(1,p));O=[]
    while left:
        i=min(left);o=[i*h%p for h in H];O.append(o);left-=set(o)
    seen=0
    for x0 in range(-Q,Q+1):
        if (Q-x0)%L or (Q*Q-x0*x0)%L:continue
        a,S=(Q-x0)//L,(Q*Q-x0*x0)//L
        if (x0,S)==(Q,0):continue
        for ms in signed(S,a):
            if len(ms)>len(O):continue
            for A in arrangements(ms,len(O)):
                seen+=1;X=[0]*p;X[0]=x0
                for j,y in A.items():
                    for c in O[j]:X[c]=y
                if all(sum(X[c]*X[(c+o[0])%p] for c in range(p))==0 for o in O):return False,L,seen
    return True,L,seen
def check(v,k,l,p,q,Q):
    """returns (proved, explanation)"""
    n=k-l;w=v//p
    assert k*(k-1)==l*(v-1) and v==p*w and n%p
    assert p>2 and all(p%d for d in range(2,int(p**.5)+1)) and n%Q==0 and (n//Q)%q and primes(Q)==[q]
    P=primes(n//Q)
    T=set.intersection(*(set(powers(x,p)) for x in P));o=len(T);r=(p-1)//o
    assert o>1
    good,L,seen=lemma(p,Q,q)
    S2=n+l*w
    def fill(r,A,R):
        if r==0:return A==0==R
        return A>=0 and R>=0 and A*A<=r*R and any(fill(r-1,A-x,R-x*x) for x in range(min(A,w)+1))
    left=[e for e in range(w+1) if (k-e)%o==0 and (S2-e*e)%o==0 and fill(r,(k-e)//o,(S2-e*e)//o)]
    return good and not left,(f'n={n}={n//Q}*{Q}; {p} classes of size {w}; multiplier group of order {o}; lemma '
        f'{"holds" if good else "FAILS"} ({seen} vectors); class 0 is {k%o} mod {o} and at most {w}; values left: {left}')


def main():
    rows=json.loads(Path(sys.argv[1] if len(sys.argv)>1 else DEFAULT).read_text(encoding='utf8'))
    bad=0
    for x in rows:
        ok,why=check(x['v'],x['k'],x['lambda'],x['p'],x['q'],x['Q']);bad+=not ok
        print('IMPOSSIBLE' if ok else 'NOT PROVED',(x['v'],x['k'],x['lambda']),why,flush=True)
    print(len(rows)-bad,'of',len(rows),'proved');return bad


if __name__=='__main__':
    sys.exit(1 if main() else 0)
