"""things.py: what moves. mesh(name) -> Mesh, standing on z = 0. The yellow room has its own baked light"""
import numpy as np
from kit import *
ROOM = (6.0, 4.8, 2.75)
def room():
    """a room of Level 0 with one wall gone (-x side open); four eyes for the cables on top"""
    M = Mesh(); a, b, h = ROOM[0] / 2, ROOM[1] / 2, ROOM[2]; t = .12; M.panel((-a, -b, .10), (2 * a, 0, 0), (0, 2 * b, 0), 'carpet', step=.3); M.box((-a - t, -b - t, 0), (a + t, b + t, .097), 'wood', (.6, .5, .4), .6)
    for o, u, n in (((a, -b), (-2 * a, 0), 1), ((a, b), (0, -2 * b), 1), ((-a, b), (2 * a, 0), 1)): o3 = np.array((*o, .10)); M.panel(o3, np.array((*u, 0.)), Z * (h - .1), 'wallpaper', step=.3); d = unit(np.array((*u, 0.))); k = np.cross(Z, d) * -1.; M.panel(o3 + np.array((*u, 0.)) - k * t, -np.array((*u, 0.)), Z * h, 'beige', (.8, .78, .7), .6)
    for x0, y0, x1, y1 in ((-a, -b, a, -b + .013), (-a, b - .013, a, b), (a - .013, -b, a, b)): M.box((x0, y0, .10), (x1, y1, .20), 'trim', step=.3, drop='z-')
    for y0, y1 in ((-b - t, -b), (b, b + t)): M.box((-a - .015, y0, 0), (-a, y1, h + .12), 'beige', (.55, .5, .4), .4); [M.box((-a - .02, y0 + .01, z), (-a - .014, y1 - .01, z + .03), 'wood', (.5, .42, .3)) for z in np.arange(.3, h, .4)]
    for i in range(5):
        for j in range(4): dx, dy = 2 * a / 5, 2 * b / 4; lamp = i in (1, 3) and j in (1, 2) and (i + j) % 2 == 0; x, y = -a + i * dx, -b + j * dy; M.panel((x, y + dy, h), (dx, 0, 0), (0, -dy, 0), 'ceil', step=.3); M.panel((x + .02, y + dy * .75, h - .012), (dx - .04, 0, 0), (0, -dy * .5, 0), 'roomlens', step=.3) if lamp else None
    for i in range(6): M.box((-a + i * 2 * a / 5 - .012, -b, h - .008), (-a + i * 2 * a / 5 + .012, b, h - .001), 'grid', step=.6)
    for j in range(5): M.box((-a, -b + j * 2 * b / 4 - .012, h - .008), (a, -b + j * 2 * b / 4 + .012, h - .001), 'grid', step=.6)
    M.box((-a - t, -b - t, h + .02), (a + t, b + t, h + .12), 'beige', (.7, .66, .56), .5); M.bev((-a - .1, -b - .1, h + .12), (a + .1, -b + .1, h + .30), 'steel', .01); M.bev((-a - .1, b - .1, h + .12), (a + .1, b + .1, h + .30), 'steel', .01)
    for x in (-a, a):
        for y in (-b, b): M.lathe([(.09, 0), (.09, .06), (.04, .10), (.04, .26), (0, .27)], 'steel', 14, (x, y, h + .30))
    M.bev((a - .55, -b + .4, .10), (a - .05, -b + 1.5, .55), 'fabric', .05, (.45, .30, .16)); M.bev((a - .16, -b + .4, .5), (a - .03, -b + 1.5, 1.0), 'fabric', .05, (.45, .30, .16)); M.box((a - .02, .5, 1.45), (a - .004, 1.35, 2.05), 'wood', (.6, .45, .3)); return M
