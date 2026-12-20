"""blender -b data/atrium_uv.blend -P game/export.py      the building as glTF -> game/out/{atrium.glb,atrium_collision.glb,props/*.glb}, game/tmp/export.json"""
import bpy, bmesh, sys, json, math, pathlib, numpy as np
from mathutils import Matrix, Vector
ROOT = pathlib.Path(__file__).resolve().parents[1]; sys.path.insert(0, str(ROOT)); import dim; from dim import *; import light
O, T = ROOT / 'game/out', ROOT / 'game/tmp'; (O / 'props').mkdir(parents=True, exist_ok=True); X = O / 'textures'; HINGE = Vector((0, OY + .34, ZL)); sc = bpy.context.scene
NAME = {'g1': 'gallery1', 'g2': 'gallery2', 'cor': 'corridor', 'case': 'model', 'lid': 'lid'}; MAT = dict(lamp1='lamp_galleries', lamp2='lamp_lobby', lamp3='lamp_globes', lampdim='lamp_corridor', lampoff='lamp_dead')
# ---------------------------------------------------------------- materials that glTF understands
def img(f, srgb): i = bpy.data.images.get(f) or bpy.data.images.load(str(X / f)); i.colorspace_settings.name = 'sRGB' if srgb else 'Non-Color'; return i
for m in list(bpy.data.materials):
    k = m.name; m.use_nodes = True; nt = m.node_tree; nt.nodes.clear(); N, L = nt.nodes.new, nt.links.new; out, b = N('ShaderNodeOutputMaterial'), N('ShaderNodeBsdfPrincipled'); L(b.outputs[0], out.inputs[0]); m.use_backface_culling = k != 'leaf'
    if k in light.EMIT and k not in ('exitsign', 'indicator', 'lampoff'): c, s = light.EMIT[k]; b.inputs['Base Color'].default_value = (0, 0, 0, 1); b.inputs['Emission Color'].default_value = (*c, 1); b.inputs['Emission Strength'].default_value = s; m.name = MAT[k]; continue
    if k in light.PLAIN:
        c, r, me = light.PLAIN[k]; b.inputs['Base Color'].default_value = (*c, 1); b.inputs['Roughness'].default_value = r
        if k == 'glass': b.inputs['Alpha'].default_value = .14; m.surface_render_method = 'BLENDED'
        m.name = MAT.get(k, k); continue
    t = 'signs' if k in ('exitsign', 'indicator') else k; uv = N('ShaderNodeUVMap'); uv.uv_map = 'uv0'; c, o, n = (N('ShaderNodeTexImage') for _ in range(3)); c.image, o.image, n.image = img(t + '_color.jpg', 1), img(t + '_orm.jpg', 0), img(t + '_normal.jpg', 0); [L(uv.outputs[0], x.inputs[0]) for x in (c, o, n)]
    L(c.outputs[0], b.inputs['Base Color']); sp = N('ShaderNodeSeparateColor'); L(o.outputs[0], sp.inputs[0]); L(sp.outputs[1], b.inputs['Roughness']); L(sp.outputs[2], b.inputs['Metallic']); nm = N('ShaderNodeNormalMap'); nm.uv_map = 'uv0'; L(n.outputs[0], nm.inputs[1]); L(nm.outputs[0], b.inputs['Normal'])
    if k in light.EMIT: L(c.outputs[0], b.inputs['Emission Color']); b.inputs['Emission Strength'].default_value = light.EMIT[k][1]
