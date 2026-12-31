# Multiplicative magic cubes

> Fill an *n* × *n* × *n* cube with different whole numbers so that every row, every column, every pillar and all 4 space diagonals **multiply** to the same product. How small can the largest number be? And how small can the product be?

This is the 3D version of [multiplicative magic squares](../multiplicative-magic). Christian Boyer's site [keeps the best known cubes](http://www.multimagie.com/English/MultiplicCubes.htm) and asks for better ones. We compared against its table on 31 Dec 2026.

## Results

**Smallest largest number**

| size | on Boyer's site | **ours** | lower by | cannot go below |
|:--|--:|--:|--:|--:|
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

## The open question

The smallest largest number known for a cube of **any** size is [351](http://www.multimagie.com/English/Problems.htm), in Shirakawa's 4 × 4 × 4 cube from 2010. Nobody knows whether 350 or less is possible. We have not beaten it: our 4 × 4 × 4 tries did not even get back to 351.

## One to check with a calculator

Every line of this 6 × 6 × 6 multiplies to 4,857,356,439,936,000. The 6 layers, front to back:

```text
 336 1610 1980  104   51  855
 585 2280  204  115  252  616
2208   99   28  171 2275 2040
 595  130  456 1260   88 1242
  55 1512  690 1190 1368   52
 342   68 1365 1584 1380   70

 306  234  380  360  770  644
  75 1104 2079 1820  136  114
 455 1330  510  184  648  132
1386  108  483   17 1900 2080
 228  238 1040 1188  414  175
1472  550   24 1995   91 1377

1925  192  368  357 1539   65
 476   78  570  540 1232  345
  30 1449  825  624  816  266
1824  255  468  110  322  630
 276 1320   42  798  650  612
 351  665 1428  460   15 2112

 304  102  819  198 2300  420
 264 1050   46  952  285 1404
2295  780 1216  315  308   23
  92  792  210 1710  546  340
1911   38  765 1840   48  990
 150 1932  660   26  918 1064

  69 1650  140 1596  416  459
 912 1071  364  297  575   80
 924   20 1863  680   95 2184
 390 2128  425 1288  162   66
1800  207  176  195  714  532
 119  312  684   60 1848 1725

1170  399  153 1150   84  704
 966   22 1200  152  702 1785
  76 1632  182 1155  138 1350
  90  805  528  936 1020  133
 408 1300 1197   12  385 1656
1540  324  230 2142 1520   13
```

**How sure we are.** The cubes are right: that takes seconds to verify. "Best known" means better than the table on Boyer's site. We found no newer claim in a web and GitHub search on 31 Dec 2026, but we could have missed one. The cubes have not been sent to Boyer.

## Check them

```sh
python verify/magiccube.py results/multiplicative-cubes/*.txt
```

## How they were found

1. **Spread the big primes.** Primes such as 11, 13, 17 and 19 are placed with a *Latin cube*, a pattern in which every line meets each of them exactly once. Those primes are then right from the start and stay right.
2. **Fill in the small factors.** [`src/bin/magiccube.rs`](../../src/bin/magiccube.rs) puts random numbers made of 2s, 3s, 5s and so on in the rest, then swaps and replaces them until every line has the right amount of each. Most moves trade a number for a nearly identical one. It accepts some bad moves early and fewer as it cools.
3. **Aim lower** and repeat.

```sh
cargo run --release --bin magiccube -- --n 6 --max-number 5200 --spread 11,13,17,19 --exponents 10,6,4,3
cargo run --release --bin magiccube -- --n 10 --max-number 100000 --spread 11,13,17,19,23,29,31,37/7,49 --exponents 30,18,10
```

Both usually beat the old record within a minute on one core. The best cubes above took hours of repeated, longer runs on up to 14 cores.
