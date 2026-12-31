# Multiplicative magic squares

> Fill an *n* × *n* grid with different whole numbers so that every row, every column and both diagonals **multiply** to the same product. How small can that product be?

The smallest product is known up to 9 × 9 ([OEIS A114060](https://oeis.org/A114060)). For 10 × 10 it is open, and Christian Boyer's site [asks for smaller ones](http://www.multimagie.com/English/Multiplicative.htm).

## Result

| 10 × 10 square | product |
|:--|--:|
| [best on Boyer's site](http://www.multimagie.com/English/Multiplicative10_.htm), 2005 (checked 31 Dec 2026) | 277,563,225,139,200,000 |
| **[ours](../../results/multiplicative-magic/n10-140863336758144000.txt)** | **140,863,336,758,144,000** |

That is 49% smaller.

```text
  34  110   90  133   23  116   56   65   81    4
  55  377   72   18  238    3   70  152  115    6
   8   21   84   13   54   50   17  120  319  437
  49   60   69  240   76    1   99   58  170   39
 138   12   11  290   10  119   78  105  114   24
  87  102   95  207   26   22   45   28   32   35
 156  161    5   30  132   80   57    9   14  493
  27   19  203   68   25  189   40   46   52   44
 100   36  221    2  174  171   92   33    7  140
  38   20   16   77   42 1196   29   51   15  135
```

You can check it with a calculator: multiply any row, column or diagonal.

**How sure we are.** The square is right: that takes seconds to verify. "Smallest known" means we found nothing smaller on Boyer's site, in the OEIS or on GitHub on 31 Dec 2026. It has not been sent to Boyer.

**It is probably not the smallest possible.** Luke Pebody [suspects](http://www.multimagie.com/English/Multiplicative10_.htm) that 43,716,207,959,424,000 can be reached, but we know of nobody who has built that square.

## Check it

```sh
python verify/multmagic.py results/multiplicative-magic/n10-140863336758144000.txt
```

## How it was found

1. **Pick a product.** [`tools/magic_products.py`](../../tools/magic_products.py) lists products with enough small divisors to fill the grid, and how much wiggle room each one leaves.
2. **Fill the grid.** [`src/bin/multmagic.rs`](../../src/bin/multmagic.rs) starts from random divisors, then swaps and replaces them until every line has the right number of 2s, 3s, 5s and so on. It accepts some bad moves early and fewer as it cools.
3. **Aim lower** and repeat. The first record took 14 seconds. Lower products leave less room and take longer.

```sh
python tools/magic_products.py 10 1.37e17 1.42e17
cargo run --release --bin multmagic -- --n 10 --exponents 10,6,3,2,1,1,1,1,1,1,0 --time 600
```

Most runs miss by one or two prime factors, so expect to try several `--rng` values.
