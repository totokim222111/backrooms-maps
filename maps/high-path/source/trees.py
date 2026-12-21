"""Trees grown from a few rules: trunk and limbs as tubes, foliage as bent cards that carry a photographed spray of leaves.
A card vertex: colour r,g = two random numbers of the card, b = brightness, a = how open it lies to the sky; normal w = how much the wind moves it."""
import numpy as np
from kit import *
LEAF = ['maple', 'oak', 'maplespray', 'oakspray', 'pinespray', 'grass', 'lotus', 'shrub']
class Tree:
    def __init__(s, seed): s.g = np.random.default_rng(seed); s.wood = Mesh(); s.tips = []; s.limbs = []
    def limb(s, p, d, L, r, lvl, K):
        """one limb: a wandering curve that throws off smaller ones"""
        g = s.g; n = max(4, int(L / K['seg'][min(lvl, len(K['seg']) - 1)])); P = [np.array(p, float)]; d = unit(np.array(d, float)); q = d.copy()
        for i in range(n): q = unit(q + g.normal(0, K['wander'][min(lvl, 3)], 3) + Z * K['up'][min(lvl, 3)] * L / n); P.append(P[-1] + q * L / n)
        P = np.array(P)
        if lvl > 1 and P[-1, 2] < K.get('low', -9): return
        R = r * (1 - np.linspace(0, 1, n + 1) ** 1.2 * K['taper'][min(lvl, 3)]); s.limbs.append((P, R, lvl))
        if lvl >= K['depth']: s.tips += [(P[i], unit(P[min(i + 1, n)] - P[max(i - 1, 0)]), lvl) for i in range(max(1, n // 3), n + 1)]; return
        k = K['kids'][lvl]; k = k if isinstance(k, int) else int(g.integers(k[0], k[1] + 1)); a0 = g.uniform(0, 6.283)
        for j in range(k):
            t = K['from'][lvl] + (1 - K['from'][lvl]) * (j + g.uniform(.1, .9)) / k; i = min(n - 1, int(t * n)); b = P[i] + (P[i + 1] - P[i]) * (t * n - i); ax = unit(P[i + 1] - P[i]); u = unit(np.cross(ax, X if abs(ax[0]) < .8 else Y)); w = np.cross(ax, u); a = a0 + j * 2.4 + g.uniform(-.35, .35); sp = np.radians(g.uniform(*K['angle'][lvl])); e = ax * np.cos(sp) + (u * np.cos(a) + w * np.sin(a)) * np.sin(sp)
            s.limb(b, e, L * g.uniform(*K['len'][lvl]) * (1 - .45 * t * K.get('cone', 1)), max(.006, R[i] * K['thin'][lvl] * g.uniform(.8, 1.1)), lvl + 1, K)
        if K.get('lead', True): s.tips += [(P[-1], q, lvl + 1)]
    def bake(s, bark, lod, c=(1, 1, 1)):
        m = Mesh()
        for P, R, lvl in s.limbs:
            if lod == 1 and (lvl > 2 or R[0] < .03) or lod == 2 and (lvl > 1 or R[0] < .05) or lod == 3 and lvl > 0: continue
            k = [(12, 7, 5, 4, 3), (7, 5, 4, 3, 3), (5, 3, 3, 3, 3), (4, 3, 3, 3, 3)][lod][min(lvl, 4)]; q = P if lod == 0 else P[::2] if len(P) > 6 else P; r = R if lod == 0 else R[::2] if len(P) > 6 else R
            if lvl == 0: r = r.copy(); r[0] *= 1.45; r[1] *= 1.12
            m.tube(q, r, bark, k, c=c, caps=False)
        return m
def cards(m, C, N, U, S, g, ao, bright, sway=1., bend=.22, seg=2):
    """leaf cards: centre, facing, up direction, size"""
    C, N, U = np.asarray(C, float), unit(N), np.asarray(U, float); k = len(C); T = unit(np.cross(U, N)); B = np.cross(N, T); S = np.broadcast_to(np.asarray(S, float), k); r = g.uniform(0, 1, (k, 2)); v = np.linspace(-1, 1, seg + 1); P, W, UV = [], [], []
    for b in v:
        for a in (-1, 1): P.append(C + T * (a * S / 2)[:, None] + B * (b * S / 2)[:, None] - N * (bend * S * (b * b - .4) * .5)[:, None]); UV.append(np.broadcast_to([(a + 1) / 2, (1 - b) / 2], (k, 2)))
    n = len(P); P = np.stack(P, 1); UV = np.stack(UV, 1); I = np.concatenate([np.arange(k)[:, None] * n + np.array(t) + 2 * j for j in range(seg) for t in ([0, 1, 3], [0, 3, 2])]); col = np.c_[r, np.broadcast_to(bright, k), np.broadcast_to(ao, k)]; return P.reshape(-1, 3), np.repeat(N[:, None], n, 1).reshape(-1, 3), UV.reshape(-1, 2), np.repeat(col[:, None], n, 1).reshape(-1, 4), I
class Leaves:
    """collects cards; layer = which photograph"""
    def __init__(s): s.P, s.N, s.U, s.C, s.L, s.I, s.n = [], [], [], [], [], [], 0
    def add(s, layer, *a, **k): P, N, U, C, I = cards(None, *a, **k); s.P.append(P); s.N.append(N); s.U.append(U); s.C.append(C); s.L.append(np.full(len(P), LEAF.index(layer), np.uint8)); s.I.append(I + s.n); s.n += len(P)
    def arrays(s): return [np.concatenate(a) for a in (s.P, s.N, s.U, s.C, s.L, s.I)]
def crown(tr, layer, lod, size, per, flat, g, spread=.3, droop=.15):
    """cards around the tips. flat: 1 = level layers as on a maple, 0 = every way"""
    T = np.array([t[0] for t in tr.tips]); D = np.array([t[1] for t in tr.tips]); ce = T.mean(0); hi = T[:, 2].max(); lo = T[:, 2].min(); ext = np.linalg.norm((T - ce) / np.maximum(T.std(0), .3), axis=1).max(); keep = [1, .46, .17, .045][lod]; big = [1, 1.5, 2.35, 4.1][lod]; n = max(8, int(len(T) * per * keep)); i = g.integers(0, len(T), n) if lod else np.resize(g.permutation(len(T)), n); s = size * big * g.uniform(.75, 1.2, n); C = T[i] + g.normal(0, 1, (n, 3)) * spread * (1 + .25 * lod) * [1, 1, .55]
    k = C[:, 2] > (1.95 if layer == 'maplespray' else -9); C, D, i, s, n = C[k], D[i[k]], np.arange(k.sum()), s[k], int(k.sum())
    out = unit((C - ce) * [1, 1, .8] + [0, 0, .15]); N = unit(np.array([0, 0, 1.]) * flat + out * (1 - flat) * .9 + g.normal(0, .38, (n, 3))); U = unit(D[i] + g.normal(0, .5, (n, 3)) - Z * droop); d = np.linalg.norm((C - ce) / np.maximum(T.std(0), .3), axis=1) / ext; ao = np.clip(.30 + .75 * d * (.6 + .4 * (C[:, 2] - lo) / max(hi - lo, .1)), .2, 1); L = Leaves(); L.add(layer, C, N, U, s, g, ao, .5 * g.uniform(.86, 1.12, n)); L.tile = [0, 0, 1, 2][lod]
    a = L.arrays(); a[4] = a[4] + 16 * L.tile; soft = unit((a[0] - ce) * [1, 1, .9] + [0, 0, .6]); a[1] = unit(a[1] * np.sign((a[1] * soft).sum(1, keepdims=True) + 1e-6) * .55 + soft * .6); return a
MAPLE = dict(low=2.0, depth=4, seg=(.4, .35, .3, .25), wander=(.05, .10, .13, .16), up=(.25, .30, .12, .02), taper=(.35, .6, .75, .85), kids=((4, 5), (4, 6), (4, 6), (3, 5)), **{'from': (.54, .25, .2, .15)}, angle=((32, 58), (35, 62), (35, 70), (35, 75)), len=((.95, 1.25), (.55, .8), (.5, .75), (.45, .7)), thin=(.62, .55, .5, .5), cone=.6)
OAK = dict(depth=4, seg=(.6, .5, .4, .3), wander=(.035, .10, .14, .18), up=(.35, .28, .16, .06), taper=(.62, .7, .8, .85), kids=((7, 9), (4, 6), (4, 5), (3, 4)), **{'from': (.38, .25, .2, .15)}, angle=((38, 62), (35, 60), (35, 65), (35, 75)), len=((.40, .56), (.5, .72), (.5, .7), (.45, .7)), thin=(.42, .55, .5, .5), cone=1.)
PINE = dict(depth=3, seg=(.55, .4, .3, .25), wander=(.075, .13, .16, .2), up=(.25, .10, .10, .1), taper=(.55, .75, .85, .85), kids=((9, 12), (5, 7), (3, 5)), **{'from': (.56, .35, .25)}, angle=((58, 88), (35, 65), (35, 65)), len=((.24, .36), (.42, .62), (.4, .6)), thin=(.32, .5, .5), cone=.9)
def grow(kind, seed):
    t = Tree(seed); g = t.g
    if kind == 'maple':
        t.limb((0, 0, -.25), (g.normal(0, .10), g.normal(0, .10), 1), g.uniform(3.2, 4.0), g.uniform(.13, .18), 0, MAPLE); spec = ('maplespray', .45, 3.5, .62, 'bark', (.72, .70, .72))
    elif kind == 'oak': t.limb((0, 0, -.3), (g.normal(0, .05), g.normal(0, .05), 1), g.uniform(10, 13.5), g.uniform(.17, .24), 0, OAK); spec = ('oakspray', .70, 1.7, .35, 'bark', (.8, .78, .74))
    elif kind == 'zelkova': t.limb((0, 0, -.4), (.03, .02, 1), 5.2, .42, 0, dict(MAPLE, kids=((5, 6), (4, 6), (4, 5), (3, 4)), len=((1.25, 1.55), (.55, .75), (.5, .7), (.45, .65)))); spec = ('oakspray', .72, 2.6, .4, 'bark', (.85, .83, .8))
    else: t.limb((0, 0, -.3), (g.normal(0, .10), g.normal(0, .10), 1), g.uniform(9.5, 13), g.uniform(.17, .25), 0, PINE); spec = ('pinespray', .55, 3.4, .5, 'pinebark', (1, 1, 1))
    return t, spec
def make(kind, seed):
    """[(wood mesh, leaf arrays)] for four distances"""
    t, (layer, size, per, flat, bark, c) = grow(kind, seed); return [(t.bake(bark, l, c), crown(t, layer, l, size, per, flat, np.random.default_rng(seed * 10 + l), spread=.2 if kind == 'maple' else .26)) for l in range(4)]
def shrub(seed):
    g = np.random.default_rng(seed); n = 34; a = g.uniform(0, 6.283, n); r = .55 * np.sqrt(g.uniform(0, 1, n)); h = g.uniform(.15, .75, n) * (1 - .5 * r); L = Leaves(); C = np.c_[r * np.cos(a), r * np.sin(a), h]; N = np.c_[np.cos(a + g.normal(0, .8, n)), np.sin(a + g.normal(0, .8, n)), g.uniform(.1, .7, n)]; L.add('shrub', C, N, np.tile(Z, (n, 1)) + g.normal(0, .25, (n, 3)), g.uniform(.45, .75, n), g, np.clip(.4 + h, 0, 1), .5); q = L.arrays(); q[1] = unit(q[0] * [1, 1, .6] + [0, 0, .35]); return q
def lotus(seed):
    g = np.random.default_rng(seed); L = Leaves(); a = g.uniform(0, 3.14); s = 1.; C = [[0, 0, s / 2]] * 2; L.add('lotus', C, [[np.cos(a), np.sin(a), 0], [np.cos(a + 1.5), np.sin(a + 1.5), 0]], [Z, Z], s, g, .9, .5, bend=.0, seg=1); return L.arrays()
def tuft(seed):
    g = np.random.default_rng(seed); L = Leaves(); a = np.array([0, 1.05, 2.1]) + g.uniform(0, 1); L.add('grass', [[0, 0, .5]] * 3, np.c_[np.cos(a), np.sin(a), 0 * a], [Z] * 3, 1., g, 1., .5, bend=.12); q = L.arrays(); q[1] = unit(np.zeros_like(q[1]) + [0, 0, 1.]); return q
if __name__ == '__main__':
    import time
    for k in ('maple', 'oak', 'pine', 'zelkova'):
        t = time.time(); r = make(k, 3); p = r[0][1][0]; print(k, [(w.tris, len(l[5])) for w, l in r], 'crown', p.min(0).round(1), p.max(0).round(1), round(time.time() - t, 1), 's')
