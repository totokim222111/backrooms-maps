"""rt.py: ray tracer on the graphics card without any window. Scene(…).frame(…) -> uint8 picture"""
import os, sys, time, numpy as np, moderngl; import bvh, mats
from mats import M as MT, NAMES, TEX
HERE = os.path.dirname(os.path.abspath(__file__)); os.chdir(HERE)
EMK = dict(lit=9., litcool=8., globe=13., neonpink=16., neonteal=9., neonamber=13., neonblue=13., neonviolet=13., neongreen=9., sign=3.2, sign2=2.6, clock=1., yellowlit=14., exit=4., rec=30., headlamp=60., bulb=26., lamp=60.); TEM = dict(w_tv=3.2, w_lamps=2.6, w_food=.9, w_perfume=1.0, arcade=3.4, w_candy=.35, w_records=.3, w_toys=.3, w_clothes=.3, w_shoes=.3, w_books=.2)
ASSET = ('red', 'cam', 'dress', 'suit', 'koi', 'horse', 'loco', 'pop', 'bear')
def octn(n):
    n = n / np.maximum(np.abs(n).sum(1, keepdims=True), 1e-12); f = n[:, :2].copy(); s = n[:, 2] < 0; f[s] = (1 - np.abs(n[s][:, ::-1][:, 1:])) * np.where(n[s, :2] >= 0, 1, -1); q = np.clip(np.round(f * 32767), -32767, 32767).astype('i2'); return q.view('u4').ravel() if q.flags.c_contiguous else np.ascontiguousarray(q).view('u4').ravel()
def pcol(c): q = np.clip(np.round(c / 4 * 1023), 0, 1023).astype('u4'); return q[:, 0] | (q[:, 1] << 10) | (q[:, 2] << 20)
KIND = np.array([MT[n]['kind'] for n in NAMES], 'f4')
def pack(d, leaf=3):
    """mesh dict -> nodes, tris, corners, vertices"""
    T = d['v'][d['i']]; nodes, idx = bvh.build(T.min(1) - 1e-5, T.max(1) + 1e-5, leaf); T = T[idx]; tr = np.zeros((len(T), 12), 'f4'); tr[:, :3] = T[:, 0]; tr[:, 4:7] = T[:, 1] - T[:, 0]; tr[:, 8:11] = T[:, 2] - T[:, 0]; tr[:, 3] = KIND[d['m'][idx]]; ix = np.zeros((len(T), 4), 'u4'); ix[:, :3] = d['i'][idx]; ix[:, 3] = d['m'][idx].astype('u4') | (d['f'][idx].astype('u4') << 16)
    v = np.zeros((len(d['v']), 4), 'u4'); v[:, 0] = octn(d['n']); v[:, 1] = pcol(d['c']); v[:, 2:] = np.ascontiguousarray(d['u'], 'f4').view('u4'); return nodes, tr, ix, v
def matbuf():
    b = np.zeros((len(NAMES), 16), 'f4'); k = np.zeros((256, 4), 'f4'); k[:, 0] = 1
    for i, n in enumerate(NAMES): q = MT[n]; b[i] = [q['tex'], q['nrm'], q['s'], q['rough'], q['f0'], q['refl'], q['metal'], q['kind'], *q['c'], q.get('asset', -1), *q['emis'], TEM.get(n, 0)]; k[i] = [EMK.get(n, 1.), q['sw'], n == 'clock', 0]
    return b, k
def glb(p):
    """one mesh out of a TRELLIS file: y up -> z up, facing -y"""
    import trimesh; s = trimesh.load(p, process=False); g = s.to_mesh() if hasattr(s, 'to_mesh') else s; m = g.visual.material; v = np.asarray(g.vertices); n = np.asarray(g.vertex_normals); uv = np.asarray(g.visual.uv); R = np.array([[1, 0, 0], [0, 0, -1], [0, 1, 0.]]); return v @ R.T, n @ R.T, uv, np.asarray(g.faces), m
def packi(I, dyn):
    """tree over the moving things and one record for each"""
    if not len(I): return bvh.build(np.full((1, 3), 9e3, 'f4'), np.full((1, 3), 9.1e3, 'f4'), 1)[0], np.zeros((1, 20), 'f4')
    n = len(I); M = np.array([i[1] for i in I], 'f8'); D = [dyn[i[0]] for i in I]; lo = np.array([d[1] for d in D]); hi = np.array([d[2] for d in D]); c = (lo + hi) / 2; e = (hi - lo) / 2; C = np.einsum('nij,nj->ni', M[:, :3, :3], c) + M[:, :3, 3]; E = np.einsum('nij,nj->ni', np.abs(M[:, :3, :3]), e) + 1e-4; tn, ix = bvh.build((C - E).astype('f4'), (C + E).astype('f4'), 1); iv = np.linalg.inv(M)[ix]; b = np.zeros((n, 20), 'f4'); b[:, :12] = iv[:, :3].reshape(n, 12); bi = b.view('i4'); bi[:, 12] = [D[j][0] for j in ix]; bi[:, 13] = [I[j][2] for j in ix]; b[:, 16] = [I[j][3] for j in ix]; b[:, 17:20] = [I[j][4] if len(I[j]) > 4 else (1, 1, 1) for j in ix]; return tn, b
