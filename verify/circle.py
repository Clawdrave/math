"""Independent checker for no-four-on-a-circle sets (four on a line also banned).

Shares no code or method with the Rust search, which classifies cells by
pencils of circles. Here every triple gets its circumcentre as an exact
fraction. Two triples that share their first point and their centre lie on
one circle. Lines are checked by counting reduced directions.

    python verify/circle.py results/circle/n39-k70-....rle
"""

from __future__ import annotations

import argparse
import sys
from collections import Counter
from math import gcd
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from ntil import parse_rle  # noqa: E402


def find_bad(points: list[tuple[int, int]]) -> str | None:
    """Describes four concyclic or collinear points, or returns None."""
    for i, (px, py) in enumerate(points):
        rest = [(x - px, y - py) for x, y in points[i + 1 :]]
        directions: Counter = Counter()
        for x, y in rest:
            g = gcd(x, y)
            d = (x // g, y // g)
            directions[max(d, (-d[0], -d[1]))] += 1
        for d, count in directions.items():
            if count >= 3:
                return f"four on a line through {(px, py)}, direction {d}"
        centres: dict[tuple[int, int, int], tuple] = {}
        for a, (qx, qy) in enumerate(rest):
            qq = qx * qx + qy * qy
            for rx, ry in rest[a + 1 :]:
                det = 2 * (qx * ry - qy * rx)
                if det == 0:
                    continue
                rr = rx * rx + ry * ry
                cx, cy = ry * qq - qy * rr, qx * rr - rx * qq
                g = gcd(cx, cy, det) * (1 if det > 0 else -1)
                key = (cx // g, cy // g, det // g)
                if key in centres:
                    pts = {(px, py)} | {(x + px, y + py) for x, y in (*centres[key], (qx, qy), (rx, ry))}
                    return f"on one circle: {sorted(pts)}"
                centres[key] = ((qx, qy), (rx, ry))
    return None


def check(path: Path, n: int | None = None, k: int | None = None) -> dict:
    size, points = parse_rle(path.read_text())
    n = n or size
    problems = []
    if len(set(points)) != len(points):
        problems.append("duplicate points")
    if any(not (0 <= x < n and 0 <= y < n) for x, y in points):
        problems.append(f"points outside the {n}x{n} grid")
    if k is not None and len(points) != k:
        problems.append(f"expected {k} points, found {len(points)}")
    bad = None if problems else find_bad(points)
    if bad:
        problems.append(bad)
    return {"n": n, "points": len(points), "valid": not problems, "problems": problems}


def main() -> int:
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    ap.add_argument("files", nargs="+", type=Path)
    args = ap.parse_args()
    ok = True
    for f in args.files:
        r = check(f)
        ok &= r["valid"]
        print(f"{'VALID  ' if r['valid'] else 'INVALID'} {f.name}: {r['points']} points on {r['n']}x{r['n']}")
        for p in r["problems"]:
            print(f"        - {p}")
    return 0 if ok else 1


if __name__ == "__main__":
    sys.exit(main())
