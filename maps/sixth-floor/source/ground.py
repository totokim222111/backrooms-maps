"""The ground of all six floors.  Each chart (the ring 1-2-6-3, floor 4, floor 5) is painted with rectangles, the last one on top; every cell gets the height of its zone and walls down to lower neighbours."""
import numpy as np
from dim import *
from kitn import Part, unit, v
# zone: height, material, colour, material and colour of its edge
ZONE = dict(
    grass=(.10, 'grass', (1, 1, 1), 'concrete', (.80, .78, .72)), lawn=(.10, 'grass', (1.04, 1., .92), 'concrete', (.80, .78, .72)), walk=(.15, 'paving', (1, 1, 1), 'concrete', (.90, .88, .82)), plaza=(.15, 'paving', (1.06, 1.02, .94), 'concrete', (.90, .88, .82)),
    road=(0., 'asphalt', (1, 1, 1), 'concrete', (1, 1, 1)), lane=(.02, 'asphalt', (1.12, 1.10, 1.06), 'concrete', (1, 1, 1)), path=(.12, 'plain', (.60, .52, .40), 'concrete', (.8, .78, .72)), water=(WATER, 'water', (.5, .5, .5), 'concrete', (1, 1, 1)), sea=(WATER, 'water', (.5, .5, .5), 'concrete', (1, 1, 1)),
    quay=(.55, 'concrete', (.95, .93, .88), 'concrete', (.95, .93, .88)), deck=(.35, 'concrete', (.95, .93, .88), 'concrete', (.95, .93, .88)), hole=(None, '', (1, 1, 1), 'concrete', (1, 1, 1)), yard=(.06, 'concrete', (.95, .93, .9), 'concrete', (.9, .88, .84)), bed=(.22, 'leafbed', (1, 1, 1), 'concrete', (.8, .78, .72)))
NAMES = list(ZONE)
class Chart:
    """a in [a0, a1], b in [b0, b1]; at(a, b, h) gives world points, bend(a, b) tells where it is curved"""
    def __init__(s, a0, a1, b0, b1, at, base='grass', cut_a=(), cut_b=(), wrap=False): s.r, s.at, s.L, s.cut, s.wrap = (a0, a1, b0, b1), at, [], (list(cut_a), list(cut_b)), wrap; s.paint(a0, b0, a1, b1, base)
    def paint(s, a0, b0, a1, b1, z): s.L.append((min(a0, a1), min(b0, b1), max(a0, a1), max(b0, b1), NAMES.index(z)))
    def grid(s, step=9.):
        a0, a1, b0, b1 = s.r; A = sorted({round(min(max(x, a0), a1), 4) for q in s.L for x in (q[0], q[2])} | {round(x, 4) for x in s.cut[0]}); B = sorted({round(min(max(x, b0), b1), 4) for q in s.L for x in (q[1], q[3])} | {round(x, 4) for x in s.cut[1]})
        def fine(V): o = [V[0]]; [o.extend(np.linspace(p, q, int(np.ceil((q - p) / step)) + 1)[1:]) for p, q in zip(V, V[1:]) if q - p > 1e-4]; return np.array(o)
        A, B = fine(A), fine(B); ca, cb = (A[1:] + A[:-1]) / 2, (B[1:] + B[:-1]) / 2; G = np.zeros((len(ca), len(cb)), int)
        for x0, y0, x1, y1, z in s.L: G[np.ix_((ca > x0) & (ca < x1), (cb > y0) & (cb < y1))] = z
        return A, B, G
    def zone(s, a, b):
        z = NAMES[0]
        for q in s.L:
            if q[0] <= a <= q[2] and q[1] <= b <= q[3]: z = NAMES[q[4]]
        return z
    def build(s, skip=None):
        o = Part(); A, B, G = s.grid(); H_ = np.array([ZONE[n][0] if ZONE[n][0] is not None else -9. for n in NAMES])[G]; na, nb = G.shape
        def q(p, m, c, uv): o.quad([s.at(*x) for x in p], m, c, uv=uv)
        for i in range(na):
            for j in range(nb):
                z = ZONE[NAMES[G[i, j]]]; a0, a1, b0, b1, h = A[i], A[i + 1], B[j], B[j + 1], H_[i, j]
                if skip is not None and skip((a0 + a1) / 2, (b0 + b1) / 2): continue
                if z[0] is not None: q([(a0, b0, h), (a1, b0, h), (a1, b1, h), (a0, b1, h)], z[1], z[2], [(a0, b0), (a1, b0), (a1, b1), (a0, b1)])
                for di, dj, e in ((1, 0, ((a1, b0), (a1, b1))), (-1, 0, ((a0, b1), (a0, b0))), (0, 1, ((a1, b1), (a0, b1))), (0, -1, ((a0, b0), (a1, b0)))):
                    k, l = i + di, j + dj
                    if s.wrap: k %= na
                    if not (0 <= k < na and 0 <= l < nb) or z[0] is None: continue
                    g = H_[k, l]
                    if g < h - 1e-4:
                        g = max(g, -6.) - (1.3 if NAMES[G[k, l]] in ('water', 'sea') else 0.); p, r = e; t = [p[1], r[1]] if di else [p[0], r[0]]; o.quad([s.at(p[0], p[1], g), s.at(r[0], r[1], g), s.at(r[0], r[1], h), s.at(p[0], p[1], h)], z[3], z[4], uv=[(t[0], g), (t[1], g), (t[1], h), (t[0], h)])
        return o
