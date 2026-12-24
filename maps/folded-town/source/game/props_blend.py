"""props_blend.py: every prop once more with few triangles, its colours, roughness and small shapes baked from the full one. processor only
   blender -b --factory-startup -P game/props_blend.py -- names...      -> game/work/props/<name>.npz, <name>.png, <name>_normal.png, <name>_rough.png"""
import bpy, sys, os, numpy as np, pathlib, time
ROOT = pathlib.Path(__file__).resolve().parent.parent; OUT = ROOT / 'game/work/props'; FACES = dict(car_sedan=12500, car_wagon=12500, car_red=12500, hydrant=5000, mailbox=1800, armchair=4500, sofa=5000, umbrella=8000); SIZE = 1024
def picture(name, a, data=True):
    im = bpy.data.images.new(name, a.shape[1], a.shape[0], alpha=False, float_buffer=False); im.colorspace_settings.name = 'Non-Color' if data else 'sRGB'; q = np.ones(a.shape[:2] + (4,), 'f4'); q[..., :3] = a[..., :3] / 255.; im.pixels.foreach_set(q.ravel()); im.update(); return im       # first row of the array is v = 0, as in Blender
def emit(name, im):
    m = bpy.data.materials.new(name); m.use_nodes = True; t = m.node_tree; t.nodes.clear(); o = t.nodes.new('ShaderNodeOutputMaterial'); e = t.nodes.new('ShaderNodeEmission'); i = t.nodes.new('ShaderNodeTexImage'); i.image = im; t.links.new(i.outputs[0], e.inputs[0]); t.links.new(e.outputs[0], o.inputs[0]); return m, i
