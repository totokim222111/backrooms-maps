"""Cycles materials: scans layered in real metres, plus the maps that say where water and dirt come from."""
import bpy
from pathlib import Path
from st.dim import *
R = Path(__file__).resolve().parents[1]; TEX = R / 'assets/tex'; MAP = R / 'maps'
SZ = dict(asphalt_02=3, brushed_concrete=2.5, concrete_floor_worn_001=3, concrete_wall_006=2, damaged_plaster=1.85, granite_tile_04=2, gravel_stones=2, green_metal_rust=1, peeling_painted_wall=1.8, rust_coarse_01=2.2, rusty_metal_02=1, rusty_metal_04=2, tarred_gravel=2.2)
def lin(h):
    if not isinstance(h, str): return (*h, 1.) if len(h) == 3 else tuple(h)
    v = [int(h[i:i + 2], 16) / 255 for i in (0, 2, 4)]; return tuple(c / 12.92 if c <= .04045 else ((c + .055) / 1.055) ** 2.4 for c in v) + (1.,)
class M:
    def __init__(s, name, color='808080', rough=.5, metal=0., spec=.5):
        s.m = bpy.data.materials.new(name); s.m.use_nodes = True; s.t = s.m.node_tree; s.t.nodes.clear(); s.c = {}
        s.o = s.n('OutputMaterial'); s.p = s.n('BsdfPrincipled'); s.t.links.new(s.p.outputs[0], s.o.inputs[0]); s.bs(**{'Base Color': lin(color) if isinstance(color, (str, tuple)) else color, 'Roughness': rough, 'Metallic': metal, 'Specular IOR Level': spec})
    def n(s, k): return s.t.nodes.new('ShaderNode' + k)
    def put(s, sock, v):
        if isinstance(v, bpy.types.NodeSocket): s.t.links.new(v, sock)
        elif v is not None: sock.default_value = lin(v) if sock.type == 'RGBA' and not isinstance(v, float) else ((v, v, v, 1.) if sock.type == 'RGBA' else v)
    def bs(s, **k):
        for a, v in k.items(): s.put(s.p.inputs[a.replace('_', ' ')], v)
        return s
    def pos(s):
        if 'pos' not in s.c: s.c['pos'] = s.n('TexCoord').outputs['Object']
        return s.c['pos']
    def attr(s, name, out='Fac', typ='GEOMETRY'):
        k = ('a', name, typ)
        if k not in s.c: s.c[k] = s.n('Attribute'); s.c[k].attribute_name = name; s.c[k].attribute_type = typ
        return s.c[k].outputs[out]
    def op(s, o, a, b=None, c=None, clamp=False):
        n = s.n('Math'); n.operation = o; n.use_clamp = clamp
        for i, v in enumerate((a, b, c)):
            if v is not None: s.put(n.inputs[i], v)
        return n.outputs[0]
    def mul(s, a, b): return s.op('MULTIPLY', a, b)
    def add(s, a, b): return s.op('ADD', a, b)
    def ma(s, a, k, b, clamp=False): return s.op('MULTIPLY_ADD', a, k, b, clamp)
    def rng(s, v, a, b, lo=0., hi=1., smooth=False):
        n = s.n('MapRange'); n.interpolation_type = 'SMOOTHSTEP' if smooth else 'LINEAR'
        for i, x in enumerate((v, a, b, lo, hi)): s.put(n.inputs[i], x)
        return n.outputs[0]
    def vec(s, o, a, b=None):
        n = s.n('VectorMath'); n.operation = o; s.put(n.inputs[0], a)
        if b is not None:
            if o == 'SCALE': s.put(n.inputs['Scale'], b)
            else: s.put(n.inputs[1], b)
        return n.outputs['Value' if o in ('LENGTH', 'DOT_PRODUCT', 'DISTANCE') else 'Vector']
    def sep(s, v): return s.n_link('SeparateXYZ', v)
    def n_link(s, k, v): n = s.n(k); s.put(n.inputs[0], v); return n.outputs
    def mix(s, f, a, b, mode='MIX'):
        n = s.n('Mix'); n.data_type = 'RGBA'; n.blend_type = mode; n.clamp_factor = True; q = [i for i in n.inputs if i.enabled]
        for k, v in zip(q, (f, a, b)): s.put(k, v)
        return [o for o in n.outputs if o.enabled][0]
    def fmix(s, f, a, b): n = s.n('Mix'); n.data_type = 'FLOAT'; [s.put(k, v) for k, v in zip([i for i in n.inputs if i.enabled], (f, a, b))]; return [o for o in n.outputs if o.enabled][0]
    def vmix(s, f, a, b): n = s.n('Mix'); n.data_type = 'VECTOR'; [s.put(k, v) for k, v in zip([i for i in n.inputs if i.enabled], (f, a, b))]; return [o for o in n.outputs if o.enabled][0]
    def noise(s, scale, detail=4., rough=.6, v=None, dist=0., col=False):
        n = s.n('TexNoise'); v = s.pos() if v is None else v
        if isinstance(scale, tuple): v = s.vec('MULTIPLY', v, scale); scale = 1.
        s.put(n.inputs['Vector'], v); s.put(n.inputs['Scale'], float(scale)); s.put(n.inputs['Detail'], float(detail)); s.put(n.inputs['Roughness'], rough); s.put(n.inputs['Distortion'], float(dist)); return n.outputs['Color' if col else 0]
    def img(s, path, v, data=True, box=False, cubic=False, ext='REPEAT'):
        im = bpy.data.images.load(str(path), check_existing=True); n = s.n('TexImage'); n.image = im; n.extension = ext
        if data: im.colorspace_settings.name = 'Non-Color'
        if box: n.projection = 'BOX'; n.projection_blend = .2
        if cubic: n.interpolation = 'Cubic'
        s.put(n.inputs[0], v); return n.outputs
    def scan(s, key, slot='Diffuse', k=1., box=True, v=None, off=(0, 0, 0)):
        v = s.vec('ADD', s.vec('SCALE', s.pos() if v is None else v, k / SZ[key]), off); p = next((TEX / key).glob(slot + '.*')); return s.img(p, v, slot != 'Diffuse', box)[0]
    def bump(s, h, dist, strength=1., nrm=None): n = s.n('Bump'); s.put(n.inputs['Height'], h); s.put(n.inputs['Distance'], dist); s.put(n.inputs['Strength'], strength); s.put(n.inputs['Normal'], nrm); return n.outputs[0]
    def n_uv(s, name): n = s.n('UVMap'); n.uv_map = name; return n.outputs[0]
    def ao(s, d=.15, inside=False): n = s.n('AmbientOcclusion'); n.samples = 4; n.inside = inside; s.put(n.inputs['Distance'], d); return n.outputs['AO']
    def hsv(s, c, h=.5, sat=1., v=1.): n = s.n('HueSaturation'); s.put(n.inputs['Color'], c); s.put(n.inputs['Hue'], h); s.put(n.inputs['Saturation'], sat); s.put(n.inputs['Value'], v); return n.outputs[0]
