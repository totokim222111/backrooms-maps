"""The shell of the station: glazed tiles, vault, platform, track, passage and tunnel mouths. Our half only (x > 0)."""
import bpy, bmesh, math, numpy as np
from st import dim, kit as K
from st.dim import *
from st.kit import box, cyl, lathe, tube, arc, extrude, mesh, grid_faces, scatter, COL
g = np.random.default_rng(4)
Q_ = {}                                                             # materials by name, filled by build.materials()
_i = np.argsort(dim._P[:, 1]); _PZ, _PXz = dim._P[_i, 1], dim._P[_i, 0]  # z -> x
HOLES = [(12.1, 1.1, .34), (36.2, .7, .5), (27.6, 2.6, .2), (48.8, 1.5, .4), (50.6, .5, .6)]

def tiles(name, C, U, V, N, A, B, mat, wallst=None, kind=None, jitter=1.):
    """bevelled glazed tiles. C centres, U/V unit axes, N normals, half sizes A (along U) and B (along V)."""
    n = len(C); tl = np.radians(.62) * jitter; du, dv = g.normal(0, tl, n), g.normal(0, tl, n); rl = g.normal(0, .0035, n) * jitter
    unit = lambda a: a / np.linalg.norm(a, axis=1)[:, None]; dot = lambda a, b: (a * b).sum(1)[:, None]
    N2 = unit(N + U * du[:, None] + V * dv[:, None]); U2 = U + V * rl[:, None]; U2 = unit(U2 - N2 * dot(U2, N2)); V2 = np.cross(N2, U2); V2 = V2 * np.sign(dot(V2, V))
    C = C + N * (g.normal(0, .00045, n) * jitter)[:, None]
    ins = [0., .0012, .0150, .0182]; hh = [-.0055, .0004, .0060, .0066]; sl = math.atan2(.0056, .0138); P, W = [], []
    for k in range(4):
        a, b = A - ins[k], B - ins[k]; e = .0018 if k else .0012
        P.append(np.array([(a, -b + e), (a, b - e), (a - e, b), (-a + e, b), (-a, b - e), (-a, -b + e), (-a + e, -b), (a - e, -b)]))
        s = [math.pi / 2 * .9, sl * 1.5, sl, 0.][k]
        d = np.array([(1, 0), (1, 0), (0, 1), (0, 1), (-1, 0), (-1, 0), (0, -1), (0, -1)]) * math.sin(s); W.append(np.concatenate([d, np.full((8, 1), math.cos(s))], 1))
    X = np.concatenate(P); w = np.concatenate(W); h = np.repeat(hh, 8); ax = lambda c: c[None, :, None]
    v = C[:, None] + ax(X[:, 0]) * U2[:, None] + ax(X[:, 1]) * V2[:, None] + ax(h) * N2[:, None]
    nr = ax(w[:, 0]) * U2[:, None] + ax(w[:, 1]) * V2[:, None] + ax(w[:, 2]) * N2[:, None]
    q = np.array([[k * 8 + i, k * 8 + (i + 1) % 8, k * 8 + 8 + (i + 1) % 8, k * 8 + 8 + i] for k in range(3) for i in range(8)]); oc = np.arange(24, 32); off = (np.arange(n) * 32)[:, None, None]
    if (np.cross(U2, V2) * N2).sum(1).mean() < 0: q = q[:, ::-1]; oc = oc[::-1]
    f = [(q[None] + off).reshape(-1, 4), (oc[None, None] + off).reshape(-1, 8)]; kd = np.zeros(n) if kind is None else kind
    at = dict(rnd=np.repeat(g.random((n, 3)), 32, 0), tuv=np.concatenate([np.tile(X / np.array([A, B]), (n, 1)), np.repeat(kd, 32)[:, None]], 1))
    return mesh(name, v.reshape(-1, 3), f, mat, True, uv={'wall': np.repeat(wallst, 32, 0)} if wallst is not None else None, attrs=at, normals=nr.reshape(-1, 3))

