"""python mesh.py            the plan becomes surfaces, twelve places with one light sheet each -> work/geo.npz, work/charts_01..12.npz"""
import sys, numpy as np; from numba import njit; from common import *
WORK.mkdir(parents=True, exist_ok=True); p = Plan(); H, W = p.h, p.w; EPS = .001
MATS = ['paper_lily', 'carpet', 'ceiling', 'paper_plain', 'white_paint', 'vinyl', 'cloth', 'wood', 'cardboard', 'steel', 'concrete', 'void', 'trim', 'trim_white', 'lamp', 'lamp_frame', 'glass', 'brass', 'water', 'plate']; ID = {k: i for i, k in enumerate(MATS)}
SCALE = {PAPER_A: 1.6, PAPER_B: 1.6, WHITE: 1.6, CARPET: 1.6, VINYL: 1.6, BOARD: 2.4, CLOTH: .8, WOOD: 2., BOX: .4, STEEL: 1., CONC: 4., BLACK: 1., ID['trim']: 2., ID['trim_white']: 2., ID['lamp']: 1., ID['lamp_frame']: 1., ID['glass']: 1., ID['brass']: 1., ID['water']: 1., ID['plate']: 1.}
@njit(cache=True)
def rects(K):
    """a grid of numbers cut into rectangles of one number each (0: nothing)"""
    h, w = K.shape; done = np.zeros((h, w), np.uint8); out = []
    for y in range(h):
        for x in range(w):
            k = K[y, x]
            if k == 0 or done[y, x]: continue
            a = x
            while a + 1 < w and K[y, a + 1] == k and not done[y, a + 1]: a += 1
            b = y
            while b + 1 < h:
                ok = True
                for i in range(x, a + 1):
                    if K[b + 1, i] != k or done[b + 1, i]: ok = False; break
                if not ok: break
                b += 1
            for j in range(y, b + 1):
                for i in range(x, a + 1): done[j, i] = 1
            out.append((x, y, a + 1, b + 1, k))
    return out
class Sheet:
    """where every surface of a place lies on its light sheet, in texels of 0.1 m"""
    def __init__(s, n): s.n = n; s.c = []; s.walls = []; s.y = 0
    def flat(s, kind, x0, y0, x1, y1, u, v): s.c.append((kind, x0, y0, x1, y1, u, v)); return len(s.c) - 1
class Geo:
    def __init__(s): s.P, s.N, s.U, s.L, s.m, s.zone, s.chunk, s.col = [], [], [], [], [], [], [], []
    def quad(s, P, N, U, L, m, zone, chunk, col=(1., 1., 1.)): s.P.append(P); s.N.append(N); s.U.append(U); s.L.append(L); s.m.append(m); s.zone.append(zone); s.chunk.append(chunk); s.col.append(col)
