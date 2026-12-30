"""Draws certificates as SVG for the README and problem pages.

    python tools/render.py ntil results/ntil/n104-....rle assets/ntil-104.svg
    python tools/render.py cover results/dominating/n96-....rle assets/dominating.svg
    python tools/render.py ramsey seeds/ramsey/n134-....txt assets/ramsey.svg
    python tools/render.py cwc results/cwc/a26....hex assets/cwc.svg --n 26
    python tools/render.py banner results/ntil/n104-....rle assets/banner.svg
"""

from __future__ import annotations

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent / "verify"))
from ntil import parse_rle  # noqa: E402

BG = "#0d1117"
PANEL = "#161b22"
GRID = "#30363d"
INK = "#e6edf3"
MUTED = "#8b949e"
GOLD = "#f2cc60"
RED = "#ff7b72"
BLUE = "#58a6ff"
FONT = "ui-sans-serif, -apple-system, 'Segoe UI', Helvetica, Arial, sans-serif"
MONO = "ui-monospace, SFMono-Regular, 'Cascadia Code', Menlo, monospace"


def svg(width: int, height: int, body: list[str], title: str) -> str:
    return (
        f'<svg xmlns="http://www.w3.org/2000/svg" width="{width}" height="{height}" '
        f'viewBox="0 0 {width} {height}" role="img" aria-label="{title}">\n'
        f"<title>{title}</title>\n" + "\n".join(body) + "\n</svg>\n"
    )


def ntil(path: Path, size: int = 560, rule: str = "no three in a line") -> str:
    n, pts = parse_rle(path.read_text())
    pad = 28
    cell = (size - 2 * pad) / n
    r = max(1.3, cell * 0.38)
    body = [f'<rect width="{size}" height="{size + 44}" rx="14" fill="{BG}"/>']
    body.append(f'<rect x="{pad - 6}" y="{pad - 6}" width="{size - 2 * pad + 12}" '
                f'height="{size - 2 * pad + 12}" rx="8" fill="{PANEL}" stroke="{GRID}"/>')
    # faint lattice every 4 cells
    lines = []
    for i in range(0, n + 1, 4):
        p = pad + i * cell
        lines.append(f"M{pad:.1f} {p:.1f}H{size - pad:.1f}M{p:.1f} {pad:.1f}V{size - pad:.1f}")
    body.append(f'<path d="{"".join(lines)}" stroke="{GRID}" stroke-width="0.6" opacity="0.6"/>')
    dots = "".join(
        f'<circle cx="{pad + (x + 0.5) * cell:.2f}" cy="{pad + (y + 0.5) * cell:.2f}" r="{r:.2f}"/>'
        for x, y in pts
    )
    body.append(f'<g fill="{GOLD}">{dots}</g>')
    body.append(
        f'<text x="{pad - 6}" y="{size + 20}" font-family="{FONT}" font-size="15" fill="{INK}">'
        f"{len(pts)} points on a {n}×{n} grid</text>"
        f'<text x="{size - pad + 6}" y="{size + 20}" text-anchor="end" font-family="{MONO}" '
        f'font-size="13" fill="{MUTED}">{rule}</text>'
    )
    return svg(size, size + 44, body, f"{len(pts)} points on a {n} by {n} grid, {rule}")


def ramsey(path: Path, size: int = 560) -> str:
    rows = [l.strip() for l in path.read_text().splitlines() if l.strip()]
    n = len(rows)
    pad = 28
    cell = (size - 2 * pad) / n
    body = [f'<rect width="{size}" height="{size + 44}" rx="14" fill="{BG}"/>']
    reds, blues = [], []
    for i, row in enumerate(rows):
        for j, ch in enumerate(row):
            if i == j:
                continue
            rect = f"M{pad + j * cell:.2f} {pad + i * cell:.2f}h{cell:.2f}v{cell:.2f}h{-cell:.2f}z"
            (reds if ch == "1" else blues).append(rect)
    body.append(f'<path d="{"".join(blues)}" fill="{BLUE}" opacity="0.85"/>')
    body.append(f'<path d="{"".join(reds)}" fill="{RED}"/>')
    body.append(
        f'<text x="{pad}" y="{size + 20}" font-family="{FONT}" font-size="15" fill="{INK}">'
        f"Edge colouring of K{n}</text>"
        f'<text x="{size - pad}" y="{size + 20}" text-anchor="end" font-family="{MONO}" '
        f'font-size="13" fill="{MUTED}">red / blue adjacency</text>'
    )
    return svg(size, size + 44, body, f"Red and blue edge colouring of the complete graph on {n} vertices")


