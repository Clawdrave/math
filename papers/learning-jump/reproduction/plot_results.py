"""Draws Figure 1 and prints Table 1 from the CSV files of the two experiments.

    python plot_results.py
"""
import csv
import os

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np

from phase_transition import TAU_STAR, optimal_accuracy, q_root

BLUE, ORANGE = "#257de0", "#f47230"
INK, MUTED, GRID, AXIS = "#191919", "#666666", "#e7e7e7", "#c2c2c2"


def read(path):
    with open(path, newline="") as f:
        return list(csv.DictReader(f))


def load_elimination(folder="results"):
    rows = []
    for name in ("phase_transition_summary.csv", "phase_transition_1499_summary.csv"):
        path = os.path.join(folder, name)
        if os.path.exists(path):
            rows += read(path)
    return {(int(r["p"]), float(r["tau"])): r for r in rows}


def load_networks(path):
    best = {}
    for r in read(path):
        best.setdefault(float(r["tau"]), []).append(float(r["best_test_acc"]))
    return dict(sorted(best.items()))


def print_table(elim):
    primes, taus = sorted({k[0] for k in elim}), sorted({k[1] for k in elim})
    print("mean implied fraction (standard error)")
    print("m/p      " + "".join(f"{t:>16.2f}" for t in taus))
    print("theory   " + "".join(f"{optimal_accuracy(t):>16.4f}" for t in taus))
    for p in primes:
        cells = (f"{float(elim[p, t]['mean']):.4f} ({float(elim[p, t]['std_error']):.4f})" for t in taus)
        print(f"p = {p:<5}" + "".join(f"{c:>16}" for c in cells))


def draw(elim, nets, out="results/figure1", p=499):
    plt.rcParams.update({"font.family": "DejaVu Sans", "font.size": 10, "axes.edgecolor": AXIS, "text.color": INK,
                         "axes.labelcolor": MUTED, "xtick.color": MUTED, "ytick.color": MUTED, "pdf.fonttype": 42})
    fig, ax = plt.subplots(figsize=(8, 4.8), dpi=200)

    after = np.geomspace(TAU_STAR * (1 + 1e-9), 40, 400)
    jump = q_root(TAU_STAR * (1 + 1e-9)) ** 3
    ax.plot([1, TAU_STAR], [0, 0], color=BLUE, lw=2, solid_capstyle="round", clip_on=False, zorder=3)
    ax.plot([TAU_STAR] * 2, [0, jump], color=BLUE, lw=1.2, ls=(0, (3, 3)), zorder=3)
    ax.plot(after, [q_root(t) ** 3 for t in after], color=BLUE, lw=2, zorder=3, label="Best possible (theory)")

    taus = sorted(t for q, t in elim if q == p)
    ax.plot(taus, [float(elim[p, t]["mean"]) for t in taus], "o", ms=8, mfc="white", mec=BLUE, mew=1.8, zorder=5,
            clip_on=False, label=f"Gaussian elimination, p = {p} (mean of {elim[p, taus[0]]['runs']} runs)")

    x = list(nets)
    ax.plot(x, [max(v) for v in nets.values()], "-s", color=ORANGE, lw=2, ms=8, mec="white", mew=1.2, zorder=4,
            clip_on=False, label="Small trained network, p = 97 (best of 3)")

    ax.set_xscale("log")
    ax.set_xlim(1, 40)
    ax.set_ylim(0, 1.02)
    ax.set_xticks([1, 2, 3, 5, 10, 20, 40], ["1", "2", "3", "5", "10", "20", "40"])
    ax.minorticks_off()
    ax.set_yticks(np.arange(0, 1.01, .25), ["0%", "25%", "50%", "75%", "100%"])
    ax.grid(axis="y", color=GRID, lw=.8)
    ax.set_axisbelow(True)
    ax.spines[["top", "right", "left"]].set_visible(False)
    ax.tick_params(length=0, pad=8)
    ax.set_xlabel("Examples seen, divided by p (log scale)")
    ax.set_ylabel("Accuracy")
    ax.annotate(f"jump at {TAU_STAR:.4f}\nfrom 0 to {jump:.1%}", (TAU_STAR, .36), xytext=(-8, 0), textcoords="offset points",
                ha="right", va="center", color=INK)
    fig.legend(*ax.get_legend_handles_labels(), loc="upper left", bbox_to_anchor=(.075, .995), ncols=1, frameon=False, labelcolor=MUTED)
    fig.tight_layout(rect=(0, 0, 1, .84))
    for ext in ("png", "pdf"):
        fig.savefig(f"{out}.{ext}", facecolor="white")
    print(f"wrote {out}.png and {out}.pdf")


if __name__ == "__main__":
    elimination = load_elimination()
    print_table(elimination)
    draw(elimination, load_networks("results/grokking.csv"))
