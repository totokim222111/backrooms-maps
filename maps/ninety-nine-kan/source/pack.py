"""python pack.py [folder with light_*.npz] : shapes and baked light of the whole house -> film/pack, one file for each zone. The light files come from bake.py (data/)."""
import json, pathlib, sys, numpy as np
from kit import *
from scipy.spatial import cKDTree
import plan, house, light
R = pathlib.Path(__file__).resolve().parent; D = pathlib.Path(sys.argv[1]) if len(sys.argv) > 1 else R / 'data'; light.PACK.mkdir(parents=True, exist_ok=True)
TEX = ['jangpan', 'hanji', 'window', 'maru', 'pine', 'lacquer', 'jeondol', 'granite', 'plaster', 'roof', 'soot', 'blockwall', 'rubble', 'patjuk', 'rice', 'bark', 'grain', 'dirt']
ART = ['shelf1', 'shelf2', 'five', 'flowers', 'inkhills', 'chest', 'quilts', 'beam', 'coffer', 'dragons', 'throne', 'smear', 'smear2', 'plaque']
# kind: 0 plain 1 oiled paper floor 2 boards 3 tiles 4 wall paper 5 window paper 6 metal 7 lamp 8 ember 9 flame 10 snow 11 clear picture 12 picture 13 porridge/glaze
# material: (kind, picture, metres per repeat, roughness, relief, gloss)
M = dict(jangpan=(1, 'jangpan', 1.7, .30, .55, 1.), hanji=(4, 'hanji', 1.5, .95, .6, .0), paper=(5, 'window', 1.15, .9, .5, .0), maru=(2, 'maru', 1.1, .34, .7, .8), wood=(0, 'pine', .85, .62, 1., .35), redwood=(0, 'lacquer', 1.3, .42, .6, .8), jeondol=(3, 'jeondol', 1.2, .36, .5, .7), granite=(0, 'granite', 1.5, .85, .8, .1), plaster=(0, 'plaster', 2., .95, .5, 0.), roof=(0, 'roof', .9, .8, .7, .15), soot=(0, 'soot', 1.4, .8, 1.3, .1), blockwall=(0, 'blockwall', 1.75, .9, 1.6, .05), rubble=(0, 'rubble', 1.7, .9, 1.8, .05), snow=(10, 'grain', .7, .8, .3, .2), brass=(6, 'grain', .22, .24, .25, 1.), patjuk=(13, 'patjuk', .16, .16, .5, 1.), rice=(13, 'rice', .06, .3, .3, .8), onggi=(13, 'grain', .8, .22, .3, 1.), bark=(0, 'bark', .85, .95, 1.6, 0.), flame=(9, 'grain', 1., 1., 0., 0.), black=(0, 'grain', .6, .28, .25, .55), silk=(0, 'grain', .25, .5, .5, .5), fruit=(13, 'grain', .2, .3, .2, .8), board=(0, 'pine', .85, .60, 1., .35), plain=(0, 'grain', 1., .7, .4, .1), greenwood=(0, 'pine', 1.1, .6, .6, .2), brick=(0, 'granite', 1., .9, .6, .05), dirt=(0, 'dirt', .9, .95, 1.5, 0.), iron=(6, 'grain', .3, .5, .5, .5), lamp=(7, 'window', .9, .9, .4, 0.), ember=(8, 'grain', .3, .9, .5, 0.), smear=(11, 'smear', 0, .3, 0., .8), smear2=(11, 'smear2', 0, .3, 0., .8), throne=(11, 'throne', 0, .35, 0., .8), **{k: (12, k, 0, {'chest': .42, 'dragons': .3}.get(k, .6), 0., {'chest': .6, 'dragons': .9}.get(k, .2)) for k in ('shelf1', 'shelf2', 'five', 'flowers', 'inkhills', 'chest', 'quilts', 'beam', 'coffer', 'dragons', 'plaque')})
def whole(V, N, I):
    """the middle of a round grid has no normal of its own: it takes the one of its triangles"""
    bad = np.linalg.norm(N, axis=1) < .5
    if bad.any(): T = I[bad[I].any(1)]; g = np.cross(V[T[:, 1]] - V[T[:, 0]], V[T[:, 2]] - V[T[:, 0]]); m = N[T].sum(1); g *= np.where((g * m).sum(1) < 0, -1, 1)[:, None]; s = np.zeros_like(N); [np.add.at(s, T[:, k], g) for k in range(3)]; N = N.copy(); N[bad] = unit(s[bad])
    return N
