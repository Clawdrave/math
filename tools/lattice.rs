// lat n s m : s x s array, spacing m, centred in the n x n grid. Exact: which cells of the lower-left quadrant are on no line through two array points?
// prints corner size T (uncovered cells of the quadrant all have both coords < T) and the uncovered count
fn gcd(a:i64,b:i64)->i64{if b==0{a}else{gcd(b,a%b)}}
pub fn run(n:i64,s:i64,m:i64,vm:i64)->(i64,usize){let l=s-1;assert!(l*m<=n-1);let off=(n-1-l*m)/2;let h=(n+1)/2;let mut c=vec![false;(h*h) as usize];
 let r=l.min(vm);for a in 0..=r{for b in -r..=r{if gcd(a,b.abs())!=1||(a==0&&b!=1){continue}
  // lattice lines with >=2 hits: start points P with P-v outside, P+v inside
  for px in 0..=l-a{for py in 0..=l{let qy=py+b;if qy<0||qy>l{continue}let(rx,ry)=(px-a,py-b);if rx>=0&&ry>=0&&ry<=l&&rx<=l{continue}
   let(x0,y0)=(off+px*m,off+py*m);
   // cells x0+t a, y0+t b inside [0,h)^2
   let(mut lo,mut hi)=(-n,n);for(z,d) in [(x0,a),(y0,b)]{if d==0{if z<0||z>=h{hi=-n-1}}else{let(u,v)=((0-z) as f64/d as f64,(h-1-z) as f64/d as f64);let(u,v)=if d>0{(u,v)}else{(v,u)};lo=lo.max((u-1e-9).ceil() as i64);hi=hi.min((v+1e-9).floor() as i64)}}
   let mut t=lo;while t<=hi{c[((y0+t*b)*h+x0+t*a) as usize]=true;t+=1}}}}}
 let mut tt=0;let mut k=0;for y in 0..h{for x in 0..h{if !c[(y*h+x) as usize]{k+=1;tt=tt.max(x.max(y)+1)}}}(tt,k)}
fn main(){let a:Vec<i64>=std::env::args().skip(1).map(|x|x.parse().unwrap()).collect();println!("{:?}",run(a[0],a[1],a[2],a[3]))}