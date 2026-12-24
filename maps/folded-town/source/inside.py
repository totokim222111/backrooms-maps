"""inside.py: the pieces where outside turns into inside. cube = a house standing on the crease (leg 1 -> 2), arcade = leg 3, morph = leg 4, level0 = leg 5. Coordinates: x right, y forward along the leg, z up"""
import functools, sys, time, numpy as np; from town import *; from town import R_
def flip(H): M = np.eye(4); M[2, 2] = -1; M[2, 3] = H; return M
def frame_(m, o, u, w, h, uv, tex='town', c=(.30, .19, .10)):                                                       # picture on a wall: o centre, u along the wall
    u = v3(*u); n = np.cross(u, Z); F = aff(u, -n, Z, o); q = Mesh(); b = .045; [q.box(lo, hi, 'gloss', c) for lo, hi in (((-w / 2 - b, -.03, -h / 2 - b), (w / 2 + b, 0, -h / 2)), ((-w / 2 - b, -.03, h / 2), (w / 2 + b, 0, h / 2 + b)), ((-w / 2 - b, -.03, -h / 2), (-w / 2, 0, h / 2)), ((w / 2, -.03, -h / 2), (w / 2 + b, 0, h / 2)))]; q.panel((-w / 2, -.008, -h / 2), X * w, Z * h, tex, (.9, .9, .85), None, uv); m.add(q, F)
def tablelamp(m, p, k=1.): p = v3(*p); m.lathe([(.0, 0), (.075, 0), (.08, .02), (.035, .05), (.055, .12), (.065, .20), (.03, .30), (.012, .33), (.012, .40)], 'gloss', 20, p, (.55, .30, .16)); m.lathe([(.20 * k, .30), (.12 * k, .56)], 'lampshade', 24, p); m.lathe([(.118 * k, .56), (.198 * k, .30)], 'lampshade', 24, p); return p + Z * .42
def chair(m, x, y, a, c=(.36, .20, .10)):
    q = Mesh(); [q.bev((sx * .19 - .018, sy * .19 - .018, 0), (sx * .19 + .018, sy * .19 + .018, .44 if sy < 0 else .92), 'gloss', .008, c, 1) for sx in (-1, 1) for sy in (-1, 1)]; q.bev((-.22, -.22, .43), (.22, .22, .47), 'gloss', .012, c); [q.bev((-.19, .178, z), (.19, .202, z + .055), 'gloss', .008, c, 1) for z in (.60, .72, .84)]; q.bev((-.19, -.19, .47), (.19, .19, .50), 'wool', .014, (.50, .14, .12)); m.add(q, rot(a, 'z', (x, y, 0)))
