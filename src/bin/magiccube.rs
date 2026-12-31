//! Multiplicative magic cubes: n x n x n different whole numbers, every row, column, pillar and space diagonal with
//! the same product, and no number above --max-number.
//!
//!     cargo run --release --bin magiccube -- --n 10 --max-number 100000 --spread 11,13,17,19,23,29,31,37/7,49 \
//!         --exponents 30,18,10 [--time 60] [--rng 1] [--hot 0.75] [--cold 0.26]
//!
//! 1. Each group in --spread is placed on a Latin cube, so every line holds each of its numbers exactly once.
//! 2. What is left of each cell is a number made of 2, 3, 5, ... Every line needs the exponents given in --exponents.
//!    Simulated annealing swaps cells of the same class, or replaces one, mostly by a number that is nearly the same.
//! Writes to results/multiplicative-cubes/ after a recount of the finished cube.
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
const K: usize = 8;
const PS: [u64; K] = [2, 3, 5, 7, 11, 13, 17, 19];
type E = [i16; K];

/// Lines through each cell: 3 along the axes, then up to 4 space diagonals.
fn lines_of(n: usize) -> Vec<Vec<usize>> {
    let (m, t) = (n - 1, 3 * n * n);
    let mut lines = vec![vec![]; n * n * n];
    for x in 0..n {
        for y in 0..n {
            for z in 0..n {
                let l = &mut lines[(x * n + y) * n + z];
                l.extend([x * n + y, n * n + x * n + z, 2 * n * n + y * n + z]);
                for (i, on) in [x == y && y == z, x == y && z == m - x, x == z && y == m - x, y == z && x == m - y]
                    .into_iter()
                    .enumerate()
                {
                    if on {
                        l.push(t + i)
                    }
                }
            }
        }
    }
    lines
}

/// A Latin cube x + b(y) + c(z) mod n whose 4 space diagonals also hold every label once.
fn latin(n: usize, g: &mut R) -> Vec<usize> {
    let m = n - 1;
    let mut b: Vec<usize> = (0..n).collect();
    let mut c = b.clone();
    let bad = |b: &[usize], c: &[usize]| -> u32 {
        (0..4)
            .map(|q| {
                let seen = (0..n).fold(0u64, |u, i| {
                    let v = match q {
                        0 => i + b[i] + c[i],
                        1 => i + b[i] + c[m - i],
                        2 => i + b[m - i] + c[i],
                        _ => m - i + b[i] + c[i],
                    };
                    u | 1 << (v % n)
                });
                n as u32 - seen.count_ones()
            })
            .sum()
    };
    let mut wrong = u32::MAX;
    let mut tries = 0u64;
    while wrong > 0 {
        if tries % 200_000 == 0 {
            for i in (1..n).rev() {
                b.swap(i, g.b(i + 1));
                c.swap(i, g.b(i + 1))
            }
            wrong = bad(&b, &c)
        }
        tries += 1;
        let (i, j) = (g.b(n), g.b(n));
        let first = g.b(2) == 0;
        if first { b.swap(i, j) } else { c.swap(i, j) }
        let now = bad(&b, &c);
        if now <= wrong || g.f() < 0.3f64.powi((now - wrong) as i32 * 3) {
            wrong = now
        } else if first {
            b.swap(i, j)
        } else {
            c.swap(i, j)
        }
    }
    (0..n * n * n).map(|i| (i / n / n + b[i / n % n] + c[i % n]) % n).collect()
}

fn change(s: &E, df: &E, w: &[i32; K]) -> i32 {
    (0..K).map(|q| ((s[q] + df[q]).abs() - s[q].abs()) as i32 * w[q]).sum()
}

