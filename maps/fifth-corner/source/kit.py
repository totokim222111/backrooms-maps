"""Small modelling kit for Blender: every part gets metre-true UVs, a material and a chunk; chunks are joined at the end."""
import bpy, bmesh, math, json, pathlib, numpy as np
from mathutils import Matrix, Vector
ROOT = pathlib.Path(__file__).resolve().parent
TILE = dict(wallpaper=1.5, carpet=1.5, ctile=1.2, drywall=1.2, pine=.6, ply=1.2, steel=.6)
SIGN = json.load(open(ROOT / 'data/signs.json'))
PARTS, COL, MATS = {}, [], {}
def mat(name):
    if name not in MATS: MATS[name] = bpy.data.materials.new(name); MATS[name].use_nodes = True; MATS[name].use_backface_culling = True
    return MATS[name]
def emit(chunk, bm, m, uv=None, tint=None, up=None, rot=False, off=(0, 0)):
    """finish a bmesh: box-projected uv unless the loops carry one already (uv=True)"""
    L = bm.loops.layers.uv.get('uv0') or bm.loops.layers.uv.new('uv0'); s = TILE.get(m, 1.)
    if not uv:
        bm.normal_update()
        for f in bm.faces:
            n = f.normal; a = max(range(3), key=lambda i: abs(n[i]))
            for l in f.loops:
                c = l.vert.co; p = (c.y * (1 if n.x > 0 else -1), c.z) if a == 0 else (c.x * (-1 if n.y > 0 else 1), c.z) if a == 1 else (c.x, c.y * (1 if n.z > 0 else -1))
                if up == 'x': p = (c.z, c.x) if a == 1 else (c.y, c.x) if a == 2 else p
                if up == 'y': p = (c.z, c.y) if a == 0 else (c.x, c.y) if a == 2 else p
                if rot: p = (p[1], p[0])
                l[L].uv = (p[0] / s + off[0], p[1] / s + off[1])
    C = bm.loops.layers.float_color.new('Color'); t = tuple(tint or (1, 1, 1)) + (1.,)
    for f in bm.faces:
        for l in f.loops: l[C] = t
    me = bpy.data.meshes.new(chunk); bm.to_mesh(me); bm.free(); me.materials.append(mat(m)); o = bpy.data.objects.new(chunk, me); bpy.context.scene.collection.objects.link(o); PARTS.setdefault(chunk, []).append(o); return o
def box(chunk, size, loc, m, bevel=.004, seg=1, rot=None, drop='', col=False, **k):
    """size, centre. drop: faces left out, e.g. 'z-' 'x+'"""
    bm = bmesh.new(); bmesh.ops.create_cube(bm, size=1.); bmesh.ops.scale(bm, vec=size, verts=bm.verts)
    if drop:
        bm.normal_update(); D = [f for f in bm.faces for d in drop.split() if f.normal['xyz'.index(d[0])] * (1 if d[1] == '+' else -1) > .9]; bmesh.ops.delete(bm, geom=D, context='FACES')
    if bevel: b = min(bevel, min(size) * .45); bmesh.ops.bevel(bm, geom=[e for e in bm.edges if len(e.link_faces) == 2], offset=b, segments=seg, profile=.5, affect='EDGES')
    M = Matrix.Translation(loc) @ (rot.to_4x4() if rot is not None else Matrix())
    if rot is not None and not k.get('uv'): k['off'] = (loc[0] * .37, loc[1] * .31); o = emit(chunk, bm, m, **k); o.data.transform(M)
    else: bmesh.ops.transform(bm, matrix=M, verts=bm.verts); o = emit(chunk, bm, m, **k)
    if col: COL.append(('box', tuple(size), tuple(loc)))
    return o
def quad(chunk, p, m, uv=None, **k):
    """four corners counter clockwise seen from the front; uv = rectangle (u0, v0, u1, v1) or None"""
    bm = bmesh.new(); V = [bm.verts.new(q) for q in p]; f = bm.faces.new(V)
    if uv: L = bm.loops.layers.uv.new('uv0'); [setattr(l[L], 'uv', c) for l, c in zip(f.loops, ((uv[0], uv[1]), (uv[2], uv[1]), (uv[2], uv[3]), (uv[0], uv[3])))]; k['uv'] = True
    return emit(chunk, bm, m, **k)
