"""prep.py: builds everything -> data/scene.npz: triangles, corners, lamps, places where light is worked out, copies"""
import numpy as np, time, sys
from kit import *; import mats, rooms, worlds, things; from dim import *
KIND = np.array([mats.M[n]['kind'] for n in mats.NAMES], 'f4'); OPAQUE = (0., 3., 4.); NOL = 2147483647
def octn(n): n = n / np.maximum(np.abs(n).sum(1, keepdims=True), 1e-12); f = n[:, :2].copy(); s = n[:, 2] < 0; f[s] = (1 - np.abs(n[s][:, 1::-1])) * np.where(n[s, :2] >= 0, 1, -1); return np.ascontiguousarray(np.clip(np.round(f * 32767), -32767, 32767).astype('i2')).view('u4').ravel()
def pcol(c): q = np.clip(np.round(c / 4 * 1023), 0, 1023).astype('u4'); return q[:, 0] | (q[:, 1] << 10) | (q[:, 2] << 20)
def pack(d):
    """mesh -> triangles (solid ones first), corners, vertices"""
    T = d['v'][d['i']]; ar = np.linalg.norm(np.cross(T[:, 1] - T[:, 0], T[:, 2] - T[:, 0]), axis=1); ok = ar > 1e-10; k = np.flatnonzero(ok); kd = KIND[d['m']]; k = k[np.argsort(~np.isin(kd[k], OPAQUE), kind='stable')]; T = T[k]; tr = np.zeros((len(T), 12), 'f4'); tr[:, :3] = T[:, 0]; tr[:, 4:7] = T[:, 1] - T[:, 0]; tr[:, 8:11] = T[:, 2] - T[:, 0]; tr[:, 3] = kd[k]; ix = np.zeros((len(T), 4), 'u4'); ix[:, :3] = d['i'][k]; ix[:, 3] = d['m'][k]
    v = np.zeros((len(d['v']), 4), 'u4'); v[:, 0] = octn(d['n']); v[:, 1] = pcol(d['c']); v[:, 2:] = np.ascontiguousarray(d['u'], 'f4').view('u4'); return tr, ix, v, int(np.isin(kd[k], OPAQUE).sum())
def inner(d):
    """places from which a corner looks round: a little inside its sheet and off the edges"""
    T = d['v'][d['i']]; c = T.mean(1); s = np.zeros_like(d['v']); n = np.zeros(len(s)); [np.add.at(s, d['i'][:, k], c) for k in range(3)]; [np.add.at(n, d['i'][:, k], 1) for k in range(3)]; q = s / np.maximum(n, 1)[:, None] - d['v']; l = np.linalg.norm(q, axis=1, keepdims=True); return d['v'] + q / np.maximum(l, 1e-9) * np.minimum(l * .4, .03)
def doors(c):
    """sheets through which one looks into another place"""
    M = Mesh()
    if c < 8:
        if c in (4, 5):
            if c == 4: M.panel((-70., 14., -70.), X * 150., Z * 140., 'portal')
        else: M.panel((-4.1, PLANE, -.02), X * 8.2, Z * 3.4, 'portal')
    else: x0, x1 = X0C - DTH, X1C + DTH; M.panel((x0, DYC - DHW, 0), Y * 2 * DHW, Z * DHH, 'portal'); M.panel((x1, DYC + DHW, 0), -Y * 2 * DHW, Z * DHH, 'portal')
    return M
