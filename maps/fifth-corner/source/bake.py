"""blender -b data/fifth.blend -P bake.py -- unwrap                         second uv set, one sheet for the corridors and one for the hall -> data/fifth_uv.blend
blender -b data/fifth_uv.blend -P bake.py -- light SHEET GROUP SIZE SPP   SHEET corr | hall | vert,  GROUP yellow | mix (R red lamps, G fifth corner, B blue lamps)
blender -b data/fifth_uv.blend -P bake.py -- dirt SHEET SIZE SPP          R occlusion, G grime, B large clouds"""
import bpy, sys, time, math, pathlib, numpy as np
ROOT = pathlib.Path(__file__).resolve().parent; sys.path.insert(0, str(ROOT)); import light
import ctypes; ctypes.windll.kernel32.SetPriorityClass(ctypes.windll.kernel32.GetCurrentProcess(), 0x4000)
A = sys.argv[sys.argv.index('--') + 1:]; D = ROOT / 'data'; sc = bpy.context.scene; t0 = time.time()
VERTEX = ('grid', 'small', 'lamps', 'chairs', 'drum', 'plate', 'base', 'cap', 'rail', 'lens'); ob = {o.name: o for o in bpy.data.objects if o.type == 'MESH'}; part = lambda n: n.split('.')[1]; LM = [o for n, o in sorted(ob.items()) if part(n) not in VERTEX + ('glass', 'lid')]; SHEET = dict(corr=[o for o in LM if not o.name.startswith('hall')], hall=[o for o in LM if o.name.startswith('hall')]); VL = [o for n, o in sorted(ob.items()) if part(n) in VERTEX]
def select(L): bpy.ops.object.select_all(action='DESELECT'); [o.select_set(True) for o in L]; bpy.context.view_layer.objects.active = L[0]
if A[0] == 'unwrap':
    for nm, S in SHEET.items():
        for o in S: u = o.data.uv_layers.get('uv1') or o.data.uv_layers.new(name='uv1'); o.data.uv_layers.active = u
        select(S); bpy.ops.object.mode_set(mode='EDIT'); bpy.ops.mesh.select_all(action='SELECT'); bpy.ops.uv.smart_project(angle_limit=math.radians(60), margin_method='FRACTION', island_margin=.0003, area_weight=0., correct_aspect=True, scale_to_bounds=False); bpy.ops.uv.select_all(action='SELECT'); bpy.ops.uv.average_islands_scale(); bpy.ops.object.mode_set(mode='OBJECT'); W = {'hall.near': 1.9, 'hall.floor': 1., 'a.patch': 1.5, 'e.ceil': .8, 'b.ceil': .75, 'a.ceil': .8, 'r.ceil': .7, 'e.edge': .5}
        for o in S:
            me = o.data; u = me.uv_layers['uv1'].data; a = np.empty(len(u) * 2, np.float32); u.foreach_get('uv', a); a = a * W.get(o.name, 1.)
            if o.name.endswith('.ceil'):                                                                   # 600 loose tiles would waste the sheet: lay them out the way they hang
                a = a.reshape(-1, 2); k = math.sqrt(sum(p.area for p in me.polygons)); co = np.array([me.vertices[l.vertex_index].co for l in me.loops]); uvA = lambda p: abs(np.cross(a[p.loop_start + 1] - a[p.loop_start], a[p.loop_start + 2] - a[p.loop_start])); p = next(p for p in me.polygons if abs(p.normal.z) > .9); wA = abs(np.cross(co[p.loop_start + 1, :2] - co[p.loop_start, :2], co[p.loop_start + 2, :2] - co[p.loop_start, :2])); s = math.sqrt(uvA(p) / wA)
                for p in me.polygons:
                    if abs(p.normal.z) > .9 and p.center.z % 40 < 3.2: i = slice(p.loop_start, p.loop_start + p.loop_total); c = co[i, :2]; m = c.mean(0); a[i] = (m + (c - m) * 1.) * s * np.array([1, -1]) + 50
            u.foreach_set('uv', a.ravel())
        bpy.ops.object.mode_set(mode='EDIT'); bpy.ops.mesh.select_all(action='SELECT'); bpy.ops.uv.select_all(action='SELECT'); bpy.ops.uv.pack_islands(rotate=True, rotate_method='CARDINAL', scale=True, margin_method='FRACTION', margin=.0007, shape_method='CONCAVE'); bpy.ops.object.mode_set(mode='OBJECT'); tot = use = 0
        for o in S:
            me = o.data; me.calc_loop_triangles(); n = len(me.loop_triangles); li = np.empty(n * 3, int); me.loop_triangles.foreach_get('loops', li); a = np.empty(len(me.loops) * 2, np.float32); me.uv_layers['uv1'].data.foreach_get('uv', a); t = a.reshape(-1, 2)[li].reshape(-1, 3, 2); ar = abs(np.cross(t[:, 1] - t[:, 0], t[:, 2] - t[:, 0])).sum() / 2; w = np.empty(n, np.float32); me.loop_triangles.foreach_get('area', w); tot += w.sum(); use += ar; assert a.min() > -1e-4 and a.max() < 1.0001, (o.name, a.min(), a.max()); me.uv_layers.active = me.uv_layers['uv0']; print(f'{o.name:12s} {w.sum():8.1f} m2  {math.sqrt(ar / w.sum()) * 4096:6.1f} texels/m at 4096')
        print(f'{nm}: covered {use:.2f} of the sheet, {tot:.0f} m2, {time.time() - t0:.0f} s')
    bpy.ops.wm.save_as_mainfile(filepath=str(D / 'fifth_uv.blend'), compress=True); raise SystemExit
