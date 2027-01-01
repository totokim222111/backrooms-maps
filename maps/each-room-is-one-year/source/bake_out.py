"""blender -b scene.blend --factory-startup -P bake_out.py -- <def.py> heavy | bake [piece ...]
heavy: dumps every mesh with many triangles, all materials (mats.json) and the pictures packed into the file.
bake:  puts the lighter meshes back, makes one mesh of every piece, cuts large faces into small ones, lets Cycles work out the light that falls on every corner, dumps v n u c i m l."""
import bpy, bmesh, sys, os, json, time, importlib.util, pathlib, numpy as np
from mathutils import Matrix, Vector
A = sys.argv[sys.argv.index('--') + 1:]; sp = importlib.util.spec_from_file_location('cfg', A[0]); cfg = importlib.util.module_from_spec(sp); sp.loader.exec_module(cfg); W = pathlib.Path(cfg.WORK); W.mkdir(parents=True, exist_ok=True); sc = bpy.context.scene; T0 = time.time(); log = lambda *a: print('BL', *a, round(time.time() - T0, 1), 's', flush=True)
MANY = getattr(cfg, 'MANY', 2500)
def arrays(me, M=None):
    """corners of a mesh: v, n, u, c, triangles, material number"""
    me.calc_loop_triangles(); nl, nt = len(me.loops), len(me.loop_triangles); q = lambda s, a, k, t='f4': (lambda b: (s.foreach_get(a, b), b.reshape(-1, k) if k > 1 else b)[1])(np.empty(len(s) * k, t)); co = q(me.vertices, 'co', 3); vi = q(me.loops, 'vertex_index', 1, 'i4'); N = q(me.corner_normals, 'vector', 3); uv = me.uv_layers.get('uv') or next((l for l in me.uv_layers if l.active_render), None); U = q(uv.data, 'uv', 2) if uv else np.zeros((nl, 2), 'f4'); ca = me.color_attributes.active_color; C = np.ones((nl, 3), 'f4')
    if ca: c = q(ca.data, 'color', 4)[:, :3]; C = c[vi] if ca.domain == 'POINT' else c
    I = q(me.loop_triangles, 'loops', 3, 'i4'); m = q(me.loop_triangles, 'material_index', 1, 'i4'); v = co[vi]
    if M is not None: M = np.array(M, float); R = M[:3, :3]; v = v @ R.T + M[:3, 3]; N = N @ np.linalg.inv(R); N = N / np.maximum(np.linalg.norm(N, axis=1, keepdims=True), 1e-9); I = I[:, ::-1] if np.linalg.det(R) < 0 else I
    return dict(v=v.astype('f4'), n=N.astype('f4'), u=U, c=C, i=I, m=m)
def weld(d):
    K = np.c_[np.round(d['v'] * 5000), np.round(d['n'] * 200), np.round(d['u'] * 4000)].astype('i8'); _, a, b = np.unique(K, axis=0, return_index=True, return_inverse=True); return {**{k: d[k][a] for k in 'vnuc'}, 'i': b.ravel()[d['i']], 'm': d['m']}
def dice(me, M, s):
    """a copy of a mesh in the place where it stands, cut by planes that stand s apart along all three axes, so that neighbours always agree"""
    b = bmesh.new(); b.from_mesh(me); b.transform(M); P = np.array([q.co for q in b.verts]); E = [e for e in b.edges if e.calc_length() > s]
    if len(P) and E:
        for a in range(3):
            n = [0, 0, 0]; n[a] = 1
            for k in range(int(np.floor(P[:, a].min() / s + .02)) + 1, int(np.ceil(P[:, a].max() / s - .02))): c = [0, 0, 0]; c[a] = k * s; bmesh.ops.bisect_plane(b, geom=b.verts[:] + b.edges[:] + b.faces[:], dist=1e-4, plane_co=c, plane_no=n)
    q = bpy.data.meshes.new('cut'); b.to_mesh(q); b.free(); return q
