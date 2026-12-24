"""clean_car.py names... : the picture-to-shape cars come with ragged borders between paint, glass, trim and chrome. every point of the skin takes the material that most of its surroundings
(about 3 cm, same side of the sheet) have, and paint and glass lose their blotches. reads log/before_clean/<n>.npz, writes assets/<n>.npz"""
import sys, os, numpy as np, numba as nb; from scipy.spatial import cKDTree; from PIL import Image
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__)))); os.chdir(sys.path[0])
@nb.njit(cache=True)
def ras(uv, F, v, n, H, W):
    P = np.zeros((H, W, 3), 'f4'); N = np.zeros((H, W, 3), 'f4'); ok = np.zeros((H, W), 'u1')
    for f in range(len(F)):
        a, b, c = F[f]; x0, y0 = uv[a, 0] * W - .5, uv[a, 1] * H - .5; x1, y1 = uv[b, 0] * W - .5, uv[b, 1] * H - .5; x2, y2 = uv[c, 0] * W - .5, uv[c, 1] * H - .5; d = (x1 - x0) * (y2 - y0) - (x2 - x0) * (y1 - y0)
        if abs(d) < 1e-12: continue
        for y in range(max(int(min(y0, y1, y2)) - 1, 0), min(int(max(y0, y1, y2)) + 3, H)):
            for x in range(max(int(min(x0, x1, x2)) - 1, 0), min(int(max(x0, x1, x2)) + 3, W)):
                p = ((x - x0) * (y2 - y0) - (x2 - x0) * (y - y0)) / d; q = ((x1 - x0) * (y - y0) - (x - x0) * (y1 - y0)) / d; e = min(p, q, 1 - p - q)
                if e < -.6 or (e < -1e-4 and ok[y, x]): continue
                if e >= -1e-4: ok[y, x] = 2
                elif ok[y, x] == 0: ok[y, x] = 1
                P[y, x] = v[a] * (1 - p - q) + v[b] * p + v[c] * q; N[y, x] = n[a] * (1 - p - q) + n[b] * p + n[c] * q
    return P, N, ok
@nb.njit(cache=True, parallel=True)
def vote(D, J, N, NQ, C, K, sg):
    out = np.zeros((len(D), K), 'f4')
    for i in nb.prange(len(D)):
        for j in range(D.shape[1]):
            q = J[i, j]
            if q >= len(C): continue
            g = NQ[i, 0] * N[q, 0] + NQ[i, 1] * N[q, 1] + NQ[i, 2] * N[q, 2]
            if g > .3: out[i, C[q]] += np.exp(-.5 * (D[i, j] / sg) ** 2) * g
    return out
@nb.njit(cache=True, parallel=True)
def mean(D, J, N, NQ, C, cq, A, sg):
    out = np.zeros((len(D), A.shape[1] + 1), 'f4')
    for i in nb.prange(len(D)):
        for j in range(D.shape[1]):
            q = J[i, j]
            if q >= len(C) or C[q] != cq[i]: continue
            g = NQ[i, 0] * N[q, 0] + NQ[i, 1] * N[q, 1] + NQ[i, 2] * N[q, 2]
            if g > .3:
                w = np.exp(-.5 * (D[i, j] / sg) ** 2) * g; out[i, -1] += w
                for k in range(A.shape[1]): out[i, k] += w * A[q, k]
    return out
GLASS, PAINT, CHROME, DARK, LAMP = range(5)
def kinds(c, r, m, red):
    """material of a point from its colour (0..1, as painted), roughness and metal"""
    l = c.mean(1); s = c.max(1) - c.min(1); k = np.full(len(c), DARK)
    if red: k[(c[:, 0] > .35) & (s > .3)] = PAINT; k[(l > .45) & (s < .3)] = CHROME
    else: k[(l > .22) & (m > .35)] = PAINT; k[(l > .62) | ((l > .40) & (m <= .35))] = CHROME; k[(s > .34) & (c[:, 0] > .45)] = LAMP
    k[(l < .12) & (r < .32) & (m < .5)] = GLASS; return k
# side windows as the shape has them (y along the car, z up; both sides alike), belt zone that has to be paint, greenhouse
SIDE = {'car_wagon': dict(win=[[(-.874, 1.036), (-.421, 1.440), (.122, 1.440), (.048, 1.038)], [(.250, 1.438), (.788, 1.441), (.814, 1.046), (.190, 1.040)], [(.829, 1.441), (.929, 1.441), (1.019, 1.046), (.869, 1.046)], [(1.090, 1.429), (2.079, 1.414), (2.217, 1.148), (2.205, 1.088), (1.190, 1.083)]], belt=(.80, 1.06), top=1.53, y=(-1.75, 2.40), low=.30),
        'car_sedan': dict(win=[[(-.690, 1.004), (-.520, 1.165), (-.578, .992)], [(-.552, .996), (-.481, 1.148), (-.338, 1.366), (.129, 1.371), (.071, 1.005)], [(.269, 1.372), (.733, 1.372), (.786, 1.012), (.245, 1.006)], [(.776, 1.367), (.815, 1.362), (.936, 1.014), (.814, 1.011)]], belt=(.78, .99), top=1.42, y=(-1.75, 1.02), low=.12)}
