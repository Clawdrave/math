# The magic square limits in Lean

In a multiplicative magic square every row, column and diagonal has the same product, and no number repeats. These files prove how small the largest number can be, for every size from 8 × 8 to 25 × 25. The [write-up](../../problems/multiplicative-magic#the-smallest-possible-largest-number) explains it in words.

| file | what's in it |
|---|---|
| [`MagicLimits.lean`](MagicLimits.lean) | the definition of a magic square, the general rule, and `lower_8` to `lower_25`: you can't go lower |
| [`MagicSquares.lean`](MagicSquares.lean) | our squares that reach the limit, and `limit_8` to `limit_17`: the limit is exact |
| [`MagicLarge.lean`](MagicLarge.lean) | the same for 18 × 18 to 25 × 25: `limit_18` to `limit_25`. Takes a few minutes |

Nothing is assumed: every theorem reports only Lean's three standard axioms, and nothing is marked `sorry`. The "can't go lower" half uses only the rows, so it also holds for squares whose columns and diagonals don't match.

```sh
lake exe cache get   # Mathlib's ready-built files, several GB once unpacked
lake build
```

CI doesn't run Lean. It does run [`verify/magic_limits.py`](../../verify/magic_limits.py), which checks the same reasons without it.
