//! A second proof by computer that the elastic star has GM/(Rc^2) > 0.4638 and obeys every rule at every depth.
//!
//!     rustc -O check_star.rs && ./check_star causal-c0.4639.txt
//!
//! It shares no code and no formula with prove_star.py:
//!  * numbers are pairs of f64, and every operation is rounded outwards;
//!  * the unknowns are the mass m, the relaxed radius X (so n_t = X/r) and n_r, as functions of r;
//!  * every derivative of the energy function is taken by automatic differentiation;
//!  * the star is integrated with the Taylor method of Moore and Lohner;
//!  * wave speeds come from the energy as a function of the full 3x3 deformation matrix, and directions are covered piece by piece.
use std::ops::{Add, Mul, Neg, Sub};

// ---------- intervals ----------
#[derive(Clone, Copy, Debug)]
struct I { lo: f64, hi: f64 }
fn iv(lo: f64, hi: f64) -> I { assert!(lo <= hi, "bad interval {lo} {hi}"); I { lo, hi } }
fn pt(x: f64) -> I { iv(x, x) }
impl I {
    fn mid(self) -> f64 { 0.5 * (self.lo + self.hi) }
    fn mag(self) -> f64 { self.lo.abs().max(self.hi.abs()) }
    fn width(self) -> f64 { self.hi - self.lo }
    fn hull(self, o: I) -> I { iv(self.lo.min(o.lo), self.hi.max(o.hi)) }
    fn inside(self, o: I) -> bool { o.lo < self.lo && self.hi < o.hi }
    fn inv(self) -> I { assert!(self.lo > 0.0 || self.hi < 0.0, "division by an interval with 0"); iv((1.0 / self.hi).next_down(), (1.0 / self.lo).next_up()) }
    fn sqrt(self) -> I { assert!(self.lo > 0.0, "root of a negative"); iv(self.lo.sqrt().next_down(), self.hi.sqrt().next_up()) }
}
impl Add for I { type Output = I; fn add(self, o: I) -> I { iv((self.lo + o.lo).next_down(), (self.hi + o.hi).next_up()) } }
impl Sub for I { type Output = I; fn sub(self, o: I) -> I { iv((self.lo - o.hi).next_down(), (self.hi - o.lo).next_up()) } }
impl Neg for I { type Output = I; fn neg(self) -> I { iv(-self.hi, -self.lo) } }
impl Mul for I {
    type Output = I;
    fn mul(self, o: I) -> I {
        let p = [self.lo * o.lo, self.lo * o.hi, self.hi * o.lo, self.hi * o.hi];
        iv(p.iter().cloned().fold(f64::INFINITY, f64::min).next_down(), p.iter().cloned().fold(f64::NEG_INFINITY, f64::max).next_up())
    }
}

