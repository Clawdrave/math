//! Ramsey lower-bound search.
//!
//! Looks for a red/blue colouring of the complete graph K_n with no red
//! K_r and no blue K_s, which proves R(r, s) > n. The search repairs
//! conflicts (monochromatic cliques of the forbidden sizes) one edge flip
//! at a time. Flipping edge uv changes the counts exactly by
//!   - the red K_r through uv  = red K_(r-2) in the common red neighbourhood,
//!   - the blue K_s it creates = blue K_(s-2) in the common blue neighbourhood,
//! so every move is scored exactly. The loop follows Algorithm 1 of
//! F. Cremer, arXiv:2610.12122 (exact conflict repair: tabu, Metropolis
//! acceptance with a temperature that rises during stalls, kicks).

use hunt::{default_threads, run_threads, unix_seconds, write_result, Args, Control, Rng};
use std::fs;

const USAGE: &str = "\
ramsey: search for (r, s)-colourings of K_n, proving R(r, s) > n

USAGE:
  ramsey --r <red clique> --s <blue clique> --n <vertices> [options]

OPTIONS:
  --seed <file>      start from a 0/1 adjacency matrix (1 = red), e.g. a
                     published colouring; extra vertices are copies of
                     existing ones
  --copy <v>         vertex to copy when extending the seed (default: random)
  --density <p>      red edge probability without a seed (default 0.5)
  --time <seconds>   give up after this long (default 600)
  --threads <t>      independent searches in parallel (default: cores - 1)
  --rng <u64>        random seed (default: clock)
  --out <dir>        where solutions go (default results/ramsey)";

const W: usize = 8; // up to 512 vertices
type Set = [u64; W];

#[inline]
fn pop(s: &Set) -> u32 {
    s.iter().map(|x| x.count_ones()).sum()
}

#[inline]
fn and(a: &Set, b: &Set) -> Set {
    let mut r = [0u64; W];
    for i in 0..W {
        r[i] = a[i] & b[i];
    }
    r
}

#[inline]
fn has(s: &Set, v: usize) -> bool {
    s[v >> 6] >> (v & 63) & 1 == 1
}

#[inline]
fn flip_bit(s: &mut Set, v: usize) {
    s[v >> 6] ^= 1u64 << (v & 63);
}

#[inline]
fn pop_first(s: &mut Set) -> Option<usize> {
    for i in 0..W {
        if s[i] != 0 {
            let b = s[i].trailing_zeros() as usize;
            s[i] &= s[i] - 1;
            return Some(i * 64 + b);
        }
    }
    None
}

/// Number of k-cliques inside `p`.
fn count_cliques(adj: &[Set], mut p: Set, k: u32) -> u64 {
    if k == 0 {
        return 1;
    }
    let c = pop(&p);
    if c < k {
        return 0;
    }
    if k == 1 {
        return c as u64;
    }
    let mut total = 0;
    while let Some(v) = pop_first(&mut p) {
        if pop(&p) + 1 < k {
            break;
        }
        total += count_cliques(adj, and(&p, &adj[v]), k - 1);
    }
    total
}

/// Collects up to `limit` k-cliques inside `p` (extending `stack`).
fn collect(adj: &[Set], mut p: Set, k: u32, stack: &mut Vec<usize>, out: &mut Vec<Vec<usize>>, limit: usize) {
    if out.len() >= limit {
        return;
    }
    if k == 0 {
        out.push(stack.clone());
        return;
    }
    while let Some(v) = pop_first(&mut p) {
        if pop(&p) + 1 < k || out.len() >= limit {
            break;
        }
        stack.push(v);
        collect(adj, and(&p, &adj[v]), k - 1, stack, out, limit);
        stack.pop();
    }
}

#[derive(Clone)]
struct Colouring {
    n: usize,
    /// adj[0] = red, adj[1] = blue
    adj: [Vec<Set>; 2],
}

