"""rt.py: ray tracer on the graphics card without any window. Scene(…).frame(…) -> uint8 picture"""
import os, sys, time, numpy as np, moderngl; import bvh, mats
from mats import M as MT, NAMES, TEX, EMK, ASSET
HERE = os.path.dirname(os.path.abspath(__file__)); os.chdir(HERE)
def octn(n):
    n = n / np.maximum(np.abs(n).sum(1, keepdims=True), 1e-12); f = n[:, :2].copy(); s = n[:, 2] < 0; f[s] = (1 - np.abs(n[s][:, ::-1][:, 1:])) * np.where(n[s, :2] >= 0, 1, -1); return np.ascontiguousarray(np.clip(np.round(f * 32767), -32767, 32767).astype('i2')).view('u4').ravel()
def pcol(c): q = np.clip(np.round(c / 4 * 1023), 0, 1023).astype('u4'); return q[:, 0] | (q[:, 1] << 10) | (q[:, 2] << 20)
KIND = np.array([MT[n]['kind'] for n in NAMES], 'f4')
def pack(d, leaf=3):
    """mesh dict -> nodes, tris, corners, vertices"""
    T = d['v'][d['i']]; e = 1e-5 if np.ptp(d['v']) > .1 else 1e-7; nodes, idx = bvh.build(T.min(1) - e, T.max(1) + e, leaf); T = T[idx]; tr = np.zeros((len(T), 12), 'f4'); tr[:, :3] = T[:, 0]; tr[:, 4:7] = T[:, 1] - T[:, 0]; tr[:, 8:11] = T[:, 2] - T[:, 0]; tr[:, 3] = KIND[d['m'][idx]]; ix = np.zeros((len(T), 4), 'u4'); ix[:, :3] = d['i'][idx]; ix[:, 3] = d['m'][idx].astype('u4')
    v = np.zeros((len(d['v']), 4), 'u4'); v[:, 0] = octn(d['n']); v[:, 1] = pcol(d['c']); v[:, 2:] = np.ascontiguousarray(d['u'], 'f4').view('u4'); return nodes, tr, ix, v
def matbuf():
    b = np.zeros((len(NAMES), 16), 'f4')
    for i, n in enumerate(NAMES): q = MT[n]; b[i] = [q['tex'], q['nrm'], q['s'], q['rough'], q['f0'], q['refl'], q['metal'], q['g'], *q['c'], q['asset'], *q['emis'], EMK.get(n, 1.)]
    return b
def packi(I, dyn):
    """tree over the moving things of one level and one record for each: (name, matrix, flags, emission, tint, special)"""
    n = len(I); M = np.array([i[1] for i in I], 'f8'); D = [dyn[i[0]] for i in I]; lo = np.array([d[1] for d in D]); hi = np.array([d[2] for d in D]); c = (lo + hi) / 2; e = (hi - lo) / 2; C = np.einsum('nij,nj->ni', M[:, :3, :3], c) + M[:, :3, 3]; E = np.einsum('nij,nj->ni', np.abs(M[:, :3, :3]), e) + 1e-5; tn, ix = bvh.build((C - E).astype('f4'), (C + E).astype('f4'), 1); iv = np.linalg.inv(M)[ix]; b = np.zeros((n, 20), 'f4'); b[:, :12] = iv[:, :3].reshape(n, 12); bi = b.view('i4'); bi[:, 12] = [D[j][0] for j in ix]; bi[:, 13] = [I[j][2] for j in ix]; bi[:, 14] = [I[j][5] if len(I[j]) > 5 else 0 for j in ix]; b[:, 16] = [I[j][3] for j in ix]; b[:, 17:20] = [I[j][4] if len(I[j]) > 4 else (1, 1, 1) for j in ix]; return tn, b
def packl(LV, dyn):
    """six lists, one for each level -2..3 -> one buffer of trees, one of records, six roots"""
    N, B, R = [], [], []; no = bo = 0
    for I in LV:
        if not len(I): R.append(-1); continue
        tn, b = packi(I, dyn); tn = tn.copy(); oi = tn.view('i4')
        for a in (0, 8): lf = oi[:, a + 7] > 0; oi[:, a + 3] += np.where(lf, bo, no).astype('i4')
        R.append(no); N.append(tn); B.append(b); no += len(tn); bo += len(b)
    return (np.concatenate(N) if N else np.zeros((1, 16), 'f4')), (np.concatenate(B) if B else np.zeros((1, 20), 'f4')), R
