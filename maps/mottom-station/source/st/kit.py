"""Mesh helpers: every part is real geometry with chamfered edges, built with numpy and bmesh."""
import bpy, bmesh, math, numpy as np
from mathutils import Vector, Matrix, Euler
COL = [None]
def coll(name, parent=None):
    c = bpy.data.collections.new(name); (parent or bpy.context.scene.collection).children.link(c); return c
def link(o): COL[0].objects.link(o); return o
def mesh(name, v, f, mat=None, smooth=False, uv=None, attrs=None, normals=None, mi=None):
    """v (n,3); f list of int arrays, each (m,k). uv per loop arrays matching f order."""
    v = np.asarray(v, 'f4'); f = [np.asarray(a, 'i4') for a in (f if isinstance(f, list) else [f])]
    if not sum(map(len, f)):                                        # bare points
        me = bpy.data.meshes.new(name); me.vertices.add(len(v)); me.vertices.foreach_set('co', v.ravel())
        for k, a in (attrs or {}).items(): a = np.asarray(a, 'f4'); me.attributes.new(k, 'FLOAT' if a.ndim == 1 else 'FLOAT_VECTOR', 'POINT').data.foreach_set('value' if a.ndim == 1 else 'vector', a.ravel())
        return link(bpy.data.objects.new(name, me))
    me = bpy.data.meshes.new(name); me.vertices.add(len(v)); me.vertices.foreach_set('co', v.ravel())
    lv = np.concatenate([a.ravel() for a in f]); tot = np.concatenate([np.full(len(a), a.shape[1], 'i4') for a in f]); me.loops.add(len(lv)); me.loops.foreach_set('vertex_index', lv); me.polygons.add(len(tot)); me.polygons.foreach_set('loop_start', np.concatenate([[0], np.cumsum(tot)[:-1]]).astype('i4'))
    if mi is not None: me.polygons.foreach_set('material_index', np.asarray(mi, 'i4'))
    me.update(calc_edges=True); me.polygons.foreach_set('use_smooth', np.full(len(tot), bool(smooth)))
    if uv is not None:
        for k, a in uv.items(): l = me.uv_layers.new(name=k); a = np.asarray(a, 'f4'); l.data.foreach_set('uv', (a[lv] if len(a) == len(v) else a).ravel())
    for k, a in (attrs or {}).items():
        a = np.asarray(a, 'f4'); t = me.attributes.new(k, 'FLOAT' if a.ndim == 1 else 'FLOAT_VECTOR', 'POINT'); t.data.foreach_set('value' if a.ndim == 1 else 'vector', a.ravel())
    if normals is not None: t = me.attributes.new('custom_normal', 'FLOAT_VECTOR', 'POINT'); t.data.foreach_set('vector', np.asarray(normals, 'f4').ravel())
    for m in (mat if isinstance(mat, (list, tuple)) else [mat]):
        if m: me.materials.append(m)
    return link(bpy.data.objects.new(name, me))
def grid_faces(n, m, keep=None):
    i = np.arange(n * m).reshape(n, m); q = np.stack([i[:-1, :-1], i[1:, :-1], i[1:, 1:], i[:-1, 1:]], -1).reshape(-1, 4); return q if keep is None else q[keep.ravel()]
def frombm(name, bm, mat, smooth=True, angle=35):
    me = bpy.data.meshes.new(name); bm.normal_update(); bm.to_mesh(me); bm.free(); me.materials.append(mat) if mat else None
    if smooth: me.polygons.foreach_set('use_smooth', [True] * len(me.polygons)); me.set_sharp_from_angle(angle=math.radians(angle))
    return link(bpy.data.objects.new(name, me))
def box(name, size, loc, mat, bevel=.003, rot=(0, 0, 0), seg=2, rnd=None):
    bm = bmesh.new(); bmesh.ops.create_cube(bm, size=1.); bmesh.ops.scale(bm, vec=size, verts=bm.verts)
    if bevel: bmesh.ops.bevel(bm, geom=bm.edges[:], offset=min(bevel, min(size) * .45), segments=seg, profile=.6, affect='EDGES')
    o = frombm(name, bm, mat, True, 50); o.location = loc; o.rotation_euler = rot
    if rnd is not None: o.data.attributes.new('rnd', 'FLOAT', 'POINT').data.foreach_set('value', [float(rnd)] * len(o.data.vertices))
    return o
def cyl(name, r, h, loc, mat, rot=(0, 0, 0), n=32, r2=None, bevel=.0015):
    bm = bmesh.new(); bmesh.ops.create_cone(bm, cap_ends=True, segments=n, radius1=r, radius2=r if r2 is None else r2, depth=h)
    if bevel: bmesh.ops.bevel(bm, geom=[e for e in bm.edges if any(len(f.verts) > 4 for f in e.link_faces)], offset=bevel, segments=2, profile=.6, affect='EDGES')
    o = frombm(name, bm, mat, True, 50); o.location = loc; o.rotation_euler = rot; return o