def sign(chunk, name, c, w, h, face, m='signs', tilt=0., **k):
    """a flat plate with a picture. face: '+x' '-x' '+y' '-y' '+z' ; tilt leans it back (radians)"""
    d = {'+x': (0, 1, 0), '-x': (0, -1, 0), '+y': (-1, 0, 0), '-y': (1, 0, 0), '+z': (1, 0, 0)}[face]; r = Vector(d); n = Vector({'+x': (1, 0, 0), '-x': (-1, 0, 0), '+y': (0, 1, 0), '-y': (0, -1, 0), '+z': (0, 0, 1)}[face]); u = n.cross(r); u = (u * math.cos(tilt) - n * math.sin(tilt)); c = Vector(c)
    return quad(chunk, [c - r * w / 2 - u * h / 2, c + r * w / 2 - u * h / 2, c + r * w / 2 + u * h / 2, c - r * w / 2 + u * h / 2], m, SIGN[name] if isinstance(name, str) else name, **k)
def lathe(chunk, prof, loc, m, n=20, rot=None, closed=False, **k):
    """profile [(radius, height)], from bottom to top on the outside"""
    bm = bmesh.new(); L = bm.loops.layers.uv.new('uv0'); s = TILE.get(m, 1.); rows = []; run = [0.]
    for a, b in zip(prof, prof[1:]): run.append(run[-1] + math.dist(a, b))
    rm = max(p[0] for p in prof)
    for r, z in prof: rows.append([bm.verts.new((r * math.cos(2 * math.pi * i / n), r * math.sin(2 * math.pi * i / n), z)) for i in range(n)] if r > 1e-5 else [bm.verts.new((0, 0, z))])
    for j, (A, B) in enumerate(zip(rows, rows[1:])):
        for i in range(n):
            i2 = (i + 1) % n; q = [A[i % len(A)], A[i2 % len(A)], B[i2 % len(B)], B[i % len(B)]]; t = [(i, j), (i + 1, j), (i + 1, j + 1), (i, j + 1)]; keep = [x for x in range(4) if q[x] not in q[:x]]
            if len(keep) < 3: continue
            f = bm.faces.new([q[x] for x in keep])
            for l, x in zip(f.loops, keep): l[L].uv = (t[x][0] / n * max(round(2 * math.pi * rm / s), 1), run[t[x][1]] / s)
    M = Matrix.Translation(loc) @ (rot.to_4x4() if rot is not None else Matrix()); bmesh.ops.transform(bm, matrix=M, verts=bm.verts); return emit(chunk, bm, m, uv=True, **k)
def tube(chunk, P, r, m, n=8, caps=True, closed=False, **k):
    """round bar along a polyline; r a number or one radius per point"""
    P = np.asarray(P, float); R = np.broadcast_to(r, len(P)); bm = bmesh.new(); L = bm.loops.layers.uv.new('uv0'); s = TILE.get(m, 1.); rows = []; run = np.r_[0, np.cumsum(np.linalg.norm(np.diff(P, axis=0), axis=1))]; u = None; N = len(P)
    for i in range(N):
        t = (P[(i + 1) % N] - P[i - 1]) if closed else P[min(i + 1, N - 1)] - P[max(i - 1, 0)]; t = t / np.linalg.norm(t)
        if u is None: u = np.cross(t, (0, 0, 1) if abs(t[2]) < .9 else (1, 0, 0))
        u = u - t * (u @ t); u /= np.linalg.norm(u); w = np.cross(t, u); rows.append([bm.verts.new(P[i] + R[i] * (math.cos(a) * u + math.sin(a) * w)) for a in np.linspace(0, 2 * math.pi, n, endpoint=False)])
    J = list(zip(range(N - 1), range(1, N))) + ([(N - 1, 0)] if closed else [])
    for a, b in J:
        for i in range(n): f = bm.faces.new((rows[a][i], rows[a][(i + 1) % n], rows[b][(i + 1) % n], rows[b][i])); vb = run[b] if b else run[-1] + .1; [setattr(l[L], 'uv', c) for l, c in zip(f.loops, ((i / n, run[a] / s), ((i + 1) / n, run[a] / s), ((i + 1) / n, vb / s), (i / n, vb / s)))]
    if caps and not closed: bm.faces.new(rows[0][::-1]); bm.faces.new(rows[-1])
    return emit(chunk, bm, m, uv=True, **k)