def mesh(name, d, mats, keep=True):
    me = bpy.data.meshes.new(name); nv, nt = len(d['v']), len(d['i']); me.vertices.add(nv); me.vertices.foreach_set('co', d['v'].astype('f4').ravel()); me.loops.add(nt * 3); me.loops.foreach_set('vertex_index', d['i'].astype('i4').ravel()); me.polygons.add(nt); me.polygons.foreach_set('loop_start', np.arange(nt, dtype='i4') * 3); me.polygons.foreach_set('material_index', d['m'].astype('i4')); [me.materials.append(m) for m in mats]
    for n in ('uv', 'UVMap'): l = me.uv_layers.new(name=n); l.data.foreach_set('uv', d['u'][d['i'].ravel()].astype('f4').ravel())
    me.update(); me.polygons.foreach_set('use_smooth', np.ones(nt, bool)); me.normals_split_custom_set_from_vertices(d['n'].astype(float).tolist()); return me
def socket(n, name):
    s = n.inputs[name]; return s.links[0].from_node if s.links else None
def material(m):
    """what a material of our scripts looks like, in words that do not need Blender"""
    o = dict(name=m.name); N = m.node_tree.nodes if m.use_nodes else []; b = next((n for n in N if n.type == 'BSDF_PRINCIPLED'), None); e = next((n for n in N if n.type == 'EMISSION'), None); im = lambda i: str(W / f'pic/{i.name}.png') if i.packed_file else bpy.path.abspath(i.filepath)
    def chase(n, out):                                                                 # from a socket back to a picture, with everything that changes its colour on the way
        if n is None: return
        if n.type == 'TEX_IMAGE': out['tex'] = im(n.image); mp = socket(n, 'Vector'); out['tile'] = [1 / mp.inputs['Scale'].default_value[i] for i in (0, 1)] if mp and mp.type == 'MAPPING' else None; return
        if n.type == 'MIX':
            k = float(n.inputs[0].default_value); col = [float(x) for x in n.inputs[7].default_value[:3]]; chase(n.inputs[6].links[0].from_node if n.inputs[6].links else None, out); out.setdefault('steps', []).append([n.blend_type, k, col]); return
        if n.type == 'HUE_SAT': chase(socket(n, 'Color'), out); out.setdefault('steps', []).append(['HSV', float(n.inputs['Factor'].default_value), [float(n.inputs[x].default_value) for x in ('Hue', 'Saturation', 'Value')]]); return
        if n.type == 'VERTEX_COLOR' or n.type == 'ATTRIBUTE': out['vertex_colour'] = True; return
        for s in n.inputs:
            if s.links: chase(s.links[0].from_node, out); return
    if b:
        I = b.inputs; f = lambda k: float(I[k].default_value); o.update(colour=[float(x) for x in I['Base Color'].default_value[:3]], rough=f('Roughness'), metal=f('Metallic'), spec=f('Specular IOR Level'), coat=f('Coat Weight'), clear=f('Transmission Weight')); chase(socket(b, 'Base Color'), o); n = socket(b, 'Normal')
        if n and n.type == 'NORMAL_MAP': t = {}; chase(socket(n, 'Color'), t); o.update(normal=t.get('tex'), strength=float(n.inputs[0].default_value)); o.setdefault('tile', t.get('tile'))
        if n and n.type == 'BUMP': t = {}; chase(socket(n, 'Height'), t); o.update(height=t.get('tex'), strength=float(n.inputs['Strength'].default_value), depth=float(n.inputs['Distance'].default_value)); o['tile'] = o.get('tile') or t.get('tile')
        r = socket(b, 'Roughness')
        if r: t = {}; chase(r, t); o['orm'] = t.get('tex')
    elif e: o.update(glow=[float(x) * float(e.inputs[1].default_value) for x in e.inputs[0].default_value[:3]], power=float(e.inputs[1].default_value)); chase(socket(e, 'Color'), o)
    return o
