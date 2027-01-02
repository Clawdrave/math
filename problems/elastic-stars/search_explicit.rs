// Explicit law: rho = sum c_abc E1^a E2^b E3^c, E = elementary symmetric functions of z_i = n_i^2 - 1, total degree <= deg.
// centre at n=1, surface at r=1.
use std::env;
fn monos(deg:usize)->Vec<(i32,i32,i32)>{let mut v=vec![];for s in 0..=deg{for c in 0..=s/3{for b in 0..=(s-3*c)/2{v.push(((s-3*c-2*b) as i32,b as i32,c as i32))}}}v}
struct Cfg{mo:Vec<(i32,i32,i32)>,n:usize,stable:bool,del:f64}
struct Ev{c:f64,g:Vec<f64>,eq:f64,tr:Vec<[f64;13]>}
struct L{e:f64,d1:[f64;3],d2:[f64;6]} // derivatives w.r.t. e1,e2,e3 of x
fn law(c:&[f64],mo:&[(i32,i32,i32)],x:f64,y:f64)->L{
    let (a,b)=(x-1.,y-1.); let e=[a+2.*b,2.*a*b+b*b,a*b*b];
    let mut pw=[[0f64;16];3]; for j in 0..3{pw[j][0]=1.;for i in 1..16{pw[j][i]=pw[j][i-1]*e[j]}}
    let p=|j:usize,k:i32|if k<0{0.}else{pw[j][k as usize]};
    let (mut r,mut g,mut h)=(0.,[0.;3],[0.;6]);
    for (w,&(i,j,k)) in c.iter().zip(mo){let (fi,fj,fk)=(i as f64,j as f64,k as f64);
        let (pi,pj,pk)=(p(0,i),p(1,j),p(2,k)); let (qi,qj,qk)=(fi*p(0,i-1),fj*p(1,j-1),fk*p(2,k-1));
        r+=w*pi*pj*pk; g[0]+=w*qi*pj*pk; g[1]+=w*pi*qj*pk; g[2]+=w*pi*pj*qk;
        h[0]+=w*fi*(fi-1.)*p(0,i-2)*pj*pk; h[1]+=w*qi*qj*pk; h[2]+=w*qi*pj*qk; h[3]+=w*pi*fj*(fj-1.)*p(1,j-2)*pk; h[4]+=w*pi*qj*qk; h[5]+=w*pi*pj*fk*(fk-1.)*p(2,k-2);}
    // E1=e1-3, E2=e2-2e1+3, E3=e3-e2+e1-1 ; J[E][e]
    let jm=[[1.,0.,0.],[-2.,1.,0.],[1.,-1.,1.]]; let hh=|i:usize,j:usize|{let (i,j)=if i<=j{(i,j)}else{(j,i)};[[0,1,2],[0,3,4],[0,0,5]][i][j]};
    let mut d1=[0.;3]; for q in 0..3{for i in 0..3{d1[q]+=g[i]*jm[i][q]}}
    let mut d2=[0.;6]; for (n,(p_,q_)) in [(0,0),(0,1),(0,2),(1,1),(1,2),(2,2)].iter().enumerate(){for i in 0..3{for j in 0..3{d2[n]+=h[hh(i,j)]*jm[i][*p_]*jm[j][*q_]}}}
    L{e:r,d1,d2}
}
// pointwise material data: rho,pr,pt,hr,ht,a(=hr cL2),ee,s12,ctl2,ctt2,kk
fn mat(c:&[f64],mo:&[(i32,i32,i32)],x:f64,y:f64)->[f64;11]{
    let l=law(c,mo,x,y); let d=&l.d1; let h=&l.d2;
    let v1=[1.,2.*y,y*y]; let v2=[1.,x+y,x*y]; let dt=|a:&[f64;3]|a[0]*d[0]+a[1]*d[1]+a[2]*d[2];
    let q=|a:&[f64;3],b:&[f64;3]|a[0]*b[0]*h[0]+(a[0]*b[1]+a[1]*b[0])*h[1]+(a[0]*b[2]+a[2]*b[0])*h[2]+a[1]*b[1]*h[3]+(a[1]*b[2]+a[2]*b[1])*h[4]+a[2]*b[2]*h[5];
    let (r1,r2)=(dt(&v1),dt(&v2)); let (r11,r12,r22)=(q(&v1,&v1),q(&v1,&v2)+d[1]+d[2]*y,q(&v2,&v2));
    let (hr,ht)=(2.*x*r1,2.*y*r2); let (pr,pt)=(hr-l.e,ht-l.e);
    let a=2.*x*(r1+2.*x*r11); let ee=2.*y*(2.*x*r12-r2); let s12=2.*y*(d[0]+y*d[1]); let s23=2.*y*(d[0]+x*d[1]);
    [l.e,pr,pt,hr,ht,a,ee,s12,2.*y*(r2+2.*y*r22)/ht,s23/ht,ee+s12]
}
fn eval(t:&[f64],cf:&Cfg,trace:bool)->Option<Ev>{
    let sc=t[0].exp(); let c:Vec<f64>=t[1..].iter().map(|x|x*sc).collect(); let n=cf.n; let h=1./n as f64; let r0=h*0.5;
    let f=|r:f64,s:&[f64;4]|->Option<([f64;4],[f64;11],f64)>{
        let (m,nt,nr,v)=(s[0],s[1].exp(),s[2].exp(),s[3]); let w=mat(&c,&cf.mo,nr*nr,nt*nt); let [e,pr,pt,hr,ht,a,ee,_,ctl,ctt,_]=w;
        let fl=1.-2.*m/r; if fl<=1e-3||hr<=0.||a<=1e-4*hr||e<=0.{return None}
        let gg=(m/r+r*r*pr)/fl; let u=nr/nt; let q=pt-pr; let tau=u/fl.sqrt()-1.; let pd=2.*q-hr*gg; let sig=(pd-2.*ee*tau)/a; let d=ctl-ctt;
        let yy=-v; let z=gg-(yy+2.*ee)/a; let dlr=-z+gg; let dlt=-1.;
        let drho=hr*dlr+2.*ht*dlt; let dptp=(ee+q)*dlr+2.*ht*d*dlt; let dq=dptp-yy; let dh=drho+yy;
        let p2=r*r*pr; let mu=m/r; let dmu=-(p2+mu); let dpp=r*r*yy+2.*p2; let dg=(dmu+dpp)/fl+2.*(mu+p2)*dmu/fl/fl;
        let dyy=z*pd+2.*dq-2.*q-dh*gg-hr*(dg-gg); let vv=-dyy-v*(z-1.);
        Some(([r*r*e,tau/r,sig/r,vv/r],w,tau))};
    let w0=mat(&c,&cf.mo,1.,1.); if w0[3]<=0.{return None}
    let mut s=[w0[0]*r0.powi(3)/3.,0.,0.,3.*w0[5]-4.*w0[7]]; let mut r=r0; let mut g=vec![]; let mut tr=vec![]; let dl=cf.del;
    let add=|s:&[f64;4],k:&[f64;4],h:f64|{let mut o=*s;for i in 0..4{o[i]+=h*k[i]}o};
    for i in 0..=n{
        let (k1,w,_)=f(r,&s)?; let [e,pr,pt,hr,ht,a,_,s12,ctl,ctt,kk]=w; let u=(s[2]-s[1]).exp();
        let cl=a/hr; let c12=s12/ht; let c21=s12*u*u/hr; let gm=(hr*ht).sqrt();
        let up=gm*((1.-cl).max(0.)*(1.-ctl).max(0.)+1e-14).sqrt()+ht-s12; let lo=gm*(cl*ctl).max(1e-14).sqrt()+u*s12;
        g.extend([cl-1.+dl,-cl+dl*10.0,ctl-1.+dl,-ctl+dl*5.0,ctt-1.+dl,-ctt+dl*5.0,c12-1.+dl,-c12+dl,c21-1.+dl,(pt-e)/e+dl,-pt/e-1.+dl,(pr-e)/e+dl,(kk-up)/ht+dl,(-kk-up)/ht+dl,(kk-lo)/ht+dl,(-kk-lo)/ht+dl,if i<n{-pr/e}else{-1.}]);
        if trace{tr.push([r,s[0]/r,s[2].exp(),s[1].exp(),e,pr,pt,s[3],cl,c12,kk/up,ctl,ctt]);}
        if i==n{break} let hh=if i==0{h*0.5}else{h};
        let (k2,..)=f(r+hh/2.,&add(&s,&k1,hh/2.))?; let (k3,..)=f(r+hh/2.,&add(&s,&k2,hh/2.))?; let (k4,..)=f(r+hh,&add(&s,&k3,hh))?;
        for i in 0..4{s[i]+=hh/6.*(k1[i]+2.*k2[i]+2.*k3[i]+k4[i])} r+=hh; if i==n-1{r=1.}
        if !s.iter().all(|x|x.is_finite()&&x.abs()<1e6){return None}
    }
    g.push((4.*w0[7]-3.*w0[5])/w0[3]+0.02); let nl=g.len(); let w=mat(&c,&cf.mo,(2.*s[2]).exp(),(2.*s[1]).exp()); if cf.stable{g.push(-s[3]/10.+dl*0.1)} let _=nl;
    Some(Ev{c:s[0],g,eq:w[1]/w[0],tr})
}
struct Al{lam:Vec<f64>,le:f64,mu:f64}
fn merit(t:&[f64],cf:&Cfg,al:&Al)->f64{match eval(t,cf,false){None=>1e10,Some(e)=>{let w=4./cf.n as f64;let mut p=-e.c;let m=e.g.len();
    for (j,&g) in e.g.iter().enumerate(){let wt=if j+1+cf.stable as usize>=m{1.}else{w};let z=(al.lam[j]+al.mu*g).max(0.);p+=wt*(z*z-al.lam[j]*al.lam[j])/(2.*al.mu);}
    p+al.le*e.eq+0.5*al.mu*e.eq*e.eq+1e-10*t.iter().map(|x|x*x).sum::<f64>()}}}
