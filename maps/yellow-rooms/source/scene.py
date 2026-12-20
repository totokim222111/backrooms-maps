"""Twenty-two by sixteen cells of yellow rooms. Run by gamekit/convert.py."""
import math, random, bpy, numpy as np
bpy.ops.wm.read_factory_settings(use_empty=True); sc = bpy.context.scene

# ---------- layout ----------
C = 3.6            # cell size (6 ceiling tiles)
H = 2.65
X0, X1, Y0, Y1 = -4, 18, -5, 11   # cell range
ctr = lambda cx, cy: ((cx + .5) * C, (cy + .5) * C)

PATH_CELLS = [(0,0),(1,0),(2,0),(2,1),(2,2),(3,2),(4,2),(5,2),(6,2),(7,2),(8,2),(8,3),(8,4),(7,4),(7,5),
              (6,5),(5,5),(4,5),(4,4),(5,4),(6,4),(7,4),(7,5)]
ROOM = {(6,5),(7,5),(6,6),(7,6)}      # the chair room
DARK = {(8,3),(8,4),(9,3),(9,4),(8,5),(3,5),(3,4),(2,4),(2,5)} | {(x,2) for x in range(12, 18)}
CHAIR = (6.30 * C, 6.72 * C)

def edges():
    """-> dict (cx,cy,'E'|'N') : type ; E = edge to the right of the cell, N = edge above it"""
    rnd = random.Random(31)
    e = {}
    for cx in range(X0 - 1, X1):
        for cy in range(Y0 - 1, Y1):
            for d in 'EN':
                ox, oy = (cx + 1, cy) if d == 'E' else (cx, cy + 1)
                a = X0 <= cx < X1 and Y0 <= cy < Y1; b = X0 <= ox < X1 and Y0 <= oy < Y1
                r = rnd.random(); r2 = rnd.random()
                if not a and not b: continue
                if a != b: e[cx,cy,d] = 'full'; continue
                e[cx,cy,d] = 'open' if r < .46 else 'full' if r < .70 else 'door' if r < .84 else ('halfA' if r2 < .5 else 'halfB')
    for x in range(4, 17):                         # the long corridor along y=2
        for y in (1, 2): e[x,y,'N'] = 'door' if (x, y) in {(6,1),(10,2),(13,1)} else 'full'
        e[x,2,'E'] = 'open'
    for (x, y) in ROOM:                            # closed room with two ways in
        for d, (ox, oy), k in (('E',(x+1,y),(x,y,'E')),('N',(x,y+1),(x,y,'N')),('W',(x-1,y),(x-1,y,'E')),('S',(x,y-1),(x,y-1,'N'))):
            e[k] = 'open' if (ox, oy) in ROOM else 'full'
    for a, b in zip(PATH_CELLS, PATH_CELLS[1:]):   # one way through is always open
        if abs(a[0]-b[0]) + abs(a[1]-b[1]) != 1: continue
        k = (min(a[0],b[0]), a[1], 'E') if a[1] == b[1] else (a[0], min(a[1],b[1]), 'N')
        if e[k] != 'open': e[k] = 'door'
    e[7,4,'N'] = 'door'; e[5,5,'E'] = 'door'
    e[3,5,'E'] = 'full'; e[3,4,'E'] = 'door'; e[4,3,'N'] = e[5,3,'N'] = 'full'; e[2,4,'E'] = 'open'; e[4,4,'E'] = 'open'; e[0,0,'N'] = 'full'; e[8,2,'N'] = 'door'
    return e

def lamps():
    """-> list of (cx, cy, x, y, on)"""
    rnd = random.Random(7); out = []
    for cx in range(X0, X1):
        for cy in range(Y0, Y1):
            r = rnd.random(); x, y = ctr(cx, cy)
            on = r > .13 and (cx, cy) not in DARK
            if (cx, cy) in ROOM: on = (cx, cy) != (6, 5)
            if (cx, cy) in {(0,0),(1,0),(2,1),(4,2),(5,2),(7,4),(4,6),(4,5),(6,4)}: on = True
            out.append((cx, cy, x + .3, y, on))
    return out

# ---------- materials ----------
def mat(name):
    m = bpy.data.materials.new(name); m.use_nodes = True; n = m.node_tree.nodes; l = m.node_tree.links
    return m, n, l, n['Principled BSDF']
