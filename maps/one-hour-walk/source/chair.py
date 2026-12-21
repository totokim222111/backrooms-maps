"""python chair.py       the armchair of the film is a formula; here it becomes a mesh: smooth cushions that push into each other -> work/chair.npz"""
import numpy as np; from skimage.measure import marching_cubes; import fast_simplification; from common import *
def rb(p, b, r): q = np.abs(p) - np.array(b) + r; return np.sqrt((np.maximum(q, 0) ** 2).sum(-1)) + np.minimum(q.max(-1), 0) - r
def sm(a, b, k): h = np.maximum(k - np.abs(a - b), 0) / k; return np.minimum(a, b) - h * h * k * .25
V = lambda *v: np.array(v)
def body(p): p = p * 1.; p[..., 0] = np.abs(p[..., 0]); a = rb(p - V(0, .02, .21), (.49, .37, .13), .03); q = p - V(0, .30, .54); q[..., 1] += q[..., 2] * .10; a = sm(a, rb(q, (.50, .095, .33), .07), .02); return sm(a, rb(p - V(.49, -.025, .33), (.095, .375, .265), .075), .015)
def seat(p): p = p * 1.; p[..., 0] = np.abs(p[..., 0]); q = p - V(0, -.075, .405); a = np.abs(q); z = .085 + .022 * (1 - (q[..., 0] ** 2 + q[..., 1] ** 2) * 6); a = a - np.stack([np.full_like(z, .375), np.full_like(z, .325), z], -1) + .055; return np.sqrt((np.maximum(a, 0) ** 2).sum(-1)) + np.minimum(a.max(-1), 0) - .055
def back(p): p = p * 1.; p[..., 0] = np.abs(p[..., 0]); q = p - V(0, .165, .64); q[..., 1] += q[..., 2] * .16; y = .075 + .02 * (1 - (q[..., 0] ** 2 + q[..., 2] ** 2) * 7); a = np.abs(q) - np.stack([np.full_like(y, .365), y, np.full_like(y, .20)], -1) + .06; return np.sqrt((np.maximum(a, 0) ** 2).sum(-1)) + np.minimum(a.max(-1), 0) - .06
def feet(p): p = p * 1.; p[..., 0] = np.abs(p[..., 0]); f = p - V(.49, 0, .045); f[..., 1] = p[..., 1] - .28 * np.sign(p[..., 1]); return np.maximum(np.hypot(f[..., 0], f[..., 1]) - .025 - f[..., 2] * .15, np.abs(f[..., 2]) - .06)
ALL = (body, seat, back, feet); full = lambda p: np.minimum.reduce([f(p) for f in ALL])
def grad(f, p, e=.0012): k = np.array([[1, -1, -1], [-1, -1, 1], [-1, 1, -1], [1, 1, 1]], float); g = sum(f(p + e * v)[:, None] * v for v in k); return g / np.maximum(np.linalg.norm(g, axis=1, keepdims=True), 1e-9)
def part(f, lo, hi, step, want):
    ax = [np.arange(a, b, step) for a, b in zip(lo, hi)]; g = np.stack(np.meshgrid(*ax, indexing='ij'), -1); v, t, _, _ = marching_cubes(f(g), 0., spacing=(step,) * 3); v += np.array(lo); v, t = fast_simplification.simplify(v.astype(np.float32), t.astype(np.int32), max(0., 1 - want / len(t))); v = v.astype(np.float64)
    for _ in range(4): v -= f(v)[:, None] * grad(f, v)
    n = np.cross(v[t[:, 1]] - v[t[:, 0]], v[t[:, 2]] - v[t[:, 0]]); c = v[t].mean(1); t = np.where(((n * grad(f, c)).sum(1) < 0)[:, None], t[:, ::-1], t); return v, t
P, T, NN, UV, MT = [], [], [], [], []; base = 0
for i, (f, lo, hi, step, want) in enumerate(((body, (-.64, -.45, .05), (.64, .47, .92), .01, 5200), (seat, (-.42, -.45, .28), (.42, .30, .54), .01, 1700), (back, (-.42, .0, .40), (.42, .34, .90), .01, 1700), (feet, (-.56, -.36, -.03), (.56, .36, .12), .005, 520))):
    v, t = part(f, lo, hi, step, want); o = np.minimum.reduce([g(v) for g in ALL if g is not f]); t = t[~(o[t] < -.012).all(1)]; n = grad(f, v)
    if i == 3: t = t[~(v[t][..., 2] < .001).all(1)]
    fn = np.abs(np.cross(v[t[:, 1]] - v[t[:, 0]], v[t[:, 2]] - v[t[:, 0]])); ax = fn.argmax(1)                              # cloth laid on from three sides
    for a, (u, w) in enumerate(((1, 2), (0, 2), (0, 1))):
        q = t[ax == a]
        if not len(q): continue
        k, inv = np.unique(q, return_inverse=True); P.append(v[k]); NN.append(n[k]); UV.append(np.stack([v[k][:, u], -v[k][:, w]], 1) / 1.05 + .13); T.append(inv.reshape(-1, 3) + base); MT.append(np.full(len(q), 1 if i == 3 else 0)); base += len(k)
P, NN, UV, T, MT = map(np.concatenate, (P, NN, UV, T, MT)); ao = np.ones(len(P))
for i in range(1, 5): s = .035 * i * i; ao *= np.clip(.35 + .65 * full(P + NN * s) / s, 0, 1)
x = np.clip((P[:, 2] + .02) / .24, 0, 1); ao *= x * x * (3 - 2 * x) * .65 + .35
WORK.mkdir(exist_ok=True); np.savez(WORK / 'chair.npz', P=P, N=NN, UV=UV, T=T, mat=MT, ao=ao); print(len(P), 'points', len(T), 'triangles', P.min(0).round(3), P.max(0).round(3), 'ao', ao.min().round(2), ao.mean().round(2))