def wallmaps(m):
    uv = m.n('UVMap'); uv.uv_map = 'wall'; a = m.img(MAP / 'wall_a.png', uv.outputs[0], ext='EXTEND'); c = m.n_link('SeparateColor', a[0]); w = m.img(MAP / 'wall_s.png', uv.outputs[0], ext='EXTEND')[0]
    return c[0], c[1], c[2], w                                                       # rust, lime, wet, soot
def tile(name='tile', base=('d9d6cb', 'e6e4dc'), wall=True):
    m = M(name, rough=.12); r = m.attr('rnd', 'Vector'); rx, ry, rz = m.sep(r); t = m.attr('tuv', 'Vector'); u, v, kind = m.sep(t)
    c = m.mix(rx, base[0], base[1]); patch = m.rng(m.noise(.8, 2.), .56, .62); c = m.mix(m.mul(m.rng(ry, .55, .62), m.mul(patch, .7)), c, 'cdc3a6'); c = m.mix(m.rng(rz, .985, .99), c, 'b3b0a4')
    e = m.op('MAXIMUM', m.op('ABSOLUTE', u), m.op('ABSOLUTE', v)); n1 = m.noise(34., 5.); n2 = m.noise(210., 3.)
    if wall:
        rust, lime, wet, soot = wallmaps(m); uv = m.sep(m.n_uv('wall')); cb = m.n('CombineXYZ'); m.put(cb.inputs[0], m.mul(uv[0], L * 26.)); m.put(cb.inputs[1], m.mul(uv[1], S * .9)); run = m.noise(1., 6., .62, v=cb.outputs[0])
        big = m.noise(.55, 4.); soot = m.op('ADD', m.mul(soot, 1.25), m.mul(m.rng(run, .46, .78), m.rng(big, .38, .62, .05, .34)), clamp=True)
    else: rust = lime = wet = 0.; soot = m.rng(m.noise(1.1, 5.), .3, .8, .05, .5)
    grain = m.add(m.mul(n1, .7), m.mul(n2, .3)); d = m.mul(soot, m.rng(grain, .28, .72, .35, 1.5)); low = m.rng(v, .2, -1.); lip = m.mul(m.op('ADD', m.rng(e, .78, 1.), m.mul(low, .35), clamp=True), m.rng(soot, .05, .5, .30, .95)); d = m.op('ADD', d, m.mul(lip, m.rng(n1, .3, .7, .4, 1.3)), clamp=True)
    c = m.mix(m.mul(d, .93), c, m.mix(n1, '1d1915', '3a3026')); ru = m.op('MULTIPLY', rust, m.rng(grain, .25, .7, .3, 1.5), clamp=True); c = m.mix(m.mul(ru, .9), c, m.mix(n1, '4a2410', '8a4c1e')); li = m.op('MULTIPLY', lime, m.rng(grain, .35, .65, .1, 1.5), clamp=True); c = m.mix(m.mul(li, .75), c, 'cfcbbf')
    crack = m.n('TexVoronoi'); crack.feature = 'DISTANCE_TO_EDGE'; m.put(crack.inputs['Vector'], m.vec('ADD', m.pos(), m.vec('SCALE', m.noise(9., 3., col=True), .05))); m.put(crack.inputs['Scale'], 8.5); cr = m.mul(m.rng(crack.outputs[0], .0, .0075, 1., 0.), m.rng(rz, .955, .96)); c = m.mix(m.mul(cr, .85), c, '241d17')
    craze = m.n('TexVoronoi'); craze.feature = 'DISTANCE_TO_EDGE'; m.put(craze.inputs['Vector'], m.vec('ADD', m.pos(), m.vec('SCALE', m.noise(40., 2., col=True), .012))); m.put(craze.inputs['Scale'], 95.); cz = m.mul(m.rng(craze.outputs[0], .0, .05, 1., 0.), m.rng(ry, .45, .8, 0., .33)); c = m.mix(cz, c, '6f6453')
    ro = m.op('ADD', m.ma(d, .5, .085), m.ma(ru, .4, m.mul(li, .5)), clamp=True); ro = m.op('ADD', ro, m.rng(n2, .3, .7, -.02, .05)); ro = m.fmix(m.mul(wet, .8) if wall else 0., ro, .04)
    wav = m.add(m.mul(m.noise(17., 2.), 1.), m.mul(m.noise(75., 2.), .16)); nr = m.bump(wav, .0011, .55); nr = m.bump(m.mul(cr, -1.), .0008, .8, nr); nr = m.bump(m.mul(d, n2), .0005, .5, nr)
    return m.bs(Base_Color=c, Roughness=ro, Normal=nr, Specular_IOR_Level=.62).m