impl Colouring {
    fn from_red(n: usize, red: &dyn Fn(usize, usize) -> bool) -> Self {
        let mut r = vec![[0u64; W]; n];
        let mut b = vec![[0u64; W]; n];
        for u in 0..n {
            for v in 0..n {
                if u != v {
                    if red(u.min(v), u.max(v)) {
                        flip_bit(&mut r[u], v);
                    } else {
                        flip_bit(&mut b[u], v);
                    }
                }
            }
        }
        Colouring { n, adj: [r, b] }
    }

    /// Adds a vertex that copies `v`; the edge between the two gets colour `twin`.
    fn grow(&mut self, v: usize, twin: usize) {
        let x = self.n;
        assert!(x < W * 64);
        for c in 0..2 {
            let mut row = self.adj[c][v];
            if c == twin {
                flip_bit(&mut row, v);
            }
            for u in 0..x {
                if has(&row, u) {
                    flip_bit(&mut self.adj[c][u], x);
                }
            }
            self.adj[c].push(row);
        }
        self.n += 1;
    }

    fn colour(&self, u: usize, v: usize) -> usize {
        if has(&self.adj[0][u], v) {
            0
        } else {
            1
        }
    }

    fn flip(&mut self, u: usize, v: usize) {
        for c in 0..2 {
            flip_bit(&mut self.adj[c][u], v);
            flip_bit(&mut self.adj[c][v], u);
        }
    }

    fn all(&self) -> Set {
        let mut s = [0u64; W];
        for v in 0..self.n {
            flip_bit(&mut s, v);
        }
        s
    }

    /// (change in red K_r, change in blue K_s) if uv were flipped.
    fn flip_delta(&self, u: usize, v: usize, k: [u32; 2]) -> (i64, i64) {
        let c = self.colour(u, v);
        let o = 1 - c;
        let lost = count_cliques(&self.adj[c], and(&self.adj[c][u], &self.adj[c][v]), k[c] - 2) as i64;
        let made = count_cliques(&self.adj[o], and(&self.adj[o][u], &self.adj[o][v]), k[o] - 2) as i64;
        if c == 0 {
            (-lost, made)
        } else {
            (made, -lost)
        }
    }

    fn is_mono(&self, clique: &[usize], c: usize) -> bool {
        for i in 0..clique.len() {
            for j in i + 1..clique.len() {
                if !has(&self.adj[c][clique[i]], clique[j]) {
                    return false;
                }
            }
        }
        true
    }

    fn to_text(&self) -> String {
        let mut s = String::with_capacity(self.n * (self.n + 1));
        for u in 0..self.n {
            for v in 0..self.n {
                s.push(if u != v && self.colour(u, v) == 0 { '1' } else { '0' });
            }
            s.push('\n');
        }
        s
    }
}

fn parse_matrix(text: &str) -> Vec<Vec<bool>> {
    let rows: Vec<Vec<bool>> = text
        .lines()
        .map(|l| l.chars().filter(|c| *c == '0' || *c == '1').map(|c| c == '1').collect::<Vec<_>>())
        .filter(|r: &Vec<bool>| !r.is_empty())
        .collect();
    let n = rows.len();
    for (i, r) in rows.iter().enumerate() {
        assert_eq!(r.len(), n, "row {i} has {} entries, expected {n}", r.len());
        assert!(!r[i], "diagonal must be 0");
        for j in 0..n {
            assert_eq!(r[j], rows[j][i], "matrix is not symmetric at ({i},{j})");
        }
    }
    rows
}

struct Setup {
    n: usize,
    k: [u32; 2],
    start: Colouring,
}

struct Outcome {
    solved: Option<Colouring>,
    best: f64,
    moves: u64,
}

fn count_conflicts(g: &Colouring, k: [u32; 2]) -> [i64; 2] {
    let all = g.all();
    [count_cliques(&g.adj[0], all, k[0]) as i64, count_cliques(&g.adj[1], all, k[1]) as i64]
}