fn main() {
    let a: Vec<String> = std::env::args().collect();
    let opt = |k: &str, d: &str| {
        a.iter().position(|x| x == k).and_then(|i| a.get(i + 1)).cloned().unwrap_or(d.to_string())
    };
    let n: usize = opt("--n", "6").parse().unwrap();
    let secs: f64 = opt("--time", "60").parse().unwrap();
    let hot: f64 = opt("--hot", "0.75").parse().unwrap();
    let cold: f64 = opt("--cold", "0.26").parse().unwrap();
    let most: u64 = opt("--max-number", "5000").parse().unwrap();
    let mut g = R(opt("--rng", "1").parse::<u64>().unwrap().wrapping_mul(0x9E3779B97F4A7C15) | 1);
    for _ in 0..9 {
        g.n();
    }
    let exps: Vec<i16> =
        opt("--exponents", "").split(',').map(|x| x.parse().expect("--exponents 13,8,4")).collect();
    let k = exps.len();
    assert!(n >= 4 && n <= 32 && k <= K);
    let mut e = [0i16; K];
    e[..k].copy_from_slice(&exps);
    let nn = n * n * n;
    let lines = lines_of(n);

    // the spread numbers: mult[cell] is what the Latin cubes put there
    let mut mult = vec![1u64; nn];
    for group in opt("--spread", "").split('/').filter(|x| !x.is_empty()) {
        let mut label: Vec<u64> = group.split(',').map(|x| x.parse().unwrap()).collect();
        assert!(label.len() <= n, "a group has at most n numbers");
        label.resize(n, 1);
        for i in (1..n).rev() {
            label.swap(i, g.b(i + 1))
        }
        for (i, v) in latin(n, &mut g).into_iter().enumerate() {
            mult[i] *= label[v]
        }
    }
    let mut kinds = mult.clone();
    kinds.sort();
    kinds.dedup();
    let class: Vec<usize> = mult.iter().map(|x| kinds.binary_search(x).unwrap()).collect();

    // the remaining factors
    let mut d: Vec<(u64, E)> = vec![(1, [0; K])];
    for i in 0..k {
        let mut next = vec![];
        for &(v, x) in &d {
            let mut q = v;
            for c in 0..=e[i] {
                if q > most {
                    break;
                }
                let mut y = x;
                y[i] = c;
                next.push((q, y));
                q *= PS[i]
            }
        }
        d = next
    }
    let mut w = [0i32; K];
    for q in 0..k {
        w[q] = ((PS[q] as f64).log2().sqrt() * 256.0).round() as i32
    }

    // start at random: at[class][number] is the cell holding it, or nn + its place among the unused ones
    let mut cell = vec![0usize; nn];
    let mut member = vec![vec![]; kinds.len()];
    for i in 0..nn {
        member[class[i]].push(i)
    }
    let mut free = vec![vec![]; kinds.len()];
    let mut at = vec![vec![usize::MAX; d.len()]; kinds.len()];
    let mut near = vec![vec![vec![]; d.len()]; kinds.len()];
    for q in 0..kinds.len() {
        let mut v: Vec<usize> = (0..d.len()).filter(|&i| d[i].0 * kinds[q] <= most).collect();
        let need = member[q].len();
        if v.len() < need {
            println!("no room: only {} numbers for the {need} cells with factor {}", v.len(), kinds[q]);
            return;
        }
        for &x in &v {
            let far = |y: usize| (0..k).map(|j| (d[x].1[j] - d[y].1[j]).abs() as i32 * w[j]).sum::<i32>();
            let mut l: Vec<usize> = v.iter().copied().filter(|&y| y != x).collect();
            l.sort_by_key(|&y| far(y));
            l.truncate(16);
            near[q][x] = l
        }
        for i in (1..v.len()).rev() {
            v.swap(i, g.b(i + 1))
        }
        free[q] = v.split_off(need);
        for (&i, &x) in member[q].iter().zip(&v) {
            cell[i] = x;
            at[q][x] = i
        }
        for (t, &x) in free[q].iter().enumerate() {
            at[q][x] = nn + t
        }
    }
    let mut s = vec![e.map(|x| -x); 3 * n * n + 4];
    for i in 0..nn {
        for &l in &lines[i] {
            for q in 0..K {
                s[l][q] += d[cell[i]].1[q]
            }
        }
    }
    let mut cost: i32 = s.iter().map(|x| (0..K).map(|q| x[q].abs() as i32 * w[q]).sum::<i32>()).sum();
    let mut best = cost;
    let t0 = Instant::now();
    let mut t = hot as f32 * 256.0;
    let mut its = 0u64;
    while cost > 0 {
        its += 1;
        if its & 4095 == 0 {
            let x = t0.elapsed().as_secs_f64() / secs;
            if x > 1.0 {
                println!("missed: closest {:.2}, {its} steps", best as f64 / 256.0);
                return;
            }
            t = (256.0 * hot * (cold / hot).powf((x / 0.92).min(1.0))) as f32
        }
        let i = g.b(nn);
        let q0 = class[i];
        let old = cell[i];
        let j = if g.b(5) > 0 && !near[q0][old].is_empty() {
            let l = &near[q0][old];
            at[q0][l[g.b(l.len())]]
        } else if !free[q0].is_empty() && g.b(4) == 0 {
            nn + g.b(free[q0].len())
        } else {
            member[q0][g.b(member[q0].len())]
        };
        if i == j {
            continue;
        }
        let new = if j < nn { cell[j] } else { free[q0][j - nn] };
        let mut df = [0i16; K];
        for q in 0..K {
            df[q] = d[new].1[q] - d[old].1[q]
        }
        let back = df.map(|x| -x);
        // a line through both cells of a swap does not change
        let mut dl = 0;
        for &l in &lines[i] {
            if j >= nn || !lines[j].contains(&l) {
                dl += change(&s[l], &df, &w)
            }
        }
        if j < nn {
            for &l in &lines[j] {
                if !lines[i].contains(&l) {
                    dl += change(&s[l], &back, &w)
                }
            }
        }
        if dl > 0 && g.f() as f32 >= (-(dl as f32) / t).exp() {
            continue;
        }
        for &l in &lines[i] {
            for q in 0..K {
                s[l][q] += df[q]
            }
        }
        if j < nn {
            for &l in &lines[j] {
                for q in 0..K {
                    s[l][q] += back[q]
                }
            }
            cell[j] = old
        } else {
            free[q0][j - nn] = old
        }
        cell[i] = new;
        at[q0][new] = i;
        at[q0][old] = j;
        cost += dl;
        best = best.min(cost)
    }

    // recount from the numbers themselves
    let v: Vec<u64> = (0..nn).map(|i| d[cell[i]].0 * mult[i]).collect();
    let mut u = v.clone();
    u.sort();
    u.dedup();
    assert_eq!(u.len(), nn);
    let mut p = vec![1u128; 3 * n * n + 4];
    for i in 0..nn {
        for &l in &lines[i] {
            p[l] = p[l].checked_mul(v[i] as u128).expect("product too large")
        }
    }
    assert!(p.iter().all(|&x| x == p[0]));
    let top = u[nn - 1];
    let mut out = String::new();
    for (i, row) in v.chunks(n).enumerate() {
        if i > 0 && i % n == 0 {
            out.push('\n')
        }
        out += &(row.iter().map(|x| x.to_string()).collect::<Vec<_>>().join(" ") + "\n")
    }
    std::fs::create_dir_all("results/multiplicative-cubes").unwrap();
    std::fs::write(format!("results/multiplicative-cubes/n{n}-max{top}-{}.txt", p[0]), out).unwrap();
    println!("found: largest number {top}, product {}, after {:.0} s", p[0], t0.elapsed().as_secs_f64())
}

#[cfg(test)]
mod tests {
    use super::*;

    #[test]
    fn latin_cubes_hold_every_label_once_per_line() {
        for n in 4..=12 {
            let v = latin(n, &mut R(12345 + n as u64));
            let mut seen = vec![0u64; 3 * n * n + 4];
            for (i, l) in lines_of(n).iter().enumerate() {
                for &x in l {
                    seen[x] |= 1 << v[i]
                }
            }
            assert!(seen.iter().all(|&x| x == (1 << n) - 1), "n = {n}");
        }
    }
}
