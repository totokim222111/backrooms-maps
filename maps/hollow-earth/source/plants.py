"""plants.py: trees, bushes and lawn made of real leaves and blades (geometry, no cut-out pictures). Standing on z = 0"""
import numpy as np
from kit import *
def leaves(M, P, D, size, g, m='leaf', bright=1.):
    """folded leaf (two triangles) at each point, pointing along D"""
    n = len(P); D = unit(D); S = unit(np.cross(D, g.standard_normal((n, 3)))); N = np.cross(S, D); k = (size * g.uniform(.7, 1.3, n))[:, None]; tip, l, r = P + D * k, P + D * k * .45 + S * k * .34 - N * k * .10, P + D * k * .45 - S * k * .34 - N * k * .10; V = np.stack([P, l, tip, r], 1).reshape(-1, 3); c = bright * g.uniform(.65, 1.25, n)[:, None] * np.stack([g.uniform(.85, 1.35, n), np.ones(n), g.uniform(.7, 1.1, n)], 1); y = g.random(n) < .012; c[y] = (3.2, 1.7, .6); q = np.arange(n)[:, None] * 4; I = np.concatenate([q + [0, 1, 2], q + [0, 2, 3]]); M.raw(V, np.repeat(N + D * .2, 4, 0), 0, I, m, np.repeat(c, 4, 0)); return M
def tree(seed=1, h=9., crown=3.3, trunk=.19, nleaf=24000, size=.115, tall=False, detail=True):
    M, g = Mesh(), np.random.default_rng(seed); ends = []; z0 = h * (.24 if not tall else .16)
    def branch(p, d, l, r, n):
        P = [p]; q = p.copy()
        for i in range(4): d = unit(d + g.normal(0, .13, 3) + Z * .05); d = unit(np.array((d[0], d[1], max(d[2], .22 if q[2] < 2.9 else .02 if q[2] < 3.6 else d[2])))); q = q + d * l / 4; P.append(q.copy())
        if r > (.010 if detail else .05): M.tube(P, np.linspace(r, r * .62, 5), 'bark', 9 if r > .1 else 6 if r > .04 else 4, caps=False)
        if n <= 1: ends.extend(P[1:])
        if n == 0: return
        for _ in range(g.integers(2, 5)): branch(P[-1] if g.random() < .6 else P[g.integers(2, 4)], unit(d * .75 + g.normal(0, .62, 3) + Z * (.12 if not tall else .55)), l * g.uniform(.60, .84), r * g.uniform(.45, .68), n - 1)
    M.lathe([(trunk * 1.9, -.1), (trunk * 1.35, .10), (trunk * 1.06, .5)], 'bark', 10); branch(np.zeros(3) + Z * .3, Z.copy(), h * .34, trunk, 4); E = np.array(ends); ctr = np.array((0, 0, h * .62)); rad = np.array((crown, crown, h * .40)) if not tall else np.array((crown * .5, crown * .5, h * .46)); n = nleaf; tufts = np.concatenate([E[g.integers(len(E), size=n // 30)], ctr + unit(g.standard_normal((n // 70, 3))) * rad * g.uniform(.55, 1., (n // 70, 1))]); w = ((tufts - ctr) / rad); tufts = ctr + w / np.maximum(np.linalg.norm(w, axis=1, keepdims=True), 1.) * rad; tufts = tufts[tufts[:, 2] > z0]; j = g.integers(len(tufts), size=n); P = tufts[j] + g.normal(0, .20, (n, 3)) * (crown / 3.3); o = unit((P - ctr) / rad); d = np.linalg.norm((P - ctr) / rad, axis=1); leaves(M, P, o * .7 + g.normal(0, .7, (n, 3)) - Z * .35, size, g, bright=1.); M.c[-1] = M.c[-1] * np.repeat(np.clip(.45 + .6 * d, .4, 1.1), 4)[:, None]; return M
def bush(seed=2, a=.9, b=.7, h=1., n=5200, size=.055, box=False):
    M, g = Mesh(), np.random.default_rng(seed)
    if box: M.box((-a + .08, -b + .08, 0), (a - .08, b - .08, h - .09), 'hedgecore'); u = g.uniform(-1, 1, (n, 3)); ar = np.array([b * h, a * h, a * b]); ax = g.choice(3, n, p=ar / ar.sum()); s = np.where(g.random(n) < .5, -1., 1.); s[ax == 2] = 1; u[np.arange(n), ax] = s; P = u * (a, b, h / 2) + Z * h / 2; o = np.zeros((n, 3)); o[np.arange(n), ax] = s
    else: M.lathe([(a * .55, .05), (a * .72, h * .4), (a * .4, h * .78), (0, h * .84)], 'hedgecore', 10); o = unit(g.standard_normal((n, 3)) * (1, 1, .8)); o[:, 2] = np.abs(o[:, 2]) - .15; P = o * (a, b, h * .92) * g.uniform(.78, 1.04, (n, 1)); P[:, 2] = np.maximum(P[:, 2], .03)
    return leaves(M, P + g.normal(0, .03, (n, 3)), o + g.normal(0, .6, (n, 3)) + Z * .2, size, g, bright=.8)
def lawn(seed=1, n=1300, h=.062, w=1.):
    """one square metre of mown grass"""
    M, g = Mesh(), np.random.default_rng(seed); P = np.zeros((n, 3)); P[:, :2] = g.uniform(-w / 2, w / 2, (n, 2)); a = g.uniform(0, 2 * np.pi, n); D = np.stack([np.cos(a), np.sin(a), 0 * a], 1); S = np.stack([-np.sin(a), np.cos(a), 0 * a], 1); H = (h * g.uniform(.55, 1.35, n))[:, None]; b = g.uniform(.15, .75, n)[:, None] * H; k = .0028 * g.uniform(.8, 1.4, n)[:, None]; p1 = P + Z * H * .6 + D * b * .35; p2 = P + Z * H + D * b; V = np.stack([P - S * k, P + S * k, p1 - S * k * .8, p1 + S * k * .8, p2], 1).reshape(-1, 3); q = np.arange(n)[:, None] * 5; I = np.concatenate([q + [0, 1, 3], q + [0, 3, 2], q + [2, 3, 4]]); c = g.uniform(.6, 1.35, n)[:, None] * np.stack([g.uniform(.8, 1.5, n), np.ones(n), g.uniform(.6, 1., n)], 1); y = g.random(n) < .10; c[y] = c[y] * (2.4, 1.35, 1.2); C = np.repeat(c, 5, 0) * np.tile([.45, .45, .9, .9, 1.25], n)[:, None]; return M.raw(V, np.repeat(-D * .5 + Z, 5, 0), 0, I, 'blade', C)
if __name__ == '__main__': print(tree().tris, bush().tris, lawn().tris)
