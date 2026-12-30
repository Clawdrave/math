//! No-three-in-line search.
//!
//! Finds `k` points on an `n x n` grid with no three on a line, using
//! min-conflicts tabu search over symmetry orbits. The objective is the
//! exact number of collinear triples, kept up to date with a per-cell
//! table: `cost[c]` is the number of chosen pairs whose line passes
//! through cell `c`, so adding a point at `c` creates exactly `cost[c]`
//! new triples.

use hunt::{default_threads, gcd, run_threads, unix_seconds, write_result, Args, Control, Rng};
use std::fs;

const USAGE: &str = "\
ntil: search for no-three-in-line configurations

USAGE:
  ntil --n <grid> --k <points> [options]

OPTIONS:
  --sym <none|rot2|rot4>  symmetry to impose (default: rot4 if k%4==0, else rot2)
  --seed <file.rle>       start from an existing configuration (centred crop/pad)
  --offset <d>            shift seed points by -d on both axes instead of centring
  --time <seconds>        give up after this long (default 600)
  --threads <t>           independent searches in parallel (default: cores - 1)
  --rng <u64>             random seed (default: clock)
  --tenure <it>           tabu tenure in moves (default 40)
  --temp <t>              how often uphill moves are taken (default 0.4)
  --out <dir>             where solutions go (default results/ntil)";

#[derive(Clone, Copy, PartialEq, Debug)]
enum Sym {
    None,
    Rot2,
    Rot4,
}

/// Orbits of grid cells under the chosen rotation group.
struct Orbits {
    cells: Vec<Vec<usize>>,
    of_cell: Vec<usize>,
    /// Id of the line through the grid centre and each cell. Opposite
    /// cells of an orbit share it, so two orbits on one such line give
    /// four collinear points; the screen below uses this.
    diam: Vec<usize>,
    diam_lines: usize,
}

const NO_ORBIT: usize = usize::MAX;

impl Orbits {
    fn build(n: usize, sym: Sym) -> Self {
        let rot = |c: usize| -> usize {
            let (x, y) = (c % n, c / n);
            match sym {
                Sym::None => c,
                Sym::Rot2 => (n - 1 - y) * n + (n - 1 - x),
                // quarter turn: (x, y) -> (n-1-y, x)
                Sym::Rot4 => x * n + (n - 1 - y),
            }
        };
        let mut of_cell = vec![NO_ORBIT; n * n];
        let mut cells = Vec::new();
        for c in 0..n * n {
            if of_cell[c] != NO_ORBIT {
                continue;
            }
            let mut orb = vec![c];
            let mut d = rot(c);
            while d != c {
                orb.push(d);
                d = rot(d);
            }
            let full = match sym {
                Sym::None => 1,
                Sym::Rot2 => 2,
                Sym::Rot4 => 4,
            };
            // A fixed point (the centre of an odd grid) would sit on the
            // line through every opposite pair, so never use it.
            let id = if orb.len() == full { cells.len() } else { NO_ORBIT - 1 };
            for &o in &orb {
                of_cell[o] = id;
            }
            if id != NO_ORBIT - 1 {
                cells.push(orb);
            }
        }
        for v in of_cell.iter_mut() {
            if *v == NO_ORBIT - 1 {
                *v = NO_ORBIT;
            }
        }
        let mut ids = std::collections::HashMap::new();
        let mut diam = vec![0usize; n * n];
        for c in 0..n * n {
            let u = 2 * (c % n) as i64 - (n as i64 - 1);
            let v = 2 * (c / n) as i64 - (n as i64 - 1);
            let g = gcd(u, v).max(1);
            let (mut u, mut v) = (u / g, v / g);
            if u < 0 || (u == 0 && v < 0) {
                u = -u;
                v = -v;
            }
            let next = ids.len();
            diam[c] = *ids.entry((u, v)).or_insert(next);
        }
        Orbits { cells, of_cell, diam, diam_lines: ids.len() }
    }
}

struct Board {
    n: usize,
    cost: Vec<u32>,
    chosen: Vec<bool>,
    pts: Vec<usize>,
    pos: Vec<usize>,
    triples: i64,
}

