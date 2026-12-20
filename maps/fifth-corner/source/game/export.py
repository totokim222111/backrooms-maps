"""blender -b data/fifth_uv.blend -P game/export.py      the place as glTF -> game/out/{fifth_corner.glb,fifth_corner_collision.glb,variants/*.glb,props/*.glb}, game/tmp/export.json
Everything is flat and at rest in the main file: the bending happens in the vertex shader (warps/). variants/ holds the two bent parts as plain meshes for engines without one."""
import bpy, bmesh, sys, json, math, pathlib, numpy as np
from mathutils import Matrix, Vector
ROOT = pathlib.Path(__file__).resolve().parents[1]; sys.path.insert(0, str(ROOT)); import dim; from dim import *; import light
O, T = ROOT / 'game/out', ROOT / 'game/tmp'; [(O / p).mkdir(parents=True, exist_ok=True) for p in ('props', 'variants')]; X = O / 'textures'; sc = bpy.context.scene
REG = dict(a='corridor_a', b='corridor_b', dn='corridor_d_north', ds='corridor_d_south', r='room', e='fifth', hall='hall'); MAT = dict(lens='lamp_yellow', lensred='lamp_red', lensblue='lamp_blue', lensup='lamp_yellow_up', lensoff='lamp_dead')
# ---------------------------------------------------------------- materials that glTF understands
def img(f, srgb): i = bpy.data.images.get(f) or bpy.data.images.load(str(X / f)); i.colorspace_settings.name = 'sRGB' if srgb else 'Non-Color'; return i
def materials():
    for m in list(bpy.data.materials):
        k = m.name
        if m.get('done'): continue
        m['done'] = 1; m.use_nodes = True; nt = m.node_tree; nt.nodes.clear(); N, L = nt.nodes.new, nt.links.new; out, b = N('ShaderNodeOutputMaterial'), N('ShaderNodeBsdfPrincipled'); L(b.outputs[0], out.inputs[0]); m.use_backface_culling = True
        if k in light.EMIT: c, s = light.EMIT[k]; b.inputs['Base Color'].default_value = (0, 0, 0, 1); b.inputs['Emission Color'].default_value = (*c, 1); b.inputs['Emission Strength'].default_value = s; m.name = MAT[k]; continue
        if k in light.PLAIN:
            c, r, me = light.PLAIN[k]; b.inputs['Base Color'].default_value = (*c, 1); b.inputs['Roughness'].default_value = r
            if k == 'glass': b.inputs['Alpha'].default_value = .12; m.surface_render_method = 'BLENDED'; m.use_backface_culling = False
            m.name = MAT.get(k, k); continue
        uv = N('ShaderNodeUVMap'); uv.uv_map = 'uv0'; c, o, n = (N('ShaderNodeTexImage') for _ in range(3)); c.image, o.image, n.image = img(k + '_color.jpg', 1), img(k + '_orm.jpg', 0), img(k + '_normal.jpg', 0); [L(uv.outputs[0], x.inputs[0]) for x in (c, o, n)]
        L(c.outputs[0], b.inputs['Base Color']); sp = N('ShaderNodeSeparateColor'); L(o.outputs[0], sp.inputs[0]); L(sp.outputs[1], b.inputs['Roughness']); L(sp.outputs[2], b.inputs['Metallic']); nm = N('ShaderNodeNormalMap'); nm.uv_map = 'uv0'; L(n.outputs[0], nm.inputs[1]); L(nm.outputs[0], b.inputs['Normal'])
