"""pack.py: collision, railway, places and materials -> game/out/scene.json, infinite_toy_store_collision.glb"""
import sys, os, json, pathlib, numpy as np
HERE = pathlib.Path(__file__).resolve().parent; ROOT = HERE.parent; OUT = HERE / 'out'; sys.path[:0] = [str(HERE), str(ROOT)]; os.chdir(ROOT)
import store, story as St; from store import GX, ROWS, CELL, HC, WY, RS, ZT, HOLE, RB, BH; from mats import M as MT, NAMES, TEX; from rt import EMK; from glb import Glb; from export import C3
B = {0: [], 1: []}; C = {0: [], 1: []}                                               # boxes x0 x1 z0 z1 height, round things x z radius height (glTF axes: z = -y)
for c in (0, 1):
    for x in GX:
        for s in (-1, 1):
            y0, y1 = (1.5, 10.5) if s > 0 else (-10.5, -1.5)
            if c and abs(x) < 5: y0, y1 = (3.3, 10.5) if s > 0 else (-10.5, -8.1)
            if c and abs(x) < 2 and s > 0: y0 = 3.9
            B[c].append([x - .46, x + .46, -y1 - .04, -y0 + .04, 1.58])
    for x, y in [(-10.5, 0), (10.5, 0)] + ([] if c else [(1.5, 0)]): B[c].append([x - .27, x + .27, -y - .27, -y + .27, HC])
    for k, x, y in [('cage', -7.5, .0), ('horse', 7.6, .15), ('tree', 9.6, -.75), ('tree', -9.4, .8), ('gifts', 9.4, .55)] + ([] if c else [('cage', 4.5, 0), ('tree', -1.5, 0), ('gifts', -3.6, .2)]) + [('tree', -10.3, 11.3), ('gifts', 7.5, 11.25), ('cage', -4.5, 11.35)]:
        if k == 'horse': B[c].append([x - .95, x + .75, -y - .60, -y + .60, 1.0])
        elif k == 'gifts': B[c].append([x - .95, x + .95, -y - .24, -y + .24, .72])
        elif k == 'cage': C[c].append([x, -y, .46, 1.3])
        else: C[c].append([x, -y, .34, 2.0])
C[1].append([0., 1.9, RB + .02, BH])
g = Glb('The Infinite Toy Store'); m = g.mat(name='collision', pbrMetallicRoughness=dict(baseColorFactor=[.6, .6, .6, 1])); H = CELL / 2; tot = 0
def solid(name, L):
    global tot
    P, I = [], []
    for v, i in L: I.append(np.asarray(i) + sum(map(len, P))); P.append(np.asarray(v, 'f4'))
    P, I = np.concatenate(P), np.concatenate(I); P = P[I].reshape(-1, 3); n = np.cross(P[1::3] - P[::3], P[2::3] - P[::3]); n = np.repeat(n / np.linalg.norm(n, axis=1, keepdims=True), 3, 0).astype('f4'); tot += len(I); g.node(True, name=name, mesh=g.mesh(name, [dict(attributes=dict(POSITION=g.acc(P, 'VEC3', mm=True), NORMAL=g.acc(n, 'VEC3')), indices=g.index(np.arange(len(P)), len(P)), material=m)]))
