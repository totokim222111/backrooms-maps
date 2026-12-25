"""bays.py: the place in front of each mirror. Built once for this side and once, reversed, for the other. Own frame: glass in y = 0 looking to -y, the place lies at y = -4.5 .. 0"""
from make import *
from prep import MW, MZ
WARMC, FLU, GAS = (1., .66, .36), (1., .93, .74), (1., .74, .44)
def gframe(w, h, k=2.2, seed=1, m='gilt'):
    from frame import carved; return carved(w, h, .082 * k, None, m, .0042 if k > 1.5 else .0034)
def shell(R, wall='damask', dado='mahog', dh=.95, wc=(1, 1, 1), dc=(1, 1, 1), ceil='plaster', depth=BD, hang=True, tiles=False, floor='chess', holes=(), y1=0., cornice='plaster', cc=(1, 1, 1), gap=.80):
    """floor, ceiling, two sides and the wall of the mirror"""
    m = Mesh(); w = BW / 2; d_ = depth; m.panel((-w, -d_, 0), (BW, 0, 0), (0, d_, 0), floor, step=.45, uv=(0, 0, BW, d_)); m.panel((-w, 0, H), (BW, 0, 0), (0, -d_, 0), ceil, cc, step=.6, uv=(0, 0, BW, d_))
    for sx in (-1, 1):
        o, a = ((-w, -d_, 0), (0, d_, 0)) if sx < 0 else ((w, 0, 0), (0, -d_, 0)); wallh(m, np.array(o) + Z * dh, a, (0, 0, H - dh), [h[1:] for h in holes if h[0] == sx], wall, .5, wc, (0, 0))
        if dado: panelling(m, o, a, dh, .75, dado, dc) if not tiles else m.panel(o, a, (0, 0, dh), dado, dc, .5)
    m.panel((-w, .012, dh), (BW, 0, 0), (0, 0, H - dh), wall, wc, .5); panelling(m, (-w, .012, 0), (BW, 0, 0), dh, .75, dado, dc, dp=-.007) if dado and not tiles else m.panel((-w, .012, 0), (BW, 0, 0), (0, 0, dh), dado or wall, dc, .5)
    path = [(-w, -d_, 0), (-w, .012, 0), (w, .012, 0), (w, -d_, 0)]
    if dado and not tiles: mould(m, 'skirt', path, dado, dc); [mould(m, 'dado', [(x, y, dh - .01) for x, y, z in q], dado, dc) for q in ([path] if not gap else [path[:2] + [(-gap, .012, 0)], [(gap, .012, 0)] + path[2:]])]
    if cornice: mould(m, 'cornice', [(x, y, H) for x, y, z in path], cornice)
    if hang and wall in ('damask', 'night'): mould(m, 'picture', [(x, y, H - .36) for x, y, z in path], 'mahog')
    return R.add(m)
def glass(R, k, fk=2.2, m='gilt'): w, h = MW[k]; R.add(gframe(w - .02, h - .02, fk, k, m), T(0, 0, MZ[k])); return R
def sign(R, t, w, c, flip, mat_n='sign', rim='brass', chain=True, two=True, th=.012):
    """hangs from the ceiling, words on both sides"""
    m = Mesh(); plate(m, t, w, (c[0], c[1], c[2]), flip, mat_n, (0, -1, 0), th, rim=rim); plate(m, t, w, (c[0], c[1], c[2]), flip, mat_n, (0, 1, 0), th, rim=rim) if two else None
    if chain: [m.tube([(c[0] + s * w * .40, c[1], c[2] + w / 16), (c[0] + s * w * .40, c[1], chain if chain is not True else H)], .004, rim, 6) for s in (-1, 1)]
    return R.add(m)
