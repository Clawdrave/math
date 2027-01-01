# How big must the largest number be, for every size?

Let M(n) be the smallest possible largest number in an n × n multiplicative magic square: different positive whole numbers, with the same product along every row, column and both diagonals.

**Theorem.** As n grows,

> (c − o(1)) · n²  ≤  M(n)  ≤  (1 + o(1)) · n² · ln n,  where c = 1/(1 − ln 2) ≈ 3.2589.

The upper bound also has an exact form. For every n except 2, 3 and 6, M(n) ≤ n · q, where q is the (n−1)-th prime above n.

**In plain words.** An n × n square has n² numbers, so the largest is at least n². For big squares that is never close: the largest number must be at least about 3.26 times n². And a simple recipe always gets within a factor of about (ln n)/3.26 of that.

## Why it can't be smaller

Write M for the largest number and y = M/n.

1. If a prime p divides the common product, every row contains a multiple of p. The rows share no numbers, so there are at least n multiples of p up to M. Hence p ≤ y. So every number in the square has all its primes at most y.
2. M ≥ n², so y² = M²/n² ≥ M. A number up to M therefore has at most one prime factor above y. The number of *unusable* numbers up to M is exactly the sum of ⌊M/p⌋ over primes y < p ≤ M.
3. Suppose M ≤ C·n² for a fixed C. Then ln M / ln y → 2. By Mertens' theorem the sum in step 2 is M·ln(ln M / ln y) + o(M) = (ln 2 + o(1))·M.
4. So (1 − ln 2 + o(1))·M numbers are usable, and n² of them are needed. That gives M ≥ (c − o(1))·n². If no fixed C works, M is larger still. ∎

Only the rows were used, so the same bound holds for squares where only the rows match.

## Why it needn't be much bigger

1. Let A = {1, 2, …, n}, and let B be 1 together with the first n − 1 primes above n.
2. All n² products a·b are different. The prime from B is larger than every number in A, so it can be read off from the product, and that gives back a and b.
3. For every n except 2, 3 and 6 there are two orthogonal Latin squares whose diagonals also contain every symbol once (a known theorem, finished in 1992). Put A on the first and B on the second, and multiply cell by cell.
4. Every row, column and diagonal then contains each member of A once and each member of B once, so all the products agree. The largest number is n times the largest prime in B, which is (1 + o(1))·n·ln n by the prime number theorem. ∎

## Status

- The idea in step 1 is the one behind our exact limits for sizes 8 to 25. Michael Quist used a related divisibility idea for cubes in 2008.
- Searches on 1 January 2027 found no earlier statement of either bound. They could have missed one.
- Not checked in Lean, and not reviewed by a mathematician.
- **Open:** is M(n) at most a constant times n²?
