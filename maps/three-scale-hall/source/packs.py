"""reads a packed piece of the film: web/pack/<X>/pack.json, vert.bin, index.bin, air.bin"""
import json, os, pathlib, numpy as np
TOOLS = pathlib.Path(__file__).resolve().parent; GAME = TOOLS.parent; MAP = GAME if TOOLS.name == 'source' else GAME / 'package/maps/three-scale-hall'; WORK = pathlib.Path(os.environ.get('HALL_WORK', GAME / 'work')); SHOOT = pathlib.Path(os.environ.get('HALL_FILM', TOOLS / 'film'))
MATERIALS = json.load(open(TOOLS / 'materials.json'))      # what every material is made of: picture, size of the picture in metres, colour, roughness, metal, relief
MATS = 'wallpaper carpet ceiling wood doorwood paint plaster lino brass iron gilt glass leather book cloth velvet paper map china black enamel concrete jarfill lamp bulbglass tube pages moss sand bark leaf ply'.split(); MID = {n: i for i, n in enumerate(MATS)}
class Pack:
    def __init__(s, X, src=SHOOT):
        d = pathlib.Path(src) / 'web/pack' / X; s.X = X; s.dir = pathlib.Path(src); s.J = json.load(open(d / 'pack.json')); n = s.n = s.J['nv']; m = np.memmap(d / 'vert.bin', np.uint8, 'r'); o = 0; g = lambda t, k, w: np.frombuffer(m, t, n * k, w * n).reshape(n, k)
        s.P, s.N2, s.U, s.C, s.M = g('<f4', 3, 0), g('<i2', 2, 12), g('<f4', 2, 16), g('u1', 4, 24), g('u1', 4, 28); s.L9 = np.frombuffer(m, '<u4', n, 32 * n); s.F = np.fromfile(d / 'index.bin', '<u4').reshape(-1, 3); s.air = d / 'air.bin'
    @property
    def N(s):
        q = s.N2 / 32767.; z = 1 - np.abs(q).sum(1); w = np.where(z[:, None] < 0, (1 - np.abs(q[:, ::-1])) * np.where(q >= 0, 1, -1), q); v = np.c_[w, z]; return (v / np.linalg.norm(v, axis=1, keepdims=True)).astype(np.float32)
    @property
    def L(s): x = s.L9; e = 2. ** ((x >> 27).astype(int) - 24); return (np.stack([x & 511, x >> 9 & 511, x >> 18 & 511], 1) * e[:, None]).astype(np.float32)
