//! Constant-weight code search.
//!
//! Looks for `m` binary words of length `n` and weight `w` with pairwise
//! Hamming distance at least `d`. For words of equal weight that is the
//! same as overlap `|a & b| <= w - d/2`. The objective is the summed
//! excess overlap over all pairs; a move swaps one 1 and one 0 inside a
//! conflicted word (tabu search, as in most recent table improvements).

use hunt::{default_threads, run_threads, unix_seconds, write_result, Args, Control, Rng};
use std::collections::HashSet;
use std::fs;

const USAGE: &str = "\
cwc: search for binary constant-weight codes A(n, d, w) >= m

USAGE:
  cwc --n <length> --d <distance> --w <weight> --m <size> [options]

OPTIONS:
  --seed <file>     start from a code in Brouwer's $BASE=16 hex format
  --time <seconds>  give up after this long (default 600)
  --threads <t>     independent searches in parallel (default: cores - 1)
  --rng <u64>       random seed (default: clock)
  --tenure <it>     tabu tenure (default 25)
  --temp <t>        how often uphill moves are taken (default 0.5)
  --out <dir>       where solutions go (default results/cwc)";

#[inline]
fn excess(a: u64, b: u64, t: u32) -> u32 {
    (a & b).count_ones().saturating_sub(t)
}

struct Code {
    words: Vec<u64>,
    /// score[i] = summed excess of word i against all others
    score: Vec<u32>,
    total: u64,
    t: u32,
}

impl Code {
    fn new(words: Vec<u64>, t: u32) -> Self {
        let m = words.len();
        let mut score = vec![0u32; m];
        let mut total = 0u64;
        for i in 0..m {
            for j in i + 1..m {
                let e = excess(words[i], words[j], t);
                score[i] += e;
                score[j] += e;
                total += e as u64;
            }
        }
        Code { words, score, total, t }
    }

    /// Conflict of `x` against every word except index `skip`.
    fn cost_of(&self, x: u64, skip: usize) -> u32 {
        let mut s = 0;
        for (j, &y) in self.words.iter().enumerate() {
            if j != skip {
                s += excess(x, y, self.t);
            }
        }
        s
    }

    fn push(&mut self, x: u64) {
        let mut own = 0u32;
        for j in 0..self.words.len() {
            let e = excess(x, self.words[j], self.t);
            self.score[j] += e;
            own += e;
        }
        self.total += own as u64;
        self.words.push(x);
        self.score.push(own);
    }

    fn replace(&mut self, i: usize, x: u64) {
        let old = self.words[i];
        let mut new_score = 0u32;
        for j in 0..self.words.len() {
            if j == i {
                continue;
            }
            let y = self.words[j];
            let e_old = excess(old, y, self.t);
            let e_new = excess(x, y, self.t);
            self.score[j] = self.score[j] + e_new - e_old;
            new_score += e_new;
        }
        self.total = self.total + new_score as u64 - self.score[i] as u64;
        self.score[i] = new_score;
        self.words[i] = x;
    }
}

fn random_word(n: u32, w: u32, rng: &mut Rng) -> u64 {
    let mut x = 0u64;
    while x.count_ones() < w {
        x |= 1u64 << rng.below(n as usize);
    }
    x
}

fn parse_hex_code(text: &str, n: u32) -> Vec<u64> {
    let mut out = Vec::new();
    for line in text.lines() {
        let l = line.trim();
        if l.is_empty() || l.starts_with('$') || l.starts_with('#') {
            continue;
        }
        let tok = l.split_whitespace().next().unwrap();
        let v = u64::from_str_radix(tok, 16).unwrap_or_else(|_| panic!("not a hex word: {tok}"));
        assert!(n == 64 || v >> n == 0, "word {tok} is longer than n = {n}");
        out.push(v);
    }
    out
}

/// Hex digits per word, matching the width of the files in Brouwer's table.
fn to_hex(words: &[u64], n: u32) -> String {
    let width = ((n + 3) / 4) as usize;
    let mut s = String::from("$BASE=16\n");
    let mut sorted = words.to_vec();
    sorted.sort_unstable();
    for x in sorted {
        s.push_str(&format!("{x:0width$X}\n"));
    }
    s
}

