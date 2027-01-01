"""prep.py: builds all rooms and things -> data/scene.npz (triangles, corners, lamps, places of the light)"""
import numpy as np, time, sys
from kit import *; import mats, rooms, things; from dim import *
KIND = np.array([mats.M[n]['kind'] for n in mats.NAMES], 'f4'); OPAQUE = (0., 3., 4.)
def octn(n): n = n / np.maximum(np.abs(n).sum(1, keepdims=True), 1e-12); f = n[:, :2].copy(); s = n[:, 2] < 0; f[s] = (1 - np.abs(n[s][:, 1::-1])) * np.where(n[s, :2] >= 0, 1, -1); return np.ascontiguousarray(np.clip(np.round(f * 32767), -32767, 32767).astype('i2')).view('u4').ravel()
def pcol(c): q = np.clip(np.round(c / 4 * 1023), 0, 1023).astype('u4'); return q[:, 0] | (q[:, 1] << 10) | (q[:, 2] << 20)
def pack(d):
    """mesh -> triangles (solid ones first), corners, vertices"""
    T = d['v'][d['i']]; ar = np.linalg.norm(np.cross(T[:, 1] - T[:, 0], T[:, 2] - T[:, 0]), axis=1); ok = ar > 1e-10; k = np.flatnonzero(ok); kd = KIND[d['m']]; k = k[np.argsort(~np.isin(kd[k], OPAQUE), kind='stable')]; T = T[k]; tr = np.zeros((len(T), 12), 'f4'); tr[:, :3] = T[:, 0]; tr[:, 4:7] = T[:, 1] - T[:, 0]; tr[:, 8:11] = T[:, 2] - T[:, 0]; tr[:, 3] = kd[k]; ix = np.zeros((len(T), 4), 'u4'); ix[:, :3] = d['i'][k]; ix[:, 3] = d['m'][k]
    v = np.zeros((len(d['v']), 4), 'u4'); v[:, 0] = octn(d['n']); v[:, 1] = pcol(d['c']); v[:, 2:] = np.ascontiguousarray(d['u'], 'f4').view('u4'); return tr, ix, v, int(np.isin(kd[k], OPAQUE).sum())
def inner(d):
    """places from which a corner looks round: a little inside its sheet and off the edges"""
    T = d['v'][d['i']]; c = T.mean(1); s = np.zeros_like(d['v']); n = np.zeros(len(s)); [np.add.at(s, d['i'][:, k], c) for k in range(3)]; [np.add.at(n, d['i'][:, k], 1) for k in range(3)]; q = s / np.maximum(n, 1)[:, None] - d['v']; l = np.linalg.norm(q, axis=1, keepdims=True); return d['v'] + q / np.maximum(l, 1e-9) * np.minimum(l * .4, .03)
if __name__ == '__main__':
    t = time.time(); TR, IX, V, PT, LA, ME, OFF = [], [], [], [], [], {}, {}; to = vo = nl = 0; LR = np.zeros((N, 2), int); only = [int(q) for q in sys.argv[1].split(',')] if len(sys.argv) > 1 else range(N)
    for r in range(N):
        if r in only:
            M, L = rooms.build(r); lo, hi = M.v[0].min(0), M.v[0].max(0); z = LEV[r]; M.panel((lo[0] - 1, Y0[r] - .02, z), X * (hi[0] - lo[0] + 2), Y * (LEN[r] + .04), 'water'); LR[r] = sum(map(len, LA)), len(L); LA.append(L)
        else: M = Mesh(); M.panel((0, 0, -99), X * .01, Y * .01, 'tw'); LR[r] = sum(map(len, LA)), 0
        d = M.done(); tr, ix, v, ns = pack(d); ix[:, :3] += vo; ME[f'room{r}'] = (to, ns, len(tr)); OFF[f'room{r}'] = nl - vo; PT.append(np.concatenate([inner(d), np.full((len(v), 1), r), d['n'], np.zeros((len(v), 1))], 1).astype('f4')); nl += len(v); TR.append(tr); IX.append(ix); V.append(v); to += len(tr); vo += len(v)
    for n in things.NAMES_: d = things.mesh(n).done(); tr, ix, v, ns = pack(d); ix[:, :3] += vo; ME[n] = (to, ns, len(tr)); TR.append(tr); IX.append(ix); V.append(v); to += len(tr); vo += len(v)
    np.savez('data/scene.npz', tr=np.concatenate(TR), ix=np.concatenate(IX), v=np.concatenate(V), pts=np.concatenate(PT), lamps=np.concatenate(LA), lr=LR, me=np.array(ME, object), off=np.array(OFF, object)); print('tris', to, 'verts', vo, 'baked', nl, 'lamps', sum(map(len, LA)), round(time.time() - t, 1), 's')
