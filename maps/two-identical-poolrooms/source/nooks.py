"""nooks.py: the poolrooms that pass outside. nook(k) -> one lit room, open to the front (y = 0), 9 m wide and 5 m high with its walls and its floor slab; origin at the left front corner of the floor."""
import numpy as np
from parts import *; import things
PX, PZ, H_, A_, B_ = 9.0, 5.0, 3.5, .3, 8.7; WL = -.12
PAL = [dict(w='tw', c=(1, 1, 1), t='ta', l=NEON), dict(w='tw', c=(1., .93, .68), t='ta', l=WARM), dict(w='sm', c=(.62, .92, .88), t='frame', l=COOL), dict(w='sm', c=(.30, .55, .85), t='ta', l=COOL), dict(w='sm', c=(1., .82, .78), t='ta', l=NEON), dict(w='tw', c=(.92, 1., .97), t='frame', l=DAY), dict(w='sm', c=(.90, .96, .92), t='ta', l=DAY), dict(w='sm', c=(.96, .86, .50), t='frame', l=WARM)]
class Nook(Q):
    def __init__(s, k): s.g = np.random.default_rng(900 + k); super().__init__(900 + k); s.k = k; s.p = PAL[int(s.g.permutation(8)[0]) if k > 7 else k]; s.D = 9.
    def shell(s, D=9., holes=(), back=(), ceil='ceil', cc=W1, floor='floor', cf=W1, backwall=True):
        s.D = D; p = s.p; s.plate((A_, 0, 0), X, Y, B_ - A_, D, floor, Z, [(a - A_, c, b - A_, d) for a, b, c, d in holes], cf); s.plate((A_, 0, H_), X, Y, B_ - A_, D, ceil, -Z, (), cc)
        s.plate((A_, 0, 0), Y, Z, D, H_, p['w'], X, (), p['c']); s.plate((B_, 0, 0), Y, Z, D, H_, p['w'], -X, (), p['c'])
        if backwall: s.plate((A_, D, 0), X, Z, B_ - A_, H_, p['w'], -Y, [(a - A_, c, b - A_, d) for a, c, b, d in back], p['c'])
        s.M.box((A_, 0, 1.18), (A_ + .008, D, 1.34), p['t'], step=1., drop='x-'); s.M.box((B_ - .008, 0, 1.18), (B_, D, 1.34), p['t'], step=1., drop='x+')
    def front(s, edge='rail'):
        """slab and piers seen from outside"""
        M = s.M; s.plate((0, 0, H_ - PZ), X, Z, PX, PZ - H_ - .16, 'tw', -Y, (), (.90, .97, 1.), .6); M.box((0, -.012, -.90), (PX, .0, -.74), 'ta', step=.6, drop='y+x-x+')
        for x in (2.25, 6.75): n = unit(np.array((0, .52, -.85))); u = np.cross(X, n); c = np.array((x, -.46, -.02)); M.tube([(x, 0, -.24), (x, -.30, -.05), (x, -.46, .02)], .014, 'iron', 8, caps=False); M.bev(c + (-.34, -.05, .012), c + (.34, .05, .05), 'iron', .01); M.quad([c - X * .32 - u * .035, c + X * .32 - u * .035, c + X * .32 + u * .035, c - X * .32 + u * .035][::1 if np.cross(X, u) @ n > 0 else -1], 'ulamp', np.clip(s.p['l'] * 16. / 60., 0, 4)); s.lamp(c + n * .004, X * .32, u * .035 * (1 if np.cross(X, u) @ n > 0 else -1), s.p['l'] * 34.)
        M.box((0, -.05, -.16), (PX, .02, .0), 'ta', step=.6); s.plate((0, 0, 0), X, Z, A_, H_, 'tw', -Y); s.plate((B_, 0, 0), X, Z, PX - B_, H_, 'tw', -Y)
        for x in (.62, 8.38): M.tube([(x, -.02, -.52), (x, -.20, -.52)], .05, 'steel', 12, caps=False)          # overflow pipes
        if edge == 'rail': rail(M, [(A_, .10, 1.05), (B_, .10, 1.05)], [(x, .10) for x in np.linspace(A_ + .1, B_ - .1, 7)])
        if edge == 'glass': glass_(s, (A_, .08, .02), X * (B_ - A_), Z * 1.02); M.tube([(A_, .08, 1.06), (B_, .08, 1.06)], .024, 'chrome', 10, caps=False)
        if edge == 'wall': M.box((A_, .02, 0), (B_, .26, .62), s.p['w'], s.p['c'], .5, 'x-x+z-'); M.bev((A_, -.01, .62), (B_, .29, .68), 'ta', .015)
    def pool(s, x0, x1, y0, y1, d=1.1, **k): basin(s, x0, x1, y0, y1, d, **{**dict(side='sm', bot='mo', st=.8, power=26.), **k}); s.water(x0, x1, y0, y1)
    def water(s, x0, x1, y0, y1, z=WL): s.M.panel((x0, y0, z), X * (x1 - x0), Y * (y1 - y0), 'water')
    def panels(s, pts, L=9., wid=.6, ln=1.8, al=X): [tube_light(s, x, y, H_, al, s.p['l'] * L, wid=wid, ln=ln) for x, y in pts]
    def globes(s, pts, L=30., cord=.9, r=.17): [globe(s, (x, y, H_ - cord), r, s.p['l'] * L, cord) for x, y in pts]
    def thing(s, n, x, y, yaw=0., z=0.): s.M.add(CACHE(n), rot(yaw, 'z', (x, y, z)))
    def door(s, x, y, dark=True, h=2.3, w=.75):
        """a door in the back wall and a bit of the next room"""
        for lo, hi in (((x - w - .12, y - .03, 0), (x - w, y + .3, h + .12)), ((x + w, y - .03, 0), (x + w + .12, y + .3, h + .12)), ((x - w, y - .03, h), (x + w, y + .3, h + .12))): s.M.box(lo, hi, 'frame', step=.4)