/// Exact recount: weights, distinctness and every pair.
fn verify(words: &[u64], n: u32, d: u32, w: u32) -> Result<(), String> {
    let mut seen = HashSet::new();
    for &x in words {
        if x.count_ones() != w || (n < 64 && x >> n != 0) {
            return Err(format!("bad word {x:X}"));
        }
        if !seen.insert(x) {
            return Err(format!("duplicate {x:X}"));
        }
    }
    for i in 0..words.len() {
        for j in i + 1..words.len() {
            if (words[i] ^ words[j]).count_ones() < d {
                return Err(format!("distance too small: {:X} {:X}", words[i], words[j]));
            }
        }
    }
    Ok(())
}

struct Setup {
    n: u32,
    w: u32,
    m: usize,
    t: u32,
    seed: Vec<u64>,
    tenure: u64,
    temperature: f64,
}

struct Outcome {
    solved: Option<Vec<u64>>,
    best: u64,
    moves: u64,
}

fn search(s: &Setup, rng: &mut Rng, ctl: &Control, verbose: bool) -> Outcome {
    let words: Vec<u64> = s.seed.iter().copied().take(s.m).collect();
    // Grow from the seed: best of a few random words each time.
    let mut code = Code::new(words, s.t);
    while code.words.len() < s.m {
        let mut best = (u32::MAX, 0u64);
        for _ in 0..64 {
            let x = random_word(s.n, s.w, rng);
            let c = code.cost_of(x, usize::MAX);
            if c < best.0 {
                best = (c, x);
            }
        }
        code.push(best.1);
    }

    let m = code.words.len();
    let mut tabu: std::collections::HashMap<u64, u64> = std::collections::HashMap::new();
    let mut best_total = code.total;
    let mut best_words = code.words.clone();
    let mut since_best = 0u64;
    let mut moves = 0u64;
    let mut last_report = ctl.elapsed();
    let mut conflicted: Vec<usize> = Vec::with_capacity(m);

    while code.total > 0 {
        if moves % 64 == 0 && ctl.done() {
            break;
        }
        moves += 1;
        conflicted.clear();
        conflicted.extend((0..m).filter(|&i| code.score[i] > 0));
        // Best swap over a few conflicted words, then a Metropolis test, so
        // a forced bad move does not wreck a nearly finished code.
        let mut pick = (i64::MAX, 0u64, 0usize, 0u64);
        for _ in 0..3 {
            let i = conflicted[rng.below(conflicted.len())];
            let x = code.words[i];
            for a in (0..s.n).filter(|&b| x >> b & 1 == 1) {
                for z in (0..s.n).filter(|&b| x >> b & 1 == 0) {
                    let y = (x & !(1u64 << a)) | (1u64 << z);
                    let delta = code.cost_of(y, i) as i64 - code.score[i] as i64;
                    let banned = tabu.get(&y).map_or(false, |&until| until > moves);
                    if banned && code.total as i64 + delta >= best_total as i64 {
                        continue;
                    }
                    let tie = rng.next_u64();
                    if (delta, tie) < (pick.0, pick.1) {
                        pick = (delta, tie, i, y);
                    }
                }
            }
        }
        if pick.0 == i64::MAX {
            continue;
        }
        if pick.0 > 0 && !rng.chance((-(pick.0 as f64) / s.temperature).exp()) {
            since_best += 1;
            continue;
        }
        let (_, _, i, y) = pick;
        tabu.insert(code.words[i], moves + s.tenure + rng.below(s.tenure as usize + 1) as u64);
        code.replace(i, y);

        if code.total < best_total {
            best_total = code.total;
            best_words.copy_from_slice(&code.words);
            since_best = 0;
        } else {
            since_best += 1;
        }
        // Iterated local search: on a long stall go back to the best state
        // seen and shake a few conflicted words, instead of drifting.
        if since_best > 5_000 {
            since_best = 0;
            code = Code::new(best_words.clone(), s.t);
            for _ in 0..1 + rng.below(3) {
                let bad: Vec<usize> = (0..m).filter(|&i| code.score[i] > 0).collect();
                let j = if bad.is_empty() { rng.below(m) } else { bad[rng.below(bad.len())] };
                code.replace(j, random_word(s.n, s.w, rng));
            }
            tabu.clear();
        }
        if tabu.len() > 200_000 {
            tabu.retain(|_, until| *until > moves);
        }
        if verbose && ctl.elapsed() - last_report > 5.0 {
            last_report = ctl.elapsed();
            println!(
                "  [{:>6.0}s] moves {:>10}  conflict now {:>4}  best {:>4}",
                ctl.elapsed(),
                moves,
                code.total,
                best_total
            );
        }
    }
    Outcome {
        solved: if code.total == 0 { Some(code.words) } else { None },
        best: best_total.min(code.total),
        moves,
    }
}

