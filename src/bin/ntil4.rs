//! Fast no-three-in-line search for boards that look the same after a quarter turn.
//!
//! Same local search as `ntil`, but everything is stored once per orbit of four points instead of once per cell:
//! turning a line gives another line, so only a quarter of them has to be walked. That makes over 20 times more moves.
//!
//! `key[o]` is the number of quarter-turn classes of collinear triples that orbit `o` would add, except those along
//! its own sides, which are counted when an orbit is considered.

use hunt::{default_threads, gcd, run_threads, to_rle, unix_seconds, write_result, Args, Control, Rng};
use std::collections::HashMap;

const USAGE: &str = "\
ntil4: fast search for quarter-turn no-three-in-line boards

USAGE:
  ntil4 --n <grid> --k <points, a multiple of 4> [options]

OPTIONS:
  --time <seconds>   give up after this long (default 600)
  --threads <t>      independent searches in parallel (default: cores - 1)
  --rng <u64>        random seed (default: clock)
  --temp <t>         how often uphill moves are taken (default 0.13)
  --out <dir>        where solutions go (default results/ntil)";

const CHOSEN: i32 = 1 << 24;
const CENTRE: u32 = u32::MAX;
type P = (i32, i32);

struct Board {
    n: usize,
    /// orbit of each cell; the centre of an odd grid is never used
    orbit: Vec<u32>,
    first: Vec<P>,
    gcds: Vec<u16>,
    /// orbits on the same pair of perpendicular lines through the centre
    spokes: Vec<Vec<u32>>,
    spoke_of: Vec<u32>,
    key: Vec<i32>,
    points: Vec<[P; 4]>,
    ids: Vec<u32>,
    place: Vec<u32>,
}

impl Board {
    fn new(n: usize) -> Self {
        let mut gcds = vec![0; n * n];
        for x in 0..n {
            for y in 0..n {
                gcds[x * n + y] = gcd(x as i64, y as i64) as u16
            }
        }
        let mut orbit = vec![CENTRE; n * n];
        let mut first = vec![];
        let mut spokes: Vec<Vec<u32>> = vec![];
        let mut spoke_of = vec![];
        let mut seen = HashMap::new();
        for y in 0..n {
            for x in 0..n {
                let (mut u, mut v) = (2 * x as i64 - (n as i64 - 1), 2 * y as i64 - (n as i64 - 1));
                if orbit[y * n + x] != CENTRE || (u == 0 && v == 0) {
                    continue;
                }
                let id = first.len() as u32;
                first.push((x as i32, y as i32));
                let (mut a, mut b) = (x, y);
                for _ in 0..4 {
                    orbit[b * n + a] = id;
                    (a, b) = (n - 1 - b, a)
                }
                let g = gcd(u, v);
                (u, v) = (u / g, v / g);
                while !(u > 0 && v >= 0) {
                    (u, v) = (-v, u)
                }
                let next = spokes.len();
                let s = *seen.entry((u, v)).or_insert(next);
                if s == next {
                    spokes.push(vec![])
                }
                spokes[s].push(id);
                spoke_of.push(s as u32)
            }
        }
        let size = first.len();
        Board {
            n, orbit, first, gcds, spokes, spoke_of,
            key: vec![0; size],
            points: vec![],
            ids: vec![],
            place: vec![0; size],
        }
    }

    fn cells(&self, o: usize) -> [P; 4] {
        let m = self.n as i32 - 1;
        let (x, y) = self.first[o];
        [(x, y), (m - y, x), (m - x, m - y), (y, m - x)]
    }

    #[inline(always)]
    fn step(&self, p: P, q: P) -> P {
        let (dx, dy) = (q.0 - p.0, q.1 - p.1);
        let g = self.gcds[dx.unsigned_abs() as usize * self.n + dy.unsigned_abs() as usize] as i32;
        if g == 1 { (dx, dy) } else { (dx / g, dy / g) }
    }

    /// Adds `s` for every cell on the line through p and q, except p and q.
    #[inline(always)]
    fn mark(&mut self, p: P, q: P, s: i32) {
        let (sx, sy) = self.step(p, q);
        let n = self.n as u32;
        for d in [1, -1] {
            let (mut x, mut y) = (p.0 + d * sx, p.1 + d * sy);
            while (x as u32) < n && (y as u32) < n {
                if (x, y) != q {
                    let o = self.orbit[y as usize * self.n + x as usize];
                    if o != CENTRE {
                        self.key[o as usize] += s
                    }
                }
                x += d * sx;
                y += d * sy
            }
        }
    }