# ---------------------------------------------------------------- baked light per vertex for everything small
order = {n: i for i, n in enumerate((ROOT / 'data/vl_order.txt').read_text().split())}; z = np.load(T / 'vl.npz'); src, lit = z['src'].astype(np.int64), z['lit']; OB = {}
for o in [o for o in bpy.data.objects if o.type == 'MESH']:
    me, old = o.data, o.name; me.color_attributes.active_color = me.color_attributes['Color']; me.color_attributes.render_color_index = me.color_attributes.find('Color')
    if old in order:
        n = len(me.vertices); i = np.searchsorted(src, order[old] * 1000000 + np.arange(n)); assert (src[i] == order[old] * 1000000 + np.arange(n)).all(), old; a = me.attributes.new('_LIGHT', 'FLOAT_COLOR', 'POINT'); a.data.foreach_set('color', np.c_[lit[i], np.ones(n)].astype(np.float32).ravel())
        if 'uv1' in me.uv_layers: me.uv_layers.remove(me.uv_layers['uv1'])
    if old == 'lid.glass' and 'uv1' in me.uv_layers: me.uv_layers.remove(me.uv_layers['uv1'])
    a, b = old.split('.'); o.name = me.name = f'{NAME.get(a, a)}_{b}'; OB[o.name] = o
# the wall of the model case crosses the corridor, which would block it in the copy that is 24 times larger: cut the opening out
def cut_corridor(o):
    me = o.data; bm = bmesh.new(); bm.from_mesh(me); xa, xb = -(WX + .62) * K - 1e-4, -(WX + .07) * K + 1e-4; ya, yb = (COR['y'] - COR['w'] / 2 - .03) * K, (COR['y'] + COR['w'] / 2 + .03) * K; za, zb = MZ[2] + (Z1 - .03) * K, MZ[2] + (Z1 + COR['h'] + .03) * K; wall = lambda f: all(xa < v.co.x < xb for v in f.verts) and abs(f.normal.x) > .9
    for co, no in (((0, ya, 0), (0, 1, 0)), ((0, yb, 0), (0, 1, 0)), ((0, 0, za), (0, 0, 1)), ((0, 0, zb), (0, 0, 1))): F = [f for f in bm.faces if wall(f)]; bmesh.ops.bisect_plane(bm, geom=F + list({e for f in F for e in f.edges}) + list({v for f in F for v in f.verts}), plane_co=co, plane_no=no, dist=1e-6)
    kill = [f for f in bm.faces if wall(f) and ya < f.calc_center_median().y < yb and za < f.calc_center_median().z < zb]; print('corridor opening: faces removed', len(kill)); assert len(kill) >= 2; bmesh.ops.delete(bm, geom=kill, context='FACES'); bm.to_mesh(me); bm.free()
cut_corridor(OB['model_model'])
# door recesses have no floor of their own: a wooden sill under every lintel, lit like the carpet in front of it
def sills():
    from mathutils.interpolate import poly_3d_calc
    lm = np.load(T / 'lm_small.npy').astype(np.float32); hh, ww = lm.shape[:2]; floors = [OB[n] for n in ('lobby_floor', 'gallery1_floor', 'gallery2_floor', 'corridor_shell')]; V, F, LI = [], [], []
    def light_at(p):
        for o in floors:
            ok, loc, no, fi = o.ray_cast(Vector(p) + Vector((0, 0, .3)), Vector((0, 0, -1)), distance=.6)
            if ok and no.z > .5: po = o.data.polygons[fi]; w = poly_3d_calc([o.data.vertices[i].co for i in po.vertices], loc); U1 = o.data.uv_layers['uv1'].data; uv = sum((U1[l].uv * k for l, k in zip(po.loop_indices, w)), Vector((0, 0))); return lm[min(int((1 - uv.y) * hh), hh - 1), min(int(uv.x * ww), ww - 1)]
    for n in ('lobby_walls', 'gallery1_walls', 'gallery2_walls', 'corridor_shell'):
        me = OB[n].data
        for p in me.polygons:
            if p.normal.z > -.99: continue
            Q = np.array([me.vertices[i].co for i in p.vertices]); lo, hi = Q.min(0), Q.max(0); sz = np.sort((hi - lo)[:2]); deep = lo[0] >= WX - .002 or hi[0] <= -WX + .002 or lo[1] >= WY - .002 or hi[1] <= -WY + .002
            if n == 'corridor_shell': deep = lo[1] >= COR['y'] + COR['w'] / 2 - .002 or hi[1] <= COR['y'] - COR['w'] / 2 + .002 or hi[0] <= COR['x0'] + .002
            if not deep or not (.10 < sz[0] < .30 and sz[1] > .5): continue
            z = max(q for q in (0., Z1, Z2) if q < lo[2]); c = (lo + hi) / 2; f = c.copy(); k = 0 if hi[0] - lo[0] < hi[1] - lo[1] else 1; f[k] -= np.sign(c[k] - (COR['y'] if n == 'corridor_shell' and k else 0)) * (sz[0] / 2 + .12); L_ = light_at((f[0], f[1], z)); assert L_ is not None, (n, c, f); b = len(V); V += [(lo[0], lo[1], z + .002), (hi[0], lo[1], z + .002), (hi[0], hi[1], z + .002), (lo[0], hi[1], z + .002)]; F.append((b, b + 1, b + 2, b + 3)); LI += [L_ * .6] * 4
    me = bpy.data.meshes.new('door_sills'); me.from_pydata(V, [], F); u = me.uv_layers.new(name='uv0'); [setattr(u.data[l], 'uv', (V[me.loops[l].vertex_index][0] / 1.2, V[me.loops[l].vertex_index][1] / 1.2)) for l in range(len(me.loops))]; c = me.color_attributes.new('Color', 'FLOAT_COLOR', 'CORNER'); c.data.foreach_set('color', np.ones(len(me.loops) * 4, np.float32)); a = me.attributes.new('_LIGHT', 'FLOAT_COLOR', 'POINT'); a.data.foreach_set('color', np.c_[np.array(LI), np.ones(len(LI))].astype(np.float32).ravel()); me.color_attributes.active_color = me.color_attributes['Color']; me.color_attributes.render_color_index = me.color_attributes.find('Color'); me.materials.append(bpy.data.materials['walnut']); me.update(); o = bpy.data.objects.new('door_sills', me); sc.collection.objects.link(o); OB['door_sills'] = o; print('sills', len(F), 'light', np.array(LI).mean(0).round(3))
