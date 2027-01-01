"""python export.py [look|rooms|line|solid|scene] : the house of thirty-eight New Years -> the files of this map
The room of a year is 105 / age metres long. x -1.9..2.7 (windows at -x), y along the walk, z up. raw/<year>.npz comes out of Blender (bake_out.py with house.py) with the light that falls on every corner: l = the lamps, l2 = one flash of fireworks outside."""
import sys, json, math, pathlib, numpy as np, cv2
K_ = pathlib.Path(__file__).resolve().parent; WORK = K_ / 'work'; OUT = K_.parent; sys.path[:0] = [str(K_)]
from pack import *; import plan as P
Y = P.YEARS; M = json.loads((WORK / 'mats.json').read_text()); L = Look(OUT); OUT.mkdir(parents=True, exist_ok=True); name = {}; COAT = ('Material_0.002', 'Material_0.003', 'Material_0.005', 'Material_0.006', 'Material_0.007', 'Material_0.008', 'Material_0.009', 'Material_0.011', 'Material_0.004', 'Material_0.012')
NICE = {'Material_0': 'sofa_floral', 'Material_0.010': 'sofa_grey', 'Material_0.001': 'television', **{k: f'coat_{i + 1}' for i, k in enumerate(COAT)}}; mean = {}
def steps(rgb, S):
    """what the nodes of the film do to a colour: multiply, mix, hue and saturation. Linear values"""
    a = lin(rgb.astype('f4') / 255)
    for kind, k, c in S:
        c = np.array(c, 'f4')
        if kind == 'MULTIPLY': a = a * (1 - k) + a * c * k
        elif kind == 'MIX': a = a * (1 - k) + c * k
        elif kind == 'HSV': h = cv2.cvtColor(np.clip(a, 0, None).astype('f4'), cv2.COLOR_RGB2HSV); h[..., 0] = (h[..., 0] + (c[0] - .5) * 360) % 360; h[..., 1] = np.clip(h[..., 1] * c[1], 0, 1); h[..., 2] *= c[2]; a = cv2.cvtColor(h, cv2.COLOR_HSV2RGB)
    return a
def relief(file, depth, metres, px=1024):
    """a picture of heights -> directions of the surface (OpenGL)"""
    h = cv2.resize(cv2.imread(file, 0).astype('f4') / 255, (px, px), interpolation=cv2.INTER_AREA) * depth; d = metres / px * 2; gx = (np.roll(h, -1, 1) - np.roll(h, 1, 1)) / d; gy = (np.roll(h, 1, 0) - np.roll(h, -1, 0)) / d; n = unit(np.stack([-gx, -gy, np.ones_like(h)], -1)); return u8(n * .5 + .5)
def look(draw):
    done = {}
    for n, q in M.items():
        nn = name[n] = NICE.get(n, n.replace('.', '')); t = q.get('tex'); tile = q.get('tile'); rep = float(tile[0]) if tile else None; kind = None; more = {}; tex = nor = None; col = q.get('colour') or [1, 1, 1]; glow = q.get('glow') or [0, 0, 0]; st = q.get('steps') or []; size = 1024
        if n.startswith(('w_0', 'ceil')): tile = None
        if t:
            stem = pathlib.Path(t).stem; key = stem if not st else nn
            if n.startswith('marks'):
                a = cv2.imread(t, -1); assert a.shape[2] == 4, t; tex = nn; kind = 'cutout'; more = dict()
                if draw: a = a.copy(); a[..., 3] = np.clip(a[..., 3].astype('f4') * 2.4, 0, 255); L.cut(nn, a[..., [2, 1, 0, 3]], 2400)
            else:
                size = 2048 if n in ('night', 'dawn') else 512 if n.startswith(('tv', 'kid', 'photo')) else 1024
                a = cv2.imread(t)[..., ::-1]; b = steps(cv2.resize(a, (64, 64), interpolation=cv2.INTER_AREA), st); mean[n] = b.reshape(-1, 3).mean(0); top = float(np.percentile(b, 99.5)); tex = nn if st else {'Image_0': 'sofa_floral', 'hi_col': 'suitcase'}.get(stem, nn if 'Image' in stem else stem)
                if draw and tex not in done: full = steps(a, st); L.picture(tex, u8(srgb(np.clip(full / max(1., top), 0, 1))), size, 88); done[tex] = 1
                col = [max(1., top)] * 3 if not glow[0] else col
        else: mean[n] = np.array(col, float)
        if q.get('normal'):
            nor = pathlib.Path(q['normal']).stem.replace('hi_nrm', 'suitcase_normal')
            if draw and nor not in done: L.picture(nor, cv2.imread(q['normal'])[..., ::-1], 1024, 88, False); done[nor] = 1
        elif q.get('height') and 'plaster' in q['height']:
            nor = 'plaster_normal'; rep = rep or 1.5
            if draw and nor not in done: L.picture(nor, relief(q['height'], .004, 1.5), 1024, 88, False); done[nor] = 1
        rough = q.get('rough', .5); orm = q.get('orm')
        if orm: o_ = cv2.resize(cv2.imread(orm), (1, 1), interpolation=cv2.INTER_AREA)[0, 0] / 255.; rough = float(o_[1]); q['metal'] = float(o_[0]) if o_[0] > .5 else 0.
        if n in ('night', 'dawn'): kind = 'window view'; more = dict(view=[.455, 50, 97, 1.] if n == 'night' else [.47, 52, 93, 2.2]); glow = [1, 1, 1]; rep = None
        metal = min(1., q.get('metal', 0) or 0); L.add(nn, col, rough, metal, glow, tex, nor, rep, (q.get('strength') or 1.) * (3. if nor == 'plaster_normal' else 1.), kind, .08 * q.get('spec', .5) + .03 * q.get('coat', 0), ext='png' if kind == 'cutout' else 'jpg', more=more)
    L.add('far', rough=.95, f0=.02); L.add('far_lamp', rough=1., glow=(1, 1, 1))
