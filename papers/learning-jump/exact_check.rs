// How much of the table a+b mod p can be deduced from m random entries when the symbols carry no meaning?
// Linear system x_r + y_c = z_{r+c} over F_p. Deducible entries = those satisfied by every solution.
fn inv(mut a:u64,p:u64)->u64{let mut e=p-2;let mut r=1;while e>0{if e&1==1{r=r*a%p}a=a*a%p;e>>=1}r}
struct R(u64);impl R{fn n(&mut self)->u64{self.0^=self.0<<13;self.0^=self.0>>7;self.0^=self.0<<17;self.0.wrapping_mul(0x2545F4914F6CDD1D)>>11}fn b(&mut self,k:u64)->u64{self.n()%k}}
fn theory(t:f64)->f64{let mut q=1.0f64;for _ in 0..100000{let n=1.-(-t*q*q).exp();if (n-q).abs()<1e-15{break}q=n}q}
fn tstar()->f64{ // rank per p for the nonzero root: 3 - int; find t with t = 3 - int_t^inf (1-q^3)
    // closed form: nullity(q)=3(1-q) - t... potential F(q)=3*exp(-t q^2)+... solved by F(q)=F(0)
    let f=|t:f64|{let q=theory(t);3.*(-t*q*q).exp()-t*(1.-3.*q*q+2.*q*q*q)-(3.-t)}; // nullity(large root)-nullity(0)
    let (mut a,mut b)=(2.5,3.0);for _ in 0..80{let m=(a+b)/2.;if f(m)<0.{a=m}else{b=m}}a}
fn run(p:usize,m:usize,r:&mut R)->(f64,f64){
    let n=3*p;let pp=p as u64; let mut rows:Vec<Vec<u32>>=vec![]; // dense elimination, pivots
    let mut sam=vec![];for _ in 0..m{sam.push((r.b(pp) as usize,r.b(pp) as usize));}
    // peel vertices of degree one first (they never constrain the rest), then eliminate the core densely
    let ed:Vec<[usize;3]>=sam.iter().map(|&(a,c)|[a,p+c,2*p+(a+c)%p]).collect();
    let mut deg=vec![0;n];let mut inc=vec![vec![];n];for (i,e) in ed.iter().enumerate(){for &v in e{deg[v]+=1;inc[v].push(i);}}
    let mut alive=vec![true;m];let mut st:Vec<usize>=(0..n).filter(|&v|deg[v]==1).collect();let mut order=vec![];
    while let Some(v)=st.pop(){if deg[v]!=1{continue}let Some(&i)=inc[v].iter().find(|&&i|alive[i]) else{continue};alive[i]=false;order.push((v,i));for &u in &ed[i]{deg[u]-=1;if deg[u]==1{st.push(u)}}}
    let core:Vec<usize>=(0..n).filter(|&v|deg[v]>0).collect();let mut id=vec![usize::MAX;n];for (k,&v) in core.iter().enumerate(){id[v]=k}
    let k=core.len();let mut piv:Vec<usize>=vec![];
    for i in 0..m{if alive[i]{let mut w=vec![0u32;k];for (j,&v) in ed[i].iter().enumerate(){w[id[v]]=if j<2{1}else{(p-1) as u32};}rows.push(w)}}
    let mut rk=0;for c in 0..k{let Some(q)=(rk..rows.len()).find(|&i|rows[i][c]!=0) else{continue};rows.swap(rk,q);let iv=inv(rows[rk][c] as u64,pp);for x in rows[rk][c..].iter_mut(){*x=(*x as u64*iv%pp) as u32}
        let pr=rows[rk].clone();for i in rk+1..rows.len(){let f=rows[i][c] as u64;if f!=0{let g=pp-f;let w=&mut rows[i];for j in c..k{w[j]=((w[j] as u64+g*pr[j] as u64)%pp) as u32}}}piv.push(c);rk+=1;if rk==rows.len(){break}}
    // random solution: back substitution on the core, then undo the peeling
    let mut x=vec![u64::MAX;n];let mut xc=vec![0u64;k];let mut ip=vec![false;k];for &c in &piv{ip[c]=true}for c in 0..k{if !ip[c]{xc[c]=r.b(pp)}}
    for (i,&c) in piv.iter().enumerate().rev(){let mut s=0u64;for j in c+1..k{s+=rows[i][j] as u64*xc[j]%pp}xc[c]=(pp-s%pp)%pp}
    for (i,&v) in core.iter().enumerate(){x[v]=xc[i]}
    for &(v,i) in order.iter().rev(){for &u in &ed[i]{if u!=v&&x[u]==u64::MAX{x[u]=r.b(pp)}}let s=|u:usize|if u<2*p{1}else{pp-1};let mut t=0;for &u in &ed[i]{if u!=v{t+=s(u)*x[u]%pp}}x[v]=(pp-t%pp)*inv(s(v),pp)%pp}
    for y in x.iter_mut(){if *y==u64::MAX{*y=r.b(pp)}}
    for e in &ed{assert!((x[e[0]]+x[e[1]])%pp==x[e[2]])}
    let mut g=0;for a in 0..p{for b in 0..p{if (x[a]+x[p+b])%pp==x[2*p+(a+b)%p]{g+=1}}}
    let fr=g as f64/(p*p) as f64;((fr-1./p as f64)/(1.-1./p as f64),(n-rk-order.len()) as f64/p as f64)}
fn main(){let a:Vec<String>=std::env::args().collect();let p:usize=a[1].parse().unwrap();let reps:usize=a[2].parse().unwrap();let ts=tstar();println!("t* = {:.6}  ( = 3*{:.6})  jump to {:.4}   p={p}",ts,ts/3.,theory(ts).powi(3));
    let t:Vec<f64>=a[3..].iter().map(|x|x.parse().unwrap()).collect();
    for &t in &t{let m=(t*p as f64).round() as usize;let hs:Vec<_>=(0..14u64).map(|h|std::thread::spawn(move||{let mut r=R(h*7919+13+(t*1e6) as u64*31+p as u64);for _ in 0..30{r.n();}(0..(reps+13-h as usize)/14).map(|_|run(p,m,&mut r)).collect::<Vec<_>>()})).collect();
        let v:Vec<(f64,f64)>=hs.into_iter().flat_map(|h|h.join().unwrap()).collect();let n=v.len() as f64;let mean=v.iter().map(|x|x.0).sum::<f64>()/n;let big=v.iter().filter(|x|x.0>0.2).count();let mb=v.iter().filter(|x|x.0>0.2).map(|x|x.0).sum::<f64>()/(big.max(1)) as f64;
        println!("m/p={t:5.2} deduced={mean:.4} runs above 20%: {big}/{} (their mean {mb:.4}) theory={:.4} nullity/p={:.4}",v.len(),if t>ts{theory(t).powi(3)}else{0.},v.iter().map(|x|x.1).sum::<f64>()/n);}
}