// ---------- things that can be added and multiplied ----------
trait Ring: Clone {
    fn plus(&self, o: &Self) -> Self;
    fn times(&self, o: &Self) -> Self;
    fn scale(&self, k: I) -> Self;
    fn like(&self, k: I) -> Self; // the constant k, in the same shape
    fn minus(&self, o: &Self) -> Self { self.plus(&o.scale(pt(-1.0))) }
    fn shift(&self, k: f64) -> Self { self.plus(&self.like(pt(k))) }
}
impl Ring for I {
    fn plus(&self, o: &I) -> I { *self + *o }
    fn times(&self, o: &I) -> I { *self * *o }
    fn scale(&self, k: I) -> I { *self * k }
    fn like(&self, k: I) -> I { k }
}
/// a value with its derivatives with respect to three chosen quantities
#[derive(Clone, Copy, Debug)]
struct D { v: I, d: [I; 3] }
impl Ring for D {
    fn plus(&self, o: &D) -> D { D { v: self.v + o.v, d: std::array::from_fn(|i| self.d[i] + o.d[i]) } }
    fn times(&self, o: &D) -> D { D { v: self.v * o.v, d: std::array::from_fn(|i| self.d[i] * o.v + self.v * o.d[i]) } }
    fn scale(&self, k: I) -> D { D { v: self.v * k, d: self.d.map(|x| x * k) } }
    fn like(&self, k: I) -> D { D { v: k, d: [pt(0.0); 3] } }
}
impl D {
    fn inv(&self) -> D { let i = self.v.inv(); D { v: i, d: self.d.map(|x| -(x * i * i)) } }
    fn sqrt(&self) -> D { let s = self.v.sqrt(); let k = (s * pt(2.0)).inv(); D { v: s, d: self.d.map(|x| x * k) } }
}
/// a Taylor series in the step
#[derive(Clone, Debug)]
struct S(Vec<D>);
impl Ring for S {
    fn plus(&self, o: &S) -> S { S(self.0.iter().zip(&o.0).map(|(a, b)| a.plus(b)).collect()) }
    fn times(&self, o: &S) -> S {
        S((0..self.0.len()).map(|n| (1..=n).fold(self.0[0].times(&o.0[n]), |t, i| t.plus(&self.0[i].times(&o.0[n - i])))).collect())
    }
    fn scale(&self, k: I) -> S { S(self.0.iter().map(|a| a.scale(k)).collect()) }
    fn like(&self, k: I) -> S { S((0..self.0.len()).map(|n| self.0[0].like(if n == 0 { k } else { pt(0.0) })).collect()) }
}
impl S {
    fn inv(&self) -> S {
        let i = self.0[0].inv();
        let mut r = vec![i];
        for n in 1..self.0.len() {
            let t = (1..=n).map(|k| self.0[k].times(&r[n - k])).reduce(|a, b| a.plus(&b)).unwrap();
            r.push(t.times(&i).scale(pt(-1.0)));
        }
        S(r)
    }
    fn sqrt(&self) -> S {
        let s0 = self.0[0].sqrt();
        let i = s0.scale(pt(2.0)).inv();
        let mut r = vec![s0];
        for n in 1..self.0.len() {
            let t = (1..n).fold(self.0[n], |t, k| t.minus(&r[k].times(&r[n - k])));
            r.push(t.times(&i));
        }
        S(r)
    }
}
/// value, gradient and second derivatives in three variables
#[derive(Clone)]
struct J<T> { v: T, g: [T; 3], h: [[T; 3]; 3] }
fn grid<T>(f: impl Fn(usize, usize) -> T) -> [[T; 3]; 3] { std::array::from_fn(|i| std::array::from_fn(|j| f(i, j))) }
impl<T: Ring> Ring for J<T> {
    fn plus(&self, o: &Self) -> Self {
        J { v: self.v.plus(&o.v), g: std::array::from_fn(|i| self.g[i].plus(&o.g[i])), h: grid(|i, j| self.h[i][j].plus(&o.h[i][j])) }
    }
    fn times(&self, o: &Self) -> Self {
        let mut h = grid(|_, _| self.v.like(pt(0.0)));
        for i in 0..3 { for j in i..3 {
            let t = self.h[i][j].times(&o.v).plus(&self.v.times(&o.h[i][j])).plus(&self.g[i].times(&o.g[j])).plus(&self.g[j].times(&o.g[i]));
            h[j][i] = t.clone(); h[i][j] = t;
        } }
        J { v: self.v.times(&o.v), g: std::array::from_fn(|i| self.g[i].times(&o.v).plus(&self.v.times(&o.g[i]))), h }
    }
    fn scale(&self, k: I) -> Self { J { v: self.v.scale(k), g: std::array::from_fn(|i| self.g[i].scale(k)), h: grid(|i, j| self.h[i][j].scale(k)) } }
    fn like(&self, k: I) -> Self { let o = self.v.like(pt(0.0)); J { v: self.v.like(k), g: std::array::from_fn(|_| o.clone()), h: grid(|_, _| o.clone()) } }
}
fn variable<T: Ring>(v: &T, which: Option<usize>) -> J<T> {
    let o = v.like(pt(0.0));
    let mut j = J { v: v.clone(), g: std::array::from_fn(|_| o.clone()), h: grid(|_, _| o.clone()) };
    if let Some(i) = which { j.g[i] = v.like(pt(1.0)); }
    j
}

