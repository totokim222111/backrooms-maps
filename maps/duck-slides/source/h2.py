"""python h2.py    the knot of slides. A hall 124 x 92 x 52 m full of pipes of three sizes"""
from scene import *
X, Y, ZT = 62., 46., 52.; BX, BY, BD = 47., 35., -4.6; DECK = .42; CW = 2.6
COLS = [(x, y) for x in (-36., -12., 12., 36.) for y in (-24., 0., 24.)]; SKY = [(x, y) for x in np.arange(-48, 49, 16.) for y in (-33., -11., 11., 33.)]; SW = (11., 14.)
# our own ride: out of the wall, then an open trough all the way down
J_, Js = Q.curve([(-100, -22, 53.2), (-90, -21, 52.2), (-80, -19, 51.0), (-70, -16, 49.6), (-62, -13, 48.2), (-54, -9, 46.6), (-45, -4.5, 44.6), (-36, 6, 42.2), (-28.5, 16, 39.8), (-21.5, 26, 37.4), (-10, 31.5, 35.2), (3, 32.8, 33.2), (14.5, 30.5, 31.4), (20.5, 22, 29.8), (19.5, 11.5, 28.2), (9.5, 5.6, 26.2), (-2, 2.6, 24.6), (-9.5, -5.6, 23.0), (-19, -12, 21.4), (-22.5, -21, 19.4), (-14, -31.5, 16.8), (0, -33.5, 14.6), (15, -30.5, 12.2), (27, -20, 9.8), (30, -7, 7.6), (24, 4.5, 5.6), (13, 9.6, 3.6), (4, 11.4, 2.0), (-2.5, 12.0, 1.18), (-6.5, 12.0, 1.02)], .3)
JW = float(Js[np.argmin(abs(J_[:, 0] + X))]); JO = JW + 4.5                                    # where the wall is, where the pipe opens
OUT_, OUTs = Q.curve([(-46.6, 6., .42), (-48.4, 6., .40), (-53, 5.4, .34), (-59, 3.6, .2), (-65, .4, -.4), (-71, -4, -1.6), (-76, -10, -3.2), (-79, -17, -5.), (-79, -25, -7.)], .25); OW = float(OUTs[np.argmin(abs(OUT_[:, 0] + X))])
def ghostline():
    """a red pipe that runs beside us for a while; something is in it. looked for until it touches nothing"""
    F = Q.frames(J_, bank=.2); H = unit(F[2] * [1, 1, 0]); g = np.random.default_rng(3); best = (-9, None); tj = cKDTree(J_)
    for _ in range(2600):
        sd = g.choice([-1, 1]) * g.uniform(4.2, 6.2); dz = g.uniform(.6, 2.6); a, b = np.searchsorted(Js, [JO + g.uniform(26, 70), JO + g.uniform(100, 175)]); k = np.arange(a, b, 16); P = J_[k] + H[k] * sd + vec(0, 0, dz); d0, d1 = unit((P[0] - P[1]) * [1, 1, 0]), unit((P[-1] - P[-2]) * [1, 1, 0]); w = g.normal(0, 3, (2, 3)); lead = [P[0] + d0 * 15 + w[0] * [1, 1, .2] + vec(0, 0, 6.), P[0] + d0 * 7 + vec(0, 0, 2.6)]; z = P[-1][2]; end = np.array([-15.5, 22.6, 1.72]); m = [P[-1] + d1 * 6 + vec(0, 0, -2.4), (P[-1] * .55 + end * .45) + w[1] * [2.6, 2.6, .5], end + [g.uniform(-12, -5), g.uniform(-7, 5), 1.7], end + [-3.6, 0, .25], end]
        G, s = Q.curve(np.vstack([lead, P, m]), .3); c = min(np.maximum(np.abs(G[:, 0] - x), np.abs(G[:, 1] - y)).min() - CW / 2 - .95 for x, y in COLS); c = min(c, tj.query(G)[0].min() - 2.2, (Y - 1.3 - np.abs(G[:, 1]).max()), (ZT - 1. - G[:, 2].max())); bend_ = np.linalg.norm(np.gradient(unit(np.gradient(G, axis=0)), axis=0), axis=1).max() / .3; c -= max(bend_ - .32, 0) * 6
        if c > best[0]: best = (c, (G, s))
    print('ghost pipe clear by', round(best[0], 2)); return best[1]
