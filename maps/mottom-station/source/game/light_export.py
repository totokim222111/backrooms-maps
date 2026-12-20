"""Light baking and glTF export for game/build_map.py."""
import bpy, math, json, os, numpy as np
from pathlib import Path
from st import kit as K, dim as D
from st.dim import *
OUT = Path('game/out').resolve(); SHELL = ('vault_tiles', 'end_tiles_0', 'end_tiles_1', 'passage_tiles', 'platform_floor', 'ballast', 'passage_floor'); SHARE = ('wall_mortar', 'platform_water', 'tactile_strip')      # SHARE reuses the light of SHELL

def unbump(sc):
    """no normal maps while light is gathered: that detail belongs to the engine's shading."""
    cut = []
    for m in bpy.data.materials:
        if m.use_nodes:
            for n in m.node_tree.nodes:
                if n.type == 'BSDF_PRINCIPLED' and n.inputs['Normal'].links: l = n.inputs['Normal'].links[0]; cut.append((m, l.from_socket, n.inputs['Normal'])); m.node_tree.links.remove(l)
    return lambda: [m.node_tree.links.new(a, b) for m, a, b in cut]

def light(sc, R, LM, w=4096, h=2048):
    sc.cycles.device = 'CPU'; sc.cycles.max_bounces = 8; sc.cycles.diffuse_bounces = 6; sc.cycles.glossy_bounces = 1; sc.cycles.transparent_max_bounces = 6; sc.cycles.caustics_reflective = False; sc.cycles.sample_clamp_indirect = 8.; sc.cycles.use_light_tree = True; back = unbump(sc); kw = dict(type='DIFFUSE', pass_filter={'DIRECT', 'INDIRECT'}, margin=0, use_clear=False)
    for n in SHARE:
        if n in R: R[n].hide_render = True
    bl = bpy.context.view_layer; pick = lambda o: (bpy.ops.object.select_all(action='DESELECT'), o.select_set(True), setattr(bl.objects, 'active', o)); import time
    im = bpy.data.images.new('lightmap', w, h, alpha=True, float_buffer=True, is_data=True); im.pixels.foreach_set(np.zeros(w * h * 4, 'f4')); sc.cycles.samples = 200; vt = [m for m in bpy.data.materials if m.name.startswith('M_vend_tube')]; near = lambda on: [setattr(m.cycles, 'emission_sampling', 'AUTO' if on else 'NONE') for m in vt]; near(False)      # the tubes behind the vending window would otherwise take most light samples around it
    for n in SHELL:
        o = R[n]; t = time.time(); pick(o); nodes = []
        for m in o.data.materials: q = m.node_tree.nodes.new('ShaderNodeTexImage'); q.image = im; m.node_tree.nodes.active = q; nodes.append((m, q))
        bpy.ops.object.bake(target='IMAGE_TEXTURES', uv_layer='lightmap', **kw); [m.node_tree.nodes.remove(q) for m, q in nodes]; print('LIGHT', n, round(time.time() - t, 1), 's', flush=True)
    a = np.empty(w * h * 4, 'f4'); im.pixels.foreach_get(a); np.save('game/tmp/light.npy', a.reshape(h, w, 4).astype('f2')); sc.cycles.samples = 160; t = time.time()
    for n, o in R.items():
        if n in SHELL or n in SHARE or 'lamp' in o: continue
        me = o.data; c = me.color_attributes.get('_LIGHT') or me.color_attributes.new('_LIGHT', 'FLOAT_COLOR', 'CORNER'); me.color_attributes.active_color = c; pick(o); near(n == 'vending_machine'); bpy.ops.object.bake(target='VERTEX_COLORS', **kw); smooth(me); print('LIGHT', n, len(me.loops), round(time.time() - t, 1), 's', flush=True)
    near(True); back(); [setattr(R[n], 'hide_render', False) for n in SHARE if n in R]

