"""Independent checker for binary constant-weight codes.

Shares no code with the Rust search. Reads a code in the $BASE=16 hex
format used by Brouwer's table (one word per line) and checks length,
weight, distinctness and every pairwise Hamming distance, vectorised
with numpy.

    python verify/cwc.py results/cwc/a38.8.6.326-....hex --n 38 --d 8 --w 6

Exit code 0 means valid, 1 means invalid.
"""

from __future__ import annotations

import argparse
import re
import sys
from pathlib import Path

try:  # numpy makes big codes fast; plain integers work too
    import numpy as np
except ImportError:
    np = None


def read_code(path: Path) -> list[int]:
    words = []
    base = 16
    for line in path.read_text().splitlines():
        line = line.strip()
        if not line or line.startswith("#"):
            continue
        m = re.match(r"\$BASE\s*=\s*(\d+)", line)
        if m:
            base = int(m.group(1))
            continue
        words.append(int(line.split()[0], base))
    return words


def check(words: list[int], n: int, d: int, w: int) -> list[str]:
    problems = []
    if n > 64:
        return ["this checker handles n <= 64"]
    if any(x >> n for x in words):
        problems.append(f"a word is longer than {n} bits")
    bad = [x for x in words if bin(x).count("1") != w]
    if bad:
        problems.append(f"{len(bad)} words do not have weight {w}, e.g. {bad[0]:X}")
    if len(set(words)) != len(words):
        problems.append("duplicate words")
    if np is not None and hasattr(np, "bitwise_count"):
        arr = np.array(words, dtype=np.uint64)
        for i in range(len(arr) - 1):
            dist = np.bitwise_count(arr[i + 1 :] ^ arr[i])
            low = int(dist.min())
            if low < d:
                j = i + 1 + int(dist.argmin())
                problems.append(f"words {i} and {j} are at distance {low} < {d}")
                break
        return problems
    for i, x in enumerate(words):
        for j in range(i + 1, len(words)):
            dist = (x ^ words[j]).bit_count()
            if dist < d:
                problems.append(f"words {i} and {j} are at distance {dist} < {d}")
                return problems
    return problems


def main() -> int:
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    ap.add_argument("file", type=Path)
    ap.add_argument("--n", type=int, required=True)
    ap.add_argument("--d", type=int, required=True)
    ap.add_argument("--w", type=int, required=True)
    ap.add_argument("--m", type=int, help="expected number of words")
    args = ap.parse_args()
    words = read_code(args.file)
    problems = check(words, args.n, args.d, args.w)
    if args.m is not None and len(words) != args.m:
        problems.append(f"expected {args.m} words, found {len(words)}")
    label = f"A({args.n},{args.d},{args.w}) >= {len(words)}"
    if problems:
        print(f"INVALID {args.file.name}: {label}")
        for p in problems:
            print(f"        - {p}")
        return 1
    pairs = len(words) * (len(words) - 1) // 2
    print(f"VALID   {args.file.name}: {label}  ({pairs:,} pairs checked)")
    return 0


if __name__ == "__main__":
    sys.exit(main())
