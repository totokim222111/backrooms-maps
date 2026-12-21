"""things that slide, hang, float and stand about"""
from kit import *; from dim import *; g = np.random.default_rng(21)
def lounger():
    """a white deck bed. x along it (head at +x), origin on the floor under its middle"""
    o = []; L, W = 1.92, .62; hip = .28
    for s in (-1, 1): o.append(tube(bend([(-L / 2, s * W / 2, .30), (hip, s * W / 2, .30)], 3, .05), .022, 'plastic', 8)); o.append(tube([(hip, s * W / 2, .30), (L / 2 - .10, s * W / 2, .78)], .022, 'plastic', 8)); o.append(tube(bend([(-L / 2 + .18, s * (W / 2 - .0), .30), (-L / 2 + .10, s * (W / 2 + .03), .012), (-L / 2 + .55, s * (W / 2 + .03), .012), (-L / 2 + .48, s * W / 2, .30)], 5, .1), .018, 'plastic', 7)); o.append(tube(bend([(hip - .1, s * W / 2, .30), (hip - .16, s * (W / 2 + .03), .012), (hip + .30, s * (W / 2 + .03), .012), (hip + .24, s * W / 2, .42)], 5, .1), .018, 'plastic', 7))
    for x in np.linspace(-L / 2 + .03, hip - .02, 17): o.append(rbox((x - .026, -W / 2 + .015, .298), (x + .026, W / 2 - .015, .318), 'plastic', .008, .2, 2))
    a = np.arctan2(.48, L / 2 - .10 - hip); d = np.hypot(.48, L / 2 - .10 - hip)
    for t in np.linspace(.05, d - .02, 11): o.append(turn(rbox((-.026, -W / 2 + .015, -.002), (.026, W / 2 - .015, .018), 'plastic', .008, .2, 2), (hip + t * np.cos(a), 0, .30 + t * np.sin(a)), ry=-a))
    return join(o)
def table(): return join([lathe([(.200, 0), (.200, .008), (.192, .013), (.05, .024), (.026, .036), (.019, .060), (.0165, .12), (.0165, .40), (.022, .44), (.05, .462), (.12, .470), (.236, .474)], 'brass', 72, crease=40), lathe([(.236, .474), (.2465, .4755), (.2485, .478), (.2485, .4965), (.2465, .4995), (.2415, .5), (.2405, .4988)], 'brass', 96, crease=40), lathe([(.2407, .4985), (.2400, .4999), (.12, .5), (.0004, .5)], 'porcelain', 96, crease=30)])
def coupe():
    """a champagne glass, 16 cm. the wine is a plane of its own"""
    return lathe([(.033, .0), (.033, .002), (.006, .006), (.0035, .02), (.0035, .092), (.012, .100), (.034, .116), (.043, .136), (.045, .152), (.0445, .153), (.0415, .137), (.032, .1185), (.010, .1035), (.002, .1025)], 'crystal', 40, crease=60)