def half(k, W=8.6, D=7., H=2.7, HH=7.):
    """one half of the house, crease at y = 0, its front at y = D looking to +y. returns mesh, lamps, furniture"""
    g = R_(300 + k); m = Mesh(); w = W / 2 - .45; LP, FU = [], []; col = [(1, 1, 1), (.88, .96, .90)][k]; e = .02
    m.panel((-w, 0, e), X * 2 * w, Y * (D + .02), 'wood', (.80, .62, .48), .5); dashes(m, (0, 0, e + .001), (0, D + .1, e + .001)); m.panel((-w, H, H), Y * (D - .3 - H), X * 2 * w, 'plaster', (.95, .94, .90), .6)
    win = [(1.4, .85, 2.5, 2.2)]
    for sd in (-1, 1):
        o, u = ((-w, H, 0), Y) if sd < 0 else ((w, D - .3, 0), -Y); L = D - .3 - H; wall(m, o, u, L, H, win if sd < 0 else [(L - 2.5, .85, L - 1.4, 2.2)], 'floral', col, z0=0.)
        a = [v3(sd * w, 0, 0), v3(sd * w, H, 0), v3(sd * w, H, H)]; t = np.linspace(0, 1, 7); P, U, I = [], [], []
        for i in range(6):                                                                                            # the triangle up to the fold in the wallpaper
            y0, y1 = t[i] * H, t[i + 1] * H; b = len(P); P += [(sd * w, y0, 0), (sd * w, y1, 0), (sd * w, y1, y1), (sd * w, y0, y0)]; U += [(y0, 0), (y1, 0), (y1, y1), (y0, y0)]; I += [(b, b + 1, b + 2), (b, b + 2, b + 3)]
        m.raw(np.array(P), -X * sd, np.array(U), np.array(I), 'floral', col)
        for y0, y1, zz, d_, tk in ((0, D - .3, 0., .13, .02), (H, D - .3, H - .09, .09, .05)): lo, hi = sorted((sd * w, sd * (w - tk))); m.box((lo, y0, zz), (hi, y1, zz + d_), 'trim', (.95, .93, .88), .8)
        yc = H + 1.95; F = aff(-Y * sd * -1, X * sd * -1 * -1, Z, (sd * w, yc, 0)); q = Mesh(); [q.box(lo, hi, 'trim', (.95, .93, .88)) for lo, hi in (((-.65, -.03, .77), (-.55, .01, 2.30)), ((.55, -.03, .77), (.65, .01, 2.30)), ((-.65, -.03, 2.20), (.65, .01, 2.30)), ((-.70, -.07, .77), (.70, .01, .85)))]
        for s2 in (-1, 1): xs = np.linspace(0, .34, 11); yy = -.07 + .025 * np.sin(np.linspace(0, 7 * np.pi, 11)); P = np.concatenate([np.stack([s2 * (.72 - xs), yy, np.full(11, z)], 1) for z in (.35, 2.42)]); kk = np.arange(10); q.raw(P, -Y, P[:, [0, 2]], np.concatenate([np.stack([kk, kk + 1, kk + 12], 1), np.stack([kk, kk + 12, kk + 11], 1)]), 'drape', [(.62, .30, .22), (.45, .52, .40)][k])
        q.tube([(-.85, -.07, 2.44), (.85, -.07, 2.44)], .013, 'brass', 8); m.add(q, aff(Y * -sd, X * sd, Z, (sd * w, yc, 0)) if False else mat(np.stack([Y, X * sd, Z], 1), (sd * w, yc, 0)))
    dw, dh = 1.10, 2.20; op = [(w - dw / 2, .0, w + dw / 2, dh), (.75, .8, 2.05, 2.2), (2 * w - 2.05, .8, 2 * w - .75, 2.2)]; wall(m, (-w, D - .3, 0), X, 2 * w, H, op, 'floral', col)      # front wall seen from inside (towards -y)
    for zz, d_, tk in ((0., .13, .02), (H - .09, .09, .05)):
        for a, b in (((-w, -dw / 2 - .1), (dw / 2 + .1, w)) if zz == 0 else ((-w, w),)): m.box((a, D - .3 - tk, zz), (b, D - .3, zz + d_), 'trim', (.95, .93, .88), .8)
    [m.box((s * (dw / 2 + .05) - .05, D - .33, 0), (s * (dw / 2 + .05) + .05, D - .28, dh + .1), 'trim', (.95, .93, .88)) for s in (-1, 1)]; m.box((-dw / 2 - .1, D - .33, dh), (dw / 2 + .1, D - .28, dh + .1), 'trim', (.95, .93, .88))
    opo = [(W / 2 - dw / 2, 0., W / 2 + dw / 2, dh), (W / 2 - 3.40, .8, W / 2 - 2.10, 2.2), (W / 2 + 2.10, .8, W / 2 + 3.40, 2.2)]; up = [(.75 + i * 1.95, 4.0, 1.85 + i * 1.95, 5.75) for i in range(4)]; bc = [(1., .92, .88), (.92, 1., 1.)][k]
    wall(m, (W / 2, D, 0), -X, W, HH, opo + up, 'brick', bc)                                                          # the front: brick, flat top
    for a, b, c, d in opo[1:]: m.panel((W / 2 - a, D - .3, b), Y * .3, -X * (c - a), 'trim', (.9, .9, .9)); m.panel((W / 2 - a, D, d), -Y * .3, -X * (c - a), 'trim', (.9, .9, .9)); m.panel((W / 2 - a, D, b), -Y * .3, Z * (d - b), 'trim', (.9, .9, .9)); m.panel((W / 2 - c, D - .3, b), Y * .3, Z * (d - b), 'trim', (.9, .9, .9)); window(m, (W / 2 - a, D, b), -X, c - a, d - b, g, True, SHUT[k], thru=True)
    for a, b, c, d in up: window(m, (W / 2 - a, D, b), -X, c - a, d - b, g, g.random() < .75, None)
    for s in (-1, 1): m.panel((s * dw / 2, D - .3 if s < 0 else D, 0), Y * .3 * (1 if s < 0 else -1), Z * dh, 'trim', (.95, .94, .9))
    m.panel((-dw / 2, D, dh), X * dw, -Y * .3, 'trim', (.95, .94, .9)); [m.box((s * (dw / 2 + .09) - .09, D - .01, 0), (s * (dw / 2 + .09) + .09, D + .07, dh + .18), 'trim') for s in (-1, 1)]; m.box((-dw / 2 - .24, D - .01, dh), (dw / 2 + .24, D + .10, dh + .22), 'trim'); m.box((-W / 2 - .05, D - .05, 3.10), (W / 2 + .05, D + .07, 3.26), 'trim'); m.box((-W / 2 - .12, D - .12, HH - .32), (W / 2 + .12, D + .0, HH), 'trim')
    q = Mesh(); q.box((0, -.022, .01), (dw - .02, .022, dh - .01), 'dark'); c6 = [1, 3][k]; q.panel((0, -.023, .01), X * (dw - .02), Z * (dh - .02), 'door', (1, 1, 1), None, (c6 / 6 + .004, .01, (c6 + 1) / 6 - .004, .99)); q.panel((dw - .02, .023, .01), -X * (dw - .02), Z * (dh - .02), 'door', (.9, .9, .9), None, ((c6 + 1) / 6 - .004, .01, c6 / 6 + .004, .99)); m.add(q, rot(-97 if k == 0 else -101, 'z', (-dw / 2 + .01, D - .30, 0)))
    lp = v3(1.05, D + .16, 2.05); m.lathe([(.0, -.10), (.055, -.07), (.065, 0), (.05, .06), (.02, .09)], 'porch', 12, lp); LP.append((lp + Y * .04 - Z * .02, 1, (3.6, 2.2, 1.05)))
    if k == 0:                                                                                                        # the living room
        m.box((-w + .55, 3.0, e), (-.75, 5.9, e + .012), 'wool', (.42, .10, .09)); FU += [('sofa', rot(90, 'z', (-w + .52, 4.45, e))), ('armchair', rot(-62, 'z', (w - .85, 5.35, e)))]; lp = tablelamp(m, (-w + .35, 6.2, .56)); m.bev((-w + .08, 5.92, .0), (-w + .62, 6.46, .56), 'gloss', .015, (.30, .16, .08)); LP.append((lp, 1, (7.0, 4.3, 2.1)))
        m.bev((-1.95, 3.9, .34), (-1.15, 5.0, .39), 'gloss', .015, (.30, .16, .08)); [m.bev((x - .02, y - .02, 0), (x + .02, y + .02, .34), 'gloss', .006, (.30, .16, .08), 1) for x in (-1.88, -1.22) for y in (3.97, 4.93)]; m.lathe([(0, 0), (.03, 0), (.036, .08), (.032, .08), (.028, .012), (0, .012)], 'gloss', 18, (-1.5, 4.35, .39), (.75, .72, .66))
        m.bev((w - .55, 2.9, 0), (w - .06, 4.2, .52), 'gloss', .015, (.34, .19, .10)); m.bev((w - .56, 3.2, .52), (w - .10, 3.92, 1.06), 'plastic' if 'plastic' in dir() else 'dark', .03, (3., 2.6, 2.2)); m.panel((w - .565, 3.80, .60), -Y * .50, Z * .38, 'tube', (.030, .042, .060)); [frame_(m, (-w + .001, y, z), Y, a, b, u) for y, z, a, b, u in ((3.3, 1.72, .5, .36, (.02, .52, .48, .73)), (5.6, 1.78, .40, .52, (.02, .27, .25, .49)))]
        frame_(m, (w - .001, 5.55, 1.7), -Y, .55, .40, (.5, .77, .98, .98)); m.lathe([(.13, 0), (.12, .02), (.015, .04), (.012, 1.45)], 'brass', 16, (w - .35, 6.35, e)); lp = v3(w - .35, 6.35, 1.62); m.lathe([(.21, -.14), (.11, .12)], 'lampshade', 24, lp); m.lathe([(.108, .12), (.208, -.14)], 'lampshade', 24, lp); LP.append((lp - Z * .01, 1, (6.0, 3.7, 1.8)))
    else:                                                                                                             # the dining room, on the wall
        m.lathe([(0, .74), (.62, .74), (.62, .77), (0, .77)], 'gloss', 36, (w - 1.45, 4.5, 0), (.34, .19, .10)); m.lathe([(.05, .05), (.06, .4), (.05, .74)], 'gloss', 16, (w - 1.45, 4.5, 0), (.34, .19, .10)); m.lathe([(.30, 0), (.28, .04), (.06, .09)], 'gloss', 20, (w - 1.45, 4.5, 0), (.34, .19, .10)); [chair(m, w - 1.45 + .85 * np.cos(a), 4.5 + .85 * np.sin(a), np.degrees(a) - 90) for a in np.radians([20, 110, 200, 290])]
        [m.lathe([(0, .775), (.09, .775), (.125, .795), (.12, .797), (.085, .782), (0, .782)], 'gloss', 22, (w - 1.45 + .38 * np.cos(a), 4.5 + .38 * np.sin(a), 0), (.80, .78, .72)) for a in np.radians([20, 110, 200, 290])]; lp = v3(w - 1.45, 4.5, 1.72); m.tube([lp + Z * .1, v3(w - 1.45, 4.5, H)], .006, 'dark', 6); m.lathe([(.27, -.10), (.20, .04), (.05, .12)], 'gloss', 28, lp, (.10, .24, .16)); m.lathe([(.045, .115), (.195, .03), (.262, -.10)], 'lampshade', 28, lp, (.5, .5, .5)); LP.append((lp - Z * .05, 1, (8.5, 5.2, 2.5)))
        m.bev((-w + .05, 3.3, 0), (-w + .5, 5.2, .86), 'gloss', .015, (.32, .18, .09)); lp = tablelamp(m, (-w + .28, 3.6, .86), .9); LP.append((lp, 1, (4.8, 2.9, 1.4))); frame_(m, (-w + .001, 4.6, 1.65), Y, .62, .44, (.02, .02, .48, .24)); frame_(m, (w - .001, 5.8, 1.7), -Y, .42, .42, (.52, .27, .73, .48)); m.lathe([(0, 0), (.055, 0), (.075, .06), (.05, .16), (.06, .19), (.05, .19), (.04, .02), (0, .02)], 'gloss', 20, (-w + .28, 4.6, .86), (.25, .35, .50))
        m.box((-w + .85, 5.6, e), (-.75, 6.5, e + .012), 'wool', (.30, .34, .20))
    return m, LP, FU
