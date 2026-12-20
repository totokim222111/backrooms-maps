"""python game/reduce.py    hands the film's shapes and their light to reduce.mjs, with what each thing may keep"""
import json, pathlib, subprocess, sys, numpy as np
RT = pathlib.Path(__file__).resolve().parent.parent; W = RT / 'web/pack'; K = RT / 'game/work'; K.mkdir(exist_ok=True, parents=True)
def packed():
    J = json.load(open(W / 'pack.json')); n = J['nv']; b = np.memmap(W / 'vert.bin', np.uint8, 'r'); at = lambda t, o, k: np.frombuffer(b[o * n:o * n + n * k * np.dtype(t).itemsize], t).reshape(n, k); q = at('<i2', 12, 2) / 32767.; N = np.c_[q, 1 - np.abs(q).sum(1)]; w = N[:, 2] < 0; N[w, :2] = (1 - np.abs(N[w, 1::-1])) * np.where(N[w, :2] >= 0, 1, -1); N /= np.linalg.norm(N, axis=1)[:, None]; l = at('<u4', 32, 4); e = (l >> 27).astype(int) - 24; L = np.stack([(l >> s) & 511 for s in (0, 9, 18)], -1) * (2. ** e)[..., None]
    return J, dict(P=at('<f4', 0, 3), N=N.astype(np.float32), U=at('<f4', 16, 2), C=at('u1', 24, 4), M=at('u1', 28, 4)[:, 0], L=L.astype(np.float32)), np.fromfile(W / 'index.bin', '<u4')
# thousands of triangles a thing may keep
KEEP = dict(dew=92, room=220, tunnel=180, prop_tomatoes=14, berries=44, shelf=60, crumbs=42, door=64, prop_lettuce=62, prop_cheese=14, trims=34, eggs=14, rack=52, fridge=40, icicles=26, cans=24, prop_pickle=9, spill=12, pot=12, shell=8, plates=9, hoar=17.3, yolk=3)
def target(o):
    n = o['i'][1]
    if o['name'].startswith('carton'): return n if o['look'] == 'room' else int(n * (.20 if o['look'] == 'std' else .16))
    return min(n, int(KEEP.get(o['name'], 1e9) * 3000)) if o['look'] not in ('galaxy', 'glow', 'room', 'bulb') and not o['look'].startswith('label') else n
if __name__ == '__main__':
    J, V, I = packed(); lg = lambda g: np.log2(V['L'][:, g].mean(-1) + .02); A = np.hstack([V['N'], V['C'][:, :3] / 255., V['U'], np.stack([lg(g) for g in range(4)], 1) / 8]).astype(np.float32); O = []
    for o in J['objects']:
        pic = o['look'].startswith(('carton_', 'label_', 'prop_')) or o['look'] == 'feather'; big = o['name'] in ('tunnel', 'room', 'shelf', 'fridge', 'door'); u = V['U'][o['v'][0]:sum(o['v'])]; su = 1 / max(np.ptp(u), 1e-3) if pic else 0.
        drop = o['name'] in ('dew', 'crumbs'); O.append(dict(name=o['name'], look=o['look'], v=o['v'], i=o['i'], target=target(o), err=1., sloppy=True, flags=['Prune'] if drop else [], w=[*[.02 if drop else .35] * 3, *[.3] * 3, *[float(su) * 1.5] * 2, *[1.2 if big else .25] * 4]))
    V['P'].astype('<f4').tofile(K / 'p.bin'); A.tofile(K / 'a.bin'); I.tofile(K / 'i.bin'); json.dump(dict(na=A.shape[1], objects=O), open(K / 'in.json', 'w')); sys.exit(subprocess.run(['node', str(RT / 'game/reduce.mjs')]).returncode)