_C = {}
def CACHE(n):
    if n not in _C: _C[n] = Mesh().add(things.mesh(n), mat(p=(0, 0, dict(chair=.42, lounger=.30, sign=.27).get(n, 0.)))).one()
    return _C[n]
def glass_(q, o, a, b): q.M.panel(o, a, b, 'glass', W1, None)
def beyond(q, x, y, w, h, D, c=(1, 1, 1), L=9., m='tw'):
    """plain lit room behind an opening of the back wall"""
    q.plate((x - w, y, 0), X, Y, 2 * w, D, 'floor', Z, (), W1, .8); q.plate((x - w, y, h), X, Y, 2 * w, D, 'ceil', -Z, (), W1, .8); q.plate((x - w, y, 0), Y, Z, D, h, m, X, (), c, .8); q.plate((x + w, y, 0), Y, Z, D, h, m, -X, (), c, .8); q.plate((x - w, y + D, 0), X, Z, 2 * w, h, m, -Y, (), c, .8); tube_light(q, x, y + D / 2, h, Y, q.p['l'] * L, wid=.5, ln=1.6)
# ---- twenty kinds of room
def plain(q): q.shell(9., [(1.6, 7.4, 1.6, 7.4)]); q.pool(1.6, 7.4, 1.6, 7.4, lanes=2, lad=[('x', 3.), ('X', 6.)], lamps=2); q.panels([(2.6, 4.5), (6.4, 4.5)], al=Y); q.thing('lounger', 1.0, 8.3, 90); q.front('rail')
def edge(q): q.shell(10., [(A_, B_, .3, 7.8)]); q.pool(A_, B_, .3, 7.8, 1.2, cop='Y', lamps=3); q.globes([(x, y) for x in (2.4, 6.6) for y in (2.6, 6.)]); q.door(4.5, 10.); q.plate((3.75, 9.99, 0), X, Z, 1.5, 2.3, 'dark', -Y); q.front('glass'); [q.thing('chair', x, 8.9, 180) for x in (1.4, 2.4, 6.9)]
def colonnade(q):
    q.shell(14., [(A_, B_, 1.4, 14.)], backwall=True); q.pool(A_, B_, 1.4, 14., .7, cop='y', lamps=0)
    for x in (2.4, 6.6):
        for y in (3., 6.4, 9.8): column(q, x, y, -.7, H_, .26, (.90, .98, 1.), seg=20)
    q.panels([(4.5, 3.), (4.5, 6.4), (4.5, 9.8), (4.5, 12.6)], 8.); q.front('rail')
