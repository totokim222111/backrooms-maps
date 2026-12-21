"""python pack.py [tex] [geo] : pictures -> web/tex, geometry and places -> web/pack"""
import json, pathlib, sys, time, numpy as np
from PIL import Image, ImageFilter
from scipy.ndimage import uniform_filter
from kit import *
import plan, works, trees
R = pathlib.Path(__file__).resolve().parent; OUT = R / 'web/pack'; TEX = R / 'web/tex'; OUT.mkdir(exist_ok=True); TEX.mkdir(exist_ok=True)
LAY = ['lawn', 'dirt', 'litter', 'mud', 'granite', 'roof', 'wood', 'redwood', 'plaster', 'blockwall', 'rubble', 'bark', 'pinebark', 'soot', 'apartment', 'doorplain', 'doorgreen', 'dancheong', 'grain', 'greenwood', 'steeldoor', 'wallpaper']
# material: picture, metres per repeat (0: uv as given), roughness, relief, kind (0 plain, 1 door with paper, 2 light, 3 clay glaze, 4 iron), tint
MAT = dict(lawn=('lawn', 1.1, .95, 1.4, 0, (1,1,1)), dirt=('dirt', 1.6, .95, .6, 0, (1,1,1)), litter=('litter', 1.4, .9, 1.6, 0, (1,1,1)), mud=('mud', 1.4, .8, 1.4, 0, (1,1,1)), granite=('granite', 1.5, .88, .7, 0, (1.08,1.02,.93)), roof=('roof', .9, .85, .7, 0, (.95,.97,1.03)), wood=('wood', .9, .8, 1.1, 0, (1,1,1)), redwood=('redwood', 1.3, .7, .8, 0, (.92,.92,.92)), plaster=('plaster', 2.2, .95, .5, 0, (1,1,1)), blockwall=('blockwall', 1.75, .92, 1.8, 0, (1,1,1)), rubble=('rubble', 1.7, .92, 2., 0, (1,1,1)), bark=('bark', .85, .95, 1.8, 0, (1,1,1)), pinebark=('pinebark', 1.1, .95, 2., 0, (.8,.72,.68)), soot=('soot', 1.8, .7, .8, 0, (1,1,1)), apartment=('apartment', 0, .35, .4, 5, (1,1,1)), doorplain=('doorplain', 0, .8, .9, 1, (1,1,1)), doorgreen=('doorgreen', 0, .75, .9, 0, (.9,.95,.9)), dancheong=('dancheong', 0, .75, .5, 0, (.95,.95,.95)), plain=('grain', 1., .7, .4, 0, (1,1,1)), glow=('grain', 1., .9, 0., 2, (1,1,1)), greenwood=('greenwood', 1.3, .72, .7, 0, (1,1,1)), water=('grain', 1., .05, 0., 0, (1,1,1)), iron=('grain', .7, .42, .6, 4, (1,1,1)), onggi=('grain', .8, .32, .5, 3, (1,1,1)), brick=('roof', .6, .9, .6, 0, (1.5,1.45,1.38)), steeldoor=('steeldoor', 0, .45, .3, 0, (1,1,1)), wallpaper=('wallpaper', 1.3, .9, .3, 0, (1,1,1)))
def seamless(a, w=96):
    """blend the last pixels over the first so the repeat does not show"""
    a = a.astype(np.float32)
    for ax in (0, 1):
        a = np.moveaxis(a, ax, 0); n = len(a); k = np.linspace(0, 1, w)[:, None, None]; k = k * k * (3 - 2 * k); b = a[:n - w].copy(); b[:w] = a[:w] * k + a[n - w:] * (1 - k); a = np.moveaxis(b, 0, ax)
    return a
