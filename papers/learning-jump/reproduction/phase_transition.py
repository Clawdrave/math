"""Experiment 1: how much of the table of a + b mod p follows from m random entries?

Each observed entry (a, b, a+b) is one linear equation  x_a + y_b - z_(a+b) = 0  over the
field with p elements. An unseen entry is "implied" when its equation vanishes on the whole
nullspace of the observed ones. This script measures the implied fraction exactly and
compares it with the predicted limit q(tau)^3.

    python phase_transition.py                       # p = 97 and 499, 140 runs each
    python phase_transition.py --primes 1499 --runs 14
"""
import os

os.environ.setdefault("OPENBLAS_NUM_THREADS", "1")  # one thread per worker process

import argparse
import csv
import math
import time
from concurrent.futures import ProcessPoolExecutor

import numpy as np

TAUS = (2.50, 2.65, 2.85, 3.00, 3.50, 5.00)


# ---------------------------------------------------------------- theory

def critical_point():
    """tau_* = xi / (1 - e^-xi)^2, where 3(e^xi - 1) = xi(e^xi + 2)."""
    lo, hi = 1.0, 4.0
    for _ in range(200):
        xi = (lo + hi) / 2
        if 3 * (math.exp(xi) - 1) > xi * (math.exp(xi) + 2):
            lo = xi
        else:
            hi = xi
    return xi / (1 - math.exp(-xi)) ** 2


TAU_STAR = critical_point()


def q_root(tau):
    """Largest root of q = 1 - exp(-tau q^2), by iteration from q = 1."""
    q = 1.0
    for _ in range(1_000_000):
        new = 1 - math.exp(-tau * q * q)
        if abs(new - q) < 1e-15:
            break
        q = new
    return new


def optimal_accuracy(tau):
    return q_root(tau) ** 3 if tau > TAU_STAR else 0.0


# ---------------------------------------------------------------- linear algebra mod p

def reduce_mod(x, p):
    """x mod p for float64 arrays holding integers below 2^52. The +0.5 makes the floor exact."""
    return x - p * np.floor((x + 0.5) / p)


def echelon(matrix, p, block=64):
    """Row echelon form mod p. Returns (the nonzero rows, the pivot columns)."""
    A = np.array(matrix, dtype=np.float64)
    m, n = A.shape
    r, pivots = 0, []
    for c0 in range(0, n, block):
        if r == m:
            break
        c1 = min(c0 + block, n)
        panel = A[r:, c0:c1]
        lower = np.zeros((m - r, c1 - c0))
        k = 0
        for j in range(c1 - c0):
            rows = np.flatnonzero(panel[k:, j]) + k
            if rows.size == 0:
                continue
            if rows[0] != k:
                swap = [k, rows[0]]
                A[r:, c0:][swap] = A[r:, c0:][swap[::-1]]
                lower[swap] = lower[swap[::-1]]
                rows = np.flatnonzero(panel[k:, j]) + k
            below = rows[1:]
            factor = reduce_mod(panel[below, j] * pow(int(panel[k, j]), -1, p), p)
            lower[below, k] = factor
            panel[below, j:] = reduce_mod(panel[below, j:] - np.outer(factor, panel[k, j:]), p)
            pivots.append(c0 + j)
            k += 1
            if r + k == m:
                break
        if k and c1 < n:  # apply the same row operations to the columns on the right
            top = A[r:r + k, c1:]
            for i in range(1, k):
                top[i] = reduce_mod(top[i] - lower[i, :i] @ top[:i], p)
            A[r + k:, c1:] = reduce_mod(A[r + k:, c1:] - lower[k:, :k] @ top, p)
        r += k
    return A[:r], np.array(pivots, dtype=int)


def nullspace(matrix, p):
    """Basis of {v : matrix v = 0 mod p}, one basis vector per column."""
    n = matrix.shape[1]
    U, pivots = echelon(matrix, p)
    free = np.setdiff1d(np.arange(n), pivots)
    N = np.zeros((n, free.size))
    N[free, np.arange(free.size)] = 1
    X = np.zeros((pivots.size, free.size))
    Upp, Upf = U[:, pivots], U[:, free]
    for i in range(pivots.size - 1, -1, -1):
        rhs = reduce_mod(-Upf[i] - Upp[i, i + 1:] @ X[i + 1:], p)
        X[i] = reduce_mod(rhs * pow(int(Upp[i, i]), -1, p), p)
    N[pivots] = X
    return N


# ---------------------------------------------------------------- the addition table

