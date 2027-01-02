"""Checks of phase_transition.py against slow, obvious methods.   python -m unittest"""
import itertools
import unittest

import numpy as np

import phase_transition as pt


def slow_rank(rows, p):
    """Textbook elimination on Python integers, sharing no code with phase_transition.py."""
    rows, rank = [list(map(int, r)) for r in rows], 0
    for c in range(len(rows[0])):
        k = next((i for i in range(rank, len(rows)) if rows[i][c] % p), None)
        if k is None:
            continue
        rows[rank], rows[k] = rows[k], rows[rank]
        inv = pow(rows[rank][c], -1, p)
        for i in range(rank + 1, len(rows)):
            f = rows[i][c] * inv % p
            if f:
                rows[i] = [(x - f * y) % p for x, y in zip(rows[i], rows[rank])]
        rank += 1
    return rank


class Theory(unittest.TestCase):
    def test_constants(self):
        self.assertAlmostEqual(pt.TAU_STAR, 2.753805, places=5)
        self.assertAlmostEqual(pt.q_root(pt.TAU_STAR + 1e-12) ** 3, 0.68943, places=4)

    def test_table_1_targets(self):
        for tau, want in ((2.5, 0), (2.65, 0), (2.85, .7319), (3, .7835), (3.5, .8857), (5, .9784)):
            self.assertAlmostEqual(pt.optimal_accuracy(tau), want, places=4)


class Algebra(unittest.TestCase):
    def test_nullspace_of_random_matrices(self):
        rng = np.random.default_rng(1)
        for p in (2, 3, 97, 1499):
            for m, n in ((5, 9), (80, 150), (150, 80), (200, 200)):
                A = rng.integers(0, p, (m, n)) * (rng.random((m, n)) < .05)
                A[m // 2] = A[0]                       # force some dependence
                N = pt.nullspace(A, p)
                self.assertFalse((A @ N.astype(np.int64) % p).any())
                self.assertEqual(N.shape[1], n - slow_rank(A, p))

    def test_implied_means_same_rank(self):
        """An entry is implied exactly when adding its equation does not raise the rank."""
        rng = np.random.default_rng(2)
        for p, m in itertools.product((5, 7, 11), (8, 15, 25)):
            a, b = pt.sample_entries(p, m, rng)
            M = pt.constraint_matrix(a, b, p)
            table = pt.implied_table(pt.nullspace(M, p), p, rng)
            r = slow_rank(M, p)
            for x in range(p):
                for y in range(p):
                    row = pt.constraint_matrix(np.array([x]), np.array([y]), p)
                    self.assertEqual(table[x, y], slow_rank(np.vstack([M, row]), p) == r)


if __name__ == "__main__":
    unittest.main()
