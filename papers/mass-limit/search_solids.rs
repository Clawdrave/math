// Numerical search for the heaviest solid star. Evidence only: nothing in the proof depends on it.
// The elastic response may vary freely with depth; every wave speed stays between 0 and 1. Printed first: m*sqrt(4 pi rho0).
//   rustc -O search_solids.rs && ./search_solids c f 8 250 55     (any star: about 0.539)
//                                ./search_solids s f 8 250 55     (stable against radial pushes: about 0.425)
// Free-material optimal control. Surface at r=1. Units: 4 pi G = 1 absorbed in rho, p.
// Controls (piecewise linear in r): cL2, c12 (radial shear speed^2), lam (coupling), cT2 (tangential longitudinal speed^2)
use std::env;
const NC:usize=4;
#[derive(Clone)]
struct Cfg{k:usize,n:usize,stable:bool,free_cl:bool}
struct Ev{c:f64,g:Vec<f64>,eq:f64,tr:Vec<[f64;14]>}
fn sg(x:f64)->f64{1./(1.+(-x).exp())}
fn unpack(t:&[f64],cf:&Cfg)->(f64,f64,Vec<[f64;NC]>){
    let k=cf.k; let rc=t[0].exp(); let kap=sg(t[1]);
    let v=(0..k).map(|i|[if cf.free_cl{sg(t[2+i])}else{1.}, sg(t[2+k+i]), (t[2+2*k+i]).tanh(), if cf.free_cl{sg(t[2+3*k+i])}else{1.}]).collect();
    (rc,kap,v)
}
fn eval(t:&[f64],cf:&Cfg,trace:bool)->Option<Ev>{
    let (rc,kap,ctl)=unpack(t,cf); let k=cf.k; let n=cf.n;
    let h=1./n as f64; let r0=h;
    let c=|r:f64|->([f64;NC],f64){let z=(r*(k-1) as f64).min((k-1) as f64-1e-12); let i=z as usize; let w=z-i as f64;
        let mut o=[0.;NC]; for j in 0..NC{o[j]=ctl[i][j]*(1.-w)+ctl[i+1][j]*w} (o,(ctl[i+1][1]-ctl[i][1])*(k-1) as f64)};
    // state m,u,rho,pr,v
    let f=|r:f64,s:&[f64;5]|->Option<([f64;5],[f64;9])>{
        let (m,u,e,pr,v)=(s[0],s[1],s[2],s[3],s[4]); let (ct,dc)=c(r); let (cl,c12,lam,ctl2)=(ct[0],ct[1],ct[2],ct[3]);
        let fl=1.-2.*m/r; if fl<=1e-3||e+pr<=0.||u<=0.||u>3.{return None}
        let gg=(m/r+r*r*pr)/fl; let b=c12*(1.-u*u); let hr=e+pr; let ht=hr/(1.-b); let pt=ht-e; let q=pt-pr;
        let tau=u/fl.sqrt()-1.; let s12=c12*ht; let bd=ht-s12;
        // coupling K: upper bound (oblique causality), lower bounds
        let up=(hr*ht*((1.-cl)*(1.-ctl2)).max(0.)).sqrt()+bd; let lo=-up.min((hr*ht*cl*ctl2).sqrt()+u*s12);
        let kk=if lam>=0.{lam*up}else{-lam*lo}; let ee=kk-s12;
        let a=hr*cl; let pd=2.*q-hr*gg; let sig=(pd-2.*ee*tau)/a; // d ln nr/d ln r
        let du=u*(sig-tau); let de=hr*sig+2.*ht*tau; 
        let db=r*dc*(1.-u*u)-2.*c12*u*du;
        let dpt=(de+pd)/(1.-b)+hr*db/(1.-b)/(1.-b)-de;
        let dn=dpt-(ee+q)*sig; let d=dn/(2.*ht*tau);
        let (xx,yy)=(1.,-v); let z=gg-(yy+2.*ee)/a; let dlr=-z+gg; let dlt=-1.;
        let drho=hr*dlr+2.*ht*dlt; let dptp=(ee+q)*dlr+2.*ht*d*dlt; let dq=dptp-yy; let dh=drho+yy;
        let p2=r*r*pr; let mu=m/r; let dmu=-(p2+mu); let dpp=r*r*yy+2.*p2; let dg=(dmu+dpp)/fl+2.*(mu+p2)*dmu/fl/fl;
        let dyy=z*pd+2.*dq-2.*q*xx-dh*gg-hr*(dg-gg); let vv=-dyy-v*(z-1.);
        Some(([r*r*e,du/r,de/r,pd/r,vv/r],[pt,d,s12*u*u/hr,kk,up,(hr*ht*cl*ctl2).sqrt()+u*s12,tau,ctl2,ht]))
    };
    let pc=kap*rc; let hc=rc+pc; let (c0,_)=c(0.); let s0=c0[1]*hc;
    let mut s=[rc*r0.powi(3)/3.,1.-rc*r0*r0*0.1,rc,pc,3.*hc*c0[0]-4.*s0]; let mut r=r0;
    let mut emin=s[2]; let mut g=Vec::with_capacity(n*6); let mut tr=vec![];
    let add=|s:&[f64;5],k:&[f64;5],h:f64|{let mut o=*s;for i in 0..5{o[i]+=h*k[i]}o};
    // centre isotropy: K(0)=h(cL2-cT2) ; cL=ctl at 0
    {let bd=hc*(1.-c0[1]); let up=hc*(1.-c0[0]).max(0.).sqrt()*(1.-c0[3]).max(0.).sqrt()+bd; g.push(0.); let want=hc*(c0[0]-c0[1]); let have=if c0[2]>=0.{c0[2]*up}else{f64::NAN}; 
     let d=(have-want)/hc; g.push(if d.is_nan(){1.}else{d.abs()-1e-3}); g.push((c0[0]-c0[3]).abs()-1e-3); g.push(4./3.*c0[1]-c0[0]);}
    for i in 1..=n{
        let (k1,x)=f(r,&s)?; let (pt,d,c21)=(x[0],x[1],x[2]); let e=s[2]; emin=emin.min(e);
        if i>n/50{let ctt=x[7]-d; g.push(ctt-1.); g.push(-ctt);} 
        g.push(c21-1.); g.push((pt-e)/e.max(0.05)); g.push((-pt-e)/e.max(0.05)); g.push((s[3]-e)/e.max(0.05)); g.push(-s[3]); g.push(-e+1e-3); 
        g.push((x[3]-x[5])/x[8]);
        if trace{let (ct,_)=c(r);tr.push([r,s[0]/r,s[1],e,s[3],pt,s[4],ct[0],ct[1],x[3]/x[4],ct[3],x[7]-d,c21,x[6]]);}
        if i==n{break}
        let (k2,_)=f(r+h/2.,&add(&s,&k1,h/2.))?; let (k3,_)=f(r+h/2.,&add(&s,&k2,h/2.))?; let (k4,_)=f(r+h,&add(&s,&k3,h))?;
        for i in 0..5{s[i]+=h/6.*(k1[i]+2.*k2[i]+2.*k3[i]+k4[i])}
        r+=h; if !s.iter().all(|x|x.is_finite()&&x.abs()<1e6){return None}
    }
    if cf.stable{g.push(-s[4]/10.)}
    Some(Ev{c:s[0]*emin.max(1e-6).sqrt(),g,eq:s[3],tr})
}
struct Al{lam:Vec<f64>,le:f64,mu:f64}
fn merit(t:&[f64],cf:&Cfg,al:&Al)->f64{ match eval(t,cf,false){None=>1e10,Some(e)=>{
    let w=1./cf.n as f64; let mut p=-e.c; let m=e.g.len();
    for (j,&g) in e.g.iter().enumerate(){ let wt=if j<4||j==m-1{1.}else{w*4.}; let z=(al.lam[j]+al.mu*g).max(0.); p+=wt*(z*z-al.lam[j]*al.lam[j])/(2.*al.mu);}
    p+al.le*e.eq+0.5*al.mu*e.eq*e.eq + 1e-7*t.iter().map(|x|x*x).sum::<f64>()}}}