    fn mark_all(&mut self, o: usize, s: i32) {
        let v = self.cells(o);
        for i in 0..self.points.len() {
            for q in self.points[i] {
                self.mark(v[0], q, s)
            }
        }
        self.mark(v[0], v[1], s);
        // Opposite points lie on a line through the centre. Another orbit there meets it twice.
        let spoke = self.spoke_of[o] as usize;
        for i in 0..self.spokes[spoke].len() {
            let t = self.spokes[spoke][i] as usize;
            if t != o {
                self.key[t] += 2 * s
            }
        }
    }

    /// Chosen points on one side of the square formed by the orbit.
    fn on_side(&self, o: usize) -> i32 {
        let v = self.cells(o);
        let (sx, sy) = self.step(v[0], v[1]);
        let n = self.n as u32;
        let mut count = 0;
        for d in [1, -1] {
            let (mut x, mut y) = (v[0].0 + d * sx, v[0].1 + d * sy);
            while (x as u32) < n && (y as u32) < n {
                let t = self.orbit[y as usize * self.n + x as usize];
                if t != CENTRE && t as usize != o && self.key[t as usize] >= CHOSEN {
                    count += 1
                }
                x += d * sx;
                y += d * sy
            }
        }
        count
    }

    fn add(&mut self, o: usize) -> i32 {
        let added = self.key[o] + self.on_side(o);
        self.mark_all(o, 1);
        self.place[o] = self.ids.len() as u32;
        self.points.push(self.cells(o));
        self.ids.push(o as u32);
        self.key[o] += CHOSEN;
        added
    }

    fn remove(&mut self, o: usize) -> i32 {
        let i = self.place[o] as usize;
        self.points.swap_remove(i);
        self.ids.swap_remove(i);
        if i < self.ids.len() {
            self.place[self.ids[i] as usize] = i as u32
        }
        self.key[o] -= CHOSEN;
        self.mark_all(o, -1);
        self.key[o] + self.on_side(o)
    }

    fn cell_ids(&self) -> Vec<usize> {
        self.points.iter().flatten().map(|p| p.1 as usize * self.n + p.0 as usize).collect()
    }
}

/// Collinear triples, counted from the points alone.
fn count_triples(n: usize, pts: &[usize]) -> u64 {
    let mut total = 0;
    for (i, &p) in pts.iter().enumerate() {
        let mut slopes = HashMap::new();
        for &q in &pts[i + 1..] {
            let (mut dx, mut dy) = ((q % n) as i64 - (p % n) as i64, (q / n) as i64 - (p / n) as i64);
            let g = gcd(dx, dy);
            (dx, dy) = (dx / g, dy / g);
            if dx < 0 || (dx == 0 && dy < 0) {
                (dx, dy) = (-dx, -dy)
            }
            *slopes.entry((dx, dy)).or_insert(0u64) += 1
        }
        total += slopes.values().map(|m| m * (m - 1) / 2).sum::<u64>()
    }
    total
}

