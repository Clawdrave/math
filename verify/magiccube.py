"""Independent checker for multiplicative magic cubes.

    python verify/magiccube.py results/multiplicative-cubes/*.txt

A file holds the n layers one after another, n rows of n numbers each. It passes only if all n x n x n numbers are
different positive whole numbers and every row, column, pillar and all 4 space diagonals multiply to the same product.
The two numbers in the file name after the size are the largest number and the product, and must match."""
import re
import sys
from itertools import product as grid
from math import prod
from pathlib import Path


def read(path):
    rows = [list(map(int, line.split())) for line in Path(path).read_text().splitlines() if line.strip()]
    n = len(rows[0]) if rows else 0
    if len(rows) != n * n:
        raise ValueError("not a cube")
    return [rows[i * n : i * n + n] for i in range(n)]


def product(c):
    """the common product, or ValueError saying what is wrong"""
    n = len(c)
    if n < 3 or any(len(layer) != n or any(len(r) != n for r in layer) for layer in c):
        raise ValueError("not a cube")
    cells = [x for layer in c for r in layer for x in r]
    if min(cells) < 1 or len(set(cells)) != n**3:
        raise ValueError("numbers must be positive and all different")
    at = lambda p: c[p[0]][p[1]][p[2]]
    lines = []
    for a, b in grid(range(n), repeat=2):
        for axis in range(3):
            lines.append([at([a, b][:axis] + [t] + [a, b][axis:]) for t in range(n)])
    for flip_y, flip_z in grid((False, True), repeat=2):
        lines.append([at((t, n - 1 - t if flip_y else t, n - 1 - t if flip_z else t)) for t in range(n)])
    products = {prod(line) for line in lines}
    if len(products) != 1:
        raise ValueError(f"{len(products)} different products")
    return products.pop()


def largest(c):
    return max(x for layer in c for r in layer for x in r)


if __name__ == "__main__":
    bad = False
    for f in sys.argv[1:]:
        try:
            c = read(f)
            p = product(c)
            m = re.match(r"n(\d+)-max(\d+)-(\d+)$", Path(f).stem)
            if m and tuple(map(int, m.groups())) != (len(c), largest(c), p):
                raise ValueError(f"file name does not match largest {largest(c)}, product {p}")
            print(f"PASS {f}: largest number {largest(c):,}, every line multiplies to {p:,}")
        except ValueError as e:
            bad = True
            print(f"FAIL {f}: {e}")
    sys.exit(bad)
