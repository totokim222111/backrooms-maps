"""python export.py [look|room|rides|stone|scene] : the lanes to the sun -> the files of this map. x along the lanes (they run to -x, where the sun is), y from lane to lane, z up; lane n lies round y = n"""
import sys, os, json, pathlib, numpy as np
K = F_ = pathlib.Path(__file__).resolve().parent; OUT = K.parent; WORK = K / 'work'; sys.path[:0] = [str(K)]; os.chdir(F_)
from pack import *; import mats, light; from kit import Mesh, mat, rot, X, Y, Z; WORK.mkdir(parents=True, exist_ok=True); OUT.mkdir(parents=True, exist_ok=True); L = Look(OUT); M = mats.M; NAMES = mats.NAMES; A = set(sys.argv[1:]); do = lambda n: not A or n in A
film = lambda a: a * a * (.35 + .65 * a); P0, G = 24., 5 / 3.6; EL = [10, 6, 3.5, 2, 1, 0, -2, -4.5, -8]
# ---- pictures of surfaces. Everything on a lane repeats within 4 m
SC, SN, GR = (np.load(f'tex/{n}.npy', mmap_mode='r') for n in ('surf_c', 'surf_n', 'ground')); rs = lambda a, n=1024: cv2.resize(np.ascontiguousarray(a), (n, n), interpolation=cv2.INTER_AREA)
def nor(h, k):
    gx = (np.roll(h, -1, 1) - np.roll(h, 1, 1)) * k; gy = (np.roll(h, -1, 0) - np.roll(h, 1, 0)) * k; n = unit(np.stack([-gx, gy, np.ones_like(h)], -1)); return u8(n * .5 + .5)
