"""python world.py    twelve places of 110 x 110 m in a ring, each about five minutes -> data/plan.bin, plan.json, route.json"""
import json, numpy as np
from plan import *
T = 110.; p = Plan(4 * T, 3 * T); W = {}
RING = [(0, 0), (1, 0), (2, 0), (3, 0), (3, 1), (3, 2), (2, 2), (2, 1), (1, 1), (1, 2), (0, 2), (0, 1)]
# where one place goes over into the next (place, local x, local y); the passage has two turns, so that neither side can be seen from the other
PORT = {1: (110, 54), 2: (110, 30), 3: (110, 78), 4: (54, 110), 5: (30, 110), 6: (0, 54), 7: (54, 0), 8: (0, 54), 9: (54, 110), 10: (0, 54), 11: (54, 0), 12: (30, 0)}
def zone(n, seed): p.at(RING[n - 1][0] * T, RING[n - 1][1] * T); p.rng = np.random.default_rng(seed); return p.rng
snap = lambda v, L=.6: round(v / L) * L

def z1():
    """the yellow rooms"""
    r = zone(1, 21); p.rooms(5.4, 5.4, 104.4, 104.4, paper=(WALLB, .28)); p.room(46.2, 48.6, 64.2, 64.2); p.solid(58.8, 52.2, 59.4, 52.8); p.solid(49.8, 58.8, 50.4, 59.4)
    p.sofa(56.6, 60.2, 0); p.lights(5, 5, 105, 105, keep=.95, ch=None); return [(54, 53), (80, 66), (92, 32), (62, 17), (26, 24), (20, 50), (42, 38), (76, 44), (100, 54)]
def z2():
    """the corridors"""
    r = zone(2, 5); H = 2.4; V, U = [12, 25.2, 38.4, 54, 69.6, 82.8, 96], [9, 30, 54, 78, 100.8]; w = {}
    for x in V: w[x] = 1.8 if r.random() < .6 else 2.4
    for x in V: p.room(snap(x - w[x] / 2), 7.8, snap(x + w[x] / 2), 102, 0, H, WALLB)
    for y in U: p.room(7.8 if y != 54 else 5.4, y - 1.2, 101.4 if y != 30 else 104.4, y + 1.2, 0, H, WALLB)
    for i in range(len(V) - 1):
        for j in range(len(U) - 1):
            a, c = snap(V[i] + w[V[i]] / 2) + .2, snap(V[i + 1] - w[V[i + 1]] / 2) - .2; b, d = U[j] + 1.4, U[j + 1] - 1.4; n = 3; e = [snap(v) for v in np.linspace(b, d, n + 1)]; m = snap((a + c) / 2)
            for k in range(n):
                for x0, x1, side in ((a, m - .1, 0), (m + .1, c, 1)):
                    y0, y1 = e[k] + (.1 if k else 0), e[k + 1] - (.1 if k < n - 1 else 0); q = r.random(); yy = round(r.uniform(y0 + 1.2, y1 - 1.2) / .2) * .2; xd = x0 - .1 if side == 0 else x1 + .1
                    if q < .30: p.closed(xd, yy, 0); continue
                    if q < .38: continue
                    p.room(x0, y0, x1, y1, 0, H, WALLB if r.random() < .7 else WALLA); p.door(xd, yy, 0)
                    lit = r.random() < .72
                    if lit: p.light(snap((x0 + x1) / 2) + .3, snap((y0 + y1) / 2), k=8)
                    if r.random() < .45: dx = x0 + .0 if side == 1 else x1 - .8; p.desk(round(dx / .2) * .2, round((y0 + .6) / .2) * .2, .8, 1.6)
                    if r.random() < .25: p.block(*( (x0, y1 - .6, x0 + .8, y1) if side == 1 else (x1 - .8, y1 - .6, x1, y1)), 1.32, STEEL)
                    if r.random() < .15: p.block(round((x0 + 1.4) / .2) * .2, y0, round((x0 + 1.4) / .2) * .2 + .4, y0 + .4, .4, BOX)
    # one door opens on nothing but paper
    xe = snap(38.4 + w[38.4] / 2); p.solid(xe, 60, 42, 63); p.mat[p.sl(xe, 60, 42, 63)] = 32768 * WALLB; p.door(xe + .1, 61.4, 0); q = 7
    fl = lambda x, y: {1: 21, 2: 22}.get(int((x * 7.3 + y * 3.1) % 9), 0)
    p.sofa(100.8, 9, 3)
    lat = lambda v, o: round((o + v - .3) / .6) * .6 + .3 - o
    for x in V: [p.light(lat(x, p.x0), snap(y), k=8.5, ch=fl(x, y)) for y in np.arange(9, 101, 4.2)]
    for y in U: [p.light(snap(x), lat(y, p.y0), .6, .3, k=8.5, ch=fl(x, y)) for x in np.arange(9.6, 101, 4.2)]
    return [(9, 54), (12, 78), (38.4, 78), (38.0, 64.8, 5, (39.7, 61.3, 1.05)), (38.4, 12), (69.6, 9), (69.6, 78), (96, 78), (96, 32), (102, 30)]