FA = lambda: aff(-X, -Y, Z); FB = lambda: aff(X, Z, -Y)
def cube():
    M = Mesh(); LP, FU = [], []
    for k, F in enumerate((FA(), FB())):
        q, l, f = half(k); M.add(q, F); LP += [(F[:3, :3] @ p, g, c) for p, g, c in l]; FU += [(n, F @ A) for n, A in f]
    g = R_(9)                                                                                                         # the sides, seen from both streets
    for sd in (-1, 1):
        W = 8.6; op = [(1.2, .85, 2.3, 2.2), (4.8, 4.7, 6.15, 5.8), (1.4, 4.0, 2.4, 5.6)] if sd > 0 else [(4.7, .85, 5.8, 2.2), (.85, 4.7, 2.2, 5.8), (4.6, 4.0, 5.6, 5.6)]; o, u = ((W / 2, -7, 0), Y) if sd > 0 else ((-W / 2, 0, 0), -Y); wall(M, o, u, 7., 7., op, 'brick', (1., .95, .92))
        for i, (a, b, c, d) in enumerate(op): window(M, v3(*o) + v3(*u) * a + Z * b, u, c - a, d - b, g, i == 2, None, thru=i < 2)
    return M, LP, FU
# ---------------------------------------------------------------- leg 3: 6 m high. House fronts of 3 m stand on the floor and on the ceiling and meet in the middle
HW3, X3 = 3.0, 4.5
def fronts(L, seed, H=3., y0=0., end=0., paper=0., mirror=True):
    """one side of the lane along +y at x = 0 looking to +x; height H; windows run up to the seam and go on upside down"""
    g = R_(seed); m = Mesh(); LP = []; y = y0; i = 0
    while y < L - .6:
        w = min(g.uniform(5.0, 6.2), L - y); w = L - y if L - y - w < 3. else w; pap = g.random() < paper; kind = 'town' if pap else 'brick' if g.random() < .45 else 'clap'; c = (1, 1, 1) if pap or kind == 'brick' else SIDING[int(g.integers(0, 8))]; q = Mesh(); dw = .98; dx = .75 if g.random() < .5 else w - 1.75; wx = (w - 2.6) if dx < 1 else .7; ww = 1.9; top = H if mirror else 2.35; op = [(dx, .02, dx + dw, 2.12), (wx, .85, wx + ww, top)]; wall(q, (0, 0, 0), Y, w, H, op, kind, c)
        d6 = int(g.integers(0, 6)); q.panel((-.08, dx, .02), Y * dw, Z * 2.10, 'door', (1, 1, 1), None, (d6 / 6 + .004, .01, (d6 + 1) / 6 - .004, .99)); [q.box(lo, hi, 'trim') for lo, hi in (((-.08, dx - .12, 0), (.045, dx, 2.24)), ((-.08, dx + dw, 0), (.045, dx + dw + .12, 2.24)), ((-.08, dx - .14, 2.12), (.05, dx + dw + .14, 2.26)))]
        a, z0, b, z1 = cell(int(g.integers(0, 6)), e=.002); lit = g.random() < .82; mt = ('room1' if g.random() < .5 else 'room2') if lit and g.random() < .8 else 'shade' if lit else 'shadeoff'; hh = top - .85; q.panel((-.10, wx, .85), Y * ww, Z * hh, mt, (1, 1, 1), None, (a, z0, b, z1)); q.panel((-.05, wx, .85), Y * ww, Z * hh, 'glass')
        [q.box(lo, hi, 'trim') for lo, hi in (((-.12, wx - .1, .75), (.05, wx, top)), ((-.12, wx + ww, .75), (.05, wx + ww + .1, top)), ((-.12, wx - .13, .72), (.07, wx + ww + .13, .85)))]
        if not mirror: q.box((-.12, wx - .12, top), (.05, wx + ww + .12, top + .12), 'trim')
        q.box((-.02, -.09, 0), (.06, .09, H), 'trim'); q.box((-.005, 0, 0), (.03, w, .22), 'found' if not pap else 'trim')
        if g.random() < .6 and not pap: lp = v3(.12, dx + dw + .32, 1.95); q.lathe([(.0, -.10), (.055, -.07), (.065, 0), (.05, .06), (.02, .09)], 'porch', 12, lp); LP.append((lp + X * .03 + Y * y - Z * .02, 1, (2.6, 1.6, .75)))
        m.add(q, mat(None, (0, y, 0))); y += w; i += 1
    return m, LP
