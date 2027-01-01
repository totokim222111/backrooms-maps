"""worlds.py: what lies behind the outer doors. Outside frame: the plane of the door is y = 0, the floor of the room z = 0, outwards is +y. Pieces are few, copies are many: build() -> pieces {name: Q}, copies [(name, matrix, cell)], home {name: matrix of the copy in which its light is worked out, cell}"""
import numpy as np
from parts import *; from dim import *; import nooks, things
from nooks import PX, PZ, NN
T = lambda x, y, z: mat(p=(x, y, z)); TAN = np.tan(A30); STEP_ = (5.19615, 3.0)     # one length of the stairs on the slope: ten steps
DG, DS, DL = 7.4, 5.2, 12.5                                                    # distance of the fronts: sideways, lift, slope
GX, GZ = 8, 4                                                                  # rooms in one repeat
def rails():
    """bed on which the running room runs: beam, two rails, clamps, cable tray"""
    q = Q(1); M = q.M; L_ = 9.0; M.box((0, 1.0, -1.75), (L_, 3.4, -1.05), 'steelp', (.8, .82, .82), .8, 'x-x+'); [M.box((0, y - .035, -.93), (L_, y + .035, -.79), 'steel', step=1.5, drop='x-x+') for y in (1.5, 2.9)]; [M.box((0, y - .075, -1.05), (L_, y + .075, -1.03), 'steel', step=1.5, drop='x-x+') for y in (1.5, 2.9)]; [M.box((0, y - .012, -1.03), (L_, y + .012, -.93), 'steel', step=1.5, drop='x-x+') for y in (1.5, 2.9)]
    for x in np.arange(.45, L_, .9): [M.bev((x - .07, y - .13, -1.05), (x + .07, y + .13, -.985), 'iron', .01) for y in (1.5, 2.9)]
    for x in (2.2, 6.7): M.box((x - .35, 1.5, -40.), (x + .35, 2.9, -1.75), 'steelp', (.62, .64, .64), 2.5, 'z-z+')
    M.box((0, 3.62, -1.35), (L_, 3.95, -1.30), 'steel', step=1., drop='x-x+'); [M.tube([(x, y, -1.27 + .02 * np.sin(x * .7 + y * 9)) for x in np.linspace(0, L_, 13)], .022, 'rubber', 8, caps=False) for y in (3.67, 3.73, 3.80, 3.88)]
    return q
def guides():
    """what runs along a lift: two rails, ropes, brackets; 5 m"""
    q = Q(2); M = q.M
    for x in (-2.75, 2.75): M.box((x - .06, .75, 0), (x + .06, .80, PZ), 'steel', step=1., drop='z-z+'); M.box((x - .012, .66, 0), (x + .012, .75, PZ), 'steel', step=1., drop='z-z+'); M.box((x - .20, .80, 2.2), (x + .20, .98, 2.32), 'iron')
    [M.tube([(x, .95, 0), (x, .95, PZ)], .013, 'steel', 8, caps=False) for x in (-.24, -.08, .08, .24)] if False else None
    return q
def hallmod():
    """8 x 8 m of the quiet hall: water, one column, a lamp field"""
    q = Q(3); M = q.M; h = 7.2; q.plate((-4, -4, -1.3), X, Y, 8, 8, 'mo', Z, (), W1, 1.); q.plate((-4, -4, h), X, Y, 8, 8, 'sm', -Z, [(2.2, 2.2, 5.8, 5.8)], (.96, .99, .98), 1.)
    for o, a, n in (((-1.8, -1.8, h), Y * 3.6, X), ((1.8, -1.8, h), Y * 3.6, -X), ((-1.8, -1.8, h), X * 3.6, Y), ((-1.8, 1.8, h), X * 3.6, -Y)): q.sheet(o, a, Z * .9, 'tw', n, W1, .6)
    q.sheet((-1.8, -1.8, h + .9), X * 3.6, Y * 3.6, 'sky', -Z, np.clip(DAY * .95, 0, 4), None); q.lamp((0, 0, h + .86), X * 1.8, -Y * 1.8, DAY * 9.0); [M.box((-1.8, y - .03, h + .78), (1.8, y + .03, h + .88), 'white', step=1.) for y in (-.6, .6)]; [M.box((x - .03, -1.8, h + .79), (x + .03, 1.8, h + .87), 'white', step=1.) for x in (-.6, .6)]
    for x, y in ((-4, -4),): column(q, x, y, -1.3, h, .42, (.90, .98, 1.), seg=36)
    M.panel((-4, -4, nooks.WL), X * 8, Y * 8, 'water'); return q