def sweep(chunk, prof, P, N, mats, closed=False, z=0., caps=True, umul=1., shrink=None, **k):
    """profile [(offset, height)] carried along a plan path with outward normals N. mats: one material, or one per profile segment (None = open). Face normal =
    path direction x profile direction: go up the outer side, inward over the top, down the inner side. shrink(i) -> factor for puffed ends"""
    P, N = np.asarray(P, float), np.asarray(N, float); n = len(P); pr = np.asarray(prof, float); mats = [mats] * (len(pr) - 1) if isinstance(mats, str) else mats; run = np.r_[0, np.cumsum(np.linalg.norm(np.diff(P, axis=0), axis=1))]; pv = np.r_[0, np.cumsum(np.linalg.norm(np.diff(pr, axis=0), axis=1))]; out = []
    tot = run[-1] + (np.linalg.norm(P[0] - P[-1]) if closed else 0); ctr = pr.mean(0)
    def pt(i, j): q = pr[j] if shrink is None else ctr + (pr[j] - ctr) * shrink(i); return (*(P[i] + N[i] * q[0]), z + q[1])
    for m in dict.fromkeys(x for x in mats if x):
        bm = bmesh.new(); L = bm.loops.layers.uv.new('uv0'); s = TILE.get(m, 1.); sc = (max(round(tot / s), 1) / (tot / s) if closed else 1.) / s * umul; V = {}
        for j, mj in enumerate(mats):
            if mj != m: continue
            for a in range(n if closed else n - 1):
                b = (a + 1) % n; kk = [(a, j), (b, j), (b, j + 1), (a, j + 1)]; vs = [V.setdefault(q, None) or V.__setitem__(q, bm.verts.new(pt(*q))) or V[q] for q in kk]; f = bm.faces.new(vs); ub = run[b] if b else tot; [setattr(l[L], 'uv', c) for l, c in zip(f.loops, ((run[a] * sc, pv[j] / s), (ub * sc, pv[j] / s), (ub * sc, pv[j + 1] / s), (run[a] * sc, pv[j + 1] / s)))]
        if caps and not closed and m == next(x for x in mats if x):
            for i, rev in ((0, False), (n - 1, True)):
                f = bm.faces.new([bm.verts.new(pt(i, j)) for j in (range(len(pr))[::-1] if rev else range(len(pr)))]); [setattr(l[L], 'uv', (l.vert.co.x / s + l.vert.co.y / s, l.vert.co.z / s)) for l in f.loops]
        out.append(emit(chunk, bm, m, uv=True, **k))
    return out
def slab(chunk, loops, z, m, up=True, cut=(), **k):
    """flat polygon with holes"""
    bm = bmesh.new(); E = []
    for lp in loops: V = [bm.verts.new((*p[:2], z)) for p in lp]; E += [bm.edges.new((V[i], V[(i + 1) % len(V)])) for i in range(len(V))]
    bmesh.ops.triangle_fill(bm, use_beauty=True, use_dissolve=False, edges=E); bm.normal_update()
    for y in cut:
        for n in (1, -1): bmesh.ops.bisect_plane(bm, geom=bm.verts[:] + bm.edges[:] + bm.faces[:], plane_co=(0, n * y, 0), plane_no=(0, 1, 0))
    bm.normal_update()
    for f in bm.faces:
        if (f.normal.z > 0) != up: f.normal_flip()
    return emit(chunk, bm, m, **k)
def wall(chunk, a, b, z0, z1, m, holes=(), depth=.12, reveal=None, zs=None, sill='border', **k):
    """vertical wall from plan point a to b, seen with a on the left; holes (s0, s1, z0, z1) with reveals going back. zs: [(z, material)] changes of finish going up"""
    a, b = Vector((*a, 0)), Vector((*b, 0)); d = (b - a); ln = d.length; d.normalize(); n = Vector((d.y, -d.x, 0)); S = sorted({0., ln, *[h[0] for h in holes], *[h[1] for h in holes]}); bands = zs or [(z0, m)]
    for i, (zb, mb) in enumerate(bands):
        zt = bands[i + 1][0] if i + 1 < len(bands) else z1; Z = sorted({zb, zt, *[h[2] for h in holes if zb < h[2] < zt], *[h[3] for h in holes if zb < h[3] < zt]}); bm = bmesh.new(); V = {}
        vt = lambda s, z: V.get((s, z)) or V.setdefault((s, z), bm.verts.new(a + d * s + Vector((0, 0, z))))
        for s0, s1 in zip(S, S[1:]):
            for t0, t1 in zip(Z, Z[1:]):
                if any(h[0] - 1e-6 <= s0 and s1 <= h[1] + 1e-6 and h[2] - 1e-6 <= t0 and t1 <= h[3] + 1e-6 for h in holes): continue
                bm.faces.new((vt(s0, t0), vt(s1, t0), vt(s1, t1), vt(s0, t1)))
        emit(chunk, bm, mb, **k)
    for s0, s1, t0, t1, *z_ in holes:
        if not depth or z_: continue
        A, B = a + d * s0, a + d * s1; q = -n * depth; r = reveal or m; U = Vector((0, 0, t1)); W = Vector((0, 0, t0))
        quad(chunk, [A + W, A + W + q, A + U + q, A + U], r); quad(chunk, [B + W + q, B + W, B + U, B + U + q], r); quad(chunk, [A + U, A + U + q, B + U + q, B + U], r)
        quad(chunk, [A + W + q, A + W, B + W, B + W + q], r if t0 > z0 + 1e-3 else sill)
