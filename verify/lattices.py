"""Checks that D(n) < n for every n from 16 to 26,207, where D(n) is the fewest
points whose lines cover the n x n grid.

Each row `lo hi s m T` of results/lattices/lattices.txt says: put an s x s array
with spacing m in the middle of the hi x hi grid, and every cell it misses is in
one of the four T x T corners. Filling each corner with a dominating set for a
T x T grid (or a bigger one) then covers the grid. The same points cover every
smaller grid down to lo, because cropping only removes cells.

Two things are checked:
  1. the sums: with the sets in results/dominating, every n gets fewer than n points;
  2. the rows: random cells outside the corners, half of them right next to a
     corner, must see two array points in the same direction. This is a sample,
     not a full check. tools/lattice.rs computes a row in full.

    python verify/lattices.py [cells per row]
"""

from __future__ import annotations

import random
import re
import sys
from pathlib import Path

import numpy as np

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "verify"))
from ntil import parse_rle  # noqa: E402

LIST = ROOT / "results" / "lattices" / "lattices.txt"


def rows() -> list[tuple[int, ...]]:
    return [tuple(map(int, line.split())) for line in LIST.read_text().splitlines() if line[:1].isdigit()]


def bounds(top: int) -> list[int]:
    """The best number of points we can show for each n, from sets and lattices."""
    best = [0, 1, 4] + [2 * ((n + 1) // 2) for n in range(3, top + 1)]
    for f in (ROOT / "results" / "dominating").glob("*.rle"):
        n, points = parse_rle(f.read_text())
        xs, ys = zip(*points)
        for q in range(max(max(xs) - min(xs), max(ys) - min(ys)) + 1, n + 1):
            best[q] = min(best[q], len(points))
    for lo, hi, s, _, t in sorted(rows()):
        corner = min(best[t : lo + 1]) if t else 0
        for n in range(lo, min(hi, top) + 1):
            best[n] = min(best[n], s * s + 4 * corner)
    return best


def sees_two(x: int, y: int, px: np.ndarray, py: np.ndarray) -> bool:
    """Is (x, y) an array point, or on a line through two of them?"""
    dx, dy = px - x, py - y
    g = np.gcd(dx, dy)
    if not g.all():
        return True
    flip = np.where((dx < 0) | ((dx == 0) & (dy < 0)), -1, 1)
    key = np.sort(dx // g * flip * 1_000_003 + dy // g * flip)
    return bool((key[1:] == key[:-1]).any())


def check_row(row: tuple[int, ...], cells: int, rng: random.Random) -> str | None:
    lo, n, s, m, t = row
    if (s - 1) * m + 1 > lo or t > lo:
        return "the array or a corner does not fit in the smallest grid"
    start = (n - 1 - (s - 1) * m) // 2
    side = start + m * np.arange(s, dtype=np.int64)
    px, py = np.repeat(side, s), np.tile(side, s)
    for i in range(cells):
        far = rng.randrange(t, min(t + m, (n + 1) // 2) if i % 2 else (n + 1) // 2)
        x, y = far, rng.randrange(0, (n + 1) // 2)
        x, y = (x, y) if rng.random() < 0.5 else (y, x)
        x, y = n - 1 - x if rng.random() < 0.5 else x, n - 1 - y if rng.random() < 0.5 else y
        if not sees_two(x, y, px, py):
            return f"cell {(x, y)} is missed but is not in a corner"
    return None


def main() -> int:
    cells = int(sys.argv[1]) if len(sys.argv) > 1 else 100
    top = max(r[1] for r in rows())
    best = bounds(top)
    bad = [n for n in range(16, top + 1) if best[n] >= n]
    print(f"fewer than n points for every n from 16 to {top}: {not bad}" + (f" (fails at {bad[:5]})" if bad else ""))
    rng = random.Random(1)
    for row in rows():
        why = check_row(row, cells, rng)
        if why:
            print("INVALID", row, why)
            return 1
    print(f"{len(rows())} lattices, {cells} random cells each: all covered as claimed")
    return 1 if bad else 0


if __name__ == "__main__":
    sys.exit(main())