def jetty():
    q = Q(4); M = q.M; q.plate((-1.3, 0, 0), X, Y, 2.6, 8, 'floor', Z, (), W1, .5); [M.box((x0, 0, -.30), (x1, 8, .02), 'ta', step=.5, drop='y-y+') for x0, x1 in ((-1.42, -1.3), (1.3, 1.42))]; q.plate((-1.42, 0, -.303), X, Y, 2.84, 8, 'conc', -Z, (), W1, 1.)
    for y in (2., 6.): [M.lathe([(.16, -1.3), (.16, -.30)], 'conc', 20, (x, y, 0)) for x in (-.9, .9)]
    return q
def slab():
    """ten steps down along +x, water that falls from bowl to bowl beside them, a lamp post, the ledge of our own leaning house"""
    q = Q(5); M = q.M; run, rise = STEP_[0] / 10, STEP_[1] / 10; steps(q, (0, 2.4, 0), X, 10, 4.2, run, rise, 'sm', (.86, .97, .98))
    for y0, y1 in ((2.1, 2.4), (6.6, 6.9), (9.5, 9.8)):                          # low walls, their backs lie along the slope
        p = [(0, 0, .30), (STEP_[0], 0, .30 - STEP_[1])]; a = np.array(p[1]) - p[0]; q.sheet((0, y0, .30), a, Y * (y1 - y0), 'ta', Z, W1, .6); [q.sheet((0, y, -.75), a, Z * 1.05, 'tw', n, W1, .6) for y, n in ((y0, -Y), (y1, Y))]
    for i in range(2):
        x0, x1, z = STEP_[0] * i / 2, STEP_[0] * (i + 1) / 2, -STEP_[1] * i / 2; q.sheet((x0, 6.9, z - 1.0), X * (x1 - x0), Y * 2.6, 'mo', Z, W1, .6); q.sheet((x0, 6.9, z - 1.0), Y * 2.6, Z * 1.0, 'sm', X, (.6, .92, .95), .6); M.bev((x1 - .16, 6.9, z - 1.5), (x1, 9.5, z - .30), 'ta', .02); M.panel((x0, 6.9, z - .27), X * (x1 - x0 - .02), Y * 2.6, 'water')
        q.sheet((x1 - .001, 6.9, z - 2.5), Y * 2.6, Z * 1.2, 'sm', X, (.6, .92, .95), .6)
    o = np.array((STEP_[0] * .5, 2.25, -STEP_[1] * .5 + .30)); M.tube([o, o + Z * 3.1], .045, 'white', 14); M.lathe([(.11, 0), (.11, .05), (.05, .10)], 'white', 20, o); globe(q, o + Z * 3.32, .24, NEON * 26.); rail(M, [(0, 6.75, 1.25), (STEP_[0], 6.75, 1.25 - STEP_[1])], [], .024); [M.tube([(x, 6.75, .30 - x * TAN), (x, 6.75, 1.25 - x * TAN)], .02, 'chrome', 10, caps=False) for x in (.65, 1.95, 3.25, 4.55)]
    return q
