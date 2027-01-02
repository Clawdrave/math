# Covering the cube with few lines

**[Read the paper (PDF, 4 pages)](covering-the-cube.pdf)** · [source](covering-the-cube.tex) · [Lean files](../../lean/covering)

**This theorem isn't ours.** [Ge, Shu and Xu](https://arxiv.org/abs/2608.03301) proved it in August 2026, in a stronger form. We missed their paper, and this page used to say the question was still open for four or more dimensions. What's here is a second proof, by a different method, with the main half checked in Lean.

## In plain words

Take a grid of points: a square, a cube, or the same thing in any number of dimensions. Pick a few of the points and draw every line through two of them. How few can you pick so that the lines hit every point of the grid?

In 1991 [Noga Alon](https://www.tau.ac.il/~nogaa/PDFS/lattice.pdf) found the answer up to one small extra factor, log *n*, and asked whether that factor is needed.

**It isn't, in any dimension.** [Ge, Shu and Xu](https://arxiv.org/abs/2608.03301) proved that in August 2026. [Ganz](https://hexagonmath.org/abs/2612.07591v1) gave another proof for 2 and 3 dimensions in December.

In *d* dimensions the answer grows like *n* to the power *d*(*d* − 1)/(2*d* − 1). In four dimensions that is *n*<sup>12/7</sup>.

## How this proof works

1. **Far from the walls,** split the grid into boxes of every shape, and give each box its own evenly spaced points. Big boxes need the most points, and the costs of smaller ones shrink fast enough to add up to a constant times the biggest.
2. **Near a wall,** boxes stop working. There, a fixed number of randomly shifted copies of one sparser pattern does the job. A short counting argument shows that a random shift rarely misses a point, so a few shifts together miss nothing.

The hard part was the second step. The counting argument is a few lines of ordinary algebra, and it replaced a much heavier theorem in our first draft.

## What is and isn't checked

- **Checked in Lean:** the upper half, that this few points are always enough, for every dimension from 2 and every grid size.
- **Not in Lean:** the other half, that you can't do better. That is Alon's 1991 theorem.
- **Not claimed:** a good value for the constant. It depends on the dimension, and the one in the proof is huge.
