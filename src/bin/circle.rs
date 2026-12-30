//! No four on a circle: place as many points as possible on an n x n grid
//! with no four of them on a common circle or a common line.
//!
//! Every circle through two grid points 0 and d belongs to the pencil
//! |p|^2 - p.d = lambda (d x p), and the line through them is lambda =
//! infinity. So for each displacement d the cells around it split into
//! classes by one exact fraction. That table is built once; afterwards,
//! adding a point walks the class of every (new, old, old) triple.
//!
//! `cost[c]` is the number of chosen triples whose circle or line passes
//! through c (c itself not in the triple). It gives the exact number of bad
//! quadruples that any swap creates or removes.

use hunt::{default_threads, gcd, run_threads, to_rle, unix_seconds, write_result, Args, Control, Rng};
use std::collections::HashMap;
use std::sync::atomic::{AtomicUsize, Ordering};
use std::sync::Arc;

const USAGE: &str = "circle --n N [--k TARGET] [--from K] [--sym none|rot2] [--time SECONDS]
       [--threads T] [--rng SEED] [--tenure MOVES] [--temp T] [--out DIR]

Climbs one size at a time. Without --k it runs until the time is up and
writes the largest set found (if it has at least --from points).";

/// For each displacement, which circle (or line) every nearby cell is on.
struct Pencils {
    n: i32,
    side: usize,
    id: Vec<u16>,
    /// per (displacement, class): start of its cells in `cells`
    start: Vec<u32>,
    start_of: Vec<u32>,
    cells: Vec<(i8, i8)>,
}

impl Pencils {
    fn build(n: usize) -> Self {
        assert!((2..=64).contains(&n));
        let ni = n as i32;
        let side = 2 * n - 1;
        let mut p = Pencils { n: ni, side, id: vec![], start: vec![], start_of: vec![], cells: vec![] };
        for dy in 0..ni {
            for dx in -(ni - 1)..ni {
                p.start_of.push(p.start.len() as u32);
                if dy == 0 && dx <= 0 {
                    p.id.extend(std::iter::repeat(0).take(side * side));
                    continue;
                }
                let mut classes: HashMap<(i64, i64), u16> = HashMap::new();
                let mut members: Vec<Vec<(i8, i8)>> = vec![];
                for y in -(ni - 1)..ni {
                    for x in -(ni - 1)..ni {
                        if (x, y) == (0, 0) || (x, y) == (dx, dy) {
                            p.id.push(0);
                            continue;
                        }
                        let num = (x * x + y * y - x * dx - y * dy) as i64;
                        let den = (dx * y - dy * x) as i64;
                        let key = if den == 0 {
                            (1, 0)
                        } else {
                            let g = gcd(num, den).abs().max(1) * den.signum();
                            (num / g, den / g)
                        };
                        let next = members.len() as u16;
                        let class = *classes.entry(key).or_insert(next);
                        if class == next {
                            members.push(vec![]);
                        }
                        members[class as usize].push((x as i8, y as i8));
                        p.id.push(class);
                    }
                }
                for m in &members {
                    p.start.push(p.cells.len() as u32);
                    p.cells.extend_from_slice(m);
                }
                p.start.push(p.cells.len() as u32);
            }
        }
        p
    }

    /// Orders the pair and returns (base x, base y, displacement index).
    #[inline]
    fn pair(&self, a: (i32, i32), b: (i32, i32)) -> (i32, i32, usize) {
        let (mut dx, mut dy, mut base) = (b.0 - a.0, b.1 - a.1, a);
        if dy < 0 || (dy == 0 && dx < 0) {
            dx = -dx;
            dy = -dy;
            base = b;
        }
        (base.0, base.1, dy as usize * self.side + (dx + self.n - 1) as usize)
    }

    #[inline]
    fn class(&self, d: usize, rx: i32, ry: i32) -> usize {
        let cell = (ry + self.n - 1) as usize * self.side + (rx + self.n - 1) as usize;
        self.id[d * self.side * self.side + cell] as usize
    }
}

struct Board<'a> {
    pencils: &'a Pencils,
    n: usize,
    cost: Vec<i32>,
    chosen: Vec<bool>,
    pts: Vec<usize>,
    /// bad quadruples among the chosen points
    bad: i64,
    count: Vec<u32>,
    touched: Vec<usize>,
}

