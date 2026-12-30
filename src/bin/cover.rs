//! Geometric dominating sets: as few points as possible on an n x n grid so
//! that every cell is on a line through two of them. With --complete, no
//! three chosen points may be collinear either (a "complete" set: no point
//! can be added to it without making three in line).
//!
//! `lines[c]` counts chosen pairs, c not in the pair, whose line passes
//! through c. The energy is the number of unchosen cells with lines = 0,
//! plus, with --complete, a penalty per chosen cell with lines > 0. Moves
//! swap whole symmetry orbits under simulated annealing.

use hunt::{default_threads, gcd, run_threads, to_rle, unix_seconds, write_result, Args, Control, Rng};
use std::sync::atomic::{AtomicUsize, Ordering};
use std::sync::Arc;

const USAGE: &str = "cover --n N --k START [--complete] [--sym d4|rot4|diag|axis|rot2|none]
       [--stop K] [--time SECONDS] [--threads T] [--rng SEED] [--hot T] [--cold T]
       [--sweep MOVES] [--out DIR]

Looks for a set of START points, then keeps shrinking until the time is up
or --stop points are reached. Writes the smallest set found.";

type Map = fn(usize, usize, usize) -> (usize, usize);

fn group(name: &str) -> Vec<Map> {
    let id: Map = |x, y, _| (x, y);
    let r1: Map = |x, y, m| (m - y, x);
    let r2: Map = |x, y, m| (m - x, m - y);
    let r3: Map = |x, y, m| (y, m - x);
    let fx: Map = |x, y, m| (m - x, y);
    let fy: Map = |x, y, m| (x, m - y);
    let d1: Map = |x, y, _| (y, x);
    let d2: Map = |x, y, m| (m - y, m - x);
    match name {
        "d4" => vec![id, r1, r2, r3, fx, fy, d1, d2],
        "rot4" => vec![id, r1, r2, r3],
        "diag" => vec![id, r2, d1, d2],
        "axis" => vec![id, r2, fx, fy],
        "rot2" => vec![id, r2],
        "none" => vec![id],
        other => hunt::die(USAGE, &format!("unknown symmetry `{other}`")),
    }
}

fn orbits(n: usize, sym: &str) -> Vec<Vec<usize>> {
    let maps = group(sym);
    let mut out = vec![];
    for c in 0..n * n {
        let mut o: Vec<usize> = maps
            .iter()
            .map(|f| {
                let (x, y) = f(c % n, c / n, n - 1);
                y * n + x
            })
            .collect();
        o.sort_unstable();
        o.dedup();
        if o[0] == c {
            out.push(o);
        }
    }
    out
}

/// The orbits plus a cell -> orbit lookup.
struct Cells {
    n: usize,
    orbits: Vec<Vec<usize>>,
    of: Vec<u32>,
}

impl Cells {
    fn new(n: usize, sym: &str) -> Self {
        let orbits = orbits(n, sym);
        let mut of = vec![0; n * n];
        for (i, o) in orbits.iter().enumerate() {
            o.iter().for_each(|&c| of[c] = i as u32);
        }
        Cells { n, orbits, of }
    }
}

/// The board is always symmetric, so everything is counted per orbit and
/// lines are drawn from one point of the moving orbit only. Each is weighted
/// by the orbit's size, which makes the total independent of insertion order.
struct Board<'a> {
    cells: &'a Cells,
    n: i32,
    penalty: i64,
    lines: Vec<i32>,
    chosen: Vec<bool>,
    pts: Vec<usize>,
    energy: i64,
    /// primitive step for |dx|, |dy|
    step: Vec<(i32, i32)>,
}

impl<'a> Board<'a> {
    fn new(cells: &'a Cells, penalty: i64) -> Self {
        let n = cells.n;
        let mut step = vec![(0, 0); n * n];
        for dy in 0..n {
            for dx in 0..n {
                if dx + dy > 0 {
                    let g = gcd(dx as i64, dy as i64) as i32;
                    step[dy * n + dx] = (dx as i32 / g, dy as i32 / g);
                }
            }
        }
        Board {
            cells,
            n: n as i32,
            penalty,
            lines: vec![0; cells.orbits.len()],
            chosen: vec![false; cells.orbits.len()],
            pts: vec![],
            energy: (n * n) as i64,
            step,
        }
    }

    #[inline]
    fn local(&self, o: usize) -> i64 {
        let each = match (self.chosen[o], self.lines[o] == 0) {
            (false, true) => 1,
            (true, false) => self.penalty,
            _ => 0,
        };
        each * self.cells.orbits[o].len() as i64
    }

