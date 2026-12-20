"""Blender helpers: node sugar, materials, meshes, lights"""
import bpy, os, math, numpy as np
from mathutils import Matrix
bpy.ops.wm.read_factory_settings(use_empty=True); sc = bpy.context.scene
rgb = lambda h: tuple(((int(h[i:i+2], 16) / 255) ** 2.2) for i in (0, 2, 4)) + (1,)
class G:
    def __init__(s, m):
        s.n, s.l = m.node_tree.nodes, m.node_tree.links; g = s.node('ShaderNodeNewGeometry'); s.P = g.outputs['Position']; s.N = g.outputs['Normal']; s.back = g.outputs['Backfacing']; s.x, s.y, s.z = s.sep(s.P)
    def node(s, t, **k):
        x = s.n.new(t)
        for a, b in k.items(): setattr(x, a, b)
        return x
    def set(s, sock, v):
        if isinstance(v, bpy.types.NodeSocket): s.l.new(v, sock)
        else: sock.default_value = v
    def sep(s, v): x = s.node('ShaderNodeSeparateXYZ'); s.set(x.inputs[0], v); return tuple(x.outputs)
    def m(s, op, a, b=0., c=0.):
        x = s.node('ShaderNodeMath', operation=op)
        for i, v in enumerate((a, b, c)): s.set(x.inputs[i], v)
        return x.outputs[0]
    def add(s, a, b): return s.m('ADD', a, b)
    def sub(s, a, b): return s.m('SUBTRACT', a, b)
    def mul(s, a, b): return s.m('MULTIPLY', a, b)
    def fr(s, a): return s.m('FRACT', a)
    def pp(s, a, b): return s.m('PINGPONG', a, b)
    def noise(s, vec, scale, detail=3., rough=.55):
        x = s.node('ShaderNodeTexNoise'); s.set(x.inputs['Vector'], vec); x.inputs['Scale'].default_value = scale; x.inputs['Detail'].default_value = detail; x.inputs['Roughness'].default_value = rough; return x.outputs[0]
    def white(s, vec): x = s.node('ShaderNodeTexWhiteNoise'); s.set(x.inputs[0], vec); return x.outputs[0]
    def ramp(s, f, a, b):
        x = s.node('ShaderNodeMapRange', interpolation_type='SMOOTHSTEP'); s.set(x.inputs[0], f); x.inputs[1].default_value = a; x.inputs[2].default_value = b; return x.outputs[0]
    def mix(s, f, a, b):
        x = s.node('ShaderNodeMix', data_type='RGBA'); s.set(x.inputs[0], f); s.set(x.inputs[6], a); s.set(x.inputs[7], b); return x.outputs[2]
    def vec(s, x, y, z): c = s.node('ShaderNodeCombineXYZ'); [s.set(c.inputs[i], v) for i, v in enumerate((x, y, z))]; return c.outputs[0]
    def bump(s, h, st, d=.01): x = s.node('ShaderNodeBump'); x.inputs['Strength'].default_value = st; x.inputs['Distance'].default_value = d; s.set(x.inputs['Height'], h); return x.outputs[0]
    def value(s, v, name): x = s.node('ShaderNodeValue'); x.name = name; x.outputs[0].default_value = v; return x.outputs[0]
    def obj(s): return s.node('ShaderNodeTexCoord').outputs['Object']
    def uv(s): return s.node('ShaderNodeTexCoord').outputs['UV']
    def image(s, img, vec, interp='Linear', ext='REPEAT'): x = s.node('ShaderNodeTexImage', interpolation=interp, extension=ext); x.image = img; s.set(x.inputs[0], vec); return x.outputs[0]
def pbr(name, fn):
    """fn(g) -> dict(col, rough, metal, normal, emit, power, coat)"""
    m = bpy.data.materials.new(name); m.use_nodes = True; p = m.node_tree.nodes['Principled BSDF']; g = G(m); r = fn(g)
    for k, sock in (('col', 'Base Color'), ('rough', 'Roughness'), ('metal', 'Metallic'), ('normal', 'Normal'), ('emit', 'Emission Color'), ('power', 'Emission Strength'), ('coat', 'Coat Weight'), ('sheen', 'Sheen Weight'), ('spec', 'Specular IOR Level')):
        if k in r: g.set(p.inputs[sock], r[k])
    return m
def flat(name, h, r=.5, metal=0., **k): return pbr(name, lambda g: dict(col=rgb(h), rough=r, metal=metal, **k))
def glow(name, color, st):
    m = bpy.data.materials.new(name); m.use_nodes = True; n = m.node_tree.nodes; n.clear(); e = n.new('ShaderNodeEmission'); o = n.new('ShaderNodeOutputMaterial'); m.node_tree.links.new(e.outputs[0], o.inputs[0])
    e.inputs[0].default_value = (*color[:3], 1); e.inputs[1].default_value = st; return m, e