def wine(): return lathe([(.075, .0), (.05, .0), (.03, .0), (.002, .0)], 'emit', 64)                 # the level; the glass cuts it to shape
def winebody(): return lathe([(.002, .1027), (.0097, .1038), (.021, .1112), (.0313, .1189), (.0374, .128), (.0407, .137), (.0436, .1525)], 'emit', 48, crease=60)
def piano():
    """a white grand, lid up. x along the keys, tail towards +y, 1.02 high"""
    o = []; t = np.linspace(0, 1, 60); B = [(-.75, 0), (-.75, 1.55)]; c = np.array([(-.75, 1.55), (-.70, 1.95), (-.40, 2.12), (-.12, 1.95), (.10, 1.55), (.30, 1.15), (.62, .92), (.75, .62), (.75, 0)]); from scipy.interpolate import splprep, splev; k, _ = splprep(c.T, s=0, k=3); cu = np.array(splev(np.linspace(0, 1, 70), k)).T; pl = np.vstack([[(-.75, 0)], np.linspace((-.75, .02), (-.75, 1.53), 14), cu]); cen = np.array([-.1, .7])
    def wall(z0, z1, off=0., m='plastic', out=1): d = unit(pl - cen); q = pl + d * off; f = surf(np.stack([np.c_[q, np.full(len(q), z)] for z in np.linspace(z0, z1, 5)], 0), m); s = (f['N'][:, :2] * (f['P'][:, :2] - cen)).sum(1).mean() * out; return f if s > 0 else {**f, 'N': -f['N'], 'F': f['F'][:, ::-1]}
    def sheet(z, m='plastic', upw=1, off=0., n=9): d = unit(pl - cen); q = pl + d * off; f = surf(np.stack([np.c_[cen + (q - cen) * k, np.full(len(q), z)] for k in np.linspace(.0, 1, n)], 0), m); return f if f['N'][:, 2].mean() * upw > 0 else {**f, 'N': -f['N'], 'F': f['F'][:, ::-1]}
    o += [wall(.66, 1.0, .0), wall(.70, 1.0, -.03, out=-1), sheet(.66, upw=-1), sheet(.78, 'brass'), wall(.99, 1.01, .0), rbox((-.75, -.30, .60), (.75, .02, .70), 'plastic', .015, .3, 2), rbox((-.75, -.30, .70), (-.62, .02, .80), 'plastic', .02, .3, 2), rbox((.62, -.30, .70), (.75, .02, .80), 'plastic', .02, .3, 2), rbox((-.62, -.02, .70), (.62, .02, .92), 'plastic', .01, .3, 1)]
    lid = join(sheet(.0, off=.012), sheet(-.02, off=.012, upw=-1), wall(-.02, .0, .012)); lid['P'][:, 0] += .75; o.append(turn(lid, (-.75, 0, 1.02), ry=-.62)); o.append(tube([(.52, .62, 1.0), (.30, .66, 1.72)], .012, 'brass', 6))
    n = 52; w = 1.22 / n; o += [rbox((-.61 + i * w + .0006, -.17, .695), (-.61 + (i + 1) * w - .0006, -.02, .718), 'ivory', .002, .3, 1) for i in range(n)]; o += [rbox((-.61 + (i + 1) * w - .006, -.115, .715), (-.61 + (i + 1) * w + .006, -.02, .728), 'black', .002, .3, 1) for i in range(n - 1) if (i % 7) not in (1, 4)]
    leg = lathe([(.05, .07), (.045, .12), (.05, .5), (.075, .60), (.075, .66)], 'plastic', 20, crease=50); wh = turn(lathe([(.035, -.012), (.035, .012), (.004, .013)], 'brass', 16, crease=40), (0, 0, .035), rx=np.pi / 2)
    for p in ((-.62, .06, 0), (.62, .06, 0), (-.38, 1.72, 0)): o += [turn(leg, p), turn(wh, p)]
    o += [tube([(-.05, .05, .66), (-.05, .05, .12)], .014, 'brass', 7), tube([(.05, .05, .66), (.05, .05, .12)], .014, 'brass', 7), rbox((-.12, -.06, .08), (.12, .08, .13), 'plastic', .01, .3, 1)]; o += [tube([(x, .06, .80), (x * .55 - .12, 1.1 + .8 * (.5 - abs(x + .1)), .80)], .0016, 'steel', 4, caps=False) for x in np.linspace(-.6, .6, 60)]; return join(o)
def buoy():
    a = np.linspace(0, 2 * np.pi, 49); o = [tube(np.stack([.30 * np.cos(a), np.zeros(49), .30 * np.sin(a)], 1), .068, 'plastic', 14, caps=False)]; m = o[0]; f = np.arctan2(m['P'][:, 2], m['P'][:, 0]); r = abs((f / (np.pi / 2) + .5) % 1 - .5) < .17; m['C'] = np.where(r[:, None], np.array([190, 34, 24, 0], np.uint8), m['C']); o.append(tube(np.stack([(.385 + .03 * np.cos(4 * a)) * np.cos(a), np.zeros(49), (.385 + .03 * np.cos(4 * a)) * np.sin(a)], 1), .009, 'cloth', 6, caps=False)); return join(o)
