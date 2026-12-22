"""light.py: reads and writes film/pack: the shapes of one zone with the baked light in every corner.
A file is gzip over byte planes. Per corner: place, surface, normal, uv, tint, then twice (warm light, sky light) a colour and how much of it comes from three directions."""
import gzip, json, pathlib, numpy as np
MAP = pathlib.Path(__file__).resolve().parent.parent; PACK = MAP / 'film/pack'
def rgb9e5(c):
    c = np.clip(np.asarray(c, np.float64), 0, 65408); m = c.max(1); e = np.maximum(-16, np.floor(np.log2(np.maximum(m, 1e-12)))) + 16; d = 2. ** (e - 24); up = np.floor(m / d + .5) >= 512; e = e + up; d = np.where(up, d * 2, d)[:, None]
    q = np.floor(c / d + .5).astype(np.uint32); return q[:, 0] | q[:, 1] << 9 | q[:, 2] << 18 | e.astype(np.uint32) << 27
def un9e5(v): e = (v >> 27).astype(np.float64); return np.stack([v & 511, v >> 9 & 511, v >> 18 & 511], -1) * (2. ** (e - 24))[:, None]
def planes(a, delta=True):
    """columns first, difference to the corner before, low and high bytes apart: gzip likes that"""
    a = np.atleast_2d(a.T).astype(a.dtype); d = np.diff(a, axis=1, prepend=np.zeros((len(a), 1), a.dtype)) if delta else a; d = d.astype(a.dtype)
    return b''.join(d[k].astype(d.dtype.newbyteorder('<')).view(np.uint8).reshape(-1, d.itemsize).T.tobytes() for k in range(len(d)))
def unplanes(b, o, n, w, dt):
    s = np.dtype(dt).itemsize; r = np.frombuffer(b, np.uint8, n * w * s, o).reshape(w, s, n).transpose(0, 2, 1).copy().view(np.dtype(dt).newbyteorder('<'))[..., 0]; return np.cumsum(r, axis=1, dtype=dt).T, o + n * w * s
ROWS = (('p', 3, 'u2'), ('m', 1, 'u1'), ('n', 3, 'u1'), ('u', 2, 'u2'), ('c', 4, 'u1'), ('w', 1, 'u4'), ('wr', 3, 'u1'), ('s', 1, 'u4'), ('sr', 3, 'u1'))
def write(name, L, extra=b''):
    """L: dicts of rows, all pieces of the zone one after another; returns the size"""
    b = b''.join(planes(np.concatenate([q[k] for q in L])) for k, w, t in ROWS) + planes(np.concatenate([q['i'] for q in L]).astype(np.uint32)[:, None]) + extra
    f = PACK / f'{name}.bin.gz'; f.write_bytes(gzip.compress(b, 9, mtime=0)); return len(b), f.stat().st_size
def read():
    """name of the piece -> dict(p, m, n, u, c, w, wr, s, sr, i) in real numbers"""
    J = json.loads((PACK / 'pack.json').read_text()); O = {}
    for z, q in J['zones'].items():
        b = gzip.decompress((PACK / q['file']).read_bytes()); o = 0; R = {}
        for k, w, t in ROWS: R[k], o = unplanes(b, o, q['v'], w, t)
        R['i'], o = unplanes(b, o, q['i'], 1, 'u4')
        for p in J['parts']:
            if p['zone'] != z: continue
            a, n = p['v']; g = lambda k: R[k][a:a + n]; box = np.array(p['box']); uv = np.array(p['uv']); O[p['name']] = dict(p=g('p') / 65535 * box[1] + box[0], m=g('m')[:, 0], n=(g('n').astype(np.int8) / 127.), u=g('u') / 65535 * uv[1] + uv[0], c=g('c') / 255 * 2, w=un9e5(g('w')[:, 0]), wr=g('wr') / 255 * 4, s=un9e5(g('s')[:, 0]), sr=g('sr') / 255 * 4, i=R['i'][p['i'][0]:p['i'][0] + p['i'][1], 0])
            if z in ('line', 'linefar'): r = np.frombuffer(b, '<f2', p['resp'][1] * p['resp'][2] * 4, o + p['resp'][0]).reshape(p['resp'][1], p['resp'][2], 4)[..., :3].astype(float); O[p['name']]['resp'] = r
    return J, O