def grout():
    m = M('grout', rough=.85); rust, lime, wet, soot = wallmaps(m); n = m.noise(60., 5.); pl = m.scan('brushed_concrete', k=2.6); hole = m.attr('hole'); c = m.mix(m.noise(12., 4.), '5b554b', '8b8577'); c = m.mix(m.op('ADD', m.mul(soot, .9), .25, clamp=True), c, '1e1a17')
    sc = m.mix(m.ma(soot, .6, .15), m.hsv(pl, sat=.55, v=.62), '241f1b'); c = m.mix(hole, c, sc); c = m.mix(m.mul(rust, .8), c, '6d3716'); c = m.mix(m.mul(lime, .5), c, 'c9c4b6'); h = m.scan('brushed_concrete', 'Displacement', 2.6)
    return m.bs(Base_Color=c, Roughness=m.fmix(wet, .86, .3), Normal=m.bump(m.fmix(hole, n, m.mul(h, 8.)), .0016)).m
def floor():
    m = M('platform asphalt'); x, y, z = m.sep(m.pos()); cv = m.n('CombineXYZ'); m.put(cv.inputs[0], m.mul(y, 1 / L)); m.put(cv.inputs[1], m.op('SUBTRACT', 1., m.mul(m.add(x, -EDGE), 1 / 4.2))); mp = cv.outputs[0]
    H = m.ma(m.img(MAP / 'floor_h.png', mp, cubic=True, ext='EXTEND')[0], .040, -.020); t = m.n_link('SeparateColor', m.img(MAP / 'floor_t.png', mp, ext='EXTEND')[0]); tone, crack, stain = m.mul(t[0], 2.), t[1], t[2]
    k = dict(box=False); A = m.scan('tarred_gravel', **k); Ar = m.scan('tarred_gravel', 'Rough', **k); Ad = m.scan('tarred_gravel', 'Displacement', **k); B = m.scan('asphalt_02', k=1.1, off=(.31, .17, 0), **k); Bd = m.scan('asphalt_02', 'Displacement', 1.1, off=(.31, .17, 0), **k)
    blend = m.rng(m.add(m.noise(.7, 5.), m.mul(stain, .25)), .5, .72); c = m.mix(m.mul(blend, .55), A, m.hsv(B, sat=.7, v=.8)); disp = m.fmix(m.mul(blend, .55), Ad, Bd)
    c = m.mix(1., c, m.n_link('CombineColor', 0.)[0] if 0 else 'ffffff', 'MULTIPLY'); tn = m.n('CombineColor'); [m.put(tn.inputs[i], m.mul(tone, m.ma(stain, .5, .72))) for i in range(3)]; c = m.mix(1., c, tn.outputs[0], 'MULTIPLY'); dust = m.rng(x, 6.1, 6.6); c = m.mix(m.mul(dust, .5), c, '3b342b')
    h = m.add(H, m.ma(disp, .0075, -.00375)); depth = m.op('SUBTRACT', -.0032, h); pud = m.rng(depth, -.0002, .0009, smooth=True); damp = m.rng(m.add(depth, m.ma(m.noise(6., 5.), .006, -.003)), -.0085, .0006, smooth=True)
    c = m.mix(m.mul(damp, .62), c, m.mix(1., c, '5a544c', 'MULTIPLY')); deep = m.rng(depth, .001, .012); c = m.mix(m.mul(deep, .5), c, '15120f')
    from st.story import DRIPS
    tm = m.n('Value'); tm.label = 'TIME'; tm.outputs[0].default_value = 1.3; wave = None
    for dy, dx, P, ph in DRIPS:                                        # a drop lands, one packet of rings runs outward and dies
        age = m.mul(m.op('FRACT', m.mul(m.add(tm.outputs[0], ph), 1 / P)), P); cb = m.n('CombineXYZ'); m.put(cb.inputs[0], x); m.put(cb.inputs[1], y); r = m.vec('DISTANCE', cb.outputs[0], (dx, dy, 0.)); q = m.op('SUBTRACT', r, m.mul(age, .27)); env = m.op('EXPONENT', m.mul(m.mul(q, q), -900.)); fade = m.op('EXPONENT', m.mul(age, -1.9)); w1 = m.mul(m.mul(m.op('SINE', m.mul(q, 240.)), env), fade); wave = w1 if wave is None else m.add(wave, w1)
    nb = m.bump(h, 1.); nw = m.bump(m.add(m.noise(2.2, 2.), m.mul(wave, .42)), .0012, .5)
    m.bs(Base_Color=c, Roughness=m.fmix(damp, m.ma(Ar, .5, .42), m.ma(Ar, .35, .20)), Normal=nb, Coat_Weight=m.op('MAXIMUM', m.mul(damp, .35), pud), Coat_Roughness=m.fmix(pud, .22, .012), Coat_IOR=1.333, Coat_Normal=m.vmix(pud, nb, nw), Specular_IOR_Level=.4); return m.m