def stairs_in(q):
    q.shell(11., [(A_, B_, 2.4, 9.6)]); M = q.M; q.water(A_, B_, 2.4, 9.6); q.plate((A_, 5.4, -1.5), X, Y, 8.4, 4.2, 'mo', Z); q.plate((A_, 9.6, -1.5), X, Z, 8.4, 1.5, 'sm', -Y)
    for i in range(6): q.sheet((A_, 2.4 + .5 * i, -.25 * (i + 1)), X * 8.4, Z * .25, 'sm', Y, st=.8); q.sheet((A_, 2.4 + .5 * i, -.25 * (i + 1)), X * 8.4, Y * .5, 'mo', Z, st=.8); M.box((A_, 2.4 + .5 * i - .0, -.25 * i - .03), (B_, 2.4 + .5 * i + .04, -.25 * i + .004), 'frame', step=.8)
    for x in (A_, B_): q.sheet((x, 2.4, -1.5), Y * 7.2, Z * 1.5, 'sm', X if x < 4 else -X)
    rail(M, [(4.5, 2.0, .95), (4.5, 5.6, -.55)], []); [M.tube([(4.5, 2.0 + 1.8 * i, .95 - .75 * i), (4.5, 2.0 + 1.8 * i, -1.4 if i else 0)], .02, 'chrome', 8) for i in range(3)]; q.globes([(2.3, 4.), (6.7, 4.), (2.3, 7.6), (6.7, 7.6)], 28.); q.front('none')
def slide(q):
    q.shell(12., [(1.2, 7.8, 5.2, 11.)]); q.pool(1.2, 7.8, 5.2, 11., 1.1, lamps=2, cop='xXyY'); t = np.linspace(0, 1, 60); a = -np.pi / 2 + t * 2.2 * np.pi; r = 1.35; C_ = np.stack([4.5 + r * np.cos(a) + 1.6 * (t - .5), 4.0 - 0 * a + r * np.sin(a) + 2.6 * t ** 2, 2.75 - 2.35 * t ** .95], 1); col = [(.93, .66, .05), (.86, .16, .10), (.10, .45, .75), (.10, .62, .50)][q.k % 4]; chute(q.M, C_, col, 1.2); [q.M.tube([(C_[i, 0], C_[i, 1], -.0 if C_[i, 1] < 5.2 else -1.1), C_[i] - Z * .15], .05, 'gloss', 14, (.90, .92, .92)) for i in (4, 22, 40)]; q.M.bev(C_[0] + (-1.5, -.55, -.18), C_[0] + (.05, .55, -.12), 'gloss', .02, (.90, .92, .92)); [q.M.tube([C_[0] + (x, y, -2.75), C_[0] + (x, y, .8)], .035, 'chrome', 10) for x in (-1.45, -.1) for y in (-.5, .5)]; q.panels([(2.2, 3.), (6.8, 3.), (2.2, 8.), (6.8, 8.)], 8.); q.front('rail')
def arches(q):
    q.shell(12., [(A_, B_, 1., 11.)], back=()); q.pool(A_, B_, 1., 11., .6, cop='y')
    for y in (3.2, 6.4, 9.6): arcwall(q, (A_, y, -.6), X, Z, 8.4, H_ + .6, q.p['w'], -Y, [(1.6, 1.0, 2.2), (4.2, 1.0, 2.2), (6.8, 1.0, 2.2)], q.p['c'], th=.35); arcwall(q, (A_, y + .35, -.6), X, Z, 8.4, H_ + .6, q.p['w'], Y, [(1.6, 1.0, 2.2), (4.2, 1.0, 2.2), (6.8, 1.0, 2.2)], q.p['c'])
    q.panels([(2.4, 2.1), (6.6, 2.1), (4.5, 4.9), (4.5, 8.), (4.5, 10.8)], 8.); q.front('wall')
