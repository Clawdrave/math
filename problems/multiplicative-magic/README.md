# Multiplicative magic squares

> Fill an *n* × *n* grid with different whole numbers so that every row, every column and both diagonals **multiply** to the same product. How small can that product be?

The smallest product is known up to 9 × 9 ([OEIS A114060](https://oeis.org/A114060)). For 10 × 10 it is open, and Christian Boyer's site [asks for smaller ones](http://www.multimagie.com/English/Multiplicative.htm).

## Result

| 10 × 10 square | product |
|:--|--:|
| [best on Boyer's site](http://www.multimagie.com/English/Multiplicative10_.htm), 2005 (checked 31 Dec 2026) | 277,563,225,139,200,000 |
| **[ours](../../results/multiplicative-magic/n10-211295005137216000.txt)** | **211,295,005,137,216,000** |

That is 24% smaller.

```text
 15 114  26 102  75   7 609 184  36  22
322  63  20  24   9  25  33 174  52 323
216  85 385  19  78   8  23  45 203  12
 34   2   6 368 551  66 105  91  50  81
 39  28 290  99   1  51 180  38 138 140
 57 145   3  70 115 234   4 204  44 126
 55 117 207  29  64 133  68  35  27  10
 40 165 513   5 238 116  13  18  42  46
 87  32 119  21  54  92  90  11  95  65
 14  69  16 585  77 135  76  30  17  58
```

You can check it with a calculator: multiply any row, column or diagonal.

**How sure we are.** The square is right: that takes seconds to verify. "Smallest known" means we found nothing smaller on Boyer's site, in the OEIS or on GitHub on 31 Dec 2026. It has not been sent to Boyer.

**It is probably not the smallest possible.** Luke Pebody [suspects](http://www.multimagie.com/English/Multiplicative10_.htm) that 43,716,207,959,424,000 can be reached, but we know of nobody who has built that square.

## Check it

```sh
python verify/multmagic.py results/multiplicative-magic/n10-211295005137216000.txt
```

## How it was found

1. **Pick a product.** [`tools/magic_products.py`](../../tools/magic_products.py) lists products with enough small divisors to fill the grid, and how much wiggle room each one leaves.
2. **Fill the grid.** [`src/bin/multmagic.rs`](../../src/bin/multmagic.rs) starts from random divisors, then swaps and replaces them until every line has the right number of 2s, 3s, 5s and so on. It accepts some bad moves early and fewer as it cools.
3. **Aim lower** and repeat. The first record took 14 seconds. Lower products leave less room and take longer.

```sh
python tools/magic_products.py 10 2e17 2.12e17
cargo run --release --bin multmagic -- --n 10 --exponents 9,7,3,2,1,1,1,1,1,1,0 --time 600
```

Most runs miss by one or two prime factors, so expect to try several `--rng` values.
