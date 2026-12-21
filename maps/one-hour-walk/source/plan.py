"""The plan of the place: a grid of 0.2 m cells with a floor and a ceiling height, materials, water and lamps. Everything is laid on a lattice of 0.6 m, the size of a ceiling board."""
import numpy as np
C = .2
WALLA, CARPET, BOARD, WALLB, WHITE, VINYL, CLOTH, WOOD, BOX, STEEL, CONC, BLACK = range(12)
WARM = np.array([1., .90, .66]); PALE = np.array([1., .95, .84]); COLD = np.array([.86, .97, 1.]); AMBER = np.array([1., .62, .26])
c_ = lambda v: int(round(v / C))
class Plan:
    def __init__(s, w, h):
        s.w, s.h = c_(w), c_(h); z = (s.h, s.w); s.zf = np.full(z, 9., np.float32); s.zc = np.full(z, -9., np.float32); s.mat = np.zeros(z, np.uint32); s.wat = np.full(z, -99., np.float32); s.lamp = np.zeros(z, np.uint16); s.flag = np.zeros(z, np.uint8); s.lamps = []; s.chairs = []; s.x0 = s.y0 = 0.; s.rng = np.random.default_rng(1)
    def at(s, x, y): s.x0, s.y0 = x, y; return s
    def sl(s, a, b, c, d): return (slice(max(c_(s.y0 + b), 0), max(c_(s.y0 + d), 0)), slice(max(c_(s.x0 + a), 0), max(c_(s.x0 + c), 0)))
    def isopen(s, q): return s.zf[q] < s.zc[q]
    def room(s, a, b, c, d, z=0., h=2.7, wall=WALLA, floor=CARPET, ceil=BOARD, riser=0):
        q = s.sl(a, b, c, d); s.zf[q] = z; s.zc[q] = z + h if h < 100 else h; s.mat[q] = wall + 32 * floor + 1024 * ceil + 32768 * riser; s.flag[q] = 0; s.wat[q] = -99
    def solid(s, a, b, c, d): q = s.sl(a, b, c, d); s.zf[q] = 9; s.zc[q] = -9; s.mat[q] = 0; s.flag[q] = 0; s.wat[q] = -99
    def ceil(s, a, b, c, d, z): q = s.sl(a, b, c, d); s.zc[q] = np.where(s.isopen(q), z, s.zc[q])
    def floor(s, a, b, c, d, z, riser=CARPET, mat=None):
        q = s.sl(a, b, c, d); o = s.isopen(q); s.zf[q] = np.where(o, z, s.zf[q]); m = s.mat[q] & 32767; m = m if mat is None else (m & ~np.uint32(31 * 32)) + 32 * mat; s.mat[q] = np.where(o, m + 32768 * riser, s.mat[q])
    def block(s, a, b, c, d, h, side, top=None, base=0.):
        """a thing that stands on the floor"""
        q = s.sl(a, b, c, d); o = s.isopen(q); m = (s.mat[q] & 31) + 32 * (side if top is None else top) + (s.mat[q] & (31 * 1024)) + 32768 * side; s.zf[q] = np.where(o, s.zf[q] * 0 + base + h, s.zf[q]); s.mat[q] = np.where(o, m, s.mat[q])
    def door(s, x, y, ax, w=1., h=2.1, z=0., t=.2, floor=CARPET, wall=WOOD, sill=0.):
        """an opening through a wall that lies across the axis ax, centre x, y"""
        a = (x - t / 2, y - w / 2, x + t / 2, y + w / 2) if ax == 0 else (x - w / 2, y - t / 2, x + w / 2, y + t / 2); q = s.sl(*a); s.zf[q] = z + sill; s.zc[q] = z + h; s.mat[q] = wall + 32 * (WOOD if sill else floor) + 1024 * WOOD + (32768 * WOOD if sill else 0); s.flag[q] = 2; s.wat[q] = -99
    def light(s, x, y, hx=.3, hy=.6, c=WARM, k=9., ch=0, up=False, far=None):
        """a panel; x, y its centre in the zone. False when it does not fit"""
        q = s.sl(x - hx, y - hy, x + hx, y + hy); f, e = s.zf[q], s.zc[q]
        if f.size == 0 or not s.isopen(q).all() or np.ptp(f if up else e) > 1e-3 or s.lamp[q].any() or (s.flag[q] == 2).any(): return False
        s.lamps.append(dict(x=float(s.x0 + x), y=float(s.y0 + y), z=float((f if up else e).flat[0]), hx=hx, hy=hy, c=[float(v) for v in np.asarray(c) * k], ch=ch, up=bool(up), far=int(far if far is not None else k > 13.5), id=len(s.lamps) + 1)); s.lamp[q] = len(s.lamps); s.flag[q] = 1 if up else s.flag[q]; return True
    def lights(s, a, b, e, d, px=3., py=3.6, hx=.3, hy=.6, keep=1., ch=None, **k):
        """panels on a lattice; keep: the part that is there"""
        n = 0; ys = np.arange(np.ceil((s.y0 + b) / py) * py, s.y0 + d, py) - s.y0; xs = np.arange(np.ceil((s.x0 + a) / px) * px, s.x0 + e, px) - s.x0
        for j, y in enumerate(ys):
            for i, x in enumerate(xs):
                if s.rng.random() > keep: continue
                X = round((s.x0 + x) / .6) * .6 - s.x0 + (.3 if round(hx / .3) % 2 else 0.); Y = round((s.y0 + y) / .6) * .6 - s.y0 + (.3 if round(hy / .3) % 2 else 0.); n += s.light(X, Y, hx, hy, ch=(ch(X, Y) if ch else 0), **k)
        return n
    def sofa(s, x, y, dr=0, z=None):
        """the armchair: 1.2 x 0.8 m, dr 0 looks to -y, 1 +x, 2 +y, 3 -x"""
        x, y = round(x / C) * C, round(y / C) * C; z = float(s.zf[s.sl(x, y, x + .2, y + .2)][0, 0]) if z is None else z; s.chair(x, y, z, dr, False); P = [(-.6, -.4, .6, .4, .40), (-.6, .2, .6, .4, .86), (-.6, -.4, -.4, .4, .60), (.4, -.4, .6, .4, .60)]
        for a, b, c, d, h in P:
            for _ in range(dr): a, b, c, d = -d, a, -b, c
            s.block(x + min(a, c), y + min(b, d), x + max(a, c), y + max(b, d), h, CLOTH, base=z)
    def chair(s, x, y, z, dr, up):
        w, h = (.6, .4) if dr % 2 == 0 else (.4, .6); q = s.sl(x - w, y - h, x + w, y + h); f, c, m = s.zf[q], s.zc[q], s.mat[q]; assert s.isopen(q).all() and np.ptp(f) < .01 and np.ptp(c) < .01, ('no room for the chair', x, y, np.ptp(f), np.ptp(c), s.isopen(q).all())
        s.chairs.append(dict(x=float(s.x0 + x), y=float(s.y0 + y), z=float(z), dr=dr, up=up, r=[q[1].start, q[0].start, q[1].stop, q[0].stop], f=float(f.flat[0]), c=float(c.flat[0]), m=int(m.flat[0])))
    def desk(s, x, y, w=1.6, d=.8, z=0.): s.block(x, y, x + w, y + d, .74, WOOD, base=z)
    def rooms(s, a, b, c, d, lo=4.8, hi=13., h=2.7, wall=WALLA, floor=CARPET, z=0., opened=.45, door=.35, stub=.8, paper=None, sill=0., ceil=BOARD, doorh=2.1):
        """an open plan cut into rooms: every wall gets a wide gap, a doorway or both"""
        r = s.rng; s.room(a, b, c, d, z, h, wall, floor, ceil); L = .6; walls = []; leaves = []; snap = lambda v: round(v / L) * L
        def cut(a, b, c, d, n):
            w, e = c - a, d - b
            if (w <= hi and e <= hi and (r.random() < .35 or max(w, e) < lo * 2.1)) or max(w, e) < lo * 2 + .1: leaves.append((a, b, c, d)); return
            if w > e * r.uniform(.8, 1.25): m = snap(a + w * r.uniform(.32, .68)); m = min(max(m, snap(a + lo)), snap(c - lo)); walls.append((0, m, b, d)); cut(a, b, m, d, n + 1); cut(m, b, c, d, n + 1)
            else: m = snap(b + e * r.uniform(.32, .68)); m = min(max(m, snap(b + lo)), snap(d - lo)); walls.append((1, m, a, c)); cut(a, b, c, m, n + 1); cut(a, m, c, d, n + 1)
        cut(a, b, c, d, 0); T = lambda ax, m, u, v, t=.1: s.solid(m - t, u, m + t, v) if ax == 0 else s.solid(u, m - t, v, m + t)
        for ax, m, u, v in walls: T(ax, m, u, v)
        for ax, m, u, v in walls:
            # one opening for every stretch of 6 m or so
            n = max(1, int(round((v - u) / 6.5))); e = np.linspace(u, v, n + 1)
            for i in range(n):
                k = r.random(); p0, p1 = e[i] + .8, e[i + 1] - .8
                if p1 - p0 < 1.2: continue
                if k < opened:
                    g = min(r.uniform(1.8, 5.4), p1 - p0); p = snap(r.uniform(p0, p1 - g)); g = max(1.2, snap(g)); q = (m - .1, p, m + .1, p + g) if ax == 0 else (p, m - .1, p + g, m + .1); s.room(*q, z, h, wall, floor, ceil)
                elif k < opened + door: p = round(r.uniform(p0 + .6, p1 - .6) / .2) * .2; s.door(*((m, p) if ax == 0 else (p, m)), ax, 1., doorh, z, floor=floor, sill=sill)
        for (a_, b_, c_2, d_) in leaves:
            w, e = c_2 - a_, d_ - b_
            if r.random() < stub and min(w, e) > 5.4:
                if r.random() < .55: x, y = snap(r.uniform(a_ + 1.8, max(a_ + 1.81, c_2 - 2.4))), snap(r.uniform(b_ + 1.8, max(b_ + 1.81, d_ - 2.4))); s.solid(x, y, x + .6, y + .6)
                else:
                    ax = int(r.integers(2)); l = snap(min(w, e) * r.uniform(.25, .5)); u = lambda lo, hi: snap(r.uniform(lo, max(lo + .01, hi))); x = u(a_ + 1.8, c_2 - 1.8 - (l if ax else 0)); y = u(b_ + 1.8, d_ - 1.8 - (0 if ax else l)); s.solid(x, y, x + (l if ax else .2), y + (.2 if ax else l))
        if paper is not None:
            for (a_, b_, c_2, d_) in leaves:
                if r.random() < paper[1]: q = s.sl(a_ + .1, b_ + .1, c_2 - .1, d_ - .1); m = s.mat[q]; s.mat[q] = np.where((m & 31) == wall, (m & ~np.uint32(31)) + paper[0], m)
        return leaves
    def save(s, d):
        import json, pathlib; d = pathlib.Path(d); a = np.concatenate([x.astype(np.float32).ravel() for x in (s.zf, s.zc, s.mat, s.wat, s.lamp, s.flag)]); a.tofile(d / 'plan.bin'); json.dump(dict(w=s.w, h=s.h, lamps=[L for L in s.lamps if L], chairs=s.chairs), open(d / 'plan.json', 'w'))
    def picture(s, path, line=None, k=1):
        from PIL import Image, ImageDraw; o = s.zf < s.zc; im = np.zeros((s.h, s.w, 3), np.float32) + .10; base = np.array([[.62, .5, .22], [.62, .5, .22], [.7, .66, .5], [.75, .68, .36], [.8, .8, .78], [.62, .6, .5], [.4, .4, .2], [.5, .3, .12], [.7, .5, .3], [.6, .6, .55], [.5, .5, .5], [0, 0, 0]]); im[o] = base[np.minimum(s.mat[o] & 31, 11)]; hh = np.where(o, np.clip(.6 + .12 * (s.zc - s.zf - 2.7), .45, 1.3), 1); im *= hh[..., None]; im[o & (s.zf > .1)] *= .7; w = s.wat > -50; im[w] = im[w] * .4 + np.array([.1, .3, .45]) * .6; im[s.lamp > 0] = [1, 1, .85]; im = Image.fromarray((np.clip(im, 0, 1) * 255).astype(np.uint8))
        if line is not None: ImageDraw.Draw(im).line([(float(x / C), float(y / C)) for x, y in line], fill=(255, 60, 40), width=3)
        im.save(path)