WHEEL = {'car_wagon': (1.28, -1.57), 'car_sedan': (1.30, -1.56)}
def poly(P, Q):
    """signed distance of points (y, z) to a polygon, inside is negative"""
    Q = np.array(Q, 'f4'); d = np.full(len(P), 1e9, 'f4'); ins = np.zeros(len(P), bool)
    for a, b in zip(Q, np.roll(Q, -1, 0)):
        e = b - a; w = P - a; h = np.clip((w @ e) / (e @ e), 0, 1); d = np.minimum(d, np.hypot(*(w - h[:, None] * e).T)); c = ((a[1] <= P[:, 1]) != (b[1] <= P[:, 1])); ins ^= c & (P[:, 0] < a[0] + (P[:, 1] - a[1]) * e[0] / (e[1] if abs(e[1]) > 1e-9 else 1e-9))
    return np.where(ins, -d, d)
def forced(n, p, nn, c, l):
    """kind that the plan of the car asks for, -1 where the picture may decide"""
    f = np.full(len(p), -1)
    if n not in SIDE: return f
    g = SIDE[n]; yz = p[:, 1:].astype('f4'); ax = np.abs(p[:, 0]); flat = ax < .945 - .5 * np.maximum(yz[:, 1] - 1.04, 0); s = (nn[:, 0] * np.sign(p[:, 0]) > .2) & (ax > .50) & (yz[:, 0] > g['y'][0]) & (yz[:, 0] < g['y'][1]); d = np.min([poly(yz, q) for q in g['win']], axis=0); bad = np.isin(c, (GLASS, DARK)) & (l < g['low'])
    f[s & bad & (yz[:, 1] > g['belt'][0]) & (yz[:, 1] < g['top'])] = PAINT; loose = (nn[:, 0] * np.sign(p[:, 0]) > -.2) & (ax > .50) & flat; f[loose & (d < .017)] = CHROME; f[loose & (d < 0)] = GLASS; return f