// ---------- the material ----------
type Terms = Vec<([usize; 3], I)>;
fn energy<R: Ring>(t: &Terms, e: [R; 3]) -> R {
    // powers that occur, then each term as a product of the powers that are not 1
    let pow: Vec<Vec<R>> = (0..3).map(|i| {
        let top = t.iter().map(|(p, _)| p[i]).max().unwrap();
        let mut p = vec![e[i].clone()];
        while p.len() < top { let q = p.last().unwrap().times(&e[i]); p.push(q) }
        p
    }).collect();
    t.iter().map(|(p, w)| match (0..3).filter(|&i| p[i] > 0).map(|i| pow[i][p[i] - 1].clone()).reduce(|a, b| a.times(&b)) {
        Some(x) => x.scale(*w),
        None => e[0].like(*w),
    }).reduce(|a, b| a.plus(&b)).unwrap()
}
fn from_compressions<R: Ring>(t: &Terms, n: [R; 3]) -> R {
    let z = n.map(|x| x.times(&x).shift(-1.0));
    energy(t, [z[0].plus(&z[1]).plus(&z[2]), z[0].times(&z[1]).plus(&z[0].times(&z[2])).plus(&z[1].times(&z[2])), z[0].times(&z[1]).times(&z[2])])
}
/// the energy of a full deformation matrix F, through B = F F^T - 1
fn from_matrix<R: Ring>(t: &Terms, f: &[[R; 3]; 3]) -> R {
    let b = grid(|i, j| { let (i, j) = (i.min(j), i.max(j)); let s = f[i][0].times(&f[j][0]).plus(&f[i][1].times(&f[j][1])).plus(&f[i][2].times(&f[j][2])); if i == j { s.shift(-1.0) } else { s } });
    let m = |i: usize, j: usize, k: usize, l: usize| b[i][k].times(&b[j][l]).minus(&b[i][l].times(&b[j][k]));
    let e3 = b[0][0].times(&m(1, 2, 1, 2)).minus(&b[0][1].times(&m(1, 2, 0, 2))).plus(&b[0][2].times(&m(1, 2, 0, 1)));
    energy(t, [b[0][0].plus(&b[1][1]).plus(&b[2][2]), m(0, 1, 0, 1).plus(&m(0, 2, 0, 2)).plus(&m(1, 2, 1, 2)), e3])
}

// ---------- the star's equations: unknowns m, X, a; n = (a, X/r, X/r) ----------
fn slope(t: &Terms, r: &S, x: &[S; 3]) -> ([S; 3], S) {
    let (m, a) = (&x[0], &x[2]);
    let ri = r.inv();
    let b = x[1].times(&ri);
    let w = from_compressions(t, [variable(a, Some(0)), variable(&b, Some(1)), variable(&b, Some(2))]);
    let (pr, pt_) = (a.times(&w.g[0]).minus(&w.v), b.times(&w.g[1]).minus(&w.v));
    let f = m.times(&ri).scale(pt(-2.0)).shift(1.0);
    let dx = a.times(&f.sqrt().inv());
    let db = dx.minus(&b).times(&ri);
    let r2 = r.times(r);
    let gravity = w.v.plus(&pr).times(&m.plus(&r2.times(r).times(&pr))).times(&r2.times(&f).inv());
    let dpr = pt_.minus(&pr).scale(pt(2.0)).times(&ri).minus(&gravity);
    // pr = a W_0 - W, so pr' = a W_00 a' + (a (W_01 + W_02) - W_1 - W_2) b'
    let cross = a.times(&w.h[0][1].plus(&w.h[0][2])).minus(&w.g[1]).minus(&w.g[2]);
    let da = dpr.minus(&cross.times(&db)).times(&a.times(&w.h[0][0]).inv());
    ([r2.times(&w.v), dx, da], pr)
}
/// Taylor coefficients 0..=k of the solution through x at r
fn taylor(t: &Terms, r: I, x: [D; 3], k: usize) -> [Vec<D>; 3] {
    let mut c = x.map(|v| vec![v]);
    for n in 0..k {
        let zero = D { v: pt(0.0), d: [pt(0.0); 3] };
        let rs = S((0..=n).map(|i| zero.like(if i == 0 { r } else { pt((i == 1) as u8 as f64) })).collect());
        let xs: [S; 3] = std::array::from_fn(|i| S(c[i].clone()));
        let (d, _) = slope(t, &rs, &xs);
        let q = pt((n + 1) as f64).inv();
        for i in 0..3 { c[i].push(d[i].0[n].scale(q)) }
    }
    c
}
fn derivative(t: &Terms, r: I, x: [I; 3]) -> [D; 3] {
    let xs: [S; 3] = std::array::from_fn(|i| S(vec![unit(x[i], i)]));
    slope(t, &S(vec![D { v: r, d: [pt(0.0); 3] }]), &xs).0.map(|s| s.0[0])
}
fn unit(v: I, i: usize) -> D { let mut d = [pt(0.0); 3]; d[i] = pt(1.0); D { v, d } }