def hangclock(R, x, y, z, r=.24, top=H, m='iron'):
    """a round clock with two faces on a rod"""
    o = Mesh(); q = Mesh().lathe([(r * 1.02, -.055), (r * 1.10, -.058), (r * 1.14, -.045), (r * 1.10, -.030), (r * 1.10, .030), (r * 1.14, .045), (r * 1.10, .058), (r * 1.02, .055)], m, 72); o.add(q, rot(90, 'x'))
    for a in (0, 180): o.add(Mesh().add(Mesh().disc((0, 0, .046), r * 1.03, 'dial', 72, uv01=True), rot(90, 'x')), rot(a, 'z')); o.add(Mesh().lathe([(r * .985, .046), (r * 1.03, .056)], 'brass', 72), rot(a, 'z') @ rot(90, 'x'))
    o.tube([(0, 0, r * 1.1), (0, 0, top - z)], .014, m, 12); o.add(Mesh().lathe([(.001, -.03), (.05, -.025), (.06, 0)], m, 24), T(0, 0, top - z)); o.add(Mesh().lathe([(.034, 0), (.026, .03), (.014, .05)], m, 20), T(0, 0, r * 1.09)); R.add(o, T(x, y, z)); [R.clock(T(x, y, z) @ rot(a, 'z') @ T(0, -.052, 0), r * .92) for a in (0, 180)]; return R
def basin(R, x, y):
    """a marble bowl on a pillar, brass pipe and tap over it: drops go from z = 1.50 to 1.005"""
    from things import sm; o = Mesh(); o.lathe(sm([(.001, 0), (.20, 0, 1), (.20, .05, 1), (.17, .06), (.14, .10), (.085, .18), (.075, .45), (.085, .72), (.13, .80), (.15, .82, 1), (.25, .86), (.33, .94), (.35, 1.02), (.352, 1.05, 1), (.325, 1.05, 1), (.315, 1.01), (.27, .955), (.001, .925)], 60), 'marble', 64); o.disc((0, 0, .995), .312, 'water', 64); o.tube(tk.bend([(-.29, .10, 1.05), (-.29, .10, 1.62), (0, 0, 1.62), (0, 0, 1.53)], 8, .06), .013, 'brass', 14); o.lathe([(.013, 1.505), (.019, 1.505), (.019, 1.545), (.013, 1.55)], 'brass', 20); c = Mesh().tube([(-.045, 0, 0), (.045, 0, 0)], .007, 'brass', 10); c.lathe([(.001, -.02), (.014, -.018), (.014, .012), (.001, .016)], 'brass', 16); o.add(c, T(-.29 * .55, .055, 1.665)); o.add(Mesh().tube([(0, 0, 0), (0, 0, .035)], .006, 'brass', 8), T(-.29 * .55, .055, 1.62)); return R.add(o, T(x, y, 0))
def stand(R, x, y, h=1.0, r=.20): 
    from things import sm; return R.add(Mesh().lathe(sm([(.001, 0), (r * 1.05, 0, 1), (r * 1.05, .05, 1), (r * .7, .07), (r * .42, .14), (r * .34, .30), (r * .40, h * .6), (r * .30, h * .8), (r * .5, h - .07), (r * .95, h - .04, 1), (r, h - .035), (r, h - .005, 1), (r * .97, h), (.001, h)], 60), 'mahog', 48), T(x, y, 0))
def sconces(R, xs=(1.55,), z=2.0, I=1.5, n='tulip', y=.012, tint=(1, 1, 1)):
    for x in [s * a for a in xs for s in (-1, 1)]: R.put(n, T(x, y, z)); R.ball((x, y - .39, z + (.17 if n == 'tulip' else -.08)), .032, GAS, I)
    return R
