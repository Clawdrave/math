// Search behind problems/difference-sets/README.md, round two. No dependencies:
//   rustc -O -C target-cpu=native --edition 2021 tools/orbits.rs
//   orbits SECONDS MAX_ORBITS MAX_QUOTIENT THREADS < cases      (one case per line: v k lambda 0 m1 m2 ... for C_m1 x C_m2 x ...)
// Rules out abelian difference sets by exhausting an image in a quotient H, using multipliers whose
// supporting lemma ("X X^-1 = Q^2 in Z[H] forces X = +-Qh") is itself proved by the same exhaustive search.
use std::{collections::{HashMap,HashSet,BTreeSet,BTreeMap},io::*,sync::{Arc,Mutex,atomic::*},time::*};
type V=Vec<i32>;type T=Vec<(i64,Vec<u32>)>;
#[derive(Clone)] struct P{n:i64,lam:i64,v:i64,s:i64,signed:bool}
struct B{end:Instant,tick:u32,over:bool}
impl B{fn new(d:Duration)->B{B{end:Instant::now()+d,tick:0,over:false}}fn hit(&mut self)->bool{self.tick+=1;if self.tick&63==0&&Instant::now()>self.end{self.over=true}self.over}}
fn gcd(a:i64,b:i64)->i64{if b==0{a.abs()}else{gcd(b,a%b)}}
fn factor(mut x:i64)->Vec<(i64,u32)>{let mut r=vec![];let mut d=2;while d*d<=x{let mut c=0;while x%d==0{c+=1;x/=d}if c>0{r.push((d,c))}d+=1}if x>1{r.push((x,1))}r}
fn mods(t:&T)->Vec<i64>{t.iter().flat_map(|(p,e)|e.iter().filter(|&&x|x>0).map(move|&x|p.pow(x))).collect()}
fn expo(t:&T)->i64{t.iter().map(|(p,e)|p.pow(e[0])).product()}
fn ord(t:&T)->i64{mods(t).iter().product()}
fn norm(t:&T)->T{t.iter().filter(|x|x.1[0]>0).map(|(p,e)|(*p,e.iter().cloned().filter(|&x|x>0).collect())).collect()}
fn idx(x:&[i64],m:&[i64])->usize{let mut r=0;for i in 0..m.len(){r=r*m[i]+x[i].rem_euclid(m[i])}r as usize}
fn elts(m:&[i64])->Vec<Vec<i64>>{let o:i64=m.iter().product();(0..o).map(|mut c|{let mut x=vec![0;m.len()];for i in (0..m.len()).rev(){x[i]=c%m[i];c/=m[i]}x}).collect()}
fn selfconj(p:i64,e:i64)->bool{let mut e=e;while e%p==0{e/=p}if e<=2{return true}let s=p%e;let mut x=s;loop{if x==e-1{return true}if x==1{return false}x=x*s%e}}
fn powers(p:i64,e:i64)->BTreeSet<i64>{let mut s=BTreeSet::new();let mut x=1%e;loop{if !s.insert(x){break}x=x*(p%e)%e}s}
fn span(a:&BTreeSet<i64>,b:&BTreeSet<i64>,e:i64)->BTreeSet<i64>{a.iter().flat_map(|x|b.iter().map(move|y|x*y%e)).collect()}
struct Lem{m:Mutex<HashMap<(T,i64),Option<bool>>>}
const QMAX:i64=130;
impl Lem{
 fn holds(&self,h:&T,q:i64)->bool{ // proves the lemma for (H,Q) or returns false
  if q==1{return true}let h=norm(h);if h.is_empty(){return true}
  if let Some(x)=self.m.lock().unwrap().get(&(h.clone(),q)){return x.unwrap_or(false)}
  let e=expo(&h);let o=ord(&h);
  let r=if gcd(q,o)==1&&factor(q).iter().all(|&(p,_)|selfconj(p,e)){Some(true)}else{
    let p=P{n:q*q,lam:0,v:o*q,s:q,signed:true};let mu=self.mults(&h,q*q,q,q);
    let orb=orbits(&h,&mu).len();
    if orb>130||(mu.len()==1&&o>64){None}else{let mut b=B::new(Duration::from_millis(400));let mut memo=HashMap::new();
     sols(&h,&mu,mu.len()==1,&p,&mut memo,&mut b).map(|s|s.iter().all(|x|x.iter().filter(|&&c|c!=0).count()==1))}};
  self.m.lock().unwrap().insert((h,q),r);r.unwrap_or(false)}
 // proven multipliers of any E in Z[H] with nontrivial |chi(E)|^2 = n and sum s; lemma only for Q < lim
 fn mults(&self,h:&T,n:i64,s:i64,lim:i64)->Vec<i64>{let e=expo(h);let o=ord(h);let mut g:BTreeSet<i64>=[1%e].into();
  for q in 1..lim.min(QMAX+1).min(n){if n%q!=0||gcd(n/q,o)!=1{continue}
   let mut t:Option<BTreeSet<i64>>=None;for(r,_)in factor(n/q){let w=powers(r,e);t=Some(match t{None=>w,Some(a)=>a.intersection(&w).cloned().collect()})}
   let t=t.unwrap();if t.is_subset(&g){continue}if self.holds(h,q){g=span(&g,&t,e)}}
  let v:Vec<i64>=g.into_iter().collect();if v.len()>1&&(gcd(s,o)==1||v.iter().any(|&x|gcd(x-1,o)==1)){v}else{vec![1%e]}}}
