"""export.py k ... : the rooms of the film for games, glTF 2.0, metres, Y up -> game/out/room_k.glb, game/out/textures, game/out/moving.glb, game/out/scene.json
Film axes (x right, y ahead, z up) -> glTF (x, z, -y). A room is one node 'room' and one node for each thing that stands in it (one mesh, many nodes). COLOR_0 = tint; _LIGHT (rgb, square root, times scene.json light_scale) = light baked for the film, on the room itself; a thing carries its mean light in extras.light."""
import sys, os, json, pathlib, subprocess; os.chdir(pathlib.Path(__file__).resolve().parent.parent); sys.path[:0] = ['.', 'game']; import numpy as np, cv2; from glb import Glb; from mats import M as MT, NAMES, TEX, ASSET, EMK; from prep import ORG, MW, MZ
OUT = pathlib.Path('game/out'); C4 = np.array([[1., 0, 0, 0], [0, 0, 1, 0], [0, -1, 0, 0], [0, 0, 0, 1]]); I4 = np.linalg.inv(C4); LS = 4.; N9 = ['mantel room', 'library', 'street of clocks', 'baths', 'chess hall', 'ceiling of Level 0', 'concert hall', 'glass house', 'last room']; TURNS = ['nothing', 'letters', 'clocks', 'water', 'shadows', 'down', 'sound', 'colours', 'distance']
MOVE = ['hand_h', 'hand_m', 'hand_s', 'pend', 'watch', 'rod', 'swinglamp', 'chain', 'bell', 'swimring', 'sheet0', 'sheet1', 'sheet2', 'drop', 'pawns_w', 'queens_w', 'doorleaf']
MOST = dict(knights=15000, kings=6000, queens=7000, bishops=6000, rooks=5000, pawns=4500, teacup=3600, armchair=8000, chandelier=7000, seat=700, lawn=700, chair=3600, clockhouse=9000, case=6000, readingtable=4000, teatable=4000, mantelclock=4000, post=3500, cupboard=4500, tulip=700, low=5000)        # triangles a thing may keep
LEAF = dict(tree=.22, bush=.12, hedge=.16, rosebush=.22, lawn=.35)                                                                                                                                                                                                                          # share of the leaves, the rest grows to fill the gaps
un9 = lambda e: np.stack([e & 511, (e >> 9) & 511, (e >> 18) & 511], 1) * np.exp2((e >> 27).astype('f4') - 24.)[:, None]
def unoct(e): f = np.ascontiguousarray(e).view('i2').reshape(-1, 2) / 32767.; n = np.c_[f, 1 - np.abs(f).sum(1)]; t = np.maximum(-n[:, 2:], 0); n[:, :2] += np.where(n[:, :2] >= 0, -t, t); return n / np.linalg.norm(n, axis=1, keepdims=True)
def textures():
    d = OUT / 'textures'; d.mkdir(parents=True, exist_ok=True); c, n, a = (np.load(f'tex/{q}.npy', mmap_mode='r') for q in ('color', 'normal', 'asset')); SM = lambda q, k: cv2.resize(q, (k, k), interpolation=cv2.INTER_AREA) if len(q) > k else q
    for i, t in enumerate(TEX): cv2.imwrite(str(d / f'{t}.jpg'), SM(np.ascontiguousarray(c[i][::-1, :, 2::-1]), 1024), [1, 90]); q = SM(np.ascontiguousarray(n[i][::-1, :, 2::-1]), 1024); cv2.imwrite(str(d / f'{t}_normal.jpg'), q, [1, 88]) if t != 'night' else None
    for i, t in enumerate(ASSET): q = np.ascontiguousarray(a[i][::-1]); cv2.imwrite(str(d / f'{t}.jpg'), q[..., 2::-1], [1, 91])
    q = np.ascontiguousarray(a[ASSET.index('spines')][::-1]); g = q[..., 3:].astype('f4') / 255; cv2.imwrite(str(d / 'spines.jpg'), np.clip(q[..., 2::-1] * (1 - g) + np.array([90., 190., 235.]) * g, 0, 255), [1, 91])                                                            # the gilding of the books painted in
    q = cv2.resize(np.ascontiguousarray(c[TEX.index('marble')][::-1, :, 2::-1]), (1024, 1024), interpolation=cv2.INTER_AREA).astype('f4') / 255; y, x = np.mgrid[:1024, :1024]; b = ((x // 512 + (1023 - y) // 512) % 2 > 0)[..., None]; e = np.minimum(np.minimum(x % 512, 511 - x % 512), np.minimum(y % 512, 511 - y % 512))[..., None] < 1.5; cv2.imwrite(str(d / 'chess.jpg'), np.clip(np.where(b, np.roll(q, 311, 1) * .28, q * (.86, .93, .95)) * np.where(e, .45, 1.) * 255, 0, 255), [1, 92])         # two by two fields of .9 m; the film draws them in the shader
    print('textures', len(list(d.iterdir())), round(sum(f.stat().st_size for f in d.iterdir()) / 1e6), 'MB')
def reduce(L, work):
    """fewer triangles for a list of pieces dict(p, n, uv, c, l, f, keep, err); shape, normals, pictures, tint and light count, all in metres"""
    work.mkdir(parents=True, exist_ok=True); J, at, iv = [], 0, 0; P, A, I = [], [], []
    for q in L: e = q['err']; P.append(q['p']); A.append(np.c_[q['n'], q['uv'], q['c'], q['l'] if q['l'] is not None else np.zeros((len(q['p']), 3))]); I.append(q['f'] + iv); J.append(dict(i=[at, q['f'].size], keep=q['keep'], err=e, w=[e * 1.2] * 3 + [e * 4] * 2 + [e * 2] * 3 + [e * 16] * 3)); at += q['f'].size; iv += len(q['p'])
    np.concatenate(P).astype('<f4').tofile(work / 'p.bin'); np.concatenate(A).astype('<f4').tofile(work / 'a.bin'); np.concatenate(I).astype('<u4').tofile(work / 'i.bin'); (work / 'in.json').write_text(json.dumps(dict(na=11, groups=J))); subprocess.run(['node', 'game/reduce.mjs', str(work)], check=True); r = np.fromfile(work / 'o.bin', '<u4').astype('i8'); iv = 0
    for q, (a, n, _) in zip(L, json.loads((work / 'o.json').read_text())): f = r[a:a + n].reshape(-1, 3) - iv; iv += len(q['p']); u, i = np.unique(f, return_inverse=True); q.update({k: q[k][u] for k in ('p', 'n', 'uv', 'c')}); q['l'] = None if q['l'] is None else q['l'][u]; q['f'] = i.reshape(-1, 3)
def thin(q, share):
    """leaves: a part of the loose pieces stays and gets larger"""
    from scipy.sparse import coo_matrix; from scipy.sparse.csgraph import connected_components as cc
    _, w = np.unique(np.round(q['p'], 5), axis=0, return_inverse=True); w = w.ravel(); f = w[q['f']]; m = w.max() + 1; n, lab = cc(coo_matrix((np.ones(len(f) * 2), (np.r_[f[:, 0], f[:, 1]], np.r_[f[:, 1], f[:, 2]])), (m, m)), directed=False); lab = lab[w]; ok = np.random.default_rng(5).random(n) < share
    if n < 30: return
    ce = np.stack([np.bincount(lab, q['p'][:, i], n) for i in range(3)], 1) / np.bincount(lab, minlength=n)[:, None]; q['p'] = ((q['p'] - ce[lab]) * share ** -.42 + ce[lab]).astype('f4'); q['f'] = q['f'][ok[lab[q['f'][:, 0]]]]; u, i = np.unique(q['f'], return_inverse=True); q['f'] = i.reshape(-1, 3); q.update({k: q[k][u] for k in ('p', 'n', 'uv', 'c')}); q['l'] = None if q['l'] is None else q['l'][u]
def openings(k):
    """the glasses of room k in glTF axes: matrix (z towards whoever comes), half width, half height"""
    E = np.load(f'data/parts/r_{k}.npz', allow_pickle=True)['E']; f = lambda G, w: (C4 @ G @ np.array([[1., 0, 0, 0], [0, 1, 0, 0], [0, 0, 1, MZ[w]], [0, 0, 0, 1]]) @ I4, MW[w][0] / 2, MW[w][1] / 2); return [f(E, k + 1 if k < 8 else 1)] + ([f(np.diag([-1., -1, 1, 1]), k)] if k else [])
def cut(p, f, G, a, b, z0=-.8, z1=.003):
    """takes everything out of the opening of a glass that stands behind it. Returns the triangles that stay and new corners as mixtures of old ones"""
    q = (p - G[:3, 3]) @ G[:3, :3]; t = q[f]; lo, hi = t.min(1), t.max(1); hit = (lo[:, 0] < a - 1e-5) & (hi[:, 0] > 1e-5 - a) & (lo[:, 1] < b - 1e-5) & (hi[:, 1] > 1e-5 - b) & (lo[:, 2] < z1) & (hi[:, 2] > z0); F, W, n = [], [], len(p)
    def split(P, ax, v):
        """convex shape -> below v, above v"""
        L, H = [], []
        for (x, w), (y, u) in zip(P, P[1:] + P[:1]):
            dx, dy = x[ax] - v, y[ax] - v; (L if dx <= 0 else H).append((x, w))
            if dx * dy < 0: s_ = dx / (dx - dy); m = (x + (y - x) * s_, w + (u - w) * s_); L.append(m); H.append(m)
        return L, H
    for i in np.flatnonzero(hit):
        P = [(q[f[i, j]], np.eye(3)[j]) for j in range(3)]; keep = []
        for ax, v, low in ((0, -a, 1), (0, a, 0), (1, -b, 1), (1, b, 0), (2, z0, 1), (2, z1, 0)):
            if len(P) < 3: break
            L, H = split(P, ax, v); keep.append(L if low else H); P = H if low else L
        for K in keep:
            if len(K) >= 3: at = n + len(W); W += [(f[i], w) for _, w in K]; F += [(at, at + j, at + j + 1) for j in range(1, len(K) - 1)]
    return np.r_[f[~hit], np.array(F, 'i8').reshape(-1, 3)], W
class Pack:
    def __init__(s, z, lit): s.z, s.lit = z, lit; s.mesh = z['mesh'].item(); s.g = Glb('mirrors/game/export.py'); s.mats, s.pics = {}, {}; s.L = []; s.before = 0
    def pic(s, t):
        g = s.g
        if t not in s.pics: g.J['images'].append(dict(uri=f'textures/{t}.jpg', name=t)); g.J['textures'].append(dict(source=len(g.J['images']) - 1, sampler=0)); s.pics[t] = len(g.J['textures']) - 1
        return s.pics[t]
    def mat(s, i):
        g = s.g; pic = s.pic
        if i not in s.mats:
            q = MT[NAMES[i]]; e = np.array(q['emis'], float) * EMK.get(NAMES[i], 1.); top = float(e.max()); see = q['kind'] in (1, 2, 7, 8, 10); p = dict(baseColorFactor=[*np.clip(q['c'], 0, 1).round(4).tolist(), .25 if see else 1.], metallicFactor=float(q['metal']), roughnessFactor=float(q['rough'])); a = dict(name=NAMES[i], pbrMetallicRoughness=p, extras=dict(kind=['solid', 'clear glass', 'water', '', 'leaf', 'lamp', '', 'water drop', 'running water', 'mirror', 'flame'][q['kind']], colour=[round(float(x), 4) for x in q['c']], f0=float(q['f0']), shiny=bool(q['refl'])))
            if q['asset'] >= 0 and q['tex'] < 0: p['baseColorTexture'] = dict(index=pic(ASSET[q['asset']]))
            elif q['g'] == 3: p['baseColorTexture'] = dict(index=pic('spines'))
            elif q['tex'] >= 0: p['baseColorTexture'] = dict(index=pic('chess' if q['g'] == 4 else TEX[q['tex']]))
            if q['nrm'] >= 0: a['normalTexture'] = dict(index=pic(TEX[q['nrm']] + '_normal'))
            if top > 0:
                a['emissiveFactor'] = (e / top).round(4).tolist(); a['extensions'] = dict(KHR_materials_emissive_strength=dict(emissiveStrength=round(max(top, 1e-3), 3))); g.ext.add('KHR_materials_emissive_strength')
                if q['asset'] >= 0: a['emissiveTexture'] = dict(index=pic(ASSET[q['asset']]))
            if see: a['alphaMode'] = 'BLEND'
            if q['kind'] in (4, 1, 8): a['doubleSided'] = True
            s.mats[i] = g.mat(**a)
        return s.mats[i]
    def geo(s, n, off=None, scale=1.):
        """notes the pieces of a mesh, one for each material"""
        z = s.z; t0, nt, _, v0, nv = s.mesh[n][:5]; ix = z['ix'][t0:t0 + nt]; F, m = ix[:, :3].astype('i8') - v0, (ix[:, 3] & 0xffff).astype('i4'); P = z['pos'][v0:v0 + nv]; v = z['v'][v0:v0 + nv]; N = unoct(v[:, 0]); U = np.ascontiguousarray(v[:, 2:4]).view('f4'); col = np.stack([v[:, 1] & 1023, (v[:, 1] >> 10) & 1023, (v[:, 1] >> 20) & 1023], 1) / 1023. * 4.; L = None
        if off is not None and off >= -v0: e = np.arange(v0 + off, v0 + off + nv) * 2; L = un9(np.asarray(s.lit[e])) + un9(np.asarray(s.lit[e + 1]))
        A = P[F]; ok = np.linalg.norm(np.cross(A[:, 1] - A[:, 0], A[:, 2] - A[:, 0]), axis=1) > 1e-8; R = n[:2] == 'r_'; key = ''.join(c for c in n.split('_')[0] if not c.isdigit()); most = MOST.get(key, 6000); size = float(np.ptp(P, 0).max())
        for i in np.unique(m):
            f = F[ok & (m == i)]; nm = NAMES[i]
            if not len(f) or nm in ('mirror', 'mist'): continue
            u, inv = np.unique(f, return_inverse=True); q = MT[nm]; k = 1.8 if q['g'] == 4 else q['s'] if q['s'] > 0 else 1.; d = dict(mesh=n, mat=int(i), p=(P[u] @ C4[:3, :3].T).astype('f4'), n=(N[u] @ C4[:3, :3].T).astype('f4'), uv=(U[u] / k * (1, -1) + (0, 1)).astype('f4'), c=np.clip(col[u], 0, 1).astype('f4'), l=None if L is None else np.sqrt(np.clip(L[u] / LS, 0, 1)).astype('f4'), f=inv.reshape(-1, 3)); s.before += len(f); w_ = d['f']; back = (np.cross(d['p'][w_[:, 1]] - d['p'][w_[:, 0]], d['p'][w_[:, 2]] - d['p'][w_[:, 0]]) * d['n'][w_].sum(1)).sum(1) < 0; w_[back] = w_[back][:, [0, 2, 1]]; s.flipped = getattr(s, 'flipped', 0) + int(back.sum())
            if R:
                for G in openings(int(n[2:])):
                    d['f'], w_ = cut(d['p'], d['f'], *G)
                    if w_: ix_ = np.array([a_ for a_, _ in w_]); ww = np.array([b_ for _, b_ in w_]); [d.__setitem__(q_, np.r_[d[q_], np.einsum('ij,ijk->ik', ww, d[q_][ix_]).astype('f4')]) for q_ in ('p', 'n', 'uv', 'c', 'l') if d[q_] is not None]
                u, i_ = np.unique(d['f'], return_inverse=True); d['f'] = i_.reshape(-1, 3); [d.__setitem__(q_, d[q_][u]) for q_ in ('p', 'n', 'uv', 'c', 'l') if d[q_] is not None]
                if not len(d['f']): continue
            if R: d['keep'], d['err'] = (.10, .012) if nm in ('gilt', 'brass', 'iron', 'steel') and len(f) > 3000 else (.30, .004) if len(f) > 12000 else (1., 0.)
            elif q['kind'] == 4 and key in LEAF: thin(d, LEAF[key]); d['keep'], d['err'] = (1., 0.) if key != 'lawn' else (.8, .004)
            else: d['keep'], d['err'] = min(1., most / nt), size * .006
            if q['kind'] in (2, 8) or nm in ('pane', 'panex', 'sign', 'signg', 'dial'): d['keep'] = 1.
            s.L.append(d)
    def write(s, work):
        """thins everything out and returns the meshes by name"""
        reduce(s.L, work); by = {}; g = s.g
        for d in s.L:
            if not len(d['f']): continue
            n = d['n'] / np.maximum(np.linalg.norm(d['n'], axis=1, keepdims=True), 1e-9); at = dict(POSITION=g.acc(d['p'], 'VEC3', mm=True), NORMAL=g.acc(n.astype('f4'), 'VEC3'), TEXCOORD_0=g.acc(d['uv'], 'VEC2'), COLOR_0=g.acc(np.c_[d['c'] * 255, np.full(len(n), 255.)].round().astype('u1'), 'VEC4', norm=True))
            if d['l'] is not None: at['_LIGHT'] = g.acc(np.c_[d['l'] * 255, np.full(len(n), 255.)].round().astype('u1'), 'VEC4', norm=True)
            by.setdefault(d['mesh'], []).append((dict(attributes=at, indices=g.index(d['f'], len(n)), material=s.mat(d['mat'])), len(d['f'])))
        return {k: (g.mesh('room' if k[:2] == 'r_' else k, [p for p, _ in v]), sum(t for _, t in v)) for k, v in by.items()}
def shape(L, N, P, M):
    """light of a whole thing: its mean, and how it changes with the direction of a surface (x, y, z) and with the height (-1 to 1), as a share of the mean"""
    m = L.mean(0); y = L @ np.array([.3, .55, .15]); n = N @ np.linalg.inv(M[:3, :3]); n /= np.maximum(np.linalg.norm(n, axis=1, keepdims=True), 1e-9); h = (P @ M[:3, :3].T)[:, 2]; h = (h - h.min()) / max(np.ptp(h), 1e-6) * 2 - 1; A = np.c_[np.ones(len(n)), n @ C4[:3, :3].T, h]; y = np.minimum(y, np.percentile(y, 97)); q = np.linalg.solve(A.T @ A + np.diag([1e-3, .02, .02, .02, .02]) * len(n), A.T @ y) / max(y.mean(), 1e-6); return dict(light=m.round(4).tolist(), light_shape=np.clip(q[1:], -1.2, 1.2).round(3).tolist())
def room(k, z, lit):
    names = list(mesh := z['mesh'].item()); s = Pack(z, lit); I = [i for i in np.flatnonzero(z['sroom'] == k) if names[z['sm'][i]][:2] != 'r_' and names[z['sm'][i]] != 'glassq']; s.geo(f'r_{k}', int(z['soff'][[i for i, m in enumerate(z['sm']) if names[m] == f'r_{k}'][0]])); [s.geo(n) for n in dict.fromkeys(names[z['sm'][i]] for i in I)]; B = s.write(pathlib.Path(f'game/work/r{k}')); g = s.g; g.node(True, name='room', mesh=B[f'r_{k}'][0]); W = np.eye(4); W[:3, 3] = -ORG(k); n = 0; tri = B[f'r_{k}'][1]; own = tri
    for i in I:
        nm = names[z['sm'][i]]
        if nm not in B: continue
        v0, nv = mesh[nm][3:5]; o = int(z['soff'][i]); ex = {}
        if o >= -v0 and z['sflag'][i] != 2: e = np.arange(v0 + o, v0 + o + nv, max(1, nv // 400)) * 2; ex = dict(extras=shape(un9(np.asarray(lit[e])) + un9(np.asarray(lit[e + 1])), unoct(z['v'][v0:v0 + nv][:: max(1, nv // 400), 0]), z['pos'][v0:v0 + nv][:: max(1, nv // 400)], z['sM'][i]))
        M = C4 @ W @ z['sM'][i] @ I4; g.node(True, name=nm, mesh=B[nm][0], matrix=M.T.ravel().round(6).tolist(), **ex); n += 1; tri += B[nm][1]
    g.save(OUT / f'room_{k}.glb'); print('turned round', s.flipped); return dict(file=f'room_{k}.glb', collision=f'room_{k}_collision.glb', name=N9[k], turned=TURNS[k], up=-1 if 5 <= k <= 8 else 1, triangles=int(tri), triangles_of_the_room=int(own), triangles_in_the_film=int(s.before), things=n)
def moving(z):
    s = Pack(z, None); [s.geo(n) for n in MOVE if n in s.mesh]; B = s.write(pathlib.Path('game/work/moving')); [s.g.node(True, name=n, mesh=B[n][0]) for n in MOVE if n in B]; s.g.save(OUT / 'moving.glb'); return {n: B[n][1] for n in B}
def scene():
    """everything that is not a shape: glasses, light, air, water and what moves"""
    import story; W = story.World(); R = [json.loads(pathlib.Path(f'game/work/room_{k}.json').read_text()) for k in range(9)]; z = np.load('data/scene.npz', allow_pickle=True); F = z['F']; ln = z['lampn'].item(); P = []; r_ = lambda a, n=4: np.asarray(a, float).round(n).tolist(); G4 = lambda M: r_((C4 @ np.asarray(M, float) @ I4).T.ravel(), 5); pt = lambda p: r_(C4[:3, :3] @ np.asarray(p, float), 3)
    for i in range(1, 10):
        q = F[100 + i * 8:104 + i * 8]; a = i - 1; b = int(q[3, 0]); M = np.eye(4); M[:3] = q[:3]; A, B = np.eye(4), np.eye(4); A[:3, 3] = ORG(a); B[:3, 3] = -ORG(b); G = W.par[a]['E']; w = i if i < 9 else 1; Z_ = np.eye(4); Z_[2, 3] = MZ[w]
        P.append(dict(mirror=i, room=a, leads_to=b, turns=TURNS[i] if i < 9 else 'everything', width=MW[w][0], height=MW[w][1], glass=G4(G @ Z_), move=G4(B @ M @ A)))
    for k in range(9):
        a, n = ln[k]; L = F[300 + a * 4:300 + (a + n) * 4].reshape(n, 16); p = W.par[k]; K = F[k * 8:k * 8 + 5]; d = R[k]; d.update(exposure=story.EXPO[k], ambient=r_(K[1, :3]), fog=dict(colour=r_(K[2, :3]), density=round(float(K[1, 3]), 4)), light_where_a_lamp_reaches=round(float(K[0, 0]), 2), light_in_the_shadow=round(float(K[0, 1]), 2), other_colours=k in (7, 8))
        if K[3, 0] > -90: d['water'] = round(float(K[3, 0]), 3)
        d['lamps'] = [dict(at=pt(l[:3] - ORG(k)), kind='ball' if l[3] < .5 else 'panel', colour=r_(l[4:7], 3), size=round(float(l[7]), 3), **({} if l[3] < .5 else dict(half_sides=[pt(l[8:11]), pt(l[12:15])]))) for l in L]
        m = dict(clocks=[dict(at=G4(M), radius=round(float(r), 4), second_hand=bool(sec), start=36610. if t0 is None else round(float(t0), 1)) for M, r, sec, t0, sp in p['clocks']], pendulums=[dict(at=G4(M), length=round(float(l), 3), seconds=round(float(s), 3), phase=round(float(ph), 3), thing=mesh, swing=round(float(amp), 3), size=round(float(kk), 3)) for M, l, s, ph, mesh, amp, kk in p['pends']], drops=[dict(at=pt([x, y, 0]), top=round(float(z1), 3), bottom=round(float(z0), 3), seconds=round(float(s), 3), phase=round(float(ph), 3), size=round(float(r), 4)) for x, y, z0, z1, s, ph, r in [*p.get('rain', []), *[(M[0, 3], M[1, 3], z0, z1, 1.9, .7 * i, .0085) for i, (M, z1, z0) in enumerate(p['drip'])]]], loose=[dict(thing=n_, at=G4(M), phase=round(float(l), 3)) for n_, M, l in p['loose']], bells=[G4(M) for M in p['bells']], pawns=[G4(M @ np.diag([.58, .58, .58, 1])) for M in p.get('pawn', [])], doors=[G4(M) for M in p.get('doors', [])]); d['moving'] = {a: b for a, b in m.items() if b}
    film = story.Path({k: W.par[k]['E'] for k in range(9)}); way = []
    for k in range(9):
        T = story.K[k][0]; way.append([r_([*(C4[:3, :3] @ (e - ORG(q_))), *(C4[:3, :3] @ zz), *(C4[:3, :3] @ y), t_], 3) for u in np.arange(0, T, .5) for q_, e, x, y, zz, t_, *_ in [film.at(story.START[k] + u + .01)]])
    (OUT / 'film.json').write_text(json.dumps(dict(note='the way of the camera of the film, two places a second for each room: place, direction, up, tangent of half the width of the picture', step=.5, rooms=way), separators=(',', ':')), 'utf-8')
    (OUT / 'scene.json').write_text(json.dumps(dict(title='Through the Looking-Glass', walker='through-the-looking-glass', units='metres', axes='glTF, Y up; the glass one comes through is at 0, 0, 0 and one walks along -Z. In the first room the way out is at 0, 0, 0', light_scale=LS, light='_LIGHT * _LIGHT * light_scale', matrices='column major', up='1: down is -Y in this room, -1: down is +Y and one walks on the ceiling', textures='textures/', moving='moving.glb', film='film.json', spawn=dict(room=0, at=[0, 0, 5.3], look=[0, 0, -1]), rooms=R, mirrors=P), separators=(',', ':')).replace('{"file"', '\n{"file"').replace('{"mirror"', '\n{"mirror"').replace('"moving":{"', '\n "moving":{"'), 'utf-8'); print('scene.json', len(P), 'mirrors', (OUT / 'scene.json').stat().st_size, (OUT / 'film.json').stat().st_size)
if __name__ == '__main__':
    if sys.argv[1] == 'textures': textures(); sys.exit()
    if sys.argv[1] == 'scene': scene(); sys.exit()
    z = np.load('data/scene.npz', allow_pickle=True); z = {q: z[q] for q in ('mesh', 'ix', 'v', 'pos', 'sm', 'sM', 'sroom', 'soff', 'sflag')}
    if sys.argv[1] == 'moving': print(moving(z)); sys.exit()
    lit = np.load('data/lit.npy', mmap_mode='r')
    for k in map(int, sys.argv[1:]): r = room(k, z, lit); pathlib.Path(f'game/work/room_{k}.json').write_text(json.dumps(r)); print(r, flush=True)
