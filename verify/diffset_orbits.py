"""Proves that a (v,k,l) difference set exists in no abelian group with C_m as a quotient, where gcd(m, k-l) = 1.

    python verify/diffset_orbits.py                      # results/difference-sets/orbits.json, all but the 6 slowest
    python verify/diffset_orbits.py --all                # those too (up to about 25 minutes)
    python verify/diffset_orbits.py 10791 1080 108 1199  # one case

Sorts the group into m classes and shows that no list of class counts works. Multipliers force the counts to be
constant on orbits; each multiplier rests on a lemma that is proved here by the same exhaustive search. One classical
shortcut (Turyn): if some power of q is -1 mod m and q^(2c) divides n, all counts agree mod q^c."""
import json,sys
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path
from math import gcd,isqrt
def fac(x):
    r={};d=2
    while d*d<=x:
        while x%d==0:r[d]=r.get(d,0)+1;x//=d
        d+=1
    if x>1:r[x]=r.get(x,0)+1
    return r
def powers(q,m):
    s=set();x=1%m
    while x not in s:s.add(x);x=x*q%m
    return s
def orbits(m,T):
    left=set(range(m));O=[]
    while left:
        i=min(left);o={i*t%m for t in T};left-=o;O.append(sorted(o))
    return O
def turyn(m,n,s):
    """(a,r) with every entry = r mod a, or None if impossible"""
    a=1
    for q,c in fac(n).items():
        if m%q and (m<=2 or m-1 in powers(q,m)):
            if c%2:return None
            a*=q**(c//2)
    return a,s*pow(m,-1,a)%a if a>1 else 0
class TooBig(Exception):pass
def solve(m,T,s,n,lw,signed,cnt,limit):
    """E E^-1 = n + lw/m * Z_m with lw = lambda*v (0 for the lemma); entries lie in [0, cap/m], cap=v, unless signed."""
    lw,cap=lw
    if m==1:return [[s]] if s*s==n+lw else []
    r=max(fac(m));h=m//r;below=solve(h,{t%h for t in T},s,n,(lw,cap),signed,cnt,limit)
    if not below:return []
    off=lw//m;S2=n+off;hi=cap//m if not signed else isqrt(S2);lo=-hi if signed else 0
    t=turyn(m,n,s)
    if t is None:return []
    step,res=t;xs=[x for x in range(lo,hi+1) if x%step==res]
    O=orbits(m,T);home={}
    for o in O:home.setdefault(min(a%h for a in o),[]).append(o)
    blocks=[]
    for c,os in home.items():
        size=len({a%h for a in os[0]});blocks.append((c,size,sorted(os,key=len,reverse=True)))
    blocks.sort(key=lambda b:len(b[2]));out=[]
    for Y in below:
        floor=[0]*(len(blocks)+1)
        for i in range(len(blocks)-1,-1,-1):c,size,os=blocks[i];floor[i]=floor[i+1]+size*(-(-Y[c]*Y[c]//r))
        E=[0]*m
        def go(i,j,need,left,q):
            cnt[0]+=1
            if cnt[0]>limit:raise TooBig
            if i==len(blocks):
                if q==0 and all(sum(E[a]*E[a+o[0]-m] for a in range(m))==off for o in O if o[0]):out.append(E[:])
                return
            c,size,os=blocks[i]
            if j==len(os):
                if need==0:
                    nx=blocks[i+1][0] if i+1<len(blocks) else None
                    go(i+1,0,Y[nx] if nx is not None else 0,r,q)
                return
            room=q-floor[i+1]
            if room<0 or size*need*need>left*room:return
            u=len(os[j])//size
            if not signed and (need<0 or need>left*hi):return
            for x in ([need//u] if left==u and need%u==0 else [] if left==u else xs):
                if not lo<=x<=hi or x%step!=res:continue
                if u*size*x*x>room:
                    if x>0:break
                    continue
                for a in os[j]:E[a]=x
                go(i,j+1,need-u*x,left-u,q-u*size*x*x)
        go(0,0,Y[blocks[0][0]],r,S2)
    return out
def fixed_translate(m,T,s):return gcd(s,m)==1 or any(gcd(t-1,m)==1 for t in T)
KNOWN={}
def lemma(m,Q,limit=3*10**6):
    """True only if every X in Z[C_m] with X X^-1 = Q^2 is proved to be +-Q*g"""
    if Q==1 or m==1:return True
    if (m,Q) in KNOWN:return KNOWN[m,Q]
    KNOWN[m,Q]=False
    if gcd(Q,m)==1 and all(m<=2 or m-1 in powers(q,m) for q in fac(Q)):KNOWN[m,Q]=True   # Turyn
    elif gcd(Q,m)==1:
        T=multipliers(m,Q*Q,Q,Q)
        if len(T)>1:
            try:X=solve(m,T,Q,Q*Q,(0,0),True,[0],limit);KNOWN[m,Q]=bool(X) and all(sum(c!=0 for c in x)==1 for x in X)
            except TooBig:pass
    return KNOWN[m,Q]
def multipliers(m,n,s,below,qmax=130,only=None):
    T={1%m}
    for Q in only or range(1,min(below,qmax+1,n)):
        if n%Q or gcd(n//Q,m)>1:continue
        t=set.intersection(*(powers(r,m) for r in fac(n//Q)))
        if not t<=T and lemma(m,Q):T={a*b%m for a in T for b in t};USED.setdefault((m,n),[]).append(Q)
    return T if fixed_translate(m,T,s) else {1%m}
USED={}
def check(v,k,l,m,limit=10**9,only=None):
    # only: the Q to use. Each lemma is still proved here; this just skips attempts known to lead nowhere.
    n=k-l;assert k*(k-1)==l*(v-1) and v%m==0
    T=multipliers(m,n,k,131,only=only);c=[0]
    try:E=solve(m,T,k,n,(l*v,v),False,c,limit)
    except TooBig:return None,f'too big, |T|={len(T)}'
    return not E,f'n={n} classes={m} of size {v//m} |T|={len(T)} orbits={len(orbits(m,T))} lemmas Q={USED.get((m,n))} nodes={c[0]} images={len(E)}'
def row(x):return x,check(x['v'],x['k'],x['lambda'],x['m'],only=x['Q'])
if __name__=='__main__':
    if len(sys.argv)==5:print(check(*map(int,sys.argv[1:])));sys.exit()
    X=json.loads((Path(__file__).parents[1]/'results/difference-sets/orbits.json').read_text());good=0
    if '--all' not in sys.argv:X=[x for x in X if x['nodes']<2e7]
    with ProcessPoolExecutor() as p:
        for x,(r,why) in p.map(row,X):good+=r is True;print('IMPOSSIBLE' if r else 'NOT PROVED',(x['v'],x['k'],x['lambda']),why,flush=True)
    print(good,'of',len(X),'proved');sys.exit(good!=len(X))