fn grad(t:&[f64],cf:&Cfg,al:&Al)->Vec<f64>{let mut x=t.to_vec();(0..t.len()).map(|i|{let h=1e-6*(1.+x[i].abs());let o=x[i];x[i]=o+h;let a=merit(&x,cf,al);x[i]=o-h;let b=merit(&x,cf,al);x[i]=o;let d=(a-b)/(2.*h);if d.abs()>1e8{0.}else{d}}).collect()}
fn dot(a:&[f64],b:&[f64])->f64{a.iter().zip(b).map(|(x,y)|x*y).sum()}
fn bfgs(t:&mut Vec<f64>,cf:&Cfg,al:&Al,it:usize,hm:&mut Vec<Vec<f64>>){
    let n=t.len(); let mut f=merit(t,cf,al); let mut g=grad(t,cf,al); let mut reset=0;
    for _ in 0..it{ let q:Vec<f64>=(0..n).map(|i|dot(&hm[i],&g)).collect(); let dg=-dot(&g,&q); if dg>=0.||!dg.is_finite(){for i in 0..n{for j in 0..n{hm[i][j]=if i==j{1e-3}else{0.}}} reset+=1;if reset>3{break} continue}
        let mut st=1.; let mut ok=false;
        for _ in 0..30{let x:Vec<f64>=t.iter().zip(&q).map(|(a,b)|a-st*b).collect();let fx=merit(&x,cf,al); if fx<f+1e-4*st*dg{let gx=grad(&x,cf,al);let s:Vec<f64>=x.iter().zip(t.iter()).map(|(a,b)|a-b).collect();let y:Vec<f64>=gx.iter().zip(&g).map(|(a,b)|a-b).collect();let sy=dot(&s,&y);
            if sy>1e-16{let hy:Vec<f64>=(0..n).map(|i|dot(&hm[i],&y)).collect();let yhy=dot(&y,&hy);for i in 0..n{for j in 0..n{hm[i][j]+=(1.+yhy/sy)*s[i]*s[j]/sy-(hy[i]*s[j]+s[i]*hy[j])/sy}}}
            ok=f-fx>1e-11;*t=x;f=fx;g=gx;break} st*=0.35;}
        if !ok{for i in 0..n{for j in 0..n{hm[i][j]=if i==j{1e-3}else{0.}}} reset+=1;if reset>3{break}}
    }}