def ledge():
    """edge of the leaning house: built along the slope, so it stands straight for us"""
    q = Q(6); M = q.M; L_ = 6.0; M.box((0, 0, -.45), (L_, 1.35, -.02), 'steelp', (.95, .97, .97), .6, 'x-x+'); M.box((0, 1.29, -.02), (L_, 1.35, .10), 'ta', step=.6, drop='x-x+'); M.tube([(0, 1.30, 1.02), (L_, 1.30, 1.02)], .024, 'chrome', 12, caps=False); M.tube([(0, 1.30, .56), (L_, 1.30, .56)], .016, 'chrome', 10, caps=False); [M.tube([(x, 1.30, 0), (x, 1.30, 1.02)], .02, 'chrome', 10, caps=False) for x in np.arange(.6, L_, 1.2)]; q.sheet((0, 1.35, -14.), X * L_, Z * 13.55, 'steelp', Y, (.8, .82, .82), 1.5); return q
def cover(r=130.):
    """soft daylight high over the slope"""
    q = Q(7); q.M.panel((-r, r + 10, 0), X * 2 * r, -Y * 2 * r, 'sky', np.clip(DAY * .10, 0, 4)); return q
def roof(k):
    """what one sees of a house from above and from the side: terrace, sometimes with a pool, and the outer wall towards the lower house"""
    q = Q(20 + k); M = q.M; h = [(1.6, 2.2, 7.4, 8.6)] if k == 0 else []; q.plate((0, 0, PZ), X, Y, PX, 14., 'floor', Z, h, W1, .9); q.plate((PX, 0, -1.5), Y, Z, 14., PZ + 1.5, 'tw', X, (), (.94, .98, 1.), .9); q.plate((0, 0, 3.34), X, Z, PX, PZ - 3.34, 'tw', -Y, (), (.90, .97, 1.), .8); M.box((0, 0, PZ), (PX, .22, PZ + .42), 'tw', step=.8, drop='z-'); M.bev((0, -.03, PZ + .42), (PX, .25, PZ + .48), 'ta', .015); M.box((PX - .22, .22, PZ), (PX, 14., PZ + .42), 'tw', step=.8, drop='z-y-'); M.bev((PX - .25, .2, PZ + .42), (PX + .03, 14., PZ + .48), 'ta', .015)
    if k == 0: basin(q, 1.6, 7.4, 2.2, 8.6, 1.2, side='sm', bot='mo', st=.8, power=26., lamps=2) if False else None; q.plate((1.6, 2.2, PZ - .9), X, Y, 5.8, 6.4, 'mo', Z, (), W1, .8); [q.plate(o, a, Z, l, .9, 'sm', n, (), (.6, .92, .95), .8) for o, a, l, n in (((1.6, 2.2, PZ - .9), Y, 6.4, X), ((7.4, 2.2, PZ - .9), Y, 6.4, -X), ((1.6, 2.2, PZ - .9), X, 5.8, Y), ((1.6, 8.6, PZ - .9), X, 5.8, -Y))]; M.panel((1.6, 2.2, PZ - .12), X * 5.8, Y * 6.4, 'water')
    for x, y, a in (((.95, 4., 90), (.95, 6., 90), (8.2, 5., -90)) if k == 0 else ((2.2, 3., 180), (3.6, 3., 180), (6.4, 3., 180))): M.add(nooks.CACHE('lounger'), rot(a, 'z', (x, y, PZ)))
    for x, y in (((1.0, 9.6),) if k == 0 else ((2.9, 4.2), (6.9, 4.4))): M.tube([(x, y, PZ), (x, y, PZ + 2.3)], .022, 'white', 10); M.lathe([(1.25, 1.95), (.7, 2.25), (.02, 2.42)], 'cloth', 8, (x, y, PZ), c=(.90, .35, .20) if k else (.12, .42, .55))
    globe(q, (4.5, 11.5, PZ + 2.6), .24, NEON * 26.); M.tube([(4.5, 11.5, PZ), (4.5, 11.5, PZ + 2.36)], .045, 'white', 12); return q
