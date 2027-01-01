"""Checks for "Why the cube flies". Needs only Python.

    python papers/moving-portals/check.py

The springy cube is a row of small weights joined by springs. Orange moves down at speed v
and blue is fixed. Lengths are measured through the opening, and everything else is Newton's laws.
"""

import math
import random


def chain(rule="relative", v=1.0, n=24, stop=None, extra=0.6, dt=2e-5):
    """Send the cube through and return (exit speed, final length, worst stretch).

    rule "relative": a piece keeps its speed relative to the portal.
    rule "plop":     a piece comes out with the speed it had in the room.
    stop:            orange stops once this fraction of the cube is through.
    """
    gap = 1.0 / (n - 1)
    mass, k, damp = 1.0 / n, 4000.0 * (n - 1), 40.0 * (n - 1) / n
    pos, vel, out = [i * gap for i in range(n)], [0.0] * n, [False] * n
    height, speed, t, end, worst = 1.05, v, 0.0, 9.0, 0.0
    while t < end:
        if stop is not None and sum(out) >= stop * n:
            speed = 0.0
        height -= speed * dt
        s = [p if o else p - height for p, o in zip(pos, out)]
        r = [u if o else u + speed for u, o in zip(vel, out)]
        force = [0.0] * n
        for i in range(n - 1):
            stretch = s[i + 1] - s[i] - gap
            f = k * stretch + damp * (r[i + 1] - r[i])
            worst = max(worst, abs(stretch) / gap)
            force[i] += f
            force[i + 1] -= f
        for i in range(n):
            vel[i] += force[i] / mass * dt
            if i == 0 and not out[0] and pos[0] <= 0 and vel[0] < 0:
                vel[0] = 0.0  # the pedestal holds the cube up
            pos[i] += vel[i] * dt
            if not out[i] and pos[i] >= height:
                out[i] = True
                pos[i] -= height
                if rule == "relative":
                    vel[i] += speed
        t += dt
        if all(out) and end == 9.0:
            end = t + extra
    assert all(out), "the cube did not get through"
    return sum(vel) / n, pos[-1] - pos[0], worst


def relativity(cases=2000):
    """Largest mismatch over random speeds and sizes (c = 1)."""
    rng, worst = random.Random(1), 0.0
    for _ in range(cases):
        v, h = rng.uniform(0.01, 0.99), rng.uniform(0.1, 5)
        g = 1 / math.sqrt(1 - v * v)
        for z in (0, -h / 3, -h):  # orange passes height z at room time -z/v
            t = -z / v
            worst = max(worst, abs(g * (z + v * t)), abs(g * (t + v * z) - t / g))
        worst = max(worst, abs(v * (h / v) / g - h / g))  # length on the way out
        worst = max(worst, abs(1 + (g * g - 1) - (g * g - g + g)))  # energy: cube + work = mouths + cube
        d = rng.uniform(1, 9)  # the time loop opens before the portals meet
        t = d / ((1 - 1 / g) + v)
        worst = max(worst, abs((d - v * t) - t * (1 - 1 / g)))
        assert t < d / v
    return worst


def main():
    for v in (1.0, 2.5):
        w, length, stretch = chain(v=v)
        print(f"piston at {v}: cube leaves at {w:.4f}, length {length:.4f}, worst stretch {stretch:.2%}")
        assert abs(w - v) < 0.002 * v and abs(length - 1) < 0.001
    for f in (0.25, 0.5, 0.75):
        w, _, _ = chain(stop=f)
        print(f"piston stops at {f:.0%}: cube leaves at {w:.4f}")
        assert abs(w - f) < 0.002
    for n in (12, 24, 48):
        w, _, _ = chain("plop", n=n)
        print(f"plop rule forced on a stiff cube of {n} pieces: it still leaves at {w:.3f}")
        assert 0.9 < w < 1.05
    worst = relativity()
    print(f"relativity formulas: largest mismatch {worst:.1e}")
    assert worst < 1e-9


if __name__ == "__main__":
    main()