class G:                                            # tiny node helper
    def __init__(s, n, l): s.n, s.l = n, l
    def node(s, t, **k):
        x = s.n.new(t)
        for a, b in k.items(): setattr(x, a, b)
        return x
    def set(s, sock, v):
        if hasattr(v, 'is_output') or isinstance(v, bpy.types.NodeSocket): s.l.new(v, sock)
        else: sock.default_value = v
    def m(s, op, a, b=0., c=0.):
        x = s.node('ShaderNodeMath', operation=op)
        for i, v in enumerate((a, b, c)): s.set(x.inputs[i], v)
        return x.outputs[0]
    def noise(s, vec, scale, detail=3., rough=.55):
        x = s.node('ShaderNodeTexNoise'); s.set(x.inputs['Vector'], vec)
        x.inputs['Scale'].default_value = scale; x.inputs['Detail'].default_value = detail; x.inputs['Roughness'].default_value = rough
        return x.outputs[0]
    def ramp(s, f, a, b):
        x = s.node('ShaderNodeMapRange', interpolation_type='SMOOTHSTEP'); s.set(x.inputs[0], f)
        x.inputs[1].default_value = a; x.inputs[2].default_value = b; return x.outputs[0]
    def mix(s, f, a, b):
        x = s.node('ShaderNodeMix', data_type='RGBA'); s.set(x.inputs[0], f); s.set(x.inputs[6], a); s.set(x.inputs[7], b); return x.outputs[2]
    def vec(s, x, y, z):
        c = s.node('ShaderNodeCombineXYZ'); [s.set(c.inputs[i], v) for i, v in enumerate((x, y, z))]; return c.outputs[0]
    def bump(s, h, st, d=.01):
        x = s.node('ShaderNodeBump'); x.inputs['Strength'].default_value = st; x.inputs['Distance'].default_value = d; s.set(x.inputs['Height'], h); return x.outputs[0]
    def pos(s):
        g = s.node('ShaderNodeNewGeometry'); x = s.node('ShaderNodeSeparateXYZ'); s.l.new(g.outputs['Position'], x.inputs[0]); return g.outputs['Position'], *x.outputs
rgb = lambda h: tuple(((int(h[i:i+2], 16) / 255) ** 2.2) for i in (0, 2, 4)) + (1,)

def wallpaper():
    m, n, l, p = mat('wall'); g = G(n, l); P, x, y, z = g.pos()
    u = g.m('ADD', x, y)
    stripe = g.ramp(g.m('SINE', g.m('MULTIPLY', u, 2 * math.pi / .19)), .55, .8)
    chev = g.m('PINGPONG', u, .0475)                                    # faint arrows between the stripes
    a = g.ramp(g.m('SINE', g.m('MULTIPLY', g.m('ADD', z, g.m('MULTIPLY', chev, 1.3)), 2 * math.pi / .12)), .72, .92)
    col = g.mix(g.m('MULTIPLY', stripe, .55), rgb('C6B26A'), rgb('A8934A'))
    col = g.mix(g.m('MULTIPLY', g.m('MULTIPLY', a, g.m('SUBTRACT', 1, stripe)), .38), col, rgb('9B8540'))
    big = g.noise(P, .55, 4); run = g.noise(g.vec(g.m('MULTIPLY', u, 3.2), 0., g.m('MULTIPLY', z, .35)), 1.5, 5)
    damp = g.m('MULTIPLY', g.ramp(big, .52, .72), g.ramp(run, .42, .68))
    low = g.m('MULTIPLY', g.ramp(z, .55, .05), g.ramp(g.noise(P, 1.7, 5), .40, .66))
    col = g.mix(g.m('MULTIPLY', damp, .55), col, rgb('7D6730')); col = g.mix(g.m('MULTIPLY', low, .5), col, rgb('6A5A33'))
    seam = g.ramp(g.m('PINGPONG', u, .2375), .0035, .0)
    col = g.mix(g.m('MULTIPLY', seam, .45), col, rgb('5E4E24'))
    l.new(col, p.inputs['Base Color']); p.inputs['Roughness'].default_value = .72
    l.new(g.bump(g.m('ADD', g.noise(P, 60, 2), g.m('MULTIPLY', g.noise(P, 2.5, 2), 2.5)), .25, .006), p.inputs['Normal']); return m
def carpet():
    m, n, l, p = mat('carpet'); g = G(n, l); P, x, y, z = g.pos()
    f = g.noise(P, 210, 2, .7); mid = g.noise(P, 9, 4); big = g.noise(P, .42, 4)
    col = g.mix(g.ramp(f, .3, .7), rgb('6B5A34'), rgb('A08D58')); col = g.mix(g.m('MULTIPLY', g.ramp(mid, .45, .75), .35), col, rgb('5F4F2D'))
    wet = g.ramp(big, .55, .64); col = g.mix(g.m('MULTIPLY', wet, .62), col, rgb('352A15'))
    l.new(col, p.inputs['Base Color']); l.new(g.m('SUBTRACT', .95, g.m('MULTIPLY', wet, .42)), p.inputs['Roughness'])
    l.new(g.bump(g.m('ADD', f, g.m('MULTIPLY', mid, .8)), .7, .012), p.inputs['Normal']); return m
