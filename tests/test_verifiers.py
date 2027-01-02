"""Tests for the independent checkers, plus a re-check of every result we
have committed. Run from the repository root:

    python -m unittest discover -s tests -v
"""

from __future__ import annotations

import json
import random
import re
import sys
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "verify"))

import circle  # noqa: E402
import cover  # noqa: E402
import cwc  # noqa: E402
import diffset  # noqa: E402
import diffset_orbits  # noqa: E402
import elastic_star  # noqa: E402
import lattices  # noqa: E402
import learning_jump  # noqa: E402
import magic_limits  # noqa: E402
import magiccube  # noqa: E402
import maxnumber  # noqa: E402
import multmagic  # noqa: E402
import ntil  # noqa: E402
import ramsey  # noqa: E402


class DifferenceSets(unittest.TestCase):
    def test_lemma_refuses_where_it_is_false(self):
        for p, Q, q in ((7, 2, 2), (7, 4, 2), (31, 4, 2), (13, 3, 3), (31, 5, 5)):
            with self.subTest(p=p, Q=Q):
                self.assertFalse(diffset.lemma(p, Q, q)[0])

    def test_does_not_rule_out_real_sets(self):
        # Paley sets, which exist. The lemma holds for each, so the full test applies.
        for row in ((191, 95, 47, 191, 2, 16), (179, 89, 44, 179, 5, 5), (167, 83, 41, 167, 7, 7), (83, 41, 20, 83, 3, 3)):
            with self.subTest(row=row):
                ok, why = diffset.check(*row)
                self.assertIn("lemma holds", why)
                self.assertFalse(ok, why)

    def test_orbits_does_not_rule_out_real_sets(self):
        # Real sets. The Paley ones also go through a lemma with Q > 1.
        for v, k, l, m, deep in ((31, 6, 1, 31, 0), (133, 33, 8, 133, 0), (4095, 2047, 1023, 65, 0),
                                 (379, 189, 94, 379, 1), (439, 219, 109, 439, 1), (683, 341, 170, 683, 1)):
            with self.subTest(v=v):
                ok, why = diffset_orbits.check(v, k, l, m)
                self.assertIs(ok, False, why)
                if deep:
                    self.assertTrue(any(q > 1 for q in diffset_orbits.USED[m, k - l]), why)

    def test_orbits_lemma_refuses_where_it_is_false(self):
        for m, Q in ((7, 2), (7, 4), (31, 4), (13, 3), (31, 5)):
            with self.subTest(m=m, Q=Q):
                self.assertFalse(diffset_orbits.lemma(m, Q))


class MultiplicativeMagic(unittest.TestCase):
    GOOD = [[12, 1, 18], [9, 6, 4], [2, 36, 3]]  # the smallest 3 x 3, product 216

    def test_known_square(self):
        self.assertEqual(multmagic.product(self.GOOD), 216)

    def test_rejects_bad_squares(self):
        for bad in ([[12, 1, 18], [9, 6, 4], [2, 36, 5]], [[6] * 3] * 3, [[1, 12, 18], [6, 9, 4], [36, 2, 3]], [[1, 2], [3, 4]]):
            with self.assertRaises(ValueError):
                multmagic.product(bad)

    def test_committed_squares(self):
        files = sorted((ROOT / "results" / "multiplicative-magic").glob("*.txt"))
        self.assertTrue(files)
        for f in files:
            n, p = map(int, re.match(r"n(\d+)-(\d+)$", f.stem).groups())
            g = multmagic.read(f)
            self.assertEqual((len(g), multmagic.product(g)), (n, p))