// ---------- small matrices ----------
type M = [[I; 3]; 3];
fn mm(a: &M, b: &M) -> M { grid(|i, j| a[i][0] * b[0][j] + a[i][1] * b[1][j] + a[i][2] * b[2][j]) }
fn mv(a: &M, v: &[I; 3]) -> [I; 3] { std::array::from_fn(|i| a[i][0] * v[0] + a[i][1] * v[1] + a[i][2] * v[2]) }
fn inverse(q: &M) -> M {
    let c = |i: usize, j: usize| { let (a, b, p, r) = ((i + 1) % 3, (i + 2) % 3, (j + 1) % 3, (j + 2) % 3); q[a][p] * q[b][r] - q[a][r] * q[b][p] };
    let det = (q[0][0] * c(0, 0) + q[0][1] * c(0, 1) + q[0][2] * c(0, 2)).inv();
    grid(|i, j| c(j, i) * det)
}
/// an (approximately) orthogonal matrix whose first column follows the longest column of a
fn orthogonal(a: &M, size: [f64; 3]) -> M {
    let mut col: Vec<[f64; 3]> = (0..3).map(|j| std::array::from_fn(|i| a[i][j].mid() * size[j].max(1e-300))).collect();
    col.sort_by(|u, v| v.iter().map(|x| x * x).sum::<f64>().total_cmp(&u.iter().map(|x| x * x).sum()));
    col.extend([[1.0, 0.0, 0.0], [0.0, 1.0, 0.0], [0.0, 0.0, 1.0]]);
    let mut q: Vec<[f64; 3]> = vec![];
    for c in col {
        let n0 = c.iter().map(|x| x * x).sum::<f64>().sqrt();
        let mut c = c;
        for _ in 0..2 { for u in &q { let d: f64 = (0..3).map(|i| c[i] * u[i]).sum(); for i in 0..3 { c[i] -= d * u[i] } } }
        let n = c.iter().map(|x| x * x).sum::<f64>().sqrt();
        if q.len() < 3 && n > 1e-6 * n0 && n > 0.0 { q.push(c.map(|x| x / n)) }
    }
    grid(|i, j| pt(q[j][i]))
}