def P0(o): v = np.empty(len(o.data.vertices) * 3, 'f4'); o.data.vertices.foreach_get('co', v); v = v.reshape(-1, 3); return v.min(0), v.max(0)
def go(n):
    t0 = time.time(); bpy.ops.wm.read_factory_settings(use_empty=True); s = bpy.context.scene; s.render.engine = 'CYCLES'; s.cycles.device = 'CPU'; s.cycles.samples = 4; s.render.threads_mode = 'FIXED'; s.render.threads = 6; s.view_settings.view_transform = 'Standard'
    z = np.load(ROOT / f'assets/{n}.npz'); v, F, uv = z['v'].astype('f4'), z['i'].astype('i4'), z['u'].astype('f4'); me = bpy.data.meshes.new('hi'); me.from_pydata(v.tolist(), [], F.tolist()); u = me.uv_layers.new(name='UV'); u.data.foreach_set('uv', uv[F.ravel()].ravel()); me.shade_smooth(); hi = bpy.data.objects.new('hi', me); s.collection.objects.link(hi)
    # welded copy with few triangles
    lo = hi.copy(); lo.name = 'lo'; lo.data = me.copy(); s.collection.objects.link(lo); bpy.context.view_layer.objects.active = lo; hi.select_set(False); lo.select_set(True); bpy.ops.object.mode_set(mode='EDIT'); bpy.ops.mesh.select_all(action='SELECT'); bpy.ops.mesh.remove_doubles(threshold=1e-5); bpy.ops.object.mode_set(mode='OBJECT')
    while lo.data.uv_layers: lo.data.uv_layers.remove(lo.data.uv_layers[0])
    if n.startswith('car'):                                                # pinched edges stop the simplifier here: the cars come from props_lite.py
        q = np.load(OUT / f'{n}_lite.npz'); x = bpy.data.meshes.new('lo'); x.from_pydata(q['v'].tolist(), [], q['i'].tolist()); x.shade_smooth(); lo.data = x
    for _ in range(6):                                                     # it stops early at pinched places
        k = len(lo.data.polygons)
        if k <= FACES[n] * 1.05: break
        d = lo.modifiers.new('d', 'DECIMATE'); d.ratio = FACES[n] / k; d.use_collapse_triangulate = True; bpy.ops.object.modifier_apply(modifier='d')
        if len(lo.data.polygons) > k * .97: break
    lo.data.set_sharp_from_angle(angle=np.radians(42)); lo.data.uv_layers.new(name='UV'); bpy.ops.object.mode_set(mode='EDIT'); bpy.ops.mesh.select_all(action='SELECT'); bpy.ops.uv.smart_project(angle_limit=np.radians(62), island_margin=.003, area_weight=.2); bpy.ops.object.mode_set(mode='OBJECT')
    # the hi mesh keeps its own normals (they carry the soft shapes)
    hi.data.normals_split_custom_set_from_vertices(z['n'].astype('f4').tolist()); size = float(np.ptp(v, axis=0).max()); hi.select_set(True); lo.select_set(True); bpy.context.view_layer.objects.active = lo
    tgt = bpy.data.materials.new('lo'); tgt.use_nodes = True; node = tgt.node_tree.nodes.new('ShaderNodeTexImage'); tgt.node_tree.nodes.active = node; lo.data.materials.clear(); lo.data.materials.append(tgt); hi.data.materials.clear(); m, i = emit('src', picture('col', z['col'], False)); hi.data.materials.append(m); rough = picture('mr', np.repeat(z['mr'][..., 1:2], 3, 2))
    for kind, src, sfx in (('EMIT', i.image, ''), ('EMIT', rough, '_rough'), ('NORMAL', None, '_normal')):
        if src: i.image = src
        im = bpy.data.images.new('b' + sfx, SIZE, SIZE, alpha=False); im.colorspace_settings.name = 'sRGB' if sfx == '' else 'Non-Color'; node.image = im
        bpy.ops.object.bake(type=kind, use_selected_to_active=True, cage_extrusion=size * .006, max_ray_distance=size * .02, margin=6, margin_type='EXTEND', use_clear=True); im.filepath_raw = str(OUT / f'{n}{sfx}.png'); im.file_format = 'PNG'; im.save()
    # how open every corner is, with the ground under it; and the shade that the thing lays on the ground
    hi.hide_render = True; w = bpy.data.worlds.new('w'); s.world = w; w.light_settings.distance = 2.5; s.cycles.samples = 128; b0, b1 = P0(lo); pad = .55 if n.startswith('car') else .30; nx, ny = [int(np.ceil((b1[k] - b0[k] + 2 * pad) / (.12 if n.startswith('car') else .05))) for k in (0, 1)]
    X, Y = np.meshgrid(np.linspace(b0[0] - pad, b1[0] + pad, nx + 1), np.linspace(b0[1] - pad, b1[1] + pad, ny + 1), indexing='ij'); gv = np.c_[X.ravel(), Y.ravel(), np.zeros(X.size)]; a = (np.arange(nx)[:, None] * (ny + 1) + np.arange(ny)).ravel(); gf = np.c_[a, a + ny + 1, a + ny + 2, a + 1]; gm = bpy.data.meshes.new('ground'); gm.from_pydata(gv.tolist(), [], gf.tolist()); ground = bpy.data.objects.new('ground', gm); s.collection.objects.link(ground); gm.materials.append(bpy.data.materials.new('g'))
    s.render.bake.target = 'VERTEX_COLORS'; AO = {}
    for ob in (lo, ground):
        at = ob.data.color_attributes.new('ao', 'FLOAT_COLOR', 'POINT'); ob.data.color_attributes.active_color = at; bpy.ops.object.select_all(action='DESELECT'); ob.select_set(True); bpy.context.view_layer.objects.active = ob; bpy.ops.object.bake(type='AO', use_selected_to_active=False, target='VERTEX_COLORS'); c = np.empty(len(ob.data.vertices) * 4, 'f4'); ob.data.color_attributes['ao'].data.foreach_get('color', c); AO[ob.name] = c.reshape(-1, 4)[:, 0]
    s.render.bake.target = 'IMAGE_TEXTURES'; e = np.minimum(np.minimum(X - X.min(), X.max() - X), np.minimum(Y - Y.min(), Y.max() - Y)).ravel() / pad; shade = (1 - AO['ground']) * np.clip(e, 0, 1) ** .8
    M = lo.data; M.calc_loop_triangles(); L = np.empty(len(M.loop_triangles) * 3, 'i4'); M.loop_triangles.foreach_get('loops', L); lv = np.empty(len(M.loops), 'i4'); M.loops.foreach_get('vertex_index', lv); P = np.empty(len(M.vertices) * 3, 'f4'); M.vertices.foreach_get('co', P); N = np.empty(len(M.loops) * 3, 'f4'); M.corner_normals.foreach_get('vector', N); U = np.empty(len(M.loops) * 2, 'f4'); M.uv_layers[0].data.foreach_get('uv', U)
    np.savez(OUT / f'{n}.npz', a=AO['lo'][lv[L]], gv=gv, gi=np.r_[gf[:, :3], gf[:, [0, 2, 3]]], ga=shade, v=P.reshape(-1, 3)[lv[L]], n=N.reshape(-1, 3)[L], u=U.reshape(-1, 2)[L]); print('PROP', n, len(F), '->', len(L) // 3, 'triangles', round(time.time() - t0), 's', flush=True)
for n in sys.argv[sys.argv.index('--') + 1:] or FACES: go(n)