def mushroom(q):
    q.shell(9., [(1.4, 7.6, 1.4, 7.8)]); q.pool(1.4, 7.6, 1.4, 7.8, .7, bot='sm', cb=(.60, .92, .96), lamps=2); o = np.array((4.5, 4.5, -.7)); M = q.M; M.lathe([(.16, 0), (.14, .2), (.12, 2.3)], 'gloss', 20, o, c=(.95, .93, .88)); th = np.linspace(0, np.pi / 2, 10); M.lathe(np.stack([np.cos(th) * 1.25, 2.25 + np.sin(th) * .55], 1), 'gloss', 36, o, c=(.86, .10, .07)); M.lathe([(1.25, 2.25), (1.2, 2.18), (0, 2.20)][::-1], 'gloss', 36, o, c=(.95, .93, .88))
    for k in range(9): t, p = q.g.uniform(.35, 1.25), k * .7; v = np.array((np.cos(t) * np.cos(p) * 1.25, np.cos(t) * np.sin(p) * 1.25, 2.25 + np.sin(t) * .55)); n = unit(v * np.array((1, 1, 3.)) - (0, 0, 6.75)); B = unit(np.cross(n, Y)); A = Mesh(); A.lathe([(.13, 0), (.11, .012), (0, .018)], 'gloss', 14, c=(.95, .95, .92)); M.add(A, aff(B, np.cross(n, B), n, o + v))
    q.panels([(2.2, 2.4), (6.8, 2.4), (2.2, 6.6), (6.8, 6.6)], 8.); q.front('rail')
def showers(q):
    q.shell(8.); M = q.M
    for x in (2.2, 3.9, 5.6, 7.3): q.plate((x, 4.8, 0), Y, Z, 3.2, 2.1, 'ta', X); q.plate((x - .1, 4.8, 0), Y, Z, 3.2, 2.1, 'ta', -X); M.box((x - .1, 4.77, 0), (x, 4.8, 2.1), 'white'); M.box((x - .1, 4.8, 2.1), (x, 8., 2.13), 'white')
    for x in (1.25, 3.05, 4.75, 6.45, 8.0): M.tube([(x, 8., 1.1), (x, 7.94, 1.1), (x, 7.94, 2.3), (x, 7.6, 2.4)], .014, 'chrome', 8); M.lathe([(0, -.004), (.105, 0), (.10, .02), (.02, .06)], 'chrome', 18, (x, 7.56, 2.36))
    bench(M, (1.4, 2.6, 0), X, 6.2); [hook(M, (x, 8., 1.6), -Y) for x in (.7, 2.6)]; q.panels([(2.4, 1.6), (6.6, 1.6), (2.4, 6.), (6.6, 6.)], 8.5); q.front('glass')
def lockers(q):
    q.shell(9.); M = q.M; cs = [(.20, .50, .56), (.90, .62, .20), (.75, .24, .18), (.30, .40, .66)][q.k % 4]
    for y0, n, y1 in ((8.45, -Y, 9.), (4.2, -Y, 4.7)):
        for i in range(16):
            for z in (.12, 1.12): x = .7 + .48 * i; M.bev((x, y0, z), (x + .46, y1, z + .97), 'gloss', .008, cs if (i * 7 + int(z)) % 9 else np.array(cs) * .8); [M.box((x + .12, y0 - .004, z + .76 + .04 * j), (x + .34, y0 - .001, z + .775 + .04 * j), 'rubber') for j in range(3)]; M.lathe([(.016, 0), (.016, .02), (0, .024)], 'chrome', 10, (x + .40, y0, z + .5), ax=(X, Z, -Y))
        M.box((.7, y0, 0), (.7 + .48 * 16, y1, .12), 'dark')
    bench(M, (1.2, 2.2, 0), X, 6.6); bench(M, (1.2, 6.4, 0), X, 6.6); q.panels([(2.4, 2.8), (6.6, 2.8), (2.4, 6.8), (6.6, 6.8)], 9.); q.front('rail')
def loungers(q):
    q.shell(10., [(A_, B_, 5.4, 9.4)]); q.pool(A_, B_, 5.4, 9.4, 1.2, cop='y', lamps=2); [q.thing('lounger', x, 3.0, 180) for x in np.arange(1.2, 8.3, 1.15)]
    for x in (2.35, 6.95): q.M.tube([(x, 1.2, 0), (x, 1.2, 2.3)], .022, 'white', 10); q.M.lathe([(1.25, 1.95), (.7, 2.25), (.02, 2.42)], 'cloth', 8, (x, 1.2, 0), c=(.90, .35, .20) if q.k % 2 else (.12, .42, .55)); q.M.lathe([(.02, 2.41), (.7, 2.24), (1.25, 1.94)], 'cloth', 8, (x, 1.2, 0), c=(.6, .25, .15) if q.k % 2 else (.09, .30, .4))
    q.panels([(2.4, 4.), (6.6, 4.), (2.4, 8.), (6.6, 8.)], 9.); q.front('rail')