def pod():
    """twin of the leaning room on the wheel, seen from outside; origin like the outside frame of a room"""
    q = Q(8); M = q.M; y0, y1 = -PLANE - .1, -.05; n, d = fill(2, A30, WATER2); a, b, _, _, dp = POOL[2]; q.plate((-HW, y0, 0), X, Y, a + HW, y1 - y0, 'floor', Z, (), W1, .7); q.plate((a, y0, -dp), X, Y, b - a, y1 - y0, 'mo', Z, (), W1, .7); q.plate((a, y0, -dp), Y, Z, y1 - y0, dp, 'sm', X, (), W1, .7); q.plate((HW, y0, -dp), Y, Z, y1 - y0, RH + dp, 'tw', -X, (), W1, .7); q.plate((-HW, y0, 0), Y, Z, y1 - y0, RH, 'tw', X, (), W1, .7); q.plate((-HW, y0, RH), X, Y, 2 * HW, y1 - y0, 'ceil', -Z, (), W1, .7)
    z = lambda x: (d - n[0] * x) / n[2]; xa = (-dp * n[2] - d) / -n[0]; xa = (d + dp * n[2]) / n[0]; M.quad([(xa, y0, -dp), (HW, y0, z(HW)), (HW, y1, z(HW)), (xa, y1, -dp)], 'water')
    for lo, hi in (((-HW - .3, y0, RH + .02), (HW + .3, y1, RH + .45)), ((-HW - .3, y0, -dp - .5), (HW + .3, y1, -dp - .04)), ((-HW - .3, y0, -dp - .04), (-HW - .02, y1, RH + .02)), ((HW + .02, y0, -dp - .04), (HW + .3, y1, RH + .02)), ((-HW - .02, y0, -dp - .04), (a - .02, y1, -.03))): M.box(lo, hi, 'steelp', (.95, .97, .98), .9)
    for y in np.linspace(y0 + .1, y1 - .1, 7): M.tube([(-HW - .32, y, -dp - .5), (-HW - .32, y, RH + .47), (HW + .32, y, RH + .47), (HW + .32, y, -dp - .52), (-HW - .32, y, -dp - .52)], .07, 'white', 8, caps=False)
    for y in (y0, y1): M.panel((-HW, y, 0), X * 2 * HW, Z * RH, 'glass'); M.panel((a, y, -dp), X * (b - a), Z * dp, 'glass')
    f = lean(A30)
    for x, y in LAMPS[2]: globe(q, np.array((x, y - PLANE, RH)) + (f @ -Z) * CORD[2], .16, NEON * 34., CORD[2], f @ Z)
    for y in (-7.5, -4.4): tube_light(q, -3.0, y, RH, Y, NEON * 9., wid=.5)
    [pot(q, (HW - .012, y - PLANE, -.62), -X, Y, .13, np.array((.72, .96, 1.)) * 42.) for y in (1.5, 4.5, 7.5)]; sphere(M, (HW - .19, -3.6, z(HW - .19) + .07), .18, 'gloss', (.86, .07, .06)); return q
RW = 60.; AXIS = np.array((-RW, -4.7, 0.))
def arm():
    """truss from a pod to the hub"""
    q = Q(9); M = q.M; x0, x1 = -HW - .3, -RW + 7.
    for y in (-7.6, -1.9):
        for z in (-.9, 3.4): M.tube([(x0, y, z), (x1, y, z)], .13, 'white', 10, caps=False)
    xs = np.linspace(x0, x1, 15)
    for i in range(14):
        for y in (-7.6, -1.9): M.tube([(xs[i], y, -.9 if i % 2 else 3.4), (xs[i + 1], y, 3.4 if i % 2 else -.9)], .07, 'white', 8, caps=False)
        for z in (-.9, 3.4): M.tube([(xs[i], -7.6 if i % 2 else -1.9, z), (xs[i + 1], -1.9 if i % 2 else -7.6, z)], .06, 'white', 8, caps=False)
    return q
