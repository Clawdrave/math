"""The same two rules as verify/maxnumber.py, given to two exact solvers. For sizes with too many cases to list.

    python tools/magic_limit.py 16 539

Needs OR-tools. CP-SAT gets every number up to M and works out rule 2 itself. SCIP gets only the usable numbers."""
import sys

from ortools.linear_solver import pywraplp
from ortools.sat.python import cp_model


def factors(x):
    f, p = {}, 2
    while x > 1:
        while x % p == 0:
            f[p] = f.get(p, 0) + 1
            x //= p
        p += 1
    return f


def cp_sat(n, m, secs):
    f = {x: factors(x) for x in range(1, m + 1)}
    c = cp_model.CpModel()
    use = {x: c.NewBoolVar(str(x)) for x in f}
    c.Add(sum(use.values()) == n * n)
    for p in {p for g in f.values() for p in g}:
        c.Add(sum(f[x][p] * use[x] for x in f if p in f[x]) == n * c.NewIntVar(0, m, ""))
        on = c.NewBoolVar("")
        c.Add(sum(use[x] for x in f if p in f[x]) >= n * on)
        for x in f:
            if p in f[x]:
                c.AddImplication(use[x], on)
    s = cp_model.CpSolver()
    s.parameters.max_time_in_seconds = secs
    r = s.Solve(c)
    return {cp_model.INFEASIBLE: "impossible", cp_model.OPTIMAL: "not ruled out"}.get(r, "undecided")


def scip(n, m, secs):
    f = {x: factors(x) for x in range(1, m + 1)}
    f = {x: g for x, g in f.items() if all(m // p >= n for p in g)}
    s = pywraplp.Solver.CreateSolver("SCIP")
    s.SetTimeLimit(int(secs * 1000))
    use = {x: s.BoolVar(str(x)) for x in f}
    s.Add(sum(use.values()) == n * n)
    for p in {p for g in f.values() for p in g}:
        s.Add(sum(f[x][p] * use[x] for x in f if p in f[x]) == n * s.IntVar(0, m, ""))
    r = s.Solve()
    return {pywraplp.Solver.INFEASIBLE: "impossible", pywraplp.Solver.OPTIMAL: "not ruled out"}.get(r, "undecided")


if __name__ == "__main__":
    n, m = int(sys.argv[1]), int(sys.argv[2])
    print(f"{n} x {n} up to {m}: CP-SAT says {cp_sat(n, m, 90)}, SCIP says {scip(n, m, 90)}")
