# No three in line

> Put as many points as you can on an *n × n* grid so that **no three lie on one straight line**, in any direction.

<p align="center"><img src="../../assets/ntil-104-192.svg" width="420" alt="192 points on a 104 by 104 grid, no three collinear"></p>

Each row holds at most two points, so *2n* is the ceiling. Dudeney posed the 8 × 8 case in 1906. Guy and Kelly conjectured in 1968 that *2n* stops being reachable on large grids, and that is still open.

## Why it's a good hunt for us

- **Anyone can check an answer.** A configuration either has a collinear triple or it doesn't. [`verify/ntil.py`](../../verify/ntil.py) checks 300 points in well under a second.
- **There's a live leaderboard.** [Thomas Prellberg's catalogue](https://thomasprellberg.github.io/ntil/) keeps the best configuration for every grid size, and its submission bot checks entries automatically.
- **The big grids are soft.** *2n* is now reached on every grid up to 90 × 90, but above that many sizes trail their neighbours by 8 or more points. Those cells have usually just been searched less.

## State of play (checked 30 Dec 2026)

| | |
|---|---|
| *2n* reached | every grid from 2 × 2 to 90 × 90; 91, 93, 95 and 99 still sit 8 points short |
| softest records found by [`tools/ntil_sweep.py`](../../tools/ntil_sweep.py) | 184, 104, 188, 140, 120 (defect 8 to 10 above their neighbours) |
| our results | see the [scoreboard](../../README.md#scoreboard) |

Sources: [Prellberg's catalogue](https://github.com/ThomasPrellberg/ntil) (records and the submission rules), [Flammenkamp's page](https://wwwhomes.uni-bielefeld.de/achim/no3in/readme.html) (history and symmetry classes) and [MathWorld](https://mathworld.wolfram.com/No-Three-in-a-LineProblem.html).

## How the search works

[`src/bin/ntil.rs`](../../src/bin/ntil.rs) runs a min-conflicts search over **symmetry orbits**. With quarter-turn symmetry (`rot4`) a move places four points at once, which shrinks the search space about fourfold, and most large records use that symmetry.

- `cost[c]` counts the chosen pairs whose line passes through cell `c`, so adding a point at `c` creates exactly `cost[c]` new triples. Adding or removing a point updates the table by walking only the lines through that point.
- A fast screen ranks every free orbit by its summed cost plus its occupancy of lines through the centre. Exact deltas are then computed for a shortlist of 24.
- **Plateau acceptance:** moves that go down or sideways are kept, and uphill moves only rarely (`--temp`). A tabu list stops the search cycling, and long stalls trigger a small kick.

```sh
cargo build --release
python tools/ntil_sweep.py --list                  # softest records, live from the catalogue
./target/release/ntil --n 104 --k 196 --time 900   # aim at one
python tools/fetch_seeds.py ntil 106               # or start from a published board...
./target/release/ntil --n 104 --k 196 --seed seeds/ntil/106.rle
python verify/ntil.py results/ntil/*.rle           # independent check
```

## Submitting a record

Prellberg's catalogue takes GitHub issues titled `[NTIL] n = 104` with one fenced `rle` block (see [its README](https://github.com/ThomasPrellberg/ntil)). A bot rechecks the entry and publishes it if it beats the stored bound. **Submitting is public and puts your GitHub name on the record**, so it's your call when and whether to do it.