def clean(n, R=.032):
    z = dict(np.load(f'log/before_clean/{n}.npz')); red = n == 'car_red'; col, mr = z['col'], z['mr']; H = col.shape[0]; h = mr.shape[0]; nn = z['n'] / (np.linalg.norm(z['n'], axis=1)[:, None] + 1e-9)
    P, N, ok = ras(z['u'], z['i'], z['v'], nn, h, h); k = ok == 2; p, q = P[k], N[k]; cs = np.asarray(Image.fromarray(col[..., :3]).resize((h, h), Image.BOX))[k] / 255.; ms = mr[k] / 255.; A = np.c_[cs, ms[:, :3]].astype('f4')
    C = kinds(cs, ms[:, 1], ms[:, 2], red); print(n, 'points', len(p), 'glass paint chrome dark lamp', np.bincount(C, minlength=5)); C0 = C.copy(); T = cKDTree(p); D, J = T.query(p, 72, distance_upper_bound=R, workers=8); D = D.astype('f4'); J = J.astype('i4')
    for sg in (.014, .012, .010): V = vote(D, J, q, q, C, 5, sg); V[:, LAMP] *= 1.25; V[:, CHROME] *= 1.1; C = V.argmax(1)
    fo = forced(n, p, q, C, cs.mean(1)); C = np.where(fo >= 0, fo, C); keep = C == C0; print('  changed', round(float((~keep).mean()) * 100, 1), '%')
    CS = np.where(keep, C, 9)                                                                   # only points that always were of their kind give their colour away
    P2, N2, ok2 = ras(z['u'], z['i'], z['v'], nn, H, H); S = np.nonzero(ok2.ravel() > 0)[0]; new = col[..., :3].reshape(-1, 3).astype('f4') / 255; yy, xx = np.divmod(S, H); mi = mr.reshape(-1, mr.shape[2])[(yy * h // H) * h + xx * h // H, :3] / 255.; out = np.c_[new[S], mi].astype('f4')
    pool = [np.nonzero((CS == c) & (np.abs(p[:, 0]) > .45) & (cs.mean(1) > .3 if c == PAINT and not red else True))[0] for c in range(5)]; trees = [cKDTree(p[i]) if len(i) else None for i in pool]; tone = {CHROME: (.60, .60, .60, 0, .20, .95), GLASS: (.040, .050, .058, 0, .06, .0)}
    for a in range(0, len(S), 400000):
        s = S[a:a + 400000]; pp, qq = P2.reshape(-1, 3)[s], N2.reshape(-1, 3)[s]; d, j = T.query(pp, 72, distance_upper_bound=R, workers=8); d = d.astype('f4'); j = j.astype('i4'); c = vote(d, j, q, qq, C, 5, .009).argmax(1); l = out[a:a + 400000, :3].mean(1); F_ = forced(n, pp, qq, c, l); c = np.where(F_ >= 0, F_, c)
        M = mean(d, j, q, qq, CS, c, A, .016); w = M[:, -1:]; M = M[:, :-1] / np.maximum(w, 1e-6); o = out[a:a + 400000]; was = kinds(o[:, :3], o[:, 4], o[:, 5], red)
        far = (F_ == PAINT)
        if far.any(): e, i = trees[PAINT].query(pp[far], 40, workers=8); g = np.exp(-.5 * (e / (e[:, -1:] * .6)) ** 2)[..., None]; M[far] = (A[pool[PAINT][i]] * g).sum(1) / g.sum(1); w[far] = 1; was[far] = 9
        for c_, v_ in tone.items(): e = F_ == c_; M[e] = v_; w[e] = 1; was[e] = 9
        mix = np.where(was != c, 1., np.select([c == PAINT, c == GLASS, c == CHROME], [.8, .9, .45], .25)) * (w[:, 0] > .05); o = o + (M - o) * mix[:, None]
        if n in SIDE:                                                                            # one kind of paint all over: the same metal everywhere, polish within limits. wheels, bumpers, lamps, chrome and glass stay
            l = o[:, :3].mean(1); wheel = np.min([np.hypot(pp[:, 1] - y, pp[:, 2] - .36) for y in WHEEL[n]], axis=0) < .37; body = np.isin(c, (PAINT, CHROME)) & (F_ != CHROME) & (F_ != GLASS) & (l > .2) & ~wheel & (np.abs(pp[:, 1]) < 2.42); o[body, 5] = .28; o[body, 4] = np.clip(o[body, 4], .30, .42)
        else: e = c == PAINT; o[e, 5] = np.minimum(o[e, 5], .25)
        out[a:a + 400000] = o
    co = col.copy(); f = co.reshape(-1, co.shape[2]); f[S, :3] = np.clip(out[:, :3] * 255 + .5, 0, 255); mo = np.repeat(np.repeat(mr, H // h, 0), H // h, 1); g = mo.reshape(-1, mo.shape[2]); g[S, :3] = np.clip(out[:, 3:] * 255 + .5, 0, 255)
    z['col'] = co; z['mr'] = np.asarray(Image.fromarray(mo).resize((h, h), Image.BOX)); np.savez(f'assets/_{n}.npz', **z); os.replace(f'assets/_{n}.npz', f'assets/{n}.npz')
def red():
    """the little red car keeps its own painting. its lamps get a mark in the fourth channel of the material picture (0 = lit head lamp, 200 = lit tail lamp), the torn strip under the grille turns black"""
    z = dict(np.load('log/before_clean/car_red.npz')); col, mr = z['col'].copy(), z['mr'].copy(); nn = z['n'] / (np.linalg.norm(z['n'], axis=1)[:, None] + 1e-9)
    src = col[..., :3].copy()
    for im, H in ((col, col.shape[0]), (mr, mr.shape[0])):
        P, N, ok = ras(z['u'], z['i'], z['v'], nn, H, H); k = ok > 0; big = im is col; f = im.reshape(-1, 4); c = np.asarray(Image.fromarray(src).resize((H, H), Image.BOX)).reshape(-1, 3).astype(int); P, N, k = P.reshape(-1, 3), N.reshape(-1, 3), k.ravel()
        head = k & (P[:, 1] < -1.55) & (np.hypot(np.abs(P[:, 0]) - .536, P[:, 2] - .774) < .112) & (N[:, 1] < -.2) & (c.mean(1) > 95); tail = k & (P[:, 1] > 1.5) & (np.abs(P[:, 0]) > .40) & (P[:, 2] > .62) & (P[:, 2] < .84) & (c[:, 0] > 150) & (c[:, 1] > 75) & (c[:, 2] < 110)
        rag = k & (P[:, 1] < -1.45) & (np.abs(P[:, 0]) < .74) & (P[:, 2] > .595) & (P[:, 2] < .70) & ~((c[:, 0] > 120) & (c[:, 1] < 80)) & ~head; print('  red', H, 'head', head.sum(), 'tail', tail.sum(), 'strip', rag.sum())
        if big: f[rag, :3] = (22, 22, 23); f[head, :3] = np.clip(c[head] * .3 + 178, 0, 255).astype('u1'); f[tail, :3] = (205, 26, 14)
        else: f[rag, 1] = 210; f[rag, 2] = 0; f[head, 3] = 0; f[tail, 3] = 200
    z['col'], z['mr'] = col, mr; np.savez('assets/_car_red.npz', **z); os.replace('assets/_car_red.npz', 'assets/car_red.npz')
if __name__ == '__main__':
    for n in sys.argv[1:]: red() if n == 'car_red' else clean(n)