sills()
def empty(name, parent=None, at=(0, 0, 0), s=1.): e = bpy.data.objects.new(name, None); sc.collection.objects.link(e); e.parent = parent; e.location = at; e.scale = (s,) * 3; return e
root = empty('atrium'); lid = empty('lid', root, HINGE); inner = empty('model_interior', root, MZ, K); lid2 = empty('interior_lid', inner, HINGE); ALL = [root, lid, inner, lid2]
for n, o in OB.items():
    isl = n.startswith('lid_')
    if isl: o.data.transform(Matrix.Translation(-HINGE))
    o.parent = lid if isl else root; c = bpy.data.objects.new('interior_' + n, o.data); sc.collection.objects.link(c); c.parent = lid2 if isl else inner; ALL += [o, c]
bpy.context.view_layer.update(); REP = {}
def gltf(path, objs, custom=True):
    bpy.ops.object.select_all(action='DESELECT'); [o.select_set(True) for o in objs]
    bpy.ops.export_scene.gltf(filepath=str(path), export_format='GLB', use_selection=True, export_yup=True, export_apply=False, export_animations=False, export_skins=False, export_morph=False, export_lights=False, export_cameras=False, export_extras=False, export_image_format='AUTO', export_attributes=custom, export_vertex_color='ACTIVE', export_all_vertex_colors=False, export_tangents=False); REP[path.name] = path.stat().st_size; print('GLB', path.name, round(path.stat().st_size / 1e6, 2), 'MB', flush=True)
tris = lambda L: sum(len(p.vertices) - 2 for o in L if o.type == 'MESH' for p in o.data.polygons)
gltf(O / 'atrium.glb', ALL); REP['triangles'] = tris(OB.values())
# ---------------------------------------------------------------- collision: closed shapes, plus the real floors
COLL = []
def solid(name, verts, faces, closed=True):
    bm = bmesh.new(); V = [bm.verts.new(v) for v in verts]; [bm.faces.new([V[i] for i in f]) for f in faces]; bm.normal_update()
    if closed: bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    bmesh.ops.triangulate(bm, faces=bm.faces); me = bpy.data.meshes.new(name); bm.to_mesh(me); bm.free(); o = bpy.data.objects.new(name + '-colonly', me); sc.collection.objects.link(o); COLL.append(o)
