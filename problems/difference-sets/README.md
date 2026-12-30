# Difference sets that can't exist

> A *(v, k, λ)* **difference set** is a set of *k* elements in a group of size *v* where every non-zero element is a difference of two of them in exactly *λ* ways. For which numbers do they exist?

[Dan Gordon's table](https://github.com/dmgordo/difference-sets) tracks the answer for abelian groups. We close **69 open entries, covering 32 parameter sets**, in two rounds. Round one rules out 8 parameter sets in *every* abelian group of that order, six of them new. [Round two](#round-two-26-more) uses a stronger search and adds 26.

The other two from round one were already covered by [Zhang, Hang and Li](https://arxiv.org/abs/2612.19184) three weeks earlier.

> **Correction, 30 Dec 2026.** This page first called all eight new. We had missed that paper, which rules out every unknown cyclic Hadamard difference set up to *v* = 1,000,000. That includes (371659, 185829, 92914) and (577907, 288953, 144476). Our proofs of those two still stand, but they came second.

## Round one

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

## Round two: 26 more

Same idea, with three changes:

- **Any number of classes.** The group is sorted into *m* classes for any *m* dividing *v* with gcd(*m*, *n*) = 1, not just a prime. *C*ₘ has to be a quotient of the group.
- **Any factor dropped.** *n* = *N*·*Q* for any divisor *Q*, not just the full power of one prime. The lemma for *Q* is proved with multipliers that come from smaller, already proved *Q*. All the multipliers found this way are combined into one group *T*.
- **Full search instead of one congruence.** The checker goes through *every* list of class counts that is constant on the orbits of *T* and has the right sum, sum of squares and shifted products, building up through smaller quotients. For each row below there are none.

The multiplier argument is the same as above, with *m* in place of *p*. The shift is fixed by all of *T* when gcd(*k*, *m*) = 1 or some *t* in *T* has gcd(*t* − 1, *m*) = 1, and the checker requires one of those. It also uses one classical fact (Turyn): if some power of *q* is −1 mod *m* and *q*²ᶜ divides *n*, all counts agree mod *q*ᶜ.

| (v, k, λ) | groups that were open | classes m | class size |
|:--|:--|--:|--:|
| (10791, 1080, 108) | C3 × C3597 | 1199 | 9 |
| (31536, 12615, 5046) | C3 × C10512, C31536 | 292 | 108 |
| (41140, 7183, 1254) | C11 × C3740 | 85 | 484 |
| (42883, 7147, 1191) | C42883 | 2257 | 19 |
| (62403, 19025, 5800) | C62403 | 183 | 341 |
| (62656, 20886, 6962) | C2 × C31328, C4 × C15664, C8 × C7832 | 979 | 64 |
| (76175, 38087, 19043) | C5 × C15235 | 1385 | 55 |
| (182208, 18850, 1950) | C2 × C91104, C4 × C45552, C8 × C22776 | 219 | 832 |
| (194103, 23607, 2871) | C3 × C64701 | 553 | 351 |
| (199424, 15624, 1224) | 12 groups | 779 | 256 |
| (220095, 68257, 21168) | C220095 | 335 | 657 |
| (234325, 36225, 5600) | C5 × C46865 | 1339 | 175 |
| (272251, 71875, 18975) | C272251 | 1691 | 161 |
| (303660, 131313, 56784) | C3 × C101220 | 1205 | 252 |
| (334645, 39184, 4588) | C334645 | 2159 | 155 |
| (338283, 115851, 39675) | C3 × C3 × C37587, C3 × C112761 | 1139 | 297 |
| (346580, 56203, 9114) | C346580 | 172 | 2015 |
| (350350, 28189, 2268) | C7 × C50050 | 325 | 1078 |
| (362349, 90588, 22647) | C3 × C120783, C362349 | 3097 | 117 |
| (388575, 141600, 51600) | C5 × C77715, C15 × C25905 | 1727 | 225 |
| (414428, 110903, 29678) | C19 × C21812 | 287 | 1444 |
| (436653, 207600, 98700) | C3 × C145551 | 203 | 2151 |
| (480187, 51912, 5612) | C480187 | 127 | 3781 |
| (536976, 8226, 126) | C3 × C6 × C29832, C3 × C12 × C14916, C6 × C6 × C14916 | 1243 | 432 |
| (543600, 77658, 11094) | 12 groups | 755 | 720 |
| (548303, 264328, 127428) | C548303 | 203 | 2701 |

The two rows with 12 groups are listed in [`orbits.json`](../../results/difference-sets/orbits.json). Unlike round one, these close only the groups listed. Other groups with the same parameters were already settled or claimed by others.

```sh
python verify/diffset_orbits.py          # 20 of the 26
python verify/diffset_orbits.py --all    # all of them, up to about 25 minutes
```

## How it was checked

**Round two.** [`tools/orbits.rs`](../../tools/orbits.rs) found the cases and [`verify/diffset_orbits.py`](../../verify/diffset_orbits.py), written separately, proves all 26 again. On known difference sets, the search raised no false alarm on the 748 it could test. The checker raised none on the 80 Paley sets it could finish, and 17 of those go through the new lemma step. One more hit, (262548, 10197, 396), is left out because the second program couldn't finish it.

**Round one.**

- [`tools/classzero.py`](../../tools/classzero.py) found the cases. Run on all **32,660** entries where a difference set is known to exist, it flags none. The full test really applies to 30,616 of those parameter sets, though most are one family (Paley).
- [`verify/diffset.py`](../../verify/diffset.py) was written separately and proves all eight again.
- The lemma is false for some primes, for example *p* = 7 with *Q* = 2 or 4. Both programs refuse those cases, and the tests check that.

No mathematician has reviewed this yet.

## Prior work, checked 30 Dec 2026

- **Gordon's table** (22 Dec 2026): every entry in both rounds open. For four other groups with the round one parameters it already says "No", which agrees with us.
- **[Johnson's proposed updates 3.0](https://doi.org/10.5281/zenodo.25587883)** (24 Dec 2026), which settles most of the table: every entry in both rounds left open there, though its review notes point to the paper below for two from round one. For round two we searched the text of the whole archive.
- **[Zhang, Hang and Li](https://arxiv.org/abs/2612.19184)** (10 Dec 2026): claims no cyclic Hadamard difference sets beyond the known families up to *v* = 1,000,000. Covers our two cyclic cases with *v* = 4*λ* + 3. Round two found four more of that kind, which we left out.
- **[GSI-R-0024](https://github.com/Generalised-Superintelligence/Cyclic-Difference-Sets)**: our cyclic cases are listed "undecided". It doesn't cover non-cyclic groups this large.
- Recent arXiv papers on [forbidden multipliers](https://arxiv.org/abs/2511.10231) and the [multiplier](https://arxiv.org/abs/2612.07668) [conjecture](https://arxiv.org/abs/2612.09665): none of our parameters appear.

This area is moving daily, so someone may have an unpublished or very recent proof we couldn't find.
