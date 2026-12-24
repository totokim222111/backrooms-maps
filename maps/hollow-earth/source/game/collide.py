"""collide.py: simple shapes for walking -> out/hollow_earth_collision.glb. One node for each cell; stand them round the axis like the cells one sees (scene.json)"""
from base import *; from dim import *; import json, contextlib
def flat(M, drop=()):
    d = real(M.done()) if hasattr(M, 'done') else M; k = ~np.isin(np.array(NAMES)[d['m']], drop); p, j = np.unique(np.round(d['v'], 3), axis=0, return_inverse=True); i = j.ravel()[d['i'][k]]; i = i[(i[:, 0] != i[:, 1]) & (i[:, 1] != i[:, 2]) & (i[:, 0] != i[:, 2])]; s = np.sort(i, 1); _, f = np.unique(s, axis=0, return_index=True); i = i[np.sort(f)]; u, j = np.unique(i, return_inverse=True); return p[u], j.reshape(-1, 3)
@contextlib.contextmanager
def solid_pool():
    import pool as P, level0 as L0; keep = [(m, a, getattr(m, a)) for m, a in ((P, 'arcade'), (P, 'rail'), (P, 'ladder'), (P, 'rib'), (P, 'BAND'), (P, 'bend'), (L0, 'bend'), (L0, 'ceiling'), (L0, 'standlamp'), (L0, 'cabinet'))]; rib = P.rib
    def arcade(M, L, H, n, w, h, m, dep=1.1, back='tilea', lamp=True, step=1.1, seg=10):
        b = L / n; r = w / 2
        for i in range(n): x0 = -L / 2 + i * b; c = x0 + b / 2; q = [((x0, 0, 0), (c - r - x0, 0, 0), (0, 0, H)), ((c + r, 0, 0), (x0 + b - c - r, 0, 0), (0, 0, H)), ((c - r, 0, h), (w, 0, 0), (0, 0, H - h)), ((c - r, dep, 0), (w, 0, 0), (0, 0, h)), ((c - r, 0, 0), (0, dep, 0), (0, 0, h)), ((c + r, dep, 0), (0, -dep, 0), (0, 0, h)), ((c - r, 0, 0), (w, 0, 0), (0, dep, 0)), ((c - r, dep, h), (w, 0, 0), (0, -dep, 0))]; [_panel(M, *a, m) for a in q]
    def panel(s, o, a, b, m, c=(1, 1, 1), step=None, uv=None, two=False):
        o, a, b = (np.asarray(q, float) for q in (o, a, b)); g = a if abs(a[0]) > abs(b[0]) else b; L = abs(g[0]); n = max(1, int(np.ceil(L / SEG[0])))
        for i in range(n): _panel(s, o + g * i / n, *((g / n, b) if g is a else (a, g / n)), m, c)
        return s
    def box(s, lo, hi, m, c=(1, 1, 1), step=None, drop='', uv=None): e = np.sort(np.subtract(hi, lo)); return s if (e[1] < .13 or e[2] < .25 or (m == 'steel' and e[1] < .3)) else _box(s, lo, hi, m, c, None, drop, uv)
    def bev(s, lo, hi, m, r=.02, c=(1, 1, 1), seg=2): return box(s, lo, hi, m, c, drop='z-')
    def lathe(s, prof, m, n=24, *a, **k): r = max(q[0] for q in prof); return _lathe(s, prof, m, 8, *a, **k) if r > .3 and m not in ('chrome', 'poollamp') else s
    def ceiling(M, x0, x1, y0, y1, seed=0, holes=()): _box(M, (x0, y0, L0.HC - .02), (x1, y1, L0.HC + .08), 'ceil') if False else (panel(M, (x0, y0, L0.HC + .06), (x1 - x0, 0, 0), (0, y1 - y0, 0), 'ceil'), panel(M, (x0, y1, L0.HC - .02), (x1 - x0, 0, 0), (0, y0 - y1, 0), 'ceil'))
    def blk(lo, hi): return lambda: _box(Mesh(), lo, hi, 'steel', drop='z-')
    P.arcade, P.rail, P.ladder, P.rib, P.BAND = arcade, (lambda *a, **k: None), (lambda: Mesh().raw(np.zeros((3, 3)), Z, 0, [[0, 1, 2]], 'steel')), (lambda M, x, **k: rib(M, x, n=9)), Mesh().raw(np.zeros((3, 3)), Z, 0, [[0, 1, 2]], 'steel'); L0.ceiling = ceiling; L0.standlamp = blk((-.09, -.09, 0), (.09, .09, 1.95)); L0.cabinet = blk((-.23, -.31, 0), (.23, .31, 1.32)); P.bend = L0.bend = lambda o, R, *a: _bend(cutx(o, min(3.2, max(.45, np.sqrt(8 * R * .02)))), R, *a)
    Mesh.panel, Mesh.box, Mesh.bev, Mesh.lathe, Mesh.tube = panel, box, bev, lathe, (lambda s, *a, **k: s)
    try: yield P, L0
    finally: Mesh.panel, Mesh.box, Mesh.bev, Mesh.lathe, Mesh.tube = _panel, _box, _bev, _lathe, _tube; [setattr(m, a, v) for m, a, v in keep]