fn search(s: &Setup, rng: &mut Rng, ctl: &Control, verbose: bool) -> Outcome {
    let k = s.k;
    let n = s.n;
    let mut g = s.start.clone();
    let mut cnt = count_conflicts(&g, k);
    let base_w = (k[1] as f64 / k[0] as f64).powi(2);
    let mut wr = base_w;
    let score = |c: &[i64; 2], wr: f64| wr * c[0] as f64 + c[1] as f64;
    let mut best = score(&cnt, base_w);
    let mut best_raw = cnt[0] + cnt[1];
    let mut tabu = vec![0u64; n * n];
    let mut pool: Vec<(usize, Vec<usize>)> = Vec::new();
    let mut since = 0u64;
    let mut moves = 0u64;
    let mut last_report = ctl.elapsed();
    const SAMPLE: usize = 8;
    const STALL: u64 = 400;

    while cnt[0] + cnt[1] > 0 {
        if ctl.done() {
            break;
        }
        moves += 1;
        if pool.is_empty() || moves % 64 == 0 {
            pool.clear();
            let all = g.all();
            for c in 0..2 {
                let mut found = Vec::new();
                // random rotation of the start vertex to spread the samples
                let mut stack = Vec::new();
                let start = rng.below(n);
                for v in (start..n).chain(0..start) {
                    if found.len() >= 48 {
                        break;
                    }
                    let mut later = all;
                    for u in 0..=v {
                        if has(&later, u) {
                            flip_bit(&mut later, u);
                        }
                    }
                    stack.push(v);
                    collect(&g.adj[c], and(&later, &g.adj[c][v]), k[c] - 1, &mut stack, &mut found, 48);
                    stack.pop();
                }
                pool.extend(found.into_iter().map(|q| (c, q)));
            }
            if pool.is_empty() {
                // The running counts say otherwise only if they drifted.
                cnt = count_conflicts(&g, k);
                continue;
            }
        }

        // Kick after a stall: random flips inside conflicts.
        if since > STALL {
            for _ in 0..8 {
                if pool.is_empty() {
                    break;
                }
                let (c, q) = &pool[rng.below(pool.len())];
                if !g.is_mono(q, *c) {
                    continue;
                }
                let (a, b) = (q[rng.below(q.len())], q[rng.below(q.len())]);
                if a != b {
                    let d = g.flip_delta(a, b, k);
                    g.flip(a, b);
                    cnt[0] += d.0;
                    cnt[1] += d.1;
                }
            }
            tabu.iter_mut().for_each(|t| *t = 0);
            wr = base_w * (rng.unit() * 1.6 - 0.8).exp();
            since = 0;
            pool.clear();
            continue;
        }

        // Pick a live conflict, colour chosen in proportion to its weight.
        let pick_red = {
            let reds = pool.iter().filter(|p| p.0 == 0).count() as f64;
            let blues = pool.len() as f64 - reds;
            rng.unit() * (wr * reds + blues) < wr * reds
        };
        let want = if pick_red { 0 } else { 1 };
        let idx = match (0..pool.len()).map(|i| (i + rng.below(pool.len())) % pool.len()).find(|&i| pool[i].0 == want) {
            Some(i) => i,
            None => rng.below(pool.len()),
        };
        let (c, q) = pool.swap_remove(idx);
        if !g.is_mono(&q, c) {
            continue;
        }

        let mut cand: (f64, usize, usize, (i64, i64)) = (f64::INFINITY, 0, 0, (0, 0));
        let pairs = q.len() * (q.len() - 1) / 2;
        for _ in 0..SAMPLE.min(pairs) {
            let i = rng.below(q.len());
            let mut j = rng.below(q.len() - 1);
            if j >= i {
                j += 1;
            }
            let (a, b) = (q[i].min(q[j]), q[i].max(q[j]));
            let d = g.flip_delta(a, b, k);
            let delta = wr * d.0 as f64 + d.1 as f64;
            let now = score(&cnt, wr);
            let banned = tabu[a * n + b] > moves && now + delta >= best;
            if !banned && delta < cand.0 {
                cand = (delta, a, b, d);
            }
        }
        if !cand.0.is_finite() {
            since += 1;
            continue;
        }
        let temp = 0.25 + (since as f64 / 100.0).min(2.5);
        if cand.0 <= 0.0 || rng.unit() < (-cand.0 / temp).exp() {
            let (_, a, b, d) = cand;
            g.flip(a, b);
            cnt[0] += d.0;
            cnt[1] += d.1;
            tabu[a * n + b] = moves + 5 + rng.below(15) as u64;
            pool.push((c, q)); // likely broken now; checked lazily
        }
        let now = score(&cnt, base_w);
        if now < best {
            best = now;
            best_raw = best_raw.min(cnt[0] + cnt[1]);
            since = 0;
        } else {
            since += 1;
        }
        if verbose && ctl.elapsed() - last_report > 5.0 {
            last_report = ctl.elapsed();
            println!(
                "  [{:>6.0}s] moves {:>9}  red K{} {:>5}  blue K{} {:>5}  fewest {:>5}",
                ctl.elapsed(),
                moves,
                k[0],
                cnt[0],
                k[1],
                cnt[1],
                best_raw
            );
        }
    }
    let solved = cnt[0] + cnt[1] == 0 && count_conflicts(&g, k) == [0, 0];
    Outcome { solved: if solved { Some(g) } else { None }, best: best_raw as f64, moves }
}

