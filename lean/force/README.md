# The maximum force in a star, in Lean

[`MaxForce.lean`](MaxForce.lean) proves the main limits of [the paper](../../papers/maximum-force), starting from the two equations that hold a star together. Units are *G* = *c* = 1.

| theorem | says |
|---|---|
| `max_force` | sideways pressure at most *k* × density ⇒ 4πr²p ≤ *k*/2 |
| `max_force_half`, `max_force_quarter` | the cases *k* = 1 and *k* = 1/2 |
| `max_force_trace` | pressures adding up to at most the density ⇒ 4πr²p ≤ 1/6 |
| `compactness` | how close such a star can be to a black hole |
| `body_example` | a real solution that meets the assumptions, so they aren't empty |

It uses only Lean's three standard axioms, and nothing is marked `sorry`. Not in Lean: that the limits can't be improved, the decimal constants, and the black hole case.

```sh
lake exe cache get   # Mathlib's ready-built files, several GB once unpacked
lake build
```

CI doesn't run Lean, so this is one to run yourself.
