# How compact can a solid star be?

Measure how tightly a star is packed by C = GM/(Rc²). A black hole has C = 0.5, and a fluid star can't pass 0.444.

In 2022, [Alho, Natário, Pani and Raposo](https://arxiv.org/abs/2202.00043) found solid, elastic stars up to about 0.462 in which nothing travels faster than light. They conjectured that no such star can do better.

We prove two things:

1. **The conjectured maximum is too small.** One explicit star has C between 0.463915 and 0.463916.
2. **No such star reaches 0.4652.** The best proven ceiling before was 0.4815.

So the true maximum is now known to within 0.0013.

**[Read the paper (PDF, 8 pages)](star.pdf)** · [source](star.tex) · [the star's material](../../results/elastic-stars/causal-c0.4639.txt)

<p align="center"><img src="figure.png" width="720" alt="density, pressures and wave speeds from the centre of the star to its surface"></p>

## The star

At every depth, from the centre to the surface:

- every wave, in every direction, is slower than light and has a real speed
- the energy density is positive, and larger than every pressure
- no pressure is negative, and there is no horizon

The material can also be given an ordinary relaxed state, with no stress, without changing the star.

Two programs each prove this from scratch. They share no code and use different methods.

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

## The ceiling

Take any star of one uniform elastic material. Suppose its pressures are never negative and never above the energy density, and its sideways (shear) waves are no faster than light. Then **C < 0.4652**.

The idea: Einstein's equations for such a star boil down to three numbers that change from the centre outwards, and the material drops out of them. In that three-number space we draw an explicit surface, made from [28 coefficients](fence.json). A star past 0.4652 would have to cross it, and at every point of the surface the equations push the star back.

Without the speed-of-light rule, the best possible ceiling is 0.4815, by [Karageorgis and Stalker](https://arxiv.org/abs/0707.3632).

| program | numbers | result |
|---|---|---|
| [`check_fence.py`](check_fence.py) | 64-bit, always rounded outwards | no star crosses, 28,437 boxes, 3 s |
| [`check_fence_exact.py`](check_fence_exact.py) | whole numbers only, other formulas | no star crosses, 58,996 boxes, 15 s |

```sh
pip install numpy sympy
python check_fence.py
python check_fence_exact.py
python -m unittest test_fence
```

The tests re-derive the formulas, try 200,000 random states of matter against the surface, and make sure that damaged surfaces are refused. [`find_fence.py`](find_fence.py) shows how such surfaces are found. [`worst_case.py`](worst_case.py) shows that this method can't go below about 0.46516. Our [numerical search](../../problems/elastic-stars) over all materials levels off near 0.465.

## What this is not

- **Not a stable star.** The conjecture doesn't ask for stability, and we don't claim it. The ceiling holds for stable and unstable stars alike.
- **Not for spinning or lopsided stars**, or stars built from several materials.
- **Not a real substance.** The material is a mathematical example.
- **Not yet reviewed** by anyone outside this repo.