materials()
def empty(name, parent=None, at=(0, 0, 0)): e = bpy.data.objects.new(name, None); sc.collection.objects.link(e); e.parent = parent; e.location = at; return e
def lit_attr(me, rgb): a = me.attributes.get('_LIGHT') or me.attributes.new('_LIGHT', 'FLOAT_COLOR', 'POINT'); a.data.foreach_set('color', np.c_[rgb, np.ones(len(rgb))].astype(np.float32).ravel())
def active(me): me.color_attributes.active_color = me.color_attributes['Color']; me.color_attributes.render_color_index = me.color_attributes.find('Color')
# ---------------------------------------------------------------- baked light per vertex for everything small
order = {n: i for i, n in enumerate((ROOT / 'data/vl_order.txt').read_text().split())}; z = np.load(T / 'vl.npz'); src, lit = z['src'].astype(np.int64), z['lit']; OB = {}
for o in [o for o in bpy.data.objects if o.type == 'MESH']:
    me, old = o.data, o.name; active(me)
    if old in order:
        n = len(me.vertices); i = np.searchsorted(src, order[old] * 1000000 + np.arange(n)); assert (src[i] == order[old] * 1000000 + np.arange(n)).all(), old; lit_attr(me, lit[i])
        if 'uv1' in me.uv_layers: me.uv_layers.remove(me.uv_layers['uv1'])
    if old == 'r.glass' and 'uv1' in me.uv_layers: me.uv_layers.remove(me.uv_layers['uv1'])
    if old.endswith('.lid'): lit_attr(me, np.zeros((len(me.vertices), 3)))                                  # black plates over the ceiling tiles
    a, b = old.split('.'); o.name = me.name = f'{REG[a]}_{b}'; OB[o.name] = o
root = empty('fifth_corner'); RE = {r: empty(n, root) for r, n in REG.items()}; ALL = [root, *RE.values()]
axis = Vector((DRUM['x'], DRUM['y'], 0)); dr = OB['room_drum']; dr.data.transform(Matrix.Translation(-axis)); dr.name = 'drum'; dr.location = axis
for n, o in OB.items(): o.parent = RE[next(r for r, q in REG.items() if n.startswith(q + '_'))]; ALL.append(o)
# ---------------------------------------------------------------- hands of the clocks: one node each, they turn about their own Y in glTF (see clocks in scene.json)
CL = [('a1', 'a', (21, 0., 2.42), '-x'), ('a4', 'a', (-1.5, 1.5, 2.42), '-y'), ('e4', 'e', (-1.5, 1.5, Z_E + 2.42), '-y')]; CLOCKS = []; blk = next(m for m in bpy.data.materials if m.name == 'black')
def hand(name, l, w, b, y):
    me = bpy.data.meshes.new(name); me.from_pydata([(-w, -b, y), (w, -b, y), (w * .7, l, y), (-w * .7, l, y)], [], [(0, 1, 2, 3)]); me.uv_layers.new(name='uv0'); c = me.color_attributes.new('Color', 'FLOAT_COLOR', 'CORNER'); c.data.foreach_set('color', np.ones(16, np.float32)); lit_attr(me, np.full((4, 3), .3)); active(me); me.materials.append(blk); return me
for nm, r, c, face in CL:
    M = Matrix((((0, 0, -1), (-1, 0, 0), (0, 1, 0)) if face == '-x' else ((1, 0, 0), (0, 0, -1), (0, 1, 0)))).to_4x4(); p = empty(f'clock_{nm}', RE[r]); p.matrix_local = Matrix.Translation(c) @ M; H_ = []
    for k, (q, l, w, b) in enumerate((('hour', .085, .0065, .02), ('minute', .120, .0045, .025), ('second', .128, .0016, .035))): o = bpy.data.objects.new(f'clock_{nm}_{q}', hand(f'clock_{nm}_{q}', l, w, b, .016 + k * .003)); sc.collection.objects.link(o); o.parent = p; o.rotation_euler = (0, 0, -(dict(hour=(3 + 33 / 60) / 12, minute=33 / 60, second=0.)[q]) * 2 * math.pi); ALL.append(o); H_.append(o.name)
    ALL.append(p); CLOCKS.append(dict(region=REG[r], hour=H_[0], minute=H_[1], second=H_[2]))
