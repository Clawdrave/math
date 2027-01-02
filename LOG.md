# Lab notebook

Newest first. Every run that tested something goes here, wins and misses alike. Machine: Ryzen 7 9800X3D (16 threads), 32 GB RAM.

## 2027-01-02 · The maximum force, and 132 boards accepted

- 🏆 The no-three-in-line catalogue [took all 132 boards](https://github.com/ThomasPrellberg/ntil/pull/727). With the six from before, 138 of its boards are ours. On the day, every one was the best listed for its size.
- Question: Gibbons and Schiller conjectured that no force exceeds c⁴/4G. Inside stars that was known to fail, and the best proven limit was 2 c⁴/G. What is the true maximum?
- ✅ It's *k*/2, if sideways pressure is at most *k* times the energy density. The proof is half a page, and [Lean accepts it](lean/force). [Paper](papers/maximum-force).
- ✅ Exact values under stricter rules: 0.4481, 1/6, and 0.3648 and 0.1139 for fluids.
- Found while checking who got there first: for stars without tension, three of these limits follow in one step from a 2007 paper on a different question. The paper says so.
- ❌ A first guess of 0.289 for the fluid limit was wrong. The computed orbit gives 0.3648.

## 2027-01-02 · A weight limit for any matter

- Question: the 3.2 Suns limit for neutron stars assumes a fluid. What if the star is solid, or anything else?
- ❌ First idea of the day, that matter in balance is always hotter than a black hole of the same mass, was [already known](https://arxiv.org/abs/1302.4407) (2014). Dropped.
- Hartle's 1978 review has a general limit, 0.6124 in natural units (8.26 Suns at nuclear density). It only uses "not a black hole yet".
- Numerically the best star is the simplest one: the lowest density allowed everywhere, sideways pressure as large as allowed. Its mass has an exact formula, 0.540058.
- ✅ A surface with 21 three-decimal coefficients proves 0.542. Two checkers agree. [Paper](papers/mass-limit).
- ❌ A surface for 0.541 passes the first checker, but the whole-number one ran out of its box budget. So we claim 0.542.
- Not proved: a solid with no wave faster than light still reaches 0.539, and 0.425 if it must be stable too.

## 2027-01-02 · A ceiling for elastic stars

- Question: how far past 0.4639 could any elastic star go? The best proven ceiling was 0.4815.
- ✅ Found a combination of the star's variables that obeys its own simple law, with the material gone from the equations. What is left is a three-number problem. Numerically its worst case is 0.4651573.
- ❌ First surfaces looked perfect on the sample points, and too good near the worst case. On a denser grid every one of them leaked.
- ❌ The repaired search stalled at 0.4657. The cause was a restriction of ours near the centre, not the physics.
- ✅ A surface with 28 three-decimal coefficients holds at 0.4652. Two checkers with different formulas and arithmetic agree. [Paper](papers/elastic-star).
- For comparison, the same search at 0.4650 finds no surface, as it should.

## 2027-01-02 · Two corrections: who got there first

Both turned up in a last search before submitting the papers.

- ❌ **Covering the cube was already proved.** [Ge, Shu and Xu](https://arxiv.org/abs/2608.03301) did it in August 2026, for every dimension and in a stronger form. We had relied on a December paper that still listed it as open. It's off the scoreboard. The second proof and its Lean files stay, labelled as what they are.
- ❌ **Half of the learning law was already proved.** [Xu](https://zenodo.org/records/25266565) had the 2.7538 jump and the curve in October 2026, for many more tables. What's left as ours: no learner can beat that curve. The paper now says so.
- ✅ The dominating sets constant still stands: Ge, Shu and Xu give no number. Their paper should be cited for the growth rate, and now is.
- **For next time:** search for the exact statement in several wordings before calling anything new, and never rely on one paper's list of open problems.

## 2027-01-02 · A learning law and an elastic star

**Learning modular addition**

- Random entries of the addition table are linear equations. Exact elimination at p = 97, 499 and 1499 showed a jump at 2.754 examples per p, which is where random 3-XORSAT jumps too.
- ✅ Proved: the jump point, the curve after it, and that no learner beats it. Lean checked the rigidity step. [Paper](papers/learning-jump). (Corrected above: only the last part is new.)
- Small networks at p = 97 needed about 19 p examples to reach 99%. Trained ten times longer, they needed about 15 p. [Scripts and results](papers/learning-jump/reproduction).

**Elastic stars**

- Let the material vary freely at every depth, limited only by the physical rules. That levels off at C ≈ 0.465, above the conjectured 0.462, and at 0.395 if the star must be stable.
- ❌ First explicit star, coefficients rounded to three decimals: passed at 20 depths, then failed a finer check. Waves near the surface broke a rule.
- ❌ Several more roundings failed in the outermost layer, which needed its own check right up to the surface.
- ✅ More margin near the surface gives C = 0.4639 with four-decimal coefficients, valid up to the exact surface. [Details](problems/elastic-stars).
- ✅ Proved it, with guaranteed error bounds, by two programs that share no code: C is between 0.463915 and 0.463916. [Paper](papers/elastic-star).
- ❌ The first version of the prover checked the wrong stretch whenever it cut a piece in half. Found by rereading, fixed, and now tested.

## 2027-01-01 · Covering the cube in every dimension

**Correction, 2 Jan 2027.** This had already been settled in August 2026. See above.


- Started from the 3D case of Alon's question, then found that [Ganz](https://hexagonmath.org/abs/2612.07591v1) had settled 2D and 3D a week earlier and listed 4D and up as open. Moved to that.
- ❌ First idea, cutting boxes into layers, only stays within budget up to dimension 6.
- ✅ Random shifts of one sparser lattice near the walls work in every dimension. Numerical tests in dimensions 2 to 8 first, then the proof.
- ✅ Checking it in Lean turned up a shorter argument, which replaced a borrowed theorem (Khinchine's flatness theorem). Lean accepts the upper bound with nothing assumed. [Paper](papers/covering-the-cube), [Lean files](lean/covering).

## 2026-12-30 · Day one

**Setup.** Read OpenAI's repo and the 2026 Ramsey papers ([AlphaEvolve](https://arxiv.org/abs/2603.09172), [Cremer](https://arxiv.org/abs/2610.12122)), then checked the live record tables. We picked three problems with checkable answers and built an engine plus an independent checker for each.

**Checker controls.** `verify/ramsey.py` accepts Cremer's published K<sub>134</sub> as a (6,8)-colouring in 0.3 s and finds a red K<sub>5</sub> in the same file when asked about (5,8). `verify/cwc.py` accepts Brouwer's A(26,12,11) ≥ 42 file and rejects it at d = 14. `verify/ntil.py` accepts Prellberg's 162-point 81 × 81 board and rejects three points in a row.

### No three in line

**Correction, 31 Dec 2026.** None of the four boards found here was a record: better boards on smaller grids already counted for these sizes. "Record" in this table only means the best board made for exactly that size.

| run | result |
|---|---|
| n = 40, 52, 64 at *2n*, first version (tabu, forced moves), 90 s, 15 threads | missed by 8 / 20 / 32 triples: far too noisy |
| added a centre-line screen, retried | no better |
| switched to **plateau acceptance** (keep sideways and downhill moves, rarely uphill) | n = 40 now within 4 triples |
| **n = 104, k = 192**, 60 s | ✅ **found**. Catalogue record was 188 (defect 20). Both checkers pass |
| n = 104, k = 196, 600 s, 10 threads | missed: closest had 4 triples |
| `tools/ntil_sweep.py`, ten softest cells, 5 min each: **n = 184, k = 332** | ✅ **found** in the first slot. Record was 328 (defect 40). Both checkers pass |
| same sweep: **n = 120, k = 220** (43 s) and **n = 198, k = 356** (44 s) | ✅ **found**. Records were 218 and 355. Both checkers pass |
| same sweep: n = 104 at 196, 140 at 256, 186 at 336, 188 at 340 | missed: each closest had 4 triples |
| same sweep: n = 91, 93, 95 at defect 6 | missed: each closest had 12 triples (odd grids are harder for quarter-turn orbits) |

### Dominating sets

| run | result |
|---|---|
| complete sets (no three in line), one below the record at n = 30, 41, 51, 72, five symmetries, 13 s each | nothing. `d4` got closest or tied for it on three of the four |
| drew lines from one point per orbit instead of all eight | about 5 to 8 times more moves per second |
| dominating sets, seven grids, 40 s each on one thread | ✅ **five beat the published bounds**, by up to 20 points |
| every grid 13 to 100 with `d4`, 45 s each | better on 72, equal on 10, worse on 5; n = 15 found nothing |
| noticed n = 97 needed 60 points but n = 96 needed 68, so passed sets down to smaller grids | 19 sizes improved or added for free |
| other symmetries for n = 13 to 45, longer `d4` runs for 46 to 111 | ✅ **better on 89 of 105 sizes**, equal on 8, worse on 8 small ones |

### Correction to the dominating sets theorem (1 Jan 2027)

Checking the proof again line by line turned up a mistake in the limit for very large grids: ❌ 54.3, ✅ just under 56. A term was treated as vanishing when it doesn't. Lean had not checked that line. The main bound of 64 is unaffected, and every inequality in it was recomputed.

### A 4 × 4 × 4 magic cube below 351 (1 Jan 2027)

| run | result |
|---|---|
| estimated how many 4 × 4 × 4 cubes should exist at 350, treating lines as independent | a tiny fraction of one, so shuffling numbers looked hopeless |
| new search that starts from valid cubes and never breaks a line (`cubewalk`) | reaches 480 in seconds |
| aimed at 350, 12 threads | ✅ **320** after 22 s |
| aimed at 319, 310 and 300, 12 threads, 12 min | ✅ **280** after 6 min |
| aimed at 279, 275 and 270, 9 threads, 15 min | ❌ nothing |
| 4 × 4 × 4 with a product below 4,324,320 | ❌ closest had one repeated number, at 3,603,600 |
| 5 × 5 × 5 below 855 | ❌ nothing |
| growth of the limit for squares | ✅ short proof: at least about 3.26 n², at most about n² ln n |

### Magic squares from 18 × 18 to 25 × 25 (1 Jan 2027)

| run | result |
|---|---|
| same divisibility argument, sizes 18 to 25 | ✅ limits 702, 779, 860, 943, 1,034, 1,173, 1,272 and 1,421 |
| squares at those limits, 2 to 9 threads | ✅ all eight built. 21, 23 and 25 needed a better target product and runs of about 20 minutes |
| same argument for cubes, sizes 3 to 8 | ❌ weaker than Quist's 2008 bounds |
| 4 × 4 × 4 cube at 351 or less, 60 products, 8 s each | ❌ nothing |
| 15 × 15 at 465, same way | ✅ built in about 7 minutes. It was the one size we had no square for |
| Lean, sizes 15 and 18 to 25 | ✅ all nine proved exact. Each limit one higher was rejected, as it should be |

### Magic square limits in Lean (31 Dec 2026)

| run | result |
|---|---|
| looked for a reason a person could check, in place of two solvers saying "impossible" | ✅ one line of arithmetic for every size from 8 to 17. No search needed |
| Lean | ✅ all ten lower limits, and nine exact with our squares. Nothing assumed |
| 12 false claims, including each limit one higher | all rejected, as they should be |

### A theorem for dominating sets (31 Dec 2026)

| run | result |
|---|---|
| looked for a pattern in our own sets | the 97 grid set is a 9 × 9 lattice with its middle missing |
| lattices with spacing *m*, exact count of missed cells | the misses sit in the four corners when *m* is prime. Spacings like 256 ❌ leave huge holes |
| proof that the corners are small | ✅ *D(n)* ≤ 64 *n*<sup>2/3</sup>, against 1100 published |
| Lean | ✅ accepted, given Schoenfeld's 1976 theorem. 240 with nothing assumed |
| fewer than *n* points for every *n* from 16 | ✅ 593 lattices and our sets up to 26,207, the proof after that. The first saved list ❌ had gaps because we filtered it too hard. The new checker caught it |

### No four on a circle, second try (31 Dec 2026)

| run | result |
|---|---|
| new engine: exact price table for every swap, half-turn symmetry, processor and graphics card versions | price counts agree with brute force |
| dropping the symmetry for one extra point, and restarting from nearly finished boards | ❌ no clear gain |
| 34/66, 35/68, 41/78, 43/82, 45/85, about 10 minutes a turn on the card | ❌ missed. Closest: 2, 2, 2, 1 and 1 bad fours |
| **n = 49, k = 92**, graphics card, 16,384 searches | ✅ **found** after 301 s, on a later try (earlier runs got to 2). The live record was 91. Three separate checks pass. Submitted on 1 Jan 2027 and [accepted as the new record](https://minmaxarena.com/problems/no-four-on-a-circle/p104-n49-v1) |

### No four on a circle

| run | result |
|---|---|
| 20 s each on n = 8, 15, 20, 30 | matched AlphaEvolve's table exactly (15, 29, 38, 55) |
| n = 36 to 40, 240 s each on 3 threads | 65, 67, 69, 70, 72: ahead of a 2026 tree-search paper on 37 to 39 |
| then found MinMax Arena, which has 68, 71, 72, 74, 76 | ❌ **not records.** Rest of the sweep stopped. Lesson: look for a live leaderboard before trusting a paper's "best known" |

### Difference sets and circulant weighing matrices

| run | result |
|---|---|
| checker with Turyn and multiplier theorems, run on known examples | ❌ first version called 70 real examples impossible. Two bugs, both ours. Fixed, results thrown away |
| the 2,354 circulant weighing matrices open in Gordon's table | ruled out 1,335, with no false alarms on 819 known ones |
| subtracted everyone else's claims | 52 looked new. Then the one archive we'd skipped turned out to have all 52. ❌ **None are new.** Lesson: read every rival file before counting |
| the 17,863 difference sets still open after all that | one hit in 100 s: (5461, 2640, 1276) |
| first re-check of that hit printed "0 solutions" | meaningless: the script had skipped its own search. Redone by hand and by enumeration |
| turned that proof into a test for every open case (`tools/classzero.py`) | ✅ **13 entries, 8 parameter sets ruled out**, no false alarms on 32,660 known sets. Two of the eight turned out not to be new: arXiv 2612.19184 already had them, and we missed it before publishing |
| stronger engine (`tools/orbits.rs`): any quotient, any dropped factor, full search. 0.4 s on each of 17,848 open cases | 40 entries flagged. No false alarms on 748 known sets |
| 2.5 s on one group for each of 3,537 parameter sets left | 15 more parameter sets |
| second program on every hit, then a text search of the rival archive | ✅ **26 parameter sets, 58 entries.** Dropped 4 that arXiv 2612.19184 already covers and 1 the second program could not finish |

### Multiplicative magic squares

| run | result |
|---|---|
| list of possible products, tried on 8 × 8 and 9 × 9 first | the first product with a possible set of divisors was the known smallest, both times |
| engine on the known smallest 4 × 4 and 5 × 5 | 4 × 4 (5,040) found in 2 s. 5 × 5 (302,400) ❌ missed by one factor of 2 in 25 s |
| 10 × 10, the 12 roomiest products under the 2005 record, 80 s each | ✅ 277,254,821,555,712,000 after 14 s, just under the record |
| 3 products, 4 runs of 68 s each | ✅ 275,466,080,771,481,600, then 249,529,339,400,140,800 and 242,597,968,861,248,000 |
| automatic descent, 13 threads | ✅ **140,863,336,758,144,000** after 13 minutes. The run was cut off at 14 of 40 minutes |
| target scorer added, sizes 9 to 17, about 15 minutes on 13 threads | ✅ smaller products (10 × 10: 97,147,128,798,720,000, 12 × 12: 31,237,853,559,486,013,440,000, 16 × 16: 25,627,847,138,854,526,115,244,670,976,000,000). ❌ nothing better for products at 11, 13, 14, 15, 17 |
| divisibility test on the largest number, sizes 5 to 17 | ✅ exact limits for 8 to 17. It gives the known 45, 66, 91 for 5 to 7 |
| squares at those limits | built (8 × 8: 117, 9 × 9: 153, 10 × 10: 190, 11 × 11: 231, 12 × 12: 276, 13 × 13: 350, 14 × 14: 406, 16 × 16: 540, 17 × 17: 627). 15 × 15 not built by us, Boyer's site has one |
| Pebody's 43,716,207,959,424,000, 40 s | ❌ missed by a cost of 11.75. A single wrong factor of 2 costs 1 or 2 |

### No three in line, second try

| run | result |
|---|---|
| our four boards from day one (104, 120, 184, 198) | ❌ **never records**, removed. The catalogue's bot closed [all](https://github.com/ThomasPrellberg/ntil/issues/691) [four](https://github.com/ThomasPrellberg/ntil/issues/692) [of](https://github.com/ThomasPrellberg/ntil/issues/693) [them](https://github.com/ThomasPrellberg/ntil/issues/694) with "No improvement over the existing bound". A board also counts for every larger grid, and we had only compared boards of exactly the same size. Lesson: use the record keeper's own rule |
| bounds recomputed with the catalogue's rule | matches its published table on 1,206 of 1,211 sizes. The other 5 had changed since our copy |
| old engine on seven soft sizes, 90 s | ❌ closest had 4 triples |
| `ntil4`, one number per quarter-turn orbit | over 20 times more moves. 222 × 222 with 396 points in 58 s on one thread |
| sweep of 120 to 600, 45 minutes on 14 threads | ✅ **138 boards above the live bound**, 273 sizes improved. Largest gains: 12 points at 313, 315, 325 and 382 |
| sizes below 207 | ❌ nothing better |
| six boards submitted: 275, 310, 322, 344, 370, 377 | ✅ **all six accepted**, [#701](https://github.com/ThomasPrellberg/ntil/issues/701) to [#706](https://github.com/ThomasPrellberg/ntil/issues/706) |
| `ntil4` again on 597 and 600, 5 to 6 threads each, 1 Jan 2027 | ✅ **597 with 1032** (94 s) and **600 with 1036** (233 s). The live bounds were 1020 and 1032. Both pass the separate checker |

### Multiplicative magic cubes

| run | result |
|---|---|
| Quist's bound recomputed with CP-SAT, sizes 3 to 10 | agrees at sizes 4 to 7 and 10. Slightly higher at 8 (2,320) and 9 (3,224), found one way only, so not claimed |
| plain annealing on every prime | ❌ 3 × 3 × 3 at its known 400 in 11 s, but nothing from size 4 up |
| big primes fixed on a Latin cube | ✅ first 6 × 6 × 6 below the record: 5,200 after 45 s |
| random settings, target lowered after every find, 90 minutes on 13 threads | ✅ size 6: 2,975, size 10: 70,470. ❌ nothing at 5, 7, 8, 9 |
| most moves trade nearly identical numbers | size 8 misses fell from about 27 to 11 in the same minute |
| same search with those moves, 105 minutes on 13 threads | ✅ size 6: **2,300**, size 7: **2,898**, size 10: **43,680**, and a size 10 product of 1.76 × 10³³ |
| size 5 below 855, size 8 below 4,797 | ❌ closest had about one wrong factor |
| size 9 below 7,191 | ❌ closest cost 4 |
| size 4 at 400 and below, a few minutes | ❌ closest cost 4. The famous 351 stands |

### Constant-weight codes

| run | result |
|---|---|
| A(29,12,11) ≥ 88 from scratch (the record is 88), 60 s | missed by 179 excess overlap: from-scratch runs are hopeless at this size |
| A(26,12,11) ≥ 43 seeded from the 42-word record, 90 s | closest had excess 6 |
| added restart-from-best and Metropolis acceptance, 60 s | closest excess 5 |

### Ramsey

| run | result |
|---|---|
| R(4,4) > 17 from random | found in milliseconds; matches Paley |
| R(6,8) > 135 extending Cremer's K<sub>134</sub>, random copy vertex | started at 11,941 conflicts: a bad copy choice |
| same, choosing the best vertex to copy and the best colour for the edge to its twin | starts at 338 and repairs to about 190 in 60 s on 4 threads. Needs Cremer's extra moves |
