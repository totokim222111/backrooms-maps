"""blender -b data/cell.blend -P game/cells.py      the 3 m pieces of the endless corridors -> game/out/{cells.glb,props/corridor_3m.glb,props/frame_3m.glb}
cells.glb holds every piece with its baked light. Each one runs from x = 0 to 3, the walls at z = -1.5 and 1.5, the floor at y = 0"""
import bpy, sys, json, pathlib, numpy as np
ROOT = pathlib.Path(__file__).resolve().parents[1]; src = (ROOT / 'game/export.py').read_text(encoding='utf-8'); a = src.index('# ---------------------------------------------------------------- baked light per vertex'); __file__ = str(ROOT / 'game/export.py'); exec(compile(src[:a], 'export.py', 'exec'))
LIT = np.load(ROOT / 'data/cell_light.npz'); REP = {}; i = src.index('def gltf('); j = src.index("gltf(O / 'fifth_corner.glb'"); exec(compile(src[i:j], 'export.py', 'exec')); root = empty('cells'); K = {}; OUT = [root]
for o in sorted((o for o in bpy.data.objects if o.type == 'MESH'), key=lambda o: o.name):
    k, p = o.name.split('.'); me = o.data
    if 'Color' not in me.color_attributes: c = me.color_attributes.new('Color', 'FLOAT_COLOR', 'CORNER'); c.data.foreach_set('color', np.ones(len(me.loops) * 4, np.float32))
    lit_attr(me, np.clip(LIT[f'{k}.{p}'], 0, 60) if f'{k}.{p}' in LIT.files else np.zeros((len(me.vertices), 3))); active(me)
    if k not in K: K[k] = empty(k, root); OUT.append(K[k])
    o.parent = K[k]; o.name = me.name = f'{k}_{p}'; OUT.append(o)
bpy.context.view_layer.update(); gltf(O / 'cells.glb', OUT)
for name, k in (('corridor_3m', 'shut'), ('frame_3m', 'open')):
    e = empty(name); L = []
    for o in [o for o in OUT if o.parent == K[k]]: me = o.data.copy(); me.attributes.remove(me.attributes['_LIGHT']); active(me); q = bpy.data.objects.new(f'{name}_{o.name.split("_")[-1]}', me); sc.collection.objects.link(q); q.parent = e; L.append(q)
    bpy.context.view_layer.update(); gltf(O / 'props' / f'{name}.glb', [e] + L, False); REP[name] = [REP.pop(f'{name}.glb'), tris(L)]
REP['pieces'] = {k: tris([o for o in OUT if o.parent == v]) for k, v in K.items()}; json.dump(REP, open(T / 'cells.json', 'w')); print(json.dumps(REP)); print('CELLS')
