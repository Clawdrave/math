//! Shared pieces for the search engines: a small fast RNG, argument
//! parsing, run timing and output helpers. No external crates, so a
//! fresh clone builds offline in seconds.

use std::collections::HashMap;
use std::fs;
use std::path::{Path, PathBuf};
use std::sync::atomic::{AtomicBool, Ordering};
use std::sync::Arc;
use std::time::{Duration, Instant, SystemTime, UNIX_EPOCH};

/// xoshiro256** seeded through splitmix64.
#[derive(Clone)]
pub struct Rng {
    s: [u64; 4],
}

impl Rng {
    pub fn new(seed: u64) -> Self {
        let mut z = seed;
        let mut next = || {
            z = z.wrapping_add(0x9E37_79B9_7F4A_7C15);
            let mut x = z;
            x = (x ^ (x >> 30)).wrapping_mul(0xBF58_476D_1CE4_E5B9);
            x = (x ^ (x >> 27)).wrapping_mul(0x94D0_49BB_1331_11EB);
            x ^ (x >> 31)
        };
        Rng { s: [next(), next(), next(), next()] }
    }

    #[inline]
    pub fn next_u64(&mut self) -> u64 {
        let r = self.s[1].wrapping_mul(5).rotate_left(7).wrapping_mul(9);
        let t = self.s[1] << 17;
        self.s[2] ^= self.s[0];
        self.s[3] ^= self.s[1];
        self.s[1] ^= self.s[2];
        self.s[0] ^= self.s[3];
        self.s[2] ^= t;
        self.s[3] = self.s[3].rotate_left(45);
        r
    }

    /// Uniform in 0..n (n > 0).
    #[inline]
    pub fn below(&mut self, n: usize) -> usize {
        ((self.next_u64() as u128 * n as u128) >> 64) as usize
    }

    /// Uniform in [0, 1).
    #[inline]
    pub fn unit(&mut self) -> f64 {
        (self.next_u64() >> 11) as f64 * (1.0 / (1u64 << 53) as f64)
    }

    #[inline]
    pub fn chance(&mut self, p: f64) -> bool {
        self.unit() < p
    }
}

/// `--key value` / `--flag` command line, nothing fancier.
pub struct Args {
    map: HashMap<String, String>,
    usage: &'static str,
}

impl Args {
    pub fn parse(usage: &'static str) -> Self {
        let mut map = HashMap::new();
        let raw: Vec<String> = std::env::args().skip(1).collect();
        let mut i = 0;
        while i < raw.len() {
            let a = &raw[i];
            if a == "-h" || a == "--help" {
                println!("{usage}");
                std::process::exit(0);
            }
            let Some(key) = a.strip_prefix("--") else {
                die(usage, &format!("unexpected argument `{a}`"));
            };
            if i + 1 < raw.len() && !raw[i + 1].starts_with("--") {
                map.insert(key.to_string(), raw[i + 1].clone());
                i += 2;
            } else {
                map.insert(key.to_string(), "true".to_string());
                i += 1;
            }
        }
        Args { map, usage }
    }

    pub fn req<T: std::str::FromStr>(&self, key: &str) -> T {
        match self.map.get(key) {
            Some(v) => v
                .parse()
                .unwrap_or_else(|_| die(self.usage, &format!("bad value for --{key}: `{v}`"))),
            None => die(self.usage, &format!("missing --{key}")),
        }
    }

    pub fn get<T: std::str::FromStr>(&self, key: &str, default: T) -> T {
        match self.map.get(key) {
            Some(v) => v
                .parse()
                .unwrap_or_else(|_| die(self.usage, &format!("bad value for --{key}: `{v}`"))),
            None => default,
        }
    }

    pub fn opt(&self, key: &str) -> Option<String> {
        self.map.get(key).cloned()
    }

    pub fn flag(&self, key: &str) -> bool {
        self.map.contains_key(key)
    }
}

pub fn die(usage: &str, msg: &str) -> ! {
    eprintln!("error: {msg}\n\n{usage}");
    std::process::exit(2);
}

pub fn unix_seconds() -> u64 {
    SystemTime::now().duration_since(UNIX_EPOCH).map(|d| d.as_secs()).unwrap_or(0)
}

/// Shared run control for worker threads: a deadline and a stop flag
/// that the first successful thread raises.
#[derive(Clone)]
pub struct Control {
    pub stop: Arc<AtomicBool>,
    pub start: Instant,
    pub limit: Duration,
}

impl Control {
    pub fn new(seconds: f64) -> Self {
        Control {
            stop: Arc::new(AtomicBool::new(false)),
            start: Instant::now(),
            limit: Duration::from_secs_f64(seconds.max(0.0)),
        }
    }

    pub fn done(&self) -> bool {
        self.stop.load(Ordering::Relaxed) || self.start.elapsed() >= self.limit
    }

    pub fn finish(&self) {
        self.stop.store(true, Ordering::Relaxed);
    }

    pub fn elapsed(&self) -> f64 {
        self.start.elapsed().as_secs_f64()
    }
}

/// Writes `contents` to `dir/name`, creating the folder, and returns the path.
pub fn write_result(dir: &str, name: &str, contents: &str) -> PathBuf {
    let dir = Path::new(dir);
    fs::create_dir_all(dir).expect("cannot create output folder");
    let path = dir.join(name);
    fs::write(&path, contents).expect("cannot write result");
    path
}

/// Number of worker threads to use when `--threads` is not given.
pub fn default_threads() -> usize {
    std::thread::available_parallelism().map(|n| n.get()).unwrap_or(4).saturating_sub(1).max(1)
}

/// Runs `work(thread_index, seed)` on `threads` threads and returns
/// every thread's result.
pub fn run_threads<T, F>(threads: usize, base_seed: u64, work: F) -> Vec<T>
where
    T: Send + 'static,
    F: Fn(usize, u64) -> T + Send + Sync + 'static,
{
    let work = Arc::new(work);
    let handles: Vec<_> = (0..threads)
        .map(|t| {
            let w = Arc::clone(&work);
            let seed = base_seed ^ (0xA076_1D64_78BD_642F_u64.wrapping_mul(t as u64 + 1));
            std::thread::spawn(move || w(t, seed))
        })
        .collect();
    handles.into_iter().map(|h| h.join().expect("worker panicked")).collect()
}

pub fn gcd(mut a: i64, mut b: i64) -> i64 {
    a = a.abs();
    b = b.abs();
    while b != 0 {
        let t = a % b;
        a = b;
        b = t;
    }
    a
}

pub fn parse_rle(text: &str) -> (usize, Vec<(i64, i64)>) {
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

pub fn to_rle(n: usize, pts: &[usize]) -> String {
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

#[cfg(test)]
mod tests {
    use super::*;

    #[test]
    fn rng_below_stays_in_range() {
        let mut r = Rng::new(7);
        for n in [1usize, 2, 3, 10, 1000] {
            for _ in 0..1000 {
                assert!(r.below(n) < n);
            }
        }
    }

    #[test]
    fn gcd_works() {
        assert_eq!(gcd(12, -18), 6);
        assert_eq!(gcd(0, 5), 5);
        assert_eq!(gcd(7, 0), 7);
    }
}