FLAT = ('w_', 'f_', 'ceil', 'rug'); KIT = ('t_', 'table', 'leg', 'grey_cloth', 'paper', 'iron', 'brass', 'black', 'tape', 'undoor')
def parts(y, sun=True):
    """the film starts in front of a room that is cut open; here it gets the wall with the closed door that ends the last room, turned round"""
    O = parts_(y, sun)
    if y != Y[0]: return O
    E = P.START[P.NEW] + P.L[P.NEW]; W = [p for p in O if p['film'].startswith('w_')]; v, n, l, l2 = (np.concatenate([p[k] for p in W]) for k in ('v', 'n', 'l', 'l2')); w = (v[:, 1] < 1.2) & (abs(n[:, 0]) > .9) & (l.max(1) > .01); H = np.arange(0, 2.9, .1); at = lambda x: np.stack([x[w][abs(v[w][:, 2] - h) < .16].mean(0) for h in H]); A, B = at(l), at(l2); by = lambda X, z: np.stack([np.interp(z, H, X[:, i]) for i in range(3)], 1)
    for p in parts_(P.NEW, False):
        if p['film'] == 'undoor' or p['film'].startswith(('f_', 'ceil', 'c_', 'coat', 'Material')): continue
        t = (p['v'][p['i']][:, :, 1] > E - .16).all(1) & (abs(p['n'][p['i']][:, :, 0]).min(1) < 2)
        if not t.any(): continue
        j, i = np.unique(p['i'][t], return_inverse=True); q = {**p, **{k: p[k][j].copy() for k in ('v', 'n', 'u', 'c', 'l')}, 'i': i.reshape(-1, 3)}; q['v'][:, 1] = E - q['v'][:, 1] + .04; q['n'][:, 1] *= -1; g = q['l'].mean(1); g = np.clip(g / max(np.median(g), 1e-3), .15, 1.2)[:, None]; z = q['v'][:, 2]; q['l'] = by(A, z) * g * .55; q['l2'] = by(B, z) * g * .55; q['flags'] = ['LockBorder']; O.append(q)
    return O