def z3():
    """the hall that is too large"""
    r = zone(3, 3); H = 7.2; p.room(10.8, 10.8, 99.6, 99.6, 0, H, WALLA); p.room(5.4, 28.8, 10.8, 31.2, 0, 2.4); p.room(99.6, 76.8, 104.4, 79.2, 0, 2.4)
    for i in range(12): p.floor(43.2 + .4 * i, 43.2 + .4 * i, 67.2 - .4 * i, 67.2 - .4 * i, -.2 * (i + 1))
    for x in np.arange(20.4, 99, 9.6):
        for y in np.arange(20.4, 99, 9.6):
            if 42 < x + .6 < 68 and 42 < y + .6 < 68: continue
            x_, y_ = snap(x), snap(y); p.solid(x_, y_, x_ + 1.2, y_ + 1.2)
    x_, y_ = snap(20.4 + 9.6 * 2), snap(20.4 + 9.6 * 6); p.room(x_, y_, x_ + 1.2, y_ + 1.2, 0, 1.2, WALLA, CARPET, WALLA)              # one pillar does not reach the floor
    for i in range(7):
        for j in range(5):
            x, y = 73.4 + i * 3.4, 12.2 + 1.6 + j * 5.4
            if x < 97 and not (abs((x - 20.4) % 9.6) < 2.6 and abs((y - 20.4) % 9.6) < 1.6): p.desk(round(x / .2) * .2, round(y / .2) * .2)
    p.sofa(55, 55.2, 1, -2.4); p.lights(11, 11, 99, 99, 4.8, 4.8, .6, .6, k=26, keep=.96); p.light(8.1, 30, k=8); p.light(102.3, 78, k=8)
    return [(8, 30), (15, 30, 7, (52, 60, 3.4)), (27, 84), (36.6, 88, 5, (40.2, 78.6, .9)), (55, 72), (59.6, 60, 6, (55, 55.2, -1.9)), (72, 55), (88, 50), (90, 42), (66, 34), (64, 16), (68, 14), (69, 60), (78, 90), (94, 78), (102, 78)]
