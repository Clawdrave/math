# The dominating set theorem in Lean

Lean checks a proof one step at a time. These files prove that *n × n* grids never need more than 64 *n*<sup>2/3</sup> points for their lines to cover every cell. The [write-up](../../problems/dominating-sets/theorem.md) explains it in words.

| file | what's in it |
|---|---|
| [`Core.lean`](Core.lean) | the key lemma: cells away from the corners are on a line through two array points |
| [`Main.lean`](Main.lean) | the definitions (`grid`, `OnLine`, `Covered`, `Dominates`, `D`) and the array-plus-corners step |
| [`Gaps.lean`](Gaps.lean) | primes that are close enough together, and the statement of Schoenfeld's theorem |
| [`Final.lean`](Final.lean) | `dominating_240` and `dominating_64` |
| [`Sanity.lean`](Sanity.lean) | small checks that the definitions mean what they should |

- `dominating_240` assumes nothing.
- `dominating_64` takes one published theorem as a hypothesis, because Mathlib doesn't have it: for *x* ≥ 2,010,760 there is a prime between *x* and *x* + *x*/16597 ([Schoenfeld 1976](https://www.ams.org/mcom/1976-30-134/S0025-5718-1976-0457374-X/)).

Both report only Lean's three standard axioms, and nothing is marked `sorry`.

```sh
lake exe cache get   # Mathlib's ready-built files, several GB once unpacked
lake build
```

CI doesn't run Lean, so this is one to run yourself.
