"""python pack.py   all geometry -> web/pack/geo.bin|json (32 byte vertices: position, normal, uv, colour + tint weight, material), instances -> inst.bin; the same for Blender -> data/geo.npz"""
import json, pathlib, sys, numpy as np
from dim import *
import kitn, layout, works, hall, ground
from kitn import Part, move
R = pathlib.Path(__file__).resolve().parent; TEX = json.load(open(R / 'data/tex.json'))
# material: layer, metres per repeat (0 = the layer's own), roughness factor, metallic, relief, kind (0 plain surface, 1 room behind glass, 2 leaf, 3 light, 4 ceiling light, 5 lamp shade, 6 dark glass, 7 picture, 8 clear glass, 9 water, 10 car paint)
MATS = dict(render=('render', 0, 1, 0, 1, 0), concrete=('concrete', 0, 1, 0, 1, 0), asphalt=('asphalt', 0, 1, 0, 1, 0), paving=('paving', 0, 1, 0, 1, 0), grass=('grass', 0, 1, 0, 1, 0), bark=('bark', 0, 1, 0, 1, 0), rooftile=('rooftile', 0, 1, 0, 1, 0), roof=('roof', 0, 1, 0, 1, 0), ribbed=('ribbed', 0, 1, 0, 1, 0), cloth=('cloth', 0, 1, 0, 1, 0),
    wood=('wood', 0, 1, 0, 1, 0), metal=('plain', 0, 1.0, 0, .6, 0), carpaint=('plain', 0, .5, 0, .0, 10), rubber=('plain', 0, 1.5, 0, 1, 0), plain=('plain', 0, 1, 0, .6, 0), steel=('steel', 0, 1, 1, 1, 0), terrazzo=('terrazzo', 0, 1, 0, 1, 0), walnut=('walnut', 0, 1, 0, 1, 0), velour=('velour', 0, 1, 0, 1, 0), plaster=('render', 2.6, 1, 0, .8, 0), brass=('plain', 0, .55, 1, .3, 0),
    wallpaper=('wallpaper', 0, 1, 0, 1, 0), carpet=('carpet', 0, 1, 0, 1, 0), ctile=('ctile', 0, 1, 0, 1, 0), drywall=('drywall', 0, 1, 0, 1, 0), leafbed=('grass', 1.3, 1, 0, 1.4, 0), leaf=('leaf', 1, 1, 0, .5, 2), lamp=('plain', 0, 1, 0, 0, 3), lens=('plain', 0, 1, 0, 0, 4), shade=('cloth', 0, 1, 0, 0, 5), glass=('plain', 0, 1, 0, 0, 1), tramglass=('plain', 0, 1, 0, 0, 1), carglass=('plain', 0, 1, 0, 0, 6), canvas=('cloth', 0, 1, 0, 1, 7), pane=('plain', 0, 1, 0, 0, 8), water=('plain', 0, 1, 0, 0, 9))
ID = {k: i for i, k in enumerate(MATS)}; GROUP = {1: 'solid', 2: 'leaf', 8: 'pane', 9: 'water'}
BRASS = np.array([.72, .50, .22])
def group(p):
    """Part -> {group: (vertices as a structured block, index)}"""
    out = {}
    for m, (P, N, U, C) in p.arrays().items():
        kind = MATS[m][5]; g = GROUP.get(kind, 'solid'); n = len(P); tile = MATS[m][1] or TEX[MATS[m][0]][1]; a = np.zeros(n, VT); a['p'] = P; a['n'][:, :3] = np.clip(np.round(N * 127), -127, 127); a['u'] = U if kind in (1, 2, 4, 7) else U / tile; C = C.copy()
        if m == 'brass': C[:, :3] *= BRASS
        a['c'] = np.clip(np.round(np.c_[np.clip(C[:, :3], 0, 2) / 2, C[:, 3:]] * 255), 0, 255); a['m'][:, 0] = ID[m]; out.setdefault(g, []).append(a)
    r = {}
    for g, L in out.items(): a = np.concatenate(L); u, i = np.unique(a.view('V32'), return_inverse=True); r[g] = (u.view(VT).copy(), i.astype(np.uint32).reshape(-1))
    return r
VT = np.dtype([('p', '<f4', 3), ('n', 'i1', 4), ('u', '<f4', 2), ('c', 'u1', 4), ('m', 'u1', 4)])
def uniques():
    G, _ = ground.build(); h, lights = works.house(); a, s = hall.build(); U = {f'ground_{k}': v for k, v in G.items()}
    U['house'] = works.bend(h); U['hall'] = works.hall_world(a)[0]; U['shell'] = works.hall_world(s)[0]; U['window'] = works.giant_window(); U['tower'] = works.tower(); U['jetty'] = works.bend(works.jetty()); return U
if __name__ == '__main__':
    I = layout.build(); J = dict(mats=[[TEX[m[0]][0], *m[2:]] for m in MATS.values()], names=list(MATS), assets={}, inst={}); blob, npz = [], {}; off = 0
    def emit(n, lod, p):
        global off
        for g, (v, i) in group(p).items():
            J['assets'].setdefault(n, {}).setdefault(str(lod), {})[g] = [off, len(v), off + v.nbytes, len(i)]; blob.extend([v[k].tobytes() for k in 'pnucm'] + [i.tobytes()]); off += v.nbytes + i.nbytes
    def keep(n, p):
        A = p.arrays(); npz[n + '|p'] = np.concatenate([a[0] for a in A.values()]).astype(np.float32); npz[n + '|u'] = np.concatenate([a[2] / (1 if MATS[m][5] in (1, 2, 4, 7) else MATS[m][1] or TEX[MATS[m][0]][1]) for m, a in A.items()]).astype(np.float32); npz[n + '|c'] = np.concatenate([a[3] for a in A.values()]).astype(np.float32); npz[n + '|m'] = np.concatenate([np.full(len(a[0]) // 3, ID[m], np.uint8) for m, a in A.items()])
        q = npz[n + '|p']; return q.min(0), q.max(0)
    for n in layout.street.ALL:
        a, b = layout.make(n, 0), layout.make(n, 1); emit(n, 0, a); emit(n, 1, b); lo, hi = keep(n, b); J['assets'][n]['box'] = [*map(float, lo), *map(float, hi)]
    U = uniques(); U['cab'] = works.cab(); U['cabdoor'] = works.cabdoor()
    for n, p in U.items(): emit(n, 0, p); lo, hi = keep(n, p); J['assets'][n]['box'] = [*map(float, lo), *map(float, hi)]; J['assets'][n]['unique'] = n not in ('cab', 'cabdoor')
    (R / 'web/pack/geo.bin').write_bytes(b''.join(blob)); o = 0; L = []
    for n, a in I.items(): J['inst'][n] = [o, len(a)]; o += len(a); L.append(a)
    A = np.concatenate(L).astype(np.float32); A.tofile(R / 'web/pack/inst.bin'); npz['inst'] = A; npz['names'] = np.array(list(I)); npz['count'] = np.array([len(a) for a in I.values()]); npz['mats'] = np.array(list(MATS)); json.dump(J, open(R / 'web/pack/geo.json', 'w')); np.savez(R / 'data/geo.npz', **npz); json.dump(layout.lost(), open(R / 'data/lost.json', 'w'))
    print('bytes', off / 1e6, 'copies', len(A), 'materials', len(MATS)); bad = [m for m in kitn.MAT if m not in MATS]; print('unknown materials', bad)