fn main(){
    let a:Vec<String>=env::args().collect(); let stable=a[1]=="s"; let deg:usize=a[2].parse().unwrap(); let n:usize=a[3].parse().unwrap(); let secs:f64=a[4].parse().unwrap(); let del:f64=a[5].parse().unwrap(); let warm=a.get(6).cloned();
    let t0=std::time::Instant::now();
    let hs:Vec<_>=(0..14usize).map(|id|{let warm=warm.clone();std::thread::spawn(move||{let cf=Cfg{mo:monos(deg),n,stable,del}; let mut z=id as u64*104729+7777777; let mut rnd=move||{z^=z<<13;z^=z>>7;z^=z<<17;(z%1000003) as f64/1000003.}; for _ in 0..20{rnd();}
        let np=cf.mo.len(); let idx=|q:(i32,i32,i32)|1+cf.mo.iter().position(|x|*x==q).unwrap(); let mut best:(f64,Vec<f64>,f64)=(0.,vec![],0.);
        while t0.elapsed().as_secs_f64()<secs*0.55{
            let mut t=vec![0.;1+np]; let mut ok=false;
            if let Some(p)=&warm{let s=std::fs::read_to_string(p).unwrap();let mut it=s.lines();t[0]=it.next().unwrap().trim().parse().unwrap(); for l in it{let v:Vec<&str>=l.split_whitespace().collect();if v.len()<4{continue} let q=(v[0].parse().unwrap(),v[1].parse().unwrap(),v[2].parse().unwrap()); if 1==1{t[idx(q)]=v[3].parse().unwrap();}}
                if id>0{for i in 1..=np{t[i]*=1.+0.02*(rnd()-0.5);t[i]+=if cf.mo[i-1].0+2*cf.mo[i-1].1+3*cf.mo[i-1].2>3{0.05*(rnd()-0.5)}else{0.}}} ok=eval(&t,&cf,false).is_some();}
            else{for _ in 0..5000{ // multi-affine start: rho=1+ b1 E1 + b2 E2 + b3 E3 ; centre: 2 b1 -1 = kappa ; shear 2(b1-b2)... 
                let k=0.2+0.9*rnd(); let b1=(1.+k)/2.; let ct=0.1+0.85*rnd(); let b2=b1*(1.-ct); let b3=b2+(rnd()-0.5)*1.5;
                for x in t.iter_mut(){*x=0.} t[0]=(0.5+3.*rnd()).ln(); t[1]=1.; t[idx((1,0,0))]=b1; t[idx((0,1,0))]=b2; t[idx((0,0,1))]=b3; if let Some(e)=eval(&t,&cf,false){if e.eq.abs()<0.5{ok=true;break}}}}
            if !ok{continue}
            let m=eval(&t,&cf,false).unwrap().g.len(); let mut al=Al{lam:vec![0.;m],le:0.,mu:if warm.is_some(){30.}else{5.}};
            let mut hm:Vec<Vec<f64>>=(0..=np).map(|i|(0..=np).map(|j|if i==j{1e-3}else{0.}).collect()).collect();
            for _ in 0..40{bfgs(&mut t,&cf,&al,80,&mut hm);let Some(e)=eval(&t,&cf,false) else{break};for (l,g) in al.lam.iter_mut().zip(&e.g){*l=(*l+al.mu*g).max(0.)} al.le+=al.mu*e.eq; if al.mu<3000.{al.mu*=1.6} 
                let v=e.g.iter().fold(e.eq.abs(),|a,&b|a.max(b)); if v<3e-4&&e.c>best.0{best=(e.c,t.clone(),v)} if t0.elapsed().as_secs_f64()>secs{break}}
        } best})}).collect();
    let mut r:Vec<_>=hs.into_iter().map(|h|h.join().unwrap()).filter(|b|b.0>0.).collect(); r.sort_by(|a,b|b.0.partial_cmp(&a.0).unwrap());
    println!("stable={stable} deg={deg} n={n} margin={del}: {}",r.iter().map(|b|format!("{:.5}({:.0e})",b.0,b.2)).collect::<Vec<_>>().join(" "));
    if let Some(b)=r.first(){let cf=Cfg{mo:monos(deg),n,stable,del}; let e=eval(&b.1,&cf,true).unwrap(); println!("   r    m/r    nr     nt     rho    pr     pt     v      cL2    c12    K/up  ct2   cTT");
        for (i,x) in e.tr.iter().enumerate(){if i%(n/10)==0{println!("{}",x.iter().map(|y|format!("{:6.3}",y)).collect::<Vec<_>>().join(" "))}}
        let mut s=format!("{}\n",b.1[0]); for (q,c) in cf.mo.iter().zip(&b.1[1..]){s+=&format!("{} {} {} {:e}\n",q.0,q.1,q.2,c)} let _=std::fs::write(format!("found_{}{}.txt",a[1],deg),s);}
}