def smooth(me):
    """corners that share a vertex and a normal share one value, so nothing is split needlessly and noise drops."""
    c = me.color_attributes['_LIGHT']; n = len(me.loops); v = np.empty(n, 'i4'); me.loops.foreach_get('vertex_index', v); N = np.empty(n * 3, 'f4'); me.corner_normals.foreach_get('vector', N); a = np.empty(n * 4, 'f4'); c.data.foreach_get('color', a); a = a.reshape(-1, 4); P = np.empty(len(me.vertices) * 3, 'f4'); me.vertices.foreach_get('co', P); P = P.reshape(-1, 3)[v]
    key = np.concatenate([np.round(P * 2000), np.round(N.reshape(-1, 3) * 4)], 1).astype('i4'); _, i = np.unique(key, axis=0, return_inverse=True); i = i.ravel(); k = np.bincount(i).astype('f4')[:, None]; s = np.stack([np.bincount(i, a[:, j]) for j in range(3)], 1) / k; lo, hi = np.percentile(s, 99.7, axis=0), None; s = np.minimum(s, lo * 1.5 + 1e-3); a[:, :3] = s[i]; a[:, 3] = 1; c.data.foreach_set('color', a.astype('f4').ravel())

GROUND = {'bench', 'vending', 'metal', 'wetfloorsign', 'vintage', 'utility', 'plastic', 'trashbag', 'hose', 'clock', 'sign', 'poster', 'exit', 'signal', 'security', 'lamp'}
def pivot(o):
    """local origin at the centre of the footprint; the object keeps its place."""
    P = np.empty(len(o.data.vertices) * 3, 'f4'); o.data.vertices.foreach_get('co', P); P = P.reshape(-1, 3); c = (P.min(0) + P.max(0)) / 2; c[2] = P[:, 2].min(); o.data.transform(K.Matrix.Translation(-K.Vector(c.tolist()))); o.location = c.tolist()

def gltf(path, objs, light=True, lm=True):
    bpy.ops.object.select_all(action='DESELECT'); [o.select_set(True) for o in objs]; bpy.context.view_layer.objects.active = objs[0]
    bpy.ops.export_scene.gltf(filepath=str(path), export_format='GLB', use_selection=True, export_yup=True, export_apply=False, export_animations=False, export_skins=False, export_morph=False, export_lights=False, export_cameras=False, export_extras=True, export_image_format='AUTO', export_attributes=light, export_vertex_color='MATERIAL', export_all_vertex_colors=False, export_tangents=False); print('GLB', path.name, round(path.stat().st_size / 1e6, 2), 'MB', flush=True)

def drop(me, *names):
    for n in names:
        a = me.color_attributes.get(n)
        if a: me.color_attributes.remove(a)
    l = me.uv_layers.get('lightmap')
    if l: me.uv_layers.remove(l)

def train(gmat, merge):
    from st import train as T, story; import sys; BM = sys.modules['__main__']
    for n in ('box', 'cyl', 'lathe', 'tube', 'extrude'): setattr(T, n, getattr(BM, n))
    K.COL[0] = K.coll('train build'); T.train(); out = []; a = np.linspace(0, math.pi / 2, 12); r = [(T.W2 * max(math.cos(t), 0) ** .8, T.CAN + (T.TOP - T.CAN) * math.sin(t) ** .8) for t in a]; sec = r + [(-x, z) for x, z in r[::-1]]
    K.COL[0] = bpy.data.collections['car cab']; K.mesh('end cap', [(x, .05, z) for x, z in sec], np.arange(len(sec))[None], bpy.data.materials.get('train green')); K.COL[0] = bpy.data.collections['train build']      # closes the front under the roof
    bpy.context.view_layer.update()
    for c, nm in (('car cab', 'train_cab'), ('car', 'train_car')):
        t = K.coll('tmp ' + nm); t.children.link(bpy.data.collections[c]); bpy.context.view_layer.update(); o = merge(list(bpy.data.collections[c].objects), nm); bpy.context.scene.collection.objects.link(o); out.append(o)
    print('TURNED', BM.TURNED); return out

