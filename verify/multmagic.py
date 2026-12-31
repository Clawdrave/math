"""Independent checker for multiplicative magic squares.

    python verify/multmagic.py results/multiplicative-magic/*.txt

Passes only if the square holds n x n different positive whole numbers and every row, column and both diagonals
multiply to the same product. A number in the file name after the size must equal that product."""
import re
import sys
from math import prod
from pathlib import Path


def read(path):
    return [list(map(int, line.split())) for line in Path(path).read_text().splitlines() if line.strip()]


def product(g):
    """the common product, or ValueError saying what is wrong"""
    n = len(g)
    if n < 3 or any(len(r) != n for r in g):
        raise ValueError("not a square")
    cells = [x for r in g for x in r]
    if min(cells) < 1 or len(set(cells)) != n * n:
        raise ValueError("numbers must be positive and all different")
    lines = g + [list(c) for c in zip(*g)] + [[g[i][i] for i in range(n)], [g[i][n - 1 - i] for i in range(n)]]
    products = {prod(line) for line in lines}
    if len(products) != 1:
        raise ValueError(f"{len(products)} different products")
    return products.pop()


if __name__ == "__main__":
    bad = False
    for f in sys.argv[1:]:
        try:
            p = product(read(f))
            m = re.match(r"n(\d+)-(\d+)$", Path(f).stem)
            if m and (int(m[1]), int(m[2])) != (len(read(f)), p):
                raise ValueError(f"file name does not match product {p}")
            print(f"PASS {f}: every line multiplies to {p:,}")
        except ValueError as e:
            bad = True
            print(f"FAIL {f}: {e}")
    sys.exit(bad)
