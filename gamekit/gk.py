"""Turns a procedural Blender scene into a game map: tiling textures, a second UV set with baked light,
light per vertex for small things, plain collision, glTF."""
import bpy, bmesh, sys, os, math, json, time, numpy as np
from mathutils import Matrix, Vector
from mathutils.bvhtree import BVHTree
sc = None
def log(*a): print('GK', *a, flush=True)
base = lambda n: n.rsplit('.', 1)[0] if n[-4:-3] == '.' and n[-3:].isdigit() else n

# ------------------------------------------------------------------ the scene
def load(cfg):
    """run the scene script of a map"""
    global sc
    import bl
    plain = bl.boxes
    def boxes(name, bs, *a, **k): return plain(name, apart(bs), *a, **k)
    bl.boxes = boxes; ns = {'__file__': cfg.SRC, '__name__': 'scene'}; exec(compile(open(cfg.SRC, encoding='utf8').read(), cfg.SRC, 'exec'), ns); sc = bpy.context.scene
    if hasattr(cfg, 'pose'): cfg.pose(ns)
    bpy.context.view_layer.update(); return ns

def apart(bs, e=.0007):
    """boxes that run into each other and share a plane flicker: the later one is cut short where the earlier one covers its end, or else draws back a little"""
    B = np.array([[min(b[i], b[i + 3]) for i in range(3)] + [max(b[i], b[i + 3]) for i in range(3)] for b in bs], float).reshape(-1, 6)
    for j in range(1, len(B)):
        for i in np.where(((np.minimum(B[:j, 3:], B[j, 3:]) - np.maximum(B[:j, :3], B[j, :3])) > 1e-4).all(1))[0]:
            same = [q for q in range(3) if abs(B[i, q] - B[j, q]) < 2e-4 or abs(B[i, q + 3] - B[j, q + 3]) < 2e-4]
            if not same: continue
            cut = False
            for q in np.argsort(B[j, :3] - B[j, 3:]):
                if any(B[i, r] > B[j, r] + .003 or B[i, r + 3] < B[j, r + 3] - .003 for r in range(3) if r != q): continue
                if B[i, q] <= B[j, q] + .003 and B[i, q + 3] < B[j, q + 3]: B[j, q] = B[i, q + 3]; cut = True; break
                if B[i, q + 3] >= B[j, q + 3] - .003 and B[i, q] > B[j, q]: B[j, q + 3] = B[i, q]; cut = True; break
            if cut: continue
            for q in range(3):
                if abs(B[i, q] - B[j, q]) < 2e-4: B[j, q] += e
                if abs(B[i, q + 3] - B[j, q + 3]) < 2e-4: B[j, q + 3] -= e
    return [tuple(b) for b in B.tolist()]

def engine(spp, dev='CPU', world=((0, 0, 0), 0)):
    sc.render.engine = 'CYCLES'; cy = sc.cycles; cy.device = 'CPU'
    if dev != 'CPU':
        p = bpy.context.preferences.addons['cycles'].preferences; p.compute_device_type = 'OPTIX'; p.get_devices()
        for d in p.devices: d.use = d.type == 'OPTIX'
        cy.device = 'GPU'
    cy.samples = spp; cy.use_denoising = False; cy.use_adaptive_sampling = False; cy.max_bounces = 8; cy.diffuse_bounces = 6; cy.glossy_bounces = 1
    cy.caustics_reflective = cy.caustics_refractive = False; cy.sample_clamp_indirect = 8.; cy.use_light_tree = True
    w = sc.world or bpy.data.worlds.new('w'); sc.world = w; w.use_nodes = True; b = w.node_tree.nodes['Background']; b.inputs[0].default_value = (*world[0], 1); b.inputs[1].default_value = world[1]
    sc.render.bake.margin = 0; sc.render.bake.use_clear = False

# ------------------------------------------------------------------ materials
def bsdf(m): return next((n for n in m.node_tree.nodes if n.type == 'BSDF_PRINCIPLED'), None)
def kind(m):
    p = bsdf(m)
    if p is None: return 'glow'
    return 'tex' if any(p.inputs[k].links for k in ('Base Color', 'Roughness', 'Metallic', 'Normal', 'Emission Color', 'Emission Strength')) else 'flat'

