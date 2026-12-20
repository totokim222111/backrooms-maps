"""python game/check_planes.py [map.glb]    faces that lie in the same plane, look the same way and overlap would flicker in a game.  Lists them by node."""
import json, pathlib, struct, sys, numpy as np
from collections import defaultdict
RT = pathlib.Path(__file__).resolve().parent.parent; f = pathlib.Path(sys.argv[1]) if len(sys.argv) > 1 else RT / 'game/out/sixth_floor.glb'; B = f.read_bytes(); n = struct.unpack('<I', B[12:16])[0]; J = json.loads(B[20:20 + n]); D = B[28 + n:]
def acc(i): a = J['accessors'][i]; v = J['bufferViews'][a['bufferView']]; t = {5126: 'f4', 5125: 'u4', 5123: 'u2', 5121: 'u1', 5120: 'i1', 5122: 'i2'}[a['componentType']]; k = {'SCALAR': 1, 'VEC2': 2, 'VEC3': 3, 'VEC4': 4}[a['type']]; o = v.get('byteOffset', 0) + a.get('byteOffset', 0); s = v.get('byteStride', 0) or k * np.dtype(t).itemsize; return np.ndarray((a['count'], k), '<' + t, D, o, (s, np.dtype(t).itemsize)).copy()
def mat(q):
    if 'matrix' in q: return np.array(q['matrix'], float).reshape(4, 4).T
    M = np.eye(4); x, y, z, w = q.get('rotation', (0, 0, 0, 1)); R = np.array([[1 - 2 * (y * y + z * z), 2 * (x * y - z * w), 2 * (x * z + y * w)], [2 * (x * y + z * w), 1 - 2 * (x * x + z * z), 2 * (y * z - x * w)], [2 * (x * z - y * w), 2 * (y * z + x * w), 1 - 2 * (x * x + y * y)]]); M[:3, :3] = R * np.array(q.get('scale', (1, 1, 1))); M[:3, 3] = q.get('translation', (0, 0, 0)); return M
T, O, L = [], [], []
def walk(i, M):
    q = J['nodes'][i]; M = M @ mat(q)
    if 'mesh' in q:
        for p in J['meshes'][q['mesh']]['primitives']:
            m = J['materials'][p['material']]['name']
            if m.startswith(('leaf', 'glass_clear')): continue
            v = acc(p['attributes']['POSITION']).astype(float); ix = acc(p['indices']).ravel() if 'indices' in p else np.arange(len(v)); w = (v @ M[:3, :3].T + M[:3, 3])[ix].reshape(-1, 3, 3); T.append(w); O.append(np.full(len(w), len(L))); L.append((q.get('name', '?'), m))
    for c in q.get('children', []): walk(c, M)
for r in J['scenes'][0]['nodes']: walk(r, np.eye(4))
T = np.concatenate(T); O = np.concatenate(O); N = np.cross(T[:, 1] - T[:, 0], T[:, 2] - T[:, 0]); A = np.linalg.norm(N, axis=1); ok = A > 2e-2; T, O, N, A = T[ok], O[ok], N[ok] / A[ok, None], A[ok] / 2
# only planes along the axes: that is how everything is built
ax = np.abs(N).argmax(1); ok = np.abs(N[np.arange(len(N)), ax]) > .99999; T, O, N, A, ax = T[ok], O[ok], N[ok], A[ok], ax[ok]; d = T[np.arange(len(T)), 0, ax]; sg = np.sign(N[np.arange(len(N)), ax]).astype(int); key = defaultdict(list)
for i, k in enumerate(zip(ax, sg, np.round(d / .002).astype(int))): key[k].append(i)
def clip(P, Q):
    """overlap of two convex polygons"""
    P = list(P); s = np.sign((Q[1][0] - Q[0][0]) * (Q[2][1] - Q[0][1]) - (Q[1][1] - Q[0][1]) * (Q[2][0] - Q[0][0]))
    for i in range(3):
        a, b = Q[i], Q[(i + 1) % 3]; e = b - a; h = lambda p: s * (e[0] * (p[1] - a[1]) - e[1] * (p[0] - a[0])); R = []
        for j in range(len(P)):
            p, q = P[j], P[j - 1]; x, y = h(p), h(q)
            if (x > 0) != (y > 0): R.append(q + (p - q) * (y / (y - x)))
            if x > 0: R.append(p)
        P = R
        if len(P) < 3: return 0.
    P = np.array(P); return abs(np.sum(P[:, 0] * np.roll(P[:, 1], -1) - P[:, 1] * np.roll(P[:, 0], -1))) / 2
S = defaultdict(lambda: [0., None])
for (x, g, _), I in key.items():
    if len(I) < 2: continue
    I = np.array(I); u = [k for k in range(3) if k != x]; P = T[I][:, :, u]; lo, hi = P.min(1), P.max(1); order = np.argsort(lo[:, 0]); I, P, lo, hi = I[order], P[order], lo[order], hi[order]
    for i in range(len(I)):
        e = np.searchsorted(lo[:, 0], hi[i, 0] - 1e-3); c = np.arange(i + 1, e); c = c[(lo[c, 1] < hi[i, 1] - 1e-3) & (hi[c, 1] > lo[i, 1] + 1e-3) & (O[I[c]] != O[I[i]])]
        for j in c:
            a = clip(P[i], P[j])
            if a > .02: k = tuple(sorted((L[O[I[i]]], L[O[I[j]]]))); S[k][0] += a; S[k][1] = T[I[i]].mean(0).round(1).tolist()
G = defaultdict(lambda: [0., 0, None])
import re
for (a, b), (s, p) in S.items(): k = tuple((re.sub(r'_\d+$', '', q[0]), re.sub(r'_[0-9a-f]{6}$', '', q[1])) for q in (a, b)); G[k][0] += s; G[k][1] += 1; G[k][2] = p
print('same plane, same side:', round(sum(v[0] for v in G.values()), 1), 'm2')
for k, v in sorted(G.items(), key=lambda q: -q[1][0])[:40]: print(round(v[0], 2), 'm2', v[1], 'pairs', k, v[2])