def engine(spp):
    sc.render.engine = 'CYCLES'; cy = sc.cycles; p = bpy.context.preferences.addons['cycles'].preferences; p.compute_device_type = 'OPTIX'; p.get_devices(); [setattr(d, 'use', d.type == 'OPTIX') for d in p.devices]; cy.device = 'CPU' if os.environ.get('CPU') else 'GPU'; cy.samples = int(os.environ.get('SPP', spp)); cy.use_denoising = False; cy.use_adaptive_sampling = False; cy.max_bounces = 8; cy.diffuse_bounces = 6; cy.glossy_bounces = 2; cy.transmission_bounces = 4; cy.caustics_reflective = cy.caustics_refractive = False; cy.sample_clamp_indirect = 6.; cy.use_light_tree = True; sc.render.bake.margin = 0; sc.render.bake.use_clear = True; sc.render.use_persistent_data = True
def simple(ms):
    """while light is gathered nothing is metal and nothing is bumpy"""
    for m in ms:
        b = next((n for n in m.node_tree.nodes if n.type == 'BSDF_PRINCIPLED'), None) if m and m.use_nodes else None
        for k, v in (('Normal', None), ('Metallic', 0.), ('Coat Weight', 0.), ('Sheen Weight', 0.), ('Transmission Weight', 0.)) if b else ():
            s = b.inputs[k]; [m.node_tree.links.remove(l) for l in list(s.links)]
            if v is not None: s.default_value = v
def bake(o, name):
    me = o.data; c = me.color_attributes.get(name) or me.color_attributes.new(name, 'FLOAT_COLOR', 'CORNER'); me.color_attributes.active_color = c; [q.select_set(False) for q in bpy.context.view_layer.objects]; o.select_set(True); bpy.context.view_layer.objects.active = o; bpy.ops.object.bake(type='DIFFUSE', pass_filter={'DIRECT', 'INDIRECT'}, target='VERTEX_COLORS'); a = np.empty(len(me.loops) * 4, 'f4'); c.data.foreach_get('color', a); return a.reshape(-1, 4)[:, :3]
def settle(l, d):
    """one light for all corners in one place that look the same way; lone bright points go; points buried in something else take the light of their triangle"""
    v = d['i'].ravel(); K = np.c_[np.round(d['v'] * 1000), np.round(d['n'] * 6)].astype('i8')[v]; _, i = np.unique(K, axis=0, return_inverse=True); i = i.ravel(); k = np.bincount(i)[:, None]; s = np.stack([np.bincount(i, l[:, j]) for j in range(3)], 1) / k; s = np.minimum(s, np.percentile(s, 99.8, axis=0) * 1.5 + 1e-3); l = s[i]; q = l.reshape(-1, 3, 3); lum = q.mean(2); top = lum.max(1, keepdims=True); w = (lum > .10 * top).astype(float)[..., None]; mean = (q * w).sum(1, keepdims=True) / np.maximum(w.sum(1, keepdims=True), 1); q = np.where(w > 0, q, mean * .6); l = q.reshape(-1, 3); s = np.stack([np.bincount(i, l[:, j]) for j in range(3)], 1) / k; return s[i]
if A[1] == 'heavy':
    used = {}; dg = bpy.context.evaluated_depsgraph_get()
    for n, L in cfg.pieces(bpy).items():
        for o in L:
            if o.type == 'MESH': used.setdefault(o.data.name, o)
    (W / 'heavy').mkdir(exist_ok=True); (W / 'pic').mkdir(exist_ok=True); H = {}
    for k, (n, o) in enumerate(used.items()):
        if len(o.modifiers) or sum(len(p.vertices) - 2 for p in o.data.polygons) < MANY: continue
        d = weld(arrays(o.data)); f = f'heavy/{k}.npz'; np.savez(W / f, **d, scale=np.linalg.norm(np.array(o.matrix_world)[:3, 0])); H[n] = dict(file=f, tris=len(d['i']), mats=[m.name for m in o.data.materials], uses=sum(1 for q in bpy.data.objects if q.data is o.data)); log(n, H[n])
    (W / 'heavy.json').write_text(json.dumps(H)); ms = {m.name: material(m) for m in bpy.data.materials if m.use_nodes and not m.library}; (W / 'mats.json').write_text(json.dumps(ms, indent=1))
    for i in bpy.data.images:
        if i.packed_file: i.filepath_raw = str(W / f'pic/{i.name}.png'); i.file_format = 'PNG'; i.save()
    log('materials', len(ms))