def coping(paint=True):
    m = M('edge stone'); x, y, z = m.sep(m.pos()); g = m.scan('brushed_concrete', k=1.6); r = m.attr('rnd'); c = m.hsv(g, sat=.5, v=m.rng(r, 0., 1., .75, 1.15)); n = m.noise(22., 6.); n2 = m.noise(2.2, 4.); sp = m.noise(340., 2.); c = m.mix(m.rng(sp, .58, .66, 0., .5), c, '2c2a27')
    line = m.mul(m.rng(x, EDGE + .04, EDGE + .05), m.rng(x, EDGE + .15, EDGE + .16, 1., 0.)); pe = m.n_link('SeparateColor', m.scan('rusty_metal_04', k=1.9, box=False)); wear = m.rng(m.add(m.op('SUBTRACT', pe[2], pe[0]), m.mul(m.op('SUBTRACT', n2, .5), .5)), -.06, .06); pt = m.mul(line, wear); c = m.mix(m.mul(pt, .92), c, 'c9c3ae'); dirt = m.rng(m.add(m.mul(n, .5), m.mul(n2, .5)), .42, .66, .18, .75); c = m.mix(dirt, c, '2a2520'); dm = m.rng(m.noise(.9, 4.), .48, .62)
    return m.bs(Base_Color=c, Roughness=m.fmix(dm, .6, .26), Coat_Weight=m.mul(dm, .4), Coat_Roughness=.16, Normal=m.bump(m.add(m.mul(m.scan('brushed_concrete', 'Displacement', 1.6), 1.), m.mul(sp, .25)), .0022)).m