impl Board {
    fn new(n: usize) -> Self {
        Board {
            n,
            cost: vec![0; n * n],
            chosen: vec![false; n * n],
            pts: Vec::new(),
            pos: vec![usize::MAX; n * n],
            triples: 0,
        }
    }

    /// Adds `sign` to every cell on the line through p and q except p and q.
    fn mark_line(&mut self, p: usize, q: usize, sign: i32) {
        let n = self.n as i64;
        let (px, py) = ((p % self.n) as i64, (p / self.n) as i64);
        let (qx, qy) = ((q % self.n) as i64, (q / self.n) as i64);
        let (dx, dy) = (qx - px, qy - py);
        let g = gcd(dx, dy);
        let (sx, sy) = (dx / g, dy / g);
        for dir in [1i64, -1] {
            let (mut x, mut y) = (px + dir * sx, py + dir * sy);
            while x >= 0 && x < n && y >= 0 && y < n {
                let c = (y * n + x) as usize;
                if c != q {
                    let v = &mut self.cost[c];
                    *v = (*v as i32 + sign) as u32;
                }
                x += dir * sx;
                y += dir * sy;
            }
        }
    }

    fn add(&mut self, p: usize) {
        debug_assert!(!self.chosen[p]);
        self.triples += self.cost[p] as i64;
        for i in 0..self.pts.len() {
            let q = self.pts[i];
            self.mark_line(p, q, 1);
        }
        self.chosen[p] = true;
        self.pos[p] = self.pts.len();
        self.pts.push(p);
    }

    fn remove(&mut self, p: usize) {
        debug_assert!(self.chosen[p]);
        let i = self.pos[p];
        let last = *self.pts.last().unwrap();
        self.pts.swap_remove(i);
        if last != p {
            self.pos[last] = i;
        }
        self.pos[p] = usize::MAX;
        self.chosen[p] = false;
        for j in 0..self.pts.len() {
            let q = self.pts[j];
            self.mark_line(p, q, -1);
        }
        self.triples -= self.cost[p] as i64;
    }

    /// Chosen points on the line through two unchosen cells a and b.
    fn occupied_on_line(&self, a: usize, b: usize) -> u32 {
        let n = self.n as i64;
        let (ax, ay) = ((a % self.n) as i64, (a / self.n) as i64);
        let (bx, by) = ((b % self.n) as i64, (b / self.n) as i64);
        let g = gcd(bx - ax, by - ay);
        let (sx, sy) = ((bx - ax) / g, (by - ay) / g);
        let mut count = 0;
        for dir in [1i64, -1] {
            let (mut x, mut y) = (ax + dir * sx, ay + dir * sy);
            while x >= 0 && x < n && y >= 0 && y < n {
                if self.chosen[(y * n + x) as usize] {
                    count += 1;
                }
                x += dir * sx;
                y += dir * sy;
            }
        }
        count
    }

    /// Exact number of new triples if every cell of `orb` were added.
    /// Orbits of a rotation never contain three collinear cells.
    fn add_delta(&self, orb: &[usize]) -> u32 {
        let mut d: u32 = orb.iter().map(|&c| self.cost[c]).sum();
        for i in 0..orb.len() {
            for j in i + 1..orb.len() {
                d += self.occupied_on_line(orb[i], orb[j]);
            }
        }
        d
    }
}

/// Exact O(k^2) recount, independent of the incremental table.
fn count_triples(n: usize, pts: &[usize]) -> u64 {
    use std::collections::HashMap;
    let mut total = 0u64;
    for (i, &p) in pts.iter().enumerate() {
        let (px, py) = ((p % n) as i64, (p / n) as i64);
        let mut dirs: HashMap<(i64, i64), u64> = HashMap::new();
        for &q in &pts[i + 1..] {
            let (mut dx, mut dy) = ((q % n) as i64 - px, (q / n) as i64 - py);
            let g = gcd(dx, dy);
            dx /= g;
            dy /= g;
            if dx < 0 || (dx == 0 && dy < 0) {
                dx = -dx;
                dy = -dy;
            }
            *dirs.entry((dx, dy)).or_insert(0) += 1;
        }
        for &m in dirs.values() {
            total += m * (m.saturating_sub(1)) / 2;
        }
    }
    total
}