def tex():
    T = {}
    pick = [a for a in sys.argv if a in LAY] or LAY
    for n in pick:
        if n == 'grain': g = np.random.default_rng(1); a = np.zeros((1024, 1024));
        if n == 'grain':
            for s, w in ((1, .5), (3, .8), (11, 1.), (40, 1.)): f = np.fft.rfft2(g.normal(size=(1024, 1024))); fy, fx = np.fft.fftfreq(1024)[:, None], np.fft.rfftfreq(1024)[None]; b = np.fft.irfft2(f * np.exp(-2 * (np.pi * s) ** 2 * (fx**2 + fy**2)), (1024, 1024)); a += w * b / b.std()
            im = np.repeat((210 + 9 * a / a.std())[..., None], 3, 2)
        elif n == 'greenwood': im = np.asarray(Image.open(R / 'art/tex/redwood.png').convert('RGB').resize((1024, 1024), 3), np.float32); l = im.mean(2, keepdims=True) / im.mean(); im = seamless(np.array([72, 112, 88]) * l ** 1.1); im = np.asarray(Image.fromarray(np.clip(im, 0, 255).astype(np.uint8)).resize((1024, 1024), 3), np.float32)
        else:
            im = Image.open(R / f'art/tex/{n}.png').convert('RGB'); im = np.asarray(im.resize((1024, 1024), 3), np.float32)
            if n not in ('doorplain', 'doorgreen', 'dancheong', 'apartment', 'steeldoor'):
                lo = np.asarray(Image.fromarray(im.astype(np.uint8)).filter(ImageFilter.GaussianBlur(130)), np.float32); im = im * (.35 + .65 * im.mean((0, 1)) / np.maximum(lo, 1)) if n not in ('blockwall', 'rubble') else im
                im = im if n in ('blockwall',) else np.asarray(Image.fromarray(np.clip(seamless(im), 0, 255).astype(np.uint8)).resize((1024, 1024), 3), np.float32)
        T[n] = np.clip(im, 0, 255)
    for i, n in enumerate(LAY):
        if n not in pick: continue
        im = T[n]; l = im.mean(2); s = {'lawn': .8, 'litter': 1.}.get(n, 1.); pad = np.pad(l, 8, mode='wrap'); b = lambda r: np.asarray(Image.fromarray(np.clip(pad, 0, 255).astype(np.uint8)).filter(ImageFilter.GaussianBlur(r)), np.float32)[8:-8, 8:-8]; h = (b(1.0) * .6 + b(3.) * .9) / 255 * s; gx, gy = (np.roll(h, -1, 1) - np.roll(h, 1, 1)) * 6, (np.roll(h, -1, 0) - np.roll(h, 1, 0)) * 6; N = np.stack([np.clip(gx * 127 + 128, 0, 255), np.clip(gy * 127 + 128, 0, 255), np.clip((l - l.mean()) * .9 + 128, 0, 255)], -1).astype(np.uint8)
        Image.fromarray(im.astype(np.uint8)).save(TEX / f's{i:02d}.jpg', quality=95, subsampling=0); Image.fromarray(N).save(TEX / f'n{i:02d}.jpg', quality=93, subsampling=0)
def leaves():
    for i, n in enumerate(trees.LEAF):
        im = np.asarray(Image.open(R / f'art/leaf/{n}.png').convert('RGBA').resize((1024, 1024), 3), np.float32); k = 4 if n in ('maple', 'oak') else 2; c = 1024 // k; out = np.zeros_like(im)
        for y in range(k):
            for x in range(k):                                                                      # every item is centred in its cell, tall things stand on the lower edge
                q = im[y*c:(y+1)*c, x*c:(x+1)*c]; a = q[..., 3] > 40; ys, xs = np.where(a.any(1))[0], np.where(a.any(0))[0]
                if len(ys) < 4: print('empty cell', n, x, y); continue
                q = q[ys[0]:ys[-1]+1, xs[0]:xs[-1]+1]; s = (c - 14) / max(q.shape[:2]) if n not in ('grass',) else (c - 14) / q.shape[1]; w, h = max(1, int(q.shape[1]*s)), max(1, min(c - 8, int(q.shape[0]*s))); pm = q.copy(); pm[..., :3] *= pm[..., 3:] / 255; z = np.stack([np.asarray(Image.fromarray(pm[..., j]).resize((w, h), 3)) for j in range(4)], -1); z[..., :3] = z[..., :3] / np.maximum(z[..., 3:] / 255, .05); ox = (c - w) // 2; oy = c - 3 - h if n in ('grass', 'lotus', 'shrub') else (c - h) // 2; out[y*c+oy:y*c+oy+h, x*c+ox:x*c+ox+w] = z
        a = out[..., 3:] / 255; col, wt = out[..., :3] * a, a.copy()                                   # colour is spread into the clear parts so small mip levels do not turn dark
        for r in (2, 5, 12, 30):
            f = lambda v: uniform_filter(v.astype(np.float32), (2 * r + 1, 2 * r + 1, 1), mode='nearest'); b, bw = f(col), f(wt); m = (wt < .02); col = np.where(m, b / np.maximum(bw, 1e-4), col); wt = np.where(m & (bw > 1e-3), 1, wt) if r < 30 else wt; col = np.where(m & (bw <= 1e-3), 0, col)
        rgb = np.where(a > .02, out[..., :3], np.where(wt > 0, col, out[..., :3].reshape(-1, 3)[a.reshape(-1) > .5].mean(0))); Image.fromarray(np.clip(np.concatenate([rgb, out[..., 3:]], -1), 0, 255).astype(np.uint8), 'RGBA').save(TEX / f'l{i:02d}.png', compress_level=3); print(n, out[..., 3].mean().round(1), end='  ')
    print()