def telescope(q):
    """doors behind doors"""
    q.shell(6., [], [(3.3, 0, 5.7, 2.62)]); y = 6.; w, h = 2.6, 3.2
    q.door(4.5, 6., h=2.5, w=1.08)
    for i in range(3): q.plate((4.5 - w, y + .3, 0), X, Y, 2 * w, 4., 'floor', Z, (), W1, .8); q.plate((4.5 - w, y + .3, h), X, Y, 2 * w, 4., 'ceil', -Z, (), W1, .8); [q.plate((4.5 + s * w, y + .3, 0), Y, Z, 4., h, q.p['w'], -X * s, (), q.p['c'], .8) for s in (-1, 1)]; q.plate((4.5 - w, y + .3, 0), X, Z, 2 * w, h, q.p['w'], Y, [(w - 1.2, 0, w + 1.2, 2.62)], q.p['c'], .8); y += 4.3; q.plate((4.5 - w, y, 0), X, Z, 2 * w, h, q.p['w'], -Y, [(w - 1.2, 0, w + 1.2, 2.62)] if i < 2 else [], q.p['c'], .8); q.door(4.5, y, h=2.5, w=1.08) if i < 2 else None; tube_light(q, 4.5, y - 2., h, X, q.p['l'] * 9., wid=.5, ln=1.6)
    q.pool(1.0, 3.0, 1.2, 4.8, .8, lad=[('X', 3.)]); q.pool(6.0, 8.0, 1.2, 4.8, .8); q.panels([(2.4, 3.), (6.6, 3.)], 9., al=Y); q.front('rail')
def deep(q):
    """dark, lit from below the water"""
    q.p = dict(w='sm', c=(.10, .24, .36), t='frame', l=COOL); q.shell(11., [(A_, B_, .9, 10.)], ceil='sm', cc=(.06, .14, .22), cf=(.4, .5, .6)); q.pool(A_, B_, .9, 10., 1.35, cop='yY', lamps=4, col=(.40, 1., 1.), power=95.); q.front('glass'); [pot(q, (x, 11. - .004, 2.2), -Y, X, .12, WARM * 16.) for x in (1.5, 4.5, 7.5)]
def bridge(q):
    q.shell(12., [(A_, B_, 1.2, 11.)]); q.pool(A_, B_, 1.2, 11., 1.3, cop='yY', lamps=2); M = q.M; n = 20; t = np.linspace(0, 1, n + 1); y = 1.0 + 10.2 * t; z = .02 + .75 * np.sin(np.pi * t)
    for i in range(n): q.sheet((3.7, y[i], z[i]), X * 1.6, np.array((0, y[i + 1] - y[i], z[i + 1] - z[i])), 'floor', Z); q.sheet((3.7, y[i], z[i] - .16), X * 1.6, np.array((0, y[i + 1] - y[i], z[i + 1] - z[i])), 'ta', -Z); [q.M.quad([(x, y[i], z[i] - .16), (x, y[i + 1], z[i + 1] - .16), (x, y[i + 1], z[i + 1]), (x, y[i], z[i])][::s], 'ta') for x, s in ((5.3, 1), (3.7, -1))]
    for x in (3.76, 5.24): P = np.stack([0 * y + x, y, z + 1.0], 1); M.tube(P, .022, 'chrome', 10); M.tube(P - Z * .45, .016, 'chrome', 8); [M.tube([(x, y[i], z[i]), (x, y[i], z[i] + 1.)], .018, 'chrome', 8, caps=False) for i in range(0, n + 1, 4)]
    q.globes([(1.9, 3.4), (7.1, 3.4), (1.9, 8.4), (7.1, 8.4)], 32., 1.1, .22); q.front('rail')
def spiral_(q):
    q.shell(10., [(1.2, 5.2, 1.4, 8.6)]); q.pool(1.2, 5.2, 1.4, 8.6, 1.2, lanes=1, lad=[('x', 4.)], lamps=1); spiral(q.M, (6.9, 4.4, 0), 0., H_, 1.1, 1.15, q.k); q.M.lathe([(1.28, H_ - .002), (1.28, H_ - .06), (1.2, H_ - .06), (1.2, H_ - .003), (0, H_ - .003)][::-1], 'dark', 40, (6.9, 4.4, 0)); q.panels([(3.2, 3.), (3.2, 7.), (7.4, 8.)], 9.); q.front('rail')