def tactile():
    m = M('tactile'); n = m.noise(30., 6.); n2 = m.noise(1.6, 4.); r = m.attr('rnd'); c = m.mix(r, '8f7838', '9c8444'); z = m.sep(m.pos())[2]; top = m.rng(z, .0035, .0056); c = m.mix(m.mul(top, m.rng(n, .35, .7, .2, .8)), c, '6f675a'); c = m.mix(m.op('ADD', m.rng(m.add(n, n2), .8, 1.25, .2, .85), m.mul(m.rng(z, .003, .0, 0., 1.), .3), clamp=True), c, '241f19')
    return m.bs(Base_Color=c, Roughness=m.rng(n, .3, .7, .32, .6), Normal=m.bump(n, .0008)).m
def concrete(name='concrete', key='concrete_wall_006', k=1., v=.8, sat=.8, dark=.35, rough=.8):
    m = M(name); c = m.hsv(m.scan(key, k=k), sat=sat, v=v); n = m.noise(.9, 6.); c = m.mix(m.rng(n, .35, .7, 0., dark), c, '14110e'); return m.bs(Base_Color=c, Roughness=m.ma(m.scan(key, 'Rough', k), .4, rough - .3), Normal=m.bump(m.scan(key, 'Displacement', k), .012)).m
def asphalt(name='passage floor'):
    """trodden mastic asphalt: paler walked line, dark edges, damp patches that shine."""
    m = M(name); x, y, z = m.sep(m.pos()); h = m.scan('asphalt_02', 'Displacement', 1.); c = m.hsv(m.scan('asphalt_02', k=1.), sat=.7, v=.95); ac = m.op('ABSOLUTE', m.op('SUBTRACT', y, 9.)); n = m.noise(1.1, 6., .6); n2 = m.noise(7., 4.); edge = m.rng(m.add(ac, m.mul(n2, .25)), .75, 1.25)
    c = m.mix(m.mul(edge, .8), c, '17130f'); c = m.mix(m.rng(n, .35, .65, .45, 0.), c, '1d1a17'); c = m.mix(m.mul(m.rng(m.noise(26., 3.), .66, .70), .35), c, '9a958a'); wet = m.rng(m.add(n, m.mul(h, .16)), .62, .56); c = m.mix(m.mul(wet, .55), c, '0d0c0b')
    return m.bs(Base_Color=c, Roughness=m.fmix(wet, m.rng(n2, .3, .7, .52, .74), .07), Normal=m.bump(h, .006, m.fmix(wet, 1., .15)), Specular_IOR_Level=.5).m
