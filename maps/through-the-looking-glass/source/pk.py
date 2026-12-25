"""pk.py: meshes and materials into the bytes the shader reads; a camera from two points"""
import numpy as np
from mats import M as MT, NAMES, EMK
KIND = np.array([MT[n]['kind'] for n in NAMES], 'f4'); SOLID = (0., 4.)               # kinds that stop light; the others are asked for one by one
def octn(n): n = n / np.maximum(np.abs(n).sum(1, keepdims=True), 1e-12); f = n[:, :2].copy(); s = n[:, 2] < 0; f[s] = (1 - np.abs(n[s][:, 1::-1])) * np.where(n[s, :2] >= 0, 1, -1); return np.ascontiguousarray(np.clip(np.round(f * 32767), -32767, 32767).astype('i2')).view('u4').ravel()
def pcol(c): q = np.clip(np.round(c / 4 * 1023), 0, 1023).astype('u4'); return q[:, 0] | (q[:, 1] << 10) | (q[:, 2] << 20)
def pack(d):
    """mesh dict -> triangles (solid ones first), corners, vertices, how many solid"""
    k = KIND[d['m']]; o = np.argsort(~np.isin(k, SOLID), kind='stable'); I, m, k = d['i'][o], d['m'][o], k[o]; T = d['v'][I]; tr = np.zeros((len(T), 12), 'f4'); tr[:, :3] = T[:, 0]; tr[:, 4:7] = T[:, 1] - T[:, 0]; tr[:, 8:11] = T[:, 2] - T[:, 0]; tr[:, 3] = k; ix = np.zeros((len(T), 4), 'u4'); ix[:, :3] = I; ix[:, 3] = m.astype('u4')
    v = np.zeros((len(d['v']), 4), 'u4'); v[:, 0] = octn(d['n']); v[:, 1] = pcol(d['c']); v[:, 2:] = np.ascontiguousarray(d['u'], 'f4').view('u4'); return tr, ix, v, int(np.isin(k, SOLID).sum())
def matbuf():
    b = np.zeros((len(NAMES), 16), 'f4')
    for i, n in enumerate(NAMES): q = MT[n]; b[i] = [q['tex'], q['nrm'], q['s'], q['rough'], q['f0'], q['refl'], q['metal'], q['g'], *q['c'], q['asset'], *q['emis'], EMK.get(n, 1.)]
    return b
def look(p, t, up=(0, 0, 1)): p, t, up = map(lambda q: np.asarray(q, float), (p, t, up)); z = t - p; z /= np.linalg.norm(z); x = np.cross(z, up); x /= np.linalg.norm(x); return p, x, np.cross(x, z), z