def sidewall(mt, mg):
    nr, nc = int((S - .16) / PS), int(L / PY); r, c = [a.ravel() for a in np.meshgrid(np.arange(nr), np.arange(nc), indexing='ij')]
    ps = (S - .16) / nr; s = .16 + (r + .5) * ps; y = (c + .5 + .5 * (r % 2)) * PY; k = y < L - .05; s, y = s[k], y[k]; x, z, tx, tz, nx, nz = vault(s)
    keep = ~opening(y, z, .05)
    for cy, w in POSTERS: keep &= ~((np.abs(y - cy) < w / 2 - .09) & (z > .70) & (z < 2.40))
    hit = np.full(len(y), 9.)
    for ly, ls, a in LEAKS: hit = np.minimum(hit, np.hypot((y - ly) / (.62 * a), (s - ls) / (.42 * a)))
    miss = (hit + g.normal(0, .22, len(y)) < .62) | ((s < .5) & (g.random(len(y)) < .010)) | (g.random(len(y)) < .0009)
    for yy, ss, rr in HOLES: miss |= np.hypot(y - yy, (s - ss) * 1.2) + g.normal(0, .07, len(y)) < rr
    i = keep & ~miss; O = 0 * nx; N = np.stack([nx, O, nz], 1); C = np.stack([x, y, z], 1) + N * .005; U = np.tile([0., 1, 0], (len(y), 1)); V = np.stack([tx, O, tz], 1); print('tiles', int(i.sum()))
    tiles('vault tiles', C[i], U[i], V[i], N[i], .0745, .0372, mt, np.stack([y / L, s / S], 1)[i])
    ys, ss = np.linspace(0, L, int(L / .05) + 1), np.linspace(0, S, int(S / .05) + 1); Y, SS = np.meshgrid(ys, ss, indexing='ij'); x, z, tx, tz, nx, nz = vault(SS); hole = np.zeros_like(Y)
    for ly, ls, a in LEAKS: hole = np.maximum(hole, np.clip(1.8 - np.hypot((Y - ly) / (.62 * a), (SS - ls) / (.42 * a)), 0, 1))
    for yy, s1, rr in HOLES: hole = np.maximum(hole, np.clip((rr + .25 - np.hypot(Y - yy, (SS - s1) * 1.2)) / .2, 0, 1))
    rec = .0015 - .010 * hole * np.clip(g.normal(.6, .35, Y.shape), 0, 1.4); P = np.stack([x + nx * rec, Y, z + nz * rec], -1)
    CY, CS = np.meshgrid((ys[1:] + ys[:-1]) / 2, (ss[1:] + ss[:-1]) / 2, indexing='ij'); ok = ~opening(CY, vault(CS)[1], .02)
    mesh('mortar bed', P.reshape(-1, 3), grid_faces(*Y.shape, ok), mg, True, uv={'wall': np.stack([Y / L, SS / S], -1).reshape(-1, 2)}, attrs=dict(hole=hole.ravel()))

def skirting(m):
    """coved stone skirting in separate lengths."""
    x0 = wall_x(0.); p = [(x0 + .03, .17), (x0 - .012, .165), (x0 - .022, .15), (x0 - .03, .05), (x0 - .05, .022), (x0 - .085, .012), (x0 - .085, -.02), (x0 + .03, -.02)]; y = 0.
    while y < L - .01:
        n = min(1.2, L - y); cut = OPEN_W / 2 + .12; a, b = y, y + n
        if a < OPEN_Y + cut and b > OPEN_Y - cut:                                       # trim the length that meets the passage
            if a < OPEN_Y - cut: b = OPEN_Y - cut
            elif b > OPEN_Y + cut: a = OPEN_Y + cut
            else: y += n; continue
        extrude('skirting', p, a + .0015, b - .0015, m, angle=40).location.x = g.normal(0, .0012); y += n

