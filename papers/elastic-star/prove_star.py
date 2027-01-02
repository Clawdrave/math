"""Prove, with guaranteed error bounds, that an elastic star has GM/(Rc^2) > 0.4638 and obeys every rule at every depth.

    python prove_star.py causal-c0.4639.txt

Plain Python, whole-number arithmetic only: no floating point enters the proof.

UNITS  G = c = 1, and 4 pi is absorbed in the energy density.
STAR   s = r^2, mu = m/r^3, a = radial compression, b = tangential compression. With q = 1/sqrt(1 - 2 mu s),
         2s mu' = rho - 3 mu        (primes are derivatives in s)
         2s b'  = a q - b
         2s a'  = [2(pt - pr) - (rho + pr)(mu + pr) s q^2 - 2(a W01 - W1)(a q - b)] / (a W00)
METHOD On each piece the computer writes down a polynomial close to the solution, bounds how badly it fails the equations
       (the defect), bounds how fast an error can grow (a logarithmic norm), and so encloses the true solution.
"""
import sys
from fractions import Fraction
from math import isqrt
from pathlib import Path

P = 200                     # numbers are whole multiples of 2^-P
ONE = 1 << P
DEG = 24                    # degree of the polynomials


def up(x):                  # x / 2^P, rounded up
    return -((-x) >> P)