def cable(): return Mesh().tube([(0, 0, z) for z in np.linspace(0, 1, 9)], .016, 'steel', 8, (.5, .5, .5), caps=False)       # stretched along z
def ball(): M = Mesh(); M.lathe([(np.sin(a) * .11, -np.cos(a) * .11) for a in np.linspace(0, np.pi, 25)], 'gloss', 40, c=(.62, .05, .03), hard=60); M.lathe([(np.sin(a) * .1106, -np.cos(a) * .1106) for a in np.linspace(1.36, 1.78, 5)], 'gloss', 40, c=(.8, .78, .7), hard=60); return M
def drop(): return Mesh().lathe([(np.sin(a), -np.cos(a)) for a in np.linspace(0, np.pi, 19)], 'drop', 32, hard=60)                  # radius 1
def bead(): return Mesh().lathe([(np.sin(a), -np.cos(a)) for a in np.linspace(0, np.pi, 6)], 'gloss', 8, c=(.75, .85, .9), hard=60)   # far water, radius 1
def chair():
    """office chair, seat to +y"""
    M = Mesh()
    for i in range(5): a = 2 * np.pi * i / 5; d = np.array((np.cos(a), np.sin(a), 0)); M.tube([d * .03 + Z * .11, d * .30 + Z * .075], (.022, .015), 'plastic', 8, (.05, .05, .05)); M.lathe([(0, -.014), (.028, -.014), (.030, 0), (.028, .014), (0, .014)], 'rubber', 14, d * .30 + Z * .031, ax=(d, Z, np.cross(d, Z)))
    M.lathe([(.03, .10), (.03, .28), (.018, .28), (.018, .42)], 'metal', 14); M.bev((-.24, -.23, .42), (.24, .24, .50), 'fabric', .035, (.16, .20, .26)); M.bev((-.21, -.29, .60), (.21, -.22, 1.02), 'fabric', .033, (.16, .20, .26)); M.tube([(0, -.10, .43), (0, -.27, .45), (0, -.295, .58), (0, -.28, .78)], .016, 'plastic', 8, (.05, .05, .05))
    for x in (-.27, .27): M.tube([(x * .85, 0, .44), (x, 0, .46), (x, 0, .64)], .013, 'plastic', 8, (.05, .05, .05)); M.bev((x - .03, -.12, .64), (x + .03, .13, .67), 'plastic', .012, (.06, .06, .06))
    return M
def desk(): M = Mesh(); M.bev((-.75, -.38, .70), (.75, .38, .735), 'desk', .008); M.bev((-.73, -.35, 0), (-.33, .35, .70), 'beige', .008, (.62, .72, .92)); M.bev((.69, -.35, 0), (.73, .35, .70), 'beige', .006, (.62, .72, .92)); M.box((-.33, .28, .25), (.69, .30, .70), 'beige', (.62, .72, .92)); [M.bev((-.71, -.365, .06 + i * .21), (-.35, -.35, .25 + i * .21), 'beige', .005, (.68, .79, 1.0)) or M.bev((-.58, -.38, .155 + i * .21), (-.48, -.366, .17 + i * .21), 'steel', .003) for i in range(3)]; return M
def crt(): M = Mesh(); M.bev((-.20, -.17, .06), (.20, .02, .40), 'beige', .02, (1.15, 1.12, 1.05)); M.bev((-.15, 0, .09), (.15, .22, .36), 'beige', .04, (1.1, 1.07, 1.)); M.bev((-.12, -.12, 0), (.12, .12, .03), 'beige', .01); M.bev((-.05, -.05, .02), (.05, .05, .07), 'beige', .01); M.quad([(-.155, -.1705, .115), (.155, -.1705, .115), (.155, -.1705, .355), (-.155, -.1705, .355)], 'screen', uv=[(0, 0), (1, 0), (1, 1), (0, 1)]); return M
def phone(): M = Mesh(); M.bev((-.10, -.11, 0), (.10, .11, .045), 'plastic', .012, (.42, .38, .28)); [M.bev((-.005 + i * .03, -.07 + j * .028, .045), (.017 + i * .03, -.052 + j * .028, .050), 'plastic', .003, (.75, .72, .62)) for i in range(3) for j in range(4)]; return M
def handset(): M = Mesh(); M.tube([(0, y, .055 + .022 * np.cos(y / .11 * 1.4)) for y in np.linspace(-.075, .075, 9)], .014, 'plastic', 12, (.42, .38, .28)); [M.lathe([(0, -.018), (.027, -.018), (.030, .0), (.024, .018), (0, .02)], 'plastic', 18, (0, y, .045), (.42, .38, .28)) for y in (-.085, .085)]; return M
def paper(seed=0):
    M = Mesh(); u, v = np.meshgrid(np.linspace(0, 1, 9), np.linspace(0, 1, 9)); u, v = u.ravel(), v.ravel(); g = np.random.default_rng(seed); z = .020 * np.sin(u * g.uniform(1, 4) + g.uniform(0, 6)) * g.uniform(.3, 1.4) + .016 * np.sin(v * g.uniform(1, 4) + g.uniform(0, 6)); P = np.stack([(u - .5) * .21, (v - .5) * .297, z], 1); k = (np.arange(8)[:, None] * 9 + np.arange(8)).ravel(); I = np.concatenate([np.stack([k, k + 1, k + 10], 1), np.stack([k, k + 10, k + 9], 1)]); Zg = z.reshape(9, 9); N = unit(np.stack([-np.gradient(Zg, .21 / 8, axis=1).ravel(), -np.gradient(Zg, .297 / 8, axis=0).ravel(), 0 * z + 1], 1)); M.raw(P, N, np.stack([u, v], 1), I, 'paper'); M.raw(P - N * .0004, -N, 0, I[:, ::-1], 'paint', (.8, .79, .75)); return M
