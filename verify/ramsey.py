"""Independent checker for Ramsey colourings.

Shares no code with the Rust search. Reads a symmetric 0/1 matrix with
zero diagonal (1 = red, 0 = blue) and runs an exhaustive clique search,
with Python integers as bitsets, for a red K_r and for a blue K_s. If
neither exists, the colouring proves R(r, s) >= n + 1.

    python verify/ramsey.py results/ramsey/r6_8-n135-....txt --r 6 --s 8

Exit code 0 means valid, 1 means invalid.
"""

from __future__ import annotations

import argparse
import sys
from pathlib import Path


def read_matrix(path: Path) -> list[str]:
    rows = [line.strip() for line in path.read_text().splitlines() if line.strip()]
    rows = ["".join(ch for ch in r if ch in "01") for r in rows]
    n = len(rows)
    for i, r in enumerate(rows):
        if len(r) != n:
            raise ValueError(f"row {i} has {len(r)} entries, expected {n}")
        if r[i] != "0":
            raise ValueError(f"diagonal entry {i} is not 0")
        for j in range(i):
            if r[j] != rows[j][i]:
                raise ValueError(f"not symmetric at ({i}, {j})")
    return rows


def find_clique(nbrs: list[int], k: int) -> list[int] | None:
    """Exhaustive search for a k-clique; nbrs[v] is a bitmask."""

    def extend(clique: list[int], cand: int) -> list[int] | None:
        if len(clique) == k:
            return clique
        while cand:
            if len(clique) + cand.bit_count() < k:
                return None
            v = cand.bit_length() - 1
            cand &= ~(1 << v)
            found = extend(clique + [v], cand & nbrs[v])
            if found:
                return found
        return None

    return extend([], (1 << len(nbrs)) - 1)


def main() -> int:
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    ap.add_argument("file", type=Path)
    ap.add_argument("--r", type=int, required=True, help="forbidden red clique size")
    ap.add_argument("--s", type=int, required=True, help="forbidden blue clique size")
    args = ap.parse_args()
    try:
        rows = read_matrix(args.file)
    except ValueError as e:
        print(f"INVALID {args.file.name}: {e}")
        return 1
    n = len(rows)
    red = [sum(1 << j for j, c in enumerate(r) if c == "1") for r in rows]
    full = (1 << n) - 1
    blue = [full & ~red[i] & ~(1 << i) for i in range(n)]
    problems = []
    if (c := find_clique(red, args.r)) is not None:
        problems.append(f"red K{args.r} on vertices {sorted(c)}")
    if (c := find_clique(blue, args.s)) is not None:
        problems.append(f"blue K{args.s} on vertices {sorted(c)}")
    if problems:
        print(f"INVALID {args.file.name}: {n} vertices")
        for p in problems:
            print(f"        - {p}")
        return 1
    print(f"VALID   {args.file.name}: no red K{args.r}, no blue K{args.s} on {n} vertices"
          f"  =>  R({args.r},{args.s}) >= {n + 1}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
