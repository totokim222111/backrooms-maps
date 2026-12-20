"""One room with six hatches, its walls made of glowing panels. Run by gamekit/convert.py, which makes sixteen of it in five colours."""
import math
from bl import *
S, P_ = 3.4, 4.3; h = S / 2; G_ = (P_ - S) / 2; HO = .48; HC = .51; ZC = 1.7      # room, pitch, half of an opening, height of its middle
def panel(g):
    ob = g.obj(); x, y, z = g.sep(ob); nx, ny, nz = [g.m('ABSOLUTE', q) for q in g.sep(g.N)]
    a = g.add(g.add(g.mul(nx, y), g.mul(ny, x)), g.mul(nz, x)); b = g.add(g.mul(g.add(nx, ny), z), g.mul(nz, y)); C = S / 5
    ia = g.m('FLOOR', g.add(g.m('DIVIDE', a, C), .5)); ib = g.m('FLOOR', g.add(g.m('DIVIDE', b, C), .5)); A, B_ = g.m('ABSOLUTE', g.sub(g.m('DIVIDE', a, C), ia)), g.m('ABSOLUTE', g.sub(g.m('DIVIDE', b, C), ib)); m = g.m('MAXIMUM', A, B_); mi = g.m('MINIMUM', A, B_)
    bar = g.ramp(m, .462, .474); i1 = g.mul(g.ramp(g.m('ABSOLUTE', g.sub(m, .36)), .020, .012), g.ramp(mi, .07, .085)); i2 = g.mul(g.ramp(g.m('ABSOLUTE', g.sub(m, .22)), .020, .012), g.sub(1., g.ramp(mi, .12, .135)))
    dot = g.ramp(m, .085, .07); link = g.mul(g.ramp(mi, .020, .012), g.mul(g.ramp(m, .21, .22), g.ramp(m, .37, .36))); ln = g.m('MINIMUM', g.add(g.add(g.add(i1, i2), dot), link), 1.); metal = g.m('MAXIMUM', bar, ln)
    id = g.white(g.vec(ia, ib, g.add(g.mul(nx, 3), ny))); n = g.noise(ob, 3, 4); e = g.mul(g.sub(1., metal), g.mul(g.sub(1.15, g.mul(m, .9)), g.add(.7, g.mul(n, .6)))); e = g.mul(e, g.add(.8, g.mul(id, .3)))
    c = g.node('ShaderNodeRGB'); c.name = 'tint'; pw = g.value(1., 'power')
    return dict(col=g.mix(metal, rgb('8A8A86'), rgb('4A4641')), metal=g.mul(metal, .85), rough=g.add(.32, g.mul(n, .2)), emit=c.outputs[0], power=g.mul(e, pw), normal=g.bump(metal, .6, .012))
MT = pbr('metal', lambda g: dict(col=g.mix(g.noise(g.P, 8, 5), rgb('4B4843'), rgb('85807A')), metal=.9, rough=g.add(.28, g.mul(g.noise(g.P, 14, 4), .3)))); Y = flat('brass', 'B08A3C', .3, 1.)
def frame_of(ax, sg):      # matrix that carries the +X face on to another
    q = math.pi / 2; return {('x', 1): Matrix(), ('x', -1): Matrix.Rotation(math.pi, 4, 'Z'), ('y', 1): Matrix.Rotation(q, 4, 'Z'), ('y', -1): Matrix.Rotation(-q, 4, 'Z'), ('z', 1): Matrix.Rotation(-q, 4, 'Y'), ('z', -1): Matrix.Rotation(q, 4, 'Y')}[(ax, sg)]
MATS = []; cells = [(0, 0)]
for ci, (cx, cy) in enumerate(cells):
    M = pbr(f'panel{ci}', panel); MATS.append(M); R = empty('room', (cx * P_, cy * P_, ZC))
    for ax in 'xyz':
        for sg in (1, -1):
            mm = frame_of(ax, sg).to_4x4(); F = empty('face', (0, 0, 0), 0, R); F.rotation_euler = mm.to_euler(); a = h + .06
            # panels keep the room's own object space, so the turn is baked into the mesh
            o = boxes('wall', [(h, -h, HC, a, h, h), (h, -h, -h, a, h, -HC), (h, -h, -HC, a, -HC, HC), (h, HC, -HC, a, h, HC)], M, 0, R); o.data.transform(mm)
            boxes('rim', [(h - .035, -HO - .10, HO, h + .02, HO + .10, HO + .10), (h - .035, -HO - .10, -HO - .10, h + .02, HO + .10, -HO), (h - .035, -HO - .10, -HO, h + .02, -HO, HO), (h - .035, HO, -HO, h + .02, HO + .10, HO)], MT, .012, F)
            boxes('tunnel', [(h + .02, -HO - .05, HO, h + G_, HO + .05, HO + .05), (h + .02, -HO - .05, -HO - .05, h + G_, HO + .05, -HO), (h + .02, -HO - .05, -HO, h + G_, -HO, HO), (h + .02, HO, -HO, h + G_, HO + .05, HO)], MT, 0, F)
            if ax != 'z': boxes('rungs', [(h - .07, -.16, z, h - .045, .16, z + .025) for z in (-1.45, -1.15, -.85, -.62)] + [(h - .07, y, z, h, y + .02, z + .025) for z in (-1.45, -1.15, -.85, -.62) for y in (-.16, .14)], Y, 0, F)
            if ax != 'z' and sg < 0: continue                                    # this hatch belongs to the neighbour
            d = empty('hatch', (0, 0, 0), 0, F); boxes('slab', [(h + G_ - .05, -HO, -HO, h + G_ + .05, HO, HO)], MT, .01, d); ring('wheel', (h + G_ - .085, 0, 0), .17, .016, Y, 'x', d)
            boxes('spoke', [(h + G_ - .095, -.17, -.012, h + G_ - .075, .17, .012), (h + G_ - .095, -.012, -.17, h + G_ - .075, .012, .17)] + [(h + G_ - .06, s * .40 - .03, u * .40 - .03, h + G_ - .045, s * .40 + .03, u * .40 + .03) for s in (-1, 1) for u in (-1, 1)], Y, 0, d)