fn parse_rle(text: &str) -> (usize, Vec<(i64, i64)>) {
    let mut size = 0usize;
    let mut body = String::new();
    for line in text.lines() {
        let l = line.trim();
        if l.starts_with('#') || l.is_empty() {
            continue;
        }
        if l.starts_with('x') {
            for part in l.split(',') {
                let kv: Vec<&str> = part.split('=').map(|s| s.trim()).collect();
                if kv.len() == 2 && (kv[0] == "x" || kv[0] == "y") {
                    size = size.max(kv[1].parse().unwrap_or(0));
                }
            }
            continue;
        }
        body.push_str(l);
    }
    let (mut x, mut y, mut run) = (0i64, 0i64, 0i64);
    let mut pts = Vec::new();
    for ch in body.chars() {
        match ch {
            '0'..='9' => run = run * 10 + ch.to_digit(10).unwrap() as i64,
            'b' | '.' => {
                x += run.max(1);
                run = 0;
            }
            'o' | 'A' => {
                for _ in 0..run.max(1) {
                    pts.push((x, y));
                    x += 1;
                }
                run = 0;
            }
            '$' => {
                y += run.max(1);
                x = 0;
                run = 0;
            }
            '!' => break,
            _ => {}
        }
    }
    (size, pts)
}

fn to_rle(n: usize, pts: &[usize]) -> String {
    let mut rows = vec![Vec::new(); n];
    for &p in pts {
        rows[p / n].push(p % n);
    }
    let mut tokens: Vec<String> = Vec::new();
    let mut pending_rows = 0usize;
    let push = |t: &mut Vec<String>, count: usize, sym: char| {
        if count == 1 {
            t.push(sym.to_string());
        } else if count > 1 {
            t.push(format!("{count}{sym}"));
        }
    };
    for (y, row) in rows.iter_mut().enumerate() {
        row.sort_unstable();
        if y > 0 {
            pending_rows += 1;
        }
        if row.is_empty() {
            continue;
        }
        push(&mut tokens, pending_rows, '$');
        pending_rows = 0;
        let mut x = 0;
        let mut i = 0;
        while i < row.len() {
            push(&mut tokens, row[i] - x, 'b');
            let mut j = i;
            while j + 1 < row.len() && row[j + 1] == row[j] + 1 {
                j += 1;
            }
            push(&mut tokens, j - i + 1, 'o');
            x = row[j] + 1;
            i = j + 1;
        }
    }
    tokens.push("!".into());
    let mut out = format!("x = {n}, y = {n}\n");
    let mut line = String::new();
    for t in tokens {
        if line.len() + t.len() > 70 {
            out.push_str(&line);
            out.push('\n');
            line.clear();
        }
        line.push_str(&t);
    }
    out.push_str(&line);
    out.push('\n');
    out
}

struct Setup {
    n: usize,
    k: usize,
    seed_cells: Vec<usize>,
    tenure: u64,
    temperature: f64,
}

struct Outcome {
    solved: Option<Vec<usize>>,
    best: i64,
    moves: u64,
}