fn orbits(h:&T,mu:&[i64])->Vec<Vec<usize>>{let m=mods(h);let o=ord(h) as usize;let mut seen=vec![false;o];let mut r=vec![];
  for x in elts(&m){let i=idx(&x,&m);if seen[i]{continue}let mut os=vec![];for &u in mu{let y=x.iter().zip(&m).fold(0,|a,(c,&mm)|a*mm+c*u%mm) as usize;if !seen[y]{seen[y]=true;os.push(y)}}r.push(os)}r}
struct F<'a>{cos:Vec<(i64,i64,Vec<(i64,Vec<usize>)>)>,p:&'a P,w:i64,m:&'a[i64],el:&'a[Vec<i64>],reps:&'a[usize],min2:Vec<i64>,rem:Vec<Vec<i64>>,m1:i64,c1:i64,mc:i64,us:&'a[Vec<usize>],shift:bool}
fn ok(e:&V,z:&F)->bool{for &g in z.reps{if g==0{continue}let gg=&z.el[g];let mut t=0i64;for h in 0..e.len(){if e[h]==0{continue}let hh=&z.el[h];let mut r=0;for i in 0..z.m.len(){let mut c=hh[i]+gg[i];if c>=z.m[i]{c-=z.m[i]}r=r*z.m[i]+c}t+=e[h] as i64*e[r as usize] as i64}if t!=z.p.lam*z.w{return false}}true}
fn canon(e:&V,z:&F)->V{let mut b:Option<V>=None;for m in z.us{let f:V=(0..e.len()).map(|h|e[m[h]]).collect();
  for g in 0..if z.shift{e.len()}else{1}{let c:V=if g==0{f.clone()}else{(0..e.len()).map(|h|f[idx(&z.el[h].iter().zip(&z.el[g]).map(|(a,b)|a-b).collect::<Vec<_>>(),z.m)]).collect()};if b.as_ref().map_or(true,|b|c>*b){b=Some(c)}}}b.unwrap()}
fn rec(z:&F,c:usize,i:usize,left:i64,q:i64,first:i64,e:&mut V,out:&mut HashSet<V>,b:&mut B){
  if b.hit(){return}
  if c==z.cos.len(){if q==0&&ok(e,z){out.insert(canon(e,z));if out.len()>20000{b.over=true}}return}
  let(_,l,orb)=&z.cos[c];
  if i==orb.len(){if left==0{let f=if c+1<z.cos.len(){z.cos[c+1].0}else{0};rec(z,c+1,0,f,q,0,e,out,b)}return}
  let rest=q-z.min2[c+1];let r=z.rem[c][i];if rest<0||(*l as i128)*(left as i128).pow(2)>(r as i128)*rest as i128{return}
  let(m,cells)=&orb[i];let r2=r-m;let bd=(((rest/(m*l)) as f64).sqrt() as i64+1).min(z.w);
  let(md,rs)=if i==0{(z.m1,z.c1)}else{(z.mc,first)};let lo=if z.p.signed{-bd}else{0};
  let mut x=lo+(rs-lo).rem_euclid(md);let mut hi=bd;
  if r2==0{if left%m!=0{return}x=left/m;if x<lo||x>bd||(x-rs).rem_euclid(md)!=0{return}hi=x}
  while x<=hi{let nl=left-m*x;let nr=rest-m*l*x*x;if nr>=0&&(z.p.signed||nl>=0)&&nl<=r2*z.w&&(*l as i128)*(nl as i128).pow(2)<=(r2 as i128)*nr as i128{for &h in cells{e[h]=x as i32}rec(z,c,i+1,nl,q-m*l*x*x,if i==0{x}else{first},e,out,b);if b.over{return}}x+=md}}