def parts_(y, sun=True):
    z = np.load(WORK / f'raw/{y}.npz', allow_pickle=True); N = [str(n) for n in z['names']]; d = {k: z[k] for k in 'vnucim'}; l, l2 = (z[k].astype('f4') for k in ('l', 'l2')); l = np.maximum(l - np.load(WORK / f'raw/{y}_sun.npz')['s'], 0) if y == P.NEW and not sun else l; I, m = d['i'], d['m']; O = []
    for k in np.unique(m):
        n = N[k]; w = m == k; J = I[w].ravel(); a = np.repeat(w, 3); c8 = lambda x: u8(np.clip(x / SCALE, 0, 1) ** (1 / POWER)).astype('i8'); A, B = c8(l[a]), c8(l2[a]); key = np.c_[J, A[:, 0] << 40 | A[:, 1] << 32 | A[:, 2] << 24 | B[:, 0] << 16 | B[:, 1] << 8 | B[:, 2]]; _, f, g = np.unique(key, axis=0, return_index=True, return_inverse=True); j = J[f]
        O.append(dict(film=n, mat=name[n], v=d['v'][j].astype(float), n=d['n'][j].astype(float), u=d['u'][j].astype(float), c=d['c'][j, :3].astype(float), l=l[a][f], l2=None if y == P.NEW else l2[a][f], i=g.reshape(-1, 3)))
    from scipy.spatial import cKDTree
    dark = [p for p in O if p['l'].max() < .004 and max(M[p['film']].get('glow') or [0]) == 0]; clock = lambda p: (p['v'][:, 2] > 1.7) & (p['n'][:, 1] > .9)
    for p in O:                                                              # faces that were looked at from behind, and the faces of the clocks
        if p['film'] == 'paper' and y != P.NEW: w = clock(p); p['n'][w] *= -1; p['l'][w] = 0
        w = p['l'].max(1) < .004
        if w.any() and (p['film'] in ('paper', 'boot_knit')): a = [q for q in O if q is not p and q['film'] not in ('boot_knit', 'paper', 'black') and max(M[q['film']].get('glow') or [0]) == 0]; V = np.concatenate([q['v'] for q in a]); X = np.concatenate([q['l'] for q in a]); ok = X.max(1) > .01; d, j = cKDTree(V[ok]).query(p['v'][w], 12); p['l'][w] = X[ok][j].mean(1); p['l2'] is not None and p['l2'].__setitem__(w, np.concatenate([q['l2'] for q in a])[ok][j].mean(1))
    for p in O:                                                              # the round frame of the clock was made inside out
        if y == P.NEW or not p['film'].startswith('t_'): continue
        d = p['v'] - (-1.22, P.START[y] + P.L[y], 1.93); r = np.hypot(d[:, 0], d[:, 2]); w = (r < .18) & (r > .12) & (abs(d[:, 1]) < .25)
        if not w.any(): continue
        ax = unit(np.c_[d[w, 0], d[w, 1] * 0, d[w, 2]]) * .15; ax[:, 1] = np.median(d[w, 1]); out = (p['n'][w] * (d[w] - ax)).sum(1); k = np.flatnonzero(w); out.mean() < 0 and p['n'].__setitem__(k, -p['n'][k]); q = next(q for q in O if q['film'] == 'paper'); c = abs(q['v'] - (-1.22, 0, 1.93))[:, [0, 2]].max(1) < .16
        if c.any(): p['l'][k] = q['l'][c].mean(0); p['l2'][k] = q['l2'][c].mean(0)
    return O
def smooth(p, step):
    """baked with few samples: the light of a corner becomes the mean of its neighbours on the same flat side"""
    K = np.c_[np.round(p['v'] / .004), np.round(p['n'] * 8)].astype('i8'); _, a, b = np.unique(K, axis=0, return_index=True, return_inverse=True); b = b.ravel(); n = len(a); e = b[p['i']]; e = np.r_[e[:, :2], e[:, 1:], e[:, ::2]]; e = np.r_[e, e[:, ::-1]]
    for k in ('l', 'l2'):
        if p[k] is None: continue
        c = np.bincount(b, minlength=n); x = np.stack([np.bincount(b, p[k][:, i], n) for i in range(3)], 1) / c[:, None]; dg = np.bincount(e[:, 0], minlength=n)[:, None]
        for _ in range(step): s = np.stack([np.bincount(e[:, 0], x[e[:, 1], i], n) for i in range(3)], 1); x = (x * 2 + s * 2 / np.maximum(dg, 1)) / 4
        p[k] = x[b]
    return p
def rooms(only):
    for y in only or Y:
        O = sorted(parts(y, False), key=lambda p: p['film'] in ('night', 'dawn')); big = y == P.NEW; glow = lambda n: max(M[n].get('glow') or [0]) > 0
        for p in O:
            n = p['film']
            if n.startswith(FLAT): smooth(p, 2)
            if glow(n): p['l'] = np.zeros_like(p['v']); p['l2'] = None
            p.update(keep=1.)
            if n.startswith(FLAT): p.update(keep=.22, err=.004, lw=60.)
            elif n in ('paper', 'black'): pass
            elif n.startswith(KIT): p.update(keep=.30, err=.004)
            elif n.startswith(('mug', 'balloon', 'gold', 'party', 'dome')): p.update(keep=.42, err=.003)
            elif n.startswith(('boot',)): p.update(keep=.5, err=.002)
        O = [weld(p) for p in O]; n0 = sum(len(p['i']) for p in O); R = [p for p in O if p['keep'] < 1]; reduce(R, WORK / f'o{y}'); O = [p for p in O if len(p['i'])]; G = Map(L); T = lambda p: p | dict(v=p['v'])
        G.node(name=f'room_{y}', mesh=G.solid(f'room_{y}', O)); G.save(OUT / f'room_{y}.glb'); print(y, n0, '->', sum(len(p['i']) for p in O), flush=True)