fn search(s: &Setup, orbits: &Orbits, rng: &mut Rng, ctl: &Control, verbose: bool) -> Outcome {
    let n = s.n;
    let osize = orbits.cells[0].len();
    let m = s.k / osize;
    let no = orbits.cells.len();
    let mut b = Board::new(n);
    let mut in_set = vec![false; no];
    let mut chosen: Vec<usize> = Vec::new();

    let add_orbit = |b: &mut Board, chosen: &mut Vec<usize>, in_set: &mut Vec<bool>, o: usize| {
        for &c in &orbits.cells[o] {
            b.add(c);
        }
        in_set[o] = true;
        chosen.push(o);
    };

    // Seed orbits that are fully present.
    let mut seen = vec![false; no];
    for &c in &s.seed_cells {
        let o = orbits.of_cell[c];
        if o == NO_ORBIT || seen[o] {
            continue;
        }
        if orbits.cells[o].iter().all(|cc| s.seed_cells.contains(cc)) {
            seen[o] = true;
            add_orbit(&mut b, &mut chosen, &mut in_set, o);
        }
    }
    // Too many: drop the most conflicted.
    while chosen.len() > m {
        let (idx, _) = chosen
            .iter()
            .enumerate()
            .map(|(i, &o)| (i, orbits.cells[o].iter().map(|&c| b.cost[c]).sum::<u32>()))
            .max_by_key(|&(_, s)| s)
            .unwrap();
        let o = chosen.swap_remove(idx);
        in_set[o] = false;
        for &c in &orbits.cells[o] {
            b.remove(c);
        }
    }
    // Too few: greedy fill with random tie breaks.
    while chosen.len() < m {
        let mut best = (u32::MAX, 0u64, usize::MAX);
        for o in 0..no {
            if in_set[o] {
                continue;
            }
            let key = orbits.cells[o].iter().map(|&c| b.cost[c]).sum::<u32>();
            let tie = rng.next_u64();
            if (key, tie) < (best.0, best.1) {
                best = (key, tie, o);
            }
        }
        add_orbit(&mut b, &mut chosen, &mut in_set, best.2);
    }

    let use_diam = osize > 1;
    let mut diam_cnt = vec![0u32; orbits.diam_lines];
    for &p in &b.pts {
        diam_cnt[orbits.diam[p]] += 1;
    }
    let mut tabu = vec![0u64; no];
    let mut best_triples = b.triples;
    let mut since_best = 0u64;
    let mut moves = 0u64;
    let mut last_report = ctl.elapsed();
    const SHORTLIST: usize = 24;

    while b.triples > 0 {
        if moves % 256 == 0 && ctl.done() {
            break;
        }
        moves += 1;

        // 1. Pick an orbit to move: one in conflict, occasionally any.
        let idx = if rng.chance(0.03) {
            rng.below(chosen.len())
        } else {
            let mut pick = rng.below(chosen.len());
            for _ in 0..chosen.len() {
                let o = chosen[pick];
                if orbits.cells[o].iter().any(|&c| b.cost[c] > 0) {
                    break;
                }
                pick = (pick + 1) % chosen.len();
            }
            pick
        };
        let out = chosen.swap_remove(idx);
        in_set[out] = false;
        let before = b.triples;
        for &c in &orbits.cells[out] {
            b.remove(c);
            diam_cnt[orbits.diam[c]] -= 1;
        }
        let gain = before - b.triples;

        // 2. Cheap screen on summed cost, then exact deltas on a shortlist.
        let mut short: [(u64, usize); SHORTLIST] = [(u64::MAX, usize::MAX); SHORTLIST];
        for o in 0..no {
            if in_set[o] || o == out {
                continue;
            }
            let cells = &orbits.cells[o];
            if cells.iter().any(|&c| b.chosen[c]) {
                continue;
            }
            let mut key = cells.iter().map(|&c| b.cost[c] as u64).sum::<u64>();
            if use_diam {
                // each diameter is shared by two cells of the orbit
                key += cells.iter().map(|&c| diam_cnt[orbits.diam[c]] as u64).sum::<u64>() / 2;
            }
            let ranked = (key << 16) | (rng.next_u64() & 0xFFFF);
            if ranked < short[SHORTLIST - 1].0 {
                let mut i = SHORTLIST - 1;
                short[i] = (ranked, o);
                while i > 0 && short[i].0 < short[i - 1].0 {
                    short.swap(i, i - 1);
                    i -= 1;
                }
            }
        }
        let mut pick = (i64::MAX, usize::MAX);
        for &(_, o) in short.iter() {
            if o == usize::MAX {
                continue;
            }
            let d = b.add_delta(&orbits.cells[o]) as i64;
            let aspiration = b.triples + d < best_triples;
            if (tabu[o] <= moves || aspiration) && d < pick.0 {
                pick = (d, o);
            }
        }
        // 3. Plateau rule: keep sideways and downhill moves, take an
        //    uphill one only now and then; otherwise put the orbit back.
        let uphill = pick.0.saturating_sub(gain);
        let take = pick.1 != usize::MAX
            && (uphill <= 0 || rng.chance((-(uphill as f64) / s.temperature).exp()));
        let chosen_orbit = if take { pick.1 } else { out };
        if take {
            tabu[out] = moves + s.tenure + rng.below(s.tenure as usize / 2 + 1) as u64;
        }
        add_orbit(&mut b, &mut chosen, &mut in_set, chosen_orbit);
        for &c in &orbits.cells[chosen_orbit] {
            diam_cnt[orbits.diam[c]] += 1;
        }

        if b.triples < best_triples {
            best_triples = b.triples;
            since_best = 0;
        } else {
            since_best += 1;
        }

        // 3. Long stall: kick a few orbits to random places.
        if since_best > 30_000 {
            since_best = 0;
            for _ in 0..(m / 20).max(2) {
                let i = rng.below(chosen.len());
                let o = chosen.swap_remove(i);
                in_set[o] = false;
                for &c in &orbits.cells[o] {
                    b.remove(c);
                    diam_cnt[orbits.diam[c]] -= 1;
                }
                loop {
                    let r = rng.below(no);
                    if !in_set[r] && orbits.cells[r].iter().all(|&c| !b.chosen[c]) {
                        add_orbit(&mut b, &mut chosen, &mut in_set, r);
                        for &c in &orbits.cells[r] {
                            diam_cnt[orbits.diam[c]] += 1;
                        }
                        break;
                    }
                }
            }
        }

        if verbose && ctl.elapsed() - last_report > 5.0 {
            last_report = ctl.elapsed();
            println!(
                "  [{:>6.0}s] moves {:>10}  triples now {:>4}  best {:>4}",
                ctl.elapsed(),
                moves,
                b.triples,
                best_triples
            );
        }
    }

    Outcome {
        solved: if b.triples == 0 { Some(b.pts.clone()) } else { None },
        best: best_triples.min(b.triples),
        moves,
    }
}