def lane(m, y0, y1, H=0., up=1, hw=HW3, xe=X3):
    """road, kerbs and pavements along y; up = -1: hangs from height H"""
    q = Mesh(); q.panel((-hw, y0, 0), X * 2 * hw, Y * (y1 - y0), 'road', (1, 1, 1), .5); dashes(q, (0, y0, 0), (0, y1, 0))
    for s in (-1, 1): a, b = sorted((s * hw, s * (hw + .15))); q.box((a, y0, -.05), (b, y1, .12), 'curb', (1, 1, 1), .8, 'z-'); a, b = sorted((s * (hw + .15), s * xe)); q.panel((a, y0, .12), X * (b - a), Y * (y1 - y0), 'slab', (1, 1, 1), .5)
    m.add(q, flip(H) if up < 0 else None)
def arcade(L=46.):
    m = Mesh(); LP, FU = [], []; g = R_(33); lane(m, 0, L); lane(m, -12, L - 3, 6., -1)
    for sd in (-1, 1):
        q, l = fronts(L, 40 + sd); F = aff(X, Y, Z, (-X3, 0, 0)) if sd < 0 else aff(-X, -Y, Z, (X3, L, 0)); m.add(q, F); m.add(q, flip(6.) @ F); LP += [(F[:3, :3] @ p + F[:3, 3], a, c) for p, a, c in l] + [((flip(6.) @ F @ np.r_[p, 1])[:3], a, c) for p, a, c in l]
        x0, x1 = sorted((sd * X3, sd * 26.)); wall(m, (x0, 0, 0), X, x1 - x0, 6., [], 'brick', (.9, .85, .82)); m.panel((x0, 0, 6.), X * (x1 - x0), -Y * 12., 'lawn', (1, 1, 1), .8); [window(m, (sd * x_ - .5, 0, 1.6), X, 1., 1.5, g, True) for x_ in (7.2, 11.5, 16.)]
    for i, y in enumerate(np.arange(5.5, L - 3, 9.)):                                                                  # lamp posts that meet their own twins: one light between floor and ceiling
        x = (-1 if i % 2 else 1) * (HW3 + .42)
        for M in (np.eye(4), flip(6.)): q = Mesh(); q.lathe([(.11, 0), (.11, .45), (.075, .55), (.05, .6), (.045, 2.72), (.09, 2.76), (.09, 2.80)], 'galv', 14, (0, 0, .12)); m.add(q, M @ mat(None, (x, y, 0)))
        t = np.linspace(-np.pi / 2, np.pi / 2, 11); m.lathe([(.115 * np.cos(a) + 1e-5, .115 * np.sin(a)) for a in t], 'sodium', 18, (x, y, 3.), hard=180); LP.append((v3(x, y, 3.), 2, (15., 8.0, 2.8)))
    for i, y in enumerate((8.5, 15.5, 27., 33.5, 39.)): s = 1 if i % 2 else -1; FU.append((['car_sedan', 'car_wagon'][i % 2], rot(180, 'z', (s * 1.95, y, 0)))); FU.append((['car_wagon', 'car_sedan'][i % 2], flip(6.) @ rot(180, 'z', (-s * 1.95, y + 2.6, 0))))
    FU += [('hydrant', rot(90, 'z', (-HW3 - .35, 12., .12))), ('hydrant', flip(6.) @ rot(90, 'z', (HW3 + .35, 19., .12))), ('mailbox', rot(-90, 'z', (HW3 + .45, 21., .12))), ('mailbox', flip(6.) @ rot(90, 'z', (-HW3 - .45, 30., .12)))]; return m, LP, FU
