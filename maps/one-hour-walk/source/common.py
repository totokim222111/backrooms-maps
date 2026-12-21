"""What every step shares: the plan, the twelve places, the numbers of the materials.
Plan axes: x to the right, y across, z up, one cell is 0.2 m. glTF axes: x, z, -y."""
import json, os, pathlib, numpy as np
HERE = pathlib.Path(__file__).resolve().parent
SRC = pathlib.Path(os.environ.get('WALK_SRC', HERE))            # the folder with data/ and tex/
WORK = pathlib.Path(os.environ.get('WALK_WORK', HERE / 'work'))        # what the steps hand to each other
OUT = pathlib.Path(os.environ.get('WALK_OUT', HERE / 'out'))           # the finished map
C, Z = .2, 550                                                         # size of a cell in metres, cells along one place
RING = [(0, 0), (1, 0), (2, 0), (3, 0), (3, 1), (3, 2), (2, 2), (2, 1), (1, 1), (1, 2), (0, 2), (0, 1)]   # where the places lie, in the order of the walk
NAMES = ['The first chair', 'Corridors', 'The hall that sinks', 'Failing lamps', 'Wet floor', 'Low ceiling, then none at all', 'One lamp at a time', 'Office hours', 'Going down', 'Upside down', 'The flooded hall', 'The way back']
PAPER_A, CARPET, BOARD, PAPER_B, WHITE, VINYL, CLOTH, WOOD, BOX, STEEL, CONC, BLACK = range(12)
DIRS = [(1, 0), (-1, 0), (0, 1), (0, -1)]                              # the side of a cell that a wall stands on: +x, -x, +y, -y. The wall looks the other way
ATLAS = 2048                                                           # the light sheet of one place, counted in texels of 0.1 m
CORE = (27, 522)                                                       # the rooms of a place lie between these cells; outside of them only the passages to the next place
class Plan:
    def __init__(s):
        m = json.load(open(SRC / 'data/plan.json')); s.w, s.h = m['w'], m['h']; a = np.fromfile(SRC / 'data/plan.bin', np.float32).reshape(6, s.h, s.w); s.zf, s.zc = a[0].copy(), a[1].copy(); s.mat = a[2].astype(np.int64); s.wat = a[3].copy(); s.lamp = a[4].astype(np.int32); s.flag = a[5].astype(np.int8); s.lamps = {L['id']: L for L in m['lamps']}; s.chairs = m['chairs']
        ys, xs = np.nonzero(s.lamp > 0); ids = s.lamp[ys, xs]; o = np.argsort(ids, kind='stable'); ys, xs, ids = ys[o], xs[o], ids[o]; cut = np.flatnonzero(np.r_[True, ids[1:] != ids[:-1], True])      # a lamp is as large as the cells it takes from the ceiling
        for a, b in zip(cut[:-1], cut[1:]):
            L = s.lamps.get(int(ids[a])); x0, x1, y0, y1 = xs[a:b].min() * C, (xs[a:b].max() + 1) * C, ys[a:b].min() * C, (ys[a:b].max() + 1) * C
            if L and max(abs(L['x'] - L['hx'] - x0), abs(L['x'] + L['hx'] - x1), abs(L['y'] - L['hy'] - y0), abs(L['y'] + L['hy'] - y1)) > .01: k = 4 * L['hx'] * L['hy'] / ((x1 - x0) * (y1 - y0)); L.update(x=(x0 + x1) / 2, y=(y0 + y1) / 2, hx=(x1 - x0) / 2, hy=(y1 - y0) / 2, c=[v * k for v in L['c']])
        shut = s.zf >= s.zc; s.zf[shut] = 9; s.zc[shut] = -9
        s.vf, s.vc, s.vm = s.zf.copy(), s.zc.copy(), s.mat.copy()      # the same without the rough blocks that stand for the armchairs
        for c in s.chairs: a, b, d, e = c['r']; q = np.s_[b:e, a:d]; s.vf[q], s.vc[q], s.vm[q] = c['f'], c['c'], c['m']
def origin(n): i, j = RING[n - 1]; return i * Z, j * Z                 # first cell of place n
yup = lambda P: np.stack([P[..., 0], P[..., 2], -P[..., 1]], -1)
def hash3(x, y, k):
    """the same little random number the film's shader used, so that the same ceiling tiles are missing"""
    f = lambda v: np.float32(v - np.floor(v)); p = [f(np.float32(x) * np.float32(.1031)), f(np.float32(y) * np.float32(.1030)), f(np.full_like(np.float32(x), k) * np.float32(.0973))]; d = p[0] * (p[1] + np.float32(33.33)) + p[1] * (p[0] + np.float32(33.33)) + p[2] * (p[2] + np.float32(33.33)); p = [v + d for v in p]; return f((p[0] + p[1]) * p[2])