def feed(m, what):
    """swap the surface for an emission that carries colour, or (1, roughness, metallic), or the glow; returns an undo"""
    t = m.node_tree; out = next(n for n in t.nodes if n.type == 'OUTPUT_MATERIAL' and n.inputs[0].links); src = out.inputs[0].links[0].from_socket; p = bsdf(m); em = t.nodes.new('ShaderNodeEmission'); extra = [em]
    def wire(sock, dst): t.links.new(sock.links[0].from_socket, dst) if sock.links else setattr(dst, 'default_value', tuple(sock.default_value) if dst.type == 'RGBA' else sock.default_value)
    if what == 'color': wire(p.inputs['Base Color'], em.inputs[0])
    elif what == 'glow': wire(p.inputs['Emission Strength'], em.inputs[1]); em.inputs[0].default_value = (1, 1, 1, 1)
    else:
        cc = t.nodes.new('ShaderNodeCombineColor'); extra.append(cc); cc.inputs[0].default_value = 1.
        wire(p.inputs['Roughness'], cc.inputs[1]); wire(p.inputs['Metallic'], cc.inputs[2]); t.links.new(cc.outputs[0], em.inputs[0])
    t.links.new(em.outputs[0], out.inputs[0])
    def undo(): t.links.new(src, out.inputs[0]); [t.nodes.remove(n) for n in extra]
    return undo

def plane(o, u, v, m):
    o, u, v = (np.array(q, float) for q in (o, u, v)); me = bpy.data.meshes.new('patch'); me.from_pydata([tuple(map(float, p)) for p in (o, o + u, o + u + v, o + v)], [], [(0, 1, 2, 3)])
    l = me.uv_layers.new(name='UVMap'); l.data.foreach_set('uv', [0, 0, 1, 0, 1, 1, 0, 1]); me.materials.append(m); ob = bpy.data.objects.new('patch', me); sc.collection.objects.link(ob); return ob

def bake_patch(p, m, w, h, what=('color', 'orm', 'normal'), spp=8):
    """float arrays (h, w, 3), row 0 at the bottom"""
    R = {}
    for q in what:
        im = bpy.data.images.new('bake', w, h, alpha=False, float_buffer=True, is_data=True); undo = feed(m, q) if q != 'normal' else None
        n = m.node_tree.nodes.new('ShaderNodeTexImage'); n.image = im; m.node_tree.nodes.active = n; pick(p); sc.cycles.samples = spp
        bpy.ops.object.bake(type='NORMAL' if q == 'normal' else 'EMIT', normal_space='TANGENT', margin=0)
        a = np.empty(w * h * 4, 'f4'); im.pixels.foreach_get(a); R[q] = a.reshape(h, w, 4)[..., :3].copy(); undo and undo(); m.node_tree.nodes.remove(n); bpy.data.images.remove(im)
    return R

def wrap(a, n, axis):
    """cross-fade the surplus beyond n back over the start, so the patch repeats"""
    a = np.moveaxis(a, axis, 0); m = a.shape[0] - n; k = np.linspace(0, 1, m + 2)[1:-1]; k = (k * k * (3 - 2 * k)).reshape(-1, *[1] * (a.ndim - 1))
    o = a[:n].copy(); o[:m] = a[:m] * k + a[n:] * (1 - k); return np.moveaxis(o, 0, axis)

def save(path, a, srgb, q=93):
    a = np.clip(a, 0, 1); a = np.where(a <= .0031308, a * 12.92, 1.055 * a ** (1 / 2.4) - .055) if srgb else a; h, w = a.shape[:2]; g = np.random.default_rng(1)
    im = bpy.data.images.new('save', w, h, alpha=False); im.colorspace_settings.name = 'Non-Color'; b = np.round(a * 255 + g.random((h, w, 1)) * .98 - .49) / 255
    im.pixels.foreach_set(np.concatenate([np.clip(b, 0, 1), np.ones((h, w, 1))], 2).astype('f4').ravel()); im.file_format = 'JPEG' if path.endswith('jpg') else 'PNG'; im.filepath_raw = path
    im.save(filepath=path, quality=q) if path.endswith('jpg') else im.save(); bpy.data.images.remove(im)