def cube(name, size, c): sx, sy, sz = (s / 2 for s in size); V = [(c[0] + a * sx, c[1] + b * sy, c[2] + d * sz) for a in (-1, 1) for b in (-1, 1) for d in (-1, 1)]; solid(name, V, [(0, 1, 3, 2), (4, 6, 7, 5), (0, 4, 5, 1), (2, 3, 7, 6), (0, 2, 6, 4), (1, 5, 7, 3)])
def ribbon(name, P, N, prof, closed):
    """a closed profile (offset along the normal, height) swept along a path"""
    n, k = len(P), len(prof); V = [(*(p + q * u), v) for p, q in zip(P, N) for u, v in prof]; F = [(i * k + j, i * k + (j + 1) % k, ((i + 1) % n) * k + (j + 1) % k, ((i + 1) % n) * k + j) for i in range(n if closed else n - 1) for j in range(k)]; solid(name, V, F + ([] if closed else [tuple(range(k)), tuple((n - 1) * k + j for j in range(k))]))
def copy(name, src_, keep=lambda f: True, dz=0.):
    bm = bmesh.new(); bm.from_mesh(OB[src_].data); bmesh.ops.delete(bm, geom=[f for f in bm.faces if not keep(f)], context='FACES'); bmesh.ops.triangulate(bm, faces=bm.faces); bmesh.ops.remove_doubles(bm, verts=bm.verts, dist=1e-4); me = bpy.data.meshes.new(name); bm.to_mesh(me); bm.free(); [me.attributes.remove(a) for a in list(me.attributes) if a.name in ('Color', '_LIGHT', 'uv0', 'uv1')]; me.materials.clear(); o = bpy.data.objects.new(name + '-colonly', me); sc.collection.objects.link(o); COLL.append(o)
