"""Passes dominating sets down to smaller grids.

If every point of a set for n x n lies inside some m x m window, the same
points dominate that window, because its cells are a subset. This writes the
smallest known set for each grid size into --out, one file per size.

    python tools/cover_crop.py --dir runs --out results/dominating
"""

from __future__ import annotations

import argparse
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "verify"))
from cover import uncovered  # noqa: E402
from ntil import parse_rle  # noqa: E402


def to_rle(n: int, points: list[tuple[int, int]]) -> str:
    rows = []
    for y in range(n):
        row = "".join("o" if (x, y) in set(points) else "b" for x in range(n)).rstrip("b")
        out, i = "", 0
        while i < len(row):
            j = i
            while j < len(row) and row[j] == row[i]:
                j += 1
            out += (str(j - i) if j - i > 1 else "") + row[i]
            i = j
        rows.append(out)
    while rows and not rows[-1]:
        rows.pop()
    return f"x = {n}, y = {n}\n" + "$\n".join(rows) + "!\n"


def main() -> None:
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    ap.add_argument("--dir", type=Path, action="append", required=True)
    ap.add_argument("--out", type=Path, required=True)
    args = ap.parse_args()
    best: dict[int, tuple[int, int, str, list]] = {}
    for f in [f for d in [*args.dir, args.out] for f in sorted(d.glob("*.rle"))]:
        n, pts = parse_rle(f.read_text())
        sym = f.stem.split("-")[2]
        x0, y0 = min(p[0] for p in pts), min(p[1] for p in pts)
        box = 1 + max(max(p[0] for p in pts) - x0, max(p[1] for p in pts) - y0)
        for m in range(box, n + 1):
            if m in best and best[m][:2] <= (len(pts), n):
                continue
            cx = min(max((n - m) // 2, x0 + box - m), x0, n - m)
            cy = min(max((n - m) // 2, y0 + box - m), y0, n - m)
            cx = max(cx, max(p[0] for p in pts) - m + 1)
            cy = max(cy, max(p[1] for p in pts) - m + 1)
            best[m] = (len(pts), n, sym, [(x - cx, y - cy) for x, y in pts])
    args.out.mkdir(parents=True, exist_ok=True)
    texts = {}
    for m, (k, n, sym, pts) in best.items():
        assert not uncovered(m, pts), f"crop from {n} to {m} failed"
        tag = sym if n == m else f"from{n}"
        texts[f"n{m}-k{k}-{tag}.rle"] = to_rle(m, pts)
    for old in args.out.glob("*.rle"):  # every one was read above, so nothing is lost
        old.unlink()
    for name, text in texts.items():
        (args.out / name).write_text(text, newline="\n")
    print(f"{len(texts)} grid sizes, {sum('from' in t for t in texts)} by cropping")


if __name__ == "__main__":
    main()