fn main() {
    let args = Args::parse(USAGE);
    let r: u32 = args.req("r");
    let s: u32 = args.req("s");
    let n: usize = args.req("n");
    if r < 3 || s < 3 || n < 2 || n > W * 64 {
        hunt::die(USAGE, &format!("need r, s >= 3 and 2 <= n <= {}", W * 64));
    }
    let mut rng = Rng::new(args.get("rng", unix_seconds()));
    let start = match args.opt("seed") {
        Some(path) => {
            let text = fs::read_to_string(&path).unwrap_or_else(|e| hunt::die(USAGE, &format!("{path}: {e}")));
            let m = parse_matrix(&text);
            let n0 = m.len();
            if n0 > n {
                hunt::die(USAGE, &format!("seed has {n0} vertices, more than n = {n}"));
            }
            let fixed: Option<usize> = args.opt("copy").map(|v| v.parse().expect("--copy takes a vertex number"));
            let mut g = Colouring::from_red(n0, &|u, v| m[u][v]);
            // Grow one vertex at a time: copy the vertex (and pick the colour
            // of the edge to its twin) that creates the fewest conflicts.
            let k = [r, s];
            let wr = (s as f64 / r as f64).powi(2);
            for size in n0..n {
                let mut best = (f64::INFINITY, 0usize, 0usize);
                let options: Vec<usize> = match fixed {
                    Some(v) => vec![v],
                    None => (0..size).collect(),
                };
                for &v in &options {
                    for twin in 0..2 {
                        let mut h = g.clone();
                        h.grow(v, twin);
                        let x = size;
                        let red_hits = count_cliques(&h.adj[0], h.adj[0][x], r - 1) as f64;
                        let blue_hits = count_cliques(&h.adj[1], h.adj[1][x], s - 1) as f64;
                        let cost = wr * red_hits + blue_hits;
                        if cost < best.0 {
                            best = (cost, v, twin);
                        }
                    }
                }
                g.grow(best.1, best.2);
                println!("  vertex {size}: copy of {} (twin edge {}), {} new conflicts", best.1, ["red", "blue"][best.2], best.0);
            }
            let _ = k;
            println!("seed {path}: {n0} vertices, extended to {n} by copying vertices");
            g
        }
        None => {
            let p: f64 = args.get("density", 0.5);
            let mut bits = vec![false; n * n];
            for u in 0..n {
                for v in u + 1..n {
                    bits[u * n + v] = rng.chance(p);
                }
            }
            Colouring::from_red(n, &|u, v| bits[u * n + v])
        }
    };
    let time: f64 = args.get("time", 600.0);
    let threads: usize = args.get("threads", default_threads());
    let base: u64 = rng.next_u64();
    let out_dir: String = args.get("out", "results/ramsey".to_string());
    let k = [r, s];
    let c0 = count_conflicts(&start, k);
    println!(
        "ramsey: R({r},{s}) > {n}?  start has {} red K{r} and {} blue K{s}; {threads} threads, {time:.0}s budget",
        c0[0], c0[1]
    );
    let setup = std::sync::Arc::new(Setup { n, k, start });
    let ctl = Control::new(time);
    let ctl2 = ctl.clone();
    let results = run_threads(threads, base, move |t, seed| {
        let mut rng = Rng::new(seed);
        let out = search(&setup, &mut rng, &ctl2, t == 0);
        if out.solved.is_some() {
            ctl2.finish();
        }
        out
    });
    let moves: u64 = results.iter().map(|o| o.moves).sum();
    let best = results.iter().map(|o| o.best).fold(f64::INFINITY, f64::min);
    if let Some(g) = results.into_iter().find_map(|o| o.solved) {
        let name = format!("r{r}_{s}-n{n}-{}.txt", unix_seconds());
        let path = write_result(&out_dir, &name, &g.to_text());
        println!("FOUND an ({r},{s})-colouring of K{n}: R({r},{s}) >= {} after {moves} moves in {:.1}s", n + 1, ctl.elapsed());
        println!("wrote {}  (recount: no red K{r}, no blue K{s})", path.display());
        println!("independent check: python verify/ramsey.py {} --r {r} --s {s}", path.display());
    } else {
        println!("no colouring in {:.0}s ({moves} moves); fewest conflicts reached {best}", ctl.elapsed());
        std::process::exit(1);
    }
}