def line():
    """every room once more, very simple and in one material, for the far end of the row"""
    G = Map(L); tot = 0
    for y in Y:
        O = []
        for p in parts(y):
            n = p['film']
            if max(M[n].get('glow') or [0]) > 0 or n.startswith(('marks', 'gold', 'party', 'mug', 'balloon', 'brass', 'iron', 'black', 'boot', 'tape', 'kid', 'photo', 'paper')) and n != 'paper0': continue
            if n.startswith(FLAT): smooth(p, 4)
            p = weld({**p, 'l2': None, 'u': np.zeros_like(p['u'])}); p['c'] = p['c'] * np.clip(mean[n], 0, 1)[None]; p.update(mat='far', keep=.02 if n.startswith(FLAT) else .10, err=.02, flags=['Prune']); O.append(p)
        reduce(O, WORK / f'f{y}'); O = [p for p in O if len(p['i'])]; at = np.cumsum([0] + [len(p['v']) for p in O]); q = dict(mat='far', i=np.concatenate([p['i'] + a for p, a in zip(O, at)]), **{k: np.concatenate([p[k] for p in O]) for k in ('v', 'n', 'u', 'c', 'l')}); g = []
        for p in parts(y):
            e = max(M[p['film']].get('glow') or [0])
            if e > 0 and not p['film'].startswith(('tv', 'night', 'dawn')): a, b = p['v'].min(0), p['v'].max(0); g.append((p['film'], p))
        lamps = []
        for n, p in g:
            _, w = np.unique(np.round(p['v'][:, 1:2] / 1.2), axis=0, return_inverse=True); w = w.ravel()
            for k in np.unique(w): v = p['v'][w == k]; a, b = v.min(0), v.max(0); bv, bi = box(a, b); lamps.append(dict(mat='far_lamp', v=bv, n=unit(bv - bv.mean(0)), u=bv[:, :2] * 0, c=np.tile(np.array(M[n]['glow'], float), (8, 1)), i=bi, l=np.zeros_like(bv)))
        G.node(name=f'line_{y}', mesh=G.solid(f'line_{y}', [q] + lamps)); tot += len(q['i']); print('line', y, len(q['i']), len(lamps), flush=True)
    G.save(OUT / 'line.glb'); print('line', tot)
def solid(only=None):
    """what somebody who walks runs into: walls, floors, frames, sofas, tables, the television and its shelf"""
    for y in only or Y:
        S = [(p['v'], p['i']) for p in parts(y) if p['film'].startswith(('w_', 'f_', 'ceil', 't_', 'table', 'undoor', 'Material_0.001', 'Material_0.010', 'grey_cloth')) or p['film'] == 'Material_0' or p['film'] in ('night', 'dawn')]; collision(S, OUT / f'room_{y}_collision.glb', f'room_{y}', WORK / f'c{y}', err=.03, small=.5)