bpy.context.view_layer.update(); REP = {}
def gltf(path, objs, custom=True):
    bpy.ops.object.select_all(action='DESELECT'); [o.select_set(True) for o in objs]
    bpy.ops.export_scene.gltf(filepath=str(path), export_format='GLB', use_selection=True, export_yup=True, export_apply=False, export_animations=False, export_skins=False, export_morph=False, export_lights=False, export_cameras=False, export_extras=False, export_image_format='AUTO', export_attributes=custom, export_vertex_color='ACTIVE', export_all_vertex_colors=False, export_tangents=False); REP[path.name] = path.stat().st_size; print('GLB', path.name, round(path.stat().st_size / 1e6, 2), 'MB', flush=True)
tris = lambda L: sum(len(p.vertices) - 2 for o in L if o.type == 'MESH' for p in o.data.polygons)
gltf(O / 'fifth_corner.glb', ALL); REP['triangles'] = tris(ALL); REP['clocks'] = CLOCKS
# ---------------------------------------------------------------- the tile that comes down in the fifth corner: eleven pieces and one animation. Origin: on the floor, straight below its hole
def falling_tile():
    Z = np.load(ROOT / 'data/tile.npz'); TRK, cen = Z['track'], Z['cen']; polys = np.split(Z['polys'], np.cumsum(Z['count'])[:-1]); FPS = int(Z['fps']); nf = 60; th = .009; e = empty('broken_tile', None, (0, 0, 0)); L_ = [e]; sc.render.fps = FPS; sc.frame_start, sc.frame_end = 0, nf; mt = next(m for m in bpy.data.materials if m.name == 'ctile'); lo = []
    for k, P0 in enumerate(polys):
        bm = bmesh.new(); L = bm.loops.layers.uv.new('uv0'); c = cen[k]; up, dn_ = ([bm.verts.new((x, y, h)) for x, y in P0] for h in (th, -th)); m = len(P0); F = [bm.faces.new(up), bm.faces.new(dn_[::-1])]
        for f, q in zip(F, (P0, P0[::-1])): [setattr(l[L], 'uv', ((x + c[0]) / 1.2 + .3, (y + c[1]) / 1.2 + .3)) for l, (x, y) in zip(f.loops, q)]
        for i in range(m): j = (i + 1) % m; f = bm.faces.new((up[i], dn_[i], dn_[j], up[j])); [setattr(l[L], 'uv', (.02 + .01 * a, .02)) for a, l in enumerate(f.loops)]
        bmesh.ops.recalc_face_normals(bm, faces=bm.faces); me = bpy.data.meshes.new(f'piece_{k + 1:02d}'); bm.to_mesh(me); bm.free(); cc = me.color_attributes.new('Color', 'FLOAT_COLOR', 'CORNER'); cc.data.foreach_set('color', np.ones(len(me.loops) * 4, np.float32)); lit_attr(me, np.full((len(me.vertices), 3), 1.) * np.array([.42, .34, .21])); active(me); me.materials.append(mt); o = bpy.data.objects.new(me.name, me); sc.collection.objects.link(o); o.parent = e; o.rotation_mode = 'QUATERNION'; last = None; L_.append(o)
        for i in range(nf + 1):
            M = Matrix([*TRK[i, k].tolist(), (0, 0, 0, 1)]); q = M.to_quaternion(); last is not None and q.make_compatible(last); last = q.copy(); o.location, o.rotation_quaternion = M.to_translation() - Vector((TILE['x'], TILE['y'], 0)), q; o.keyframe_insert('location', frame=i); o.keyframe_insert('rotation_quaternion', frame=i)
        lo.append(o.location.z)
    print('tile: from', round(float(TRK[0, 0, 2, 3]), 2), 'to', round(min(lo), 3)); sc.frame_set(0); bpy.ops.object.select_all(action='DESELECT'); [o.select_set(True) for o in L_]; p = O / 'props/broken_tile.glb'
    bpy.ops.export_scene.gltf(filepath=str(p), export_format='GLB', use_selection=True, export_yup=True, export_apply=False, export_animations=True, export_animation_mode='SCENE', export_anim_scene_split_object=False, export_frame_range=True, export_force_sampling=True, export_optimize_animation_size=True, export_skins=False, export_morph=False, export_lights=False, export_cameras=False, export_extras=False, export_image_format='AUTO', export_attributes=True, export_vertex_color='ACTIVE', export_all_vertex_colors=False, export_tangents=False); REP['broken_tile'] = [p.stat().st_size, tris(L_)]; print('GLB broken_tile.glb', round(p.stat().st_size / 1e6, 2), 'MB')
