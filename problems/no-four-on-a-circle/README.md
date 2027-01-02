# No four on a circle

> Put as many points as you can on an *n × n* grid with **no four on a common circle or a common line**.

Asked by Erdős and Purdy. The ceiling is ⌊(5*n* − 3)/2⌋, and nobody knows how close you can get.

## Result

| *n* | best before us | ours | found |
|--:|--:|--:|:--|
| 49 | 91 ([MinMax Arena](https://minmaxarena.com/problems/no-four-on-a-circle), read 31 Dec 2026) | **[92](../../results/circle/n49-k92-rot2.rle)** | after 5 minutes of a graphics card run, 31 Dec 2026 |

![The 92-point board](../../assets/circle-49-92.svg)

The board looks the same after a half turn. Three separate checks pass: the [repo's checker](../../verify/circle.py), a determinant test on all 2,794,155 sets of four points, and an exact list of the circle or line through every three points. It was submitted on 1 Jan 2027, passed the site's own checker, and is the [current record on MinMax Arena](https://minmaxarena.com/problems/no-four-on-a-circle/p104-n49-v1).

## Everywhere else we're behind

Our first engine didn't get far. We first compared with two 2026 papers ([AlphaEvolve's table](https://arxiv.org/abs/2607.05255) up to *n* = 30 and [a tree search](https://arxiv.org/abs/2606.26399) up to 39) and looked ahead on some grids. Then we found [MinMax Arena](https://minmaxarena.com/en/problems), a live leaderboard that had already passed both.

| *n* | papers | MinMax Arena (30 Dec 2026) | ours |
|--:|--:|--:|--:|
| 15 | 29 | 29 | 29 |
| 20 | 38 | 39 | 38 |
| 30 | 55 | 58 | 55 |
| 36 | 65 | 68 | 65 |
| 37 | 66 | 71 | 67 |
| 38 | 68 | 72 | 69 |
| 39 | 69 | 74 | 70 |
| 40 | — | 76 | 72 |

The table shows that first engine. The record came from the second one.

## The engine behind the record

[`gpu/circle/`](../../gpu/circle) keeps the exact price of every possible swap, for every pair of opposite points, and updates those prices after each move instead of working them out again. It runs 16,384 searches side by side on a graphics card. Each one picks cheap swaps most of the time and a worse one now and then, and starts over when it gets stuck. It's written for Windows with OpenCL:

```sh
cd gpu/circle
rustc -O --edition 2021 main.rs -o circle-gpu.exe
mkdir out
./circle-gpu.exe 49 92 600 120 0.4 3 4000 16384 20 out
```

The numbers are grid size, points, seconds, seed, temperature, how long a move stays banned, moves without progress before a restart, searches, and steps per round.

## The first engine

[`src/bin/circle.rs`](../../src/bin/circle.rs) sorts the cells around each pair of points by which circle through that pair they sit on, once, as exact fractions. After that, the cost of every possible move is known exactly.

```sh
./target/release/circle --n 39 --time 300 --sym rot2
python verify/circle.py results/circle/*.rle
```

The [checker](../../verify/circle.py) uses exact circumcentres instead. It passes all 29 published AlphaEvolve sets.
