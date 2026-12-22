"""what a hall is made of, and how it is written down.  data/<hall>/geo.npz geo.json"""
import json, pathlib, numpy as np; from kit import *; import things as Q
from scipy.spatial import cKDTree
LAY = 'wallpaper pile paint board fine ceil sign decal'.split(); MEAN = json.load(open('tex/tex.json'))['mean']
#            layer, size, colour, roughness (-1 picture), metal or grout, bump
TABLE = dict(tile=('board', .15, (.84, .85, .835), .075, .017, 1.), tileuv=('board', .15, (.84, .85, .835), .075, .017, 1.), deck=('board', .098, (.72, .70, .645), .30, .045, .9), gel=('fine', 1, (1, 1, 1), .2, 0, 0), gelin=('fine', 1, (1, 1, 1), .2, 0, 0), plaster=('fine', 4.0, (1.22, 1.21, 1.18), .60, 0, .22), steel=('fine', .45, (1.0, 1.01, 1.04), .20, 1, .35),
 plastic=('fine', .8, (1.20, 1.19, 1.15), .27, 0, .10), duck=('fine', 1, (1, 1, 1), .3, 0, 0), raft=('fine', 1, (1, 1, 1), .2, 0, 0), emit=('fine', 1, (1, 1, 1), .3, 0, 0), wallpaper=('wallpaper', 1.35, (1.05, 1.05, 1.0), -1, 0, 1.2), pile=('pile', 1.8, (1, 1, 1), -1, 0, 1.6), ceil=('ceil', .62, (1.25, 1.24, 1.18), .9, 0, 1.), concrete=('paint', 3.0, (.86, .88, .90), .62, 0, 1.2), black=('fine', .5, (.055, .055, .058), .42, 0, .6), sign=('sign', 1, (1, 1, 1), .14, 0, 0), grate=('fine', .4, (.35, .35, .36), .4, 0, .5), pane=('fine', 1, (1, 1, 1), .05, 0, 0), decal=('decal', 1, (1, 1, 1), .5, 0, 0))
def box(lo, hi, up=0): return dict(lo=[float(x) for x in lo], hi=[float(x) for x in hi], up=up)
def inner(lo, hi, m, step, skip='', tints=None):
    """the inside of a box"""
    lo, hi = np.asarray(lo, float), np.asarray(hi, float); d = hi - lo; X, Y, Z = np.diag(d); A = {'-z': (lo, X, Y), '+z': (lo + Z, Y, X), '-x': (lo, Y, Z), '+x': (lo + X, Z, Y), '-y': (lo, Z, X), '+y': (lo + Y, X, Z)}
    return [plane(*A[k], (m.get(k, m['']) if isinstance(m, dict) else m), step, (tints or {}).get(k, (1, 1, 1, 0))) for k in A if k not in skip.split()]
def cut(m, P, r):
    """leave out the faces that a pipe goes through"""
    m = join(m) if isinstance(m, list) else m; c = m['P'][m['F']].mean(1); d = cKDTree(P).query(c, distance_upper_bound=r * 1.5, workers=8)[0]; return {**m, 'F': m['F'][d > r]}
def deckcut(lo, hi, z, m, st, P, r, c=(1, 1, 1, 0), fine=.12):
    """a level floor with a clean opening where a pipe lies in it: fine tiles round the pipe, coarse ones elsewhere"""
    q = P[(np.abs(P[:, 2] - z) < r + .2) & (P[:, 0] > lo[0] - 1) & (P[:, 0] < hi[0] + 1) & (P[:, 1] > lo[1] - 1) & (P[:, 1] < hi[1] + 1)]
    if not len(q): return [plane((*lo, z), (hi[0] - lo[0], 0, 0), (0, hi[1] - lo[1], 0), m, st, c)]
    a = np.maximum(q[:, :2].min(0) - r - .5, lo); b = np.minimum(q[:, :2].max(0) + r + .5, hi); out = []
    for u, v in (((lo[0], lo[1]), (hi[0], a[1])), ((lo[0], b[1]), (hi[0], hi[1])), ((lo[0], a[1]), (a[0], b[1])), ((b[0], a[1]), (hi[0], b[1]))):
        if v[0] - u[0] > 1e-3 and v[1] - u[1] > 1e-3: out.append(plane((*u, z), (v[0] - u[0], 0, 0), (0, v[1] - u[1], 0), m, st, c))
    f = plane((*a, z), (b[0] - a[0], 0, 0), (0, b[1] - a[1], 0), m, fine, c); return out + [cut(f, P, r)]
