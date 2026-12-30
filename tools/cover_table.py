"""Compares our dominating sets with every published bound.

    python tools/cover_table.py                 # table for results/dominating
    python tools/cover_table.py --dir elsewhere --markdown

A published bound for one grid also bounds others, so the baseline is made as
strong as the literature allows: the 2*ceil(n/2) construction and Mathar's
extension rules D(n) <= D(n-1) + 3 and D(n) <= D(n-2) + 4 are applied too.
Mathar's 41 points for n = 51 also fit on n = 50, as noted in arXiv:2606.26399.
"""

from __future__ import annotations

import argparse
import json
import re
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent


def published() -> dict[int, int]:
    data = json.loads((ROOT / "problems/dominating-sets/published.json").read_text())
    best: dict[int, int] = {}
    for part in data.values():
        if isinstance(part, dict):
            for n, k in part["bounds"].items():
                best[int(n)] = min(best.get(int(n), 10**9), k)
    best[50] = min(best[50], 41)
    for n in range(3, 112):
        options = [best.get(n), 2 * ((n + 1) // 2)]
        options += [best[n - 1] + 3] if n - 1 in best else []
        options += [best[n - 2] + 4] if n - 2 in best else []
        best[n] = min(o for o in options if o)
    return best


def ours(folder: Path) -> dict[int, tuple[int, Path]]:
    best: dict[int, tuple[int, Path]] = {}
    for f in folder.glob("*.rle"):
        n, k = map(int, re.match(r"n(\d+)-k(\d+)-", f.name).groups())
        if n not in best or k < best[n][0]:
            best[n] = (k, f)
    return best


def main() -> None:
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    ap.add_argument("--dir", type=Path, default=ROOT / "results/dominating")
    ap.add_argument("--markdown", action="store_true")
    args = ap.parse_args()
    base, mine = published(), ours(args.dir)
    rows = [(n, base[n], mine[n][0]) for n in sorted(mine) if n in base]
    if args.markdown:
        print("| n | published | ours | saved |\n|--:|--:|--:|--:|")
    for n, b, k in rows:
        mark = f"**{k}**" if k < b and args.markdown else str(k)
        print(f"| {n} | {b} | {mark} | {b - k} |" if args.markdown else f"{n:4} {b:4} {k:4} {b - k:+4}")
    wins = [r for r in rows if r[2] < r[1]]
    if not args.markdown:
        print(f"better on {len(wins)}, equal on {sum(r[1] == r[2] for r in rows)}, worse on {sum(r[2] > r[1] for r in rows)} of {len(rows)} grids")


if __name__ == "__main__":
    main()
