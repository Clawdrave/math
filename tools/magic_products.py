"""Products that an n x n multiplicative magic square could have, smallest first, with their wiggle room.

    python tools/magic_products.py 10 2e17 2.12e17

Wiggle room = n*log(P) minus the log of the product of the n*n smallest divisors of P. Below zero is impossible.
Only primes up to 31 are tried, with exponents that never increase. The last column is what src/bin/multmagic.rs takes."""
import math
import sys

PRIMES = [2, 3, 5, 7, 11, 13, 17, 19, 23, 29, 31]


def smooth(limit):
    out = []
    for x in range(1, limit):
        y, e = x, []
        for p in PRIMES:
            c = 0
            while y % p == 0:
                y //= p
                c += 1
            e.append(c)
        if y == 1:
            out.append((e, math.log(x)))
    return out


def products(lo, hi, i=0, p=1, e=()):
    if i == len(PRIMES):
        if p >= lo:
            yield p, e
        return
    c = 0
    while p <= hi and (i == 0 or c <= e[-1]):
        yield from products(lo, hi, i + 1, p, e + (c,))
        p *= PRIMES[i]
        c += 1


def room(n, p, e, small):
    logs = []
    for f, l in small:
        if all(a <= b for a, b in zip(f, e)):
            logs.append(l)
            if len(logs) == n * n:
                return n * math.log(p) - sum(logs)
    return -1.0


if __name__ == "__main__":
    n, lo, hi = int(sys.argv[1]), float(sys.argv[2]), float(sys.argv[3])
    small = smooth(2000)
    for p, e in sorted(products(lo, hi)):
        r = room(n, p, e, small)
        if r >= 0:
            print(p, f"{r:.2f}", ",".join(map(str, e)))
