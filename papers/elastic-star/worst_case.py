"""How good can this method get? The worst case the rules of the proof allow (numerical, not part of the proof).

A core with rho = p1 = p2, then a shell with p2 = rho in which sideways waves travel at the speed of light."""
import math
def core(t1,n=4000):
    # s=r^2, rho(0)=1; mu=m/r^3, p, y=Y/r^2
    f=lambda s,u:( (u[1]-3*u[0])/(2*s), (-2*u[1]*(u[0]+u[1])*s/(1-2*u[0]*s))/(2*s), (6*u[1]/math.sqrt(1-2*u[0]*s)-u[2]*(3+(u[0]+u[1])*s/(1-2*u[0]*s)))/(2*s) )
    # series start
    s=1e-6; p1=-(1/3+1)*1.0; mu1=3*0; 
    u=[1/3+p1*s/5*1.0,1+p1*s,2.0+0*s]
    # log-step RK4
    L=math.log(t1*t1/s); h=L/n; x=math.log(s)
    F=lambda x,u:[2*0+math.exp(x)*k for k in f(math.exp(x),u)]
    for i in range(n):
        k1=F(x,u);k2=F(x+h/2,[a+h/2*b for a,b in zip(u,k1)]);k3=F(x+h/2,[a+h/2*b for a,b in zip(u,k2)]);k4=F(x+h,[a+h*b for a,b in zip(u,k3)])
        u=[a+h/6*(b+2*c+2*d+e) for a,b,c,d,e in zip(u,k1,k2,k3,k4)]; x+=h
    s=t1*t1; return [u[0]*s,u[1]*s,u[2]*s]
def shell(st,n=3000):
    M,P,Y=st; t=0
    def F(u):
        M,P,Y=u; f=1-2*M; g=(M+P)/f; D=(-P+math.sqrt(P*P+2*Y*Y))/2
        return [D-M,2*D-(D+P)*g,(5*D+P)/math.sqrt(f)-Y*(1+g)]
    u=[M,P,Y]; h=1.0/n; path=[u]
    while True:
        k1=F(u);k2=F([a+h/2*b for a,b in zip(u,k1)]);k3=F([a+h/2*b for a,b in zip(u,k2)]);k4=F([a+h*b for a,b in zip(u,k3)])
        v=[a+h/6*(b+2*c+2*d+e) for a,b,c,d,e in zip(u,k1,k2,k3,k4)]
        if v[1]<0:
            if h<1e-13: return u,path
            h/=2; continue
        u=v; path.append(u)
def C(t1): return shell(core(t1))[0][0]
if __name__=='__main__':
    from check_fence import load
    lo,hi=.3,1.2; g=(5**.5-1)/2
    for _ in range(26):
        p,q=hi-g*(hi-lo),lo+g*(hi-lo)
        if C(p)>C(q): hi=q
        else: lo=p
    st=core(lo); end,path=shell(st); print('switch at 4 pi r^2 rho_c = %.4f, largest m/r = %.9f'%(lo*lo,end[0]))
    c=load('fence.json')[1]; F=lambda M,x:sum(float(v)*M**i*x**j for (i,j),v in c.items())
    pts=path+[core(lo*k/40,600) for k in range(1,40)]
    print('room left below the fence: %.1e'%min(F(M,Y*math.sqrt(1-2*M)-M-P)-P for M,P,Y in pts))
