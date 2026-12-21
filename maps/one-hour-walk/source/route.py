"""the walk: a line through the places, how fast, where the eyes go -> data/route.bin (48 per second: x y z yaw pitch roll), data/route.json (steps, windows, chapters)"""
import json, math, numpy as np
from scipy.ndimage import distance_transform_edt, gaussian_filter1d, map_coordinates
from skimage.graph import MCP_Geometric
C, FPS, HZ, TOTAL, EYE = .2, 24, 48, 3600., 1.62
def make(p, pts, W, RING, T):
    zf, zc, op = p.zf, p.zc, p.zf < p.zc; ok = op & (zc - zf > 1.85); fl = p.flag
    def step(a, b): d = np.abs(zf[a] - zf[b]); return (d > .25) & ~(((fl[a] == 2) | (fl[b] == 2)) & (d < .45))
    bad = ~ok; n = np.s_[:]; bx = np.zeros_like(bad); s = step((n, np.s_[1:]), (n, np.s_[:-1])); bx[:, 1:] |= s; bx[:, :-1] |= s; s = step((np.s_[1:], n), (np.s_[:-1], n)); bx[1:] |= s; bx[:-1] |= s
    free = distance_transform_edt(~(bad | bx)) * C - .1; cost = 1 + 2.2 * np.exp(-np.maximum(free - .3, 0) / .45); cost[free < .28] = -1
    # the points, in order; a point with three or four parts is a stop
    way = []; mids = {}
    for k in range(1, 13):
        for q in pts[k]: way.append((q[0], q[1], *( (q[2], (q[3][0] + RING[k - 1][0] * T, q[3][1] + RING[k - 1][1] * T, q[3][2])) if len(q) > 2 else ())))
        for i, q in enumerate(W[k]): way.append(q); mids[k] = len(way) - 4 if i == 6 else mids.get(k)
    ch = p.chairs[0]; home = (ch['x'], ch['y'] - .95); way = [home] + way + [(30, 98), (38, 60), (57.2, 47, 3, (ch['x'], ch['y'], .5)), (ch['x'], ch['y'] - 2.4, 4, (ch['x'], ch['y'], .45)), home]; mids = {k: v + 1 for k, v in mids.items()}
    # a stop must see what it stops for
    for i, w in enumerate(way):
        if len(w) < 3 or i > len(way) - 4: continue
        tg = np.array(w[2 + 1][:2]); best = None
        for dy in np.arange(-4, 4.01, .4):
            for dx in np.arange(-4, 4.01, .4):
                q = np.array([w[0] + dx, w[1] + dy]); r, c = int(q[1] / C), int(q[0] / C); d = float(np.hypot(*(tg - q)))
                if not (0 <= r < cost.shape[0] and 0 <= c < cost.shape[1]) or free[r, c] < .5 or d < 1.5: continue
                e = (tg - q) / d; ok_ = True
                for off in (-.55, 0, .55):
                    g = q + e * np.arange(.2, max(d - 1.0, .3), .1)[:, None] + np.array([-e[1], e[0]]) * off; ok_ &= bool(op[(g[:, 1] / C).astype(int), (g[:, 0] / C).astype(int)].all())
                if ok_ and (best is None or np.hypot(dx, dy) < best[0]): best = (float(np.hypot(dx, dy)), q)
        if best is None: print('a stop that sees nothing', w); continue
        if best[0] > .3: print('stop moved', round(best[0], 1), 'm', w[:2]); way[i] = (float(best[1][0]), float(best[1][1]), *w[2:])
    line = [np.array(way[0][:2])]; at = [0]
    for i in range(1, len(way)):
        a, b = way[i - 1], way[i]; m = 45; x0, x1 = int((min(a[0], b[0]) - m) / C), int((max(a[0], b[0]) + m) / C); y0, y1 = int((min(a[1], b[1]) - m) / C), int((max(a[1], b[1]) + m) / C); x0, y0 = max(x0, 0), max(y0, 0); sub = cost[y0:y1, x0:x1]
        def near(q):
            c, r = int(q[0] / C) - x0, int(q[1] / C) - y0; w = np.argwhere(sub[max(r - 9, 0):r + 10, max(c - 9, 0):c + 10] > 0); w += [max(r - 9, 0), max(c - 9, 0)]; assert len(w), ('no floor at', q); return tuple(int(v) for v in w[np.argmin(((w - [r, c]) ** 2).sum(1))])
        g = MCP_Geometric(sub); s, e = near(a), near(b); g.find_costs([s], [e]);
        try: tr = g.traceback(e)
        except ValueError: raise SystemExit(f'no way from {a[:2]} to {b[:2]}')
        line += [np.array([(c + x0 + .5) * C, (r + y0 + .5) * C]) for r, c in tr[1:]]; at.append(len(line) - 1)
    # no walking into a dead end and back only because a point lies there
    line = np.array(line); drop = np.zeros(len(line), bool)
    for i in range(1, len(way) - 1):
        if len(way[i]) > 2: continue
        c = at[i]; j = min(int(12 / C), c - at[i - 1] - 3, at[i + 1] - c - 3)
        if j < 4: continue
        a, b = line[c - j:c][::-1], line[c + 1:c + j + 1]; d = np.sqrt(((a[:, None] - b[None]) ** 2).sum(2)); m = [(x, int(d[x].argmin())) for x in range(j) if d[x].min() < .75]; m = [q for q in m if q[0] > 3 and q[1] > 3]
        if m: x, y = m[-1]; drop[c - x:c + y + 1] = True
    k = np.flatnonzero(~drop); mp = np.searchsorted(k, at); at = np.minimum(mp, len(k) - 1).tolist(); line = line[k]
    L = line.copy(); fix = np.zeros(len(L), bool); fix[[0, -1]] = True; fix[[at[i] for i in range(len(way)) if len(way[i]) > 2]] = True; keep = L.copy()
    # pull the line smooth, push it off the walls
    gy, gx = np.gradient(np.minimum(free, 1.2)); S = lambda a, q: map_coordinates(a, [q[:, 1] / C - .5, q[:, 0] / C - .5], order=1, mode='nearest')
    for it in range(500):
        d = np.zeros_like(L); d[1:-1] = (L[2:] + L[:-2]) / 2 - L[1:-1]; f = S(free, L); w = np.clip((.62 - f) / .4, 0, 1)[:, None]; g = np.stack([S(gx, L), S(gy, L)], 1); g /= np.linalg.norm(g, axis=1, keepdims=True) + 1e-6; q = L + .9 * d + .05 * w * g; q[fix] = keep[fix]; fq = S(free, q); no = (fq < .40) & (fq < f); q[no] = L[no] + .04 * g[no]; q[fix] = keep[fix]; L = q
    f = S(free, L); print('tightest place', round(float(f.min()), 2), 'm at', L[f.argmin()].round(1), 'under .3 m:', int((f < .3).sum()), 'of', len(f))
    ds = np.linalg.norm(np.diff(L, axis=0), axis=1); s = np.r_[0, np.cumsum(ds)]; n = int(s[-1] / .05); u = np.linspace(0, s[-1], n); X = np.stack([np.interp(u, s, L[:, i]) for i in (0, 1)], 1); 
    for it in range(90):
        q = np.stack([gaussian_filter1d(X[:, i], 3, mode='nearest') for i in (0, 1)], 1); f = S(free, q); g = np.stack([S(gx, q), S(gy, q)], 1); g /= np.linalg.norm(g, axis=1, keepdims=True) + 1e-6; q += np.clip(.42 - f, 0, .08)[:, None] * g; q[[0, -1]] = X[[0, -1]]; X = q
    X = np.stack([gaussian_filter1d(X[:, i], 2, mode='nearest') for i in (0, 1)], 1); u = np.r_[0, np.cumsum(np.linalg.norm(np.diff(X, axis=0), axis=1))]; iu = np.linspace(0, u[-1], n); old = np.linspace(0, s[-1], n); s_at = np.interp(s[at], old, u); X = np.stack([np.interp(iu, u, X[:, i]) for i in (0, 1)], 1); u = iu; print('length', round(u[-1]), 'm')
    ix = lambda q: (np.clip((q[:, 1] / C).astype(int), 0, zf.shape[0] - 1), np.clip((q[:, 0] / C).astype(int), 0, zf.shape[1] - 1)); fz = zf[ix(X)].astype(float); sill = fl[ix(X)] == 2; wz = p.wat[ix(X)]; mat = (p.mat[ix(X)] >> 5) & 31; base = fz.copy()
    for i in np.flatnonzero(sill): base[i] = np.nan
    good = ~np.isnan(base); base = np.interp(u, u[good], base[good]); fz = np.where(sill, base + .55 * (fz - base), fz); H = gaussian_filter1d(fz, 7)
    # speed along the line
    head = np.unwrap(np.arctan2(np.gradient(X[:, 1]), np.gradient(X[:, 0]))); curv = np.abs(gaussian_filter1d(np.gradient(head, u), 10)); slope = np.abs(gaussian_filter1d(np.gradient(H, u), 12)); rel = 1 / (1 + .55 * np.minimum(curv, 2)) * (1 - .30 * np.clip(slope / .45, 0, 1)) * np.where(wz - fz > .05, np.where(wz - fz > .2, .80, .92), 1.); dark = 0; rel = gaussian_filter1d(rel, 12)
    halts = [(s_at[i], way[i][2], way[i][3]) for i in range(len(way)) if len(way[i]) > 2]
    sit = 7.0; stand = 3.2; down = 9.0                                               # seated, getting up, turning round and sitting down at the end
    for sh, sec, _ in halts: rel *= 1 - .93 * np.exp(-((u - sh) / .55) ** 2)
    rel *= 1 - .9 * np.exp(-(u / .5) ** 2); rel *= 1 - .9 * np.exp(-((u[-1] - u) / .6) ** 2)
    rest = TOTAL - sit - stand - down - sum(h[1] for h in halts); v0 = float((1 / rel).sum() * (u[1] - u[0]) / rest); print('speed', round(v0, 3), 'm/s, mean', round(u[-1] / rest, 3), 'stops', len(halts))
    dt = (u[1] - u[0]) / (rel * v0); add = np.zeros(n)
    for sh, sec, _ in halts: add[np.searchsorted(u, sh)] += sec
    t_of = sit + stand + np.cumsum(dt) - dt[0] + np.cumsum(add) - add * .0; t0 = t_of - add
    ts, us = np.c_[t0, t_of].ravel(), np.repeat(u, 2); ts = np.maximum.accumulate(ts + np.arange(len(ts)) * 1e-9)
    N = int(TOTAL * HZ) + 1; t = np.arange(N) / HZ; U = gaussian_filter1d(np.interp(t, ts, us, left=0, right=u[-1]), HZ * .22); P = np.stack([np.interp(U, u, X[:, i]) for i in (0, 1)], 1); Z = np.interp(U, u, H); V = np.gradient(U, 1 / HZ)
    # where the eyes go
    A = np.stack([np.interp(np.minimum(U + 2.6, u[-1]), u, X[:, i]) for i in (0, 1)], 1) - P; B = np.stack([np.interp(np.minimum(U + 5., u[-1]), u, X[:, i]) for i in (0, 1)], 1) - P; fine = np.linalg.norm(A, axis=1) > .3; yaw = np.arctan2(A[:, 1] + .35 * B[:, 1], A[:, 0] + .35 * B[:, 0]); yaw = np.unwrap(np.interp(t, t[fine], np.unwrap(yaw[fine]))); yaw = gaussian_filter1d(yaw, HZ * .55)
    pitch = -.045 + .75 * np.arctan2(np.interp(np.minimum(U + 3.2, u[-1]), u, H) - Z, 3.2); pitch = gaussian_filter1d(np.maximum(pitch, -.42), HZ * .8); E = Z + EYE
    def noise(sec, seed, k=1.): r = np.random.default_rng(seed); q = gaussian_filter1d(r.standard_normal(N), HZ * sec, mode='wrap'); return q / q.std() * k
    yaw += noise(2.6, 1, .030) + noise(.5, 2, .0035); pitch += noise(3.1, 3, .018) + noise(.45, 4, .003); roll = noise(2.2, 5, .0035)
    looks = []; busy = np.zeros(N, bool); smooth = lambda x: np.clip(x, 0, 1) ** 2 * (3 - 2 * np.clip(x, 0, 1))
    def look(ta, tb, target=None, dyaw=None, dp=0., k=1., ease=1.1):
        nonlocal yaw, pitch
        a, b = max(int((ta - ease) * HZ), 0), min(int((tb + ease) * HZ), N); w = smooth((t[a:b] - ta + ease) / ease) * smooth((tb + ease - t[a:b]) / ease) * k
        if target is not None: g = np.array(target[:2]) - P[a:b]; yy = np.arctan2(g[:, 1], g[:, 0]); yy = yaw[a:b] + (yy - yaw[a:b] + math.pi) % (2 * math.pi) - math.pi; yy = np.unwrap(yy); pp = np.arctan2(target[2] - E[a:b], np.linalg.norm(g, axis=1))
        else: yy, pp = yaw[a:b] + dyaw, pitch[a:b] + dp
        yaw[a:b] += w * (yy - yaw[a:b]); pitch[a:b] += w * (pp - pitch[a:b]); busy[a:b] = True
    def seen(q, w):
        d = np.array(w[:2]) - q; m = int(np.hypot(*d) / .1); k = np.arange(m)[:, None] / m; r = q + d * k; j = ix(r); return bool((op[j] & (zc[j] > 1.2 + zf[ix(q[None])][0]))[: max(m - 8, 1)].all())
    for sh, sec, tg in halts: i = np.searchsorted(u, sh); look(t0[i] - .3, t_of[i] - .5, tg); looks.append((round(float(t0[i]), 1), sec))
    # a look at the chair when it comes into view
    for c in p.chairs[1:]:
        q = np.array([c['x'], c['y']]); d = np.linalg.norm(P - q, axis=1); w = [i for i in range(0, N, 24) if d[i] < 24 and not busy[i] and seen(P[i], q) and abs((math.atan2(q[1] - P[i, 1], q[0] - P[i, 0]) - yaw[i] + math.pi) % (2 * math.pi) - math.pi) < 1.2]
        if w: a = t[w[0]]; look(a + .6, a + 3.2, (c['x'], c['y'], c['z'] + (.45 if not c['up'] else -.4)), k=.85)
    # now and then a look to the side, down the longest view
    r = np.random.default_rng(12); x = 24.; m = 0; far = np.arange(1, 260) * .15
    while x < TOTAL - 60:
        i = int(x * HZ)
        if not busy[max(i - 48, 0):i + 190].any() and V[i:i + 150].min() > .5:
            best = (0, 0)
            for a in np.r_[np.arange(-70, -24, 5), np.arange(25, 71, 5)]:
                y = yaw[i + 60] + math.radians(a); g = P[i + 60] + np.stack([np.cos(y), np.sin(y)], 1 - 1)[None] * far[:, None]; o = op[ix(g)]; l = far[np.argmin(o)] if not o.all() else far[-1]; best = max(best, (l, a))
            if best[0] > 7: look(x + .9, x + .9 + r.uniform(1.0, 2.2), dyaw=math.radians(best[1]) * .72, dp=r.uniform(-.02, .03), ease=1.0); m += 1; x += r.uniform(9, 21); continue
        x += 1.5
    # a head does not turn faster than this
    lim = math.radians(52) / HZ
    def run(y):
        o = np.empty(len(y)); v = float(y[0])
        for i, a in enumerate(y.tolist()): v += min(max(a - v, -lim), lim); o[i] = v
        return o
    yaw = gaussian_filter1d((run(yaw) + run(yaw[::-1])[::-1]) / 2, HZ * .30)
    # feet
    vv = np.clip(V / v0, 0, 1.2); ph = np.cumsum(V / HZ) / .66; amp = smooth(vv * 2.2) ; E += amp * .0105 * np.cos(ph * 2 * np.pi) - amp * .004; sx = amp * .008 * np.sin(ph * np.pi); roll += amp * .0022 * np.sin(ph * np.pi + .5); pitch += amp * .0018 * np.sin(ph * 2 * np.pi + .8)
    feet = []; k = np.floor(ph + .5); j = np.flatnonzero(np.diff(k) > 0)
    for i in j:
        if amp[i] < .15: continue
        g = np.searchsorted(u, U[i]); g = min(g, n - 1); feet.append([round(float(t[i]), 3), round(float(P[i, 0]), 2), round(float(P[i, 1]), 2), int(mat[g]), round(float(max(wz[g] - fz[g], 0) if wz[g] > -50 else 0), 2), round(float(slope[g]), 2), round(float(amp[i]), 2)])
    P[:, 0] += -np.sin(yaw) * sx; P[:, 1] += np.cos(yaw) * sx
    # the chair at both ends: the last picture is the first one
    seat = np.array([ch['x'], ch['y'] + .04]); hz = 1.13; yaw0 = -math.pi / 2; w = smooth((t - sit) / stand); i = t < sit + stand + .5; k0 = 1 - w
    P = P * (1 - k0[:, None]) + (seat + np.stack([noise(3., 8, .003), noise(3.3, 9, .003)], 1)) * k0[:, None]; E = E * (1 - k0) + hz * k0 - .10 * np.sin(np.clip((t - sit) / stand, 0, 1) * np.pi) * 0; pitch = pitch * (1 - k0) + (-.10 + noise(3., 10, .006)) * k0 - .20 * np.sin(np.clip((t - sit) / stand, 0, 1) * np.pi) ** 2 * (t < sit + stand); yb = yaw0 + noise(3., 11, .03) * smooth(t / 3) ; yaw = yaw + ((yb - yaw + math.pi) % (2 * math.pi) - math.pi) * k0
    e0 = TOTAL - down; w = smooth((t - e0) / 4.2); ws = smooth((t - e0 - 3.0) / 3.4); a0 = yaw[int(e0 * HZ)]; tg = yaw0 + 2 * math.pi * round((a0 - yaw0) / (2 * math.pi)); tg = min((tg, tg + 2 * math.pi, tg - 2 * math.pi), key=lambda v: abs(v - a0)); yaw = yaw + (tg - yaw) * w; P += (seat - P) * ws[:, None]; E += (hz - E) * ws; pitch = pitch + (-.10 - pitch) * w - .16 * np.sin(np.clip((t - e0 - 3.0) / 3.4, 0, 1) * np.pi) ** 2; roll *= 1 - w
    f0 = np.array([seat[0], seat[1], hz, yaw0, -.10, 0.]); R = np.stack([P[:, 0], P[:, 1], E, yaw, pitch, roll], 1); k = smooth((.0 + 2.5 - t) / 2.5); R[:, [0, 1, 2, 4, 5]] += (f0[[0, 1, 2, 4, 5]] - R[:, [0, 1, 2, 4, 5]]) * k[:, None]; R[:, 3] += (yaw0 - R[:, 3]) * k; k = smooth((t - TOTAL + 2.0) / 1.9); R[:, [0, 1, 2, 4, 5]] += (f0[[0, 1, 2, 4, 5]] - R[:, [0, 1, 2, 4, 5]]) * k[:, None]; R[:, 3] += (tg - R[:, 3]) * k
    R.astype(np.float32).tofile('data/route.bin')
    tm = {k: float(np.interp(s_at[v], u, t0)) for k, v in mids.items()}; sw = [round(round(tm[k] * FPS) / FPS, 4) for k in range(1, 13)]; e = [0.] + sw + [TOTAL]; win = [dict(zone=(k % 12) + 1, t0=e[k], t1=e[k + 1], cx=(RING[k % 12][0] + .5) * T, cy=(RING[k % 12][1] + .5) * T) for k in range(13)]
    json.dump(dict(hz=HZ, fps=FPS, total=TOTAL, n=N, windows=win, feet=feet, halts=[(round(float(t0[np.searchsorted(u, a)]), 2), b, c) for a, b, c in halts]), open('data/route.json', 'w')); print('looks to the side', m, 'steps', len(feet)); print('places', [f"{w['zone']}:{w['t0'] / 60:.1f}-{w['t1'] / 60:.1f}" for w in win]); q = R[:, :2]; f = S(free, q); print('eye to wall, least', round(float(f[HZ * 12:-HZ * 12].min()), 2), 'under .25 m:', round(float((f[HZ * 12:-HZ * 12] < .25).sum() / HZ), 1), 's'); low = np.flatnonzero(f < .25); low = low[(low > HZ * 12) & (low < N - HZ * 12)]; g = np.split(low, np.flatnonzero(np.diff(low) > 48) + 1); print('near walls', [(round(float(t[k[0]]), 1), round(len(k) / HZ, 1), q[k[0]].round(1).tolist(), round(float(f[k].min()), 2)) for k in g if len(k)]); hp = [];
    for i in range(60, n - 60, 10):
        a, b = X[i] - X[i - 40], X[i + 40] - X[i]; c = float(a @ b / (np.linalg.norm(a) * np.linalg.norm(b) + 1e-6))
        if c < -.45: hp.append((round(float(u[i])), X[i].round(1).tolist(), round(c, 2)))
    print('hairpins', hp); wy = np.abs(np.gradient(R[:, 3], 1 / HZ)); print('fastest turn', round(math.degrees(wy.max())), 'deg/s at', round(float(t[wy.argmax()]), 1), 's; above 60:', round(float((wy > math.radians(60)).mean() * TOTAL), 1), 's')
    return R
