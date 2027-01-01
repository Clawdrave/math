//! Small multiplicative magic squares: n x n different whole numbers, every row, column and diagonal with product P.
//!
//!     cargo run --release --bin multmagic -- --n 10 --exponents 12,4,3,1,1,1,1,1,1,1,1 [--max-number 190] [--time 60] [--rng 1]
//!
//! P is given by its prime exponents (2, 3, 5, 7, ...). Simulated annealing on how far each line's exponents are from P's.
//! A move swaps two cells or replaces one by an unused divisor of P. Writes to results/multiplicative-magic/ after a recount.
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
        (self.n() >> 11) as f64 / (1u64 << 53) as f64
    }
}
const K: usize = 16;
const PS: [u64; K] = [2, 3, 5, 7, 11, 13, 17, 19, 23, 29, 31, 37, 41, 43, 47, 53];
type E = [i32; K];
/// Exact product in decimal. From size 18 on it no longer fits in 128 bits.
fn product(xs: impl Iterator<Item = u64>) -> String {
    const B: u128 = 1_000_000_000_000_000_000;
    let mut a = vec![1u128];
    for x in xs {
        let mut carry = 0;
        for d in a.iter_mut() {
            let t = *d * x as u128 + carry;
            *d = t % B;
            carry = t / B
        }
        if carry > 0 {
            a.push(carry)
        }
    }
    let top = a.pop().unwrap().to_string();
    a.iter().rev().fold(top, |s, d| s + &format!("{d:018}"))
}
fn main() {
    let a: Vec<String> = std::env::args().collect();
    let opt = |k: &str, d: &str| {
        a.iter()
            .position(|x| x == k)
            .and_then(|i| a.get(i + 1))
            .cloned()
            .unwrap_or(d.to_string())
    };
    let n: usize = opt("--n", "10").parse().unwrap();
    let secs: f64 = opt("--time", "60").parse().unwrap();
    let rng = opt("--rng", "1");
    let mut g = R(rng.parse::<u64>().unwrap().wrapping_mul(0x9E3779B97F4A7C15) | 1);
    for _ in 0..9 {
        g.n();
    }
    let cold: f64 = opt("--cold", "0.25").parse().unwrap();
    let hot: f64 = opt("--hot", "1.4").parse().unwrap();
    let ex: Vec<i32> = opt("--exponents", "")
        .split(',')
        .map(|x| x.parse().expect("--exponents 12,4,3,..."))
        .collect();
    let k = ex.len();
    assert!(k <= K);
    let mut e = [0i32; K];
    e[..k].copy_from_slice(&ex);
    let target = product((0..k).flat_map(|i| std::iter::repeat_n(PS[i], e[i] as usize)));

    let w: Vec<f64> = (0..k)
        .map(|i| (PS[i] as f64).ln() / 2f64.ln())
        .map(|x| x.sqrt())
        .collect();
    let most: u64 = opt("--max-number", "0").parse().unwrap();
    let mut d: Vec<(u64, E)> = vec![(1, [0; K])];
    for i in 0..k {
        let mut nd = vec![];
        for &(v, x) in &d {
            let mut q = v;
            for c in 0..=e[i] {
                let mut y = x;
                y[i] = c;
                if most > 0 && q > most {
                    break;
                }
                nd.push((q, y));
                q = q.saturating_mul(PS[i])
            }
        }
        d = nd
    }
    d.sort();
    if most > 0 {
        d.retain(|x| x.0 <= most)
    }
    let cap = if most > 0 {
        d.len()
    } else {
        (n * n * 5).min(d.len())
    };
    assert!(cap > n * n, "too few divisors");
    d.truncate(cap);
    let mut lines: Vec<Vec<usize>> = vec![vec![]; n * n];
    for r in 0..n {
        for c in 0..n {
            let i = r * n + c;
            lines[i].push(r);
            lines[i].push(n + c);
            if r == c {
                lines[i].push(2 * n)
            }
            if r + c == n - 1 {
                lines[i].push(2 * n + 1)
            }
        }
    }
    let mut run = 0;
    let t0 = Instant::now();
    let mut gb = 1e9;
    while t0.elapsed().as_secs_f64() < secs {
        run += 1;
        let mut cell: Vec<usize> = (0..n * n).collect();
        for i in (1..n * n).rev() {
            cell.swap(i, g.b(i + 1))
        }
        let mut used = vec![false; cap];
        for &c in &cell {
            used[c] = true
        }
        let mut s = vec![[0i32; K]; 2 * n + 2];
        for i in 0..n * n {
            for &l in &lines[i] {
                for j in 0..k {
                    s[l][j] += d[cell[i]].1[j]
                }
            }
        }
        let pc = |x: i32, j: usize| ((x - e[j]).abs() as f64) * w[j];
        let mut cost: f64 = s
            .iter()
            .map(|q| (0..k).map(|j| pc(q[j], j)).sum::<f64>())
            .sum();
        let st = Instant::now();
        let len = ((secs / 4.0)
            .max(60.0)
            .min(secs - t0.elapsed().as_secs_f64()))
        .max(1.0);
        let mut t = hot;
        let mut its = 0u64;
        let mut best = cost;
        loop {
            its += 1;
            if its & 4095 == 0 {
                let x = st.elapsed().as_secs_f64() / len;
                if x > 1.0 {
                    break;
                }
                t = hot * (cold / hot).powf((x / 0.9).min(1.0))
            }
            let i = g.b(n * n);
            let sw = g.b(2) == 0;
            let (j, ni, nj) = if sw {
                let j = g.b(n * n);
                if i == j {
                    continue;
                }
                (j, cell[j], cell[i])
            } else {
                let u = g.b(cap);
                if used[u] {
                    continue;
                }
                (usize::MAX, u, 0)
            };
            let mut dl = 0.0;
            let oi = cell[i];
            let di = &d[ni].1;
            let doi = &d[oi].1;
            for &l in &lines[i] {
                if sw && lines[j].contains(&l) {
                    continue;
                }
                for q in 0..k {
                    let z = di[q] - doi[q];
                    if z != 0 {
                        dl += pc(s[l][q] + z, q) - pc(s[l][q], q)
                    }
                }
            }
            if sw {
                let (dj, doj) = (&d[nj].1, &d[cell[j]].1);
                for &l in &lines[j] {
                    if lines[i].contains(&l) {
                        continue;
                    }
                    for q in 0..k {
                        let z = dj[q] - doj[q];
                        if z != 0 {
                            dl += pc(s[l][q] + z, q) - pc(s[l][q], q)
                        }
                    }
                }
            }
            if dl > 0.0 && g.f() >= (-dl / t).exp() {
                continue;
            }
            let (di, doi) = (d[ni].1, d[oi].1);
            for &l in &lines[i] {
                for q in 0..k {
                    s[l][q] += di[q] - doi[q]
                }
            }
            if sw {
                let (dj, doj) = (d[nj].1, d[cell[j]].1);
                for &l in &lines[j] {
                    for q in 0..k {
                        s[l][q] += dj[q] - doj[q]
                    }
                }
                cell[j] = nj
            } else {
                used[oi] = false;
                used[ni] = true
            }
            cell[i] = ni;
            cost += dl;
            if cost < best {
                best = cost
            }
            if cost < 1e-6 {
                let v: Vec<u64> = cell.iter().map(|&c| d[c].0).collect();
                let mut u = v.clone();
                u.sort();
                u.dedup();
                assert_eq!(u.len(), n * n);
                for q in 0..n {
                    assert_eq!(product((0..n).map(|c| v[q * n + c])), target);
                    assert_eq!(product((0..n).map(|c| v[c * n + q])), target)
                }
                assert_eq!(product((0..n).map(|q| v[q * n + q])), target);
                assert_eq!(product((0..n).map(|q| v[q * n + n - 1 - q])), target);
                let out: String = (0..n)
                    .map(|q| {
                        (0..n)
                            .map(|c| v[q * n + c].to_string())
                            .collect::<Vec<_>>()
                            .join(" ")
                            + "\n"
                    })
                    .collect();
                std::fs::create_dir_all("results/multiplicative-magic").unwrap();
                std::fs::write(
                    format!("results/multiplicative-magic/n{n}-{target}.txt"),
                    &out,
                )
                .unwrap();
                println!(
                    "found product {target} on run {run} after {:.0} s\n{out}",
                    t0.elapsed().as_secs_f64()
                );
                return;
            }
        }
        gb = f64::min(gb, best);
        println!(
            "seed {} run {run} best {best:.2} end {cost:.2} its {its}",
            rng
        )
    }
    println!("END best {gb:.2}")
}
