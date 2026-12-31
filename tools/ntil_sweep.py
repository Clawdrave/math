"""Finds the weakest no-three-in-line bounds and attacks them.

Reads the bounds Thomas Prellberg's live catalogue publishes. They already
count padding (a board also fits on every larger grid) and corner crops of
larger boards, so beating one is a real improvement. Scores each grid size
by how far its bound trails its neighbours, then runs the Rust search on the
softest ones, one after another, aiming a few points above the bound.

    python tools/ntil_sweep.py --list                 # show targets only
    python tools/ntil_sweep.py --top 8 --minutes 6    # hunt
"""

from __future__ import annotations

import argparse
import json
import os
import statistics
import subprocess
import sys
import urllib.request
from pathlib import Path

CATALOGUE = "https://raw.githubusercontent.com/thomasprellberg/ntil/HEAD/docs/catalogue.json"
ROOT = Path(__file__).resolve().parent.parent


def records() -> dict[int, dict]:
    req = urllib.request.Request(CATALOGUE, headers={"User-Agent": "math-ntil-sweep"})
    with urllib.request.urlopen(req, timeout=60) as r:
        data = json.load(r)
    return bounds(data["lookup"])


def bounds(lookup: list[list[int]], top: int = 2000) -> dict[int, dict]:
    """Bound for every grid up to `top`. A lookup row (size, points, ...) holds until the next one."""
    best: dict[int, dict] = {}
    rows = sorted(lookup)
    for (n, k, *_), after in zip(rows, rows[1:] + [[top + 1]]):
        for m in range(n, min(after[0], top + 1)):
            best[m] = {"n": m, "k": k}
    return best


def ours() -> dict[int, int]:
    """Best result already in results/ntil, by grid size."""
    found: dict[int, int] = {}
    for f in (ROOT / "results" / "ntil").glob("n*-k*-*.rle"):
        n, k = (int(p[1:]) for p in f.name.split("-")[:2])
        found[n] = max(found.get(n, 0), k)
    return found


def softness(best: dict[int, dict], lo: int, hi: int) -> list[tuple[int, int, int, int]]:
    """(score, n, bound, neighbour median defect) for lo <= n <= hi."""
    out = []
    for n in range(lo, hi + 1):
        if n not in best:
            continue
        defect = 2 * n - best[n]["k"]
        near = [2 * m - best[m]["k"] for m in range(n - 4, n + 5) if m != n and m in best]
        if defect == 0 or len(near) < 3:
            continue
        typical = int(statistics.median(near))
        out.append((defect - typical, n, best[n]["k"], typical))
    return sorted(out, reverse=True)


def binary() -> Path:
    target = os.environ.get("CARGO_TARGET_DIR", str(ROOT / "target"))
    exe = Path(target) / "release" / ("ntil4.exe" if os.name == "nt" else "ntil4")
    if not exe.exists():
        sys.exit(f"build first: cargo build --release  (looked for {exe})")
    return exe


def main() -> int:
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    ap.add_argument("--from", dest="lo", type=int, default=90)
    ap.add_argument("--to", dest="hi", type=int, default=200)
    ap.add_argument("--top", type=int, default=8)
    ap.add_argument("--minutes", type=float, default=6)
    ap.add_argument("--threads", type=int, default=max(1, (os.cpu_count() or 4) - 2))
    ap.add_argument("--list", action="store_true", help="only print the targets")
    args = ap.parse_args()

    best = records()
    mine = ours()
    targets = softness(best, args.lo, args.hi)[: args.top]
    print(f"{'n':>4} {'bound':>7} {'defect':>7} {'nearby':>7}  next try")
    plan = []
    for score, n, k, typical in targets:
        start = max(k, mine.get(n, 0))
        step = 4  # quarter-turn boards have a multiple of 4 points
        goal = start + step - (start % step)
        plan.append((n, goal))
        print(f"{n:>4} {k:>7} {2 * n - k:>7} {typical:>7}  k = {goal}")
    if args.list:
        return 0

    exe = binary()
    for n, goal in plan:
        print(f"\n=== n = {n}, k = {goal} ===", flush=True)
        cmd = [str(exe), "--n", str(n), "--k", str(goal), "--time", str(args.minutes * 60),
               "--threads", str(args.threads), "--out", str(ROOT / "results" / "ntil")]
        result = subprocess.run(cmd, capture_output=True, text=True)
        lines = [l for l in result.stdout.splitlines() if not l.startswith("  [")]
        print("\n".join(lines[-3:]), flush=True)
    return 0


if __name__ == "__main__":
    sys.exit(main())
