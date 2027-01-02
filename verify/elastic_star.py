"""Check an elastic star: solve it from the material's energy function and test every rule.

    python verify/elastic_star.py results/elastic-stars/causal-c0.4639.txt

File format: a comment line, then one term per line, "a b c coefficient", meaning coefficient * E1^a E2^b E3^c,
where E1, E2, E3 are the elementary symmetric functions of z_i = n_i^2 - 1 and the n_i are the principal compressions.
Plain Python, no packages. Units: G = c = 1, and 4 pi is absorbed in the energy density.
"""
import math
import sys
from pathlib import Path


def read(path):
    terms = []
    for line in Path(path).read_text(encoding="utf8").splitlines():
        v = line.split("#")[0].split()
        if len(v) == 4:
            terms.append((int(v[0]), int(v[1]), int(v[2]), float(v[3])))
    return terms


def energy(terms, n):
    """rho, its gradient and its Hessian in (n1, n2, n3)."""
    z = [x * x - 1 for x in n]
    E = (sum(z), z[0] * z[1] + z[0] * z[2] + z[1] * z[2], z[0] * z[1] * z[2])
    # dE[k][i], with respect to z_i; second derivatives ddE[k][i][j] (zero for i = j)
    dE = ([1, 1, 1], [z[1] + z[2], z[0] + z[2], z[0] + z[1]], [z[1] * z[2], z[0] * z[2], z[0] * z[1]])
    other = lambda i, j: 3 - i - j
    rho, d, dd = 0.0, [0.0] * 3, [[0.0] * 3 for _ in range(3)]
    for a, b, c, w in terms:
        p = (a, b, c)
        pw = lambda q: math.prod(E[k] ** q[k] if q[k] >= 0 else 0.0 for k in range(3))
        rho += w * pw(p)
        for k in range(3):
            if p[k]:
                q = list(p); q[k] -= 1
                d[k] += w * p[k] * pw(q)
                for l in range(3):
                    if q[l]:
                        s = list(q); s[l] -= 1
                        dd[k][l] += w * p[k] * q[l] * pw(s)
    gz = [sum(d[k] * dE[k][i] for k in range(3)) for i in range(3)]
    hz = [[sum(dd[k][l] * dE[k][i] * dE[l][j] for k in range(3) for l in range(3))
           + (0 if i == j else d[1] + d[2] * z[other(i, j)]) for j in range(3)] for i in range(3)]
    g = [2 * n[i] * gz[i] for i in range(3)]
    h = [[4 * n[i] * n[j] * hz[i][j] + (2 * gz[i] if i == j else 0) for j in range(3)] for i in range(3)]
    return rho, g, h


def waves(terms, nr, nt, directions=90):
    """Smallest and largest squared wave speed over directions in the radial-tangential plane.

    The material is symmetric about the radial direction, so these cover all directions.
    Stiffness of an isotropic energy W(n1,n2,n3) in the deformation matrix F = diag(n):
      d2W/dF_ii dF_jj = W_ij,  d2W/dF_ij^2 = (n_i W_i - n_j W_j)/(n_i^2 - n_j^2),
      d2W/dF_ij dF_ji = (n_j W_i - n_i W_j)/(n_i^2 - n_j^2);  inertia of direction i: W_i / n_i.
    """
    n = [nr, nt, nt]
    rho, W, H = energy(terms, n)

    def pair(i, j):
        if abs(n[i] - n[j]) > 1e-6:
            s = n[i] ** 2 - n[j] ** 2
            return (n[i] * W[i] - n[j] * W[j]) / s, (n[j] * W[i] - n[i] * W[j]) / s
        m = H[i][i] - H[i][j]
        return (m + W[i] / n[i]) / 2, (m - W[i] / n[i]) / 2

    lo, hi = math.inf, -math.inf
    in_i = [W[i] / n[i] for i in range(3)]
    for t in range(directions + 1):
        c2, s2 = math.cos(math.pi / 2 * t / directions) ** 2, math.sin(math.pi / 2 * t / directions) ** 2
        a = (c2 * H[0][0] + s2 * pair(0, 1)[0]) / in_i[0]
        b = (s2 * H[1][1] + c2 * pair(0, 1)[0]) / in_i[1]
        k2 = c2 * s2 * (H[0][1] + pair(0, 1)[1]) ** 2 / (in_i[0] * in_i[1])
        r = math.sqrt((a - b) ** 2 / 4 + k2)
        out = (c2 * pair(0, 2)[0] + s2 * pair(1, 2)[0]) / in_i[2]
        lo, hi = min(lo, (a + b) / 2 - r, out), max(hi, (a + b) / 2 + r, out)
    return lo, hi


