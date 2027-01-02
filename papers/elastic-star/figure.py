"""Draw the star's profile (figure.pdf). Needs matplotlib. A picture only: nothing in the proof depends on it.

    python figure.py causal-c0.4639.txt
"""
import sys
from pathlib import Path

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt

HERE = Path(__file__).resolve().parent
sys.path[:0] = [str(HERE), str(HERE.parent.parent / "verify")]
import elastic_star as E

terms = E.read(sys.argv[1])


def profile(steps=1500):
    """Runge-Kutta in s = r^2 from a series start, as in the paper."""
    import math
    rho0, g, h = E.energy(terms, [1, 1, 1])
    u = [rho0 / 3, 1.0, 1.0]
    s, rows = 1e-7, []

    def rhs(s, u):
        mu, a, b = u
        rho, g, h = E.energy(terms, [a, b, b])
        pr, pt = a * g[0] - rho, b * g[1] - rho
        q = 1 / math.sqrt(1 - 2 * mu * s)
        gb = a * q - b
        ga = (2 * (pt - pr) - (rho + pr) * (mu + pr) * s * q * q - 2 * (a * h[0][1] - g[1]) * gb) / (a * h[0][0])
        return [(rho - 3 * mu) / (2 * s), ga / (2 * s), gb / (2 * s)], rho, pr, pt
    while True:
        k1, rho, pr, pt = rhs(s, u)
        if pr < 0:
            return rows
        lo, hi = E.waves(terms, u[1], u[2])
        rows.append((math.sqrt(s), rho, pr, pt, lo, hi, u[0] * s))
        d = min(s / 4, 1.25 / steps) * (0.1 if pr < 0.1 else 1)
        mv = lambda k, c: [x + c * y for x, y in zip(u, k)]
        k2 = rhs(s + d / 2, mv(k1, d / 2))[0]
        k3 = rhs(s + d / 2, mv(k2, d / 2))[0]
        k4 = rhs(s + d, mv(k3, d))[0]
        u = [x + d / 6 * (p + 2 * q + 2 * r + t) for x, p, q, r, t in zip(u, k1, k2, k3, k4)]
        s += d


rows = profile()
R = rows[-1][0]
x = [r[0] / R for r in rows]
BLUE, ORANGE, AQUA = "#257de0", "#f47230", "#1baf7a"
INK, MUTED, GRID, AXIS = "#191919", "#666666", "#e7e7e7", "#c2c2c2"
plt.rcParams.update({"font.family": "serif", "mathtext.fontset": "cm", "font.size": 9})
fig, (left, right) = plt.subplots(1, 2, figsize=(6.4, 2.7), constrained_layout=True)
for ax in (left, right):
    ax.grid(color=GRID, lw=0.6)
    ax.set_axisbelow(True)
    ax.set_xlim(0, 1)
    for side in ("top", "right"):
        ax.spines[side].set_visible(False)
    for side in ("left", "bottom"):
        ax.spines[side].set_color(AXIS)
    ax.tick_params(colors=MUTED, length=3)
    ax.set_xlabel("distance from the centre, $r/R$", color=INK)
for k, color, name in ((1, BLUE, "energy density"), (3, ORANGE, "tangential pressure"), (2, AQUA, "radial pressure")):
    left.plot(x, [r[k] for r in rows], color=color, lw=2, label=name)
left.set_ylim(0, 1.65)
left.legend(frameon=False, loc="upper left", fontsize=8, labelcolor=INK)
left.set_title("density and pressure", color=INK, fontsize=9, loc="left")
right.axhline(1, color=INK, lw=1, ls=(0, (4, 3)), label="speed of light")
right.plot(x, [r[5] for r in rows], color=BLUE, lw=2, label="fastest wave")
right.plot(x, [r[4] for r in rows], color=ORANGE, lw=2, label="slowest wave")
right.set_ylim(0, 1.15)
right.legend(frameon=False, loc="lower left", fontsize=8, labelcolor=INK)
right.set_title("wave speed squared", color=INK, fontsize=9, loc="left")
fig.savefig(HERE / "figure.pdf")
if "--png" in sys.argv:
    fig.savefig(HERE / "figure.png", dpi=200)
print("R", R, "C", rows[-1][6])
