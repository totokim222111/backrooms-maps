"""blender -b -P bake.py -- [name ...]   bounced light on three grids of points (the whole cube, the hall, the house), path traced in Cycles on the CPU.
Every point is six specks of a millimetre, one for each direction, each speck one pixel of a picture -> data/bake_<grid>_<pass>.npy"""
import bpy, json, sys, time, math, pathlib, numpy as np
RT = pathlib.Path(__file__).resolve().parent; sys.path.insert(0, str(RT)); from dim import *
D = np.load(RT / 'data/geo.npz', allow_pickle=False); TEX = json.load(open(RT / 'data/tex.json')); names = [str(x) for x in D['mats']]; ONLY = sys.argv[sys.argv.index('--') + 1:] if '--' in sys.argv else []; SPP = 160
bpy.ops.wm.read_factory_settings(use_empty=True); sc = bpy.context.scene; sc.render.engine = 'CYCLES'; cy = sc.cycles; cy.device = 'CPU'; sc.render.threads_mode = 'FIXED'; sc.render.threads = 26
cy.use_denoising = False; cy.max_bounces = 7; cy.diffuse_bounces = 7; cy.glossy_bounces = 1; cy.transparent_max_bounces = 10; cy.transmission_bounces = 2; cy.caustics_reflective = cy.caustics_refractive = False; cy.sample_clamp_indirect = 6; cy.use_adaptive_sampling = False; cy.use_light_tree = True
# ---- materials: mean colour of the picture times the colour of the corner, tinted by the copy
GREY = dict(glass=(.07, .065, .055), tramglass=(.1, .09, .07), carglass=(.05, .05, .05), water=(.025, .03, .028), lamp=(.6, .6, .6), lens=(.7, .7, .7))
LAYER = dict(metal='plain', carpaint='plain', rubber='plain', plain='plain', plaster='render', brass='plain', leafbed='grass', canvas='cloth', shade='cloth'); OV = []
def mean(n):
    import os
    im = bpy.data.images.load(str(RT / f'tex/{n}_color.jpg')); im.scale(16, 16); a = np.array(im.pixels[:]).reshape(-1, 4)[:, :3]; a = np.where(a <= .04045, a / 12.92, ((a + .055) / 1.055) ** 2.4); return a.mean(0)
def material(n):
    m = bpy.data.materials.new(n); m.use_nodes = True; t = m.node_tree; N, L = t.nodes, t.links; N.clear(); out = N.new('ShaderNodeOutputMaterial'); b = N.new('ShaderNodeBsdfDiffuse'); L.new(b.outputs[0], out.inputs[0]); m['plain'] = 1
    if n == 'pane': x = N.new('ShaderNodeBsdfTransparent'); x.inputs[0].default_value = (.92, .92, .9, 1); L.new(x.outputs[0], out.inputs[0]); return m
    if n in GREY and n != 'lens': b.inputs[0].default_value = (*GREY[n], 1)
    at = N.new('ShaderNodeVertexColor'); at.layer_name = 'col'; oi = N.new('ShaderNodeObjectInfo'); sc_ = N.new('ShaderNodeVectorMath'); sc_.operation = 'MULTIPLY'; mx = N.new('ShaderNodeMix'); mx.data_type = 'RGBA'; mx.inputs['A'].default_value = (1, 1, 1, 1); L.new(oi.outputs['Color'], mx.inputs['B']); L.new(at.outputs['Alpha'], mx.inputs['Factor']); m2 = N.new('ShaderNodeVectorMath'); m2.operation = 'MULTIPLY'; L.new(at.outputs['Color'], m2.inputs[0]); L.new(mx.outputs['Result'], m2.inputs[1]); L.new(m2.outputs[0], sc_.inputs[0])
    if n == 'leaf': c = np.array([.16, .19, .045]); tx = N.new('ShaderNodeTexImage'); tx.image = LEAF; tr = N.new('ShaderNodeBsdfTransparent'); ms = N.new('ShaderNodeMixShader'); L.new(tx.outputs['Alpha'], ms.inputs[0]); L.new(tr.outputs[0], ms.inputs[1]); tl = N.new('ShaderNodeBsdfTranslucent'); a2 = N.new('ShaderNodeMixShader'); a2.inputs[0].default_value = .35; L.new(b.outputs[0], a2.inputs[1]); L.new(tl.outputs[0], a2.inputs[2]); L.new(a2.outputs[0], ms.inputs[2]); L.new(ms.outputs[0], out.inputs[0]); L.new(sc_.outputs[0], tl.inputs[0])
    elif n not in GREY: c = mean(LAYER.get(n, n))
    if n not in GREY: sc_.inputs[1].default_value = tuple(float(v) for v in c); L.new(sc_.outputs[0], b.inputs[0])
    if n in ('lens', 'shade', 'glass'):
        e = N.new('ShaderNodeEmission'); add = N.new('ShaderNodeAddShader'); L.new(b.outputs[0], add.inputs[0]); L.new(e.outputs[0], add.inputs[1]); L.new(add.outputs[0], out.inputs[0])
        if n == 'lens': e.inputs[0].default_value = (1, .91, .70, 1); e.inputs[1].default_value = 4.1
        elif n == 'shade': e.inputs[0].default_value = (1, .74, .44, 1); e.inputs[1].default_value = 3.2
        else: e.inputs[0].default_value = (1, .62, .28, 1); k = N.new('ShaderNodeMath'); k.operation = 'MULTIPLY'; k.inputs[1].default_value = .30; L.new(oi.outputs['Alpha'], k.inputs[0]); L.new(k.outputs[0], e.inputs[1])
    return m