def palm(seed=0):
    q = np.random.default_rng(seed); o = [lathe([(.004, .02), (.26, .02), (.28, 0), (.36, .30), (.38, .52), (.41, .56), (.40, .60), (.36, .60), (.34, .50), (.004, .49)], 'brass', 40, crease=30), lathe([(.35, .50), (.004, .53)], 'black', 24)]
    for i in range(4): a = q.uniform(0, 6.28); r = q.uniform(.03, .1); b = vec(r * np.cos(a), r * np.sin(a), .5); h = q.uniform(.6, 1.3); t = np.linspace(0, 1, 8)[:, None]; st = b + vec(np.cos(a) * .15, np.sin(a) * .15, h) * t; o.append(tube(st, np.linspace(.03, .02, 8), 'wood', 7)); top = st[-1]
    top = vec(0, 0, 1.35); n = 15
    for k in range(n):
        a = k * 2.4 + q.normal(0, .15); L = q.uniform(1.0, 1.5); e = q.uniform(.4, 1.15); t = np.linspace(0, 1, 24); r = L * t; z = L * (np.sin(e) * t - (.55 + .3 * q.random()) * t ** 2.1); p = np.stack([np.cos(a) * r * np.cos(e * .6), np.sin(a) * r * np.cos(e * .6), top[2] - .35 * (k % 4) * .5 + z], 1); o.append(tube(p, np.linspace(.010, .003, 24), 'leaf', 5, caps=False)); T = unit(np.gradient(p, axis=0)); S = unit(np.cross(T, [0, 0, 1.])); U_ = np.cross(S, T)
        for s in (-1, 1):
            for j in range(3, 24): l = .34 * np.sin(np.pi * (.12 + .86 * j / 24)) ** .7; d = unit(S[j] * s + T[j] * .75 - U_[j] * .35); w = np.cross(d, U_[j]); q1 = p[j] + d * l * np.linspace(0, 1, 4)[:, None] - np.array([0, 0, .10]) * (np.linspace(0, 1, 4)[:, None] ** 2) * l * 2; wd = .013 * np.array([1, 1.15, .8, .05])[:, None]; o.append(surf(np.stack([q1 - w * wd, q1 + w * wd], 1), 'leaf'))
    return join(o)
def chandelier():
    """hangs from (0, 0, 0). brass, 3 tiers, about nine hundred drops of glass; the light sits 9 to 12 m under the roof"""
    R0 = -ROD; b = [tube([(0, 0, 0), (0, 0, R0 + .6)], .028, 'brass', 8, caps=False), lathe([(.30, -.02), (.30, -.10), (.10, -.24), (.03, -.3)][::-1], 'brass', 28, crease=40)]; cr = []; em = []; T = [(.55, .35, 16), (1.05, -.35, 26), (1.75, -1.15, 40), (1.05, -1.85, 24), (.45, -2.35, 12)]
    b.append(lathe([(.03, .7), (.10, .62), (.06, .5), (.13, .3), (.07, .0), (.16, -.4), (.09, -.8), (.20, -1.2), (.10, -1.7), (.14, -2.1), (.05, -2.45), (.10, -2.6), (.004, -2.75)][::-1], 'brass', 28, crease=60)); a = np.linspace(0, 2 * np.pi, 97)
    drop = np.array([[0, 0, .5], [1, 0, .12], [0, 1, .12], [-1, 0, .12], [0, -1, .12], [0, 0, -.5]]); df = np.array([[0, 1, 2], [0, 2, 3], [0, 3, 4], [0, 4, 1], [5, 2, 1], [5, 3, 2], [5, 4, 3], [5, 1, 4]]); P = drop[df].reshape(-1, 3); n = np.cross(P[1::3] - P[0::3], P[2::3] - P[0::3]); n = np.repeat(unit(n), 3, 0)
    def crystals_(pos, r, h): k = len(pos); an = g.uniform(0, 1.57, k); c, s = np.cos(an), np.sin(an); q = P[None] * np.stack([r, r, h], 1)[:, None]; x = q[..., 0] * c[:, None] - q[..., 1] * s[:, None]; y = q[..., 0] * s[:, None] + q[..., 1] * c[:, None]; m = n[None] / np.stack([r, r, h], 1)[:, None]; mx = m[..., 0] * c[:, None] - m[..., 1] * s[:, None]; my = m[..., 0] * s[:, None] + m[..., 1] * c[:, None]; return make((np.stack([x, y, q[..., 2]], -1) + pos[:, None]).reshape(-1, 3), np.stack([mx, my, m[..., 2]], -1).reshape(-1, 3), np.arange(24 * k).reshape(-1, 3), 'crystal', np.zeros((24 * k, 2)))
    for i, (r, z, nb_) in enumerate(T):
        b.append(tube(np.stack([r * np.cos(a), r * np.sin(a), np.full(97, z)], 1), .022, 'brass', 7, caps=False)); b.append(lathe([(r - .05, z - .02), (r + .03, z - .02), (r + .03, z + .02), (r - .05, z + .02), (r - .05, z - .02)], 'brass', 72, crease=30))
        for k in range(8): f = k * np.pi / 4; b.append(tube(bend([(0.08 * np.cos(f), .08 * np.sin(f), z + .28), (r * .55 * np.cos(f), r * .55 * np.sin(f), z + .22), (r * np.cos(f), r * np.sin(f), z)], 6), .012, 'brass', 5, caps=False))
        f = np.arange(nb_) * 2 * np.pi / nb_; c0 = np.stack([r * np.cos(f), r * np.sin(f), np.full(nb_, z)], 1); b.append(many(lathe([(.022, .02), (.030, .04), (.014, .06), (.013, .14)], 'ivory', 8), c0)); em.append(many(turn(lathe([(.012, 0), (.024, .035), (.017, .07), (.002, .10)], 'emit', 8), (0, 0, .14)), c0))
        m = nb_ * 5; f = np.arange(m) * 2 * np.pi / m
        for lay, (rr, L) in enumerate(((r + .03, .30), (r - .02, .20))): cr.append(crystals_(np.stack([rr * np.cos(f + lay * .05), rr * np.sin(f + lay * .05), np.full(m, z - .06 - L / 2)], 1), np.full(m, .017), np.full(m, L)))
        if i:                                                                                # strings of beads from tier to tier
            r1, z1, _ = T[i - 1]; m = 22 if r > .5 else 12
            for f in np.arange(m) * 2 * np.pi / m: t = np.linspace(.04, .96, 13); rr = r1 + (r - r1) * t; zz = z1 + (z - z1) * t - .16 * np.sin(np.pi * t); cr.append(crystals_(np.stack([rr * np.cos(f), rr * np.sin(f), zz], 1), np.full(13, .013), np.full(13, .034)))
    CS = 1.6; M = lambda L: turn(join(L), (0, 0, R0), s=CS) if L is not b else join([b[0], b[1]] + [turn(q, (0, 0, R0), s=CS) for q in b[2:]]); return M(b), M(cr), lamp(M(em), (1., .80, .50), 1.)