# ---------------------------------------------------------------- leg 4: 3 m high. The street wears down into a room
def carpet_edge(m, y0, L, xe, seed=3):
    """carpet with a frayed front edge lying on the road"""
    g = R_(seed); n = 90; xs = np.linspace(-xe, xe, n); k = np.interp(np.linspace(0, 1, n), np.linspace(0, 1, 9), g.normal(0, 1.1, 9)) + g.normal(0, .035, n); ye = y0 + k + 2.2 * np.abs(np.linspace(-1, 1, n)) ** 2 * -1.; rows_ = [ye]; [rows_.append(ye + (y0 + 5 - ye) * t) for t in (.004, .1, .3, .6, 1.)]; P = np.concatenate([np.stack([xs, r, np.full(n, .125 if i else .10)], 1) for i, r in enumerate(rows_)]); a = (np.arange(len(rows_) - 1)[:, None] * n + np.arange(n - 1)).ravel(); m.raw(P, Z, P[:, :2], np.concatenate([np.stack([a, a + 1, a + n + 1], 1), np.stack([a, a + n + 1, a + n], 1)]), 'carpet'); m.panel((-xe, y0 + 5, .125), X * 2 * xe, Y * (L - y0 - 5), 'carpet', (1, 1, 1), .5)
def fixture(m, x, y, z, w=.6, l=1.2, c=(1, 1, 1), on=True): m.panel((x - w / 2, y + l / 2, z - .004), X * w, -Y * l, 'tube' if on else 'plaster', c if on else (.55, .54, .5)); [m.box(lo, hi, 'trim', (.8, .79, .74)) for lo, hi in (((x - w / 2 - .02, y - l / 2 - .02, z - .015), (x - w / 2, y + l / 2 + .02, z)), ((x + w / 2, y - l / 2 - .02, z - .015), (x + w / 2 + .02, y + l / 2 + .02, z)), ((x - w / 2, y - l / 2 - .02, z - .015), (x + w / 2, y - l / 2, z)), ((x - w / 2, y + l / 2, z - .015), (x + w / 2, y + l / 2 + .02, z)))]
def tbars(m, x0, x1, y0, y1, z, ox=0., oy=0., px=.6, py=1.2):
    """the grid of an office ceiling, 60 x 120 cm: the bars run along the edges of the lights, never under them"""
    [m.box((x - .012, y0, z - .012), (x + .012, y1, z + .002), 'trim', (.62, .61, .56), None, 'z+y+y-') for x in np.arange(np.ceil((x0 + .02 - ox) / px) * px + ox, x1 - .02, px)]; [m.box((x0, y - .012, z - .0125), (x1, y + .012, z + .002), 'trim', (.62, .61, .56), None, 'z+x+x-') for y in np.arange(np.ceil((y0 + .02 - oy) / py) * py + oy, y1 - .02, py)]
