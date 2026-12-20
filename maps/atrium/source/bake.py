"""blender -b data/atrium.blend -P bake.py -- unwrap                      second uv set -> data/atrium_uv.blend
blender -b data/atrium_uv.blend -P bake.py -- light SIZE SPP g0,g1,..   one lightmap (npy, float16) and one vertex-light array per lamp group
blender -b data/atrium_uv.blend -P bake.py -- dir SIZE SPP              light arriving on three tilted normals: lets normal maps react to baked light
blender -b data/atrium_uv.blend -P bake.py -- dirt SIZE SPP             R = occlusion, G = grime"""
import bpy, sys, time, math, pathlib, numpy as np
ROOT = pathlib.Path(__file__).resolve().parent; sys.path.insert(0, str(ROOT)); import light
import ctypes; ctypes.windll.kernel32.SetPriorityClass(ctypes.windll.kernel32.GetCurrentProcess(), 0x4000)
A = sys.argv[sys.argv.index('--') + 1:]; D = ROOT / 'data'; sc = bpy.context.scene; t0 = time.time()
VERTEX = ('small', 'plants', 'fx', 'globes', 'frame'); ob = {o.name: o for o in bpy.data.objects if o.type == 'MESH'}; LM = [o for n, o in ob.items() if n.split('.')[1] not in VERTEX + ('glass',)]; VL = [o for n, o in ob.items() if n.split('.')[1] in VERTEX]
def select(L): bpy.ops.object.select_all(action='DESELECT'); [o.select_set(True) for o in L]; bpy.context.view_layer.objects.active = L[0]
if A[0] == 'unwrap':
    for o in LM: u = o.data.uv_layers.get('uv1') or o.data.uv_layers.new(name='uv1'); o.data.uv_layers.active = u
    select(LM); bpy.ops.object.mode_set(mode='EDIT'); bpy.ops.mesh.select_all(action='SELECT'); bpy.ops.uv.smart_project(angle_limit=math.radians(60), margin_method='FRACTION', island_margin=.0003, area_weight=0., correct_aspect=True, scale_to_bounds=False); bpy.ops.uv.select_all(action='SELECT'); bpy.ops.uv.average_islands_scale(); bpy.ops.object.mode_set(mode='OBJECT')
    W = {'case.model': 5., 'case.plinth': 2.2, 'roof.ceiling': .6, 'lid.frame': .75, 'g1.soffit': .8, 'g2.soffit': .7, 'lounge.table': 1.4, 'desk.rack': .8}
    for o in LM:
        k = W.get(o.name, 1.); me = o.data; u = me.uv_layers['uv1'].data; a = np.empty(len(u) * 2, np.float32); u.foreach_get('uv', a); a = a.reshape(-1, 2)
        if o.name in ('lobby.floor', 'g1.floor', 'g2.floor', 'g1.soffit', 'g2.soffit', 'roof.ceiling', 'g1.band', 'g2.band'):                # rings become four strips
            for f in me.polygons:
                if abs(f.normal.z) < .5: continue
                x, y, _ = f.center; r = 1 if y > 12.3 else 2 if y < -12.3 else 3 if x > 8.2 else 4 if x < -8.2 else 0; a[f.loop_start:f.loop_start + f.loop_total, 0] += 5 * r + 30 * f.material_index
        u.foreach_set('uv', (a * k).ravel())
    bpy.ops.object.mode_set(mode='EDIT'); bpy.ops.mesh.select_all(action='SELECT'); bpy.ops.uv.select_all(action='SELECT'); bpy.ops.uv.pack_islands(rotate=True, rotate_method='CARDINAL', scale=True, margin_method='FRACTION', margin=.0007, shape_method='CONCAVE'); bpy.ops.object.mode_set(mode='OBJECT'); tot = use = 0
    for o in LM:
        me = o.data; me.calc_loop_triangles(); n = len(me.loop_triangles); li = np.empty(n * 3, int); me.loop_triangles.foreach_get('loops', li); a = np.empty(len(me.loops) * 2, np.float32); me.uv_layers['uv1'].data.foreach_get('uv', a); t = a.reshape(-1, 2)[li].reshape(-1, 3, 2); ar = abs(np.cross(t[:, 1] - t[:, 0], t[:, 2] - t[:, 0])).sum() / 2; w = np.empty(n, np.float32); me.loop_triangles.foreach_get('area', w); tot += w.sum(); use += ar; assert a.min() > -1e-4 and a.max() < 1.0001, (o.name, a.min(), a.max()); me.uv_layers.active = me.uv_layers['uv0']; print(f'{o.name:16s} {w.sum():8.1f} m2  {math.sqrt(ar / w.sum()) * 4096:6.1f} texels/m at 4096')
    print(f'covered {use:.2f} of the sheet, {tot:.0f} m2, {time.time() - t0:.0f} s'); bpy.ops.wm.save_as_mainfile(filepath=str(D / 'atrium_uv.blend'), compress=True); raise SystemExit