def cwc(path: Path, n: int, width: int = 560) -> str:
    words = []
    for line in path.read_text().splitlines():
        line = line.strip()
        if line and not line.startswith(("$", "#")):
            words.append(int(line.split()[0], 16))
    pad = 28
    cell = (width - 2 * pad) / n
    height = int(2 * pad + cell * len(words)) + 44
    body = [f'<rect width="{width}" height="{height}" rx="14" fill="{BG}"/>']
    ones = []
    for i, x in enumerate(words):
        for b in range(n):
            if x >> (n - 1 - b) & 1:
                ones.append(f"M{pad + b * cell:.2f} {pad + i * cell:.2f}h{cell:.2f}v{cell:.2f}h{-cell:.2f}z")
    body.append(f'<rect x="{pad}" y="{pad}" width="{width - 2 * pad}" height="{cell * len(words):.1f}" fill="{PANEL}"/>')
    body.append(f'<path d="{"".join(ones)}" fill="{GOLD}"/>')
    body.append(
        f'<text x="{pad}" y="{height - 16}" font-family="{FONT}" font-size="15" fill="{INK}">'
        f"{len(words)} codewords of length {n}</text>"
    )
    return svg(width, height, body, f"{len(words)} binary codewords of length {n}")


def banner(path: Path) -> str:
    """Wide header: title on the left, a real certificate on the right."""
    width, height = 1280, 360
    n, pts = parse_rle(path.read_text())
    box = 270
    ox, oy = width - box - 90, 34
    cell = box / n
    body = [
        "<defs>"
        '<linearGradient id="g" x1="0" y1="0" x2="1" y2="1">'
        '<stop offset="0" stop-color="#0d1117"/><stop offset="1" stop-color="#161b2e"/></linearGradient>'
        '<radialGradient id="glow" cx="0.5" cy="0.5" r="0.5">'
        '<stop offset="0" stop-color="#f2cc60" stop-opacity="0.16"/>'
        '<stop offset="1" stop-color="#f2cc60" stop-opacity="0"/></radialGradient>'
        "</defs>",
        f'<rect width="{width}" height="{height}" rx="20" fill="url(#g)"/>',
        f'<circle cx="{ox + box / 2}" cy="{oy + box / 2}" r="{box * 0.75}" fill="url(#glow)"/>',
    ]
    dots = "".join(
        f'<circle cx="{ox + (x + 0.5) * cell:.2f}" cy="{oy + (y + 0.5) * cell:.2f}" r="{cell * 0.62:.2f}"/>'
        for x, y in pts
    )
    body.append(f'<rect x="{ox - 10}" y="{oy - 10}" width="{box + 20}" height="{box + 20}" rx="10" '
                f'fill="none" stroke="#30363d"/>')
    body.append(f'<g fill="{GOLD}">{dots}</g>')
    body.append(
        f'<text x="80" y="150" font-family="{FONT}" font-size="96" font-weight="700" fill="{INK}" '
        f'letter-spacing="-3">math</text>'
        f'<text x="84" y="200" font-family="{FONT}" font-size="26" fill="{MUTED}">'
        "Open problems we can actually move.</text>"
        f'<text x="84" y="236" font-family="{FONT}" font-size="26" fill="{MUTED}">'
        "Every claim ships with a certificate you can check.</text>"
        f'<text x="{ox + box / 2}" y="{oy + box + 36}" text-anchor="middle" font-family="{MONO}" '
        f'font-size="13" fill="{MUTED}">{len(pts)} points, {n}×{n}, no three collinear</text>'
    )
    return svg(width, height, body, "math: open problems with checkable certificates")


def main() -> int:
    if len(sys.argv) < 4:
        print(__doc__)
        return 2
    kind, src, dst = sys.argv[1], Path(sys.argv[2]), Path(sys.argv[3])
    if kind == "ntil":
        out = ntil(src)
    elif kind == "cover":
        out = ntil(src, rule="lines reach every cell")
    elif kind == "ramsey":
        out = ramsey(src)
    elif kind == "cwc":
        out = cwc(src, int(sys.argv[sys.argv.index("--n") + 1]))
    elif kind == "banner":
        out = banner(src)
    else:
        print(__doc__)
        return 2
    dst.parent.mkdir(parents=True, exist_ok=True)
    dst.write_text(out, encoding="utf-8")
    print(f"wrote {dst} ({len(out) // 1024} KB)")
    return 0


if __name__ == "__main__":
    sys.exit(main())