def quads(chunk, Q, m):
    """many flat quads in one go: Q = [(corners counter clockwise from the front, uv offset or None, tint)]"""
    bm = bmesh.new(); L = bm.loops.layers.uv.new('uv0'); C = bm.loops.layers.float_color.new('Color'); s = TILE.get(m, 1.)
    for p, off, tint in Q:
        V = [Vector(q) for q in p]; n = (V[1] - V[0]).cross(V[2] - V[0]).normalized(); f = bm.faces.new([bm.verts.new(q) for q in V]); a = max(range(3), key=lambda i: abs(n[i])); ox, oy = off or (0, 0); t = (*(tint or (1, 1, 1)), 1.)
        for l in f.loops: c = l.vert.co; q = (c.y * (1 if n.x > 0 else -1), c.z) if a == 0 else (c.x * (-1 if n.y > 0 else 1), c.z) if a == 1 else (c.x, c.y * (1 if n.z > 0 else -1)); l[L].uv = (q[0] / s + ox, q[1] / s + oy); l[C] = t
    return done(chunk, bm, m)
FC = {'x-': ((0, 0, 0), (0, 0, 1), (0, 1, 1), (0, 1, 0)), 'x+': ((1, 0, 0), (1, 1, 0), (1, 1, 1), (1, 0, 1)), 'y-': ((0, 0, 0), (1, 0, 0), (1, 0, 1), (0, 0, 1)), 'y+': ((0, 1, 0), (0, 1, 1), (1, 1, 1), (1, 1, 0)), 'z-': ((0, 0, 0), (0, 1, 0), (1, 1, 0), (1, 0, 0)), 'z+': ((0, 0, 1), (1, 0, 1), (1, 1, 1), (0, 1, 1))}
def boxes(chunk, B, m, grain=None):
    """many plain boxes: B = [(size, centre, faces left out, tint)]. grain: axis the texture runs along"""
    bm = bmesh.new(); L = bm.loops.layers.uv.new('uv0'); C = bm.loops.layers.float_color.new('Color'); s = TILE.get(m, 1.)
    for size, c, drop, tint in B:
        o = [c[i] - size[i] / 2 for i in range(3)]; t = (*(tint or (1, 1, 1)), 1.); g = grain if grain is not None else None
        for k, F in FC.items():
            if k in (drop or '').split(): continue
            f = bm.faces.new([bm.verts.new([o[i] + q[i] * size[i] for i in range(3)]) for q in F]); a = 'xyz'.index(k[0]); sg = 1 if k[1] == '+' else -1
            for l in f.loops:
                p = l.vert.co; q = (p.y * sg, p.z) if a == 0 else (-p.x * sg, p.z) if a == 1 else (p.x, p.y * sg)
                if g is not None and g != a: r = [i for i in range(3) if i not in (a, g)][0]; q = (p[r] + c[0] * .37 + c[1] * .31, p[g])
                l[L].uv = (q[0] / s, q[1] / s); l[C] = t
    return done(chunk, bm, m)
def done(chunk, bm, m): me = bpy.data.meshes.new(chunk); bm.to_mesh(me); bm.free(); me.materials.append(mat(m)); o = bpy.data.objects.new(chunk, me); bpy.context.scene.collection.objects.link(o); PARTS.setdefault(chunk, []).append(o); return o
def finish(cuts=None, weighted=()):
    """join the parts of every chunk. cuts: chunk -> list of (axis, positions): extra rows of points so that the part can bend"""
    out = {}
    for c, obs in PARTS.items():
        bpy.ops.object.select_all(action='DESELECT'); [o.select_set(True) for o in obs]; bpy.context.view_layer.objects.active = obs[0]
        if len(obs) > 1: bpy.ops.object.join()
        o = bpy.context.view_layer.objects.active; o.name = c; o.data.name = c; me = o.data; bm = bmesh.new(); bm.from_mesh(me); bmesh.ops.remove_doubles(bm, verts=bm.verts, dist=1e-5)
        for ax, pos in (cuts(c) if cuts else ()) or ():
            for p in pos: co = [0, 0, 0]; no = [0, 0, 0]; co[ax] = p; no[ax] = 1; bmesh.ops.bisect_plane(bm, geom=bm.verts[:] + bm.edges[:] + bm.faces[:], plane_co=co, plane_no=no, dist=1e-5)
        bm.normal_update()
        for f in bm.faces: f.smooth = True
        for e in bm.edges: e.smooth = len(e.link_faces) == 2 and e.calc_face_angle(3.2) < math.radians(50)
        bmesh.ops.triangulate(bm, faces=[f for f in bm.faces if len(f.verts) > 4]); bm.to_mesh(me); bm.free()
        if c in weighted: w = o.modifiers.new('wn', 'WEIGHTED_NORMAL'); w.keep_sharp = True; w.weight = 50; bpy.ops.object.modifier_apply(modifier='wn')
        out[c] = o
    return out
