# A smaller constant for geometric dominating sets

31 Dec 2026. Lean has checked the main proof. **No mathematician has read it yet.** The paper is [on Hexagon](https://hexagonmath.org/2701.01424v1), posted 2 Jan 2027.

## In plain words

Put points on an *n × n* grid so that every cell is on a straight line through two of them. *D(n)* is the fewest points that can do it.

It was known that *D(n)* grows like *n*<sup>2/3</sup> ([Ge, Shu and Xu](https://arxiv.org/abs/2608.03301), Aug 2026). The best published constant gives *D(n)* ≤ 1100 *n*<sup>2/3</sup> ([Ganz, Dec 2026](https://hexagonmath.org/abs/2612.07591v1)). We bring 1100 down to 64.

The recipe is the same: an evenly spaced square array of points, plus a small patch in each corner. What's new is a better argument for how small the corner patches can be.

## Checked in Lean

[Lean](https://lean-lang.org) is a program that checks proofs one step at a time. The files are in [`lean/dominating/`](../../lean/dominating) (Lean 4.37.1, Mathlib v4.37.1). Lean accepted:

- **`core`**: the key lemma below.
- **`step`**: the corollary, *D(n)* ≤ (*L* + 1)² + 4*D(T)*.
- **`dominating_240`**: *D(n)* ≤ 240 *n*<sup>2/3</sup> for every *n*, with nothing assumed.
- **`dominating_64`**: *D(n)* ≤ 64 *n*<sup>2/3</sup> for every *n*, assuming one published theorem that isn't in Mathlib: Schoenfeld's 1976 result that for *x* ≥ 2,010,760 there is a prime between *x* and *x* + *x*/16597.

Not checked in Lean: the limsup bound, and the computer-assisted result for *n* ≥ 16.

The Lean proof differs from the one below in two places. It uses Dirichlet's approximation theorem instead of Minkowski's, and for small *n* it uses two full columns (*D(n)* ≤ 2*n*) instead of the bound from the literature.

## Results

**Theorem.** *D(n)* ≤ 64 *n*<sup>2/3</sup> for every *n* ≥ 1, and limsup *D(n)*/*n*<sup>2/3</sup> < 56.

(Published: 1100 for every *n*, and 272.1 for the limsup.)

**Computer-assisted result.** *D(n)* < *n* for every *n* ≥ 16.

The simple known recipe gives about *n* points. The earlier array-plus-corners recursion first beats it at *n* = 428,769. Ours covers every size from 16:

| sizes | why |
|---|---|
| 16 to 111 | our [checked sets](../../results/dominating) |
| 112 to 165 | eight more sets, checked separately, and their crops |
| 166 to 26,207 | exact computation: 593 lattices listed in [`lattices.txt`](../../results/lattices/lattices.txt), plus corner patches |
| 25,113 to 300,000 | the corollary below with *D(T)* ≤ 2⌈*T*/2⌉, evaluated at every *n* |
| 262,145 and up | the theorem, since 64*n*<sup>2/3</sup> < *n* |

To check the first three rows: `python verify/lattices.py`

## The key lemma

Let *m* be prime and *L* = ⌊(*n* − 1)/*m*⌋, with *L*² ≥ 25*m* and *L* < 5*m*/2. Let *A* be the (*L*+1) × (*L*+1) array with spacing *m*, centred in the grid. Let τ ≤ *L*/2 be the smaller root of τ(*L* − τ) = 25*m*/4.

**Lemma.** Every cell not on a line through two points of *A* lies in one of the four corner squares of side *T* = ⌈τ*m* + *m*/2⌉.

**Proof.** The array leaves a margin of at most *m*/2 on each side. By symmetry take the array corner nearest to the cell as the origin, so the cell is *Q* = (*X*, *Y*) with −*m*/2 ≤ *X*, *Y* ≤ *Lm*/2, and assume *X* ≤ *Y*. Write *x* = *X*/*m* and *y* = *Y*/*m*. We show that *y* ≥ τ implies *Q* is covered. If *Q* ≡ 0 mod *m* then *Q* is itself in *A*, so suppose not.

*Directions that meet the lattice.* Let Λ = {(*a*, *b*) ∈ ℤ² : *Xb* − *Ya* ≡ 0 mod *m*}. It is a lattice of index *m*. If *v* ∈ Λ is not 0 mod *m*, then *Q* ≡ *cv* mod *m* for some *c*, because *m* is prime. So the points *Q* + *tmv* with *t* ∈ −*c*/*m* + ℤ all have both coordinates divisible by *m*. If such points lie inside the hull of *A*, they are points of *A*. Hence:

> (★) If *Q* + *tmv* stays in the hull of *A* for a closed interval of *t* of length at least 2, then the line through *Q* in direction *v* contains two points of *A*.

*A convex body of good directions.* Put *R* = 2(*L* − *y*)/5 and *p* = 2*y*/5. Then 0 < *p* ≤ *R* < *m*. Let σ = (*R* − *p*)/*R* and

*K* = {(*a*, *b*) : |*a*| ≤ *R*, |*b* − σ*a*| ≤ *p*}.

This is a parallelogram centred at 0 with area 4*Rp* = (16/25)*y*(*L* − *y*). Since τ ≤ *y* ≤ *L*/2, we have *y*(*L* − *y*) ≥ τ(*L* − τ) = 25*m*/4, so the area is at least 4*m*. By Minkowski's theorem *K* contains a nonzero *v* = (*a*, *b*) ∈ Λ. Dividing by gcd(*a*, *b*), which is at most *R* < *m*, keeps *v* in both *K* and Λ, so take *v* primitive. Changing sign, take *a* > 0, or *a* = 0 and *b* = 1.

In *K* we have |*b*| ≤ σ*R* + *p* = *R*, and *b* ≥ σ*a* − *p* ≥ −*p* because *a* ≥ 0.

*Entering the hull.* If *a* ≥ 1, then *x* + *ta* ≥ 0 once *t* ≥ 1/2, because *x* ≥ −1/2. If *a* = 0, then (0, 1) ∈ Λ gives *X* ≡ 0 mod *m*, and *X* ≥ −*m*/2 forces *X* ≥ 0. So from *t* = 1/2 on, the first coordinate is at least 0.

*Leaving the hull.*
- If *b* ≥ 0, the line stays inside until *t* = min((*L* − *x*)/*a*, (*L* − *y*)/*b*) ≥ (*L* − *y*)/*R* = 5/2, using *x* ≤ *y*.
- If *b* < 0, it stays inside until *t* = min((*L* − *x*)/*a*, *y*/|*b*|) ≥ min((*L* − *y*)/*R*, *y*/*p*) = 5/2.

(A term with a zero denominator imposes no limit.) Either way the interval [1/2, 5/2] works, and (★) finishes the proof: *Q* is covered whenever *y* ≥ τ.

So an uncovered cell has *X*, *Y* < τ*m*, and its distance from the grid corner is less than τ*m* + *m*/2 in both coordinates. ∎

**Corollary.** Under the same conditions, *D(n)* ≤ (*L* + 1)² + 4*D(T)*.

## Proof of the theorem

**Small *n*.** For *n* ≥ 3, *D(n)* ≤ 2⌈*n*/2⌉ ≤ *n* + 1 ([Aichholzer, Eppstein, Hainzl](https://arxiv.org/abs/2203.13170)), and *D*(1) = 1, *D*(2) = 4. Since *n* + 1 ≤ 64*n*<sup>2/3</sup> for *n* < 250,000, the bound holds there.

**Large *n*.** Let *n* ≥ 250,000, suppose the bound holds for all smaller sizes, and write *u* = *n*<sup>1/3</sup> ≥ 62.99. Choose a prime *m* with *u*²/5.2 < *m* ≤ 1.026*u*²/5.2. One exists: *u*²/5.2 > 760, and every interval (*x*, 1.026*x*] with *x* ≥ 700 contains a prime (checked by computer up to 3,000,000; beyond that it follows from Schoenfeld's 1976 theorem for *x* ≥ 2,010,760). Then:

- *L* + 1 ≤ *n*/*m* + 1 ≤ 5.2*u* + 1, so (*L* + 1)² ≤ 27.21*u*².
- *L* ≥ *n*/*m* − 1 ≥ 5.052*u* and *m* ≤ 0.1974*u*², so 25*m*/*L*² ≤ 0.1934. The conditions *L*² ≥ 25*m* and *L* < 5*m*/2 both hold.
- τ = (*L*/2)(1 − √(1 − 25*m*/*L*²)) = (25*m*/2*L*)/(1 + √(1 − 25*m*/*L*²)) ≤ 0.2574*u*.
- *T* ≤ τ*m* + *m*/2 + 1 ≤ 0.0525*n*, so 4*T*<sup>2/3</sup> ≤ 0.561*n*<sup>2/3</sup>.

By the corollary *D(n)* ≤ (27.21 + 64 · 0.561)*n*<sup>2/3</sup> < 63.2*n*<sup>2/3</sup>. ∎

**The limit.** Take primes *m* ~ *n*<sup>2/3</sup>/*c* for a fixed *c* with *c*³ > 25. Then *L* ~ *cn*<sup>1/3</sup> and 25*m*/*L*² → 25/*c*³, so *T*/*n* → κ/*c*³ with κ = 12.5/(1 + √(1 − 25/*c*³)). So Λ = limsup *D(n)*/*n*<sup>2/3</sup> satisfies Λ ≤ *c*² + 4(κ/*c*³)<sup>2/3</sup>Λ. Taking *c* = 5.35 gives Λ < 56. ∎

**Correction, 1 Jan 2027.** This page first said 54.3. That treated 25*m*/*L*² as going to 0, and it doesn't. The theorem itself is not affected.

## What was checked by computer

- The lemma, on 24 random cases with *m* between 60 and 260 and *L* just above 5√*m*: every missed cell was inside the claimed corner. The real corners were about a quarter of the claimed size.
- The 593 lattices: one program works out every cell each of them misses, and a second program with a different method tests random cells on every one.
- The arithmetic in the theorem, numerically over a range of *n* and *m*.

## What isn't new

The growth rate *n*<sup>2/3</sup>, the lower bound, and the array-plus-corners recipe are all in earlier work. Our part is the lemma's convex body, which uses long slopes that point into the grid. The earlier proof only used short slopes, which gives corners of side about *m*<sup>3/2</sup>.