def bay(R, k, side):
    """side A: in front of mirror k; B: behind it, in the next room"""
    A = side == 'A'; G0 = R.G.copy(); R.frame(G0 @ (np.eye(4) if A else rot(180, 'z') if k == 5 else S1())); fl = (R.k >= 1) if A or k == 5 else R.k < 1
    if k == 2:
        shell(R, 'plaster', 'mahog', 1.62, dc=(.9, .95, .95)); glass(R, 2); sconces(R, (1.62,), 2.12, 1.3); hangclock(R, -.66, -1.15, 2.52, .23); plate(m := Mesh(), 'CLOCKS', .42, (1.18, .005, 1.70), fl); R.add(m); R.at('pawns_w', 1.35, -.62, 0, 0, 1.05); R.at('low0', 2.70 - .30, -2.0, 0, -90); R.at('book4', 2.52, -2.4, .98, 60); R.at('teacup', 2.5, -2.9, .98, 160); R.at('chair', -2.32, -2.35, 0, 62); R.at('chair', -2.35, -3.4, 0, 98); R.ball((0, -2.9, 2.62), .13, GAS, 2.2); R.at('globe', 0, -2.9, H)
    if k == 3:
        shell(R, 'plaster', 'tilew', 2.10, tiles=True, cornice='plaster'); m = Mesh(); [m.box((-2.7, -BD, z), (-2.685, .012, z + .1), 'tilea', drop='x-') and m.box((2.685, -BD, z), (2.7, .012, z + .1), 'tilea', drop='x+') and [m.box((a, -.003, z), (b, .012, z + .1), 'tilea', drop='y+') for a, b in (((-2.7, 2.7),) if z < .1 else ((-2.7, -.8), (.8, 2.7)))] for z in (.0, 2.05)]; R.add(m); glass(R, 3, m='brass'); sconces(R, (1.55,), 2.35, 1.4); basin(R, -.80, -1.12); plate(m := Mesh(), 'WATER', .42, (1.14, .005, 1.70), fl); R.add(m); R.at('pawns_w', 1.35, -.62, 0, 0, 1.05); R.drip.append((R.G @ T(-.80, -1.12, 0), 1.495, 1.0)); R.at('globe', 0, -2.9, H); R.ball((0, -2.9, 2.62), .13, GAS, 2.2); b = Mesh(); b.bev((-.7, -.2, .42), (.7, .2, .47), 'mahog', .012); [b.box((x - .03, -.17, 0), (x + .03, .17, .42), 'steel') for x in (-.55, .55)]; R.add(b, rot(90, 'z', (2.4, -2.6, 0)))
    if k == 4:
        shell(R, 'plaster', 'tilea', 1.35, wc=(1.15, 1.1, .95), tiles=True); glass(R, 4, m='brass'); m = Mesh(); plate(m, 'SHADOWS', .46, (1.18, .005, 1.70), fl); R.add(m); R.at('kings_w', -.45, -2.45, 0, 0, 1.18); R.at('knights_w', -1.35, -2.0, 0, 200, 1.10); R.at('pawns_w', 1.35, -2.25, 0, 0, 1.05); R.at('pendant', 0., -.95, 1.98); R.ball((0., -.95, 2.03), .045, (1., .78, .5), 5.5); R.at('chair', 2.25, -3.5, 0, -100)
    if k == 5:
        shell(R, 'night', 'mahog', .95, dc=(.7, .7, .75), cornice='plaster'); glass(R, 5); m = Mesh(); plate(m, 'DOWN', .40, (1.14, .005, 1.72), fl); R.add(m); sconces(R, (1.62,), 2.12, 1.6); R.at('teatable', -1.45, -1.75); R.at('teapot', -1.42, -1.62, .745, 40); [R.at('teacup', -1.45 + .30 * np.cos(a), -1.75 + .30 * np.sin(a), .757, np.degrees(a)) for a in (.2, 2.5, 4.3)]; R.at('armchair', -1.75, -3.05, 0, 165); R.at('chair', -2.25, -.85, 0, 40); R.at('pawns_w', 1.35, -.62, 0, 0, 1.05); R.at('cupboard', 2.70 - .42, -1.6, 0, -90); R.at('globe', 0, -2.9, H); R.ball((0, -2.9, 2.62), .13, GAS, 3.0)
    if k == 6:
        shell(R, 'damask', None, 0., ceil='ceil', floor='chess', cornice=None, hang=False, tiles=True); glass(R, 6); m = Mesh(); mould(m, 'skirt', [(-2.7, -BD, 0), (-2.7, .012, 0), (2.7, .012, 0), (2.7, -BD, 0)], 'paint', (.75, .7, .55)); plate(m, 'SOUND', .40, (1.14, .005, 1.72), fl); plate(m, 'RING ONCE', .34, (-1.13, .005, 1.35), fl); m.box((-.72, -1.30, H - .03), (-.48, -1.0, H), 'mahog'); R.add(m); R.put('panel', T(0, -2.7, H)); R.rect((0, -2.7, H - .008), (.57, 0, 0), (0, -.27, 0), FLU, 5.); sconces(R, (1.62,), 1.62, 1.2); R.bells.append(R.G @ T(-.60, -1.15, H - .03) @ rot(90, 'x')); R.at('pawns_w', 1.35, -.62, 0, 0, 1.05); R.at('chair', -2.2, -2.6, 0, 80)
    if k == 7:
        shell(R, 'night', 'mahog', .95, dc=(.8, .75, .75)); glass(R, 7); m = Mesh(); plate(m, 'COLOURS', .46, (1.18, .005, 1.72), fl); R.add(m); sconces(R, (1.62,), 2.12, 1.6); stand(R, -.78, -1.15, 1.06); R.at('vase', -.78, -1.15, 1.06, 0, 1.0); R.at('rose', -.78, -1.15, 1.17, 30, 1.35); R.at('pawns_w', 1.35, -.62, 0, 0, 1.05); R.at('globe', 0, -2.9, H); R.ball((0, -2.9, 2.62), .13, GAS, 3.0); R.at('armchair', 1.75, -2.6, 0, 200); R.at('sidetable', -2.1, -2.6)
    if k == 8:
        shell(R, 'damask', 'mahog', .95, gap=2.0); glass(R, 8, 2.6); m = Mesh(); plate(m, 'DISTANCE', .5, (2.3, .005, 1.05), fl); R.add(m); [R.at('pawns_w', x, -.45 - .9 * i, 0, 0, 1.0) for i in range(5) for x in (-1.35, 1.35)]; R.at('globe', -1.6, -2.2, H); R.at('globe', 1.6, -2.2, H); [R.ball((x, -2.2, 2.62), .13, GAS, 3.0) for x in (-1.6, 1.6)]
    R.frame(G0); return R