class Scene:
    def __init__(s, W=1920, H=1080, light='data/light.npz'):
        s.c = c = moderngl.create_standalone_context(require=430); s.W, s.H = W, H; s.b = {}; com = open('gl/common.glsl').read(); s.src = lambda n: com + open(f'gl/{n}.glsl').read()
        z = np.load('data/scene.npz'); [s.buf(k, z[n]) for k, n in enumerate(('nodes', 'tris', 'ix', 'v'))]; s.nv = len(z['v']); s.roots = z['roots'].astype('i4'); s.buf(10, matbuf()); s.tex = []
        for f, rep in (('color', 1), ('normal', 1), ('asset', 0), ('asset_mr', 0)): A = np.load(f'tex/{f}.npy', mmap_mode='r'); A = A if A.shape[-1] == 4 else np.concatenate([A, A[..., :1]], -1); x = c.texture_array((A.shape[2], A.shape[1], len(A)), 4, np.ascontiguousarray(A).tobytes()); x.build_mipmaps(); x.filter = (moderngl.LINEAR_MIPMAP_LINEAR, moderngl.LINEAR); x.repeat_x = x.repeat_y = bool(rep); s.tex.append(x)
        s.dyn, s.parts, s.off, s.dirty = {}, [[], [], [], []], [0, 0, 0], True
        s.acc = c.texture((W, H), 4, dtype='f4'); s.acc.filter = (moderngl.LINEAR, moderngl.LINEAR); s.acc.repeat_x = s.acc.repeat_y = False; s.gA, s.gN, s.d1, s.d2 = (c.texture((W, H), 4, dtype='f4') for _ in range(4)); s.out = c.texture((W, H), 4, dtype='f1'); s.mips = [[c.texture((max(W >> i, 1), max(H >> i, 1)), 4, dtype='f2') for i in range(1, 8)] for _ in (0, 1)]
        for L in s.mips:
            for x in L: x.filter = (moderngl.LINEAR, moderngl.LINEAR); x.repeat_x = x.repeat_y = False
        s.P = {}; s.rowb = c.buffer(reserve=6 * 128 * 4, dynamic=True)
        if light and os.path.exists(light): q = np.load(light); s.lit = c.buffer(q['lit'].tobytes()); s.pok = c.buffer(q['ok'].astype('f4').tobytes())
    def buf(s, k, a): a = np.ascontiguousarray(a); s.b[k] = s.c.buffer(a.tobytes()); s.b[k].bind_to_storage_buffer(k)
    def prog(s, n, com=True):
        if n not in s.P: s.P[n] = s.c.compute_shader(s.src(n) if com else open(f'gl/{n}.glsl').read())
        return s.P[n]
    def set(s, p, **k):
        for a, b in k.items():
            if a in p: (p[a].write(b.tobytes()) if isinstance(b, np.ndarray) else setattr(p[a], 'value', b))
    def add(s, name, d):
        if not isinstance(d, dict): d = d.done()
        n, t, ix, v = pack(d); o = s.off; oi = n.view('i4')
        for a in (0, 8): lf = oi[:, a + 7] > 0; oi[:, a + 3] += np.where(lf, o[1], o[0]).astype('i4')
        ix[:, :3] += o[2]; s.dyn[name] = (o[0], d['v'].min(0), d['v'].max(0)); s.off = [o[0] + len(n), o[1] + len(t), o[2] + len(v)]
        for l, a in zip(s.parts, (n, t, ix, v)): l.append(a)
        s.dirty = True
    def upload(s):
        for k, l in zip((6, 7, 8, 9), s.parts): s.buf(k, np.concatenate(l) if l else np.zeros((1, 16), 'f4'))
        s.dirty = False
    def place(s, L):
        """L: six lists, or what packl() made of them"""
        if s.dirty: s.upload()
        tn, b, s.troot = L if isinstance(L, tuple) else packl(L, s.dyn)
        for k, a in ((4, tn), (5, b)):
            a = np.ascontiguousarray(a).tobytes()
            if k in s.b and s.b[k].size >= len(a): s.b[k].write(a)
            else: s.b[k] = s.c.buffer(a + bytes(max(0, 262144 - len(a))), dynamic=True)
            s.b[k].bind_to_storage_buffer(k)
    def common(s, p): s.set(p, roots=s.roots, texc=0, texn=1, texa=2, texm=3); [x.use(i) for i, x in enumerate(s.tex)]
    def frame(s, cam, things, st, spp=8, f=0, time_=0., fov=74., expo=1., fade=1., wb=(1., 1., 1.), grain=.022, aperture=0., focus=6., raw=False, group=1, still=False, beam=(0., 1.)):
        """cam(i) -> place, right, up, forward; things(i) -> six lists; st: state of the six levels (rows, lv, sky, hole, fogc, fogk, spot, spotd, pupil)"""
        c = s.c; W, H = s.W, s.H; s.rowb.write(np.asarray(st['rows'], 'f4').tobytes()); s.lit.bind_to_storage_buffer(11); s.rowb.bind_to_storage_buffer(12); s.pok.bind_to_storage_buffer(14); q = s.prog('render'); s.common(q); A = lambda k: np.asarray(st[k], 'f4')
        s.set(q, res=(W, H), frame=int(f), nvert=s.nv, tanx=float(np.tan(np.radians(fov / 2))), aperture=float(aperture), focus=float(focus), time=float(time_), lv=A('lv'), skyc=A('sky'), holec=A('hole'), fogc=A('fogc'), fogk=A('fogk'), spot=A('spot'), spotd=A('spotd'), pupil=A('pupil'), beam=(float(beam[0]), float(beam[1]), 0., 0.))
        for i in range(spp):
            if i == 0 or (not still and i % group == 0): s.place(things(i)); s.set(q, troot=np.asarray(s.troot, 'i4'))
            if i == 0: s.acc.bind_to_image(0, read=True, write=True); s.gA.bind_to_image(1, read=True, write=True); s.gN.bind_to_image(2, read=True, write=True)
            P, x, y, z = cam(i); s.set(q, cp=tuple(map(float, P)), cx=tuple(map(float, x)), cy=tuple(map(float, y)), cz=tuple(map(float, z)), samp=i); q.run((W + 7) // 8, (H + 7) // 8); c.memory_barrier()
            if i % 2 == 1: c.finish()
        return s.post(spp, expo, f, fade, wb, grain, raw)
    clean = 3
    def denoise(s, spp):
        c, q = s.c, s.prog('denoise', False); s.gA.use(1); s.gN.use(2); a = s.acc; s.set(q, src=0, ga=1, gn=2, res=(s.W, s.H), n=float(spp))
        for i in range(s.clean): o = s.d1 if i % 2 == 0 else s.d2; a.use(0); o.bind_to_image(0, read=False, write=True); s.set(q, step_=1 << i, first=int(i == 0), last=int(i == s.clean - 1)); q.run((s.W + 7) // 8, (s.H + 7) // 8); c.memory_barrier(); a = o
        a.filter = (moderngl.LINEAR, moderngl.LINEAR); a.repeat_x = a.repeat_y = False; return a
    def post(s, spp, expo, f, fade, wb, grain, raw=False):
        c = s.c; W, H = s.W, s.H
        if raw: return np.frombuffer(s.acc.read(), 'f4').reshape(H, W, 4)[..., :3] / spp
        acc = s.denoise(spp) if s.clean else s.acc; b = s.prog('blur', False); D, U = s.mips; src = acc
        for i, x in enumerate(D): src.use(0); src.use(1); x.bind_to_image(0, read=False, write=True); s.set(b, a=0, b=1, res=x.size, up=0); b.run((x.width + 7) // 8, (x.height + 7) // 8); c.memory_barrier(); src = x
        for i in range(len(D) - 2, -1, -1): src.use(0); D[i].use(1); x = U[i]; x.bind_to_image(0, read=False, write=True); s.set(b, a=0, b=1, res=x.size, up=1); b.run((x.width + 7) // 8, (x.height + 7) // 8); c.memory_barrier(); src = x
        p = s.prog('post', False); acc.use(0); src.use(1); s.out.bind_to_image(0, read=False, write=True); s.set(p, src=0, bl=1, res=(W, H), expo=float(expo / spp), frame=float(f % 1000), fade=float(fade), wb=tuple(wb), grain=float(grain)); p.run((W + 7) // 8, (H + 7) // 8); c.memory_barrier(); return np.frombuffer(s.out.read(), 'u1').reshape(H, W, 4)[..., :3]
def look(p, t, up=(0, 0, 1)): p, t, up = map(lambda q: np.asarray(q, float), (p, t, up)); z = t - p; z /= np.linalg.norm(z); x = np.cross(z, up); x /= np.linalg.norm(x); return p, x, np.cross(x, z), z