def baked(o):
    """push the object transform into the mesh so world-space materials line up."""
    o.data.transform(K.Matrix.Translation(o.location) @ o.rotation_euler.to_matrix().to_4x4()); o.location = (0, 0, 0); o.rotation_euler = (0, 0, 0); return o

def platform(mf, mc, mt, mw):
    x0, x1 = EDGE + .46, wall_x(0) + .05; X, Y = np.meshgrid(np.linspace(x0, x1, 40), np.linspace(0, L, 700), indexing='ij'); mesh('platform', np.stack([X, Y, 0 * X], -1).reshape(-1, 3), grid_faces(40, 700), mf, True)
    for y in np.arange(0, L, 1.): baked(box('edge stone', (.50, .994, .12), (EDGE + .205, y + .5, -.0605 + g.normal(0, .0009)), mc, .009, (g.normal(0, .0011), g.normal(0, .0016), 0), 3, g.random()))
    ny = int(L / .42)
    for k in range(ny): baked(box('tactile pad', (.40, .414, .010), (EDGE + .68, (k + .5) * .42, -.0015 + g.normal(0, .0004)), mt, .002, (g.normal(0, .0015), g.normal(0, .0015), 0), 2, g.random()))
    a = np.linspace(0, 2 * np.pi, 12, endpoint=False); dv = np.concatenate([np.stack([r * np.cos(a), r * np.sin(a), np.full(12, h)], 1) for r, h in [(.0125, 0.), (.0117, .0030), (.0092, .0046), (.005, .0052)]])
    i = np.arange(48).reshape(4, 12); j = np.roll(i, -1, 1); dq = np.stack([i[:-1], j[:-1], j[1:], i[1:]], -1).reshape(-1, 4)
    cx, cy = np.meshgrid(EDGE + .68 + (np.arange(6) - 2.5) * .0625, np.concatenate([(k + .5) * .42 + (np.arange(6) - 2.5) * .0665 for k in range(ny)])); cc = np.stack([cx.ravel(), cy.ravel(), np.full(cx.size, .0033)], 1); cc = cc[g.random(len(cc)) > .012]; n = len(cc); off = (np.arange(n) * 48)[:, None, None]
    mesh('tactile studs', (cc[:, None] + dv[None]).reshape(-1, 3), [(dq[None] + off).reshape(-1, 4), (i[-1:][None] + off).reshape(-1, 12)], mt, True, attrs=dict(rnd=np.repeat(g.random(n), 48)))
    extrude('platform face', [(EDGE + .02, -.12), (EDGE + .02, -.30), (EDGE + .34, -.34), (EDGE + .34, BED - .05), (EDGE + .9, BED - .05), (EDGE + .9, -.12)], 0, L, mw, 56, angle=20)
    for y in np.arange(1.4, L, 2.8): box('platform bracket', (.30, .16, .18), (EDGE + .19, y, -.22), mw, .01)
    for zz, r in [(-.46, .032), (-.55, .022), (-.62, .022), (-.69, .016)]:
        tube('cable', [(EDGE + .31 + .01 * math.sin(y * 2.1 + zz * 9), y, zz - .016 * abs(math.sin(y * math.pi / 1.4))) for y in np.linspace(0, L, 340)], r, Q_['rubber'], 10)

