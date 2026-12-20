"""blender -b --factory-startup -P gamekit/convert.py -- MAP [spp=128] [lm=1] [dev=CPU|GPU] [skiptex=1]
Runs maps/MAP/source/scene.py, reads maps/MAP/source/map.py, writes build/MAP/out (glb files, textures, props) and build/MAP/tmp (raw light, numbers)."""
import sys, os, importlib.util, json, time, numpy as np
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE); argv = sys.argv[sys.argv.index('--') + 1:]; NAME = argv[0]; OPT = dict(a.split('=') for a in argv[1:])
import bpy, gk
from mathutils import Matrix, Vector
REPO = os.path.dirname(HERE); S = f'{REPO}/maps/{NAME}/source'; sp = importlib.util.spec_from_file_location('cfg', f'{S}/map.py'); cfg = importlib.util.module_from_spec(sp); sp.loader.exec_module(cfg); cfg.SRC = f'{S}/scene.py'; T0 = time.time()
OUT = f'{REPO}/build/{NAME}/out'; TMP = f'{REPO}/build/{NAME}/tmp'; [os.makedirs(d, exist_ok=True) for d in (OUT + '/textures', OUT + '/props', TMP)]
spp = int(OPT.get('spp', 128)); k = float(OPT.get('lm', 1)); LM = tuple(int(v * k) for v in getattr(cfg, 'LM', (2048, 2048))); dev = OPT.get('dev', 'CPU')

ns = gk.load(cfg); sc = gk.sc; gk.engine(8, dev, getattr(cfg, 'WORLD', ((0, 0, 0), 0)))
if hasattr(cfg, 'images'): cfg.images(gk, ns, OUT + '/textures')
P, col, src = gk.gather(cfg); used = []
for ms in P.values():
    for me in ms: used += [m for m in me.materials if m and m not in used]
gk.log('materials', {m.name: gk.kind(m) for m in used})
tex = gk.textures(cfg, used, OUT + '/textures', OPT.get('skiptex') == '1'); tj = TMP + '/tex.json'
if os.path.exists(tj):
    old = json.load(open(tj)); [tex[a].setdefault(q, v) for a in tex if a in old for q, v in old[a].items()]
json.dump(tex, open(tj, 'w'))
PR = getattr(cfg, 'props', lambda ns: {})(ns); info = dict(props={}); PM = {}
for nm, (objs, org) in PR.items():                                       # props: own origin, no baked light
    dg = bpy.context.evaluated_depsgraph_get(); ms = []; F = (Matrix.Translation(Vector(org)) if not isinstance(org, Matrix) else org).inverted()
    for o in objs: me = bpy.data.meshes.new_from_object(o.evaluated_get(dg), preserve_all_data_layers=True, depsgraph=dg); M = o.matrix_world.copy(); gk.uv0(cfg, me, gk.coords(me), np.array(M)); me.transform(F @ M); M.determinant() < 0 and me.flip_normals(); ms.append(me)
    o = gk.join(ms, nm); o.hide_render = True; PM[nm] = o
for o in src: o.hide_render = True

OBJ = {}; KIND = {}
for (part, kd, seen), ms in P.items(): name = f'{part}_{kd}' + ('' if seen or kd != 'lamp' else 's'); o = gk.join(ms, name); o.visible_diffuse = o.visible_glossy = seen; OBJ[name] = o; KIND[name] = (part, kd)
of = lambda k: [o for n, o in OBJ.items() if KIND[n][1] == k]; shell, small, lamps = of('shell'), of('small'), of('lamp')
lights = [o for o in sc.objects if o.type == 'LIGHT' and not o.hide_render]; copies = []
for s in getattr(cfg, 'BAKE_COPIES', []):
    for o in [q for q in shell + small + lamps if KIND[q.name][0] not in getattr(cfg, 'LATE', ())] + lights: c = o.copy(); sc.collection.objects.link(c); c.matrix_world = Matrix.Translation(s) @ o.matrix_world; copies.append(c)
apart = getattr(cfg, 'APART', {}); late = getattr(cfg, 'LATE', ())          # places that overlap others are lit on their own, far away; late parts are lit last and cast no shadow on the rest
def away(sign):
    for n, o in OBJ.items():
        if KIND[n][0] in apart: o.data.transform(Matrix.Translation(Vector(apart[KIND[n][0]]) * sign))
    for o in lights:
        if o.get('part') in apart: o.matrix_world = Matrix.Translation(Vector(apart[o['part']]) * sign) @ o.matrix_world
away(1); bpy.context.view_layer.update()
if hasattr(cfg, 'eyes'):
    E = cfg.eyes(gk, ns); gk.log('eyes', len(E))
    for n, o in OBJ.items():
        if KIND[n][0] in getattr(cfg, 'ORIENT', ()): gk.orient(o, E)
    for w in (False, True): L = [o for o in shell if (KIND[o.name][0] in late) == w]; L and gk.cull(L, E, [o for o in shell + small if o not in L and (w or KIND[o.name][0] not in late)])