VT = np.dtype([('p', '<f4', 3), ('n', 'i1', 4), ('u', '<f4', 2), ('c', 'u1', 4), ('m', 'u1', 4)])
class Bag:
    def __init__(s): s.b, s.off = [], 0
    def put(s, P, N, U, C, M, I, w=0):
        a = np.zeros(len(P), VT); a['p'] = P; a['n'][:, :3] = np.clip(np.round(np.asarray(N) * 127), -127, 127); a['n'][:, 3] = w; a['u'] = U; C = np.asarray(C, float); a['c'] = np.clip(np.round(np.c_[C[:, :3] / 2 if w == 0 else C[:, :3], C[:, 3]] * 255), 0, 255); a['m'][:, 0] = M; i = np.asarray(I, np.uint32); r = [s.off, len(a), s.off + a.nbytes, i.size]; s.b += [a.tobytes(), i.tobytes()]; s.off += a.nbytes + i.nbytes; return r
def solid(b, m): P, N, U, C, M, I = m.arrays(); return b.put(P, N, U, C, M, I)
def leaf(b, a): P, N, U, C, L, I = a; return b.put(P, N, U, C, L, I, w=1)
def scatter(g, x0, x1, y0, y1, cell):
    x, y = np.meshgrid(np.arange(x0, x1, cell), np.arange(y0, y1, cell)); return (x + g.uniform(0, 1, x.shape) * cell).ravel(), (y + g.uniform(0, 1, x.shape) * cell).ravel()
X0, X1, Y0, Y1 = -140., 200., -372., 52.
def far_height(x, y):
    d = np.maximum(np.maximum(X0 - x, x - X1), np.maximum(Y0 - y, y - Y1)); k = smooth(0, 90, d); cx, cy = np.clip(x, X0, X1), np.clip(y, Y0, Y1); north = smooth(-330, -120, y); return plan.height(cx, cy) * (1 - k) + (4 + north * 16 + fbm(x / 150, y / 150, 41, 3) * (10 + 34 * north)) * k