def ceiling():
    m, n, l, p = mat('ceil'); g = G(n, l); P, x, y, z = g.pos()
    ex = g.m('PINGPONG', x, .3); ey = g.m('PINGPONG', y, .3); bar = g.ramp(g.m('MINIMUM', ex, ey), .0135, .0105)
    pits = g.ramp(g.noise(P, 75, 2, .6), .60, .70)
    tile = g.node('ShaderNodeTexWhiteNoise'); l.new(g.vec(g.m('FLOOR', g.m('DIVIDE', x, .6)), g.m('FLOOR', g.m('DIVIDE', y, .6)), 0.), tile.inputs[0])
    col = g.mix(tile.outputs[0], rgb('D2C8A6'), rgb('DED5B6')); col = g.mix(g.m('MULTIPLY', pits, .45), col, rgb('7C7256'))
    st = g.noise(P, .9, 5); ring = g.m('MULTIPLY', g.ramp(st, .60, .64), g.m('SUBTRACT', 1.35, g.ramp(st, .64, .72)))
    col = g.mix(g.m('MULTIPLY', ring, .5), col, rgb('93784A')); col = g.mix(bar, col, rgb('C9C3AC'))
    l.new(col, p.inputs['Base Color']); p.inputs['Roughness'].default_value = .85
    l.new(g.bump(g.m('SUBTRACT', g.m('MULTIPLY', bar, 4.), pits), .5, .004), p.inputs['Normal']); return m
def flat(name, h, r=.5, metal=0.):
    m, n, l, p = mat(name); p.inputs['Base Color'].default_value = rgb(h); p.inputs['Roughness'].default_value = r; p.inputs['Metallic'].default_value = metal; return m
def glow(name, st):
    m = bpy.data.materials.new(name); m.use_nodes = True; n = m.node_tree.nodes; l = m.node_tree.links; n.clear(); g = G(n, l)
    e = n.new('ShaderNodeEmission'); o = n.new('ShaderNodeOutputMaterial'); l.new(e.outputs[0], o.inputs[0])
    _, x, y, z = g.pos(); c = g.node('ShaderNodeTexCoord'); s = g.node('ShaderNodeSeparateXYZ'); l.new(c.outputs['Generated'], s.inputs[0])
    tubes = g.ramp(g.m('SINE', g.m('MULTIPLY', s.outputs[0], 6 * math.pi)), -1., 1.)   # three tubes behind the diffuser
    l.new(g.m('MULTIPLY', g.m('ADD', .62, g.m('MULTIPLY', tubes, .5)), st), e.inputs[1]); e.inputs[0].default_value = (1., .93, .70, 1); return m, e
WALL, CARP, CEIL = wallpaper(), carpet(), ceiling()
BASE = flat('base', '8B7A4C', .5); PLATE = flat('plate', 'D8CFAE', .4); HOLE = flat('hole', '1A1710', .6)
METAL = flat('metal', '4C4A44', .35, .9); SEAT = flat('seat', '5A2F22', .45); OFFP = flat('offpanel', '6F6A57', .4)
ON, ON_E = glow('on', 7.0)

# ---------- geometry ----------
def boxes(name, bs, m, bevel=0):
    v, f = [], []
    for x0, y0, z0, x1, y1, z1 in bs:
        i = len(v); v += [(x0,y0,z0),(x1,y0,z0),(x1,y1,z0),(x0,y1,z0),(x0,y0,z1),(x1,y0,z1),(x1,y1,z1),(x0,y1,z1)]
        f += [tuple(i + k for k in q) for q in ((0,3,2,1),(4,5,6,7),(0,1,5,4),(1,2,6,5),(2,3,7,6),(3,0,4,7))]
    me = bpy.data.meshes.new(name); me.from_pydata(v, [], f); me.materials.append(m); o = bpy.data.objects.new(name, me); sc.collection.objects.link(o)
    if bevel: b = o.modifiers.new('b', 'BEVEL'); b.width = bevel; b.segments = 2
    return o
T = .09; DW = .62; DH = 2.12        # half wall thickness, half door width, door height
walls, skirts, plates, holes = [], [], [], []; rnd = random.Random(3)
RUN = {}                          # full-height pieces on one wall line are merged, so faces never overlap
def piece(cx, cy, d, a, b, z0=0., z1=H):
    if z0 == 0:
        line, o = (cx, cy) if d == 'E' else (cy, cx); RUN.setdefault((d, line), []).append((o * C + a, o * C + b))
    else: solid(cx, cy, d, a, b, z0, z1)
