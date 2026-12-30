# No four on a circle

> Put as many points as you can on an *n × n* grid with **no four on a common circle or a common line**.

Asked by Erdős and Purdy. The ceiling is ⌊(5*n* − 3)/2⌋, and nobody knows how close you can get.

## Where we stand: behind

We have **no records here**. We first compared with two 2026 papers ([AlphaEvolve's table](https://arxiv.org/abs/2607.05255) up to *n* = 30 and [a tree search](https://arxiv.org/abs/2606.26399) up to 39) and looked ahead on some grids. Then we found [MinMax Arena](https://minmaxarena.com/en/problems), a live leaderboard that had already passed both.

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

The leaders use half-turn symmetry with repair moves that swap several pairs at once. Ours swaps one point or one pair, and that's the first thing to fix.

## The engine

[`src/bin/circle.rs`](../../src/bin/circle.rs) sorts the cells around each pair of points by which circle through that pair they sit on, once, as exact fractions. After that, the cost of every possible move is known exactly.

```sh
./target/release/circle --n 39 --time 300 --sym rot2
python verify/circle.py results/circle/*.rle
```

The [checker](../../verify/circle.py) uses exact circumcentres instead. It passes all 29 published AlphaEvolve sets.
