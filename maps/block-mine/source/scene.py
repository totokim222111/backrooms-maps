"""A dug tunnel made of one metre blocks, with textures of 16 x 16 pixels drawn here. Run by gamekit/convert.py."""
import math
from bl import *
from mathutils import noise as mn, Vector
CX = 22; R = np.random.default_rng(64)                # the shaft turns left here
def torch_places():
    """(x, y, z); on the wooden frames, alternating sides"""
    a = [(x + .5 - .62, .18 if i % 2 else 2.82, 2.28) for i, x in enumerate((3, 8, 13, 18))]
    return a + [(CX + (.18 if i % 2 else 2.82), y + .5 - .62, 2.28) for i, y in enumerate((5, 10, 15, 20, 25, 30, 35))]
# ---- 16 px textures drawn here: every tile is noise and a few hand rules
def tone(base, spread, n=4, sm=0):
    q = R.integers(0, n, (16, 16)).astype(float)
    if sm: q = (q + 2 * np.roll(q, 1, 1)) / 3
    return np.clip(np.array(base, float)[None, None] + ((q / max(n - 1, 1) - .5) * spread)[..., None], 0, 255)
def stone(): return tone((124, 124, 124), 34, 4, 1)
def cobble():
    t = tone((118, 118, 118), 44, 4)
    for _ in range(9):
        y, x = R.integers(0, 16, 2); h, w = R.integers(3, 6, 2); s = R.uniform(-22, 26); ys, xs = np.arange(y, y + h) % 16, np.arange(x, x + w) % 16
        t[np.ix_(ys, xs)] = 124 + s + R.uniform(-7, 7, (h, w, 1)); t[ys[-1], xs] = 66; t[ys, xs[-1]] = 74
    return t
def ore(c):
    t = stone()
    for y, x in ((3, 3), (4, 10), (8, 6), (11, 12), (12, 3), (7, 13)): t[y, x:x + 3] = c; t[y + 1, x - 1:x + 1] = np.array(c) * .75
    return t
def planks():
    t = tone((160, 128, 78), 20, 4)
    for r in range(4): t[r * 4 + 3] = (102, 80, 48); t[r * 4:r * 4 + 3, (r * 7 + 3) % 16] = (112, 88, 52)
    return t
def bark(): t = tone((104, 82, 50), 18, 3); t[:, ::4] = (74, 58, 34); t[:, 6] = (84, 66, 40); return t
def top():      # a work bench seen from above
    t = planks(); t[[0, 15]] = (80, 54, 30); t[:, [0, 15]] = (80, 54, 30); t[[5, 10]] = (96, 70, 40); t[:, [5, 10]] = (96, 70, 40); return t
def side(): t = planks(); t[0:2] = (84, 58, 32); t[4:9, 3:5] = (120, 120, 124); t[9:13, 3] = (70, 46, 24); t[4:6, 9:13] = (120, 120, 124); t[6:12, 10] = (70, 46, 24); return t
def chest(): t = tone((150, 104, 44), 16, 4); t[[0, 15]] = (54, 38, 20); t[:, [0, 15]] = (54, 38, 20); t[6] = (54, 38, 20); t[5:9, 7:9] = (190, 190, 190); return t
TL = dict(stone=stone(), stone2=stone(), cobble=cobble(), dirt=tone((126, 90, 62), 52, 4), gravel=tone((128, 122, 120), 70, 5), coal=ore((38, 38, 38)), iron=ore((206, 168, 138)), gem=ore((92, 222, 216)), planks=planks(), bark=bark(), deep=tone((78, 78, 84), 30, 4, 1), top=top(), side=side(), chest=chest())
names = list(TL); nT = len(names); px = np.ones((16, 16 * nT, 4), np.float32)
for i, k in enumerate(names): px[::-1, i * 16:(i + 1) * 16, :3] = (TL[k] / 255) ** 2.2
img = bpy.data.images.new('atlas', 16 * nT, 16, float_buffer=True, is_data=True); img.pixels.foreach_set(px.reshape(-1)); img.update(); img.pack()
def block(g):
    c = g.image(img, g.uv(), 'Closest'); l = g.node('ShaderNodeRGBToBW'); g.set(l.inputs[0], c); n = g.noise(g.P, 70, 3); return dict(col=c, rough=.88, normal=g.bump(g.add(l.outputs[0], g.mul(n, .10)), .55, .035))
BM = pbr('block', block)
class Vox:
    def __init__(s): s.v, s.f, s.uv = [], [], []
    def quad(s, p, tile, rot=0, crop=(0, 0, 1, 1)):
        i = len(s.v); s.v += p; s.f.append((i, i + 1, i + 2, i + 3)); u = [(crop[0], crop[1]), (crop[2], crop[1]), (crop[2], crop[3]), (crop[0], crop[3])]; u = u[rot:] + u[:rot]; e = .02 / 16; j = names.index(tile)
        s.uv += [((j + min(max(a, e), 1 - e)) / nT, min(max(b, e), 1 - e)) for a, b in u]
    def box(s, x0, y0, z0, x1, y1, z1, tile, topt=None, front=None):
        w, d, h = min(x1 - x0, 1), min(y1 - y0, 1), min(z1 - z0, 1)
        s.quad([(x0,y0,z0),(x1,y0,z0),(x1,y0,z1),(x0,y0,z1)], front or tile, 0, (0,0,w,h)); s.quad([(x1,y1,z0),(x0,y1,z0),(x0,y1,z1),(x1,y1,z1)], tile, 0, (0,0,w,h)); s.quad([(x1,y0,z0),(x1,y1,z0),(x1,y1,z1),(x1,y0,z1)], tile, 0, (0,0,d,h)); s.quad([(x0,y1,z0),(x0,y0,z0),(x0,y0,z1),(x0,y1,z1)], tile, 0, (0,0,d,h))
        s.quad([(x0,y0,z1),(x1,y0,z1),(x1,y1,z1),(x0,y1,z1)], topt or tile, 0, (0,0,w,d)); s.quad([(x0,y1,z0),(x1,y1,z0),(x1,y0,z0),(x0,y0,z0)], tile, 0, (0,0,w,d))
    def done(s, name): o = mesh(name, s.v, s.f, BM); u = o.data.uv_layers.new(name='UVMap'); u.data.foreach_set('uv', np.array(s.uv, np.float32).reshape(-1)); return o
