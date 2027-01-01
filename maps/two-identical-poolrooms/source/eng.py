"""eng.py: the renderer. Scene(W, H).frame(cam, things, st, spp=...) -> uint8 picture. cam(i) -> place, right, up, forward; things(g) -> [(name, matrix, tint, cell, light or None, level)] for moment g; st: what gates.State.full() gives"""
import os, numpy as np, vkcore; from vkcore import VK, Buf, ffi, L, ck, HERE
import mats, gates; from dim import N as NR, ID, cell_at
NOL = 2147483647; MAXM = 2600
def matbuf():
    b = np.zeros((len(mats.NAMES), 16), 'f4')
    for i, n in enumerate(mats.NAMES): q = mats.M[n]; b[i] = [q['tex'], q['nrm'], q['s'], q['rough'], q['f0'], q['refl'], q['metal'], q['g'], *q['c'], q['asset'], *q['emis'], mats.EMK.get(n, 1.)]
    return b
def look(p, t, up=(0, 0, 1)): p, t, up = (np.asarray(q, float) for q in (p, t, up)); z = t - p; z /= np.linalg.norm(z); x = np.cross(z, up); x /= np.linalg.norm(x); return p, x, np.cross(x, z), z
class Scene:
    NS, NG, MAXS = 2, int(os.environ.get('GROUPS_', '4')), 64
    def __init__(s, W=1920, H=1080, light=True):
        s.W, s.H = W, H; s.v = v = VK(); os.chdir(HERE); z = np.load('data/scene.npz', allow_pickle=True); s.me, s.of, s.sets = z['me'].item(), z['of'].item(), z['sets']; s.leaf = z['leaf'].item(); q0 = z['stat'].item(); tr = z['tr']; s.names = list(s.me); s.id = {n: i for i, n in enumerate(s.names)}; s.pts = z['pts']; pos = np.zeros((len(tr) * 3, 3), 'f4'); pos[0::3] = tr[:, :3]; pos[1::3] = tr[:, :3] + tr[:, 4:7]; pos[2::3] = tr[:, :3] + tr[:, 8:11]; pb = v.buffer(pos.nbytes, pos); s.addr = np.zeros(len(s.names), 'u8'); s.keep = []
        for i, n in enumerate(s.names):
            a, no, k = s.me[n][:3]; g = ffi.new('XGeom[]', 2); rg = ffi.new('XRange[]', 2); ct = ffi.new('uint32_t[]', 2)
            for j, (q, m, f) in enumerate(((a, no, 1), (a + no, k - no, 2))): t = g[j]; t.sType = 1000150006; t.geometryType = 0; t.flags = f; T = t.geometry.triangles; T.sType = 1000150005; T.vertexFormat = 106; T.vertexData.deviceAddress = pb.a + q * 36; T.vertexStride = 12; T.maxVertex = max(m * 3 - 1, 0); T.indexType = 1000165000; rg[j].primitiveCount = m; ct[j] = m
            b = ffi.new('XBuild*'); b.sType = 1000150000; b.type = 1; b.flags = 4; b.geometryCount = 2; b.pGeometries = g; o = v.tree(b, ct, rg); s.keep.append(o); s.addr[i] = o.addr
        v.free(pb); s.first = np.array([s.me[n][0] for n in s.names], 'i4'); s.solid = np.array([s.me[n][1] for n in s.names], 'i4'); s.b = {1: v.buffer(tr.nbytes, tr), 2: v.buffer(z['ix'].nbytes, z['ix']), 3: v.buffer(z['v'].nbytes, z['v']), 6: v.buffer(z['lamps'].nbytes, z['lamps'])}; m = matbuf(); s.b[8] = v.buffer(m.nbytes, m); s.lr = z['lr']
        s.tex = [v.texture(np.load(f'tex/{f}.npy'), f != 'asset') for f in ('color', 'normal', 'asset')]; nl = len(s.pts); Lt = np.zeros(nl * 4, 'u4'); f = 'data/lit.npy'
        if light and os.path.exists(f): e = np.load(f); Lt[:] = e if len(e) == len(Lt) else 0; print('light does not fit') if len(e) != len(Lt) else None
        s.b[9] = v.buffer(Lt.nbytes, Lt); s.stat = s.records(q0['k'], q0['M'], np.ones((len(q0['k']), 3)), q0['c'], q0['o'], q0['f']); s.nst = len(q0['k']); s.names_leaf = {(s.names[k], int(c)): (int(o), M) for k, M, c, o in zip(s.leaf['k'], s.leaf['M'], s.leaf['c'], s.leaf['o'])}; s.b[5] = v.buffer(s.stat[0].nbytes, s.stat[0]); s.MAXI = s.nst + MAXM; s.b[7] = v.buffer(64); s.P = {}; s.slots = []; s.turn = 0
        s.fill = lambda t: __import__('re').sub(r'\b(NR|NL|NP|STAR|VOID)\b', lambda m: str(dict(NR=NR, NL=len(s.lr), NP=gates.NP, STAR=ID['star'], VOID=ID['void'])[m.group(1)]), t); s.common = s.fill(open('gl/common.glsl', encoding='utf-8').read().replace('#define NR 25\n', '')); s.src = lambda n: s.fill(open(f'gl/{n}.glsl', encoding='utf-8').read())
    def records(s, k, M, tint, room, off=None, small=None, em=None):
        n = len(k); b = np.zeros((n, 20), 'f4'); iv = np.linalg.inv(M); b[:, :12] = iv[:, :3].reshape(n, 12); bi = b.view('i4'); bi[:, 12] = s.first[k]; bi[:, 13] = s.solid[k]; bi[:, 14] = NOL if off is None else off; bi[:, 15] = 0 if small is None else small; b[:, 16] = 1. if em is None else em; b[:, 17:20] = tint; return b, M[:, :3].astype('f4'), s.addr[k], np.asarray(room, 'u4')
    def moving(s, T):
        """loose things: (name, matrix, tint, cell[, light[, level]]); light: offset, or None"""
        if not len(T): return None
        assert len(T) <= MAXM, len(T); g = lambda i, d: [q[i] if len(q) > i and q[i] is not None else d for q in T]; return s.records(np.array([s.id[q[0]] for q in T]), np.array([q[1] for q in T], float), np.array([q[2] if q[2] is not None else (1, 1, 1) for q in T], float), np.array([ID[q[3]] if isinstance(q[3], str) else q[3] for q in T]), np.array(g(4, NOL)), None, np.array(g(5, 1.), float))
    def world(s, mv, ib, mask_mv=1 | 2 | 8):
        dt = np.dtype([('m', 'f4', (3, 4)), ('id', 'u4'), ('sb', 'u4'), ('ad', 'u8')]); out = []
        for q, f, mask in ((s.stat, 0, 1 | 2 | 4), (mv, 1, mask_mv)):
            if q is None: continue
            a = np.zeros(len(q[0]), dt); a['m'] = q[1]; a['id'] = np.arange(len(a), dtype='u4') | (f << 23) | (mask << 24); a['sb'] = q[3] | (1 << 24); a['ad'] = q[2]; out.append(a)
        a = np.concatenate(out); ib.np[:a.nbytes] = a.view('u1').ravel(); return len(a)
    def toptree(s, n, ib, top=None):
        g = ffi.new('XGeom*'); g.sType = 1000150006; g.geometryType = 2; g.geometry.instances.sType = 1000150004; g.geometry.instances.data.deviceAddress = ib.a; b = ffi.new('XBuild*'); b.sType = 1000150000; b.type = 0; b.flags = 4; b.geometryCount = 1; b.pGeometries = g; rg = ffi.new('XRange*'); rg.primitiveCount = n
        if top is None: return s.v.tree(b, ffi.new('uint32_t*', s.MAXI), rg)
        s.v.tree(b, None, rg, top, True); return g, b, rg, s.v.keep
    def program(s, n, binds, sets=1):
        if n not in s.P: t, tab, k = vkcore.convert(s.common, s.src(n), None); s.P[n] = s.v.program(t, tab, k, n, binds, s.tex, sets); s.P[n].n = k; [s.v.bind(s.P[n], b, s.b[b], j) for b in (1, 2, 3, 5, 6, 7, 8, 9) for j in range(sets)]
        return s.P[n]
    BINDS = {**{b: 's' for b in (1, 2, 3, 5, 6, 7, 8, 9, 18)}, 17: 'a', 30: 't', 31: 't', 32: 't'}
    def ready(s):
        v = s.v; W, H = s.W, s.H; q = s.program('render', {**s.BINDS, 20: 's', 21: 's', 22: 's', 23: 's'}, s.NS * s.NG); n = W * H * 16; s.GB = [v.buffer(n) for _ in range(6)]; s.PY = v.buffer(n); s.O8 = v.buffer(W * H * 4); f = s.fin = v.program(open('gl/finish.comp', encoding='utf-8').read(), {}, 4, 'finish', {b: 's' for b in (18, 20, 21, 22, 23, 24, 25, 26, 27)}, [], s.NS)
        ib = v.buffer(s.MAXI * 64, host=True); m = s.world(None, ib); s.tops = [s.toptree(m, ib) for _ in range(s.NG)]; nc = s.MAXS + 2
        for k in range(s.NS):
            x = Buf(); x.ub = v.buffer(max(q.n, 4) * 16 * (s.MAXS + 1), host=True); x.ib = [v.buffer(s.MAXI * 64, host=True) for _ in range(s.NG)]; x.mi = [v.buffer(MAXM * 80, host=True) for _ in range(s.NG)]; x.out = v.buffer(W * H * 4, host=True); x.cb = ffi.new('VkCommandBuffer[]', nc); ck(L.vkAllocateCommandBuffers(v.d, ffi.new('VkCommandBufferAllocateInfo*', dict(sType=40, commandPool=v.pool, level=0, commandBufferCount=nc)), x.cb)); x.pf = ffi.new('VkFence*'); ck(L.vkCreateFence(v.d, ffi.new('VkFenceCreateInfo*', dict(sType=8)), ffi.NULL, x.pf)); x.busy = False; x.k = k; s.slots.append(x)
            for g in range(s.NG): j = k * s.NG + g; v.bind(q, 18, x.ub, j); v.bind(q, 7, x.mi[g], j); v.bind(q, 17, s.tops[g], j); [v.bind(q, 20 + i, s.GB[i], j) for i in range(3)]; v.bind(q, 23, s.GB[5], j)
            v.bind(f, 18, x.ub, k); [v.bind(f, 20 + i, s.GB[i], k) for i in range(5)]; v.bind(f, 25, s.PY, k); v.bind(f, 27, s.GB[5], k); v.bind(f, 26, s.O8, k)
    def submit(s, cam, things, st, spp=8, f=0, tm=None, fov=74., expo=1., fade=1., wb=(1., 1., 1.), grain=.016, aperture=0., focus=6., glow=.10, sat=1.06, still=False, run=(0, 0, 0, 0)):
        if not s.slots: s.ready()
        v = s.v; W, H = s.W, s.H; q = s.P['render']; x = s.slots[s.turn]; s.turn = (s.turn + 1) % s.NS; assert not x.busy; tm = tm or (lambda i: 0.); keep = []; N = q.n; old = v.cb; lr = np.zeros((len(s.lr), 4), 'i4'); lr[:, :2] = s.lr
        v.set(q, res=(W, H), frame=int(f), tanx=float(np.tan(np.radians(fov / 2))), aperture=float(aperture), focus=float(focus), lr=lr, nsp=spp, **st)
        v.cb = x.cb[0]; L.vkBeginCommandBuffer(v.cb, v.bi); v.barrier(); group = spp if still else -(-spp // s.NG); gi = -1; U = x.ub.np
        for i in range(spp):
            if i % group == 0:
                gi += 1; T = things(gi); mv = s.moving(T); m = s.world(mv, x.ib[gi])
                if mv is not None: x.mi[gi].np[:mv[0].nbytes] = mv[0].view('u1').ravel()
                keep.append(s.toptree(m, x.ib[gi], s.tops[gi]))
            P, a, b, c = cam(i); v.set(q, cp=P, cx=a, cy=b, cz=c, samp=i, time=float(tm(i)), cell=cell_at(P)); U[i * N * 16:(i + 1) * N * 16] = q.U.view('u1').ravel()
        L.vkEndCommandBuffer(v.cb)
        for i in range(spp): v.cb = x.cb[1 + i]; L.vkBeginCommandBuffer(v.cb, v.bi); v.go(q, (W + 7) // 8, (H + 7) // 8, x.k * s.NG + i // group, (i * N, 0, 0, 0)); L.vkEndCommandBuffer(v.cb)
        w = np.zeros((5, 4), 'f4'); w[3] = run; w[4, 0] = np.tan(np.radians(fov / 2)); w[0] = W, H, spp, expo; w[1] = f % 1000, fade, grain, glow; w[2, :3] = wb; w[2, 3] = sat; at = s.MAXS * N * 16; U[at:at + 80] = w.view('u1').ravel(); F = s.fin; v.cb = x.cb[1 + spp]; L.vkBeginCommandBuffer(v.cb, v.bi); g8 = lambda a, b: ((a + 7) // 8, (b + 7) // 8); BA = s.MAXS * N
        for i in range(5 if run[3] > 0 else 3): v.go(F, *g8(W, H), x.k, (0, i, BA, 0))
        for i in range(1, 8): v.go(F, *g8(max(W >> i, 1), max(H >> i, 1)), x.k, (1, i, BA, 0))
        for i in range(6, 0, -1): v.go(F, *g8(max(W >> i, 1), max(H >> i, 1)), x.k, (2, i, BA, 0))
        v.go(F, *g8(W, H), x.k, (3, 0, BA, 0)); L.vkCmdCopyBuffer(v.cb, s.O8.b, x.out.b, 1, ffi.new('VkBufferCopy*', (0, 0, W * H * 4))); v.barrier(); L.vkEndCommandBuffer(v.cb); v.cb = old
        for i in range(spp + 2): ck(L.vkQueueSubmit(v.q, 1, ffi.new('VkSubmitInfo*', dict(sType=4, commandBufferCount=1, pCommandBuffers=x.cb + i)), x.pf[0] if i == spp + 1 else ffi.NULL))
        x.busy = True; x.keep = keep; return x
    def fetch(s, x): ck(L.vkWaitForFences(s.v.d, 1, x.pf, 1, 120 * 10 ** 9)); L.vkResetFences(s.v.d, 1, x.pf); x.busy = False; return x.out.np.reshape(s.H, s.W, 4)[..., :3].copy()
    def frame(s, *a, **k): return s.fetch(s.submit(*a, **k))