    /// Draws (or erases) every line from orbit `o` to the points in `pts`,
    /// which must include `o` itself.
    fn walk(&mut self, o: usize, sign: i32) {
        let n = self.n;
        let cells = self.cells;
        let p = cells.orbits[o][0];
        let weight = sign * cells.orbits[o].len() as i32;
        let (px, py) = (p as i32 % n, p as i32 / n);
        for i in 0..self.pts.len() {
            let q = self.pts[i];
            if q == p {
                continue;
            }
            let (dx, dy) = (q as i32 % n - px, q as i32 / n - py);
            let (ax, ay) = self.step[(dy.abs() * n + dx.abs()) as usize];
            let (sx, sy) = (ax * dx.signum(), ay * dy.signum());
            for (sx, sy) in [(sx, sy), (-sx, -sy)] {
                let (mut x, mut y) = (px + sx, py + sy);
                while x >= 0 && y >= 0 && x < n && y < n {
                    let c = (y * n + x) as usize;
                    if c != q {
                        let t = cells.of[c] as usize;
                        let old = self.lines[t];
                        let new = old + weight;
                        if (old == 0) != (new == 0) {
                            self.energy -= self.local(t);
                            self.lines[t] = new;
                            self.energy += self.local(t);
                        } else {
                            self.lines[t] = new;
                        }
                    }
                    x += sx;
                    y += sy;
                }
            }
        }
    }

    fn add(&mut self, o: usize) {
        self.energy -= self.local(o);
        self.chosen[o] = true;
        self.energy += self.local(o);
        self.pts.extend_from_slice(&self.cells.orbits[o]);
        self.walk(o, 1);
    }

    fn remove(&mut self, o: usize) {
        self.walk(o, -1);
        let first = self.cells.orbits[o][0];
        let len = self.cells.orbits[o].len();
        let i = self.pts.iter().rposition(|&q| q == first).expect("orbit not on the board");
        self.pts.drain(i..i + len);
        self.energy -= self.local(o);
        self.chosen[o] = false;
        self.energy += self.local(o);
    }
}

/// (uncovered cells, collinear triples), straight from the definition.
fn recount(n: usize, pts: &[usize]) -> (usize, usize) {
    let xy: Vec<(i64, i64)> = pts.iter().map(|&c| ((c % n) as i64, (c / n) as i64)).collect();
    let on = |a: (i64, i64), b: (i64, i64), c: (i64, i64)| (b.0 - a.0) * (c.1 - a.1) == (b.1 - a.1) * (c.0 - a.0);
    let pairs = || (0..xy.len()).flat_map(|i| (i + 1..xy.len()).map(move |j| (i, j)));
    let uncovered = (0..n * n)
        .filter(|c| !pts.contains(c))
        .filter(|c| !pairs().any(|(i, j)| on(xy[i], xy[j], ((c % n) as i64, (c / n) as i64))))
        .count();
    let triples = pairs().map(|(i, j)| (j + 1..xy.len()).filter(|&k| on(xy[i], xy[j], xy[k])).count()).sum();
    (uncovered, triples)
}

struct Setup {
    n: usize,
    k: usize,
    stop: usize,
    complete: bool,
    hot: f64,
    cold: f64,
    sweep: u64,
}

struct Outcome {
    best: Vec<usize>,
    moves: u64,
    closest: (usize, i64),
}

fn search(s: &Setup, cells: &Cells, rng: &mut Rng, ctl: &Control, goal: &AtomicUsize) -> Outcome {
    let mut out = Outcome { best: vec![], moves: 0, closest: (0, i64::MAX) };
    let mut sweep = s.sweep;
    let orbits = &cells.orbits;
    'restart: while !ctl.done() {
        let k = goal.load(Ordering::Relaxed);
        if k < s.stop.max(1) {
            break;
        }
        if out.closest.0 != k {
            out.closest = (k, i64::MAX);
        }
        let mut b = Board::new(cells, if s.complete { 3 } else { 0 });
        let mut held: Vec<usize> = vec![];
                let fill = |b: &mut Board, held: &mut Vec<usize>, rng: &mut Rng| {
            let mut tries = 0;
            while b.pts.len() < k && tries < 400 {
                tries += 1;
                let o = rng.below(orbits.len());
                if !b.chosen[o] && b.pts.len() + orbits[o].len() <= k {
                    held.push(o);
                    b.add(o);
                }
            }
        };
        fill(&mut b, &mut held, rng);
        let ratio = (s.cold / s.hot).ln();
        for m in 0..sweep {
            if m & 63 == 0 && (ctl.done() || goal.load(Ordering::Relaxed) != k) {
                continue 'restart;
            }
            out.moves += 1;
            let temp = s.hot * (ratio * m as f64 / sweep as f64).exp();
            let before = b.energy;
            let keep = held.clone();
            let mut gone = vec![];
            // Usually one orbit moves; sometimes two, so sizes can trade.
            for _ in 0..if rng.chance(0.15) { 2 } else { 1 } {
                if held.is_empty() {
                    break;
                }
                let o = held.swap_remove(rng.below(held.len()));
                b.remove(o);
                gone.push(o);
            }
            if gone.len() == 1 && rng.chance(0.5) {
                // a short hop keeps most of the lines useful
                let from = orbits[gone[0]][rng.below(orbits[gone[0]].len())];
                let (x, y) = ((from % s.n + rng.below(5)).wrapping_sub(2), (from / s.n + rng.below(5)).wrapping_sub(2));
                if x < s.n && y < s.n {
                    let c = y * s.n + x;
                    let o = cells.of[c] as usize;
                    if !b.chosen[o] && b.pts.len() + orbits[o].len() <= k {
                        held.push(o);
                        b.add(o);
                    }
                }
            }
            fill(&mut b, &mut held, rng);
            let up = b.energy - before;
            if up > 0 && !rng.chance((-(up as f64) / temp).exp()) {
                for &o in held.iter().filter(|o| !keep.contains(o)) {
                    b.remove(o);
                }
                for &o in &gone {
                    if !b.chosen[o] {
                        b.add(o);
                    }
                }
                held = keep;
                debug_assert_eq!(b.energy, before);
            }
            out.closest.1 = out.closest.1.min(b.energy);
            if b.energy == 0 {
                out.best = b.pts.clone();
                if goal.fetch_min(b.pts.len() - 1, Ordering::Relaxed) >= b.pts.len() {
                    eprintln!("  n={} {} points at {:.1}s", s.n, b.pts.len(), ctl.elapsed());
                }
                continue 'restart;
            }
        }
        sweep = sweep * 3 / 2;
    }
    out
}

