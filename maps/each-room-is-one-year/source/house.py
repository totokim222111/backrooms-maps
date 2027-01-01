"""the house of thirty-eight living rooms"""
import sys, math; WORK = 'work'; sys.path.insert(0, '.'); import plan, mathutils; SPP = 320; Y = plan.YEARS
def pieces(bpy): return {str(y): [o for c in 'RW' for o in bpy.data.collections[f'{c}{y}'].all_objects] for y in Y}
def cell(o):
    n = o.name; big = '2027' in n
    return (.34 if big else .2) if n.startswith(('A', 'B')) and ('_w_' in n or '_f_' in n or n.endswith('_ceil') or 'rug' in n) else .5 if n.startswith(('A', 'B')) else 9.
def near(n): k = Y.index(int(n)); return [str(q) for q in Y[max(0, k - 2):k + 4]]
def day(bpy, on):
    g = .45; O = bpy.data.objects; S = O.get('SUN'); az, el = math.radians(47 + 5 * g), math.radians(10.5 + 7 * g)
    if S: S.rotation_euler = mathutils.Vector((math.sin(az) * math.cos(el), -math.cos(az) * math.cos(el), -math.sin(el))).to_track_quat('-Z', 'Y').to_euler(); S.data.energy = 15 * (1 + .5 * g) * on
    for o in O:
        if o.type == 'LIGHT':
            if 'E0' not in o: o['E0'] = o.data.energy
            if o.name.startswith('SKY'): o.data.energy = 95 * (1 + .5 * g) * on
            elif o.name.startswith('FX'): o.data.energy = 0. if on else 60.; o.data.color = (1, 1, 1)
            elif o.name != 'SUN': o.data.energy = o['E0'] * on
    for m in bpy.data.materials:
        for n in (m.node_tree.nodes if m.use_nodes else []):
            if n.type == 'EMISSION':
                if 'E0' not in n: n['E0'] = n.inputs[1].default_value
                n.inputs[1].default_value = (1.15 * (1 + .5 * g) if m.name == 'dawn' else 0. if n.name == 'F' else n['E0']) * on
def sun(bpy):
    day(bpy, 1); bpy.context.scene.cycles.max_bounces = 0
    for o in bpy.data.objects:
        if o.type == 'LIGHT' and o.name != 'SUN': o.data.energy = 0.
    for m in bpy.data.materials:
        for n in (m.node_tree.nodes if m.use_nodes else []):
            if n.type == 'EMISSION': n.inputs[1].default_value = 0.
import os; LAYERS = {'s': sun} if os.environ.get('AS') == '_sun' else {'l': lambda b: day(b, 1), 'l2': lambda b: day(b, 0)}
def lamps(bpy, n, L, layer):
    lo, hi = plan.START[int(n)] - 9, plan.START[int(n)] + plan.L[int(n)] + 9
    for o in L: o.hide_render = o.data.type != 'SUN' and not lo < o.matrix_world.translation.y < hi
def report(bpy): return {} if os.environ.get('AS') else dict(lamps=[dict(name=o.name, at=list(o.matrix_world.translation), colour=list(o.data.color), watt=o.get('E0', 0), kind=o.data.type, size=o.data.shadow_soft_size) for o in bpy.data.objects if o.type == 'LIGHT'])
def prep(bpy):
    for c in bpy.data.curves:
        if hasattr(c, 'body'): c.resolution_u = 3; c.bevel_resolution = 0