def collision():
    """few, plain, closed shapes. Names end in -colonly: Godot turns those into collision by itself; other engines can use the meshes as they are."""
    K.COL[0] = K.coll('collision'); R = []; add = lambda n, v, f: R.append(K.mesh(n + '-colonly', np.array(v, float), f, None)); q = lambda n, m: K.grid_faces(n, m)
    def box(n, a, b): x0, y0, z0 = a; x1, y1, z1 = b; add(n, [(x0, y0, z0), (x1, y0, z0), (x1, y1, z0), (x0, y1, z0), (x0, y0, z1), (x1, y0, z1), (x1, y1, z1), (x0, y1, z1)], np.array([[3, 2, 1, 0], [4, 5, 6, 7], [0, 1, 5, 4], [1, 2, 6, 5], [2, 3, 7, 6], [3, 0, 4, 7]]))
    box('platform', (EDGE, 0, BED - .1), (wall_x(0) + .3, L, 0)); box('passage_floor', (wall_x(0) + .25, OPEN_Y - 1.5, -.4), (13.4, OPEN_Y + 1.5, 0)); box('track_floor', (0, -75, BED - .5), (EDGE + .5, L + 75, -1.10)); box('passage_end', (13.2, OPEN_Y - 1.6, 0), (13.5, OPEN_Y + 1.6, 2.6))
    for s in (-1, 1): box(f'passage_wall_{"a" if s < 0 else "b"}', (6.5, min(OPEN_Y + s * 1.3, OPEN_Y + s * 1.6), 0), (13.4, max(OPEN_Y + s * 1.3, OPEN_Y + s * 1.6), 2.6))
    box('passage_roof', (6.5, OPEN_Y - 1.6, 2.35), (13.4, OPEN_Y + 1.6, 2.7)); ss = np.concatenate([[0, s_at_z(2.35)], np.linspace(s_at_z(2.35), S, 9)[1:]]); x, z, *_ = vault(ss)
    def wall(n, y0, y1, k0): v = [(a, y, b) for y in (y0, y1) for a, b in zip(x[k0:], z[k0:])]; m = len(x) - k0; add(n, v, q(2, m)[:, ::-1])
    wall('wall_a', 0, OPEN_Y - 1.3, 0); wall('wall_b', OPEN_Y + 1.3, L, 0); wall('wall_c', OPEN_Y - 1.3, OPEN_Y + 1.3, 1)
    for y0, sg, n in ((0., -1, '0'), (L, 1, '1')): box(f'portal_{n}', (3.5, min(y0, y0 + sg * .3), BED), (7.4, max(y0, y0 + sg * .3), 5.3)); box(f'portal_top_{n}', (0, min(y0, y0 + sg * .3), 4.2), (3.5, max(y0, y0 + sg * .3), 5.3)); box(f'tunnel_wall_{n}', (3.5, min(y0, y0 + sg * 75), BED), (3.8, max(y0, y0 + sg * 75), 4.3)); box(f'tunnel_top_{n}', (0, min(y0, y0 + sg * 75), 4.2), (3.8, max(y0, y0 + sg * 75), 4.5)); box(f'tunnel_end_{n}', (0, min(y0 + sg * 74, y0 + sg * 75), BED), (3.8, max(y0 + sg * 74, y0 + sg * 75), 4.3))
    xb = wall_x(.45) - .46
    for i, y in enumerate((21.1, 32.6, 43.5)): box(f'bench_{i + 1}', (xb - .23, y - .95, 0), (xb + .34, y + .95, .95))
    xv = wall_x(.2) - .06; box('vending_machine', (xv - .74, 26.91, 0), (xv, 27.89, 1.83)); xc = wall_x(.3) - .42; box('trash_can', (xc - .2, 28.7, 0), (xc + .2, 29.1, .8)); return R

def finish(sc, R, gmat):
    """two things a moving camera shows and the film never did: coplanar pictures on the vending machine, open tunnel ends."""
    me = R['vending_machine'].data; ids = {i for i, m in enumerate(me.materials) if m.name in ('M_vend_header', 'M_vend_panel')}; vs = {v for q in me.polygons if q.material_index in ids for v in q.vertices}
    for v in vs: me.vertices[v].co.x -= .004
    K.COL[0] = bpy.data.collections['A']; m = gmat('dark')[0]; V, F = [], []
    for y, d in ((-74.9, 1), (L + 74.9, -1)): k = len(V); V += [(0, y, BED - .1), (3.6, y, BED - .1), (3.6, y, 4.4), (0, y, 4.4)]; F.append([k, k + 1, k + 2, k + 3][::-d])
    o = K.mesh('tunnel_ends', V, np.array(F), m, uv={'UVMap': np.zeros((8, 2))}); R['tunnel_ends'] = o