def ring_at(a, b, h):
    if abs(b) <= F: return ring_xyz(a, b, h)[0]
    k, u, _ = ring(a + 2e-4); return ground(k, np.clip(u, -F, F), b, h)[:3, 3]              # a hair further on: the grid is rounded to a tenth of a millimetre and must not fall back over the corner
def arcs(at0, at1, n=14): return [at0 + (at1 - at0) * i / n for i in range(n + 1)]
def charts():
    """the streets. returns {name: Chart}"""
    ends = [SIDE * k - F + 2 * F for k in range(4)]; ca = sum((arcs(e, e + ARC) for e in ends), []); cb = arcs(F, F + ARC) + [-x for x in arcs(F, F + ARC)]
    C = Chart(-F, RING - F, -F - ARC, F + ARC, ring_at, 'grass', ca, cb, wrap=True); P = C.paint; far = F + ARC
    # floor 6 is under water, up to its round edges
    P(S6 - 4, -far, S6 + 2 * F + 4, far, 'grass'); P(S6, -F - 6, S6 + 2 * F, F + 6, 'sea')
    # streets, floor 1: west street, middle street, avenue with its canal; floor 2; floor 3
    def street(a, b0, b1, w=7., walk=3.): P(a - w / 2 - walk, b0, a + w / 2 + walk, b1, 'walk'); P(a - w / 2, b0, a + w / 2, b1, 'road')
    def cross(b, a0, a1, w=6., walk=2.6): P(a0, b - w / 2 - walk, a1, b + w / 2 + walk, 'walk'); P(a0, b - w / 2, a1, b + w / 2, 'road')
    s2, s3 = S2, S3
    for b in (-66., 62.): cross(b, -F - ARC + 6, F + 4); cross(b, s2 - 4, s2 + 2 * F + 4)
    for b in (-58., 50.): cross(b, s3 - 2, s3 + 2 * F + 2, 5., 1.6)
    for a in (-62., 8.): street(a, -F - 8, F + 10)
    for a in (s2 + 62., s2 + 138., s2 + 196.): street(a, -F - 8, F + 10)
    for a in (s3 + 40., s3 + 108., s3 + 176.): street(a, -F - 4, F + 4, 5., 1.6)
    x0, x1 = AVENUE['road']; c0, c1 = AVENUE['canal']; P(c0 - 5, -3.5, x1 + 4, far, 'walk'); P(x0, -3.5, x1, far, 'road'); P(c0, 0, c1, far, 'water')
    street(87.5, -F - 8, -44., 7.)
    # the ring: promenade, road, canal, quay, all the way round
    P(-F, -16, RING - F, -.6, 'walk'); P(-F, -12.5, RING - F, -3.5, 'road'); P(-F, -.6, RING - F, 0., 'quay')
    for a0, a1 in ((-F, S6 - 2), (S6 + 2 * F + 2, RING - F)): P(a0, 0, a1, 12, 'water'); P(a0, 12, a1, 12.6, 'quay'); P(a0, 12.6, a1, 15.5, 'walk')
    P(S6, -16.6, S6 + 2 * F, -16, 'quay'); P(x0, -.6, x1, 15.5, 'road'); P(x0 - 4, -.6, x0, 15.5, 'walk'); P(x1, -.6, x1 + 4, 15.5, 'walk')
    for a in (-62., 8., s2 + 62., s2 + 138., s2 + 196., s3 + 40., s3 + 108., s3 + 176.): P(a - 6.5, -.6, a + 6.5, 15.5, 'walk'); P(a - 3.5, -3.5, a + 3.5, 15.5, 'road'); P(a - 3.5, -16.5, a + 3.5, -12.5, 'road')
    P(x0 - 3., -16.5, x1 + 3., -12.5, 'road') if False else None
    P(16, -24, 100, -16, 'plaza'); P(28, -42, 66, -16, 'plaza'); P(s2 - 8, -62, s2 + 52, -16, 'plaza'); P(LIFT['x'] - 16, -42, LIFT['x'] + 11, -16, 'plaza'); P(15., -42, 28, -16, 'plaza'); P(LIFT['x'] - 6, -29., LIFT['x'] + 6, -17., 'deck')                                   # square of the tower, of the hall
    P(HOUSE['x0'] - .6, HOUSE['y0'] - .6, HOUSE['x1'] + .6, HOUSE['y1'], 'yard')
    P(HALL['s0'] - .04, HALL['y0'] - .04, HALL['s0'] + 30.04, HALL['y0'] + 30.04, 'hole')
    # floor 4: what is left around the window.  its chart is (x, z)
    f4 = Chart(-F, F, -F, F, lambda a, b, h: ground(4, a, b, h)[:3, 3], 'grass'); Q = f4.paint; w = WIN
    Q(-F, w['z1'] + 4, F, w['z1'] + 12, 'walk'); Q(-F, w['z1'] + 5.5, F, w['z1'] + 10.5, 'road'); Q(-F, 76, F, 86, 'walk'); Q(-F, 78, F, 84, 'road')
    for a in (-70., 4., 70.): Q(a - 5, w['z1'] + 4, a + 5, F, 'walk'); Q(a - 2.8, w['z1'] + 5.5, a + 2.8, F, 'road')
    Q(w['x0'] - 5, w['z0'] - 5, w['x1'] + 5, w['z1'] + 5, 'plaza'); Q(w['x0'], w['z0'], w['x1'], w['z1'], 'hole')
    # floor 5, the sunlit estate: (x, -z)
    f5 = Chart(-F, F, -F, F, lambda a, b, h: ground(5, a, b, h)[:3, 3], 'lawn'); Q = f5.paint
    def walkway(a0, b0, a1, b1, w=2.4): Q(min(a0, a1) - (w / 2 if a0 == a1 else 0), min(b0, b1) - (w / 2 if b0 == b1 else 0), max(a0, a1) + (w / 2 if a0 == a1 else 0), max(b0, b1) + (w / 2 if b0 == b1 else 0), 'path')
    for a in (-84., -8., 72.): walkway(a, -F, a, F)
    for b in (-78., -22., 30., 84.): walkway(-F, b, F, b)
    for a in (-46., 34.): Q(a - 6., -F, a + 6., F, 'walk'); Q(a - 3.2, -F, a + 3.2, F, 'road')
    for b in (-50., 56.): Q(-F, b - 5.4, F, b + 5.4, 'walk'); Q(-F, b - 3., F, b + 3., 'road')
    Q(-38, -20, 26, 26, 'plaza'); Q(-20, -10, 8, 12, 'water'); Q(-21, -11, 9, -10, 'quay'); Q(-21, 12, 9, 13, 'quay'); Q(-21, -11, -20, 13, 'quay'); Q(8, -11, 9, 13, 'quay')
    return dict(ring=C, f4=f4, f5=f5)
