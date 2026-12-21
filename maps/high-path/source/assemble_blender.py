"""Puts the whole valley together in Blender (4.2 or newer).

    blender --background --python assemble_blender.py -- high_path.blend [preview.png]

Buildings and terrain are imported as they are. Every plant is a linked copy (one mesh, many objects), so the file stays small.
Trees inside the valley use the level of detail given by LOD_NEAR, the wood on the hills around uses LOD_FAR."""
import bpy, json, math, pathlib, sys
from mathutils import Matrix, Vector
MAP = pathlib.Path(__file__).resolve().parents[1]; ARG = sys.argv[sys.argv.index('--') + 1:] if '--' in sys.argv else ['high_path.blend']; LOD_NEAR, LOD_FAR = 1, 3; S = json.loads((MAP / 'scene.json').read_text()); PL = json.loads((MAP / 'plants.json').read_text())['kinds']
bpy.ops.wm.read_factory_settings(use_empty=True); sc = bpy.context.scene; zup = lambda p: Vector((p[0], -p[2], p[1]))
def bring(f, name):
    c = bpy.data.collections.new(name); sc.collection.children.link(c); old = set(bpy.data.objects); bpy.ops.import_scene.gltf(filepath=str(MAP / f)); new = [o for o in bpy.data.objects if o not in old]
    for o in new:
        for k in list(o.users_collection): k.objects.unlink(o)
        c.objects.link(o)
    return c, {o.name.split('.')[0]: o for o in new}
bring('terrain.glb', 'terrain'); C, O = bring('high_path.glb', 'buildings')
for d in S['doors']:                                                            # doors stand open, the other state is hidden
    for o in O.values():
        if o.name.split('.')[0] == d['shut']: o.hide_render = True; o.hide_set(True)
for n in ('mound_with_door', 'mound_3'): O[n].hide_render = True; O[n].hide_set(True)    # only there at night
lib, P = bring('plants.glb', 'plant library'); far = bpy.data.collections.new('wood on the hills'); near = bpy.data.collections.new('trees of the valley'); low = bpy.data.collections.new('shrubs and lotus'); [sc.collection.children.link(c) for c in (near, far, low)]; x0, x1, y0, y1 = S['viewer']['map'][:4]
for kind, rows in PL.items():
    k, i = kind[:-1], kind[-1]
    for x, y, z, turn, size, tone, lean, r in rows:
        inside = x0 <= x <= x1 and y0 <= -z <= y1; one = k in ('shrub', 'lotus'); me = P[f'{k}_{i}_lod{0 if one else LOD_NEAR if inside else LOD_FAR}'].data; o = bpy.data.objects.new(kind, me); m = Matrix.Rotation(turn, 4, 'Z'); m[0][2] += math.cos(turn) * lean; m[1][2] += math.sin(turn) * lean; o.matrix_world = Matrix.Translation(zup((x, y, z))) @ m @ Matrix.Scale(size, 4); (low if one else near if inside else far).objects.link(o)
bpy.context.view_layer.layer_collection.children['plant library'].exclude = True
for k, rows in S['stone_figures'].items():
    f = MAP / f'props/stone_{k}.glb'
    if not f.exists(): continue
    c, Q = bring(f'props/stone_{k}.glb', 'stone ' + k); a = next(o for o in Q.values() if o.type == 'MESH')
    for j, r in enumerate(rows): o = a if j == 0 else a.copy(); (c.objects.link(o) if j else None); o.matrix_world = Matrix.Translation(zup(r['position'])) @ Matrix.Rotation(math.radians(r['heading']), 4, 'Z')
# late sun and a pale sky
H = S['hours']['gold']; L = bpy.data.lights.new('sun', 'SUN'); L.energy = 6; L.color = (1, .72, .44); L.angle = .01; o = bpy.data.objects.new('sun', L); o.rotation_euler = Vector(H['sun']).to_track_quat('Z', 'Y').to_euler(); sc.collection.objects.link(o); w = bpy.data.worlds.new('sky'); sc.world = w; w.use_nodes = True; w.node_tree.nodes['Background'].inputs[0].default_value = (.55, .68, .9, 1); w.node_tree.nodes['Background'].inputs[1].default_value = 1.1
p = S['places'][0]; cam = bpy.data.objects.new('camera', bpy.data.cameras.new('camera')); cam.data.lens = 30; cam.data.clip_end = 2000; e = zup(p['position']) + Vector((0, 0, 1.56)); cam.location = e; cam.rotation_euler = (zup(p['look_at']) - e).to_track_quat('-Z', 'Y').to_euler(); sc.collection.objects.link(cam); sc.camera = cam; sc.view_settings.view_transform = 'AgX'
bpy.ops.file.pack_all(); bpy.ops.wm.save_as_mainfile(filepath=str(pathlib.Path(ARG[0]).resolve()), compress=True); print('saved', ARG[0], len(bpy.data.objects), 'objects')
if len(ARG) > 1:
    sc.render.engine = 'CYCLES'; sc.cycles.device = 'CPU'; sc.cycles.samples = 24; sc.cycles.use_denoising = True; sc.cycles.transparent_max_bounces = 24; sc.render.threads_mode = 'FIXED'; sc.render.threads = 8; sc.render.resolution_x, sc.render.resolution_y = 960, 540; sc.render.filepath = str(pathlib.Path(ARG[1]).resolve()); bpy.ops.render.render(write_still=True)
