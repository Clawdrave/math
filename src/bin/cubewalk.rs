//! Multiplicative magic cubes by walking from one valid cube to the next.
//!
//!     cargo run --release --bin cubewalk -- --n 4 --max-number 320 --exponents 8,3,2,1,1/7,4,2,1,1 [--time 60] [--threads 4] [--steps 150] [--rng 1]
//!
//! Every state has all its lines right: rows, columns, pillars and the 4 space diagonals. A move picks a prime and adds
//! +1 and -1 to its exponent on a few cells so that no line changes. Annealing lowers the numbers above the limit and
//! the repeats. --exponents lists targets for 2, 3, 5, 7, ..., separated by "/". --steps is millions of moves per run.
//! Cubes go to results/multiplicative-cubes/ after an exact recount.
use std::time::Instant;
struct R(u64);
impl R {
    fn n(&mut self) -> u64 {
        self.0 ^= self.0 << 13;
        self.0 ^= self.0 >> 7;
        self.0 ^= self.0 << 17;
        self.0.wrapping_mul(0x2545F4914F6CDD1D)
    }
    fn b(&mut self, n: usize) -> usize {
        ((self.n() >> 32) * n as u64 >> 32) as usize
    }
    fn f(&mut self) -> f64 {
        ((self.n() >> 11) as f64 + 0.5) / (1u64 << 53) as f64
    }
}
const PS: [u64; 8] = [2, 3, 5, 7, 11, 13, 17, 19];
/// Numbers above this are far too big anyway, so repeats among them aren't counted.
const CAP: usize = 65536;
type Move = Vec<(usize, i32)>;

fn diagonals(n: usize, c: usize) -> [bool; 4] {
    let (x, y, z, m) = (c / n / n, c / n % n, c % n, n - 1);
    [x == y && y == z, x == y && z == m - x, x == z && y == m - x, y == z && y == m - x]
}

/// Patterns of +1 and -1 that leave every line's total alone: a box with alternating corners, or two boxes whose
/// effects on the diagonals cancel.
fn moves(n: usize) -> Vec<Move> {
    let pairs: Vec<(usize, usize)> = (0..n).flat_map(|a| (a + 1..n).map(move |b| (a, b))).collect();
    let (mut good, mut rest): (Vec<Move>, Vec<(Move, [i32; 4])>) = (vec![], vec![]);
    for &x in &pairs {
        for &y in &pairs {
            for &z in &pairs {
                let pick = |p: (usize, usize), b: usize| if b == 0 { p.0 } else { p.1 };
                let (mut v, mut t) = (vec![], [0; 4]);
                for q in 0..8usize {
                    let c = (pick(x, q & 1) * n + pick(y, q >> 1 & 1)) * n + pick(z, q >> 2);
                    let s = 1 - 2 * (q.count_ones() as i32 & 1);
                    v.push((c, s));
                    for (i, on) in diagonals(n, c).iter().enumerate() {
                        t[i] += s * *on as i32
                    }
                }
                if t == [0; 4] {
                    good.push(v)
                } else {
                    rest.push((v, t))
                }
            }
        }
    }
    for (u, (a, s)) in rest.iter().enumerate() {
        for (b, t) in &rest[..u] {
            for sign in [1, -1] {
                if (0..4).any(|q| s[q] + sign * t[q] != 0) {
                    continue;
                }
                let mut v = a.clone();
                for &(c, d) in b {
                    match v.iter_mut().find(|e| e.0 == c) {
                        Some(e) => e.1 += sign * d,
                        None => v.push((c, sign * d)),
                    }
                }
                v.retain(|e| e.1 != 0);
                v.sort();
                if !v.is_empty() && v.len() <= 12 {
                    good.push(v)
                }
            }
        }
    }
    good.sort();
    good.dedup();
    good
}