copy('floor_lobby', 'lobby_floor', lambda f: f.normal.z > .5); copy('floor_gallery1', 'gallery1_floor', lambda f: f.normal.z > .5); copy('floor_gallery2', 'gallery2_floor', lambda f: f.normal.z > .5)
R_ = [(WX, -WY), (WX, WY), (-WX, WY), (-WX, -WY)]; VP, VN = rrect(VX, VY, VR, 4); i = int(np.argmax((VP[:, 0] < -VX + 1e-6) & (VP[:, 1] < 0))); gP = np.r_[[(-VX, SY[0])], np.roll(VP, -i, 0), [(-VX, SY[1])]]; gN = np.r_[[(-1., 0.)], np.roll(VN, -i, 0), [(-1., 0.)]]
ribbon('parapet_gallery1', gP, gN, [(0, Z1 - .55), (0, Z1 + .94), (PT, Z1 + .94), (PT, Z1 - .55)], False); ribbon('parapet_gallery2', VP, VN, [(0, Z2 - .55), (0, Z2 + .94), (PT, Z2 + .94), (PT, Z2 - .55)], True)
for nm, z_ in (('1', Z1), ('2', Z2)): ribbon('soffit_gallery' + nm, np.array([(sx * WX, sy * WY) for sx, sy in ((1, -1), (1, 1), (-1, 1), (-1, -1))]), np.array([(-GD / 1, GD / 1), (-GD, -GD), (GD, -GD), (GD, GD)]) * (1 - .0), [(0, z_ - SLAB), (0, z_ - SLAB + .02), (1, z_ - SLAB + .02), (1, z_ - SLAB)], True)
a1 = SX + 10 * TREAD; b1 = a1 + LAND; zl = Z1 - 11 * RISE; E1 = STAIR_END; top = [(SX - .02, Z1), (SX + .02, Z1), (a1 + .02, zl), (b1, zl), (E1 + .03, 0)]; V = [(x, y, z_) for y in SY for x, z_ in top]; solid('stair_ramp', V, [(i, i + 1, i + 6, i + 5) for i in range(4)], False)
ct = [(SX, Z1 + .92), (a1, zl + RISE + .86), (b1, zl + .92), (E1 - .1, 1.16), (E1 + .12, 1.0)]; cb = [(SX, Z1 - .55), (a1 + .1, zl - .34), (b1 - .05, zl - .34), (E1 - .95, 0.), (E1 + .12, 0.)]
for s, y in ((-1, SY[0]), (1, SY[1])): q = cb + ct[::-1]; n = len(q); V = [(x, y, z_) for x, z_ in q] + [(x, y + s * .16, z_) for x, z_ in q]; solid(f'stair_cheek_{"s" if s < 0 else "n"}', V, [tuple(range(n)), tuple(range(n, 2 * n))] + [(i, (i + 1) % n, n + (i + 1) % n, n + i) for i in range(n)])
V = [(x, y, z_) for y in (SY[0], SY[1]) for x, z_ in cb[:4]]; solid('stair_underside', V, [(i, i + 4, i + 5, i + 1) for i in range(3)], False)
PP, PN = rrect(PIT['hx'], PIT['hy'], PIT['r'], 4, PIT['cx'], PIT['cy']); g, b = PIT['gap'], PIT['cy'] - PIT['hy']; i = int(np.argmax((PP[:, 1] < b + 1e-6) & (PP[:, 0] > 0))); qP = np.r_[[(g, b)], np.roll(PP, -i, 0), [(-g, b)]]; qN = np.r_[[(0., -1.)], np.roll(PN, -i, 0), [(0., -1.)]]
solid('pit_floor', [(*p, PIT['z']) for p in PP], [tuple(range(len(PP)))], False); ribbon('pit_wall', qP, qN, [(0, PIT['z'] - .1), (0, .05), (.30, .05), (.30, PIT['z'] - .1)], False); solid('pit_steps', [(-g, b - .02, 0), (g, b - .02, 0), (g, b + .96, PIT['z']), (-g, b + .96, PIT['z'])], [(0, 1, 2, 3)], False)
run = np.r_[0, np.cumsum(np.linalg.norm(np.diff(qP, axis=0), axis=1))]; s = np.unique(np.r_[2.55, run[(run > 2.6) & (run < run[-1] - 2.6)], run[-1] - 2.55]); sP = np.c_[[np.interp(s, run, qP[:, k]) for k in (0, 1)]].T; sN = np.c_[[np.interp(s, run, qN[:, k]) for k in (0, 1)]].T; sN /= np.linalg.norm(sN, axis=1)[:, None]; ribbon('pit_sofa', sP, sN, [(0, PIT['z']), (-.90, PIT['z']), (-.90, PIT['z'] + .42), (-.28, PIT['z'] + .42), (-.20, PIT['z'] + .79), (0, PIT['z'] + .79)], False)
TP = [(.66 * math.cos(a), 8.15 + .66 * math.sin(a)) for a in np.linspace(0, 2 * math.pi, 12, endpoint=False)]; solid('pit_table', [(*p, PIT['z'] + h) for h in (0, .395) for p in TP], [tuple(range(12, 24)), tuple(range(12))] + [(k, (k + 1) % 12, 12 + (k + 1) % 12, 12 + k) for k in range(12)])
skip = {(0, 0, -.1), (PIT['cx'], PIT['cy'], .05)}; cnt = {}
for q in json.load(open(ROOT / 'data/collision.json'))['col']:
    if q[0] != 'box' or tuple(q[2]) in skip or abs(q[1][1] - .16) < 1e-6: continue
    sz_, c = q[1], q[2]; nm = 'column' if abs(sz_[0] - .58) < 1e-6 else 'planter' if sz_[0] == sz_[1] == 1.1 else 'desk' if sz_[1] == 8.6 else 'model_plinth' if abs(sz_[2] - .545) < 1e-6 else 'model_case' if abs(sz_[2] - .55) < 1e-6 else 'corridor' if abs(c[0]) > 12.5 else 'wall'; cnt[nm] = cnt.get(nm, 0) + 1; n_ = f'{nm}_{cnt[nm]:02d}'
    if nm in ('column', 'planter'): m_ = 12; r_ = sz_[0] / 2 + .01; V = [(c[0] + r_ * math.cos(2 * math.pi * k / m_), c[1] + r_ * math.sin(2 * math.pi * k / m_), c[2] + h * sz_[2] / 2) for h in (-1, 1) for k in range(m_)]; solid(n_, V, [tuple(range(m_, 2 * m_)), tuple(range(m_))] + [(k, (k + 1) % m_, m_ + (k + 1) % m_, m_ + k) for k in range(m_)])
    else: cube(n_, sz_, c)