def ceil(m, x0, x1, y0, y1, z, ox=0., oy=0., seed=1, c=(1., .985, .93), px=.6, py=1.2):
    """board by board between the bars: every one cut from another place of the pattern, a little lighter or darker, a few of them old. Corners 5 cm from the bars, so that the light for the middle is not taken from the shadow of a bar"""
    g = R_(seed); cut = lambda a, b, o, p: [a, *[q for q in np.arange(np.ceil((a + .02 - o) / p) * p + o, b - .02, p)], b]; xs, ys = cut(x0, x1, ox, px), cut(y0, y1, oy, py); P, U, C, I = [], [], [], []; k = 0; m.panel((x0, y0, z + .03), Y * (y1 - y0), X * (x1 - x0), 'dark')
    for xa, xb in zip(xs, xs[1:]):
        for ya, yb in zip(ys, ys[1:]):
            r = lambda a, b: np.array([a + .0125, a + .05, b - .05, b - .0125]) if b - a > .12 else np.linspace(a + .0125, b - .0125, 4); X_, Y_ = np.meshgrid(r(xa, xb), r(ya, yb)); X_, Y_ = X_.ravel(), Y_.ravel(); h = z + g.normal(0, .0007, 3) @ np.stack([np.ones(16), (X_ - xa) / px, (Y_ - ya) / py]); t = g.random(); q = np.array(c) * (1 + g.normal(0, .03)) * ((1, .93, .78) if t < .035 else (1.05, 1.06, 1.07) if t < .07 else (1, 1, 1))
            u = g.random(2) * 1.2; P.append(np.stack([X_, Y_, h], 1)); U.append(np.stack([u[0] + Y_ - ya, u[1] + X_ - xa], 1)); C.append(np.tile(q, (16, 1))); a = k + (np.arange(3)[:, None] * 4 + np.arange(3)).ravel(); I += [np.stack([a, a + 5, a + 1], 1), np.stack([a, a + 4, a + 5], 1)]; k += 16
    m.raw(np.concatenate(P), -Z, np.concatenate(U), np.concatenate(I), 'tile', np.concatenate(C)); m.box((x0, y0 - .012, z - .0125), (x1, y0 + .012, z + .002), 'trim', (.62, .61, .56), None, 'z+x+x-'); [m.box((a, y0, z - .012), (b, y1, z + .002), 'trim', (.62, .61, .56), None, 'z+y+y-') for a, b in ((x0, x0 + .02), (x1 - .02, x1))]; return m
