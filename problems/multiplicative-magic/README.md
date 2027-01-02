# Multiplicative magic squares

> Fill an *n* × *n* grid with different whole numbers so that every row, every column and both diagonals **multiply** to the same product. How small can that product be? And how small can the largest number in the grid be?

Christian Boyer's site [keeps the best known values](http://www.multimagie.com/English/Multiplicative.htm) for both questions and asks for smaller ones. We compared against its table on 31 Dec 2026.

## Smaller products

| size | on Boyer's site | **ours** | lower by |
|:--|--:|--:|--:|
| 10 × 10 | 277,563,225,139,200,000 | **[97,147,128,798,720,000](../../results/multiplicative-magic/n10-97147128798720000.txt)** | 65% |
| 12 × 12 | 3.23 × 10²² | **[31,237,853,559,486,013,440,000](../../results/multiplicative-magic/n12-31237853559486013440000.txt)** | 3% |
| 16 × 16 | 1.03 × 10³⁵ | **[25,627,847,138,854,526,115,244,670,976,000,000](../../results/multiplicative-magic/n16-25627847138854526115244670976000000.txt)** | 75% |

The smallest product is known up to 9 × 9 ([OEIS A114060](https://oeis.org/A114060)). For 10 × 10, Luke Pebody [suspects](http://www.multimagie.com/English/Multiplicative10_.htm) that 43,716,207,959,424,000 can be reached, but we know of nobody who has built that square.

## The smallest possible largest number

| size | on Boyer's site | **cannot go below** | square that reaches it |
|:--|--:|--:|:--|
| 8 × 8 | 117 | **117** | Boyer's site, [ours](../../results/multiplicative-magic/n8-1307674368000.txt) |
| 9 × 9 | 153 | **153** | Boyer's site, [ours](../../results/multiplicative-magic/n9-266765571072000.txt) |
| 10 × 10 | 290 | **190** | **[ours](../../results/multiplicative-magic/n10-152056375511040000.txt)** |
| 11 × 11 | 238 | **231** | **[ours](../../results/multiplicative-magic/n11-46833363657400320000.txt)** |
| 12 × 12 | 276 | **276** | Boyer's site, [ours](../../results/multiplicative-magic/n12-32315020923606220800000.txt) |
| 13 × 13 | 350 | **350** | Boyer's site, [ours](../../results/multiplicative-magic/n13-35288002848577993113600000.txt) |
| 14 × 14 | 406 | **406** | Boyer's site, [ours](../../results/multiplicative-magic/n14-30700562478262854008832000000.txt) |
| 15 × 15 | 465 | **465** | Boyer's site, [ours](../../results/multiplicative-magic/n15-11420609241913781691285504000000.txt) |
| 16 × 16 | 848 | **540** | **[ours](../../results/multiplicative-magic/n16-25627847138854526115244670976000000.txt)** |
| 17 × 17 | 627 | **627** | Boyer's site, [ours](../../results/multiplicative-magic/n17-34085036694676519733275412398080000000.txt) |
| 18 × 18 | not listed | **702** | **[ours](../../results/multiplicative-magic/n18-98369415900836435950232840180858880000000.txt)** |
| 19 × 19 | not listed | **779** | **[ours](../../results/multiplicative-magic/n19-241988763116057632437572786844912844800000000.txt)** |
| 20 × 20 | not listed | **860** | **[ours](../../results/multiplicative-magic/n20-62433100883942869168893779005987513958400000000.txt)** |
| 21 × 21 | not listed | **943** | **[ours](../../results/multiplicative-magic/n21-201034584846296038723837968399279794946048000000000.txt)** |
| 22 × 22 | not listed | **1,034** | **[ours](../../results/multiplicative-magic/n22-1247218564386420624242690755949131847845281792000000000.txt)** |
| 23 × 23 | not listed | **1,173** | **[ours](../../results/multiplicative-magic/n23-1272162935674149036727544571068114484802187427840000000000.txt)** |
| 24 × 24 | not listed | **1,272** | **[ours](../../results/multiplicative-magic/n24-2831834694810655755755514215197622843169669214371840000000000.txt)** |
| 25 × 25 | not listed | **1,421** | **[ours](../../results/multiplicative-magic/n25-10676016799436172199198288591295038118749652938181836800000000000.txt)** |

**Every size from 8 to 25 is now settled.** Boyer's table stops at 17 and marks sizes 8 to 17 with "≤", meaning best known so far. We found no published squares for 18 to 25.

What about every size at once? For big squares the largest number must be at least about 3.26 *n*², and a simple recipe gives about *n*² ln *n*. [Short proof](all-sizes.md).

### Why it cannot go lower

Take 9 × 9 and suppose no number is above 152.

1. If a prime divides the product, every row needs a multiple of it. The rows share no numbers, so there must be at least 9 multiples. 17 has only 8 multiples up to 152, so 17 is out, and so is every larger prime.
2. That leaves exactly 81 usable numbers. All 81 must go in the square.
3. Together they hold 113 factors of 2. Every row needs the same amount, so the total must be a multiple of 9. **It isn't.**

In the other sizes a few usable numbers can be left out, and that isn't enough. Take 10 × 10 and suppose no number is above 189.

1. There are 104 usable numbers and 100 places, so exactly 4 are left out.
2. All 104 together hold 18 factors of 11. The square's share must be a multiple of 10, so the 4 left out must hold at least 8 of them.
3. They can't. Only 121 has two factors of 11, so any 4 numbers hold 5 at most.

Every size has a reason like this. Sometimes it takes several primes at once, and some count double or more:

| size | largest number tried | usable | left out | factors counted | must leave out | can leave out |
|:--|--:|--:|--:|:--|--:|--:|
| 8 × 8 | 116 | 67 | 3 | 3, 7, 11 | 11 | 10 |
| 9 × 9 | 152 | 81 | 0 | 2 | 5 | 0 |
| 10 × 10 | 189 | 104 | 4 | 11 | 8 | 5 |
| 11 × 11 | 230 | 129 | 8 | 11 | 10 | 9 |
| 12 × 12 | 275 | 148 | 4 | 13 | 10 | 5 |
| 13 × 13 | 349 | 186 | 17 | 5, 7, 11, and 17, 19, 23 double | 54 | 53 |
| 14 × 14 | 405 | 208 | 12 | 17, 19 | 18 | 15 |
| 15 × 15 | 464 | 243 | 18 | 17, 19 | 23 | 21 |
| 16 × 16 | 539 | 285 | 29 | [nine primes](../../verify/magic_limits.py), weighted 1 to 4 | 196 | 195 |
| 17 × 17 | 626 | 317 | 28 | 13, 19, 23 | 40 | 38 |
| 18 × 18 | 701 | 360 | 36 | [eleven primes](../../verify/magic_limits.py), weighted 1 to 6 | 410 | 409 |
| 19 × 19 | 778 | 388 | 27 | 11, and 23, 29, 31 double | 68 | 67 |
| 20 × 20 | 859 | 436 | 36 | 7, 11, 29, 31, and 23 double | 89 | 88 |
| 21 × 21 | 942 | 485 | 44 | 17, 23, 29, 31, 37 | 59 | 58 |
| 22 × 22 | 1,033 | 520 | 36 | 17, 29, 31, 37 | 47 | 46 |
| 23 × 23 | 1,172 | 591 | 62 | 7, 11, 13, and 17, 19, 29, 31, 37, 41 double | 216 | 214 |
| 24 × 24 | 1,271 | 627 | 51 | 19, 29, 31, 37 | 66 | 64 |
| 25 × 25 | 1,420 | 703 | 78 | 19, 29, 31, 37, 41, 43, 47 | 103 | 101 |

**[Lean](../../lean/magic) has checked all 18, with nothing assumed.** It also checks our squares, so all 18 limits are proved exact. A [short program](../../verify/magic_limits.py) checks the table above without Lean. For sizes 8 to 17, two solvers, CP-SAT and SCIP, [agree](../../tools/magic_limit.py) as well.

Michael Quist [used divisibility in a similar way](http://www.multimagie.com/English/QuistMaxNbMMC.htm) for multiplicative magic *cubes* in 2008. We found no such argument for these squares: Boyer's site calls 117 and 153 "probably the smallest possible".

The OEIS [lists 160 and 225](https://oeis.org/A194941) for sizes 8 and 9 (read 31 Dec 2026). Those are out of date: the squares above reach 117 and 153. It has no values past 9.

The same test gives 45, 66 and 91 for sizes 5, 6 and 7, matching the known values. No mathematician has reviewed this yet.

## One to check with a calculator

Every line of this 10 × 10 multiplies to 97,147,128,798,720,000:

```text
437  45   6 120 110  21  17  10 156 112
175  44  54 138  15  52  76  85   8  42
 30 119  64 133  92 135 104  11   9  25
 14  65  12 204   3   4  90 368 525 209
160  16  95   1 105 102  66  63 345  26
 22  56  91  72 285  75  23  80   2 153
 24  19  68 130  84  40  27  70  55  69
 51 225  35  33  32 161  20  13 114  48
 39  46 165   7  34  38 200 108  28  60
 18  36 115 100  78  88  49  57 136   5
```

**How sure we are.** The squares are right: that takes seconds to verify. "Best known" means better than the table on Boyer's site, and we found no newer claim in the OEIS or on GitHub on 31 Dec 2026. We sent the squares to Boyer on 1 Jan 2027.

## Check them

```sh
python verify/multmagic.py results/multiplicative-magic/*.txt
python verify/magic_limits.py         # the limits, one line of arithmetic per size
python verify/maxnumber.py 10 189     # the same for 10 × 10, by trying every choice
python tools/magic_limit.py 16 539    # needs OR-tools
```

## How they were found

1. **Pick a target.** [`tools/magic_score.py`](../../tools/magic_score.py) estimates how many squares a product should have. It treats the lines as independent, so it is a guide and not a proof.
2. **Fill the grid.** [`src/bin/multmagic.rs`](../../src/bin/multmagic.rs) starts from random divisors, then swaps and replaces them until every line has the right number of 2s, 3s, 5s and so on. It accepts some bad moves early and fewer as it cools.
3. **Aim lower** and repeat.

```sh
python tools/magic_score.py max 10 190
cargo run --release --bin multmagic -- --n 10 --exponents 14,8,4,2,1,1,1,1 --max-number 190 --time 60
```

For sizes 18 to 25 the best target was the product that leaves the most ways to choose the numbers, followed by one slow run of up to 20 minutes per try.

The tool needs NumPy. Many runs miss by one or two prime factors, so expect to try several `--rng` values.