def textures(cfg, used, out, skip=False):
    """one tiling set per procedural material. SPEC[name] = dict(size in metres, res, plane, at, wrap)"""
    rep = {}; hide = [o for o in sc.objects if not o.hide_render]; [setattr(o, 'hide_render', True) for o in hide]; E = {'x': np.array([1., 0, 0]), 'y': np.array([0, 1., 0]), 'z': np.array([0, 0, 1.])}
    for m in used:
        if kind(m) != 'tex' or m.name in getattr(cfg, 'IMAGES', {}): continue
        s = cfg.SPEC[m.name]; slug = s.get('name', m.name)
        what = ('color', 'orm', 'normal') + (('glow',) if bsdf(m).inputs['Emission Strength'].links else ()); rep[m.name] = dict(slug=slug, glow='glow' in what)
        if s.get('same'): rep[m.name]['same'] = s['same']; continue                      # shares the pictures of another material
        if skip and all(os.path.exists(f'{out}/{slug}_{q}.jpg') for q in what): continue
        (su, sv), (rw, rh), (wu, wv), ax = s['size'], s.get('res', (1024, 1024)), s.get('wrap', (1, 1)), s.get('plane', 'xz'); t = time.time()
        W, H = (rw * 5 // 4 if wu else rw), (rh * 5 // 4 if wv else rh); p = plane(s.get('at', (0., 0., 0.)), E[ax[0]] * su * W / rw, E[ax[1]] * sv * H / rh, m); R = bake_patch(p, m, W, H, what, s.get('spp', 8)); bpy.data.objects.remove(p)
        for q, a in R.items():
            a = wrap(a, rw, 1) if wu else a; a = wrap(a, rh, 0) if wv else a
            if q == 'normal': v = a * 2 - 1; v /= np.linalg.norm(v, axis=2, keepdims=True) + 1e-9; a = v * .5 + .5
            if q == 'glow': k = float(a.max()); rep[m.name]['glow_scale'] = k; a = a / k
            save(f'{out}/{slug}_{q}.jpg', a, q in ('color', 'glow'))
        log('tex', m.name, (rw, rh), round(time.time() - t, 1), 's', {q: np.round(a.mean((0, 1)), 3).tolist() for q, a in R.items()})
    [setattr(o, 'hide_render', False) for o in hide]; return rep

# ------------------------------------------------------------------ geometry
def gather(cfg):
    """every visible mesh of the scene in world space, sorted into parts"""
    dg = bpy.context.evaluated_depsgraph_get(); P = {}; col = []; src = []
    for o in list(sc.objects):
        if o.type not in ('MESH', 'FONT') or o.hide_render: continue
        chain = []; q = o
        while q: chain.append(q); q = q.parent
        up = [base(c.name) for c in chain]; part = cfg.part(base(o.name), o, up); src.append(o)
        if part is None: continue
        me = bpy.data.meshes.new_from_object(o.evaluated_get(dg), preserve_all_data_layers=True, depsgraph=dg)
        if not len(me.polygons): continue
        M = o.matrix_world.copy(); L = coords(me); uv0(cfg, me, L, np.array(M)); me.transform(M); M.determinant() < 0 and me.flip_normals(); me.update()
        glow = all(kind(m) == 'glow' for m in me.materials if m); k = part if isinstance(part, tuple) else (part, 'lamp' if glow else 'shell' if size(me) > getattr(cfg, 'BIG', .30) else 'small')
        P.setdefault((k[0], k[1], bool(o.visible_diffuse) if k[1] == 'lamp' else True), []).append(me)
        if o.type == 'MESH' and cfg.solid(base(o.name), o, up): b = bpy.data.meshes.new('b'); b.from_pydata([tuple(M @ v.co) for v in o.data.vertices], [], [tuple(p.vertices) for p in o.data.polygons]); col.append((k[0], base(o.name), b))
    return P, col, src

def coords(me): c = np.empty(len(me.vertices) * 3, 'f4'); me.vertices.foreach_get('co', c); return c.reshape(-1, 3)
def size(me):
    """how long the longest edges are"""
    c = coords(me); e = np.empty(len(me.edges) * 2, 'i4'); me.edges.foreach_get('vertices', e); e = e.reshape(-1, 2); return float(np.sort(np.linalg.norm(c[e[:, 0]] - c[e[:, 1]], axis=1))[-max(1, len(e) // 12):].mean())

def uv0(cfg, me, L, M):
    """first UV set in metres / tile size. Vertical faces run along x + y, level faces lie in x, y."""
    W = L @ M[:3, :3].T + M[:3, 3]; nl = len(me.loops); vi = np.empty(nl, 'i4'); me.loops.foreach_get('vertex_index', vi); O = None; nf = len(me.polygons)
    if me.uv_layers: O = np.empty(nl * 2, 'f4'); me.uv_layers[0].data.foreach_get('uv', O); O = O.reshape(-1, 2).copy()
    while me.uv_layers: me.uv_layers.remove(me.uv_layers[0])
    while me.color_attributes: me.color_attributes.remove(me.color_attributes[0])
    U = np.zeros((nl, 2), 'f4'); N = np.empty(nf * 3, 'f4'); me.polygons.foreach_get('normal', N); N = N.reshape(-1, 3); Nw = N @ np.linalg.inv(M[:3, :3]); lt = np.empty(nf, 'i4'); mi = np.empty(nf, 'i4'); me.polygons.foreach_get('loop_total', lt); me.polygons.foreach_get('material_index', mi)
    fl = np.repeat(np.arange(nf), lt); IM = getattr(cfg, 'IMAGES', {})                     # loops of a mesh are stored face by face
    for i, m in enumerate(me.materials):
        if m is None or (m.name not in IM and kind(m) != 'tex'): continue
        s = IM.get(m.name) or cfg.SPEC[m.name]; s = cfg.SPEC[s['same']] | s if s.get('same') else s; mode = s.get('mode', 'box'); sel = mi[fl] == i
        if mode == 'keep': U[sel] = O[sel]; continue
        if mode == 'bbox': lo, hi = L.min(0), L.max(0); U[sel] = ((L[vi[sel]] - lo) / np.maximum(hi - lo, 1e-6))[:, list(s.get('axes', (0, 1)))]; continue
        X, Nn = (L, N) if mode.startswith('local') else (W, Nw); su, sv = s['size']; at = np.array(s.get('at', (0, 0, 0)), float); x = X[vi[sel]] - at; n = np.abs(Nn[fl[sel]])
        if mode == 'rug': U[sel] = np.stack([(x[:, 0] + x[:, 2]) / su, x[:, 1] / sv], 1); continue
        if mode == 'localplane': U[sel] = np.stack([x[:, 0] / su, x[:, 2] / sv], 1); continue
        flat = (n[:, 2] > n[:, 0]) & (n[:, 2] > n[:, 1])
        along = np.where(n[:, 0] > n[:, 1], x[:, 1], x[:, 0]) if mode == 'localbox' else x[:, 0] + x[:, 1]
        U[sel] = np.stack([np.where(flat, x[:, 0], along) / su, np.where(flat, x[:, 1], x[:, 2]) / sv], 1)
    me.uv_layers.new(name='uv0').data.foreach_set('uv', U.ravel())

def join(ms, name):
    obs = []
    for m in ms: o = bpy.data.objects.new(name, m); sc.collection.objects.link(o); obs.append(o)
    bpy.ops.object.select_all(action='DESELECT'); [o.select_set(True) for o in obs]; bpy.context.view_layer.objects.active = obs[0]
    if len(obs) > 1: bpy.ops.object.join()
    o = obs[0]; old = bpy.data.objects.get(name)
    if old and old is not o: old.name = '~' + name
    o.name = o.data.name = name; merge_slots(o.data); return o

def merge_slots(me):
    """one slot per material"""
    ms = list(me.materials)
    if not ms: return
    mi = np.empty(len(me.polygons), 'i4'); me.polygons.foreach_get('material_index', mi); uq = []; mp = []
    for m in ms:
        if m not in uq: uq.append(m)
        mp.append(uq.index(m))
    me.materials.clear(); [me.materials.append(m) for m in uq]; me.polygons.foreach_set('material_index', np.array(mp, 'i4')[np.clip(mi, 0, len(mp) - 1)]); me.update()

def cull(objs, eyes, others=()):
    """drop faces nobody can see from where a player can stand"""
    allv, allf, own, off = [], [], [], 0
    for o in list(objs) + list(others):
        V = coords(o.data); allv.append(V); F = [tuple(v + off for v in p.vertices) for p in o.data.polygons]; allf += F; own += [(o, i) for i in range(len(F))]; off += len(V)
    V = np.concatenate(allv); T = BVHTree.FromPolygons([Vector(v) for v in V.tolist()], allf, epsilon=0.); seen = np.zeros(len(allf), bool); E = np.array(eyes, float); rep = {}; mine = set(objs)
    for k, f in enumerate(allf):
        o, i = own[k]
        if o not in mine: continue
        p = o.data.polygons[i]; n = np.array(p.normal); q = V[list(f)]; c = q.mean(0); es = E[(E - c) @ n > 1e-3]
        if not len(es): continue
        big = p.area > .5; pts = [c] + [c * .06 + x * .94 for x in q] + [c * .5 + x * .5 for x in q]
        if big and len(q) == 4: pts += [((1 - a) * (1 - b)) * q[0] + a * (1 - b) * q[1] + a * b * q[2] + (1 - a) * b * q[3] for a in np.linspace(.04, .96, 9) for b in (.06, .3, .7, .94)]
        for x in pts:
            x = x + n * 2e-3; d = ((es - x) ** 2).sum(1); m = min(24, len(d)); near = es[np.argpartition(d, m - 1)[:m]]
            for e in near:
                r = x - e; l = float(np.linalg.norm(r))
                if l < 1e-3 or T.ray_cast(Vector(e), Vector(r / l), l - 1e-3)[0] is None: seen[k] = True; break
            if seen[k]: break
    k = 0
    for o in objs:
        n = len(o.data.polygons); s = seen[k:k + n]; k += n; bm = bmesh.new(); bm.from_mesh(o.data); bm.faces.ensure_lookup_table(); bmesh.ops.delete(bm, geom=[bm.faces[i] for i in np.where(~s)[0]], context='FACES'); bm.to_mesh(o.data); bm.free(); rep[o.name] = (n, int(s.sum()))
    log('cull', rep)

def charts(o):
    """groups of neighbouring faces that lie nearly flat: [(faces, u axis, v axis)]"""
    me = o.data; V = coords(me); _, w = np.unique(np.round(V * 4000).astype('i8'), axis=0, return_inverse=True); w = w.ravel(); F = [tuple(p.vertices) for p in me.polygons]; N = np.array([p.normal for p in me.polygons]); A = np.array([p.area for p in me.polygons]); E = {}
    for i, f in enumerate(F):
        for a, b in zip(f, f[1:] + f[:1]): E.setdefault((min(w[a], w[b]), max(w[a], w[b])), []).append(i)
    nb = [[] for _ in F]
    for fs in E.values():
        if len(fs) == 2: nb[fs[0]].append(fs[1]); nb[fs[1]].append(fs[0])
    done = np.zeros(len(F), bool); C = []
    for s in np.argsort(-A):
        if done[s]: continue
        done[s] = True; g = [s]; st = [s]; n = N[s]; d0 = float(n @ V[F[s][0]])
        while st:
            for q in nb[st.pop()]:
                if done[q]: continue
                c = float(N[q] @ n); far = max(abs(float(n @ V[v]) - d0) for v in F[q])
                if (c > .9995 and far < 2e-3) or (c > .55 and A[q] < .25 * A[s] and far < .03): done[q] = True; g.append(q); st.append(q)
        u = np.array([1., 0, 0]) if abs(n[2]) > .9 else np.cross([0, 0, 1.], n); u /= np.linalg.norm(u); C.append((g, u, np.cross(n, u)))
    return C

def pack(rects, W, H, pad):
    """shelves; returns positions, or None when the sheet is too small"""
    x = y = h = 0; P = np.zeros((len(rects), 2), int)
    for i in np.lexsort((-rects[:, 0], -rects[:, 1])):
        w_, h_ = rects[i] + 2 * pad
        if w_ > W: return None
        if x + w_ > W: x = 0; y += h; h = 0
        if y + h_ > H: return None
        P[i] = (x + pad, y + pad); x += w_; h = max(h, h_)
    return P

def uv1(objs, W, H, pad=2, weight=lambda n: 1.):
    """second UV set: every chart gets its own rectangle on one sheet"""
    R = []
    for o in objs:
        V = coords(o.data)
        for g, u, v in charts(o): vs = sorted({i for f in g for i in o.data.polygons[f].vertices}); a, b = V[vs] @ u, V[vs] @ v; R.append((o, g, u, v, a.min(), b.min(), a.max() - a.min(), b.max() - b.min(), weight(o.name)))
    S = np.array([(r[6], r[7]) for r in R]); k = np.array([r[8] for r in R]); turn = S[:, 1] > S[:, 0]; S2 = np.where(turn[:, None], S[:, ::-1], S); lo, hi, best = 1., 4000., None
    for _ in range(40):
        d = (lo + hi) / 2; p = pack(np.ceil(S2 * (d * k)[:, None]).astype(int) + 1, W, H, pad)
        if p is None: hi = d
        else: lo = d; best = (d, p)
    d, p = best
    for o in objs: o.data.uv_layers.new(name='uv1')
    for i, (o, g, u, v, a0, b0, w, h, kk) in enumerate(R):
        V = o.data.vertices; L = o.data.uv_layers['uv1'].data
        for f in g:
            for l in o.data.polygons[f].loop_indices:
                c = np.array(V[o.data.loops[l].vertex_index].co); a, b = (c @ u - a0) * d * kk + .5, (c @ v - b0) * d * kk + .5; a, b = (b, a) if turn[i] else (a, b); L[l].uv = ((p[i, 0] + a) / W, (p[i, 1] + b) / H)
    log('uv1', len(R), 'charts', round(d, 1), 'px/m', 'area', round(float((S[:, 0] * S[:, 1]).sum()), 1), 'm2'); return round(d, 2)

# ------------------------------------------------------------------ light
def plain_for_light(ms):
    """while light is gathered nothing is metal and nothing is bumpy; returns an undo"""
    back = []
    for m in ms:
        p = bsdf(m); t = m.node_tree
        for k, v in (('Normal', None), ('Metallic', 0.), ('Coat Weight', 0.), ('Sheen Weight', 0.)) if p else ():
            s = p.inputs[k]; l = s.links[0].from_socket if s.links else None; d = None if v is None else s.default_value
            if l: t.links.remove(s.links[0])
            back.append((t, s, l, d))
            if v is not None: s.default_value = v
    def undo():
        for t, s, l, d in back:
            if d is not None: s.default_value = d
            if l: t.links.new(l, s)
    return undo

def pick(o): bpy.ops.object.select_all(action='DESELECT'); o.select_set(True); bpy.context.view_layer.objects.active = o
KW = dict(type='DIFFUSE', pass_filter={'DIRECT', 'INDIRECT'}, margin=0, use_clear=False)
def bake_sheet(objs, W, H, spp, path, add=False):
    im = bpy.data.images.new('light', W, H, alpha=True, float_buffer=True, is_data=True); im.pixels.foreach_set(np.load(path).astype('f4').ravel() if add else np.zeros(W * H * 4, 'f4')); sc.cycles.samples = spp; t = time.time()
    for o in objs:
        ns = []
        for m in o.data.materials: q = m.node_tree.nodes.new('ShaderNodeTexImage'); q.image = im; m.node_tree.nodes.active = q; ns.append((m, q))
        pick(o); bpy.ops.object.bake(target='IMAGE_TEXTURES', uv_layer='uv1', **KW); [m.node_tree.nodes.remove(q) for m, q in ns]
    a = np.empty(W * H * 4, 'f4'); im.pixels.foreach_get(a); np.save(path, a.reshape(H, W, 4).astype('f2')); bpy.data.images.remove(im); log('sheet', len(objs), 'objects', round(time.time() - t, 1), 's')

def bounce_off(): sc.cycles.samples = 1; sc.cycles.max_bounces = 0
def bake_colour(objs, W, H):
    """the surface colour of every lightmap texel"""
    im = bpy.data.images.new('colour', W, H, alpha=True, float_buffer=True, is_data=True); im.pixels.foreach_set(np.zeros(W * H * 4, 'f4')); ms = {m for o in objs for m in o.data.materials if bsdf(m)}; undo = [feed(m, 'color') for m in ms]; sc.cycles.samples = 4
    for o in objs:
        ns = []
        for m in o.data.materials: q = m.node_tree.nodes.new('ShaderNodeTexImage'); q.image = im; m.node_tree.nodes.active = q; ns.append((m, q))
        pick(o); bpy.ops.object.bake(type='EMIT', target='IMAGE_TEXTURES', uv_layer='uv1', margin=0, use_clear=False); [m.node_tree.nodes.remove(q) for m, q in ns]
    [u() for u in undo]; a = np.empty(W * H * 4, 'f4'); im.pixels.foreach_get(a); bpy.data.images.remove(im); return a.reshape(H, W, 4)
def grime(a, b, density, path):
    """ratio between the procedural material and the tiling one, without fine detail"""
    def blur(x, r):
        for ax in (0, 1):
            for _ in range(3): c = np.cumsum(np.concatenate([np.zeros_like(x.take(range(1), ax)), np.pad(x, [(r, r) if i == ax else (0, 0) for i in range(3)], mode='edge')], ax), ax, dtype='f8'); n = x.shape[ax]; x = ((c.take(range(2 * r + 1, n + 2 * r + 1), ax) - c.take(range(n), ax)) / (2 * r + 1)).astype('f4')
        return x
    m = ((a[..., 3:] > .5) & (b[..., 3:] > .5)).astype('f4'); r = max(1, round(.035 * density)); g = (blur(a[..., :3] * m, r) + 1e-3) / (blur(b[..., :3] * m, r) + 1e-3); g = np.where(m > 0, np.clip(g, .35, 1.8), 1.); np.save(path, g.astype('f2')); w = m[..., 0] > 0; log('grime', os.path.basename(path), 'radius', r, 'mean', np.round(g[w].mean(0), 3).tolist(), 'spread', np.round(g[w].std(0), 3).tolist())
def orient(o, eyes):
    """turn single-sheet faces towards the side people walk on"""
    E = np.array(eyes); V = coords(o.data); bm = bmesh.new(); bm.from_mesh(o.data); n = 0
    for f in bm.faces:
        c = np.array(f.calc_center_median()); e = E[np.argmin(((E - c) ** 2).sum(1))]
        if (e - c) @ np.array(f.normal) < 0: f.normal_flip(); n += 1
    bm.to_mesh(o.data); bm.free(); log('turned', o.name, n)
def dissolve(o): bm = bmesh.new(); bm.from_mesh(o.data); bmesh.ops.remove_doubles(bm, verts=bm.verts, dist=1e-4); bmesh.ops.dissolve_limit(bm, angle_limit=.01, verts=bm.verts, edges=bm.edges); bmesh.ops.triangulate(bm, faces=bm.faces); bm.to_mesh(o.data); bm.free()
def bake_vertices(objs, spp):
    sc.cycles.samples = spp; t = time.time(); n = 0
    for o in objs:
        me = o.data; c = me.color_attributes.get('_LIGHT') or me.color_attributes.new('_LIGHT', 'FLOAT_COLOR', 'CORNER'); me.color_attributes.active_color = c; pick(o); bpy.ops.object.bake(target='VERTEX_COLORS', **KW); smooth(me); n += len(me.vertices)
    log('vertices', len(objs), 'objects', n, 'vertices', round(time.time() - t, 1), 's')

def smooth(me):
    """corners that share a place and a direction share one value; lone bright samples go; corners buried in another surface take the light of their own face"""
    c = me.color_attributes['_LIGHT']; n = len(me.loops); nf = len(me.polygons); v = np.empty(n, 'i4'); me.loops.foreach_get('vertex_index', v); N = np.empty(n * 3, 'f4'); me.corner_normals.foreach_get('vector', N); a = np.empty(n * 4, 'f4'); c.data.foreach_get('color', a); a = a.reshape(-1, 4); P = coords(me)[v]
    _, i = np.unique(np.concatenate([np.round(P * 2000), np.round(N.reshape(-1, 3) * 4)], 1).astype('i8'), axis=0, return_inverse=True); i = i.ravel(); k = np.bincount(i).astype('f4')[:, None]
    s = np.stack([np.bincount(i, a[:, j]) for j in range(3)], 1) / k; s = np.minimum(s, np.percentile(s, 99.7, axis=0) * 1.5 + 1e-3); a[:, :3] = s[i]
    lt = np.empty(nf, 'i4'); me.polygons.foreach_get('loop_total', lt); f = np.repeat(np.arange(nf), lt); lum = a[:, :3].mean(1); top = np.zeros(nf); np.maximum.at(top, f, lum); w = (lum > .12 * top[f]).astype('f4')
    m = np.stack([np.bincount(f, a[:, j] * w, nf) for j in range(3)], 1) / np.maximum(np.bincount(f, w, nf), 1)[:, None]; dark = w < .5; a[dark, :3] = m[f][dark] * .55; a[:, 3] = 1; c.data.foreach_set('color', a.astype('f4').ravel())

# ------------------------------------------------------------------ glTF
def finish(cfg, objs, tex, out, done=None):
    """materials that every engine reads"""
    done = {} if done is None else done; glows = done.setdefault('glows', {}); IM = getattr(cfg, 'IMAGES', {}); two = getattr(cfg, 'TWOSIDED', ())
    def img(f, srgb): i = bpy.data.images.load(f'{out}/textures/{f}', check_existing=True); i.colorspace_settings.name = 'sRGB' if srgb else 'Non-Color'; return i
    def new(name):
        m = bpy.data.materials.new(name); m.name = name; m.use_nodes = True; nt = m.node_tree; nt.nodes.clear(); o = nt.nodes.new('ShaderNodeOutputMaterial'); b = nt.nodes.new('ShaderNodeBsdfPrincipled'); nt.links.new(b.outputs[0], o.inputs[0]); m.use_backface_culling = name not in two
        u = nt.nodes.new('ShaderNodeUVMap'); u.uv_map = 'uv0'; m['made'] = 1
        def tex_(f, srgb, near=False): t = nt.nodes.new('ShaderNodeTexImage'); t.image = img(f, srgb); t.interpolation = 'Closest' if near else 'Linear'; nt.links.new(u.outputs[0], t.inputs[0]); return t.outputs[0]
        def bump(f): q = nt.nodes.new('ShaderNodeNormalMap'); q.uv_map = 'uv0'; nt.links.new(tex_(f, 0), q.inputs[1]); nt.links.new(q.outputs[0], b.inputs['Normal'])
        return m, b, nt, tex_, bump
    def conv(m):
        if m.get('made'): return m
        if m.name in done: return done[m.name]
        k = kind(m); im = IM.get(m.name)
        if im:
            n, b, nt, T, bump = new(im.get('name', m.name)); near = im.get('near', False); b.inputs['Roughness'].default_value = im.get('rough', .9)
            if 'color' in im: nt.links.new(T(im['color'], 1, near), b.inputs['Base Color'])
            else: b.inputs['Base Color'].default_value = im.get('base', (0, 0, 0, 1))
            if 'normal' in im: bump(im['normal'])
            if 'glow' in im: nt.links.new(T(im['glow'], 1, near), b.inputs['Emission Color']); b.inputs['Emission Strength'].default_value = im['power']
        elif k == 'glow':
            e = next(x for x in m.node_tree.nodes if x.type == 'EMISSION'); c, s = tuple(round(v, 3) for v in e.inputs[0].default_value[:3]), round(e.inputs[1].default_value, 2); s = s if s > .02 else 0.; key = (c, s)
            if key not in glows: n, b, *_ = new(('lamp_' if s else 'lamp_off_') + base(m.name).rstrip('0123456789')); b.inputs['Base Color'].default_value = (0, 0, 0, 1) if s else (.5, .5, .47, 1); b.inputs['Emission Color'].default_value = (*c, 1); b.inputs['Emission Strength'].default_value = s; glows[key] = n
            n = glows[key]
        elif k == 'flat':
            p = bsdf(m); n, b, *_ = new(base(m.name))
            for q in ('Base Color', 'Roughness', 'Metallic'): b.inputs[q].default_value = p.inputs[q].default_value
        else:
            t = tex[m.name]
            if t.get('same'): src = bpy.data.materials[t['same']]; n = done[m.name] = conv(src); return n
            q = t['slug']; n, b, nt, T, bump = new(q); nt.links.new(T(q + '_color.jpg', 1), b.inputs['Base Color']); sp = nt.nodes.new('ShaderNodeSeparateColor'); nt.links.new(T(q + '_orm.jpg', 0), sp.inputs[0]); nt.links.new(sp.outputs[1], b.inputs['Roughness']); nt.links.new(sp.outputs[2], b.inputs['Metallic']); bump(q + '_normal.jpg')
            if t.get('glow'): nt.links.new(T(q + '_glow.jpg', 1), b.inputs['Emission Color']); b.inputs['Emission Strength'].default_value = t['glow_scale']
        done[m.name] = n; return n
    for me in {o.data for o in objs}:
        for i, m in enumerate(list(me.materials)): me.materials[i] = conv(m)
        merge_slots(me)
    return done

def gltf(path, objs, light=True):
    bpy.ops.object.select_all(action='DESELECT'); [o.select_set(True) for o in objs]; bpy.context.view_layer.objects.active = objs[0]
    bpy.ops.export_scene.gltf(filepath=path, export_format='GLB', use_selection=True, export_yup=True, export_apply=False, export_animations=False, export_skins=False, export_morph=False, export_lights=False, export_cameras=False, export_extras=False, export_image_format='AUTO', export_attributes=light, export_vertex_color='NONE', export_all_vertex_colors=False, export_tangents=False); log('GLB', os.path.basename(path), round(os.path.getsize(path) / 1e6, 2), 'MB')

def patch_glb(path, fn):
    """change the JSON part of a glb file"""
    import struct
    b = open(path, 'rb').read(); n = struct.unpack('<I', b[12:16])[0]; J = json.loads(b[20:20 + n]); fn(J); t = json.dumps(J, separators=(',', ':')).encode(); t += b' ' * (-len(t) % 4); r = b[20 + n:]; open(path, 'wb').write(b[:8] + struct.pack('<I', 20 + len(t) + len(r)) + struct.pack('<I', len(t)) + b[16:20] + t + r)

tris = lambda L: sum(len(p.vertices) - 2 for o in L if o.type == 'MESH' for p in o.data.polygons)
g3 = lambda p: [round(float(v), 4) + 0. for v in (p[0], p[2], -p[1])]                     # Blender x, y, z -> glTF x, z, -y
def view(p, t, fov=66): d = np.subtract(t, p).astype(float); d /= np.linalg.norm(d); return dict(pos=g3(p), yaw=round(math.atan2(-d[0], d[1]), 5), pitch=round(math.asin(d[2]), 5), fov=fov)
def yaw(d): return round(math.atan2(-d[0], d[1]), 5)
def free(name):
    old = bpy.data.objects.get(name)
    if old: old.name = '~' + name
def empty(name, parent=None, at=(0, 0, 0)): free(name); e = bpy.data.objects.new(name, None); sc.collection.objects.link(e); e.parent = parent; e.location = at; return e
def box_mesh(bs):
    v, f = [], []
    for x0, y0, z0, x1, y1, z1 in bs:
        x0, x1 = sorted((x0, x1)); y0, y1 = sorted((y0, y1)); z0, z1 = sorted((z0, z1)); i = len(v)
        v += [(x0, y0, z0), (x1, y0, z0), (x1, y1, z0), (x0, y1, z0), (x0, y0, z1), (x1, y0, z1), (x1, y1, z1), (x0, y1, z1)]; f += [tuple(i + k for k in q) for q in ((0, 3, 2, 1), (4, 5, 6, 7), (0, 1, 5, 4), (1, 2, 6, 5), (2, 3, 7, 6), (3, 0, 4, 7))]
    me = bpy.data.meshes.new('col'); me.from_pydata(v, [], f); return me
def grid(rects, step=.6, hs=(.35, 1.6, 2.2)):
    """where a head can be: rectangles (x0, y0, x1, y1[, floor])"""
    E = []
    for r in rects:
        x0, y0, x1, y1 = r[:4]; z = r[4] if len(r) > 4 else 0.; nx, ny = max(1, round((x1 - x0) / step)), max(1, round((y1 - y0) / step)); E += [(x0 + (i + .5) * (x1 - x0) / nx, y0 + (j + .5) * (y1 - y0) / ny, z + h) for i in range(nx) for j in range(ny) for h in hs]
    return E