def balls(q):
    q.shell(10., [(A_, B_, .8, 9.4)]); q.pool(A_, B_, .8, 9.4, 1.0, cop='yY', lamps=2); cs = [(.86, .07, .06), (.06, .30, .76), (.95, .66, .03), (.05, .55, .30), (.93, .93, .90), (.86, .25, .52)]; P = []
    for i in range(400):
        r = q.g.uniform(.28, .75); x, y = q.g.uniform(A_ + r, B_ - r), q.g.uniform(.8 + r, 9.4 - r)
        if all(np.hypot(x - a, y - b) > r + s + .02 for a, b, s in P): P.append((x, y, r)); sphere(q.M, (x, y, WL + r * .62), r, 'gloss', cs[i % 6], 22)
        if len(P) > 22: break
    q.panels([(2.4, 2.6), (6.6, 2.6), (2.4, 7.), (6.6, 7.)], 9.); q.front('glass')
def moon(q):
    """one big lamp over round water"""
    q.shell(10., [(1.4, 7.6, 1.8, 8.2)], cc=(.7, .75, .8)); q.pool(1.4, 7.6, 1.8, 8.2, .9, lamps=0); globe(q, (4.5, 5., 1.75), .95, q.p['l'] * 9., 1.7, faces=5); [q.thing('chair', x, y, a) for x, y, a in ((1.0, 8.9, 200), (7.9, 9., 160))]; q.front('rail')
def tiers(q):
    """seats in steps round a small pool"""
    q.shell(10., [(2.4, 6.6, 1.0, 4.6)]); q.pool(2.4, 6.6, 1.0, 4.6, 1.2, lad=[('X', 2.6)], lamps=1)
    for i in range(4): z, y = .42 * (i + 1), 5.6 + 1.05 * i; q.sheet((A_, y, z - .42), X * 8.4, Z * .42, 'sm', -Y, (.62, .90, .94)); q.sheet((A_, y, z), X * 8.4, Y * (1.05 if i < 3 else 1.25), 'floor', Z); q.M.bev((A_, y - .03, z - .04), (B_, y + .10, z + .008), 'ta', .01)
    q.panels([(2.4, 2.8), (6.6, 2.8), (2.4, 6.6), (6.6, 6.6)], 8.); q.front('rail')