def drawing(R, side, depth=5.4, last=False):
    """the drawing room with the fire, round mirror 1. side A: room 0 (and 8), B: behind the glass"""
    A = side == 'A'; G0 = R.G.copy(); R.frame(G0 @ (np.eye(4) if A else S1())); fl = R.k >= 1 if A else False
    from things import sm
    m = Mesh(); w = BW / 2; d_ = depth; m.panel((-w, -d_, 0), (BW, 0, 0), (0, d_, 0), 'chess', step=.45, uv=(0, 0, BW, d_)); m.panel((-w, 0, H), (BW, 0, 0), (0, -d_, 0), 'ceil', step=.6, uv=(.3, 0, BW + .3, d_)); dh = .95; OW, OH = .46, .78
    for i in range(10): m.box((-w + .3 + i * .6 - .3 - .012, -d_, H - .006), (-w + .3 + i * .6 - .3 + .012, 0, H), 'grid', drop='z+')
    for j in range(int(d_ / .6) + 1): m.box((-w, -j * .6 - .012, H - .006), (w, -j * .6 + .012, H), 'grid', drop='z+')
    for o, a in (((-w, -d_, 0), (0, d_, 0)), ((w, 0, 0), (0, -d_, 0))): m.panel(np.array(o) + Z * dh, a, (0, 0, H - dh), 'damask', step=.5); panelling(m, o, a, dh, .75)
    wallh(m, (-w, .012, dh), (BW, 0, 0), (0, 0, H - dh), [], 'damask', .5)
    for x0, x1 in ((-w, -.98), (.98, w)): panelling(m, (x0, .012, 0), (x1 - x0, 0, 0), dh, .85)
    path = [(-w, -d_, 0), (-w, .012, 0), (w, .012, 0), (w, -d_, 0)]
    for q in (path[:2] + [(-.98, .012, 0)], [(.98, .012, 0)] + path[2:]): mould(m, 'skirt', q, 'mahog'); mould(m, 'dado', [(x, y, dh - .01) for x, y, z in q], 'mahog')
    mould(m, 'cornice', [(x, y, H) for x, y, z in path], 'plaster', (1.1, 1.05, .9)); mould(m, 'picture', [(x, y, H - .36) for x, y, z in path], 'mahog')
    # the fireplace: a breast of marble with an iron basket
    c = (.92, .90, .86); f = Mesh()
    for sx in (-1, 1): f.bev((min(sx * .50, sx * .86), -.20, .10), (max(sx * .50, sx * .86), .02, .98), 'marble', .008, c); f.bev((min(sx * .47, sx * .89), -.23, 0), (max(sx * .47, sx * .89), .02, .11), 'marble', .008, c); f.bev((min(sx * .555, sx * .805), -.215, .18), (max(sx * .555, sx * .805), -.19, .90), 'marble', .010, np.array(c) * 1.05)
    f.bev((-.89, -.22, .97), (.89, .02, 1.17), 'marble', .008, c); f.bev((-.93, -.26, 1.165), (.93, .02, 1.195), 'marble', .010, c); f.bev((-1.0, -.32, 1.19), (1.0, .02, 1.235), 'marble', .014, c, 3); f.box((-.50, -.17, OH), (.50, .02, .98), 'marble', (.30, .30, .32), drop='y+')
    f.box((-1.0, -.62, 0), (1.0, -.0, .018), 'tileb', (1.4, 1.4, 1.4), step=.4); wallh(f, (-.5, -.16, .018), (1., 0, 0), (0, 0, .96), [(.5 - OW, 0, .5 + OW, OH - .018)], 'tileb', .3)
    y1 = .34; f.panel((-OW, -.16, .018), (0, y1 + .16, 0), (0, 0, OH), 'soot', step=.15); f.panel((OW, y1, .018), (0, -y1 - .16, 0), (0, 0, OH), 'soot', step=.15); f.panel((-OW, y1, .018), (2 * OW, 0, 0), (0, 0, OH), 'soot', step=.15); f.panel((-OW, y1, OH), (2 * OW, 0, 0), (0, -y1 - .16, 0), 'soot', step=.15); f.panel((-OW, -.16, .019), (2 * OW, 0, 0), (0, y1 + .16, 0), 'soot', step=.15)
    for x in np.linspace(-.30, .30, 9): f.tube([(x, -.02, .10), (x, -.05, .20), (x, -.05, .30)], .008, 'iron', 8)
    for z in (.14, .29): f.tube([(-.34, -.05, z), (.34, -.05, z)], .010, 'iron', 8)
    for x in (-.34, .34): f.add(Mesh().lathe(sm([(.03, .018), (.022, .05), (.012, .10), (.014, .34), (.026, .37), (.020, .41), (.001, .43)], 120), 'brass', 20), T(x, -.06, 0))
    g = np.random.default_rng(5)
    for i in range(70): x, y, z = g.uniform(-.29, .29), g.uniform(0, .22), g.uniform(.10, .24); r = g.uniform(.022, .045); hot = g.random() < .6; b = Mesh().bev((-r, -r, -r * .7), (r, r, r * .7), 'ember' if hot else 'black', r * .5, np.ones(3) * (g.uniform(.25, 1.3) if hot else 1.)); f.add(b, rot(g.uniform(0, 180), 'z', (x, y, z)) @ rot(g.uniform(-40, 40), 'x'))
    f.box((-.32, -.02, .085), (.32, .26, .10), 'iron')
    for i in range(9): x, y = -.26 + .065 * i, .03 + .06 * (i % 3); ww, hh = .17, (.30, .38, .26)[i % 3]; f.panel((x - ww / 2, y, .20), (ww, 0, 0), (0, 0, hh), 'flame', uv=(0, 0, 1, 1))
    m.add(f); plate(m, 'EVERY MIRROR REVERSES ONE MORE THING', 1.28, (0, -.222, 1.07), fl, h=.150); R.add(m); glass(R, 1, 2.05)
    R.ball((0, .06, .34), .10, (1., .42, .12), 1.5); R.at('mantelclock', .64, -.17, 1.235, -8); R.clock(rot(-8, 'z', (.64, -.17, 1.235)) @ T(0, -.081, .175), .082, sec=True); R.put('dome', rot(-8, 'z', (.64, -.17, 1.235)))
    R.par.setdefault('pawn', []).append(R.G @ T(-.53, -.165, 1.235)); sconces(R, (1.50,), 1.98, 1.5); sign(R, 'EXIT', .62, (-.66, -1.22, 2.60), fl, 'signg', 'iron', th=.02); R.put('panel', T(.3, -3.0, H)); R.rect((.3, -3.0, H - .008), (.57, 0, 0), (0, -.27, 0), FLU, 7.)
    R.at('armchair', -1.72, -2.05, 0, 28); R.at('sidetable', -2.15, -3.05); R.at('teacup', -2.1, -3.08, .682, 200); R.at('book2', -2.22, -2.95, .682, 30); R.at('low1', 2.70, -1.55 - .65, 0, -90) if False else R.put('low1', rot(-90, 'z', (2.70 - .30, -1.2, 0))); R.at('desklamp', 2.50, -1.55, .98, -90); R.ball((2.50, -1.55, .98 + .27), .05, GAS, .55); R.at('book1', 2.52, -2.0, .98, 80); R.at('openbook', 2.50, -2.3, .985, 95); R.at('chair', 1.95, -3.3, 0, -75)
    fr = Mesh(); fr.add(gframe(.72, .92, 1.0, 9), rot(90, 'z', (-w, -3.6, 1.95))); fr.panel((-w + .004, -3.6 + .36, 1.95 - .46), (0, -.72, 0) if False else (0, -.72, 0), (0, 0, .92), 'map', uv=(0, 0, .95, 1.2)); fr.add(gframe(.60, .60, .9, 11), rot(-90, 'z', (w, -2.0, 1.95))); fr.panel((w - .004, -2.0 - .30, 1.65), (0, .60, 0), (0, 0, .60), 'dialw' if False else 'map', uv=(.1, .1, .9, .9)); R.add(fr)
    [R.at('sheet' + str(i % 3), x, y, .0015 if y > -.6 else .001, a) for i, (x, y, a) in enumerate(((.95, -1.35, 20), (1.25, -1.65, 74), (-.5, -2.6, 130)))]
    R.frame(G0); return R