def corners(n=10):
    """the eight corners of the cube: an eighth of a ball each"""
    o = Part()
    for sx in (-1, 1):
        for sy in (-1, 1):
            for sz in (-1, 1):
                c = np.array([sx, sy, sz]) * F; S = np.diag([sx, sy, sz]).astype(float); fl = sx * sy * sz > 0
                def at(i, j): a = np.pi / 2 * i / n; e = np.pi / 2 * j / n; return c + S @ (R * np.array([np.cos(a) * np.cos(e), np.sin(a) * np.cos(e), np.sin(e)]))
                for i in range(n):
                    for j in range(n): p = [at(i, j), at(i + 1, j), at(i + 1, j + 1), at(i, j + 1)]; o.quad(p[::-1] if fl else p, 'grass', uv=[(i * 3.1, j * 3.1), (i * 3.1 + 3.1, j * 3.1), (i * 3.1 + 3.1, j * 3.1 + 3.1), (i * 3.1, j * 3.1 + 3.1)])
    return o
def build():
    """{name: Part} in world coordinates"""
    C = charts(); out = {}
    def corner(a, b):
        k, u, _ = ring(a); return abs(b) > F and abs(u) > F - 1e-6
    ends = [SIDE * k + F for k in range(4)]; inarc = lambda a, b: abs(b) > F and any(e < a < e + ARC for e in ends); out['ring'] = C['ring'].build(inarc); out['f4'] = C['f4'].build(); out['f5'] = C['f5'].build(); out['corner'] = corners(); return out, C
if __name__ == '__main__':
    import time
    t = time.time(); P, C = build()
    for k, p in P.items():
        a = p.arrays(); q = np.concatenate([x[0] for x in a.values()]); print(k, {m: len(x[0]) // 3 for m, x in a.items()}, q.min(0).round(1), q.max(0).round(1))
        c = np.concatenate([(x[0].reshape(-1, 3, 3).mean(1) * x[1].reshape(-1, 3, 3).mean(1)).sum(1) for m, x in a.items() if m in ('grass', 'asphalt', 'paving', 'water')]); print('   facing the middle:', (c < 0).mean().round(4))
    print(round(time.time() - t, 1), 's')