def solve(terms, steps=800, scale=1.3):
    """Integrate outwards from the centre, where n_i = 1, and record the extremes of every rule."""
    terms = [(a, b, c, w * scale) for a, b, c, w in terms]   # a change of units: compactness does not see it

    def state(r, s):
        m, a, b = s
        rho, g, h = energy(terms, [a, b, b])
        pr, pt = a * g[0] - rho, b * g[1] - rho
        f = 1 - 2 * m / r
        phi = (m + r ** 3 * pr) / (r * r * f)
        db = b / r * (a / b / math.sqrt(f) - 1)
        da = (2 * (pt - pr) / r - (rho + pr) * phi - 2 * (a * h[0][1] - g[1]) * db) / (a * h[0][0])
        return (r * r * rho, da, db), rho, pr, pt

    rho0, g0, h0 = energy(terms, [1.0, 1.0, 1.0])
    p0 = g0[0] - rho0
    # series at the centre: n_t = 1 + B r^2, n_r = 1 + (3B - rho0/3) r^2, B from the balance of forces
    P = lambda A, B: h0[0][0] * A + 2 * h0[0][1] * B - 2 * g0[0] * B
    Q = lambda A, B: h0[0][1] * A + (h0[1][1] + h0[1][2]) * B - g0[0] * (A + B)
    res = lambda B: 4 * P(3 * B - rho0 / 3, B) - 2 * Q(3 * B - rho0 / 3, B) + (rho0 + p0) * (rho0 / 3 + p0)
    B = -res(0.0) / (res(1.0) - res(0.0))
    r, top = 1 / 400, 1 / steps
    s = (rho0 * r ** 3 / 3, 1 + (3 * B - rho0 / 3) * r * r, 1 + B * r * r)
    rep = {"slowest": math.inf, "fastest": -math.inf, "pressure/energy": -math.inf, "least pressure": math.inf,
           "squeeze": (h0[0][0] + 2 * h0[0][1]) / 3 / g0[0]}
    while True:
        k1, rho, pr, pt = state(r, s)
        lo, hi = waves(terms, s[1], s[2])
        rep["slowest"], rep["fastest"] = min(rep["slowest"], lo), max(rep["fastest"], hi)
        rep["pressure/energy"] = max(rep["pressure/energy"], abs(pr) / rho, abs(pt) / rho)
        rep["least pressure"] = min(rep["least pressure"], pr, pt)
        if pr < 1e-11 or r > 3:
            break
        h = min(top, r / 8, top / 10 if pr < 0.1 else top)
        while True:
            move = lambda k, c: tuple(x + c * y for x, y in zip(s, k))
            k2 = state(r + h / 2, move(k1, h / 2))[0]
            k3 = state(r + h / 2, move(k2, h / 2))[0]
            k4 = state(r + h, move(k3, h))[0]
            new = tuple(x + h / 6 * (a + 2 * b + 2 * c + d) for x, a, b, c, d in zip(s, k1, k2, k3, k4))
            if state(r + h, new)[2] >= 0:
                break
            h /= 2                                  # would overshoot the surface
        s, r = new, r + h
    rep["compactness"] = s[0] / r
    rep["ok"] = (r <= 3 and rep["slowest"] > 0 and rep["fastest"] < 1 and rep["pressure/energy"] <= 1
                 and rep["least pressure"] >= 0 and rep["squeeze"] > 0)
    return rep


if __name__ == "__main__":
    good = True
    for path in sys.argv[1:]:
        rep = solve(read(path))
        good &= rep["ok"]
        print(f"{path}: {'VALID' if rep['ok'] else 'BREAKS A RULE'}, GM/(Rc^2) = {rep['compactness']:.6f}")
        print(f"  wave speed^2 between {rep['slowest']:.4f} and {rep['fastest']:.4f}; "
              f"largest pressure/energy {rep['pressure/energy']:.4f}; squeezing {rep['squeeze']:.3f}")
    sys.exit(0 if good else 1)