def ladder():
    """a chrome pool ladder at x = 0, hanging into the pool towards +x"""
    o = []
    for s in (-1, 1): o.append(tube(bend([(-.55, s * .28, DECK), (-.55, s * .28, 1.02), (-.02, s * .28, 1.10), (.16, s * .28, .9), (.16, s * .28, -1.35)], 9, .28), .024, 'chrome', 12)); o.append(turn(lathe([(.05, 0), (.05, .012), (.026, .03)], 'chrome', 16), (-.55, s * .28, DECK)))
    for z in (-.25, -.55, -.85, -1.15): o.append(rbox((.10, -.28, z - .012), (.20, .28, z + .012), 'chrome', .008, .2, 2))
    return join(o)
def board():
    """the diving board at the deep end"""
    y = POOL['y1']; o = [rbox((-.25, y - 1.9, 1.17), (.25, y + 2.6, 1.225), 'plastic', .02, .3, 2, (.80, .92, .92, 0)), rbox((-.32, y + 1.2, DECK), (.32, y + 1.5, 1.17), 'plastic', .04, .3, 2), rbox((-.32, y + 2.3, DECK), (.32, y + 2.6, 1.17), 'plastic', .04, .3, 2)]
    for s in (-1, 1): o.append(tube(bend([(s * .36, y + 3.1, DECK), (s * .36, y + 2.7, 2.1), (s * .36, y + 1.0, 2.1), (s * .36, y + .8, 1.2)], 7, .2), .022, 'chrome', 10))
    return join(o)

def person(who, tall):
    """a figure in evening dress with no face (figure.py). stands on z = 0, looks to -y"""
    d = np.load(f'data/fig_{who}.npz'); c, s = d['c'], d['skin']; C = np.clip(c / np.where(s, .60, .80)[:, None], .010, 1)
    return dict(P=d['P'], N=d['N'], U=np.stack([d['P'][:, 0] + d['P'][:, 1], d['P'][:, 2]], 1).astype(np.float32), F=d['F'], M=np.where(s, MID['ivory'], MID['cloth']).astype(np.uint8), C=np.hstack([np.round(C * 255), np.zeros((len(C), 1))]).astype(np.uint8)), True