def pipes(q):
    """closed slide that crosses the room"""
    q.shell(12., [(A_, B_, 6.4, 11.4)]); q.pool(A_, B_, 6.4, 11.4, 1.3, cop='y', lamps=2); t = np.linspace(0, 1, 70); s = 1 if q.k % 2 else -1; C_ = np.stack([4.5 + s * (4.6 - 5.0 * t + 1.3 * np.sin(t * 5.2)), 2.2 + 5.6 * t ** 1.5, 2.65 - 2.0 * t], 1); pipe(q.M, C_, .52, [(.95, .60, .05), (.10, .48, .70), (.80, .14, .12), (.12, .60, .42)][q.k // 2 % 4], 24)
    [q.M.tube([(C_[i, 0], C_[i, 1], 0 if C_[i, 1] < 6.4 else -1.3), C_[i] - Z * .5], .06, 'steel', 14) for i in (12, 34, 56)]; q.panels([(2.4, 2.6), (6.6, 2.6), (2.4, 9.), (6.6, 9.)], 9.); q.front('rail')
def dive(q):
    q.shell(13., [(1.0, 8.0, 4.0, 12.)]); q.pool(1.0, 8.0, 4.0, 12., 1.4, lanes=3, lamps=3, cop='xXyY'); M = q.M
    for x in (2.6, 4.5, 6.4): M.box((x - .28, 3.0, 0), (x + .28, 3.7, .55), 'sm', (.62, .9, .94), .4, 'z-'); M.bev((x - .24, 3.05, .55), (x + .24, 5.0, .61), 'gloss', .012, (.93, .94, .92)); M.box((x - .24, 4.75, .611), (x + .24, 4.98, .614), 'gloss', (.85, .12, .08))
    q.panels([(2.4, 3.), (6.6, 3.), (2.4, 7.), (6.6, 7.), (4.5, 10.6)], 9.); q.front('rail')
def windows(q):
    """bright panes in the back wall"""
    q.shell(9., [(1.2, 7.8, 2.2, 7.8)], [(1.2 + 2.3 * i, .9, 3.0 + 2.3 * i, 3.0) for i in range(3)]); q.pool(1.2, 7.8, 2.2, 7.8, 1.1, lamps=0, lad=[('x', 4.)])
    for i in range(3): x0, x1 = 1.2 + 2.3 * i, 3.0 + 2.3 * i; q.sheet((x0, 9.5, .9), X * 1.8, Z * 2.1, 'sky', -Y, np.clip(DAY * .55, 0, 4), None); q.lamp(((x0 + x1) / 2, 9.49, 1.95), X * .9, Z * 1.05, DAY * 5.5); [q.sheet((x, 9., .9), Y * .5, Z * 2.1, 'tw', n) for x, n in ((x0, X), (x1, -X))]; q.sheet((x0, 9., .9), X * 1.8, Y * .5, 'ta', Z); q.sheet((x0, 9., 3.), X * 1.8, Y * .5, 'tw', -Z); [q.M.box((x0 + 1.8 * j / 3 - .02, 9.40, .9), (x0 + 1.8 * j / 3 + .02, 9.45, 3.), 'white') for j in (1, 2)]; q.M.box((x0, 9.40, 1.93), (x1, 9.45, 1.97), 'white')
    q.panels([(4.5, 1.4)], 7.); q.front('rail')
def tunnel(q):
    """a vault with a channel"""
    p = q.p; M = q.M; D = 14.; q.D = D; q.plate((A_, 0, 0), X, Y, 8.4, D, 'floor', Z, [(2.6, 0, 5.8, D)]); q.pool(A_ + 2.6, A_ + 5.8, 0., D, .8, cop='xX', side='ta'); n = 24; an = np.linspace(0, np.pi, n + 1); ys = np.linspace(0, D, 24); cx, R, z0, f = 4.5, 4.2, .9, .60; P = np.array([(cx + np.cos(t) * R, y, z0 + np.sin(t) * R * f) for y in ys for t in an]); Nn = np.array([(-np.cos(t) * f, 0, -np.sin(t)) for y in ys for t in an]); U = np.array([(t * R, y) for y in ys for t in an]); k = (np.arange(len(ys) - 1)[:, None] * (n + 1) + np.arange(n)).ravel(); M.raw(P, unit(Nn), U, np.concatenate([np.stack([k, k + n + 1, k + n + 2], 1), np.stack([k, k + n + 2, k + 1], 1)]), p['w'], p['c'])
    for x, s in ((A_, X), (B_, -X)): q.plate((x, 0, 0), Y, Z, D, z0, p['w'], s, (), p['c'])
    for y in np.arange(.2, D, 2.6): M.tube([(cx + np.cos(t) * (R - .1), y, z0 + np.sin(t) * (R - .1) * f) for t in an], .11, p['t'], 10, caps=False)
    q.plate((A_, D, 0), X, Z, 8.4, H_, p['w'], -Y, (), p['c']); xs = np.linspace(A_, B_, 25); hz = z0 + np.sqrt(np.maximum(1 - ((xs - cx) / R) ** 2, 0)) * R * f; [M.quad([(xs[i], 0, hz[i]), (xs[i + 1], 0, hz[i + 1]), (xs[i + 1], 0, H_), (xs[i], 0, H_)], 'tw') for i in range(24)]
    [tube_light(q, cx, y, z0 + R * f - .02, Y, p['l'] * 11., wid=.35, ln=1.5) for y in (1.5, 4.1, 6.7, 9.3, 11.9)]; q.front('none')
KINDS = [plain, edge, colonnade, slide, arches, deep, stairs_in, windows, tunnel, mushroom, loungers, bridge, telescope, balls, tiers, showers, moon, dive, pipes, lockers, spiral_]
ORDER = ['edge', 'colonnade', 'slide', 'arches', 'deep', 'windows', 'tunnel', 'balls', 'bridge', 'stairs_in', 'pipes', 'moon', 'plain', 'telescope', 'mushroom', 'dive', 'loungers', 'spiral_', 'showers', 'tiers', 'lockers', 'edge', 'arches', 'plain', 'slide', 'tunnel', 'colonnade', 'windows', 'pipes', 'stairs_in', 'moon', 'dive']
NN = len(ORDER)
def nook(k): q = Nook(k); globals()[ORDER[k]](q); return q
if __name__ == '__main__':
    t = 0
    for k in range(NN): q = nook(k); t += q.M.tris; print(k, ORDER[k], q.M.tris, q.M.k, 'lamps', len(q.L), 'depth', q.D)
    print('sum', t)
