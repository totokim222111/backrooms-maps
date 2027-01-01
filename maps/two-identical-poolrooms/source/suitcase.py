"""suitcase.py : the light blue suitcase. register(mats) adds its materials, picture() its picture, add(mesh, matrix) the thing itself. Metres, z up, 62 x 20 x 49 cm"""
import os, numpy as np
HERE = os.path.dirname(os.path.abspath(__file__)); PARTS = ('case', 'case_metal', 'case_handle', 'case_lining'); YELLOW = (1.25, 1.35, 1.75); LIFT = .004
FLAT = ((.24, .42, .49), (.55, .48, .36), (.045, .027, .018), (.52, .41, .13)); LOOK = (dict(rough=.46), dict(rough=.30, f0=.75, refl=1., metal=1), dict(rough=.45), dict(rough=.85)); _c = {}
def names(low=False): return [n + '_low' * low for n in PARTS]
def register(mats, low=False):
    g = mats if isinstance(mats, dict) else vars(mats); a = 'suitcase' + '_low' * low
    if 'asset' not in g['m'].__code__.co_varnames: [g['m'](n, **k) for n, k in zip(names(low), LOOK)]; return False
    if a not in g['ASSET']: g['ASSET'].append(a); [g['m'](n, asset=a, s=0., **k) for n, k in zip(names(low), LOOK)]
    return True
def picture(low=False, size=2048):
    from PIL import Image
    return np.asarray(Image.open(os.path.join(HERE, f'suitcase{"_low" * low}_color.jpg')).convert('RGB').resize((size, size), Image.LANCZOS))[::-1]
def data(low=False):
    if low not in _c: _c[low] = dict(np.load(os.path.join(HERE, f'suitcase{"_low" * low}.npz')))
    return _c[low]
def turned(open=0., low=False):
    """positions, normals, uv, triangles, part of every triangle; the lid (front half) turned by so many degrees"""
    z = data(low); P, N = z['v'].astype(float).copy(), z['n'].astype(float).copy()
    if open:
        k = np.unique(z['i'][z['lid']]); a = np.radians(open); c, s = np.cos(a), np.sin(a); h = float(z['hinge'][2]); y, q = P[k, 1].copy(), P[k, 2] - h; P[k, 1], P[k, 2] = y * c - q * s, h + y * s + q * c; y, q = N[k, 1].copy(), N[k, 2].copy(); N[k, 1], N[k, 2] = y * c - q * s, y * s + q * c
    return P, N, z['u'], z['i'], z['part']
def lying():
    """on its back, handle towards -y, the lid on top"""
    M = np.eye(4); M[:3, :3] = [[-1, 0, 0], [0, 0, -1], [0, -1, 0]]; M[:3, 3] = 0, .2, .1013; return M
def add(mesh, M=None, open=0., low=False, tint=(1, 1, 1), flat=False, mats=None, lift=LIFT):
    """flat=True: plain colours of the parts instead of the picture (then pass four mats of your own)"""
    P, N, U, I, part = turned(open, low); M = np.eye(4) if M is None else np.asarray(M, float); A = M[:3, :3]; P = P @ A.T + M[:3, 3] + (0, 0, lift); N = N @ np.linalg.inv(A); N /= np.linalg.norm(N, axis=1)[:, None]; I = I[:, ::-1] if np.linalg.det(A) < 0 else I
    for p, m in enumerate(mats or names(low)):
        k, j = np.unique(I[part == p], return_inverse=True); c = np.array(FLAT[p] if flat else (1, 1, 1), float) * (tint if p in (0, 3) else 1); mesh.raw(P[k], N[k], U[k], j.reshape(-1, 3), m, tuple(c))
    return mesh