type Memo=HashMap<(T,Vec<i64>),Option<Arc<Vec<V>>>>;
fn sols(t:&T,mu:&Vec<i64>,shift:bool,p:&P,memo:&mut Memo,b:&mut B)->Option<Arc<Vec<V>>>{
  let m=mods(t);let o:i64=m.iter().product();let e=expo(t);let mu:Vec<i64>=mu.iter().map(|x|x%e).collect::<BTreeSet<_>>().into_iter().collect();
  if let Some(x)=memo.get(&(t.clone(),mu.clone())){return x.clone()}let w=p.v/o;
  let r=if o==1{Some(Arc::new(vec![vec![p.s as i32]]))}else{
    let i=(0..t.len()).filter(|&i|t[i].1[0]>0).last().unwrap();let j=(0..t[i].1.len()).filter(|&j|t[i].1[j]==t[i].1[0]).last().unwrap();
    let ell=t[i].0;let(mut m1,mut c1,mut mc)=(1i64,0i64,1i64);
    for(q,bb)in factor(p.n){if !selfconj(q,e){continue}let mut pr=o;while pr%q==0{pr/=q}if bb%2==1&&pr>1{let r=Some(Arc::new(vec![]));memo.insert((t.clone(),mu),r.clone());return r}
      let a=q.pow(bb/2);if a==1{continue}if o%q!=0{let c=(0..a).find(|c|(o%a*c-p.s).rem_euclid(a)==0);let c=match c{Some(c)=>c,None=>{let r=Some(Arc::new(vec![]));memo.insert((t.clone(),mu),r.clone());return r}};let mut x=c1;while x%a!=c{x+=m1}m1*=a;c1=x;mc*=a}
      else if q==ell&&t[i].1.iter().filter(|&&x|x>0).count()==1{mc*=a}}
    let mut par=t.clone();par[i].1[j]-=1;
    match sols(&par,&mu,shift,p,memo,b){None=>None,Some(fs)=>if fs.is_empty(){Some(fs)}else{
      let el=elts(&m);let pm=mods(&par);let po=pm.iter().product::<i64>() as usize;
      let mut pos=0;for a in 0..t.len(){for c in 0..t[a].1.len(){if (a<i||(a==i&&c<j))&&t[a].1[c]>0{pos+=1}}}
      let down=|h:&Vec<i64>|{let mut y=vec![];for q in 0..m.len(){if q==pos{if par[i].1[j]>0{y.push(h[q]%(m[q]/ell))}}else{y.push(h[q])}}idx(&y,&pm)};
      let orb=orbits(t,&mu);let mut rep=vec![usize::MAX;po];let mut clen=vec![0i64;po];let mut byc:Vec<Vec<(i64,Vec<usize>)>>=vec![vec![];po];
      for os in orb.iter(){let c=down(&el[os[0]]);if rep[c]==usize::MAX{let cs:BTreeSet<usize>=os.iter().map(|&x|down(&el[x])).collect();for &x in &cs{rep[x]=c}clen[c]=cs.len() as i64}
        byc[rep[c]].push((os.len() as i64/clen[rep[c]],os.clone()))}
      let mut reps:Vec<usize>=(0..po).filter(|&c|rep[c]==c).collect();reps.sort_by_key(|&c|byc[c].len());
      let us:Vec<Vec<usize>>=if o<=300{(1..e.max(2)).filter(|&u|gcd(u,e)==1).map(|u|el.iter().map(|h|idx(&h.iter().map(|a|a*u).collect::<Vec<_>>(),&m)).collect::<Vec<usize>>()).collect::<HashSet<_>>().into_iter().collect()}else{vec![(0..o as usize).collect()]};
      let greps:Vec<usize>=orb.iter().map(|x|x[0]).collect();
      let mut out=HashSet::new();let q=p.n+p.lam*w;
      for f in fs.iter(){
        let cos:Vec<_>=reps.iter().map(|&c|(f[c] as i64,clen[c],{let mut v=byc[c].clone();v.sort_by_key(|x|-x.0);v})).collect();
        let mut min2=vec![0;cos.len()+1];for c in (0..cos.len()).rev(){let a=cos[c].0;min2[c]=min2[c+1]+cos[c].1*((a*a+ell-1)/ell)}
        let rem=cos.iter().map(|c|{let mut r=vec![0;c.2.len()+1];for i in (0..c.2.len()).rev(){r[i]=r[i+1]+c.2[i].0}r}).collect();
        let f0=cos[0].0;let z=F{cos,p,w,m:&m,el:&el,reps:&greps,min2,rem,m1,c1,mc,us:&us,shift};
        let mut ev=vec![0;o as usize];if q>=0{rec(&z,0,0,f0,q,0,&mut ev,&mut out,b)}if b.over{break}}
      if b.over{None}else{Some(Arc::new(out.into_iter().collect()))}}}};
  if r.is_some(){memo.insert((t.clone(),mu),r.clone());}r}
