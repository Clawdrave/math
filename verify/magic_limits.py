"""Why the largest number in an n x n multiplicative magic square can't go below a limit.

Suppose every number is below the limit M. Then:
  1. a prime that divides the product has a multiple in every row, so it has at least n multiples
     below M. Only numbers made of such primes are usable, and n*n of them are used;
  2. every row holds the same number of factors p, so the square's total is a multiple of n. The
     numbers left out must therefore hold at least (total over all usable numbers) mod n factors p.
Give each prime a weight and add up rule 2. If the numbers left out would need a higher score than
any choice of them can have, no square exists. One line of arithmetic per size, no search.

    python verify/magic_limits.py
"""

from __future__ import annotations

import sys

# size: (limit, weight of each prime; the others count 0)
REASONS = {
    8: (117, {3: 1, 7: 1, 11: 1}),
    9: (153, {2: 1}),
    10: (190, {11: 1}),
    11: (231, {11: 1}),
    12: (276, {13: 1}),
    13: (350, {5: 1, 7: 1, 11: 1, 17: 2, 19: 2, 23: 2}),
    14: (406, {17: 1, 19: 1}),
    15: (465, {17: 1, 19: 1}),
    16: (540, {3: 1, 5: 2, 7: 2, 11: 2, 13: 3, 19: 4, 23: 4, 29: 3, 31: 3}),
    17: (627, {13: 1, 19: 1, 23: 1}),
    18: (702, {2: 1, 3: 2, 5: 3, 7: 3, 11: 4, 13: 5, 17: 5, 19: 3, 23: 6, 29: 6, 31: 6}),
    19: (779, {11: 1, 23: 2, 29: 2, 31: 2}),
    20: (860, {7: 1, 11: 1, 23: 2, 29: 1, 31: 1}),
    21: (943, {17: 1, 23: 1, 29: 1, 31: 1, 37: 1}),
    22: (1034, {17: 1, 29: 1, 31: 1, 37: 1}),
    23: (1173, {7: 1, 11: 1, 13: 1, 17: 2, 19: 2, 29: 2, 31: 2, 37: 2, 41: 2}),
    24: (1272, {19: 1, 29: 1, 31: 1, 37: 1}),
    25: (1421, {19: 1, 29: 1, 31: 1, 37: 1, 41: 1, 43: 1, 47: 1}),
}


def factors(x: int) -> dict[int, int]:
    out: dict[int, int] = {}
    p = 2
    while x > 1:
        while x % p == 0:
            out[p] = out.get(p, 0) + 1
            x //= p
        p += 1
    return out


def scores(n: int, limit: int, weight: dict[int, int]) -> tuple[int, int, int]:
    """(numbers left out, score they need, highest score they can have)"""
    usable = [f for f in map(factors, range(1, limit)) if all((limit - 1) // p >= n for p in f)]
    out = len(usable) - n * n
    if out < 0:
        raise ValueError("fewer than n*n usable numbers: impossible without any arithmetic")
    need = sum(w * (sum(f.get(p, 0) for f in usable) % n) for p, w in weight.items())
    each = sorted((sum(w * f.get(p, 0) for p, w in weight.items()) for f in usable), reverse=True)
    return out, need, sum(each[:out])


def main() -> int:
    ok = True
    for n, (limit, weight) in REASONS.items():
        out, need, can = scores(n, limit, weight)
        ok &= need > can
        verdict = "proved" if need > can else "NOT PROVED"
        print(f"{n:2} x {n:<2} can't stay below {limit}: {out} left out, need {need}, at most {can}: {verdict}")
    return 0 if ok else 1


if __name__ == "__main__":
    sys.exit(main())