// ---------- the rules ----------
/// every squared wave speed is shown to lie strictly between these, so above 0 and below 1
const SLOW: f64 = 0.02;
const FAST: f64 = 0.998;
#[derive(Clone, Copy)]
struct Worst { ratio: f64, pr: f64, density: f64, metric: f64 }
/// Prove every rule for all states in the box, in every direction. Returns None if the box is too big to decide.
fn rules(t: &Terms, r: I, x: [I; 3], surface: bool, centre: bool) -> Option<Worst> {
    let (a, b) = (x[2], x[1] * r.inv());
    let metric = pt(1.0) - x[0] * r.inv() * pt(2.0);
    if a.lo <= 0.0 || b.lo <= 0.0 || metric.lo <= 0.0 { return None }
    if !centre && (b - a).lo <= 0.0 { return None }
    let n = [a, b, b];
    // second derivatives with respect to chosen entries (row, column) of the deformation matrix
    let jet = |e: [(usize, usize); 3]| {
        let f = grid(|i, j| variable(&if i == j { n[i] } else { pt(0.0) }, e.iter().position(|&p| p == (i, j))));
        from_matrix(t, &f)
    };
    let (p, q, s) = (jet([(0, 0), (1, 1), (0, 1)]), jet([(0, 1), (1, 0), (2, 0)]), jet([(2, 1), (1, 1), (2, 2)]));
    let (rho, w) = (p.v, [p.g[0], p.g[1], s.g[2]]);
    let (pr, pt_) = (a * w[0] - rho, b * w[1] - rho);
    if rho.lo <= 0.0 || w.iter().any(|x| x.lo <= 0.0) { return None }
    if pt_.lo <= 0.0 || (rho - pr).lo <= 0.0 || (rho - pt_).lo <= 0.0 || (!surface && pr.lo <= 0.0) { return None }
    let inertia: [I; 3] = std::array::from_fn(|i| w[i] * n[i].inv());
    let ratio = (pt_ * rho.inv()).hi.max((pr * rho.inv()).hi);
    let out = Worst { ratio, pr: pr.lo, density: rho.lo, metric: metric.lo };
    // direction (cos, sin, 0): polarisations 0 and 1 mix, 2 stays apart
    let g = [inertia[0].inv(), inertia[1].inv(), inertia[2].inv()];
    let (a0, a1) = (p.h[0][0] * g[0], p.h[2][2] * g[0]);        // along and across, polarisation 0
    let (b0, b1) = (q.h[1][1] * g[1], p.h[1][1] * g[1]);        // polarisation 1
    let (c0, c1) = (q.h[2][2] * g[2], s.h[0][0] * g[2]);        // polarisation 2
    let k = p.h[0][1] + q.h[0][1];
    let k2 = k * k * g[0] * g[1];
    let (slow, fast) = (pt(SLOW), pt(FAST));
    for c in [c0, c1] { if (c - slow).lo <= 0.0 || (fast - c).lo <= 0.0 { return None } }
    // cover cos^2 in [0, 1] by pieces, halving a piece that cannot be decided
    let mut todo: Vec<(f64, f64)> = (0..16).map(|i| (i as f64 / 16.0, (i + 1) as f64 / 16.0)).collect();
    while let Some((u, v)) = todo.pop() {
        let (y, z) = (iv(u, v), iv(1.0 - v, 1.0 - u)); // cos^2 and sin^2; both are exact
        // the matrix minus a level: its determinant is a quadratic form in (cos^2, sin^2), its diagonal is linear
        let sign = |l: I, up: bool| {
            let d = |v: I| if up { l - v } else { v - l };
            let (p0, p1, q0, q1) = (d(a0), d(a1), d(b0), d(b1));
            let det = y * y * p0 * q0 + y * z * (p0 * q1 + p1 * q0 - k2) + z * z * p1 * q1;
            p0.lo > 0.0 && p1.lo > 0.0 && q0.lo > 0.0 && q1.lo > 0.0 && det.lo > 0.0
        };
        if !sign(slow, false) || !sign(fast, true) {
            if v - u < 1e-3 { return None }
            let m = 0.5 * (u + v);
            todo.push((u, m)); todo.push((m, v));
        }
    }
    Some(out)
}
fn merge(w: &mut Worst, o: Worst) {
    w.ratio = w.ratio.max(o.ratio);
    w.pr = w.pr.min(o.pr); w.density = w.density.min(o.density); w.metric = w.metric.min(o.metric);
}