def collar(c, n, r, w=.12, t=.05, col=(.85, .85, .82), m='plastic', seg=64):
    """a flat ring round a hole, looking along n"""
    n = unit(np.asarray(n, float)); a = unit(np.cross(n, [0, 0, 1.] if abs(n[2]) < .9 else [1., 0, 0])); b = np.cross(n, a); k = lathe([(r + w, 0), (r + w, t * .7), (r + w - t * .3, t), (r + t * .3, t), (r, t * .7), (r, -t * 2)], m, seg, (*col, 0)); return affine(k, np.stack([a, b, n], 1), c)
class Hall:
    def __init__(s, name, size=1., **par):
        s.name, s.obj, s.lamps, s.pools, s.vol = name, [], [], [], []; s.table = dict(TABLE)
        s.par = dict(size=size, age=.45, fog=[.0016, 1., size, 900.], key=.24, tone=[1.30, 1.28, .0], sun=None, water=dict(loss=[.42, .050, .036], back=[.003, .030, .034], lamp=.45, caus=[.62 * size, 1., .62, .75], wave=[1., 1., 0., 1.])); s.par.update(par)
    def scale(s, k, names=('tile', 'tileuv', 'deck', 'plaster', 'steel', 'plastic', 'grate')):
        for n in names: s.table[n] = (s.table[n][0], s.table[n][1] * k, *s.table[n][2:])
    def add(s, name, m, look=None, base=None, move=None, em=0, k=8., dyn=0, bake=True, link=None, duck=None, chunk=0, noshade=False, sil=None):
        """one mesh or a list. pieces of slides, lamps and the rest are parted by themselves"""
        m = join(m) if isinstance(m, (list, tuple)) else m; L = np.array([dict(gel=1, gelin=1, duck=2, raft=3, emit=4, pane=5).get(n, 0) for n in MATS]); g = L[m['M'][m['F'][:, 0]]]
        for i in np.unique(g):
            f = m['F'][g == i]
            if chunk: c = m['P'][f].mean(1); key = np.floor(c / chunk).astype(np.int64); _, kk = np.unique(key, axis=0, return_inverse=True); kk = kk.ravel()
            else: kk = np.zeros(len(f), int)
            for q in range(kk.max() + 1):
                h = f[kk == q]; u, inv = np.unique(h, return_inverse=True); a = {k_: m[k_][u] for k_ in 'PNUMCQ'}; a['F'] = inv.reshape(-1, 3).astype(np.int32)
                s.obj.append(dict(name=name, look=look or ['std', 'gel', 'duck', 'raft', 'emit', 'glass'][i], base=base, move=move, em=em, k=k, dyn=dyn, bake=bool(bake and i not in (4, 5) and dyn == 0), link=link, duck=duck, noshade=noshade, sil=sil, mesh=a))
    def lamp(s, g, kind, p, L, col=(1, 1, 1), size=(1, 1), aim=(0, 0, -1), r=.05, cone=2.9): s.lamps.append(dict(g=g, kind=kind, p=[float(x) for x in p], L=float(L), col=list(col), size=list(size), aim=[float(x) for x in aim], r=r, cone=cone))
    def pool(s, lo, hi, up=0): s.pools.append(box(lo, hi, up))
    def air(s, lo, hi, st): n = [max(int(np.ceil((b - a) / st - 1e-6)), 1) for a, b in zip(lo, hi)]; s.vol.append(dict(o=[float(a + ((b - a) - (k - 1) * st) / 2) for a, b, k in zip(lo, hi, n)], s=float(st), n=n))
    def write(s):
        D = pathlib.Path('data') / s.name; D.mkdir(parents=True, exist_ok=True); J, L, nv, nf = [], [], 0, 0
        for o in s.obj:
            m = o.pop('mesh'); assert np.isfinite(m['P']).all() and np.isfinite(m['N']).all(), o['name']; a = m['P'][m['F']].astype(float); fn = np.cross(a[:, 1] - a[:, 0], a[:, 2] - a[:, 0]); ok = np.linalg.norm(fn, axis=1) > 1e-13; F = m['F'][ok]; q = (fn[ok] * m['N'][F].mean(1)).sum(1); F = np.where((q < 0)[:, None], F[:, ::-1], F)
            if len(F) == 0: continue
            J.append({**o, 'v': [nv, len(m['P'])], 'i': [nf * 3, len(F) * 3], 'lo': m['P'].min(0).tolist(), 'hi': m['P'].max(0).tolist()}); L.append({**m, 'F': F}); nv += len(m['P']); nf += len(F)
        M = join(L); np.savez(D / 'geo.npz', **M); s.par['pools'] = s.pools; T = [dict(layer=LAY.index(t[0]), tile=t[1], col=list(t[2]), rough=t[3], metal=t[4], bump=t[5]) for t in (s.table[n] for n in MATS)]
        json.dump(dict(objects=J, mats=T, par=s.par, vol=s.vol, lamps=s.lamps), open(D / 'geo.json', 'w'), default=float); print(f'{s.name}: {len(J)} pieces, {nv/1e6:.2f} M points, {nf/1e6:.2f} M triangles, {len(s.lamps)} lamps, air {[v["n"] for v in s.vol]}', flush=True)