#[cfg(test)]
mod tests {
    use super::*;

    fn paley17() -> Colouring {
        let qr: Vec<usize> = (1..17).map(|x| x * x % 17).collect();
        Colouring::from_red(17, &|u, v| qr.contains(&((v - u) % 17)))
    }

    #[test]
    fn paley_17_is_a_4_4_colouring() {
        assert_eq!(count_conflicts(&paley17(), [4, 4]), [0, 0]);
    }

    #[test]
    fn flip_delta_matches_recount() {
        let mut rng = Rng::new(4);
        let mut g = Colouring::from_red(20, &|u, v| (u * 7 + v * 3) % 5 < 2);
        let k = [4, 5];
        for _ in 0..30 {
            let (a, b) = (rng.below(20), rng.below(20));
            if a == b {
                continue;
            }
            let before = count_conflicts(&g, k);
            let d = g.flip_delta(a, b, k);
            g.flip(a, b);
            let after = count_conflicts(&g, k);
            assert_eq!((after[0] - before[0], after[1] - before[1]), d);
        }
    }

    #[test]
    fn finds_classical_colourings() {
        // R(3,3)=6, R(3,4)=9, R(3,5)=14, R(4,4)=18
        for (r, s, n) in [(3u32, 3u32, 5usize), (3, 4, 8), (3, 5, 13), (4, 4, 17)] {
            let mut rng = Rng::new(11);
            let mut bits = vec![false; n * n];
            for b in bits.iter_mut() {
                *b = rng.chance(0.5);
            }
            let start = Colouring::from_red(n, &|u, v| bits[u * n + v]);
            let setup = Setup { n, k: [r, s], start };
            let out = search(&setup, &mut rng, &Control::new(30.0), false);
            let g = out.solved.unwrap_or_else(|| panic!("R({r},{s}) > {n} not found"));
            assert_eq!(count_conflicts(&g, [r, s]), [0, 0]);
        }
    }
}