falling_tile()
# ---------------------------------------------------------------- the bent parts as plain meshes
def twist(P, N, th=2 * math.pi): v = np.clip((-4.5 - P[:, 1]) / 18, 0, 1); a = th * v * v * (3 - 2 * v); da = -th * 6 * v * (1 - v) / 18; c, s = np.cos(a), np.sin(a); x, z_ = P[:, 0] - 19.5, P[:, 2] - 1.5; Q = np.c_[19.5 + c * x - s * z_, P[:, 1], 1.5 + s * x + c * z_]; m1 = N[:, 1] - da * (-z_ * N[:, 0] + x * N[:, 2]); n = np.c_[c * N[:, 0] - s * N[:, 2], m1, s * N[:, 0] + c * N[:, 2]]; return Q, n
def fold(P, N, f_=1.): s = np.maximum(-37.5 - P[:, 1], 0); k = f_ / 13; a = np.minimum(s, math.pi * 13); f = a * k; c, n_ = np.cos(f), np.sin(f); on = s > 0; Q = np.where(on[:, None], np.c_[P[:, 0], -37.5 - n_ / k - c * (s - a) + n_ * P[:, 2], (1 - c) / k + n_ * (s - a) + c * P[:, 2]], P); st = np.where(s < math.pi * 13, 1 - k * P[:, 2], 1.); t = -N[:, 1] / st; n = np.where(on[:, None], np.c_[N[:, 0], -c * t + n_ * N[:, 2], n_ * t + c * N[:, 2]], N); return Q, n
def variant(name, region, fn, grid):
    L_ = []
    for n in [n for n in OB if n.startswith(REG[region] + '_') and (region != 'b' or not n.startswith('corridor_d'))]:
        me = OB[n].data.copy(); ln = len(me.loops); vi = np.empty(ln, np.int32); me.loops.foreach_get('vertex_index', vi); P = np.empty(len(me.vertices) * 3, np.float32); me.vertices.foreach_get('co', P); P = P.reshape(-1, 3).astype(float); N = np.empty(ln * 3, np.float32); me.corner_normals.foreach_get('vector', N); N = N.reshape(-1, 3).astype(float); Q, _ = fn(P, np.zeros_like(P)); _, NN = fn(P[vi], N); NN /= np.maximum(np.linalg.norm(NN, axis=1), 1e-9)[:, None]; me.vertices.foreach_set('co', Q.astype(np.float32).ravel()); me.update(); me.normals_split_custom_set(NN.tolist()); active(me); o = bpy.data.objects.new(f'{name}_{n.split("_")[-1]}', me); sc.collection.objects.link(o); L_.append(o)
    e = empty(name); [setattr(o, 'parent', e) for o in L_]; bpy.context.view_layer.update(); gltf(O / 'variants' / f'{name}.glb', [e] + L_); C = []
    for nm, (P, F) in grid.items(): Q, _ = fn(np.array(P, float), np.zeros((len(P), 3))); me = bpy.data.meshes.new(nm); me.from_pydata(Q.tolist(), [], F); o = bpy.data.objects.new(nm + '-colonly', me); sc.collection.objects.link(o); C.append(o)
    bpy.context.view_layer.update(); gltf(O / 'variants' / f'{name}_collision.glb', C, False)