impl<'a> Board<'a> {
    fn new(pencils: &'a Pencils) -> Self {
        let n = pencils.n as usize;
        Board {
            pencils,
            n,
            cost: vec![0; n * n],
            chosen: vec![false; n * n],
            pts: vec![],
            bad: 0,
            count: vec![0; 4 * n * n],
            touched: vec![],
        }
    }

    #[inline]
    fn xy(&self, c: usize) -> (i32, i32) {
        ((c % self.n) as i32, (c / self.n) as i32)
    }

    fn mark(&mut self, p: usize, sign: i32) {
        let n = self.n as i32;
        let a = self.xy(p);
        for i in 0..self.pts.len() {
            let q = self.xy(self.pts[i]);
            let (bx, by, d) = self.pencils.pair(a, q);
            let starts = self.pencils.start_of[d] as usize;
            for j in i + 1..self.pts.len() {
                let r = self.pts[j];
                let (rx, ry) = self.xy(r);
                let class = self.pencils.class(d, rx - bx, ry - by);
                let from = self.pencils.start[starts + class] as usize;
                let to = self.pencils.start[starts + class + 1] as usize;
                for &(mx, my) in &self.pencils.cells[from..to] {
                    let (x, y) = (bx + mx as i32, by + my as i32);
                    if x >= 0 && y >= 0 && x < n && y < n {
                        self.cost[(y * n + x) as usize] += sign;
                    }
                }
                self.cost[r] -= sign; // r is part of the triple
            }
        }
    }

    fn add(&mut self, p: usize) {
        debug_assert!(!self.chosen[p]);
        self.bad += self.cost[p] as i64;
        self.mark(p, 1);
        self.chosen[p] = true;
        self.pts.push(p);
    }

    fn remove(&mut self, p: usize) {
        let i = self.pts.iter().position(|&q| q == p).expect("point not on the board");
        self.pts.swap_remove(i);
        self.chosen[p] = false;
        self.mark(p, -1);
        self.bad -= self.cost[p] as i64;
    }

    /// Bad quadruples that would contain both p and q (neither chosen).
    fn joint(&mut self, p: usize, q: usize) -> i64 {
        let (bx, by, d) = self.pencils.pair(self.xy(p), self.xy(q));
        let mut total = 0i64;
        for i in 0..self.pts.len() {
            let (x, y) = self.xy(self.pts[i]);
            let class = self.pencils.class(d, x - bx, y - by);
            total += self.count[class] as i64;
            self.count[class] += 1;
            self.touched.push(class);
        }
        for c in self.touched.drain(..) {
            self.count[c] = 0;
        }
        total
    }
}

/// Brute-force count by determinants. Shares nothing with the table.
fn count_bad(n: usize, pts: &[usize]) -> u64 {
    let rows: Vec<[i64; 3]> = pts
        .iter()
        .map(|&c| {
            let (x, y) = ((c % n) as i64, (c / n) as i64);
            [x, y, x * x + y * y]
        })
        .collect();
    let mut bad = 0;
    for a in 0..rows.len() {
        let rel = |i: usize| [0, 1, 2].map(|k| rows[i][k] - rows[a][k]);
        for b in a + 1..rows.len() {
            let u = rel(b);
            for c in b + 1..rows.len() {
                let v = rel(c);
                let m = [u[1] * v[2] - u[2] * v[1], u[2] * v[0] - u[0] * v[2], u[0] * v[1] - u[1] * v[0]];
                for d in c + 1..rows.len() {
                    let w = rel(d);
                    bad += (m[0] * w[0] + m[1] * w[1] + m[2] * w[2] == 0) as u64;
                }
            }
        }
    }
    bad
}

struct Setup {
    n: usize,
    rot2: bool,
    target: usize,
    from: usize,
    tenure: u64,
    temperature: f64,
}

