"""python stone.py : TRELLIS statues -> metres, facing -y, feet at z=0; colour picture -> web/tex/st_<name>.jpg"""
import io, json, pathlib, struct, sys, numpy as np
from PIL import Image
import scipy.ndimage as nd
from scipy.spatial import cKDTree
from skimage import measure
import fast_simplification
R = pathlib.Path(__file__).resolve().parent; TALL = dict(official=2.25, general=2.45, horse=1.25, sheep=.95, tiger=1.05); TURN = {}
CT = {5126: ('<f4', 4), 5125: ('<u4', 4), 5123: ('<u2', 2), 5121: ('u1', 1)}; NC = dict(SCALAR=1, VEC2=2, VEC3=3, VEC4=4)
def read(f):
    b = f.read_bytes(); l = struct.unpack('<I', b[12:16])[0]; J = json.loads(b[20:20 + l]); B = b[28 + l:]; pr = J['meshes'][0]['primitives'][0]
    def acc(i): a = J['accessors'][i]; v = J['bufferViews'][a['bufferView']]; t, s = CT[a['componentType']]; n = NC[a['type']]; o = v.get('byteOffset', 0) + a.get('byteOffset', 0); return np.frombuffer(B, t, a['count'] * n, o).reshape(-1, n)
    m = J['materials'][pr.get('material', 0)]; im = J['images'][J['textures'][m['pbrMetallicRoughness']['baseColorTexture']['index']]['source']]; v = J['bufferViews'][im['bufferView']]; return acc(pr['attributes']['POSITION']).astype(float), acc(pr['attributes']['TEXCOORD_0']).astype(float), acc(pr['indices']).astype(np.int64).copy().reshape(-1, 3), Image.open(io.BytesIO(B[v.get('byteOffset', 0):][:v['byteLength']]))
for n, h in TALL.items():
    f = R / f'stone/{n}.glb'
    if not f.exists() or f.stat().st_size < 1000: print(n, 'not there yet'); continue
    if (R / f'stone/{n}.npz').exists() and 'all' not in sys.argv: continue
    p, u, I, im = read(f); q = np.stack([p[:, 0], -p[:, 2], p[:, 1]], -1); a = np.radians(TURN.get(n, 0)); q = q @ np.array([[np.cos(a), np.sin(a), 0], [-np.sin(a), np.cos(a), 0], [0, 0, 1]]); q[:, :2] -= (q[:, :2].min(0) + q[:, :2].max(0)) / 2; q[:, 2] -= q[:, 2].min(); q *= h / q[:, 2].max(); q[:, 2] -= .06
    # these meshes are full of gaps, so the skin is rebuilt: scatter points on the faces, fill the inside, cut the surface out of the distance field
    A = np.linalg.norm(np.cross(q[I[:, 1]] - q[I[:, 0]], q[I[:, 2]] - q[I[:, 0]]), axis=1); rng = np.random.default_rng(1); k = rng.choice(len(I), 420000, p=A / A.sum()); w = rng.dirichlet((1, 1, 1), len(k)); S = (q[I[k]] * w[..., None]).sum(1); T = (u[I[k]] * w[..., None]).sum(1); im = np.asarray(im.convert('RGB').resize((1024, 1024), 3), np.float32) / 255; col = im[np.clip((T[:, 1] * 1024).astype(int), 0, 1023), np.clip((T[:, 0] * 1024).astype(int), 0, 1023)] ** 2.2
    vx = h / 150; lo = q.min(0) - 12 * vx; sh = np.ceil((q.max(0) - lo) / vx).astype(int) + 12; G = np.zeros(sh, bool); G[tuple(((S - lo) / vx).astype(int).T)] = True; r = 6; ball = nd.distance_transform_edt(~G) <= r; F = nd.binary_fill_holes(ball)
    for ax in range(3): F |= np.stack([nd.binary_fill_holes(x) for x in np.moveaxis(ball, ax, 0)], ax) if ax < 3 else F
    F = nd.distance_transform_edt(F) > r; F |= G; F = nd.binary_opening(F, iterations=1) | nd.binary_closing(G); lab, m = nd.label(F); sz = nd.sum(F, lab, range(1, m + 1)); F = np.isin(lab, 1 + np.where(sz > .012 * sz.max())[0]); D = nd.gaussian_filter(nd.distance_transform_edt(F) - nd.distance_transform_edt(~F), .75)
    v, f, _, _ = measure.marching_cubes(D, 0.); v = v * vx + lo + vx * .5; v, f = fast_simplification.simplify(v.astype(np.float32), f.astype(np.int32), target_count=min(len(f), 26000)); f = f.astype(np.int64); fn = np.cross(v[f[:, 1]] - v[f[:, 0]], v[f[:, 2]] - v[f[:, 0]]); vol = (v[f].mean(1) * fn).sum()
    if vol < 0: f = f[:, ::-1]; fn = -fn
    N = np.zeros((len(v), 3)); [np.add.at(N, f[:, j], fn) for j in range(3)]; N /= np.maximum(np.linalg.norm(N, axis=1, keepdims=True), 1e-12); dd, ii = cKDTree(S).query(v, 12); c = col[ii].mean(1); c = c / np.median(c, axis=0) * [.92, .93, .92]; ao = np.clip(.5 + .5 * nd.map_coordinates(nd.gaussian_filter((~F).astype(np.float32), 5), ((v + N * vx * 3 - lo) / vx - .5).T, order=1) * 1.35, 0, 1); q = v; I = f
    np.savez(R / f'stone/{n}.npz', p=q, n=N, u=np.stack([q[:, 0] + q[:, 1] * .8, q[:, 2]], -1), i=I, c=np.c_[np.clip(c, .25, 1.9), ao]); print(n, len(q), len(I), 'size', q.max(0) - q.min(0))
