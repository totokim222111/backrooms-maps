"""Two curtained corridors and two curtained rooms. Run by gamekit/convert.py."""
import math
from bl import *
PX, PY, H = 14., 1.8, 3.5                     # one period: corridor 7 m, room 7 m, the way out shifted sideways
def cloth(g):
    f = g.noise(g.vec(g.mul(g.x, 260), g.mul(g.y, 260), g.mul(g.z, 40)), 1., 2); big = g.noise(g.P, .8, 3)
    c = g.mix(g.ramp(big, .3, .7), rgb('9C0B0E'), rgb('BF1417')); c = g.mix(g.mul(g.ramp(g.z, .5, 0.), .55), c, rgb('4A0507'))
    return dict(col=c, rough=.78, sheen=.35, normal=g.bump(f, .15, .002))
def floor(g):
    w = g.pp(g.y, .45); v = g.fr(g.m('DIVIDE', g.add(g.x, g.mul(w, 1.0)), .875)); e = g.ramp(g.pp(g.sub(v, .0), .5), .245, .255)
    dirt = g.noise(g.P, 2.3, 4); c = g.mix(e, rgb('1B1411'), rgb('DCCFAE')); c = g.mix(g.mul(g.ramp(dirt, .5, .75), .3), c, rgb('5A4A38'))
    return dict(col=c, rough=g.add(.16, g.mul(dirt, .16)), spec=.5)
CL = pbr('cloth', cloth); FL = pbr('floor', floor); BLK = flat('black', '010101', .95); LEA = flat('leather', '14100F', .34); BR = flat('brass', 'A8803A', .28, 1.); WD = flat('wood', '2B160D', .3); SHA, SHE = glow('shade', (1., .80, .52), 5.)
rng = np.random.default_rng(4)
def folds(u, seed):
    g = np.random.default_rng(seed); w = u + .05 * np.sin(u * 2.1 + g.uniform(0, 6)) + .03 * np.sin(u * 5.3 + g.uniform(0, 6)); return .062 * np.sin(2 * np.pi * w / .235 + g.uniform(0, 6)) + .022 * np.sin(2 * np.pi * w / .094 + g.uniform(0, 6)) + .03 * np.sin(u * 1.7 + g.uniform(0, 6))
ZZ = np.r_[0, .05, np.linspace(.3, 2.4, 15), 2.9, H]
def curtain(a, b, seed):
    """cloth from a to b; its inside is on the left of a->b"""
    a, b = np.array(a, float), np.array(b, float); L = np.hypot(*(b - a)); n = int(L / .027) + 2; u = np.linspace(0, L, n); d = (b - a) / L; nrm = np.array([-d[1], d[0]]); f = folds(u, seed); co = np.zeros((len(ZZ), n, 3))
    for i, z in enumerate(ZZ):
        k = 1 + .25 * (1 - z / H); off = f * k + .02 * (1 - z / H); co[i, :, :2] = a + d * u[:, None] + nrm * off[:, None]; co[i, :, 2] = z + .012 * (i == 0)
    fc = [((i+1)*n+j, (i+1)*n+j+1, i*n+j+1, i*n+j) for i in range(len(ZZ)-1) for j in range(n-1)]; co2 = co.copy(); co2[..., :2] -= nrm * .004; o = mesh('curtain', co.reshape(-1, 3), fc, CL, True); abs(d[1]) > .5 and mesh('curtain', co2.reshape(-1, 3), [q[::-1] for q in fc], CL, True)
W = .95; GAP = .47; solid = []
for k in range(0, 2):
    ox, oy = k * PX, k * PY
    curtain((ox - .1, oy - W), (ox + 7.05, oy - W), 10 + (k % 2) * 20); curtain((ox + 7.05, oy + W), (ox - .1, oy + W), 11 + (k % 2) * 20)          # corridor right, left
    y0, y1 = oy - 3.0, oy + 4.4; x0, x1 = ox + 7, ox + 14
    curtain((x0, y0), (x1, y0), 12 + (k % 2) * 20); curtain((x1, y1), (x0, y1), 13 + (k % 2) * 20)
    curtain((x0, oy - GAP), (x0, y0), 14 + (k % 2) * 20); curtain((x0, y1), (x0, oy + GAP), 15 + (k % 2) * 20)
    ey = oy + PY; curtain((x1, y0), (x1, ey - GAP), 16 + (k % 2) * 20); curtain((x1, ey + GAP), (x1, y1), 17 + (k % 2) * 20)
    solid += [(ox, oy - W - .1, 0, ox + 7, oy - W, H), (ox, oy + W, 0, ox + 7, oy + W + .1, H), (x0 - .05, y0, 0, x0 + .05, oy - GAP, H), (x0 - .05, oy + GAP, 0, x0 + .05, y1, H), (x1 - .05, y0, 0, x1 + .05, ey - GAP, H), (x1 - .05, ey + GAP, 0, x1 + .05, y1, H)]
    # furniture: the armchair turns its back on you in one room and faces you in the other
    c = empty('chair', (ox + 10.3, oy - .75, 0), math.radians(20) if k % 2 == 0 else math.radians(176 + 22)); lo = [(-.36, -.40, .16, .40, .40, .42), (-.44, -.40, .16, -.26, .40, .92)]
    boxes('seat', [(-.28, -.30, .40, .42, .30, .50)] + lo[:1], LEA, .05, c); boxes('back', [(-.46, -.34, .30, -.24, .34, .96)], LEA, .07, c); boxes('arms', [(-.44, -.46, .14, .38, -.29, .64), (-.44, .29, .14, .38, .46, .64)], LEA, .06, c); boxes('feet', [(x, y, 0, x + .05, y + .05, .16) for x in (-.40, .30) for y in (-.42, .37)], WD, 0, c)
    lx, ly = ox + 12.2, oy - 1.9; lathe('lamp', [(0, 0), (.15, .0), (.15, .02), (.03, .05), (.013, .1), (.013, 1.5), (.02, 1.52), (.03, 1.56)], (lx, ly, 0), BR); s = lathe('shade', [(.04, 1.56), (.10, 1.58), (.21, 1.72), (.22, 1.735)], (lx, ly, 0), SHA); shade_only(s); point('bulb', (lx, ly, 1.82), 55, (1., .78, .50), .09)
    lathe('table', [(0, .0), (.16, .0), (.16, .02), (.025, .05), (.025, .50), (.24, .52), (.24, .55), (0, .55)], (ox + 10.35, oy - 1.65, 0), WD)
    area('roomtop', (ox + 10.5, oy + .7, H - .05), (2.6, 2.6), 105, (1., .86, .70), spread=math.radians(130)); area('halltop', (ox + 2.2, oy, H - .05), (.7, .7), 30, (1., .84, .66), spread=math.radians(110)); area('halltop', (ox + 5.4, oy, H - .05), (.7, .7), 24, (1., .84, .66), spread=math.radians(110))
FLR = [q for k in (0, 1) for q in ((k*PX + .2, k*PY - 1.25, k*PX + 6.8, k*PY + 1.25), (k*PX + 6.8, k*PY - 3.25, k*PX + 14.2, k*PY + 4.65))]; [boxes('floor', [(a, b, -.1, c, d, 0)], FL) for a, b, c, d in FLR]; [boxes('top', [(a, b, H, c, d, H + .1)], BLK) for a, b, c, d in FLR]