def solid(cx, cy, d, a, b, z0=0., z1=H):
    if d == 'E': X = (cx + 1) * C; y = cy * C; bx = (X - T, y + a, X + T, y + b)
    else: Y = (cy + 1) * C; x = cx * C; bx = (x + a, Y - T, x + b, Y + T)
    walls.append((bx[0], bx[1], z0, bx[2], bx[3], z1))
    if z0 == 0: skirts.append((bx[0] - .012, bx[1] - .012, 0, bx[2] + .012, bx[3] + .012, .095))
    for k in ([a + 1.1 + 5.3 * i + rnd.uniform(-.5, .5) for i in range(int((b - a) / 5.3) + 1)] if z0 == 0 else []):
        if k > b - .3 or rnd.random() < .35: continue
        for sg in (-1, 1):
            for (w, h0, h1, out, L) in ((.036, .30, .415, .006, plates), (.011, .325, .345, .0075, holes), (.011, .37, .39, .0075, holes)):
                q = T + out
                if d == 'E': L.append((X + min(0, sg * q), cy * C + k - w, h0, X + max(0, sg * q), cy * C + k + w, h1))
                else: L.append((cx * C + k - w, Y + min(0, sg * q), h0, cx * C + k + w, Y + max(0, sg * q), h1))
for (cx, cy, d), ty in edges().items():
    if ty == 'full': piece(cx, cy, d, -T + .004, C + T - .004)
    elif ty == 'door': piece(cx, cy, d, -T + .004, C/2 - DW); piece(cx, cy, d, C/2 + DW, C + T - .004); piece(cx, cy, d, C/2 - DW, C/2 + DW, DH, H)
    elif ty == 'halfA': piece(cx, cy, d, -T + .004, C * .45)
    elif ty == 'halfB': piece(cx, cy, d, C * .55, C + T - .004)
for (d, line), iv in RUN.items():
    iv.sort(); m = [list(iv[0])]
    for a, b in iv[1:]:
        if a <= m[-1][1] + .001: m[-1][1] = max(m[-1][1], b)
        else: m.append([a, b])
    for a, b in m: solid(*((line, 0) if d == 'E' else (0, line)), d, a, b)
boxes('walls', walls, WALL); boxes('skirts', skirts, BASE); boxes('plates', plates, PLATE); boxes('holes', holes, HOLE)
ext = (X0 * C - 1, Y0 * C - 1, X1 * C + 1, Y1 * C + 1)
boxes('floor', [(ext[0], ext[1], -.1, ext[2], ext[3], 0)], CARP)
boxes('ceil', [(ext[0], ext[1], H, ext[2], ext[3], H + .1)], CEIL)
def area(name, e):
    L = bpy.data.lights.new(name, 'AREA'); L.shape = 'RECTANGLE'; L.size = .54; L.size_y = 1.14; L.energy = e; L.color = (1., .90, .62); return L
LON = area('on', 26); r2 = random.Random(9)
for cx, cy, x, y, on in lamps():
    on = on or (cx, cy) == (11, 2)
    o = boxes('panel', [(x - .28, y - .58, H - .006, x + .28, y + .58, H - .001)], ON if on else OFFP); o.visible_diffuse = o.visible_glossy = not on
    boxes('frame', [(x-.3,y-.6,H-.016,x-.28,y+.6,H),(x+.28,y-.6,H-.016,x+.3,y+.6,H),(x-.3,y-.6,H-.016,x+.3,y-.58,H),(x-.3,y+.58,H-.016,x+.3,y+.6,H)], PLATE)
    if on:
        a = bpy.data.objects.new('lamp', LON if (cx, cy) == (11, 2) or r2.random() < .8 else bpy.data.lights.get('dim') or area('dim', 15))
        a.location = (x, y, H - .02); a.visible_camera = False; sc.collection.objects.link(a)
# chair (seat looks along +X before rotation)
ch = bpy.data.objects.new('chair', None); sc.collection.objects.link(ch); ch.location = (*CHAIR, 0)
leg = [(sx*.19-.011, sy*.2-.011, 0, sx*.19+.011, sy*.2+.011, .45 if sx > 0 else .86) for sx in (-1, 1) for sy in (-1, 1)]
bars = [(-.19, sy*.2-.008, .2, .19, sy*.2+.008, .216) for sy in (-1, 1)] + [(-.2, -.2, .42, .2, -.184, .436), (-.2, .184, .42, .2, .2, .436)]
for o in (boxes('legs', leg + bars, METAL, .004), boxes('seat', [(-.21, -.215, .437, .215, .215, .475)], SEAT, .014), boxes('back', [(-.205, -.205, .60, -.175, .205, .86)], SEAT, .012)): o.parent = ch
