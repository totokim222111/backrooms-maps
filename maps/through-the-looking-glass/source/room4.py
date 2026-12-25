"""room 4: shadows. A chess hall under one swinging lamp. What the lamp cannot reach is bright, what it lights is dark"""
from make import *
from bays import bay, sign, GAS
BOARD = [('rook', 'w', 1, 0), ('knight', 'w', 0, 2), ('bishop', 'w', 2, 1), ('queen', 'w', 3, 4), ('king', 'w', 6, 1), ('pawn', 'w', 0, 4), ('pawn', 'w', 1, 3), ('pawn', 'w', 2, 5), ('pawn', 'w', 3, 2), ('pawn', 'w', 6, 3), ('pawn', 'w', 7, 5), ('pawn', 'w', 8, 2), ('bishop', 'w', 8, 5), ('knight', 'w', 7, 3), ('rook', 'w', 9, 1),
         ('rook', 'r', 0, 9), ('knight', 'r', 2, 8), ('bishop', 'r', 8, 9), ('queen', 'r', 6, 7), ('king', 'r', 3, 10), ('pawn', 'r', 0, 7), ('pawn', 'r', 1, 8), ('pawn', 'r', 2, 7), ('pawn', 'r', 3, 6), ('pawn', 'r', 6, 9), ('pawn', 'r', 7, 7), ('pawn', 'r', 8, 7), ('pawn', 'r', 9, 8), ('knight', 'r', 7, 10), ('rook', 'r', 9, 10), ('bishop', 'r', 1, 10)]
def build():
    R = Room(4); bay(R, 4, 'B'); X0, Y0, Y1, HH, q = 13.5, 4.5, 36.9, 15.3, 2.7; m = Mesh(); g = np.random.default_rng(2); R.par.update(shadow=(.03, 1.), amb=(.050, .050, .058), air=.008, haze=(.006, .006, .008), beam=2.3)
    m.panel((-X0, Y0, 0), (2 * X0, 0, 0), (0, Y1 - Y0, 0), 'chess', step=.45, uv=(0, 0, 2 * X0 / 3, (Y1 - Y0) / 3)); m.panel((-X0, Y1, HH), (2 * X0, 0, 0), (0, Y0 - Y1, 0), 'plaster', step=.9)
    for y in np.arange(Y0 + 2.7, Y1, 5.4): m.bev((-X0, y - .25, HH - .75), (X0, y + .25, HH + .02), 'mahog', .04, (.9, .9, .9))
    for x in (-8.1, -2.7, 2.7, 8.1): m.bev((x - .20, Y0, HH - .55), (x + .20, Y1, HH + .02), 'mahog', .03, (.9, .9, .9))
    hs = (X0 - 2.7, -1, X0 + 2.7, H)
    for o, a, ho in (((X0, Y0, 0), (-2 * X0, 0, 0), [hs]), ((-X0, Y1, 0), (2 * X0, 0, 0), [hs]), ((-X0, Y0, 0), (0, Y1 - Y0, 0), []), ((X0, Y1, 0), (0, Y0 - Y1, 0), [])): wallh(m, o, a, (0, 0, HH), ho, 'plaster', .7, (1.1, 1.05, .95))
    for o, a in (((-X0, Y0, 0), (0, Y1 - Y0, 0)), ((X0, Y1, 0), (0, Y0 - Y1, 0)), ((X0, Y0, 0), (-(X0 - 2.7), 0, 0)), ((-2.7, Y0, 0), (-(X0 - 2.7), 0, 0)), ((-X0, Y1, 0), (X0 - 2.7, 0, 0)), ((2.7, Y1, 0), (X0 - 2.7, 0, 0))): b = Mesh(); o = np.add(o, unit(np.cross(a, Z)) * .035); panelling(b, o, a, 4.05, 1.8, c=(1.1, 1.1, 1.1)); mould(b, 'dado', [np.add(o, (0, 0, 4.0)), np.add(np.add(o, a), (0, 0, 4.0))], k=2.6); mould(b, 'skirt', [o, np.add(o, a)], k=2.); m.add(b)
    for y in np.arange(Y0, Y1 + .1, 5.4):                                         # pilasters
        for sx in (-1, 1): x = sx * X0; yy = min(max(y, Y0 + .4), Y1 - .4); m.bev((min(x, x - sx * .45), yy - .40, 0), (max(x, x - sx * .45), yy + .40, HH - .5), 'mahog', .03, (1., 1., 1.)); m.bev((min(x, x - sx * .60), yy - .52, 0), (max(x, x - sx * .60), yy + .52, .9), 'mahog', .04); m.bev((min(x, x - sx * .62), yy - .54, HH - 1.3), (max(x, x - sx * .62), yy + .54, HH - .72), 'mahog', .05)
    for y, sg in ((Y0, 1), (Y1, -1)):
        for x in (-3.0, 3.0): m.bev((x - .32, min(y, y + sg * .30), 0), (x + .32, max(y, y + sg * .30), H + .05), 'mahog', .03)
        m.bev((-3.5, min(y, y + sg * .40), H + .02), (3.5, max(y, y + sg * .40), H + .52), 'mahog', .04)
    R.add(m)
    for n, c, i, j in BOARD: R.at(f'{n}s_{c}', -X0 + (i + .5) * q, Y0 + (j + .5) * q, 0, {'knight': (55 if i < 5 else 125)}.get(n, 0), {'pawn': 4.6, 'king': 5.4, 'queen': 5.5}.get(n, 5.2))
    L = 9.7; K = 5.4; R.pend(T(0, 20.7, HH - .55), L, ph=0., T_=7.2, mesh='swinglamp', amp=.30, k=K); R.par['lamp'] = len(R.L); R.ball((0, 20.7, HH - .55 - L + .015 * K), .26, (1., .80, .55), 200.)
    R.frame(T(0, Y1 + BD, 0)); bay(R, 5, 'A'); R.frame(); R.E = T(0, Y1 + BD, 0); return R
