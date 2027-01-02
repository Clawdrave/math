"""Search for a mass fence. This is how mass_fence.json was found; the proof does not depend on it.

Usage: python find_mass_fence.py [M] [degree] [output.json]      (about half a minute; then run check_mass.py on the output)"""
import json, os, sys, time
import numpy as np
sys.path.insert(0,os.path.join(os.path.dirname(os.path.abspath(__file__)),'..','elastic-star'))
from find_fence import linprog, Ch, Po
class Fence:
    def __init__(s,Mc,deg): s.K=Mc*Mc; s.deg=deg; s.ix=[(i,j) for i in range(deg+1) for j in range(deg+1-i)]
    def basis(s,w,z):
        E=np.eye(s.deg+1); T=lambda t:[Ch.chebval(t,e) for e in E]; d=lambda t:[Ch.chebval(t,Ch.chebder(e))+0*t for e in E]
        a,b,da,db=T(4*w-1),T(z/.7-1),d(4*w-1),d(z/.7-1); k=s.K-w*w*z
        return [np.array(q).T for q in ([k*a[i]*b[j] for i,j in s.ix],[(k*da[i]*4-2*w*z*a[i])*b[j] for i,j in s.ix],[(k*db[j]/.7-w*w*b[j])*a[i] for i,j in s.ix])]
def grid(Mc,n1,n2):
    a,h=[(1-np.cos(np.linspace(0,np.pi,n)))/2 for n in (n1,n2)]; w,h=np.meshgrid(np.maximum(.5*a,1e-6),h); w,h=w.ravel(),h.ravel(); return w,h*np.minimum(3*w,(Mc*Mc-1e-9)/w**2)
def rules(w,z,P,Fw,Fs):
    f=1-2*w; D=np.maximum(P,z); dD=np.where(P>z,1.,0.); size=.02+w+z
    return [(2*f-(w+P)-f*Fw,0*w-1,-f,0*w),
            tuple(q/size for q in (f*(2*D-Fw*(D-w)-2*z*Fs)-(D+P)*(w+P),(2*f-(w+P)-f*Fw)*dD-(w+P)-(D+P),-f*(D-w),-2*z*f))]
def improve(Mc,deg,v,seconds,low=.02,log=False):
    F=Fence(Mc,deg); M,x=grid(Mc,40,22); Md,xd=grid(Mc,241,121); dense=F.basis(Md,xd); t0=time.time(); reach=.1; best=(9,v)
    div=lambda w,z:Mc*Mc-w*w*z+1e-12
    worst=lambda B,M,x,v:np.maximum(np.max([q[0] for q in rules(M,x,*[b@v for b in B])],0),low-(B[0]@v)/div(M,x))
    while time.time()-t0<seconds:
        B=F.basis(M,x); q=rules(M,x,*[b@v for b in B]); now=worst(B,M,x,v).max(); pi=B[0]/div(M,x)[:,None]
        A=np.vstack([sum(d[:,None]*b for d,b in zip(r[1:],B)) for r in q]+[-pi]); b=np.concatenate([-r[0] for r in q]+[pi@v-low])
        st=B[0][::4]; A=np.block([[A,-np.ones((len(A),1))],[st,np.zeros((len(st),1))],[-st,np.zeros((len(st),1))]])
        try: d=linprog(np.eye(len(v)+1)[-1],A,np.concatenate([b,np.full(2*len(st),reach)]))
        except np.linalg.LinAlgError: reach/=2; continue
        hope,got=now-d[-1],now-worst(B,M,x,v+d[:-1]).max()
        if got>0: v=v+d[:-1]
        reach=min(1.6*reach,.3) if got>hope/2 else .35*reach
        if hope<1e-4 or reach<1e-6 or 0<got<2e-4:
            e=worst(dense,Md,xd,v); now-=max(got,0)
            if log: i=e.argmax(); print('   pts',len(M),'sample %.4f dense %.4f at w=%.3f s=%.3f'%(now,e.max(),Md[i],xd[i]),flush=True)
            if e.max()<best[0]: best=(e.max(),v.copy())
            new=np.where(e>now+2e-3+.25*max(0,e.max()-now))[0]
            if not len(new): break
            new=new[np.argsort(-e[new])]; _,u=np.unique(new//241//4*1000+new%241//6,return_index=True); M,x,reach=np.append(M,Md[new[u]]),np.append(x,xd[new[u]]),.05
    return best
def write(M,deg,v,dig,out):
    F=Fence(float(M),deg); n=deg+1; A=np.zeros((n,n))
    def pw(k,s):
        r=np.zeros(1)
        for a in Ch.cheb2poly(np.eye(n)[k])[::-1]: r=Po.polyadd(Po.polymul(r,[-1,s]),[a])
        return np.pad(r,(0,n))[:n]
    for (i,j),c in zip(F.ix,v): A+=c*np.outer(pw(i,4),pw(j,1/.7))
    json.dump({'M':M,'pi':[[i,j,'%.*f'%(dig,A[i,j])] for i,j in F.ix]},open(out,'w'))
if __name__=='__main__':
    M=sys.argv[1] if len(sys.argv)>1 else '0.542'; deg=int(sys.argv[2]) if len(sys.argv)>2 else 5; out=sys.argv[3] if len(sys.argv)>3 else 'found.json'
    w,z=grid(.56,60,30); v=np.linalg.lstsq(Fence(.56,deg).basis(w,z)[0],np.minimum(1.5*(.56**2-w*w*z),.6),rcond=None)[0]
    for start in (.56,.55,.545): v=improve(start,deg,v,6)[1]
    e,v=improve(float(M),deg,v,16); write(M,deg,v,3,out); print('M = %s, degree %d, largest violation on a dense grid %+.5f (negative is good), written to %s'%(M,deg,e,out))