SIZE, SPP = int(A[1]), int(A[2]); light.materials(emission=False); groups = light.lamps(); light.cycles(SPP, threads=28); bk = sc.render.bake; sc.cycles.use_denoising = False
def join(L, name):
    for k, o in enumerate(L): me = o.data; n = len(me.vertices); a = me.attributes.new('src', 'INT', 'POINT'); a.data.foreach_set('value', np.arange(n, dtype=np.int32) + k * 1000000)
    select(L)
    if len(L) > 1: bpy.ops.object.join()
    o = bpy.context.view_layer.objects.active; o.name = name; return o
TARGET = []                                                                                           # image nodes that receive the bake
def probe(basis=None, dirt=False):
    """the surface itself answers the bake as plain white; every other ray sees the real material"""
    TARGET.clear()
    for m in bpy.data.materials:
        nt = m.node_tree; N, L = nt.nodes.new, nt.links.new; out = next(n for n in nt.nodes if n.type == 'OUTPUT_MATERIAL'); real = nt.nodes.get('REAL') or out.inputs[0].links[0].from_node; real.name = 'REAL'; [nt.nodes.remove(n) for n in list(nt.nodes) if n.name.startswith('PB')]; P = lambda t, nm: (lambda n: (setattr(n, 'name', 'PB' + nm), n)[1])(N(t))
        mix = P('ShaderNodeMixShader', 'mix'); lp = P('ShaderNodeLightPath', 'lp'); L(lp.outputs['Is Camera Ray'], mix.inputs[0]); L(real.outputs[0], mix.inputs[1]); L(mix.outputs[0], out.inputs[0])
        if dirt:
            e = P('ShaderNodeEmission', 'e'); g = P('ShaderNodeNewGeometry', 'g'); ao = P('ShaderNodeAmbientOcclusion', 'ao'); ao.samples = 16; ao.inputs['Distance'].default_value = .45; ao2 = P('ShaderNodeAmbientOcclusion', 'ao2'); ao2.samples = 16; ao2.inputs['Distance'].default_value = .09
            def noise(sc_, det, stretch=(1, 1, 1)): mp = P('ShaderNodeVectorMath', 'v'); mp.operation = 'MULTIPLY'; mp.inputs[1].default_value = stretch; L(g.outputs['Position'], mp.inputs[0]); n = P('ShaderNodeTexNoise', 'n'); n.inputs['Scale'].default_value = sc_; n.inputs['Detail'].default_value = det; n.inputs['Roughness'].default_value = .62; L(mp.outputs[0], n.inputs['Vector']); return n.outputs[0]
            def op(o_, a, b): x = P('ShaderNodeMath', 'm'); x.operation = o_; [L(v, x.inputs[i]) if not isinstance(v, (int, float)) else setattr(x.inputs[i], 'default_value', v) for i, v in enumerate((a, b))]; return x.outputs[0]
            big, fine, run = noise(.55, 5), noise(6., 6), noise(2.6, 4, (1, 1, .07)); nz = P('ShaderNodeSeparateXYZ', 's'); L(g.outputs['Normal'], nz.inputs[0]); side = op('SUBTRACT', 1., op('ABSOLUTE', nz.outputs[2], 0)); occ = op('SUBTRACT', 1., ao.outputs['AO']); near = op('SUBTRACT', 1., ao2.outputs['AO'])
            streak = op('MULTIPLY', op('MAXIMUM', op('MULTIPLY', op('SUBTRACT', run, .53), 4.), 0.), side); cloud = op('MAXIMUM', op('MULTIPLY', op('SUBTRACT', op('ADD', op('MULTIPLY', big, .7), op('MULTIPLY', fine, .3)), .46), 2.2), 0.)
            g_ = op('ADD', op('ADD', op('MULTIPLY', occ, op('ADD', .25, fine)), op('MULTIPLY', near, .75)), op('ADD', op('MULTIPLY', streak, .55), op('MULTIPLY', cloud, .45))); g_ = op('MINIMUM', op('MAXIMUM', g_, 0.), 1.); c = P('ShaderNodeCombineColor', 'c'); L(ao.outputs['AO'], c.inputs[0]); L(g_, c.inputs[1]); L(cloud, c.inputs[2]); L(c.outputs[0], e.inputs[0]); L(e.outputs[0], mix.inputs[2])
        else:
            d = P('ShaderNodeBsdfDiffuse', 'd'); d.inputs[0].default_value = (1, 1, 1, 1); L(d.outputs[0], mix.inputs[2])
            if basis is not None and m.name != 'leaf': nm = P('ShaderNodeNormalMap', 'nm'); nm.uv_map = 'uv0'; nm.inputs['Color'].default_value = (*[v * .5 + .5 for v in basis], 1); L(nm.outputs[0], d.inputs['Normal'])
            if m.name == 'leaf': t = P('ShaderNodeBsdfTranslucent', 't'); t.inputs[0].default_value = (1, 1, 1, 1); mm = P('ShaderNodeMixShader', 'mm'); mm.inputs[0].default_value = .45; L(d.outputs[0], mm.inputs[1]); L(t.outputs[0], mm.inputs[2]); L(mm.outputs[0], mix.inputs[2])
        im = P('ShaderNodeTexImage', 'img'); nt.nodes.active = im; TARGET.append(im)
