"""Ranks cells of Brouwer's constant-weight code table as search targets.

Reads the live table (https://aeb.win.tue.nl/codes/Andw.html) and lists
the cells whose lower bound looks softest: a wide gap to the upper bound
and no recent improvement. A label whose reference cites a 2026 email or
preprint counts as recent, since those cells were mined in the 2026
rush and are less likely to give way.

    python tools/cwc_targets.py               # top 25 for n <= 28
    python tools/cwc_targets.py --top 60 --d 10
"""

from __future__ import annotations

import argparse
import html
import re
import sys
import urllib.request

URL = "https://aeb.win.tue.nl/codes/Andw.html"


def fetch() -> str:
    req = urllib.request.Request(URL, headers={"User-Agent": "math-target-finder"})
    with urllib.request.urlopen(req, timeout=60) as r:
        return r.read().decode("utf-8", "replace")


def clean(cell: str) -> str:
    cell = re.sub(r"<[^>]+>", " ", cell)
    return re.sub(r"\s+", " ", html.unescape(cell)).strip()


def recent_labels(page: str) -> set[str]:
    """Labels whose reference text mentions 2026."""
    text = clean(page)
    labels = set()
    for m in re.finditer(r"\b([A-Z][A-Za-zÀ-ž]{0,4}):\s(?=(.{0,160}))", text):
        window = m.group(2).split(": ")[0]  # stop at the next label
        if "2026" in window:
            labels.add(m.group(1))
    return labels


def parse_cell(text: str):
    m = re.match(r"^(\d+)\s*\.?\s*([A-Za-zÀ-ž,]*)?\s*(?:-\s*(\d+)\s*([A-Za-z]*))?", text)
    if not m:
        return None
    lower = int(m.group(1))
    label = (m.group(2) or "").split(",")[0]
    upper = int(m.group(3)) if m.group(3) else None
    exact = "." in text.split("-")[0] or upper is None
    return lower, label, upper, exact


def main_tables(page: str):
    """Yields (d, n, w, lower, label, upper) from each d's n <= 28 table."""
    for m in re.finditer(r'name="d(\d+)"', page):
        d = int(m.group(1))
        tbl = re.search(r"(?is)<table.*?</table>", page[m.end():])
        if not tbl:
            continue
        rows = re.findall(r"(?is)<tr>(.*?)(?=<tr>|</table>)", tbl.group(0))
        header = [clean(c) for c in re.findall(r"(?is)<th>(.*?)(?=<th>|<td|</tr>|$)", rows[0])]
        if not header or "n" not in header[0]:
            continue
        weights = [int(h) for h in header[1:] if h.isdigit()]
        for row in rows[1:]:
            th = re.search(r"(?is)<th>\s*(\d+)\s*</th>", row)
            if not th:
                continue
            n = int(th.group(1))
            cells = [clean(c) for c in re.findall(r"(?is)<td[^>]*>(.*?)(?=<td|</tr>|$)", row)]
            for w, text in zip(weights, cells):
                parsed = parse_cell(text)
                if parsed:
                    yield (d, n, w) + parsed


def main() -> int:
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    ap.add_argument("--top", type=int, default=25)
    ap.add_argument("--d", type=int, help="only this distance")
    ap.add_argument("--include-recent", action="store_true", help="keep cells improved in 2026")
    args = ap.parse_args()
    sys.stdout.reconfigure(encoding="utf-8")
    page = fetch()
    recent = recent_labels(page)
    rows = []
    for d, n, w, lower, label, upper, exact in main_tables(page):
        if args.d and d != args.d:
            continue
        if upper is None or exact or lower < 8:
            continue
        if label in recent and not args.include_recent:
            continue
        rows.append((upper / lower, d, n, w, lower, upper, label or "-"))
    rows.sort(reverse=True)
    print(f"{'A(n,d,w)':<14}{'lower':>7}{'upper':>8}{'gap x':>8}  label")
    for ratio, d, n, w, lower, upper, label in rows[: args.top]:
        print(f"A({n},{d},{w})".ljust(14) + f"{lower:>7}{upper:>8}{ratio:>8.2f}  {label}")
    print(f"\n{len(rows)} candidate cells; labels treated as recent: {', '.join(sorted(recent)) or 'none'}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