/// Sets of cells that meet every line exactly once. Each prime factor starts on one of them.
fn spreads(n: usize, g: &mut R) -> Vec<Vec<usize>> {
    let mut out = vec![];
    if n == 4 {
        // arithmetic in the field with 4 elements: x + b*y + c*z, for the 7 choices that also work on the diagonals
        const T: [[usize; 4]; 4] = [[0, 0, 0, 0], [0, 1, 2, 3], [0, 2, 3, 1], [0, 3, 1, 2]];
        for b in 1..4 {
            for c in 1..4 {
                if 1 ^ b ^ c != 0 {
                    for l in 0..4 {
                        out.push((0..64).filter(|i| (i / 16) ^ T[b][i / 4 % 4] ^ T[c][i % 4] == l).collect())
                    }
                }
            }
        }
        return out;
    }
    let m = n - 1;
    let bad = |b: &[usize], c: &[usize]| -> usize {
        (0..4)
            .map(|q| {
                let mut seen = 0u32;
                for i in 0..n {
                    let v = match q {
                        0 => i + b[i] + c[i],
                        1 => i + b[i] + c[m - i],
                        2 => i + b[m - i] + c[i],
                        _ => m - i + b[i] + c[i],
                    };
                    seen |= 1 << (v % n)
                }
                n - seen.count_ones() as usize
            })
            .sum()
    };
    let (mut b, mut c): (Vec<usize>, Vec<usize>) = ((0..n).collect(), (0..n).collect());
    while out.len() < 40 * n {
        for i in (1..n).rev() {
            b.swap(i, g.b(i + 1));
            c.swap(i, g.b(i + 1))
        }
        let mut z = bad(&b, &c);
        for _ in 0..20000 {
            if z == 0 {
                break;
            }
            let (i, j, w) = (g.b(n), g.b(n), g.b(2));
            let side = if w == 0 { &mut b } else { &mut c };
            side.swap(i, j);
            let y = bad(&b, &c);
            if y <= z {
                z = y
            } else {
                let side = if w == 0 { &mut b } else { &mut c };
                side.swap(i, j)
            }
        }
        if z == 0 {
            for l in 0..n {
                out.push((0..n * n * n).filter(|i| (i / n / n + b[i / n % n] + c[i % n]) % n == l).collect())
            }
        }
    }
    out
}

/// The product of every line, if they all agree and no number repeats.
fn recount(n: usize, v: &[usize]) -> Option<u128> {
    let mut u = v.to_vec();
    u.sort();
    u.dedup();
    let mut p: Vec<u128> = vec![1; 3 * n * n + 4];
    for (c, &x) in v.iter().enumerate() {
        let (a, b, d) = (c / n / n, c / n % n, c % n);
        for l in [a * n + b, n * n + a * n + d, 2 * n * n + b * n + d] {
            p[l] = p[l].checked_mul(x as u128)?
        }
        for (i, on) in diagonals(n, c).iter().enumerate() {
            if *on {
                p[3 * n * n + i] = p[3 * n * n + i].checked_mul(x as u128)?
            }
        }
    }
    (u.len() == v.len() && p.iter().all(|x| *x == p[0])).then_some(p[0])
}

fn main() {
    let a: Vec<String> = std::env::args().collect();
    let opt = |k: &str, d: &str| a.iter().position(|x| x == k).and_then(|i| a.get(i + 1)).cloned().unwrap_or(d.to_string());
    let n: usize = opt("--n", "4").parse().unwrap();
    let most: usize = opt("--max-number", "320").parse().unwrap();
    let secs: f64 = opt("--time", "60").parse().unwrap();
    let threads: u64 = opt("--threads", "4").parse().unwrap();
    let steps: u64 = opt("--steps", "150").parse::<u64>().unwrap() * 1_000_000;
    let seed: u64 = opt("--rng", "1").parse().unwrap();
    let targets: Vec<Vec<i32>> =
        opt("--exponents", "8,3,2,1,1/7,4,2,1,1/6,4,2,1,1/7,3,2,1,1").split('/').map(|l| l.split(',').map(|x| x.parse().unwrap()).collect()).collect();
    assert!(n >= 3 && most < CAP && targets.iter().all(|e| e.len() <= PS.len()));
    let (mv, t0) = (moves(n), Instant::now());
    std::thread::scope(|sc| {
        for h in 0..threads {
            let (mv, targets) = (&mv, &targets);
            sc.spawn(move || {
                let mut g = R((seed * 1000 + h + 1).wrapping_mul(0x9E3779B97F4A7C15) | 1);
                for _ in 0..9 {
                    g.n();
                }
                let start = spreads(n, &mut g);
                while t0.elapsed().as_secs_f64() < secs {
                    let e = &targets[g.b(targets.len())];
                    let (best, cube) = walk(n, most, e, steps, mv, &start, &mut g);
                    if let Some(v) = cube {
                        let p = recount(n, &v).expect("recount failed");
                        let top = v.iter().max().unwrap();
                        let text: String = (0..v.len())
                            .map(|i| v[i].to_string() + if i % n < n - 1 { " " } else if i % (n * n) == n * n - 1 { "\n\n" } else { "\n" })
                            .collect();
                        std::fs::create_dir_all("results/multiplicative-cubes").unwrap();
                        std::fs::write(format!("results/multiplicative-cubes/n{n}-max{top}-{p}.txt"), text.trim_end().to_string() + "\n").unwrap();
                        println!("found: largest number {top}, product {p}, after {:.0} s", t0.elapsed().as_secs_f64())
                    } else {
                        println!("{e:?} closest {best:.2}")
                    }
                }
            });
        }
    })
}