lm = join(LM, 'LM'); lm.data.uv_layers.active = lm.data.uv_layers['uv1']; lm.data.uv_layers['uv1'].active_render = True; vl = join(VL, 'VL')
def bake(name, kind='DIFFUSE', verts=True, size=SIZE):
    t = time.time(); im = bpy.data.images.new(name, size, size, alpha=True, float_buffer=True); im.colorspace_settings.name = 'Non-Color'; im.generated_color = (0, 0, 0, 0)
    for n in TARGET: n.image = im
    bk.use_pass_direct = bk.use_pass_indirect = True; bk.use_pass_color = False; bk.margin = 6; bk.margin_type = 'EXTEND'; bk.use_clear = True; select([lm]); bk.target = 'IMAGE_TEXTURES'; kw = dict(pass_filter={'DIRECT', 'INDIRECT'}) if kind == 'DIFFUSE' else {}; bpy.ops.object.bake(type=kind, **kw); a = np.empty(size * size * 4, np.float32); im.pixels.foreach_get(a); a = a.reshape(size, size, 4)[::-1]; np.save(D / f'{name}.npy', a.astype(np.float16)); bpy.data.images.remove(im); print(f'BAKED {name} mean {a[a[..., 3] > 0][:, :3].mean(0)} max {a[..., :3].max():.1f}  {time.time() - t:.0f} s', flush=True)
    if not verts: return
    t = time.time(); c = vl.data.color_attributes.get('lit') or vl.data.color_attributes.new('lit', 'FLOAT_COLOR', 'POINT'); vl.data.color_attributes.active_color = c; select([vl]); bk.target = 'VERTEX_COLORS'; sp = sc.cycles.samples; sc.cycles.samples = max(256, SPP * 3); bpy.ops.object.bake(type=kind, **kw); sc.cycles.samples = sp; n = len(vl.data.vertices); v = np.empty(n * 4, np.float32); c = vl.data.color_attributes['lit']; c.data.foreach_get('color', v); s = np.empty(n, np.int32); vl.data.attributes['src'].data.foreach_get('value', s); np.savez(D / f'{name}_v.npz', src=s, lit=v.reshape(-1, 4)[:, :3]); print(f'BAKED {name} vertices {v.reshape(-1, 4)[:, :3].mean(0)}  {time.time() - t:.0f} s', flush=True)
open(D / 'vl_order.txt', 'w').write('\n'.join(o for o, _ in [(n, 0) for n in ob if n.split('.')[1] in VERTEX]))
on = lambda g: [setattr(o, 'hide_render', k not in g) for k, L in groups.items() for o in L]
if A[0] == 'light':
    probe()
    for g in (A[3].split(',') if len(A) > 3 else '0123'): on([int(g)]); bake(f'lm{g}')
if A[0] == 'dir':
    on([0, 1, 2, 3]); r = math.sqrt(2 / 3); h = 1 / math.sqrt(3)
    for i, b in enumerate(((r, 0, h), (-r / 2, r * math.sqrt(3) / 2, h), (-r / 2, -r * math.sqrt(3) / 2, h))): probe(b); bake(f'dir{i}', verts=False)
if A[0] == 'dirt': probe(dirt=True); on([]); bake('dirt', 'EMIT', verts=False)
print(f'DONE {time.time() - t0:.0f} s')