def sheet(p0, du, dv, nu, nv): P = [tuple(np.add(p0, np.multiply(du, i / nu) + np.multiply(dv, j / nv))) for i in range(nu + 1) for j in range(nv + 1)]; w = nv + 1; return P, [(i * w + j, (i + 1) * w + j, (i + 1) * w + j + 1, i * w + j + 1) for i in range(nu) for j in range(nv)]
variant('corridor_b_twisted', 'b', twist, dict(floor=sheet((18, -25.5, 0), (3, 0, 0), (0, 24, 0), 6, 96), ceiling=sheet((18, -1.5, 3), (3, 0, 0), (0, -24, 0), 6, 96), west=sheet((18, -1.5, 0), (0, 0, 3), (0, -24, 0), 6, 96), east=sheet((21, -25.5, 0), (0, 0, 3), (0, 24, 0), 6, 96)))
segs, hl = maze(); HX0, HX1, HY0, HY1 = HALL['x0'], HALL['x1'], HALL['y0'], HALL['y1']; HW = {}; V, F = [], []
for (x0, y0), (x1, y1) in segs:
    a0, a1, b0, b1 = min(x0, x1) - .1, max(x0, x1) + .1, min(y0, y1) - .1, max(y0, y1) + .1; n = max(1, math.ceil((b1 - b0) / .75)); ys = np.linspace(b0, b1, n + 1); b = len(V); V += [(x, y, z_) for y in ys for x, z_ in ((a0, 0), (a1, 0), (a1, 3.03), (a0, 3.03))]; F += [(b + i * 4 + j, b + i * 4 + (j + 1) % 4, b + i * 4 + 4 + (j + 1) % 4, b + i * 4 + 4 + j) for i in range(n) for j in range(4)] + [(b + 3, b + 2, b + 1, b), (b + n * 4, b + n * 4 + 1, b + n * 4 + 2, b + n * 4 + 3)]
variant('hall_folded', 'hall', fold, dict(floor=sheet((HX0, HY1, 0), (HX1 - HX0, 0, 0), (0, HY0 - HY1, 0), 4, 112), walls=(V, F)))
# ---------------------------------------------------------------- collision of the flat map: closed boxes
COLL = []
def solid(name, verts, faces):
    bm = bmesh.new(); V = [bm.verts.new(v) for v in verts]; [bm.faces.new([V[i] for i in f]) for f in faces]; bmesh.ops.recalc_face_normals(bm, faces=bm.faces); bmesh.ops.triangulate(bm, faces=bm.faces); me = bpy.data.meshes.new(name); bm.to_mesh(me); bm.free(); o = bpy.data.objects.new(name + '-colonly', me); sc.collection.objects.link(o); COLL.append(o); return o
def cube(name, x0, x1, y0, y1, z0, z1): return solid(name, [(x, y, z_) for x in (x0, x1) for y in (y0, y1) for z_ in (z0, z1)], [(0, 1, 3, 2), (4, 6, 7, 5), (0, 4, 5, 1), (2, 3, 7, 6), (0, 2, 6, 4), (1, 5, 7, 3)])
W_ = .2
def wallx(n, x0, x1, y, s, z0=0., h=3.2): cube(n, x0, x1, *sorted((y, y + s * W_)), z0, z0 + h)                          # s: the side the wall is thick on
def wally(n, x, y0, y1, s, z0=0., h=3.2): cube(n, *sorted((x, x + s * W_)), min(y0, y1), max(y0, y1), z0, z0 + h)
def slab(n, x0, x1, y0, y1, z0=0.): cube('floor_' + n, x0, x1, y0, y1, z0 - .3, z0); cube('ceiling_' + n, x0, x1, y0, y1, z0 + 3., z0 + 3.2)
slab('a', -3.2, 21.2, -1.5, 1.7); wallx('a_north', -3.2, 21.2, 1.5, 1); wallx('a_south', 0., 18., -1.5, -1); wally('a_east', 21, 1.7, -25.5, 1); wally('a_west', -3, 1.7, -4.5, -1)
slab('b', 17.8, 21.2, -25.5, -1.5); wally('b_west', 18, -1.5, -25.5, -1); slab('d_north', -3.2, .2, -4.5, -1.5); wally('d_north_east', 0, -1.7, -4.5, 1); slab('d_south', -3.2, .2, -25.5, -22.5); wally('d_south_east', 0, -22.5, -25.5, 1); wally('d_south_west', -3, -22.5, -25.5, -1)
RX0, RX1, RY0, RY1 = D['x'] - D['hx'], D['x'] + D['hx'], D['r0'], D['r1']; slab('room', RX0 - .2, RX1 + .2, RY0, RY1); wally('room_west', RX0, RY0, RY1, -1); wally('room_east', RX1, RY0, RY1, 1)
for i, (x0, x1, y, s) in enumerate(((RX0, -3, RY0, -1), (0, RX1, RY0, -1), (RX0, -3, RY1, 1), (0, RX1, RY1, 1))): wallx(f'room_end_{i + 1}', x0, x1, y, s)
gr = DRUM['r'] + .09; cube('glass_west', RX0, D['x'] - gr, D['ym'] - .045, D['ym'] + .045, 0, 3); cube('glass_east', D['x'] + gr, RX1, D['ym'] - .045, D['ym'] + .045, 0, 3)
for i, (x, s) in enumerate(((RX0 + .42, 1), (RX1 - .42, -1))):
    for j, m in enumerate((-1, 1)): ys = sorted((D['ym'] + m * 3.14, D['ym'] + m * 5.90)); cube(f'bench_{i * 2 + j + 1}', x - .28, x + .28, *ys, 0, .46); cube(f'bench_back_{i * 2 + j + 1}', *sorted((x - s * .30, x - s * .18)), *ys, .46, .84)