G_, Gs = ghostline()
WAY = np.vstack([np.linspace(a, b, 12) for a, b in zip([(-3, 12., .8), (-14.5, 14.2, .8), (-14, 15.6, .8), (-18, 14.6, .8), (-29, 10.6, .8), (-42, 6.3, .8)], [(-14.5, 14.2, .8), (-14, 15.6, .8), (-18, 14.6, .8), (-29, 10.6, .8), (-42, 6.3, .8), (-60, 5., .8)])]); SEEN = np.vstack([np.linspace((-14., 15., .9), e, 14) for e in ((-15.5, 22.6, 1.8), (-19.5, 23.5, 2.2), (-12.6, 19.2, 1.4))])
def clear(P, r, taken, gap=.5):
    if cKDTree(WAY).query(P)[0].min() < r + 4.2 or cKDTree(SEEN).query(P)[0].min() < r + 2.6: return False
    for q, s in taken:
        if cKDTree(q).query(P[::2], distance_upper_bound=r + s + gap)[0].min() < r + s + gap: return False
    for x, y in COLS:
        if (np.maximum(np.abs(P[:, 0] - x), np.abs(P[:, 1] - y)) < CW / 2 + r + .3).any(): return False
    return P[:, 2].min() > r + .1 and P[:, 2].max() < ZT - 4.2 - r and (np.abs(P[:, 1]) < Y + 30).all()
def knot(n1=30, n2=9, n4=3):
    """slides that never touch each other: big ones first"""
    g = np.random.default_rng(20); taken = [(J_[::3], 2.1), (G_[::3], 1.0)]; out = []; col = ['red', 'blue', 'yellow', 'white', 'blue', 'red', 'yellow', 'white', 'green']
    for k, r, want in ((4., 3.44, n4), (2., 1.72, n2), (1., .86, n1)):
        got = tries = 0
        while got < want and tries < 14000:
            tries += 1; on = g.random() < .5; c = np.array(COLS[g.integers(len(COLS))]) if on else np.array([g.choice([-46., -24., 0., 24., 46.]), g.choice([-12., 12., -35., 35.])]) + g.uniform(-2, 2, 2); R_ = g.uniform(3.4, 7.5) + r if on else g.uniform(2.6, 8.5) + (0 if k < 3 else 3); turns = g.uniform(.7, 3.2) if k < 3 else g.uniform(.5, 1.2); z0 = g.uniform(14, 41); z1 = g.uniform(3 + 2 * r, max(z0 * .55, 3.5 + 2 * r)); z0 = max(z0, z1 + 5); a0 = g.uniform(0, 6.28); sg = g.choice([-1, 1]); t = np.linspace(0, 1, int(6 + turns * 8)); a = a0 + sg * turns * 6.283 * t; rr = R_ * (1 + .12 * np.sin(t * 5 + a0)); H = np.stack([c[0] + rr * np.cos(a), c[1] + rr * np.sin(a), z0 + (z1 - z0) * t], 1)
            d0 = unit(H[0] - H[1]); d1 = unit((H[-1] - H[-2]) * [1, 1, .3]); sy = np.sign(H[0][1] + 40 * d0[1]) or 1; w0 = np.array([H[0][0] + d0[0] * 9, H[0][1] + d0[1] * 9, z0 + 1.5]); e0 = np.array([w0[0] + d0[0] * 5, sy * (Y + 5), z0 + 4.5]); q1 = H[-1] + d1 * [8, 8, 0]; end = np.array([np.clip(q1[0] + d1[0] * 10, -BX + 4, BX - 4), np.clip(q1[1] + d1[1] * 10, -BY + 4, BY - 4), r + .28]); mid = (q1 + end) / 2; mid[2] = (z1 + r) * .42 + .3
            try: P, s = Q.curve(np.vstack([e0, w0, H, mid, end]), .35 * k)
            except Exception: continue
            if len(P) < 30 or np.linalg.norm(np.gradient(unit(np.gradient(P, axis=0)), axis=0), axis=1).max() / (.35 * k) > .36 / k ** .6: continue
            if not clear(P, r, taken, .35 * k): continue
            taken.append((P[::3], r)); out.append((P, s, k, r, col[len(out) % len(col)])); got += 1
        print('pipes', k, got, tries)
    return out, taken
