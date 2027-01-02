# No three in line

> Put as many points as you can on an *n × n* grid so that **no three lie on one straight line**, in any direction.

<p align="center"><img src="../../assets/ntil-221-396.svg" width="420" alt="396 points on a 221 by 221 grid, no three collinear"></p>

Each row holds at most two points, so *2n* is the ceiling. Dudeney posed the 8 × 8 case in 1906. Guy and Kelly conjectured in 1968 that *2n* stops being reachable on large grids, and that is still open.

## Why it's a good hunt for us

- **Anyone can check an answer.** A configuration either has a collinear triple or it doesn't. [`verify/ntil.py`](../../verify/ntil.py) checks 300 points in well under a second.
- **There's a live leaderboard.** [Thomas Prellberg's catalogue](https://thomasprellberg.github.io/ntil/) keeps the best configuration for every grid size, and its submission bot checks entries automatically.
- **Above 90 × 90 there is room.** *2n* is reached on every grid up to 90 × 90, but not yet on most bigger ones.

## Results

**138 boards with more points than the best known**, for grids from 207 to 600. Because a board also fits on every larger grid, they improve the bound at more than 270 sizes. Most gain 4 points, the best gain 12.

"Known" is the bound in Prellberg's catalogue when we checked it on 31 Dec 2026 (1 Jan 2027 for 597 and 600). It already counts two easy ways to reuse a board: adding empty rows and columns around a smaller one, and cutting a corner out of a bigger one. This catalogue changes most days, so check it before quoting a number.

| *n* | known | ours | gain | | *n* | known | ours | gain | | *n* | known | ours | gain |
|--:|--:|--:|--:|---|--:|--:|--:|--:|---|--:|--:|--:|--:|
| 207 | 370 | **372** | +2 | | 327 | 568 | **576** | +8 | | 452 | 780 | **784** | +4 |
| 213 | 379 | **380** | +1 | | 332 | 580 | **584** | +4 | | 455 | 784 | **788** | +4 |
| 214 | 380 | **384** | +4 | | 334 | 584 | **588** | +4 | | 457 | 788 | **792** | +4 |
| 217 | 384 | **388** | +4 | | 337 | 588 | **592** | +4 | | 460 | 792 | **796** | +4 |
| 221 | 392 | **396** | +4 | | 339 | 592 | **596** | +4 | | 463 | 796 | **800** | +4 |
| 223 | 396 | **400** | +4 | | 342 | 596 | **600** | +4 | | 465 | 800 | **804** | +4 |
| 226 | 400 | **404** | +4 | | 344 | 596 | **604** | +8 | | 467 | 800 | **808** | +8 |
| 228 | 404 | **408** | +4 | | 346 | 600 | **608** | +8 | | 470 | 804 | **812** | +8 |
| 230 | 408 | **412** | +4 | | 349 | 608 | **612** | +4 | | 472 | 812 | **816** | +4 |
| 233 | 412 | **416** | +4 | | 351 | 612 | **616** | +4 | | 477 | 820 | **824** | +4 |
| 235 | 416 | **420** | +4 | | 354 | 616 | **620** | +4 | | 479 | 824 | **828** | +4 |
| 238 | 420 | **424** | +4 | | 356 | 616 | **624** | +8 | | 482 | 828 | **832** | +4 |
| 242 | 430 | **432** | +2 | | 359 | 620 | **628** | +8 | | 484 | 828 | **836** | +8 |
| 244 | 435 | **436** | +1 | | 364 | 632 | **636** | +4 | | 487 | 836 | **840** | +4 |
| 249 | 440 | **444** | +4 | | 366 | 632 | **640** | +8 | | 489 | 836 | **844** | +8 |
| 251 | 444 | **448** | +4 | | 368 | 640 | **644** | +4 | | 492 | 844 | **848** | +4 |
| 254 | 450 | **452** | +2 | | 370 | 640 | **648** | +8 | | 494 | 848 | **852** | +4 |
| 258 | 456 | **460** | +4 | | 373 | 644 | **652** | +8 | | 509 | 875 | **876** | +1 |
| 261 | 459 | **464** | +5 | | 375 | 648 | **656** | +8 | | 519 | 888 | **892** | +4 |
| 263 | 464 | **468** | +4 | | 377 | 652 | **660** | +8 | | 521 | 892 | **896** | +4 |
| 266 | 468 | **472** | +4 | | 380 | 656 | **664** | +8 | | 523 | 894 | **900** | +6 |
| 268 | 472 | **476** | +4 | | 382 | 656 | **668** | +12 | | 528 | 904 | **908** | +4 |
| 270 | 476 | **480** | +4 | | 385 | 664 | **672** | +8 | | 531 | 904 | **912** | +8 |
| 273 | 478 | **484** | +6 | | 387 | 672 | **676** | +4 | | 533 | 908 | **916** | +8 |
| 275 | 478 | **488** | +10 | | 391 | 676 | **680** | +4 | | 536 | 916 | **920** | +4 |
| 277 | 482 | **492** | +10 | | 392 | 680 | **684** | +4 | | 538 | 920 | **924** | +4 |
| 280 | 490 | **496** | +6 | | 395 | 680 | **688** | +8 | | 543 | 928 | **932** | +4 |
| 282 | 496 | **500** | +4 | | 397 | 684 | **692** | +8 | | 545 | 932 | **936** | +4 |
| 284 | 500 | **504** | +4 | | 399 | 688 | **696** | +8 | | 550 | 940 | **944** | +4 |
| 287 | 504 | **508** | +4 | | 402 | 696 | **700** | +4 | | 555 | 948 | **952** | +4 |
| 289 | 504 | **512** | +8 | | 406 | 704 | **708** | +4 | | 558 | 952 | **956** | +4 |
| 292 | 512 | **516** | +4 | | 409 | 708 | **712** | +4 | | 560 | 956 | **960** | +4 |
| 294 | 517 | **520** | +3 | | 412 | 712 | **716** | +4 | | 563 | 960 | **964** | +4 |
| 296 | 518 | **524** | +6 | | 415 | 716 | **720** | +4 | | 565 | 964 | **968** | +4 |
| 299 | 524 | **528** | +4 | | 416 | 720 | **724** | +4 | | 567 | 968 | **972** | +4 |
| 301 | 528 | **532** | +4 | | 419 | 720 | **728** | +8 | | 570 | 972 | **976** | +4 |
| 303 | 528 | **536** | +8 | | 421 | 728 | **732** | +4 | | 572 | 976 | **980** | +4 |
| 306 | 536 | **540** | +4 | | 423 | 732 | **736** | +4 | | 577 | 984 | **988** | +4 |
| 308 | 536 | **544** | +8 | | 426 | 736 | **740** | +4 | | 580 | 988 | **992** | +4 |
| 310 | 540 | **548** | +8 | | 435 | 752 | **756** | +4 | | 585 | 996 | **1000** | +4 |
| 313 | 540 | **552** | +12 | | 438 | 756 | **760** | +4 | | 587 | 1000 | **1004** | +4 |
| 315 | 544 | **556** | +12 | | 440 | 760 | **764** | +4 | | 590 | 1000 | **1008** | +8 |
| 318 | 556 | **560** | +4 | | 443 | 764 | **768** | +4 | | 592 | 1008 | **1012** | +4 |
| 320 | 556 | **564** | +8 | | 445 | 768 | **772** | +4 | | 595 | 1012 | **1016** | +4 |
| 322 | 560 | **568** | +8 | | 447 | 772 | **776** | +4 | | 597 | 1020 | **1032** | +12 |
| 325 | 560 | **572** | +12 | | 450 | 776 | **780** | +4 | | 600 | 1032 | **1036** | +4 |

These are the best boards **we know of**, not proof that more points are impossible.

**Accepted into the catalogue on 31 Dec 2026:** [275 × 275 with 488](https://github.com/ThomasPrellberg/ntil/issues/701), [310 × 310 with 548](https://github.com/ThomasPrellberg/ntil/issues/702), [322 × 322 with 568](https://github.com/ThomasPrellberg/ntil/issues/703), [344 × 344 with 604](https://github.com/ThomasPrellberg/ntil/issues/704), [370 × 370 with 648](https://github.com/ThomasPrellberg/ntil/issues/705), [377 × 377 with 660](https://github.com/ThomasPrellberg/ntil/issues/706). Its bot checks every board itself. The other 132 were [accepted together](https://github.com/ThomasPrellberg/ntil/pull/727) on 2 Jan 2027. That day, all 138 were the best boards listed for their sizes.

## State of play (checked 31 Dec 2026)

| | |
|---|---|
| *2n* reached | every grid from 2 × 2 to 90 × 90 |
| softest bounds | run [`tools/ntil_sweep.py --list`](../../tools/ntil_sweep.py), it reads the live catalogue |

Sources: [Prellberg's catalogue](https://github.com/ThomasPrellberg/ntil) (records and the submission rules), [Flammenkamp's page](https://wwwhomes.uni-bielefeld.de/achim/no3in/readme.html) (history and symmetry classes) and [MathWorld](https://mathworld.wolfram.com/No-Three-in-a-LineProblem.html).

## How the search works

All the boards above look the same after a quarter turn, and they were found with [`src/bin/ntil4.rs`](../../src/bin/ntil4.rs). It uses the same idea as the general search below, but turning a line gives another line, so it only walks a quarter of them and stores one number for every four cells. That makes over 20 times more moves per second. The boards took about 45 minutes on 14 cores.

The general search:

[`src/bin/ntil.rs`](../../src/bin/ntil.rs) runs a min-conflicts search over **symmetry orbits**. With quarter-turn symmetry (`rot4`) a move places four points at once, which shrinks the search space about fourfold, and most large records use that symmetry.

- `cost[c]` counts the chosen pairs whose line passes through cell `c`, so adding a point at `c` creates exactly `cost[c]` new triples. Adding or removing a point updates the table by walking only the lines through that point.
- A fast screen ranks every free orbit by its summed cost plus its occupancy of lines through the centre. Exact deltas are then computed for a shortlist of 24.
- **Plateau acceptance:** moves that go down or sideways are kept, and uphill moves only rarely (`--temp`). A tabu list stops the search cycling, and long stalls trigger a small kick.

```sh
cargo build --release
python tools/ntil_sweep.py --list                  # softest bounds, live from the catalogue
./target/release/ntil4 --n 222 --k 396 --time 300  # aim at one
python tools/fetch_seeds.py ntil 106               # or start from a published board...
./target/release/ntil --n 104 --k 204 --seed seeds/ntil/106.rle
python verify/ntil.py results/ntil/*.rle           # independent check
```

## Submitting a record

Prellberg's catalogue takes GitHub issues titled `[NTIL] n = 104` with one fenced `rle` block (see [its README](https://github.com/ThomasPrellberg/ntil)). A bot rechecks the entry and publishes it if it beats the stored bound. **Submitting is public and puts your GitHub name on the record**, so it's your call when and whether to do it.