/// Returns the board and how many quarter-turn classes of triples are left (0 = solved).
fn search(n: usize, k: usize, temp: f64, rng: &mut Rng, ctl: &Control) -> (Board, i32, i32) {
    let m = k / 4;
    let mut b = Board::new(n);
    let size = b.first.len();
    let mut left = 0;
    while b.ids.len() < m {
        let o = (0..size).min_by_key(|&o| (b.key[o], rng.next_u64())).unwrap();
        left += b.add(o)
    }
    let mut tabu = vec![0u64; size];
    let (mut best, mut moves, mut stale) = (left, 0u64, 0);
    let mut options: Vec<u32> = vec![];
    while left > 0 {
        moves += 1;
        if moves % 256 == 0 && ctl.done() {
            break;
        }
        // 1. take out an orbit, nearly always one that is in a triple
        let mut i = rng.below(m);
        if rng.below(32) > 0 {
            for _ in 0..m {
                if b.key[b.ids[i] as usize] > CHOSEN {
                    break;
                }
                i = (i + 1) % m
            }
        }
        let out = b.ids[i] as usize;
        let gain = b.remove(out);
        // 2. put in the best orbit that is no worse, or rarely a little worse
        let limit = gain + (-temp * rng.unit().max(1e-300).ln()) as i32;
        options.clear();
        for (c, part) in b.key.chunks(32).enumerate() {
            if part.iter().fold(false, |a, &x| a | (x <= limit)) {
                options.extend((0..part.len()).filter(|&j| part[j] <= limit).map(|j| (c * 32 + j) as u32))
            }
        }
        let mut pick = (i32::MAX, 0, out);
        for q in 0..options.len().min(48) {
            let j = q + rng.below(options.len() - q);
            options.swap(q, j);
            let o = options[q] as usize;
            if o == out {
                continue;
            }
            let d = b.key[o] + b.on_side(o);
            if d <= limit && (tabu[o] <= moves || left - gain + d < best) {
                pick = pick.min((d, rng.next_u64(), o))
            }
        }
        if pick.2 != out {
            tabu[out] = moves + 40 + rng.below(21) as u64
        }
        left += b.add(pick.2) - gain;
        stale += 1;
        if left < best {
            best = left;
            stale = 0
        }
        // 3. long stall: move a few orbits to random places
        if stale > 400_000 {
            stale = 0;
            for _ in 0..(m / 20).max(2) {
                let o = b.ids[rng.below(m)] as usize;
                left -= b.remove(o);
                let mut c = rng.below(size);
                while b.key[c] >= CHOSEN {
                    c = rng.below(size)
                }
                left += b.add(c)
            }
        }
    }
    (b, left, best)
}

fn main() {
    let args = Args::parse(USAGE);
    let n: usize = args.req("n");
    let k: usize = args.req("k");
    if n < 4 || k > 2 * n || k % 4 != 0 || k == 0 {
        hunt::die(USAGE, "need n >= 4 and k a multiple of 4, at most 2n")
    }
    let temp: f64 = args.get("temp", 0.13);
    let ctl = Control::new(args.get("time", 600.0));
    let threads: usize = args.get("threads", default_threads());
    let out: String = args.get("out", "results/ntil".to_string());
    let inner = ctl.clone();
    let results = run_threads(threads, args.get("rng", unix_seconds()), move |_, seed| {
        let (b, left, best) = search(n, k, temp, &mut Rng::new(seed), &inner);
        if left == 0 {
            inner.finish()
        }
        (b.cell_ids(), left, best)
    });
    if let Some((pts, _, _)) = results.iter().find(|r| r.1 == 0) {
        assert_eq!(count_triples(n, pts), 0, "the search disagreed with the recount");
        let path = write_result(&out, &format!("n{n}-k{k}-rot4.rle"), &to_rle(n, pts));
        println!("FOUND {k} points on {n}x{n} in {:.1}s, wrote {}", ctl.elapsed(), path.display())
    } else {
        let best = results.iter().map(|r| r.2).min().unwrap();
        println!("no solution in {:.0}s; closest had {} collinear triples", ctl.elapsed(), 4 * best);
        std::process::exit(1)
    }
}

#[cfg(test)]
mod tests {
    use super::*;

    #[test]
    fn counts_match_a_recount() {
        for n in [15, 16, 33, 40] {
            let mut b = Board::new(n);
            let mut rng = Rng::new(n as u64);
            let mut left = 0;
            for step in 0..300 {
                if b.ids.len() < 6 || (b.ids.len() < 25 && rng.below(2) == 0) {
                    let o = rng.below(b.first.len());
                    if b.key[o] < CHOSEN {
                        left += b.add(o)
                    }
                } else {
                    let o = b.ids[rng.below(b.ids.len())] as usize;
                    left -= b.remove(o)
                }
                assert_eq!(count_triples(n, &b.cell_ids()), 4 * left as u64, "n = {n}, step {step}")
            }
        }
    }

    #[test]
    fn solves_a_small_grid() {
        let (b, left, _) = search(20, 40, 0.13, &mut Rng::new(1), &Control::new(60.0));
        assert_eq!((left, b.cell_ids().len()), (0, 40));
        assert_eq!(count_triples(20, &b.cell_ids()), 0)
    }
}