fn main() {
    let args = Args::parse(USAGE);
    let n: usize = args.req("n");
    let k: usize = args.req("k");
    if n < 2 || k > 2 * n {
        hunt::die(USAGE, "need n >= 2 and k <= 2n (at most two points per row)");
    }
    let sym = match args.opt("sym").as_deref() {
        Some("none") => Sym::None,
        Some("rot2") => Sym::Rot2,
        Some("rot4") => Sym::Rot4,
        Some(other) => hunt::die(USAGE, &format!("unknown symmetry `{other}`")),
        None if k % 4 == 0 => Sym::Rot4,
        None => Sym::Rot2,
    };
    let osize = match sym {
        Sym::None => 1,
        Sym::Rot2 => 2,
        Sym::Rot4 => 4,
    };
    if k % osize != 0 {
        hunt::die(USAGE, &format!("k = {k} is not a multiple of the orbit size {osize}"));
    }

    let mut seed_cells = Vec::new();
    if let Some(path) = args.opt("seed") {
        let text = fs::read_to_string(&path).unwrap_or_else(|e| hunt::die(USAGE, &format!("{path}: {e}")));
        let (seed_n, pts) = parse_rle(&text);
        let seed_n = seed_n.max(pts.iter().map(|p| p.0.max(p.1) as usize + 1).max().unwrap_or(0));
        let off: i64 = args.get("offset", (seed_n as i64 - n as i64).div_euclid(2));
        for (x, y) in pts {
            let (x, y) = (x - off, y - off);
            if x >= 0 && y >= 0 && (x as usize) < n && (y as usize) < n {
                seed_cells.push(y as usize * n + x as usize);
            }
        }
        println!("seed {path}: {seed_n}x{seed_n}, {} points land on the {n}x{n} grid", seed_cells.len());
    }

    let setup = Setup { n, k, seed_cells, tenure: args.get("tenure", 40), temperature: args.get("temp", 0.4) };
    let time: f64 = args.get("time", 600.0);
    let threads: usize = args.get("threads", default_threads());
    let base: u64 = args.get("rng", unix_seconds());
    let out_dir: String = args.get("out", "results/ntil".to_string());

    println!("no-three-in-line: n = {n}, k = {k}, symmetry {sym:?}, {threads} threads, {time:.0}s budget");
    let ctl = Control::new(time);
    let orbits = std::sync::Arc::new(Orbits::build(n, sym));
    let setup = std::sync::Arc::new(setup);
    let ctl2 = ctl.clone();
    let results = run_threads(threads, base, move |t, seed| {
        let mut rng = Rng::new(seed);
        let out = search(&setup, &orbits, &mut rng, &ctl2, t == 0);
        if out.solved.is_some() {
            ctl2.finish();
        }
        out
    });

    let moves: u64 = results.iter().map(|r| r.moves).sum();
    let best = results.iter().map(|r| r.best).min().unwrap_or(-1);
    if let Some(pts) = results.into_iter().find_map(|r| r.solved) {
        let check = count_triples(n, &pts);
        assert_eq!(check, 0, "incremental table disagreed with the recount");
        let name = format!("n{n}-k{k}-{:?}-{}.rle", sym, unix_seconds()).to_lowercase();
        let path = write_result(&out_dir, &name, &to_rle(n, &pts));
        println!("FOUND {k} points on {n}x{n} after {moves} moves in {:.1}s", ctl.elapsed());
        println!("wrote {}  (recount: 0 collinear triples)", path.display());
        println!("independent check: python verify/ntil.py {}", path.display());
    } else {
        println!("no solution in {:.0}s ({moves} moves); closest had {best} collinear triples", ctl.elapsed());
        std::process::exit(1);
    }
}

