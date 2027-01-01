"""python twins.py [cells|outside|scene] : the twin poolrooms -> the files of this map"""
import sys, os, json, pathlib, numpy as np
K = F_ = pathlib.Path(__file__).resolve().parent; OUT = K.parent; WORK = K / 'work'; sys.path[:0] = [str(K)]; os.chdir(F_)
from pack import *; import pack, mats, rooms, things, worlds, gates, stage, dim as D; from dim import *; SCALE = pack.SCALE; POWER = pack.POWER; L = Look(OUT); M = mats.M; WORK.mkdir(parents=True, exist_ok=True); OUT.mkdir(parents=True, exist_ok=True)
def look(draw):
    top = {}
    for q in M.values():
        if q['tex'] >= 0 and max(q['emis']) == 0: top[q['tex']] = max(top.get(q['tex'], 1.), max(q['c']))
    for i, n in enumerate(mats.TEX): L.gain[n] = top.get(i, 1.)
    for f, N, z in (('color', mats.TEX, ''), ('normal', mats.TEX, '_normal'), ('asset', mats.ASSET, '')) if draw else ():
        a = np.load(f'tex/{f}.npy', mmap_mode='r'); [L.picture(n + z, np.asarray(q)[::-1, :, :3], 2048 if f == 'asset' else 1024, 90, not z, top.get(i, 1.) if f == 'color' else 1.) for i, (n, q) in enumerate(zip(N, a))]
    for n, q in M.items():
        if q['kind'] == 9: continue
        t = mats.TEX[q['tex']] if q['tex'] >= 0 else mats.ASSET[q['asset']] if q['asset'] >= 0 else None; k = {1: 'glass', 7: 'drop', 8: 'water'}.get(q['kind']); glow = np.array(q['emis'], float) * mats.EMK.get(n, 1.) * (2. if t else 1.); L.add(n, q['c'], q['rough'], q['metal'], glow, t, mats.TEX[q['nrm']] + '_normal' if q['nrm'] >= 0 else None, q['s'] if q['s'] > 0 else None, 1., k, q['f0'], deep=[.045, .40, .42] if k == 'water' else None, see=.35 if k == 'water' else None)
z = np.load('data/scene.npz', allow_pickle=True); q_ = np.load('data/lit.npy').reshape(-1, 4); SETS = [tuple(a) for a in z['sets']]
def lit(n, cell=None): a = next(s for s in SETS if s[0] == n and (cell is None or s[3] == ID[cell])); w = q_[a[1]:a[1] + a[2]]; return sum(un9(w[:, k]) for k in range(3)), un9(w[:, 3])
AMB = {}; VAL = dict(A1=5., B1=5.75, A2=5., B2=5.77, A3=0., B3=0., A4=9.2, B4=8.); class_ = type('S', (), {})
def cells(only):
    TM = {}; tm = lambda n: TM.setdefault(n, split((rooms.leaves(4)['blade'] if n == 'blade' else things.mesh(n)).done(), mats.NAMES)); st = gates.State(40.); S_ = class_(); S_.names_leaf = type('L', (), {'__getitem__': lambda s, k: (None,)})(); stage.S_[0] = S_; info = {}
    for c in CELLS[:12]:
        if only and c not in only: continue
        p = int(c[1]); q = rooms.room(p) if c[0] in 'AB' else rooms.corridor(p); n = f'room{p}' if c[0] in 'AB' else f'corr{p}'; d = q.M.done(); l, lo_ = lit(n, c); assert len(l) == len(d['v']), (c, len(l), len(d['v'])); G = Map(L); P = [weld(x) for x in split(d, mats.NAMES, l, L2=lo_ if c[0] in 'AB' else None)]; G.node(name=f'{n}_{c}', mesh=G.solid(c, P)); A = np.concatenate([x['v'] for x in P]); lo, hi = A.min(0), A.max(0); used = np.unique(d['i']); amb = np.median(l[used][l[used].sum(1) > .01], 0); solid = [(x['v'], x['i']) for x in P if x['mat'] not in ('ulamp', 'sign', 'cloth')]
        if c[0] in 'AB':
            from kit import Mesh
            if c in st.water: nn, dd = np.asarray(st.water[c][0], float), st.water[c][1]; a, b, y0, y1, dp = POOL[p]; x0, x1 = (a, b) if p != 2 else (max(-HW, (dd + dp * nn[2]) / nn[0]) if nn[0] < 0 else -HW, HW); x0, x1 = (min(x0, x1), max(x0, x1)) if p != 2 else ((dd + dp * nn[2]) / nn[0], HW); zz = lambda x: (dd - nn[0] * x) / nn[2]; W = Mesh(); W.panel((x0, y0, zz(x0)), (x1 - x0, 0, zz(x1) - zz(x0)), (0, y1 - y0, 0), 'water', (1, 1, 1), 1.); G.node(name=f'water_{c}', mesh=G.solid(f'water_{c}', split(W.done(), mats.NAMES)))
            for nl, Ml in rooms.leaves(p).items():
                if nl == 'blade': continue
                e = Ml.done(); a, b = lit(nl, c); k = dict(mesh=G.solid(nl, [weld(x) for x in split(e, mats.NAMES, a, L2=b)])); G.node(name=nl, **k, **(dict(translation=r3(up((0, 9.2, 1.85)))) if nl == 'leaf3' else {}))
            o = np.linalg.inv(mat_(org(c))); th = A30 if p == 2 else 0.; ids = {}
            E_ = list(stage.seated(c, st, 40., th, VAL[c], 0., .5 if p == 3 else 0., 0.))
            if p == 3: E_ += [('blob', mat_(org(c)) @ mat_(b[:3]) @ np.diag([b[3]] * 3 + [1.]), None, c) for b in stage.blobs(40.)]
            for k, e in enumerate(E_):
                nm, m, tint = e[0], o @ e[1], e[2]
                if nm.startswith('leaf'): continue
                key = (nm, None if tint is None else tuple(np.round(tint, 3)), e[5] if len(e) > 5 else None)
                if key not in ids: T_ = [dict(x, c=x['c'] * (1. if tint is None else np.asarray(tint)) * (key[2] if key[2] and x['mat'] in ('ulamp', 'lens', 'sky') else 1.)) for x in tm('dropf' if nm == 'blob' else nm)]; ids[key] = G.solid(nm, T_)
                i = np.argmin(((d['v'] - m[:3, 3]) ** 2).sum(1) + 1e3 * (l.sum(1) < .02)); G.node(name=f'{nm}_{k}', mesh=ids[key], matrix=[round(float(x), 6) for x in turn(m).T.ravel()], extras=dict(light=r3(np.clip(l[i] * .4 + amb * .6, .01, 6))))
        G.save(OUT / f'cell_{c}.glb'); collision(solid, OUT / f'cell_{c}_collision.glb', c, WORK / f'c{c}', .012, .3); info[c] = dict(box=[lo.tolist(), hi.tolist()], amb=amb.tolist(), lamps=[dict(at=r3(up(a)), colour=r3(e), size=round(float(np.sqrt(4 * np.linalg.norm(u) * np.linalg.norm(v) / np.pi)), 3)) for a, u, v, e in q.L])
        (WORK / f'info_{c}.json').write_text(json.dumps(info[c]))