/// Climbs in size, reporting each clean set to `report`. Returns moves made.
fn search(s: &Setup, pencils: &Pencils, rng: &mut Rng, ctl: &Control, report: &dyn Fn(&[usize])) -> u64 {
    let cells = s.n * s.n;
    // With rot2 an orbit is named by its smaller cell; the centre is left out.
    let reps: Vec<usize> = if s.rot2 { (0..cells / 2).collect() } else { (0..cells).collect() };
    let step = if s.rot2 { 2 } else { 1 };
    let twin = |c: usize| cells - 1 - c;
    let mut b = Board::new(pencils);
    let mut tabu = vec![0u64; cells];
    let mut moves = 0u64;
    let mut pool: Vec<usize> = vec![];

    let put = |b: &mut Board, c: usize| {
        b.add(c);
        if s.rot2 {
            b.add(twin(c));
        }
    };
    let take = |b: &mut Board, c: usize| {
        if s.rot2 {
            b.remove(twin(c));
        }
        b.remove(c);
    };
    // Cheapest free orbit and the bad quadruples it would add.
    let mut pick = |b: &mut Board, rng: &mut Rng, tabu: &[u64], now: u64, skip: usize| -> (usize, i64) {
        let mut low = i32::MAX;
        pool.clear();
        for &c in &reps {
            if b.chosen[c] || c == skip || (tabu[c] > now && b.cost[c] > 0) {
                continue;
            }
            if s.rot2 {
                // near-cheapest cells only; the joint term decides below
                if b.cost[c] < low {
                    low = b.cost[c];
                    pool.retain(|&o| b.cost[o] <= low + 1);
                }
                if b.cost[c] <= low + 1 {
                    pool.push(c);
                }
            } else if b.cost[c] < low {
                low = b.cost[c];
                pool.clear();
                pool.push(c);
            } else if b.cost[c] == low {
                pool.push(c);
            }
        }
        if !s.rot2 {
            return (pool[rng.below(pool.len())], low as i64);
        }
        let mut best = (usize::MAX, i64::MAX);
        for i in 0..pool.len().min(24) {
            let j = i + rng.below(pool.len() - i);
            pool.swap(i, j);
            let c = pool[i];
            let add = 2 * b.cost[c] as i64 + b.joint(c, twin(c));
            if add < best.1 {
                best = (c, add);
            }
        }
        best
    };

    let mut clean: Vec<usize> = vec![];
    let mut stall = 0u64;
    let mut best_here = i64::MAX;
    while !ctl.done() {
        if b.bad == 0 {
            clean = b.pts.clone();
            if clean.len() >= s.from {
                report(&clean);
            }
            if clean.len() >= s.target {
                break;
            }
            let (c, _) = pick(&mut b, rng, &tabu, moves, usize::MAX);
            put(&mut b, c);
            stall = 0;
            best_here = b.bad;
            continue;
        }
        moves += 1;
        let hot: Vec<usize> =
            b.pts.iter().step_by(step).copied().filter(|&p| b.cost[p] > 0 || (s.rot2 && b.cost[twin(p)] > 0)).collect();
        let out = hot[rng.below(hot.len())];
        let before = b.bad;
        take(&mut b, out);
        let (c, add) = pick(&mut b, rng, &tabu, moves, out);
        let uphill = b.bad + add - before;
        if uphill <= 0 || rng.chance((-(uphill as f64) / s.temperature).exp()) {
            put(&mut b, c);
            tabu[out] = moves + 1 + rng.below(s.tenure as usize) as u64;
        } else {
            put(&mut b, out);
        }
        // removals reorder the list; keep pairs adjacent for step_by
        if s.rot2 {
            b.pts.sort_unstable_by_key(|&p| (p.min(twin(p)), p));
        }
        if b.bad < best_here {
            best_here = b.bad;
            stall = 0;
        } else {
            stall += 1;
        }
        if stall > 40_000 {
            // Kick: throw out a third of the board and refill greedily.
            let size = b.pts.len();
            while b.pts.len() * 3 > size * 2 {
                let p = b.pts[rng.below(b.pts.len())];
                take(&mut b, if s.rot2 { p.min(twin(p)) } else { p });
            }
            while b.pts.len() < size {
                let (c, _) = pick(&mut b, rng, &tabu, moves, usize::MAX);
                put(&mut b, c);
            }
            if s.rot2 {
                b.pts.sort_unstable_by_key(|&p| (p.min(twin(p)), p));
            }
            stall = 0;
            best_here = b.bad;
        }
    }
    let _ = clean;
    moves
}

