"""How much of the table of a + b mod p do m random entries determine, if the symbols mean nothing?

    python verify/learning_jump.py            # exact elimination against the law, at three sizes

Exact linear algebra over the field with p elements. Needs numpy.
"""
import math

import numpy as np

JUMP = 2.7538058299742580


def best_accuracy(t):
    """The law: 0 below the jump, q^3 above it, with q the largest root of q = 1 - exp(-t q^2)."""
    if t < JUMP:
        return 0.0
    q = 1.0
    for _ in range(100000):
        new = 1 - math.exp(-t * q * q)
        if abs(new - q) < 1e-15:
            break
        q = new
    return q ** 3


def jump_constants():
    """Solve 3(e^x - 1) = x(e^x + 2) for the jump point and the size of the jump."""
    lo, hi = 1.0, 3.0
    for _ in range(200):
        x = (lo + hi) / 2
        if 3 * (math.exp(x) - 1) > x * (math.exp(x) + 2):
            lo = x
        else:
            hi = x
    q = 1 - math.exp(-x)
    return x / q ** 2, q ** 3


def determined(p, m, rng):
    """Exact share of the p^2 entries forced by m random ones."""
    a, b = rng.integers(0, p, m), rng.integers(0, p, m)
    M = np.zeros((m, 3 * p), dtype=np.int64)
    i = np.arange(m)
    M[i, a] = 1
    M[i, p + b] = 1
    M[i, 2 * p + (a + b) % p] = p - 1
    row, pivots = 0, []
    for col in range(3 * p):
        nz = np.nonzero(M[row:, col])[0]
        if not len(nz):
            continue
        k = row + nz[0]
        M[[row, k]] = M[[k, row]]
        M[row] = M[row] * pow(int(M[row, col]), -1, p) % p
        others = np.nonzero(M[:, col])[0]
        others = others[others != row]
        M[others] = (M[others] - np.outer(M[others, col], M[row])) % p
        pivots.append(col)
        row += 1
        if row == m:
            break
    free = [c for c in range(3 * p) if c not in set(pivots)]
    # each vertex as a vector of free unknowns: all solutions at once, so the count below is exact
    sol = np.zeros((3 * p, len(free)), dtype=np.int64)
    for j, c in enumerate(free):
        sol[c, j] = 1
    sol[pivots] = (-M[:row][:, free]) % p
    x, y, z = sol[:p], sol[p:2 * p], sol[2 * p:]
    s = np.arange(p)
    return sum(int((((x[r] + y - z[(r + s) % p]) % p) == 0).all(axis=1).sum()) for r in range(p)) / p ** 2


if __name__ == "__main__":
    t, size = jump_constants()
    print(f"jump at {t:.10f} examples per p, from 0 to {size:.6f}")
    rng = np.random.default_rng(1)
    for p in (53, 101, 199):
        for load in (2.4, 3.2, 4.0):
            runs = [determined(p, round(load * p), rng) for _ in range(6)]
            print(f"p = {p:3}, m = {load} p: determined {np.mean(runs):.4f}, law {best_accuracy(load):.4f}")