cube('roof', (2 * WX, 2 * WY, .2), (0, 0, ZL + .5)); cube('corridor_ceiling', (8, COR['w'], .2), (-16, COR['y'], Z1 + COR['h'] + .1)); bpy.context.view_layer.update(); gltf(O / 'atrium_collision.glb', COLL, False); REP['collision_shapes'] = len(COLL); REP['collision_triangles'] = tris(COLL)
# ---------------------------------------------------------------- props: own origin, no baked light
def prop(name, parts, origin, near=None, scale=1., extra=()):
    L_ = []
    for n in parts:
        bm = bmesh.new(); bm.from_mesh(OB[n].data)
        if near: seen = set(); kill = []; bmesh.ops.delete(bm, geom=[f for f in bm.faces if not near(OB[n].matrix_world @ f.calc_center_median())], context='FACES')
        if not bm.faces: bm.free(); continue
        bm.transform(Matrix.Scale(scale, 4) @ Matrix.Translation(-Vector(origin)) @ OB[n].matrix_world); me = OB[n].data.copy(); bm.to_mesh(me); bm.free(); [me.attributes.remove(me.attributes[a]) for a in ('_LIGHT',) if a in me.attributes]; [me.uv_layers.remove(me.uv_layers[u]) for u in ('uv1',) if u in me.uv_layers]; used = sorted({p.material_index for p in me.polygons}); mats = [me.materials[i] for i in used]; idx = [used.index(p.material_index) for p in me.polygons]; me.materials.clear(); [me.materials.append(m) for m in mats]; me.polygons.foreach_set('material_index', idx); me.color_attributes.active_color = me.color_attributes['Color']; o = bpy.data.objects.new(f'{name}_{n.split("_", 1)[1]}' if len(parts) > 1 else name, me); sc.collection.objects.link(o); L_.append(o)
    e = empty(name + '_root'); [setattr(o, 'parent', e) for o in L_]; ex = []
    for o in extra: c = o.copy(); sc.collection.objects.link(c); ex.append(c)
    bpy.context.view_layer.update(); gltf(O / 'props' / f'{name}.glb', [e] + L_, False); REP[name] = [REP.pop(f'{name}.glb'), tris(L_)]
disk = lambda x, y, r, lo=-9, hi=99: (lambda p: (p.x - x) ** 2 + (p.y - y) ** 2 < r * r and lo < p.z < hi)
prop('planter', ['lobby_planters', 'lobby_plants'], (-6.4, -7.6, 0), disk(-6.4, -7.6, 1.15, -1, 3.3)); prop('sofa_ring', ['lounge_sofa'], (PIT['cx'], PIT['cy'], PIT['z'])); prop('coffee_table', ['lounge_table', 'lounge_small'], (0, 8.15, PIT['z'])); prop('front_desk', ['desk_body', 'desk_small', 'desk_rack'], (WX, -2.25, 0), lambda p: p.z < 2.55 or p.x < WX - .3); prop('globe_lamps', ['lid_globes'], (0, 8.67, ZL)); prop('model_case', ['model_case' if 'model_case' in OB else 'model_model', 'model_plinth', 'model_small'], (0, 0, 0)); prop('skylight', ['lid_frame', 'lid_glass'], HINGE)
sx, sy, sz_, *_ = json.load(open(ROOT / 'data/collision.json'))['sconces'][4]; prop('wall_lamp', ['gallery1_small' if sz_ < Z2 else 'gallery2_small', 'gallery1_fx'], (sx, sy, sz_), lambda p: (p - Vector((sx, sy, sz_))).length < .34)
json.dump(REP, open(T / 'export.json', 'w'), indent=1); print(json.dumps(REP)); print('EXPORTED')
