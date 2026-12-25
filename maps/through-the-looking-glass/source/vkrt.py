"""vkrt.py: Scene(W, H): the whole house of mirrors on the ray tracing cores of the graphics card. submit / fetch / frame"""
import os, numpy as np, pk
from vk import *
from vk import L as VL
os.chdir(HERE)
def aff34(M): return np.asarray(M, 'f8')[..., :3, :4]
class Scene:
    NS, NG, MAXS, NF = 2, int(os.environ.get('GROUPS_', '4')), 64, 1400               # pictures under way, moments of a picture, samples, rows of the table F
    def __init__(s, W=1920, H=1080, light=True, picture=True, rooms=None):
        s.W, s.H = W, H; s.v = v = VK(); z = np.load('data/scene.npz', allow_pickle=True); s.mesh = z['mesh'].item(); s.names = list(s.mesh); s.nl = int(z['nl']); tr = z['tris']; pos = np.zeros((len(tr) * 3, 3), 'f4'); pos[0::3] = tr[:, :3]; pos[1::3] = tr[:, :3] + tr[:, 4:7]; pos[2::3] = tr[:, :3] + tr[:, 8:11]; pb = v.buffer(pos.nbytes, pos); s.trees = {}
        for n, (t0, nt, ns, v0, nv, lo, hi) in s.mesh.items():
            g = ffi.new('XGeom[]', 2); rg = ffi.new('XRange[]', 2); ct = ffi.new('uint32_t[]', 2)
            for k, (q, m, f) in enumerate(((t0, ns, 1), (t0 + ns, nt - ns, 2))): t = g[k]; t.sType = 1000150006; t.geometryType = 0; t.flags = f; t.geometry.triangles.sType = 1000150005; t.geometry.triangles.vertexFormat = 106; t.geometry.triangles.vertexData.deviceAddress = pb.a + q * 36; t.geometry.triangles.vertexStride = 12; t.geometry.triangles.maxVertex = max(m * 3 - 1, 0); t.geometry.triangles.indexType = 1000165000; rg[k].primitiveCount = m; ct[k] = m
            b = ffi.new('XBuild*'); b.sType = 1000150000; b.type = 1; b.flags = 4; b.geometryCount = 2; b.pGeometries = g; s.trees[n] = v.tree(b, ct, rg)
        v.free(pb); s.b = {1: v.buffer(tr.nbytes, tr), 2: v.buffer(z['ix'].nbytes, z['ix']), 3: v.buffer(z['v'].nbytes, z['v'])}; m = pk.matbuf(); s.b[8] = v.buffer(m.nbytes, m); LAY = int(os.environ.get('LAYER', 2048)); A = {f: np.load(f'tex/{f}.npy', mmap_mode='r') for f in ('color', 'normal', 'asset')}; s.tex = [v.texture(np.ascontiguousarray(a[:, ::(k := a.shape[1] // LAY if f != 'asset' else 1), ::k]), f != 'asset') for f, a in A.items()]
        Lt = np.zeros(max(s.nl, 1) * 2, 'u4'); f = 'data/lit.npy'; s.haslight = light and os.path.exists(f) and np.load(f, mmap_mode='r').shape == Lt.shape; s.off = z['off']
        if s.haslight: Lt[:] = np.load(f)
        s.b[9] = v.buffer(Lt.nbytes, Lt); s.F0 = z['F'].astype('f4').copy(); s.lampn = z['lampn'].item(); s.st = dict(mesh=z['sm'], M=z['sM'], em=z['sem'], tint=z['stint'], flag=z['sflag'], room=z['sroom'], off=z['soff'])
        if rooms is not None: k = np.isin(s.st['room'], rooms); s.st = {a: b[k] for a, b in s.st.items()}
        r = s.records(**s.st); s.stat = r[0]; s.b[5] = v.buffer(max(r[0].nbytes, 80), r[0]); s.nstat = len(r[0]); s.inst = r[1]; s.MAXM = 900; s.MAXI = s.nstat + s.MAXM; s.b[7] = v.buffer(80); s.P = {}; s.common = open('gl/common.glsl', encoding='utf-8').read(); s.slots = []; s.turn = 0; s.ub0 = v.buffer(s.NF * 16, host=True); s.ub0.np[:s.F0.nbytes] = s.F0.view('u1').ravel(); s.b[19] = s.ub0
        if picture: s.ready()
    def records(s, mesh, M, em, tint, flag, room, off, moving=False):
        """things -> rows for the shader, entries for the top tree. flags: 2 casts no shadow, 4 not seen by the camera itself"""
        n = len(mesh); M = aff34(M); inv = np.linalg.inv(M[:, :, :3]); rec = np.zeros((n, 20), 'f4'); rec[:, :12] = np.concatenate([inv, -np.einsum('nij,nj->ni', inv, M[:, :, 3])[..., None]], 2).reshape(n, 12); bi = rec.view('i4'); q = np.array([s.mesh[s.names[i]][:5] for i in mesh]); bi[:, 12] = q[:, 0]; bi[:, 13] = q[:, 2]; bi[:, 14] = off; bi[:, 15] = room; rec[:, 16] = em; rec[:, 17:20] = tint
        fl = np.asarray(flag); mask = 2 | np.where(fl & 4, 0, 1) | np.where(fl & 2, 0, 4) | (0 if moving else 8); a = np.zeros(n, np.dtype([('m', 'f4', (3, 4)), ('id', 'u4'), ('sb', 'u4'), ('ad', 'u8')])); a['m'] = M; a['id'] = np.arange(n, dtype='u4') | ((1 << 23) if moving else 0) | (mask.astype('u4') << 24); a['sb'] = 1 << 24; a['ad'] = [s.trees[s.names[i]].addr for i in mesh]; return rec, a
    def moving(s, T):
        """[(mesh, matrix, room, emission, tint, flags)] -> rows, entries"""
        if not T: return np.zeros((0, 20), 'f4'), s.inst[:0]
        return s.records([s.names.index(t[0]) for t in T], np.array([t[1] for t in T]), [t[3] if len(t) > 3 else 1. for t in T], np.array([t[4] if len(t) > 4 else (1, 1, 1) for t in T], 'f4'), np.array([t[5] if len(t) > 5 else 0 for t in T]), [t[2] for t in T], -1, True)
    def toptree(s, n, ib, top=None):
        g = ffi.new('XGeom*'); g.sType = 1000150006; g.geometryType = 2; g.geometry.instances.sType = 1000150004; g.geometry.instances.data.deviceAddress = ib.a; b = ffi.new('XBuild*'); b.sType = 1000150000; b.type = 0; b.flags = 4; b.geometryCount = 1; b.pGeometries = g; rg = ffi.new('XRange*'); rg.primitiveCount = n
        if top is None: return s.v.tree(b, ffi.new('uint32_t*', s.MAXI), rg)
        s.v.tree(b, None, rg, top, True); return (g, b, rg, s.v.keep)
    def program(s, n, binds, sets=1):
        if n not in s.P: t, tab, k = convert(s.common, open(f'gl/{n}.glsl', encoding='utf-8').read(), None); s.P[n] = s.v.program(t, tab, k, n, binds, s.tex, sets); s.P[n].n = k; [s.v.bind(s.P[n], b, s.b[b], j) for b in (1, 2, 3, 5, 7, 8, 9, 19) for j in range(sets)]
        return s.P[n]
    BIND = {**{b: 's' for b in (1, 2, 3, 5, 7, 8, 9, 18, 19)}, 17: 'a', 30: 't', 31: 't', 32: 't'}
    def ready(s):
        v = s.v; W, H = s.W, s.H; q = s.program('render', {**s.BIND, 20: 's', 21: 's', 22: 's'}, s.NS * s.NG); n = W * H * 16; s.GB = [v.buffer(n) for _ in range(5)]; s.PY = v.buffer(n); s.O8 = v.buffer(W * H * 4); f = s.fin = v.program(open('gl/finish.comp', encoding='utf-8').read(), {}, 4, 'finish', {b: 's' for b in (18, 20, 21, 22, 23, 24, 25, 26)}, [], s.NS); ib = v.buffer(s.MAXI * 64, host=True); ib.np[:s.inst.nbytes] = s.inst.view('u1').ravel(); s.tops = [s.toptree(s.nstat, ib) for _ in range(s.NG)]; nc = s.MAXS + 2
        for k in range(s.NS):
            x = Buf(); x.ub = v.buffer(max(q.n, 4) * 16 * (s.MAXS + 1), host=True); x.F = v.buffer(s.NF * 16, host=True); x.ib = [v.buffer(s.MAXI * 64, host=True) for _ in range(s.NG)]; x.mi = [v.buffer(s.MAXM * 80, host=True) for _ in range(s.NG)]; x.out = v.buffer(W * H * 4, host=True); x.cb = ffi.new('VkCommandBuffer[]', nc); ck(VL.vkAllocateCommandBuffers(v.d, ffi.new('VkCommandBufferAllocateInfo*', dict(sType=40, commandPool=v.pool, level=0, commandBufferCount=nc)), x.cb)); x.pf = ffi.new('VkFence*'); ck(VL.vkCreateFence(v.d, ffi.new('VkFenceCreateInfo*', dict(sType=8)), ffi.NULL, x.pf)); x.busy = False; x.k = k; s.slots.append(x)
            for b in x.ib: b.np[:s.inst.nbytes] = s.inst.view('u1').ravel()
            for g in range(s.NG): j = k * s.NG + g; v.bind(q, 18, x.ub, j); v.bind(q, 7, x.mi[g], j); v.bind(q, 19, x.F, j); v.bind(q, 17, s.tops[g], j); [v.bind(q, 20 + i, s.GB[i], j) for i in range(3)]
            v.bind(f, 18, x.ub, k); [v.bind(f, 20 + i, s.GB[i], k) for i in range(5)]; v.bind(f, 25, s.PY, k); v.bind(f, 26, s.O8, k)
    def submit(s, cams, things, tm, F=None, spp=8, f=0, tan=.75, win=0., room=0, turned=0, veil=0., cutaway=0., expo=1., fade=1., wb=(1., 1., 1.), grain=.018, aperture=0., focus=6., glow=.10, sat=1.05, only=None):
        """cams: a camera for every sample (place, right, up, forward) or (…, room, turned, tan, win); things: lists for the moments (or what moving() made of them), tm: film time of each moment"""
        v = s.v; W, H = s.W, s.H; q = s.P['render']; x = s.slots[s.turn]; s.turn = (s.turn + 1) % s.NS; assert not x.busy; keep = []; N = q.n; old = v.cb; NM = len(things); group = -(-spp // NM); Fb = s.F0 if F is None else np.asarray(F, 'f4'); x.F.np[:Fb.nbytes] = Fb.view('u1').ravel()
        v.set(q, res=(W, H), tile=(0, 0), frame=int(f), aperture=float(aperture), focus=float(focus), veil=float(veil), cutaway=float(cutaway)); v.cb = x.cb[0]; VL.vkBeginCommandBuffer(v.cb, v.bi); v.barrier(); U = x.ub.np
        for g in range(NM):
            rec, a = things[g] if isinstance(things[g], tuple) else s.moving(things[g]); assert len(a) <= s.MAXM; o = s.nstat * 64; x.ib[g].np[o:o + a.nbytes] = a.view('u1').ravel(); x.mi[g].np[:rec.nbytes] = rec.view('u1').ravel(); keep.append(s.toptree(s.nstat + len(a), x.ib[g], s.tops[g]))
        VL.vkEndCommandBuffer(v.cb)
        for i in range(spp): c = cams[i % len(cams)]; rm, tu, ta, wi = c[4:8] if len(c) > 4 else (room, turned, tan, win); v.set(q, time=float(tm[min(i // group, NM - 1)]), cp=c[0], cx=c[1], cy=c[2], cz=c[3], room0=int(rm), turned=int(tu), tanx=float(ta), win=float(wi), samp=i); U[i * N * 16:(i + 1) * N * 16] = q.U.view('u1').ravel(); v.cb = x.cb[1 + i]; VL.vkBeginCommandBuffer(v.cb, v.bi); v.go(q, (W + 7) // 8, (H + 7) // 8, x.k * s.NG + min(i // group, NM - 1), (i * N, 0, 0, 0)); VL.vkEndCommandBuffer(v.cb)
        w = np.zeros((4, 4), 'f4'); w[0] = W, H, spp, expo; w[1] = f % 1000, fade, grain, glow; w[2, :3] = wb; w[2, 3] = sat; at = s.MAXS * N * 16; U[at:at + 64] = w.view('u1').ravel(); P = s.fin; v.cb = x.cb[1 + spp]; VL.vkBeginCommandBuffer(v.cb, v.bi); g8 = lambda a, b: ((a + 7) // 8, (b + 7) // 8); BA = s.MAXS * N
        for i in range(3): v.go(P, *g8(W, H), x.k, (0, i, BA, 0))
        for i in range(1, 8): v.go(P, *g8(max(W >> i, 1), max(H >> i, 1)), x.k, (1, i, BA, 0))
        for i in range(6, 0, -1): v.go(P, *g8(max(W >> i, 1), max(H >> i, 1)), x.k, (2, i, BA, 0))
        v.go(P, *g8(W, H), x.k, (3, 0, BA, 0)); VL.vkCmdCopyBuffer(v.cb, s.O8.b, x.out.b, 1, ffi.new('VkBufferCopy*', (0, 0, W * H * 4))); v.barrier(); VL.vkEndCommandBuffer(v.cb); v.cb = old
        for i in range(spp + 2): ck(VL.vkQueueSubmit(v.q, 1, ffi.new('VkSubmitInfo*', dict(sType=4, commandBufferCount=1, pCommandBuffers=x.cb + i)), x.pf[0] if i == spp + 1 else ffi.NULL))
        x.busy = True; x.keep = keep; return x
    def fetch(s, x): ck(VL.vkWaitForFences(s.v.d, 1, x.pf, 1, 120 * 10 ** 9)); VL.vkResetFences(s.v.d, 1, x.pf); x.busy = False; return x.out.np.reshape(s.H, s.W, 4)[..., :3].copy()
    def frame(s, *a, **k): return s.fetch(s.submit(*a, **k))
    def raw(s, spp): return np.frombuffer(s.v.read(s.GB[0]).tobytes(), 'f4').reshape(s.H, s.W, 4)[::-1, :, :3] / spp
    def gdist(s, spp): return s.v.read(s.GB[2]).view('f4').reshape(s.H, s.W, 4)[..., 3] / spp
