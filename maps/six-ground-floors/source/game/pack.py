"""pack.py: scene.json with materials, sizes, lamps, views, and the grid of light for moving things -> game/out"""
import sys, os, json, numpy as np, pathlib
HERE = pathlib.Path(__file__).resolve().parent; ROOT = HERE.parent; W = HERE / 'work'; OUT = HERE / 'out'; sys.path[:0] = [str(HERE), str(W), str(ROOT)]; os.chdir(ROOT)
import story as St, city; from mats import M as MT, TEX, NAMES; from rt import EMK, TEM; from export import un9, C3
z = np.load(W / 'data/probes.npz'); n = int(z['n']); L = un9(z['lit']).reshape(n, n, n, 6, 12, 3); ok = z['ok'].reshape(n, n, n) > .5; al = L.sum(4); rest = L[..., 4:12, :].sum(4) - .5 * L[..., 10, :]; lum = np.array([.3, .59, .11]); r = np.clip((rest @ lum) / np.maximum(al @ lum, 1e-4), 0, 1); A = np.concatenate([al, r[..., None]], -1)
own = z['own'].reshape(n, n, n, 6)[..., 0]; have = ok.copy()
for _ in range(6):                                                                 # points inside walls take the light of their neighbours
    S = np.zeros_like(A); C = np.zeros((n, n, n)); B = A * have[..., None, None]
    for a in range(3):
        for d in (-1, 1): q = np.roll(B, d, a); h = np.roll(have, d, a); i = [slice(None)] * 3; i[a] = 0 if d == 1 else -1; q[tuple(i)] = 0; h[tuple(i)] = False; S += q; C += h
    new = ~have & (C > 0); A[new] = S[new] / C[new][:, None, None]; have |= new
A[~have] = .02
# film axes x y z, sides +x -x +y -y +z -z  ->  glTF x' = x, y' = z, z' = -y; stored [side][z'][y'][x']
G = A.transpose(2, 1, 0, 3, 4)                                                        # x y z
G = G.transpose(0, 2, 1, 3, 4)[:, :, ::-1]                                            # x' y' z'
G = G[:, :, :, [0, 1, 4, 5, 3, 2]].transpose(3, 2, 1, 0, 4); G.astype('<f2').tofile(OUT / 'light/probes.bin'); print('grid', G.shape, (OUT / 'light/probes.bin').stat().st_size >> 10, 'KB good', ok.mean().round(3))
f = lambda p: [round(float(v), 3) for v in np.asarray(p, float) @ C3.T]; wp = city.wp; FR = city.FR
mats = {}
for k in NAMES:
    if k in ('a_red', 'a_cam', 'a_dress', 'a_suit', 'a_loco', 'a_pop'): continue
    q = MT[k]; e = np.array(q['emis'], float); g = TEM.get(k, 0); t = k[2:] if k[:2] == 'a_' else TEX[q['tex']] if q['tex'] >= 0 else None
    mats[k] = dict(texture=t, normal=(TEX[q['nrm']] + '_normal') if q['nrm'] >= 0 else None, rough=q['rough'], f0=q['f0'], mirror=int(q['refl'] > .5), metal=int(q['metal']), emission=[round(float(v) * EMK.get(k, 1.), 3) for v in e], picture_glow=g, switched=int(q['sw']), kind=['solid', 'glass', 'water', 'steam'][q['kind']])
starts = {str(k): dict(at=f(wp(k, u, v, .02)), look=f(np.array(FR[k][0]) * a + np.array(FR[k][1]) * b), up=f(FR[k][2])) for k, (u, v, a, b) in {1: (6.4, -5.2, -1, .55), 2: (-13, -1.4, 1, .1), 3: (9.5, -2.2, -1, .3), 4: (14, -3.9, -1, .4), 5: (5.2, 1.2, -1, .4), 6: (11, -1.2, -1, .15)}.items()}
views = {}
for name, t in dict(window=20., wide=77.5, court=100., from_above=160., elevator=262., crowd=300., pool=222., train=190.).items(): p, x, y, d = St.cam(t); views[name] = dict(at=f(p), look=f(d), up=f(np.cross(x, d)), fov=round(St.fov(t), 1), film_second=t)
cfg = dict(title='Six Ground Floors', walker='six-ground-floors', files=dict(map=['shell.glb'] + [f'floor_{k}.glb' for k in range(1, 7)], things='things.glb', collision='six_ground_floors_collision.glb', moving='moving.json', film='film.json', textures='textures/'), units='metres', up='Y (glTF) on floor 1; every floor has its own, see gravity',
 note='The mall is the inside of a cube, origin in its middle. Blender x, y, z -> glTF x, z, -y.', size=dict(half_side=36., flat_half=24., stairs=dict(rise=12., run=12., steps=40), shops_per_floor=16, water_ball_radius=6.), gravity=dict(module='gravity/gravity.js', weightless_radius=9.),
 light=dict(vertex=dict(_LIGHT='rgb: (value ^ 2) * 6.25 = light of all lamps except the one in the water', _STATE='x: how much of the water lamp is seen, y: share of the light that is left when this floor is closed, z * 255 / 32: floor, w * 255 / 64: quarter'), probes=dict(file='light/probes.bin', size=[n, n, n], step=float(z['s']), origin=[-(n - 1) / 2 * float(z['s'])] * 3, sides=['+x', '-x', '+y', '-y', '+z', '-z'], format='half float rgba, order side z y x, a = share left when the floor is closed'), water_lamp=dict(colour=[1., .72, .42], intensity=5200., radius=.27)),
 closing=dict(order=[6, 3, 2, 4, 5, 1], quarters={str(k): list(v) for k, v in St.ORDER.items()}, seconds_between_quarters={str(k): v for k, v in St.GAP.items()}), lift=dict(at=f((7.6, 0, 0)), axis=f((0, 1, 0)), floors=[4, 5], middle_above_floor=float(St.CAB)), starts=starts, views=views, materials=mats)
json.dump(cfg, open(OUT / 'scene.json', 'w', encoding='utf-8'), indent=1); print('scene.json', len(mats), 'materials')
