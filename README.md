<p align="center">
  <img src="assets/banner.svg" width="100%" alt="math: open problems we can actually move">
</p>

<p align="center">
  <img alt="engines" src="https://img.shields.io/badge/engines-Rust-f2cc60?style=flat-square&labelColor=161b22">
  <img alt="checkers" src="https://img.shields.io/badge/checkers-Python-58a6ff?style=flat-square&labelColor=161b22">
  <img alt="dependencies" src="https://img.shields.io/badge/dependencies-zero-3fb950?style=flat-square&labelColor=161b22">
  <img alt="trust" src="https://img.shields.io/badge/trust-not%20required-ff7b72?style=flat-square&labelColor=161b22">
</p>

OpenAI put out [a repo of 764 machine-written manuscripts](https://github.com/openai/math) claiming BSD, abc and more. This repo is the opposite bet. It's small, it attacks **open problems where an answer is a finite object**, and it ships every answer with a certificate that a short, independent program can check in seconds. You don't have to trust us, and you mostly don't have to read a proof. (There are seven exceptions. The [difference sets](problems/difference-sets) proof is short. The [dominating sets](problems/dominating-sets/theorem.md) and [magic square](problems/multiplicative-magic#the-smallest-possible-largest-number) ones are checked by Lean. The [learning law](papers/learning-jump) is a six-page proof that you do have to read. The [ceiling for elastic stars](papers/elastic-star#the-ceiling) is a two-page argument plus a surface that two programs check, and so is the [weight limit](papers/mass-limit). The [maximum force](papers/maximum-force) is a short proof, with its main part checked by Lean.)

## Scoreboard

| problem | cell | record before us | ours | status |
|:--|:--|--:|--:|:--|
| [No three in line](problems/no-three-in-line) | 313 × 313 grid | 540 points ([catalogue](https://thomasprellberg.github.io/ntil/#n=313), 31 Dec 2026) | **552** | 🏆 [accepted](https://github.com/ThomasPrellberg/ntil/pull/727) into [the catalogue](https://thomasprellberg.github.io/ntil/#n=313) · [board](results/ntil/n313-k552-rot4.rle) |
| [No three in line](problems/no-three-in-line) | 275 × 275 grid | 478 points (catalogue, 31 Dec 2026) | **488** | 🏆 [accepted](https://github.com/ThomasPrellberg/ntil/issues/701) into [the catalogue](https://thomasprellberg.github.io/ntil/#n=275), with [five more](problems/no-three-in-line#results) |
| [No three in line](problems/no-three-in-line) | 131 more grids, 207 to 600 | [full table](problems/no-three-in-line#results) | **all larger** | 🏆 [all accepted](https://github.com/ThomasPrellberg/ntil/pull/727) · [boards](results/ntil) |
| [Dominating sets](problems/dominating-sets) | 96 × 96 grid | 88 points ([best published bound](problems/dominating-sets#state-of-play-checked-30-dec-2026)) | **60** | ✅ verified · [certificate](results/dominating) |
| [Dominating sets](problems/dominating-sets) | 88 more grids, 17 to 111 | [full table](problems/dominating-sets#results) | **all smaller** | ✅ verified · [certificates](results/dominating) |
| [No four on a circle](problems/no-four-on-a-circle) | 49 × 49 grid | 91 points ([MinMax Arena](https://minmaxarena.com/problems/no-four-on-a-circle), 31 Dec 2026) | **92** | ✅ verified · [board](results/circle/n49-k92-rot2.rle) · [current record](https://minmaxarena.com/problems/no-four-on-a-circle/p104-n49-v1) |
| [Dominating sets](problems/dominating-sets/theorem.md) | every grid: at most *C* · *n*<sup>2/3</sup> points | *C* = 1100 ([Ganz](https://hexagonmath.org/abs/2612.07591v1), Dec 2026) | ***C* = 64** | ✅ proved, [checked in Lean](lean/dominating) given one 1976 theorem · [paper on Hexagon](https://hexagonmath.org/2701.01424v1) · not yet reviewed |
| [Learning modular addition](papers/learning-jump) | best score any learner can get, if symbols mean nothing | what linear algebra can work out: nothing before 2.7538 · *p* examples, then an exact curve from 69% ([Xu](https://zenodo.org/records/25266565), Oct 2026) | **no learner can beat that curve** | ✅ proved on paper, matches exact computation · paper on [Hexagon](https://hexagonmath.org/2701.01491) and [Zenodo](https://doi.org/10.5281/zenodo.25891836) · not yet reviewed |
| [Elastic stars](problems/elastic-stars) | most compact, nothing faster than light (black hole = 0.5) | 0.462, [conjectured maximum](https://arxiv.org/abs/2202.00043) (Alho et al., 2022) | **0.4639** | ✅ proved with guaranteed error bounds, by two separate programs · [paper](papers/elastic-star) · not yet reviewed |
| [Elastic stars](papers/elastic-star#the-ceiling) | lowest ceiling proved for all of them (non-negative pressure) | 0.4815 ([Karageorgis and Stalker](https://arxiv.org/abs/0707.3632), 2007) | **0.4652** | ✅ proved, two separate programs agree · [paper](papers/elastic-star) · not yet reviewed |
| [Heaviest star](papers/mass-limit) | weight limit for any matter at nuclear density or above (no spin, no pressure above the energy density) | 8.26 Suns ([Hartle](https://doi.org/10.1016/0370-1573(78)90140-0), 1978) | **7.31 Suns** | ✅ proved, two programs agree · can't go below 7.28 · [paper](papers/mass-limit) · not yet reviewed |
| [Maximum force](papers/maximum-force) | largest push inside a round, still star, in units of c⁴/G (no pressure above the energy density) | at most 2 ([Hod](https://arxiv.org/abs/2607.23661), 2026) | **0.4481, exact** | ✅ proved, with [the general formula checked in Lean](lean/force) · [paper](papers/maximum-force) · not yet reviewed |
| [Difference sets](problems/difference-sets) | 69 open entries, 32 parameter sets | open ([Gordon's table](https://github.com/dmgordo/difference-sets), Dec 2026) | **impossible** | ✅ proved, two programs agree · [proof](problems/difference-sets#the-argument) · not yet reviewed or published |
| [Multiplicative magic squares](problems/multiplicative-magic) | 10 × 10, smallest product | 10 × 10 product 277,563,225,139,200,000 ([Boyer](http://www.multimagie.com/English/Multiplicative10_.htm), 2005) | **97,147,128,798,720,000** | ✅ verified · [all of them](problems/multiplicative-magic) · sent to Boyer |
| [Multiplicative magic squares](problems/multiplicative-magic#the-smallest-possible-largest-number) | 8 × 8 to 25 × 25, smallest largest number | sizes up to 17, best known only, no proof ([Boyer](http://www.multimagie.com/English/Multiplicative.htm)) | **exact for all 18 sizes** | ✅ proved, [checked in Lean](lean/magic) · sent to Boyer |
| [Multiplicative magic cubes](problems/multiplicative-cubes#the-open-question-can-any-cube-stay-below-351) | any size, smallest largest number | 351, [listed as unsolved](http://www.multimagie.com/English/Problems.htm) (Shirakawa, 2010) | **280** | ✅ verified · [cube](results/multiplicative-cubes/n4-max280-13305600.txt) · sent to Boyer |
| [Multiplicative magic cubes](problems/multiplicative-cubes) | 10 × 10 × 10, smallest largest number | 511,270 ([Boyer's table](http://www.multimagie.com/English/MultiplicCubes.htm), 2017) | **43,680** | ✅ verified · [sizes 6 and 7 too](problems/multiplicative-cubes) · sent to Boyer |

*"Verified" means the search engine's own recount and the separate Python checker both pass. "Accepted" means the record keepers checked it and list it. "Sent" means they have it but haven't answered yet.*

## What we found

<table>
<tr>
<td width="33%" valign="top">
<a href="problems/no-three-in-line"><img src="assets/ntil-221-396.svg" alt="no three in line"></a>
<h3><a href="problems/no-three-in-line">No three in line</a></h3>
Points on a grid with no three collinear. <i>2n</i> is reached up to 90 × 90, and bigger grids are a busy race. A faster search gave us <b>138 new best boards</b>, all now in the official catalogue.
</td>
<td width="33%" valign="top">
<a href="problems/dominating-sets"><img src="assets/dominating.svg" alt="dominating set"></a>
<h3><a href="problems/dominating-sets">Dominating sets</a></h3>
As few points as possible whose lines sweep the whole grid. Published bounds were far from tight, and we <b>proved a new one for every grid size</b>.
</td>
<td width="33%" valign="top">
<h3><a href="problems/difference-sets">Difference sets</a></h3>
Perfectly balanced sets of differences. Here we prove some <b>can't exist</b>, closing 69 open entries in the standard table. One of them you can check by hand.
</td>
</tr>
<tr>
<td width="33%" valign="top">
<h3><a href="problems/multiplicative-magic">Multiplicative magic squares</a></h3>
Magic squares that multiply instead of add. Our 10 × 10 product is 65% below the best since 2005, and we <b>proved how small the largest number can be</b> for every size from 8 to 25. <b>You can check it with a calculator.</b>
</td>
<td width="33%" valign="top">
<h3><a href="problems/multiplicative-cubes">Multiplicative magic cubes</a></h3>
The same idea in 3D. Could any cube keep every number below 351? <b>Ours stays at 280 or less.</b> New best cubes at sizes 6, 7 and 10 too. For size 10, the largest number drops <b>from 511,270 to 43,680</b>.
</td>
<td width="33%" valign="top">
<a href="problems/no-four-on-a-circle"><img src="assets/circle-49-92.svg" alt="no four on a circle"></a>
<h3><a href="problems/no-four-on-a-circle">No four on a circle</a></h3>
Points on a grid with no four on one circle or one line. A graphics card search put <b>92 points on the 49 × 49 grid</b>, one more than the old record. It now <a href="https://minmaxarena.com/problems/no-four-on-a-circle/p104-n49-v1">holds first place on the live leaderboard</a>.
</td>
</tr>
<tr>
<td width="33%" valign="top">
<a href="papers/learning-jump"><img src="assets/learning-jump.svg" alt="the best possible score jumps at 2.7538 examples per p"></a>
<h3><a href="papers/learning-jump">When can AI learn to add?</a></h3>
The classic test for an AI that suddenly "gets it". Algebra alone starts to work at an exact number of examples. We proved that <b>no learner, however clever, can beat it</b>.
</td>
<td width="33%" valign="top">
<h3><a href="problems/elastic-stars">Elastic stars</a></h3>
How close can a star get to being a black hole? A 2022 paper guessed a limit for solid, elastic stars. <b>We proved that ours goes past it</b>, and that no such star reaches 0.4652. The true limit is now known to within 0.0013.
</td>
<td width="33%" valign="top">
<h3><a href="papers/mass-limit">How heavy can a star get?</a></h3>
The usual limit, above which a dark object must be a black hole, only covers fluid stars. For <b>any kind of matter</b> the limit had stood at 8.26 Suns since 1978. We proved 7.31, and one explicit star reaches 7.29.
</td>
</tr>
<tr>
<td width="33%" valign="top">
<a href="papers/maximum-force"><img src="papers/maximum-force/figure.png" alt="curves of force against compactness that no star can cross"></a>
<h3><a href="papers/maximum-force">Does nature have a maximum force?</a></h3>
A 2002 conjecture says yes: a quarter of c⁴/G. For the push inside a star we <b>found the exact maximum</b>. It depends on how hard the matter can push sideways, and a quarter is right for one kind.
</td>
</tr>
</table>

## Explainers

<p align="center"><a href="papers/moving-portals"><img src="papers/moving-portals/figures/portals.gif" width="640" alt="a piston drops a portal onto a cube, seen from two cameras"></a></p>

**[Why the cube flies](papers/moving-portals)**: the maths and physics of moving portals, for the "plop or whoosh?" debate. With a [paper](papers/moving-portals/moving-portals.pdf), and a simulation you can run. Nothing here is new physics.

## How a result is made

```text
  search (Rust)               recount (same binary)           check (Python, separate code)
  ─────────────               ─────────────────────           ─────────────────────────────
  local search over    ──▶    exact O(k²) recount      ──▶    reads the file cold and tests
  conflicts until 0           before writing the file         every line / pair / clique
```

The checkers in [`verify/`](verify) share no code with the engines, and CI re-checks every certificate in [`results/`](results) on every push.

## Quick start

```sh
cargo build --release                      # eight engines, no dependencies
python -m unittest discover -s tests       # checkers + every committed certificate

python tools/ntil_sweep.py --list          # softest grid bounds, live
./target/release/ntil4 --n 222 --k 396     # go after one

./target/release/cover --n 96 --k 60       # shrink a dominating set
python tools/cover_table.py                # ours against every published bound
python verify/lattices.py                  # fewer than n points, n = 16 to 26,207

python verify/diffset.py                   # re-prove the impossible difference sets
python verify/diffset_orbits.py            # and round two

python verify/multmagic.py results/multiplicative-magic/*.txt   # check the magic squares
python verify/magic_limits.py                                   # how small the largest number can be
python verify/magiccube.py results/multiplicative-cubes/*.txt   # and the cubes

python verify/circle.py results/circle/*.rle                    # no four on a circle
python verify/elastic_star.py results/elastic-stars/*.txt       # the elastic star
python papers/elastic-star/check_fence.py papers/elastic-star/fence.json   # no elastic star is more compact than 0.4652
python papers/mass-limit/check_mass.py papers/mass-limit/mass_fence.json      # no star of any matter is heavier than 0.542
python papers/maximum-force/orbit_constants.py                  # the exact constants of the maximum force
python verify/learning_jump.py                                  # the learning law against exact elimination
```

Every engine takes `--time`, `--threads` and `--rng`, and writes to `results/<problem>/` only when it has a valid answer.

## Layout

```text
src/bin/      ntil · ntil4 · cover · circle · cwc · ramsey · multmagic · magiccube · cubewalk (.rs)   search engines
gpu/circle/   graphics card search for no four on a circle (Windows, OpenCL)
papers/       write-ups and explainers
lean/         the dominating set and covering theorems, the magic square limits, the maximum force and one step of the learning law, for the Lean proof checker
verify/       ntil · cover · lattices · circle · cwc · ramsey · diffset · diffset_orbits · multmagic · maxnumber · magic_limits · magiccube · elastic_star · learning_jump (.py)   independent checkers
tools/        target finders, seed fetcher, SVG renderer
problems/     one page per problem: records, sources, plan
results/      certificates (each one re-checked by CI)
LOG.md        lab notebook, failed runs included
```

## House rules

1. **No certificate, no claim.** A result is a file the checker passes, not a story. Proofs that something is impossible also come with their argument written out.
2. **Check against the live record.** Every "record before us" links to where it was read, with a date.
3. **Log the misses.** Failed runs go in [`LOG.md`](LOG.md) with the closest approach.
4. **Credit the shoulders.** Seeds come from published records and are fetched, not copied in. Results grown from them say so.

---

<sub>Records belong to the record keepers, such as [Prellberg's no-three-in-line catalogue](https://github.com/ThomasPrellberg/ntil) and [Boyer's magic squares site](http://www.multimagie.com/English/Multiplicative.htm).</sub>
