"""Independent checker for geometric dominating sets and complete sets.

Every cell must be chosen or on a line through two chosen points. With
--complete, no three chosen points may be collinear.

    python verify/cover.py results/dominating/n83-k72-....rle
    python verify/cover.py --complete results/complete/....rle
"""

from __future__ import annotations

import argparse
import sys
from math import gcd
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from ntil import find_triple, parse_rle  # noqa: E402


def uncovered(n: int, points: list[tuple[int, int]]) -> set[tuple[int, int]]:
    """Looks from each cell: it is covered if two chosen points share a direction."""
    chosen = set(points)
    missing = set()
    for x in range(n):
        for y in range(n):
            if (x, y) in chosen:
                continue
            seen = set()
            for px, py in points:
                dx, dy = px - x, py - y
                g = gcd(dx, dy)
                d = (dx // g, dy // g)
                d = max(d, (-d[0], -d[1]))
                if d in seen:
                    break
                seen.add(d)
            else:
                missing.add((x, y))
    return missing


def check(path: Path, complete: bool, n: int | None = None, k: int | None = None) -> dict:
    size, points = parse_rle(path.read_text())
    n = n or size
    problems = []
    if len(set(points)) != len(points):
        problems.append("duplicate points")
    if any(not (0 <= x < n and 0 <= y < n) for x, y in points):
        problems.append(f"points outside the {n}x{n} grid")
    if k is not None and len(points) != k:
        problems.append(f"expected {k} points, found {len(points)}")
    missing = uncovered(n, points)
    if missing:
        problems.append(f"{len(missing)} cells not covered, e.g. {min(missing)}")
    if complete and (triple := find_triple(points)):
        problems.append(f"collinear: {triple}")
    return {"n": n, "points": len(points), "valid": not problems, "problems": problems}


def main() -> int:
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    ap.add_argument("files", nargs="+", type=Path)
    ap.add_argument("--complete", action="store_true")
    args = ap.parse_args()
    ok = True
    for f in args.files:
        r = check(f, args.complete)
        ok &= r["valid"]
        print(f"{'VALID  ' if r['valid'] else 'INVALID'} {f.name}: {r['points']} points on {r['n']}x{r['n']}")
        for p in r["problems"]:
            print(f"        - {p}")
    return 0 if ok else 1


if __name__ == "__main__":
    sys.exit(main())