kind, sheet = A[0], A[1]; SIZE, SPP = (int(A[3]), int(A[4])) if kind == 'light' else (int(A[2]), int(A[3])); light.materials(emission=False); groups = light.lamps(pure=True); light.ghost(); light.cycles(SPP, threads=int(A[5]) if len(A) > 5 else 28); bk = sc.render.bake; sc.cycles.use_denoising = False
def join(L, name):
    for k, o in enumerate(L): me = o.data; n = len(me.vertices); a = me.attributes.new('src', 'INT', 'POINT'); a.data.foreach_set('value', np.arange(n, dtype=np.int32) + k * 1000000)
    select(L); bpy.ops.object.join(); o = bpy.context.view_layer.objects.active; o.name = name; o.visible_shadow = o.visible_diffuse = o.visible_glossy = True; return o
TARGET = []
def probe(dirt=False):
    """the surface itself answers the bake as plain white; every other ray sees the real material"""
    for m in bpy.data.materials:
        nt = m.node_tree; N, L = nt.nodes.new, nt.links.new; out = next(n for n in nt.nodes if n.type == 'OUTPUT_MATERIAL'); real = out.inputs[0].links[0].from_node; mix = N('ShaderNodeMixShader'); lp = N('ShaderNodeLightPath'); L(lp.outputs['Is Camera Ray'], mix.inputs[0]); L(real.outputs[0], mix.inputs[1]); L(mix.outputs[0], out.inputs[0])
        if dirt:
            e = N('ShaderNodeEmission'); g = N('ShaderNodeNewGeometry'); ao = N('ShaderNodeAmbientOcclusion'); ao.samples = 16; ao.inputs['Distance'].default_value = .45; ao2 = N('ShaderNodeAmbientOcclusion'); ao2.samples = 16; ao2.inputs['Distance'].default_value = .09
            def noise(sc_, det, stretch=(1, 1, 1)): mp = N('ShaderNodeVectorMath'); mp.operation = 'MULTIPLY'; mp.inputs[1].default_value = stretch; L(g.outputs['Position'], mp.inputs[0]); n = N('ShaderNodeTexNoise'); n.inputs['Scale'].default_value = sc_; n.inputs['Detail'].default_value = det; n.inputs['Roughness'].default_value = .62; L(mp.outputs[0], n.inputs['Vector']); return n.outputs[0]
            def op(o_, a, b): x = N('ShaderNodeMath'); x.operation = o_; [L(v, x.inputs[i]) if not isinstance(v, (int, float)) else setattr(x.inputs[i], 'default_value', v) for i, v in enumerate((a, b))]; return x.outputs[0]
            big, fine, run = noise(.55, 5), noise(6., 6), noise(2.6, 4, (1, 1, .07)); nz = N('ShaderNodeSeparateXYZ'); L(g.outputs['Normal'], nz.inputs[0]); side = op('SUBTRACT', 1., op('ABSOLUTE', nz.outputs[2], 0)); occ = op('SUBTRACT', 1., ao.outputs['AO']); near = op('SUBTRACT', 1., ao2.outputs['AO'])
            streak = op('MULTIPLY', op('MAXIMUM', op('MULTIPLY', op('SUBTRACT', run, .53), 4.), 0.), side); cloud = op('MAXIMUM', op('MULTIPLY', op('SUBTRACT', op('ADD', op('MULTIPLY', big, .7), op('MULTIPLY', fine, .3)), .46), 2.2), 0.)
            g_ = op('ADD', op('ADD', op('MULTIPLY', occ, op('ADD', .25, fine)), op('MULTIPLY', near, .75)), op('ADD', op('MULTIPLY', streak, .55), op('MULTIPLY', cloud, .45))); g_ = op('MINIMUM', op('MAXIMUM', g_, 0.), 1.); c = N('ShaderNodeCombineColor'); L(ao.outputs['AO'], c.inputs[0]); L(g_, c.inputs[1]); L(cloud, c.inputs[2]); L(c.outputs[0], e.inputs[0]); L(e.outputs[0], mix.inputs[2])
        else: d = N('ShaderNodeBsdfDiffuse'); d.inputs[0].default_value = (1, 1, 1, 1); L(d.outputs[0], mix.inputs[2])
        im = N('ShaderNodeTexImage'); nt.nodes.active = im; TARGET.append(im)
