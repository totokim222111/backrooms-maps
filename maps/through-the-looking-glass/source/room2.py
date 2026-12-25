"""room 2: clocks. A street of clocks as tall as houses; every one of them runs back"""
from make import *
from bays import bay, sign, hangclock, GAS, FLU
def build():
    R = Room(2); bay(R, 2, 'B'); X0, Y0, Y1, HH = 6.3, 4.5, 43.2, 16.2; m = Mesh(); g = np.random.default_rng(4); R.par.update(amb=(.055, .050, .050), air=.010, haze=(.030, .030, .034), beam=0.)
    m.panel((-X0, Y0, 0), (2 * X0, 0, 0), (0, Y1 - Y0, 0), 'chess', step=.6, uv=(0, 0, 2 * X0, Y1 - Y0)); m.panel((-X0, Y1, HH), (2 * X0, 0, 0), (0, Y0 - Y1, 0), 'ceil', step=1.2, uv=(0, 0, X0, (Y1 - Y0) / 2))
    for x in np.arange(-X0 + .3, X0 + .01, 1.2): m.box((x - .02, Y0, HH - .012), (x + .02, Y1, HH), 'grid', drop='z+')
    for y in np.arange(Y0, Y1 + .01, 1.2): m.box((-X0, y - .02, HH - .0121), (X0, y + .02, HH), 'grid', drop='z+')
    wallh(m, (X0, Y0, 0), (-2 * X0, 0, 0), (0, 0, HH), [(X0 - 2.7, -1, X0 + 2.7, H)], 'brick', .6); wallh(m, (-X0, Y1, 0), (2 * X0, 0, 0), (0, 0, HH), [(X0 - 2.7, -1, X0 + 2.7, H)], 'mahog', .6, c=(.8, .8, .8)); m.panel((-X0, Y0, 0), (0, Y1 - Y0, 0), (0, 0, HH), 'brick', step=.8); m.panel((X0, Y1, 0), (0, Y0 - Y1, 0), (0, 0, HH), 'brick', step=.8)
    for y, sg in ((Y0, 1), (Y1, -1)):                                             # stone frame round the two openings
        for x in (-3.0, 3.0): m.bev((x - .30, min(y, y + sg * .22), 0), (x + .30, max(y, y + sg * .22), H + .02), 'stone', .02)
        m.bev((-3.45, min(y, y + sg * .30), H), (3.45, max(y, y + sg * .30), H + .42), 'stone', .03)
    # the houses
    n = 11; st = (Y1 - Y0 - 1.6) / n
    for sx in (-1, 1):
        for i in range(n): k = g.uniform(4.6, 5.35); y = Y0 + .8 + (i + .5) * st; R.house(sx * (X0 - .15 * k - .02), y, 90 if sx < 0 else -90, k, n=f'clockhouse{g.integers(4)}', ph=g.uniform(0, 6.28), t0=g.uniform(0, 43200))
    # the great dial over the way out
    c = np.array([0, Y1 - .55, 9.2]); r = 4.3; q = Mesh(); q.lathe([(r * 1.00, .10), (r * 1.09, .16), (r * 1.12, .04), (r * 1.12, -.50)], 'brass', 128); q.lathe([(r * 1.15, -.1), (r * 1.20, .0), (r * 1.20, -.55)], 'mahog', 128); q.disc((0, 0, .02), r * 1.01, 'dial', 128, uv01=True); q.disc((0, 0, -.10), r * 1.2, 'mahog', 128, r0=r * 1.0); m.add(q, mat(None, c) @ rot(90, 'x'))
    R.clock(T(0, Y1 - .72, 9.2), r * .92, sec=True, t0=30000.); R.rect((0, Y1 - .78, 9.2), (3.6, 0, 0), (0, 0, 3.6), (1., .84, .52), 1.5)
    R.add(m)
    for i, y in enumerate((8.1, 14.4, 20.7, 27.0, 33.3, 39.6)):
        for sx in (-1, 1): R.at('post', sx * 3.15, y); R.ball((sx * 3.15, y, 3.05), .175, GAS, 9.)
    for x, y, z, L, ph in ((-1.7, 12.6, 16.2, 6.6, 0.), (1.9, 18.0, 16.2, 8.4, 2.), (-1.4, 24.3, 16.2, 7.6, 4.), (2.0, 30.0, 16.2, 6.4, 1.), (-2.0, 35.4, 16.2, 8.2, 3.)):
        R.pend(T(x, y, z), L, ph=ph, mesh='watch', amp=.10, k=2.6); R.loose.append(('chain', R.G @ T(x, y, z), L))
    sign(R, 'HALL OF CLOCKS', 3.4, (0, 7.6, 5.3), True, 'sign', 'iron', chain=HH, th=.03); hangclock(R, 0, 22.5, 6.6, .75, top=HH)
    for i in range(7): R.at('pawns_w', -1.35 + .9 * (i % 4 > 1) * 0 + (2.7 if i % 2 else 0), 10.35 + i * 4.5, 0, 0, 1.05)
    for x, y, a in ((-3.7, 17.6, 80), (3.7, 24., -80), (-3.7, 30.2, 95)): b = Mesh(); b.bev((-.8, -.22, .42), (.8, .22, .47), 'mahog', .012); b.bev((-.8, .20, .60), (.8, .24, .86), 'mahog', .012); [b.box((x_ - .025, -.18, 0), (x_ + .025, .24, .42), 'iron') for x_ in (-.62, .62)]; R.add(b, rot(a, 'z', (x, y, 0)))
    R.frame(T(0, Y1 + BD, 0)); bay(R, 3, 'A'); R.frame(); R.E = T(0, Y1 + BD, 0); return R
