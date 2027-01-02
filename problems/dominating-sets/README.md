# Geometric dominating sets

> Put as **few** points as you can on an *n × n* grid so that **every cell is on a straight line through two of them** (or is one of them).

<p align="center"><img src="../../assets/dominating.svg" width="420" alt="a dominating set drawn as gold dots"></p>

It's no-three-in-line turned inside out: instead of dodging lines, you want a handful of points whose lines sweep up the whole board. Erdős and Purdy asked how fast the minimum *D(n)* grows. [Ge, Shu and Xu](https://arxiv.org/abs/2608.03301) pinned the growth at *n*<sup>2/3</sup> in August 2026. The first construction with a stated constant ([Ganz](https://hexagonmath.org/abs/2612.07591v1), December) only overtakes the simple 2⌈*n*/2⌉ one when *n* is in the hundreds of thousands. For grids you could draw, computer search is the only source of good answers.

## A theorem for every grid

*D(n)* ≤ **64** *n*<sup>2/3</sup> for every *n*. The best published constant we found is 1100 ([Ganz, Dec 2026](https://hexagonmath.org/abs/2612.07591v1)). [Lean](../../lean/dominating) has checked the proof, taking one published 1976 theorem about primes as given. Without it, Lean gets 240.

There's also a computer-assisted result: **fewer than *n* points are enough on every grid from *n* = 16 up.** That one isn't in Lean.

[Read the proof](theorem.md). No mathematician has reviewed it yet.

**More dimensions:** the same question for cubes and beyond was settled by [Ge, Shu and Xu](https://arxiv.org/abs/2608.03301). We have [a second proof](../../papers/covering-the-cube), checked in Lean.

## State of play (checked 30 Dec 2026)

| source | what it gives |
|---|---|
| [Mathar 2008](https://arxiv.org/abs/0811.2434) | upper bounds at 44 sizes up to *n* = 111 |
| [Aichholzer, Eppstein, Hainzl 2023](https://arxiv.org/abs/2203.13170) | exact values for *n* ≤ 12, the 2⌈*n*/2⌉ construction, some bounds up to 36 |
| [Zhang, Zhuang, Wang, Kaplan 2026](https://arxiv.org/abs/2606.26399) | tree search up to *n* = 96, about 0.95*n* points |
| [Ge, Shu, Xu, Aug 2026](https://arxiv.org/abs/2608.03301) | the growth rate in every dimension, with no stated constant |
| [Ganz, Dec 2026](https://hexagonmath.org/pdf/2612.07591v1) | the growth rate with a constant, 1100; for computed bounds it cites Mathar and Zhang et al. |

There's no live leaderboard for this one that we could find, so "published" means the best of those papers. [`tools/cover_table.py`](../../tools/cover_table.py) makes that baseline as strong as it can: it also applies Mathar's extension rules and the 2⌈*n*/2⌉ construction. The Zhang et al. numbers aren't tabulated, so [`published.json`](published.json) has them read from the vector data of their figure. That reading reproduces the values the paper does print.

These are **upper bounds**. Nothing here says a smaller set doesn't exist.

## Results

**Better than every published bound we found on 89 grid sizes, including every size from 30 to 111**, and equal on 8. Bold marks an improvement. On eight small grids (7 to 13, and 15) our runs came out worse, so those aren't kept.

| *n* | published | ours | | *n* | published | ours | | *n* | published | ours | | *n* | published | ours |
|--:|--:|--:|---|--:|--:|--:|---|--:|--:|--:|---|--:|--:|--:|
| 14 | 12 | 12 | | 40 | 36 | **28** | | 65 | 58 | **48** | | 90 | 84 | **60** |
| 16 | 12 | 12 | | 41 | 33 | **31** | | 66 | 59 | **48** | | 91 | 80 | **60** |
| 17 | 14 | **12** | | 42 | 36 | **32** | | 67 | 62 | **48** | | 92 | 83 | **60** |
| 18 | 15 | **12** | | 43 | 36 | **32** | | 68 | 60 | **48** | | 93 | 84 | **60** |
| 19 | 16 | 16 | | 44 | 36 | **32** | | 69 | 63 | **48** | | 94 | 84 | **60** |
| 20 | 16 | 16 | | 45 | 39 | **32** | | 70 | 64 | **52** | | 95 | 87 | **60** |
| 21 | 16 | 16 | | 46 | 40 | **32** | | 71 | 63 | **52** | | 96 | 88 | **60** |
| 22 | 18 | **16** | | 47 | 43 | **36** | | 72 | 66 | **52** | | 97 | 91 | **60** |
| 23 | 19 | **18** | | 48 | 44 | **36** | | 73 | 67 | **52** | | 98 | 92 | **64** |
| 24 | 20 | 20 | | 49 | 44 | **37** | | 74 | 68 | **52** | | 99 | 95 | **68** |
| 25 | 21 | **20** | | 50 | 41 | **36** | | 75 | 71 | **52** | | 100 | 96 | **68** |
| 26 | 20 | 20 | | 51 | 41 | **40** | | 76 | 68 | **52** | | 101 | 99 | **72** |
| 27 | 23 | **20** | | 52 | 44 | **40** | | 77 | 71 | **53** | | 102 | 90 | **72** |
| 28 | 23 | **22** | | 53 | 45 | **40** | | 78 | 72 | **56** | | 103 | 93 | **76** |
| 29 | 24 | 24 | | 54 | 48 | **40** | | 79 | 72 | **56** | | 104 | 94 | **72** |
| 30 | 25 | **24** | | 55 | 48 | **40** | | 80 | 75 | **56** | | 105 | 97 | **72** |
| 31 | 25 | **20** | | 56 | 51 | **40** | | 81 | 69 | **56** | | 106 | 98 | **72** |
| 32 | 26 | **24** | | 57 | 52 | **40** | | 82 | 72 | **56** | | 107 | 101 | **76** |
| 33 | 27 | **24** | | 58 | 52 | **41** | | 83 | 72 | **56** | | 108 | 102 | **76** |
| 34 | 28 | **24** | | 59 | 55 | **41** | | 84 | 75 | **60** | | 109 | 105 | **76** |
| 35 | 28 | **26** | | 60 | 56 | **44** | | 85 | 76 | **60** | | 110 | 106 | **76** |
| 36 | 28 | **26** | | 61 | 52 | **44** | | 86 | 79 | **60** | | 111 | 100 | **76** |
| 37 | 30 | **28** | | 62 | 55 | **44** | | 87 | 80 | **60** | | | | |
| 38 | 32 | **28** | | 63 | 56 | **44** | | 88 | 83 | **60** | | | | |
| 39 | 34 | **28** | | 64 | 55 | **44** | | 89 | 84 | **60** | | | | |

Eight more sets cover sizes past the published tables: 117 (92 points), 124 (96), 128 (104), 134 (108), 141 (124), 147 (124), 156 (128) and 165 (141). They fill in the small sizes for the theorem.

## How the search works

[`src/bin/cover.rs`](../../src/bin/cover.rs) anneals over **symmetry orbits**, mostly with the full symmetry of the square (`d4`).

- `lines[o]` counts the lines through chosen pairs that hit orbit `o`. The energy is the number of cells nothing hits. A move swaps one or two orbits.
- The board is always symmetric, so lines are drawn from just one point of the moving orbit. That's up to eight times less work.
- **Cropping.** Good sets huddle in the middle of the board. If they fit inside a smaller grid, they cover that one too. [`tools/cover_crop.py`](../../tools/cover_crop.py) passes every set down this way (files named `from97` came from the 97 grid).

```sh
./target/release/cover --n 96 --k 60 --time 60             # shrink from 60 points
./target/release/cover --n 40 --k 36 --complete            # the no-three-in-line version
python tools/cover_table.py                                # ours against published
python verify/cover.py results/dominating/*.rle            # independent check
```

## The harder cousin

A **complete set** also bans three chosen points in a line, which makes it a smallest no-three-in-line board you can't add to. Short runs with `--complete` tied published values at *n* = 8, 40 and 56 and beat nothing.