#[cfg(test)]
mod tests {
    use super::*;

    #[test]
    fn incremental_count_matches_recount() {
        let n = 9;
        let mut b = Board::new(n);
        let mut rng = Rng::new(3);
        for _ in 0..25 {
            let c = rng.below(n * n);
            if !b.chosen[c] {
                b.add(c);
            }
        }
        assert_eq!(b.triples as u64, count_triples(n, &b.pts));
        let some: Vec<usize> = b.pts.iter().copied().step_by(3).collect();
        for c in some {
            b.remove(c);
        }
        assert_eq!(b.triples as u64, count_triples(n, &b.pts));
    }

    #[test]
    fn rle_round_trip() {
        let n = 12;
        let pts = vec![0, 1, 5, 13, 40, 143, 100, 101, 102];
        let (size, back) = parse_rle(&to_rle(n, &pts));
        assert_eq!(size, n);
        let mut a: Vec<usize> = back.iter().map(|&(x, y)| y as usize * n + x as usize).collect();
        let mut b = pts.clone();
        a.sort();
        b.sort();
        assert_eq!(a, b);
    }

    #[test]
    fn rot4_orbits_have_four_cells() {
        let o = Orbits::build(10, Sym::Rot4);
        assert_eq!(o.cells.len(), 25);
        assert!(o.cells.iter().all(|c| c.len() == 4));
        let o = Orbits::build(9, Sym::Rot2);
        assert_eq!(o.cells.len(), 40); // centre excluded
    }

    #[test]
    fn solves_small_grids() {
        for (n, k, sym) in [(10, 20, Sym::Rot4), (11, 22, Sym::Rot2), (8, 16, Sym::None)] {
            let orbits = Orbits::build(n, sym);
            let setup = Setup { n, k, seed_cells: vec![], tenure: 10, temperature: 0.4 };
            let ctl = Control::new(20.0);
            let out = search(&setup, &orbits, &mut Rng::new(1), &ctl, false);
            let pts = out.solved.expect("small grid should be solved quickly");
            assert_eq!(pts.len(), k);
            assert_eq!(count_triples(n, &pts), 0);
        }
    }
}