DW, DH = 1.75, 3.02
def doorwall(R, y):
    """the wall with the double door that opens by itself: damask to -y, wood to +y"""
    m = Mesh(); w = BW / 2; wallh(m, (w, y - .06, 0), (-BW, 0, 0), (0, 0, H), [(w - DW, -1, w + DW, DH)], 'damask', .5) if False else None
    wallh(m, (-w, y + .06, 0) if False else (w, y + .06, 0), (-BW, 0, 0), (0, 0, H), [(w - DW, -1, w + DW, DH)], 'mahog', .5); b = Mesh(); wallh(b, (-w, y - .06, 0), (BW, 0, 0), (0, 0, H), [(w - DW, -1, w + DW, DH)], 'damask', .5); m.add(b)
    m.panel((-DW, y - .06, 0), (0, .12, 0), (0, 0, DH), 'mahog'); m.panel((DW, y + .06, 0), (0, -.12, 0), (0, 0, DH), 'mahog'); m.panel((-DW, y + .06, DH), (2 * DW, 0, 0), (0, -.12, 0), 'mahog')
    for sg in (-1, 1): mould(m, 'arch', [(-DW, y + sg * .06, 0), (-DW, y + sg * .06, DH), (DW, y + sg * .06, DH), (DW, y + sg * .06, 0)], 'mahog', up=(0, sg, 0), flip=sg > 0, k=1.3)
    R.add(m); R.par['doors'] = [R.G @ T(-DW, y, 0), R.G @ T(DW, y, 0) @ np.diag([-1., 1., 1., 1.])]; return R