def export(sc, R, gmat):
    import sys; BM = sys.modules['__main__']
    (OUT / 'props').mkdir(exist_ok=True); finish(sc, R, gmat); tr = train(gmat, BM.merge); mats = {}
    # ---- the whole station: near half, and the far half sharing every mesh through a mirrored parent
    root = bpy.data.objects.new('MOTTOM_station', None); near = bpy.data.objects.new('near', None); far = bpy.data.objects.new('far', None); far.scale = (-1, 1, 1); [sc.collection.objects.link(o) for o in (root, near, far)]; near.parent = far.parent = root; allo = [root, near, far]
    for n, o in R.items():
        if n not in SHELL and n not in SHARE:
            l = o.data.uv_layers.get('lightmap'); l and o.data.uv_layers.remove(l)
            if n.split('_')[0].rstrip('0123456789') in GROUND and n != 'lamp_fixtures' and not any(h in n for h in ('hour', 'minute', 'second')): pivot(o)
        M = o.matrix_world.copy() if n.startswith('clock_') else None; o.name = n; o.parent = near; f = bpy.data.objects.new(n + '_far', o.data); f.parent = far; f.location = o.location; f.rotation_euler = o.rotation_euler; sc.collection.objects.link(f); [f.__setitem__(k, o[k]) for k in ('lamp',) if k in o]; allo += [o, f]
    bpy.context.view_layer.update(); gltf(OUT / 'station.glb', allo)
    col = collision(); cr = bpy.data.objects.new('collision_near', None); cf = bpy.data.objects.new('collision_far', None); [sc.collection.objects.link(o) for o in (cr, cf)]; ca = [cr, cf]
    for o in col:                                                        # the far side is real mirrored geometry: negative scales turn physics triangles inside out
        V = np.array([v.co for v in o.data.vertices]) * [-1, 1, 1]; F = {}; [F.setdefault(len(q.vertices), []).append(list(q.vertices)[::-1]) for q in o.data.polygons]; f = K.mesh(o.name.replace('-colonly', '_far-colonly'), V, [np.array(q) for q in F.values()], None); o.parent = cr; f.parent = cf; ca += [o, f]
    gltf(OUT / 'station_collision.glb', ca, False)
    # ---- separate props, origin on the floor at the middle of the footprint
    def solo(name, objs):
        cp = []
        for o in objs: d = bpy.data.objects.new(o.name + '_solo', o.data.copy()); drop(d.data, '_LIGHT'); d.matrix_world = o.matrix_world.copy(); sc.collection.objects.link(d); cp.append(d)
        base = K.Vector(objs[0].matrix_world.translation); [setattr(d, 'location', d.matrix_world.translation - base) for d in cp]; nm = [d.name for d in cp]; [setattr(d, 'name', name if i == 0 else objs[i].name + '_') for i, d in enumerate(cp)]; gltf(OUT / 'props' / f'{name}.glb', cp, False); [bpy.data.objects.remove(d) for d in cp]
    for n in ('bench_1', 'vending_machine', 'sign_1', 'poster_1', 'poster_2', 'poster_3', 'hose_cabinet', 'exit_sign', 'signal'):
        if n in R: solo(n[:-2] if n in ('bench_1', 'sign_1') else n, [R[n]])
    solo('clock', [R['clock']] + [o for n, o in R.items() if n.startswith('clock_')])
    for o in tr: solo(o.name, [o])
    one = bpy.data.objects.new('lamp_fixture', R['lamp_fixtures'].data.copy()); sc.collection.objects.link(one); import bmesh; bm = bmesh.new(); bm.from_mesh(one.data); bmesh.ops.delete(bm, geom=[f for f in bm.faces if not 0 < f.calc_center_median().y < LAMP_P], context='FACES'); bm.to_mesh(one.data); bm.free(); pivot(one); t = bpy.data.objects.new('lamp_tubes', R['lamp_00'].data.copy()); sc.collection.objects.link(t); t.location = R['lamp_00'].location; bpy.context.view_layer.update(); solo('lamp', [one, t])
    info = dict(units='metres', up='Y (glTF)', note='Blender x, y, z -> glTF x, z, -y. The far half is the near half mirrored in x.', length=L, half_width=HW, crown=CROWN, platform_edge_x=EDGE, track_centre_x=TRK, gauge=GAUGE, rail_top=RAIL, passage=dict(y=OPEN_Y, width=OPEN_W, height=OPEN_H), lamp=dict(x=LAMP_X, height=LAMP_Z, pitch=LAMP_P, first=LAMP_P / 2, count=int(round(L / LAMP_P)), dead=[11, 14]), spawn=[5.2, 0., -9.0], train=dict(track_x=TRK, from_z=-(L + 72.), to_z=72., cars=4, car_pitch=15.05))
    from st import story; info['train']['car_pitch'] = story.CARL; info['train']['cars'] = story.CARS; json.dump(info, open(OUT / 'scene.json', 'w'), indent=1)