def morph(L=40., H=3.):
    m = Mesh(); LP, FU = [], []; g = R_(44); lane(m, 0, 15.); carpet_edge(m, 11., L, X3); dashes(m, (0, 13.6, .127), (0, L, .127), mat='lined'); lane(m, 6., 17., H, -1); m.panel((-X3, 17., H), Y * 6., X * 2 * X3, 'slab', (1.5, 1.46, 1.28), .5); ceil(m, -X3, X3, 23., L, H, .3, 33.4, 71); tbars(m, -X3, X3, 23., L, H, .3, 33.4)
    for sd in (-1, 1):
        q, l = fronts(17., 60 + sd, H, 0., mirror=False); F = aff(X, Y, Z, (-X3, 6., 0)) if sd < 0 else aff(-X, -Y, Z, (X3, 23., 0)); m.add(q, F); LP += [(F[:3, :3] @ p + F[:3, 3], a, c) for p, a, c in l]
        wall(m, (-X3, 23., 0) if sd < 0 else (X3, L, 0), Y if sd < 0 else -Y, L - 23., H, [], 'town', (1, 1, 1)); a, b = sorted((sd * X3, sd * (X3 - .025))); m.box((a, 23., .12), (b, L, .27), 'trim', (.80, .74, .56), 1.)
        if sd < 0: m.panel((-X3 + .02, 27., .125), Y * .95, Z * 2.05, 'door', (.75, .7, .55), None, (2 / 6 + .004, .01, 3 / 6 - .004, .99)); m.panel((-X3 + .02, 31.4, 1.1), Y * 1.0, Z * 1.0, 'shadeoff', (3, 2.7, 1.8), None, cell(2))
    for i, y in enumerate((9.5, 14.5, 19.5, 24.4, 29.2, 34.0)):                                                        # street lamps pressed flat against the ceiling, step by step a ceiling light
        t = i / 5; c = np.array([1., .50, .16]) * (1 - t) + np.array([1., .92, .62]) * t; q = Mesh(); s = -1 if i % 2 else 1; r = (1 - t) ** 1.5
        if t < .75: q.tube([(s * (X3 - .1), 0, 0), (s * 1.2, 0, 0), (0, 0, 0)], .06, 'galv', 10); m.add(q, mat(None, (0, y, H - .02), np.array([1, 1, .25])))
        fixture(m, 0 if t > .3 else -s * .2, y, H - .02 * (1 - t), .34 + .26 * t, .7 + .5 * t, tuple(c * (.55 + .45 * t)))
    return m, LP, FU