def ballast():
    m = M('ballast stones', rough=.82); r = m.attr('rnd', typ='INSTANCER') if 0 else m.n('ObjectInfo').outputs['Random']; g = m.hsv(m.scan('gravel_stones', k=2.2), sat=.7, v=1.6); c = m.mix(.5, g, m.mix(r, 'b3a390', '5e5348')); z = m.sep(m.n('NewGeometry').outputs['Position'])[0]; ax = m.op('ABSOLUTE', m.op('SUBTRACT', m.op('ABSOLUTE', z), TRK)); rustb = m.rng(ax, .95, .55, 0., .55); c = m.mix(rustb, c, '3d2413'); c = m.mix(m.rng(m.noise(40., 3.), .4, .7, .1, .6), c, '17130f')
    return m.bs(Base_Color=c, Roughness=.75, Normal=m.bump(m.noise(160., 4.), .002)).m
def bed():
    m = M('track bed', rough=.8); c = m.mix(.5, m.scan('gravel_stones', k=1.5), '1a1512'); return m.bs(Base_Color=c, Normal=m.bump(m.scan('gravel_stones', 'Displacement', 1.5), .03)).m
def wood(name='sleeper', a='3a2f25', b='6a5844'):
    m = M(name, rough=.8); n = m.noise((2., 60., 60.), 6., .65, dist=.3); n2 = m.noise(3., 4.); c = m.mix(n, a, b); c = m.mix(m.rng(n2, .4, .7, 0., .5), c, '1c1611'); return m.bs(Base_Color=c, Roughness=.72, Normal=m.bump(n, .004)).m
def rail():
    m = M('rail', metal=1.); x, y, z = m.sep(m.pos()); top = m.rng(z, RAIL - .006, RAIL - .002); n = m.noise((400., 1.2, 400.), 4.); n2 = m.noise(30., 5.); ru = m.mix(n2, '2a150a', '5a3218'); c = m.mix(top, ru, m.mix(n, '8d8b88', 'c2c0bc')); return m.bs(Base_Color=c, Metallic=top, Roughness=m.fmix(top, .85, m.rng(n, .3, .7, .1, .3)), Normal=m.bump(m.mul(n2, m.op('SUBTRACT', 1., top)), .003)).m
def painted(name, color, key='rusty_metal_04', rough=.38, rustiness=.5, dirt=.5, scale=1.):
    """old gloss paint over steel: rust where a scan says the paint has failed, grease and soot in the corners."""
    m = M(name); n = m.noise(7. * scale, 6.); n2 = m.noise(55. * scale, 4.); rs = m.scan('rust_coarse_01', k=2.); s = m.n_link('SeparateColor', m.scan(key, k=1.4 * scale))
    fail = m.rng(m.op('SUBTRACT', m.mul(s[0], 1.), s[2]), .04, .12); fail = m.mul(fail, m.rng(n, .66 - rustiness * .3, .74 - rustiness * .3)); c = m.mix(m.rng(n, .3, .7), color, m.hsv(lin(color), sat=.85, v=.82)); ao = m.ao(.09); dd = m.op('ADD', m.mul(m.rng(ao, .95, .4), .8), m.rng(m.add(m.mul(n, .6), m.mul(n2, .4)), .45, .7, 0., .5), clamp=True); c = m.mix(m.mul(dd, dirt), c, '1b1613'); c = m.mix(fail, c, rs)
    return m.bs(Base_Color=c, Roughness=m.fmix(fail, m.rng(n2, .3, .7, rough - .08, rough + .14), .85), Normal=m.bump(m.add(m.mul(fail, -.6), m.mul(m.noise(120. * scale, 3.), .1)), .0014)).m