cube('floor_hall', HX0, HX1, HY1, HY0, -.3, 0)
for i, (x0, x1) in enumerate(((HX0, -3), (0, 18), (21, HX1))): cube(f'hall_north_{i + 1}', x0, x1, HY0, HY0 + .2, 0, 3.64)
for i, ((x0, y0), (x1, y1)) in enumerate(segs): cube(f'hall_wall_{i + 1:03d}', min(x0, x1) - .1, max(x0, x1) + .1, min(y0, y1) - .1, min(max(y0, y1) + .1, HY0), 0, 3.03)
Z = Z_E; slab('fifth', -3.2, 9.2, -1.7, 1.7, Z); slab('fifth_south', -3.2, .2, -4.5, -1.7, Z); slab('fifth_stub', 5.8, 9.2, 1.7, STUB, Z); wallx('fifth_north', -3.2, 6, 1.5, 1, Z); wallx('fifth_south_wall', 0, 9.2, -1.5, -1, Z); wally('fifth_east', 9, -1.7, STUB, 1, Z); wally('fifth_west', -3, 1.7, -4.5, -1, Z); wally('fifth_stub_west', 6, 1.5, STUB, -1, Z); wally('fifth_d_east', 0, -1.7, -4.5, 1, Z)
for nm, mid in (('south', 270), ('north', 90)):                                                     # the two leaves of the drum at rest; a game turns them together with the node "drum"
    A_ = np.radians(np.linspace(mid - DRUM['arc'] / 2, mid + DRUM['arc'] / 2, 14)); n = len(A_); V = [(DRUM['x'] + r_ * math.cos(a), DRUM['y'] + r_ * math.sin(a), z_) for a in A_ for r_ in (DRUM['r'] - .085, DRUM['r'] + .012) for z_ in (0., 2.93)]; solid(f'drum_{nm}', V, [f for i in range(n - 1) for b in (i * 4,) for f in ((b, b + 1, b + 5, b + 4), (b + 2, b + 6, b + 7, b + 3), (b + 1, b + 3, b + 7, b + 5), (b, b + 4, b + 6, b + 2))] + [(0, 2, 3, 1), (n * 4 - 4, n * 4 - 3, n * 4 - 1, n * 4 - 2)])