class MultiplicativeCubes(unittest.TestCase):
    # H. A. Sayles, 1913: product 27,000
    GOOD = [[[1, 90, 300], [150, 4, 45], [180, 75, 2]], [[60, 25, 18], [9, 30, 100], [50, 36, 15]], [[450, 12, 5], [20, 225, 6], [3, 10, 900]]]

    def test_known_cube(self):
        self.assertEqual(magiccube.product(self.GOOD), 27000)
        self.assertEqual(magiccube.largest(self.GOOD), 900)

    def test_rejects_bad_cubes(self):
        wrong = [[r[:] for r in layer] for layer in self.GOOD]
        wrong[1][1][1] = 31
        # rows, columns and pillars still work after moving a layer, but the space diagonals do not
        moved = [self.GOOD[1], self.GOOD[0], self.GOOD[2]]
        repeated = [[[30] * 3] * 3] * 3
        for bad in (wrong, moved, repeated, self.GOOD[:2]):
            with self.assertRaises(ValueError):
                magiccube.product(bad)

    def test_committed_cubes(self):
        files = sorted((ROOT / "results" / "multiplicative-cubes").glob("*.txt"))
        self.assertTrue(files)
        for f in files:
            c = magiccube.read(f)
            found = (len(c), magiccube.largest(c), magiccube.product(c))
            self.assertEqual(found, tuple(map(int, re.match(r"n(\d+)-max(\d+)-(\d+)$", f.stem).groups())))


class NtilBounds(unittest.TestCase):
    def test_smaller_boards_count_for_larger_grids(self):
        sys.path.insert(0, str(ROOT / "tools"))
        import ntil_sweep

        best = ntil_sweep.bounds([[98, 196, 98, 0], [105, 200, 106, 1], [106, 204, 106, 0]])
        self.assertEqual([best[n]["k"] for n in (98, 99, 104, 105, 106, 107)], [196, 196, 196, 200, 204, 204])


