"""blender -b --factory-startup -t 10 -P game/build_map.py -- [light] [export]
Rebuilds the station from the film's own code as a light, engine-ready map:
  one quad per wall tile (cells of a 128-tile atlas), tiling PBR materials, separate named objects, lightmap UVs, collision.
  light  : bake the lamps into a lightmap (shell) and a `_LIGHT` vertex attribute (everything else)
  export : write glb/*.glb and scene.json"""
import bpy, sys, os, math, json, time, numpy as np
sys.path.insert(0, os.getcwd()); sys.path.insert(0, os.path.abspath('game'))
from pathlib import Path
from st import kit as K, shell as H, build as B, props as X, mats as Q, dim as D
from st.dim import *
from st.shell import Q_
ROOT = Path(os.getcwd()); TEX = ROOT / 'game/tex'; MP = ROOT / 'maps'; OUT = ROOT / 'game/out'; OUT.mkdir(exist_ok=True); ARGS = sys.argv[sys.argv.index('--') + 1:] if '--' in sys.argv else []
g = np.random.default_rng(77); SIZE = json.load(open('game/sizes.json')); Q_P = dict(tile='tiles')

# ---------------------------------------------------------------- lighter versions of the film's mesh helpers
_box, _cyl, _tube, _lathe = K.box, K.cyl, K.tube, K.lathe; TINY = {'screw', 'butt'}
def box(name, size, loc, mat, bevel=.003, rot=(0, 0, 0), seg=2, rnd=None): b = bevel if bevel >= .004 and min(size) > .016 and name not in ('clip', 'saddle', 'chair', 'gasket', 'cover arm', 'shelf', 'price rail') else 0; return _box(name, size, loc, mat, b, rot, 1, rnd)
def cyl(name, r, h, loc, mat, rot=(0, 0, 0), n=32, r2=None, bevel=.0015): return _cyl(name, r, h, loc, mat, rot, max(6, min(n, 8 if r < .015 else 14 if r < .06 else 28)), r2, 0)
def tube(name, pts, r, mat, n=12, closed=False, sag=None): p = np.asarray(pts, float); p = p if len(p) <= 40 else np.concatenate([p[:-1:max(1, len(p) // 75)], p[-1:]]); return _tube(name, p, r, mat, 5 if r < .006 else min(n, 8 if r < .025 else 10), closed, sag)
def lathe(name, prof, loc, mat, rot=(0, 0, 0), n=40, angle=35): return _lathe(name, prof, loc, mat, rot, {'clock case': 40, 'clock glass': 24}.get(name, 12 if name == 'insulator' else min(n, 20)), angle)
_ext = K.extrude
def extrude(name, prof, y0, y1, mat, seg=1, **k): return _ext(name, prof, y0, y1, mat, max(seg, int(abs(y1 - y0) / 1.4)), **k)
for mod in (K, H, B, X): mod.box, mod.cyl, mod.tube, mod.lathe, mod.extrude = box, cyl, tube, lathe, extrude

# ---------------------------------------------------------------- walls: one quad per tile
import cv2_free as IM
WA, WS = [IM.read(MP / n) for n in ('wall_a.png', 'wall_s.png')]
def sample(im, u, v): h, w = im.shape[:2]; x = np.clip(u * w - .5, 0, w - 1.001); y = np.clip((1 - v) * h - .5, 0, h - 1.001); i, j = x.astype(int), y.astype(int); a, b = (x - i)[..., None], (y - j)[..., None]; I = im.reshape(h, w, -1); return (I[j, i] * (1 - a) + I[j, i + 1] * a) * (1 - b) + (I[j + 1, i] * (1 - a) + I[j + 1, i + 1] * a) * b
def weather(u, v):
    """vertex colour of the glazed wall: soot, rust and lime where the water runs."""
    a = sample(WA, u, v); s = sample(WS, u, v)[..., :1]; rust, lime = a[..., :1], a[..., 1:2]; c = np.ones(u.shape + (3,)); L3 = lambda c, k, t: c * (1 - k) + np.array(t) * k; c = L3(c, np.clip(s * 1.15 - .03, 0, .93), (.085, .068, .052)); c = L3(c, np.clip(rust * 1.1, 0, .85), (.36, .15, .05)); return np.clip(L3(c, np.clip(lime * .5, 0, .6), (.95, .92, .84)), .02, 1)
LM = {}                                                                             # lightmap charts: name -> (x0, y0, w, h) in a 4096 x 2048 atlas
def chart(k, u, v): x, y, w, h = LM[k]; return np.stack([(x + 4 + np.clip(u, 0, 1) * (w - 8)) / 4096, (y + 4 + np.clip(v, 0, 1) * (h - 8)) / 2048], -1)
LM.update(wall=(0, 0, 4096, 820), floor=(0, 824, 4096, 304), track=(0, 1132, 4096, 372), end0=(0, 1508, 528, 536), end1=(532, 1508, 528, 536), passage=(1064, 1508, 516, 536), pfloor=(1584, 1508, 516, 210))
def quads(name, C, U, V, N, A, B_, mat, wallst=None, kind=None, jitter=1.):
    n = len(C); hu, hv = PY / 2, PS / 2 * 1.012; s = np.array([(-1, -1), (1, -1), (1, 1), (-1, 1)], float); P = C[:, None] + s[None, :, :1] * hu * U[:, None] + s[None, :, 1:] * hv * V[:, None]; flip = (np.cross(U, V) * N).sum(1) < 0; f = np.arange(4 * n).reshape(n, 4); f[flip] = f[flip][:, ::-1]
    c, r = g.integers(0, 8, n), g.integers(0, 16, n); uv = (np.stack([c, r], -1)[:, None] + (s[None] + 1) / 2 * .994 + .003) / np.array([8, 16]); t = np.radians(.55); N2 = N + U * g.normal(0, t, n)[:, None] + V * g.normal(0, t, n)[:, None]; N2 /= np.linalg.norm(N2, axis=1)[:, None]
    if name == 'vault tiles': w = wallst[:, None] + s[None] * np.array([hu / L, hv / S]); lm = chart('wall', w[..., 0], w[..., 1]); col = weather(np.clip(w[..., 0], 0, 1), np.clip(w[..., 1], 0, 1))
    elif name == 'passage tiles': a = (P[..., 1] - OPEN_Y) / (OPEN_W / 2); ang = np.where(P[..., 2] < OPEN_H - .55, P[..., 2] * np.sign(-a) * -1, 0); arc = np.where(P[..., 2] < OPEN_H - .55, np.where(a > 0, P[..., 2], 6.6 - P[..., 2]), 1.8 + 1.5 * (1 - a)); lm = chart('passage', (P[..., 0] - 6.4) / 6.9, arc / 6.6); k = .80 + .20 * np.clip(P[..., 2] / .5, 0, 1); col = np.repeat(k[..., None], 3, -1)
    else: e = 'end0' if C[0, 1] < 1 else 'end1'; name += '_' + e[3:]; lm = chart(e, P[..., 0] / 7.2, (P[..., 2] + 1.35) / 7.3); k = np.clip(.62 + .12 * np.sin(P[..., 0] * 3.1) + .2 * np.clip(P[..., 2] / 3, 0, 1), 0, 1); col = np.repeat(k[..., None], 3, -1)
    o = mesh_np(name.replace(' ', '_'), P.reshape(-1, 3), f, np.repeat(N2, 4, 0)[f.ravel()], uv.reshape(-1, 2)[f.ravel()], lm.reshape(-1, 2)[f.ravel()], col.reshape(-1, 3)[f.ravel()], [gmat('tile')[0]]); o['ready'] = 1; return o
H.tiles = quads

def mesh_np(name, P, f, nrm, uv, lm=None, col=None, mats=(), mi=None, attr=None):
    """f: (n, k) array or list of arrays; per-corner normals, uv0, uv1, linear colour."""
    f = f if isinstance(f, list) else [f]; me = bpy.data.meshes.new(name); lv = np.concatenate([a.ravel() for a in f]); tot = np.concatenate([np.full(len(a), a.shape[1]) for a in f]); me.vertices.add(len(P)); me.vertices.foreach_set('co', np.asarray(P, 'f4').ravel()); me.loops.add(len(lv)); me.loops.foreach_set('vertex_index', lv.astype('i4')); me.polygons.add(len(tot)); me.polygons.foreach_set('loop_start', np.concatenate([[0], np.cumsum(tot)[:-1]]).astype('i4'))
    if mi is not None: me.polygons.foreach_set('material_index', np.asarray(mi, 'i4'))
    for m in mats: me.materials.append(m)
    me.update(calc_edges=True); me.uv_layers.new(name='UVMap').data.foreach_set('uv', np.asarray(uv, 'f4').ravel())
    if lm is not None: me.uv_layers.new(name='lightmap').data.foreach_set('uv', np.asarray(lm, 'f4').ravel())
    if col is not None: a = me.color_attributes.new('Color', 'FLOAT_COLOR', 'CORNER'); a.data.foreach_set('color', np.concatenate([col, np.ones((len(col), 1))], 1).astype('f4').ravel())
    me.polygons.foreach_set('use_smooth', np.ones(len(tot), bool)); me.normals_split_custom_set(np.asarray(nrm, 'f4').reshape(-1, 3)); return K.link(bpy.data.objects.new(name, me))

# ---------------------------------------------------------------- materials
TILED = {'tile': 'tiles', 'tile passage': 'tiles', 'grout': 'mortar', 'mortar': 'mortar', 'platform asphalt': 'floor', 'edge stone': 'coping', 'tactile': 'tactile', 'platform side': 'platform_side', 'tunnel lining': 'tunnel', 'skirting stone': 'skirting', 'passage floor': 'passage_floor', 'track bed': 'ballast', 'sleeper': 'sleeper', 'guard board': 'guard_board', 'bench paint': 'bench_paint', 'rusty iron': 'rusty_iron', 'cast iron': 'cast_iron', 'steel': 'steel', 'can metal': 'steel', 'conduit': 'conduit', 'pipe': 'pipe', 'grey box': 'grey_box', 'enamel white': 'enamel_white', 'frame ceramic': 'frame_ceramic', 'vending body': 'vending_body', 'hose cabinet': 'hose_cabinet', 'hose door': 'hose_cabinet', 'train green': 'train_green', 'train cream': 'train_cream', 'train inside': 'train_inside', 'roof': 'train_roof', 'train seat': 'train_seat'}
PLAIN = {'cable': ('15140f', .55, 0), 'porcelain': ('4a2c1c', .15, 0), 'lampholder': ('b5b0a2', .4, 0), 'dark': ('050505', .9, 0), 'bulkhead dead': ('6d675a', .25, 0), 'clock hand': ('0c0c0c', .35, 0), 'second hand': ('8a1410', .4, 0), 'vending black': ('0c0d0e', .35, 0), 'vend liner': ('b9bab4', .4, 0), 'ticket': ('9f9174', .7, 0), 'paper': ('9d998d', .75, 0), 'kraft': ('6a533c', .7, 0), 'train floor': ('2d2a27', .5, 0), 'rail top': ('b0aeaa', .22, 1.), 'lens 1': ('061a0e', .1, 0), 'loose stone': ('5a5147', .85, 0)}
LIT = {'tube': ((.95, 1., .86), 34.), 'vend tube': ((.86, .95, 1.), 26.), 'bulkhead': ((1., .80, .52), 34.), 'work lamp': ((1., .62, .30), 46.), 'lens 0': ((1., .035, .015), 16.), 'train lamp': ((1., .90, .70), 16.), 'headlamp': ((1., .86, .62), 420.), 'marker': ((1., .05, .02), 12.), 'tail': ((1., .04, .02), 40.)}
PICS = {'poster 0': ('poster0.jpg', .62, 0), 'poster 1': ('poster1.jpg', .62, 0), 'poster 2': ('poster2.jpg', .62, 0), 'enamel': ('sign.png', .18, 0), 'line map': ('map.png', .3, 0), 'newspaper': ('news.png', .75, 0), 'can': ('cans.png', .25, 0), 'dial': ('dial.png', .25, .55), 'exit face': ('exit.png', .25, 2.2), 'vend header': ('header.png', .25, 5.), 'vend panel': ('panel.png', .3, .5), 'blind': ('blind.png', .3, 5.)}
_M = {}
def load(p, data): im = bpy.data.images.load(str(p), check_existing=True); im.colorspace_settings.name = 'Non-Color' if data else 'sRGB'; return im
def gmat(name):
    """film material name -> (engine material, metres per repeat or None for its own UV)"""
    base = name.split('.')[0]; base = {'twin glass': 'thin glass'}.get(base, base)
    if base in _M: return _M[base]
    m = bpy.data.materials.new('M_' + TILED.get(base, base).replace(' ', '_')); m.use_nodes = True; t = m.node_tree; p = t.nodes['Principled BSDF']; lin = Q.lin; sz = None; tx = lambda f, d: (lambda n: (setattr(n, 'image', load(f, d)), n)[1])(t.nodes.new('ShaderNodeTexImage'))
    if base in TILED:
        slug = TILED[base]; hit = next((v for k, v in _M.items() if TILED.get(k) == slug), None)
        if hit: bpy.data.materials.remove(m); _M[base] = hit; return hit
        m.name = 'M_' + slug; c, o, n = [tx(TEX / f'{slug}_{k}.jpg', k != 'color') for k in ('color', 'orm', 'normal')]; s = t.nodes.new('ShaderNodeSeparateColor'); nm = t.nodes.new('ShaderNodeNormalMap'); t.links.new(o.outputs[0], s.inputs[0]); t.links.new(s.outputs[1], p.inputs['Roughness']); t.links.new(s.outputs[2], p.inputs['Metallic']); t.links.new(n.outputs[0], nm.inputs['Color']); t.links.new(nm.outputs[0], p.inputs['Normal']); sz = SIZE.get(slug)
        if slug == 'tiles': a = t.nodes.new('ShaderNodeVertexColor'); a.layer_name = 'Color'; x = t.nodes.new('ShaderNodeMix'); x.data_type = 'RGBA'; x.blend_type = 'MULTIPLY'; q = [i for i in x.inputs if i.enabled]; q[0].default_value = 1.; t.links.new(c.outputs[0], q[1]); t.links.new(a.outputs[0], q[2]); t.links.new([o_ for o_ in x.outputs if o_.enabled][0], p.inputs['Base Color'])
        else: t.links.new(c.outputs[0], p.inputs['Base Color'])
    elif base in PLAIN: c, r, me = PLAIN[base]; p.inputs['Base Color'].default_value = lin(c); p.inputs['Roughness'].default_value = r; p.inputs['Metallic'].default_value = me
    elif base in LIT: c, e = LIT[base]; p.inputs['Base Color'].default_value = (*[v * .8 for v in c], 1); p.inputs['Roughness'].default_value = .3; p.inputs['Emission Color'].default_value = (*c, 1); p.inputs['Emission Strength'].default_value = e; m['film'] = e
    elif base in PICS:
        f, r, e = PICS[base]; i = tx(OUT.parent / 'pic' / (Path(f).stem + '.jpg'), False); t.links.new(i.outputs[0], p.inputs['Base Color']); p.inputs['Roughness'].default_value = r
        if e: t.links.new(i.outputs[0], p.inputs['Emission Color']); p.inputs['Emission Strength'].default_value = e; m['film'] = e
    elif base in ('thin glass', 'train glass'): p.inputs['Base Color'].default_value = (.5, .52, .48, 1) if base[0] == 't' else (.3, .27, .2, 1); p.inputs['Alpha'].default_value = .10 if base == 'thin glass' else .28; p.inputs['Roughness'].default_value = .04; m.surface_render_method = 'BLENDED'
    elif base == 'floor overlay':
        c, o = tx(TEX / 'floor_overlay_color.png', False), tx(TEX / 'floor_overlay_orm.jpg', True); s = t.nodes.new('ShaderNodeSeparateColor'); t.links.new(c.outputs[0], p.inputs['Base Color']); t.links.new(c.outputs[1], p.inputs['Alpha']); t.links.new(o.outputs[0], s.inputs[0]); t.links.new(s.outputs[1], p.inputs['Roughness']); t.links.new(s.outputs[2], p.inputs['Metallic']); m.surface_render_method = 'BLENDED'
    else:                                                                           # scanned prop: keep its own maps, at 1K
        bpy.data.materials.remove(m); m = bpy.data.materials.get(name)
        for n in m.node_tree.nodes:
            if n.type == 'TEX_IMAGE' and n.image and max(n.image.size) > 1024: n.image.scale(1024, 1024); n.image.pack()
    _M[base] = (m, sz); return _M[base]

def facebox(P, fn, sz, slug):
    """box projection in metres, per corner; P (k, 3) corner positions, fn (k, 3) face normals."""
    a = np.abs(fn).argmax(1); x, y, z = P.T; u = np.where(a == 0, y, x); v = np.where(a == 2, y, z)
    if slug in ('guard_board', 'bench_paint'): u, v = np.where(a == 1, x, y), np.where(a == 2, x, z)
    return np.stack([u, v], 1) / sz

# which way open surfaces must look (the film did not care: Cycles shades both sides)
HALL = lambda c: (-1, 0, 0); LOOK = {**{k: HALL for k in ('poster', 'poster frame', 'station name', 'vend glass', 'vend liner', 'arch trim', 'line map', 'exit face', 'vend header', 'vend panel')}, **{k: (lambda c: (0, 1 if c[1] < L / 2 else -1, 0)) for k in ('end mortar', 'portal trim', 'vault trim')}, 'tunnel': lambda c: (-1, 0, -1), 'dial': lambda c: (0, c[1] - 27., 0), 'lens': lambda c: (0, -1, 0),
    **{k: (lambda c: (0, -1, 0)) for k in ('front low', 'front head', 'front dome', 'front post', 'belt', 'windscreen', 'blind', 'headlamp', 'marker')}, 'tail lamp': lambda c: (0, 1, 0), 'end cap': lambda c: (0, c[1] - 7., 0), 'ceiling': lambda c: (0, 0, -1), 'roof': lambda c: (0, 0, 1), 'window': lambda c: (c[0], 0, 0)}
def inside_out(name, P, lv, st, tot, fn):
    """True if the part's faces must be turned round."""
    w = np.linalg.norm(np.cross(P[lv[st + 1]] - P[lv[st]], P[lv[st + 2]] - P[lv[st]]), axis=1)
    if name in LOOK: return float(((fn * w[:, None]).sum(0) @ np.array(LOOK[name](P.mean(0)), float))) < 0
    if name in ('clock glass', 'hood', 'newspaper', 'newspaper track', 'fallen poster', 'scrap', 'platform', 'passage lining'): return False
    o = P.mean(0); f = np.repeat(np.arange(len(tot)), tot); k = np.arange(len(lv)) - st[f]; m = (k > 0) & (k < tot[f] - 1); i = np.nonzero(m)[0]; a, b, c = P[lv[st[f[i]]]] - o, P[lv[i]] - o, P[lv[i + 1]] - o; return float(np.einsum('ij,ij->i', a, np.cross(b, c)).sum()) < 0
TURNED = {}

def merge(objs, name, keep=None):
    """bake transforms and modifiers, swap materials, build UVs, return one object with one slot per material."""
    dg = bpy.context.evaluated_depsgraph_get(); Ps, Fs, Ns, Us, Ms, off = [], [], [], [], [], 0; slots, idx = [], {}
    for o in objs:
        e = o.evaluated_get(dg); me = e.to_mesh(); n, nl, nf = len(me.vertices), len(me.loops), len(me.polygons)
        if not nf: continue
        G = lambda c, a, k, t='f4': (lambda b: (c.foreach_get(a, b), b)[1])(np.empty(k, t)); W = np.array(o.matrix_world); P = G(me.vertices, 'co', n * 3).reshape(-1, 3) @ W[:3, :3].T + W[:3, 3]; it = np.linalg.inv(W[:3, :3]); cn = G(me.corner_normals, 'vector', nl * 3).reshape(-1, 3) @ it; cn /= np.linalg.norm(cn, axis=1)[:, None] + 1e-9; fn = G(me.polygons, 'normal', nf * 3).reshape(-1, 3) @ it; lv = G(me.loops, 'vertex_index', nl, 'i4'); tot = G(me.polygons, 'loop_total', nf, 'i4'); fm = G(me.polygons, 'material_index', nf, 'i4'); lf = np.repeat(np.arange(nf), tot)
        hv = me.uv_layers[0] if me.uv_layers else None; uv0 = G(hv.data, 'uv', nl * 2).reshape(-1, 2) if hv else np.zeros((nl, 2)); U = uv0.copy(); out = np.zeros(nf, int); st = np.concatenate([[0], np.cumsum(tot)[:-1]]); nm0 = o.name.split('.')[0]
        if nf and inside_out(nm0, P, lv, st, tot, fn): r = 2 * st[lf] + tot[lf] - 1 - np.arange(nl); lv, uv0, U, cn, fn = lv[r], uv0[r], U[r], -cn[r], -fn; TURNED[nm0] = TURNED.get(nm0, 0) + 1
        for k, mt in enumerate(me.materials):
            sel = fm == k; parts = [(mt.name, sel)]
            if mt.name.startswith('rail') and 'top' not in mt.name: top = sel & (fn[:, 2] / np.linalg.norm(fn, axis=1) > .3) & (P[lv[st], 2] > RAIL - .012) & (np.abs(P[lv[st], 0]) > .5) | sel & (fn[:, 2] > .3) & (np.abs(P[lv[st], 0]) < .5); parts = [('rail top', top), ('rusty iron', sel & ~top)]
            for nm, q in parts:
                if not q.any(): continue
                m, sz = gmat(nm); out[q] = idx.setdefault(m.name, len(idx))
                if len(slots) < len(idx): slots.append(m)
                if sz: c = q[lf]; U[c] = facebox(P[lv[c]], fn[lf[c]], sz, m.name[2:])
        if np.linalg.det(W[:3, :3]) < 0: raise SystemExit('mirrored input ' + o.name)
        Ps.append(P); Ns.append(cn); Us.append(U); Ms.append(out); Fs.append((lv + off, tot)); off += n; e.to_mesh_clear()
    lv = np.concatenate([a for a, _ in Fs]); tot = np.concatenate([b for _, b in Fs]); me = bpy.data.meshes.new(name); P = np.concatenate(Ps); me.vertices.add(len(P)); me.vertices.foreach_set('co', P.astype('f4').ravel()); me.loops.add(len(lv)); me.loops.foreach_set('vertex_index', lv); me.polygons.add(len(tot)); me.polygons.foreach_set('loop_start', np.concatenate([[0], np.cumsum(tot)[:-1]]).astype('i4')); me.polygons.foreach_set('material_index', np.concatenate(Ms).astype('i4')); [me.materials.append(m) for m in slots]; me.update(calc_edges=True); me.uv_layers.new(name='UVMap').data.foreach_set('uv', np.concatenate(Us).astype('f4').ravel()); me.polygons.foreach_set('use_smooth', np.ones(len(tot), bool)); me.normals_split_custom_set(np.concatenate(Ns).astype('f4')); return bpy.data.objects.new(name, me)

def decimate(o, r): m = o.modifiers.new('d', 'DECIMATE'); m.ratio = r

# ---------------------------------------------------------------- assembly
def grouped():
    """run the film's builders, one collection per thing."""
    G = {}; n = {}
    def wrap(mod, fn, name):
        f = getattr(mod, fn)
        def w(*a, **k):
            nm = name(*a) if callable(name) else name
            if fn in ('sign', 'bench'): n[nm] = n.get(nm, 0) + 1; nm = f'{nm}_{n[nm]}'
            old = K.COL[0]; c = G.get(nm) or K.coll(nm); G[nm] = c; K.COL[0] = c; r = f(*a, **k); K.COL[0] = old; return r
        setattr(mod, fn, w)
    for fn, nm in (('sidewall', 'wall'), ('skirting', 'skirting'), ('platform', 'platform'), ('track', 'track'), ('passage', 'passage')): wrap(H, fn, nm)
    wrap(H, 'endwall', lambda y0, *a: 'endwall_' + ('0' if y0 < 1 else '1'))
    wrap(B, 'poster', lambda i, *a: f'poster_{i + 1}'); wrap(B, 'sign', 'sign'); wrap(B, 'bench', 'bench'); wrap(B, 'fixtures', 'lamp_fixtures'); wrap(B, 'services', 'services'); wrap(B, 'place', lambda k, *a: k.replace('_01', '').lower())
    for fn, nm in (('clock', 'clock'), ('vending', 'vending_machine'), ('exitsign', 'exit_sign'), ('signal', 'signal'), ('litter', 'litter'), ('hose', 'hose_cabinet'), ('passage_fit', 'passage_fit')): wrap(X, fn, nm)
    H.scatter = lambda *a, **k: None; B.near(); return G

def grid(xs, ys, f): X_, Y_ = np.meshgrid(xs, ys, indexing='ij'); return X_, Y_, K.grid_faces(len(xs), len(ys))
def surface(name, P, f, uv, lm, mat, up=(0, 0, 1)):
    """smooth grid with analytic-ish normals"""
    P = np.asarray(P, float); v = P.reshape(-1, 3); e = np.cross(v[f[:, 1]] - v[f[:, 0]], v[f[:, 3]] - v[f[:, 0]]); n = np.zeros_like(v); [np.add.at(n, f[:, k], e) for k in range(4)]; n /= np.linalg.norm(n, axis=1)[:, None] + 1e-12
    if (n @ np.array(up, float)).mean() < 0: f = f[:, ::-1]; n = -n
    c = f.ravel(); o = mesh_np(name, v, f, n[c], uv.reshape(-1, 2)[c], lm.reshape(-1, 2)[c], None, [gmat(mat)[0]]); o['ready'] = 1; return o

def replace(G):
    """film-density surfaces -> game surfaces"""
    kill = lambda c, *names: [bpy.data.objects.remove(o) for o in list(G[c].objects) if o.name.split('.')[0] in names]; x1 = wall_x(0) + .05
    K.COL[0] = G['wall']; kill('wall', 'mortar bed'); Y, A, f = grid(np.linspace(0, L, 225), np.linspace(0, S, 45), 0); x, z, tx, tz, nx, nz = vault(A); P = np.stack([x - nx * .006, Y, z - nz * .006], -1); cy, cz = P[..., 1].ravel()[f].mean(1), P[..., 2].ravel()[f].mean(1); f = f[~opening(cy, cz, .06)]; surface('wall_mortar', P, f, np.stack([Y, A], -1) / SIZE['mortar'], chart('wall', Y / L, A / S), 'mortar', (-.7, 0, -.7))
    K.COL[0] = G['platform']; kill('platform', 'platform', 'tactile pad', 'tactile studs'); x0 = EDGE + .455; X_, Y, f = grid(np.linspace(x0, x1, 9), np.linspace(0, L, 57), 0); fl = chart('floor', Y / L, (X_ - EDGE) / 4.2); surface('platform_floor', np.stack([X_, Y, 0 * X_], -1), f, np.stack([X_, Y], -1) / SIZE['floor'], fl, 'platform asphalt'); xa = EDGE + .883; X_, Y, f = grid(np.linspace(xa, x1, 3), np.linspace(0, L, 57), 0); surface('platform_water', np.stack([X_, Y, 0 * X_ + .003], -1), f, np.stack([Y / L, 1 - (X_ - EDGE) / 4.2], -1), chart('floor', Y / L, (X_ - EDGE) / 4.2), 'floor overlay')
    X_, Y, f = grid(np.array([EDGE + .48, EDGE + .88]), np.linspace(0, L, 57), 0); surface('tactile_strip', np.stack([X_, Y, 0 * X_ + .0045], -1), f, np.stack([(X_ - EDGE - .48) / .40, Y / 1.68], -1), chart('floor', Y / L, (X_ - EDGE) / 4.2), 'tactile')
    K.COL[0] = G['track']; kill('track', 'bed', 'screw', 'bolt'); G1 = GAUGE / 2 + .036
    for nm, ya, yb, ny, fine in (('ballast', -1., L + 1, 751, 1), ('ballast_tunnel_0', -75., -1., 60, 0), ('ballast_tunnel_1', L + 1, L + 75, 60, 0)):
        X_, Y, f = grid(np.linspace(0, EDGE + .42, 30 if fine else 8), np.linspace(ya, yb, ny), 0); d = np.abs((Y + 24 + .31) % .62 - .31); w = np.clip((.175 - d) / .06, 0, 1) * np.clip((1.25 - np.abs(X_ - TRK)) / .08, 0, 1); Z = -1.092 - .078 * w + (.010 * np.sin(Y * 5.3 + X_ * 3) * np.sin(X_ * 7.1 - Y * 1.7) + g.normal(0, .004, X_.shape) if fine else -.03); surface(nm, np.stack([X_, Y, Z], -1), f, np.stack([X_, Y], -1) / 1.6, chart('track', (Y + 1) / (L + 2), X_ / 5.), 'track bed')
    K.COL[0] = G['passage']; kill('passage', 'passage floor'); X_, Y, f = grid(np.linspace(wall_x(0) - .02, 13.2, 14), np.linspace(OPEN_Y - 1.3, OPEN_Y + 1.3, 5), 0); surface('passage_floor', np.stack([X_, Y, 0 * X_ + .0005], -1), f, np.stack([(X_ - 6.5) / 6.7, (Y - OPEN_Y + 1.3) / 2.6], -1), chart('pfloor', (X_ - 6.4) / 6.9, (Y - OPEN_Y + 1.3) / 2.6), 'passage floor')

RATIO = {'poster': .10, 'poster frame': .30, 'station name': .30, 'newspaper': .22, 'newspaper track': .2, 'fallen poster': .25, 'scrap': .25, 'cans': .34, 'tunnel': .45, 'end mortar': .08, 'plastic_broom': .2, 'security_camera_01': .25, 'vault trim': .5}
def assemble():
    from bake_materials import setup
    sc = setup(); G = grouped(); replace(G); bpy.context.view_layer.update(); A = K.coll('A'); R = {}
    for nm, c in G.items():
        obs = [o for o in c.objects if o.type == 'MESH']; hands = [o for o in obs if o.get('hand')]; ready = [o for o in obs if o.get('ready')]; rest = [o for o in obs if o not in hands and o not in ready and o.name.split('.')[0] not in TINY]
        for o in rest:
            r = RATIO.get(o.name.split('.')[0]); r and decimate(o, r)
        bpy.context.view_layer.update()
        if rest: R[nm] = merge(rest, nm); A.objects.link(R[nm])
        for o in ready: c.objects.unlink(o); A.objects.link(o); R[o.name] = o
        for o in hands:
            h = bpy.data.objects.new(f"clock_{o['hand']}_{'a' if o['dir'] > 0 else 'b'}", o.data.copy()); h.matrix_world = o.matrix_world.copy(); h.data.materials.clear(); h.data.materials.append(gmat('second hand' if o['hand'] == 'second' else 'clock hand')[0]); A.objects.link(h); R[h.name] = h
        for o in list(c.objects): bpy.data.objects.remove(o)
    K.COL[0] = K.coll('tmp'); T = B.lamps(1); bpy.context.view_layer.update()
    for i in sorted({o['lamp'] for o in T}):
        o = merge([t for t in T if t['lamp'] == i], f'lamp_{i:02d}'); A.objects.link(o); R[o.name] = o; o['lamp'] = i
        if i in (11, 14): o.data.materials.clear(); o.data.materials.append(gmat('bulkhead dead')[0])
    [bpy.data.objects.remove(t) for t in T]; far = bpy.data.objects.new('far', None); far.instance_type = 'COLLECTION'; far.instance_collection = A; far.scale = (-1, 1, 1); sc.collection.objects.link(far); tri = lambda o: sum(len(p.vertices) - 2 for p in o.data.polygons)
    tot = 0
    for k, o in sorted(R.items()): n = tri(o); tot += n; print(f'PART {k:24s}{n:8d} tris {len(o.data.materials):3d} mats', flush=True)
    print('PART total per half', tot); print('TURNED', TURNED); return sc, R

def reopen(f):
    """continue from a saved, lit map."""
    bpy.ops.wm.open_mainfile(filepath=str(f)); sc = bpy.context.scene; K.COL[0] = K.coll('work'); B.materials(); X.Q_ = Q_
    for base in [*TILED, *PLAIN, *LIT, *PICS, 'thin glass', 'train glass', 'floor overlay']:
        m = bpy.data.materials.get('M_' + TILED.get(base, base).replace(' ', '_'))
        if m: _M[base] = (m, SIZE.get(TILED.get(base, '')))
    return sc, {o.name: o for o in bpy.data.collections['A'].objects}

if __name__ == '__main__':
    import light_export as E
    LIT_F = OUT / 'station_lit.blend'; sc, R = reopen(LIT_F) if 'reuse' in ARGS else assemble()
    if 'light' in ARGS: E.light(sc, R, LM); bpy.ops.wm.save_as_mainfile(filepath=str(LIT_F), compress=True)
    if 'export' in ARGS: E.export(sc, R, gmat)
    print('DONE')