def lathe(name, prof, loc, mat, rot=(0, 0, 0), n=40, angle=35):
    p = np.array(prof, float); a = np.linspace(0, 2 * np.pi, n, endpoint=False); v = np.stack([p[:, None, 0] * np.cos(a), p[:, None, 0] * np.sin(a), np.repeat(p[:, None, 1], n, 1)], -1).reshape(-1, 3); i = np.arange(len(p) * n).reshape(len(p), n); j = np.roll(i, -1, 1)
    o = mesh(name, v, np.stack([i[:-1], j[:-1], j[1:], i[1:]], -1).reshape(-1, 4), mat, True); o.data.set_sharp_from_angle(angle=math.radians(angle)); o.location = loc; o.rotation_euler = rot; return o
def tube(name, pts, r, mat, n=12, closed=False, sag=None):
    """round tube along points with parallel-transport frames."""
    p = np.asarray(pts, float); t = np.gradient(p, axis=0); t /= np.linalg.norm(t, axis=1)[:, None] + 1e-9; u = np.cross(t[0], [0, 0, 1.]); u = np.array([1., 0, 0]) if np.linalg.norm(u) < 1e-3 else u / np.linalg.norm(u); V = []; a = np.linspace(0, 2 * np.pi, n, endpoint=False)
    for q, d in zip(p, t): u = u - d * (u @ d); u /= np.linalg.norm(u); w = np.cross(d, u); V.append(q + r * (np.cos(a)[:, None] * u + np.sin(a)[:, None] * w))
    i = np.arange(len(p) * n).reshape(len(p), n); j = np.roll(i, -1, 1); return mesh(name, np.concatenate(V), [np.stack([i[:-1], j[:-1], j[1:], i[1:]], -1).reshape(-1, 4), i[:1, ::-1], i[-1:]], mat, True)
def arc(pts, r=.08, n=7):
    """round the corners of a polyline."""
    p = [np.array(q, float) for q in pts]; o = [p[0]]
    for a, b, c in zip(p, p[1:], p[2:]):
        u, v = (a - b) / np.linalg.norm(a - b), (c - b) / np.linalg.norm(c - b); k = min(r, np.linalg.norm(a - b) * .45, np.linalg.norm(c - b) * .45); s, e = b + u * k, b + v * k
        for t in np.linspace(0, 1, n): o.append((1 - t) ** 2 * s + 2 * t * (1 - t) * b + t * t * e)
    return np.array(o + [p[-1]])
def extrude(name, prof, y0, y1, mat, seg=1, closed=True, smooth=True, angle=30, axis='y', attrs=None):
    """constant section (x,z) swept along y."""
    p = np.array(prof, float); n = len(p); ys = np.linspace(y0, y1, seg + 1); v = np.stack([np.tile(p[:, 0], seg + 1), np.repeat(ys, n), np.tile(p[:, 1], seg + 1)], 1); i = np.arange((seg + 1) * n).reshape(seg + 1, n); j = np.roll(i, -1, 1); q = np.stack([i[:-1], i[1:], j[1:], j[:-1]], -1); q = q if closed else q[:, :-1]
    f = [q.reshape(-1, 4)] + ([i[:1], i[-1:, ::-1]] if closed else []); o = mesh(name, v, f, mat, smooth); o.data.set_sharp_from_angle(angle=math.radians(angle)) if smooth else None; return o
def scatter(name, pts, rot, scl, col, mat=None):
    """instances of the objects in `col` on points; numpy arrays in, one geometry-nodes object out."""
    o = mesh(name, pts, [np.zeros((0, 3), 'i4')], None, attrs=dict(rot=rot, scl=scl)); t = bpy.data.node_groups.new(name, 'GeometryNodeTree'); t.interface.new_socket('Geometry', in_out='INPUT', socket_type='NodeSocketGeometry'); t.interface.new_socket('Geometry', in_out='OUTPUT', socket_type='NodeSocketGeometry'); N = t.nodes; gi, go = N.new('NodeGroupInput'), N.new('NodeGroupOutput')
    m2p = N.new('GeometryNodeMeshToPoints'); ci = N.new('GeometryNodeCollectionInfo'); ci.inputs[0].default_value = col; ci.inputs['Separate Children'].default_value = True; ci.inputs['Reset Children'].default_value = True; iop = N.new('GeometryNodeInstanceOnPoints'); iop.inputs['Pick Instance'].default_value = True
    ar, asc, ri = N.new('GeometryNodeInputNamedAttribute'), N.new('GeometryNodeInputNamedAttribute'), N.new('FunctionNodeRandomValue'); ar.data_type = 'FLOAT_VECTOR'; ar.inputs[0].default_value = 'rot'; asc.data_type = 'FLOAT_VECTOR' if np.asarray(scl).ndim > 1 else 'FLOAT'; asc.inputs[0].default_value = 'scl'; ri.data_type = 'INT'; mm = [s for s in ri.inputs if s.enabled]; mm[0].default_value = 0; mm[1].default_value = 999
    e2r = N.new('FunctionNodeEulerToRotation'); L = t.links.new; on = lambda n: [s for s in n.outputs if s.enabled][0]; L(gi.outputs[0], m2p.inputs[0]); L(m2p.outputs[0], iop.inputs['Points']); L(ci.outputs[0], iop.inputs['Instance']); L(on(ri), iop.inputs['Instance Index']); L(on(ar), e2r.inputs[0]); L(e2r.outputs[0], iop.inputs['Rotation']); L(on(asc), iop.inputs['Scale']); L(iop.outputs[0], go.inputs[0])
    md = o.modifiers.new('scatter', 'NODES'); md.node_group = t; return o