def lacquer(name, color):
    """factory enamel on sheet steel: orange peel, scuffs at hand and foot height, rubbed corners."""
    m = M(name); z = m.sep(m.pos())[2]; n = m.noise(6., 6.); sc = m.noise((3., 240., 26.), 5., .7); s2 = m.noise((240., 4., 18.), 5., .7); low = m.rng(z, .45, .05); sr = m.mul(m.rng(m.op('MAXIMUM', sc, s2), .66, .70), m.add(.25, m.mul(low, .7))); c = m.mix(m.rng(n, .35, .7, 0., .22), color, '3a1512'); c = m.mix(m.mul(sr, .6), c, 'b59a8e'); d = m.op('ADD', m.mul(low, m.rng(n, .3, .6, .2, .8)), m.mul(m.rng(m.ao(.018), .8, .3), .35), clamp=True); c = m.mix(m.mul(d, .7), c, '1a1412')
    return m.bs(Base_Color=c, Roughness=m.rng(n, .3, .7, .20, .34), Normal=m.bump(m.add(m.noise(260., 2.), m.mul(m.noise(3., 2.), 3.)), .00035), Coat_Weight=.35, Coat_Roughness=.09).m
def steel(name='steel', color='9b9a96', rough=.3):
    m = M(name, color, rough, 1.); n = m.noise(40., 5.); m.bs(Roughness=m.rng(n, .3, .7, rough - .08, rough + .18), Base_Color=m.mix(m.rng(m.noise(8., 5.), .45, .7, 0., .6), color, '3a332b')); return m.m
def plain(name, color, rough=.5, metal=0., bumpk=0.):
    m = M(name, color, rough, metal); n = m.noise(90., 4.); m.bs(Roughness=m.rng(n, .3, .7, max(.03, rough - .06), rough + .1), Base_Color=m.mix(m.rng(m.noise(11., 5.), .45, .75, 0., .45), color, '1a1613'))
    if bumpk: m.bs(Normal=m.bump(n, bumpk))
    return m.m
def tube(name='tube'):
    """fluorescent tube: the object property `gain` is the lamp's state, `age` darkens and pinks the ends."""
    m = M(name, 'e8e8e4', .25); g = m.attr('gain', typ='OBJECT'); x = m.op('ABSOLUTE', m.attr('end')); e = m.rng(x, .80, 1., 1., .25); col = m.mix(m.attr('age', typ='OBJECT'), (.93, 1., .90), (1., .93, .74)); m.bs(Emission_Color=col, Emission_Strength=m.mul(m.mul(g, e), 34.)); m.m.cycles.emission_sampling = 'FRONT'; return m.m
def picture(name, path, rough=.5, wear=True, gloss=0.):
    m = M(name, rough=rough); uv = m.n('UVMap').outputs[0]; a = m.img(path, uv, data=False, ext='EXTEND')[0]; n = m.noise(6., 6.); n2 = m.noise(70., 4.); c = m.mix(m.rng(m.add(m.mul(n, .7), m.mul(n2, .3)), .45, .7, .04, .55) if wear else .03, a, '2a231b'); m.bs(Base_Color=c, Roughness=m.rng(n2, .3, .7, rough - .08, rough + .12), Normal=m.bump(m.add(m.mul(n, .6), m.mul(n2, .1)), .003 if wear else .0004), Coat_Weight=gloss, Coat_Roughness=.06); return m.m
def glass(name='glass', rough=.02):
    m = M(name, 'ffffff', rough); m.bs(Transmission_Weight=1., IOR=1.45); return m.m