fn main() {
    let args = Args::parse(USAGE);
    let n: usize = args.req("n");
    let k: usize = args.req("k");
    if !(3..=250).contains(&n) || k < 2 || k > n * n {
        hunt::die(USAGE, "need 3 <= n <= 250 and a sensible k");
    }
    let complete = args.flag("complete");
    let sym: String = args.get("sym", "d4".to_string());
    let setup = Setup {
        n,
        k,
        stop: args.get("stop", 1),
        complete,
        hot: args.get("hot", 6.0),
        cold: args.get("cold", 0.4),
        sweep: args.get("sweep", 60_000),
    };
    let threads: usize = args.get("threads", default_threads());
    let base: u64 = args.get("rng", unix_seconds());
    let kind = if complete { "complete" } else { "dominating" };
    let out_dir: String = args.get("out", format!("results/{kind}"));
    let ctl = Control::new(args.get("time", 300.0));
    let orbits = Arc::new(Cells::new(n, &sym));
    let goal = Arc::new(AtomicUsize::new(setup.k));
    let ctl2 = ctl.clone();
    let results = run_threads(threads, base, move |_, seed| search(&setup, &orbits, &mut Rng::new(seed), &ctl2, &goal));
    let moves: u64 = results.iter().map(|r| r.moves).sum();
    let tight = results.iter().map(|r| r.closest).min().unwrap_or((0, 0));
    let best = results.into_iter().map(|r| r.best).filter(|b| !b.is_empty()).min_by_key(|b| b.len());
    let Some(best) = best else {
        println!("n = {n} {kind} {sym}: nothing at {k} (closest energy {}), {moves} moves, {:.0}s", tight.1, ctl.elapsed());
        std::process::exit(1);
    };
    let (uncovered, triples) = recount(n, &best);
    assert_eq!(uncovered, 0, "table disagreed with the recount");
    assert!(!complete || triples == 0, "table disagreed with the recount");
    println!(
        "n = {n} {kind} {sym}: best {} points (then {} at energy {}), {moves} moves, {:.0}s",
        best.len(), tight.0, tight.1, ctl.elapsed()
    );
    let name = format!("n{n}-k{}-{sym}-{}.rle", best.len(), unix_seconds());
    println!("wrote {}", write_result(&out_dir, &name, &to_rle(n, &best)).display());
}

#[cfg(test)]
mod tests {
    use super::*;

    #[test]
    fn energy_matches_recount() {
        for (n, sym, size) in [(11, "none", 9), (12, "d4", 20), (13, "rot4", 17), (10, "diag", 14)] {
            let cells = Cells::new(n, sym);
            let mut b = Board::new(&cells, 0);
            let mut rng = Rng::new(4);
            let mut held = vec![];
            while b.pts.len() < size {
                let o = rng.below(cells.orbits.len());
                if !b.chosen[o] {
                    b.add(o);
                    held.push(o);
                }
            }
            assert_eq!(b.energy as usize, recount(n, &b.pts).0);
            for o in held.into_iter().step_by(2) {
                b.remove(o);
            }
            assert_eq!(b.energy as usize, recount(n, &b.pts).0);
        }
    }

    #[test]
    fn matches_proved_optimal_sizes() {
        // Aichholzer et al.: I_8 = 8; D_7 = 7.
        for (n, k, complete, sym) in [(8, 8, true, "axis"), (7, 7, false, "none")] {
            let s = Setup { n, k, stop: k, complete, hot: 6.0, cold: 0.4, sweep: 60_000 };
            let goal = AtomicUsize::new(k);
            let got = search(&s, &Cells::new(n, sym), &mut Rng::new(1), &Control::new(20.0), &goal).best;
            assert_eq!(got.len(), k, "n = {n}");
            let (uncovered, triples) = recount(n, &got);
            assert_eq!(uncovered, 0);
            assert!(!complete || triples == 0);
        }
    }
}