sheets = getattr(cfg, 'SHEETS', None) or [('lightmap', lambda n: True)]; D = {}
for nm, fit in sheets: D[nm] = gk.uv1([o for o in shell if fit(o.name)], *LM, weight=getattr(cfg, 'weight', lambda n: 1.))
undo = gk.plain_for_light(used)
if hasattr(cfg, 'before_light'): cfg.before_light(gk, ns, OBJ)
is_late = lambda o: KIND[o.name][0] in late
for step in ((False, True) if late else (False,)):
    for n, o in OBJ.items(): o.hide_render = is_late(o) and not step
    for nm, fit in sheets: gk.bake_sheet([o for o in shell if fit(o.name) and is_late(o) == step], *LM, spp, f'{TMP}/{nm}.npy', add=step)
    v = [o for o in small if is_late(o) == step]; v and gk.bake_vertices(v, max(spp, 64))
undo(); [bpy.data.objects.remove(o) for o in copies]; gk.bounce_off(); true = {nm: gk.bake_colour([o for o in shell if fit(o.name)], *LM) for nm, fit in sheets}
info.update(density=D, triangles=gk.tris(OBJ.values()), parts={n: [len(o.data.vertices), gk.tris([o])] for n, o in OBJ.items()},
    lights=[dict(type=o.data.type.lower(), pos=gk.g3(o.matrix_world.translation), power=round(o.data.energy, 2), color=[round(c, 3) for c in o.data.color]) for o in lights])
done = gk.finish(cfg, list(OBJ.values()) + list(PM.values()), tex, OUT)

for nm, fit in sheets: gk.grime(true[nm], gk.bake_colour([o for o in shell if fit(o.name)], *LM), D[nm], f'{TMP}/{nm}_grime.npy')      # what the tiling textures lack in large stains goes into the light
away(-1); bpy.context.view_layer.update()

# ---- nodes: everything hangs under one root, moving parts turn around their own origin, repeated places share their meshes
root = gk.empty(NAME.replace('-', '_')); nodes = [root]; movers = getattr(cfg, 'movers', lambda ns: {})(ns); hinge = {}; pivot = {k: Vector(v['pivot']) for k, v in movers.items()} | {k: Vector(v) for k, v in getattr(cfg, 'GROUPS', {}).items()}; stay = lambda n: any(n.startswith(q) for q in getattr(cfg, 'NOCOPY', ()))
for n, o in OBJ.items():
    part = KIND[n][0]
    if part in pivot:
        piv = pivot[part]
        if part not in hinge: hinge[part] = gk.empty(part, root, piv); nodes.append(hinge[part])
        o.data.transform(Matrix.Translation(-piv)); o.parent = hinge[part]
    else: o.parent = root
    nodes.append(o)
if hasattr(cfg, 'assemble'): nodes = cfg.assemble(gk, ns, OBJ, root, OUT)
first = [x for x in nodes if x.parent is root and not stay(x.name)]
for i, s in enumerate(getattr(cfg, 'COPIES', [])):
    e = gk.empty(f'copy_{i + 1}', root, s); nodes.append(e)
    for o in first:
        c = o.copy(); sc.collection.objects.link(c); c.parent = e; c.name = f'{o.name}_c{i + 1}'; nodes.append(c)
        for q in o.children: d = q.copy(); sc.collection.objects.link(d); d.parent = c; d.name = f'{q.name}_c{i + 1}'; nodes.append(d)
bpy.context.view_layer.update(); gk.gltf(f'{OUT}/{cfg.FILE}.glb', nodes)
if hasattr(cfg, 'after'): gk.patch_glb(f'{OUT}/{cfg.FILE}.glb', lambda J: cfg.after(gk, OUT, J))

# ---- collision
C = {}; cob = []
for part, name, me in col: C.setdefault(part, []).append(me)
for nm, bs in getattr(cfg, 'collision', lambda gk, ns: {})(gk, ns).items(): C.setdefault(nm, []).append(bs if isinstance(bs, bpy.types.Mesh) else gk.box_mesh(bs))
for nm, ms in C.items(): o = gk.join(ms, nm + '-colonly'); piv = pivot.get(nm, Vector((0, 0, 0))); o.data.transform(Matrix.Translation(-piv)); o.location = piv; cob.append(o); nm in getattr(cfg, 'DISSOLVE', ()) and gk.dissolve(o)
r2 = gk.empty('collision'); extra = []
for o in cob: o.parent = r2
for i, s in enumerate(getattr(cfg, 'COPIES', [])):
    e = gk.empty(f'collision_copy_{i + 1}', r2, s); extra.append(e)
    for o in (q for q in cob if not stay(q.name)): c = o.copy(); sc.collection.objects.link(c); c.parent = e; c.name = o.name.replace('-colonly', f'_c{i + 1}-colonly'); extra.append(c)
bpy.context.view_layer.update(); gk.gltf(f'{OUT}/{cfg.FILE}_collision.glb', [r2] + cob + extra, False); info['collision'] = [len(cob), gk.tris(cob)]
for nm, o in PM.items(): gk.gltf(f'{OUT}/props/{nm}.glb', [o], False); info['props'][nm] = gk.tris([o])
info['movers'] = {a: {q: w for q, w in v.items() if q != 'pivot'} | dict(pivot=gk.g3(v['pivot'])) for a, v in movers.items()}
json.dump(info, open(TMP + '/info.json', 'w'), indent=1); json.dump(cfg.scene(gk, ns, info), open(TMP + '/scene_part.json', 'w'), indent=1); gk.log('DONE', NAME, round(time.time() - T0), 's', 'triangles', info['triangles'])
