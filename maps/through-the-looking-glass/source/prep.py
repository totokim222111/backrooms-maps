"""prep.py thing <names|all> | room <numbers> | join : meshes -> data/parts, then the whole scene -> data/scene.npz"""
import numpy as np, sys, os, time, glob, pk; os.makedirs('data/parts', exist_ok=True)
from make import *
ORG = lambda k: np.array([(k % 3) * 100. - 100., (k // 3) * 100. - 100., 0.])
def save(n, m, **q): d_ = m.done(); assert np.isfinite(d_['v']).all() and np.isfinite(d_['n']).all(), n; tr, ix, v, ns = pk.pack(d_); np.savez(f'data/parts/{n}.npz', tr=tr, ix=ix, v=v, ns=ns, p=d_['v'], n=d_['n'], **q); return len(tr)
def thing(n): import things; t = time.time(); k = save('t_' + n, things.DEF[n]()); print(n, k, round(time.time() - t, 1), 's', flush=True)
def room(k):
    t = time.time(); R = __import__(f'room{k}').build(); n = save(f'r_{k}', R.m, things=np.array(R.I, object), lamps=np.array(R.L, 'f4').reshape(-1, 16), E=R.E, rings=np.array(R.rings, 'f4').reshape(-1, 4), par=np.array({**R.par, 'clocks': R.clocks, 'pends': R.pends, 'drip': R.drip, 'bells': R.bells, 'loose': R.loose}, object)); print('room', k, 'triangles', n, 'things', len(R.I), 'lamps', len(R.L), round(time.time() - t, 1), 's', flush=True)
FLIP5 = np.array([[-1., 0, 0, 0], [0, 1, 0, 0], [0, 0, -1, H], [0, 0, 0, 1]]); MW = {1: (1.50, 1.12), **{k: (1.35, 2.40) for k in range(2, 8)}, 8: (3.60, 2.10)}; MZ = {1: 1.92, **{k: 1.62 for k in range(2, 9)}}
def join(only=None):
    ks = [k for k in range(10) if (k < 9 or only) and os.path.exists(f'data/parts/r_{k}.npz') and (only is None or k in only)]; R = {k: np.load(f'data/parts/r_{k}.npz', allow_pickle=True) for k in ks}; import things; used = sorted({i[0] for k in ks for i in R[k]['things']} | {n[2:] for n in (os.path.basename(f)[:-4] for f in glob.glob('data/parts/t_*.npz'))}); T_, I_, V_, P_, N_, mesh = [], [], [], [], [], {}; t0 = v0 = 0
    for n in [f'r_{k}' for k in ks] + ['t_' + u for u in used]:
        z = R[int(n[2:])] if n[0] == 'r' else np.load(f'data/parts/{n}.npz', allow_pickle=True); ix = z['ix'].copy(); ix[:, :3] += v0; mesh[n if n[0] == 'r' else n[2:]] = (t0, len(ix), int(z['ns']), v0, len(z['v']), z['p'].min(0), z['p'].max(0)); T_.append(z['tr']); I_.append(ix); V_.append(z['v']); P_.append(z['p']); N_.append(z['n']); t0 += len(ix); v0 += len(z['v'])
    for w, h, k in ((1., 1., 'glassq'),):                                         # a mirror: 1 x 1, stands in y = 0, faces -y, uv 0..1
        m = Mesh().panel((-.5, 0, -.5), (1, 0, 0), (0, 0, 1), 'mirror', uv=(0, 0, 1, 1)).done(); tr, ix, v, ns = pk.pack(m); ix[:, :3] += v0; mesh[k] = (t0, 2, ns, v0, 4, m['v'].min(0), m['v'].max(0)); T_.append(tr); I_.append(ix); V_.append(v); P_.append(m['v']); N_.append(m['n']); t0 += 2; v0 += 4
    names = list(mesh); st = dict(sm=[], sM=[], sem=[], stint=[], sflag=[], sroom=[], soff=[]); nl = v0
    def put(n, M, k, em=1., tint=(1, 1, 1), flag=0, light=True):
        nonlocal nl
        st['sm'].append(names.index(n)); st['sM'].append(np.asarray(M, float)); st['sem'].append(em); st['stint'].append(tint); st['sflag'].append(flag); st['sroom'].append(k); st['soff'].append(nl - mesh[n][3] if light else -1); nl += mesh[n][4] if light else 0
    F = np.zeros((1400, 4), 'f4'); lamps = []; ln = {}; W = lambda k: T(*ORG(k)); E = {k: R[k]['E'] for k in ks}; rings = []
    for k in ks:
        put(f'r_{k}', W(k), k); [put(i[0], W(k) @ i[1], k, i[2], i[3], i[4]) for i in R[k]['things']]; L = R[k]['lamps'].copy(); L[:, :3] += ORG(k); ln[k] = (sum(map(len, lamps)), len(L)); lamps.append(L); p = R[k]['par'].item(); a, b = (1., 0.) if k < 4 or k > 8 else p.get('shadow', (.45, 1.5)); F[k * 8] = a, b, *ln[k]; F[k * 8 + 1] = *p.get('amb', (.05, .045, .04)), p.get('air', .002); F[k * 8 + 2] = *p.get('haze', (.05, .045, .035)), p.get('beam', 0.); q = R[k]['rings'].copy(); q[:, :2] += ORG(k)[:2]; F[k * 8 + 3] = p.get('water', -99.), p.get('caus', 0.), sum(map(len, rings)), len(q); rings.append(q); F[k * 8 + 4] = p.get('lamp', 0), 0, 0, 0
    def portal(i, a, b, M, toggle, G): """from room a (its glass stands at G, facing its -y) to b by M (world to world)"""; F[100 + i * 8:103 + i * 8] = M[:3]; F[103 + i * 8] = b, toggle, 0, 0; w, h = MW[i % 10 if i != 9 else 1]; z = MZ[i % 10 if i != 9 else 1]; put('glassq', G @ T(0, 0, z) @ np.diag([w, 1, h, 1]), a, em=float(i), flag=2, light=False)
    for k in range(1, 9):
        if k in ks and k - 1 in ks: Ea = W(k - 1) @ E[k - 1]; M = W(k) @ (FLIP5 if k == 5 else np.eye(4)) @ np.linalg.inv(Ea); portal(k, k - 1, k, M, k == 7, Ea); portal(10 + k, k, k - 1, np.linalg.inv(M), k == 7, W(k) @ rot(180, 'z'))
    if 8 in ks and 0 in ks: Ea = W(8) @ E[8]; portal(9, 8, 0, W(0) @ E[0] @ np.array([[1., 0, 0, 0], [0, -1, 0, 0], [0, 0, -1, 2 * MZ[1]], [0, 0, 0, 1]]) @ np.linalg.inv(Ea), 1, Ea)
    L = np.concatenate(lamps) if lamps else np.zeros((0, 16), 'f4'); assert len(L) <= 199, len(L); F[300:300 + len(L) * 4] = L.reshape(-1, 4); q = np.concatenate(rings) if rings else np.zeros((0, 4), 'f4'); F[1100:1100 + len(q)] = q; st = {k: np.array(v, 'i4' if k in ('sm', 'sflag', 'sroom', 'soff') else 'f8') for k, v in st.items()}
    np.savez('data/scene.npz', mesh=np.array(mesh, object), tris=np.concatenate(T_), ix=np.concatenate(I_), v=np.concatenate(V_), pos=np.concatenate(P_), nor=np.concatenate(N_), nl=nl, F=F, lampn=np.array(ln, object), off=0, **st); print('rooms', ks, 'triangles', t0, 'corners', v0, 'things', len(st['sm']), 'lights kept', nl, 'lamps', len(L))
if __name__ == '__main__':
    a = sys.argv[1]
    if a == 'thing': import things; [thing(n) for n in (things.DEF if sys.argv[2] == 'all' else sys.argv[2:])]
    elif a == 'room': [room(int(k)) for k in sys.argv[2:]]
    else: join([int(x) for x in sys.argv[2:]] or None)