def track(mr, ms, mb, mbed):
    G = GAUGE / 2 + .036; hd = [(-.036, 0), (-.034, .006), (-.026, .0105), (0, .0118), (.026, .0105), (.034, .006), (.036, 0), (.036, -.030), (.0085, -.042), (.0075, -.115), (.070, -.134), (.071, -.146), (-.071, -.146), (-.070, -.134), (-.0075, -.115), (-.0085, -.042), (-.036, -.030)]
    for x in (TRK - G, TRK + G):
        extrude('rail', [(x + a, RAIL + b - .0118) for a, b in hd], -70, L + 70, mr, 4, angle=25)
        for y in np.arange(5.3, L, 18.):
            box('fishplate', (.10, .62, .07), (x, y, RAIL - .075), Q_['rust'], .008)
            for d in (-.22, -.08, .08, .22): cyl('bolt', .013, .13, (x, y + d, RAIL - .075), Q_['rust'], (0, math.pi / 2, 0), 6, bevel=.002)
    for y in np.arange(-24, L + 24, .62):
        box('sleeper', (2.36, .235, .13), (TRK + g.normal(0, .012), y + g.normal(0, .012), RAIL - .215), ms, .012, (0, g.normal(0, .004), g.normal(0, .008)))
        if not -1 < y < L + 1: continue
        for x in (TRK - G, TRK + G):
            box('chair', (.30, .15, .022), (x, y, RAIL - .152), Q_['rust'], .005)
            for d in (-1, 1): box('clip', (.045, .05, .035), (x + d * .088, y, RAIL - .130), Q_['rust'], .008); cyl('screw', .014, .045, (x + d * .122, y, RAIL - .125), Q_['rust'], n=6, bevel=.003)
    X, Y = np.meshgrid(np.linspace(0, EDGE + .5, 60), np.linspace(-24, L + 24, 900), indexing='ij'); Z = BED + .035 + .02 * np.sin(Y * 3.1 + X * 2) * np.sin(X * 4.2) + g.normal(0, .006, X.shape); mesh('bed', np.stack([X, Y, Z], -1).reshape(-1, 3), grid_faces(60, 900), mbed, True)
    c = bpy.data.collections.new('stones'); old = COL[0]; COL[0] = c                     # angular crushed stone: bevelled convex hulls
    for i in range(14):
        bm = bmesh.new(); p = g.normal(0, 1, (17, 3)); p /= np.linalg.norm(p, axis=1)[:, None]; p *= np.array([1, g.uniform(.65, .95), g.uniform(.5, .8)]) * g.uniform(.82, 1., (17, 1))
        for q in p: bm.verts.new(q)
        bmesh.ops.convex_hull(bm, input=bm.verts); bmesh.ops.delete(bm, geom=[v for v in bm.verts if not v.link_faces], context='VERTS'); bmesh.ops.bevel(bm, geom=bm.edges[:], offset=.07, segments=1, affect='EDGES'); K.frombm('stone%02d' % i, bm, mb, True, 24)
    COL[0] = old; m = int((EDGE + .45) * (L + 16) * 1150); x, y = g.uniform(.02, EDGE + .42, m), g.uniform(-8, L + 8, m); rx = np.abs(np.abs(x - TRK) - G); d = np.abs((y + 24 + .31) % .62 - .31)
    top = np.where(d < .13, -1.16, -1.085); z = BED + .05 + (top - BED - .03) * g.random(m) ** .30 + .012 * np.sin(y * 1.7 + x * 3); k = (rx > .062) & ~((d < .135) & (np.abs(x - TRK) < 1.2) & (g.random(m) > .035)); x, y, z = x[k], y[k], z[k]; n = len(x); print('stones', n)
    scatter('ballast', np.stack([x, y, z], 1), g.uniform(0, 6.28, (n, 3)), np.clip(g.lognormal(math.log(.0255), .30, n), .010, .046), c)
    extrude('current rail', [(.36, -.90), (.365, -.885), (.435, -.885), (.44, -.90), (.44, -.925), (.41, -.935), (.41, -.985), (.45, -.998), (.35, -.998), (.39, -.985), (.39, -.935), (.36, -.925)], -40, L + 40, mr, 3)
    for y in np.arange(1., L, 2.48):
        lathe('insulator', [(0., 0.), (.075, 0.), (.078, .03), (.05, .045), (.072, .065), (.048, .085), (.066, .105), (.04, .125), (0., .125)], (.40, y, -1.125), Q_['porcelain'])
        box('cover arm', (.03, .04, .20), (.29, y, -.93), Q_['rust'], .004); box('cover arm', (.16, .04, .02), (.36, y, -.83), Q_['rust'], .004)
    y = .3
    while y < L - 1: n = g.uniform(2.6, 3.2); box('guard board', (.17, n - .02, .028), (.375, y + n / 2, -.806 + g.normal(0, .004)), Q_['board'], .004, (g.normal(0, .0012), g.normal(0, .02), 0)); y += n

