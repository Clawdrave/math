"""Draw figure.pdf. Needs matplotlib. A picture only: nothing in the proof depends on it."""
import math, sys
import matplotlib; matplotlib.use('Agg')
import matplotlib.pyplot as plt
import uniform_star as U
BLUE,ORANGE,AQUA='#257de0','#f47230','#1baf7a'; INK,MUTED,GRID,AXIS='#191919','#666666','#e7e7e7','#c2c2c2'
plt.rcParams.update({'font.family':'serif','mathtext.fontset':'cm','font.size':9})
fig,(a,b)=plt.subplots(1,2,figsize=(6.4,2.8),constrained_layout=True)
for x in (a,b):
    x.grid(color=GRID,lw=.6); x.set_axisbelow(True); x.tick_params(colors=MUTED,length=3)
    for s in ('top','right'): x.spines[s].set_visible(False)
    for s in ('left','bottom'): x.spines[s].set_color(AXIS)
zs=float(U.surface(8)[0]); R=math.sqrt(6*zs*(1-zs)); xs,ps=[],[]
for i in range(201):
    r=R*i/200; z=(1-math.sqrt(1-2*r*r/3))/2; c=1.; n=d=0.; w=1.
    for k in range(60): n+=c*w; c*=(k*k+k+4)/(k+1)**2; d+=(k+1)*c*w; w*=z
    xs.append(i/200); ps.append(((1-2*z)*d/n-1)/3)
a.plot(xs,[1]*201,color=BLUE,lw=2); a.plot(xs,ps,color=AQUA,lw=2); a.set_xlim(0,1); a.set_ylim(0,1.18)
a.text(.03,1.05,'density and sideways pressure',color=INK,fontsize=8); a.text(.34,.5,'radial pressure',color=INK,fontsize=8)
a.set_xlabel('distance from the centre, $r/R$',color=INK); a.set_title('the heaviest star found (units of $\\rho_0$)',color=INK,fontsize=9,loc='left')
G,c,S=6.67430e-8,2.99792458e10,1.98841e33; sun=lambda mu,rho:mu*c**3/math.sqrt(4*math.pi*G**3*rho*1e14)/S
q=[2+i*.05 for i in range(121)]
for mu,col,ls,name,at,dy in ((math.sqrt(6)/4,ORANGE,'-','any matter, 1978',3.2,8.05),(.542,BLUE,'-','any matter, this paper',3.2,4.2),(.30177,AQUA,'-','fluids only, 1974',2.3,2.45)):
    b.plot(q,[sun(mu,x) for x in q],color=col,lw=2,ls=ls); b.text(at,dy,name,color=INK,fontsize=8)
b.set_xlim(2,8); b.set_ylim(0,10.5); b.set_xlabel('least density $\\rho_0$  ($10^{14}$ g/cm$^3$)',color=INK); b.set_title('heaviest core (solar masses)',color=INK,fontsize=9,loc='left')
fig.savefig('figure.pdf'); fig.savefig('figure.png',dpi=170); print([round(sun(m,2.7),3) for m in (math.sqrt(6)/4,.542,.540058,.30177,.425)],[round(sun(m,1),3) for m in (math.sqrt(6)/4,.542,.30177)])