mat_ = lambda v: np.block([[np.eye(3), np.asarray(v, float)[:3, None]], [np.zeros((1, 3)), np.ones((1, 1))]])
def outside():
    P, C_, _ = worlds.build(); pl = json.loads((F_.parent / 'map/scene.json').read_text()); G = Map(L); use = {'hall': lambda p: abs(p[0]) < 85 and p[1] < 130, 'shaft': lambda p: abs(p[0] + 4.5) < 46 and abs(p[2]) < 62, 'grid': lambda p: abs(p[0]) < 118 and abs(p[2]) < 24, 'slope': lambda p: abs(p[0]) < 62 and abs(p[2] + p[0] * np.tan(A30)) < 26 or p[2] > 90, 'well': lambda p: abs(p[2]) < 62, 'void': lambda p: np.linalg.norm(p) < 300}; O, names = {}, {}
    for q in pl['places']:
        w = q['cell']
        if w not in use: continue
        m = np.array(q['m'], float); m[:3, 3] -= BASE[w]
        if use[w](m[:3, 3]): O.setdefault(w, []).append(dict(n=q['piece'], m=rows(m))); names[q['piece']] = names.get(q['piece'], 0) + 1
    parts, at = [], {}
    for n in names:
        d = P[n].M.done(); l, _ = lit(n); X_ = split(d, mats.NAMES, l); tr = sum(len(x['i']) for x in X_); most = 2600 if n[:4] == 'nook' else 3600 if n[:4] == 'roof' else 1600 if n == 'slab' else 1400 if n == 'rails' else 1e9; k = min(1., most / tr); at[n] = (len(parts), len(parts) + len(X_)); parts += [dict(x, keep=k if len(x['i']) > 60 else 1., err=.05 if k < 1 else .002, flags=['Prune'] if k < 1 else []) for x in X_]
    keep = [i for i, x in enumerate(parts) if x['keep'] < 1]; reduce([parts[i] for i in keep], WORK / 'o'); tot = {}
    for n, (a, b) in at.items(): G.node(name=n, mesh=G.solid(n, [x for x in parts[a:b] if len(x['i'])])); tot[n] = sum(len(x['i']) for x in parts[a:b])
    G.save(OUT / 'outside.glb'); (OUT / 'places.json').write_text(json.dumps(O, separators=(',', ':'))); print({w: (len(v), sum(tot[e['n']] for e in v)) for w, v in O.items()})
    # stars: small bright tetrahedra far out
    g = np.random.default_rng(54); n = 1700; p = unit(g.normal(size=(n, 3))) * 300; s = .16 + .55 * g.random(n) ** 5; t = np.array([[1, 1, 1], [1, -1, -1], [-1, 1, -1], [-1, -1, 1.]]); v = (p[:, None] + t[None] * s[:, None, None]).reshape(-1, 3); i = (np.array([[0, 1, 2], [0, 3, 1], [0, 2, 3], [1, 3, 2]])[None] + np.arange(n)[:, None, None] * 4).reshape(-1, 3); G = Map(L); L.add('star', rough=1., glow=(5., 5.4, 6.)); G.node(name='stars', mesh=G.solid('stars', [dict(mat='star', v=v, n=np.repeat(unit(t)[None], n, 0).reshape(-1, 3), u=v[:, :2] * 0, c=np.ones_like(v), i=i)])); G.save(OUT / 'stars.glb')