bpy.context.view_layer.update(); gltf(O / 'fifth_corner_collision.glb', COLL, False); REP['collision_shapes'] = len(COLL); REP['collision_triangles'] = tris(COLL)
# ---------------------------------------------------------------- props: own origin, no baked light
def prop(name, parts, origin, near=None, turn=None):
    L_ = []
    for n in parts:
        bm = bmesh.new(); bm.from_mesh(OB[n].data); bm.transform(OB[n].matrix_world)
        if near: bmesh.ops.delete(bm, geom=[f for f in bm.faces if not near(f.calc_center_median())], context='FACES')
        if not bm.faces: bm.free(); continue
        bm.transform((turn or Matrix()) @ Matrix.Translation(-Vector(origin))); me = OB[n].data.copy(); bm.to_mesh(me); bm.free(); [me.attributes.remove(me.attributes[a]) for a in ('_LIGHT',) if a in me.attributes]; [me.uv_layers.remove(me.uv_layers[u]) for u in ('uv1',) if u in me.uv_layers]; used = sorted({p.material_index for p in me.polygons}); mats = [me.materials[i] for i in used]; idx = [used.index(p.material_index) for p in me.polygons]; me.materials.clear(); [me.materials.append(m) for m in mats]; me.polygons.foreach_set('material_index', idx); active(me); o = bpy.data.objects.new(f'{name}_{n.split("_")[-1]}' if len(parts) > 1 else name, me); sc.collection.objects.link(o); L_.append(o)
    e = empty(name + '_root'); [setattr(o, 'parent', e) for o in L_]; bpy.context.view_layer.update(); gltf(O / 'props' / f'{name}.glb', [e] + L_, False); REP[name] = [REP.pop(f'{name}.glb'), tris(L_)]
bx = lambda x, y, r, lo=-9, hi=99: (lambda p: abs(p.x - x) < r and abs(p.y - y) < r and lo < p.z < hi); face = lambda d: Matrix.Rotation(math.radians({'-y': 0, '-x': 90, '+y': 180, '+x': -90}[d]), 4, 'Z')          # things on a wall: their back at the origin, looking along glTF +Z
prop('troffer', ['corridor_a_lamps', 'corridor_a_lens'], (4.5, 0, 3), lambda p: abs(p.x - 4.5) < .62 and abs(p.y) < .32); hx, hy = next((x, y) for x, y, on in hl if on and y < -60 and 5 < x < 25); prop('hanging_lamp', ['hall_lamps', 'hall_lens'], (hx, hy, 3), bx(hx, hy, .65)); prop('drum', ['drum' if 'drum' in OB else 'room_drum'], (DRUM['x'], DRUM['y'], 0))
prop('bench', ['room_chairs'], (RX0 + .42, D['ym'] + 4.52, 0), lambda p: p.x < RX0 + 1.2 and p.y > D['ym'], face('+x')); prop('plate_1', ['corridor_a_plate'], (21, 0, 1.55), lambda p: p.x > 10, face('-x')); prop('plate_4', ['corridor_a_plate'], (-1.5, 1.5, 1.55), lambda p: p.x < 10, face('-y')); prop('plate_5', ['fifth_plate'], (9, 0, Z_E + 1.55), lambda p: p.x > 5, face('-x')); prop('plate_2', ['hall_plate'], (19.5, -31.4, 1.55), lambda p: p.x > 5, face('+y')); prop('plate_3', ['hall_plate'], (-2.9, -27, 1.55), lambda p: p.x < 5, face('+x'))
OB |= {q: next(o for o in ALL if o.name == q) for q in ('clock_a1_hour', 'clock_a1_minute', 'clock_a1_second')}; RST = [OB[q].rotation_euler.copy() for q in ('clock_a1_hour', 'clock_a1_minute', 'clock_a1_second')]; [setattr(OB[f'clock_a1_{q}'], 'rotation_euler', (0, 0, a)) for q, a in (('hour', 0.), ('minute', 0.), ('second', 0.))]; bpy.context.view_layer.update(); prop('clock', ['corridor_a_small', 'clock_a1_hour', 'clock_a1_minute', 'clock_a1_second'], (21, 0, 2.42), lambda p: p.x > 20 and p.z > 2, face('-x')); [setattr(OB[q], 'rotation_euler', r) for q, r in zip(('clock_a1_hour', 'clock_a1_minute', 'clock_a1_second'), RST)]; prop('outlet', ['corridor_a_small'], (3.6, -1.5, .34), bx(3.6, -1.5, .2), face('+y'))
json.dump(REP, open(T / 'export.json', 'w'), indent=1); print(json.dumps(REP)); print('EXPORTED')
