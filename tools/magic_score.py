"""Estimate how many n x n multiplicative magic squares a target should have, as a natural logarithm.

    python tools/magic_score.py product 10 9e16 1e17     # the best products in a range
    python tools/magic_score.py max 10 190               # the best product using numbers up to 190
    python tools/magic_score.py bound 10                 # what the largest number cannot go below

The estimate is a maximum-entropy count of number sets, times the chance that a random filling gets every line right,
treating lines as independent. It is a guide for searching, not a proof. Only `bound` is exact.
The exponents printed last are what src/bin/multmagic.rs takes."""
import math
import sys
from math import lgamma, log, pi

import numpy as np

PR=[2,3,5,7,11,13,17,19,23,29,31,37]
def smooth(L):
    X=[];F=[]
    for x in range(1,L+1):
        y=x;f=[]
        for p in PR:
            c=0
            while y%p==0:y//=p;c+=1
            f.append(c)
        if y==1:X.append(x);F.append(f)
    return np.array(X),np.array(F,float)
def est(n,e,X,F):
    e=np.array(e,float);k=np.count_nonzero(e);A=F[(F<=e).all(1)][:,:k]
    if len(A)<=n*n:return -1e9,len(A)
    A=np.hstack([np.ones((len(A),1)),A]);b=np.concatenate([[n*n],n*e[:k]]);th=np.zeros(k+1);th[0]=log(n*n/(len(A)-n*n))
    r=1e-3
    def dual(t):
        z=A@t;return np.logaddexp(0,z).sum()-t@b+r/2*(t@t)
    v=dual(th)
    for _ in range(80):
        w=1/(1+np.exp(-np.clip(A@th,-500,500)));g=A.T@w-b+r*th
        if abs(g).max()<1e-3:break
        H=(A*(w*(1-w))[:,None]).T@A+r*np.eye(k+1);d=np.linalg.solve(H,g);s=1.0
        while s>1e-7:
            nv=dual(th-s*d)
            if nv<=v:break
            s/=2
        th=th-s*d;v=nv
    w=1/(1+np.exp(-np.clip(A@th,-500,500)));g=A.T@w-b
    if abs(g).max()>.06:return -1e4-1e2*min(abs(g).sum(),1e4),len(A)
    q=np.clip(w,1e-12,1-1e-12);v=-(q*np.log(q)+(1-q)*np.log(1-q)).sum()
    # v = entropy ; cell covariance within the chosen numbers
    B=A[:,1:];mu=(w@B)/(n*n);C=(B*w[:,None]).T@B/(n*n)-np.outer(mu,mu)
    H=(A*(w*(1-w))[:,None]).T@A
    l1=np.log(np.maximum(np.linalg.eigvalsh(2*pi*n*C),1.0)).sum();s1=1;l2=np.log(np.maximum(np.linalg.eigvalsh(2*pi*H),1.0)).sum();s2=1
    if s1<=0 or s2<=0:return -1e9,len(A)
    return v-.5*l2+lgamma(n*n+1)-log(8)-(2*n+1)*.5*l1,len(A)
def prods(LO,HI,mx=12):
    def g(i,P,e):
        if i==mx:
            if P>=LO:yield P,e
            return
        c=0
        while P<=HI and (i==0 or c<=e[-1]):
            yield from g(i+1,P,e+(c,));P*=PR[i];c+=1
    yield from g(0,1,())
def climb(n,M,X,F):
    # hill climb over exponents
    best=(-1e9,None);seen={}
    rng=np.random.default_rng(1)
    for k in range(4,13):
        if PR[k-1]*n>M:break
        m=F[(F[:,k:]==0).all(1)]
        if len(m)<=n*n:continue
        sd=[]
        for f in(.8,.9,1.0):
            for r in(.3,.5,.7):
                q=np.floor(m.mean(0)*n*f+r);q[:k]=np.maximum(q[:k],1);sd.append(tuple(q.astype(int)))
        cur=max((est(n,q,X,F)[0],q) for q in set(sd))
        for it in range(60):
            rr=[cur]
            for i in range(k):
                for d in(1,-1):
                    t=list(cur[1]);t[i]+=d;t=tuple(t)
                    if t[i]<1:continue
                    if t not in seen:seen[t]=est(n,t,X,F)[0]
                    rr.append((seen[t],t))
            b=max(rr)
            if b==cur:break
            cur=b
        if cur[0]>best[0]:best=cur
    return best
def bound(n):
    """a prime p in the product needs a multiple in each of the n rows, so at least n multiples of p up to M"""
    m = n * n
    while True:
        bad = [p for p in range(2, m + 1) if m // p < n and all(p % q for q in range(2, int(p**0.5) + 1))]
        if sum(all(x % p for p in bad) for x in range(1, m + 1)) >= n * n:
            return m
        m += 1


if __name__=='__main__':
    n=int(sys.argv[2])
    if sys.argv[1]=='bound':
        print(bound(n))
    elif sys.argv[1]=='product':
        LO,HI=float(sys.argv[3]),float(sys.argv[4]);X,F=smooth(n*n*20);R=[]
        for P,e in prods(LO,HI):
            if e[3]==0:continue
            r=est(n,e,X,F)
            if r[0]>0:R.append((r[0],P,e,r[1]))
        R.sort(reverse=True)
        for l,P,e,c in R[:int(sys.argv[5]) if len(sys.argv)>5 else 6]:print(f'{l:.1f}',P,','.join(str(x) for x in e if x))
    else:
        M=int(sys.argv[3]);X,F=smooth(M)
        best=climb(n,M,X,F)
        print(f'{best[0]:.1f}',','.join(str(x) for x in best[1] if x)) if best[0]>-1e3 else print('no target found')
