# The exact point at which modular addition becomes learnable

**[Read the paper (PDF, 6 pages)](jump.pdf)** · [Hexagon](https://hexagonmath.org/2701.01491) · [Zenodo](https://doi.org/10.5281/zenodo.25891836) · [source](jump.tex) · [one step checked in Lean](../../lean/learning)

The proof is complete on paper. **No mathematician has reviewed it yet,** and Lean has checked only one of its steps.

**Whose result is this?** Half of it was known first. [Shuyang Xu](https://zenodo.org/records/25266565) proved in October 2026 that 2.7538 is the point where the rest of a table starts to follow from the entries you've seen, along with the curve after it, and for many more kinds of table. We found it separately and learned of that paper on 2 January 2027. **The new half is that no learner of any kind can beat that curve.**

## In plain words

Clock arithmetic: pick a prime number *p*, and add two numbers so that the total wraps around at *p*. This is the classic test for "grokking", where an AI memorises for a long time and then suddenly understands.

Show a learner some random sums, written in symbols that mean nothing to it, and ask it to fill in the rest of the table. How many examples does the best possible learner need?

**2.7538 × *p* of them.** With fewer, even a perfect learner gets almost nothing right. Just past that point the best possible score jumps straight to 69%, then climbs along an exact curve.

<p align="center"><img src="../../assets/learning-jump.svg" width="640" alt="best possible accuracy jumps from 0 to 69 percent at 2.7538 examples per p; small networks need about 19 after a short training run"></p>

| examples ÷ *p* | 2.65 | 2.85 | 3.00 | 3.50 | 5.00 |
|---|--:|--:|--:|--:|--:|
| the law | 0% | 73.2% | 78.4% | 88.6% | 97.8% |
| computed exactly, *p* = 499 | 0.5% | 72.8% | 78.4% | 88.7% | 97.9% |

The law is exact as *p* grows. For a fixed *p* the jump is slightly blurred.

## Why it matters

It gives a ruler. At *p* = 97, small networks trained here needed about 20% of the table to reach 99%, or about 15% when trained ten times longer. A perfect learner needs about 6%.

## How it works

1. Every example is one equation. An answer can be worked out exactly when it follows from the equations seen.
2. Counting how far clues can spread through the table gives the most that can follow: the curve in the picture.
3. Below the jump, the equations are almost all independent, so nearly nothing follows from them. This is the hard part.
4. The total number of independent equations is fixed, and that leaves no room for anything but the curve. Up to here this is Xu's theorem, proved a different way.
5. **The new step:** the same count, done with information instead of equations, shows that no cleverer learner can beat the curve.

## What is and isn't checked

- **Checked in Lean:** the rigidity step. If nearly every entry is explained, the explanation is the true one.
- **Checked by computer, not proof:** the formula, against exact elimination, by three separate programs ([one](exact_check.rs), [two](../../verify/learning_jump.py), [three](reproduction)).
- **Proved on paper only:** everything else. It relies on published theorems, listed in the paper.
- **Limits:** it covers addition at a prime *p*, for learners that treat the symbols as meaningless. The network comparison is [one small experiment](reproduction), and it depends on how the network is trained.

Earlier work: [Xu's theorem](https://zenodo.org/records/25266565), which has the jump and the curve. Close to it: [rebuilding a whole group table](https://arxiv.org/abs/2612.23357) from random entries, and [which tables can be learned](https://arxiv.org/abs/2610.35036) from a fixed share. We found no earlier proof that no learner does better (searched 2 January 2027).
