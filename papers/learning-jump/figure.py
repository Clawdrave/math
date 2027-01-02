# draws figure.pdf directly (no plotting library needed)
import math
def q(t):
    x=1.0
    for _ in range(20000):
        y=1-math.exp(-t*x*x)
        if abs(x-y)<1e-14: break
        x=y
    return x
W,H=460,270; X0,Y0,X1,Y1=58,46,445,250; lo,hi=math.log(1),math.log(40)
px=lambda t:X0+(math.log(t)-lo)/(hi-lo)*(X1-X0); py=lambda a:Y0+a*(Y1-Y0)/1.04
s=[]; A=s.append
def txt(x,y,t,sz=10,al='c',c='0.15 0.15 0.18'):
    w=len(t)*sz*.5; x-= w/2 if al=='c' else (w if al=='r' else 0); A(f'BT /F1 {sz} Tf {c} rg {x:.1f} {y:.1f} Td ({t}) Tj ET')
A('0.88 0.88 0.9 RG 0.5 w')
for a in (0,.25,.5,.75,1): A(f'{X0} {py(a):.2f} m {X1} {py(a):.2f} l S'); txt(X0-6,py(a)-3,f'{int(a*100)}%',9,'r')
A('0.3 0.3 0.35 RG 0.8 w'); A(f'{X0} {Y0} m {X1} {Y0} l S')
for t in (1,2,3,5,10,20,40): A(f'{px(t):.2f} {Y0} m {px(t):.2f} {Y0-4} l S'); txt(px(t),Y0-15,str(t),9)
txt((X0+X1)/2,Y0-33,'examples seen, divided by p (log scale)',10)
ts=2.7538058; A('0.13 0.36 0.72 RG 2 w'); A(f'{px(1):.2f} {py(0):.2f} m {px(ts):.2f} {py(0):.2f} l S')
A('[3 3] 0 d 1 w'); A(f'{px(ts):.2f} {py(0):.2f} m {px(ts):.2f} {py(.68943):.2f} l S'); A('[] 0 d 2 w')
pts=[ts*(40/ts)**(i/300) for i in range(301)]; A(' '.join(f'{px(t):.2f} {py(q(t)**3):.2f} '+('m' if i==0 else 'l') for i,t in enumerate(pts))+' S')
def circ(x,y,r):
    k=.5523*r; A(f'{x+r:.2f} {y:.2f} m {x+r:.2f} {y+k:.2f} {x+k:.2f} {y+r:.2f} {x:.2f} {y+r:.2f} c {x-k:.2f} {y+r:.2f} {x-r:.2f} {y+k:.2f} {x-r:.2f} {y:.2f} c {x-r:.2f} {y-k:.2f} {x-k:.2f} {y-r:.2f} {x:.2f} {y-r:.2f} c {x+k:.2f} {y-r:.2f} {x+r:.2f} {y-k:.2f} {x+r:.2f} {y:.2f} c b')
A('1 1 1 rg 0.13 0.36 0.72 RG 1.3 w')
for t,a in ((2,.004),(2.5,.005),(2.65,.0053),(2.85,.7277),(3,.7841),(3.5,.8874),(5,.9789)): circ(px(t),py(a),3.4)
A('0.85 0.37 0.1 RG 1.2 w'); N=[(2.91,.003),(5.82,.005),(9.7,.004),(14.55,.09),(19.4,.997),(24.25,1),(29.1,1),(38.8,1)]
A(' '.join(f'{px(t):.2f} {py(a):.2f} '+('m' if i==0 else 'l') for i,(t,a) in enumerate(N))+' S'); A('0.85 0.37 0.1 rg')
for t,a in N: A(f'{px(t)-3:.2f} {py(a)-3:.2f} 6 6 re f')
txt(px(3.75),py(.72),'best possible',10,'l','0.13 0.36 0.72'); txt(px(5.2),py(.3),'small trained networks',10,'l','0.75 0.3 0.05'); txt(px(ts)-5,py(.36),'jump at 2.7538',10,'r','0.13 0.36 0.72')
c='\n'.join(s).encode(); ob=[b'<< /Type /Catalog /Pages 2 0 R >>',b'<< /Type /Pages /Kids [3 0 R] /Count 1 >>',f'<< /Type /Page /Parent 2 0 R /MediaBox [0 0 {W} {H}] /Contents 4 0 R /Resources << /Font << /F1 5 0 R >> >> >>'.encode(),b'<< /Length %d >>\nstream\n'%len(c)+c+b'\nendstream',b'<< /Type /Font /Subtype /Type1 /BaseFont /Helvetica >>']
o=b'%PDF-1.4\n'; of=[]
for i,b in enumerate(ob,1): of.append(len(o)); o+=b'%d 0 obj\n'%i+b+b'\nendobj\n'
x=len(o); o+=b'xref\n0 6\n0000000000 65535 f \n'+b''.join(b'%010d 00000 n \n'%k for k in of)+b'trailer << /Size 6 /Root 1 0 R >>\nstartxref\n%d\n%%%%EOF\n'%x
open('figure.pdf','wb').write(o)