class LargestNumber(unittest.TestCase):
    def test_limits(self):
        # 45, 66 and 91 are the known smallest values for 5, 6 and 7
        for n, m in ((5, 45), (6, 66), (8, 117), (9, 153), (10, 190)):
            self.assertFalse(maxnumber.possible(n, m - 1), n)
        self.assertTrue(maxnumber.possible(5, 45))
        self.assertTrue(maxnumber.possible(8, 117))

    def test_against_brute_force(self):
        from itertools import combinations
        from math import prod

        # 5 x 5: try every set of 25 usable numbers and test the product itself
        fifth = {k**5 for k in range(1, 1_600_000)}
        answers = {}
        for m in range(36, 46):
            nums, _ = maxnumber.usable(5, m)
            everything = prod(nums)
            brute = any(everything // prod(out) in fifth for out in combinations(nums, len(nums) - 25))
            self.assertEqual(maxnumber.possible(5, m), brute, m)
            answers[m] = brute
        self.assertEqual([m for m in answers if answers[m]], [45])

    def test_committed_squares_reach_the_limit(self):
        limit = {n: m for n, (m, _) in magic_limits.REASONS.items()}
        self.assertEqual(sorted(limit), list(range(8, 26)))
        for f in (ROOT / "results" / "multiplicative-magic").glob("*.txt"):
            g = multmagic.read(f)
            self.assertGreaterEqual(max(map(max, g)), limit[len(g)], f)


class NoThreeInLine(unittest.TestCase):
    def test_known_4x4_solution(self):
        pts = [(1, 0), (2, 0), (0, 1), (3, 1), (0, 2), (3, 2), (1, 3), (2, 3)]
        self.assertIsNone(ntil.find_triple(pts))

    def test_catches_a_diagonal(self):
        pts = [(0, 0), (2, 1), (4, 2), (1, 3)]
        self.assertIsNotNone(ntil.find_triple(pts))

    def test_rle_parsing(self):
        size, pts = ntil.parse_rle("x = 4, y = 4\nb2o$o2bo$o2bo$b2o!\n")
        self.assertEqual(size, 4)
        self.assertEqual(len(pts), 8)
        self.assertIsNone(ntil.find_triple(pts))


class ConstantWeightCodes(unittest.TestCase):
    # Lines of the Fano plane: A(7,4,3) = 7.
    FANO = [sum(1 << i for i in line) for line in
            [(0, 1, 3), (1, 2, 4), (2, 3, 5), (3, 4, 6), (4, 5, 0), (5, 6, 1), (6, 0, 2)]]

    def test_fano_code_is_valid(self):
        self.assertEqual(cwc.check(self.FANO, 7, 4, 3), [])

    def test_rejects_duplicates_and_close_words(self):
        self.assertTrue(cwc.check(self.FANO + [self.FANO[0]], 7, 4, 3))
        self.assertTrue(cwc.check(self.FANO + [0b0000111], 7, 4, 3))

    def test_rejects_wrong_weight(self):
        self.assertTrue(cwc.check([0b1111000], 7, 4, 3))


class Ramsey(unittest.TestCase):
    @staticmethod
    def paley17():
        squares = {x * x % 17 for x in range(1, 17)}
        red = [sum(1 << v for v in range(17) if v != u and (v - u) % 17 in squares) for u in range(17)]
        full = (1 << 17) - 1
        blue = [full & ~red[u] & ~(1 << u) for u in range(17)]
        return red, blue

    def test_paley_17_has_no_4_cliques(self):
        red, blue = self.paley17()
        self.assertIsNone(ramsey.find_clique(red, 4))
        self.assertIsNone(ramsey.find_clique(blue, 4))

    def test_paley_17_has_triangles(self):
        red, _ = self.paley17()
        self.assertEqual(len(ramsey.find_clique(red, 3)), 3)


class NoFourOnACircle(unittest.TestCase):
    def test_catches_a_circle_and_a_line(self):
        self.assertIsNotNone(circle.find_bad([(0, 1), (1, 0), (2, 1), (1, 2)]))
        self.assertIsNotNone(circle.find_bad([(0, 0), (1, 1), (2, 2), (4, 4)]))

    def test_three_in_a_line_is_allowed(self):
        self.assertIsNone(circle.find_bad([(0, 0), (1, 0), (2, 0), (0, 1)]))


class DominatingSets(unittest.TestCase):
    def test_a_known_9x9_set_and_its_spoiled_copy(self):
        # From hexagon:2612.07591, 8 points (1-based there).
        pts = [(3, 4), (3, 6), (4, 3), (4, 5), (5, 5), (5, 7), (6, 4), (6, 6)]
        pts = [(x - 1, y - 1) for x, y in pts]
        self.assertEqual(cover.uncovered(9, pts), set())
        self.assertTrue(cover.uncovered(9, pts[1:]))


class ElasticStars(unittest.TestCase):
    STAR = ROOT / "results" / "elastic-stars" / "causal-c0.4639.txt"

    def test_committed_star_obeys_every_rule(self):
        report = elastic_star.solve(elastic_star.read(self.STAR))
        self.assertTrue(report["ok"], report)
        self.assertGreater(report["compactness"], 0.4639)

    def test_step_size_does_not_matter(self):
        terms = elastic_star.read(self.STAR)
        a, b = (elastic_star.solve(terms, steps=k)["compactness"] for k in (300, 1200))
        self.assertAlmostEqual(a, b, places=6)

    def test_rejects_a_star_that_breaks_a_rule_near_its_surface(self):
        coarse = [1.0, .912, -.001, .235, .035, .098, -1.648, .042, .010, -1.133, 1.233]
        terms = [(*t[:3], w) for t, w in zip(elastic_star.read(self.STAR), coarse)]
        self.assertFalse(elastic_star.solve(terms)["ok"])


class LearningJump(unittest.TestCase):
    def test_constants(self):
        point, size = learning_jump.jump_constants()
        self.assertAlmostEqual(point, learning_jump.JUMP, places=12)
        self.assertAlmostEqual(size, learning_jump.best_accuracy(point + 1e-9), places=6)

    def test_exact_elimination_follows_the_law(self):
        rng = learning_jump.np.random.default_rng(1)
        below = [learning_jump.determined(199, round(2.4 * 199), rng) for _ in range(4)]
        self.assertLess(max(below), 0.03)
        above = [learning_jump.determined(199, round(3.5 * 199), rng) for _ in range(6)]
        self.assertAlmostEqual(sum(above) / 6, learning_jump.best_accuracy(3.5), delta=0.04)


class CommittedResults(unittest.TestCase):
    """Every certificate in results/ must pass its checker."""

    def test_ntil_results(self):
        for f in sorted((ROOT / "results" / "ntil").glob("*.rle")):
            with self.subTest(file=f.name):
                n, k = (int(p[1:]) for p in f.name.split("-")[:2])
                report = ntil.check(f, n, k)
                self.assertTrue(report["valid"], report["problems"])

    def test_dominating_results(self):
        for f in sorted((ROOT / "results" / "dominating").glob("*.rle")):
            with self.subTest(file=f.name):
                n, k = (int(p[1:]) for p in f.name.split("-")[:2])
                report = cover.check(f, False, n, k)
                self.assertTrue(report["valid"], report["problems"])

    def test_lattices_give_fewer_than_n_points(self):
        rows = lattices.rows()
        top = max(r[1] for r in rows)
        best = lattices.bounds(top)
        self.assertEqual([n for n in range(16, top + 1) if best[n] >= n], [])
        rng = random.Random(2)
        for row in rows:
            with self.subTest(row=row):
                self.assertIsNone(lattices.check_row(row, 20, rng))

    def test_lattice_checker_notices_a_corner_that_is_too_small(self):
        rng = random.Random(3)
        self.assertIsNone(lattices.check_row((300, 300, 13, 23, 47), 400, rng))
        self.assertIsNotNone(lattices.check_row((300, 300, 13, 23, 0), 20000, rng))

    def test_magic_square_limits(self):
        for n, (limit, weight) in magic_limits.REASONS.items():
            with self.subTest(n=n):
                _, need, can = magic_limits.scores(n, limit, weight)
                self.assertGreater(need, can)
                # a square reaches the limit, so the same reason must fail one step higher
                _, need, can = magic_limits.scores(n, limit + 1, weight)
                self.assertLessEqual(need, can)

    def test_difference_set_results(self):
        rows = json.loads((ROOT / "results" / "difference-sets" / "ruled-out.json").read_text())
        self.assertEqual(len(rows), 8)
        for x in rows:
            with self.subTest(v=x["v"]):
                ok, why = diffset.check(x["v"], x["k"], x["lambda"], x["p"], x["q"], x["Q"])
                self.assertTrue(ok, why)

    def test_difference_set_orbit_results(self):
        rows = json.loads((ROOT / "results" / "difference-sets" / "orbits.json").read_text())
        self.assertEqual(len(rows), 26)
        self.assertEqual(sum(len(x["open_groups"]) for x in rows), 58)
        for x in rows:
            if x["nodes"] < 10**6:  # the rest: python verify/diffset_orbits.py --all
                with self.subTest(v=x["v"]):
                    ok, why = diffset_orbits.check(x["v"], x["k"], x["lambda"], x["m"], only=x["Q"])
                    self.assertIs(ok, True, why)

    def test_circle_results(self):
        for f in sorted((ROOT / "results" / "circle").glob("*.rle")):
            with self.subTest(file=f.name):
                n, k = (int(p[1:]) for p in f.name.split("-")[:2])
                report = circle.check(f, n, k)
                self.assertTrue(report["valid"], report["problems"])

    def test_cwc_results(self):
        for f in sorted((ROOT / "results" / "cwc").glob("*.hex")):
            with self.subTest(file=f.name):
                n, d, w, m = map(int, re.match(r"a(\d+)\.(\d+)\.(\d+)\.(\d+)", f.name).groups())
                words = cwc.read_code(f)
                self.assertEqual(len(words), m)
                self.assertEqual(cwc.check(words, n, d, w), [])

    def test_ramsey_results(self):
        for f in sorted((ROOT / "results" / "ramsey").glob("*.txt")):
            with self.subTest(file=f.name):
                r, s = map(int, re.match(r"r(\d+)_(\d+)", f.name).groups())
                rows = ramsey.read_matrix(f)
                n = len(rows)
                red = [sum(1 << j for j, c in enumerate(row) if c == "1") for row in rows]
                blue = [((1 << n) - 1) & ~red[i] & ~(1 << i) for i in range(n)]
                self.assertIsNone(ramsey.find_clique(red, r))
                self.assertIsNone(ramsey.find_clique(blue, s))


if __name__ == "__main__":
    unittest.main()