def places(V):
    """where the plants stand: rows of (x, y, z, turn, size, colour 0..1, lean, 0) per kind"""
    g = np.random.default_rng(2026); O = {}; H = plan.height; put = lambda k, x, y, s, h: O.setdefault(k, []).append(np.c_[x, y, H(x, y) if len(x) else [], g.uniform(0, 6.283, len(x)), s, h, g.uniform(-.05, .05, len(x)), g.uniform(0, 1, len(x))])
    def clear(x, y, road=1.0, lawn=2.0, pond=1.2):
        ok = np.ones(len(x), bool)
        for r in plan.ROADS: d, _ = plan.seg(x, y, r.P); ok &= d > r.w + road
        ok &= plan.sd(x, y, plan.LAWN) > lawn; s = plan.sd(x, y, plan.POND); ok &= (s > pond); d, _ = plan.seg(x, y, plan.ROADS[4].P); ok &= d > 3.4; jx, jy = plan.w2l(plan.JC, plan.JA, x, y); ok &= ~((np.abs(jx - 1.2) < 21) & (np.abs(jy + 2) < 19.5)); return ok
    # the maple road: two rows on each side, the crowns meet over the middle
    for r, a, b, sp in ((plan.ROADS[1], 3., 9e9, 3.7), (plan.ROADS[0], 14., 9e9, 6.5), (plan.ROADS[2], 4., 60., 7.), (plan.ROADS[3], 14., 9e9, 8.)):
        for row, (off, k) in enumerate(((1.25, 1.), (4.6, .85))):
            for side in (-1, 1):
                t = np.arange(a, min(b, r.L), sp / k); t = t + g.uniform(-.9, .9, len(t)); p = r.at(t); d = unit(r.at(t + .5) - r.at(t - .5)); n = np.stack([d[:, 1], -d[:, 0]], -1) * side; q = p + n * (r.w + off + g.uniform(-.35, .5, len(t)))[:, None]; ok = clear(q[:, 0], q[:, 1], .55, 1.2, 1.); q = q[ok]; put('maple', q[:, 0], q[:, 1], g.uniform(.95, 1.25, len(q)), g.uniform(0, 1, len(q)))
    M = np.concatenate(O['maple'])[:, :2]; x, y = scatter(g, X0, X1, Y0, Y1, 5.0); ok = clear(x, y, 2.6, 3.5, 2.5); ok &= np.sqrt(((np.c_[x, y][:, None] - M[None]) ** 2).sum(-1)).min(1) > 3.4; x, y = x[ok], y[ok]; n = fbm(x / 40, y / 40, 9); pine = smooth(.42, .58, n + .30 * (y > -40) + .12 * (np.hypot(x - 67, y + 290) < 40) - .10 * (x > 60)); u = g.uniform(0, 1, len(x)); edge = plan.sd(x, y, plan.LAWN); mp = u > (.86 - .12 * (edge < 9)); pi = ~mp & (g.uniform(0, 1, len(x)) < pine * .8); ok = ~mp & ~pi
    put('maple', x[mp], y[mp], g.uniform(.75, 1.15, mp.sum()), g.uniform(0, 1, mp.sum())); put('pine', x[pi], y[pi], g.uniform(.8, 1.2, pi.sum()), g.uniform(0, 1, pi.sum())); put('oak', x[ok], y[ok], g.uniform(.78, 1.15, ok.sum()), g.uniform(0, 1, ok.sum()))
    z = np.array([(110.8, -274.5), (97.5, -276.0), (32.0, -262.), (70.5, -291.5), (161., -281.), (29.5, -207.)]); put('zelkova', z[:, 0], z[:, 1], np.array([1.15, .9, 1., .72, 1., .85]), np.array([.2, .7, .5, .9, .3, .6])); z = np.array([(64.5, -289.), (68., -294.5), (73., -289.), (62., -294.)]); put('pine', z[:, 0], z[:, 1], np.array([.62, .7, .55, .6]), g.uniform(0, 1, 4))
    x, y = scatter(g, X0, X1, Y0, Y1, 2.3); ok = clear(x, y, .7, 1.6, 1.) & (fbm(x / 6, y / 6, 21) > .5); x, y = x[ok], y[ok]; put('shrub', x, y, g.uniform(.7, 1.7, len(x)), g.uniform(0, 1, len(x)))
    x, y = scatter(g, 30, 104, -322, -266, .62); s = plan.sd(x, y, plan.POND); ok = (s < -.7) & (plan.sd(x, y, plan.ISLE) > .8) & (fbm(x / 9, y / 9, 31, 3) > .50 + .10 * smooth(-3, -12, s)); x, y = x[ok], y[ok]; q = np.c_[x, y, np.full(len(x), plan.WATER - .12), g.uniform(0, 6.283, len(x)), g.uniform(.32, .85, len(x)), g.uniform(0, 1, len(x)), g.uniform(-.18, .18, len(x)), g.uniform(0, 1, len(x))]; O['lotus'] = [q]
    x, y = scatter(g, -640, 760, -640, 520, 11.); d = np.maximum(np.maximum(X0 - x, x - X1), np.maximum(Y0 - y, y - Y1)); ok = (d > 1) & (fbm(x / 60, y / 60, 51, 3) > np.where(y < -400, .52, .30)); x, y = x[ok], y[ok]; q = np.c_[x, y, far_height(x, y), g.uniform(0, 6.283, len(x)), g.uniform(.9, 1.4, len(x)), g.uniform(0, 1, len(x)), 0 * x, g.uniform(0, 1, len(x))]; k = g.uniform(0, 1, len(x)); O['pine'].append(q[k < .3]); O['oak'].append(q[k > .4]); O['maple'].append(q[(k >= .3) & (k <= .4)]); return {k: np.concatenate(v) for k, v in O.items()}