fn grad(t:&[f64],cf:&Cfg,al:&Al)->Vec<f64>{let mut x=t.to_vec();(0..t.len()).map(|i|{let h=1e-5;let o=x[i];x[i]=o+h;let a=merit(&x,cf,al);x[i]=o-h;let b=merit(&x,cf,al);x[i]=o;let d=(a-b)/(2.*h);if d.abs()>1e6{0.}else{d}}).collect()}
fn dot(a:&[f64],b:&[f64])->f64{a.iter().zip(b).map(|(x,y)|x*y).sum()}
fn lbfgs(t:&mut Vec<f64>,cf:&Cfg,al:&Al,it:usize){
    let mut f=merit(t,cf,al); let mut g=grad(t,cf,al); let mut hist:Vec<(Vec<f64>,Vec<f64>,f64)>=vec![];
    for _ in 0..it{ let mut q=g.clone(); let mut al2=vec![]; for (s,y,r) in hist.iter().rev(){let a=r*dot(s,&q);al2.push(a);for i in 0..q.len(){q[i]-=a*y[i]}}
        if let Some((s,y,_))=hist.last(){let c=dot(s,y)/dot(y,y);for x in q.iter_mut(){*x*=c}} else {let c=0.1/dot(&g,&g).sqrt().max(1e-9);for x in q.iter_mut(){*x*=c}}
        for ((s,y,r),a) in hist.iter().zip(al2.iter().rev()){let b=r*dot(y,&q);for i in 0..q.len(){q[i]+=(a-b)*s[i]}}
        let mut dg= -dot(&g,&q); if dg>=0.{hist.clear();q=g.clone();dg= -dot(&g,&g);}
        let mx=q.iter().fold(0f64,|a,b|a.max(b.abs())); let mut st=if mx>1.{1./mx}else{1.}; let mut ok=false;
        for _ in 0..25{let n:Vec<f64>=t.iter().zip(&q).map(|(a,b)|a-st*b).collect(); let fn_=merit(&n,cf,al); if fn_<f+1e-4*st*dg{let gn=grad(&n,cf,al);let s:Vec<f64>=n.iter().zip(t.iter()).map(|(a,b)|a-b).collect();let y:Vec<f64>=gn.iter().zip(&g).map(|(a,b)|a-b).collect();let sy=dot(&s,&y);if sy>1e-14{hist.push((s,y,1./sy));if hist.len()>25{hist.remove(0);}} let df=f-fn_;*t=n;f=fn_;g=gn;ok=df>1e-12;break} st*=0.4;}
        if !ok{ if hist.is_empty(){break} hist.clear(); }
    }
}
fn viol(e:&Ev)->f64{e.g.iter().fold(e.eq.abs(),|a,&b|a.max(b))}
fn main(){
    let a:Vec<String>=env::args().collect(); let stable=a[1]=="s"; let free_cl=a[2]=="f"; let k:usize=a[3].parse().unwrap(); let n:usize=a[4].parse().unwrap(); let secs:f64=a[5].parse().unwrap(); let seed:u64=a.get(6).map_or(1,|x|x.parse().unwrap());
    let cf=Cfg{k,n,stable,free_cl}; let t0=std::time::Instant::now(); let nth=9;
    let hs:Vec<_>=(0..nth).map(|id|{let cf=cf.clone();let warm=a.get(7).cloned();std::thread::spawn(move||{let mut z=seed*7919+id as u64*104729+1; let mut rnd=move||{z^=z<<13;z^=z>>7;z^=z<<17;(z%1000003) as f64/1000003.};
        let mut best:(f64,Vec<f64>,f64)=(0.,vec![],0.);
        let warm:Option<Vec<f64>>=warm.map(|p|std::fs::read_to_string(p).unwrap().split_whitespace().map(|x|x.parse().unwrap()).collect());
        while t0.elapsed().as_secs_f64()<secs*0.6{
            let mut t=vec![0.;2+4*cf.k]; let mut e=None; for _ in 0..2000{ t[0]=(0.5+rnd()*4f64).ln(); t[1]=-2.+3.*rnd(); let c=rnd()*2.-1.5; let s=rnd()*2.-1.; let l=1.+rnd()*2.;
                for i in 0..cf.k{let w=i as f64/(cf.k-1) as f64; t[2+i]=2.+rnd()*0.5; t[2+cf.k+i]=c+s*w; t[2+2*cf.k+i]=l; t[2+3*cf.k+i]=2.+rnd()*0.5;} e=eval(&t,&cf,false); if e.is_some(){break}}
            if let Some(w)=&warm{let k0=(w.len()-2)/4; t[0]=w[0];t[1]=w[1]; for j in 0..4{for i in 0..cf.k{let z=(i as f64/(cf.k-1) as f64*(k0-1) as f64).min(k0 as f64-1.-1e-9);let q=z as usize;let f=z-q as f64; let v=w[2+j*k0+q]*(1.-f)+w[2+j*k0+q+1]*f; t[2+j*cf.k+i]=v.clamp(-7.,7.)+if id>0{0.3*(rnd()-0.5)}else{0.};}} e=eval(&t,&cf,false);}
            let Some(e)=e else{continue}; let mut al=Al{lam:vec![0.;e.g.len()],le:0.,mu:if warm.is_some(){20.}else{3.}};
            for o in 0..14{ lbfgs(&mut t,&cf,&al,60+10*o); let Some(e)=eval(&t,&cf,false) else{break}; for (l,g) in al.lam.iter_mut().zip(&e.g){*l=(*l+al.mu*g).max(0.)} al.le+=al.mu*e.eq; if al.mu<2000.{al.mu*=2.} if t0.elapsed().as_secs_f64()>secs{break}}
            if let Some(e)=eval(&t,&cf,false){let v=viol(&e); if v<2e-3&&e.c>best.0{best=(e.c,t.clone(),v)}}
        } best})}).collect();
    let mut r:Vec<_>=hs.into_iter().map(|h|h.join().unwrap()).filter(|b|b.0>0.).collect(); r.sort_by(|a,b|b.0.partial_cmp(&a.0).unwrap());
    println!("stable={stable} free_cl={free_cl} k={k} n={n}: {}",r.iter().map(|b|format!("{:.5}({:.0e})",b.0,b.2)).collect::<Vec<_>>().join(" "));
    if let Some(b)=r.first(){let e=eval(&b.1,&cf,true).unwrap(); println!("   r   m/r    u     rho    pr     pt      v     cL2   c12   K/Kmax ct2   cTT   c21  tau");
        for (i,x) in e.tr.iter().enumerate(){if i%(n/20)==0||i==n-1{println!("{}",x.iter().map(|y|format!("{:6.3}",y)).collect::<Vec<_>>().join(" "))}}
        let _=std::fs::write(format!("best_{}{}_{}.txt",a[1],a[2],k),b.1.iter().map(|x|x.to_string()).collect::<Vec<_>>().join(" "));}
}
