"""What the largest number in an n x n multiplicative magic square cannot go below.

    python verify/maxnumber.py 10 189        # shows that no 10 x 10 square uses only numbers up to 189
    python verify/maxnumber.py 11 230

Each line has product P, so the n*n numbers together multiply to P^n. For every prime p, two things follow:
  1. the number of factors p over the whole square is a multiple of n;
  2. if p divides P, each of the n rows holds a multiple of p, so there are at least n multiples of p.
Rule 2 throws out every number with a prime factor above M/n. If k numbers more than n*n are left, exactly k of them
are left out. This program compares every choice of k against rule 1. "impossible" is a proof. "not ruled out" is not a
square. Standard library only; it stops if the choices are too many."""
import sys
from itertools import combinations
from math import comb


def usable(n, m):
    primes = [p for p in range(2, m + 1) if all(p % q for q in range(2, int(p**0.5) + 1))]
    big = [p for p in primes if m // p < n]
    return [x for x in range(1, m + 1) if all(x % p for p in big)], [p for p in primes if m // p >= n]


def possible(n, m, limit=3_000_000):
    """False if ruled out, True if not. ValueError if there are too many cases"""
    nums, primes = usable(n, m)
    k = len(nums) - n * n
    if k < 0:
        return False

    def code(x):
        r = []
        for p in primes:
            c = 0
            while x % p == 0:
                x //= p
                c += 1
            r.append(c)
        return r

    # pack the factor counts modulo n into one integer, a byte per prime
    v = [code(x) for x in nums]
    total = [sum(c) % n for c in zip(*v)]
    a, b = k // 2, k - k // 2
    if comb(len(nums), b) > limit:
        raise ValueError(f"{len(nums)} usable numbers, {k} to leave out: too many cases")

    def sums(size):
        out = {(0,) * len(primes): None}
        level = {(-1, (0,) * len(primes))}
        for _ in range(size):
            level = {(i, tuple((s + t) % n for s, t in zip(r, v[i]))) for j, r in level for i in range(j + 1, len(nums))}
        return {r for _, r in level} if size else set(out)

    left = sums(a)
    # allowing the two halves to overlap only adds cases, so "no match" is still a proof
    return any(tuple((t - s) % n for t, s in zip(total, r)) in left for r in sums(b))


if __name__ == "__main__":
    n, m = int(sys.argv[1]), int(sys.argv[2])
    nums, primes = usable(n, m)
    print(f"{n} x {n} with numbers up to {m}: {len(nums)} usable, {max(0, len(nums) - n * n)} to leave out")
    try:
        print("not ruled out" if possible(n, m) else "impossible")
    except ValueError as e:
        print(e)
        sys.exit(2)