def box(x0, x1, z0, z1, h, y=0.): v = [(x, q, z) for x in (x0, x1) for q in (y, h) for z in (z0, z1)]; return v, [(0, 1, 3), (0, 3, 2), (4, 6, 7), (4, 7, 5), (0, 4, 5), (0, 5, 1), (2, 3, 7), (2, 7, 6), (0, 2, 6), (0, 6, 4), (1, 5, 7), (1, 7, 3)]
def drum(x, z, r, h, n=24): a = np.arange(n) * 2 * np.pi / n; v = [(x + r * np.cos(t), q, z + r * np.sin(t)) for t in a for q in (0, h)] + [(x, h, z)]; I = []; [I.extend([(2 * i, 2 * i + 1, 2 * j + 1), (2 * i, 2 * j + 1, 2 * j), (2 * i + 1, 2 * n, 2 * j + 1)]) for i in range(n) for j in ((i + 1) % n,)]; return v, I
for c, n in enumerate(('store_cell', 'display_cell')):
    L = [box(-H, H, -H, H, 0., -.2)] + [box(*b) for b in B[c]] + [drum(*q) for q in C[c]]
    if c == 0: L.append(box(-H, H, -H, H, HC + .2, HC))
    else:                                                                            # ceiling with the round opening
        a = np.arange(32) * 2 * np.pi / 32; sq = lambda t: np.array([np.clip(np.cos(t) * 1.5, -1, 1), np.clip(np.sin(t) * 1.5, -1, 1)]); wz = -WY; v = [(RS * np.cos(t), HC, wz + RS * np.sin(t)) for t in a] + [(4 * sq(t)[0], HC, wz + 4 * sq(t)[1]) for t in a]; I = []; [I.extend([(i, (i + 1) % 32, 32 + (i + 1) % 32), (i, 32 + (i + 1) % 32, 32 + i)]) for i in range(32)]; L.append((v, I)); L += [box(-H, -4, -H, H, HC + .2, HC), box(4, H, -H, H, HC + .2, HC), box(-4, 4, -H, wz - 4, HC + .2, HC), box(-4, 4, wz + 4, H, HC + .2, HC)]
        v = [(RS * np.cos(t), q, wz + RS * np.sin(t)) for t in a for q in (HC, ZT)]; L.append((v, [q for i in range(32) for j in ((i + 1) % 32,) for q in ((2 * i, 2 * i + 1, 2 * j + 1), (2 * i, 2 * j + 1, 2 * j))]))
    solid(n + '-colonly', L)
g.save(OUT / 'infinite_toy_store_collision.glb'); print('collision', tot, 'triangles')
mats = {}
for k in NAMES:
    q = MT[k]; e = np.array(q['emis'], float); a = int(q['asset']); t = f'asset{a}' if k[:2] == 'a_' else TEX[int(q['tex'])] if q['tex'] >= 0 else None; mats[k] = dict(texture=t, normal=TEX[int(q['nrm'])] + '_normal' if q['nrm'] >= 0 and k[:2] != 'a_' else None, rough=float(q['rough']), f0=float(q['f0']), mirror=int(q['refl'] > .5), metal=int(q['metal'] > .5), emission=[round(float(v) * EMK.get(k, 1.), 3) for v in e])
P = St.PATH[::10]; f = lambda x, y, z: [round(float(x), 4), round(float(z), 4), round(float(-y), 4)]
cfg = dict(title='The Infinite Toy Store', walker='infinite-toy-store', units='metres', up='Y (glTF)', files=dict(store='store_cell.glb', display='display_cell.glb', toys='toys.glb', toy_places='toys.json', toys_far='toys_far.glb', bulbs='bulbs.json', train='train.glb', eye='eye.glb', visitor='visitor.glb', collision='infinite_toy_store_collision.glb', textures='textures/'),
    note='The cell with the display stands once, at the origin. The other cell repeats around it, every 24 m, without end.', cell=CELL, ceiling=HC, lamps=dict(x_every=3., x_first=1.5, z_every=6., z_first=3., size=[.6, 1.2], free_around_window=RS + .35), inside=dict(scale=1 / 300, hole=f(*HOLE), hole_radius=RS / 300, window=f(0, WY, ZT), window_radius=RS, how='A point p just above the hole of this store is the point (p - hole) * 300 + window of the store inside it.', seconds_behind=St.LAG),
    collision=dict(boxes={('store', 'display')[k]: np.round(B[k], 3).tolist() for k in B}, round={('store', 'display')[k]: np.round(C[k], 3).tolist() for k in C}), railway=dict(points=[[round(float(x), 3), round(float(-y), 3)] for x, y in P], length=round(float(St.PLEN), 3), wagons=[0., .43, .83, 1.23, 1.63, 2.03], speed=.62),
    light=dict(_LIGHT='value * value * 4 = light of the ceiling lamps', _GLOW='value * value * 4 = light of the strings of bulbs, the village and the tree', fog=dict(density=.0095, colour=[.62, .58, .48])), starts=dict(start=dict(at=[0, 0, 3.5], look=[0, 0, 1]), display=dict(at=[0, 0, 3.32], look=[0, -.4, -1]), bears=dict(at=[6.0, 0, 6.5], look=[0, 0, -1]), robots=dict(at=[-6., 0, 7], look=[0, 0, 1]), far=dict(at=[36, 0, 36], look=[-1, 0, 0])), materials=mats)
json.dump(cfg, open(OUT / 'scene.json', 'w', encoding='utf-8'), indent=1); print('scene.json', len(mats), 'materials', len(P), 'points of railway', St.PLEN)
