# An elastic star past the conjectured limit

Measure how tightly a star is packed by C = GM/(Rc²). A black hole has C = 0.5, and a fluid star can't pass 0.444.

In 2022, [Alho, Natário, Pani and Raposo](https://arxiv.org/abs/2202.00043) found solid, elastic stars up to about 0.462 in which nothing travels faster than light. They conjectured that no such star can do better.

**We prove that one can: this star has C between 0.463915 and 0.463916.**

**[Read the paper (PDF, 6 pages)](star.pdf)** · [source](star.tex) · [the star's material](../../results/elastic-stars/causal-c0.4639.txt)

<p align="center"><img src="figure.png" width="720" alt="density, pressures and wave speeds from the centre of the star to its surface"></p>

## What is proved

At every depth, from the centre to the surface:

- every wave, in every direction, is slower than light and has a real speed
- the energy density is positive, and larger than every pressure
- no pressure is negative, and there is no horizon

The material can also be given an ordinary relaxed state, with no stress, without changing the star.

## How it is proved

Two programs each prove it from scratch. They share no code and use different methods.

| program | numbers | method | result |
|---|---|---|---|
| [`prove_star.py`](prove_star.py) | whole numbers only | polynomials with proved error bounds | 0.463915302 ≤ C ≤ 0.463915372 |
| [`check_star.rs`](check_star.rs) | 64-bit, always rounded outwards | Taylor steps that enclose the true star | 0.463911 ≤ C ≤ 0.463919 |

```sh
python prove_star.py ../../results/elastic-stars/causal-c0.4639.txt
rustc -O check_star.rs && ./check_star ../../results/elastic-stars/causal-c0.4639.txt
python -m unittest test_prove_star
```

Each takes about a minute. CI runs both on every push.

## How far can it go?

[Karageorgis and Stalker](https://arxiv.org/abs/0707.3632) proved that no star with these energy rules and no negative pressure can pass 0.4815. So the true limit for such elastic stars is between **0.4639** and **0.4815**. Our [numerical search](../../problems/elastic-stars) levels off near 0.465.

## What this is not

- **Not a stable star.** The conjecture doesn't ask for stability, and we don't claim it.
- **Not a real substance.** The material is a mathematical example.
- **Not yet reviewed** by anyone outside this repo.