class Ball:
    """Every continuous function f on 0 <= t <= 1 with |f(t) - sum c_k t^k| <= e. All entries count units of 2^-P."""
    __slots__ = ("c", "e")
    deg = DEG               # products are cut at this degree, and what is cut goes into e

    def __init__(self, c, e=0):
        self.c, self.e = c, e

    @staticmethod
    def of(x):              # a rational constant
        x = Fraction(x) * ONE
        n = x.numerator // x.denominator
        return Ball([n], 0 if n == x else 1)

    def norm(self):         # bound for the polynomial part
        return sum(map(abs, self.c))

    def __add__(self, o):
        if not isinstance(o, Ball):
            o = Ball.of(o)
        p, q = (self.c, o.c) if len(self.c) >= len(o.c) else (o.c, self.c)
        return Ball([x + y for x, y in zip(p, q)] + p[len(q):], self.e + o.e)

    __radd__ = __add__

    def __neg__(self):
        return Ball([-x for x in self.c], self.e)

    def __sub__(self, o):
        return self + (-o)

    def __rsub__(self, o):
        return -self + o

    def __mul__(self, o):
        if isinstance(o, int):
            return Ball([x * o for x in self.c], self.e * abs(o))
        if not isinstance(o, Ball):
            o = Ball.of(o)
        p, q = self.c, o.c
        full = [0] * (len(p) + len(q) - 1)
        for i, x in enumerate(p):
            if x:
                for j, y in enumerate(q):
                    full[i + j] += x * y
        keep = [x >> P for x in full[:Ball.deg + 1]]                      # each is off by less than one unit
        cut = sum(map(abs, full[Ball.deg + 1:]))
        err = cut + self.norm() * o.e + o.norm() * self.e + self.e * o.e
        return Ball(keep, up(err) + len(keep))

    __rmul__ = __mul__

    def inv(self):
        """1/f: guess a polynomial g, then |1/f - g| <= |g| h/(1-h) where h bounds 1 - f g."""
        if self.c[0] == 0:
            raise ArithmeticError("division by something that may vanish")
        g = Ball([(ONE << P) // self.c[0]])
        f = Ball(self.c)
        for _ in range(7):
            g = Ball((g * (2 - f * g)).c)
        r = 1 - self * g
        h = r.norm() + r.e
        if h >= ONE:
            raise ArithmeticError("division by something that may vanish")
        return Ball(g.c, g.norm() * h // (ONE - h) + 1)

    def isqrt(self):
        """1/sqrt(f): guess g > 0, then |1/sqrt(f) - g| <= |g| h/(1-h) where h bounds 1 - f g^2."""
        if self.c[0] <= 0:
            raise ArithmeticError("root of something that may be negative")
        g = Ball([(ONE << P) // isqrt(self.c[0] << P)])
        f = Ball(self.c)
        for _ in range(7):
            g = Ball([x >> 1 for x in (g * (3 - f * (g * g))).c])
        r = 1 - self * (g * g)
        h = r.norm() + r.e
        if h >= ONE or g.c[0] <= 0:
            raise ArithmeticError("root of something that may be negative")
        return Ball(g.c, g.norm() * h // (ONE - h) + 1)

    def at(self, k, n):     # lower and upper bound at t = k/n
        v = Fraction(0)
        for x in reversed(self.c):
            v = v * Fraction(k, n) + x
        return v.__floor__() - self.e, v.__ceil__() + self.e

    def low(self, parts=(1, 8, 64, 512)):
        """A lower bound on 0 <= t <= 1. Cut the interval into n parts; on each, f >= f(middle) - (half width) max|f'|."""
        slope = sum(k * abs(x) for k, x in enumerate(self.c))
        for n in parts:
            worst = min(self.at(2 * k + 1, 2 * n)[0] for k in range(n)) - slope // (2 * n) - 1
            if worst > 0:
                break
        return worst

    def half(self, k):
        """The same function on the first (k = 0) or second (k = 1) half, stretched to 0 <= t <= 1: f((k + t)/2)."""
        d = len(self.c) - 1
        c = [x << (d - j) for j, x in enumerate(self.c)]                  # 2^d times the coefficients of f(t/2), exactly
        if k:                                                             # then t -> t + 1, exactly
            for i in range(d):
                for j in range(d - 1, i - 1, -1):
                    c[j] += c[j + 1]
        return Ball([x >> d for x in c], self.e + d + 1)

    def size(self):         # bound for |f|
        return self.norm() + self.e

    def high(self):         # upper bound for f, using |t| <= 1
        return self.c[0] + sum(map(abs, self.c[1:])) + self.e


class Dual:
    """A value together with its derivatives with respect to mu, a and b."""
    __slots__ = ("v", "d")

    def __init__(self, v, d):
        self.v, self.d = v, d

    def __add__(self, o):
        return Dual(self.v + o.v, [x + y for x, y in zip(self.d, o.d)]) if isinstance(o, Dual) else Dual(self.v + o, self.d)

    __radd__ = __add__

    def __neg__(self):
        return Dual(-self.v, [-x for x in self.d])

    def __sub__(self, o):
        return self + (-o)

    def __rsub__(self, o):
        return -self + o

    def __mul__(self, o):
        if isinstance(o, Dual):
            return Dual(self.v * o.v, [x * o.v + self.v * y for x, y in zip(self.d, o.d)])
        return Dual(self.v * o, [x * o for x in self.d])

    __rmul__ = __mul__

    def inv(self):
        i = self.v.inv()
        k = -(i * i)
        return Dual(i, [x * k for x in self.d])

    def isqrt(self):
        i = self.v.isqrt()
        k = i * i * i * Fraction(-1, 2)
        return Dual(i, [x * k for x in self.d])


class Slope:
    """x0 + s x1 with x0 an exact fraction. Used at the centre, where the equations have to be divided by s exactly."""
    __slots__ = ("x0", "x1")
    s = None

    def __init__(self, x0, x1):
        self.x0, self.x1 = Fraction(x0), x1

    def __add__(self, o):
        return Slope(self.x0 + o.x0, self.x1 + o.x1) if isinstance(o, Slope) else Slope(self.x0 + o, self.x1)

    __radd__ = __add__

    def __neg__(self):
        return Slope(-self.x0, -self.x1)

    def __sub__(self, o):
        return self + (-o)

    def __rsub__(self, o):
        return -self + o

    def __mul__(self, o):
        if isinstance(o, Slope):
            return Slope(self.x0 * o.x0, self.x1 * o.x0 + o.x1 * self.x0 + Slope.s * (self.x1 * o.x1))
        return Slope(self.x0 * o, self.x1 * o)

    __rmul__ = __mul__

    def inv(self):
        return Slope(1 / self.x0, -(self.x1 * ((self.x0 + Slope.s * self.x1) * self.x0).inv()))

    def isqrt(self):        # only for x0 = 1:  1/w - 1 = -s x1 / (w (1 + w)),  w = sqrt(1 + s x1)
        assert self.x0 == 1
        i = (1 + Slope.s * self.x1).isqrt()
        return Slope(1, -(self.x1 * i * (i * (1 + i).inv())))


def read(path):
    terms = []
    for line in Path(path).read_text(encoding="utf8").splitlines():
        v = line.split("#")[0].split()
        if len(v) == 4:
            terms.append((int(v[0]), int(v[1]), int(v[2]), Fraction(v[3])))
    return terms


def matter(terms, a, b):
    """The energy density at compressions (a, b, b) and its first and second derivatives, written with z = n^2 - 1."""
    x, y = a * a - 1, b * b - 1
    E = (x + 2 * y, y * (2 * x + y), x * y * y)
    power = [[1, e] for e in E]
    for p, e in zip(power, E):
        for _ in range(3):
            p.append(p[-1] * e)

    def part(*wrt):         # derivative of rho(E1,E2,E3) with respect to the listed E's
        total = 0
        for a_, b_, c_, w in terms:
            p = [a_, b_, c_]
            for k in wrt:
                w = w * p[k]
                p[k] -= 1
            if w:
                t = w
                for k in range(3):
                    if p[k]:
                        t = power[k][p[k]] * t
                total = total + t
        return total

    D = [part(0), part(1), part(2)]
    DD = [[part(k, l) for l in range(3)] for k in range(3)]
    e0 = (1, 2 * y, y * y)                  # dE/dz0
    e1 = (1, x + y, x * y)                  # dE/dz1
    dot = lambda u, v: sum((DD[k][l] * u[k] * v[l] for k in range(3) for l in range(3) if not is_zero(DD[k][l])), 0)
    z0 = D[0] + D[1] * e0[1] + D[2] * e0[2]
    z1 = D[0] + D[1] * e1[1] + D[2] * e1[2]
    return dict(x=x, y=y, rho=part(), D2=D[1], D3=D[2], z0=z0, z1=z1, z00=dot(e0, e0),
                z01=dot(e0, e1) + D[1] + D[2] * y, z11=dot(e1, e1), z12=dot(e1, e1) + D[1] + D[2] * x)


def is_zero(x):
    return isinstance(x, (int, Fraction)) and x == 0


def equations(terms, s, mu, a, b):
    """The right-hand sides G with 2s (mu, a, b)' = G, and the matter quantities."""
    M = matter(terms, a, b)
    A2, B2 = M["x"] + 1, M["y"] + 1         # a^2, b^2
    pr, pt = 2 * A2 * M["z0"] - M["rho"], 2 * B2 * M["z1"] - M["rho"]
    q = (1 - 2 * s * mu).isqrt()
    gb = a * q - b
    top = 2 * (pt - pr) - (M["rho"] + pr) * (mu + pr) * s * (q * q) - 2 * b * (4 * A2 * M["z01"] - 2 * M["z1"]) * gb
    ga = top * (a * (4 * A2 * M["z00"] + 2 * M["z0"])).inv()
    M.update(pr=pr, pt=pt, A2=A2, B2=B2)
    return (M["rho"] - 3 * mu, ga, gb), M


WEIGHT = (2, 1, 1)          # errors are measured by max(|d mu|/2, |d a|, |d b|)


def growth(J):
    """Upper bound, over the piece, for the logarithmic norm of the 3x3 matrix J (entries are Balls)."""
    return max(J[i][i].high() + sum(-(-J[i][j].size() * WEIGHT[j] // WEIGHT[i]) for j in range(3) if j != i) for i in range(3))


def jacobian(terms, s, u):
    o, l = Ball([0]), Ball([ONE])
    duals = [Dual(x, [l if i == j else o for j in range(3)]) for i, x in enumerate(u)]
    zero = [o, o, o]
    G, _ = equations(terms, Dual(s, zero), *duals)
    return [g.d for g in G]


def widen(u, y):            # allow for an error of size y
    return [Ball(x.c, x.e + w * y) for x, w in zip(u, WEIGHT)]


class Broken(Exception):
    pass


def check_rules(terms, s, u, worst, need_pressure=True, depth=10):
    """Prove every rule on this piece, cutting it in half as often as needed. 'worst' records the smallest margins."""
    try:
        found = {}
        check_piece(terms, s, u, found, need_pressure)
    except (Broken, ArithmeticError):
        if depth == 0:
            raise
        for k in (0, 1):
            check_rules(terms, s.half(k), [x.half(k) for x in u], worst, need_pressure, depth - 1)
    else:
        for name, v in found.items():
            worst[name] = min(worst.get(name, v), v)


def check_piece(terms, s, u, worst, need_pressure):
    mu, a, b = u
    M = matter(terms, a, b)
    A2, B2, x, y, D2, D3 = M["x"] + 1, M["y"] + 1, M["x"], M["y"], M["D2"], M["D3"]
    rho, pr, pt = M["rho"], 2 * A2 * M["z0"] - M["rho"], 2 * B2 * M["z1"] - M["rho"]
    I0, I1 = 2 * M["z0"], 2 * M["z1"]                                   # inertia W_i / n_i
    L0, L1 = 4 * A2 * M["z00"] + I0, 4 * B2 * M["z11"] + I1             # stiffness against stretching: W_00, W_11
    S01 = 2 * (M["z0"] - B2 * (D2 + D3 * y))                            # stiffness against shearing
    S12 = 2 * (M["z1"] - B2 * (D2 + D3 * x))
    # coupling K = W_01 + S'_01 = a b k
    k = 4 * M["z01"] - 2 * (D2 + D3 * y)
    K2 = A2 * B2 * k * k

    def demand(name, f, scale=None):
        v = f.low()
        if v <= 0:
            raise Broken(name)
        v = Fraction(v, ONE if scale is None else scale.high())
        worst[name] = min(worst.get(name, v), v)
        return v

    demand("a > 0", a), demand("b > 0", b), demand("1 - 2m/r > 0", 1 - 2 * s * mu)
    demand("energy density > 0", rho)
    demand("radial pressure < energy", rho - pr, rho), demand("tangential pressure < energy", rho - pt, rho)
    demand("tangential pressure > 0", pt)
    if need_pressure:
        demand("radial pressure > 0", pr)
    demand("inertia 0", I0), demand("inertia 1", I1)
    # slower than light along the axes
    u1, u2, v1, v2 = I0 - L0, I0 - S01, I1 - S01, I1 - L1
    demand("light - radial push wave", u1, I0), demand("light - radial shake wave", v1, I1)
    demand("light - sideways push wave", v2, I1), demand("light - sideways shake wave", u2, I0)
    demand("light - sideways twist wave", I1 - S12, I1)
    # real speeds along the axes
    demand("radial push wave", L0, I0), demand("radial shake wave", S01, I1), demand("sideways push wave", L1, I1)
    demand("sideways twist wave", S12, I1)
    # slanted directions: K^2 < (sqrt(p) + sqrt(q))^2, proved as K^2 < p + q + 2 sqrt(p q)
    def slanted(name, p, q_):
        pq = p * q_
        root = Ball([isqrt(max(0, pq.low()) << P)])                     # at most sqrt(p q)
        demand(name, p + q_ + 2 * root - K2, I0 * I1)
    slanted("light - slanted waves", u1 * v2, u2 * v1)
    slanted("slanted waves", L0 * L1, S01 * S01)


def centre(terms, t0, worst):
    """Near the centre u = (rho0/3, 1, 1) + s v. Solve for v as a power series in s on 0 <= s <= t0 and enclose the truth."""
    S = Ball([0, int(t0 * ONE)])
    Slope.s = S
    rho0 = sum(w for a_, b_, c_, w in terms if a_ == b_ == c_ == 0)
    d1 = sum(w for a_, b_, c_, w in terms if (a_, b_, c_) == (1, 0, 0))
    start = (rho0 / 3, Fraction(1), Fraction(1))
    hat = lambda v: equations(terms, Slope(0, Ball([ONE])), *(Slope(x0, x) for x0, x in zip(start, v)))[0]
    v = [Ball([0]) for _ in range(3)]
    for k in range(DEG + 1):                                            # find the coefficients one by one (only a guess)
        Ball.deg = k
        G = hat([Ball(x.c + [0] * (k + 1 - len(x.c))) for x in v])
        L = [Fraction((g.x1.c + [0] * (k + 1))[k]) for g in G]
        n = 2 * k + 2                                                   # (n - M0) v_k = L with M0 = [[-3,2d,4d],[0,-2,2],[0,1,-1]]
        det = (n + 2) * (n + 1) - 2
        va, vb = ((n + 1) * L[1] + 2 * L[2]) / det, (L[1] + (n + 2) * L[2]) / det
        vm = (L[0] + 2 * d1 * va + 4 * d1 * vb) / (n + 3)
        for x, new in zip(v, (vm, va, vb)):
            x.c = (x.c + [0] * (k + 1 - len(x.c)))[:k] + [int(new)]
    Ball.deg = DEG
    G = hat(v)
    assert all(g.x0 == 0 for g in G)                                    # exact: the equations balance at the centre
    dv = [Ball([k * x for k, x in enumerate(f.c)]) for f in v]          # s v'
    defect = [g.x1 - 2 * f - 2 * d for g, f, d in zip(G, v, dv)]
    delta = max(-(-d.size() // w) for d, w in zip(defect, WEIGHT))
    R = ONE >> 30                                                       # assumed bound on the error of v
    J = jacobian(terms, S, [x0 + S * f for x0, f in zip(start, widen(v, R))])
    kappa = 2 * ONE - growth(J)                                         # errors of v shrink at this rate
    if kappa <= 0:
        raise Broken("the centre piece is too long")
    err = delta * ONE // kappa + 1
    assert err < R
    u = [x0 + S * f for x0, f in zip(start, widen(v, err))]
    check_rules(terms, S, u, worst)
    gap = widen(v, err)[2] - widen(v, err)[1]                           # (b - a)/s
    if gap.low() <= 0:
        raise Broken("b > a near the centre")
    return [Fraction(x.at(1, 1)[0] + x.at(1, 1)[1], 2) for x in u], max(-(-(x.e + 1) // w) for x, w in zip(u, WEIGHT))


def prove(terms, first=Fraction(1, 32), log=None):
    worst = {}
    value, err = centre(terms, first, worst)
    value = [int(x) for x in value]
    err += 2
    s, step, pieces = first, Fraction(1, 32), 1
    R = ONE >> 30                                                       # errors are assumed below this, and shown to be
    total = Fraction(0)
    while True:
        S = Ball([int(s * ONE), int(step * ONE)])
        try:
            u = [Ball([x]) for x in value]
            for k in range(DEG):                                        # Taylor coefficients, one degree at a time (only a guess)
                Ball.deg = k
                G, _ = equations(terms, S, *u)
                f = (2 * S).inv() * step
                for x, g in zip(u, G):
                    x.c = x.c + [(g * f).c[k] // (k + 1) if len((g * f).c) > k else 0]
            Ball.deg = DEG
            G, M = equations(terms, S, *u)
            f = (2 * S).inv() * step
            defect = [g * f - Ball([k * x for k, x in enumerate(p.c)][1:]) for g, p in zip(G, u)]
            delta = max(-(-d.size() // w) for d, w in zip(defect, WEIGHT))
            J = jacobian(terms, S, widen(u, R))
            lam = max(0, growth([[g * f for g in row] for row in J]))
            if lam > ONE or delta > ONE >> 110:
                raise Broken("step too long")
            new = up((err + delta) * (ONE + lam + up(lam * lam)))       # y' <= lam y + delta, and exp(x) <= 1 + x + x^2
            if new >= R:
                raise SystemExit("error bound too large")
            box = widen(u, new)
            end_low, end_high = (2 * (box[1] * box[1]) * matter(terms, box[1], box[2])["z0"] - matter(terms, box[1], box[2])["rho"]).at(1, 1)
            if end_low <= 0:                                            # the surface may lie in this piece
                if end_high >= 0 or step > Fraction(1, 1 << 24):
                    raise Broken("close in on the surface")
                check_rules(terms, S, box, worst, need_pressure=False)
                if (box[2] - box[1]).low() <= 0:
                    raise Broken("b > a")
                C = S * box[0]
                return dict(C=(Fraction(C.c[0] - sum(map(abs, C.c[1:])) - C.e, ONE), Fraction(C.high(), ONE)), s=(s, s + step),
                            pieces=pieces + 1, error=Fraction(new, ONE), worst=worst, growth=total)
            check_rules(terms, S, box, worst)
            if (box[2] - box[1]).low() <= 0:
                raise Broken("b > a")
        except (Broken, ArithmeticError) as why:
            step /= 2
            if step < Fraction(1, 1 << 40):
                raise SystemExit(f"FAILED at s = {float(s):.6f}: {why}")
            continue
        value = [int(sum(x.c)) for x in u]
        err, s, pieces, total = new + 1, s + step, pieces + 1, total + Fraction(lam, ONE)
        if log:
            log(f"s {float(s):.5f} step {float(step):.1e} defect 2^{delta.bit_length() - P} growth {float(total):.1f} error 2^{err.bit_length() - P}")
        if step < Fraction(1, 32) and (s / step).denominator == 1 and (s / step).numerator % 2 == 0:
            step *= 2


if __name__ == "__main__":
    terms = read(sys.argv[1])
    out = prove(terms, log=print if "-v" in sys.argv else None)
    lo, hi = out["C"]
    print(f"PROVED: {float(lo):.9f} <= GM/(Rc^2) <= {float(hi):.9f}   ({out['pieces']} pieces, error below {float(out['error']):.1e})")
    for name, v in out["worst"].items():
        print(f"  {name:32s} margin at least {float(v):.5f}")
    print("  and b > a at every depth except the centre, where a = b = 1")
