"""Draw figure.pdf: every bound as a wall in the plane of m/r and the force. A picture only. Needs matplotlib."""
import math
import matplotlib; matplotlib.use('Agg')
import matplotlib.pyplot as plt
BLUE,ORANGE,AQUA='#257de0','#f47230','#1baf7a'; INK,MUTED,GRID,AXIS='#191919','#666666','#e7e7e7','#c2c2c2'
plt.rcParams.update({'font.family':'serif','mathtext.fontset':'cm','font.size':9})
fig,x=plt.subplots(figsize=(5.6,3.3),constrained_layout=True)
x.grid(color=GRID,lw=.6); x.set_axisbelow(True); x.tick_params(colors=MUTED,length=3)
for s in ('top','right'): x.spines[s].set_visible(False)
for s in ('left','bottom'): x.spines[s].set_color(AXIS)
def orbit(a,stop):
    y=(1e-6/a*1.,1e-6); y=(a*1e-6/3,1e-6); out=[y]
    while not stop(*y):
        v=lambda w,P:(a*P-w,2*P-(a+1)*P*(w+P)/(1-2*w)); p,q=v(*y); p,q=v(y[0]+.005*p,y[1]+.005*q); y=(y[0]+.01*p,y[1]+.01*q); out.append(y)
    return out
wall=lambda C,b,w:C*math.sqrt(1-2*w)-.5-b*(1-2*w)
def shell(C,b,w0):
    o=[]; w=w0
    while w<.4999 and wall(C,b,w)>=0: o.append((w,wall(C,b,w))); w+=.0005
    return o
L=math.sqrt(10); pk=[(i*.0005,wall(L,2.5,i*.0005)) for i in range(0,970)]; pk=[p for p in pk if p[1]>=0]
stiff=orbit(1,lambda w,P:2*w*(1-2*w)<(w+P)**2); dec=stiff+shell(math.sqrt(9.4809),2.5,stiff[-1][0])
fl=orbit(1,lambda w,P:(w+P)/(1-2*w)>1); rad=orbit(3,lambda w,P:(w+P)/(1-2*w)>.5)
for pts,c,ls in ((pk,MUTED,(0,(4,3))),(dec,BLUE,'-'),(fl+[(.33,fl[-1][1])],ORANGE,'-'),(shell(2,1.5,0),AQUA,'-')): x.plot(*zip(*pts),color=c,lw=2 if c!=MUTED else 1.4,ls=ls)
x.axhline(.25,color=INK,lw=.8,ls=':')
for t,a,b in (('only $p_t\\leq\\rho$: 1/2',.30,.512),('$p_r,p_t\\leq\\rho$: 0.448',.31,.416),('fluid, $p\\leq\\rho$: 0.365',.272,.335),('conjectured in 2002: 1/4',.33,.261),('$p_r+2p_t\\leq\\rho$: 1/6',.275,.179)): x.text(a,b,t,color=INK,fontsize=8,ha='center')
x.set_xlim(0,.5); x.set_ylim(0,.55); x.set_xlabel('compactness $m/r$  (black hole: 0.5)',color=INK); x.set_ylabel('force $4\\pi r^2p_r$  (units $c^4/G$)',color=INK)
fig.savefig('figure.pdf'); fig.savefig('figure.png',dpi=180)