def main():
    P = house.build(); E = {}; lum = np.array([.3, .59, .11]); r4 = lambda v: [round(float(x), 4) for x in v]
    for f in sorted(D.glob('light_*.npz')):
        if f.stem != 'light_line': z = np.load(f); e = z['E'].astype(np.float32); E.update({str(n): e[a:a + k] for n, (a, k) in zip(z['names'], z['at'])})
    by = {p['name']: p for p in P}
    for nm, src, k in (('patchcourt', ('ground', 'inground'), 1.), ('patchinner', ('inground', 'ground'), 1.), ('patchwell', ('wground', 'wcrawl'), .6)):        # these were not in the bake: they take the light of the ground next to them
        q = [(by[s]['mesh'].arrays(), E[s]) for s in src if s in E]; up = [a[1][:, 2] > .8 for a, _ in q]
        if not q: continue
        V = np.concatenate([a[0][u] for (a, _), u in zip(q, up)]); L = np.concatenate([e[u] for (_, e), u in zip(q, up)]); to = by[nm]['mesh'].arrays()[0]; E[nm] = L[cKDTree(V[:, :2]).query(to[:, :2])[1]] * k
        if nm == 'patchinner' and 'ground' in E: far = to[:, 1] > np.where(to[:, 0] > 6.7, 28.9, 33.3); g = by['ground']['mesh'].arrays()[0]; E[nm][far] = E['ground'][cKDTree(g[:, :2]).query(to[far, :2])[1]]         # behind the house
    for s in (0, 1):                                                                       # in the bake the wall of the giant room stood in front of these two galleries: they take the light of the west side
        A, B = by[f'w{s}S']['mesh'].arrays(), by[f'w{s}W']['mesh'].arrays(); c = np.array([plan.FX, plan.WC, 0]); turn = lambda q: np.stack([-q[:, 1], q[:, 0], q[:, 2]], -1)       # west becomes south
        if f'w{s}W' in E: e = E[f'w{s}W'][cKDTree(np.c_[turn(B[0] - c), turn(B[1]) * .2]).query(np.c_[A[0] - c, A[1] * .2])[1]].copy(); e[:, :, 1:] = e[:, :, 1:].mean(2, keepdims=True); E[f'w{s}S'] = e
    zones, parts, line = {}, [], np.load(D / 'light_line.npz'); steam = []
    for p in P: zones.setdefault(p['zone'], []).append(p)
    J = dict(zones={}, parts=parts); total = 0
    for z, ps in zones.items():
        L, nv, ni, extra = [], 0, 0, b''
        for p in ps:
            V, N, U, C, Mt, I = p['mesh'].arrays(); N = whole(V, N, I); n = len(V); q = dict(m=Mt[:, None], i=I.ravel()); lo, sz = V.min(0), np.maximum(np.ptp(V, axis=0), 1e-6); u0, us = U.min(0), np.maximum(np.ptp(U, axis=0), 1e-6)
            q['p'] = np.round((V - lo) / sz * 65535).astype(np.uint16); q['u'] = np.round((U - u0) / us * 65535).astype(np.uint16); q['n'] = np.clip(np.round(N * 127), -127, 127).astype(np.int8).view(np.uint8); q['c'] = np.clip(np.round(C / 2 * 255), 0, 255).astype(np.uint8); e = E.get(p['name'])
            if e is None or len(e) != n:
                if p['name'] != 'wshell' and z not in ('line', 'linefar'): print('no light for', p['name'])
                e = np.zeros((n, 2, 4, 3), np.float32)
            for k, a, b in ((0, 'w', 'wr'), (1, 's', 'sr')): l = np.maximum(e[:, k, 0] @ lum, 1e-5); q[a] = light.rgb9e5(e[:, k, 0])[:, None]; q[b] = np.clip(e[:, k, 1:] @ lum / l[:, None] / 4 * 255, 0, 255).astype(np.uint8)
            o = dict(name=p['name'], zone=z, kan=p['kan'], v=[nv, n], i=[ni, len(q['i'])], box=[[float(x) for x in lo], [float(x) for x in sz]], uv=[[float(x) for x in u0], [float(x) for x in us]])
            if 'dyn' in p: o.update(dyn=p['dyn'], pivot=r4(p['pivot']))
            if z in ('line', 'linefar'): t = line[z].astype(np.float16); r = np.zeros((t.shape[1], t.shape[0], 4), '<f2'); r[..., :3] = t.transpose(1, 0, 2); o['resp'] = [len(extra), t.shape[1], t.shape[0]]; extra += r.tobytes()
            parts.append(o); L.append(q); nv += n; ni += len(q['i']); v = V[Mt == MATS.index('patjuk')]
            while len(v): d = np.linalg.norm(v - v[0], axis=1) < (.4 if z != 'giant' else 6); w = v[d]; steam.append(r4([*(w.min(0) + w.max(0)) / 2, float(np.ptp(w[:, 0]) / .15)])); v = v[~d]
        a, b = light.write(z, L, extra); total += b; J['zones'][z] = dict(file=f'{z}.bin.gz', v=nv, i=ni, bytes=b, raw=a); print(z, len(ps), 'pieces', nv, 'corners', ni // 3, 'triangles', round(a / 1e6, 1), '->', round(b / 1e6, 1), 'MB', flush=True)
    J.update(surfaces=[dict(name=n, kind=M[n][0], picture=(ART if M[n][0] in (11, 12) else TEX).index(M[n][1]), metres=M[n][2], roughness=M[n][3], relief=M[n][4], gloss=M[n][5]) for n in MATS], tex=TEX, art=ART, steam=steam, lamps=[r4(q) for q, _ in house.LAMPS], niche=r4(house.niche_at()), king=r4(house.king_bowl()), plan={k: float(getattr(plan, k)) for k in ('K', 'FL', 'H', 'FX', 'FZ', 'Y0', 'G0', 'G1', 'GS', 'WS', 'WC', 'WE', 'WA', 'WV', 'WH', 'T0', 'TD', 'TW')})
    (light.PACK / 'pack.json').write_text(json.dumps(J, separators=(',', ':'))); print('all', round(total / 1e6, 1), 'MB')
if __name__ == '__main__': main()