def image(name, o, kind):
    t = time.time(); im = bpy.data.images.new(name, SIZE, SIZE, alpha=True, float_buffer=True); im.colorspace_settings.name = 'Non-Color'; im.generated_color = (0, 0, 0, 0)
    for n in TARGET: n.image = im
    o.data.uv_layers.active = o.data.uv_layers['uv1']; o.data.uv_layers['uv1'].active_render = True; bk.use_pass_direct = bk.use_pass_indirect = True; bk.use_pass_color = False; bk.margin = 6; bk.margin_type = 'EXTEND'; bk.use_clear = True; select([o]); bk.target = 'IMAGE_TEXTURES'; bpy.ops.object.bake(type=kind, **(dict(pass_filter={'DIRECT', 'INDIRECT'}) if kind == 'DIFFUSE' else {})); a = np.empty(SIZE * SIZE * 4, np.float32); im.pixels.foreach_get(a); a = a.reshape(SIZE, SIZE, 4)[::-1]; a = narrow(a, o.data, SIZE) if name.endswith('_hall') and kind == 'DIFFUSE' else a; np.save(D / f'{name}.npy', a.astype(np.float16)); print(f'BAKED {name} mean {a[a[..., 3] > 0][:, :3].mean(0)} max {a[..., :3].max():.1f}  {time.time() - t:.0f} s', flush=True)
def narrow(a, me, n, px=16):
    """the ends of walls are a dozen texels wide, too narrow for the noise removal later on: smooth them here, each inside its own rectangle. a: image with the first row on top"""
    k = lambda s: (lambda w: w / w.sum())(np.exp(-.5 * (np.arange(-3 * s, 3 * s + 1) / s) ** 2)); u = me.uv_layers['uv1'].data; c = 0
    def blur(q, s, ax): r = min(3 * s, 10 ** 6); p = [(0, 0)] * 3; p[ax] = (r, r); e = np.pad(q, p, mode='symmetric'); return np.apply_along_axis(lambda v: np.convolve(v, k(s), 'valid'), ax, e)
    for p in me.polygons:
        if abs(p.normal.z) > .5: continue
        t = np.array([u[l].uv[:] for l in p.loop_indices]) * n; (x0, y0), (x1, y1) = np.floor(t.min(0)).astype(int), np.ceil(t.max(0)).astype(int); w, h = x1 - x0, y1 - y0
        if min(w, h) > px or max(w, h) < 24: continue
        i = (slice(max(n - y1, 0), n - y0), slice(max(x0, 0), x1)); q = a[i][..., :3].astype(np.float32); ok = a[i][..., 3] > 0; m = np.nanmean(q[ok], 0) if ok.any() else 0; q = np.where(ok[..., None] & np.isfinite(q), q, m); b = blur(blur(q, 10 if h > w else 4, 0), 10 if w >= h else 4, 1); a[i + (slice(0, 3),)] = b; c += 1
    print('smoothed', c, 'narrow faces'); return a
def verts(name, o):
    t = time.time(); c = o.data.color_attributes.new('lit', 'FLOAT_COLOR', 'POINT'); o.data.color_attributes.active_color = c; select([o]); bk.target = 'VERTEX_COLORS'; bk.use_pass_direct = bk.use_pass_indirect = True; bk.use_pass_color = False; bpy.ops.object.bake(type='DIFFUSE', pass_filter={'DIRECT', 'INDIRECT'}); n = len(o.data.vertices); v = np.empty(n * 4, np.float32); o.data.color_attributes['lit'].data.foreach_get('color', v); s = np.empty(n, np.int32); o.data.attributes['src'].data.foreach_get('value', s); np.savez(D / f'{name}.npz', src=s, lit=v.reshape(-1, 4)[:, :3]); print(f'BAKED {name} vertices {v.reshape(-1, 4)[:, :3].mean(0)}  {time.time() - t:.0f} s', flush=True)
if sheet == 'vert': open(D / 'vl_order.txt', 'w').write('\n'.join(o.name for o in VL)); T = join(VL, 'VL')
else: T = join(SHEET[sheet], 'LM')
probe(kind == 'dirt')
if kind == 'dirt': [setattr(o, 'hide_render', True) for L in groups.values() for o in L]; image(f'dirt_{sheet}', T, 'EMIT')
else:
    on = (0,) if A[2] == 'yellow' else (1, 2, 3); [setattr(o, 'hide_render', k not in on) for k, L in groups.items() for o in L]; nm = f'{A[2]}_{sheet}'; verts(nm, T) if sheet == 'vert' else image(nm, T, 'DIFFUSE')
print(f'DONE {time.time() - t0:.0f} s')