def scene():
    st = gates.State(0.); Z = []; I = {c: json.loads((WORK / f'info_{c}.json').read_text()) for c in CELLS[:12]}; W_ = 22.7
    for c in CELLS[:12]:
        q = I[c]; p = int(c[1]); o = org(c) - BASE[p - 1]; lo, hi = np.array(q['box'][0]), np.array(q['box'][1]); amb = np.array(q['amb']); air = gates.AIR[c]; room = c[0] in 'AB'; f = lambda a, b: [r3(np.minimum(up(a), up(b))), r3(np.maximum(up(a), up(b)))]
        e = dict(name=f'Room {c[0]}, pair {p}' if room else f'Corridor {p}', cell=c, pair=p, at=r3(turn(mat_(o + (W_ * (p - 1), 0, 0))).T.ravel(), 5), file=f'cell_{c}.glb', collision=f'cell_{c}_collision.glb', box=f(lo - .05, hi + .05), inside=[f((-HW - .35, -.2, -3), (HW + .35, 30, 5))] if room else [f((X0C - DTH, -6, -3), (X1C + DTH, -.2, 5))], exposure={1: 1., 2: 1., 3: 1.18, 4: 1.95}[p], sat=1.06, ambient=r3(amb), fog=dict(colour=r3(air[:3]), density=air[3]), lamps=q['lamps'], probes=[r3(up(v)) for v in (((-2.2, 4.5, 1.6), (2., 3., 1.7), (1., 7., 1.7)) if room else ((0., -1.9, 1.6), (4.6, -1.9, 1.6), (9.2, -1.9, 1.6)))], sound=dict(water=.5 if room and p != 3 else .12))
        if c in st.water: n, d = st.water[c]; n = up(n); e.update(water=round(float(d), 4), ripple=.03, caustic=.8); (e.update(water_normal=r3(n, 5)) if p == 2 else None)
        if room: e.update(outside=gates.OUT[c], reads_kg=VAL[c])
        Z.append(e)
    for w in ('hall', 'shaft', 'slope', 'grid', 'well', 'void', 'star'):
        air = gates.AIR[w]; Z.append(dict(name='Outside', outside_of=[c for c, o in gates.OUT.items() if o == w], world=w, apart=True, at=r3(np.eye(4).ravel()), box=[[-150, -130, -140], [150, 130, 0]], ambient=r3(np.array(air[:3]) * .9), exposure=1., fog=dict(colour=r3(air[:3]), density=air[3]), probes=[[0, 1.5, -5.]], **(dict(things=w) if w != 'star' else dict(file='stars.glb'))))
    i = {c: k for k, c in enumerate(CELLS[:12])}; V = [dict(name='The corridor in front of the twins', zone=i['C1'], at=r3(up((4.6, -3.0, 0.02))), look=r3(up((-.25, 1, -.02)))), *[dict(name=f'Room {c[0]}, pair {c[1]}', zone=i[c], at=r3(up(org(c) - BASE[int(c[1]) - 1] + (W_ * (int(c[1]) - 1) - 2.4, 1.6, .02))), look=r3(up((.34, 1, -.03)))) for c in CELLS[:8]]]
    J = dict(name='two-identical-poolrooms', title='Two Identical Poolrooms', walker='rooms', units='metres, Y up', light=dict(power=POWER, scale=SCALE), law='twins', rules=dict(period=W_ * 4, pair=W_, lean=30, goes_by=dict(shaft=[0, 1, 0, 20.], grid=[-1, 0, 0, 72.], well=[0, -1, 0, 15.]), speed=dict(B1=[2.2, 1.47, 9.], B2=[8., 5.66, 20.], B3=[1., 9.81, 24.], A4=[30., 0, 30.]), slope=30), things=dict(file='outside.glb', places='places.json', cell=30), look=dict(tone='aces', bloom=.10), far=330, bottom=-60, sound=dict(tone='pool', step='tile', level=.45), keys=[['Shift, Space', 'run, jump. Without weight: W A S D push you the way you look'], ['E', 'the outer door of the room you are in'], ['G', 'weight on or off'], ['1 to 9', 'the corridor, then the rooms A and B of the four pairs'], ['F', 'fly (Shift: faster, Space and C: up and down)']], zones=Z, views=V)
    (OUT / 'scene.json').write_text(json.dumps(J, separators=(',', ':'))); print('MB', sum(f.stat().st_size for f in OUT.rglob('*') if f.is_file()) / 1e6)
if __name__ == '__main__':
    a = sys.argv[1:] or ['look', 'cells', 'outside', 'scene']; look('look' in a); 'cells' in a and cells([x for x in a if x in CELLS]); 'outside' in a and outside(); 'scene' in a and scene()