from base import _panel, _box, _bev, _lathe, _tube, _bend
SEG = [2.9]
def main():
    O = {}
    with light_kit('solid') as S:
        for k in range(3): O[f'town_cell_{k}'] = flat(S.valley(k, k == 0)[0], ('liney',))
        for k in range(2): O[f'terraces_{k}'] = flat(S.terraces(k)[0])
    with solid_pool() as (P, L0):
        for k in range(3): O[f'pool_cell_{k}'] = flat(P.cell(k), ('chrome', 'poollamp')); O[f'pool_cell_{k}'] = (headroom(O[f'pool_cell_{k}'][0]), O[f'pool_cell_{k}'][1]) if k == 0 else O[f'pool_cell_{k}']
        SEG[0] = 1.2; L0.E.clear(); L0.E2.clear(); p, i = flat(L0.drum(), ('lens', 'grid', 'steel') if False else ('lens', 'grid'))
        q = p[i]; wall = (np.abs(np.abs(q[..., 2].mean(1)) - ZC) < .02) & (np.hypot(q[..., 0], q[..., 1]).max(1) < RC + .05); i = i[~wall]                         # the round end walls in few pieces
        a = np.linspace(0, 2 * np.pi, 49); R = Mesh()
        for s in (-1, 1): v = np.concatenate([np.stack([r * np.cos(a), r * np.sin(a), 0 * a + s * ZC], 1) for r in (1.3, RC)]); j = np.arange(48); R.raw(v, -s * Z, 0, np.concatenate([np.stack([j, j + 49, j + 50], 1), np.stack([j, j + 50, j + 1], 1)])[:, ::(1 if s < 0 else -1)], 'wallpaper')
        w, t = flat(R); O['drum'] = np.concatenate([p, w]), np.concatenate([i, t + len(p)])
    from things import ROOM; a, b, h = ROOM[0] / 2, ROOM[1] / 2, ROOM[2]; M = Mesh(); [_box(M, *q, 'beige') for q in (((-a - .12, -b - .12, 0), (a + .12, b + .12, .10)), ((-a - .02, -b - .12, .1), (a + .12, -b, h)), ((-a - .02, b, .1), (a + .12, b + .12, h)), ((a, -b, .1), (a + .12, b, h)), ((-a - .12, -b - .12, h), (a + .12, b + .12, h + .12)), ((a - .55, -b + .4, .1), (a - .02, -b + 1.5, .55)))]; O['yellow_room'] = flat(M)
    M = Mesh(); _box(M, (-.75, -.38, 0), (.75, .38, .735), 'desk', drop='z-'); O['desk'] = flat(M)
    from pool import grid
    for n, rb, m, lim in (('ball_of_ceiling_tiles', RB_OUT, 24, 1.62), ('ball_of_glass_bricks', RC_OUT, 20, 1.36)):
        M = Mesh()
        def f(P, a, sg):
            for i_ in range(m):
                for j_ in range(m):
                    q = np.array([P[i_, j_], P[i_, j_ + 1], P[i_ + 1, j_ + 1], P[i_ + 1, j_]])
                    if a == 2 and m // 2 - 1 <= i_ <= m // 2 and m // 2 - 1 <= j_ <= m // 2: continue
                    M.raw(q, unit(q), 0, [[0, 1, 2], [0, 2, 3]], 'gbrick')
        grid(rb, m, f); c = [P_ for P_ in ()]; t = np.linspace(0, 2 * np.pi, 33)[:-1]
        for s in (-1, 1):                                                                         # ring between the last plates and the opening
            e = np.tan(np.linspace(-np.pi / 4, np.pi / 4, m + 1))[m // 2 + 1]; sq = np.stack([np.clip(np.cos(t) * 1.5, -1, 1) * e, np.clip(np.sin(t) * 1.5, -1, 1) * e, np.ones(32)], 1); sq = unit(sq) * rb; inn = np.stack([lim * np.cos(t), lim * np.sin(t), np.full(32, np.sqrt(rb * rb - lim * lim))], 1); V = np.concatenate([inn, sq]) * (1, 1, s); j = np.arange(32); k = (j + 1) % 32; I = np.concatenate([np.stack([j, j + 32, k + 32], 1), np.stack([j, k + 32, k], 1)]); M.raw(V, Z * s, 0, I if s > 0 else I[:, ::-1], 'gbrick')
        O[n] = flat(M)
    g = Glb(TITLE); mt = g.mat(name='collision', pbrMetallicRoughness=dict(baseColorFactor=[.6, .6, .6, 1.], metallicFactor=0., roughnessFactor=1.), doubleSided=True); tot = 0; T = {}
    for n, (p, i) in O.items(): g.node(True, name=n + '-colonly', mesh=g.mesh(n, [dict(attributes=dict(POSITION=g.acc((p @ C3.T).astype('f4'), 'VEC3', mm=True)), indices=g.index(i, len(p)), material=mt)])); T[n] = len(i); tot += len(i)
    g.J['samplers'] = []; g.save(OUT / 'hollow_earth_collision.glb'); print(T, tot); json.dump(T, open(HERE / 'tris_collision.json', 'w'))
main()