class Scene:
    def __init__(s, W=1920, H=1080, static='data/scene.npz', light='data/light.npy', probes='data/probes.npz', assets=True):
        s.c = c = moderngl.create_standalone_context(require=430); s.W, s.H = W, H; s.b = {}; com = open('gl/common.glsl').read(); s.src = lambda n: com + open(f'gl/{n}.glsl').read(); t = time.time()
        z = np.load(static); s.buf(0, z['nodes']); s.buf(1, z['tris']); s.buf(2, z['ix']); s.buf(3, z['v']); s.nv = len(z['v']); s.mb, s.emk = matbuf(); s.buf(10, s.mb)
        A = np.load('tex/color.npy', mmap_mode='r'); s.texc = c.texture_array((1024, 1024, len(A)), 4, A.tobytes()); s.texc.build_mipmaps(); A = np.load('tex/normal.npy', mmap_mode='r'); s.texn = c.texture_array((1024, 1024, len(A)), 4, A.tobytes()); s.texn.build_mipmaps()
        for x in (s.texc, s.texn): x.filter = (moderngl.LINEAR_MIPMAP_LINEAR, moderngl.LINEAR); x.repeat_x = x.repeat_y = True
        s.dyn, s.parts = {}, [[], [], [], []]; s.off = [0, 0, 0]; s.assets(assets); s.dirty = True
        s.acc = c.texture((W, H), 4, dtype='f4'); s.acc.filter = (moderngl.LINEAR, moderngl.LINEAR); s.acc.repeat_x = s.acc.repeat_y = False; s.gA, s.gN, s.d1, s.d2 = (c.texture((W, H), 4, dtype='f4') for _ in range(4)); s.out = c.texture((W, H), 4, dtype='f1'); s.lamp = c.texture_array((512, 512, 6), 4, dtype='f2'); s.lamp.filter = (moderngl.LINEAR, moderngl.LINEAR); s.lamp.repeat_x = s.lamp.repeat_y = False; s.mips = [[c.texture((max(W >> i, 1), max(H >> i, 1)), 4, dtype='f2') for i in range(1, 8)] for _ in (0, 1)]
        for L in s.mips:
            for x in L: x.filter = (moderngl.LINEAR, moderngl.LINEAR); x.repeat_x = x.repeat_y = False
        s.P = {}; s.vis = None
        if light and os.path.exists(light):
            L = np.load(light, mmap_mode='r'); s.lit = c.buffer(L.tobytes()); s.now = c.buffer(reserve=s.nv * 4); s.own = c.buffer(np.pad(z['own'], (0, -len(z['own']) % 4)).tobytes()); s.visb = c.buffer(np.load('data/vis.npy').astype('f4').tobytes()); q = np.load(probes); s.PN, s.PS = int(q['n']), float(q['s']); s.plit = c.buffer(q['lit'].tobytes()); s.pnow = c.buffer(reserve=s.PN ** 3 * 24); s.pown = c.buffer(np.pad(q['own'], (0, -len(q['own']) % 4)).tobytes()); s.pok = c.buffer(q['ok'].astype('f4').tobytes())
    def buf(s, k, a): a = np.ascontiguousarray(a); s.b[k] = s.c.buffer(a.tobytes()); s.b[k].bind_to_storage_buffer(k)
    def prog(s, n, com=True):
        if n not in s.P: s.P[n] = s.c.compute_shader(s.src(n) if com else open(f'gl/{n}.glsl').read())
        return s.P[n]
    def set(s, p, **k):
        for a, b in k.items():
            if a in p: (p[a].write(np.asarray(b).tobytes()) if isinstance(b, np.ndarray) else setattr(p[a], 'value', b))
    # ---- moving things
    def add(s, name, d):
        if not isinstance(d, dict): d = d.done()
        n, t, ix, v = pack(d); o = s.off; oi = n.view('i4')
        for a in (0, 8): lf = oi[:, a + 7] > 0; oi[:, a + 3] += np.where(lf, o[1], o[0]).astype('i4')
        ix[:, :3] += o[2]; s.dyn[name] = (o[0], d['v'].min(0), d['v'].max(0)); s.off = [o[0] + len(n), o[1] + len(t), o[2] + len(v)]
        for l, a in zip(s.parts, (n, t, ix, v)): l.append(a)
        s.dirty = True
    def assets(s, on):
        c = s.c; n = len(ASSET); s.texa = c.texture_array((2048, 2048, n), 4); s.texm = c.texture_array((1024, 1024, n), 4); s.have = set()
        for i, a in enumerate(ASSET):
            f = f'assets/{a}.npz'
            if on and os.path.exists(f): z = np.load(f); s.texa.write(z['col'].tobytes(), viewport=(0, 0, i, 2048, 2048, 1)); s.texm.write(z['mr'].tobytes(), viewport=(0, 0, i, 1024, 1024, 1)); s.have.add(a)
        for x in (s.texa, s.texm): x.build_mipmaps(); x.filter = (moderngl.LINEAR_MIPMAP_LINEAR, moderngl.LINEAR); x.repeat_x = x.repeat_y = False
    def upload(s):
        for k, l in zip((6, 7, 8, 9), s.parts): s.buf(k, np.concatenate(l) if l else np.zeros((1, 16), 'f4'))
        s.dirty = False
    def place(s, I):
        """I: list of (name, 4x4 matrix, flags, emission level, tint), or what packi() made of it"""
        if s.dirty: s.upload()
        tn, b = I if isinstance(I, tuple) else packi(I, s.dyn); s.n = len(b)
        for k, a in ((4, tn), (5, b)):
            a = np.ascontiguousarray(a).tobytes()
            if k in s.b and s.b[k].size >= len(a): s.b[k].write(a)
            else: s.b[k] = s.c.buffer(a, dynamic=True) if len(a) > 65536 else s.c.buffer(a + bytes(65536 - len(a)), dynamic=True)
            s.b[k].bind_to_storage_buffer(k)
    # ---- one picture. cam(i) -> (pos, right, up, forward), things(i) -> list for place(), i = sample 0..spp-1
    def frame(s, cam, things, lv, spp=16, f=0, time_=0., clock=360., lamp=1., always=1., lampI=5200., fov=78., expo=1., fade=1., fog=.0035, fogc=(.012, .009, .007), wb=(1., 1., 1.), grain=.022, rings=None, aperture=0., focus=6., ball=6., raw=False, still=False, lf=None, keys=None, group=1):
        c = s.c; lf = np.ones(7, 'f4') if lf is None else np.asarray(lf, 'f4'); ky = np.zeros((4, 4), 'f4'); ky[:len(keys or [])] = np.asarray(keys, 'f4').reshape(-1, 4) if keys else 0; L = np.ones(28, 'f4'); L[:len(lv)] = lv; p = s.prog('collapse'); s.set(p, lv=L, lf=lf, lampL=lamp, alwaysL=always)
        for own, lit, now, n in ((s.own, s.lit, s.now, s.nv), (s.pown, s.plit, s.pnow, s.PN ** 3 * 6)): own.bind_to_storage_buffer(11); lit.bind_to_storage_buffer(13); now.bind_to_storage_buffer(15); r = 256 * 200; s.set(p, count=n, row=r); p.run(200, (n + r - 1) // r)
        c.memory_barrier(); s.now.bind_to_storage_buffer(11); s.visb.bind_to_storage_buffer(12); s.pnow.bind_to_storage_buffer(13); s.pok.bind_to_storage_buffer(14)
        for i, x in enumerate((s.texc, s.texn, s.texa, s.texm, s.lamp)): x.use(i)
        W, H = s.W, s.H; q = s.prog('render'); u = dict(lf=lf, keyq=ky, texc=0, texn=1, texa=2, texm=3, lampmap=4, lampI=lampI); s.set(q, **u, res=(W, H), frame=f, tanx=float(np.tan(np.radians(fov / 2))), lampL=lamp, alwaysL=always, clockS=float(clock), fogk=fog, ballR=ball, aperture=aperture, focus=focus, lv=L, fogc=tuple(fogc), emk=s.emk, PN=s.PN, PS=s.PS, rings=np.zeros((8, 4), 'f4') if rings is None else np.asarray(rings, 'f4'))
        for i in range(spp):
            if i == 0 or not still and i % group == 0: s.place(things(i))
            if i == 0: m = s.prog('lampmap'); s.set(m, **u); s.set(m, time=time_, rays=20, ninst=s.n); s.lamp.bind_to_image(0, read=False, write=True); m.run(64, 64, 6); c.memory_barrier(); s.acc.bind_to_image(0, read=True, write=True); s.gA.bind_to_image(1, read=True, write=True); s.gN.bind_to_image(2, read=True, write=True)
            P, x, y, z = cam(i); s.set(q, cp=tuple(map(float, P)), cx=tuple(map(float, x)), cy=tuple(map(float, y)), cz=tuple(map(float, z)), samp=i, ninst=s.n, time=float(time_)); q.run((W + 7) // 8, (H + 7) // 8); c.memory_barrier()
            if i % 4 == 3: c.finish()
        a = s.acc; return s.post(spp, expo, f, fade, wb, grain, raw)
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