fn walk(n: usize, most: usize, e: &[i32], steps: u64, mv: &[Move], start: &[Vec<usize>], g: &mut R) -> (f64, Option<Vec<usize>>) {
    let nn = n * n * n;
    let used: Vec<usize> = (0..e.len()).filter(|&q| e[q] > 0).collect();
    let lg = PS.map(|p| (p as f64).ln());
    let (limit, cap) = ((most as f64 + 0.5).ln(), (CAP as f64 - 1.0).ln());
    let mut ex = vec![vec![0i32; nn]; PS.len()];
    for &q in &used {
        for _ in 0..e[q] {
            for &i in &start[g.b(start.len())] {
                ex[q][i] += 1
            }
        }
    }
    let number = |x: f64| if x < cap { x.exp().round() as usize } else { 0 };
    let mut l: Vec<f64> = (0..nn).map(|i| used.iter().map(|&q| lg[q] * ex[q][i] as f64).sum()).collect();
    let mut v: Vec<usize> = l.iter().map(|&x| number(x)).collect();
    let mut count = vec![0i32; CAP];
    for &x in v.iter().filter(|x| **x > 0) {
        count[x] += 1
    }
    let over = |x: f64| if x > limit { (x - limit) * 3.0 + 0.35 } else { 0.0 };
    let mut cost = l.iter().map(|x| over(*x)).sum::<f64>() + count.iter().map(|c| (c - 1).max(0) as f64).sum::<f64>();
    let (mut best, mut t) = (cost, 0.9);
    let (mut nl, mut nv) = ([0f64; 16], [0usize; 16]);
    for it in 0..steps {
        if it & 1023 == 0 {
            t = 0.9 * (0.1f64 / 0.9).powf(it as f64 / steps as f64)
        }
        let (q, w, s) = (used[g.b(used.len())], &mv[g.b(mv.len())], if g.b(2) == 0 { 1 } else { -1 });
        if w.iter().any(|&(c, d)| ex[q][c] + s * d < 0) {
            continue;
        }
        let mut dl = 0.0;
        for (j, &(c, d)) in w.iter().enumerate() {
            nl[j] = l[c] + lg[q] * (s * d) as f64;
            nv[j] = number(nl[j]);
            dl += over(nl[j]) - over(l[c])
        }
        if dl > 12.0 * t {
            continue;
        }
        for &(c, _) in w {
            if v[c] > 0 {
                count[v[c]] -= 1;
                dl -= (count[v[c]] > 0) as i32 as f64
            }
        }
        for &x in nv[..w.len()].iter().filter(|x| **x > 0) {
            dl += (count[x] > 0) as i32 as f64;
            count[x] += 1
        }
        if dl > 0.0 && g.f() >= (-dl / t).exp() {
            for &x in nv[..w.len()].iter().filter(|x| **x > 0) {
                count[x] -= 1
            }
            for &(c, _) in w {
                if v[c] > 0 {
                    count[v[c]] += 1
                }
            }
            continue;
        }
        for (j, &(c, d)) in w.iter().enumerate() {
            l[c] = nl[j];
            v[c] = nv[j];
            ex[q][c] += s * d
        }
        cost += dl;
        best = best.min(cost);
        if cost < 1e-6 {
            return (0.0, Some(v));
        }
    }
    (best, None)
}

#[cfg(test)]
mod tests {
    use super::*;
    #[test]
    fn moves_and_starts_keep_every_line() {
        for n in [4, 5] {
            for m in moves(n) {
                let mut t = vec![0i32; 3 * n * n + 4];
                for (c, d) in m {
                    let (a, b, z) = (c / n / n, c / n % n, c % n);
                    t[a * n + b] += d;
                    t[n * n + a * n + z] += d;
                    t[2 * n * n + b * n + z] += d;
                    for (i, on) in diagonals(n, c).iter().enumerate() {
                        t[3 * n * n + i] += d * *on as i32
                    }
                }
                assert!(t.iter().all(|x| *x == 0))
            }
            for s in spreads(n, &mut R(99)) {
                let mut v = vec![1usize; n * n * n];
                s.iter().for_each(|&c| v[c] = 2);
                let mut p = vec![0; 3 * n * n + 4];
                for &c in &s {
                    let (a, b, z) = (c / n / n, c / n % n, c % n);
                    p[a * n + b] += 1;
                    p[n * n + a * n + z] += 1;
                    p[2 * n * n + b * n + z] += 1;
                    for (i, on) in diagonals(n, c).iter().enumerate() {
                        p[3 * n * n + i] += *on as i32
                    }
                }
                assert!(p.iter().all(|x| *x == 1))
            }
        }
    }
}
