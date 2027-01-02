"""Find a fence like fence.json. Needs numpy. Nothing here has to be trusted: check_fence.py decides.

    python find_fence.py 0.4653 5 new-fence.json      ceiling, degree, output file

The fence is P = F(M,x) = (C-M) pi(M,x), where M = m/r is called w in the paper. Its three inequalities are made as
strict as possible on sample points by a sequence of linear programs. Then a dense grid looks for leaks,
the worst ones become new sample points, and the search repeats.
"""
import json, sys, time
import numpy as np
from numpy.polynomial import chebyshev as Ch, polynomial as Po

def linprog(c, A, b, steps=60):
    """min c.v subject to A v <= b, by a primal-dual interior point method."""
    m, n = A.shape; v = np.zeros(n); s = np.maximum(b, 1.); l = np.ones(m)
    for _ in range(steps):
        rp, rd, mu = A@v+s-b, A.T@l+c, s@l/m
        if mu < 1e-10 and abs(rp).max() < 1e-9 and abs(rd).max() < 1e-8: break
        H = (A*(l/s)[:, None]).T@A; H[np.diag_indices(n)] += 1e-13*np.trace(H)/n; G = np.linalg.cholesky(H)
        def solve(r):
            dv = np.linalg.solve(G.T, np.linalg.solve(G, -rd-A.T@((l*rp-r)/s))); ds = -rp-A@dv
            return dv, ds, (-r-l*ds)/s
        room = lambda a, d: min(1., .99*np.min(np.where(d < 0, -a/np.where(d < 0, d, -1), np.inf)))
        dv, ds, dl = solve(s*l); far = (s+room(s, ds)*ds)@(l+room(l, dl)*dl)/m
        dv, ds, dl = solve(s*l+ds*dl-(far/mu)**3*mu); p, q = room(s, ds), room(l, dl)
        v, s, l = v+p*dv, s+p*ds, l+q*dl
    return v

class Fence:
    def __init__(self, C, deg): self.C, self.deg, self.ix = C, deg, [(i, j) for i in range(deg+1) for j in range(deg+1-i)]
    def basis(self, M, x):                      # F and its two derivatives as linear functions of the coefficients
        C, E = self.C, np.eye(self.deg+1); T = lambda t: [Ch.chebval(t, e) for e in E]; d = lambda t: [Ch.chebval(t, Ch.chebder(e))+0*t for e in E]
        a, b, da, db = T(2*M/C-1), T(x/C-1), d(2*M/C-1), d(x/C-1); w = C-M
        return [np.array(k).T for k in ([w*a[i]*b[j] for i, j in self.ix], [(w*da[i]*2/C-a[i])*b[j] for i, j in self.ix], [w*a[i]*db[j]/C for i, j in self.ix])]
    def monomials(self, v, digits):
        n = self.deg+1; A = np.zeros((n, n))
        def powers(k, s):
            r = np.zeros(1)
            for a in Ch.cheb2poly(np.eye(n)[k])[::-1]: r = Po.polyadd(Po.polymul(r, [-1, s]), [a])
            return np.pad(r, (0, n))[:n]
        for (i, j), c in zip(self.ix, v): A += c*np.outer(powers(i, 2/self.C), powers(j, 1/self.C))
        return [[i, j, '%.*f' % (digits, A[i, j])] for i, j in self.ix]

def grid(C, n1, n2):
    a, h = [(1-np.cos(np.linspace(0, np.pi, n)))/2 for n in (n1, n2)]
    M, h = np.meshgrid(np.minimum(C*a, C-1e-9), h); return M.ravel(), (2*M*h).ravel()

def rules(M, x, P, FM, Fx):
    """The three quantities that must be negative, with their derivatives in P, F_M and F_x."""
    f = 1-2*M; g = (M+P)/f; k = 2-x/f; y = x+M+P; R = np.sqrt(P*P+2*y*y/f); out = [(-(g+FM+Fx*k), -1/f, 0*M-1, -k)]
    size = .002+np.maximum(P, 0)+M              # the natural size of the rates near the centre
    for D, dD in ((P, 0*P+1), (np.maximum((R-P)/2, P), np.where((R-P)/2 < P, 1, ((P+2*y/f)/R-1)/2))):
        m, z = D-M, 2*D-x-x*(D+P)/f
        out.append([q/size for q in (2*D-(D+P)*g-FM*m-Fx*z, (2-g-FM-Fx*k)*dD-g-(D+P)/f+Fx*x/f, -m, -z)])
    return out

def improve(C, deg, v, seconds, low=.002):
    F = Fence(C, deg); M, x = grid(C, 50, 26); Md, xd = grid(C, 241, 121); dense = F.basis(Md, xd); start = time.time(); reach = .1; best = (9, v)
    worst = lambda B, M, x, v: np.maximum(np.max([q[0] for q in rules(M, x, *[b@v for b in B])], 0), low-(B[0]@v)/(C-M))
    while time.time()-start < seconds:
        B = F.basis(M, x); q = rules(M, x, *[b@v for b in B]); now = worst(B, M, x, v).max(); pi = B[0]/(C-M)[:, None]
        A = np.vstack([sum(d[:, None]*b for d, b in zip(r[1:], B)) for r in q]+[-pi]); b = np.concatenate([-r[0] for r in q]+[pi@v-low])
        step = B[0][::4]; A = np.block([[A, -np.ones((len(A), 1))], [step, np.zeros((len(step), 1))], [-step, np.zeros((len(step), 1))]])
        try: d = linprog(np.eye(len(v)+1)[-1], A, np.concatenate([b, np.full(2*len(step), reach)]))
        except np.linalg.LinAlgError: reach /= 2; continue
        hope, got = now-d[-1], now-worst(B, M, x, v+d[:-1]).max()
        if got > 0: v = v+d[:-1]
        reach = min(1.6*reach, .3) if got > hope/2 else .35*reach
        if hope < 1e-4 or reach < 1e-6 or 0 < got < 2e-4:
            e = worst(dense, Md, xd, v); now -= max(got, 0)
            if e.max() < best[0]: best = (e.max(), v.copy())
            new = np.where(e > now+2e-3+.25*max(0, e.max()-now))[0]
            if not len(new): break
            new = new[np.argsort(-e[new])]; _, u = np.unique(new//241//4*1000+new % 241//6, return_index=True)
            M, x, reach = np.append(M, Md[new[u]]), np.append(x, xd[new[u]]), .05
    return best

if __name__ == '__main__':
    goal, deg, out = float(sys.argv[1]), int(sys.argv[2]), sys.argv[3]; v = None
    for C in [c for c in (.467, .466, .4655, .4653) if c > goal+1e-9]+[goal]:
        if v is None: v = np.linalg.lstsq(Fence(C, deg).basis(*grid(C, 60, 30))[0], np.minimum(3.5*(C-grid(C, 60, 30)[0]), .55), rcond=None)[0]
        e, v = improve(C, deg, v, 40 if C == goal else 8); print('ceiling %.5f: worst value on the dense grid %+.5f %s' % (C, e, '(no leak)' if e < 0 else '(leaks)'), flush=True)
    json.dump({'C': sys.argv[1], 'pi': Fence(goal, deg).monomials(v, 4)}, open(out, 'w'))