def mesh(name, v, f, m, smooth=False, parent=None):
    me = bpy.data.meshes.new(name); me.from_pydata([tuple(map(float, p)) for p in v], [], f); me.materials.append(m)
    if smooth: me.polygons.foreach_set('use_smooth', [True] * len(me.polygons))
    o = bpy.data.objects.new(name, me); sc.collection.objects.link(o)
    if parent: o.parent = parent
    return o
def boxes(name, bs, m, bevel=0, parent=None):
    v, f = [], []
    for x0, y0, z0, x1, y1, z1 in bs:
        x0, x1 = sorted((x0, x1)); y0, y1 = sorted((y0, y1)); z0, z1 = sorted((z0, z1))
        i = len(v); v += [(x0,y0,z0),(x1,y0,z0),(x1,y1,z0),(x0,y1,z0),(x0,y0,z1),(x1,y0,z1),(x1,y1,z1),(x0,y1,z1)]
        f += [tuple(i + k for k in q) for q in ((0,3,2,1),(4,5,6,7),(0,1,5,4),(1,2,6,5),(2,3,7,6),(3,0,4,7))]
    o = mesh(name, v, f, m, parent=parent)
    if bevel: b = o.modifiers.new('b', 'BEVEL'); b.width = bevel; b.segments = 2
    return o
def tube(name, pts, r, m, seg=12, parent=None, closed=False):
    P = np.array(pts, float); n = len(P); rr = np.broadcast_to(r, (n,)); v, f = [], []
    for i in range(n):
        d = P[(i + 1) % n if closed else min(i + 1, n - 1)] - P[(i - 1) % n if closed else max(i - 1, 0)]; d /= np.linalg.norm(d) + 1e-9
        a = np.cross(d, (0, 0, 1) if abs(d[2]) < .9 else (1, 0, 0)); a /= np.linalg.norm(a); b = np.cross(d, a)
        v += [P[i] + rr[i] * (math.cos(q) * a + math.sin(q) * b) for q in np.arange(seg) * 2 * math.pi / seg]
    for i in range(n if closed else n - 1):
        j = (i + 1) % n
        f += [(i*seg+k, i*seg+(k+1)%seg, j*seg+(k+1)%seg, j*seg+k) for k in range(seg)]
    if not closed: f += [tuple(range(seg))[::-1], tuple((n-1)*seg + k for k in range(seg))]
    return mesh(name, v, f, m, True, parent)
def ring(name, c, R, r, m, axis='y', parent=None, seg=40):
    q = np.arange(seg) * 2 * math.pi / seg; a, b = np.cos(q) * R, np.sin(q) * R; z = 0 * q
    P = {'x': np.c_[z, a, b], 'y': np.c_[a, z, b], 'z': np.c_[a, b, z]}[axis] + np.array(c); return tube(name, P, r, m, 10, parent, True)
def lathe(name, prof, loc, m, seg=32, parent=None):
    v = [(loc[0] + r * math.cos(q), loc[1] + r * math.sin(q), loc[2] + z) for r, z in prof for q in np.arange(seg) * 2 * math.pi / seg]
    f = [(i*seg+k, i*seg+(k+1)%seg, (i+1)*seg+(k+1)%seg, (i+1)*seg+k) for i in range(len(prof)-1) for k in range(seg)]; return mesh(name, v, f, m, True, parent)
def empty(name, loc=(0, 0, 0), rz=0., parent=None): o = bpy.data.objects.new(name, None); sc.collection.objects.link(o); o.location = loc; o.rotation_euler[2] = rz; o.parent = parent; return o
def area(name, loc, size, e, color=(1, 1, 1), rot=(0, 0, 0), parent=None, data=None, spread=None):
    if data is None:
        data = bpy.data.lights.new(name, 'AREA'); data.shape = 'RECTANGLE'; data.size, data.size_y = size; data.energy = e; data.color = color[:3]
        if spread: data.spread = spread
    o = bpy.data.objects.new(name, data); o.location = loc; o.rotation_euler = rot; o.visible_camera = False; o.parent = parent; sc.collection.objects.link(o); return o
def point(name, loc, e, color=(1, 1, 1), r=.05, parent=None):
    d = bpy.data.lights.new(name, 'POINT'); d.energy = e; d.color = color[:3]; d.shadow_soft_size = r; o = bpy.data.objects.new(name, d); o.location = loc; o.visible_camera = False; o.parent = parent; sc.collection.objects.link(o); return o
def shade_only(o): o.visible_diffuse = o.visible_glossy = False; return o        # glowing panel that a real lamp stands in for
