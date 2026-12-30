# Difference sets that can't exist

> A *(v, k, λ)* **difference set** is a set of *k* elements in a group of size *v* where every non-zero element is a difference of two of them in exactly *λ* ways. For which numbers do they exist?

[Dan Gordon's table](https://github.com/dmgordo/difference-sets) tracks the answer for abelian groups. We rule out 8 parameter sets, in *every* abelian group of that order. **Six of them, 11 open entries, look new.** The other two were already covered by [Zhang, Hang and Li](https://arxiv.org/abs/2612.19184) three weeks earlier.

> **Correction, 30 Dec 2026.** This page first called all eight new. We had missed that paper, which rules out every unknown cyclic Hadamard difference set up to *v* = 1,000,000. That includes (371659, 185829, 92914) and (577907, 288953, 144476). Our proofs of those two still stand, but they came second.

## Results

| (v, k, λ) | groups that were open | p | class size w | Q |
|:--|:--|--:|--:|--:|
| (5461, 2640, 1276) | C5461 | 127 | 43 | 4 |
| (50517, 17301, 5925) | C3 × C16839, C3 × C3 × C5613 | 1871 | 27 | 9 |
| (112903, 56451, 28225) | C127 × C889 | 127 | 889 | 2 |
| (117221, 23445, 4689) | C117221 | 127 | 923 | 4 |
| (229159, 89118, 34657) | C229159 | 1723 | 133 | 11 |
| (371659, 185829, 92914) | C371659 (not new) | 631 | 589 | 5 |
| (454653, 113664, 28416) | C9 × C50517, C3 × C3 × C50517, C3 × C9 × C16839, C3 × C3 × C3 × C16839, C3 × C3 × C3 × C3 × C5613 | 1871 | 243 | 9 |
| (577907, 288953, 144476) | C577907 (not new) | 491 | 1177 | 27 |

```sh
python verify/diffset.py
```

## One you can check by hand: (5461, 2640, 1276)

Here *v* = 43 · 127 and *n* = *k* − *λ* = 1364 = 4 · 11 · 31. Sort the group into 127 classes of 43 elements and count how many elements of the set land in each class.

1. The powers of 11 and the powers of 31, mod 127, are the same 63 numbers. By the argument below, after a shift the counts don't change when class *i* moves to class *ti*, for any of those 63 numbers *t*.
2. So the 126 non-zero classes split into two orbits of 63, and each orbit has one constant count. The count in class 0 is therefore 2640 mod 63 = **57**, or 57 plus a multiple of 63.
3. A class has only **43** elements. Contradiction.

## The argument

Let *D* be a (v, k, λ) difference set in an abelian group and *n* = *k* − *λ*. Take an odd prime *p* dividing *v* but not *n*, and put *w* = *v*/*p*. Let *E* in **Z**[C*p*] be the class counts, so 0 ≤ *E*ᵢ ≤ *w*, ΣE = *k* and *E E*⁽⁻¹⁾ = *n* + *λw*·C*p*. Write *n* = *N*·*Q*, where *Q* is the full power of one prime *q* in *n*.

**Lemma (checked by computer for each case).** Every *X* in **Z**[C*p*] with *X X*⁽⁻¹⁾ = *Q*² is ±*Q g* for some *g* in C*p*.
Since *Q*² is a power of *q*, the classical multiplier theorem says *q* fixes a shift of *X*. So *X* is constant on the orbits of *q*, and with ΣX = *Q* and ΣX² = *Q*² only a short list of vectors is left. The checker goes through all of them.

**Multipliers.** Let *t* be a power of *every* prime *r* dividing *N*, mod *p*. Put *B* = *E*⁽ᵗ⁾*E*⁽⁻¹⁾ − *λw*·C*p*.
- For a non-trivial character χ, the map ζ → ζᵗ fixes every prime ideal above each such *r*. So χ(*E*⁽ᵗ⁾) and χ(*E*) are divisible by the same powers of those ideals, and *N* divides χ(*B*). For the trivial character, *B* sums to *k*² − *λv* = *n*, which *N* also divides.
- Since *p* doesn't divide *N*, Fourier inversion gives *B* = *N X* with *X* in **Z**[C*p*]. Then *X X*⁽⁻¹⁾ = *n*²/*N*² = *Q*² and ΣX = *Q*, so the lemma gives *X* = *Q g*, and *B* = *n g*.
- Multiplying *B* = *n g* by *E* gives *E*⁽ᵗ⁾ = *E g*. So *t* only shifts *E*.

These *t* form a cyclic group *T* of order *o* > 1, and one shift of *E* is fixed by all of it. The non-zero classes then split into (*p* − 1)/*o* orbits of size *o* with constant counts, so

- *E*₀ ≡ *k* and *E*₀² ≡ *n* + *λw* (mod *o*), with 0 ≤ *E*₀ ≤ *w*,
- and the orbit counts must add up to (*k* − *E*₀)/*o*, with squares adding up to (*n* + *λw* − *E*₀²)/*o*.

For each row above, no *E*₀ works. ∎

The multiplier step is McFarland's idea (1970). The usual textbook version needs *N* > *λ*. That fails for *N* = 341 in the example, which may be why this case was still open.

## How it was checked

- [`tools/classzero.py`](../../tools/classzero.py) found the cases. Run on all **32,660** entries where a difference set is known to exist, it flags none. The full test really applies to 30,616 of those parameter sets, though most are one family (Paley).
- [`verify/diffset.py`](../../verify/diffset.py) was written separately and proves all eight again.
- The lemma is false for some primes, for example *p* = 7 with *Q* = 2 or 4. Both programs refuse those cases, and the tests check that.

No mathematician has reviewed this yet.

## Prior work, checked 30 Dec 2026

- **Gordon's table** (22 Dec 2026): all 13 entries open. For four other groups with these parameters it already says "No", which agrees with us.
- **[Johnson's proposed updates 3.0](https://doi.org/10.5281/zenodo.25587883)** (24 Dec 2026), which settles most of the table: all 13 left open there, though its review notes point to the paper below for two of them.
- **[Zhang, Hang and Li](https://arxiv.org/abs/2612.19184)** (10 Dec 2026): claims no cyclic Hadamard difference sets beyond the known families up to *v* = 1,000,000. Covers our two cyclic cases with *v* = 4*λ* + 3.
- **[GSI-R-0024](https://github.com/Generalised-Superintelligence/Cyclic-Difference-Sets)**: our five cyclic cases are listed "undecided". It doesn't cover non-cyclic groups this large.
- Recent arXiv papers on [forbidden multipliers](https://arxiv.org/abs/2511.10231) and the [multiplier](https://arxiv.org/abs/2612.07668) [conjecture](https://arxiv.org/abs/2612.09665): none of our parameters appear.

This area is moving daily, so someone may have an unpublished or very recent proof we couldn't find.
