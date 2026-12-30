"""Independent checker for no-three-in-line configurations.

Shares no code with the Rust search. For every point it reduces the
direction to each later point to lowest terms with a canonical sign;
two equal directions from one point means three points on a line.

    python verify/ntil.py results/ntil/n104-k192-rot4-....rle
    python verify/ntil.py board.rle --n 104 --k 192

Exit code 0 means valid, 1 means invalid.
"""

from __future__ import annotations

import argparse
import json
import re
import sys
from math import gcd
from pathlib import Path


def parse_rle(text: str) -> tuple[int, list[tuple[int, int]]]:
    size = 0
    body = []
    for line in text.splitlines():
        line = line.strip()
        if not line or line.startswith("#"):
            continue
        if line.startswith("x"):
            for key, value in re.findall(r"([xy])\s*=\s*(\d+)", line):
                size = max(size, int(value))
            continue
        body.append(line)
    points = []
    x = y = 0
    run = ""
    for ch in "".join(body):
        if ch.isdigit():
            run += ch
            continue
        count = int(run) if run else 1
        run = ""
        if ch in "b.":
            x += count
        elif ch in "oA":
            for _ in range(count):
                points.append((x, y))
                x += 1
        elif ch == "$":
            y += count
            x = 0
        elif ch == "!":
            break
        else:
            raise ValueError(f"unexpected character {ch!r} in RLE body")
    return size, points


def find_triple(points: list[tuple[int, int]]) -> tuple | None:
    """Returns three collinear points, or None."""
    for i, (px, py) in enumerate(points):
        seen: dict[tuple[int, int], tuple[int, int]] = {}
        for qx, qy in points[i + 1 :]:
            dx, dy = qx - px, qy - py
            g = gcd(dx, dy)
            dx, dy = dx // g, dy // g
            if dx < 0 or (dx == 0 and dy < 0):
                dx, dy = -dx, -dy
            if (dx, dy) in seen:
                return (px, py), seen[(dx, dy)], (qx, qy)
            seen[(dx, dy)] = (qx, qy)
    return None


def check(path: Path, n: int | None = None, k: int | None = None) -> dict:
    size, points = parse_rle(path.read_text())
    n = n or size
    report = {"file": str(path), "n": n, "points": len(points), "valid": False}
    problems = []
    if len(set(points)) != len(points):
        problems.append("duplicate points")
    if any(not (0 <= x < n and 0 <= y < n) for x, y in points):
        problems.append(f"points outside the {n}x{n} grid")
    if k is not None and len(points) != k:
        problems.append(f"expected {k} points, found {len(points)}")
    triple = find_triple(points)
    if triple:
        problems.append(f"collinear: {triple}")
    report["problems"] = problems
    report["valid"] = not problems
    report["defect"] = 2 * n - len(points)
    return report


def main() -> int:
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    ap.add_argument("files", nargs="+", type=Path)
    ap.add_argument("--n", type=int, help="grid size (default: from the RLE header)")
    ap.add_argument("--k", type=int, help="expected number of points")
    ap.add_argument("--json", action="store_true")
    args = ap.parse_args()
    ok = True
    for f in args.files:
        r = check(f, args.n, args.k)
        ok &= r["valid"]
        if args.json:
            print(json.dumps(r))
        else:
            mark = "VALID  " if r["valid"] else "INVALID"
            print(f"{mark} {f.name}: {r['points']} points on {r['n']}x{r['n']} (defect {r['defect']})")
            for p in r["problems"]:
                print(f"        - {p}")
    return 0 if ok else 1


if __name__ == "__main__":
    sys.exit(main())
