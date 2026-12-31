<p align="center">
  <img src="assets/banner.svg" width="100%" alt="math: open problems we can actually move">
</p>

<p align="center">
  <img alt="engines" src="https://img.shields.io/badge/engines-Rust-f2cc60?style=flat-square&labelColor=161b22">
  <img alt="checkers" src="https://img.shields.io/badge/checkers-Python-58a6ff?style=flat-square&labelColor=161b22">
  <img alt="dependencies" src="https://img.shields.io/badge/dependencies-zero-3fb950?style=flat-square&labelColor=161b22">
  <img alt="trust" src="https://img.shields.io/badge/trust-not%20required-ff7b72?style=flat-square&labelColor=161b22">
</p>

OpenAI put out [a repo of 764 machine-written manuscripts](https://github.com/openai/math) claiming BSD, abc and more. This repo is the opposite bet. It's small, it attacks **open problems where an answer is a finite object**, and it ships every answer with a certificate that a short, independent program can check in seconds. You don't have to trust us, and you mostly don't have to read a proof. (The one exception, [difference sets](problems/difference-sets), is short.)

## Scoreboard

| problem | cell | record before us | ours | status |
|:--|:--|--:|--:|:--|
| [No three in line](problems/no-three-in-line) | 313 × 313 grid | 540 points ([catalogue](https://thomasprellberg.github.io/ntil/#n=313), 31 Dec 2026) | **552** | ✅ verified · [board](results/ntil/n313-k552-rot4.rle) · not yet submitted |
| [No three in line](problems/no-three-in-line) | 275 × 275 grid | 478 points (catalogue, 31 Dec 2026) | **488** | 🏆 [accepted](https://github.com/ThomasPrellberg/ntil/issues/701) into [the catalogue](https://thomasprellberg.github.io/ntil/#n=275), with [five more](problems/no-three-in-line#results) |
| [No three in line](problems/no-three-in-line) | 131 more grids, 207 to 600 | [full table](problems/no-three-in-line#results) | **all larger** | ✅ verified · [boards](results/ntil) · not yet submitted |
| [Dominating sets](problems/dominating-sets) | 96 × 96 grid | 88 points ([best published bound](problems/dominating-sets#state-of-play-checked-30-dec-2026)) | **60** | ✅ verified · [certificate](results/dominating) · not yet published |
| [Dominating sets](problems/dominating-sets) | 88 more grids, 17 to 111 | [full table](problems/dominating-sets#results) | **all smaller** | ✅ verified · [certificates](results/dominating) · not yet published |
| [Difference sets](problems/difference-sets) | 69 open entries, 32 parameter sets | open ([Gordon's table](https://github.com/dmgordo/difference-sets), Dec 2026) | **impossible** | ✅ proved, two programs agree · [proof](problems/difference-sets#the-argument) · not yet reviewed or published |
| [Multiplicative magic squares](problems/multiplicative-magic) | 10 × 10, smallest product | 10 × 10 product 277,563,225,139,200,000 ([Boyer](http://www.multimagie.com/English/Multiplicative10_.htm), 2005) | **97,147,128,798,720,000** | ✅ verified · [all of them](problems/multiplicative-magic) · not yet submitted |
| [Multiplicative magic cubes](problems/multiplicative-cubes) | 10 × 10 × 10, smallest largest number | 511,270 ([Boyer's table](http://www.multimagie.com/English/MultiplicCubes.htm), 2017) | **43,680** | ✅ verified · [sizes 6 and 7 too](problems/multiplicative-cubes) · not yet submitted |
| [Constant-weight codes](problems/constant-weight-codes) | live targets from Brouwer's table | — | — | 🔎 engine ready, hunting |
| [Ramsey numbers](problems/ramsey) | R(6,8) | ≥ 135 ([Cremer](https://arxiv.org/abs/2610.12122), Oct 2026) | — | 🌙 moonshot, engine at 186 conflicts |
| [No four on a circle](problems/no-four-on-a-circle) | 39 × 39 grid | 74 points ([MinMax Arena](https://minmaxarena.com/en/problems), Dec 2026) | 70 | 📉 behind, engine needs better moves |

*"Verified" means the search engine's own recount and the separate Python checker both pass. "Submitted" means the record keepers have it. Submitting is public, so it happens only when we choose to.*

## The hunts

<table>
<tr>
<td width="33%" valign="top">
<a href="problems/no-three-in-line"><img src="assets/ntil-221-396.svg" alt="no three in line"></a>
<h3><a href="problems/no-three-in-line">No three in line</a></h3>
Points on a grid with no three collinear. <i>2n</i> is reached up to 90 × 90, and bigger grids are a busy race. A faster search gave us <b>138 new best boards</b>.
</td>
<td width="33%" valign="top">
<h3><a href="problems/constant-weight-codes">Constant-weight codes</a></h3>
Binary words of fixed weight, pairwise far apart. Thousands of open cells in a table that has been kept since 1990, and one extra word is a new record. A target finder skips the cells mined in the December 2026 rush.
<br><br>
<code>A(n, d, w) ≥ m</code>
</td>
<td width="33%" valign="top">
<a href="problems/ramsey"><img src="assets/ramsey-r44-k17.svg" alt="Ramsey colouring"></a>
<h3><a href="problems/ramsey">Ramsey numbers</a></h3>
Colour every edge red or blue and avoid one-colour cliques. Google's AlphaEvolve and an OpenAI-assisted search both worked this in 2026. <b>The moonshot.</b>
</td>
</tr>
<tr>
<td width="33%" valign="top">
<a href="problems/dominating-sets"><img src="assets/dominating.svg" alt="dominating set"></a>
<h3><a href="problems/dominating-sets">Dominating sets</a></h3>
As few points as possible whose lines sweep the whole grid. Published bounds were far from tight. <b>Our biggest margins so far.</b>
</td>
<td width="33%" valign="top">
<h3><a href="problems/no-four-on-a-circle">No four on a circle</a></h3>
Erdős and Purdy's cousin of no-three-in-line. There's a fast-moving live leaderboard, and right now it's ahead of us.
</td>
<td width="33%" valign="top">
<h3><a href="problems/difference-sets">Difference sets</a></h3>
Perfectly balanced sets of differences. Here we prove some <b>can't exist</b>, closing 69 open entries in the standard table. One of them you can check by hand.
</td>
</tr>
<tr>
<td width="33%" valign="top">
<h3><a href="problems/multiplicative-magic">Multiplicative magic squares</a></h3>
Magic squares that multiply instead of add. Our 10 × 10 product is 65% below the best since 2005, and we worked out how small the largest number can be for every size from 8 to 17. <b>You can check it with a calculator.</b>
</td>
<td width="33%" valign="top">
<h3><a href="problems/multiplicative-cubes">Multiplicative magic cubes</a></h3>
The same idea in 3D. New best cubes at sizes 6, 7 and 10. For size 10, the largest number drops <b>from 511,270 to 43,680</b>.
</td>
</tr>
</table>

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

python verify/diffset.py                   # re-prove the impossible difference sets
python verify/diffset_orbits.py            # and round two

python verify/multmagic.py results/multiplicative-magic/*.txt   # check the magic squares
python verify/magiccube.py results/multiplicative-cubes/*.txt   # and the cubes

python tools/cwc_targets.py --top 20       # softest code-table cells, live
python tools/fetch_seeds.py cwc d12/a26.12.11.42H
./target/release/cwc --n 26 --d 12 --w 11 --m 43 --seed seeds/cwc/a26.12.11.42H

python tools/fetch_seeds.py ramsey R6_8/n134-gpt-6.1-sol.txt
./target/release/ramsey --r 6 --s 8 --n 135 --seed seeds/ramsey/n134-gpt-6.1-sol.txt
```

Every engine takes `--time`, `--threads` and `--rng`, and writes to `results/<problem>/` only when it has a valid answer.

## Layout

```text
src/bin/      ntil · ntil4 · cover · circle · cwc · ramsey · multmagic · magiccube (.rs)   search engines
verify/       ntil · cover · circle · cwc · ramsey · diffset · diffset_orbits · multmagic · maxnumber · magiccube (.py)   independent checkers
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

<sub>Built by a human and Claude, in a friendly race. Records belong to the record keepers: [Prellberg's no-three-in-line catalogue](https://github.com/ThomasPrellberg/ntil), [Brouwer's code tables](https://aeb.win.tue.nl/codes/Andw.html) and [Radziszowski's survey](https://www.combinatorics.org/ojs/index.php/eljc/article/view/DS1).</sub>