def mat4(A=np.eye(3), pos=(0, 0, 0), s=1.): M = np.eye(4); M[:3, :3] = np.asarray(A) * s; M[:3, 3] = pos; return M.T.ravel().tolist()      # columns first
def rotz(a): return np.array([[np.cos(a), -np.sin(a), 0], [np.sin(a), np.cos(a), 0], [0, 0, 1]])
OWN = ('tile', 'tileuv', 'deck', 'gel', 'gelin', 'duck', 'raft', 'emit', 'pane')
def albedo(M, C, table): A = np.array([np.array((.95,) * 3 if n in OWN else MEAN[table[n][0]]) * np.array(table[n][2]) for n in MATS]); return np.clip(A[M] * C[:, :3], 0, .90)
# ---- the same in every hall
COL = dict(blue=(.02, .20, .60), yellow=(.90, .55, .02), red=(.66, .035, .03), white=(.80, .82, .82), green=(.03, .42, .20), orange=(.86, .24, .02))
DUCK = Q.duck(340)
def ducky(h, pos, size, yaw, move='duck', dyn=0, dust=0., scum=.35, up=None): A = rotz(yaw) if up is None else np.asarray(up) @ rotz(yaw); h.add('duck', DUCK, base=mat4(A, pos, size), move=move, dyn=dyn, duck=[size, scum, dust, 0])
def slide(h, name, P, s, col, k=1., r=.86, link=None, s0=0., caps=(True, False), speed=8., F=None, sil=None, **q): F = F or Q.frames(P); h.add(name, Q.pipe(P, s, F, r, COL[col], k, speed=speed, s0=s0, caps=caps, **q), link=link, sil=sil); return F
def part(F, a, b): return tuple(f[a:b] for f in F)
def lid(h, P, r=.875):
    """closes the far end of a pipe, so that nothing outside is seen through it. comes last: the light need not be made again"""
    t = unit(P[-1] - P[-4]); a = unit(np.cross(t, [0, 0, 1.])); b = np.cross(t, a); d = affine(lathe([(.004, 0), (r, 0)], 'black', 40, (0, 0, 0, 0)), np.stack([a, b, t], 1), P[-1] - t * .02); h.add('lid', [d, {**d, 'N': -d['N'], 'F': d['F'][:, ::-1]}], bake=False, noshade=True)
def myraft(h, p=(.1, 2.1, 0), yaw=np.pi / 2): h.add('raft', Q.raft(), base=mat4(rotz(yaw), p), move='raft', dyn=1)