def hub():
    q = Q(10); M = q.M; M.lathe([(7., -42), (7., 60)], 'sm', 72, AXIS, (.80, .95, 1.), hard=20.); A = M
    for z in np.arange(-40, 60, 5.): M.lathe([(7.02, z), (7.25, z + .1), (7.25, z + .5), (7.02, z + .6)], 'ta', 72, AXIS)
    for z in (-1.2, 3.7): M.lathe([(7.05, z), (9.2, z + .1), (9.2, z + .7), (7.05, z + .8)], 'white', 72, AXIS)
    for z in np.arange(-38, 58, 5.):
        for k in range(12): u = k * np.pi / 6 + (z / 5) * .26; n = np.array((np.cos(u), np.sin(u), 0)); pot(q, AXIS + n * 7.01 + Z * z, n, np.cross(Z, n), .55, WARM * 30., 24)
    return q
def basin_():
    """dark water far below the wheel"""
    q = Q(11); a = AXIS - Z * 24.; q.M.raw([a + (-140, -140, 0), a + (140, -140, 0), a + (140, 140, 0), a + (-140, 140, 0)], Z, [(0, 0), (1, 0), (1, 1), (0, 1)], [[0, 1, 2], [0, 2, 3]], 'water'); q.sheet(a + (-140, -140, -3), X * 280, Y * 280, 'mo', Z, (.3, .4, .45), 14.); return q
def suitcase_():
    import suitcase; q = Q(12); suitcase.add(q.M, mat(p=(0, 0, -.22))); return q
def build():
    P = {f'nook{k}': nooks.nook(k) for k in range(NN)}; P.update(rails=rails(), guides=guides(), hallmod=hallmod(), jetty=jetty(), slab=slab(), ledge=ledge(), cover=cover(), roof0=roof(0), roof1=roof(1), pod=pod(), arm=arm(), hub=hub(), basin=basin_()); C_, HM = [], {}
    B = lambda c: mat(p=BASE[c]); put = lambda n, M, c: C_.append((n, B(c) @ M, ID[c]))
    def home(n, M, c): HM[n] = (B(c) @ M, ID[c])
    for i in range(GX):
        for j in range(GZ): home(f'nook{i + GX * j}', T(PX * i, DG, PZ * j), 'grid')
    order = sorted(((a, b) for a in range(-3, 4) for b in range(-5, 5)), key=lambda q: abs(q[0]) + abs(q[1]))
    for a, b in order:
        for i in range(GX):
            for j in range(GZ): put(f'nook{i + GX * j}', T(PX * (i + GX * a), DG, PZ * (j + GZ * b)), 'grid')
    for a in range(-24, 25): put('rails', T(9. * a, 0, 0), 'grid')
    home('rails', T(0, 0, 0), 'grid')
    for a in range(-2, 2):
        for b in range(-9, 9):
            for i in range(GX):
                for j in range(GZ): put(f'nook{i + GX * j}', T(PX * (i + GX * a) - 4.5, DS, PZ * (j + GZ * b)), 'shaft')
    [put('guides', T(0, 0, PZ * b), 'shaft') for b in range(-36, 37)]; home('guides', T(0, 0, 0), 'shaft')
    # quiet hall: the door stands between two rows of columns
    for i in range(-14, 15):
        for j in range(0, 26): put('hallmod', T(8. * i, 5. + 8. * j, 0), 'hall')
    home('hallmod', T(8., 5. + 8. * 4, 0), 'hall'); [put('jetty', T(0, 8. * j, 0), 'hall') for j in range(26)]; home('jetty', T(0, 16., 0), 'hall')
    # slope: level terraces, two rows of houses
    n = 0
    for i in range(-13, 14):
        x = PX * i; z = -PX * TAN * i
        for j in range(-5, 1): k = (i * 7 + j * 11) % NN; put(f'nook{k}', T(x - 4.5, DL, z + PZ * j - 1.6), 'slope')
        put(f'roof{i % 2}', T(x - 4.5, DL, z - 1.6), 'slope'); put(f'roof{(i + 1) % 2}', T(x, DL + 34., z + PZ * 4 + 4.), 'slope'); [put(f'roof{(i + 1) % 2}', T(x, DL + 34., z + PZ * j + 4.), 'slope') for j in ()]
        for j in range(-3, 5): k = (i * 5 + j * 13 + 3) % NN; put(f'nook{k}', T(x, DL + 34., z + PZ * j + 4.), 'slope')
    for i in range(-23, 24): put('slab', T(STEP_[0] * i, 0, -STEP_[1] * i - 1.25), 'slope')
    home('slab', T(0, 0, -1.25), 'slope'); tl = mat(np.array([[np.cos(A30), 0, np.sin(A30)], [0, 1, 0], [-np.sin(A30), 0, np.cos(A30)]])); [put('ledge', tl @ T(6. * i - 3., 0, 0), 'slope') for i in range(-22, 23)]; home('ledge', tl @ T(-3., 0, 0), 'slope'); [home(f'roof{k}', T(PX * k - 4.5, DL, -PX * TAN * k - 1.6), 'slope') for k in (0, 1)]; put('cover', T(0, 0, 95.), 'slope'); home('cover', T(0, 0, 95.), 'slope')
    # well: rings of rooms round a shaft; our room falls along its wall
    R = PX / 2 / np.tan(np.pi / 18); c = np.array((0., 7.0, 0.))
    for h in range(-33, 34):
        for k in range(18): u = 20. * k + 10.; put(f'nook{(k * 5 + (h % 3) * 11) % NN}', T(*c) @ mat(rot(u - 90)[:3, :3]) @ T(-4.5, R, PZ * h), 'well')
    # empty space: rooms that drift
    g = np.random.default_rng(12); placed = []
    while len(placed) < 170:
        d = g.normal(size=3); d /= np.linalg.norm(d); d[1] = abs(d[1]); r = 26. + 330. * g.random() ** 1.1; p = d * r + (0, 6, 0)
        if any(np.linalg.norm(p - q) < 17 for q in placed) or p[1] < 12: continue
        from scipy.spatial.transform import Rotation as Ro
        placed.append(p); put(f'nook{g.integers(NN)}', T(*p) @ mat(face(p, g, Ro)) @ T(-4.5, -4., -1.), 'void')
    # wheel
    for i in range(20):
        if i: put('pod', T(*AXIS) @ mat(rot(18. * i)[:3, :3]) @ T(*-AXIS), 'pods')
        put('arm', T(*AXIS) @ mat(rot(18. * i)[:3, :3]) @ T(*-AXIS), 'pods')
    home('pod', T(*AXIS) @ mat(rot(18. * 3)[:3, :3]) @ T(*-AXIS), 'pods'); home('arm', T(*AXIS) @ mat(rot(18. * 3)[:3, :3]) @ T(*-AXIS), 'pods'); put('hub', T(0, 0, 0), 'pods'); home('hub', T(0, 0, 0), 'pods'); put('basin', T(0, 0, 0), 'pods'); home('basin', T(0, 0, 0), 'pods'); return P, C_, HM
