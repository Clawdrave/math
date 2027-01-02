# How close can a star get to being a black hole?

Measure how tightly a star is packed by C = GM/(Rc²). A black hole has C = 0.5. A star made of ordinary fluid can't pass 4/9 = 0.444.

Solid, elastic stars can. In 2022, [Alho, Natário, Pani and Raposo](https://arxiv.org/abs/2202.00043) found elastic stars up to C ≈ 0.462 in which nothing travels faster than light. They conjectured that this is the maximum for *any* physically admissible static elastic object.

**This star has C = 0.4639, so the conjectured maximum is too small.** That is [proved](../../papers/elastic-star), with guaranteed error bounds. We also [proved](../../papers/elastic-star#the-ceiling) that no such star reaches **0.4652**, so the true maximum is known to within 0.0013. This page is about how the star was found.

| | C |
|---|--:|
| best published, and conjectured maximum | 0.462 |
| the same family, searched again here | 0.4622 |
| **[this star](../../results/elastic-stars/causal-c0.4639.txt)** | **0.4639** |
| best over all elastic materials at once (numerical) | about 0.465 |
| **[proven ceiling](../../papers/elastic-star#the-ceiling)** for all of them | **0.4652** |

## The material

Let n₁, n₂, n₃ be the compressions along three perpendicular directions, zᵢ = nᵢ² − 1, and E₁, E₂, E₃ the elementary symmetric functions of z₁, z₂, z₃. The energy density, up to an overall scale, is

```text
1 + 0.9104 E1 - 0.0013 E1^2 + 0.2361 E2 + 0.0369 E1^3 + 0.0878 E1 E2 - 1.6057 E3
  + 0.0428 E1^4 - 0.0064 E1^2 E2 - 1.0928 E2^2 + 1.2426 E1 E3
```

The centre of the star is the state n₁ = n₂ = n₃ = 1.

## What was checked

| everywhere in the star | value | rule |
|---|--:|---|
| fastest wave in any direction, speed²/c² | 0.9971 | below 1 |
| slowest wave, speed² | 0.0249 | above 0 |
| largest pressure ÷ energy density | 0.9954 | at most 1 |
| pressures | not negative | |
| resistance to squeezing at the centre | positive | positive |

Three programs agree: the [search](search_explicit.rs), a [checker in plain Python](../../verify/elastic_star.py) that CI runs on every push, and a [checker](check_sympy.py) that takes every derivative by computer algebra. The paper tests waves along two directions. We test every direction, which is stricter.

```sh
python verify/elastic_star.py results/elastic-stars/causal-c0.4639.txt
rustc -O problems/elastic-stars/search_explicit.rs && ./search_explicit c 4 600 30 0.005
```

## How far can it go?

[`search_all_materials.rs`](search_all_materials.rs) doesn't try one material after another. It lets the material vary freely at every depth and keeps only the physical rules, which covers all elastic materials at once. It levels off near **0.465**, just under the proven ceiling of 0.4652. If the star must also survive a small push, it levels off near **0.395**, barely above the [0.3944](https://github.com/OpenRSI-Foundation/physics-commons/issues/1022) already found by others.

## What this is not

- **Not a proof for the 0.465 and 0.395 levels.** Those are numerical. What is [proved](../../papers/elastic-star) is the star itself and the ceiling of 0.4652.
- **Not a stable star.** The conjecture doesn't ask for stability, and this star would collapse or expand if pushed.
- **Not a real substance.** The material is a mathematical example.

Nobody outside this repo has reviewed it. We found no earlier star past 0.462 (searched 2 January 2027).