VAR = dict(maple=(3, 11, 12, 14), oak=(3, 5, 8), pine=(3, 6, 9), zelkova=(3,), shrub=(1, 2, 3), lotus=(1, 2, 3, 4), tuft=(1, 2))
CACHE = R / 'data/cache'; CACHE.mkdir(parents=True, exist_ok=True)
def save(n, *a): np.savez(CACHE / n, *a)
def read(n): z = np.load(CACHE / (n + '.npz')); return [z[k] for k in z.files]
def job_works(_=0):
    for k, m in works.build().items():
        if m.n: save('w_' + k, *m.arrays())
def job_tree(q):
    k, i, seed = q; r = trees.make(k, seed)
    for l, (w, f) in enumerate(r): save(f't_{k}{i}_{l}w', *w.arrays()); save(f't_{k}{i}_{l}l', *f)
def grid_part(q):
    """one strip of the height and cover pictures"""
    j, n = q; hx, hy = np.linspace(X0, X1, 1361), np.linspace(Y0, Y1, 1697); s = slice(1697 * j // n, 1697 * (j + 1) // n); XX, YY = np.meshgrid(hx, hy[s]); save(f'g{j}', plan.height(XX, YY).astype(np.float32), np.clip(np.stack(plan.masks(XX, YY), -1) * 255, 0, 255).astype(np.uint8))
def job_far(_=0):
    fx = np.r_[np.linspace(-900, X0 - 12, 50), np.arange(X0, X1 + .1, 6.8), np.linspace(X1 + 12, 900, 46)]; fy = np.r_[np.linspace(-900, Y0 - 12, 42), np.arange(Y0, Y1 + .1, 8.), np.linspace(Y1 + 12, 900, 50)]; XX, YY = np.meshgrid(fx, fy); g = np.stack([XX, YY, far_height(XX, YY)], -1); m = Mesh(); m.grid(g, 'litter', flip=True, u=g[..., :2]); P, N, U, C, M, I = m.arrays(); ce = P[I].mean(1); ins = (ce[:, 0] > X0) & (ce[:, 0] < X1) & (ce[:, 1] > Y0) & (ce[:, 1] < Y1); save('far', P, N, U, C, M, I[~ins])
def job_places(_=0):
    P = places(None); np.savez(CACHE / 'places', **P)
def geo(what):
    """what: works, trees, land, places (made again when named or missing), all at once in several processes"""
    from concurrent.futures import ProcessPoolExecutor
    t0 = time.time(); need = lambda n, f: 'all' in what or n in what or not (CACHE / f).exists(); J = dict(mats=[[LAY.index(MAT[m][0]), *MAT[m][1:5], *MAT[m][5]] for m in MATS], names=MATS, parts={}, plants={}, inst={}, leaf=trees.LEAF); TK = [(k, i, sd) for k in ('maple', 'oak', 'pine', 'zelkova') for i, sd in enumerate(VAR[k])]
    with ProcessPoolExecutor(6) as ex:
        F = []
        if need('land', 'far.npz'): F += [ex.submit(grid_part, (j, 8)) for j in range(8)] + [ex.submit(job_far)]
        if need('places', 'places.npz'): F.append(ex.submit(job_places))
        if need('works', 'w_base.npz'): F.append(ex.submit(job_works))
        if need('trees', 't_zelkova0_3l.npz'): F += [ex.submit(job_tree, q) for q in TK]
        [f.result() for f in F]
    print('made', round(time.time() - t0, 1), 's', flush=True); b = Bag()
    for k in works.GROUPS:
        if (CACHE / f'w_{k}.npz').exists(): J['parts'][k] = b.put(*read('w_' + k))
    for k, i, _ in TK: J['plants'][f'{k}{i}'] = [dict(wood=b.put(*read(f't_{k}{i}_{l}w')), leaf=(lambda f: b.put(f[0], f[1], f[2], f[3], f[4], f[5], w=1))(read(f't_{k}{i}_{l}l')), r=float(np.abs(read(f't_{k}{i}_{l}l')[0]).max())) for l in range(4)]
    for k, f in (('shrub', trees.shrub), ('lotus', trees.lotus)):
        for i, seed in enumerate(VAR[k]): J['plants'][f'{k}{i}'] = [dict(leaf=leaf(b, f(seed)), r=1.)]
    for n in works.STONES:
        f = R / f'stone/{n}.npz'
        if f.exists(): z = np.load(f); J['parts']['stone_' + n] = b.put(z['p'], z['n'], z['u'], z['c'], MATS.index('granite'), z['i'])
    J['stones'] = works.STONES; J['towers'] = {k: a.round(3).tolist() for k, a in zip(('far', 'near', 'north'), works.towers())}; m = Mesh(); m.box((-1, -1, 0), (1, 1, 1), 'apartment'); J['parts']['tower'] = solid(b, m)
    q = [read(f'g{j}') for j in range(8)]; hh = np.concatenate([a[0] for a in q]); hh.tofile(OUT / 'height.bin'); np.concatenate([a[1] for a in q]).tofile(OUT / 'cover.bin'); h = hh[::2, ::2]; XX, YY = np.meshgrid(np.linspace(X0, X1, h.shape[1]), np.linspace(Y0, Y1, h.shape[0])); g = np.stack([XX, YY, h], -1); m = Mesh(); m.grid(g, 'lawn', flip=True, u=g[..., :2]); J['parts']['ground'] = solid(b, m); J['parts']['far'] = b.put(*read('far')); J['map'] = [X0, X1, Y0, Y1, 1361, 1697]; J['water'] = plan.WATER; J['pond'] = plan.POND.tolist()
    m = Mesh(); q = plan.soften(np.r_[plan.POND, plan.POND[:1]], 2)[:-1]; c = np.array([67., -293.]); q = c + (q - c) * 1.006; o = np.arange(len(q)); P = np.r_[np.c_[q, np.full(len(q), plan.WATER)], [[*c, plan.WATER]]]; i = np.stack([np.full(len(q), len(q)), o, (o + 1) % len(q)], -1); u, v = q[1] - q[0], c - q[0]; i = i if u[0] * v[1] - u[1] * v[0] > 0 else i[:, ::-1]; m.put(P, Z, P[:, :2], (1, 1, 1), 'water', i); J['parts']['water'] = solid(b, m)
    I = np.load(CACHE / 'places.npz'); L = []; o = 0; g = np.random.default_rng(5)
    for k in I.files:
        a = I[k]; w = g.integers(0, len(VAR[k]), len(a))
        for j in range(len(VAR[k])): q = a[w == j]; J['inst'][f'{k}{j}'] = [o, len(q)]; o += len(q); L.append(q)
    np.concatenate(L).astype(np.float32).tofile(OUT / 'inst.bin'); (OUT / 'geo.bin').write_bytes(b''.join(b.b)); json.dump(J, open(OUT / 'geo.json', 'w')); print('geo', round(b.off / 1e6, 1), 'MB', {k: len(I[k]) for k in I.files}, round(time.time() - t0, 1), 's')
if __name__ == '__main__':
    if 'tex' in sys.argv: tex()
    if 'leaf' in sys.argv: leaves()
    if 'geo' in sys.argv: geo(sys.argv)