def face(p, g, Ro):
    """turned at random; two of three show their open side"""
    while True:
        R = Ro.random(random_state=int(g.integers(1 << 30))).as_matrix()
        if g.random() < .30 or -R[:, 1] @ (-p / np.linalg.norm(p)) > .55: return R
ND, DR = 66, PX / 2 / np.tan(np.pi / 66)
def drum(phi):
    """rooms in the wall round the wheel, turned by phi: names, matrices"""
    global _D
    if '_D' not in globals():
        n, L_ = [], []
        for h in range(-5, 8):
            for k in range(ND): n.append(f'nook{(k * 7 + h * 11) % NN}'); L_.append(mat(rot(360. * k / ND - 90)[:3, :3]) @ T(-4.5, DR, PZ * h + .7))
        _D = n, np.array(L_)
    return _D[0], T(*(BASE['drum'] + AXIS)) @ mat(rot(np.degrees(phi))[:3, :3]) @ _D[1]
if __name__ == '__main__':
    P, C_, HM = build(); print({k: v.M.tris for k, v in P.items() if k[0] != 'n'}, len(C_), 'copies', sum(P[n].M.tris for n, _, _ in C_), 'tris'); print(DR, len(drum(0.)[0])); from collections import Counter; print(Counter(CELLS[c] for _, _, c in C_)); print(set(P) - set(HM))