def column(x, y, w=CW, z0=BD, z1=ZT, st=.42):
    """a tiled pillar with rounded corners; the coordinates of its tiles run round it"""
    c = .22; n = 5; pts = []; h = w / 2 - c
    for i, (a, b) in enumerate(((1, 1), (-1, 1), (-1, -1), (1, -1))): t = np.linspace(i * np.pi / 2, (i + 1) * np.pi / 2, n); pts += [(a * h + c * np.cos(q), b * h + c * np.sin(q)) for q in t]
    p = np.array(pts + pts[:1]); q = [p[0]]; [q.extend(np.linspace(a, b, max(int(np.ceil(np.linalg.norm(b - a) / st)), 1) + 1)[1:]) for a, b in zip(p[:-1], p[1:])]; q = np.array(q); L = np.r_[0, np.cumsum(np.linalg.norm(np.diff(q, axis=0), axis=1))]; L = L / L[-1] * round(L[-1] / .15) * .15; z = np.linspace(z0, z1, int((z1 - z0) / st) + 1); A, B = np.meshgrid(np.arange(len(q)), z, indexing='ij'); P = np.stack([q[A, 0], q[A, 1], B], -1); C = np.ones(A.shape + (4,)); C[..., 3] = 0; band = (B > .0) & (B < .95) if False else np.zeros(A.shape, bool); C[band, :3] = (.10, .30, .62); m = surf(P, 'tileuv', C, np.stack([L[A].ravel(), B.ravel()], 1)); return turn(m, (x, y, 0))