def sample_entries(p, m, rng):
    return rng.integers(0, p, m), rng.integers(0, p, m)


def constraint_matrix(a, b, p):
    m = a.size
    M = np.zeros((m, 3 * p))
    row = np.arange(m)
    M[row, a] = 1
    M[row, p + b] = 1
    M[row, 2 * p + (a + b) % p] = p - 1
    return M


def implied_table(N, p, rng):
    """Boolean p x p table: does entry (a, b) vanish on every basis vector of N?

    One random combination of the basis rules most entries out: if it is nonzero on an
    entry, that entry is certainly not implied. All others are checked on the full basis.
    """
    A, B = np.meshgrid(np.arange(p), np.arange(p), indexing="ij")
    S = (A + B) % p
    mix = reduce_mod(N @ rng.integers(0, p, (N.shape[1], 2)), p)
    maybe = np.ones((p, p), dtype=bool)
    for g in mix.T:
        maybe &= reduce_mod(g[A] + g[p + B] - g[2 * p + S], p) == 0
    a, b = np.nonzero(maybe)
    table = np.zeros((p, p), dtype=bool)
    for lo in range(0, a.size, 4096):
        x, y = a[lo:lo + 4096], b[lo:lo + 4096]
        bad = reduce_mod(N[x] + N[p + y] - N[2 * p + (x + y) % p], p).any(axis=1)
        table[x[~bad], y[~bad]] = True
    return table


def one_run(job):
    p, tau, run, seed = job
    rng = np.random.default_rng([seed, p, round(tau * 1000), run])
    m = round(tau * p)
    a, b = sample_entries(p, m, rng)
    N = nullspace(constraint_matrix(a, b, p), p)
    if reduce_mod(N[a] + N[p + b] - N[2 * p + (a + b) % p], p).any():
        raise ArithmeticError("the computed nullspace does not satisfy the observed equations")
    table = implied_table(N, p, rng)
    if not table[a, b].all():
        raise ArithmeticError("an observed entry was not counted as implied")
    return p, tau, run, m, N.shape[1], table.mean()


# ---------------------------------------------------------------- driver

def summarise(rows):
    out = []
    for p, tau in sorted({(r[0], r[1]) for r in rows}):
        x = np.array([r[5] for r in rows if r[:2] == (p, tau)])
        out.append(dict(p=p, tau=tau, runs=x.size, theory=optimal_accuracy(tau), mean=x.mean(),
                        std_error=x.std(ddof=1) / math.sqrt(x.size) if x.size > 1 else float("nan"),
                        lowest=x.min(), highest=x.max()))
    return out


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--primes", type=int, nargs="+", default=[97, 499])
    ap.add_argument("--taus", type=float, nargs="+", default=list(TAUS))
    ap.add_argument("--runs", type=int, default=140)
    ap.add_argument("--seed", type=int, default=2027)
    ap.add_argument("--workers", type=int, default=max(1, (os.cpu_count() or 2) // 2 - 1))
    ap.add_argument("--out", default="results/phase_transition")
    args = ap.parse_args()

    jobs = [(p, t, r, args.seed) for p in sorted(args.primes, reverse=True) for t in args.taus for r in range(args.runs)]
    start = time.time()
    with ProcessPoolExecutor(args.workers) as pool:
        rows = sorted(pool.map(one_run, jobs))
    summary = summarise(rows)

    os.makedirs(os.path.dirname(args.out) or ".", exist_ok=True)
    with open(args.out + "_runs.csv", "w", newline="") as f:
        w = csv.writer(f)
        w.writerow(["p", "tau", "run", "m", "nullity", "implied_fraction"])
        w.writerows(rows)
    with open(args.out + "_summary.csv", "w", newline="") as f:
        w = csv.DictWriter(f, fieldnames=list(summary[0]))
        w.writeheader()
        w.writerows(summary)

    print(f"jump at tau* = {TAU_STAR:.6f}, size {q_root(TAU_STAR + 1e-12) ** 3:.5f}")
    print(f"{'p':>5} {'m/p':>5} {'runs':>5} {'theory':>8} {'measured':>9} {'+-':>7} {'lowest':>8} {'highest':>8}")
    for s in summary:
        print(f"{s['p']:5d} {s['tau']:5.2f} {s['runs']:5d} {s['theory']:8.4f} {s['mean']:9.4f} {s['std_error']:7.4f} {s['lowest']:8.4f} {s['highest']:8.4f}")
    print(f"{len(rows)} runs in {time.time() - start:.0f} s")


if __name__ == "__main__":
    main()