def level0(L=60., H=2.7):
    m = Mesh(); g = R_(55); XE = 15.; Y0 = 8.
    m.panel((-X3, 0, .125), X * 2 * X3, Y * Y0, 'carpet', (1, 1, 1), .5); m.panel((-XE, Y0, .125), X * 2 * XE, Y * (L - Y0), 'carpet', (1, 1, 1), .6); dashes(m, (0, 0, .127), (0, 34., .127), mat='lined'); ceil(m, -X3, X3, 0., Y0, H, 0., 0., 72); m.panel((-X3, 0, H), X * 2 * X3, Z * .32, 'town', (1, 1, 1)); ceil(m, -XE, XE, Y0, L, H, 0., 0., 73); tbars(m, -X3, X3, 0., Y0, H); tbars(m, -XE, XE, Y0, L, H)
    def part(x0, y0, x1, y1):                                                                                         # a wall as a box, papered, with a skirting board
        for o, u, w in (((x0, y0, 0), X, x1 - x0), ((x1, y0, 0), Y, y1 - y0), ((x1, y1, 0), -X, x1 - x0), ((x0, y1, 0), -Y, y1 - y0)): wall(m, o, u, w, H, [], 'town', (1, 1, 1)); n = np.cross(u, Z); a = v3(*o); b = a + v3(*u) * w + n * .02; lo, hi = np.minimum(a, b), np.maximum(a, b); m.box((lo[0], lo[1], .12), (hi[0], hi[1], .25), 'trim', (.82, .76, .58), .8)
    for b in ((-X3 - .3, 0, -X3, Y0), (X3, 0, X3 + .3, Y0), (-XE, Y0 - .3, -X3 - .3, Y0), (X3 + .3, Y0 - .3, XE, Y0), (-XE - .3, Y0 - .3, -XE, L), (XE, Y0 - .3, XE + .3, L), (-XE - .3, L, XE + .3, L + .3),
              (-3.4, 34., 3.4, 34.3), (-9.6, 15., -6.2, 15.3), (-6.5, 15.3, -6.2, 22.), (6.4, 12.5, 6.7, 20.), (6.7, 19.7, 11., 20.), (-11.2, 27., -4.6, 27.3), (4.8, 25.5, 5.1, 31.), (9.2, 27., 15., 27.3), (-15., 36., -8., 36.3), (6.5, 38., 6.8, 47.), (-4.5, 42., 2., 42.3), (-10., 46., -9.7, 54.), (1., 50., 9., 50.3), (3.0, 14.6, 3.5, 15.1), (-3.5, 22.6, -3.0, 23.1), (3., 28.4, 3.5, 28.9), (11., 33., 11.5, 33.5), (-12., 20., -11.5, 20.5)): part(*b)
    for i, x in enumerate(np.arange(-13.5, 14, 3.0)):
        for j, y in enumerate(np.arange(1.8 if abs(x) < 4 else 9.0, L - 1, 3.6)):
            if abs(x) > 4 and y < Y0: continue
            fixture(m, x, y, H, .6, 1.2, (1., .92, .62), g.random() > .13)
    return m, [], []
def sign(k):
    """corner post with the name of the street: the seventh one is where the counting ends"""
    m = Mesh(); m.tube([(0, 0, 0), (0, 0, 2.92)], .03, 'galv', 8); m.lathe([(.0, .06), (.036, .04), (.036, 0)], 'galv', 8, (0, 0, 2.90)); u0, v0 = k % 2 * .5, 1 - (k // 2 * 512) / 2048.; uv = (u0, v0 - 332 / 2048, u0 + .5, v0)
    m.box((-.43, -.012, 2.60), (.43, .012, 2.88), 'galv'); m.panel((-.43, -.0135, 2.60), X * .86, Z * .28, 'sign', (1, 1, 1), None, uv); m.panel((.43, .0135, 2.60), -X * .86, Z * .28, 'sign', (1, 1, 1), None, uv); return m, [], []
SIGNS = {f'sign{k + 1}': functools.partial(sign, k) for k in range(7)}
def end():
    """the pressed street and Level 0 in one piece, so that they light each other"""
    m, LP, FU = morph(); m.add(level0()[0], aff(X, Y, Z, (0, 40., 0))); return m, LP, FU
JOBS2 = dict(cube=cube, arcade=arcade, morph=end, **SIGNS)
if __name__ == '__main__':
    for n in sys.argv[1:]: t = time.time(); m, LP, FU = JOBS2[n](); save(n, m, LP, FU); print(n, m.tris, 'triangles', len(LP), 'lamps', round(time.time() - t, 1), 's', flush=True)