else:
    engine(getattr(cfg, 'SPP', 256)); hasattr(cfg, 'prep') and cfg.prep(bpy); PC = cfg.pieces(bpy); H = json.loads((W / 'heavy.json').read_text()) if (W / 'heavy.json').exists() else {}; dg = bpy.context.evaluated_depsgraph_get(); low = {}; new = {}; MAT = []; num = lambda m: MAT.index(m) if m in MAT else (MAT.append(m), len(MAT) - 1)[1]; light_ = getattr(cfg, 'LAYERS', {'l': lambda b: None}); gone = []
    for n, L in PC.items():
        P = []
        for o in L:
            if o.type not in ('MESH', 'FONT', 'CURVE'): continue
            slots = [s.material for s in o.material_slots]; gone.append(o)
            if o.type == 'MESH' and o.data.name in H and cfg.cell(o) > 5:
                if o.data.name not in low: low[o.data.name] = dict(np.load(W / H[o.data.name]['file'].replace('heavy/', 'light/')))
                d = dict(low[o.data.name]); M = np.array(o.matrix_world, float); R = M[:3, :3]; d['v'] = d['v'] @ R.T + M[:3, 3]; q = d['n'] @ np.linalg.inv(R); d['n'] = q / np.maximum(np.linalg.norm(q, axis=1, keepdims=True), 1e-9); d['i'] = d['i'][:, ::-1] if np.linalg.det(R) < 0 else d['i']
            else: e = o.evaluated_get(dg); k = cfg.cell(o); me = e.to_mesh(); d = weld(arrays(me, o.matrix_world)) if k > 5 else weld(arrays(dice(me, o.matrix_world, k))); e.to_mesh_clear()
            if not len(d['i']): continue
            d['m'] = np.array([num(slots[min(k, len(slots) - 1)]) for k in range(d['m'].max() + 1)])[d['m']]; P.append(d); os.environ.get('TELL') and n in A[2:] and len(P[-1]['i']) > 6000 and log('  ', n, o.name, len(d['i']))
        at = np.cumsum([0] + [len(p['v']) for p in P]); new[n] = {**{k: np.concatenate([p[k] for p in P]) for k in 'vnucm'}, 'i': np.concatenate([p['i'] + a for p, a in zip(P, at)])}
    simple(bpy.data.materials); col = bpy.data.collections.new('pieces'); sc.collection.children.link(col); O = {}
    for n, d in new.items(): o = bpy.data.objects.new('P_' + n, mesh(n, d, MAT)); col.objects.link(o); O[n] = o
    if hasattr(cfg, 'unseen'): cfg.unseen(bpy, MAT, O)
    for o in gone: bpy.data.objects.remove(o)
    log('pieces', {n: len(d['i']) for n, d in new.items()}); names = [m.name for m in MAT]; (W / 'raw').mkdir(exist_ok=True); lamps = [o for o in sc.objects if o.type == 'LIGHT']
    for n, o in O.items():
        if len(A) > 2 and n not in A[2:]: continue
        near = set(cfg.near(n)) | {n}; [setattr(q, 'hide_render', k not in near) for k, q in O.items()]; d = new[n]; R = {}
        for l, f in light_.items(): f(bpy); hasattr(cfg, 'lamps') and cfg.lamps(bpy, n, lamps, l); bpy.context.view_layer.update(); R[l] = settle(bake(o, '_' + l), d)
        np.savez(W / f"raw/{n}{os.environ.get('AS', '')}.npz", **d, **R, names=np.array(names)); log(n, len(d['i']), {k: r.mean(0).round(3).tolist() for k, r in R.items()})
    if hasattr(cfg, 'report'): (W / 'report.json').write_text(json.dumps(cfg.report(bpy)))
log('DONE')