G = Geo(); lamp_of = p.lamp; UPW, DOWN = ([i for i, l in p.lamps.items() if bool(l['up']) == u] for u in (True, False)); tile = lambda i: np.floor((np.arange(i) + .5) * C / .6).astype(int); tx, ty = np.meshgrid(tile(W), tile(H)); hole = hash3(tx, ty, 1.) < .006
q = np.zeros((H // 3, W // 3), bool); a = ((p.vm >> 10) & 31 == BOARD) & (p.vf < p.vc) & (lamp_of == 0) & (np.abs(p.vc - np.round(p.vc / .1) * .1) < .02)
q = a[:H // 3 * 3, :W // 3 * 3].reshape(H // 3, 3, W // 3, 3).all((1, 3)); z3 = p.vc[:H // 3 * 3, :W // 3 * 3].reshape(H // 3, 3, W // 3, 3); q &= z3.max((1, 3)) == z3.min((1, 3)); hole[:H // 3 * 3, :W // 3 * 3] &= np.repeat(np.repeat(q, 3, 0), 3, 1); hole[H // 3 * 3:] = False; hole[:, W // 3 * 3:] = False   # only whole tiles can be missing
pad = lambda a, v: np.pad(a, 1, constant_values=v); F, T, M, FL = pad(p.vf, 9.), pad(p.vc, -9.), pad(p.vm, 0), pad(p.flag, 0)
NC = 4; edge = np.round(np.linspace(0, Z, NC + 1)).astype(int); chunk_at = lambda x, y: int(np.searchsorted(edge, y, 'right') - 1) * NC + int(np.searchsorted(edge, x, 'right') - 1)
side_of = {}                                                           # (cell x, cell y, dir) -> the wall pieces there, used by door frames
def wall_uv(m, d, u, z, z0, z1, zf, zc, up, u0):
    """metres along the wall and up it, the way the paper hangs"""
    s = (-1 if d == 0 else 1) if d < 2 else (1 if d == 2 else -1); k = SCALE[m]
    if m in (CLOTH, WOOD, STEEL, BOX): return ((u - u0) if m == BOX else u * s) / k, -(z - z1) / k
    return u * s / k, -((zc - z) if up else (z - zf)) / k
def place(n):
    ox, oy = origin(n); Q = np.s_[oy + 1:oy + Z + 1, ox + 1:ox + Z + 1]; f, c, m, fl = F[Q], T[Q], M[Q], FL[Q]; op = f < c; charts = []; lo, hi = CORE
    # the flat surfaces: the rooms as one piece, each passage as another
    arms = []; lab = np.zeros((Z, Z), np.int32); core = np.zeros((Z, Z), bool); core[lo:hi, lo:hi] = True; from scipy.ndimage import label, find_objects
    lb, k = label(op & ~core); boxes = [(lo, lo, hi, hi)] + [(s[1].start, s[0].start, s[1].stop, s[0].stop) for s in find_objects(lb)]; lab[core] = 1
    for i in range(k): lab[lb == i + 1] = i + 2
    pos = {}; shelf = []                                              # pieces that still need a place: (height, width, what)
    for kind in (0, 1):
        for i, b in enumerate(boxes):
            w, h = (b[2] - b[0]) * 2, (b[3] - b[1]) * 2
            if i == 0: pos[kind, i] = (1 + kind * (w + 2), 1)
            else: shelf.append((h, w, ('flat', kind, i)))
    base = (hi - lo) * 2 + 2
    # walls
    runs = []; along = (1, 1, 0, 0)
    for d, (dx, dy) in enumerate(DIRS):
        f2, c2, m2, g2 = (A[oy + 1 + dy:oy + Z + 1 + dy, ox + 1 + dx:ox + Z + 1 + dx] for A in (F, T, M, FL)); o2 = f2 < c2; ri = (m2 >> 15) & 31; wa = m & 31; up = (m >> 5) & 31 == BOARD
        parts = []
        full = op & ~o2; leaf = full & (g2 == 3); parts.append((full & ~leaf, f, c, np.where(ri > 0, ri, wa), np.where(ri > 0, 1, 0))); h = np.minimum(f + 2.1, c); parts.append((leaf, f, h, np.full_like(m, WOOD), np.full_like(m, 3))); parts.append((leaf & (c > h + .01), h, c, wa, np.full_like(m, 4)))
        parts.append((op & o2 & (f2 > f + EPS), f, f2, np.where(ri > 0, ri, wa), np.full_like(m, 1))); parts.append((op & o2 & (c2 < c - EPS), c2, c, wa, np.full_like(m, 2)))
        for on, z0, z1, mt, kind in parts:
            ys, xs = np.nonzero(on)
            if not len(ys): continue
            a, b = (xs, ys) if along[d] else (ys, xs); g = (g2 == 2)[ys, xs] | False; o = np.lexsort((b, a)); a, b = a[o], b[o]; rec = np.stack([z0[ys, xs], z1[ys, xs], mt[ys, xs], kind[ys, xs], f[ys, xs], c[ys, xs], up[ys, xs], fl[ys, xs] == 2], 1)[o].astype(np.float64)
            cut = np.ones(len(a), bool); cut[1:] = (a[1:] != a[:-1]) | (b[1:] != b[:-1] + 1) | (np.abs(rec[1:] - rec[:-1]).max(1) > EPS) | np.isin(b[1:], edge); st = np.flatnonzero(cut); en = np.r_[st[1:], len(a)]
            for i, j in zip(st, en): r = rec[i]; runs.append((d, int(a[i]), int(b[i]), int(b[j - 1]) + 1, r[0], r[1], int(r[2]), int(r[3]), r[4], r[5], bool(r[6]), bool(r[7])))
    for i, r in enumerate(runs): shelf.append((max(1, int(np.ceil((r[5] - r[4]) / .1 - 1e-4))), (r[3] - r[2]) * 2, ('wall', i)))
    # a place on the sheet for all of them: rows of falling height, first beside the big pieces, then below
    shelf.sort(key=lambda s: (-s[0], -s[1])); where = {}; x = 0; y = base; row = 0; side_x = 2 * base + 0; free = [(0, base, ATLAS, ATLAS)]
    for h, w, what in shelf:
        if x + w + 2 > ATLAS: x = 0; y += row; row = 0
        if row == 0: row = h + 2
        where[what] = (x + 1, y + 1, w, h); x += w + 2
    y += row; print(f'place {n}: {len(runs)} pieces of wall, sheet filled to {y} of {ATLAS}', flush=True); assert y <= ATLAS, 'the light sheet is too small'
    for kind in (0, 1):
        for i, b in enumerate(boxes):
            if i: pos[kind, i] = where['flat', kind, i][:2]
            u, v = pos[kind, i]; charts.append((kind, u, v, (b[2] - b[0]) * 2, (b[3] - b[1]) * 2, b[0], b[1], b[2], b[3], 0, 0, 0))
    WP = []
    for i, r in enumerate(runs): u, v, w, h = where['wall', i]; charts.append((2 + r[0], u, v, w, h, r[1], r[2], r[3], 0, r[4], r[5], r[6])); WP.append((u, v, w, h))
    np.savez_compressed(WORK / f'charts_{n:02d}.npz', charts=np.array(charts, np.float64))
    # ------------------------------------------------ flat quads
    A = float(ATLAS); X0, Y0 = ox * C, oy * C; nb = lambda a, v: np.pad(a, 1, constant_values=v); fp, cp = F[oy:oy + Z + 2, ox:ox + Z + 2], T[oy:oy + Z + 2, ox:ox + Z + 2]; opp = fp < cp; hl = hole[oy:oy + Z, ox:ox + Z] & op; lp = lamp_of[oy:oy + Z, ox:ox + Z]
    for kind in (0, 1):
        hgt = f if kind == 0 else c; mt = (m >> (5 if kind == 0 else 10)) & 31; lit = np.isin(lp, UPW if kind == 0 else DOWN); on = op & ~lit & (~hl if kind else True); key = np.zeros((Z, Z), np.int64); uq = np.round(hgt * 1000).astype(np.int64); key[on] = ((uq[on] + 20000) * 64 + mt[on]) * 16 + np.minimum(lab[on], 15); hp = fp if kind == 0 else cp
        for j in range(NC):
            for i in range(NC):
                sub = key[edge[j]:edge[j + 1], edge[i]:edge[i + 1]].copy(); R = min(rects(sub), [(b0, a0, b1, a1, k) for a0, b0, a1, b1, k in rects(sub.T.copy())], key=len)
                for x0, y0, x1, y1, k in R:
                    x0, x1, y0, y1 = x0 + edge[i], x1 + edge[i], y0 + edge[j], y1 + edge[j]; l = int(k % 16) - 1; mm = int(k // 16 % 64); z = float(hgt[y0, x0]); b = boxes[l]; u, v = pos[kind, l]
                    dif = lambda s: bool((opp[s] & (np.abs(hp[s] - z) > .01)).any()); e0, e1, g0, g1 = dif(np.s_[y0 + 1:y1 + 1, x0]), dif(np.s_[y0 + 1:y1 + 1, x1 + 1]), dif(np.s_[y0, x0 + 1:x1 + 1]), dif(np.s_[y1 + 1, x0 + 1:x1 + 1])   # a step at this edge: the light stays half a texel inside
                    a0, a1, b0, b1 = u + (x0 - b[0]) * 2 + .5 * e0, u + (x1 - b[0]) * 2 - .5 * e1, v + (y0 - b[1]) * 2 + .5 * g0, v + (y1 - b[1]) * 2 - .5 * g1; o = EPS; px0, px1, py0, py1 = X0 + x0 * C - o, X0 + x1 * C + o, Y0 + y0 * C - o, Y0 + y1 * C + o; s = SCALE[mm]
                    if mm == BOX: uv = [(0, 0), ((x1 - x0) * C / s, 0), ((x1 - x0) * C / s, (y1 - y0) * C / s), (0, (y1 - y0) * C / s)]
                    elif mm == WOOD: uv = [(py0 / s, px0 / s), (py0 / s, px1 / s), (py1 / s, px1 / s), (py1 / s, px0 / s)]
                    else: uv = [(px0 / s, -py0 / s), (px1 / s, -py0 / s), (px1 / s, -py1 / s), (px0 / s, -py1 / s)]
                    P = [(px0, py0, z), (px1, py0, z), (px1, py1, z), (px0, py1, z)]; L = [(a0 / A, b0 / A), (a1 / A, b0 / A), (a1 / A, b1 / A), (a0 / A, b1 / A)]; r = [0, 1, 2, 3] if kind == 0 else [3, 2, 1, 0]
                    G.quad([P[t] for t in r], (0, 0, 1. if kind == 0 else -1.), [uv[t] for t in r], [L[t] for t in r], mm, n, j * NC + i)
    flatL = lambda kind, x, y: (lambda l: ((pos[kind, l][0] + (x / C - ox - boxes[l][0]) * 2) / A, (pos[kind, l][1] + (y / C - oy - boxes[l][1]) * 2) / A))(max(int(lab[min(max(int(y / C - oy), 0), Z - 1), min(max(int(x / C - ox), 0), Z - 1)]) - 1, 0))
    # ------------------------------------------------ walls, and what is fixed to them
    PL = lambda d, a: (X0 + (a + (1 if d == 0 else 0)) * C) if d < 2 else (Y0 + (a + (1 if d == 2 else 0)) * C)
    def on_wall(d, plane, u, z, off): t = -1. if d % 2 == 0 else 1.; return (plane + t * off, u, z) if d < 2 else (u, plane + t * off, z)
    NRM = [(-1., 0, 0), (1., 0, 0), (0, -1., 0), (0, 1., 0)]
    def piece(r, wp, u0, u1, z0, z1, off, mt, mat_uv=None, ends=(1, 1, 1, 1), ck=None, back=0., bev=0.):
        """a flat box on the wall r between u0..u1, z0..z1, standing off by `off`: its front and up to four edges (left, right, bottom, top)"""
        d, a = r[0], r[1]; pl = PL(d, a); o0 = (Y0 if d < 2 else X0); b0, b1 = o0 + r[2] * C, o0 + r[3] * C; hz = (r[5] - r[4]) or 1; LL = lambda u, z: ((wp[0] + np.clip((u - b0) / .1, .25, wp[2] - .25)) / A, (wp[1] + np.clip((z - r[4]) / hz, .02, .98) * wp[3]) / A); s = (-1 if d == 0 else 1) if d < 2 else (1 if d == 2 else -1); k = SCALE[mt]; UV = mat_uv or ((lambda u, z: (z / k, u * s / k)) if u1 - u0 > z1 - z0 and mt in (WOOD, ID['trim'], ID['trim_white']) else (lambda u, z: (u * s / k, -z / k)))
        ck = ck if ck is not None else chunk_at(*( (min(a, Z - 1), min(max(int((.5 * (u0 + u1) - o0) / C), 0), Z - 1)) if d < 2 else (min(max(int((.5 * (u0 + u1) - o0) / C), 0), Z - 1), min(a, Z - 1)) )); fw = [(u0 + bev, z0), (u1 - bev, z0), (u1 - bev, z1 - bev), (u0 + bev, z1 - bev)]; flip = s < 0
        def put(pts, N, uv, lm): o = [3, 2, 1, 0] if flip else [0, 1, 2, 3]; G.quad([pts[t] for t in o], N, [uv[t] for t in o], [lm[t] for t in o], mt, n, ck)
        put([on_wall(d, pl, u, z, off) for u, z in fw], NRM[d], [UV(u, z) for u, z in fw], [LL(u, z) for u, z in fw]); T_ = np.array(NRM[d]); ua = (0, 1., 0) if d < 2 else (1., 0, 0)
        if abs(off - back) < 1e-6: return
        deep = off < back                                                                                                                     # a recess: its sides look inwards
        for on, (e0, e1), nn in ((ends[0], ((u0, z1), (u0, z0)), tuple(-x for x in ua)), (ends[1], ((u1, z0), (u1, z1)), ua), (ends[2], ((u0, z0), (u1, z0)), (0, 0, -1.)), (ends[3], ((u1, z1), (u0, z1)), (0, 0, 1.))):
            if not on: continue
            pts = [on_wall(d, pl, *e0, off), on_wall(d, pl, *e0, back), on_wall(d, pl, *e1, back), on_wall(d, pl, *e1, off)]; uv = [UV(*e0), UV(e0[0], e0[1]), UV(*e1), UV(*e1)]; uv = [(a_ + (o_ / k if o_ else 0), b_) for (a_, b_), o_ in zip(uv, (0, off - back, off - back, 0))]; lm = [LL(*e0), LL(*e0), LL(*e1), LL(*e1)]
            if deep: pts, uv, lm, nn = pts[::-1], uv[::-1], lm[::-1], tuple(-x for x in nn)
            put(pts, nn, uv, lm)
    look = {}
    for i, (r, wp) in enumerate(zip(runs, WP)):
        d, a, b0, b1, z0, z1, mt, kind, zf, zc, up, indoor = r; o0 = Y0 if d < 2 else X0; u0, u1 = o0 + b0 * C, o0 + b1 * C; pl = PL(d, a); LL = lambda u, z: ((wp[0] + (u - u0) / (u1 - u0) * wp[2]) / A, (wp[1] + (z - z0) / (z1 - z0) * wp[3]) / A); s = (-1 if d == 0 else 1) if d < 2 else (1 if d == 2 else -1); ck = chunk_at(*((min(a, Z - 1), b0) if d < 2 else (b0, min(a, Z - 1)))); o = EPS
        for k in range(b0, b1): look.setdefault((d, a, k), []).append(i)
        gone = mt == STEEL or (mt == WOOD and kind == 1 and z1 - z0 > .5)                                                               # drawn below as real drawers
        P = [(u0 - o, z0 - o), (u1 + o, z0 - o), (u1 + o, z1 + o), (u0 - o, z1 + o)]; fw = [0, 1, 2, 3] if s > 0 else [3, 2, 1, 0]; uv = [wall_uv(mt, d, u, z, z0, z1, zf, zc, up, u0) for u, z in P]; lm = [LL(u, z) for u, z in P]
        if mt == WOOD and u1 - u0 > z1 - z0: uv = [(b, a_) for a_, b in uv]
        if not gone: G.quad([on_wall(d, pl, *P[t], 0.) for t in fw], NRM[d], [uv[t] for t in fw], [lm[t] for t in fw], mt, n, ck)
        tm = ID['trim_white'] if (mt == WHITE) else ID['trim']
        if kind == 0 and mt in (PAPER_A, PAPER_B, WHITE) and not indoor and z1 - z0 > 1.: h = .10 if mt == WHITE else .095; piece(r, wp, u0 - .012 * 0, u1, z0, z0 + h, .012, tm, ends=(1, 1, 0, 1), ck=ck) if not up else piece(r, wp, u0, u1, z1 - h, z1, .012, tm, ends=(1, 1, 1, 0), ck=ck)
        if kind == 3:                                                                                                                      # a door that stays shut
            w = u1 - u0; [piece(r, wp, u0 + e0, u0 + e1, z0 + a0, z0 + a1, .012, WOOD, ends=(1, 1, 1, 1), ck=ck) for e0, e1, a0, a1 in ((.19, w - .19, .22, .90), (.19, w - .19, 1.10, 1.94))]
            ku = u1 - .13 if s > 0 else u0 + .13; piece(r, wp, ku - .028, ku + .028, z0 + .90, z0 + 1.08, .006, ID['brass'], ck=ck); piece(r, wp, ku - .024, ku + .024, z0 + .976, z0 + 1.024, .055, ID['brass'], ck=ck, back=.006)
            for e0, e1, a0, a1 in ((u0 - .07, u0, 0, 2.17), (u1, u1 + .07, 0, 2.17), (u0, u1, 2.1, 2.17)): piece(r, wp, e0, e1, z0 + a0, z0 + a1, .018, tm, ends=(1, 1, 0, 1), ck=ck)
        if mt == WOOD and kind == 1 and z1 - z0 > .5:                                                                                      # a desk
            w = u1 - u0; piece(r, wp, u0, u1, z1 - .034, z1 + o, .008, WOOD, ends=(1, 1, 1, 1), ck=ck); b = z1 - .034
            if w > 1.1:
                n_ = max(1, round(w / 1.6)); ww = w / n_
                for t in range(n_):
                    v0, v1 = u0 + t * ww, u0 + (t + 1) * ww; piece(r, wp, v0 + .46, v1 - .46, z0, b, -.02, ID['void'], ck=ck)
                    for e0, e1 in ((v0, v0 + .46), (v1 - .46, v1)):
                        piece(r, wp, e0, e1, z0, b, 0., WOOD, ck=ck); dh = (b - z0) / 3
                        for y in range(3): piece(r, wp, e0 + .02, e1 - .02, z0 + y * dh + .008, z0 + (y + 1) * dh - .006, .010, WOOD, ck=ck); m_ = .5 * (e0 + e1); zz = z0 + (y + .62) * dh; piece(r, wp, m_ - .055, m_ + .055, zz - .006, zz + .006, .024, ID['brass'], ck=ck, back=.010)
            else: piece(r, wp, u0, u1, z0, b, 0., WOOD, ck=ck)
        if mt == STEEL:
            w = u1 - u0
            if abs(z1 - z0 - .36) < .03 and w < .5:                                                                                      # an old screen; the glass looks to where somebody would sit
                cx, cy = (a, b0) if d < 2 else (b0, a); dx, dy = DIRS[d]; ahead = [F[oy + 1 + cy - dy * t, ox + 1 + cx - dx * t] if 0 <= oy + 1 + cy - dy * t < H + 2 and 0 <= ox + 1 + cx - dx * t < W + 2 else 9 for t in range(1, 3)]; piece(r, wp, u0, u1, z0, z1, 0., STEEL, ck=ck)
                if min(ahead) < .1: piece(r, wp, u0 + .035, u1 - .035, z0 + .075, z1 - .03, .004, ID['glass'], ck=ck); piece(r, wp, u0, u1, z0 + .045, z0 + .055, .006, ID['lamp_frame'], ck=ck)
            else:
                n_, r_ = max(1, round(w / .45)), max(1, round((z1 - z0) / .33)); piece(r, wp, u0, u1, z0, z1, 0., STEEL, ck=ck)
                for i_ in range(n_):
                    for j_ in range(r_): e0, e1, a0, a1 = u0 + w / n_ * i_, u0 + w / n_ * (i_ + 1), z0 + (z1 - z0) / r_ * j_, z0 + (z1 - z0) / r_ * (j_ + 1); piece(r, wp, e0 + .012, e1 - .012, a0 + .008, a1 - .008, .010, STEEL, ck=ck); m_ = .5 * (e0 + e1); piece(r, wp, m_ - .05, m_ + .05, a1 - .085, a1 - .07, .026, ID['lamp_frame'], ck=ck, back=.010)
    # frames round the open doors: on both faces of the wall, beside the opening and over it
    from scipy.ndimage import label as lbl; ld, nd = lbl(fl == 2); doors = 0
    for s in find_objects(ld):
        y0, y1, x0, x1 = s[0].start, s[0].stop, s[1].start, s[1].stop
        if y1 - y0 not in (1, 5) and x1 - x0 not in (1, 5): continue
        ax = 0 if x1 - x0 == 1 else 1; doors += 1; zh = float(c[y0, x0])
        for d in ((0, 1) if ax == 0 else (2, 3)):                                                                                       # the wall is seen from the cell before it, looking along d
            dx, dy = DIRS[d]; q0, q1 = (y0, y1) if ax == 0 else (x0, x1); front = (x0 if ax == 0 else y0) - (dx + dy) ; o0 = Y0 if d < 2 else X0; u0, u1 = o0 + q0 * C, o0 + q1 * C
            for cell, e0, e1 in ((q0 - 1, u0 - .07, u0), (q1, u1, u1 + .07)):
                for i in look.get((d, front, cell), []):
                    r = runs[i]
                    if r[7] == 0 and r[5] - r[4] > 1.5: piece(r, WP[i], e0, e1, r[4], min(zh + .07, r[5]), .018, ID['trim_white'] if r[6] == WHITE else ID['trim'], ends=(1, 1, 0, 1))
            for i in look.get((d, front, q0), []):
                r = runs[i]
                if r[7] == 2: piece(r, WP[i], u0, u1, zh, min(zh + .07, r[5]), .018, ID['trim_white'] if r[6] == WHITE else ID['trim'], ends=(0, 0, 1, 1))
    # ------------------------------------------------ a socket or a switch now and then, on the same spots as in the film
    for r, wp in zip(runs, WP):
        d, a, b0, b1, z0, z1, mt = r[:7]
        if r[7] != 0 or z1 - z0 < 1.5 or mt not in (PAPER_A, PAPER_B, WHITE) or b1 - b0 < 3: continue
        k = np.arange(b0 + 1, b1 - 1); pi = a + (1 if d % 2 == 0 else 0) + (ox if d < 2 else oy); al = k + (oy if d < 2 else ox); h = hash3(np.full_like(k, pi), al, .5) if d < 2 else hash3(al, np.full_like(k, pi), 1.5)
        for j in np.flatnonzero(h < .010):
            uc = (al[j] + .5) * C; sock = h[j] < .007; zc_ = z0 + (.32 if sock else 1.18); ck = chunk_at(*((min(a, Z - 1), k[j]) if d < 2 else (k[j], min(a, Z - 1)))); piece(r, wp, uc - .035, uc + .035, zc_ - .057, zc_ + .057, .005, ID['plate'], ck=ck)
            if sock: [piece(r, wp, uc + i * .005 - .0011, uc + i * .005 + .0011, zc_ + q + s - .0036, zc_ + q + s + .0036, .0055, ID['void'], ends=(0, 0, 0, 0), ck=ck) for i in (-1, 1) for q in (-.019, .019) for s in (.002,)]
            else: piece(r, wp, uc - .008, uc + .008, zc_ - .016, zc_ + .016, .010, ID['plate'], ck=ck, back=.005)
    # ------------------------------------------------ lamps, and dark squares where a ceiling tile is gone
    used = np.unique(lp[lp > 0])
    for i in used:
        Lm = p.lamps.get(int(i))
        if not Lm or not (ox * C <= Lm['x'] < (ox + Z) * C and oy * C <= Lm['y'] < (oy + Z) * C): continue
        x, y, z, hx, hy = Lm['x'], Lm['y'], Lm['z'], Lm['hx'], Lm['hy']; s = 1. if Lm['up'] else -1.; ck = chunk_at(min(max(int(x / C) - ox, 0), Z - 1), min(max(int(y / C) - oy, 0), Z - 1)); N = (0, 0, s); k = np.array(Lm['c']); col = tuple(k / 40.); kind = 0 if Lm['up'] else 1; w = .022; zz = z; z = z - s * .008; od = [0, 1, 2, 3] if Lm['up'] else [3, 2, 1, 0]
        def flat(x0, y0, x1, y1, z, mt, uv, col=(1., 1., 1.)): P = [(x0, y0, z), (x1, y0, z), (x1, y1, z), (x0, y1, z)]; G.quad([P[t] for t in od], N, [uv[t] for t in od], [flatL(kind, *P[t][:2]) for t in od], mt, n, ck, col)
        turn = hx > hy; uv = [(0, 0), (1, 0), (1, 1), (0, 1)] if not turn else [(0, 0), (0, 1), (1, 1), (1, 0)]; flat(x - hx, y - hy, x + hx, y + hy, z, ID['lamp'], uv, col); G.m[-1] = ID['lamp'] + 100 * Lm['ch']
        for a0, b0, a1, b1 in ((x - hx, y - hy, x + hx, y - hy + w), (x - hx, y + hy - w, x + hx, y + hy), (x - hx, y - hy + w, x - hx + w, y + hy - w), (x + hx - w, y - hy + w, x + hx, y + hy - w)): flat(a0, b0, a1, b1, zz, ID['lamp_frame'], [(0, 0), (1, 0), (1, 1), (0, 1)])
        for (a0, b0), (a1, b1), nn in (((x - hx + w, y - hy + w), (x + hx - w, y - hy + w), (0, 1., 0)), ((x + hx - w, y - hy + w), (x + hx - w, y + hy - w), (-1., 0, 0)), ((x + hx - w, y + hy - w), (x - hx + w, y + hy - w), (0, -1., 0)), ((x - hx + w, y + hy - w), (x - hx + w, y - hy + w), (1., 0, 0))): P = [(a0, b0, zz), (a1, b1, zz), (a1, b1, z), (a0, b0, z)]; o = [3, 2, 1, 0] if Lm['up'] else [0, 1, 2, 3]; G.quad([P[t] for t in o], nn, [(0, 0)] * 4, [flatL(kind, *P[t][:2]) for t in o], ID['lamp_frame'], n, ck)
    hy_, hx_ = np.nonzero(hl[::1, ::1]); seen = set()
    for y, x in zip(hy_, hx_):
        k = ((x + ox) // 3, (y + oy) // 3)
        if k in seen: continue
        seen.add(k); x0, y0 = k[0] * .6, k[1] * .6; x1, y1 = x0 + .6, y0 + .6; z = float(c[y, x]); t = z + .35; ck = chunk_at(x, y); mid = [flatL(1, x0 + .3, y0 + .3)] * 4; V = ID['void']; G.quad([(x0, y1, t), (x1, y1, t), (x1, y0, t), (x0, y0, t)], (0, 0, -1.), [(0, 0)] * 4, mid, V, n, ck)
        for (a0, b0), (a1, b1), nn in (((x0, y0), (x1, y0), (0, 1., 0)), ((x1, y0), (x1, y1), (-1., 0, 0)), ((x1, y1), (x0, y1), (0, -1., 0)), ((x0, y1), (x0, y0), (1., 0, 0))): G.quad([(a1, b1, z), (a0, b0, z), (a0, b0, t), (a1, b1, t)][::-1] if False else [(a0, b0, z), (a1, b1, z), (a1, b1, t), (a0, b0, t)][::-1], nn, [(0, 0)] * 4, mid, V, n, ck)
    # ------------------------------------------------ water: one level for the whole place, the walls stand in it
    wt = p.wat[oy:oy + Z, ox:ox + Z]; wet = op & (wt > -50)
    if wet.any():
        z = float(np.median(wt[wet])); ys, xs = np.nonzero(wet); a0, a1, b0, b1 = xs.min(), xs.max() + 1, ys.min(), ys.max() + 1
        for j in range(NC):
            for i in range(NC): x0, x1, y0, y1 = max(edge[i], a0) * C + X0, min(edge[i + 1], a1) * C + X0, max(edge[j], b0) * C + Y0, min(edge[j + 1], b1) * C + Y0; P = [(x0, y0, z), (x1, y0, z), (x1, y1, z), (x0, y1, z)]; G.quad(P, (0, 0, 1.), [(a, -b) for a, b, _ in P], [flatL(0, a, b) for a, b, _ in P], ID['water'], n, j * NC + i)
    return dict(place=n, doors=doors, lamps=len(used), holes=len(seen), walls=len(runs))
if __name__ == '__main__':
    info = [place(n) for n in range(1, 13)]; P, N, U, L = (np.array(v, np.float64) for v in (G.P, G.N, G.U, G.L)); m = np.array(G.m); fn = np.cross(P[:, 1] - P[:, 0], P[:, 2] - P[:, 0]); bad = (fn * N).sum(1) < 0; big = np.linalg.norm(fn, axis=1) > 1e-9
    print('quads', len(m), 'turned round', int((bad & big).sum()), [(MATS[k % 100], int((m == k).sum())) for k in np.unique(m)]); [print(i) for i in info]
    P[bad], U[bad], L[bad] = P[bad][:, ::-1], U[bad][:, ::-1], L[bad][:, ::-1]
    np.savez(WORK / 'geo.npz', P=P, N=N, U=U, L=L, m=m, zone=np.array(G.zone), chunk=np.array(G.chunk), col=np.array(G.col), mats=np.array(MATS)); json.dump(info, open(WORK / 'info.json', 'w'))