def ring(p, off):
    """offset a (u, z) outline along its left normal."""
    p = np.array(p, float); t = np.gradient(p, axis=0); t /= np.linalg.norm(t, axis=1)[:, None]; return p + np.stack([t[:, 1], -t[:, 0]], 1) * off

def strips(n, m): i = np.arange(n * m).reshape(n, m); return np.stack([i[:-1, :-1], i[1:, :-1], i[1:, 1:], i[:-1, 1:]], -1).reshape(-1, 4)

def passage(mt, ms, mf, mm):
    r = OPEN_W / 2; sp = OPEN_H - .55; a = np.linspace(0, np.pi, 30); zs = np.linspace(0, sp, 12, endpoint=False)
    o = np.concatenate([np.stack([0 * zs + r, zs], 1), np.stack([r * np.cos(a), sp + .55 * np.sin(a)], 1), np.stack([0 * zs - r, zs[::-1]], 1)]); sec = [(.012, -.135), (-.012, -.130), (-.016, -.120), (-.016, .006), (-.004, .026), (.018, .034), (.085, .034), (.10, .022), (.10, -.02)]; V = []
    for w, h in sec: q = ring(o, w); q[:, 1] = np.maximum(q[:, 1], 0); V.append(np.stack([np.array([wall_x(z) for z in q[:, 1]]) - h, q[:, 0] + OPEN_Y, q[:, 1]], 1))
    mesh('arch trim', np.concatenate(V), strips(len(sec), len(o)), ms, True).data.set_sharp_from_angle(angle=.6)
    d = np.concatenate([[0], np.cumsum(np.linalg.norm(np.diff(o, axis=0), axis=1))]); P = d[-1]; X0, X1 = 6.35, 13.2; nr, nc = int(P / PS), int((X1 - X0) / PY); rr, cc = [q.ravel() for q in np.meshgrid(np.arange(nr), np.arange(nc), indexing='ij')]
    s = (rr + .5) * P / nr; x = X0 + (cc + .5 + .5 * (rr % 2)) * PY; f = lambda q, i: np.interp(q, d, o[:, i]); py, pz = f(s, 0), f(s, 1); t = np.stack([f(s + .01, 0) - f(s - .01, 0), f(s + .01, 1) - f(s - .01, 1)], 1); t /= np.linalg.norm(t, axis=1)[:, None]; O = 0 * x
    k = x > np.interp(pz, _PZ, _PXz) + .03; N = np.stack([O, -t[:, 1], t[:, 0]], 1); C = np.stack([x, py + OPEN_Y, pz], 1) + N * .005; n = int(k.sum())
    tiles('passage tiles', C[k], np.tile([1., 0, 0], (n, 1)), np.stack([O, t[:, 0], t[:, 1]], 1)[k], N[k], .0745, .0372, mt)
    v = np.concatenate([np.stack([np.full(len(o), xx), o[:, 0] + OPEN_Y, o[:, 1]], 1) for xx in (6.40, X1)]); mesh('passage lining', v, strips(2, len(o)), mm, True)
    X, Y = np.meshgrid(np.linspace(wall_x(0) - .1, X1, 40), np.linspace(OPEN_Y - r, OPEN_Y + r, 20), indexing='ij'); mesh('passage floor', np.stack([X, Y, 0 * X + .0005], -1).reshape(-1, 3), grid_faces(40, 20), mf, True); box('passage end', (.1, 3.2, 3.), (X1 + .04, OPEN_Y, 1.2), Q_['dark'], 0)

