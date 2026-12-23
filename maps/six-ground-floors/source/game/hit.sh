# simple shapes for walking, made by the same plan: round things become eight-sided posts, steps become ramps -> game/hit/data
cd "$(dirname "$0")" && mkdir -p hit && cd hit && cp ../../{kit,parts,city,mats,story}.py . && mkdir -p data && cp ../../data/meter.npz data/ 2>/dev/null
python - <<'PY'
s = open('kit.py', encoding='utf-8').read(); i = s.index('def mat(R=None')
new = '''
SKIP = ('sign', 'sign2', 'clock', 'leaf', 'globe', 'bulb', 'lit', 'litcool', 'awning', 'water', 'jet', 'steam', 'poster', 'exit', 'yellowlit', 'grille', 'step')
_raw = Mesh.raw; _quad = Mesh.quad
def raw(s, P, N, U, I, m, c=(1, 1, 1)):
    if m in SKIP or m[:4] == 'neon': return s
    P = np.asarray(P, float).reshape(-1, 3); I = np.asarray(I, int).reshape(-1, 3); a = np.linalg.norm(np.cross(P[I[:, 1]] - P[I[:, 0]], P[I[:, 2]] - P[I[:, 0]]), axis=1) / 2; I = I[a > (.02 if getattr(s, 'fine', 0) else .3)]
    return _raw(s, P, N, 0, I, m) if len(I) else s
def panel(s, o, a, b, m, c=(1, 1, 1), step=None, uv=None, two=False):
    o, a, b = map(lambda q: np.asarray(q, float), (o, a, b)); la, lb = np.linalg.norm(a), np.linalg.norm(b)
    if m in SKIP or m[:4] == 'neon' or min(la, lb) < .2: return s
    return _raw(s, [o, o + a, o + a + b, o + b], np.cross(a, b), 0, [[0, 1, 2], [0, 2, 3]], m)
def quad(s, p, m, c=(1, 1, 1), uv=None): p = np.asarray(p, float); return panel(s, p[0], p[1] - p[0], p[3] - p[0], m)
def box(s, lo, hi, m, c=(1, 1, 1), step=None, drop='', uv=None):
    lo, hi = np.asarray(lo, float), np.asarray(hi, float); d = np.sort(hi - lo)
    if m in SKIP or m[:4] == 'neon' or d[2] < .3 or d[1] < .12: return s
    P = np.array([[(lo, hi)[(k >> j) & 1][j] for j in range(3)] for k in range(8)]); return _raw(s, P, Z, 0, [[0, 2, 3], [0, 3, 1], [4, 5, 7], [4, 7, 6], [0, 1, 5], [0, 5, 4], [2, 6, 7], [2, 7, 3], [0, 4, 6], [0, 6, 2], [1, 3, 7], [1, 7, 5]], m)
def bev(s, lo, hi, m, r=.02, c=(1, 1, 1), seg=2): return box(s, lo, hi, m)
def post(s, p, q, r, e0, e1, m, n=8):
    a = np.arange(n) * 2 * np.pi / n; g = np.cos(a)[:, None] * e0 + np.sin(a)[:, None] * e1; P = np.concatenate([p + g * r, q + g * r, [q]]); k = np.arange(n); j = (k + 1) % n
    return _raw(s, P, Z, 0, np.concatenate([np.stack([k, j, j + n], 1), np.stack([k, j + n, k + n], 1), np.stack([np.full(n, 2 * n), k + n, j + n], 1)]), m)
def tube(s, P, r, m, n=8, c=(1, 1, 1), caps=True, closed=False, vs=1.):
    r = float(np.max(r)); P = np.asarray(P, float)
    if r < .05 or m in SKIP or m[:4] == 'neon': return s
    for a, b in zip(P[:-1:4], list(P[4::4]) + [P[-1]]):
        d = b - a
        if np.linalg.norm(d) > .01: t = unit(d); u = unit(np.cross(t, Z if abs(t[2]) < .9 else X)); post(s, a, b, r, np.cross(u, t) * -1, u, m, 5)
    return s
def lathe(s, prof, m, n=24, o=(0, 0, 0), c=(1, 1, 1), ax=None, hard=40., a0=0., a1=2 * np.pi, us=None):
    e = (X, Y, Z) if ax is None else ax; pr = np.asarray(prof, float); r = pr[:, 0].max(); h = np.ptp(pr[:, 1])
    if m in SKIP or m[:4] == 'neon' or not (r >= .12 and h >= .25 or r >= .35): return s
    return post(s, np.asarray(o, float) + e[2] * pr[:, 1].min(), np.asarray(o, float) + e[2] * pr[:, 1].max(), r, e[0], e[1], m, 8 if r < 1 else 24)
def disc(s, o, r, m, n=32, c=(1, 1, 1), up=1, r0=0., uv01=False): return s
def poly(s, pts, z0, z1, m, top=None, c=(1, 1, 1), step=None, ct=None):
    p = [v3(q[0], q[1], 0) for q in pts]; n = len(p); [panel(s, p[i] + Z * z0, p[(i + 1) % n] - p[i], Z * (z1 - z0), m) for i in range(n)]
    return _raw(s, np.array(p) + Z * z1, Z, 0, [[0, i, i + 1] for i in range(1, n - 1)], m)
for f in (raw, panel, quad, box, bev, tube, lathe, disc, poly): setattr(Mesh, f.__name__, f)
'''
open('kit.py', 'w', encoding='utf-8').write(s[:i] + new + s[i:])
s = open('parts.py', encoding='utf-8').read() + '''
def globe(m, p, r=.12, mt='globe'): pass
def bush(m, o, g, s=.35, n=7): g.uniform(0, 1)
_tray = tray
def tray(m, x, y, z, a, g): _tray(Mesh(), x, y, z, a, g)                         # the dice must fall as often as in the film
def ring(m, *a, **k): pass
def track(P, up, mt='steel'): return Mesh()
def ramp(m, A, y0, y1, mt='marble'):
    for (x0, z0), (x1, z1) in zip(A[:-1], A[1:]): Mesh.panel(m, (x0, y0, z0), (x1 - x0, 0, z1 - z0), Y * (y1 - y0), mt) if np.hypot(x1 - x0, z1 - z0) >= .2 else None
def stairs(m, y0, y1, fa, fb):
    ramp(m, [(-.15, .0), (12.0, 12.15)], y0, y1)
    for y in (y0, y1): m.raw([(-.15, y, 0), (12, y, 12.15), (12, y, 0)], Y, 0, [[0, 1, 2]], 'marble')
def rail(m, P, h=1.0, glass=True, gap=1.6):
    P = [np.asarray(p, float) for p in P]
    for a, b in zip(P[:-1], P[1:]): Mesh.panel(m, a, b - a, Z * h, 'marble')
_strip = strip
def strip(m, A, B, y, mt, c=(1, 1, 1), two=False):
    if mt != 'glass': return
    k = np.unique(np.r_[np.arange(0, len(A), 3), len(A) - 1]); m.fine = 1; _strip(m, np.asarray(A)[k] - [0, .25], np.asarray(B)[k], y, mt); m.fine = 0
def escalators(m, face=1):
    _esc(m, face); q = np.linspace(0, 35.5, 24); x, z = step_edge(q); A = np.r_[[(-2.0, .012)], np.c_[x + .2, z], [(11.988, 14.0)]]
    for y0 in LANES: ramp(m, A, y0 - .56, y0 + .56, 'steel')
'''
i = s.index('def escalators(m, face=1):'); s = s.replace('def escalators(m, face=1):', 'def _esc(m, face=1):', 1); open('parts.py', 'w', encoding='utf-8').write(s)
s = open('city.py', encoding='utf-8').read(); a = "    m.panel((-17.9, -1.88, d - .02), X * 5.6 + Z * 4.6, Y * 3.76, 'dark')"; assert s.count(a) == 1
assert s.count(', b, .22)') + s.count('sx * 24), .22)') >= 1, 'rims'; s = s.replace(', b, .22)', ', b, .09)').replace('sx * 24), .22)', 'sx * 24), .09)').replace('b, max(sx * 23.8, sx * 24), .22)', 'b, max(sx * 23.8, sx * 24), .09)')
s = s.replace(a, "    for y0 in (-.95, .95): ramp(m, [(-19.4, d + .012), (-17.9, d + .012), (-17.2, d + .25), (-12.9, -.25), (-12.2, .012), (-11.3, .012)], y0 - .56, y0 + .56, 'steel')"); open('city.py', 'w', encoding='utf-8').write(s)
PY
python -u city.py | tail -9