fn types(g:&T)->Vec<T>{let mut r:Vec<T>=vec![vec![]];for (p,e) in g{let mut parts:Vec<Vec<u32>>=vec![vec![]];for &x in e{let mut n=vec![];for q in &parts{for y in 0..=x.min(*q.last().unwrap_or(&x)){let mut z=q.clone();z.push(y);n.push(z)}}parts=n}
  let mut n=vec![];for a in &r{for q in &parts{let mut z=a.clone();z.push((*p,q.clone()));n.push(z)}}r=n}r}
fn main(){let a:Vec<String>=std::env::args().collect();let secs:f64=a[1].parse().unwrap();let maxo:usize=a[2].parse().unwrap();let maxh:i64=a[3].parse().unwrap();let nt:usize=a[4].parse().unwrap();
  let mut s=String::new();stdin().read_to_string(&mut s).unwrap();let lines:Arc<Vec<String>>=Arc::new(s.lines().map(|x|x.to_string()).collect());let nx=Arc::new(AtomicUsize::new(0));let lock=Arc::new(Mutex::new(()));let lem=Arc::new(Lem{m:Mutex::new(HashMap::new())});
  let hs:Vec<_>=(0..nt).map(|_|{let(lines,nx,lock,lem)=(lines.clone(),nx.clone(),lock.clone(),lem.clone());std::thread::Builder::new().stack_size(1<<27).spawn(move||loop{let i=nx.fetch_add(1,Ordering::Relaxed);if i>=lines.len(){break}
    let x:Vec<i64>=lines[i].split_whitespace().map(|y|y.parse().unwrap()).collect();let(v,k,lam)=(x[0],x[1],x[2]);
    let mut pm:BTreeMap<i64,Vec<u32>>=Default::default();for &m in &x[4..]{for(q,e)in factor(m){pm.entry(q).or_default().push(e)}}
    let gt:T=pm.into_iter().map(|(p,mut e)|{e.sort();e.reverse();(p,e)}).collect();let p=P{n:k-lam,lam,v,s:k,signed:false};
    let st=Instant::now();let tot=Duration::from_secs_f64(secs);let mut ts=vec![];let mut all=types(&gt);all.sort_by_key(|t|ord(t));
    for t in all{let o=ord(&t);if o==1||o>maxh{continue}if st.elapsed()>tot{break}let mu=lem.mults(&t,p.n,k,QMAX+1);let f=orbits(&t,&mu).len();if f<=maxo{ts.push((f,o,t,mu))}}
    ts.sort_by_key(|x|(x.0,x.1));let mut memo=HashMap::new();let mut ans="UNDECIDED".to_string();let mut done=0;
    let st=Instant::now();'a:for d in [60,4]{for(_,_,t,mu)in &ts{if st.elapsed()>tot{break 'a}let mut b=B::new(tot/d);let mut mm:Memo=if mu.len()==1{std::mem::take(&mut memo)}else{HashMap::new()};
      let r=sols(t,mu,mu.len()==1,&p,&mut mm,&mut b);if mu.len()==1{memo=mm}if let Some(r)=r{done+=1;if r.is_empty(){ans=format!("NONE {:?} |T|={}",mods(t),mu.len());break 'a}}}}
    let _g=lock.lock().unwrap();println!("{}\t{} ({} of {} levels)",i,ans,done,ts.len());}).unwrap()}).collect();for h in hs{h.join().unwrap()}}