fn main() {
    let text = std::fs::read_to_string(std::env::args().nth(1).expect("give the star's file")).unwrap();
    let mut t: Terms = vec![];
    for line in text.lines() {
        let v: Vec<&str> = line.split('#').next().unwrap().split_whitespace().collect();
        if v.len() == 4 {
            let w: f64 = v[3].parse().unwrap(); // the nearest f64, so the decimal lies between its neighbours
            t.push(([v[0].parse().unwrap(), v[1].parse().unwrap(), v[2].parse().unwrap()], iv(w.next_down(), w.next_up())));
        }
    }
    let mut worst = Worst { ratio: 0.0, pr: 9.0, density: 9.0, metric: 9.0 };

    // ----- the centre: with s = r^2, write m = r^3 (rho0/3 + s v0), X = r (1 + s v1), a = 1 + s v2, and trap v near its value at 0
    // (v's equation is 2 s v' = G(s, u0 + s v)/s - 2 v, and G(s, u0 + s v)/s lies in dG/ds + dG/du v because G(0, u0) = 0)
    let r0 = 1.0 / 256.0;
    let s0 = pt(r0) * pt(r0);
    let sbox = iv(0.0, s0.hi);
    let coefficient = |p: [usize; 3]| t.iter().filter(|(q, _)| *q == p).fold(pt(0.0), |x, (_, w)| x + *w);
    let u0 = [coefficient([0, 0, 0]) * pt(3.0).inv(), pt(1.0), pt(1.0)];
    // right-hand sides in (s; mu, b, a) with derivatives with respect to (mu, b, a), or to s in slot 0
    let g = |s: D, u: [D; 3]| -> [D; 3] {
        let (mu, b, a) = (u[0], u[1], u[2]);
        let w = from_compressions(&t, [variable(&a, Some(0)), variable(&b, Some(1)), variable(&b, Some(2))]);
        let (pr, pt_) = (a.times(&w.g[0]).minus(&w.v), b.times(&w.g[1]).minus(&w.v));
        let f = mu.times(&s).scale(pt(-2.0)).shift(1.0);
        let gb = a.times(&f.sqrt().inv()).minus(&b);
        let cross = a.times(&w.h[0][1].plus(&w.h[0][2])).minus(&w.g[1]).minus(&w.g[2]);
        let top = pt_.minus(&pr).scale(pt(2.0)).minus(&w.v.plus(&pr).times(&mu.plus(&pr)).times(&s).times(&f.inv())).minus(&cross.times(&gb));
        [w.v.minus(&mu.scale(pt(3.0))), gb, top.times(&a.times(&w.h[0][0]).inv())]
    };
    let flat = |v: I| D { v, d: [pt(0.0); 3] };
    let weight = [2.0, 1.0, 1.0];
    let radius = 1.0;
    let mut v0 = [0.0f64; 3];
    let solve = |v0: [f64; 3]| -> ([I; 3], M) {
        let ubox: [I; 3] = std::array::from_fn(|i| u0[i] + sbox * iv(v0[i] - radius * weight[i], v0[i] + radius * weight[i]));
        let gs = g(unit(sbox, 0), ubox.map(flat)).map(|d| d.d[0]);
        let jac = g(flat(sbox), std::array::from_fn(|i| unit(ubox[i], i)));
        let j: M = grid(|i, k| jac[i].d[k] - pt(if i == k { 2.0 } else { 0.0 }));
        let v = v0.map(pt);
        (std::array::from_fn(|i| gs[i] + mv(&j, &v)[i]), j)
    };
    for _ in 0..4 { // Newton's method for the value of v at the centre: only a guess
        let (res, j) = solve(v0);
        let fix = mv(&inverse(&grid(|i, k| pt(j[i][k].mid()))), &res.map(|x| pt(x.mid())));
        for i in 0..3 { v0[i] -= fix[i].mid() }
    }
    let (res, j) = solve(v0);
    let delta = (0..3).map(|i| res[i].mag() / weight[i]).fold(0.0, f64::max).next_up();
    let rate = (0..3).map(|i| (0..3).fold(0.0f64, |x, k| (x + if i == k { j[i][i].hi } else { (j[i][k].mag() * weight[k] / weight[i]).next_up() }).next_up())).fold(f64::MIN, f64::max);
    assert!(rate < 0.0, "errors do not shrink at the centre");
    let trap = (delta / -rate).next_up().next_up();
    assert!(trap < radius, "the centre box is too small");
    let vbox: [I; 3] = std::array::from_fn(|i| iv((v0[i] - trap * weight[i]).next_down(), (v0[i] + trap * weight[i]).next_up()));
    let ubox: [I; 3] = std::array::from_fn(|i| u0[i] + sbox * vbox[i]);
    // every state in the centre ball (r0 stands for r here: only X/r = b and m/r = mu s enter)
    merge(&mut worst, rules(&t, pt(1.0), [ubox[0] * sbox, ubox[1], ubox[2]], false, true).expect("a rule fails at the centre"));
    assert!((vbox[1] - vbox[2]).lo > 0.0); // n_t > n_r away from the centre
    let end: [I; 3] = std::array::from_fn(|i| u0[i] + s0 * vbox[i]);
    let r1 = pt(r0);
    let first = [end[0] * r1 * s0, end[1] * r1, end[2]];
    println!("centre: v = {v0:.5?} within {trap:.2e}");

    // ----- from r0 outwards. The set of possible states is  c + Q e  with a point c, a matrix Q and a small box e.
    std::panic::set_hook(Box::new(|i| { if std::thread::current().name() != Some("main") || i.to_string().contains("rule") || i.to_string().contains("stuck") { eprintln!("{i}") } }));
    let order = 14;
    let mut r = r0;
    let mut c = first.map(|x| x.mid());
    let mut q: M = grid(|i, k| pt((i == k) as u8 as f64));
    let mut e: [I; 3] = std::array::from_fn(|i| first[i] - pt(c[i]));
    let (mut h, mut steps, mut boxes, mut rim) = (r0 / 8.0, 0, 0usize, None);
    loop {
        let spread = mv(&q, &e);
        let set: [I; 3] = std::array::from_fn(|i| pt(c[i]) + spread[i]);
        assert!((r + h) - r == h && e.iter().all(|x| x.lo <= 0.0 && x.hi >= 0.0)); // exact steps, and the point c is in the set
        let (hh, rr) = (iv(0.0, h), iv(r, r + h));
        // a box that the solution cannot leave during this step, and one for its derivatives
        let trial = std::panic::catch_unwind(|| {
            let d = derivative(&t, rr, set);
            let mut b: [I; 3] = std::array::from_fn(|i| { let m = d[i].v * hh; let w = 0.5 * m.width() + 1e-12; set[i] + iv(m.lo - w, m.hi + w) });
            for _ in 0..12 {
                let d = derivative(&t, rr, b);
                let n: [I; 3] = std::array::from_fn(|i| set[i] + d[i].v * hh);
                if (0..3).all(|i| n[i].inside(b[i])) {
                    let j: M = grid(|i, k| d[i].d[k]);
                    let id: M = grid(|i, k| pt((i == k) as u8 as f64));
                    let mut v: M = grid(|i, k| id[i][k] + iv(-1.0, 1.0) * pt(2.0 * h * j[i][k].mag() + 1e-9));
                    for _ in 0..12 {
                        let jv = mm(&j, &v);
                        let n = grid(|i, k| id[i][k] + hh * jv[i][k]);
                        if (0..9).all(|x| n[x / 3][x % 3].inside(v[x / 3][x % 3])) { return Some((n, std::array::from_fn::<I, 3, _>(|i| set[i] + d[i].v * hh), v)) }
                        v = grid(|i, k| { let w = n[i][k].hull(v[i][k]); iv(w.lo - 0.3 * w.width(), w.hi + 0.3 * w.width()) });
                    }
                    return None;
                }
                b = std::array::from_fn(|i| { let w = n[i].hull(b[i]); iv(w.lo - 0.1 * w.width() - 1e-13, w.hi + 0.1 * w.width() + 1e-13) });
            }
            None
        });
        let Ok(Some((v, b, _))) = trial else { h /= 2.0; assert!(h > 1e-9, "stuck at r = {r}"); continue };
        let (rest, near, wide) = std::thread::scope(|p| {
            let x = p.spawn(|| taylor(&t, rr, std::array::from_fn(|i| D { v: b[i], d: v[i] }), order + 1).map(|x| x[order + 1]));
            let y = p.spawn(|| taylor(&t, pt(r), c.map(|x| D { v: pt(x), d: [pt(0.0); 3] }), order));
            let z = taylor(&t, pt(r), std::array::from_fn(|i| unit(set[i], i)), order);
            (x.join().unwrap(), y.join().unwrap(), z)
        });
        let run = |p: &Vec<D>, rest: D, x: I| p.iter().rev().fold(rest, |s, k| s.scale(x).plus(k));
        let at = |x: I| -> [D; 3] { std::array::from_fn(|i| { let w = run(&wide[i], rest[i], x); let m = run(&near[i], rest[i], x); D { v: m.v, d: w.d } }) };
        let states = |x: I| -> [I; 3] { let a = at(x); let jq = mm(&grid(|i, k| a[i].d[k]), &q); let s = mv(&jq, &e); std::array::from_fn(|i| a[i].v + s[i]) };
        // the remainder must stay tiny, or the step is halved
        let tail = (0..3).map(|i| rest[i].v.mag() * h.powi(order as i32 + 1)).fold(0.0, f64::max);
        if tail > 1e-15 { h /= 2.0; continue }
        let pressure = |x: [I; 3], r: I| { let b = x[1] * r.inv(); let w = from_compressions(&t, [variable(&x[2], Some(0)), variable(&b, Some(1)), variable(&b, Some(2))]); x[2] * w.g[0] - w.v };
        let last = states(pt(h));
        let p_end = pressure(last, pt(r + h));
        // once the pressure is almost 0 its sign is left open, and m/r is collected until the pressure is surely negative:
        // the surface is the first zero of the pressure, so it lies in one of these last steps
        let surface = p_end.lo <= 1e-6 || rim.is_some();
        if surface && rim.is_none() && h > 1e-7 { h /= 2.0; continue }
        // the rules, on slices of the step small enough to decide
        let threads = 8;
        let slice = |k: usize| {
            let (mut w, mut n) = (Worst { ratio: 0.0, pr: 9.0, density: 9.0, metric: 9.0 }, 0);
            let mut todo = vec![(h * k as f64 / threads as f64, h * (k + 1) as f64 / threads as f64)];
            while let Some((a, b)) = todo.pop() {
                match rules(&t, iv((r + a).next_down(), (r + b).next_up()), states(iv(a, b)), surface, false) {
                    Some(o) => { merge(&mut w, o); n += 1 }
                    None => { let m = 0.5 * (a + b); assert!(b - a > 1e-9, "a rule fails near r = {}", r + a); todo.push((a, m)); todo.push((m, b)) }
                }
            }
            (w, n)
        };
        let found: Vec<(Worst, usize)> = std::thread::scope(|p| {
            let all: Vec<_> = (0..threads).map(|k| { let slice = &slice; p.spawn(move || slice(k)) }).collect();
            all.into_iter().map(|x| x.join().unwrap()).collect()
        });
        for (w, n) in found { merge(&mut worst, w); boxes += n }
        steps += 1;
        if surface { let m = states(iv(0.0, h))[0] * iv(r, r + h).inv(); rim = Some(rim.map_or(m, |x: I| x.hull(m))) }
        if p_end.hi < 0.0 {
            let cc = rim.unwrap();
            println!("PROVED: {:.9} <= GM/(Rc^2) <= {:.9}   ({steps} steps, {boxes} boxes)", cc.lo, cc.hi);
            println!("  wave speed^2 between {SLOW} and {FAST} in every direction, pressure/energy at most {:.5}", worst.ratio);
            println!("  n_t > n_r at every depth except the centre, where both are 1");
            println!("  energy density at least {:.4}, 1 - 2m/r at least {:.5}", worst.density, worst.metric);
            assert!(cc.lo > 0.4638 && cc.hi < 0.4640);
            return;
        }
        // next set: c' + Q' e' with e' = Q'^-1 (rounding and remainder) + (Q'^-1 J Q) e
        let a = at(pt(h));
        let jq = mm(&grid(|i, k| a[i].d[k]), &q);
        let q2 = orthogonal(&jq, e.map(|x| x.width()));
        let back = inverse(&q2);
        let c2 = a.map(|x| x.v.mid());
        let z: [I; 3] = std::array::from_fn(|i| a[i].v - pt(c2[i]));
        let (e1, e2) = (mv(&back, &z), mv(&mm(&back, &jq), &e));
        e = std::array::from_fn(|i| e1[i] + e2[i]);
        q = q2; c = c2; r += h;
        if steps % 25 == 0 { println!("r = {r:.6}  step {h:.1e}  m/r in [{:.10}, {:.10}]  boxes {boxes}", (last[0] * pt(r).inv()).lo, (last[0] * pt(r).inv()).hi) }
        if rim.is_none() && tail < 1e-20 && h < 1.0 / 64.0 && ((r / h) as u64) % 2 == 0 { h *= 2.0 }
    }
}