def z4():
    """the lamps are dying"""
    r = zone(4, 44); p.rooms(5.4, 5.4, 104.4, 104.4, lo=5.4, hi=16, opened=.55); ch = lambda x, y: (40 + int(x // 26) % 2 + 2 * (int(y // 26) % 2)) if r.random() < .42 else 0; p.lights(5, 5, 105, 105, 3.6, 4.2, keep=.30, k=8, ch=ch)
    q = p.sl(17.4, 41.4, 24.6, 48); p.lamp[q] = np.where(p.lamp[q] > 0, 0, 0); p.spot(20.4, 44.4, 1); p.light(20.7, 44.4, k=9, ch=45); [p.block(x, y, x + .4, y + .4, h, BOX) for x, y, h in ((88, 40, .4), (88.4, 40, .8), (88, 40.4, .4))]
    return [(8, 78), (24, 80), (23, 47.6, 7, (20.4, 44.4, .5)), (22, 24), (50, 14), (86, 20), (91, 56), (66, 50), (74, 88), (54, 98), (54, 102)]
def z5():
    """the wet rooms"""
    r = zone(5, 57); p.rooms(5.4, 5.4, 104.4, 104.4, lo=6.6, hi=18, h=2.9, wall=WALLB, floor=VINYL, z=-.2, opened=.75, door=.2, doorh=2.3); q = p.sl(5.4, 5.4, 104.4, 104.4); p.wat[q] = np.where(p.isopen(q), -.09, -99)
    p.lights(5, 5, 105, 105, 3.6, 3.6, keep=.72, k=9, ch=lambda x, y: 51 if int(x * 3 + y * 5) % 17 == 0 else 0); p.spot(84, 52, 3, z=-.2, h=2.9, wall=WALLB, floor=VINYL, wat=-.09)
    return [(54, 8), (62, 20), (86, 20), (89, 47, 6, (84, 52, .3)), (64, 56), (84, 88), (50, 92), (20, 72), (22, 38), (42, 64), (34, 96), (30, 102)]
def z6():
    """the low rooms, and the ceiling that climbs"""
    r = zone(6, 66); p.rooms(5.4, 5.4, 104.4, 104.4, lo=3.6, hi=7.8, h=2.0, opened=.4, door=.5, stub=.2, doorh=1.9, paper=(WALLB, .5)); p.lights(5, 5, 105, 105, 3.6, 3.6, .3, .3, keep=.8, k=7); a, b, c, d = 39.6, 37.2, 87.6, 85.2
    for q in (p.sl(a - .2, b - .2, c + .2, d + .2),): p.lamp[q] = 0
    keep = [L for L in p.lamps if not (a - .8 < L['x'] - p.x0 < c + .8 and b - .8 < L['y'] - p.y0 < d + .8)]; drop = {L['id'] for L in p.lamps} - {L['id'] for L in keep}; p.lamp[np.isin(p.lamp, list(drop))] = 0; p.lamps = [L if L['id'] not in drop else None for L in p.lamps]
    p.solid(a - .2, b - .2, c + .2, d + .2)
    for k in range(9):
        e = 2.4 * k; p.room(a + e, b + e, c - e, d - e, 0, 2.6 + 3.4 * k, WALLA if k % 2 == 0 else WALLB)
    p.room(c, 60, c + .2, 62.4, 0, 2.0); p.room(a - .2, 70.8, a, 73.2, 0, 2.0)
    for k in range(9):
        e = 2.4 * k; n = int((c - a - 2 * e) // 4.8)
        for i in range(n + 1):
            u = a + e + 1.2 + i * 4.8; v = b + e + 1.2 + i * 4.8
            for x, y in ((u, b + e + 1.2), (u, d - e - 1.2), (a + e + 1.2, v), (c - e - 1.2, v)): p.light(snap(x), snap(y), .6, .3, k=11 + 6 * k, far=0 if k == 0 else 1 if k < 3 else 2)
    p.sofa(63.6, 61.2, 0)
    return [(30, 8), (24, 28), (58, 20), (92, 24), (95, 56), (86, 61.2), (77, 60, 6, (63.6, 61.2, 6)), (66, 58, 9, (63.4, 63.4, 27)), (61, 59, 3, (63.6, 61.2, .5)), (50, 72), (42, 72), (20, 88), (13, 60), (8, 54)]
def z7():
    """the dark hall"""
    r = zone(7, 7); p.room(7.8, 7.8, 102, 102, 0, 3.0, WALLA); p.room(102, 52.8, 104.4, 55.2, 0, 2.4); p.room(52.8, 5.4, 55.2, 7.8, 0, 2.4)
    for x in np.arange(11.4, 101, 7.2):
        for y in np.arange(11.4, 101, 7.2): p.solid(snap(x), snap(y), snap(x) + .6, snap(y) + .6)
    L = [(86.4, 64.8), (64.8, 64.8), (64.8, 86.4), (43.2, 86.4), (21.6, 64.8), (21.6, 43.2), (43.2, 21.6), (64.8, 21.6), (86.4, 21.6), (86.4, 86.4), (43.2, 50.4), (54, 9), (28.8, 28.8), (32.4, 79.2), (75.6, 75.6), (10.8, 54), (97.2, 57.6)]
    for i, (x, y) in enumerate(L): p.light(x + .3, y, k=17, ch=71 if i == 3 else 72 if i == 6 else 0)
    p.sofa(65.2, 65.6, 2); p.desk(43.4, 86.8); [p.block(21 + .4 * (i % 4), 64 + .4 * (i // 4), 21.4 + .4 * (i % 4), 64.4 + .4 * (i // 4), .4 * (1 + (i * 7) % 4), BOX) for i in range(8)]; [p.block(42 + .8 * i, 22.4, 42.8 + .8 * i, 23, 1.32, STEEL) for i in range(4)]
    return [(100, 54), (92, 62, 7, (65, 65, 1.6)), (68, 62.4, 8, (65.2, 65.6, .6)), (63.6, 82), (46, 84, 4, (43.4, 87, .8)), (25, 68, 4, (22, 64.6, .8)), (20, 43), (41, 20.6), (62, 21), (54, 9)]
def z8():
    """the office"""
    r = zone(8, 88); p.room(5.4, 5.4, 104.4, 104.4, 0, 2.7, WHITE, VINYL, BOARD); PX, PY = 8.4, 14.4
    for i in range(11):
        for j in range(6):
            x0, y0 = 8.4 + i * PX, 9.0 + j * PY; X1, Y1 = x0 + 6.2, y0 + 12.2
            if X1 > 102.6 or Y1 > 102.6 or r.random() < .10: continue
            if r.random() < .10: p.room(x0, y0, X1, Y1, 0, 2.7, WHITE, VINYL); p.solid(x0, y0, X1, Y1); p.room(x0 + .2, y0 + .2, X1 - .2, Y1 - .2, 0, 2.7, WALLB, CARPET); p.door(x0 + .1, y0 + 6.1, 0); continue
            h = 1.4; B = lambda a, b, c, d, h=h, m=CLOTH: p.block(x0 + a, y0 + b, x0 + c, y0 + d, h, m); B(3.0, 0, 3.2, 12.2)
            for k in range(5): B(0, 3 * k, 6.2, 3 * k + .2)
            for k in range(4):
                for s in (0, 1):
                    shut = r.random() < .04; g = 1.0 if r.random() < .5 else 1.8; xw = 0 if s == 0 else 6.0; B(xw, 3 * k, xw + .2, 3 * k + (3.2 if shut else g + .2)); xd = 2.2 if s == 0 else 3.2; B(xd, 3 * k + .2, xd + .8, 3 * k + 3.0, .74, WOOD)
                    if r.random() < .30: B(xd, 3 * k + .2, xd + .6, 3 * k + .8, 1.3, STEEL)
                    if r.random() < .20: u = 1.0 if s == 0 else 4.6; B(u, 3 * k + 2.4, u + .4, 3 * k + 2.8, .4, BOX)
                    if r.random() < .55: B(xd + (.2 if s == 0 else .2), 3 * k + 1.4, xd + .6, 3 * k + 1.8, 1.10, STEEL)              # an old screen
    p.room(98.6, 49.4, 104.4, 52.6, 0, 2.7, WHITE, VINYL); p.sofa(103.4, 51, 3)
    p.lights(5, 5, 105, 105, 3.0, 3.6, k=8.2, c=PALE, keep=.94, ch=lambda x, y: 81 if int(x * 3 + y * 7) % 41 == 0 else 0)
    return [(54, 102), (49.4, 96), (15.6, 80), (15.6, 52), (49.2, 51, 6, (103, 51, .9)), (74.4, 66), (91.2, 52), (91.2, 22), (57.6, 22.6), (24, 8), (24, 36), (7, 50), (7, 54)]
def z9():
    """the steps"""
    r = zone(9, 9); p.room(9, 9, 101.4, 101.4, 0, 2.9, WALLA); p.room(101.4, 52.8, 104.4, 55.2, 0, 2.4); p.room(52.8, 101.4, 55.2, 104.4, 0, 2.4); m = 55.2
    for i in range(44): e = 37.2 - .6 * i; e > 8 and p.floor(m - e, m - e, m + e, m + e, -.2 * (i + 1)); n = i + 1 if e > 8 else n
    q = p.sl(9, 9, 101.4, 101.4); p.zc[q] = np.where(p.isopen(q), 2.9, p.zc[q]); z = float(p.zf[p.sl(m, m, m + .2, m + .2)][0, 0]); print('the pit is', z)
    for x in (12.6, 97.2):
        for y in np.arange(12.6, 100, 8.4): p.solid(snap(x), snap(y), snap(x) + .6, snap(y) + .6); p.solid(snap(y), snap(x), snap(y) + .6, snap(x) + .6)
    p.lights(9, 9, 101, 101, 4.8, 4.8, .3, .6, k=15, keep=.95); p.sofa(m, m + .6, 0, z); return [(100, 54), (95, 46, 8, (50, 57, -5)), (94, 17), (54, 16), (17, 20), (19, 34), (48, 50), (54, 52.6, 7, (55.2, 55.8, -8.2)), (60, 60, 5, (90, 90, 2.5)), (62, 74), (55, 96), (54, 102)]
def z10():
    """the other way up"""
    r = zone(10, 101); p.rooms(5.4, 5.4, 104.4, 104.4, floor=BOARD, ceil=CARPET, opened=.5, door=.4, sill=.4, doorh=2.7, paper=(WALLB, .25)); p.lights(5, 5, 105, 105, 3.6, 4.2, k=7.5, keep=.92, up=True)
    p.spot(65.4, 52.8, 1, floor=BOARD, ceil=CARPET, up=True); return [(54, 8), (60, 24), (90, 30), (91, 68), (68.6, 55.6, 7, (65.4, 52.8, 2.3)), (64, 92), (32, 90), (38, 60), (18, 32), (13, 50), (8, 54)]
def z11():
    """the hall under water"""
    r = zone(11, 11); z = -.6; p.room(7.8, 7.8, 102, 102, z, 6.6, WALLB, VINYL); p.room(102, 52.8, 104.4, 55.2, 0, 2.4); p.room(52.8, 5.4, 55.2, 7.8, 0, 2.4); q = p.sl(7.8, 7.8, 102, 102); p.wat[q] = -.25
    for i in range(3): k = -.2 * (3 - i) + 0.; p.floor(102 - .4 * (3 - i), 52.8, 102 - .4 * (2 - i), 55.2, -.2 * (3 - i) + .2 * 1, VINYL) ; p.floor(52.8, 7.8 + .4 * (2 - i), 55.2, 7.8 + .4 * (3 - i), -.2 * (3 - i) + .2, VINYL)
    for x in np.arange(14.4, 100, 7.2):
        for y in np.arange(14.4, 100, 7.2): (abs(x - 50.4) < 6 and abs(y - 50.4) < 6) or p.solid(snap(x), snap(y), snap(x) + .6, snap(y) + .6)
    p.floor(48, 48, 54, 54, -.4, VINYL); p.floor(48.4, 48.4, 53.6, 53.6, -.2, VINYL, CARPET); p.floor(48.8, 48.8, 53.2, 53.2, 0., CARPET, CARPET); p.sofa(51, 51.2, 3, 0.)
    p.lights(8, 8, 102, 102, 4.8, 4.8, .3, .6, k=17, keep=.9); return [(100, 54), (92, 54, 7, (50, 52, 1.4)), (82, 86), (50, 82), (24, 92), (17, 54), (43.6, 49, 7, (51, 51.2, .5)), (56, 44), (80, 26), (42, 13), (54, 9.5)]
def z12():
    """the way back"""
    r = zone(12, 122); p.rooms(5.4, 5.4, 104.4, 104.4, paper=(WALLB, .28)); p.spot(30.6, 40.2, 1); p.lights(5, 5, 105, 105, keep=.93); return [(54, 102), (66, 90), (92, 84), (90, 50), (62, 58), (40, 84), (16, 78), (17, 46), (36.4, 41.6, 6, (30.6, 40.2, .5)), (47, 19), (66, 14), (32, 12), (30, 8)]
def ports():
    """between two places: round a wall and back, so that neither side is seen from the other"""
    p.x0 = p.y0 = 0.
    for n, (x, y) in PORT.items():
        X, Y = RING[n - 1][0] * T + x, RING[n - 1][1] * T + y; ax = 0 if x in (0, 110) else 1; sg = 1 if (x == 110 or y == 110) else -1; o = 1 if n % 3 else -1; w = (WALLA, WALLB, WALLB)[n % 3] if n not in (7, 8) else WHITE; f = VINYL if n in (7, 8, 4) else CARPET
        def R(u0, v0, u1, v1):
            v0, v1 = sorted((o * v0, o * v1)); u0, u1 = sorted((sg * u0, sg * u1)); p.room(*((X + u0, Y + v0, X + u1, Y + v1) if ax == 0 else (X + v0, Y + u0, X + v1, Y + u1)), 0, 2.4, w, f)
        for q in ((-5.6, -1.2, -1.8, 1.2), (-3.6, -1.2, -1.8, 7.2), (-1.8, 4.8, 1.8, 7.2), (1.8, -1.2, 3.6, 7.2), (1.8, -1.2, 5.6, 1.2)): R(*q)
        P = lambda u, v: (X + sg * u, Y + o * v) if ax == 0 else (X + o * v, Y + sg * u)
        for u, v in ((-2.7, 1.5), (-2.7, 6), (0, 6), (2.7, 6), (2.7, 1.5)): a, b = P(u, v); a, b = round(a / .6) * .6 + .3, round(b / .6) * .6; p.light(a, b, .3, .3, k=9 if w != WHITE else 8, c=WARM if n not in (7, 8) else PALE)
        W[n] = [P(-5.2, 0), P(-2.7, .6), P(-2.6, 5.8), P(0, 6), P(2.6, 5.8), P(2.7, .6), P(5.2, 0)]; W[n, 'mid'] = P(0, 6)
if __name__ == '__main__':
    import sys, route
    pts = {}
    for n in range(1, 13): p.x0 = p.y0 = 0.; q = globals()[f'z{n}'](); X, Y = RING[n - 1]; pts[n] = [(X * T + a[0], Y * T + a[1]) + tuple(a[2:]) for a in q]
    ports(); __import__('os').makedirs('data', exist_ok=True); p.save('data'); np.save('data/zf.npy', p.zf); np.save('data/zc.npy', p.zc); np.save('data/flag.npy', p.flag); print(len(p.lamps), 'lamps', len(p.chairs), 'chairs')
    if 'plan' not in sys.argv: route.make(p, pts, W, RING, T)