def pictures():
    c8 = lambda a: u8(srgb(np.clip(a, 0, 1))); layer = lambda n: film(rs(SC[mats.SURF.index(n)])[::-1, :, :3] / 255.); normal = lambda n: rs(SN[mats.SURF.index(n)])[::-1, :, :3]; gr = lambda l, c, t=1: np.tile(rs(GR[l], 1024 // t), (t, t, 1))[::-1, :, c] / 255.
    for n in ('wall', 'ceil', 'brick', 'wood', 'twill', 'knit', 'curtain', 'plaid'): L.picture(n, c8(layer(n) * TINT.get(n, 1.)), 1024, 88); L.picture(n + '_normal', normal(n), 1024, 88, colour=False)
    c = layer('carpet'); g = c @ [.2126, .7152, .0722]; L.picture('lane_carpet', c8(np.array((.255, .200, .108)) * (.25 + .75 * g / g.mean())[..., None]), 1024, 88); L.picture('lane_rug', c8(c * (1.3, 1.2, 1.)), 1024, 88); L.picture('carpet_normal', normal('carpet'), 1024, 88, colour=False)
    w = np.tile(rs(SC[mats.SURF.index('wool')], 512)[::-1, :, :3], (2, 2, 1)); w = film(w / 255.); v = np.abs((np.arange(1024) + .5) / 1024 - .5); b = np.where(v > .36, .55, 1.)[:, None, None]
    for n, t in (('lane_red', (.42, .11, .07)), ('lane_green', (.10, .20, .20))): L.picture(n, c8(w * t * b), 1024, 88)
    L.picture('wool_normal', np.tile(rs(SN[mats.SURF.index('wool')], 512)[::-1, :, :3], (2, 2, 1)), 1024, 88, colour=False); L.picture('lane_stone', c8(layer('stone')), 1024, 88); L.picture('stone_normal', normal('stone'), 1024, 88, colour=False)
    q = layer('stone') @ [.2126, .7152, .0722]; L.picture('lane_last', c8(np.array((.105, .100, .096)) * (.35 + 2.6 * q)[..., None]), 1024, 88)
    def tiles(name, N, s, gap, two=None, jit=.0, grout=.35, tint=(1, 1, 1), seed=1, size=1024):
        x = (np.arange(size) + .5) / size * N * s; X_, Y_ = np.meshgrid(x, x); i, j = (X_ / s).astype(int), (Y_ / s).astype(int); z = np.minimum(np.minimum(X_ % s, s - X_ % s), np.minimum(Y_ % s, s - Y_ % s)); f = np.clip((z - gap * .4) / (gap * .6), 0, 1); r = np.random.default_rng(seed).random((N, N)); v = 1 + jit * (r[j, i] * 2 - 1); a = gr(1, 1); c = np.array(tint) * (v * (.93 + .14 * a))[..., None]
        if two is not None: c = np.where(((i + j) % 2 == 1)[..., None], np.array(two[1]), np.array(two[0])) * (.96 + .08 * a)[..., None]
        L.picture(name, c8(c * (grout + (1 - grout) * f)[..., None]), size, 90); L.picture(name + '_normal', nor(np.clip(z / (gap * 2), 0, 1), .9), size, 90, colour=False)
    tiles('lane_tiles', 4, .2, .004, ((.62, .60, .55), (.10, .16, .17)), grout=.1); tiles('tilew', 8, .15, .005, jit=.06); tiles('tileb', 8, .15, .005, jit=.10, seed=2); r = np.random.default_rng(3).random((8, 8)); x = (np.arange(1024) + .5) / 128; i = x.astype(int); j = np.minimum(x % 1, 1 - x % 1) * .125; z = np.minimum(j[None], j[:, None]); f = (.55 + .45 * np.clip((z - .0014) / .002, 0, 1))[..., None]; t = (.35 + .5 * (r[i][:, i] - .5))[..., None]; L.picture('lane_pool', c8(((1 - t) * np.array((.66, .78, .78)) + t * np.array((.30, .58, .62))) * f * (.62, .92, .95)), 1024, 90)
    g, g2 = gr(1, 3), cv2.GaussianBlur(gr(1, 2), (0, 0), 20); L.picture('lane_grass', c8((np.array((.060, .095, .026)) * (1 - g2[..., None]) + np.array((.15, .16, .05)) * g2[..., None]) * (.5 + g[..., None])), 1024, 88); L.picture('grass_normal', nor(g, 2.2), 1024, 88, colour=False)
    d = np.load('tex/digits.npy')[..., 0]; cv2.imwrite(str(OUT / 'textures/digits.png'), np.hstack([cv2.copyMakeBorder(cv2.resize(q, (112, 112), interpolation=cv2.INTER_AREA), 8, 8, 8, 8, cv2.BORDER_CONSTANT) for q in d]))
    AS = np.load('tex/asset.npy', mmap_mode='r')
    for k, n in enumerate(mats.ASSET):
        if n in ('sofa', 'armchair', 'tv', 'sofa_grey', 'suitcase'): L.picture('a_' + n, c8(film(np.asarray(AS[k])[::-1, :, :3] / 255.)), 1024, 90)
    return
TINT = {}; GAIN = dict(ceil=1.36)
def surfaces():
    for n, g in GAIN.items(): L.gain[n] = 1.
    for n, q in M.items():
        k, p0, p1, p2, *c = q[:7]; ro, me, li, f0, bu = q[7:]
        if k == 18: t = mats.SURF[int(p0)]; L.add(n, c, ro, me, tex=t, normal=t + '_normal', repeat=p1, bump=min(bu, 1.))
        elif k == 14: L.add(n, c, ro, me, tex=n, normal=n + '_normal', repeat=p0 * 8, bump=.5)
        elif k == 13: L.add(n, (1, 1, 1), .8 if n != 'a_tv' else .45, tex=n, repeat=None)
        elif k == 4: L.add(n, (0, 0, 0), 1., glow=np.array(c) * li)
        elif k == 3: L.add(n, (.5, .5, .5), .02, kind='glass', see=.06)
        elif k == 20: L.add('lane', (1, 1, 1), .95, tex='lane_carpet', normal='carpet_normal', repeat=1., kind='lane', more=dict(metres=4 / 3))
        elif k in (22,): continue
        else: L.add(n, c, ro, me, f0=f0)
    L.add('stone', (1, 1, 1), .34, f0=.045); L.add('on the floor', (1, 1, 1), 1., kind='floor shade')
# ---- the sky
def sky_(e):
    a = np.load('tex/sky.npy', mmap_mode='r')[1 + EL.index(e)][..., :3].astype('f4'); H = 512; z = np.sin((np.arange(H) + .5) / H * np.pi / 2); y = np.clip(np.sqrt(np.arcsin(z) / (np.pi / 2)) * .996 + .002, 0, 1) * a.shape[0] - .5; x = np.broadcast_to(np.arange(a.shape[1], dtype='f4'), (H, a.shape[1])); return cv2.remap(np.ascontiguousarray(a), x.astype('f4'), np.broadcast_to(y[:, None], x.shape).astype('f4'), cv2.INTER_LINEAR)
def above(s): h, w = s.shape[:2]; a, b = np.arange(h) / h * np.pi / 2, (np.arange(h) + 1) / h * np.pi / 2; k = (np.sin(b) ** 2 - np.sin(a) ** 2); return (s.mean(1) * k[:, None]).sum(0)          # light on level ground
def sun_(e, az=-90.):
    q, w = float(np.clip((e + .5) / 1.7, 0, 1)), float(np.clip(e / 9, 0, 1)); q = q * q * (3 - 2 * q); w = w * w * (3 - 2 * w); a, b = np.radians([az, e]); return (np.sin(a) * np.cos(b), np.cos(a) * np.cos(b), np.sin(b)), (np.array((5., 1.75, .42)) * (1 - w) + np.array((9., 6., 3.4)) * w) * q
def skies():
    o = []
    for e in (6, 3.5, 2, 1, -2, -4.5, -8):
        s = sky_(e); m = float(np.percentile(s, 99.95)); q = (np.clip(s / m, 0, 1) ** (1 / 2.4))[::-1]; f = f'sky_{"m" if e < 0 else ""}{str(abs(e)).replace(".", "_")}'; cv2.imwrite(str(OUT / 'textures' / f'{f}.jpg'), cv2.resize(u8(q), (1536, 384), interpolation=cv2.INTER_AREA)[..., ::-1], [1, 93]); hz = s[3:28].mean((0, 1)); o.append(dict(height=e, file=f'textures/{f}.jpg', most=round(m, 5), ground=[float(f'{x:.4g}') for x in above(s)], haze=[float(f'{x:.4g}') for x in hz], top=[float(f'{x:.4g}') for x in s[-60:].mean((0, 1))]))
    return o
# ---- light of a piece
def parts_of(ms):
    """[(mesh of the film, place)] -> one dict"""
    O = {k: [] for k in 'v n u c i m'.split()}; at = 0
    for d, T in ms:
        d = dict(np.load(f'data/mesh_{d}.npz')) if isinstance(d, str) else d; T = np.eye(4) if T is None else T; N = np.linalg.inv(T[:3, :3]); O['v'].append(d['v'] @ T[:3, :3].T + T[:3, 3]); O['n'].append(unit(d['n'] @ N)); O['u'].append(d['u']); O['c'].append(d['c']); O['i'].append(d['i'] + at); O['m'].append(d['m']); at += len(d['v'])
    return {k: np.concatenate(v) for k, v in O.items()}
MEAN = {}
def colour_of(d):
    """mean colour and lamp light of every triangle"""
    c = d['c'][d['i']].mean(1); a, e = np.zeros((len(c), 3)), np.zeros((len(c), 3)); th = np.zeros(len(c))
    for m in np.unique(d['m']):
        n = NAMES[m]; q = M[n]; k = d['m'] == m; col = np.array(q[4:7])
        if q[0] == 18: col = col * MEAN.setdefault(n, film(np.asarray(SC[int(q[1])][::16, ::16, :3]) / 255.).mean((0, 1)))
        if q[0] == 13: col = MEAN.setdefault(n, film(np.load('tex/asset.npy', mmap_mode='r')[int(q[1])][::16, ::16, :3] / 255.).mean((0, 1)))
        if q[0] == 20: col = np.array((.26, .205, .113))
        a[k] = np.clip(c[k] * col * (.35 if q[8] > .5 else 1), 0, .92)
        if q[0] == 4: e[k] = c[k] * col * q[9]; a[k] = 0
        if q[0] == 3: th[k] = .9; a[k] = 1.
    return a, e, th
def finish(d, E, keep=1., err=.004, drop=('steam',)):
    o = [weld(p) for p in split(d, NAMES, E, drop=drop)]
    for p in o: p['keep'], p['err'] = (keep, err) if not p['mat'].startswith('a_') else (.09, .012)
    return o
def even(v, n, E, r, period=None):
    """light a little smoother among corners that face the same way; the two ends of a piece that repeats become one"""
    from scipy.spatial import cKDTree; P = np.c_[v, n * 4.]; k = np.arange(len(v))
    if period: a, b = v[:, 0] < r * 2.5, v[:, 0] > period - r * 2.5; P = np.concatenate([P, P[a] + [period, 0, 0, 0, 0, 0], P[b] - [period, 0, 0, 0, 0, 0]]); k = np.r_[k, np.flatnonzero(a), np.flatnonzero(b)]
    t = cKDTree(P); w, j = t.query(P[:len(v)], 24, distance_upper_bound=r * 2.5); ok = np.isfinite(w); j = np.where(ok, j, 0); w = np.where(ok, np.exp(-(w / r) ** 2), 0); return ((E[k][j] * w[..., None]).sum(1) / w.sum(1)[:, None]).astype('f4')
# ---- the yellow room with a way out
def room_mesh():
    import build; q = {}; keep = build.save; build.save = lambda n, m: q.update(m=m); src = pathlib.Path('build.py').read_text(encoding='utf-8'); i = src.index('def room():'); s = src[i:src.index('def ground():')]; a = "wall(0, P0, Y1, front=True, back=False, ends=False)"; assert a in s
    s = s.replace(a, "[wall(a, b, Y1) for a, b in ((0., 2.6), (9.4, 14.6), (21.4, 24.))]; out(m)").replace("m.panel((0, Y0, 0), X * P0, Y * (Y1 - Y0), 'lane', step=.30)", "m.panel((0, Y0, 0), X * P0, Y * (Y1 + .14 - Y0), 'lane', step=.50)")
    def out(m): H = 2.75; y = 41.5; m.panel((P0, y, H), -X * P0, Y * .14, 'white', step=.3); m.panel((P0, y + .14, H), -X * P0, Z * .95, 'plaster', (1.15, .98, .62), step=.6); m.box((0, y + .14, H + .80), (P0, y + .22, H + 1.0), 'white', drop='x-x+y-', step=1.); m.panel((0, -2.5, H + 1.), X * P0, Y * (y + .14 + 2.5), 'plaster', step=2.)
    g = dict(vars(build)); g.update(out=out, save=lambda n, m: q.update(m=m)); exec(s, g); g['room'](); build.save = keep; return q['m'].done()
def room():
    d = room_mesh(); a, e, th = colour_of(d); s = sky_(6); E = light.bake(d['v'], d['i'], a, e, d['n'], rays=1024, rounds=5, sky=s, ground=(-.001, (.35, .42, .40), above(s) * .6), copies=[(k * P0, 0, 0) for k in (-2, -1, 1, 2)], far=90.); E = even(d['v'], d['n'], E, .32, P0); np.save(WORK / 'room_E.npy', E); np.savez(WORK / 'room_mesh.npz', **d)
def room_out():
    d = dict(np.load(WORK / 'room_mesh.npz')); E = np.load(WORK / 'room_E.npy'); o = finish(d, E, .25, .004); [p.update(keep=.75, err=.0025, lw=40., flags=['LockBorder']) for p in o if p['mat'] in ('lane', 'ceil', 'wall')]; [p.update(flags=['LockBorder']) for p in o if p['mat'] in ('plaster', 'trim', 'white')]; n = sum(len(p['i']) for p in o); reduce(o, WORK / 'r'); g = Map(L); g.node(name='room', mesh=g.solid('room', o)); g.save(OUT / 'room.glb'); print('room', n, '->', sum(len(p['i']) for p in o)); f = [p for p in o if p['mat'] == 'lane'][0]; return f
# ---- what rides on the lanes
def sets():
    T = lambda x=0., y=0., z=0., a=0., k=1.: rot(a, 'z', (x, y, z), k); S = {}
    S['arcade'] = ([('arcade', None)], 6); S['slab'] = ([('slab', None)], 6); S['ladder'] = ([('ladder', T(a=90))], 6); S['lounge'] = ([('sofa', T(0, .1, 0, 180)), ('flamp', T(1.4, .1))], 6); S['chair'] = ([('chair', T(a=-90))], 2)
    for i in (1, 2, 3, 4): S[f'house_{i}'] = ([(f'house{i}', None)], 2)
    S['room_1'] = ([('rwall1', None), ('sofa', T(-.2, -.05, 0, 180)), ('flamp', T(1.75, .05))], 2); S['room_2'] = ([('rwall2', None), ('sofa_grey', T(-.1, 0, 0, 180)), ('flamp', T(-1.8, .05))], 2); S['room_3'] = ([('rwall3', None), ('armchair', T(.5, -.05, 0, 180)), ('flamp', T(1.75, .05)), ('tv', T(-1.5, -.02, .46, 205)), ('stand', T(-1.5, .05))], 2)
    S['seat'] = ([('chair', T(0, -.20, 0, -90)), ('stable', T(-1., .28, 0, 20, 1.2)), ('cup', T(-1.06, .36, .672, 130))], 1); h = lambda n, t: (n, T(-.92, .22 - .0265, .672 + .1116, 36, 1.2) @ rot(-t * 360, 'y')); S['seat_clock'] = (S['seat'][0] + [('clock', T(-.92, .22, .672, 36, 1.2)), h('hand_h', 23.72 / 12), h('hand_m', 23.72)], 1)
    S['case'] = ([('rwall2', T(0, -.86)), ('sofa_grey', T(0, -.05)), ('case', T(-1.22, .22, 0, 24)), ('flamp', T(-1.7, -.05))], -2); S['table'] = ([('table', None)], 'in'); S['five_cups'] = ([('table5', None)], 2); return S
ARC = (46, 53, 61, 70, 80, 90, 104); SLAB = [n for n in range(43, 84) if n not in ARC and n not in (48, 57, 66)]
def pool_round(seed, y=53, skip=None, reach=26):
    """arcades and the sliding roof round lane y, in an arrangement of their own every time"""
    g = np.random.default_rng(seed); o = []
    for n in range(y - 12, y + 13):
        if n == skip or n not in ARC and n not in SLAB: continue
        q, w = ('arcade', 4.) if n in ARC else ('slab', 9.2); x = g.random() * w; o += [(q, mat(p=(x + k * w, n - y, 0))) for k in range(-int(reach / w) - 1, int(reach / w) + 1)]
    return o
def fine(d, step):
    import kit; m = kit.Mesh(); m.v, m.n, m.u, m.c, m.i, m.m, m.f, m.k = [d['v']], [d['n']], [d['u']], [d['c']], [d['i']], [d['m']], [np.zeros(len(d['i']), int)], len(d['v']); return kit.cut(m, step).done()
def roof():
    """how much of the light of the sky reaches the floor of a lane under the sliding roof"""
    s = sky_(6); G0 = above(s); o = {}
    for n in range(42, 97):
        q = np.zeros(3)
        for k in range(3): d = parts_of(pool_round(n * 7 + k, n) or [('slab', mat(p=(0, 300, 0)))]); a, e, th = colour_of(d); x = np.linspace(-12, 12, 40); at = np.c_[x, x * 0 + (k - 1) * .3, x * 0 + .01]; q += light.bake(d['v'], d['i'], a, e, d['n'], at=(at, np.broadcast_to([0, 0, 1.], at.shape)), rays=48, rounds=2, sky=s, ground=(0., (.36, .44, .42), G0 * .6), say=False, far=300.)[1].mean(0) / G0 / 3
        o[n] = [round(float(v), 3) for v in np.minimum(q, 1.)]
    (WORK / 'roof.json').write_text(json.dumps(o)); print('roof', o[50], o[53], o[84], o[95])
def rides():
    import time; G_ = Map(L); info = {}
    for n, (ms, e) in sets().items():
        d = fine(parts_of(ms), .8) if n == 'arcade' else parts_of(ms); ok = ~np.isin(d['m'], [NAMES.index('steam')]); d['i'], d['m'] = d['i'][ok], d['m'][ok]; a, em, th = colour_of(d)
        if e == 'in': s = np.zeros((8, 8, 3)) + np.array(IN) * 1.; gr_ = ((.26, .205, .113), np.array(IN)); sun = None
        else: s = sky_(e) if e > 0 else sky_(-2); gr_ = ((.28, .25, .20) if e != 6 else (.36, .44, .42), above(s)); sun = None
        k = np.ptp(d['v'][:, :2], 0); c = (d['v'][:, :2].min(0) + d['v'][:, :2].max(0)) / 2; pad = .45 if k.max() < 1.5 else .9; q = max(.06, (k.max() + 2 * pad) / 64); nx, ny = [int(np.ceil((w + 2 * pad) / q)) for w in k]; gx, gy = np.meshgrid(np.linspace(-1, 1, nx + 1), np.linspace(-1, 1, ny + 1)); at = np.stack([c[0] + gx.ravel() * (k[0] / 2 + pad), c[1] + gy.ravel() * (k[1] / 2 + pad), np.full(gx.size, .004)], 1); cp = [(-4., 0, 0), (4., 0, 0)] if n == 'arcade' else ()
        nv, E, F = len(d['v']), 0., 0.
        for k_ in range(6 if n in ('arcade', 'slab') else 1):
            D_ = d if n not in ('arcade', 'slab') else parts_of(ms + pool_round(90 + k_, 53 if n == 'arcade' else 55, 53 if n == 'arcade' else 55)); a, em, th = colour_of(D_); em = em * (n != 'case'); q_ = light.bake(D_['v'], D_['i'], a, em, D_['n'], at=(at, np.broadcast_to([0, 0, 1.], at.shape)), rays=640 if n == 'arcade' else 256, rounds=4, sky=s, ground=(-.002, gr_[0], gr_[1] * (.62 if n in ('arcade', 'slab') else 1.)), copies=cp, thin=th, say=False, far=200.); E = E + q_[0][:nv] / (6 if n in ('arcade', 'slab') else 1); F = F + q_[1]
        R = F / np.maximum(gr_[1], 1e-6); w = np.maximum(np.abs(gx), 0).ravel(), np.abs(gy).ravel(); ed = np.clip((1 - np.maximum(*w)) / .25, 0, 1)[:, None]; R = np.clip(1 + (R - 1) * (ed if n != 'arcade' else np.clip((1 - w[1]) / .25, 0, 1)[:, None]), 0, 8)
        E = even(d['v'], d['n'], E, .9, 4.) if n == 'arcade' else E; o = finish(d, E, (.45 if n == 'arcade' else .5) if len(d['i']) < 3000 else .35, .002); [p.update(lw=40.) for p in o if n == 'arcade']; t0 = sum(len(p['i']) for p in o); reduce(o, WORK / f's_{n}'); t1 = sum(len(p['i']) for p in o)
        # the floor round it: how much lighter or darker than the open floor
        i = (np.arange(ny)[:, None] * (nx + 1) + np.arange(nx)).ravel(); I = np.concatenate([np.stack([i, i + 1, i + nx + 2], 1), np.stack([i, i + nx + 2, i + nx + 1], 1)]); dv = np.abs(R - 1).max(1); I = I[(dv[I] > .03).any(1)]; sh = dict(mat='on the floor', v=at, n=np.broadcast_to([0, 0, 1.], at.shape).copy(), u=at[:, :2], c=np.ones((len(at), 3)), l=R * 1., i=I); m = [G_.solid(n, o)]; G_.node(name=n, mesh=m[0])
        if t1 > 1500: f_ = [{**p, 'keep': min(1., 420 / t1), 'err': .07, 'lw': 1.} for p in o if p['mat'] not in ('brass', 'black', 'china', 'tea')]; reduce(f_, WORK / f'l_{n}'); G_.node(name=n + '_far', mesh=G_.solid(n + '_far', [p for p in f_ if len(p['i'])])); print('   far', sum(len(p['i']) for p in f_))
        if n != 'slab' and len(I): w, j = np.unique(I, return_inverse=True); sh = {**sh, **{k_: sh[k_][w] for k_ in ('v', 'n', 'u', 'c', 'l')}, 'i': j.reshape(-1, 3), 'keep': .3, 'err': .02, 'lw': 3.}; reduce([sh], WORK / f'f_{n}'); G_.node(name=n + '_floor', mesh=G_.solid(n + '_floor', [sh]))
        v = d['v'][d['v'][:, 2] < 1.9] if n not in ('arcade',) else None; info[n] = dict(height=e if e != 'in' else None, ground=[float(f'{x:.4g}') for x in gr_[1]], solid=[[-2., -1.42, -.18, .18, 4.7], [1.42, 2., -.18, .18, 4.7]] if n == 'arcade' else [] if n == 'slab' else solid_of(ms, n)); print(n, t0, '->', t1, 'floor', len(sh['i']), 'light', E.mean(0).round(2), flush=True)
    G_.save(OUT / 'rides.glb'); (WORK / 'rides.json').write_text(json.dumps(info))
def solid_of(ms, n):
    """boxes that stop a walker: x0 x1 y0 y1 height"""
    o = []
    for a, T in ms:
        if a in ('cup', 'clock', 'hand_h', 'hand_m'): continue
        v = np.load(f'data/mesh_{a}.npz')['v']; T = np.eye(4) if T is None else T; v = v @ T[:3, :3].T + T[:3, 3]; lo, hi = v.min(0), v.max(0); s = .04 if a in ('table', 'stable', 'table5', 'chair') else 0; o.append([round(float(x), 3) for x in (lo[0] + s, hi[0] - s, lo[1] + s, hi[1] - s, hi[2])])
    return o
def pebble():
    d = dict(np.load('data/mesh_stone.npz')); p = d['v']; v = p @ unit(np.array([.93, .22, -.12])) - .12 + .018 * np.sin(p[:, 1] * 5 + 1) + .010 * np.sin(p[:, 1] * 13 + p[:, 2] * 7); wd = .026 + .007 * np.sin(p[:, 1] * 9 + p[:, 2] * 4); ring = np.clip((wd + .006 - np.abs(v)) / .012, 0, 1); f = np.clip((.010 - np.abs(v - .075 - .01 * np.sin(p[:, 1] * 17))) / .006, 0, 1) * .55; t = np.maximum(ring, f)[:, None]; c = np.array((.022, .023, .026)) * (1 - t) + np.array((.62, .60, .56)) * t; i = d['i']; A_ = [.0, .0, .0]; g = Map(L)
    nz = d['n'][:, 2:]; E = np.array(IN) * (.62 + .38 * nz); o = [weld(dict(mat='stone', v=p * (-.078, -.078, .078) + (0, 0, 0), n=d['n'] * (-1, -1, 1), u=d['u'], c=c, i=i, l=E), 1e-5)]; o[0].update(keep=.012, err=.0004); reduce(o, WORK / 'st'); g.node(name='stone', mesh=g.solid('stone', o)); g.save(OUT / 'stone.glb'); print('stone', len(i), '->', len(o[0]['i']))
IN = (1.2, .95, .55)
if (WORK / 'room_E.npy').exists(): _d = np.load(WORK / 'room_mesh.npz'); _k = (_d['v'][:, 2] < .001) & (_d['v'][:, 1] < 30); IN = tuple(np.load(WORK / 'room_E.npy')[_k].mean(0).round(3).tolist())
# ---- what lies where
def h1(x): x = np.uint64(x) & np.uint64(0xffffffff); f = np.uint64(0xffffffff); x ^= x >> np.uint64(16); x = x * np.uint64(0x7feb352d) & f; x ^= x >> np.uint64(15); x = x * np.uint64(0x846ca68b) & f; x ^= x >> np.uint64(16); return x
def hs(a, b): q = [np.uint64((int(np.floor(v)) + 1073741824) & 0xffffffff) for v in (a, b)]; return float(h1((int(q[0]) * 7919 + int(h1(q[1]))) & 0xffffffff)) / 4294967296.
STYLE = dict(carpet=('lane_carpet', 'carpet_normal', 4 / 3, .95), pool=('lane_pool', None, 1., .1), wood=('wood', 'wood_normal', 4 / 3, .36), rug=('lane_rug', 'carpet_normal', 4 / 3, .95), red=('lane_red', 'wool_normal', 1., .95), green=('lane_green', 'wool_normal', 1., .95), stone=('lane_stone', 'stone_normal', 2., .8), tiles=('lane_tiles', 'lane_tiles_normal', .8, .2), brick=('brick', 'brick_normal', 4 / 3, .85), grass=('lane_grass', 'grass_normal', 2., 1.), last=('lane_last', 'stone_normal', 2., .5))
def lanes():
    o = []
    for n in range(410):
        if n < 42: s = 'carpet'
        elif n < 110: s = 'pool'
        elif n > 399: s = 'last'
        elif n == 334: s = 'wood'
        else: k = int(hs(n, 21) * 7); s = ['wood', 'rug', 'red' if hs(n, 33) < .5 else 'green', 'stone', 'tiles', 'brick', 'grass'][k]
        o.append(s)
    return o
def traffic():
    """[piece, lane, one every .. metres, first at]"""
    g = np.random.default_rng(11); R = []; put = lambda n, l, s, o=None: R.append([n, l, round(float(s), 2), round(float(g.random() * s if o is None else o), 2)])
    put('table', 3, 13., 4.); [put('table', n, s) for n, s in ((8, 21.), (17, 16.), (23, 19.), (33, 15.), (39, 23.))]
    [put('arcade', n, 4.) for n in ARC]; [put('slab', n, 9.2) for n in SLAB]; [put('ladder', n, s) for n, s in ((44, 11.), (49, 17.), (63, 23.))]; put('lounge', 67, 29.); put('lounge', 87, 31.); put('chair', 76, 19.); put('house_1', 96, 26.); put('house_2', 100, 33.)
    n = 112
    while n < 400:
        if not 322 <= n <= 346: near = n < 300; k = g.random(); put(*((f'room_{1 + int(g.integers(3))}', n, 12 + 9 * g.random()) if near and k < .42 else (f'house_{1 + int(g.integers(4))}', n, 10 + 14 * g.random())))
        n += int(g.integers(4, 8)) if n < 300 else int(g.integers(7, 13))
    put('chair', 122, 7.5); put('chair', 181, 9.); put('chair', 240, 11.); put('case', 236, 48., 12.); put('seat', 334, 2.05, 0.); [put('house_%d' % (1 + int(g.integers(4))), n, 30 + 12 * g.random()) for n in (318, 326, 342, 350)]; put('five_cups', 411, 36., 2.); return R
def scene():
    S = skies(); R = json.loads((WORK / 'rides.json').read_text()); d = np.load(WORK / 'room_mesh.npz'); E = np.load(WORK / 'room_E.npy'); amb = np.median(E[E.sum(1) > .05], 0); far = lambda s: s['haze']
    sky0 = S[0]; walls = [[a, b, y - .14, y + .14] for y, w in ((12.5, ((1.2, 7.8), (12.6, 21.0))), (18.5, ((4.2, 14.4), (18.0, 22.2))), (24.5, ((0.6, 4.8), (9.0, 19.8))), (30.5, ((3.0, 12.0), (15.0, 21.6))), (36.5, ((0.6, 9.6), (13.8, 23.4))), (41.5, ((0., 2.6), (9.4, 14.6), (21.4, 24.)))) for a, b in w]
    v = lambda name, lane, yaw, pitch, fly=False, h=0., x=0., by=None: dict(name=name, zone=0 if lane < 42 else 1, at=[x, h, -float(lane)], look=r3([np.sin(np.radians(yaw)) * np.cos(np.radians(pitch)), np.sin(np.radians(pitch)), -np.cos(np.radians(yaw)) * np.cos(np.radians(pitch))]), up=[0, 1, 0], **(dict(fly=True) if fly else {}), **(dict(by=by) if by else {}))
    V = [v('Lane 0. It stands still', 0, 0, -12), v('Lane 6. 30 km/h', 6, -44, -5), v('Lane 21. 105 km/h', 21, -38, -6), v('Lane 41. The way out', 41, -10, -4), v('Lane 47. Water', 47, -52, -4), v('Lane 74. 370 km/h', 74, -62, -3), v('Lane 124. Homes', 124, -46, -4), v('Lane 181. 905 km/h', 181, -74, -4), v('Lane 236. Somebody left a suitcase', 238, 184, -14, by=[236, -8.]), v('Lane 334. Here the sun stands still', 334, -82, -9, by=[334, -1.5]), v('Lane 372. Night', 372, -100, 3), v('Lane 409. The first morning', 409, 45, -12, by=[411, 2.])]
    hz = above(sky_(6)); base = dict(box=[[-60, -1, -45], [60, 4, 3]])
    Z_ = [dict(name='The yellow room', file='room.glb', box=[[-36, -.1, -41.7], [36, 3.8, 2.5]], inside=[[[-999, -9, -41.55], [999, 50, 9]]], sees=[1], exposure=2.15, contrast=1.22, sat=1.2, ambient=r3(amb), fog=dict(colour=[.30, .235, .10], density=.0032), probes=[[12, 1.5, -6], [12, 1.5, -20], [12, 1.5, -34]], sound=dict(tone=.5)),
          dict(name='Outside', files=[], box=[[-400, -1, -900], [400, 120, -41]], inside=[[[-999, -9, -999], [999, 999, -41.55]]], sees=[0], exposure=.46, contrast=1.3, ambient=r3(hz), fog=dict(colour=sky0['haze'], density=.0014), probes=[[0, 1.6, -60]], sky=dict(top=sky0['top'], low=sky0['haze'], glow=1.2, sun=dict(at=[-1, .1, 0], colour=[0, 0, 0], size=.0075, open=True)), sound=dict(tone=.35))]
    st = {k: dict(picture=a, normal=b, metres=round(c, 5), rough=r) for k, (a, b, c, r) in STYLE.items()}
    D_ = dict(title='Lanes to the Sun', walker='rooms', light=dict(power=POWER, scale=SCALE), law='lanes', look=dict(tone='agx', bloom=.07), far=3200, near=.05, fov=66, grid=6, bottom=-30, sound=dict(tone='lanes', step='carpet', level=.5, also=dict(hum=1, pool=1, water=1), shots=['step_wood', 'step_tile', 'step_concrete']), keys=[['E', 'Sit down and get up'], ['T', 'Stop the lanes and start them']],
        rules=dict(roof=json.loads((WORK / 'roof.json').read_text()), speed=round(G, 6), last=409, period=24, repeat=4, lanes=lanes(), styles=st, shore=410.38, out=41.64, traffic=traffic(), pieces=R, walls=walls, stone=[12., 1.5, .078, .061], clock=dict(lane=334, piece='seat', instead='seat_clock'), skies=S,
            places=[dict(lane=a, sun=b, side=c, exposure=e, contrast=k, density=f) for a, b, c, e, k, f in ((42, 7., -90, .42, 1.40, .0012), (74, 5.2, -90, .41, 1.40, .0012), (110, 4., -90, .70, 1.22, .0016), (180, 3., -90, .80, 1.2, .0016), (240, 2.1, -90, .84, 1.2, .0016), (300, 1.3, -90, .92, 1.2, .0014), (334, .95, -90, .95, 1.2, .0012), (346, .2, -90, 1.1, 1.2, .0012), (360, -2., -90, 1.9, 1.2, .0016), (375, -4.5, -90, 4.2, 1.2, .0022), (385, -6.5, 68, 7.5, 1.2, .0025), (397, -3., 68, 2.6, 1.2, .0010), (405, 0., 68, .95, 1.24, .0005), (409, 1.6, 68, .60, 1.24, .00035))]), zones=Z_, views=V)
    (OUT / 'scene.json').write_text(json.dumps(D_, separators=(',', ':')), encoding='utf-8'); print('MB', round(sum(f.stat().st_size for f in OUT.rglob('*') if f.is_file()) / 1e6, 1), 'pieces', len(D_['rules']['traffic']))
surfaces()
if do('look'): pictures()
if do('room'): room()
if do('room') or do('room_out'): room_out()
if do('roof'): roof()
if do('rides'): rides()
if do('stone'): pebble()
if do('scene'): scene()