def mug(): return Mesh().lathe([(0, .008), (.036, .008), (.038, .09), (.041, .092), (.041, .003), (.036, 0), (0, 0)][::-1], 'gloss', 24, c=(.78, .74, .66)).tube([(.040 + .028 * np.sin(a), 0, .047 - .028 * np.cos(a)) for a in np.linspace(0, np.pi, 9)], .005, 'gloss', 8, (.78, .74, .66))
def clock(): M = Mesh(); M.lathe([(.165, 0), (.175, .02), (.165, .035), (.155, .030), (.155, .012)], 'plastic', 48, ax=(X, Z, -Y), c=(.05, .05, .05)); a = np.linspace(0, 2 * np.pi, 49)[:-1]; P = np.stack([np.cos(a) * .156, 0 * a - .012, np.sin(a) * .156], 1); c = (13 % 4 + .5) / 4, 1 - (13 // 4 + .5) / 4; M.raw(P, -Y, np.stack([c[0] + np.cos(a) * .118, c[1] + np.sin(a) * .118], 1), [[0, i, i + 1] for i in range(1, 47)], 'sign'); return M
def hand_h(): return Mesh().box((-.005, -.017, -.02), (.005, -.015, .085), 'dark')
def hand_m(): return Mesh().box((-.0035, -.020, -.025), (.0035, -.018, .125), 'dark')
def hand_s(): return Mesh().box((-.0015, -.023, -.03), (.0015, -.021, .135), 'paint', (.7, .04, .03))
def sprinkler(): M = Mesh(); M.lathe([(.05, 0), (.045, .03), (.02, .05), (.02, .20), (.03, .21), (.03, .25), (0, .26)], 'brass', 16); M.tube([(-.16, 0, .22), (.16, 0, .22)], .010, 'brass', 8); return M
def torch(): M = Mesh(); M.tube([(0, 0, 0), (0, 0, .13)], .016, 'dark', 14); M.lathe([(.017, .13), (.027, .17), (.027, .19), (.024, .19)], 'dark', 18); M.disc((0, 0, .186), .024, 'torch', 18); return M
def redcar(): from suburb import CAR; return CAR[0]
MT = dict(coat='coat', jeans='jeans', skin='skin')
def person(phase=None):
    """the other one: figure with the camcorder. phase 0..7: a step of the walk (legs swung from the hip)"""
    z = np.load('assets/m_cam.npz', allow_pickle=True); v, n = z['v'].astype(float), z['n'].astype(float); from mats import M as MM
    if phase is not None:
        a = np.sin(2 * np.pi * phase / 8) * .42; s = np.where(v[:, 0] < 0, 1., -1.) * np.clip(np.abs(v[:, 0]) / .03, 0, 1); w = np.clip((.98 - v[:, 2]) / .22, 0, 1); w = w * w * (3 - 2 * w); th = a * s * w; c, q = np.cos(th), np.sin(th); y, h = v[:, 1] - .0, v[:, 2] - .95; v[:, 1] = np.where(w > 0, c * y - q * h, v[:, 1]); v[:, 2] = np.where(w > 0, q * y + c * h + .95, v[:, 2]); ny, nz = n[:, 1].copy(), n[:, 2].copy(); n[:, 1] = c * ny - q * nz; n[:, 2] = q * ny + c * nz; v[:, 2] -= v[:, 2].min()
    M = Mesh(); u = np.unique(z['m']); I = z['i']; mt = z['m']; uv, co = z['u'], z['c']
    if phase is not None:                                                    # far away: corners closer than 11 mm run together
        _, f, inv = np.unique(np.round(v / .011).astype(int), axis=0, return_index=True, return_inverse=True); inv = inv.ravel(); I = inv[I]; k = (I[:, 0] != I[:, 1]) & (I[:, 1] != I[:, 2]) & (I[:, 0] != I[:, 2]); I, mt = I[k], mt[k]; v, n, uv, co = v[f], n[f], uv[f], co[f]
    for m in u:
        k = I[mt == m]; w, inv = np.unique(k, return_inverse=True); mm = dict(twill='coat', denim='jeans', wool='fabric', leather='plastic', paper='paint').get(str(m), str(m)); mm = mm if mm in MM else 'plastic'; M.raw(v[w], n[w], uv[w], inv.reshape(-1, 3), mm, co[w])
    return M
LIST = ['cable', 'ball', 'drop', 'bead', 'chair', 'desk', 'crt', 'phone', 'handset', 'paper0', 'paper1', 'paper2', 'mug', 'clock', 'hand_h', 'hand_m', 'hand_s', 'sprinkler', 'torch', 'redcar', 'person'] + [f'walk{i}' for i in range(8)]
def mesh(n): return paper(int(n[5:])) if n.startswith('paper') else person(int(n[4:])) if n.startswith('walk') else globals()[n]()
if __name__ == '__main__':
    z = np.load('assets/m_cam.npz', allow_pickle=True); print(np.unique(z['m']))
    for n in ['room'] + LIST[:21] + ['walk2']: print(n, mesh(n).tris, end=' | ')
