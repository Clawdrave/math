"""Downloads published records to start searches from, into seeds/.

Seeds are other people's work, so they are fetched on demand rather than
committed here. Credit them if a result grows out of one.

    python tools/fetch_seeds.py ntil 104 106          # Prellberg's catalogue boards
    python tools/fetch_seeds.py cwc d8/a38.8.6.325H   # a code file from Brouwer's table
    python tools/fetch_seeds.py ramsey R6_8/n134-gpt-6.1-sol.txt   # Cremer's colourings
"""

from __future__ import annotations

import sys
import urllib.request
from pathlib import Path

SOURCES = {
    "ntil": "https://raw.githubusercontent.com/thomasprellberg/ntil/HEAD/docs/boards/{}.rle",
    "cwc": "https://aeb.win.tue.nl/codes/cwc/{}",
    "ramsey": "https://raw.githubusercontent.com/fritzcremer/ramsey-lower-bounds/HEAD/{}",
}

ROOT = Path(__file__).resolve().parent.parent


def fetch(kind: str, item: str) -> Path:
    url = SOURCES[kind].format(item)
    name = Path(item).name + (".rle" if kind == "ntil" else "")
    dest = ROOT / "seeds" / kind / name
    dest.parent.mkdir(parents=True, exist_ok=True)
    req = urllib.request.Request(url, headers={"User-Agent": "math-seed-fetcher"})
    with urllib.request.urlopen(req, timeout=60) as resp:
        data = resp.read()
    if data.lstrip().startswith(b"<"):
        raise RuntimeError(f"{url} returned a web page, not data")
    dest.write_bytes(data)
    return dest


def main() -> int:
    if len(sys.argv) < 3 or sys.argv[1] not in SOURCES:
        print(__doc__)
        return 2
    kind = sys.argv[1]
    for item in sys.argv[2:]:
        try:
            path = fetch(kind, item)
            print(f"saved {path.relative_to(ROOT)}")
        except Exception as e:  # keep going for the other items
            print(f"failed {item}: {e}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
