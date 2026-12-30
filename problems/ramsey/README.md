# Ramsey numbers

> **R(r, s)** is the smallest *n* such that however you colour the edges of the complete graph *K_n* red and blue, you get a red *K_r* or a blue *K_s*.

<p align="center"><img src="../../assets/ramsey-r44-k17.svg" width="360" alt="A red and blue colouring of K17 with no monochromatic K4"></p>

<p align="center"><sub>Our engine rediscovering the classic: K<sub>17</sub> with no one-colour K<sub>4</sub>, so R(4,4) > 17. It's found in milliseconds from a random start.</sub></p>

To raise a **lower bound** you exhibit a colouring of *K_n* that avoids both cliques. That proves R(r, s) > n. The certificate is just an *n × n* 0/1 matrix, and [`verify/ramsey.py`](../../verify/ramsey.py) settles it by exhaustive search.

## This is the moonshot

Small Ramsey numbers are among the most worked-over objects in combinatorics. We're up against:

| who | what | when |
|---|---|---|
| Nagda, Raghavan, Thakurta (Google DeepMind, [arXiv:2603.09172](https://arxiv.org/abs/2603.09172)) | AlphaEvolve evolves search programs: 9 new bounds for R(3, s) and R(4, s), including R(4,16) ≥ 174 and R(4,19) ≥ 219 | Mar 2026 |
| F. Cremer ([arXiv:2610.12122](https://arxiv.org/abs/2610.12122)) | **R(6,8) ≥ 135** and **R(8,10) ≥ 345**: an AI coding agent wrote and ran the search code | Oct 2026 |
| Radziszowski, [*Small Ramsey Numbers*](https://www.combinatorics.org/ojs/index.php/eljc/article/view/DS1) | the reference table (revision 18, April 2026) | ongoing |

Cremer found no further improvements for *r, s ≤ 10* from known inequalities, so any gain has to come from a new construction. R(5,5) (known to lie between 43 and 46) has resisted everyone since 1989, so we leave it alone.

## Plan of attack

1. **Extend a record by one vertex.** Take the best published colouring, copy a vertex, then repair. This is how both of Cremer's records were found. Target: **R(6,8) ≥ 136**, starting from his K<sub>134</sub>.
2. **Neighbouring cells.** Search R(5, k), R(6, k) and R(7, k) where the gap between bounds is widest, starting from the published witnesses.
3. Keep a log of near-misses (fewest conflicts reached) in [`LOG.md`](../../LOG.md), so failed runs still teach us something.

## How the search works

[`src/bin/ramsey.rs`](../../src/bin/ramsey.rs) keeps both colour classes as 512-bit adjacency bitsets. Flipping edge *uv* changes the conflict counts by exactly:

- the red *K_r* through *uv*, which equals the red *K_(r−2)* in the common red neighbourhood, and
- the blue *K_s* it creates, which equals the blue *K_(s−2)* in the common blue neighbourhood,

so every move is scored exactly with small clique counts. The loop follows Cremer's published *exact conflict repair* (his Algorithm 1): a tabu list, Metropolis acceptance with a temperature that rises during stalls, kicks, and reweighting between the colours. When extending a seed, it tries every vertex to copy, and both colours for the edge to its twin, and keeps the cheapest.

```sh
python tools/fetch_seeds.py ramsey R6_8/n134-gpt-6.1-sol.txt
./target/release/ramsey --r 6 --s 8 --n 135 --seed seeds/ramsey/n134-gpt-6.1-sol.txt --time 3600
python verify/ramsey.py results/ramsey/r6_8-n135-*.txt --r 6 --s 8
```

**Where it stands:** the engine repairs the K<sub>135</sub> extension from 338 conflicts down to about 190 in a minute. Cremer needed hours plus extra move types (risk chains, preparation moves, crossover) to reach zero. Adding those is the next job.
