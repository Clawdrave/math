# Does nature have a maximum force?

Gravity comes with a natural unit of force, c⁴/G. That's about 1.2 × 10⁴⁴ newtons. In 2002 [Gibbons](https://doi.org/10.1023/A:1022370717626), and [Schiller](https://doi.org/10.1007/s10773-005-4835-2) separately, conjectured that **a quarter of it is the largest force there can be**.

One place to test that is inside a star, where the inner part pushes on the outer part with the force 4πr² × pressure. [Counterexamples](https://arxiv.org/abs/2102.01831) came in 2021. In 2026 [Hod](https://arxiv.org/abs/2607.23661) proved that this force can't exceed 2 units for ordinary matter. Neither says what the true maximum is.

We found it, for round stars that don't spin:

> If the sideways pressure is never more than *k* times the energy density, the force is at most ***k*/2** units, and no smaller number works.

So the conjectured quarter is **exactly right** when sideways pressure is at most half the energy density. If sideways pressure can go up to the full energy density, the limit is exactly **one half**.

**[Read the paper (PDF, 6 pages)](force.pdf)** · [source](force.tex) · [the Lean proof](../../lean/force)

<p align="center"><img src="figure.png" width="640" alt="force against compactness: one curve per kind of matter that no star can cross, with tops at 1/2, 0.448, 0.365 and 1/6, and the value 1/4 conjectured in 2002"></p>

| what the matter may do | earlier limit ([Hod](https://arxiv.org/abs/2607.23661)) | true maximum |
|---|---:|---:|
| sideways pressure up to *k* × energy density | none | ***k*/2** |
| no pressure above the energy density | 2 | **0.4481** |
| pressures add up to at most the energy density | 1 | **1/6** |
| fluid, pressure up to the energy density | 1 | **0.3648** |
| fluid, pressure up to a third of it, like light | 1/2 | **0.1139** |

All in units of c⁴/G. The limits also hold for matter around a black hole.

**A bonus:** ordinary matter in empty space can't be packed closer than 3.8% above its black hole radius, even if it's pulling inwards inside. That covers [gravastars](https://arxiv.org/abs/gr-qc/0505137), a proposed stand-in for black holes.

## The idea

One combination of mass, pressure and radius has a ceiling it can never pass. Whenever it gets above a certain value, Einstein's equations force it down again, whatever the matter does. The maximum force follows from that ceiling in one line.

## Check it

```sh
pip install sympy
python orbit_constants.py
python -m unittest test_force
```

Both take a few seconds. The first pins down the decimal constants with guaranteed error bounds. The second re-derives the formulas from Einstein's equations, tries to break every limit with 24,000 random stars, and builds stars that come within 0.001 of the limits.

The *k*/2 limit, the 1/6 limit and the general form of the bonus are also [checked in Lean](../../lean/force), starting from the equations of a star. The rest is proved on paper.

## What this is not

- **Not a maximum for every kind of force.** It's the force across a sphere inside a round, still star. The force across a slice through the middle [has no limit](https://arxiv.org/abs/2102.01831).
- **Not all new.** For stars with no tension anywhere, the limits 1/2, 0.4481 and 1/6 follow in one step from [a 2007 result of Karageorgis and Stalker](https://arxiv.org/abs/0707.3632). We haven't found anyone who took that step. The *k*/2 formula, tension, black holes, the fluid limits and the proof that the limits can't be improved are ours, as far as we know.
- **Not a claim that such stars exist.** The ones closest to the limits have a thin, heavy shell, and we don't ask whether they're stable.
- **Not yet reviewed** by anyone outside this repo.