def build():
    h = Hall('h2', 6., age=.5, fog=[.0016, 1., 9., 900.], key=.23); h.table['tile'] = ('board', .30, (.84, .85, .835), .075, .020, 1.); h.table['tileuv'] = ('board', .30, (.84, .85, .835), .075, .020, 1.); h.table['deck'] = ('board', .20, (.72, .70, .645), .30, .04, .9); h.table['plaster'] = ('fine', 9., (1.20, 1.20, 1.18), .6, 0, .2)
    h.par['water'] = dict(loss=[.13, .021, .016], back=[.0016, .0125, .0140], lamp=.45, caus=[2.0, 1., .45, .85], wave=[1.1, 1.0, .018, 3.4]); st = .62; pipes, taken = knot(); G = []
    # the shell. walls lose the pieces the pipes go through
    W = [plane((-X, -Y, BD), (0, 2 * Y, 0), (0, 0, ZT - BD), 'tile', st), plane((X, -Y, BD), (0, 0, ZT - BD), (0, 2 * Y, 0), 'tile', st), plane((-X, -Y, BD), (0, 0, ZT - BD), (2 * X, 0, 0), 'tile', st), plane((-X, Y, BD), (2 * X, 0, 0), (0, 0, ZT - BD), 'tile', st)]
    for i, m in enumerate(W):
        m = cut(m, J_, 1.30); m = cut(m, OUT_, 1.35)
        for P, s, k, r, c in pipes: m = cut(m, P, r + .22 * k)
        W[i] = m
    G += W
    for a in (.8, 7.2, 20.8, 34.4): G += [plane((-X + .02, -Y, a), (0, 2 * Y, 0), (0, 0, .6), 'tile', st, (.10, .30, .62, 0)), plane((X - .02, -Y, a), (0, 0, .6), (0, 2 * Y, 0), 'tile', st, (.10, .30, .62, 0)), plane((-X, -Y + .02, a), (0, 0, .6), (2 * X, 0, 0), 'tile', st, (.10, .30, .62, 0)), plane((-X, Y - .02, a), (2 * X, 0, 0), (0, 0, .6), 'tile', st, (.10, .30, .62, 0))]
    b = inner((-BX, -BY, BD), (BX, BY, DECK), 'tile', st, '+z'); b[1] = cut(b[1], OUT_, 1.35); G += [tint(m, (.80, .93, .95)) for m in b]
    for x in np.arange(-40, 41, 10.): G.append(plane((x - .9, -BY + 3, BD + .01), (1.8, 0, 0), (0, 2 * BY - 6, 0), 'tile', st, (.12, .34, .62, 0)))
    e = .02; G += [plane((-BX + e, -BY, -.3), (0, 2 * BY, 0), (0, 0, .6), 'tile', st, (.10, .30, .62, 0)), plane((BX - e, -BY, -.3), (0, 0, .6), (0, 2 * BY, 0), 'tile', st, (.10, .30, .62, 0)), plane((-BX, -BY + e, -.3), (0, 0, .6), (2 * BX, 0, 0), 'tile', st, (.10, .30, .62, 0)), plane((-BX, BY - e, -.3), (2 * BX, 0, 0), (0, 0, .6), 'tile', st, (.10, .30, .62, 0))]; G[-4] = cut(G[-4], OUT_, 1.40)
    for lo, hi in (((-X, -Y), (-BX, Y)), ((BX, -Y), (X, Y)), ((-BX, -Y), (BX, -BY)), ((-BX, BY), (BX, Y))): G += deckcut(lo, hi, DECK, 'deck', st, OUT_, .872, (1, 1, 1, .8))
    for lo, hi in (((-BX - .9, -BY - .9), (-BX + .10, BY + .9)), ((BX - .10, -BY - .9), (BX + .9, BY + .9)), ((-BX, -BY - .9), (BX, -BY + .10)), ((-BX, BY - .10), (BX, BY + .9))): G.append(cut(rbox((*lo, DECK - .3), (*hi, DECK + .10), 'plastic', .09, .2, 3, (.93, .94, .92, 0), '-z'), OUT_, .95))
    G += [column(x, y) for x, y in COLS]
    # roof: a lattice of wells under glass
    xs = sorted({-X, X, *[x + s * SW[0] / 2 for x, _ in SKY for s in (-1, 1)]}); ys = sorted({-Y, Y, *[y + s * SW[1] / 2 for _, y in SKY for s in (-1, 1)]}); inside = lambda x, y: any(abs(x - a) < SW[0] / 2 and abs(y - b_) < SW[1] / 2 for a, b_ in SKY)
    for x0, x1 in zip(xs[:-1], xs[1:]):
        for y0, y1 in zip(ys[:-1], ys[1:]):
            if not inside((x0 + x1) / 2, (y0 + y1) / 2): G.append(plane((x0, y0, ZT), (0, y1 - y0, 0), (x1 - x0, 0, 0), 'plaster', st))
    glass = []
    for x, y in SKY:
        lo, hi = (x - SW[0] / 2, y - SW[1] / 2), (x + SW[0] / 2, y + SW[1] / 2); G += inner((*lo, ZT), (*hi, ZT + 2.6), 'plaster', st, '-z +z'); glass.append(plane((*lo, ZT + 2.2), (0, SW[1], 0), (SW[0], 0, 0), 'emit', 1.))
        G += [rbox((q - .07, lo[1], ZT + 1.8), (q + .07, hi[1], ZT + 2.15), 'steel', .02, 2., 1, (.9, .92, .95, 0)) for q in np.linspace(lo[0], hi[0], 6)] + [rbox((lo[0], q - .07, ZT + 1.82), (hi[0], q + .07, ZT + 2.12), 'steel', .02, 2., 1, (.9, .92, .95, 0)) for q in np.linspace(lo[1], hi[1], 7)]; h.lamp('g0', 'AREA', (x, y, ZT + 1.75), 5.4, (.88, .96, 1.), (SW[0] * .96, SW[1] * .96))
    for x in np.arange(-56, 57, 16.):                                                       # trusses
        G += [tube(np.array([(x, -Y, ZT - 1.0), (x, Y, ZT - 1.0)]), .13, 'steel', 10, (.92, .93, .95, 0)), tube(np.array([(x, -Y, ZT - 3.2), (x, Y, ZT - 3.2)]), .13, 'steel', 10, (.92, .93, .95, 0))]; q = np.arange(-Y, Y + .1, 2.3); G += [tube(np.array([(x, a, ZT - (1.0 if i % 2 else 3.2)), (x, c, ZT - (3.2 if i % 2 else 1.0))]), .06, 'steel', 6, (.92, .93, .95, 0)) for i, (a, c) in enumerate(zip(q[:-1], q[1:]))]
    h.add('room', G, chunk=26.); h.add('skyglass', lamp(join(glass), (.90, .97, 1.), 1.), em=0, k=5.6, noshade=True)
    # slides
    for i, (P, s, k, r, c) in enumerate(pipes):
        F = Q.frames(P, bank=.3); h.add(f'pipe{i}', Q.pipe(P, s, F, r, COL[c], k, na=[0, 22, 26, 0, 40][int(k)], caps=(False, True)))
        for j in range(int(18 * k / (.35 * k)), len(P) - 8, int(17 * k ** .3 / (.35 * k))):
            a = P[j] - F[1][j] * r; line = np.array([[a[0], a[1], z] for z in np.linspace(0, a[2] - 1.2 * k, 12)])
            if a[2] > 2.5 * k and abs(a[0]) < X - 2 and abs(a[1]) < Y - 2 and all(cKDTree(q).query(line)[0].min() > s_ + .25 * k + .2 for q, s_ in taken if s_ != r or cKDTree(q).query(P[j])[0] > 1.) and (t := Q.rest(P, F, j, r, BD if abs(a[0]) < BX and abs(a[1]) < BY else DECK, k)) is not None: h.add('posts', t)
    F = Q.frames(J_, bank=.45, v=9.); a = int(np.searchsorted(Js, JO)); h.add('mine', Q.pipe(J_[:a + 1], Js[:a + 1], part(F, 0, a + 1), .86, COL['yellow'], 1., caps=(False, True)), link=[JW, -1., 5., 24.]); h.add('mine', Q.chute(J_[a:], Js[a:], part(F, a, None), .86, COL['yellow'], 1., half=1.42, s0=0.), chunk=30.)
    for j in range(a + 40, len(J_) - 10, 44):
        p = J_[j] - F[1][j] * .9; line = np.array([[p[0], p[1], z] for z in np.linspace(0, p[2] - 1.5, 12)])
        if p[2] > 1.5 and all(cKDTree(q).query(line)[0].min() > s_ + .3 for q, s_ in taken[1:]) and (t := Q.rest(J_, F, j, .9, BD)) is not None: h.add('posts', t)
    jw = J_[np.argmin(abs(J_[:, 0] + X))]; jd = unit(vec(*(J_[np.argmin(abs(J_[:, 0] + X)) + 4] - jw))); G_c = [collar((-BX - .02, 6., .42), (1, 0, 0), .885, .62, .07, COL['white'], 'gel'), collar(jw + [.06, 0, 0], (1, 0, 0), .90, .62, .08, COL['yellow'], 'gel')]; h.add('things', G_c); slide(h, 'ghost', G_, Gs, 'red', caps=(True, True), sil=[1.62, .86]); slide(h, 'exit', OUT_, OUTs, 'white', caps=(True, False), link=[OW, 1., 4., 30.])
    # what stands about, much too large
    L = Q.lounger(); [h.add('things', turn(L, p, a, s=5.6), chunk=0) for p, a in (((-54.6, -26, DECK), 1.5), ((-54.4, 21, DECK), 1.66), ((54.6, 17, DECK), -1.5), ((54.5, -14, DECK), -1.7), ((-20, 40.6, DECK), .1), ((18, -40.6, DECK), 3.1))]; lad = Q.ladder(1.0); [h.add('things', turn(lad, p, a, s=5.)) for p, a in (((-BX, -12, DECK), np.pi), ((BX, 22, DECK), 0.), ((8, BY, DECK), np.pi / 2))]
    [h.add('things', q) for q in (turn(Q.plate(.34, 0), (-X, 30, 10.5), s=16.), turn(Q.plate(.34, 1), (X, -6, 11.), np.pi, s=16.), turn(Q.plate(.34, 2), (-10, Y, 13.), -np.pi / 2, s=14.), turn(Q.buoy(), (-X, -6, 13.0), s=9.), turn(Q.buoy(), (X, 26, 12.0), np.pi, s=9.))]
    for s_, (x, y, n) in enumerate([(-BX, y, (1, 0)) for y in np.arange(-28, 29, 14.)] + [(BX, y, (-1, 0)) for y in np.arange(-28, 29, 14.)] + [(x, -BY, (0, 1)) for x in np.arange(-35, 36, 14.)] + [(x, BY, (0, -1)) for x in np.arange(-35, 36, 14.)]):
        p = np.array([x + n[0] * .1, y + n[1] * .1, -2.2]); h.lamp('g1', 'SPOT', p + np.array([*n, 0]) * .4, 22., (.62, .95, 1.), aim=(*n, 0), r=.4, cone=2.7); a = np.arctan2(n[1], n[0]); h.add('poollamp', turn(turn(lamp(turn(lathe([(.62, 0), (.55, .1), (.004, .16)], 'emit', 32), s=1.), (.75, .97, 1.), 1.), ry=np.pi / 2), p - np.array([*n, 0]) * .1, a), em=1, k=16.); h.add('ring', turn(turn(lathe([(.85, 0), (.85, .1), (.66, .2), (.62, .05)], 'steel', 32), ry=np.pi / 2), p - np.array([*n, 0]) * .1, a))
    h.par['sun'] = dict(dir=unit(vec(.42, .30, .86)).tolist(), e=[9.5, 8.8, 7.6], at=[0, 0, 22], half=84., deep=90., soft=.0016, air=.30)
    ducky(h, (-15.5, 22.6, 0), 1.62, -.4, dyn=1, scum=.4, dust=.15); myraft(h, (-6, 12, 0)); lid(h, OUT_); h.pool((-BX - .05, -BY - .05, BD - .3), (BX + .05, BY + .05, 0)); h.air((-X, -Y, BD), (X, Y, ZT), 4.2); h.write()
if __name__ == '__main__': build()