air = {(x, y, z) for x in range(-7, CX + 3) for y in range(3) for z in range(3)} | {(x, y, z) for y in range(60) for x in range(CX, CX + 3) for z in range(3)}
for _ in range(80):                    # the rough edges of a dug tunnel
    up = R.random() < .35
    if R.random() < .5: x = int(R.integers(-5, CX - 1)); c = (x, int(R.integers(0, 3)), 3) if up else (x, int(R.choice([-1, 3])), int(R.integers(0, 3)))
    else: y = int(R.integers(5, 50)); c = (int(R.integers(CX, CX + 3)), y, 3) if up else (int(R.choice([CX - 1, CX + 3])), y, int(R.integers(0, 3)))
    air.add(c)
air |= {(x, y, z) for x in range(10, 14) for y in range(3, 6) for z in range(3)}          # somebody's corner
air |= {(int(R.integers(6, 10)), -1 - int(R.integers(0, 4)), int(R.integers(0, 3))) for _ in range(26)} | {(x, y, z) for x in (7, 8) for y in range(-4, 0) for z in range(3)}          # a natural opening
def kind(c):
    x, y, z = c; q = mn.noise(Vector((x * .23, y * .23, z * .31))); r = np.random.default_rng((x + 100) * 73856093 ^ (y + 100) * 19349663 ^ (z + 100) * 83492791).random()
    if z < 0: return 'gravel' if q > .18 else 'cobble' if r < .30 else 'dirt' if q < -.35 else 'stone'
    if c in ((14, 4, 1), (14, 5, 0)): return 'gem'
    if r < .055: return 'coal' if r < .035 else 'iron'
    return 'dirt' if q > .42 else 'cobble' if q < -.40 and r < .7 else 'deep' if r > .985 else ('stone' if r < .5 else 'stone2')
V = Vox()
DIR = [((1,0,0), [(1,0,0),(1,0,1),(1,1,1),(1,1,0)]), ((-1,0,0), [(0,1,0),(0,1,1),(0,0,1),(0,0,0)]), ((0,1,0), [(1,1,0),(1,1,1),(0,1,1),(0,1,0)]), ((0,-1,0), [(0,0,0),(0,0,1),(1,0,1),(1,0,0)]), ((0,0,1), [(0,0,1),(0,1,1),(1,1,1),(1,0,1)]), ((0,0,-1), [(0,0,0),(1,0,0),(1,1,0),(0,1,0)])]
for c in sorted(air):
    for d, q in DIR:
        n = (c[0] + d[0], c[1] + d[1], c[2] + d[2])
        if n not in air: V.quad([(c[0] + a, c[1] + b, c[2] + e) for a, b, e in q], kind(n), int(R.integers(0, 4)))
p = 2 / 16
for x in (3, 8, 13, 18):
    for y in (.1, 2.65): V.box(x + .5 - p, y, 0, x + .5 + p, y + .25, 2.0, 'bark')
    for y in range(3): V.box(x, y + (.001 if y == 0 else 0), 2.0, x + 1, y + 1 - (.001 if y == 2 else 0), 2.999, 'planks')
for y in (5, 10, 15, 20, 25, 30, 35, 40):
    for x in (CX + .1, CX + 2.65): V.box(x, y + .5 - p, 0, x + .25, y + .5 + p, 2.0, 'bark')
    for x in range(3): V.box(CX + x + (.001 if x == 0 else 0), y, 2.0, CX + x + 1 - (.001 if x == 2 else 0), y + 1, 2.999, 'planks')
V.box(12.0, 4.9, 0, 13.0, 5.9, 1.0, 'side', 'top', 'side'); V.box(10.07, 5.0, 0, 10.93, 5.86, .88, 'chest', 'planks', 'chest'); V.done('world')
IR = flat('iron', '8C8A86', .4, .9); TI = flat('tie', '5A4226', .9); gone = {6, 7, 15, 16, 17}; cells = [x for x in range(-7, CX + 1) if x not in gone]
boxes('rails', [(x, 1.5 + s * .42 - .04, .05, x + 1.001, 1.5 + s * .42 + .04, .11) for s in (-1, 1) for x in cells], IR); boxes('ties', [(x + q, .85, .0, x + q + .14, 2.15, .055) for x in cells for q in (.12, .45, .78)], TI)
STK = flat('stick', '6A4E2A', .9); TC = []; q = .0625
for i, (x, y, z) in enumerate(torch_places()):
    al = i < 4; m, e = glow(f'ember{i}', (1., .72, .22), 26.); e0 = empty('torch', (x + (.02 if al else 0), y + (0 if al else .02), z - .30)); e0.rotation_euler = (0, -.38, 0) if al else (.38, 0, 0)
    boxes('stk', [(-q, -q, 0, q, q, .52)], STK, 0, e0); b = shade_only(boxes('ember', [(-q, -q, .52, q, q, .64)], m, 0, e0)); TC.append((b, point('fire', (0, 0, .80), 62, (1., .56, .24), .06, e0), e))
