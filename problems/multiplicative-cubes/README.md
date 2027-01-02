# Multiplicative magic cubes

> Fill an *n* × *n* × *n* cube with different whole numbers so that every row, every column, every pillar and all 4 space diagonals **multiply** to the same product. How small can the largest number be? And how small can the product be?

This is the 3D version of [multiplicative magic squares](../multiplicative-magic). Christian Boyer's site [keeps the best known cubes](http://www.multimagie.com/English/MultiplicCubes.htm) and asks for better ones. We compared against its table on 31 Dec 2026.

## Results

**Smallest largest number**

| size | on Boyer's site | **ours** | lower by | cannot go below |
|:--|--:|--:|--:|--:|
| 4 × 4 × 4 | 351 (Shirakawa, 2010) | **[280](../../results/multiplicative-cubes/n4-max280-13305600.txt)** | 20% | 221 |
| 6 × 6 × 6 | 5,225 (Shirakawa, 2010) | **[2,300](../../results/multiplicative-cubes/n6-max2300-4857356439936000.txt)** | 56% | 817 |
| 7 × 7 × 7 | 2,912 (Shirakawa) | **[2,898](../../results/multiplicative-cubes/n7-max2898-44881973505008640000.txt)** | 0.5% | 1,381 |
| 10 × 10 × 10 | 511,270 (Krison, 2017) | **[43,680](../../results/multiplicative-cubes/n10-max43680-8011018705971969475553525760000000000.txt)** | 91% | 4,811 |

**Smallest product**

| size | on Boyer's site | **ours** | |
|:--|--:|--:|--:|
| 10 × 10 × 10 | 2.11 × 10³⁶ (Krison, 2017) | **[1.76 × 10³³](../../results/multiplicative-cubes/n10-max55200-1761010026462929274775142400000000.txt)** | about 1,200 times smaller |

Three things to know when reading these tables:

- They are for **magic** cubes, where the 4 space diagonals work too. Boyer's site also lists *semi-magic* cubes, where those diagonals may fail, with lower numbers: 2,262 for size 6 and 17,400 for size 10. We do not beat those.
- Shirakawa's size 7 cube also has magic *broken* space diagonals. Ours was not built to have them.
- The last column is [Michael Quist's lower bound](http://www.multimagie.com/English/QuistMaxNbMMC.htm) from 2008. There is still a lot of room between it and any known cube.

## The open question: can any cube stay below 351?

**Yes. [Ours](../../results/multiplicative-cubes/n4-max280-13305600.txt) goes down to 280.**

Boyer's site lists this among its [unsolved problems](http://www.multimagie.com/English/Problems.htm): what is the smallest possible largest number in a multiplicative magic cube of *any* size? The best known was 351, in Shirakawa's 4 × 4 × 4 cube from 2010.

What's left: [Quist showed](http://www.multimagie.com/English/QuistMaxNbMMC.htm) that a 4 × 4 × 4 cube can't go below 221. So the answer for that size is somewhere from 221 to 280.

## One to check with a calculator

Every line of this 4 × 4 × 4 multiplies to 13,305,600. The 4 layers, front to back:

```text
 12 275  96  42
 55 216  35  32
140   8  90 132
144  28  44  75

110  27  70  64
 24  50  48 231
 18  56  88 150
280 176  45   6

 80  14  60 198
 63  16  66 200
240 220  84   3
 11 270  40 112

126 128  33  25
160  77 120   9
 22 135  20 224
 30  10 168 264
```

**How sure we are.** The cubes are right: that takes seconds to verify. "Best known" means better than the table on Boyer's site. We found no newer claim in a web and GitHub search on 31 Dec 2026, or in another for the 4 × 4 × 4 on 1 Jan 2027, but we could have missed one. We sent the cubes to Boyer on 1 Jan 2027.

## Check them

```sh
python verify/magiccube.py results/multiplicative-cubes/*.txt
```

## How they were found

### The 4 × 4 × 4: never break a line

The usual search shuffles numbers until the lines happen to match. For 4 × 4 × 4 that stalls: our own tries never got back to 351. So [`src/bin/cubewalk.rs`](../../src/bin/cubewalk.rs) turns it around:

1. **Start with a cube whose lines all match**, with huge or repeated numbers in it.
2. **Only make moves that keep every line right.** Take a box of 8 cells. Multiply 4 alternating corners by a prime, and divide the other 4 by it. Every line that meets the box gains the prime once and loses it once. Pairs of boxes take care of the space diagonals.
3. **Push the big numbers down** until all are small and different.

```sh
cargo run --release --bin cubewalk -- --n 4 --max-number 320 --time 600
```

It reaches the 400s in seconds. The 280 took about 75 minutes of processor time, and two more hours aimed below it found nothing.

### The other sizes: shuffle and repair

1. **Spread the big primes.** Primes such as 11, 13, 17 and 19 are placed with a *Latin cube*, a pattern in which every line meets each of them exactly once. Those primes are then right from the start and stay right.
2. **Fill in the small factors.** [`src/bin/magiccube.rs`](../../src/bin/magiccube.rs) puts random numbers made of 2s, 3s, 5s and so on in the rest, then swaps and replaces them until every line has the right amount of each. Most moves trade a number for a nearly identical one. It accepts some bad moves early and fewer as it cools.
3. **Aim lower** and repeat.

```sh
cargo run --release --bin magiccube -- --n 6 --max-number 5200 --spread 11,13,17,19 --exponents 10,6,4,3
cargo run --release --bin magiccube -- --n 10 --max-number 100000 --spread 11,13,17,19,23,29,31,37/7,49 --exponents 30,18,10
```

Both usually beat the old record within a minute on one core. The best cubes above took hours of repeated, longer runs on up to 14 cores.
