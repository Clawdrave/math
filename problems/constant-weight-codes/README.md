# Constant-weight codes

> How many binary words of length *n*, each with exactly *w* ones, can you pick so that every two differ in at least *d* places? That number is **A(n, d, w)**.

These codes are about error correction at heart, and they double as packings of *w*-sets. Since 1990 [Andries Brouwer's table](https://aeb.win.tue.nl/codes/Andw.html) has tracked the best known lower and upper bounds for thousands of *(n, d, w)*, and it still accepts improvements by email.

## Why it's a good hunt for us

- **The checks are trivial.** Every pair of words must be far enough apart. [`verify/cwc.py`](../../verify/cwc.py) checks a 1,000-word code in a blink.
- **There are thousands of open cells.** Many have a lower bound far below the upper bound, and a single extra codeword counts as a new record.
- **It's an active, friendly table.** Brouwer lists new codes under the finder's label within days.

**Honest caveat:** December 2026 brought a flood of AI-assisted submissions. More than 50 contributor labels cite 2026 emails, and one person alone sent 164 codes. Many cells are now well mined. [`tools/cwc_targets.py`](../../tools/cwc_targets.py) filters those out and ranks the rest. A wide gap often just means the *upper* bound is weak (the Johnson bound), so treat its ranking as a starting list, not a promise.

## State of play (checked 30 Dec 2026)

- Brouwer's table was last modified **29 Dec 2026, 18:43 GMT**.
- The softest unmined cells by gap are mostly at d = 10 with n = 27 to 32 (A(32,10,13), A(29,10,12), A(28,10,11) and so on), plus big d = 6 and d = 8 cells near n = 28. Run the target tool for the live list.
- Our results: see the [scoreboard](../../README.md#scoreboard).

## How the search works

[`src/bin/cwc.rs`](../../src/bin/cwc.rs) stores each word as a 64-bit mask. Two words of weight *w* are at distance ≥ *d* exactly when they share at most *w − d/2* ones, so the objective is the summed excess overlap.

- **Move:** swap one 1 and one 0 inside a conflicted word. That keeps the weight, and the best swap over three sampled words is taken.
- **Acceptance:** downhill moves always, uphill moves with probability *e^(−Δ/T)*. Recently removed words are tabu.
- **Iterated local search:** after a long stall it returns to the best state found and shakes one to three conflicted words.
- **Warm start:** `--seed` loads a published code. Ask for one more word than it has, and the engine adds the least-conflicting random word and repairs from there. Most 2026 improvements were found this way.

```sh
python tools/cwc_targets.py --top 30                   # where to look
python tools/fetch_seeds.py cwc d12/a26.12.11.42H      # a published code to grow
./target/release/cwc --n 26 --d 12 --w 11 --m 43 --seed seeds/cwc/a26.12.11.42H --time 1800
python verify/cwc.py results/cwc/a26.12.11.43-*.hex --n 26 --d 12 --w 11
```

## Submitting a record

Email the code file to Brouwer (address at the top of [the table](https://aeb.win.tue.nl/codes/Andw.html)). Contributors he lists asked to space out their emails, so batch your results. Sending is your decision: it's public, and your name goes in the table.