fn main() {
    let args = Args::parse(USAGE);
    let n: u32 = args.req("n");
    let d: u32 = args.req("d");
    let w: u32 = args.req("w");
    let m: usize = args.req("m");
    if n == 0 || n > 64 || w == 0 || w > n || d % 2 == 1 || d == 0 || d / 2 > w {
        hunt::die(USAGE, "need 1 <= n <= 64, 1 <= w <= n and an even d with d/2 <= w");
    }
    let t = w - d / 2;
    let seed = match args.opt("seed") {
        Some(path) => {
            let text = fs::read_to_string(&path).unwrap_or_else(|e| hunt::die(USAGE, &format!("{path}: {e}")));
            let words = parse_hex_code(&text, n);
            if let Err(e) = verify(&words, n, d, w) {
                hunt::die(USAGE, &format!("seed is not a valid ({n},{d},{w}) code: {e}"));
            }
            println!("seed {path}: valid code with {} words", words.len());
            words
        }
        None => Vec::new(),
    };
    let setup = std::sync::Arc::new(Setup { n, w, m, t, seed, tenure: args.get("tenure", 25), temperature: args.get("temp", 0.5) });
    let time: f64 = args.get("time", 600.0);
    let threads: usize = args.get("threads", default_threads());
    let base: u64 = args.get("rng", unix_seconds());
    let out_dir: String = args.get("out", "results/cwc".to_string());

    println!("constant-weight code: A({n},{d},{w}) >= {m}?  {threads} threads, {time:.0}s budget");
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
    let moves: u64 = results.iter().map(|r| r.moves).sum();
    let best = results.iter().map(|r| r.best).min().unwrap_or(0);
    if let Some(words) = results.into_iter().find_map(|r| r.solved) {
        verify(&words, n, d, w).expect("search returned an invalid code");
        let name = format!("a{n}.{d}.{w}.{m}-{}.hex", unix_seconds());
        let path = write_result(&out_dir, &name, &to_hex(&words, n));
        println!("FOUND A({n},{d},{w}) >= {m} after {moves} moves in {:.1}s", ctl.elapsed());
        println!("wrote {}  (recount: every pair at distance >= {d})", path.display());
        println!("independent check: python verify/cwc.py {} --n {n} --d {d} --w {w}", path.display());
    } else {
        println!("no code in {:.0}s ({moves} moves); closest had excess overlap {best}", ctl.elapsed());
        std::process::exit(1);
    }
}

#[cfg(test)]
mod tests {
    use super::*;

    #[test]
    fn incremental_scores_match() {
        let mut rng = Rng::new(9);
        let words: Vec<u64> = (0..40).map(|_| random_word(20, 6, &mut rng)).collect();
        let mut c = Code::new(words, 2);
        for _ in 0..200 {
            let i = rng.below(40);
            c.replace(i, random_word(20, 6, &mut rng));
        }
        let fresh = Code::new(c.words.clone(), 2);
        assert_eq!(c.total, fresh.total);
        assert_eq!(c.score, fresh.score);
    }

    #[test]
    fn finds_known_optimal_codes() {
        // A(10,4,3) = 13, A(12,6,4) = 9, A(9,4,4) = 18 (all classical values)
        for (n, d, w, m) in [(10u32, 4u32, 3u32, 13usize), (12, 6, 4, 9), (9, 4, 4, 18)] {
            let s = Setup { n, w, m, t: w - d / 2, seed: vec![], tenure: 10, temperature: 0.5 };
            let ctl = Control::new(20.0);
            let out = search(&s, &mut Rng::new(2), &ctl, false);
            let words = out.solved.expect("should find a known small code");
            verify(&words, n, d, w).unwrap();
        }
    }

    #[test]
    fn hex_round_trip() {
        let words = vec![0b1011u64, 0b1110000, 0x3F];
        assert_eq!(parse_hex_code(&to_hex(&words, 12), 12).len(), 3);
    }
}