LEAF = bpy.data.images.load(str(RT / 'tex/leaf_color.png')); MATS = [material(n) for n in names]
# the second set tells how much of what a point sees is the back of something
def backs(n):
    m = bpy.data.materials.new('back_' + n); m.use_nodes = True; t = m.node_tree; N, L = t.nodes, t.links; N.clear(); out = N.new('ShaderNodeOutputMaterial')
    if n in ('leaf', 'pane'): x = N.new('ShaderNodeBsdfTransparent'); L.new(x.outputs[0], out.inputs[0]); return m
    g = N.new('ShaderNodeNewGeometry'); e = N.new('ShaderNodeEmission'); L.new(g.outputs['Backfacing'], e.inputs[1]); L.new(e.outputs[0], out.inputs[0]); return m
BACK = [backs(n) for n in names]
def mesh(n):
    p, u, c, m = (D[f'{n}|{k}'] for k in 'pucm'); me = bpy.data.meshes.new(n); k = len(p); me.vertices.add(k); me.vertices.foreach_set('co', p.ravel()); me.loops.add(k); me.loops.foreach_set('vertex_index', np.arange(k, dtype=np.int32)); me.polygons.add(k // 3); me.polygons.foreach_set('loop_start', np.arange(0, k, 3, dtype=np.int32)); me.polygons.foreach_set('loop_total', np.full(k // 3, 3, np.int32)); used = np.unique(m); [me.materials.append(MATS[i]) for i in used]; me.polygons.foreach_set('material_index', np.searchsorted(used, m).astype(np.int32)); me.uv_layers.new(name='UV').data.foreach_set('uv', u.ravel().astype(np.float32)); a = me.color_attributes.new('col', 'FLOAT_COLOR', 'CORNER'); a.data.foreach_set('color', c.ravel().astype(np.float32)); me.update(); me['used'] = [int(i) for i in used]; return me
from mathutils import Matrix
col = sc.collection; inst, o0 = D['inst'], 0; t0 = time.time(); keys = {k.split('|')[0] for k in D.files if '|p' in k}; placed = [str(x) for x in D['names']]; cnt = D['count']; UNIQ = [k for k in keys if k.startswith('ground') or k in ('house', 'hall', 'shell', 'window', 'tower', 'jetty')]
for n in UNIQ: o = bpy.data.objects.new(n, mesh(n)); o.color = (1, 1, 1, .6); col.objects.link(o)
for n, c in zip(placed, cnt):
    A = inst[o0:o0 + c]; o0 += c
    if n in ('lamp', 'lamp_old', 'bench', 'bin', 'pole', 'boat', 'swings'): continue
    me = mesh(n)
    for q in A: o = bpy.data.objects.new(n, me); o.matrix_world = Matrix(np.vstack([q[:12].reshape(3, 4), [0, 0, 0, 1]]).tolist()); o.color = tuple(float(v) for v in q[12:16]); col.objects.link(o)
print('scene', len(col.objects), 'objects', round(time.time() - t0, 1), 's', flush=True)
# ---- the sky, same formula as in the film, without the disc of the sun
h, w = 256, 512; th = (np.arange(h) + .5) / h * np.pi - np.pi / 2; ph = (np.arange(w) + .5) / w * 2 * np.pi; y_, x_ = np.meshgrid(th, ph, indexing='ij'); d = np.stack([-np.cos(y_) * np.cos(x_ - np.pi) * -1, np.cos(y_) * np.sin(x_ - np.pi) * -1, np.sin(y_)], -1)
ss = lambda a, b, x: (lambda t: t * t * (3 - 2 * t))(np.clip((x - a) / (b - a), 0, 1))[..., None]; mix = lambda a, b, k: a * (1 - k) + b * k; e = d[..., 2]
def sky(d): e = d[..., 2]; c = np.clip(d @ SUN, 0, 1)[..., None]; z = mix(np.array([1.30, .98, .64]), np.array([.42, .56, .74]), ss(-.02, .62, e)); z = mix(z, np.array([.62, .52, .40]), ss(.03, -.10, e)); return (z + np.array([1, .74, .40]) * (2.6 * c ** 18 + 7 * c ** 130)) * 1.9
W_ = bpy.data.worlds.new('w'); sc.world = W_; W_.use_nodes = True; nt = W_.node_tree; bg = nt.nodes['Background']
ci = bpy.data.images.new('sky', w, h, float_buffer=True, alpha=False); ci.colorspace_settings.name = 'Non-Color'
# blender: u = -atan2(y, x) / 2pi + .5, v = atan2(z, hypot(x, y)) / pi + .5
uu = (np.arange(w) + .5) / w; az = (.5 - uu) * 2 * np.pi; vv = (np.arange(h) + .5) / h; el = (vv - .5) * np.pi; EL, AZ = np.meshgrid(el, az, indexing='ij'); d = np.stack([np.cos(EL) * np.cos(AZ), np.cos(EL) * np.sin(AZ), np.sin(EL)], -1); px = np.ones((h, w, 4), np.float32); px[..., :3] = sky(d); ci.pixels.foreach_set(px.ravel()); env = nt.nodes.new('ShaderNodeTexEnvironment'); env.image = ci; nt.links.new(env.outputs[0], bg.inputs[0])
W_.cycles.sampling_method = 'MANUAL'; W_.cycles.sample_map_resolution = 512
sl = bpy.data.lights.new('sun', 'SUN'); so = bpy.data.objects.new('sun', sl); col.objects.link(so); E = np.array([11.5, 8.6, 5.3]); sl.energy = float(E.max()); sl.color = tuple(float(v) for v in E / E.max()); sl.angle = math.radians(.6); from mathutils import Vector; so.rotation_mode = 'QUATERNION'; so.rotation_quaternion = Vector(SUN.tolist()).to_track_quat('Z', 'Y')
pl = bpy.data.lights.new('portal', 'AREA'); pl.shape = 'RECTANGLE'; pl.size, pl.size_y = WIN['x1'] - WIN['x0'], WIN['z1'] - WIN['z0']; pl.cycles.is_portal = True; po = bpy.data.objects.new('portal', pl); col.objects.link(po); po.location = (0, H + 4.5, (WIN['z0'] + WIN['z1']) / 2); po.rotation_euler = (math.radians(-90), 0, 0)
# ---- grids
Mh = np.eye(4); Mh[:3, :3] = np.stack([[0, 0, 1], [0, 1, 0], [-1, 0, 0]], 1); Mh[:3, 3] = (H + HALL['street'], HALL['y0'], -F + HALL['s0'] - S2); Mo = np.eye(4); Mo[2, 3] = -H
GRID = dict(world=(np.eye(4), (-126., -126., -126.), 4., (64, 64, 64)), hall=(Mh, (.3, .3, .3), .6, (50, 50, 50)), house=(Mo, (70.5, -41.2, .02), .30, (64, 61, 46)))
def probes(n):
    M, o, s, c = GRID[n]; g = np.stack(np.meshgrid(*[np.arange(k) for k in c], indexing='ij'), -1).reshape(-1, 3) * s + o; P = g @ M[:3, :3].T + M[:3, 3]; k = len(P); dirs = np.array([[1, 0, 0], [-1, 0, 0], [0, 1, 0], [0, -1, 0], [0, 0, 1], [0, 0, -1]], float) @ M[:3, :3].T; V, UV = [], []; N = k * 6; S = int(np.ceil(np.sqrt(N))); e = .001
    a = np.where(abs(dirs[:, :1]) > .5, np.array([[0, 1., 0]]), np.array([[1., 0, 0]])); a = a - (a * dirs).sum(1, keepdims=True) * dirs; a /= np.linalg.norm(a, axis=1, keepdims=True); b = np.cross(dirs, a); tri = np.stack([-a - b, 3 * a - b, -a + 3 * b], 1) * e; co = (P[:, None, None] + tri[None]).reshape(-1, 3); i = np.arange(N); u = np.stack([i % S, i // S], -1)[:, None] + np.array([[0., 0.], [2., 0.], [0., 2.]])[None] * .999 + .0005; uv = (u / S).reshape(-1, 2)
    me = bpy.data.meshes.new('p_' + n); q = N * 3; me.vertices.add(q); me.vertices.foreach_set('co', co.astype(np.float32).ravel()); me.loops.add(q); me.loops.foreach_set('vertex_index', np.arange(q, dtype=np.int32)); me.polygons.add(N); me.polygons.foreach_set('loop_start', np.arange(0, q, 3, dtype=np.int32)); me.polygons.foreach_set('loop_total', np.full(N, 3, np.int32)); me.uv_layers.new(name='UV').data.foreach_set('uv', uv.astype(np.float32).ravel()); me.update(); ob = bpy.data.objects.new('p_' + n, me); col.objects.link(ob)
    for f in ('visible_diffuse', 'visible_glossy', 'visible_transmission', 'visible_volume_scatter', 'visible_shadow'): setattr(ob, f, False)
    m = bpy.data.materials.new('pm_' + n); m.use_nodes = True; t = m.node_tree; t.nodes.clear(); out = t.nodes.new('ShaderNodeOutputMaterial'); df = t.nodes.new('ShaderNodeBsdfDiffuse'); df.inputs[0].default_value = (1, 1, 1, 1); t.links.new(df.outputs[0], out.inputs[0]); im = bpy.data.images.new('im_' + n, S, S, float_buffer=True, alpha=False); im.colorspace_settings.name = 'Non-Color'; ti = t.nodes.new('ShaderNodeTexImage'); ti.image = im; t.nodes.active = ti; me.materials.append(m); return ob, im, N, S
sc.render.bake.margin = 0; sc.render.bake.use_clear = True; sc.render.bake.use_selected_to_active = False
def bake(n, ob, im, N, S, tag, filt, spp):
    t = time.time(); cy.samples = spp; bpy.ops.object.select_all(action='DESELECT'); ob.select_set(True); bpy.context.view_layer.objects.active = ob; bpy.ops.object.bake(type='DIFFUSE', pass_filter=filt, margin=0); a = np.empty(S * S * 4, np.float32); im.pixels.foreach_get(a); a = a.reshape(-1, 4)[:N, :3].reshape(*GRID[n][3], 6, 3); np.save(RT / f'data/bake_{n}_{tag}.npy', a.astype(np.float32)); print(f'{n} {tag}: mean {a.mean():.4f} max {a.max():.2f}  {time.time() - t:.0f} s', flush=True)
todo = [g for g in GRID if not ONLY or g in ONLY]; P = {g: probes(g) for g in todo}
for g in todo:                                                                       # other grids' specks are invisible anyway, yet leave them out
    for k, v in P.items(): v[0].hide_render = k != g
    so.hide_render = True; bg.inputs[1].default_value = 1; bake(g, *P[g], 'sky', {'DIRECT', 'INDIRECT'}, SPP)
    so.hide_render = False; bg.inputs[1].default_value = 0; ks = [m for m in MATS if m.name in ('lens', 'shade', 'glass')]; old = []
    for m in ks:
        for q in m.node_tree.nodes:
            if q.type == 'EMISSION':
                for l in list(q.inputs[1].links): m.node_tree.links.remove(l); old.append((m, l)) if False else None
                old.append((q, q.inputs[1].default_value)); q.inputs[1].default_value = 0
    bake(g, *P[g], 'sun', {'INDIRECT'}, SPP)
    so.hide_render = True
    for q, v in old: q.inputs[1].default_value = v
    for me in bpy.data.meshes:
        if 'used' in me: [me.materials.__setitem__(i, BACK[j]) for i, j in enumerate(me['used'])]
    bake(g, *P[g], 'back', {'DIRECT', 'INDIRECT'}, 24)
    for me in bpy.data.meshes:
        if 'used' in me: [me.materials.__setitem__(i, MATS[j]) for i, j in enumerate(me['used'])]
    bg.inputs[1].default_value = 1