def closed(s, x, y, ax, w=1., t=.2):
    """a door that is shut: a leaf in the wall"""
    a = (x - t / 2, y - w / 2, x + t / 2, y + w / 2) if ax == 0 else (x - w / 2, y - t / 2, x + w / 2, y + t / 2); q = s.sl(*a); s.zf[q] = 9; s.zc[q] = -9; s.mat[q] = 32768 * WOOD; s.flag[q] = 3
def hang(s, a, b, c, d, z, mat):
    """a thing that hangs under the ceiling, down to z"""
    q = s.sl(a, b, c, d); o = s.isopen(q); m = (s.mat[q] & 1023) + 1024 * mat + 32768 * mat; s.zc[q] = np.where(o, z, s.zc[q]); s.mat[q] = np.where(o, m, s.mat[q])
def sofa_up(s, x, y, dr=0, top=2.7):
    x, y = round(x / C) * C, round(y / C) * C; s.chair(x, y, top, dr, True)
    for a, b, c, d, h in [(-.6, -.4, .6, .4, .40), (-.6, .2, .6, .4, .86), (-.6, -.4, -.4, .4, .60), (.4, -.4, .6, .4, .60)]:
        for _ in range(dr): a, b, c, d = -d, a, -b, c
        s.hang(x + min(a, c), y + min(b, d), x + max(a, c), y + max(b, d), top - h, CLOTH)
Plan.closed, Plan.hang, Plan.sofa_up = closed, hang, sofa_up

def spot(s, x, y, dr, z=0., h=2.7, wall=WALLA, floor=CARPET, ceil=BOARD, wat=None, up=False, r=2.4):
    """a free place in the rooms with the chair in it"""
    L = lambda v: round(v / .6) * .6
    s.room(L(x - r), L(y - r), L(x + r), L(y + r), z, h, wall, floor, ceil)
    if wat is not None: s.wat[s.sl(L(x - r), L(y - r), L(x + r), L(y + r))] = wat
    s.sofa_up(x, y, dr, z + h) if up else s.sofa(x, y, dr, z)
Plan.spot = spot