def endwall(y0, sgn, mt, mm, ms, mc):
    """portal wall: tiled around a lined tunnel mouth."""
    R, ZC, H = 3.50, 1.2, 3.0; a = np.linspace(0, np.pi / 2, 40); zs = np.linspace(BED - .1, ZC, 16, endpoint=False); tun = np.concatenate([np.stack([0 * zs + R, zs], 1), np.stack([R * np.cos(a), ZC + H * np.sin(a)], 1)]); mouth = lambda z: np.where(z < ZC, R, R * np.sqrt(np.clip(1 - ((z - ZC) / H) ** 2, 0, 1)))
    r, c = [q.ravel() for q in np.meshgrid(np.arange(int(6.6 / PS)), np.arange(int(7.2 / PY)), indexing='ij')]; x = (c + .5 + .5 * (r % 2)) * PY; z = -1.25 + (r + .5) * PS; out = np.where(z > CROWN, 0, np.interp(z, _PZ, _PXz))
    k = (x > np.where(z > ZC + H + .10, -1, mouth(z) + .09)) & ((z < ZC) | (np.hypot(x / (R + .09), (z - ZC) / (H + .09)) > 1.)) & (x < out - .03) & (z > .14) & (g.random(len(x)) > .004); n = int(k.sum()); C = np.stack([x, np.full_like(x, y0 + sgn * .006), z], 1)[k]
    tiles('end tiles', C, np.tile([1., 0, 0], (n, 1)), np.tile([0., 0, 1], (n, 1)), np.tile([0., sgn, 0], (n, 1)), .0745, .0372, mt)
    X, Z = np.meshgrid(np.linspace(0, 7.2, 145), np.linspace(-1.35, 5.3, 134), indexing='ij'); cx, cz = (X[1:, 1:] + X[:-1, :-1]) / 2, (Z[1:, 1:] + Z[:-1, :-1]) / 2; mesh('end mortar', np.stack([X, 0 * X + y0, Z], -1).reshape(-1, 3), grid_faces(145, 134, cx > mouth(cz) + .03), mm)
    t = np.gradient(tun, axis=0); t /= np.linalg.norm(t, axis=1)[:, None]; nn = np.stack([t[:, 1], -t[:, 0]], 1); sec = [(0., -.02), (0., .05), (.02, .065), (.14, .065), (.16, .05), (.16, -.01)]; V = [np.stack([np.maximum((tun + nn * w)[:, 0], 0), np.full(len(tun), y0 + sgn * h), (tun + nn * w)[:, 1]], 1) for w, h in sec]
    mesh('portal trim', np.concatenate(V), strips(len(sec), len(tun)), ms, True).data.set_sharp_from_angle(angle=.6)
    q = np.linspace(s_at_z(.0), S, 120); vx, vz, _, _, nx, nz = vault(q); sec = [(.16, -.01), (.16, .05), (.145, .062), (.02, .062), (-.02, .05), (-.02, -.01)]          # moulding where the vault meets the portal wall
    mesh('vault trim', np.concatenate([np.stack([np.maximum(vx + nx * w, 0), np.full(120, y0 + sgn * h), vz + nz * w], 1) for w, h in sec]), strips(len(sec), 120), ms, True).data.set_sharp_from_angle(angle=.6)
    nT = 121; ys = y0 - sgn * np.linspace(0, 75, nT); V = [np.stack([np.maximum(tun[:, 0] - q * nn[:, 0], 0), np.full(len(tun), yy), tun[:, 1] - q * nn[:, 1]], 1) for yy, q in zip(ys, .05 * ((np.arange(nT) % 4) == 0))]; mesh('tunnel', np.concatenate(V), strips(nT, len(tun)), mc)
    for zz, r in [(.2, .035), (.35, .025), (.48, .025), (1., .04)]: tube('tunnel cable', [(3.40, yy, zz + .03 * math.sin(yy * 2.1)) for yy in np.linspace(y0, y0 - sgn * 70, 160)], r, Q_['rubber'], 8)