AZ, EL = math.radians(47 + 5 * .45), math.radians(10.5 + 7 * .45)                     # the first morning sun of 2027
def scene():
    J = json.loads((WORK / 'report.json').read_text()); A = lambda y: P.START[y]; B = lambda y: P.START[y] + P.L[y]; Z = []; num = {y: k for k, y in enumerate(Y)}; rd = lambda y: np.load(WORK / f'raw/{y}.npz', allow_pickle=True)
    for y in Y:
        z = rd(y); amb = z['l'].mean(0); box_ = [r3(np.minimum(up((-2.1, A(y) - .1, -.1)), up((2.9, B(y) + .1, 2.9)))), r3(np.maximum(up((-2.1, A(y) - .1, -.1)), up((2.9, B(y) + .1, 2.9))))]; n = P.age(y); new = y == P.NEW; mid = lambda f: r3(up((.4, A(y) + f * P.L[y], 1.5)))
        on = [k for k, w in enumerate(Y) if w != y and (A(w) < B(y) + 32 and A(w) >= A(y) or B(w) > A(y) - 14 and A(w) < A(y))]; on = sorted(on, key=lambda k: abs(k - num[y]))[:12]
        lamps = [dict(at=r3(up(q['at'])), colour=r3(np.array(q['colour']) * 5.), size=.14) for q in J['lamps'] if q['name'].startswith((f'LC{y}_', f'LF{y}_'))]
        Z.append(dict(name=f'{y}, ' + ('somebody new' if new else f'{n} years old') + f', {P.L[y]:.1f} m' , year=y, file=f'room_{y}.glb', collision=f'room_{y}_collision.glb', box=box_, inside=[[r3(np.minimum(up((-2.3, A(y), -.5)), up((3.1, B(y), 3.2)))), r3(np.maximum(up((-2.3, A(y), -.5)), up((3.1, B(y), 3.2))))]], exposure=1., contrast=1.2, sat=1.04, ambient=r3(amb), fog=dict(colour=[.02, .015, .01] if not new else [.25, .2, .16], density=.0008), **(dict(sky=dict(top=[.5, .75, 1.1], low=[1.6, 1.3, .95], sun=dict(at=r3(up((-math.sin(AZ) * math.cos(EL), math.cos(AZ) * math.cos(EL), math.sin(EL))), 4), colour=r3(np.array([1., .74, .46]) * 18.375 / math.pi), size=.010))) if new else {}), lamps=[] if new else lamps, probes=[mid(.1), mid(.5), mid(.9)], sees=on + [len(Y)], next=[k for k in range(num[y] + 1, min(len(Y), num[y] + 14)) if k not in on][:4], **({} if new else dict(opens=True))))
    Z.append(dict(name='The row', row=True, file='line.glb', apart=True, box=[r3(np.minimum(up((-2.1, 0, 0)), up((2.9, B(P.NEW), 2.9)))), r3(np.maximum(up((-2.1, 0, 0)), up((2.9, B(P.NEW), 2.9))))], exposure=1., ambient=[.4, .33, .25], fog=dict(colour=[.02, .015, .01], density=.0008), probes=[r3(up((.4, 10, 1.5)))]))
    V = []; see = lambda nm, y, x, f, yaw, pitch: V.append(dict(name=nm, zone=num[y], at=r3(up((x, A(y) + f, .02))), look=r3(up((math.sin(math.radians(yaw)), math.cos(math.radians(yaw)), math.tan(math.radians(pitch)))))))
    for nm, y, x, f, yaw, p in (('1990, five years old', 1990, 0, .6, 9, 1), ('1990, the window', 1990, .9, 6.5, -62, 2), ('1994, the suitcase', 1994, 0, .5, 12, -6), ('1999', 1999, 0, .5, -4, -1), ('2004', 2004, 0, .4, 6, -1), ('2010', 2010, 0, .4, 0, -1), ('2016', 2016, 0, .3, 0, -2), ('2021', 2021, 0, .3, 0, -2), ('2026, two and a half metres', 2026, 0, .2, 0, -3), ('2027, somebody new', 2027, 0, 1.2, -4, 5), ('2027, the morning', 2027, .6, 40., -50, 5), ('2027, looking back', 2027, 0, 70., 180, 3)): see(nm, y, x, f, yaw, p)
    H = {**P.HEIGHT, 2006: 1.75}; eyes = [[round(A(y), 3), round(h - .09, 3)] for y, h in H.items()] + [[round(A(P.NEW) - 3.2, 3), 1.66], [round(A(P.NEW) + 1., 3), .56]]
    K = dict(name='each-room-is-one-year', title='Each Room Is One Year', walker='rooms', units='metres, Y up', light=dict(power=POWER, scale=SCALE), law='years', rules=dict(eyes=eyes), look=dict(tone='agx', bloom=.10), far=420, fov=62, bottom=-6, grid=2, sound=dict(tone='night', step='carpet', level=.3, shots=['firework_far']), years=[dict(year=y, age=P.age(y), start=round(A(y), 3), length=round(P.L[y], 3)) for y in Y], keys=[['Shift, Space', 'run, jump'], ['1 to 9, 0, -, =', 'years between 1990 and 2027'], ['F', 'fly (Shift: faster, Space and C: up and down)']], zones=Z, views=V); (OUT / 'scene.json').write_text(json.dumps(K, separators=(',', ':'))); print('MB', round(sum(f.stat().st_size for f in OUT.rglob('*') if f.is_file()) / 1e6, 1), 'sees', [len(z['sees']) for z in Z[:-1]])
if __name__ == '__main__':
    a = sys.argv[1:] or ['look', 'rooms', 'line', 'solid', 'scene']; yy = [int(x) for x in a if x.isdigit()]; look('look' in a); 'rooms' in a and rooms(yy); 'line' in a and line(); 'solid' in a and solid(yy); 'scene' in a and scene()