fn main() {
    let args = Args::parse(USAGE);
    let n: usize = args.req("n");
    if !(2..=64).contains(&n) {
        hunt::die(USAGE, "need 2 <= n <= 64");
    }
    let rot2 = match args.opt("sym").as_deref() {
        None | Some("none") => false,
        Some("rot2") => true,
        Some(other) => hunt::die(USAGE, &format!("unknown symmetry `{other}`")),
    };
    let setup = Setup {
        n,
        rot2,
        target: args.get("k", (5 * n - 3) / 2), // Thiele's upper bound
        from: args.get("from", 1),
        tenure: args.get::<u64>("tenure", 12).max(1),
        temperature: args.get("temp", 0.4),
    };
    let threads: usize = args.get("threads", default_threads());
    let base: u64 = args.get("rng", unix_seconds());
    let out_dir: String = args.get("out", "results/circle".to_string());
    let ctl = Control::new(args.get("time", 300.0));
    let pencils = Arc::new(Pencils::build(n));
    let target = setup.target;
    let from = setup.from;
    let largest = Arc::new(AtomicUsize::new(0));
    let (ctl2, largest2) = (ctl.clone(), Arc::clone(&largest));
    let results = run_threads(threads, base, move |_, seed| {
        let mine = std::cell::RefCell::new(Vec::<usize>::new());
        let moves = search(&setup, &pencils, &mut Rng::new(seed), &ctl2, &|pts| {
            if pts.len() > mine.borrow().len() {
                *mine.borrow_mut() = pts.to_vec();
                if largest2.fetch_max(pts.len(), Ordering::Relaxed) < pts.len() && pts.len() >= from {
                    eprintln!("  n={n} size {} at {:.1}s", pts.len(), ctl2.elapsed());
                }
                if pts.len() >= target {
                    ctl2.finish();
                }
            }
        });
        (mine.into_inner(), moves)
    });
    let moves: u64 = results.iter().map(|r| r.1).sum();
    let best = results.into_iter().map(|r| r.0).max_by_key(|p| p.len()).unwrap_or_default();
    println!("n = {n}: best {} points, {moves} moves, {:.0}s", best.len(), ctl.elapsed());
    if best.is_empty() {
        std::process::exit(1);
    }
    assert_eq!(count_bad(n, &best), 0, "table disagreed with the determinant recount");
    let sym = if rot2 { "rot2" } else { "none" };
    let name = format!("n{n}-k{}-{sym}-{}.rle", best.len(), unix_seconds());
    println!("wrote {}", write_result(&out_dir, &name, &to_rle(n, &best)).display());
}

#[cfg(test)]
mod tests {
    use super::*;

    #[test]
    fn incremental_count_matches_determinants() {
        for n in [7, 12] {
            let pencils = Pencils::build(n);
            let mut b = Board::new(&pencils);
            let mut rng = Rng::new(5);
            while b.pts.len() < 24 {
                let c = rng.below(n * n);
                if !b.chosen[c] {
                    b.add(c);
                }
            }
            assert_eq!(b.bad as u64, count_bad(n, &b.pts));
            for p in b.pts.clone().into_iter().step_by(3) {
                b.remove(p);
            }
            assert_eq!(b.bad as u64, count_bad(n, &b.pts));
            // the joint term makes pair insertion exact
            let free: Vec<usize> = (0..n * n).filter(|&c| !b.chosen[c]).collect();
            let (p, q) = (free[0], free[free.len() - 1]);
            let predicted = b.bad + (b.cost[p] + b.cost[q]) as i64 + b.joint(p, q);
            b.add(p);
            b.add(q);
            assert_eq!(b.bad, predicted);
        }
    }

    #[test]
    fn reaches_known_small_values() {
        for (n, k, rot2) in [(4, 7, false), (7, 14, false), (6, 10, true)] {
            let pencils = Pencils::build(n);
            let s = Setup { n, rot2, target: k, from: 1, tenure: 8, temperature: 0.4 };
            let got = std::cell::RefCell::new(vec![]);
            search(&s, &pencils, &mut Rng::new(2), &Control::new(20.0), &|p| *got.borrow_mut() = p.to_vec());
            let got = got.into_inner();
            assert_eq!(got.len(), k, "n = {n}");
            assert_eq!(count_bad(n, &got), 0);
        }
    }
}
