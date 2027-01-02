# One step of the learning law, in Lean

[`Rigid.lean`](Rigid.lean) proves the rigidity step of [the paper](../../papers/learning-jump). Suppose `x a + y b = z (a + b)` holds for most pairs modulo a prime *p*. Then on every row, column and value with few failures, `x`, `y` and `z` are the true ones up to the obvious changes: `l*a + m`, `l*b + n` and `l*s + m + n`.

It uses only Lean's three standard axioms, and nothing is marked `sorry`. The rest of the paper's proof isn't in Lean.

```sh
lake exe cache get   # Mathlib's ready-built files, several GB once unpacked
lake build
```

CI doesn't run Lean, so this is one to run yourself.
