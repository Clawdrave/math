# Covering the cube with lines, in Lean

Lean checks a proof one step at a time. These files prove that in every dimension *d* ≥ 2, the grid {1, …, *n*}<sup>*d*</sup> can be covered by the lines through at most *C* · *n*<sup>*d*(*d*−1)/(2*d*−1)</sup> of its points, where *C* depends only on *d*. The theorem is due to [Ge, Shu and Xu](https://arxiv.org/abs/2608.03301) (August 2026). The proof checked here is a different one, explained in [this paper](../../papers/covering-the-cube).

| file | what's in it |
|---|---|
| [`Defs.lean`](Defs.lean) | the definitions (`cube`, `OnLine`, `Covered`, `Dominates`, `t`) and the line lemma |
| [`Deep.lean`](Deep.lean) | points far from the walls: one box at a time |
| [`DeepAll.lean`](DeepAll.lean) | the same, added up over all boxes |
| [`Shift.lean`](Shift.lean) | the counting lemma: few directions are bad |
| [`Near.lean`](Near.lean) | points near a wall: a few shifted lattices are enough |
| [`NearAll.lean`](NearAll.lean) | the same, for every large *n* |
| [`Final.lean`](Final.lean) | the theorem, `upper_bound` |
| [`Sanity.lean`](Sanity.lean) | small checks that the definitions mean what they should |

```lean
theorem upper_bound (d : ℕ) (hd : 2 ≤ d) : ∃ C : ℝ, ∀ n : ℕ, 1 ≤ n →
    (t n d : ℝ) ≤ C * (n : ℝ) ^ ((d : ℝ) * (d - 1) / (2 * d - 1))
```

Nothing is assumed: `upper_bound` uses only Lean's three standard axioms, and nothing is marked `sorry`. The matching lower bound is Alon's from 1991 and isn't in these files.

```sh
lake exe cache get   # Mathlib's ready-built files, several GB once unpacked
lake build
```

CI doesn't run Lean, so this is one to run yourself.