if __name__ == '__main__':
    t = time.time(); TR, IX, V, PT, LA, ME, LR, ST = [], [], [], [], [], {}, [], []; to = vo = nl = 0; HOME = {}; SETS = []
    def piece(n, M):
        global to, vo
        d = M.done(); tr, ix, v, ns = pack(d); ix[:, :3] += vo; ME[n] = (to, ns, len(tr), vo, len(v)); TR.append(tr); IX.append(ix); V.append(v); to += len(tr); vo += len(v); HOME[n] = d
    def lampset(L, M):
        R = M[:3, :3]; LR.append((sum(map(len, LA)), len(L))); LA.append(np.array([(*(R @ c + M[:3, 3]), 0, *(R @ u), 0, *(R @ v), 0, *l, 0) for c, u, v, l in L], 'f4').reshape(-1, 16)); return len(LR) - 1
    def lit(n, M, cell, ls, inst, mv=0):
        """asks for a set of light for piece n put down with M -> offset"""
        global nl
        d = HOME[n]; p = inner(d) @ M[:3, :3].T + M[:3, 3]; Nn = d['n'] @ np.linalg.inv(M[:3, :3]); Nn /= np.linalg.norm(Nn, axis=1, keepdims=True); PT.append(np.concatenate([p, np.full((len(p), 1), cell), Nn, np.full((len(p), 1), ls * 16384. + inst)], 1).astype('f4')); o = nl - ME[n][3]; SETS.append((n, nl, len(p), cell, inst, mv)); nl += len(p); return o
    stat, leaf = [], []                                                         # (piece, matrix, cell, light, flag)
    for p in range(1, 5):                                                      # lamp sets 0..11 belong to the cells 0..11
        q = rooms.room(p); piece(f'room{p}', q.M); [lampset(q.L, mat(p=org(2 * p - 2 + s))) for s in (0, 1)]; globals()[f'_l{p}'] = q
    for p in range(1, 5): q = rooms.corridor(p); piece(f'corr{p}', q.M); lampset(q.L, mat(p=org(7 + p)))
    for p in range(1, 5):
        for s in (0, 1): c = 2 * p - 2 + s; M = mat(p=org(c)); stat.append((f'room{p}', M, c, lit(f'room{p}', M, c, c, len(stat)), 0))
    for p in range(1, 5): c = 7 + p; M = mat(p=org(c)); stat.append((f'corr{p}', M, c, lit(f'corr{p}', M, c, c, len(stat)), 0))
    for p in range(1, 5):
        for n, m in rooms.leaves(p).items():
            piece(n, m)
            if n == 'blade': continue
            for s in (0, 1): c = 2 * p - 2 + s; M = mat(p=org(c) + (np.array((0, 9.2, 1.85)) if n == 'leaf3' else 0)); leaf.append((n, M, c, lit(n, M, c, c, len(leaf), 1), 0))
    for c in range(12):
        if c != 5: M = doors(c); piece(f'door{c}', M); stat.append((f'door{c}', mat(p=org(c)), c, NOL, 0))
    P, C_, HM = worlds.build(); OF = {}; base = len(stat); at = {}
    for i, (n, M, c) in enumerate(C_):
        if n in HM and c == HM[n][1] and np.allclose(M, HM[n][0]): at.setdefault(n, base + i)
    for n, q in P.items(): M, c = HM[n]; piece(n, q.M); OF[n] = lit(n, M, c, lampset(q.L, M), at.get(n, 0))
    print('without a copy at home', [n for n in P if n not in at])
    stat += [(n, M, c, OF[n], 1) for n, M, c in C_]
    for n in things.NAMES_: piece(n, things.mesh(n))
    names = list(ME); I = {n: i for i, n in enumerate(names)}; pk = lambda L: dict(k=np.array([I[a[0]] for a in L]), M=np.array([a[1] for a in L]), c=np.array([a[2] for a in L]), o=np.array([a[3] for a in L], 'i8'), f=np.array([a[4] for a in L]))
    np.savez('data/scene.npz', tr=np.concatenate(TR), ix=np.concatenate(IX), v=np.concatenate(V), pts=np.concatenate(PT), lamps=np.concatenate(LA), lr=np.array(LR), me=np.array(ME, object), of=np.array(OF, object), sets=np.array(SETS, object), stat=np.array(pk(stat), object), leaf=np.array(pk(leaf), object)); print('tris', to, 'verts', vo, 'baked', nl, 'lamps', sum(map(len, LA)), 'sets', len(LR), 'copies', len(stat), round(time.time() - t, 1), 's')
