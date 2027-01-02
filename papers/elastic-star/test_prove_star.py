"""Tests for prove_star.py: the error-bounded arithmetic against exact fractions, and the formulas against a program that shares no code."""
import random
import sys
import unittest
from fractions import Fraction as Q
from pathlib import Path

import prove_star as S
from prove_star import Ball, Dual, ONE, Slope

HERE = Path(__file__).resolve().parent
STAR = next(p for p in (HERE / "causal-c0.4639.txt", HERE.parent.parent / "results/elastic-stars/causal-c0.4639.txt") if p.exists())


def value(f, t):
    return sum(Q(c, ONE) * t ** k for k, c in enumerate(f.c))


class Arithmetic(unittest.TestCase):
    def setUp(self):
        self.rng = random.Random(7)

    def ball(self, positive=False, wide=False):
        """A random polynomial, widened by e, with one exact function inside it: the polynomial plus a constant."""
        r = self.rng
        c = [int(r.uniform(-1, 1) * 2.0 ** -k * ONE) for k in range(r.randint(1, 25))]
        if positive:
            c[0] = int(r.uniform(2.5, 4) * ONE)
        e = ONE >> r.choice([20, 60, 190])
        return Ball(c, e), Q(r.randint(-e, e), ONE)

    def inside(self, f, t, exact):
        self.assertLessEqual(abs(value(f, t) - exact), Q(f.e, ONE))

    def test_operations_enclose_the_exact_value(self):
        for _ in range(60):
            (f, df), (g, dg) = self.ball(), self.ball(positive=True)
            t = Q(self.rng.randint(0, 64), 64)
            x, y = value(f, t) + df, value(g, t) + dg
            self.inside(f + g, t, x + y)
            self.inside(f - g, t, x - y)
            self.inside(f * g, t, x * y)
            self.inside(f * Q(3, 7) + Q(1, 3), t, x * Q(3, 7) + Q(1, 3))
            self.inside(g.inv(), t, 1 / y)
            i = g.isqrt()                                    # 1/sqrt(y) lies between v - e and v + e
            v, e = value(i, t), Q(i.e, ONE)
            self.assertTrue((v + e) ** 2 * y >= 1 and (v - e <= 0 or (v - e) ** 2 * y <= 1))

    def test_halves(self):
        for _ in range(40):
            f, df = self.ball()
            t = Q(self.rng.randint(0, 64), 64)
            for k in (0, 1):
                self.inside(f.half(k), t, value(f, (k + t) / 2) + df)

    def test_bounds(self):
        for _ in range(40):
            f, df = self.ball()
            for k in range(33):
                x = (value(f, Q(k, 32)) + df) * ONE
                self.assertTrue(f.low() <= x <= f.high() and abs(x) <= f.size())

    def test_slope_and_dual(self):
        Slope.s = Ball([0, ONE // 32])
        for _ in range(25):
            (f, _), (g, _) = self.ball(), self.ball()
            t = Q(self.rng.randint(1, 64), 64)
            s, f, g = t / 32, Ball(f.c), Ball(g.c)
            x, y = 1 + s * value(f, t), Q(5, 2) + s * value(g, t)
            X, Y = Slope(1, f), Slope(Q(5, 2), g)
            for z, exact in ((X * Y, x * y), (X + Y, x + y), (Y.inv(), 1 / y)):
                self.inside(z.x1, t, (exact - z.x0) / s)
            w = X.isqrt()
            w1, e = value(w.x1, t), Q(w.x1.e, ONE)
            self.assertTrue((1 + s * (w1 + e)) ** 2 * x >= 1 >= (1 + s * (w1 - e)) ** 2 * x)
            one, zero = Ball([ONE]), Ball([0])
            p = Dual(Ball([2 * ONE]), [one, zero, zero])
            self.inside(p.inv().d[0], t, Q(-1, 4))
            self.inside((p * p).d[0], t, 4)


class Formulas(unittest.TestCase):
    """The right-hand sides and the rules for waves, against verify/elastic_star.py, which works from n_r, n_t and samples directions."""

    def test_against_the_other_checker(self):
        for up in (HERE, HERE.parent.parent / "verify"):
            sys.path.insert(0, str(up))
        import elastic_star as E
        terms, plain = S.read(STAR), E.read(STAR)
        f = lambda b: value(b, 0).__float__()
        rng = random.Random(3)
        agree = [0, 0]
        for _ in range(400):
            a, b = rng.uniform(0.75, 1.05), rng.uniform(0.95, 1.25)
            A, B = Ball.of(Q(a)), Ball.of(Q(b))
            M = S.matter(terms, A, B)
            rho, g, h = E.energy(plain, [a, b, b])
            for mine, his in ((M["rho"], rho), (2 * A * M["z0"], g[0]), (2 * B * M["z1"], g[1]),
                              (4 * A * A * M["z00"] + 2 * M["z0"], h[0][0]), (4 * A * B * M["z01"], h[0][1]),
                              (4 * B * B * M["z11"] + 2 * M["z1"], h[1][1]), (4 * B * B * M["z12"], h[1][2])):
                self.assertAlmostEqual(f(mine), his, places=9)
            if min(g) <= 0:
                continue
            lo, hi = E.waves(plain, a, b, directions=400)
            if min(abs(lo), abs(1 - hi)) < 1e-4:
                continue                                     # too close for a sampled check to decide
            try:
                S.check_piece(terms, Ball([0]), [Ball([0]), A, B], {}, False)
                ok = True
            except S.Broken as why:
                if "wave" not in str(why):
                    continue                                 # another rule broke first
                ok = False
            self.assertEqual(ok, lo > 0 and hi < 1, (a, b, lo, hi))
            agree[ok] += 1
        self.assertTrue(min(agree) > 20, agree)               # both outcomes were really tested


if __name__ == "__main__":
    unittest.main()
